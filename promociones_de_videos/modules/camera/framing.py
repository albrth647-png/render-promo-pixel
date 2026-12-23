# framing.py
# 9:16 framing and composition
# Source: cinematic-pipeline (framing presets)
# All heavy work runs in GitHub Actions

import bpy
import config


def setup_framing(camera, aspect_ratio="9:16"):
    """Set up 9:16 framing for vertical video.
    
    Args:
        camera: Camera object
        aspect_ratio: Aspect ratio string
    
    Returns:
        camera: Updated camera
    """
    # Set render resolution
    scene = bpy.context.scene
    scene.render.resolution_x = config.VIDEO_WIDTH
    scene.render.resolution_y = config.VIDEO_HEIGHT
    scene.render.resolution_percentage = 100
    
    # Set camera sensor fit
    camera.data.sensor_fit = "VERTICAL"
    
    return camera
