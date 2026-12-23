# depth_of_field.py
# Depth of field configuration
# Source: starryark (DOF params)
# All heavy work runs in GitHub Actions

import bpy
import config


def setup_dof(camera, fstop=None, focus_distance=None, focus_object=None):
    """Set up depth of field.

    Args:
        camera: Camera object
        fstop: F-stop value (default from config)
        focus_distance: Focus distance in meters
        focus_object: Optional object to focus on

    Returns:
        camera: Updated camera
    """
    if fstop is None:
        fstop = config.CAMERA_DOF_FSTOP
    if focus_distance is None:
        focus_distance = config.CAMERA_DISTANCE

    camera.data.dof.use_dof = True
    camera.data.dof.aperture_fstop = fstop
    camera.data.dof.focus_distance = focus_distance
    if focus_object is not None:
        camera.data.dof.focus_object = focus_object

    return camera
