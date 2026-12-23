#!/usr/bin/env python3
"""render_promo.py — Orchestrator for Píxel promo video render.

Imports all modules and combines them to create the scene.
Each module uses code from the cloned repos (Hamr, starryark, cinematic-pipeline, TheFlatStory).

Usage (in Blender):
    blender --background --python render_promo.py -- --start-frame 1 --end-frame 900 --output-dir /tmp/output
"""

import sys
import os
import argparse
import bpy

# Parse command line args
argv = sys.argv
if "--" in argv:
    argv = argv[argv.index("--") + 1:]
else:
    argv = []

parser = argparse.ArgumentParser()
parser.add_argument("--start-frame", type=int, default=1)
parser.add_argument("--end-frame", type=int, default=900)
parser.add_argument("--output-dir", type=str, default="/tmp/render_output")
parser.add_argument("--hamr-path", type=str, default="/tmp/assets/hamr/src")
parser.add_argument("--starryark-path", type=str, default="/tmp/assets/starryark")
parser.add_argument("--cinematic-path", type=str, default="/tmp/assets/cinematic_pipeline/src")
parser.add_argument("--theflatstory-path", type=str, default="/tmp/assets/theflatstory/skills/theflatstory-3d-shorts/scripts")
parser.add_argument("--character-source", type=str, default="procedural", choices=["procedural", "pack"], help="Build the character in code or load a committed CC0 pack")
parser.add_argument("--pack-character", type=str, default="vuena_hero", help="Pack id from assets/packs/manifest.json")
parser.add_argument("--character-clip", type=str, default=None, help="Override the character pack clip/action (25 Mio clips: idle, idle_happy, idle_bored, walk, walk_bouncy, walk_march, walk_sad, run, sprint, jump, wave, wave_big, point, point_down, present, cheer, clap, dance, dance_party, bow, shrug, nod, listen, talk, talk_explain)")
parser.add_argument("--expression", type=str, default="smile", help="Facial expression for expressive packs (smile, happy, wink, surprised, angry, sad, blink, neutral)")
parser.add_argument("--scene-source", type=str, default="procedural", choices=["procedural", "pack"], help="Build the scene in code or load a committed CC0 scene pack")
parser.add_argument("--pack-scene", type=str, default="kayquer_street", help="Scene pack id from assets/packs/manifest.json")
args = parser.parse_args(argv)

# Set environment variables for modules
os.environ["HAMR_PATH"] = args.hamr_path
os.environ["STARRYARK_PATH"] = args.starryark_path
os.environ["CINEMATIC_PATH"] = args.cinematic_path
os.environ["THEFLATSTORY_PATH"] = args.theflatstory_path

# Add module path
MODULES_PATH = os.path.dirname(os.path.abspath(__file__))
if MODULES_PATH not in sys.path:
    sys.path.insert(0, MODULES_PATH)

# Add repo paths
for path in [args.hamr_path, args.starryark_path, args.cinematic_path, args.theflatstory_path]:
    if path not in sys.path:
        sys.path.insert(0, path)

import config

# Import modules (each imports from repos)
from modules.character.base_character import create_base_character
from modules.character.head import create_head
from modules.character.body import create_body
from modules.character.arms import create_arms
from modules.character.legs import create_legs
from modules.character.clothing_teal import apply_clothing
from modules.character.hair import create_hair
from modules.character.face_expressions import (
    setup_face_expressions,
    set_expression,
    apply_pack_expression,
)

from modules.toon_render.toon_shader import (
    create_pixel_toon_config,
    create_skin_toon_config,
    apply_toon_shader_to_object,
)
from modules.toon_render.materials import create_toon_materials
from modules.toon_render.outline import setup_outline
from modules.toon_render.rim_light import setup_rim_light
from modules.toon_render.shadows import setup_toon_shadows

from modules.scene.scene_street import create_street_scene
from modules.scene.ground import create_ground
from modules.scene.buildings import create_buildings
from modules.scene.props import create_props
from modules.scene.sky import create_sky
from modules.scene.vegetation import create_vegetation

from modules.lighting.lighting_sunset import setup_sunset_lighting
from modules.lighting.hdri import setup_hdri
from modules.lighting.fog import setup_fog

from modules.camera.camera_follow import setup_follow_camera
from modules.camera.framing import setup_framing
from modules.camera.fov import set_fov
from modules.camera.depth_of_field import setup_dof
from modules.camera.camera_shake import setup_camera_shake

from modules.animation.anim_walk import create_walk_animation, PHIAT_WALK_PARAMS
from modules.animation.anim_arms import animate_arms

from modules.rendering.render_config import configure_render

from modules.assets.pack_loader import load_character_pack, load_scene_pack, setup_pack_walk

from modules.utils.verify import verify_frames


