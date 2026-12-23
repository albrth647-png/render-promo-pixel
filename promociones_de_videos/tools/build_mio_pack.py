#!/usr/bin/env python3
"""build_mio_pack.py — Turn the user's static Hy3D base mesh into a reusable
rigged + animated + expressive toon character pack.

Run inside Blender 4.2 headless:

    blender --background --factory-startup --python \
        promociones_de_videos/tools/build_mio_pack.py -- \
        --source promociones_de_videos/mio/hy3d-model.glb \
        --out-glb promociones_de_videos/assets/packs/mio/mio_character.glb \
        --preview-dir /tmp/mio_preview

The source mesh (mio/hy3d-model.glb) has:
  - 1 unrigged mesh, ~40k tris, no UVs/materials/normals/animations.
  - glTF Y-up, centered, facing +Z, 1.96 m tall.

Output character:
  - 1.70 m tall, Z-up in Blender, faces +Y, feet at z=0, origin at feet/center.
  - Canonical 21-bone rig using the same names as modules/character/base_character.py
    (root, spine, chest, neck, head, shoulder/upper_arm/lower_arm/hand_L/R,
     hip/upper_leg/lower_leg/foot_L/R).
  - Deterministic region-based skin weights (big chibi head stays rigid).
  - Clean stylized palette: skin, teal hoodie, dark pants, shoes, plum hair.
  - Toon eyes (white + pupil + highlight), eyebrows, mouth with real shape keys
    (`smile`, `frown`, `open`) and eye `blink` shape keys.
  - Accessories: hair cap + bangs, hoodie collar, orange drawstrings.
  - 25 looping actions: idle, idle_happy, idle_bored, walk, walk_bouncy,
    walk_march, walk_sad, run, sprint, jump, wave, wave_big, point, point_down,
    present, cheer, clap, dance, dance_party, bow, shrug, nod, listen, talk,
    talk_explain.
  - Exported as GLB with skins + all actions + morph targets (shape keys).
  - Optional high-quality Cycles CPU preview render (OIDN denoise).
"""

import argparse
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree


# ----------------------------------------------------------------------------
# Args
# ----------------------------------------------------------------------------

def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--out-glb", required=True)
    parser.add_argument("--preview-dir", default="")
    parser.add_argument("--decimate-ratio", type=float, default=1.0,
                        help="Optional LOD ratio (1.0 = keep full geometry; e.g. 0.4 for a light LOD)")
    parser.add_argument("--no-preview", action="store_true")
    return parser.parse_args(argv)


# ----------------------------------------------------------------------------
# Constants (Píxel / Mio palette)
# ----------------------------------------------------------------------------

TARGET_HEIGHT = 1.70
FPS = 30

def _hex_lin(hex_color):
    """sRGB hex (#rrggbb) -> linear RGBA for Principled/glTF/emission."""
    h = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


COLORS = {
    "skin":        _hex_lin("#f2c4a0"),   # warm chibi skin
    "hoodie":      _hex_lin("#14b8a6"),   # teal hoodie
    "hoodie_dark": _hex_lin("#0d9488"),   # collar / cuffs
    "orange":      _hex_lin("#ff8c00"),   # drawstrings
    "pants":       _hex_lin("#2e3352"),   # dark indigo pants
    "shoes":       _hex_lin("#232333"),   # dark charcoal shoes
    "hair":        _hex_lin("#43356e"),   # dark plum hair
    "ink":         _hex_lin("#1e1b4b"),   # brows / eye rim
    "eye_white":   _hex_lin("#fbf7f2"),
    "pupil":       _hex_lin("#201545"),   # deep indigo pupil
    "highlight":   _hex_lin("#ffffff"),
    "mouth":       _hex_lin("#8f2d4a"),   # rose mouth
    "blush":       _hex_lin("#ee9a96"),   # soft cheek blush
}


# ----------------------------------------------------------------------------
# Mesh / object helpers
# ----------------------------------------------------------------------------

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def set_active(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def apply_transforms(obj):
    set_active(obj)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def make_material(name, color, roughness=0.7):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def smoothstep(a, b, x):
    if a == b:
        return 0.0 if x < a else 1.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def add_armature_modifier(obj, armature, bone_name=None):
    vg = obj.vertex_groups.new(name=bone_name or "head")
    vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
    mod = obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = armature
    mod.use_vertex_groups = True
    obj.parent = armature
    obj.matrix_parent_inverse = armature.matrix_world.inverted()
    return mod


# ----------------------------------------------------------------------------
# 1. Import / normalize base mesh
# ----------------------------------------------------------------------------

def import_and_normalize(source_path, decimate_ratio):
    bpy.ops.import_scene.gltf(filepath=source_path)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("No mesh imported from source GLB")
    body = meshes[0]
    body.name = "MioBody"

    # Join if the file contains multiple meshes (our source has one).
    if len(meshes) > 1:
        set_active(body)
        for o in meshes:
            o.select_set(True)
        bpy.ops.object.join()

    apply_transforms(body)

    # Source faces +Z in glTF. Blender's glTF importer converts Y-up -> Z-up
    # (+Z gltf -> -Y blender). Rotate 180° around Z so the face looks +Y
    # (same convention as the procedural Píxel rig).
    body.rotation_euler[2] = math.pi
    bpy.ops.object.transform_apply(rotation=True)

    # Clean: weld doubles, recalc normals, smooth shading.
    set_active(body)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0004)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth()

    # Decimate before rigging (llvmpipe-friendly LOD).
    if 0.0 < decimate_ratio < 1.0:
        mod = body.modifiers.new(name="Decimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = decimate_ratio
        set_active(body)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.ops.object.shade_smooth()

    # Normalize: height 1.70, feet z=0, x centered on bounds.
    vb = [v.co.copy() for v in body.data.vertices]
    minz = min(v.z for v in vb)
    maxz = max(v.z for v in vb)
    minx = min(v.x for v in vb)
    maxx = max(v.x for v in vb)
    height = maxz - minz
    scale = TARGET_HEIGHT / height
    cx = (minx + maxx) * 0.5

    for v in body.data.vertices:
        v.co.x = (v.co.x - cx) * scale
        v.co.y = v.co.y * scale
        v.co.z = (v.co.z - minz) * scale

    body.data.update()
    bpy.context.view_layer.update()

    # Remove any imported cameras/lights/empties.
    for o in list(bpy.context.scene.objects):
        if o is not body and o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)

    body.location = (0, 0, 0)
    body.rotation_euler = (0, 0, 0)
    body.scale = (1, 1, 1)

    print(
        f"Base mesh normalized: verts={len(body.data.vertices)} "
        f"polys={len(body.data.polygons)} height={TARGET_HEIGHT:.2f}"
    )
    return body


def analyze_landmarks(body):
    """Measure head box and front surface from normalized body vertices."""
    pts = [v.co.copy() for v in body.data.vertices]
    head_pts = [p for p in pts if p.z > 1.165]
    if not head_pts:
        head_pts = [p for p in pts if p.z > 1.1]
    hx0, hx1 = min(p.x for p in head_pts), max(p.x for p in head_pts)
    hy0, hy1 = min(p.y for p in head_pts), max(p.y for p in head_pts)
    hz0, hz1 = min(p.z for p in head_pts), max(p.z for p in head_pts)
    head = {
        "cx": (hx0 + hx1) * 0.5,
        "cy": (hy0 + hy1) * 0.5,
        "cz": (hz0 + hz1) * 0.5,
        "rx": (hx1 - hx0) * 0.5,
        "ry": (hy1 - hy0) * 0.5,
        "rz": (hz1 - hz0) * 0.5,
        "top": hz1,
        "bottom": hz0,
    }

    def front_y(x, z, radius=0.075):
        best = None
        for p in pts:
            if abs(p.x - x) <= radius and abs(p.z - z) <= radius:
                if best is None or p.y > best:
                    best = p.y
        if best is None:
            best = head["cy"] + head["ry"]
        return best

    head["front_y"] = front_y
    print("Head box:", {k: round(v, 3) if isinstance(v, float) else v for k, v in head.items() if k != "front_y"})
    return head


# ----------------------------------------------------------------------------
# 2. Materials on base mesh (palette regions)
# ----------------------------------------------------------------------------

