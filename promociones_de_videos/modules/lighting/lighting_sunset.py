# lighting_sunset.py
# Sunset lighting using starryark's lighting module
# Source: starryark/3d-assisted-illustration (ia/lighting.py: sun, sky_gradient, area)
# All heavy work runs in GitHub Actions

import sys
import os

STARRYARK_PATH = os.environ.get("STARRYARK_PATH", "/tmp/assets/starryark")
if STARRYARK_PATH not in sys.path:
    sys.path.insert(0, STARRYARK_PATH)

import bpy
import math
import config


def setup_sunset_lighting():
    """Set up sunset lighting using starryark's sun() and sky_gradient().
    
    Uses starryark's lighting module for sun by azimuth/elevation
    and procedural sky gradient.
    
    Returns:
        dict: {sun, sky, ambient, rim}
    """
    lights = {}
    
    try:
        from ia.lighting import sun, sky_gradient, area
        
        # Sun (starryark style: azimuth/elevation)
        sun_obj = sun(
            azimuth=30.0,  # degrees
            elevation=config.SUN_ELEVATION,
            energy=config.SUN_INTENSITY,
            color=config.SUN_COLOR[:3],
            angle_deg=2.0,
            name="Sun"
        )
        lights["sun"] = sun_obj
        
        # Sky gradient (starryark style: ground -> horizon -> zenith)
        sky = sky_gradient(
            horizon=config.SKY_COLOR_BOTTOM[:3],
            zenith=config.SKY_COLOR_TOP[:3],
            ground=(0.06, 0.055, 0.05),
            strength=0.8,
            name="Sky"
        )
        lights["sky"] = sky
        
        # Ambient fill (area light)
        ambient = area(
            name="AmbientFill",
            loc=(0, 0, 5),
            target=(0, 0, 0),
            energy=0.5,
            size=10.0,
            color=(0.8, 0.7, 0.6)
        )
        lights["ambient"] = ambient
        
        # Rim light (area light from behind)
        rim = area(
            name="RimLight",
            loc=(0, -5, 3),
            target=(0, 0, 1),
            energy=1.0,
            size=3.0,
            color=(1.0, 0.8, 0.6)
        )
        lights["rim"] = rim
        
    except ImportError:
        # Fallback: create lights manually
        lights = _create_fallback_lighting()
    
    return lights


def _create_fallback_lighting():
    """Fallback lighting if starryark not available."""
    lights = {}
    
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))
    sun = bpy.context.active_object
    sun.name = "Sun"
    sun.data.energy = config.SUN_INTENSITY
    sun.data.color = config.SUN_COLOR[:3]
    lights["sun"] = sun
    
    bpy.ops.object.light_add(type="AREA", location=(0, 0, 5))
    ambient = bpy.context.active_object
    ambient.name = "AmbientFill"
    ambient.data.energy = 0.5
    ambient.data.color = (0.8, 0.7, 0.6)
    ambient.data.size = 10.0
    lights["ambient"] = ambient
    
    return lights
