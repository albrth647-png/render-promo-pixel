# anim_walk.py
# Walk cycle animation using phiat's params + deer_me's API pattern
# Sources: phiat/blender-py-animate-threejs (walk params), mortgoldman/deer_me (API pattern)
# All heavy work runs in GitHub Actions

import sys
import os
import bpy
import math
import config

# phiat walk cycle parameters (from REPOS-REUTILIZABLES.md)
# Walk Natural: 1.0s, knee bend 1.0, foot lift 0.4
# Walk Bouncy: 0.8s, knee bend 1.2, foot lift 0.5
# Walk March: 0.9s, knee bend 1.4, foot lift 0.6
PHIAT_WALK_PARAMS = {
    "natural": {"duration": 1.0, "knee_bend": 1.0, "foot_lift": 0.4},
    "bouncy": {"duration": 0.8, "knee_bend": 1.2, "foot_lift": 0.5},
    "march": {"duration": 0.9, "knee_bend": 1.4, "foot_lift": 0.6},
}


def create_walk_animation(armature_obj, style="natural", start_frame=1, end_frame=None):
    """Create walk cycle animation using phiat's parameters.
    
    Uses phiat's walk cycle params (duration, knee bend, foot lift)
    and deer_me's API pattern (walk(), idle()).
    
    Args:
        armature_obj: Armature object
        style: Walk style (natural, bouncy, march)
        start_frame: Starting frame
        end_frame: Ending frame
    
    Returns:
        armature_obj: Updated armature with animation
    """
    if end_frame is None:
        end_frame = config.TOTAL_FRAMES
    
    params = PHIAT_WALK_PARAMS.get(style, PHIAT_WALK_PARAMS["natural"])
    walk_duration = params["duration"]
    knee_bend = params["knee_bend"]
    foot_lift = params["foot_lift"]
    
    bpy.context.view_layer.objects.active = armature_obj
    bpy.ops.object.mode_set(mode="POSE")
    pose_bones = armature_obj.pose.bones

    # Pose bones default to QUATERNION; rotation_euler is ignored unless XYZ.
    for bone in pose_bones:
        bone.rotation_mode = "XYZ"
    
    bpy.context.scene.frame_start = start_frame
    bpy.context.scene.frame_end = end_frame
    
    fps = config.VIDEO_FPS
    frames_per_cycle = int(walk_duration * fps)
    
    # Animate legs with phiat params
    for side, phase in [("L", 0), ("R", 0.5)]:
        upper_leg = pose_bones.get(f"upper_leg_{side}")
        lower_leg = pose_bones.get(f"lower_leg_{side}")
        foot = pose_bones.get(f"foot_{side}")
        
        if upper_leg and lower_leg:
            for frame in range(start_frame, end_frame + 1, frames_per_cycle // 2):
                t = (frame - 1) / fps
                cycle = (t / walk_duration + phase) % 1.0
                
                # Knee bend from phiat
                swing = math.sin(cycle * 2 * math.pi) * 0.5 * knee_bend
                upper_leg.rotation_euler = (swing, 0, 0)
                lower_leg.rotation_euler = (-abs(swing) * 0.7, 0, 0)
                
                # Foot lift from phiat
                if foot and cycle < 0.5:
                    foot.location.z = foot_lift * math.sin(cycle * 2 * math.pi)
                
                armature_obj.keyframe_insert(
                    data_path=f'pose.bones["upper_leg_{side}"].rotation_euler',
                    frame=frame
                )
                armature_obj.keyframe_insert(
                    data_path=f'pose.bones["lower_leg_{side}"].rotation_euler',
                    frame=frame
                )
    
    # Animate arms (opposite phase)
    for side, phase in [("L", 0.5), ("R", 0)]:
        upper_arm = pose_bones.get(f"upper_arm_{side}")
        lower_arm = pose_bones.get(f"lower_arm_{side}")
        
        if upper_arm and lower_arm:
            for frame in range(start_frame, end_frame + 1, frames_per_cycle // 2):
                t = (frame - 1) / fps
                cycle = (t / walk_duration + phase) % 1.0
                
                swing = math.sin(cycle * 2 * math.pi) * config.ARM_SWING_AMOUNT
                upper_arm.rotation_euler = (swing, 0, 0)
                lower_arm.rotation_euler = (swing * 0.3, 0, 0)
                
                armature_obj.keyframe_insert(
                    data_path=f'pose.bones["upper_arm_{side}"].rotation_euler',
                    frame=frame
                )
    
    bpy.ops.object.mode_set(mode="OBJECT")

    # Move the armature forward (+Y) and add bounce.
    # Camera TRACK_TO targets the armature, so the camera follows the walk.
    cam = bpy.context.scene.camera
    cam_offset_y = None
    if cam is not None:
        cam_offset_y = cam.location.y - armature_obj.location.y
    start_y = armature_obj.location.y
    start_x = armature_obj.location.x
    step = max(1, frames_per_cycle // 4)
    for frame in range(start_frame, end_frame + 1, step):
        t = (frame - 1) / fps
        cycle = (t / walk_duration) % 1.0
        bounce = abs(math.sin(cycle * 2 * math.pi)) * config.BOUNCE_HEIGHT
        armature_obj.location = (start_x, start_y + config.WALK_SPEED * t, bounce)
        armature_obj.keyframe_insert(data_path="location", frame=frame)
        if cam is not None and cam_offset_y is not None:
            cam.location.y = start_y + config.WALK_SPEED * t + cam_offset_y
            cam.keyframe_insert(data_path="location", frame=frame)

    return armature_obj
