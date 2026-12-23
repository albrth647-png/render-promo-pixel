# camera_shake.py
# Subtle camera shake for dynamism
# Source: cinematic-pipeline (camera shake params)
# All heavy work runs in GitHub Actions

import bpy
import math
import random
import config


def setup_camera_shake(camera, intensity=0.02, frequency=2.0):
    """Add subtle camera shake with NOISE F-curve modifiers on location.

    Args:
        camera: Camera object (must be animated first)
        intensity: Shake strength in meters
        frequency: Shake frequency (Hz)

    Returns:
        camera: Updated camera
    """
    camera["shake_intensity"] = intensity
    camera["shake_frequency"] = frequency

    anim = camera.animation_data
    if anim is None or anim.action is None:
        return camera

    try:
        fcurves = list(anim.action.fcurves)
    except AttributeError:
        # Blender 4.4+ layered actions
        fcurves = []
        try:
            for layer in anim.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        fcurves.extend(bag.fcurves)
        except Exception:
            fcurves = []

    # Noise modifier scale is in frames. Lower scale = faster shake.
    scale = max(1.0, config.VIDEO_FPS / max(0.1, frequency * 4.0))
    for fc in fcurves:
        if fc.data_path == "location":
            try:
                mod = fc.modifiers.new(type="NOISE")
                mod.strength = intensity
                mod.scale = scale
                mod.phase = random.uniform(0, 100)
                mod.depth = 1
            except Exception as exc:
                print(f"WARNING: could not add camera shake: {exc}")
                break

    return camera
