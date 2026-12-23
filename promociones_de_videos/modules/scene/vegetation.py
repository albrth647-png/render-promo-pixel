# vegetation.py
# Creates trees and bushes along the street
# Source: Grab3D (vegetation kit)
# All heavy work runs in GitHub Actions

import bpy
import math
import random
import config


def create_vegetation():
    """Create trees and bushes along the street.
    
    Returns:
        list: vegetation objects
    """
    vegetation = []
    
    # Trees
    for side, x_sign in [("L", -1), ("R", 1)]:
        for i in range(0, config.STREET_LENGTH // 5):
            y_pos = (i - config.STREET_LENGTH // 10) * 5.0 + random.uniform(-2, 2)
            x_pos = x_sign * (config.STREET_WIDTH / 2 + 2.5 + random.uniform(0, 1))
            
            # Trunk
            bpy.ops.mesh.primitive_cylinder_add(
                radius=0.15,
                depth=3.0,
                location=(x_pos, y_pos, 1.5)
            )
            trunk = bpy.context.active_object
            trunk.name = f"TreeTrunk_{side}_{i}"
            
            trunk_mat = bpy.data.materials.new(name=f"TrunkMat_{side}_{i}")
            trunk_mat.use_nodes = True
            bsdf = trunk_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.3, 0.2, 0.1, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.9
            if trunk.data.materials:
                trunk.data.materials[0] = trunk_mat
            else:
                trunk.data.materials.append(trunk_mat)
            
            # Foliage (sphere)
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=random.uniform(1.0, 1.5),
                segments=12,
                ring_count=8,
                location=(x_pos, y_pos, 4.0)
            )
            foliage = bpy.context.active_object
            foliage.name = f"TreeFoliage_{side}_{i}"
            
            fol_mat = bpy.data.materials.new(name=f"FoliageMat_{side}_{i}")
            fol_mat.use_nodes = True
            bsdf = fol_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.2, random.uniform(0.4, 0.6), 0.15, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.8
            if foliage.data.materials:
                foliage.data.materials[0] = fol_mat
            else:
                foliage.data.materials.append(fol_mat)
            
            vegetation.extend([trunk, foliage])
    
    # Bushes
    for side, x_sign in [("L", -1), ("R", 1)]:
        for i in range(0, config.STREET_LENGTH // 3):
            y_pos = (i - config.STREET_LENGTH // 6) * 3.0 + random.uniform(-1, 1)
            x_pos = x_sign * (config.STREET_WIDTH / 2 + 1.2 + random.uniform(0, 0.5))
            
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=random.uniform(0.3, 0.6),
                segments=8,
                ring_count=6,
                location=(x_pos, y_pos, 0.4)
            )
            bush = bpy.context.active_object
            bush.name = f"Bush_{side}_{i}"
            bush.scale = (1.0, 1.0, 0.6)
            
            bush_mat = bpy.data.materials.new(name=f"BushMat_{side}_{i}")
            bush_mat.use_nodes = True
            bsdf = bush_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.15, random.uniform(0.35, 0.5), 0.1, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.85
            if bush.data.materials:
                bush.data.materials[0] = bush_mat
            else:
                bush.data.materials.append(bush_mat)
            
            vegetation.append(bush)
    
    return vegetation