def bisect_body(body, plane_co, plane_no):
    """Cut clean edge loops so material regions have crisp borders."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(
        bm, geom=geom, dist=1e-5,
        plane_co=plane_co, plane_no=plane_no,
        clear_inner=False, clear_outer=False,
    )
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()


def assign_body_materials(body):
    mats = {
        "skin": make_material("Mio_Skin", COLORS["skin"], 0.65),
        "hoodie": make_material("Mio_Hoodie", COLORS["hoodie"], 0.70),
        "pants": make_material("Mio_Pants", COLORS["pants"], 0.80),
        "shoes": make_material("Mio_Shoes", COLORS["shoes"], 0.60),
    }
    order = ["skin", "hoodie", "pants", "shoes"]
    body.data.materials.clear()
    for key in order:
        body.data.materials.append(mats[key])

    # Clean loops at palette boundaries (hoodie hem, cuffs, shoes, neckline,
    # sleeve/hand split) so region colors don't zig-zag across triangles.
    for z_cut in (0.130, 0.440, 0.540, 1.150):
        bisect_body(body, (0.0, 0.0, z_cut), (0.0, 0.0, 1.0))
    for x_cut in (-0.270, 0.270):
        bisect_body(body, (x_cut, 0.0, 0.0), (1.0, 0.0, 0.0))

    for poly in body.data.polygons:
        c = poly.center
        z = c.z
        ax = abs(c.x)
        if z > 1.150:
            idx = 0  # skin (head + neck)
        elif z < 0.130:
            idx = 3  # shoes
        elif ax > 0.270 and z > 0.360:
            # Arms: hands below the cuff, teal sleeves above.
            idx = 0 if z < 0.540 else 1
        elif z < 0.440:
            idx = 2  # pants
        else:
            idx = 1  # teal hoodie
        poly.material_index = idx
    body.data.update()
    return mats


# ----------------------------------------------------------------------------
# 3. Canonical armature
# ----------------------------------------------------------------------------

BONE_NAMES = [
    "root", "spine", "chest", "neck", "head",
    "shoulder_L", "upper_arm_L", "lower_arm_L", "hand_L",
    "shoulder_R", "upper_arm_R", "lower_arm_R", "hand_R",
    "hip_L", "upper_leg_L", "lower_leg_L", "foot_L",
    "hip_R", "upper_leg_R", "lower_leg_R", "foot_R",
]


def build_armature(head):
    arm_data = bpy.data.armatures.new("MioArmature")
    arm = bpy.data.objects.new("MioArmature", arm_data)
    bpy.context.collection.objects.link(arm)
    set_active(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add(name, head_pos, tail_pos, parent=None):
        b = eb.new(name)
        b.head = Vector(head_pos)
        b.tail = Vector(tail_pos)
        b.roll = 0.0
        if parent:
            b.parent = eb[parent]
        b.use_connect = False
        b.use_deform = True
        return b

    # Central chain
    add("root",  (0, 0, 0.52), (0, 0, 0.62))
    add("spine", (0, 0, 0.55), (0, 0, 0.82), "root")
    add("chest", (0, 0, 0.82), (0, 0, 1.06), "spine")
    add("neck",  (0, 0, 1.06), (0, 0, 1.16), "chest")
    add("head",  (0, head["cy"] * 0.3, 1.16), (0, head["cy"], 1.60), "neck")

    # Arms (L = -X, R = +X; character faces +Y)
    for side, s in (("L", -1.0), ("R", 1.0)):
        add(f"shoulder_{side}",  (s * 0.07, 0.0, 1.05), (s * 0.24, 0.0, 1.04), "chest")
        add(f"upper_arm_{side}", (s * 0.24, 0.0, 1.03), (s * 0.33, 0.0, 0.80), f"shoulder_{side}")
        add(f"lower_arm_{side}", (s * 0.33, 0.0, 0.80), (s * 0.40, 0.0, 0.58), f"upper_arm_{side}")
        add(f"hand_{side}",      (s * 0.40, 0.0, 0.58), (s * 0.43, 0.0, 0.45), f"lower_arm_{side}")

    # Legs
    for side, s in (("L", -1.0), ("R", 1.0)):
        add(f"hip_{side}",       (s * 0.055, 0.0, 0.51), (s * 0.11, 0.0, 0.44), "root")
        add(f"upper_leg_{side}", (s * 0.11, 0.0, 0.44), (s * 0.125, 0.0, 0.23), f"hip_{side}")
        add(f"lower_leg_{side}", (s * 0.125, 0.0, 0.23), (s * 0.135, 0.0, 0.075), f"upper_leg_{side}")
        add(f"foot_{side}",      (s * 0.135, 0.02, 0.075), (s * 0.135, 0.24, 0.035), f"lower_leg_{side}")

    bpy.ops.object.mode_set(mode="OBJECT")
    arm.show_in_front = True
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


# ----------------------------------------------------------------------------
# 4. Deterministic skin weights
# ----------------------------------------------------------------------------

def _torso_weights(z):
    if z >= 0.90:
        return {"chest": 1.0}
    if z >= 0.68:
        c = smoothstep(0.68, 0.90, z)
        return {"chest": c, "spine": 1.0 - c}
    s = smoothstep(0.50, 0.70, z)
    return {"spine": s, "root": 1.0 - s}


def _leg_weights(x, z):
    side_amt = smoothstep(-0.035, 0.035, x)
    w_foot = 1.0 - smoothstep(0.045, 0.105, z)
    w_lower = 1.0 - smoothstep(0.18, 0.28, z)
    w_upper = 1.0 - smoothstep(0.34, 0.47, z)
    w_lower_only = max(0.0, w_lower - w_foot)
    w_upper_only = max(0.0, w_upper - w_lower)
    w_hip = max(0.0, 1.0 - w_upper)
    out = {}
    for s_name, f in (("L", 1.0 - side_amt), ("R", side_amt)):
        if f <= 1e-5:
            continue
        for bone, w in (
            (f"hip_{s_name}", w_hip),
            (f"upper_leg_{s_name}", w_upper_only),
            (f"lower_leg_{s_name}", w_lower_only),
            (f"foot_{s_name}", w_foot),
        ):
            if w > 1e-5:
                out[bone] = out.get(bone, 0.0) + w * f
    return out


def _mix_weights(dst, src, factor):
    for name, w in src.items():
        if w > 0.0:
            dst[name] = dst.get(name, 0.0) + w * factor


def assign_body_weights(body, arm):
    """Smooth region skinning: rigid chibi head, blended torso/legs/arms.

    The Hy3D mesh has sleeves fused to the torso around the shoulders, so a
    hard x/z cutoff tears the hoodie when an arm lifts. We use smooth blends
    across the shoulder, elbow, wrist, hips and the leg/hip transition, and
    keep at most 4 influences per vertex for glTF (JOINTS_0/WEIGHTS_0).
    """
    groups = {name: body.vertex_groups.new(name=name) for name in BONE_NAMES}

    def add_weight(v, weights):
        items = [(name, w) for name, w in weights.items() if w > 1e-5]
        items.sort(key=lambda kv: kv[1], reverse=True)
        items = items[:4]
        total = sum(w for _, w in items)
        if total <= 1e-6:
            items, total = [("root", 1.0)], 1.0
        for name, w in items:
            groups[name].add([v.index], w / total, "REPLACE")

    for v in body.data.vertices:
        x, y, z = v.co
        side = "L" if x < 0 else "R"
        ax = abs(x)

        # Head is rigid above the neck.
        if z >= 1.17:
            add_weight(v, {"head": 1.0})
            continue

        # --- Base: torso / neck / head blend + hips / legs ---
        if z >= 1.02:
            neck_f = smoothstep(1.02, 1.10, z)
            head_f = smoothstep(1.10, 1.17, z)
            center = {
                "head": head_f,
                "neck": (1.0 - head_f) * neck_f,
                "chest": (1.0 - head_f) * (1.0 - neck_f),
            }
            cf = 1.0 - smoothstep(0.10, 0.26, ax)
            base = {}
            _mix_weights(base, center, cf)
            base["chest"] = base.get("chest", 0.0) + (1.0 - cf)
        else:
            torso = _torso_weights(z)
            if z < 0.62:
                legs = _leg_weights(x, z)
                tf = smoothstep(0.44, 0.62, z)
                base = {}
                _mix_weights(base, legs, 1.0 - tf)
                _mix_weights(base, torso, tf)
            else:
                base = dict(torso)

        # --- Arms: full limb weights below the armpit; smooth seam above ---
        # Slice analysis of the source mesh: below z≈0.76 the sleeves are
        # separate from the torso (torso ends ~|x|=0.215, arm starts ~0.24).
        # Above that the sleeve fuses to the torso until the shoulder at
        # z≈1.05, so we blend across x there.
        t_blend = smoothstep(0.76, 0.86, z)
        arm_x_low = smoothstep(0.215, 0.245, ax)
        arm_x_seam = smoothstep(0.200, 0.280, ax)
        arm_x = arm_x_low * (1.0 - t_blend) + arm_x_seam * t_blend
        arm_f = arm_x if z > 0.36 else 0.0

        if arm_f > 1e-4:
            w_lower_chain = 1.0 - smoothstep(0.70, 0.88, z)
            w_hand_chain = 1.0 - smoothstep(0.49, 0.64, z)
            w_hand = w_hand_chain
            w_lower = max(0.0, w_lower_chain - w_hand_chain)
            w_upper = max(0.0, 1.0 - w_lower_chain)
            sh_frac = smoothstep(0.95, 1.08, z) * 0.45
            arm_w = {
                f"shoulder_{side}": sh_frac,
                f"upper_arm_{side}": (1.0 - sh_frac) * w_upper,
                f"lower_arm_{side}": (1.0 - sh_frac) * w_lower,
                f"hand_{side}": (1.0 - sh_frac) * w_hand,
            }
            total = {}
            _mix_weights(total, base, 1.0 - arm_f)
            _mix_weights(total, arm_w, arm_f)
            add_weight(v, total)
        else:
            add_weight(v, base)

    # Parent + armature modifier.
    body.parent = arm
    body.matrix_parent_inverse = arm.matrix_world.inverted()
    mod = body.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm
    mod.use_vertex_groups = True
    print("Body weights assigned.")


# ----------------------------------------------------------------------------
# 5. Face + hair + accessories
# ----------------------------------------------------------------------------

def create_uv_sphere_local(name, scale, mat, segments=24, rings=14, offset=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=segments, ring_count=rings, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    set_active(obj)
    bpy.ops.object.transform_apply(scale=True)
    for v in obj.data.vertices:
        v.co.x += offset[0]
        v.co.y += offset[1]
        v.co.z += offset[2]
    obj.data.update()
    if isinstance(mat, (list, tuple)):
        for m in mat:
            obj.data.materials.append(m)
    else:
        obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def join_objects(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    return obj


def keep_faces_where(obj, keep_fn):
    """Delete faces whose center fails keep_fn(center_local); returns obj."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    faces = []
    for f in bm.faces:
        c = f.calc_center_median()
        if not keep_fn(c):
            faces.append(f)
    if faces:
        bmesh.ops.delete(bm, geom=faces, context="FACES")
    # remove loose verts
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def solidify(obj, thickness):
    mod = obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 0.0
    mod.use_rim = True
    set_active(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def create_face_patch(name, center_x, center_z, radius_x, radius_z, mat, surface_y,
                      offset=0.004, segments=28, rings=4, bulge=0.0, taper=0.0):
    """Create an oval decal that conforms to the body's front surface.

    Vertices live in the XZ plane (in object/world coordinates) and their Y is
    sampled from the body surface plus `offset` (towards +Y = front). An optional
    `bulge` puffs the centre outwards (used for hair bangs) and `taper` narrows
    the bottom of the oval (leaf/lock shape). A tiny skirt ring is embedded into
    the surface so edges never look like floating paper from a 3/4 view.
    """
    verts = [(center_x, surface_y(center_x, center_z) + offset + bulge, center_z)]
    for r in range(1, rings + 1):
        t = r / float(rings)
        for k in range(segments):
            a = 2.0 * math.pi * k / segments
            v = math.sin(a) * t
            dx = math.cos(a) * radius_x * t
            dz = math.sin(a) * radius_z * t
            if taper:
                dx *= max(0.25, 1.0 + taper * v)
            x = center_x + dx
            z = center_z + dz
            y = surface_y(x, z) + offset + bulge * (1.0 - t * t)
            verts.append((x, y, z))
    # Skirt ring: same XZ footprint as the last ring, tucked to the skin.
    last_ring = 1 + (rings - 1) * segments
    for k in range(segments):
        px, _py, pz = verts[last_ring + k]
        verts.append((px, surface_y(px, pz) + 0.0006, pz))
    skirt_start = 1 + rings * segments

    faces = []
    for k in range(segments):
        k1 = (k + 1) % segments
        faces.append((0, 1 + k1, 1 + k))
    for r in range(1, rings):
        a0 = 1 + (r - 1) * segments
        a1 = 1 + r * segments
        for k in range(segments):
            k1 = (k + 1) % segments
            faces.append((a0 + k, a0 + k1, a1 + k1, a1 + k))
    a0 = last_ring
    a1 = skirt_start
    for k in range(segments):
        k1 = (k + 1) % segments
        faces.append((a0 + k, a0 + k1, a1 + k1, a1 + k))

    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def create_face_and_accessories(body, arm, head):
    mats = {}
    mats["eye_white"] = make_material("Mio_EyeWhite", COLORS["eye_white"], 0.35)
    mats["pupil"] = make_material("Mio_Pupil", COLORS["pupil"], 0.30)
    mats["highlight"] = make_material("Mio_EyeHighlight", COLORS["highlight"], 0.20)
    mats["ink"] = make_material("Mio_Ink", COLORS["ink"], 0.55)
    mats["mouth"] = make_material("Mio_Mouth", COLORS["mouth"], 0.55)
    mats["hair"] = make_material("Mio_Hair", COLORS["hair"], 0.62)
    mats["hoodie_dark"] = make_material("Mio_HoodieDark", COLORS["hoodie_dark"], 0.72)
    mats["orange"] = make_material("Mio_Orange", COLORS["orange"], 0.55)
    mats["blush"] = make_material("Mio_Blush", COLORS["blush"], 0.80)

    cx, cy = head["cx"], head["cy"]
    tree = BVHTree.FromPolygons(
        [v.co.copy() for v in body.data.vertices],
        [tuple(p.vertices) for p in body.data.polygons],
    )

    def surface_y(x, z):
        """Frontmost Y of the body surface at (x, z), by ray casting."""
        loc, _normal, _index, _dist = tree.ray_cast(
            Vector((x, 2.0, z)), Vector((0.0, -1.0, 0.0)), 4.0
        )
        if loc is not None:
            return float(loc.y)
        q = (
            1.0
            - ((x - cx) / max(head["rx"], 1e-6)) ** 2
            - ((z - head["cz"]) / max(head["rz"], 1e-6)) ** 2
        )
        return float(cy + head["ry"] * math.sqrt(max(0.0, q)))

    created = []

    # ---- Eyes: layered conforming patches (rim / white / pupil / highlight) ----
    eye_z = 1.405
    eye_dx = 0.103
    for side, s in (("L", -1.0), ("R", 1.0)):
        ex = cx + s * eye_dx
        rim = create_face_patch(
            f"eye_rim_tmp_{side}", ex, eye_z, 0.063, 0.083, mats["ink"],
            surface_y, offset=0.0032, segments=32, rings=4,
        )
        white = create_face_patch(
            f"eye_white_tmp_{side}", ex, eye_z, 0.058, 0.078, mats["eye_white"],
            surface_y, offset=0.0046, segments=28, rings=4,
        )
        pupil = create_face_patch(
            f"eye_pupil_tmp_{side}", ex, eye_z - 0.003, 0.034, 0.050, mats["pupil"],
            surface_y, offset=0.0060, segments=24, rings=3,
        )
        # Catch-light consistently on the upper-left of both eyes.
        hl = create_face_patch(
            f"eye_hl_tmp_{side}", ex - 0.013, eye_z + 0.022, 0.012, 0.017,
            mats["highlight"], surface_y, offset=0.0074, segments=14, rings=2,
        )
        eye = join_objects([rim, white, pupil, hl], f"MioEye_{side}")
        eye.shape_key_add(name="Basis")
        blink = eye.shape_key_add(name="blink")
        for i, v in enumerate(eye.data.vertices):
            co = v.co
            off = co.y - surface_y(co.x, co.z)
            # Thin layers close faster so the rim becomes the dark lash line.
            y_extra = 0.0
            if off > 0.0069:
                scale = 0.0
                y_extra = -0.03  # tuck the catch-light inside the head
            elif off > 0.0055:
                scale = 0.03
            elif off > 0.0040:
                scale = 0.055
            else:
                scale = 0.085
            nx = ex + (co.x - ex) * 1.02
            nz = eye_z + (co.z - eye_z) * scale
            blink.data[i].co = (nx, surface_y(nx, nz) + off + y_extra, nz)
        blink.value = 0.0
        add_armature_modifier(eye, arm, "head")
        created.append(eye)

    # ---- Eyebrows with expression shape keys ----
    brow_z = 1.518
    brow_dx = 0.105
    brow_hw, brow_hh = 0.050, 0.011
    for side, s in (("L", -1.0), ("R", 1.0)):
        bx = cx + s * brow_dx
        brow = create_face_patch(
            f"MioBrow_{side}", bx, brow_z, brow_hw, brow_hh, mats["ink"],
            surface_y, offset=0.0048, segments=20, rings=2,
        )
        brow.shape_key_add(name="Basis")
        up = brow.shape_key_add(name="up")
        down = brow.shape_key_add(name="down")
        angry = brow.shape_key_add(name="angry")
        sad = brow.shape_key_add(name="sad")
        for i, v in enumerate(brow.data.vertices):
            co = v.co
            off = co.y - surface_y(co.x, co.z)
            inner_t = max(-1.0, min(1.0, (-s * (co.x - bx)) / brow_hw))
            for kb, dz in ((up, 0.026), (down, -0.020)):
                nz = co.z + dz
                kb.data[i].co = (co.x, surface_y(co.x, nz) + off, nz)
            nz_angry = co.z - 0.030 * inner_t   # inner end down, outer up
            angry.data[i].co = (co.x, surface_y(co.x, nz_angry) + off, nz_angry)
            nz_sad = co.z + 0.028 * inner_t     # inner end up, outer down
            sad.data[i].co = (co.x, surface_y(co.x, nz_sad) + off, nz_sad)
        for kb in brow.data.shape_keys.key_blocks:
            if kb.name != "Basis":
                kb.value = 0.0
        add_armature_modifier(brow, arm, "head")
        created.append(brow)

    # ---- Mouth with smile / frown / open shape keys ----
    mouth_x, mouth_z = cx, 1.262
    mouth_hw, mouth_hh = 0.050, 0.009
    mouth = create_face_patch(
        "PixelMouth", mouth_x, mouth_z, mouth_hw, mouth_hh, mats["mouth"],
        surface_y, offset=0.0048, segments=28, rings=3,
    )
    mouth.shape_key_add(name="Basis")
    smile = mouth.shape_key_add(name="smile")
    frown = mouth.shape_key_add(name="frown")
    open_k = mouth.shape_key_add(name="open")
    for i, v in enumerate(mouth.data.vertices):
        co = v.co
        off = co.y - surface_y(co.x, co.z)
        xn = max(-1.0, min(1.0, (co.x - mouth_x) / mouth_hw))
        sx = mouth_x + (co.x - mouth_x) * 1.10
        sz = co.z + 0.024 * (xn * xn) - 0.002 * (1.0 - xn * xn)
        smile.data[i].co = (sx, surface_y(sx, sz) + off, sz)
        fx = mouth_x + (co.x - mouth_x) * 0.94
        fz = co.z - 0.022 * (xn * xn) + 0.004 * (1.0 - xn * xn)
        frown.data[i].co = (fx, surface_y(fx, fz) + off, fz)
        ox = mouth_x + (co.x - mouth_x) * 0.88
        oz = mouth_z + (co.z - mouth_z) * 3.4 - 0.003
        open_k.data[i].co = (ox, surface_y(ox, oz) + off, oz)
    for kb in mouth.data.shape_keys.key_blocks:
        if kb.name != "Basis":
            kb.value = 0.0
    add_armature_modifier(mouth, arm, "head")
    created.append(mouth)

    # ---- Subtle cheek blush (flat conforming ovals, not ears) ----
    for side, s in (("L", -1.0), ("R", 1.0)):
        bx = cx + s * 0.182
        bz = 1.322
        blush = create_face_patch(
            f"MioBlush_{side}", bx, bz, 0.036, 0.016, mats["blush"],
            surface_y, offset=0.0034, segments=20, rings=2,
        )
        add_armature_modifier(blush, arm, "head")
        created.append(blush)

    # ---- Hair cap + fringe (base layer, bangs, crown patch) ----
    hair_parts = []
    cap_center_z = head["cz"] + 0.004
    cap = create_uv_sphere_local(
        "hair_cap_tmp",
        (head["rx"] + 0.016, head["ry"] + 0.016, head["rz"] + 0.016),
        mats["hair"], segments=40, rings=22,
    )
    cap.location = (cx, cy, cap_center_z)
    set_active(cap)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    def keep_hair(p):
        lx = p.x - cx
        ly = p.y - cy
        lz = p.z - cap_center_z
        # Back + sides behind the ears (front stays open for the fringe).
        if ly < 0.030 and lz > -0.225:
            return True
        return False

    keep_faces_where(cap, keep_hair)
    solidify(cap, 0.012)
    hair_parts.append(cap)

    # Crown base patch: fills the gaps between bang locks near the top.
    crown = create_face_patch(
        "hair_crown_tmp", cx, 1.640, 0.160, 0.062, mats["hair"],
        surface_y, offset=0.004, segments=36, rings=5, bulge=0.004, taper=0.0,
    )
    hair_parts.append(crown)

    # Bangs: conforming puffed locks layered over the crown base.
    bang_specs = [
        # dx, bz, rx, rz, offset, bulge, taper
        (0.000, 1.626, 0.070, 0.056, 0.0110, 0.014, 0.18),
        (-0.118, 1.628, 0.064, 0.060, 0.0090, 0.013, 0.18),
        (0.118, 1.628, 0.064, 0.060, 0.0090, 0.013, 0.18),
        (-0.222, 1.594, 0.048, 0.064, 0.0070, 0.011, 0.22),
        (0.222, 1.594, 0.048, 0.064, 0.0070, 0.011, 0.22),
    ]
    for i, (dx, bz, rx, rz, off, bulge, taper) in enumerate(bang_specs):
        bang = create_face_patch(
            f"hair_bang_tmp_{i}", cx + dx, bz, rx, rz, mats["hair"],
            surface_y, offset=off, segments=24, rings=5, bulge=bulge, taper=taper,
        )
        hair_parts.append(bang)

    # Small top tuft (ahoge) for silhouette charm.
    bpy.ops.mesh.primitive_cone_add(
        radius1=0.032, radius2=0.005, depth=0.13,
        location=(cx + 0.015, cy - 0.005, head["top"] + 0.050),
    )
    tuft = bpy.context.active_object
    tuft.name = "hair_tuft_tmp"
    tuft.rotation_euler = (0.42, 0.22, 0.0)
    tuft.data.materials.append(mats["hair"])
    set_active(tuft)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for poly in tuft.data.polygons:
        poly.use_smooth = True
    hair_parts.append(tuft)

    hair = join_objects(hair_parts, "MioHair")
    add_armature_modifier(hair, arm, "head")
    created.append(hair)

    # ---- Hoodie collar ring + orange drawstrings ----
    collar_z = 1.132
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.168, minor_radius=0.034,
        major_segments=36, minor_segments=12,
        location=(0.0, cy * 0.4, collar_z),
    )
    collar = bpy.context.active_object
    collar.name = "MioHoodCollar"
    collar.scale = (1.0, 0.86, 0.70)
    collar.data.materials.append(mats["hoodie_dark"])
    set_active(collar)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for poly in collar.data.polygons:
        poly.use_smooth = True
    add_armature_modifier(collar, arm, "chest")
    created.append(collar)

    # Drawstrings follow the chest front surface.
    strings = []
    for side, s in (("L", -1.0), ("R", 1.0)):
        sx = cx + s * 0.050
        sz0 = 1.085
        sz1 = 0.870
        p_top = Vector((sx, surface_y(sx, sz0) + 0.010, sz0))
        p_bot = Vector((sx, surface_y(sx, sz1) + 0.010, sz1))
        vec = p_bot - p_top
        mid = (p_top + p_bot) * 0.5
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.0115, depth=vec.length, location=mid,
            vertices=16,
        )
        cord = bpy.context.active_object
        cord.name = f"drawstring_tmp_{side}"
        cord.rotation_euler = vec.to_track_quat("Z", "Y").to_euler()
        cord.data.materials.append(mats["orange"])
        set_active(cord)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for poly in cord.data.polygons:
            poly.use_smooth = True
        strings.append(cord)
        # Small aglet at the bottom
        tip = create_uv_sphere_local(
            f"drawtip_tmp_{side}", (0.015, 0.015, 0.022), mats["orange"],
            segments=12, rings=8, offset=(sx, p_bot.y, sz1 - 0.004),
        )
        set_active(tip)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        strings.append(tip)
    cords = join_objects(strings, "MioDrawstrings")
    add_armature_modifier(cords, arm, "chest")
    created.append(cords)

    return {
        "eye_L": bpy.data.objects.get("MioEye_L"),
        "eye_R": bpy.data.objects.get("MioEye_R"),
        "brow_L": bpy.data.objects.get("MioBrow_L"),
        "brow_R": bpy.data.objects.get("MioBrow_R"),
        "mouth": bpy.data.objects.get("PixelMouth"),
        "hair": bpy.data.objects.get("MioHair"),
        "created": created,
    }


