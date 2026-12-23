# hdri.py
# Environment setup (HDRI file if provided, otherwise flat color)
# Source: starryark (HDRI params)
# All heavy work runs in GitHub Actions

import bpy
import config


def setup_hdri(hdri_path=None, strength=0.5, color=(0.6, 0.35, 0.15)):
    """Set up environment lighting.

    Args:
        hdri_path: Path to HDRI image file (optional)
        strength: Environment strength
        color: Fallback background color (RGB)

    Returns:
        world: World object
    """
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world

    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links

    for node in list(nodes):
        nodes.remove(node)

    bg = nodes.new("ShaderNodeBackground")
    bg.location = (0, 0)
    bg.inputs["Strength"].default_value = strength
    bg.inputs["Color"].default_value = (*color[:3], 1.0)

    if hdri_path:
        env_tex = nodes.new("ShaderNodeTexEnvironment")
        env_tex.location = (-300, 0)
        try:
            env_tex.image = bpy.data.images.load(hdri_path)
            links.new(env_tex.outputs["Color"], bg.inputs["Color"])
        except Exception as exc:
            print(f"WARNING: HDRI load failed ({exc}); using flat color")

    output = nodes.new("ShaderNodeOutputWorld")
    output.location = (200, 0)
    links.new(bg.outputs["Background"], output.inputs["Surface"])

    return world
