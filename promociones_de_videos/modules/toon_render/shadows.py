# shadows.py
# Toon shadow setup using Hamr's lit_shade_toony parameter
# Source: hrabanazviking/Hamr (MToonConfig.lit_shade_toony)
# All heavy work runs in GitHub Actions

import sys
import os

HAMR_PATH = os.environ.get("HAMR_PATH", "/tmp/assets/hamr/src")
if HAMR_PATH not in sys.path:
    sys.path.insert(0, HAMR_PATH)

import bpy
import config


def setup_toon_shadows(scene, mtoon_config=None, shadow_steps=2):
    """Set up toon-style shadows.
    
    Uses Hamr's lit_shade_toony for shadow sharpness.
    
    Args:
        scene: Blender scene
        mtoon_config: MToonConfig from Hamr (optional)
        shadow_steps: Number of shadow tones
    
    Returns:
        None (modifies scene settings)
    """
    toony = 0.9
    if mtoon_config is not None:
        toony = mtoon_config.lit_shade_toony
    
    # Set shadow settings for toon look
    for light in bpy.data.lights:
        try:
            if hasattr(light, "shadow_soft_size"):
                light.shadow_soft_size = 0.5
            light.use_shadow = True
        except Exception:
            pass

    # Eevee settings for toon shadows (ignored by Cycles)
    try:
        if hasattr(scene, "eevee"):
            scene.eevee.use_soft_shadows = True
            scene.eevee.shadow_cube_size = "2048"
            scene.eevee.shadow_cascade_size = "2048"
    except Exception:
        pass
    
    scene["shadow_steps"] = shadow_steps
    scene["lit_shade_toony"] = toony
