# sun.py
# Sun light configuration
# Source: starryark (sun params)
# All heavy work runs in GitHub Actions

import bpy
import math
import config


def create_sun(elevation=None, intensity=None, color=None):
    """Create and configure sun light.
    
    Args:
        elevation: Sun elevation in degrees (default from config)
        intensity: Sun intensity (default from config)
        color: Sun color (default from config)
    
    Returns:
        sun: Sun light object
    """
    if elevation is None:
        elevation = config.SUN_ELEVATION
    if intensity is None:
        intensity = config.SUN_INTENSITY
    if color is None:
        color = config.SUN_COLOR
    
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))
    sun = bpy.context.active_object
    sun.name = "Sun"
    sun.data.energy = intensity
    sun.data.color = color[:3]
    sun.data.angle = math.radians(2)  # sun angular size
    sun.rotation_euler = (
        math.radians(90 - elevation),
        0,
        math.radians(30)
    )
    
    return sun