# ----------------------------------------------------------------------------
# 6. Animations (all looping, in-place; root motion handled by PackRoot)
# ----------------------------------------------------------------------------

def global_q(pb, axis, angle):
    """Return local quaternion for rotating bone around an armature-space axis."""
    q = Quaternion(axis, angle)
    r = pb.bone.matrix_local.to_quaternion()
    return r.inverted() @ q @ r


def compose_local_q(pb, rotations):
    """rotations: iterable of (axis_vector, angle) applied in order."""
    r = pb.bone.matrix_local.to_quaternion()
    qw = Quaternion((1, 0, 0, 0))
    for axis, angle in rotations:
        qw = Quaternion(axis, angle) @ qw
    return r.inverted() @ qw @ r


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    arm.location = (0, 0, 0)
    arm.rotation_euler = (0, 0, 0)
    arm.scale = (1, 1, 1)


def create_loop_action(arm, name, num_frames, pose_fn, frame_step=2):
    """Create a looping action of `num_frames` intervals at FPS.

    Keys frames 1..num_frames+1 with identical first/last pose.
    pose_fn(t) where t in [0,1) sets pose + arm.location for that phase.
    """
    if arm.animation_data is None:
        arm.animation_data_create()
    action = bpy.data.actions.new(name=name)
    action.use_fake_user = True
    arm.animation_data.action = action
    reset_pose(arm)

    frames = list(range(1, num_frames + 1, frame_step))
    if frames[-1] != num_frames + 1:
        frames.append(num_frames + 1)

    for f in frames:
        t = ((f - 1) % num_frames) / float(num_frames)
        reset_pose(arm)
        pose_fn(t)
        # Key all animated bones (and armature location) at every sample.
        for pb in arm.pose.bones:
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
        arm.keyframe_insert(data_path="location", frame=f)

    # Set nice interpolation on all curves.
    try:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
    except Exception:
        pass
    try:
        action.use_frame_range = True
        action.frame_start = 1
        action.frame_end = num_frames + 1
    except Exception:
        pass
    return action


