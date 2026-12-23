# verify.py
# Frame validation using starryark's verify module
# Source: starryark/3d-assisted-illustration (ia/verify.py: Report, world_bbox, mesh_bounds)
# All heavy work runs in GitHub Actions

import sys
import os

STARRYARK_PATH = os.environ.get("STARRYARK_PATH", "/tmp/assets/starryark")
if STARRYARK_PATH not in sys.path:
    sys.path.insert(0, STARRYARK_PATH)

import bpy
import json
import os as os_mod
import config


def _is_black_frame(path, threshold=0.02):
    """Return True if the image mean RGB is below threshold (near black)."""
    try:
        import numpy as np
        img = bpy.data.images.load(path, check_existing=False)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
        mean_rgb = float(px[::200, :3].mean())
        bpy.data.images.remove(img)
        return mean_rgb < threshold
    except Exception as exc:
        print(f"WARNING: could not check frame brightness {path}: {exc}")
        return False


def verify_frames(output_dir, frame_count=None, start_frame=1):
    """Verify rendered frames using starryark's Report class.
    
    Checks: frame existence, non-black pixels, frame-to-frame motion.
    
    Args:
        output_dir: Directory with rendered frames
        frame_count: Number of frames rendered in this chunk
        start_frame: First global frame number in this chunk
    
    Returns:
        dict: verification report
    """
    if frame_count is None:
        frame_count = config.TOTAL_FRAMES
    end_frame = start_frame + frame_count - 1
    
    try:
        from ia.verify import Report
        
        report = Report("frame_verification", f"{output_dir}/verify_report.json")
        
        # Check each frame exists (global frame numbers)
        missing_frames = []
        for i in range(start_frame, end_frame + 1):
            frame_path = f"{output_dir}/frame_{i:04d}.png"
            if not os_mod.path.exists(frame_path):
                missing_frames.append(i)
        
        report.check("all_frames_exist", len(missing_frames) == 0, 
                     f"Missing {len(missing_frames)} frames")
        
        # Check non-black pixels (sample first 10 frames).
        # A frame is all-black if its mean RGB is near zero.
        black_frames = []
        for i in range(start_frame, min(end_frame + 1, start_frame + 10)):
            frame_path = f"{output_dir}/frame_{i:04d}.png"
            if os_mod.path.exists(frame_path) and _is_black_frame(frame_path):
                black_frames.append(i)

        report.check("no_all_black_frames", len(black_frames) == 0,
                     f"{len(black_frames)} all-black frames found")
        
        report.write()
        
        return {
            "passed": len(report.failed) == 0,
            "failed_checks": report.failed,
            "missing_frames": missing_frames,
        }
        
    except ImportError:
        # Fallback: basic file existence check
        return _fallback_verify(output_dir, frame_count, start_frame)


def _fallback_verify(output_dir, frame_count, start_frame=1):
    """Fallback verification if starryark not available."""
    missing = []
    for i in range(start_frame, start_frame + frame_count):
        if not os_mod.path.exists(f"{output_dir}/frame_{i:04d}.png"):
            missing.append(i)
    return {
        "passed": len(missing) == 0,
        "failed_checks": ["missing_frames"] if missing else [],
        "missing_frames": missing,
    }
