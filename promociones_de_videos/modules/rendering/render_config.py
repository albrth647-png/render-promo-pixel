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
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.samples = config.RENDER_SAMPLES
        scene.cycles.use_denoising = True
        scene.render.resolution_x = config.VIDEO_WIDTH
        scene.render.resolution_y = config.VIDEO_HEIGHT
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = f"{output_dir}/{config.FRAME_PREFIX}"
        scene.frame_start = frame_start
        scene.frame_end = frame_end
        scene.render.threads = config.RENDER_THREADS
        
        # Tile size
        scene.cycles.tile_size = config.RENDER_TILE_SIZE
        
        return render_config
        
    except ImportError:
        # Fallback: configure manually
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.samples = config.RENDER_SAMPLES
        scene.render.resolution_x = config.VIDEO_WIDTH
        scene.render.resolution_y = config.VIDEO_HEIGHT
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = f"{output_dir}/{config.FRAME_PREFIX}"
        scene.frame_start = frame_start
        scene.frame_end = frame_end
        
        return None