def build_actions(arm):
    pbs = arm.pose.bones
    actions = {}

    def set_rot(bone, rotations):
        pbs[bone].rotation_quaternion = compose_local_q(pbs[bone], rotations)

    # ---- idle: gentle breathing + sway ----
    def idle_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.006 * math.sin(w)
        set_rot("chest", [((0, 1, 0), 0.025 * math.sin(w)), ((1, 0, 0), 0.015 * math.sin(w))])
        set_rot("head", [((0, 0, 1), 0.05 * math.sin(w)), ((0, 1, 0), 0.025 * math.sin(w + 0.6))])
        set_rot("upper_arm_L", [((1, 0, 0), 0.04 * math.sin(w))])
        set_rot("upper_arm_R", [((1, 0, 0), -0.04 * math.sin(w))])
        set_rot("spine", [((1, 0, 0), 0.012 * math.sin(w))])

    actions["idle"] = create_loop_action(arm, "idle", 60, idle_pose, frame_step=4)

    # ---- walk: 1.0 s cycle, in-place, legs/arms opposite ----
    def walk_pose(t):
        w = 2.0 * math.pi * t
        swing = 0.58
        arm.location.z = 0.018 * abs(math.sin(w))
        # legs
        for side, phase in (("L", 0.0), ("R", math.pi)):
            s = math.sin(w + phase)
            set_rot(f"upper_leg_{side}", [((1, 0, 0), s * swing)])
            # knee bends when leg is moving backward/up
            knee = max(0.0, -math.sin(w + phase + 0.55)) * 0.75
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -knee)])
            set_rot(f"foot_{side}", [((1, 0, 0), -s * 0.20)])
        # arms opposite to legs
        set_rot("upper_arm_L", [((1, 0, 0), -math.sin(w) * 0.42), ((0, 1, 0), 0.05)])
        set_rot("upper_arm_R", [((1, 0, 0), math.sin(w) * 0.42), ((0, 1, 0), -0.05)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.28 + 0.15 * max(0.0, -math.sin(w)))])
        set_rot("lower_arm_R", [((1, 0, 0), 0.28 + 0.15 * max(0.0, math.sin(w)))])
        set_rot("spine", [((0, 0, 1), math.sin(w) * 0.06), ((1, 0, 0), 0.04)])
        set_rot("chest", [((0, 0, 1), -math.sin(w) * 0.06)])
        set_rot("head", [((1, 0, 0), -0.03), ((0, 1, 0), math.sin(w) * 0.035)])

    actions["walk"] = create_loop_action(arm, "walk", 30, walk_pose, frame_step=2)

    # ---- run: 0.8 s cycle ----
    def run_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.035 * abs(math.sin(w))
        for side, phase in (("L", 0.0), ("R", math.pi)):
            s = math.sin(w + phase)
            set_rot(f"upper_leg_{side}", [((1, 0, 0), s * 0.85)])
            knee = max(0.0, -math.sin(w + phase + 0.35)) * 1.15
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -knee)])
            set_rot(f"foot_{side}", [((1, 0, 0), -s * 0.30)])
        set_rot("upper_arm_L", [((1, 0, 0), -math.sin(w) * 0.75), ((0, 1, 0), 0.10)])
        set_rot("upper_arm_R", [((1, 0, 0), math.sin(w) * 0.75), ((0, 1, 0), -0.10)])
        set_rot("lower_arm_L", [((1, 0, 0), 1.05 + 0.2 * max(0.0, -math.sin(w)))])
        set_rot("lower_arm_R", [((1, 0, 0), 1.05 + 0.2 * max(0.0, math.sin(w)))])
        set_rot("spine", [((1, 0, 0), 0.16), ((0, 0, 1), math.sin(w) * 0.08)])
        set_rot("chest", [((1, 0, 0), 0.08), ((0, 0, 1), -math.sin(w) * 0.08)])
        set_rot("head", [((1, 0, 0), -0.10), ((0, 1, 0), math.sin(w) * 0.04)])

    actions["run"] = create_loop_action(arm, "run", 24, run_pose, frame_step=2)

    # ---- wave: right arm raised, hand waving; 1.5 s loop ----
    def wave_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.010 * math.sin(w * 2.0)
        # Right arm: raise sideways/up around global Y, bend elbow, wave hand.
        set_rot("upper_arm_R", [
            ((0, 1, 0), -1.72 + 0.08 * math.sin(w * 2.0)),
            ((1, 0, 0), 0.18),
        ])
        set_rot("lower_arm_R", [
            ((0, 1, 0), -1.10 + 0.32 * math.sin(w * 2.0)),
            ((1, 0, 0), 0.15),
        ])
        set_rot("hand_R", [((0, 1, 0), 0.35 * math.sin(w * 2.0 + 0.4))])
        set_rot("upper_arm_L", [((1, 0, 0), 0.08), ((0, 1, 0), 0.12)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.25)])
        set_rot("head", [((0, 0, 1), -0.10 + 0.05 * math.sin(w)), ((0, 1, 0), 0.08)])
        set_rot("spine", [((0, 0, 1), 0.05 * math.sin(w))])
        set_rot("chest", [((0, 0, 1), 0.05 * math.sin(w))])

    actions["wave"] = create_loop_action(arm, "wave", 45, wave_pose, frame_step=3)

    # ---- point / present: right arm extended forward-right, subtle loop ----
    def point_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.006 * math.sin(w * 2.0)
        set_rot("upper_arm_R", [
            ((1, 0, 0), 1.15),
            ((0, 1, 0), -0.55 + 0.06 * math.sin(w * 2.0)),
        ])
        set_rot("lower_arm_R", [((1, 0, 0), 0.10 + 0.06 * math.sin(w * 2.0))])
        set_rot("hand_R", [((1, 0, 0), -0.10)])
        set_rot("upper_arm_L", [((1, 0, 0), 0.10), ((0, 1, 0), 0.14)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.35)])
        set_rot("head", [((0, 0, 1), -0.14), ((1, 0, 0), 0.05)])
        set_rot("spine", [((0, 0, 1), -0.06)])
        set_rot("chest", [((0, 0, 1), -0.06)])

    actions["point"] = create_loop_action(arm, "point", 60, point_pose, frame_step=4)

    # ---- cheer: both arms up, bouncy ----
    def cheer_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.045 * abs(math.sin(w * 2.0))
        up = 0.12 * math.sin(w * 2.0)
        set_rot("upper_arm_L", [((0, 1, 0), 2.25 + up), ((1, 0, 0), 0.10)])
        set_rot("upper_arm_R", [((0, 1, 0), -2.25 - up), ((1, 0, 0), 0.10)])
        set_rot("lower_arm_L", [((0, 1, 0), 0.30 + 0.15 * math.sin(w * 2.0))])
        set_rot("lower_arm_R", [((0, 1, 0), -0.30 - 0.15 * math.sin(w * 2.0))])
        set_rot("spine", [((1, 0, 0), -0.06)])
        set_rot("head", [((1, 0, 0), -0.08), ((0, 0, 1), 0.06 * math.sin(w))])
        # little leg bounce
        for side in ("L", "R"):
            set_rot(f"upper_leg_{side}", [((1, 0, 0), 0.10 * math.sin(w * 2.0))])
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -0.20 * abs(math.sin(w * 2.0)))])

    actions["cheer"] = create_loop_action(arm, "cheer", 36, cheer_pose, frame_step=3)

    # ---- dance: groovy loop for general use ----
    def dance_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.025 * abs(math.sin(w * 2.0))
        set_rot("spine", [((0, 0, 1), 0.18 * math.sin(w)), ((0, 1, 0), 0.06 * math.sin(w * 2.0))])
        set_rot("chest", [((0, 0, 1), -0.12 * math.sin(w))])
        set_rot("head", [((0, 1, 0), 0.12 * math.sin(w + 0.5)), ((0, 0, 1), -0.10 * math.sin(w))])
        # alternating arm pumps
        a = 0.65 * math.sin(w)
        set_rot("upper_arm_L", [((0, 1, 0), 0.35 + max(0.0, a)), ((1, 0, 0), 0.35 * a)])
        set_rot("upper_arm_R", [((0, 1, 0), -0.35 + min(0.0, a)), ((1, 0, 0), 0.35 * a)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.70 + 0.35 * max(0.0, a)), ((0, 1, 0), 0.30)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.70 + 0.35 * max(0.0, -a)), ((0, 1, 0), -0.30)])
        for side, sign in (("L", 1.0), ("R", -1.0)):
            set_rot(f"upper_leg_{side}", [((1, 0, 0), 0.22 * sign * math.sin(w)), ((0, 1, 0), 0.08 * sign)])
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -0.22 * max(0.0, sign * math.sin(w)))])

    actions["dance"] = create_loop_action(arm, "dance", 60, dance_pose, frame_step=3)

    # ---- walk_bouncy: cheerful exaggerated walk, 1.2 s loop ----
    def walk_bouncy_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.010 + 0.050 * abs(math.sin(w))
        for side, phase in (("L", 0.0), ("R", math.pi)):
            s = math.sin(w + phase)
            set_rot(f"upper_leg_{side}", [((1, 0, 0), s * 0.72)])
            knee = max(0.0, -math.sin(w + phase + 0.55)) * 1.05
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -knee)])
            set_rot(f"foot_{side}", [((1, 0, 0), -s * 0.26)])
        set_rot("upper_arm_L", [((1, 0, 0), -math.sin(w) * 0.68), ((0, 1, 0), 0.12)])
        set_rot("upper_arm_R", [((1, 0, 0), math.sin(w) * 0.68), ((0, 1, 0), -0.12)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.75 + 0.25 * max(0.0, -math.sin(w)))])
        set_rot("lower_arm_R", [((1, 0, 0), 0.75 + 0.25 * max(0.0, math.sin(w)))])
        set_rot("spine", [((0, 0, 1), math.sin(w) * 0.11), ((1, 0, 0), 0.05)])
        set_rot("chest", [((0, 0, 1), -math.sin(w) * 0.10)])
        set_rot("head", [((0, 1, 0), math.sin(w * 2.0) * 0.06),
                         ((0, 0, 1), math.sin(w) * 0.05)])

    actions["walk_bouncy"] = create_loop_action(arm, "walk_bouncy", 36, walk_bouncy_pose, frame_step=2)

    # ---- walk_march: high-knee parade walk, 32 frames ----
    def walk_march_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.024 * abs(math.sin(w))
        for side, phase in (("L", 0.0), ("R", math.pi)):
            s = math.sin(w + phase)
            lift = max(0.0, s)
            back = max(0.0, -s)
            set_rot(f"upper_leg_{side}", [((1, 0, 0), 0.95 * lift - 0.28 * back)])
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -1.15 * lift - 0.15 * back)])
            set_rot(f"foot_{side}", [((1, 0, 0), 0.25 * lift)])
        set_rot("upper_arm_L", [((1, 0, 0), -math.sin(w) * 0.55), ((0, 1, 0), 0.08)])
        set_rot("upper_arm_R", [((1, 0, 0), math.sin(w) * 0.55), ((0, 1, 0), -0.08)])
        set_rot("lower_arm_L", [((1, 0, 0), 1.15 + 0.20 * max(0.0, -math.sin(w)))])
        set_rot("lower_arm_R", [((1, 0, 0), 1.15 + 0.20 * max(0.0, math.sin(w)))])
        set_rot("spine", [((1, 0, 0), -0.03), ((0, 0, 1), math.sin(w) * 0.05)])
        set_rot("head", [((1, 0, 0), -0.04), ((0, 1, 0), math.sin(w * 2.0) * 0.03)])

    actions["walk_march"] = create_loop_action(arm, "walk_march", 32, walk_march_pose, frame_step=2)

    # ---- present: open-hand presentation/CTA gesture, 2 s loop ----
    def present_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.008 * math.sin(w)
        set_rot("upper_arm_L", [((0, 1, 0), 1.18 + 0.07 * math.sin(w)), ((1, 0, 0), 0.28)])
        set_rot("lower_arm_L", [((0, 1, 0), 0.22 + 0.10 * math.sin(w)), ((1, 0, 0), 0.20)])
        set_rot("hand_L", [((0, 1, 0), 0.16 * math.sin(w + 0.4))])
        set_rot("upper_arm_R", [((0, 1, 0), -0.28), ((1, 0, 0), 0.22)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.58)])
        set_rot("spine", [((0, 0, 1), 0.06 + 0.03 * math.sin(w)), ((1, 0, 0), -0.03)])
        set_rot("chest", [((0, 0, 1), 0.05 + 0.02 * math.sin(w))])
        set_rot("head", [((0, 0, 1), 0.14 + 0.05 * math.sin(w)), ((0, 1, 0), -0.05)])

    actions["present"] = create_loop_action(arm, "present", 60, present_pose, frame_step=3)

    # ---- nod: agreement nod, 0.8 s loop ----
    def nod_pose(t):
        dip = 0.5 - 0.5 * math.cos(2.0 * math.pi * t)
        arm.location.z = -0.006 * dip
        set_rot("neck", [((1, 0, 0), -0.10 * dip)])
        set_rot("head", [((1, 0, 0), -0.28 * dip)])
        set_rot("chest", [((1, 0, 0), -0.025 * dip)])
        set_rot("upper_arm_L", [((1, 0, 0), 0.05 * dip)])
        set_rot("upper_arm_R", [((1, 0, 0), 0.05 * dip)])

    actions["nod"] = create_loop_action(arm, "nod", 24, nod_pose, frame_step=2)

    # ---- jump: crouch, airborne cheer, land, 1.2 s loop ----
    def jump_pose(t):
        if t < 0.18:
            c = math.sin(math.pi * (t / 0.18))
            air = land = 0.0
        elif t < 0.82:
            u = (t - 0.18) / 0.64
            air = math.sin(math.pi * u)
            c = land = 0.0
        else:
            land = math.sin(math.pi * ((t - 0.82) / 0.18))
            c = air = 0.0
        arm.location.z = 0.30 * air - 0.065 * c - 0.05 * land
        for side, sgn in (("L", 1.0), ("R", -1.0)):
            set_rot(f"upper_leg_{side}", [((1, 0, 0), 0.45 * c + 0.42 * air + 0.25 * land)])
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -0.85 * c - 0.80 * air - 0.50 * land)])
            set_rot(f"foot_{side}", [((1, 0, 0), -0.20 * air)])
            set_rot(f"upper_arm_{side}", [
                ((0, 1, 0), sgn * 1.85 * air),
                ((1, 0, 0), -0.45 * c + 0.10 * air + 0.25 * land),
            ])
            set_rot(f"lower_arm_{side}", [((1, 0, 0), 0.25 + 0.20 * air)])
        set_rot("chest", [((1, 0, 0), 0.10 * air - 0.06 * c)])
        set_rot("head", [((1, 0, 0), -0.10 * air + 0.04 * c)])

    actions["jump"] = create_loop_action(arm, "jump", 36, jump_pose, frame_step=2)

    # ---- idle_happy: bouncy upbeat idle, 2 s loop ----
    def idle_happy_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.012 * abs(math.sin(w))
        set_rot("spine", [((0, 0, 1), 0.06 * math.sin(w)), ((1, 0, 0), -0.02)])
        set_rot("chest", [((0, 0, 1), -0.05 * math.sin(w)), ((1, 0, 0), -0.02)])
        set_rot("head", [((0, 1, 0), 0.09 * math.sin(w + 0.5)), ((0, 0, 1), -0.05 * math.sin(w))])
        set_rot("upper_arm_L", [((1, 0, 0), 0.06 * math.sin(w)), ((0, 1, 0), 0.10)])
        set_rot("upper_arm_R", [((1, 0, 0), -0.06 * math.sin(w)), ((0, 1, 0), -0.10)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.30 + 0.10 * math.sin(w))])
        set_rot("lower_arm_R", [((1, 0, 0), 0.30 - 0.10 * math.sin(w))])
        for side in ("L", "R"):
            set_rot(f"upper_leg_{side}", [((1, 0, 0), 0.05 * abs(math.sin(w)))])
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -0.10 * abs(math.sin(w)))])

    actions["idle_happy"] = create_loop_action(arm, "idle_happy", 60, idle_happy_pose, frame_step=4)

    # ---- idle_bored: slouched idle with an occasional toe tap, 3 s loop ----
    def idle_bored_pose(t):
        w = 2.0 * math.pi * t
        breath = math.sin(w)
        tap = max(0.0, math.sin(w * 3.0)) ** 8
        arm.location.z = 0.004 * breath
        set_rot("spine", [((1, 0, 0), -0.07 + 0.015 * breath), ((0, 1, 0), 0.03 * math.sin(w * 0.5))])
        set_rot("chest", [((1, 0, 0), -0.06)])
        set_rot("neck", [((1, 0, 0), -0.05)])
        set_rot("head", [((1, 0, 0), -0.12 + 0.03 * math.sin(w * 2.0)),
                         ((0, 1, 0), 0.07 * math.sin(w))])
        set_rot("upper_arm_L", [((1, 0, 0), 0.10), ((0, 1, 0), 0.05)])
        set_rot("upper_arm_R", [((1, 0, 0), 0.10), ((0, 1, 0), -0.05)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.18)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.18)])
        set_rot("upper_leg_R", [((1, 0, 0), 0.10 * tap)])
        set_rot("lower_leg_R", [((1, 0, 0), -0.20 * tap)])
        set_rot("foot_R", [((1, 0, 0), 0.32 * tap)])

    actions["idle_bored"] = create_loop_action(arm, "idle_bored", 90, idle_bored_pose, frame_step=3)

    # ---- talk: conversational one-hand gestures for voice-over, 1.6 s loop ----
    def talk_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.005 * math.sin(w * 2.0)
        set_rot("spine", [((0, 0, 1), 0.05 * math.sin(w))])
        set_rot("chest", [((0, 0, 1), -0.04 * math.sin(w))])
        set_rot("neck", [((1, 0, 0), -0.03 + 0.03 * math.sin(w * 2.0))])
        set_rot("head", [((1, 0, 0), -0.06 + 0.06 * math.sin(w * 2.0 + 0.4)),
                         ((0, 1, 0), 0.06 * math.sin(w)),
                         ((0, 0, 1), 0.07 * math.sin(w))])
        set_rot("upper_arm_R", [((1, 0, 0), 0.62 + 0.14 * math.sin(w * 2.0)),
                                ((0, 1, 0), -0.18 + 0.08 * math.sin(w))])
        set_rot("lower_arm_R", [((1, 0, 0), 0.95 + 0.22 * math.sin(w * 2.0 + 0.6)),
                                ((0, 0, 1), -0.18)])
        set_rot("hand_R", [((0, 1, 0), 0.20 * math.sin(w * 2.0 + 0.2))])
        set_rot("upper_arm_L", [((1, 0, 0), 0.10), ((0, 1, 0), 0.10)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.35)])

    actions["talk"] = create_loop_action(arm, "talk", 48, talk_pose, frame_step=2)

    # ---- talk_explain: two-hand open explanation gestures, 2.4 s loop ----
    def talk_explain_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.006 * math.sin(w * 2.0)
        set_rot("spine", [((0, 0, 1), 0.05 * math.sin(w)), ((1, 0, 0), -0.02)])
        set_rot("chest", [((0, 0, 1), -0.04 * math.sin(w))])
        set_rot("head", [((1, 0, 0), -0.04 + 0.05 * math.sin(w * 3.0)),
                         ((0, 1, 0), 0.05 * math.sin(w * 2.0)),
                         ((0, 0, 1), 0.06 * math.sin(w))])
        set_rot("upper_arm_L", [((1, 0, 0), 0.55 + 0.10 * math.sin(w * 2.0)),
                                ((0, 1, 0), 0.22 + 0.08 * math.sin(w))])
        set_rot("upper_arm_R", [((1, 0, 0), 0.55 - 0.10 * math.sin(w * 2.0)),
                                ((0, 1, 0), -0.22 - 0.08 * math.sin(w))])
        set_rot("lower_arm_L", [((1, 0, 0), 0.95 + 0.22 * math.sin(w * 2.0 + 0.4)),
                                ((0, 1, 0), 0.10)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.95 - 0.22 * math.sin(w * 2.0 + 0.4)),
                                ((0, 1, 0), -0.10)])
        set_rot("hand_L", [((0, 1, 0), 0.18 * math.sin(w * 2.0))])
        set_rot("hand_R", [((0, 1, 0), -0.18 * math.sin(w * 2.0))])

    actions["talk_explain"] = create_loop_action(arm, "talk_explain", 72, talk_explain_pose, frame_step=3)

    # ---- listen: attentive lean with head tilt + soft nods, 2 s loop ----
    def listen_pose(t):
        w = 2.0 * math.pi * t
        nod = max(0.0, math.sin(w * 2.0)) ** 3
        arm.location.z = 0.004 * math.sin(w)
        set_rot("spine", [((1, 0, 0), -0.05), ((0, 0, 1), 0.025 * math.sin(w))])
        set_rot("chest", [((1, 0, 0), -0.03)])
        set_rot("neck", [((1, 0, 0), -0.03 - 0.04 * nod)])
        set_rot("head", [((0, 1, 0), 0.10 + 0.04 * math.sin(w)),
                         ((0, 0, 1), 0.07 * math.sin(w)),
                         ((1, 0, 0), -0.02 - 0.10 * nod)])
        set_rot("upper_arm_L", [((1, 0, 0), -0.08), ((0, 1, 0), 0.06)])
        set_rot("upper_arm_R", [((1, 0, 0), -0.08), ((0, 1, 0), -0.06)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.22)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.22)])

    actions["listen"] = create_loop_action(arm, "listen", 60, listen_pose, frame_step=3)

    # ---- wave_big: energetic wave with bounce and torso sway, 1.6 s loop ----
    def wave_big_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.018 * abs(math.sin(w * 2.0))
        set_rot("upper_arm_R", [((0, 1, 0), -1.80 + 0.18 * math.sin(w * 2.0)),
                                ((1, 0, 0), 0.15)])
        set_rot("lower_arm_R", [((0, 1, 0), -0.95 + 0.42 * math.sin(w * 2.0 + 0.3)),
                                ((1, 0, 0), 0.10)])
        set_rot("hand_R", [((0, 1, 0), 0.35 * math.sin(w * 2.0 + 0.8))])
        set_rot("upper_arm_L", [((0, 1, 0), 0.28), ((1, 0, 0), 0.10)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.45)])
        set_rot("spine", [((0, 0, 1), 0.08 * math.sin(w)), ((1, 0, 0), 0.02)])
        set_rot("head", [((0, 0, 1), -0.08 + 0.06 * math.sin(w)),
                         ((0, 1, 0), 0.07)])
        for side in ("L", "R"):
            set_rot(f"upper_leg_{side}", [((1, 0, 0), 0.06 * abs(math.sin(w * 2.0)))])
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -0.12 * abs(math.sin(w * 2.0)))])

    actions["wave_big"] = create_loop_action(arm, "wave_big", 48, wave_big_pose, frame_step=2)

    # ---- bow: polite forward bow with arms hanging, 1.6 s loop ----
    def bow_pose(t):
        w = 2.0 * math.pi * t
        dip = 0.5 - 0.5 * math.cos(w)
        arm.location.z = -0.02 * dip
        set_rot("spine", [((1, 0, 0), -0.52 * dip)])
        set_rot("chest", [((1, 0, 0), -0.22 * dip)])
        set_rot("neck", [((1, 0, 0), -0.08 * dip)])
        set_rot("head", [((1, 0, 0), 0.16 * dip)])
        set_rot("upper_arm_L", [((1, 0, 0), 0.56 * dip), ((0, 1, 0), 0.06)])
        set_rot("upper_arm_R", [((1, 0, 0), 0.56 * dip), ((0, 1, 0), -0.06)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.10)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.10)])

    actions["bow"] = create_loop_action(arm, "bow", 48, bow_pose, frame_step=2)

    # ---- shrug: shoulders up, palms open, head tilt, 1.2 s loop ----
    def shrug_pose(t):
        w = 2.0 * math.pi * t
        dip = 0.5 - 0.5 * math.cos(w)
        arm.location.z = 0.010 * dip
        set_rot("shoulder_L", [((0, 1, 0), 0.20 * dip)])
        set_rot("shoulder_R", [((0, 1, 0), -0.20 * dip)])
        set_rot("upper_arm_L", [((1, 0, 0), 0.22 * dip), ((0, 1, 0), 0.18 * dip)])
        set_rot("upper_arm_R", [((1, 0, 0), 0.22 * dip), ((0, 1, 0), -0.18 * dip)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.72 * dip), ((0, 1, 0), 0.15 * dip)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.72 * dip), ((0, 1, 0), -0.15 * dip)])
        set_rot("head", [((0, 1, 0), 0.10 * dip), ((1, 0, 0), 0.03 * dip)])
        set_rot("chest", [((1, 0, 0), 0.03 * dip)])

    actions["shrug"] = create_loop_action(arm, "shrug", 36, shrug_pose, frame_step=2)

    # ---- clap: hands come together in front of chest twice, 1 s loop ----
    def clap_pose(t):
        w = 2.0 * math.pi * t
        q = 0.5 - 0.5 * math.cos(2.0 * w)   # 0 -> 1 -> 0 -> 1 -> 0
        arm.location.z = 0.008 * q
        set_rot("spine", [((1, 0, 0), -0.03)])
        set_rot("chest", [((1, 0, 0), -0.02)])
        set_rot("head", [((1, 0, 0), -0.05 + 0.03 * q), ((0, 1, 0), 0.04 * math.sin(w))])
        set_rot("upper_arm_L", [((1, 0, 0), 0.62 + 0.06 * q), ((0, 1, 0), -0.14)])
        set_rot("upper_arm_R", [((1, 0, 0), 0.62 + 0.06 * q), ((0, 1, 0), 0.14)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.72), ((0, 0, 1), 0.30 + 0.38 * q)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.72), ((0, 0, 1), -0.30 - 0.38 * q)])
        set_rot("hand_L", [((1, 0, 0), -0.15 * q)])
        set_rot("hand_R", [((1, 0, 0), -0.15 * q)])

    actions["clap"] = create_loop_action(arm, "clap", 30, clap_pose, frame_step=1)

    # ---- walk_sad: slow slumped walk, 1.2 s loop ----
    def walk_sad_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.006 * abs(math.sin(w))
        for side, phase in (("L", 0.0), ("R", math.pi)):
            s = math.sin(w + phase)
            set_rot(f"upper_leg_{side}", [((1, 0, 0), s * 0.38)])
            knee = max(0.0, -math.sin(w + phase + 0.55)) * 0.55
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -knee)])
            set_rot(f"foot_{side}", [((1, 0, 0), -s * 0.12)])
        set_rot("spine", [((1, 0, 0), -0.18), ((0, 0, 1), math.sin(w) * 0.03)])
        set_rot("chest", [((1, 0, 0), -0.10)])
        set_rot("head", [((1, 0, 0), -0.16), ((0, 1, 0), math.sin(w) * 0.03)])
        set_rot("upper_arm_L", [((1, 0, 0), -math.sin(w) * 0.18 + 0.06), ((0, 1, 0), 0.04)])
        set_rot("upper_arm_R", [((1, 0, 0), math.sin(w) * 0.18 + 0.06), ((0, 1, 0), -0.04)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.20)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.20)])

    actions["walk_sad"] = create_loop_action(arm, "walk_sad", 36, walk_sad_pose, frame_step=2)

    # ---- sprint: fast forward-leaning run, 0.67 s loop ----
    def sprint_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.045 * abs(math.sin(w))
        for side, phase in (("L", 0.0), ("R", math.pi)):
            s = math.sin(w + phase)
            set_rot(f"upper_leg_{side}", [((1, 0, 0), s * 1.05)])
            knee = max(0.0, -math.sin(w + phase + 0.35)) * 1.35
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -knee)])
            set_rot(f"foot_{side}", [((1, 0, 0), -s * 0.35)])
        set_rot("upper_arm_L", [((1, 0, 0), -math.sin(w) * 0.95), ((0, 1, 0), 0.12)])
        set_rot("upper_arm_R", [((1, 0, 0), math.sin(w) * 0.95), ((0, 1, 0), -0.12)])
        set_rot("lower_arm_L", [((1, 0, 0), 1.35 + 0.25 * max(0.0, -math.sin(w)))])
        set_rot("lower_arm_R", [((1, 0, 0), 1.35 + 0.25 * max(0.0, math.sin(w)))])
        set_rot("spine", [((1, 0, 0), -0.26), ((0, 0, 1), math.sin(w) * 0.10)])
        set_rot("chest", [((1, 0, 0), -0.10), ((0, 0, 1), -math.sin(w) * 0.10)])
        set_rot("head", [((1, 0, 0), 0.16), ((0, 1, 0), math.sin(w) * 0.04)])

    actions["sprint"] = create_loop_action(arm, "sprint", 20, sprint_pose, frame_step=1)

    # ---- point_down: point at a product below/right, 1.6 s loop ----
    def point_down_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.006 * math.sin(w)
        set_rot("upper_arm_R", [((1, 0, 0), 0.52 + 0.05 * math.sin(w)),
                                ((0, 1, 0), -0.34)])
        set_rot("lower_arm_R", [((1, 0, 0), 0.08)])
        set_rot("hand_R", [((1, 0, 0), -0.25)])
        set_rot("upper_arm_L", [((1, 0, 0), 0.12), ((0, 1, 0), 0.15)])
        set_rot("lower_arm_L", [((1, 0, 0), 0.50)])
        set_rot("spine", [((0, 0, 1), -0.06), ((1, 0, 0), -0.06)])
        set_rot("chest", [((0, 0, 1), -0.06), ((1, 0, 0), -0.04)])
        set_rot("neck", [((1, 0, 0), -0.08)])
        set_rot("head", [((0, 0, 1), -0.20 + 0.04 * math.sin(w)),
                         ((1, 0, 0), -0.16)])

    actions["point_down"] = create_loop_action(arm, "point_down", 48, point_down_pose, frame_step=3)

    # ---- dance_party: both arms waving overhead + hip sway, 2 s loop ----
    def dance_party_pose(t):
        w = 2.0 * math.pi * t
        arm.location.z = 0.035 * abs(math.sin(w * 2.0))
        set_rot("spine", [((0, 0, 1), 0.22 * math.sin(w)),
                          ((0, 1, 0), 0.10 * math.sin(w * 2.0))])
        set_rot("chest", [((0, 0, 1), -0.16 * math.sin(w)),
                          ((0, 1, 0), -0.05 * math.sin(w * 2.0))])
        set_rot("head", [((0, 0, 1), -0.12 * math.sin(w)),
                         ((0, 1, 0), 0.10 * math.sin(w + 0.5)),
                         ((1, 0, 0), -0.04)])
        sway = 0.20 * math.sin(w * 2.0)
        set_rot("upper_arm_L", [((0, 1, 0), 2.05 + sway), ((1, 0, 0), 0.15)])
        set_rot("upper_arm_R", [((0, 1, 0), -2.05 + sway), ((1, 0, 0), 0.15)])
        set_rot("lower_arm_L", [((0, 1, 0), 0.28 + 0.22 * math.sin(w * 2.0 + 0.5)),
                                ((1, 0, 0), 0.15)])
        set_rot("lower_arm_R", [((0, 1, 0), -0.28 + 0.22 * math.sin(w * 2.0 + 0.5)),
                                ((1, 0, 0), 0.15)])
        for side, phase in (("L", 0.0), ("R", math.pi)):
            s = math.sin(w + phase)
            set_rot(f"upper_leg_{side}", [((1, 0, 0), 0.18 * s), ((0, 1, 0), 0.06 * math.sin(w))])
            set_rot(f"lower_leg_{side}", [((1, 0, 0), -0.35 * max(0.0, s))])

    actions["dance_party"] = create_loop_action(arm, "dance_party", 60, dance_party_pose, frame_step=2)

    # Leave idle as active action at rest frame 1.
    reset_pose(arm)
    arm.animation_data.action = actions["idle"]
    bpy.context.scene.frame_set(1)
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 61
    return actions


