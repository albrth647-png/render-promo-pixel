# fog.py
# Atmospheric fog setup via mist pass (cheap in Cycles, no world volume)
# Source: starryark (fog params)
# All heavy work runs in GitHub Actions

import bpy
import config


def setup_fog(density=0.02, color=(0.8, 0.6, 0.4), start=10.0, depth=60.0):
    """Set up atmospheric fog for depth using the Mist pass.

    Uses the compositor (Mist pass + Mix) instead of a world volume so Cycles
    CPU render time stays low.

    Args:
        density: Maximum fog amount at far distance (0..1)
        color: Fog color (RGB)
        start: Distance where fog starts (meters)
        depth: Distance over which fog reaches full strength

    Returns:
        scene: Blender scene
    """
    scene = bpy.context.scene

    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        scene.world = world
    world.mist_settings.start = start
    world.mist_settings.depth = depth
    world.mist_settings.falloff = "QUADRATIC"

    try:
        if scene.view_layers:
            scene.view_layers[0].use_pass_mist = True

        scene.use_nodes = True
        tree = scene.node_tree
        nodes = tree.nodes
        links = tree.links

        comp = None
        rl = None
        for node in nodes:
            if node.type == "COMPOSITE":
                comp = node
            elif node.type == "R_LAYERS":
                rl = node
        if rl is None:
            rl = nodes.new("CompositorNodeRLayers")
            rl.location = (-400, 0)
        if comp is None:
            comp = nodes.new("CompositorNodeComposite")
            comp.location = (350, 0)

        factor = nodes.new("CompositorNodeMath")
        factor.operation = "MULTIPLY"
        factor.location = (-150, -150)
        factor.inputs[1].default_value = max(0.0, min(1.0, density * 10.0))

        mix = nodes.new("CompositorNodeMixRGB")
        mix.blend_type = "MIX"
        mix.location = (100, 0)
        mix.inputs[2].default_value = (*color[:3], 1.0)

        links.new(rl.outputs["Mist"], factor.inputs[0])
        links.new(factor.outputs[0], mix.inputs[0])
        links.new(rl.outputs["Image"], mix.inputs[1])
        links.new(mix.outputs[0], comp.inputs[0])
    except Exception as exc:
        # Keep a valid pass-through so frames are never black.
        print(f"WARNING: fog compositor setup failed: {exc}")
        try:
            for node in scene.node_tree.nodes:
                if node.type == "R_LAYERS":
                    for out in node.outputs:
                        if out.name == "Image":
                            scene.node_tree.links.new(
                                out, next(n for n in scene.node_tree.nodes if n.type == "COMPOSITE").inputs[0]
                            )
        except Exception:
            pass

    return scene
