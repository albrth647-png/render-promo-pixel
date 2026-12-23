# body.py
# Creates the character torso and neck
# Source: mint.gg (Cel Shaded Anime Girl body proportions)
# All heavy work runs in GitHub Actions

import bpy
import bmesh
import math
from mathutils import Vector
import config
from .base_character import parent_to_bone


def create_body(armature_obj):
    """Create Píxel's torso and neck mesh.
    
    Returns:
        dict: {torso, neck}
    """
    # Torso (slightly tapered cylinder)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.22,
        depth=0.6,
        location=(0, 0, 0.55)
    )
    torso = bpy.context.active_object
    torso.name = "PixelTorso"
    parent_to_bone(torso, armature_obj, "chest")
    
    # Scale top to be narrower (shoulders)
    bpy.ops.object.mode_set(mode="EDIT")
    # Select top vertices and scale
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    
    # Neck
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.08,
        depth=0.2,
        location=(0, 0, 0.95)
    )
    neck = bpy.context.active_object
    neck.name = "PixelNeck"
    parent_to_bone(neck, armature_obj, "neck")
    
    return {
        "torso": torso,
        "neck": neck,
    }
