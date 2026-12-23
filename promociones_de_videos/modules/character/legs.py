# legs.py
# Creates character legs and feet
# Source: Vuena (22-bone rig leg structure)
# All heavy work runs in GitHub Actions

import bpy
import math
import config
from .base_character import parent_to_bone


def create_legs(armature_obj):
    """Create Píxel's legs and feet.
    
    Returns:
        dict: {left_upper, left_lower, left_foot, right_upper, right_lower, right_foot}
    """
    leg_radius = 0.09
    
    legs = {}
    for side, x_sign in [("L", -1), ("R", 1)]:
        # Upper leg (thigh)
        bpy.ops.mesh.primitive_cylinder_add(
            radius=leg_radius,
            depth=0.5,
            location=(0.1 * x_sign, 0, -0.2)
        )
        upper = bpy.context.active_object
        upper.name = f"PixelUpperLeg_{side}"
        parent_to_bone(upper, armature_obj, f"upper_leg_{side}")
        legs[f"{side.lower()}_upper"] = upper
        
        # Lower leg (shin)
        bpy.ops.mesh.primitive_cylinder_add(
            radius=leg_radius * 0.85,
            depth=0.45,
            location=(0.1 * x_sign, 0, -0.675)
        )
        lower = bpy.context.active_object
        lower.name = f"PixelLowerLeg_{side}"
        parent_to_bone(lower, armature_obj, f"lower_leg_{side}")
        legs[f"{side.lower()}_lower"] = lower
        
        # Foot
        bpy.ops.mesh.primitive_cube_add(
            size=0.15,
            location=(0.1 * x_sign, 0.08, -0.92)
        )
        foot = bpy.context.active_object
        foot.name = f"PixelFoot_{side}"
        foot.scale = (0.8, 1.5, 0.4)
        parent_to_bone(foot, armature_obj, f"foot_{side}")
        legs[f"{side.lower()}_foot"] = foot
    
    return legs
