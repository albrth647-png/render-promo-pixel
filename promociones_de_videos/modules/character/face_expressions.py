# face_expressions.py
# Facial expressions for Píxel (real mouth shape keys + eye wink).
# Source: Hamr (pose library, blend shapes)
# All heavy work runs in GitHub Actions

import bpy
import config


def setup_face_expressions(head_obj, mouth_obj, eyes=None):
    """Create real facial shape keys on the mouth and keep eye refs.

    The mouth shape keys move actual vertices, so "smile" deforms the mouth
    (corners up, wider). Eyes are stored so wink/blink can scale one eye.

    Args:
        head_obj: Head mesh object (kept for API compatibility)
        mouth_obj: Mouth mesh object
        eyes: Optional list [left_eye, right_eye] objects

    Returns:
        dict: shape key references
    """
    shape_keys = {}

    if not mouth_obj.data.shape_keys:
        mouth_obj.shape_key_add(name="Basis")

    coords = [v.co.copy() for v in mouth_obj.data.vertices]
    xs = [c.x for c in coords]
    center_x = (min(xs) + max(xs)) * 0.5 if xs else 0.0
    span = (max(xs) - min(xs)) if xs else 0.0
    corners = [i for i, c in enumerate(coords) if abs(c.x - center_x) >= span * 0.25]

    smile = mouth_obj.shape_key_add(name="smile")
    for i in corners:
        smile.data[i].co.z += 0.03
        smile.data[i].co.y -= 0.01
        smile.data[i].co.x *= 1.1

    frown = mouth_obj.shape_key_add(name="frown")
    for i in corners:
        frown.data[i].co.z -= 0.03
        frown.data[i].co.x *= 0.9

    open_key = mouth_obj.shape_key_add(name="open")
    for i, c in enumerate(coords):
        open_key.data[i].co.z = c.z * 2.5

    shape_keys["smile"] = smile
    shape_keys["frown"] = frown
    shape_keys["open"] = open_key

    if eyes:
        shape_keys["eyes"] = list(eyes)
    return shape_keys


EXPRESSIONS = {
    "neutral": {
        "smile": 0.0, "frown": 0.0, "open": 0.0,
        "brow_up": 0.0, "brow_down": 0.0, "angry": 0.0, "sad": 0.0,
        "blink_L": 0.0, "blink_R": 0.0,
    },
    "smile": {
        "smile": 1.0, "frown": 0.0, "open": 0.0,
        "brow_up": 0.25, "brow_down": 0.0, "angry": 0.0, "sad": 0.0,
        "blink_L": 0.0, "blink_R": 0.0,
    },
    "happy": {
        "smile": 1.0, "frown": 0.0, "open": 0.65,
        "brow_up": 0.6, "brow_down": 0.0, "angry": 0.0, "sad": 0.0,
        "blink_L": 0.0, "blink_R": 0.0,
    },
    "wink": {
        "smile": 1.0, "frown": 0.0, "open": 0.0,
        "brow_up": 0.3, "brow_down": 0.0, "angry": 0.0, "sad": 0.0,
        "blink_L": 0.0, "blink_R": 1.0,
    },
    "surprised": {
        "smile": 0.0, "frown": 0.0, "open": 1.0,
        "brow_up": 1.0, "brow_down": 0.0, "angry": 0.0, "sad": 0.0,
        "blink_L": 0.0, "blink_R": 0.0,
    },
    "angry": {
        "smile": 0.0, "frown": 1.0, "open": 0.0,
        "brow_up": 0.0, "brow_down": 0.6, "angry": 1.0, "sad": 0.0,
        "blink_L": 0.0, "blink_R": 0.0,
    },
    "sad": {
        "smile": 0.0, "frown": 1.0, "open": 0.0,
        "brow_up": 0.0, "brow_down": 0.0, "angry": 0.0, "sad": 1.0,
        "blink_L": 0.4, "blink_R": 0.4,
    },
    "blink": {
        "smile": 0.0, "frown": 0.0, "open": 0.0,
        "brow_up": 0.0, "brow_down": 0.0, "angry": 0.0, "sad": 0.0,
        "blink_L": 1.0, "blink_R": 1.0,
    },
}


def _find_object(name):
    """Find an imported pack object by exact name or name.001 suffix."""
    obj = bpy.data.objects.get(name)
    if obj is not None:
        return obj
    for o in bpy.data.objects:
        if o.name == name or o.name.startswith(name + "."):
            return o
    return None


def apply_pack_expression(expression="smile", overrides=None):
    """Apply a named toon expression to the imported Mio pack face objects.

    Uses shape keys on PixelMouth (`smile`, `frown`, `open`), the eyes
    (`blink`) and eyebrows (`up`, `down`, `angry`, `sad`). Works after
    glTF import because morph targets become shape keys.
    """
    data = dict(EXPRESSIONS.get(expression, EXPRESSIONS["neutral"]))
    if overrides:
        data.update(overrides)

    mouth = _find_object("PixelMouth")
    if mouth is not None and mouth.data.shape_keys:
        kb = mouth.data.shape_keys.key_blocks
        for key in ("smile", "frown", "open"):
            if key in kb:
                kb[key].value = float(data.get(key, 0.0))

    for side in ("L", "R"):
        eye = _find_object(f"MioEye_{side}")
        if eye is not None and eye.data.shape_keys:
            kb = eye.data.shape_keys.key_blocks
            if "blink" in kb:
                kb["blink"].value = float(data.get(f"blink_{side}", 0.0))
        brow = _find_object(f"MioBrow_{side}")
        if brow is not None and brow.data.shape_keys:
            kb = brow.data.shape_keys.key_blocks
            for src, dst in (
                ("brow_up", "up"),
                ("brow_down", "down"),
                ("angry", "angry"),
                ("sad", "sad"),
            ):
                if dst in kb:
                    kb[dst].value = float(data.get(src, 0.0))

    try:
        bpy.context.view_layer.update()
    except Exception:
        pass
    print(f"Pack expression applied: {expression}")


def set_expression(head_obj, mouth_obj, expression, value=1.0, eyes=None, frame=None):
    """Apply an expression to the mouth shape key and optionally wink an eye.

    Args:
        head_obj: Head mesh object (kept for API compatibility)
        mouth_obj: Mouth mesh object
        expression: smile, frown, open, wink_L, wink_R
        value: Blend value (0.0 to 1.0)
        eyes: Optional list [left_eye, right_eye]
        frame: Optional frame to insert a keyframe on
    """
    key_blocks = getattr(mouth_obj.data.shape_keys, "key_blocks", None)
    if key_blocks and expression in key_blocks:
        kb = key_blocks[expression]
        kb.value = value
        if frame is not None:
            kb.keyframe_insert(data_path="value", frame=frame)

    if eyes and expression in ("wink_L", "wink_R"):
        idx = 0 if expression == "wink_L" else 1
        if idx < len(eyes):
            eye = eyes[idx]
            eye.scale.z = 0.15
            if frame is not None:
                eye.keyframe_insert(data_path="scale", frame=frame)
