# ground.py
# Creates ground plane and road markings
# Source: Grab3D (Urban Street Kit road textures)
# All heavy work runs in GitHub Actions

import bpy
import math
import config


def create_ground():
    """Create ground plane with road markings.
    
    Returns:
        dict: {ground, markings}
    """
    # Ground plane (larger than road)
    bpy.ops.mesh.primitive_plane_add(
        size=1,
        location=(0, 0, -0.01)
    )
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground.scale = (50, 50, 1)
    
    ground_mat = bpy.data.materials.new(name="GroundMat")
    ground_mat.use_nodes = True
    bsdf = ground_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.3, 0.35, 0.25, 1.0)  # grass/dirt
        bsdf.inputs["Roughness"].default_value = 0.9
    if ground.data.materials:
        ground.data.materials[0] = ground_mat
    else:
        ground.data.materials.append(ground_mat)
    
    # Road center line (dashed)
    markings = []
    for i in range(-config.STREET_LENGTH // 2, config.STREET_LENGTH // 2, 2):
        bpy.ops.mesh.primitive_plane_add(
            size=1,
            location=(0, i, 0.01)
        )
        marking = bpy.context.active_object
        marking.name = f"RoadMarking_{i}"
        marking.scale = (0.1, 0.8, 1)
        marking.rotation_euler = (0, 0, math.pi / 2)
        
        mark_mat = bpy.data.materials.new(name=f"MarkingMat_{i}")
        mark_mat.use_nodes = True
        bsdf = mark_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.5
        if marking.data.materials:
            marking.data.materials[0] = mark_mat
        else:
            marking.data.materials.append(mark_mat)
        
        markings.append(marking)
    
    return {"ground": ground, "markings": markings}