# ----------------------------------------------------------------------------
# 7. Face expression helper (also called in preview / tests)
# ----------------------------------------------------------------------------

EXPRESSIONS = {
    "neutral":   {"smile": 0.0, "frown": 0.0, "open": 0.0, "brow_up": 0.0, "brow_down": 0.0, "angry": 0.0, "sad": 0.0, "blink_L": 0.0, "blink_R": 0.0},
    "smile":     {"smile": 1.0, "frown": 0.0, "open": 0.0, "brow_up": 0.25, "brow_down": 0.0, "angry": 0.0, "sad": 0.0, "blink_L": 0.0, "blink_R": 0.0},
    "happy":     {"smile": 1.0, "frown": 0.0, "open": 0.65, "brow_up": 0.6, "brow_down": 0.0, "angry": 0.0, "sad": 0.0, "blink_L": 0.0, "blink_R": 0.0},
    "wink":      {"smile": 1.0, "frown": 0.0, "open": 0.0, "brow_up": 0.3, "brow_down": 0.0, "angry": 0.0, "sad": 0.0, "blink_L": 0.0, "blink_R": 1.0},
    "surprised": {"smile": 0.0, "frown": 0.0, "open": 1.0, "brow_up": 1.0, "brow_down": 0.0, "angry": 0.0, "sad": 0.0, "blink_L": 0.0, "blink_R": 0.0},
    "angry":     {"smile": 0.0, "frown": 1.0, "open": 0.0, "brow_up": 0.0, "brow_down": 0.6, "angry": 1.0, "sad": 0.0, "blink_L": 0.0, "blink_R": 0.0},
    "sad":       {"smile": 0.0, "frown": 1.0, "open": 0.0, "brow_up": 0.0, "brow_down": 0.0, "angry": 0.0, "sad": 1.0, "blink_L": 0.4, "blink_R": 0.4},
    "blink":     {"smile": 0.0, "frown": 0.0, "open": 0.0, "brow_up": 0.0, "brow_down": 0.0, "angry": 0.0, "sad": 0.0, "blink_L": 1.0, "blink_R": 1.0},
}