def main():
    """Main render function."""
    print("=" * 60)
    print("Píxel Promo Video — Render Orchestrator")
    print(f"Frames: {args.start_frame} to {args.end_frame}")
    print(f"Output: {args.output_dir}")
    print("=" * 60)

    # 1. Create character (procedural in code, or committed CC0 pack)
    print("[1/9] Creating character...")
    if args.character_source == "pack":
        try:
            print(f"Loading character pack: {args.pack_character}")
            pack = load_character_pack(args.pack_character, clip=args.character_clip)
            armature = pack["armature"]
            pack_root = pack["root"]
            character_meshes = pack["meshes"]
            pixel_config = create_pixel_toon_config()
            if args.expression:
                apply_pack_expression(args.expression)
        except Exception as exc:
            print(f"WARNING: character pack failed ({exc}); falling back to procedural")
            args.character_source = "procedural"
    if args.character_source == "procedural":
        pack_root = None
        armature = create_base_character()
        head_parts = create_head(armature)
        body_parts = create_body(armature)
        arm_parts = create_arms(armature)
        leg_parts = create_legs(armature)
        hair = create_hair(head_parts["head"])
        face_keys = setup_face_expressions(
            head_parts["head"], head_parts["mouth"],
            eyes=[head_parts["left_eye"], head_parts["right_eye"]],
        )
        set_expression(head_parts["head"], head_parts["mouth"], "smile", 1.0)

        # 2. Apply clothing
        print("[2/9] Applying clothing...")
        materials = apply_clothing(body_parts["torso"], arm_parts, leg_parts)

        # 3. Apply toon shader (from Hamr)
        print("[3/9] Applying toon shader (Hamr MToon)...")
        pixel_config = create_pixel_toon_config()
        skin_config = create_skin_toon_config()
        apply_toon_shader_to_object(head_parts["head"], skin_config)
        apply_toon_shader_to_object(body_parts["torso"], pixel_config)

        # Thick toon outlines (Hamr outline params)
        for part in [head_parts["head"], body_parts["torso"]] + list(arm_parts.values()):
            setup_outline(part, pixel_config)
        character_meshes = [head_parts["head"], body_parts["torso"]] + list(arm_parts.values())

    # 4. Create scene (procedural in code, or committed CC0 scene pack)
    print("[4/9] Creating scene...")
    if args.scene_source == "pack":
        try:
            print(f"Loading CC0 scene pack: {args.pack_scene}")
            load_scene_pack(args.pack_scene)
            create_sky()
        except Exception as exc:
            print(f"WARNING: scene pack failed ({exc}); falling back to procedural")
            args.scene_source = "procedural"
    if args.scene_source == "procedural":
        street = create_street_scene()
        ground = create_ground()
        buildings = create_buildings()
        props = create_props()
        sky = create_sky()
        vegetation = create_vegetation()

        # Scene materials from starryark (asphalt road)
        toon_materials = create_toon_materials()
        if ground.get("ground") and ground["ground"].data.materials:
            ground["ground"].data.materials[0] = toon_materials["road"]

    # 5. Setup lighting (starryark + HDRI env + rim + shadows)
    print("[5/9] Setting up lighting (starryark)...")
    setup_hdri(strength=0.5)
    lights = setup_sunset_lighting()
    setup_rim_light(character_meshes[0], pixel_config)
    setup_toon_shadows(bpy.context.scene, pixel_config)
    setup_fog()

    # 6. Setup camera (cinematic-pipeline + FOV + DOF)
    print("[6/9] Setting up camera (cinematic-pipeline)...")
    camera = setup_follow_camera(armature)
    setup_framing(camera)
    set_fov(camera)
    setup_dof(camera, focus_object=armature)

    # 7. Animate (pack clip+root motion, or procedural walk)
    print("[7/9] Creating animation...")
    if args.character_source == "pack":
        setup_pack_walk(
            armature, start_frame=args.start_frame,
            end_frame=args.end_frame, root=pack_root,
        )
    else:
        walk_duration = PHIAT_WALK_PARAMS["natural"]["duration"]
        create_walk_animation(
            armature, style="natural",
            start_frame=args.start_frame, end_frame=args.end_frame,
        )
        animate_arms(
            armature,
            start_frame=args.start_frame, end_frame=args.end_frame,
            walk_duration=walk_duration,
        )
    setup_camera_shake(camera)

    # 8. Configure render (from cinematic-pipeline)
    print("[8/9] Configuring render...")
    configure_render(args.output_dir, args.start_frame, args.end_frame)
    bpy.context.scene.render.use_compositing = True

    # Render
    print("[9/9] Rendering frames...")
    bpy.ops.render.render(animation=True)

    # Verify
    print("Verifying frames...")
    result = verify_frames(
        args.output_dir,
        args.end_frame - args.start_frame + 1,
        start_frame=args.start_frame,
    )
    print(f"Verification: {'PASSED' if result['passed'] else 'FAILED'}")
    if not result["passed"]:
        print(f"Failed checks: {result['failed_checks']}")
        sys.exit(1)

    print("Render complete!")


if __name__ == "__main__":
    main()
