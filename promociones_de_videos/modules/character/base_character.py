# base_character.py
# Creates the base character skeleton with armature and proportions
# Sources: mint.gg (Cel Shaded Anime Girl) + Vuena (22-bone rig)
# All heavy work runs in GitHub Actions (Blender CPU render)

import bpy
import bmesh
import math
from mathutils import Vector, Euler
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


def create_body_mesh(armature_obj):
    """Create the body mesh (torso, arms, legs) and bind to armature.
    
    Returns the body mesh object.
    """
    # Create body mesh using bmesh
    mesh = bpy.data.meshes.new("PixelBody")
    body_obj = bpy.data.objects.new("PixelBody", mesh)
    bpy.context.collection.objects.link(body_obj)
    
    bm = bmesh.new()
    
    # Torso (cylinder-like)
    # Using simple approach: create vertices for torso
    torso_verts = []
    torso_radius = 0.25
    torso_height = 0.7  # from 0.1 to 0.8
    segments = 12
    
    for i in range(segments):
        angle = (i / segments) * 2 * math.pi
        for z in [0.1, 0.8]:
            x = torso_radius * math.cos(angle)
            y = torso_radius * math.sin(angle)
            torso_verts.append(bm.verts.new((x, y, z)))
    
    # Create faces for torso
    for i in range(segments):
        next_i = (i + 1) % segments
        v0 = i * 2
        v1 = next_i * 2
        v2 = next_i * 2 + 1
        v3 = i * 2 + 1
        bm.faces.new([torso_verts[v0], torso_verts[v1], torso_verts[v2], torso_verts[v3]])
    
    # Arms (cylinders)
    for side, x_sign in [("L", -1), ("R", 1)]:
        arm_verts = []
        arm_radius = 0.08
        arm_segments = 8
        # Upper arm from shoulder to elbow
        for i in range(arm_segments):
            angle = (i / arm_segments) * 2 * math.pi
            for t in [0.0, 1.0]:
                z = 0.85 - t * 0.1
                x = 0.25 * x_sign + arm_radius * math.cos(angle) * x_sign
                y = arm_radius * math.sin(angle)
                arm_verts.append(bm.verts.new((x, y, z)))
        for i in range(arm_segments):
            next_i = (i + 1) % arm_segments
            v0 = i * 2
            v1 = next_i * 2
            v2 = next_i * 2 + 1
            v3 = i * 2 + 1
            bm.faces.new([arm_verts[v0], arm_verts[v1], arm_verts[v2], arm_verts[v3]])
    
    # Legs (cylinders)
    for side, x_sign in [("L", -1), ("R", 1)]:
        leg_verts = []
        leg_radius = 0.1
        leg_segments = 8
        for i in range(leg_segments):
            angle = (i / leg_segments) * 2 * math.pi
            for t in [0.0, 1.0]:
                z = 0.05 - t * 0.5
                x = 0.1 * x_sign + leg_radius * math.cos(angle) * x_sign
                y = leg_radius * math.sin(angle)
                leg_verts.append(bm.verts.new((x, y, z)))
        for i in range(leg_segments):
            next_i = (i + 1) % leg_segments
            v0 = i * 2
            v1 = next_i * 2
            v2 = next_i * 2 + 1
            v3 = i * 2 + 1
            bm.faces.new([leg_verts[v0], leg_verts[v1], leg_verts[v2], leg_verts[v3]])
    
    bm.to_mesh(mesh)
    bm.free()
    
    # Parent to armature
    body_obj.parent = armature_obj
    body_obj.vertex_groups.new(name="root")
    
    return body_obj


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


def create_base_character(include_body=True):
    """Create the base character armature (and optional legacy body mesh).

    Args:
        include_body: If False, skip the crude PixelBody mesh so the separate
            torso/arms/legs meshes are the only body (no duplicate).

    Returns:
        tuple: (armature_obj, body_obj or None)
    """
    _clear_scene()
    armature_obj = create_armature()
    body_obj = create_body_mesh(armature_obj) if include_body else None

    # Scale to configured height
    scale_factor = config.PIXEL_HEIGHT / 1.5  # 1.5 is our base height
    armature_obj.scale = (scale_factor, scale_factor, scale_factor)
    if body_obj is not None:
        body_obj.scale = (scale_factor, scale_factor, scale_factor)

    return armature_obj, body_obj
