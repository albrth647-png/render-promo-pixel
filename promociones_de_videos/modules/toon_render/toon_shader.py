# toon_shader.py
# MToon cel-shading shader for Píxel
# Source: hrabanazviking/Hamr (MToonConfig, create_mtoon_preset, validate_mtoon_config)
# The MToon module is pure Python (no bpy) — import directly from cloned repo
# All heavy work runs in GitHub Actions

import sys
import os

# Add Hamr to path (cloned in GitHub Actions)
HAMR_PATH = os.environ.get("HAMR_PATH", "/tmp/assets/hamr/src")
if HAMR_PATH not in sys.path:
    sys.path.insert(0, HAMR_PATH)

try:
    from hamr.materials.mtoon import (
        MToonConfig,
        create_mtoon_preset,
        validate_mtoon_config,
        mtoon_config_to_vrm_properties,
        list_mtoon_presets,
    )
except ImportError:
    # hamr/__init__.py imports optional deps (pydantic, rich, yaml).
    # mtoon.py itself is pure Python, so load the file directly.
    import importlib.util
    _mtoon_path = os.path.join(HAMR_PATH, "hamr", "materials", "mtoon.py")
    if not os.path.exists(_mtoon_path):
        raise ImportError(f"Hamr mtoon.py not found at {_mtoon_path}")
    _spec = importlib.util.spec_from_file_location("hamr_mtoon_direct", _mtoon_path)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = _mod
    _spec.loader.exec_module(_mod)
    MToonConfig = _mod.MToonConfig
    create_mtoon_preset = _mod.create_mtoon_preset
    validate_mtoon_config = _mod.validate_mtoon_config
    mtoon_config_to_vrm_properties = _mod.mtoon_config_to_vrm_properties
    list_mtoon_presets = _mod.list_mtoon_presets

import bpy
import config


def create_pixel_toon_config():
    """Create MToon config for Píxel using Hamr's anime_skin preset with overrides.
    
    Uses Hamr's create_mtoon_preset with overrides for Píxel's colors.
    Validates the config before returning.
    
    Returns:
        MToonConfig: Validated MToon configuration for Píxel
    """
    pixel_config = create_mtoon_preset(
        "anime_skin",
        lit_color=config.PIXEL_COLOR_TEAL[:3],
        shade_color=(
            config.PIXEL_COLOR_TEAL[0] * 0.4,
            config.PIXEL_COLOR_TEAL[1] * 0.4,
            config.PIXEL_COLOR_TEAL[2] * 0.4,
        ),
        outline_width=0.03,
        outline_color=config.PIXEL_COLOR_OUTLINE[:3],
        rim_lighting_mix=0.3,
        rim_color=(1.0, 0.9, 0.8),
        rim_fresnel_power=2.0,
        lit_shade_toony=0.9,
    )
    
    issues = validate_mtoon_config(pixel_config)
    if issues:
        raise ValueError(f"MToon config invalid: {issues}")
    
    return pixel_config


def create_skin_toon_config():
    """Create MToon config for Píxel's skin using Hamr's anime_skin preset."""
    skin = create_mtoon_preset(
        "anime_skin",
        outline_width=0.03,
        outline_color=config.PIXEL_COLOR_OUTLINE[:3],
        rim_lighting_mix=0.3,
        rim_color=(1.0, 0.9, 0.8),
        rim_fresnel_power=2.0,
        lit_shade_toony=0.9,
    )
    issues = validate_mtoon_config(skin)
    if issues:
        raise ValueError(f"MToon skin config invalid: {issues}")
    return skin


def apply_toon_shader_to_object(obj, mtoon_config):
    """Apply MToon config to a Blender object.
    
    Uses Hamr's mtoon_config_to_vrm_properties to get the property dict,
    then applies it to the object's material.
    
    Args:
        obj: Blender object
        mtoon_config: MToonConfig from Hamr
    
    Returns:
        material: The created material
    """
    vrm_props = mtoon_config_to_vrm_properties(mtoon_config)
    
    mat = bpy.data.materials.new(name=f"Toon_{obj.name}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    
    for node in list(nodes):
        nodes.remove(node)
    
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs["Base Color"].default_value = (*mtoon_config.lit_color, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0 - mtoon_config.lit_shade_toony * 0.5
    bsdf.inputs["Metallic"].default_value = 0.0
    
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (300, 0)
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    
    obj["mtoon_vrm_props"] = vrm_props
    
    return mat
