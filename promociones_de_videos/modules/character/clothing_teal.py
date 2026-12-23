# clothing_teal.py
# Applies teal hoodie and orange laces to character
# Source: BYORig (body-topo costume) + gokayfem (color palette)
# All heavy work runs in GitHub Actions

import bpy
import config


def apply_clothing(torso_obj, arm_objs, leg_objs):
    """Apply teal hoodie and orange laces to character.
    
    Args:
        torso_obj: Torso mesh object
        arm_objs: dict of arm objects
        leg_objs: dict of leg objects
    
    Returns:
        dict: material references
    """
    # Create teal hoodie material
    teal_mat = bpy.data.materials.new(name="PixelTealHoodie")
    teal_mat.use_nodes = True
    bsdf = teal_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = config.PIXEL_COLOR_TEAL
        bsdf.inputs["Roughness"].default_value = 0.7
        bsdf.inputs["Metallic"].default_value = 0.0
    
    # Create orange laces material
    orange_mat = bpy.data.materials.new(name="PixelOrangeLaces")
    orange_mat.use_nodes = True
    bsdf = orange_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = config.PIXEL_COLOR_ORANGE
        bsdf.inputs["Roughness"].default_value = 0.5
        bsdf.inputs["Metallic"].default_value = 0.2
    
    # Create dark pants material
    pants_mat = bpy.data.materials.new(name="PixelPants")
    pants_mat.use_nodes = True
    bsdf = pants_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = config.PIXEL_COLOR_PANTS
        bsdf.inputs["Roughness"].default_value = 0.8
    
    # Create shoes material
    shoes_mat = bpy.data.materials.new(name="PixelShoes")
    shoes_mat.use_nodes = True
    bsdf = shoes_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = config.PIXEL_COLOR_SHOES
        bsdf.inputs["Roughness"].default_value = 0.6
    
    # Apply materials to objects
    if torso_obj:
        if torso_obj.data.materials:
            torso_obj.data.materials[0] = teal_mat
        else:
            torso_obj.data.materials.append(teal_mat)
    
    for key, obj in arm_objs.items():
        if obj and obj.data.materials:
            obj.data.materials[0] = teal_mat
        elif obj:
            obj.data.materials.append(teal_mat)
    
    for key, obj in leg_objs.items():
        if obj and obj.data.materials:
            if "foot" in key:
                obj.data.materials[0] = shoes_mat
            else:
                obj.data.materials[0] = pants_mat
        elif obj:
            if "foot" in key:
                obj.data.materials.append(shoes_mat)
            else:
                obj.data.materials.append(pants_mat)
    
    return {
        "teal": teal_mat,
        "orange": orange_mat,
        "pants": pants_mat,
        "shoes": shoes_mat,
    }
