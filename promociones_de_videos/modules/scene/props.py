# props.py
# Creates street props: lamps, signs, benches, trash cans
# Source: Grab3D (Urban Street Kit) + starryark (props)
# All heavy work runs in GitHub Actions

import bpy
import math
import random
import config


def create_props():
    """Create street props along the sidewalks.
    
    Returns:
        list: prop objects
    """
    props = []
    
    # Street lamps
    for side, x_sign in [("L", -1), ("R", 1)]:
        for i in range(0, config.STREET_LENGTH // 4):
            y_pos = (i - config.STREET_LENGTH // 8) * 4.0
            x_pos = x_sign * (config.STREET_WIDTH / 2 + 0.5)
            
            # Lamp post
            bpy.ops.mesh.primitive_cylinder_add(
                radius=0.05,
                depth=4.0,
                location=(x_pos, y_pos, 2.0)
            )
            post = bpy.context.active_object
            post.name = f"LampPost_{side}_{i}"
            
            # Lamp head
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=0.2,
                segments=12,
                ring_count=6,
                location=(x_pos, y_pos, 4.2)
            )
            lamp = bpy.context.active_object
            lamp.name = f"Lamp_{side}_{i}"
            
            # Lamp material (emissive)
            lamp_mat = bpy.data.materials.new(name=f"LampMat_{side}_{i}")
            lamp_mat.use_nodes = True
            bsdf = lamp_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (1.0, 0.9, 0.7, 1.0)
                bsdf.inputs["Emission Color"].default_value = (1.0, 0.9, 0.7, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 5.0
            if lamp.data.materials:
                lamp.data.materials[0] = lamp_mat
            else:
                lamp.data.materials.append(lamp_mat)
            
            props.extend([post, lamp])
    
    # Benches
    for side, x_sign in [("L", -1), ("R", 1)]:
        for i in range(0, config.STREET_LENGTH // 6):
            y_pos = (i - config.STREET_LENGTH // 12) * 6.0 + 2
            x_pos = x_sign * (config.STREET_WIDTH / 2 + 1.0)
            
            bpy.ops.mesh.primitive_cube_add(
                size=1,
                location=(x_pos, y_pos, 0.3)
            )
            bench = bpy.context.active_object
            bench.name = f"Bench_{side}_{i}"
            bench.scale = (0.8, 1.5, 0.3)
            
            bench_mat = bpy.data.materials.new(name=f"BenchMat_{side}_{i}")
            bench_mat.use_nodes = True
            bsdf = bench_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.4, 0.3, 0.2, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.8
            if bench.data.materials:
                bench.data.materials[0] = bench_mat
            else:
                bench.data.materials.append(bench_mat)
            
            props.append(bench)
    
    # Trash cans
    for side, x_sign in [("L", -1), ("R", 1)]:
        for i in range(0, config.STREET_LENGTH // 8):
            y_pos = (i - config.STREET_LENGTH // 16) * 8.0 + 3
            x_pos = x_sign * (config.STREET_WIDTH / 2 + 0.3)
            
            bpy.ops.mesh.primitive_cylinder_add(
                radius=0.2,
                depth=0.6,
                location=(x_pos, y_pos, 0.3)
            )
            trash = bpy.context.active_object
            trash.name = f"TrashCan_{side}_{i}"
            
            trash_mat = bpy.data.materials.new(name=f"TrashMat_{side}_{i}")
            trash_mat.use_nodes = True
            bsdf = trash_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.3, 0.3, 0.3, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.7
            if trash.data.materials:
                trash.data.materials[0] = trash_mat
            else:
                trash.data.materials.append(trash_mat)
            
            props.append(trash)
    
    return props
