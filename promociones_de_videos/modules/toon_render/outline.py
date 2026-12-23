# outline.py
# Outline setup using Hamr's MToon outline parameters
# Source: hrabanazviking/Hamr (MToonConfig.outline_width, outline_color)
# All heavy work runs in GitHub Actions

import sys
import os

HAMR_PATH = os.environ.get("HAMR_PATH", "/tmp/assets/hamr/src")
if HAMR_PATH not in sys.path:
    sys.path.insert(0, HAMR_PATH)

import bpy
import config


def setup_outline(obj, mtoon_config=None, width=None, color=None):
    """Set up outline on object using Hamr's MToon outline params.
    
    Uses MToonConfig.outline_width and outline_color from Hamr.
    
    Args:
        obj: Blender object
        mtoon_config: MToonConfig from Hamr (optional)
        width: Override outline width
        color: Override outline color
    
    Returns:
        modifier: Solidify modifier for outline
    """
    if mtoon_config is not None:
        if width is None:
            width = mtoon_config.outline_width
        if color is None:
            color = mtoon_config.outline_color
    
    if width is None:
        width = 0.03
    if color is None:
        color = config.PIXEL_COLOR_OUTLINE[:3]
    
    # Add solidify modifier for outline
    mod = obj.modifiers.new(name="Outline", type="SOLIDIFY")
    mod.thickness = width
    mod.offset = 1.0
    mod.use_even_offset = True
    mod.use_quality_normals = True
    
    # Outline material: Emission so it stays flat/dark (no lighting).
    outline_mat = bpy.data.materials.new(name=f"Outline_{obj.name}")
    outline_mat.use_nodes = True
    onodes = outline_mat.node_tree.nodes
    olinks = outline_mat.node_tree.links
    for node in list(onodes):
        onodes.remove(node)
    emission = onodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (*color, 1.0)
    emission.inputs["Strength"].default_value = 1.0
    out = onodes.new("ShaderNodeOutputMaterial")
    olinks.new(emission.outputs["Emission"], out.inputs["Surface"])
    
    obj.data.materials.append(outline_mat)
    mod.material_offset = len(obj.data.materials) - 1
    
    return mod
