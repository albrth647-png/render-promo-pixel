# face_expressions.py
# Sets up facial blend shapes for expressions
# Source: Hamr (pose library, blend shapes)
# All heavy work runs in GitHub Actions

import bpy
import config


def setup_face_expressions(head_obj, mouth_obj):
    """Set up facial blend shapes for expressions.
    
    Creates shape keys for: smile, frown, surprise, wink_L, wink_R
    
    Args:
        head_obj: Head mesh object
        mouth_obj: Mouth mesh object
    
    Returns:
        dict: shape key references
    """
    shape_keys = {}
    
    # Ensure head has shape keys
    if not head_obj.data.shape_keys:
        head_obj.shape_key_add(name="Basis")
    
    # Create expression shape keys
    expressions = ["smile", "frown", "surprise", "wink_L", "wink_R"]
    for expr in expressions:
        key = head_obj.shape_key_add(name=expr)
        shape_keys[expr] = key
    
    # Ensure mouth has shape keys
    if not mouth_obj.data.shape_keys:
        mouth_obj.shape_key_add(name="Basis")
    
    mouth_expressions = ["smile", "frown", "open"]
    for expr in mouth_expressions:
        key = mouth_obj.shape_key_add(name=expr)
        shape_keys[f"mouth_{expr}"] = key
    
    return shape_keys


def set_expression(head_obj, mouth_obj, expression, value=1.0):
    """Set a facial expression by name.
    
    Args:
        head_obj: Head mesh object
        mouth_obj: Mouth mesh object
        expression: Expression name (smile, frown, surprise, etc.)
        value: Blend value (0.0 to 1.0)
    """
    if head_obj.data.shape_keys and expression in head_obj.data.shape_keys.key_blocks:
        head_obj.data.shape_keys.key_blocks[expression].value = value
    
    mouth_expr = f"mouth_{expression}"
    if mouth_obj.data.shape_keys and mouth_expr in mouth_obj.data.shape_keys.key_blocks:
        mouth_obj.data.shape_keys.key_blocks[mouth_expr].value = value
