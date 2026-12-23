# anim_arms.py
# Arm swing animation during walk
# Source: phiat (arm swing params)
# All heavy work runs in GitHub Actions

import bpy
import math
import config


def animate_arms(armature_obj, start_frame=1, end_frame=None, walk_duration=1.0):
    """Animate arm swing during walk cycle.

    Args:
        armature_obj: Armature object
        start_frame: Starting frame
        end_frame: Ending frame
        walk_duration: Seconds per full walk cycle

    Returns:
        armature_obj: Updated armature
    """
    if end_frame is None:
        end_frame = config.TOTAL_FRAMES

    bpy.context.view_layer.objects.active = armature_obj
    bpy.ops.object.mode_set(mode="POSE")
    pose_bones = armature_obj.pose.bones

    # Pose bones default to QUATERNION; rotation_euler is ignored unless XYZ.
    for bone in pose_bones:
        bone.rotation_mode = "XYZ"

    fps = config.VIDEO_FPS
    frames_per_cycle = max(2, int(walk_duration * fps))

    for side, phase in [("L", 0.5), ("R", 0)]:  # opposite to legs
        upper_arm = pose_bones.get(f"upper_arm_{side}")
        lower_arm = pose_bones.get(f"lower_arm_{side}")

        if upper_arm and lower_arm:
            for frame in range(start_frame, end_frame + 1, max(1, frames_per_cycle // 2)):
                t = (frame - 1) / fps
                cycle = (t / walk_duration + phase) % 1.0

                swing = math.sin(cycle * 2 * math.pi) * config.ARM_SWING_AMOUNT
                upper_arm.rotation_euler = (swing, 0, 0)
                lower_arm.rotation_euler = (swing * 0.3, 0, 0)

                armature_obj.keyframe_insert(
                    data_path=f'pose.bones["upper_arm_{side}"].rotation_euler',
                    frame=frame
                )
                armature_obj.keyframe_insert(
                    data_path=f'pose.bones["lower_arm_{side}"].rotation_euler',
                    frame=frame
                )

    bpy.ops.object.mode_set(mode="OBJECT")
    return armature_obj
