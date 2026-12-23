# pack_loader.py
# Load committed CC0 3D packs (GLB/FBX) into the Blender scene.
# Packs live in promociones_de_videos/assets/packs/ (no network at render time).
# All heavy work runs in GitHub Actions.

import json
import math
import os
import sys

import bpy

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROMO_DIR = os.path.dirname(os.path.dirname(_HERE))
if _PROMO_DIR not in sys.path:
    sys.path.insert(0, _PROMO_DIR)

import config

MANIFEST_PATH = os.path.join(config.PACKS_DIR, "manifest.json")


def load_manifest():
    """Read the pack manifest JSON."""
    with open(MANIFEST_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def get_pack(pack_id):
    """Return the manifest entry for a pack id."""
    data = load_manifest()
    for entry in data.get("packs", []):
        if entry.get("id") == pack_id:
            return entry
    raise KeyError(f"Pack not found in manifest: {pack_id}")


def _clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in list(bpy.data.meshes):
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in list(bpy.data.armatures):
        if block.users == 0:
            bpy.data.armatures.remove(block)


def _world_bounds(objects):
    """Return (min_z, max_z) of the meshes in world space."""
    from mathutils import Vector
    bpy.context.view_layer.update()
    minz = float("inf")
    maxz = float("-inf")
    for obj in objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            w = obj.matrix_world @ Vector(corner)
            minz = min(minz, w.z)
            maxz = max(maxz, w.z)
    return minz, maxz


def _toonize_material(mat):
    """Return a new cel-shaded material that keeps the source texture/color."""
    base = (0.8, 0.8, 0.8, 1.0)
    image = None
    if mat.use_nodes and mat.node_tree:
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            inp = bsdf.inputs.get("Base Color")
            if inp is not None:
                try:
                    base = tuple(inp.default_value)
                except Exception:
                    pass
                if inp.is_linked:
                    src = inp.links[0].from_node
                    if src.type == "TEX_IMAGE" and src.image is not None:
                        image = src.image

    new = bpy.data.materials.new(name=f"ToonPack_{mat.name}")
    new.use_nodes = True
    nodes = new.node_tree.nodes
    links = new.node_tree.links
    for node in list(nodes):
        nodes.remove(node)

    diffuse = nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.location = (-700, 0)
    if image is not None:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        tex.location = (-950, 0)
        links.new(tex.outputs["Color"], diffuse.inputs["Color"])
    else:
        diffuse.inputs["Color"].default_value = base if len(base) == 4 else (*base[:3], 1.0)

    s2rgb = nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (-500, 0)
    links.new(diffuse.outputs["BSDF"], s2rgb.inputs["Shader"])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-300, 0)
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])

    mix = nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MIX"
    mix.location = (-50, 0)
    if image is not None:
        mul = nodes.new("ShaderNodeMixRGB")
        mul.blend_type = "MULTIPLY"
        mul.location = (-300, -220)
        mul.inputs[0].default_value = 1.0
        mul.inputs[2].default_value = (0.45, 0.45, 0.45, 1.0)
        links.new(tex.outputs["Color"], mul.inputs[1])
        links.new(mul.outputs["Color"], mix.inputs[1])
        links.new(tex.outputs["Color"], mix.inputs[2])
    else:
        shade = tuple(c * 0.45 for c in base[:3])
        mix.inputs[1].default_value = (*shade, 1.0)
        mix.inputs[2].default_value = (*base[:3], 1.0)
    links.new(ramp.outputs["Color"], mix.inputs[0])

    emission = nodes.new("ShaderNodeEmission")
    emission.location = (180, 0)
    emission.inputs["Strength"].default_value = 1.0
    links.new(mix.outputs["Color"], emission.inputs["Color"])

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (380, 0)
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return new


def _find_action(clip):
    key = clip.lower()
    for action in bpy.data.actions:
        name = action.name.lower()
        if name == key or name.endswith("|" + key) or key in name:
            return action
    return None


