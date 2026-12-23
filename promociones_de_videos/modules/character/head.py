# head.py
# Creates the character head: sphere, eyes, nose, mouth, ears
# Source: mint.gg (Cel Shaded Anime Girl head mesh)
# All heavy work runs in GitHub Actions

import bpy
import bmesh
import math
from mathutils import Vector
import config
from .base_character import parent_to_bone


def create_head(armature_obj, parent_bone="head"):
    """Create Píxel's head: large sphere with eyes, nose, mouth, ears.
    
    Args:
        armature_obj: The armature object to parent to
        parent_bone: Name of the bone to parent head to
    
    Returns:
        dict: {head, left_eye, right_eye, nose, mouth, left_ear, right_ear}
    """
    head_radius = config.PIXEL_HEAD_RADIUS
    
    # Create head sphere
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=head_radius,
        segments=32,
        ring_count=16,
        location=(0, 0, 1.3)
    )
    head = bpy.context.active_object
    head.name = "PixelHead"
    
    # Parent to armature (keep world position)
    parent_to_bone(head, armature_obj, parent_bone)
    
    # Create eyes (two spheres)
    eye_radius = head_radius * 0.12
    eye_offset_x = head_radius * 0.25
    eye_offset_z = head_radius * 0.15
    eye_offset_y = head_radius * 0.85  # front of head
    
    eyes = []
    for side, x_sign in [("L", -1), ("R", 1)]:
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=eye_radius,
            segments=16,
            ring_count=8,
            location=(eye_offset_x * x_sign, eye_offset_y, 1.3 + eye_offset_z)
        )
        eye = bpy.context.active_object
        eye.name = f"PixelEye_{side}"
        parent_to_bone(eye, armature_obj, parent_bone)
        eyes.append(eye)
    
    # Create nose (small cone)
    bpy.ops.mesh.primitive_cone_add(
        radius1=head_radius * 0.06,
        radius2=0,
        depth=head_radius * 0.15,
        location=(0, head_radius * 0.9, 1.3 - head_radius * 0.1)
    )
    nose = bpy.context.active_object
    nose.name = "PixelNose"
    # Rotate nose to point forward, then parent
    nose.rotation_euler = (math.pi / 2, 0, 0)
    parent_to_bone(nose, armature_obj, parent_bone)
    
    # Create mouth (torus segment, simplified as small cylinder)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=head_radius * 0.15,
        depth=head_radius * 0.03,
        location=(0, head_radius * 0.85, 1.3 - head_radius * 0.35)
    )
    mouth = bpy.context.active_object
    mouth.name = "PixelMouth"
    mouth.scale = (1.0, 0.3, 1.0)
    parent_to_bone(mouth, armature_obj, parent_bone)
    
    # Create ears (two small spheres)
    ears = []
    for side, x_sign in [("L", -1), ("R", 1)]:
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=head_radius * 0.15,
            segments=12,
            ring_count=6,
            location=(head_radius * 0.9 * x_sign, 0, 1.3)
        )
        ear = bpy.context.active_object
        ear.name = f"PixelEar_{side}"
        parent_to_bone(ear, armature_obj, parent_bone)
        ears.append(ear)
    
    return {
        "head": head,
        "left_eye": eyes[0],
        "right_eye": eyes[1],
        "nose": nose,
        "mouth": mouth,
        "left_ear": ears[0],
        "right_ear": ears[1],
    }
