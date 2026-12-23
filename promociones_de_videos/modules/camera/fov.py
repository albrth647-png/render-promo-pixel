# fov.py
# Field of view configuration
# Source: cinematic-pipeline (camera presets)
# All heavy work runs in GitHub Actions

import bpy
import math
import config


def set_fov(camera, fov=None):
    """Set camera field of view.
    
    Args:
        camera: Camera object
        fov: Field of view in degrees (default from config)
    
    Returns:
        camera: Updated camera
    """
    if fov is None:
        fov = config.CAMERA_FOV
    
    camera.data.angle = math.radians(fov)
    try:
        camera.data.lens_unit = "FOV"
    except Exception:
        pass

    return camera
