# base_character.py
# Creates the base character skeleton with armature and proportions
# Sources: mint.gg (Cel Shaded Anime Girl) + Vuena (22-bone rig)
# All heavy work runs in GitHub Actions (Blender CPU render)

import bpy
import math
from mathutils import Vector
import config


def _clear_scene():
    """Remove all objects from the current scene."""
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    # Remove orphan data
    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in bpy.data.armatures:
        if block.users == 0:
            bpy.data.armatures.remove(block)


def create_armature(name="PixelArmature"):
    """Create the 22-bone armature for Píxel character.

    Bone hierarchy (from Vuena rig pattern):
    - root (hip)
      - spine
        - chest
          - neck
            - head
          - shoulder_L / shoulder_R
            - upper_arm_L / upper_arm_R
              - lower_arm_L / lower_arm_R
                - hand_L / hand_R
      - hip_L / hip_R
        - upper_leg_L / upper_leg_R
          - lower_leg_L / lower_leg_R
            - foot_L / foot_R
    """
    armature_data = bpy.data.armatures.new(name)
    armature_obj = bpy.data.objects.new(name, armature_data)
    bpy.context.collection.objects.link(armature_obj)
    bpy.context.view_layer.objects.active = armature_obj

    bpy.ops.object.mode_set(mode="EDIT")
    edit_bones = armature_data.edit_bones

    # Root bone (hip center)
    root = edit_bones.new("root")
    root.head = Vector((0, 0, 0))
    root.tail = Vector((0, 0, 0.1))

    # Spine
    spine = edit_bones.new("spine")
    spine.head = Vector((0, 0, 0.1))
    spine.tail = Vector((0, 0, 0.5))
    spine.parent = root

    chest = edit_bones.new("chest")
    chest.head = Vector((0, 0, 0.5))
    chest.tail = Vector((0, 0, 0.9))
    chest.parent = spine

    # Neck
    neck = edit_bones.new("neck")
    neck.head = Vector((0, 0, 0.9))
    neck.tail = Vector((0, 0, 1.1))
    neck.parent = chest

    # Head
    head = edit_bones.new("head")
    head.head = Vector((0, 0, 1.1))
    head.tail = Vector((0, 0, 1.5))
    head.parent = neck

    # Shoulders
    for side, x_sign in [("L", -1), ("R", 1)]:
        shoulder = edit_bones.new(f"shoulder_{side}")
        shoulder.head = Vector((0.1 * x_sign, 0, 0.85))
        shoulder.tail = Vector((0.25 * x_sign, 0, 0.85))
        shoulder.parent = chest

        upper_arm = edit_bones.new(f"upper_arm_{side}")
        upper_arm.head = Vector((0.25 * x_sign, 0, 0.85))
        upper_arm.tail = Vector((0.55 * x_sign, 0, 0.8))
        upper_arm.parent = shoulder

        lower_arm = edit_bones.new(f"lower_arm_{side}")
        lower_arm.head = Vector((0.55 * x_sign, 0, 0.8))
        lower_arm.tail = Vector((0.85 * x_sign, 0, 0.75))
        lower_arm.parent = upper_arm

        hand = edit_bones.new(f"hand_{side}")
        hand.head = Vector((0.85 * x_sign, 0, 0.75))
        hand.tail = Vector((0.95 * x_sign, 0, 0.75))
        hand.parent = lower_arm

    # Hips and legs
    for side, x_sign in [("L", -1), ("R", 1)]:
        hip = edit_bones.new(f"hip_{side}")
        hip.head = Vector((0.1 * x_sign, 0, 0.05))
        hip.tail = Vector((0.1 * x_sign, 0, -0.1))
        hip.parent = root

        upper_leg = edit_bones.new(f"upper_leg_{side}")
        upper_leg.head = Vector((0.1 * x_sign, 0, 0.05))
        upper_leg.tail = Vector((0.1 * x_sign, 0, -0.45))
        upper_leg.parent = hip

        lower_leg = edit_bones.new(f"lower_leg_{side}")
        lower_leg.head = Vector((0.1 * x_sign, 0, -0.45))
        lower_leg.tail = Vector((0.1 * x_sign, 0, -0.9))
        lower_leg.parent = upper_leg

        foot = edit_bones.new(f"foot_{side}")
        foot.head = Vector((0.1 * x_sign, 0, -0.9))
        foot.tail = Vector((0.1 * x_sign, 0.15, -0.9))
        foot.parent = lower_leg

    bpy.ops.object.mode_set(mode="OBJECT")
    return armature_obj


def parent_to_bone(obj, armature_obj, bone_name):
    """Parent obj to a pose bone while keeping its current world transform.

    Setting parent_type='BONE' directly moves the child to the bone tail.
    Save the world matrix and restore it so the part stays where it was built.
    """
    world = obj.matrix_world.copy()
    obj.parent = armature_obj
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    bpy.context.view_layer.update()
    obj.matrix_world = world
    bpy.context.view_layer.update()
    return obj


def create_base_character():
    """Create the base character armature (scaled to config height).

    Returns:
        armature_obj: The armature object
    """
    _clear_scene()
    armature_obj = create_armature()

    # Scale to configured height
    scale_factor = config.PIXEL_HEIGHT / 1.5  # 1.5 is our base height
    armature_obj.scale = (scale_factor, scale_factor, scale_factor)

    return armature_obj