def _loop_action(action):
    """Make the clip repeat over any frame range."""
    try:
        fcurves = list(action.fcurves)
    except AttributeError:
        fcurves = []
    for fc in fcurves:
        try:
            mod = fc.modifiers.new(type="CYCLES")
            mod.mode_before = "REPEAT"
            mod.mode_after = "REPEAT"
        except Exception:
            pass


def load_character_pack(pack_id="vuena_hero", target_height=None, yaw_deg=None, clip=None, apply_toon=True):
    """Import a rigged character pack and prepare it for render.

    Returns:
        dict: {armature, meshes, entry, clip, action, root}
    """
    entry = get_pack(pack_id)
    glb_path = os.path.join(config.PACKS_DIR, entry["path"])
    if not os.path.isfile(glb_path):
        raise FileNotFoundError(f"Pack file missing: {glb_path}")

    _clear_scene()

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    new_objects = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objects if o.type == "MESH"]
    armatures = [o for o in new_objects if o.type == "ARMATURE"]
    if not meshes:
        raise RuntimeError(f"Pack {pack_id} imported no meshes")
    if not armatures:
        raise RuntimeError(f"Pack {pack_id} imported no armature")
    total_verts = sum(len(o.data.vertices) for o in meshes)
    if total_verts <= 0:
        raise RuntimeError(f"Pack {pack_id} meshes have no vertices")

    armature = armatures[0]
    if target_height is None:
        target_height = float(entry.get("target_height_m", config.PIXEL_HEIGHT))
    if yaw_deg is None:
        yaw_deg = float(entry.get("yaw_deg", 0.0))
    if clip is None:
        clip = entry.get("clip", "walk")

    # Normalize height, yaw and feet position.
    minz, maxz = _world_bounds(meshes)
    height = maxz - minz
    if height <= 0:
        raise RuntimeError(f"Pack {pack_id} has invalid height: {height}")
    factor = target_height / height
    armature.scale = tuple(s * factor for s in armature.scale)
    armature.rotation_euler[2] += math.radians(yaw_deg)
    bpy.context.view_layer.update()
    minz, _ = _world_bounds(meshes)
    armature.location.z -= minz
    bpy.context.view_layer.update()

    # Toon shading (keeps the pack's palette texture).
    if apply_toon:
        for obj in meshes:
            for i in range(len(obj.data.materials)):
                mat = obj.data.materials[i]
                if mat is None:
                    continue
                obj.data.materials[i] = _toonize_material(mat)

    # Assign the looping clip action.
    action = _find_action(clip)
    if action is not None:
        if armature.animation_data is None:
            armature.animation_data_create()
        armature.animation_data.action = action
        _loop_action(action)

    # Root empty for forward motion (keeps the pack action clean).
    root = bpy.data.objects.new("PackRoot", None)
    bpy.context.collection.objects.link(root)
    armature.parent = root
    armature.matrix_parent_inverse = root.matrix_world.inverted()

    print(
        f"Pack loaded: {pack_id} | meshes={len(meshes)} armature={armature.name} "
        f"verts={total_verts} clip={action.name if action else None}"
    )
    return {
        "armature": armature,
        "meshes": meshes,
        "entry": entry,
        "clip": clip,
        "action": action,
        "root": root,
    }


def setup_pack_walk(armature, start_frame=1, end_frame=None, root=None):
    """Move the character root +Y over time (walk-in-place clip becomes a walk)."""
    if end_frame is None:
        end_frame = config.TOTAL_FRAMES
    fps = config.VIDEO_FPS
    if root is None:
        root = armature.parent
    mover = root if root is not None else armature
    cam = bpy.context.scene.camera
    cam_offset_y = cam.location.y - mover.location.y if cam is not None else None
    start_y = mover.location.y
    start_x = mover.location.x
    start_z = mover.location.z
    step = max(1, int(fps / 4))
    for frame in range(start_frame, end_frame + 1, step):
        t = (frame - 1) / fps
        mover.location = (start_x, start_y + config.WALK_SPEED * t, start_z)
        mover.keyframe_insert(data_path="location", frame=frame)
        if cam is not None and cam_offset_y is not None:
            cam.location.y = start_y + config.WALK_SPEED * t + cam_offset_y
            cam.keyframe_insert(data_path="location", frame=frame)
    return mover
