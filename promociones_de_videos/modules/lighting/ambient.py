# ambient.py
# Ambient fill light configuration
# Source: starryark (ambient params)
# All heavy work runs in GitHub Actions

import bpy
import config


def setup_ambient(energy=0.5, color=(0.8, 0.7, 0.6)):
    """Set up ambient fill light.
    
    Args:
        energy: Light energy
        color: Light color (RGB)
    
    Returns:
        ambient: Area light object
    """
    bpy.ops.object.light_add(type="AREA", location=(0, 0, 5))
    ambient = bpy.context.active_object
    ambient.name = "AmbientFill"
    ambient.data.energy = energy
    ambient.data.color = color
    ambient.data.size = 10.0
    
    return ambient
