# camera_follow.py
# Camera that follows character using cinematic-pipeline's Camera with TRACKING preset
# Source: Kitolochi/cinematic-pipeline (core/camera.py: Camera, CameraPreset.TRACKING)
# All heavy work runs in GitHub Actions

import sys
import os

CINEMATIC_PATH = os.environ.get("CINEMATIC_PATH", "/tmp/assets/cinematic_pipeline/src")
if CINEMATIC_PATH not in sys.path:
    sys.path.insert(0, CINEMATIC_PATH)

import bpy
import math
import config


def setup_follow_camera(target_obj, distance=None, height=None, fov=None):
    """Set up camera that follows target using cinematic-pipeline's Camera.
    
    Uses cinematic-pipeline's Camera dataclass with TRACKING preset.
    Generates Blender script from the camera object.
    
    Args:
        target_obj: Object to follow
        distance: Distance behind target
        height: Camera height
        fov: Field of view
    
    Returns:
        camera: Blender camera object
    """
    if distance is None:
        distance = config.CAMERA_DISTANCE
    if height is None:
        height = config.CAMERA_HEIGHT
    if fov is None:
        fov = config.CAMERA_FOV
    
    try:
        from cinematic_pipeline.core.camera import Camera, CameraPreset
        
        # Create cinematic-pipeline Camera with TRACKING preset
        cam_config = Camera(
            name="FollowCamera",
            location=(0.0, -distance, height),
            rotation=(70.0, 0.0, 0.0),
            focal_length=fov * 0.5,  # approximate
            sensor_width=36.0,
            dof_enabled=True,
            dof_focus_distance=distance,
            dof_aperture=config.CAMERA_DOF_FSTOP,
            preset=CameraPreset.TRACKING,
            track_target=target_obj.name,
        )
        
        # Generate Blender script from camera config
        script = cam_config.to_blender_script()
        
        # Execute the generated script
        exec(script)
        
        # Get the created camera
        camera = bpy.data.objects.get("FollowCamera")
        if camera is None:
            camera = bpy.context.scene.camera
        if camera is None:
            raise RuntimeError("cinematic-pipeline script did not create a camera")
        # The generated script does not set the active scene camera.
        bpy.context.scene.camera = camera
        
    except Exception as exc:
        # Fallback: create camera manually (import or script failure)
        print(f"WARNING: cinematic-pipeline camera failed ({exc}); using fallback")
        camera = _create_fallback_camera(target_obj, distance, height, fov)
    
    return camera


def _create_fallback_camera(target_obj, distance, height, fov):
    """Fallback camera creation if cinematic-pipeline not available."""
    import math
    bpy.ops.object.camera_add(location=(0, -distance, height))
    camera = bpy.context.active_object
    camera.name = "FollowCamera"
    camera.data.angle = math.radians(fov)
    
    constraint = camera.constraints.new(type="TRACK_TO")
    constraint.target = target_obj
    constraint.track_axis = "TRACK_NEGATIVE_Z"
    constraint.up_axis = "UP_Y"
    
    bpy.context.scene.camera = camera
    return camera
