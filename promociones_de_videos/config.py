# Configuration for Píxel promo video
# All values are constants - no magic numbers in code

import os

# Pre-made CC0 3D packs (committed in the repo, no network at render time)
PACKS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "packs")

# Video dimensions (9:16 vertical for TikTok/Reels/Shorts)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
VIDEO_DURATION = 30  # seconds
TOTAL_FRAMES = VIDEO_FPS * VIDEO_DURATION  # 900 frames

# Render quality
RENDER_SAMPLES = 32
RENDER_TILE_SIZE = 256
RENDER_THREADS = 4  # GitHub Actions runner has 2 cores, use 4 for safety

# Character: Píxel
PIXEL_HEIGHT = 1.7  # meters (Blender units)
PIXEL_HEAD_RADIUS = 0.4  # meters
PIXEL_COLOR_TEAL = (0.078, 0.722, 0.651, 1.0)  # #14b8a6
PIXEL_COLOR_ORANGE = (1.0, 0.549, 0.0, 1.0)  # #ff8c00
PIXEL_COLOR_OUTLINE = (0.118, 0.106, 0.294, 1.0)  # #1e1b4b
PIXEL_COLOR_PANTS = (0.1, 0.1, 0.15, 1.0)  # dark pants
PIXEL_COLOR_SHOES = (0.05, 0.05, 0.08, 1.0)  # black shoes

# Animation
WALK_SPEED = 1.2  # meters per second
STRIDE_LENGTH = 0.8  # meters per step
ARM_SWING_AMOUNT = 0.4  # radians
BOUNCE_HEIGHT = 0.05  # meters
HEAD_BOB_AMOUNT = 0.02  # meters

# Camera
CAMERA_DISTANCE = 4.0  # meters behind character
CAMERA_HEIGHT = 1.5  # meters above ground
CAMERA_FOV = 50  # degrees
CAMERA_DOF_FSTOP = 2.8

# Lighting
SUN_ELEVATION = 15  # degrees (sunset)
SUN_INTENSITY = 3.0
SUN_COLOR = (1.0, 0.7, 0.4, 1.0)  # warm sunset
SKY_COLOR_TOP = (0.1, 0.15, 0.3, 1.0)  # deep blue
SKY_COLOR_BOTTOM = (1.0, 0.5, 0.2, 1.0)  # warm orange

# Scene
STREET_LENGTH = 30  # meters
STREET_WIDTH = 6  # meters
BUILDING_COUNT = 8  # per side
BUILDING_HEIGHT_MIN = 8  # meters
BUILDING_HEIGHT_MAX = 15  # meters

# Render output
OUTPUT_DIR = "/tmp/render_output"
FRAME_PREFIX = "frame_"
FRAME_PADDING = 4  # 0001, 0002, etc.

# Audio — voice (ZONOS3-Mini built-in voices, Apache-2.0)
VOICE_TEXT = "Este estilo de video vende y se viraliza"
ZONOS3_MODEL_ID = "Zyphra/ZONOS3-Mini-transformers"
VOICE_NAME = "Ximena"  # Spanish female; alternative: "Rodrigo"
VOICE_LANGUAGE = "es"
VOICE_OUTPUT = "/tmp/audio/voice.wav"
MUSIC_TRACK = "lofi_background.mp3"
CAPTION_VOICE_START = 1.0  # seconds before voice starts
CAPTION_TEXT = "Comenta PIXEL"
CAPTION_START = 25  # seconds
CAPTION_END = 30  # seconds

# Assets paths (downloaded in GitHub Actions)
ASSETS_DIR = "/tmp/assets"
ASSET_MINT_GG = f"{ASSETS_DIR}/mint_gg"
ASSET_GRAB3D = f"{ASSETS_DIR}/grab3d"
ASSET_VUENA = f"{ASSETS_DIR}/vuena"
ASSET_QUATERNIUS = f"{ASSETS_DIR}/quaternius"
ASSET_HAMR = f"{ASSETS_DIR}/hamr"
ASSET_STARRYARK = f"{ASSETS_DIR}/starryark"
