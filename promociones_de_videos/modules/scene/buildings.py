# buildings.py
# Creates buildings along the street
# Source: Grab3D (Urban Street Kit) + starryark (building kits)
# All heavy work runs in GitHub Actions

import bpy
import math
import random
import config


def create_buildings():
    """Create buildings along both sides of the street.
    
    Returns:
        list: building objects
    """
    buildings = []
    building_count = config.BUILDING_COUNT
    
    for side, x_sign in [("L", -1), ("R", 1)]:
        for i in range(building_count):
            # Position along street
            y_pos = (i - building_count // 2) * 4.0 + random.uniform(-1, 1)
            x_pos = x_sign * (config.STREET_WIDTH / 2 + 3 + random.uniform(0, 2))
            height = random.uniform(config.BUILDING_HEIGHT_MIN, config.BUILDING_HEIGHT_MAX)
            width = random.uniform(2, 4)
            depth = random.uniform(2, 3)
            
            bpy.ops.mesh.primitive_cube_add(
                size=1,
                location=(x_pos, y_pos, height / 2)
            )
            building = bpy.context.active_object
            building.name = f"Building_{side}_{i}"
            building.scale = (width, depth, height)
            
            # Apply building material
            bldg_mat = bpy.data.materials.new(name=f"BuildingMat_{side}_{i}")
            bldg_mat.use_nodes = True
            bsdf = bldg_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                # Random building color (muted tones)
                r = random.uniform(0.4, 0.7)
                g = random.uniform(0.35, 0.6)
                b = random.uniform(0.3, 0.55)
                bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.85
            if building.data.materials:
                building.data.materials[0] = bldg_mat
            else:
                building.data.materials.append(bldg_mat)
            
            buildings.append(building)
    
    return buildings
