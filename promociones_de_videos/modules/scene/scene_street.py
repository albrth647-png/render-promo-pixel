# scene_street.py
# Creates the street scene using starryark modular kits + materials
# Sources: starryark/3d-assisted-illustration (kits, materials), gokayfem/video-to-blender (storybook street)
# All heavy work runs in GitHub Actions

import sys
import os

STARRYARK_PATH = os.environ.get("STARRYARK_PATH", "/tmp/assets/starryark")
if STARRYARK_PATH not in sys.path:
    sys.path.insert(0, STARRYARK_PATH)

import bpy
import math
import random
import config


def create_street_scene():
    """Create street scene using starryark's modular approach.
    
    Uses starryark's materials module for asphalt/concrete,
    and starryark's kits module for modular buildings.
    
    Returns:
        dict: scene objects
    """
    scene_objects = {}
    
    # Try to import starryark materials
    try:
        from ia.materials import asphalt, concrete
        road_mat = asphalt("RoadMat")
        building_mat_factory = concrete
    except ImportError:
        # Fallback: create materials manually
        road_mat = _create_fallback_material("RoadMat", (0.15, 0.15, 0.15, 1.0), 0.95)
        building_mat_factory = None
    
    # Road
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    road = bpy.context.active_object
    road.name = "Road"
    road.scale = (config.STREET_WIDTH, config.STREET_LENGTH, 1)
    road.rotation_euler = (0, 0, math.pi / 2)
    
    if road.data.materials:
        road.data.materials[0] = road_mat
    else:
        road.data.materials.append(road_mat)
    
    scene_objects["road"] = road
    
    # Sidewalks
    for side, x_sign in [("L", -1), ("R", 1)]:
        bpy.ops.mesh.primitive_plane_add(
            size=1, location=(x_sign * (config.STREET_WIDTH / 2 + 1.5), 0, 0.05)
        )
        sidewalk = bpy.context.active_object
        sidewalk.name = f"Sidewalk_{side}"
        sidewalk.scale = (1.5, config.STREET_LENGTH, 1)
        sidewalk.rotation_euler = (0, 0, math.pi / 2)
        
        sw_mat = _create_fallback_material(f"SidewalkMat_{side}", (0.7, 0.68, 0.65, 1.0), 0.85)
        if sidewalk.data.materials:
            sidewalk.data.materials[0] = sw_mat
        else:
            sidewalk.data.materials.append(sw_mat)
        
        scene_objects[f"sidewalk_{side}"] = sidewalk
    
    return scene_objects


def _create_fallback_material(name, color, roughness):
    """Create a simple material (fallback if starryark not available)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
    return mat
