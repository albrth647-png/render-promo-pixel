# render_config.py
# Render configuration using cinematic-pipeline's RenderConfig
# Source: Kitolochi/cinematic-pipeline (core/render.py: RenderConfig)
# All heavy work runs in GitHub Actions

import sys
import os

CINEMATIC_PATH = os.environ.get("CINEMATIC_PATH", "/tmp/assets/cinematic_pipeline/src")
if CINEMATIC_PATH not in sys.path:
    sys.path.insert(0, CINEMATIC_PATH)

import bpy
import config


def _set_eevee_engine(scene):
    """Set EEVEE render engine and samples (Blender 4.2+ uses EEVEE Next)."""
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE"
    try:
        scene.eevee.taa_render_samples = config.RENDER_SAMPLES
    except Exception:
        pass
    try:
        # Keep shadows on (needed for toon look), raytracing off (faster).
        scene.eevee.use_raytracing = False
    except Exception:
        pass


def configure_render(output_dir=None, frame_start=None, frame_end=None):
    """Configure Blender render using cinematic-pipeline's RenderConfig.
    
    Uses cinematic-pipeline's RenderConfig dataclass for settings,
    and generates the Blender render script.
    
    Args:
        output_dir: Output directory for frames
        frame_start: Start frame
        frame_end: End frame
    
    Returns:
        render_config: RenderConfig object
    """
    if output_dir is None:
        output_dir = config.OUTPUT_DIR
    if frame_start is None:
        frame_start = 1
    if frame_end is None:
        frame_end = config.TOTAL_FRAMES
    
    try:
        from cinematic_pipeline.core.render import RenderConfig
        
        # NOTE: cinematic-pipeline RenderConfig has no render_samples field.
        render_config = RenderConfig(
            output_dir=output_dir,
            filename_prefix=config.FRAME_PREFIX,
            image_format="PNG",
        )
        
        # Apply to Blender scene
        # EEVEE Next (Blender 4.2) is used instead of Cycles: the toon/flat
        # look does not need path tracing, and Cycles CPU at 1080x1920 took
        # ~5.5 min/frame (infeasible for 900 frames).
        scene = bpy.context.scene
        _set_eevee_engine(scene)
        scene.render.resolution_x = config.VIDEO_WIDTH
        scene.render.resolution_y = config.VIDEO_HEIGHT
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = f"{output_dir}/{config.FRAME_PREFIX}"
        scene.frame_start = frame_start
        scene.frame_end = frame_end
        scene.render.threads = config.RENDER_THREADS
        
        return render_config
        
    except ImportError:
        # Fallback: configure manually
        scene = bpy.context.scene
        _set_eevee_engine(scene)
        scene.render.resolution_x = config.VIDEO_WIDTH
        scene.render.resolution_y = config.VIDEO_HEIGHT
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = f"{output_dir}/{config.FRAME_PREFIX}"
        scene.frame_start = frame_start
        scene.frame_end = frame_end
        
        return None
