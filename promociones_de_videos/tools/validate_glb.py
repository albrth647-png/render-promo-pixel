#!/usr/bin/env python3
"""validate_glb.py — Pure-Python sanity checks for a character pack GLB.

Usage:
    python3 promociones_de_videos/tools/validate_glb.py path/to/character.glb
"""

import json
import struct
import sys


REQUIRED_BONES = {
    "root", "spine", "chest", "neck", "head",
    "shoulder_L", "upper_arm_L", "lower_arm_L", "hand_L",
    "shoulder_R", "upper_arm_R", "lower_arm_R", "hand_R",
    "hip_L", "upper_leg_L", "lower_leg_L", "foot_L",
    "hip_R", "upper_leg_R", "lower_leg_R", "foot_R",
}
REQUIRED_ANIMATIONS = {
    "idle", "idle_happy", "idle_bored",
    "walk", "walk_bouncy", "walk_march", "walk_sad",
    "run", "sprint", "jump",
    "wave", "wave_big", "point", "point_down", "present", "cheer", "clap",
    "dance", "dance_party", "bow", "shrug", "nod", "listen",
    "talk", "talk_explain",
}


def load_glb_json(path):
    with open(path, "rb") as fh:
        magic, version, length = struct.unpack("<III", fh.read(12))
        if magic != 0x46546C67:
            raise ValueError("Not a GLB file")
        chunk_len, chunk_type = struct.unpack("<II", fh.read(8))
        if chunk_type != 0x4E4F534A:
            raise ValueError("First GLB chunk is not JSON")
        return json.loads(fh.read(chunk_len))


def validate(path):
    js = load_glb_json(path)
    errors = []

    nodes = js.get("nodes", [])
    node_names = {n.get("name", "") for n in nodes}

    # 1. Skin / rig
    skins = js.get("skins", [])
    if not skins:
        errors.append("no skins (character not rigged)")
    joint_names = set()
    for skin in skins:
        for j in skin.get("joints", []):
            if 0 <= j < len(nodes):
                joint_names.add(nodes[j].get("name", ""))
    missing_bones = sorted(REQUIRED_BONES - joint_names)
    if missing_bones:
        errors.append(f"missing bones: {missing_bones}")

    # 2. Animations
    anim_names = {a.get("name", "") for a in js.get("animations", [])}
    missing_anims = sorted(REQUIRED_ANIMATIONS - anim_names)
    if missing_anims:
        errors.append(f"missing animations: {missing_anims} (found {sorted(anim_names)})")

    # 3. Morph targets (facial expressions)
    morph_meshes = []
    morph_target_names = []
    for mesh in js.get("meshes", []):
        targets = []
        for prim in mesh.get("primitives", []):
            targets.extend(prim.get("targets", []))
        if targets:
            morph_meshes.append(mesh.get("name", "?"))
            extras = mesh.get("extras", {}) or {}
            morph_target_names.extend(extras.get("targetNames", []))
    if not morph_meshes:
        errors.append("no morph targets / shape keys exported")

    # 4. Material count
    mats = js.get("materials", [])
    if len(mats) < 6:
        errors.append(f"expected >=6 materials, got {len(mats)}")

    # 5. Mesh presence
    if not js.get("meshes"):
        errors.append("no meshes")

    report = {
        "nodes": len(nodes),
        "meshes": len(js.get("meshes", [])),
        "materials": [m.get("name") for m in mats],
        "skins": len(skins),
        "joints": sorted(joint_names),
        "animations": sorted(anim_names),
        "morph_meshes": morph_meshes,
        "morph_targets": sorted(set(morph_target_names)),
        "has_face_objects": {
            "PixelMouth": "PixelMouth" in node_names,
            "MioEye_L": "MioEye_L" in node_names,
            "MioEye_R": "MioEye_R" in node_names,
            "MioBrow_L": "MioBrow_L" in node_names,
            "MioBrow_R": "MioBrow_R" in node_names,
        },
    }
    print(json.dumps(report, indent=2))

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    print("VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: validate_glb.py <path.glb>")
        sys.exit(2)
    sys.exit(validate(sys.argv[1]))