def apply_expression(expression="smile", overrides=None):
    data = dict(EXPRESSIONS.get(expression, EXPRESSIONS["neutral"]))
    if overrides:
        data.update(overrides)
    mouth = bpy.data.objects.get("PixelMouth")
    if mouth and mouth.data.shape_keys:
        kb = mouth.data.shape_keys.key_blocks
        for key in ("smile", "frown", "open"):
            if key in kb:
                kb[key].value = float(data.get(key, 0.0))
    for side in ("L", "R"):
        eye = bpy.data.objects.get(f"MioEye_{side}")
        if eye and eye.data.shape_keys:
            kb = eye.data.shape_keys.key_blocks
            if "blink" in kb:
                kb["blink"].value = float(data.get(f"blink_{side}", 0.0))
        brow = bpy.data.objects.get(f"MioBrow_{side}")
        if brow and brow.data.shape_keys:
            kb = brow.data.shape_keys.key_blocks
            for src, dst in (
                ("brow_up", "up"), ("brow_down", "down"),
                ("angry", "angry"), ("sad", "sad"),
            ):
                if dst in kb:
                    kb[dst].value = float(data.get(src, 0.0))
    bpy.context.view_layer.update()


# ----------------------------------------------------------------------------
# 8. Export GLB
# ----------------------------------------------------------------------------

