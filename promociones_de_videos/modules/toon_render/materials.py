# materials.py
# Toon material presets using starryark's materials module
# Source: starryark/3d-assisted-illustration (ia/materials.py: asphalt, concrete, painted_metal)
# All heavy work runs in GitHub Actions

import sys
import os

STARRYARK_PATH = os.environ.get("STARRYARK_PATH", "/tmp/assets/starryark")
if STARRYARK_PATH not in sys.path:
    sys.path.insert(0, STARRYARK_PATH)

import bpy
import config


def create_toon_materials():
    """Create toon materials using starryark's material factory.
    
    Uses starryark's asphalt() and concrete() for scene materials,
    and creates Píxel-specific materials (skin, clothing, etc.).
    
    Returns:
        dict: material name -> material
    """
    materials = {}
    
    try:
        from ia.materials import asphalt, concrete, painted_metal
        
        # Scene materials from starryark
        materials["road"] = asphalt("RoadMat")
        materials["building"] = concrete("BuildingMat")
        materials["painted_metal"] = painted_metal("PaintedMetalMat")
        
    except ImportError:
        # Fallback: create basic materials
        materials["road"] = _create_basic_material("RoadMat", (0.15, 0.15, 0.15, 1.0), 0.95)
        materials["building"] = _create_basic_material("BuildingMat", (0.6, 0.55, 0.5, 1.0), 0.85)
    
    # Píxel-specific materials
    materials["skin"] = _create_basic_material("ToonSkin", (0.95, 0.8, 0.7, 1.0), 0.6)
    materials["teal_hoodie"] = _create_basic_material("ToonTealHoodie", config.PIXEL_COLOR_TEAL, 0.7)
    materials["orange_laces"] = _create_basic_material("ToonOrangeLaces", config.PIXEL_COLOR_ORANGE, 0.5)
    materials["pants"] = _create_basic_material("ToonPants", config.PIXEL_COLOR_PANTS, 0.8)
    materials["shoes"] = _create_basic_material("ToonShoes", config.PIXEL_COLOR_SHOES, 0.6)
    materials["hair"] = _create_basic_material("ToonHair", (0.05, 0.05, 0.08, 1.0), 0.9)
    
    return materials


def _create_basic_material(name, color, roughness):
    """Create a basic Principled BSDF material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = 0.0
    return mat
