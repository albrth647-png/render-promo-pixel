# hair.py
# Creates character hair
# Source: mint.gg (anime hair style)
# All heavy work runs in GitHub Actions

import bpy
import math
import config
from .base_character import parent_to_bone


def create_hair(head_obj, head_radius=None):
    """Create Píxel's hair (short anime style).
    
    Args:
        head_obj: Head mesh object
        head_radius: Radius of head (default from config)
    
    Returns:
        hair_obj: Hair mesh object
    """
    if head_radius is None:
        head_radius = config.PIXEL_HEAD_RADIUS
    
    # Create hair as a slightly larger sphere cap on top of head
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=head_radius * 1.05,
        segments=24,
        ring_count=12,
        location=(0, 0, 1.3)
    )
    hair = bpy.context.active_object
    hair.name = "PixelHair"
    
    # Scale to make it a cap (flatten bottom)
    hair.scale = (1.0, 1.0, 0.6)
    # Move up slightly
    hair.location.z += head_radius * 0.15
    # Parent to the same bone as head (keep world position)
    parent_to_bone(hair, head_obj.parent, head_obj.parent_bone)
    
    # Dark hair color
    hair_mat = bpy.data.materials.new(name="PixelHair")
    hair_mat.use_nodes = True
    bsdf = hair_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.05, 0.05, 0.08, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.9
    
    if hair.data.materials:
        hair.data.materials[0] = hair_mat
    else:
        hair.data.materials.append(hair_mat)
    
    return hair
