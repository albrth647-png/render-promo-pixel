# sky.py
# Creates sky dome with sunset gradient
# Source: starryark (sky gradient) + TheFlatStory (urban_street biome)
# All heavy work runs in GitHub Actions

import bpy
import math
import config


def create_sky():
    """Create sky dome with sunset gradient.
    
    Returns:
        sky_obj: Sky sphere object
    """
    # Create large sphere for sky
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=100,
        segments=32,
        ring_count=16,
        location=(0, 0, 0)
    )
    sky = bpy.context.active_object
    sky.name = "SkyDome"
    sky.scale = (1, 1, 0.5)  # flatten bottom
    # Do not let the sky dome block the sun or world light.
    sky.visible_shadow = False
    
    # Invert normals (so we see from inside)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode="OBJECT")
    
    # Sky material with gradient
    sky_mat = bpy.data.materials.new(name="SkyMat")
    sky_mat.use_nodes = True
    nodes = sky_mat.node_tree.nodes
    links = sky_mat.node_tree.links
    
    # Clear default
    for node in list(nodes):
        nodes.remove(node)
    
    # Texture coordinate
    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-600, 0)
    
    # Separate Z (height)
    separate = nodes.new("ShaderNodeSeparateXYZ")
    separate.location = (-400, 0)
    links.new(tex_coord.outputs["Generated"], separate.inputs["Vector"])
    
    # Color ramp for sky gradient
    color_ramp = nodes.new("ShaderNodeValToRGB")
    color_ramp.location = (-200, 0)
    color_ramp.color_ramp.elements[0].position = 0.0
    color_ramp.color_ramp.elements[0].color = config.SKY_COLOR_BOTTOM
    color_ramp.color_ramp.elements[1].position = 1.0
    color_ramp.color_ramp.elements[1].color = config.SKY_COLOR_TOP
    
    links.new(separate.outputs["Z"], color_ramp.inputs["Fac"])
    
    # Emission shader (sky doesn't need lighting)
    emission = nodes.new("ShaderNodeEmission")
    emission.location = (0, 0)
    links.new(color_ramp.outputs["Color"], emission.inputs["Color"])
    emission.inputs["Strength"].default_value = 1.0
    
    # Output
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (200, 0)
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    
    if sky.data.materials:
        sky.data.materials[0] = sky_mat
    else:
        sky.data.materials.append(sky_mat)
    
    return sky