def export_glb(arm, out_path):
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    reset_pose(arm)
    # Ensure idle action is active so exporter picks up armature cleanly.
    if arm.animation_data and "idle" in bpy.data.actions:
        arm.animation_data.action = bpy.data.actions.get("idle")
    bpy.context.scene.frame_set(1)

    # Select all character objects (armature + meshes), exclude preview stuff.
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.select_set(True)
    bpy.context.view_layer.objects.active = arm

    kwargs = dict(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_texcoords=False,
        export_normals=True,
        export_materials="EXPORT",
        export_skins=True,
        export_morph=True,
        export_morph_normal=True,
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_frame_range=False,
        export_force_sampling=True,
        export_nla_strips=False,
        export_optimize_animation_size=False,
    )
    # Blender 4.2 may not know every kwarg; filter to supported ones.
    try:
        props = bpy.ops.export_scene.gltf.get_rna_type().properties
        supported = {p.identifier for p in props}
        kwargs = {k: v for k, v in kwargs.items() if k in supported}
    except Exception:
        pass
    bpy.ops.export_scene.gltf(**kwargs)
    print(f"Exported GLB: {out_path} ({os.path.getsize(out_path)} bytes)")


# ----------------------------------------------------------------------------
# 9. Optional preview render (Cycles CPU, small, no GL context needed)
# ----------------------------------------------------------------------------

