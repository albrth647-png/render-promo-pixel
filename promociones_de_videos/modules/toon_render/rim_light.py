# rim_light.py
# Rim light setup using Hamr's MToon rim parameters
# Source: hrabanazviking/Hamr (MToonConfig.rim_lighting_mix, rim_color, rim_fresnel_power)
# All heavy work runs in GitHub Actions

import sys
import os

HAMR_PATH = os.environ.get("HAMR_PATH", "/tmp/assets/hamr/src")
if HAMR_PATH not in sys.path:
    sys.path.insert(0, HAMR_PATH)

import bpy
import math
import config


def setup_rim_light(character_obj, mtoon_config=None, intensity=None, color=None, fresnel_power=None):
    """Set up rim light using Hamr's MToon rim parameters.
    
    Uses MToonConfig.rim_lighting_mix, rim_color, rim_fresnel_power from Hamr.
    
    Args:
        character_obj: Character object
        mtoon_config: MToonConfig from Hamr (optional)
        intensity: Override rim intensity
        color: Override rim color
        fresnel_power: Override fresnel power
    
    Returns:
        light: Rim light object
    """
    if mtoon_config is not None:
        if intensity is None:
            intensity = getattr(mtoon_config, "rim_lighting_mix", 0.3)
        if color is None:
            color = getattr(mtoon_config, "rim_color", (1.0, 0.9, 0.8))
        if fresnel_power is None:
            fresnel_power = getattr(mtoon_config, "rim_fresnel_power", 2.0)
    
    if intensity is None:
        intensity = 0.3
    if color is None:
        color = (1.0, 0.9, 0.8)
    if fresnel_power is None:
        fresnel_power = 2.0
    
    # Create rim light
    bpy.ops.object.light_add(type="AREA", location=(0, -3, 2))
    rim_light = bpy.context.active_object
    rim_light.name = "RimLightAccent"
    rim_light.data.energy = min(500.0, intensity * 100)
    rim_light.data.color = color[:3]
    rim_light.data.size = 2.0
    rim_light.rotation_euler = (math.radians(45), 0, 0)
    
    return rim_light
