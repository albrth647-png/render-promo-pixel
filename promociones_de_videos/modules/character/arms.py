# arms.py
# Creates character arms and hands
# Source: Vuena (22-bone rig arm structure)
# All heavy work runs in GitHub Actions

import bpy
import math
import config
from .base_character import parent_to_bone


def create_arms(armature_obj):
    """Create Píxel's arms and hands.
    
    Returns:
        dict: {left_upper, left_lower, left_hand, right_upper, right_lower, right_hand}
    """
    arm_radius = 0.07
    
    arms = {}
    for side, x_sign in [("L", -1), ("R", 1)]:
        # Upper arm
        bpy.ops.mesh.primitive_cylinder_add(
            radius=arm_radius,
            depth=0.3,
            location=(0.35 * x_sign, 0, 0.75)
        )
        upper = bpy.context.active_object
        upper.name = f"PixelUpperArm_{side}"
        parent_to_bone(upper, armature_obj, f"upper_arm_{side}")
        arms[f"{side.lower()}_upper"] = upper
        
        # Lower arm
        bpy.ops.mesh.primitive_cylinder_add(
            radius=arm_radius * 0.9,
            depth=0.3,
            location=(0.65 * x_sign, 0, 0.7)
        )
        lower = bpy.context.active_object
        lower.name = f"PixelLowerArm_{side}"
        parent_to_bone(lower, armature_obj, f"lower_arm_{side}")
        arms[f"{side.lower()}_lower"] = lower
        
        # Hand
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=0.06,
            segments=12,
            ring_count=6,
            location=(0.85 * x_sign, 0, 0.65)
        )
        hand = bpy.context.active_object
        hand.name = f"PixelHand_{side}"
        hand.scale = (1.2, 0.8, 0.6)
        parent_to_bone(hand, armature_obj, f"hand_{side}")
        arms[f"{side.lower()}_hand"] = hand
    
    return arms