def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_preview(preview_dir, arm):
    if not preview_dir:
        return
    os.makedirs(preview_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 40
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.adaptive_min_samples = 16
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 0
    scene.cycles.transparent_max_bounces = 2
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        scene.cycles.denoising_prefilter = "FAST"
    except Exception as exc:
        print("Denoiser setup warning:", exc)
    scene.render.use_persistent_data = True
    scene.render.resolution_x = 960
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    # Linear colors were authored from sRGB hex; Standard shows them truthfully.
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    # World
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.040, 0.050, 0.090, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    # Ground + lights
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "PreviewGround"
    gmat = make_material("PreviewGroundMat", (0.075, 0.090, 0.140, 1.0), 0.9)
    ground.data.materials.append(gmat)

    def area(name, loc, energy, color, size, target=(0, 0, 1.0)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.active_object
        l.name = name
        l.data.energy = energy
        l.data.color = color
        l.data.shape = "DISK"
        l.data.size = size
        look_at(l, target)
        return l

    area("PreviewKey", (2.2, 3.0, 3.0), 230, (1.0, 0.88, 0.74), 2.5)
    area("PreviewFill", (-2.6, 2.2, 1.6), 95, (0.68, 0.86, 1.0), 3.0)
    area("PreviewRim", (-0.6, -2.6, 2.6), 190, (1.0, 0.62, 0.36), 2.0)

    bpy.ops.object.camera_add(location=(1.25, 3.25, 1.25))
    cam = bpy.context.active_object
    cam.name = "PreviewCam"
    cam.data.lens = 55
    look_at(cam, (0.0, 0.0, 0.92))
    scene.camera = cam

    def render_to(name, expr="smile", pose_action=None, frame=1):
        apply_expression(expr)
        if pose_action and arm.animation_data:
            arm.animation_data.action = bpy.data.actions.get(pose_action)
            scene.frame_set(frame)
        scene.render.filepath = os.path.join(preview_dir, name)
        bpy.ops.render.render(write_still=True)
        print("Preview rendered:", scene.render.filepath)

    render_to("preview.png", "smile", "idle", 1)

    # Face close-ups: smile, wink, angry, surprised (brows/mouth/eye keys)
    cam.location = (0.30, 1.78, 1.48)
    cam.data.lens = 70
    look_at(cam, (0.0, 0.0, 1.44))
    render_to("preview_face.png", "happy", "idle", 1)
    render_to("preview_wink.png", "wink", "idle", 1)
    render_to("preview_angry.png", "angry", "idle", 1)
    render_to("preview_surprised.png", "surprised", "idle", 1)

    # Walk, wave, present, talk and jump poses (rig / weight checks)
    cam.location = (1.45, 3.05, 1.15)
    cam.data.lens = 55
    look_at(cam, (0.0, 0.0, 0.90))
    render_to("preview_walk.png", "happy", "walk", 8)
    render_to("preview_wave.png", "smile", "wave", 12)
    render_to("preview_present.png", "smile", "present", 16)
    render_to("preview_talk.png", "happy", "talk", 12)
    render_to("preview_jump.png", "happy", "jump", 18)

    # Restore
    apply_expression("smile")
    arm.animation_data.action = bpy.data.actions.get("idle")
    scene.frame_set(1)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main():
    args = parse_args()
    reset_scene()
    body = import_and_normalize(args.source, args.decimate_ratio)
    head = analyze_landmarks(body)
    assign_body_materials(body)
    arm = build_armature(head)
    assign_body_weights(body, arm)
    face = create_face_and_accessories(body, arm, head)
    actions = build_actions(arm)
    apply_expression("smile")
    export_glb(arm, args.out_glb)

    # Export a small metadata bundle next to the GLB for manifest generation.
    meta = {
        "height_m": TARGET_HEIGHT,
        "fps": FPS,
        "bones": BONE_NAMES,
        "actions": {k: {"frames": int(v.frame_range[1] - v.frame_range[0]), "fps": FPS} for k, v in actions.items()},
        "expressions": sorted(EXPRESSIONS.keys()),
        "objects": {
            "body": body.name,
            "mouth": face["mouth"].name if face["mouth"] else None,
            "eye_L": face["eye_L"].name if face["eye_L"] else None,
            "eye_R": face["eye_R"].name if face["eye_R"] else None,
            "brow_L": face["brow_L"].name if face["brow_L"] else None,
            "brow_R": face["brow_R"].name if face["brow_R"] else None,
        },
        "verts": len(body.data.vertices),
        "tris": sum(max(1, len(p.vertices) - 2) for p in body.data.polygons),
    }
    meta_path = os.path.splitext(args.out_glb)[0] + "_meta.json"
    with open(meta_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    print("Metadata written:", meta_path)

    if not args.no_preview:
        render_preview(args.preview_dir, arm)


if __name__ == "__main__":
    main()
