"""Shared headless Blender 5.4+ utilities for crisp Neon Lab 3D renders and GLB exports."""

import math
from pathlib import Path
import bpy


def reset_scene():
    """Clear all objects, meshes, materials, lights, and cameras from the current scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def configure_render(
    scene,
    width: int,
    height: int,
    frames: int,
    fps: int = 30,
    samples: int = 40,
    engine: str = "CYCLES",
):
    """Configure Cycles (Metal GPU) with sharp sampling, AgX high contrast, and OIDN denoising."""
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = frames

    if engine == "CYCLES":
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons.get("cycles")
        if prefs:
            cp = prefs.preferences
            cp.compute_device_type = "METAL"
            cp.refresh_devices()
            has_metal = False
            for dev in cp.devices:
                if dev.type == "METAL":
                    dev.use = True
                    has_metal = True
                else:
                    dev.use = False
            scene.cycles.device = "GPU" if has_metal else "CPU"
        else:
            scene.cycles.device = "CPU"

        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.015
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 5
        scene.cycles.transmission_bounces = 8
        scene.cycles.transparent_max_bounces = 6
        scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
        scene.cycles.filter_width = 1.15
    else:
        scene.render.engine = "BLENDER_EEVEE"

    view_settings = scene.view_settings
    try:
        view_settings.view_transform = "AgX"
        try:
            view_settings.look = "AgX - High Contrast"
        except Exception:
            view_settings.look = "None"
    except Exception:
        view_settings.view_transform = "Filmic"
        view_settings.look = "None"
    view_settings.exposure = 0.0


def setup_neon_world(scene, bg_color=(0.003, 0.007, 0.020, 1.0), strength=0.45, add_glare=True):
    """Set up deep navy Neon Lab world background and tight subtle specular glare."""
    world = bpy.data.worlds.new("NeonLabWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = bg_color
        bg.inputs["Strength"].default_value = strength

    if add_glare:
        _setup_glare_compositor(scene)


def _setup_glare_compositor(scene):
    """Configure tight, subtle FOG_GLOW glare so neon colors stay saturated and crisp."""
    try:
        scene.use_nodes = True
        nt = getattr(scene, "compositing_node_group", None)
        if nt is None:
            nt = bpy.data.node_groups.new("Compositor", "CompositorNodeTree")
            scene.compositing_node_group = nt

        nt.nodes.clear()
        if hasattr(nt, "interface") and not any(
            s.name == "Image" and s.in_out == "OUTPUT" for s in nt.interface.items_tree
        ):
            nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

        rl = nt.nodes.new("CompositorNodeRLayers")
        glare = nt.nodes.new("CompositorNodeGlare")
        out = nt.nodes.new("NodeGroupOutput")

        if hasattr(glare, "glare_type"):
            glare.glare_type = "FOG_GLOW"
        if hasattr(glare, "quality"):
            glare.quality = "HIGH"
        if hasattr(glare, "threshold"):
            glare.threshold = 2.4
        if hasattr(glare, "size"):
            glare.size = 6
        if hasattr(glare, "mix"):
            glare.mix = -0.82

        out_img = rl.outputs.get("Image") or rl.outputs[0]
        in_glare = glare.inputs.get("Image") or glare.inputs[0]
        out_glare = glare.outputs.get("Image") or glare.outputs[0]
        in_out = out.inputs.get("Image") or out.inputs[0]
        nt.links.new(out_img, in_glare)
        nt.links.new(out_glare, in_out)
    except Exception as exc:
        print(f"[common.py] Glare compositor skipped: {exc}")


def make_material(
    name: str,
    base_color=(0.05, 0.08, 0.16, 1.0),
    metallic: float = 0.0,
    roughness: float = 0.25,
    transmission: float = 0.0,
    ior: float = 1.45,
    emission_color=None,
    emission_strength: float = 0.0,
    coat: float = 0.0,
    alpha: float = 1.0,
):
    """Create a Principled BSDF material compatible with Blender 4.2+ / 5.x."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if not bsdf:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    def set_inp(key, val):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = val

    set_inp("Base Color", base_color)
    set_inp("Metallic", metallic)
    set_inp("Roughness", roughness)
    set_inp("Transmission Weight", transmission)
    set_inp("IOR", ior)
    set_inp("Coat Weight", coat)
    set_inp("Alpha", alpha)
    if emission_color is not None and emission_strength > 0.0:
        set_inp("Emission Color", emission_color)
        set_inp("Emission Strength", emission_strength)
    return mat


def make_grid_floor_material(name: str = "NeonLabGridFloor"):
    """Procedural dark reflective lab floor with crisp subtle coordinate gridlines."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 18.0
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.022
    brick.inputs["Mortar Smooth"].default_value = 0.1
    brick.inputs["Color1"].default_value = (0.008, 0.013, 0.032, 1.0)
    brick.inputs["Color2"].default_value = (0.008, 0.013, 0.032, 1.0)
    brick.inputs["Mortar"].default_value = (0.035, 0.14, 0.24, 1.0)

    nt.links.new(tex_coord.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.18
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.5
    return mat


def add_area_light(name: str, location, target=(0, 0, 0), energy=100.0, size=4.0, color=(1.0, 1.0, 1.0)):
    """Add an area light aimed at target."""
    light_data = bpy.data.lights.new(name=name, type="AREA")
    light_data.energy = energy
    light_data.size = size
    light_data.color = color
    light_obj = bpy.data.objects.new(name=name, object_data=light_data)
    bpy.context.collection.objects.link(light_obj)
    light_obj.location = location
    aim_at(light_obj, target)
    return light_obj


def add_camera(name: str, location, target=(0, 0, 0), lens=48.0, fstop=8.0, use_dof=False):
    """Add a sharp camera aimed at target (DoF disabled by default for crisp edges)."""
    cam_data = bpy.data.cameras.new(name=name)
    cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_data.dof.use_dof = use_dof
    if use_dof:
        cam_data.dof.aperture_fstop = fstop
        dx = target[0] - location[0]
        dy = target[1] - location[1]
        dz = target[2] - location[2]
        cam_data.dof.focus_distance = math.sqrt(dx * dx + dy * dy + dz * dz)

    cam_obj = bpy.data.objects.new(name=name, object_data=cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = location
    aim_at(cam_obj, target)
    bpy.context.scene.camera = cam_obj
    return cam_obj


def aim_at(obj, target=(0, 0, 0)):
    """Point an object (-Z forward, Y up) at target."""
    from mathutils import Vector

    direction = Vector(target) - obj.location
    rot_quat = direction.to_track_quat("-Z", "Y")
    obj.rotation_euler = rot_quat.to_euler()


def render_video_and_poster(scene, mp4_path: Path, poster_path: Path, poster_frame: int = 1, crf: str = "HIGH"):
    """Render a crisp WebP poster frame and high-bitrate H.264 MP4 animation."""
    mp4_path = Path(mp4_path)
    poster_path = Path(poster_path)
    mp4_path.parent.mkdir(parents=True, exist_ok=True)
    poster_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Render still WebP poster
    scene.frame_set(poster_frame)
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 92
    scene.render.filepath = str(poster_path)
    bpy.ops.render.render(write_still=True)

    # 2. Render H.264 MP4 animation
    scene.render.image_settings.media_type = "VIDEO"
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = crf
    scene.render.ffmpeg.ffmpeg_preset = "BEST"
    scene.render.filepath = str(mp4_path)
    bpy.ops.render.render(animation=True)
