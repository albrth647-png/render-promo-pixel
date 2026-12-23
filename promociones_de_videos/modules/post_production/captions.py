# captions.py
# Pop-Captions + CTA using TheFlatStory constants when available.
# Source: DadStay/TheFlatStory (skills/theflatstory-3d-shorts/scripts/captions_and_callouts.py)
# All heavy work runs in GitHub Actions

import os
import sys
import wave

THEFLATSTORY_PATH = os.environ.get(
    "THEFLATSTORY_PATH",
    "/tmp/assets/theflatstory/skills/theflatstory-3d-shorts/scripts",
)
if THEFLATSTORY_PATH not in sys.path and os.path.isdir(THEFLATSTORY_PATH):
    sys.path.insert(0, THEFLATSTORY_PATH)

import config

# Safe zone / style defaults (TheFlatStory: W=1080, H=1920, FPS=30, SUB_CY=1350)
W, H, FPS = config.VIDEO_WIDTH, config.VIDEO_HEIGHT, config.VIDEO_FPS
SUB_CY = 1350
PLUM_INK = (30, 27, 75)  # #1e1b4b


def _load_flatstory_constants():
    """Read TheFlatStory constants if the repo script is importable."""
    global W, H, FPS, SUB_CY, PLUM_INK
    try:
        import captions_and_callouts as cc
        W, H = int(getattr(cc, "W", W)), int(getattr(cc, "H", H))
        FPS = int(getattr(cc, "FPS", FPS))
        SUB_CY = int(getattr(cc, "SUB_CY", SUB_CY))
        PLUM_INK = tuple(getattr(cc, "PLUM_INK", PLUM_INK))[:3]
    except Exception:
        pass


def _voice_duration():
    """Duration of the generated voice file in seconds (fallback 3.5)."""
    try:
        with wave.open(config.VOICE_OUTPUT, "rb") as wf:
            return wf.getnframes() / float(wf.getframerate())
    except Exception:
        return 3.5


def generate_captions(words=None, total_frames=None, voice_duration=None):
    """Generate caption cues for the promo sentence and the CTA.

    Args:
        words: Optional explicit word timings (ignored; kept for API compat)
        total_frames: Total frames in video
        voice_duration: Voice clip duration in seconds

    Returns:
        list[dict]: cues with keys text, start, end, style
    """
    _load_flatstory_constants()

    if total_frames is None:
        total_frames = config.TOTAL_FRAMES
    if voice_duration is None:
        voice_duration = _voice_duration()

    start_s = float(getattr(config, "CAPTION_VOICE_START", 1.0))
    phrase_end = min(float(config.CAPTION_START) - 1.0, start_s + max(1.5, voice_duration))

    text_words = config.VOICE_TEXT.strip().split()
    mid = max(1, len(text_words) // 2)
    chunks = [" ".join(text_words[:mid]), " ".join(text_words[mid:])]
    chunks = [c for c in chunks if c]

    total_chars = sum(len(c) for c in chunks)
    cues = []
    cursor = start_s
    for chunk in chunks:
        share = max(0.8, (phrase_end - start_s) * (len(chunk) / total_chars))
        cues.append({
            "text": chunk,
            "start": round(cursor, 2),
            "end": round(min(phrase_end, cursor + share), 2),
            "style": "Caption",
        })
        cursor += share

    cues.append({
        "text": config.CAPTION_TEXT,
        "start": float(config.CAPTION_START),
        "end": float(config.CAPTION_END),
        "style": "CTA",
    })
    return cues


def _ass_time(seconds):
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds - h * 3600 - m * 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(cues, output_path, font="DejaVu Sans"):
    """Write an ASS subtitle file with caption + CTA styles.

    Colors are ASS BGR hex. Text is placed in the TikTok safe area.
    """
    r, g, b = PLUM_INK[:3]
    # ASS: &HAABBGGRR
    outline_colour = f"&H00{b:02X}{g:02X}{r:02X}"
    white = "&H00FFFFFF"
    yellow = "&H0000C8FF"  # #FFC800
    shadow = "&H80000000"

    margin_caption = max(0, H - SUB_CY - 60)
    margin_cta = max(0, H - SUB_CY - 150)
    caption_size = 68 if W >= 1080 else 40
    cta_size = 100 if W >= 1080 else 60

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {W}",
        f"PlayResY: {H}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Caption,{font},{caption_size},{white},{white},{outline_colour},"
        f"{shadow},-1,0,0,0,100,100,0,0,1,6,4,2,80,80,{margin_caption},1",
        f"Style: CTA,{font},{cta_size},{yellow},{white},{outline_colour},"
        f"{shadow},-1,0,0,0,100,100,0,0,3,20,0,2,80,80,{margin_cta},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    for cue in cues:
        style = cue.get("style", "Caption")
        text = cue["text"].replace("\n", "\\N")
        start = _ass_time(cue["start"])
        end = _ass_time(cue["end"])
        if style == "CTA":
            # Pop in with a small bounce, hold, fade out.
            effect = (
                "{\\fad(120,150)\\fscx70\\fscy70"
                "\\t(0,180,\\fscx112\\fscy112)"
                "\\t(180,320,\\fscx100\\fscy100)}"
            )
        else:
            effect = "{\\fad(120,120)}"
        lines.append(
            f"Dialogue: 0,{start},{end},{style},,0,0,0,,{effect}{text}"
        )

    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return output_path
