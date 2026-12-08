"""Render tranquil Golden-Hour Ocean & Misty Coastal Horizon (1280x800, 120 frames, 4.0s seamless loop).

Outputs:
  - public/blender/pillar-research.webp (1280x800 poster)
  - public/blender/pillar-research.mp4  (1280x800, 30fps, 4.0s seamless loop)

Usage:
  Blender --background --python render_pillar_research.py -- [--poster-only] [--samples N]
"""

import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR / "assets"
OUT_DIR = SCRIPT_DIR.parent / "public" / "blender"

WIDTH = 1280
HEIGHT = 800
FRAMES = 120
FPS = 30
DEFAULT_SAMPLES = 40

# Sun azimuth in scene coordinates (degrees clockwise from +Y; right-of-center open ocean channel)
SUN_AZIMUTH_DEG = 9.0
SUN_ELEVATION_DEG = 6.0

# Exact periodic Gerstner wave components:
# (dir_x, dir_y, wavelength_m, amplitude_m, steepness_q, temporal_harmonic_k, phase_offset)
# Every temporal_harmonic_k is an integer so frame 120 wraps seamlessly to frame 1 with zero jump.
GERSTNER_WAVES = [
    (-0.14, -0.990, 21.0, 0.190, 0.28, 1, 0.4),
    (0.36, -0.933, 12.8, 0.108, 0.24, 1, 1.9),
    (-0.52, -0.854, 8.4, 0.062, 0.22, 2, 3.1),
    (0.24, -0.970, 5.2, 0.042, 0.21, 2, 0.8),
    (-0.38, -0.925, 4.1, 0.030, 0.18, 2, 3.9),
    (0.62, 0.785, 6.4, 0.024, 0.16, 2, 4.5),
    (-0.32, -0.947, 2.9, 0.022, 0.16, 3, 2.2),
    (0.46, -0.888, 2.0, 0.015, 0.14, 3, 5.1),
    (-0.18, -0.984, 1.4, 0.010, 0.12, 4, 1.2),
]


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    poster_only = "--poster-only" in argv
    samples = DEFAULT_SAMPLES
    if "--samples" in argv:
        idx = argv.index("--samples")
        if idx + 1 < len(argv):
            samples = int(argv[idx + 1])
    return poster_only, samples


def find_sunset_hdri():
    """Return path to CC0 sunset HDRI if scouted into blender/assets/."""
    for name in ("sky_sunset.exr", "sky_sunset.hdr"):
        candidate = ASSETS_DIR / name
        if candidate.exists() and candidate.stat().st_size > 10_000:
            return candidate
    return None


def detect_hdri_sun_azimuth_rad(img) -> float:
    """Locate the brightest sun direction in an equirectangular HDRI and return its longitude (rad)."""
    w, h = img.size[0], img.size[1]
    if w == 0 or h == 0:
        return 0.0
    pixels = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(pixels)
    rgba = pixels.reshape((h, w, 4))
    # Only search upper hemisphere (top half of image: rows h//2 .. h-1 in Blender bottom-up pixel order)
    upper = rgba[h // 2 :, :, :3]
    lum = 0.2126 * upper[:, :, 0] + 0.7152 * upper[:, :, 1] + 0.0722 * upper[:, :, 2]
    # Smooth slightly over columns to avoid single hot pixel noise
    flat_idx = int(np.argmax(lum))
    _, col = divmod(flat_idx, w)
    # In Blender Equirectangular Environment Texture:
    # u = col / w in [0, 1] maps to azimuth around Z. Empirically +X is u=0.5, +Y is u=0.75 (or u=0.25 depending on sign).
    # Standard Blender ShaderNodeTexEnvironment: phi = (u - 0.5) * 2*pi, direction = (-cos(phi), -sin(phi)) -> let's use exact formula:
    # u = 0.0 -> -X, u = 0.25 -> +Y, u = 0.5 -> +X, u = 0.75 -> -Y
    u = (col + 0.5) / float(w)
    # Direction in world space for rotation_z = 0:
    # atan2(y, x) = (0.5 - u) * 2*pi  => u=0.25 gives +pi/2 (+Y), u=0.5 gives 0 (+X), u=0.75 gives -pi/2 (-Y)
    return (0.5 - u) * 2.0 * math.pi


def setup_golden_hour_world(scene):
    """Build golden-hour sky world using CC0 sunset HDRI (if available) or Blender 5.4 Multiple-Scattering sky."""
    world = bpy.data.worlds.new("GoldenHourOceanWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (900, 0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (650, 0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    hdri_path = find_sunset_hdri()
    sun_az_rad = math.radians(SUN_AZIMUTH_DEG)

    if hdri_path is not None:
        print(f"[ocean] Using CC0 sunset HDRI: {hdri_path}")
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-600, 0)
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.location = (-380, 0)
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.location = (-120, 0)
        img = bpy.data.images.load(str(hdri_path), check_existing=True)
        env.image = img

        # Align HDRI brightest sun direction toward desired scene azimuth (+Y rotated by SUN_AZIMUTH_DEG clockwise)
        detected_angle = detect_hdri_sun_azimuth_rad(img)
        target_angle = math.pi * 0.5 - sun_az_rad  # +Y is pi/2; clockwise toward +X decreases angle
        rot_z = detected_angle - target_angle
        mapping.inputs["Rotation"].default_value = (0.0, 0.0, rot_z)
        print(
            f"[ocean] HDRI sun detected at {math.degrees(detected_angle):.1f} deg; "
            f"applying Mapping rot_z={math.degrees(rot_z):.1f} deg"
        )

        # Rich golden-hour color grade: deepen twilight-cerulean upper sky & warm amber horizon glow
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.location = (140, 60)
        hsv.inputs["Saturation"].default_value = 1.28
        hsv.inputs["Value"].default_value = 0.94

        # Elevation-based sky warmth tint (subtle twilight cobalt high up, rich golden amber near horizon)
        sep_sky = nt.nodes.new("ShaderNodeSeparateXYZ")
        sep_sky.location = (-380, -240)
        nt.links.new(tex_coord.outputs["Generated"], sep_sky.inputs["Vector"])

        sky_tint = nt.nodes.new("ShaderNodeValToRGB")
        sky_tint.location = (-120, -240)
        sky_tint.color_ramp.interpolation = "EASE"
        sky_tint.color_ramp.elements[0].position = 0.00
        sky_tint.color_ramp.elements[0].color = (1.12, 0.92, 0.74, 1.0)  # warm golden-apricot horizon
        e_mid = sky_tint.color_ramp.elements.new(0.14)
        e_mid.color = (1.02, 0.96, 0.94, 1.0)  # soft rose-peach mid sky
        sky_tint.color_ramp.elements[1].position = 0.36
        sky_tint.color_ramp.elements[1].color = (0.68, 0.80, 1.05, 1.0)  # serene deep twilight-cerulean zenith
        nt.links.new(sep_sky.outputs["Z"], sky_tint.inputs["Fac"])

        tint_mul = nt.nodes.new("ShaderNodeMix")
        tint_mul.data_type = "RGBA"
        tint_mul.blend_type = "MULTIPLY"
        tint_mul.location = (400, 0)
        tint_mul.inputs["Factor"].default_value = 0.85

        nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], tint_mul.inputs["A"])
        nt.links.new(sky_tint.outputs["Color"], tint_mul.inputs["B"])
        nt.links.new(tint_mul.outputs["Result"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.56
        return True

    print("[ocean] No local sunset HDRI found yet; using Blender 5.4 MULTIPLE_SCATTERING sky + procedural golden cirrus.")
    # Physical Multiple-Scattering Sunset Sky
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.location = (-400, 180)
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_size = math.radians(1.65)
    sky.sun_intensity = 1.15
    sky.sun_elevation = math.radians(SUN_ELEVATION_DEG)
    # In Blender ShaderNodeTexSky, sun_rotation=0 puts sun at -Y, sun_rotation=pi puts sun at +Y.
    sky.sun_rotation = math.pi + sun_az_rad
    sky.altitude = 15.0
    sky.air_density = 1.35
    sky.aerosol_density = 2.85
    sky.ozone_density = 2.6

    # Procedural high-altitude wispy golden-apricot cirrus clouds layered over sky dome
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-950, -240)
    sep_xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_xyz.location = (-740, -240)
    nt.links.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])

    # Project ray onto cloud dome plane (x / max(z, 0.06), y / max(z, 0.06))
    z_clamp = nt.nodes.new("ShaderNodeMath")
    z_clamp.operation = "MAXIMUM"
    z_clamp.inputs[1].default_value = 0.055
    nt.links.new(sep_xyz.outputs["Z"], z_clamp.inputs[0])

    x_div = nt.nodes.new("ShaderNodeMath")
    x_div.operation = "DIVIDE"
    nt.links.new(sep_xyz.outputs["X"], x_div.inputs[0])
    nt.links.new(z_clamp.outputs["Value"], x_div.inputs[1])

    y_div = nt.nodes.new("ShaderNodeMath")
    y_div.operation = "DIVIDE"
    nt.links.new(sep_xyz.outputs["Y"], y_div.inputs[0])
    nt.links.new(z_clamp.outputs["Value"], y_div.inputs[1])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(x_div.outputs["Value"], comb.inputs["X"])
    nt.links.new(y_div.outputs["Value"], comb.inputs["Y"])
    comb.inputs["Z"].default_value = 0.0

    cloud_map = nt.nodes.new("ShaderNodeMapping")
    cloud_map.inputs["Scale"].default_value = (0.28, 0.62, 1.0)
    cloud_map.inputs["Location"].default_value = (1.4, -0.6, 0.0)
    nt.links.new(comb.outputs["Vector"], cloud_map.inputs["Vector"])

    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 1.35
    noise_macro.inputs["Detail"].default_value = 7.0
    noise_macro.inputs["Roughness"].default_value = 0.58
    noise_macro.inputs["Distortion"].default_value = 0.55
    nt.links.new(cloud_map.outputs["Vector"], noise_macro.inputs["Vector"])

    cloud_ramp = nt.nodes.new("ShaderNodeValToRGB")
    cloud_ramp.color_ramp.elements[0].position = 0.48
    cloud_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cloud_ramp.color_ramp.elements[1].position = 0.78
    cloud_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(noise_macro.outputs["Fac"], cloud_ramp.inputs["Fac"])

    # Fade clouds smoothly near horizon (z < 0.04) and overhead
    elev_mask = nt.nodes.new("ShaderNodeMapRange")
    elev_mask.clamp = True
    elev_mask.inputs["From Min"].default_value = 0.03
    elev_mask.inputs["From Max"].default_value = 0.16
    elev_mask.inputs["To Min"].default_value = 0.0
    elev_mask.inputs["To Max"].default_value = 0.55
    nt.links.new(sep_xyz.outputs["Z"], elev_mask.inputs["Value"])

    cloud_fac = nt.nodes.new("ShaderNodeMath")
    cloud_fac.operation = "MULTIPLY"
    nt.links.new(cloud_ramp.outputs["Color"], cloud_fac.inputs[0])
    nt.links.new(elev_mask.outputs["Result"], cloud_fac.inputs[1])

    # Warm sunlit cloud color: glowing apricot-gold near sun horizon, soft dusty rose-peach higher up
    cloud_tint = nt.nodes.new("ShaderNodeValToRGB")
    cloud_tint.color_ramp.elements[0].position = 0.04
    cloud_tint.color_ramp.elements[0].color = (2.2, 0.88, 0.34, 1.0)
    el_mid = cloud_tint.color_ramp.elements.new(0.22)
    el_mid.color = (1.15, 0.44, 0.28, 1.0)
    cloud_tint.color_ramp.elements[1].position = 0.55
    cloud_tint.color_ramp.elements[1].color = (0.34, 0.24, 0.32, 1.0)
    nt.links.new(sep_xyz.outputs["Z"], cloud_tint.inputs["Fac"])

    mix_sky = nt.nodes.new("ShaderNodeMix")
    mix_sky.data_type = "RGBA"
    mix_sky.location = (380, 60)
    nt.links.new(cloud_fac.outputs["Value"], mix_sky.inputs["Factor"])
    nt.links.new(sky.outputs["Color"], mix_sky.inputs["A"])
    nt.links.new(cloud_tint.outputs["Color"], mix_sky.inputs["B"])

    nt.links.new(mix_sky.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.72
    return False


def setup_compositor(scene):
    """Gentle photographic golden-hour Bloom halation (Blender 5.4 socket-based Glare API)."""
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

        # Blender 5.4 uses input sockets on CompositorNodeGlare (setting legacy attrs no-ops & leaves Streaks!)
        if "Type" in glare.inputs:
            glare.inputs["Type"].default_value = "Bloom"
        if "Quality" in glare.inputs:
            glare.inputs["Quality"].default_value = "High"
        if "Threshold" in glare.inputs:
            glare.inputs["Threshold"].default_value = 3.2
        if "Smoothness" in glare.inputs:
            glare.inputs["Smoothness"].default_value = 0.35
        if "Clamp" in glare.inputs:
            glare.inputs["Clamp"].default_value = True
        if "Maximum" in glare.inputs:
            glare.inputs["Maximum"].default_value = 16.0
        if "Strength" in glare.inputs:
            glare.inputs["Strength"].default_value = 0.22
        if "Size" in glare.inputs:
            glare.inputs["Size"].default_value = 0.62
        if "Tint" in glare.inputs:
            glare.inputs["Tint"].default_value = (1.0, 0.88, 0.72, 1.0)

        nt.links.new(rl.outputs[0], glare.inputs[0])
        nt.links.new(glare.outputs[0], out.inputs[0])
    except Exception as exc:
        print(f"[ocean] Compositor skipped: {exc}")


def build_ocean_grid(nx=210, ny=210):
    """Build a perspective-graded trapezoidal ocean mesh dense in foreground and stretching smoothly to 520m."""
    t_y = np.linspace(0.0, 1.0, ny, dtype=np.float64)
    y_vals = -14.0 + 534.0 * (t_y ** 2.25)  # -14m .. +520m

    t_x = np.linspace(-1.0, 1.0, nx, dtype=np.float64)
    # Non-linear x spacing concentrates detail near the central sun-path corridor
    x_shaped = np.sign(t_x) * (0.55 * np.abs(t_x) + 0.45 * (np.abs(t_x) ** 1.65))

    y_grid = np.repeat(y_vals[:, None], nx, axis=1)
    half_width = 24.0 + 0.88 * np.maximum(0.0, y_vals + 14.0)
    x_grid = half_width[:, None] * x_shaped[None, :]

    x0 = x_grid.ravel()
    y0 = y_grid.ravel()
    z0 = np.zeros_like(x0)

    verts = np.column_stack((x0, y0, z0)).tolist()
    faces = []
    for iy in range(ny - 1):
        row = iy * nx
        nxt = row + nx
        for ix in range(nx - 1):
            faces.append((row + ix, row + ix + 1, nxt + ix + 1, nxt + ix))

    mesh = bpy.data.meshes.new("TranquilOceanMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()

    obj = bpy.data.objects.new("TranquilOcean", mesh)
    bpy.context.collection.objects.link(obj)
    return obj, x0, y0


def eval_gerstner_arrays(x0: np.ndarray, y0: np.ndarray, phase: float):
    """Evaluate exact periodic Gerstner displacement over NumPy vertex arrays."""
    dx = np.zeros_like(x0)
    dy = np.zeros_like(y0)
    dz = np.zeros_like(x0)

    # Smooth distance attenuation past y=160m so far horizon remains razor-serene
    dist_fade = np.exp(-np.maximum(0.0, (y0 - 140.0) / 210.0) ** 2)

    for wx, wy, wl, amp, steep, harm_k, ph0 in GERSTNER_WAVES:
        k_wave = 2.0 * math.pi / wl
        theta = k_wave * (wx * x0 + wy * y0) - harm_k * phase + ph0
        c = np.cos(theta)
        s = np.sin(theta)
        qa = steep * amp * dist_fade
        dx += qa * wx * c
        dy += qa * wy * c
        dz += (amp * dist_fade) * s

    coords = np.empty((x0.size, 3), dtype=np.float32)
    coords[:, 0] = x0 + dx
    coords[:, 1] = y0 + dy
    coords[:, 2] = dz
    return coords


def eval_gerstner_point(x: float, y: float, phase: float):
    """Evaluate ocean height and surface normal at a single (x, y) point for buoyant boat motion."""
    eps = 0.85
    pts_x = np.array([x, x + eps, x - eps, x, x], dtype=np.float64)
    pts_y = np.array([y, y, y, y + eps, y - eps], dtype=np.float64)
    coords = eval_gerstner_arrays(pts_x, pts_y, phase)
    z_c = float(coords[0, 2])
    dz_dx = float((coords[1, 2] - coords[2, 2]) / (2.0 * eps))
    dz_dy = float((coords[3, 2] - coords[4, 2]) / (2.0 * eps))
    normal = Vector((-dz_dx, -dz_dy, 1.0)).normalized()
    return z_c, normal


def make_ocean_material():
    """Physically accurate calm deep teal-blue ocean with turquoise crest scatter & seamless dual-phase micro-ripples."""
    mat = bpy.data.materials.new("GoldenHourOceanMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (1150, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (820, 0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Roughness"].default_value = 0.030
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.52
    # Pure single-interface physical water (NO unbumped clearcoat glazing over the ripples!)
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.28
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.18
    if "Subsurface Radius" in bsdf.inputs:
        bsdf.inputs["Subsurface Radius"].default_value = (0.04, 0.62, 0.78)

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Height-driven deep ocean teal-sapphire -> translucent turquoise wave crests
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-950, 320)
    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_pos.location = (-740, 320)
    nt.links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])

    crest_ramp = nt.nodes.new("ShaderNodeValToRGB")
    crest_ramp.location = (-360, 320)
    crest_ramp.color_ramp.interpolation = "B_SPLINE"
    crest_ramp.color_ramp.elements[0].position = 0.22
    crest_ramp.color_ramp.elements[0].color = (0.001, 0.011, 0.026, 1.0)  # deep midnight ocean trough
    e_mid = crest_ramp.color_ramp.elements.new(0.56)
    e_mid.color = (0.003, 0.032, 0.056, 1.0)  # rich deep coastal teal-blue
    crest_ramp.color_ramp.elements[1].position = 0.88
    crest_ramp.color_ramp.elements[1].color = (0.016, 0.148, 0.148, 1.0)  # translucent turquoise crest scatter

    z_map = nt.nodes.new("ShaderNodeMapRange")
    z_map.location = (-550, 320)
    z_map.clamp = True
    z_map.inputs["From Min"].default_value = -0.22
    z_map.inputs["From Max"].default_value = 0.26
    nt.links.new(sep_pos.outputs["Z"], z_map.inputs["Value"])
    nt.links.new(z_map.outputs["Result"], crest_ramp.inputs["Fac"])
    nt.links.new(crest_ramp.outputs["Color"], bsdf.inputs["Base Color"])

    # Seamless looping dual-phase drifting ripples (Layer A + Layer B with sin^2 + cos^2 = 1)
    val_off_a = nt.nodes.new("ShaderNodeValue")
    val_off_a.name = "RippleOffsetA"
    val_off_a.location = (-950, -60)
    val_off_b = nt.nodes.new("ShaderNodeValue")
    val_off_b.name = "RippleOffsetB"
    val_off_b.location = (-950, -180)
    val_weight_b = nt.nodes.new("ShaderNodeValue")
    val_weight_b.name = "RippleWeightB"
    val_weight_b.location = (-950, -300)

    def make_drift_vec(val_node, y_loc, drift_x, drift_y):
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        comb.location = (-740, y_loc)
        mx = nt.nodes.new("ShaderNodeMath")
        mx.operation = "MULTIPLY"
        mx.inputs[1].default_value = drift_x
        my = nt.nodes.new("ShaderNodeMath")
        my.operation = "MULTIPLY"
        my.inputs[1].default_value = drift_y
        nt.links.new(val_node.outputs[0], mx.inputs[0])
        nt.links.new(val_node.outputs[0], my.inputs[0])
        nt.links.new(mx.outputs[0], comb.inputs["X"])
        nt.links.new(my.outputs[0], comb.inputs["Y"])

        vadd = nt.nodes.new("ShaderNodeVectorMath")
        vadd.operation = "ADD"
        vadd.location = (-540, y_loc)
        nt.links.new(geom.outputs["Position"], vadd.inputs[0])
        nt.links.new(comb.outputs["Vector"], vadd.inputs[1])
        return vadd.outputs["Vector"]

    vec_a = make_drift_vec(val_off_a, -60, 0.35, 1.85)
    vec_b = make_drift_vec(val_off_b, -220, 0.35, 1.85)

    def make_ripple_layer(vec_out, y_loc, scale_broad, scale_med, scale_fine, scale_micro):
        # Stretched anisotropically across the swell direction for realistic wind-driven ripples from near to far
        scale_vec = nt.nodes.new("ShaderNodeVectorMath")
        scale_vec.operation = "MULTIPLY"
        scale_vec.inputs[1].default_value = (0.44, 1.65, 1.0)
        scale_vec.location = (-360, y_loc)
        nt.links.new(vec_out, scale_vec.inputs[0])

        n_broad = nt.nodes.new("ShaderNodeTexNoise")
        n_broad.location = (-160, y_loc + 190)
        n_broad.inputs["Scale"].default_value = scale_broad
        n_broad.inputs["Detail"].default_value = 5.5
        n_broad.inputs["Roughness"].default_value = 0.56
        n_broad.inputs["Distortion"].default_value = 0.22
        nt.links.new(scale_vec.outputs["Vector"], n_broad.inputs["Vector"])

        n_med = nt.nodes.new("ShaderNodeTexNoise")
        n_med.location = (-160, y_loc + 50)
        n_med.inputs["Scale"].default_value = scale_med
        n_med.inputs["Detail"].default_value = 6.5
        n_med.inputs["Roughness"].default_value = 0.58
        n_med.inputs["Distortion"].default_value = 0.28
        nt.links.new(scale_vec.outputs["Vector"], n_med.inputs["Vector"])

        n_fine = nt.nodes.new("ShaderNodeTexNoise")
        n_fine.location = (-160, y_loc - 90)
        n_fine.inputs["Scale"].default_value = scale_fine
        n_fine.inputs["Detail"].default_value = 5.5
        n_fine.inputs["Roughness"].default_value = 0.54
        nt.links.new(scale_vec.outputs["Vector"], n_fine.inputs["Vector"])

        n_micro = nt.nodes.new("ShaderNodeTexNoise")
        n_micro.location = (-160, y_loc - 230)
        n_micro.inputs["Scale"].default_value = scale_micro
        n_micro.inputs["Detail"].default_value = 3.5
        n_micro.inputs["Roughness"].default_value = 0.50
        nt.links.new(scale_vec.outputs["Vector"], n_micro.inputs["Vector"])

        mix_0 = nt.nodes.new("ShaderNodeMath")
        mix_0.operation = "MULTIPLY_ADD"
        mix_0.location = (20, y_loc + 80)
        mix_0.inputs[1].default_value = 0.65
        nt.links.new(n_med.outputs["Fac"], mix_0.inputs[0])
        nt.links.new(n_broad.outputs["Fac"], mix_0.inputs[2])

        mix_1 = nt.nodes.new("ShaderNodeMath")
        mix_1.operation = "MULTIPLY_ADD"
        mix_1.location = (120, y_loc)
        mix_1.inputs[1].default_value = 0.36
        nt.links.new(n_fine.outputs["Fac"], mix_1.inputs[0])
        nt.links.new(mix_0.outputs["Value"], mix_1.inputs[2])

        mix_2 = nt.nodes.new("ShaderNodeMath")
        mix_2.operation = "MULTIPLY_ADD"
        mix_2.location = (230, y_loc)
        mix_2.inputs[1].default_value = 0.16
        nt.links.new(n_micro.outputs["Fac"], mix_2.inputs[0])
        nt.links.new(mix_1.outputs["Value"], mix_2.inputs[2])
        return mix_2.outputs["Value"]

    rip_a = make_ripple_layer(vec_a, -20, scale_broad=0.19, scale_med=0.52, scale_fine=1.85, scale_micro=5.6)
    rip_b = make_ripple_layer(vec_b, -360, scale_broad=0.19, scale_med=0.52, scale_fine=1.85, scale_micro=5.6)

    rip_mix = nt.nodes.new("ShaderNodeMix")
    rip_mix.data_type = "FLOAT"
    rip_mix.location = (360, -140)
    nt.links.new(val_weight_b.outputs[0], rip_mix.inputs["Factor"])
    nt.links.new(rip_a, rip_mix.inputs["A"])
    nt.links.new(rip_b, rip_mix.inputs["B"])

    # Maintain crisp midground & horizon wave shimmer (avoiding flat glassy patches around midground swells)
    cam_data = nt.nodes.new("ShaderNodeCameraData")
    cam_data.location = (40, -520)
    bump_fade = nt.nodes.new("ShaderNodeMapRange")
    bump_fade.location = (280, -520)
    bump_fade.clamp = True
    bump_fade.inputs["From Min"].default_value = 18.0
    bump_fade.inputs["From Max"].default_value = 420.0
    bump_fade.inputs["To Min"].default_value = 0.37
    bump_fade.inputs["To Max"].default_value = 0.27
    nt.links.new(cam_data.outputs["View Z Depth"], bump_fade.inputs["Value"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (560, -180)
    bump.inputs["Distance"].default_value = 0.145
    nt.links.new(bump_fade.outputs["Result"], bump.inputs["Strength"])
    nt.links.new(rip_mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Subtle micro-roughness variation so golden specular sparkles dance organically
    rough_map = nt.nodes.new("ShaderNodeMapRange")
    rough_map.location = (560, 40)
    rough_map.clamp = True
    rough_map.inputs["From Min"].default_value = 0.65
    rough_map.inputs["From Max"].default_value = 1.65
    rough_map.inputs["To Min"].default_value = 0.022
    rough_map.inputs["To Max"].default_value = 0.048
    nt.links.new(rip_mix.outputs["Result"], rough_map.inputs["Value"])
    nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])

    return mat, val_off_a, val_off_b, val_weight_b


def _fbm_2d(u: np.ndarray, v: np.ndarray, seed: int, octaves: int = 5, ridged: bool = False):
    """Deterministic multi-octave periodic-free 2D trigonometric fBm / ridged noise in NumPy."""
    rng = np.random.default_rng(seed)
    val = np.zeros_like(u)
    amp = 1.0
    freq = 1.0
    norm = 0.0
    for _ in range(octaves):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        ang2 = ang + rng.uniform(0.8, 2.1)
        p1 = rng.uniform(0.0, 2.0 * math.pi)
        p2 = rng.uniform(0.0, 2.0 * math.pi)
        w1 = np.sin((u * math.cos(ang) + v * math.sin(ang)) * freq * 3.1 + p1)
        w2 = np.cos((u * math.cos(ang2) + v * math.sin(ang2)) * freq * 2.7 + p2)
        layer = 0.5 * (w1 * w2 + 1.0)
        if ridged:
            layer = 1.0 - np.abs(2.0 * layer - 1.0)
            layer = layer ** 1.45
        val += amp * layer
        norm += amp
        amp *= 0.52
        freq *= 2.08
    return val / max(norm, 1e-6)


def build_coastal_island(
    name: str,
    center_xy,
    size_xy,
    peak_height: float,
    seed: int,
    mat,
    nx: int = 136,
    ny: int = 86,
    ridge_skew: float = 0.0,
    steepness: float = 1.35,
):
    """Sculpt an organic mountainous coastal headland/island tapering cleanly beneath the waterline."""
    cx, cy = center_xy
    sx, sy = size_xy
    u = np.linspace(-1.0, 1.0, nx)
    v = np.linspace(-1.0, 1.0, ny)
    uu, vv = np.meshgrid(u, v)

    # Slight organic spine curve along the headland
    vv_curved = vv - ridge_skew * (uu ** 2 - 0.35)
    r2 = (uu ** 2) + (vv_curved ** 2)
    envelope = np.clip(1.0 - r2, 0.0, 1.0) ** steepness

    # Combine ridged mountain spine with broad coastal undulations
    ridge = _fbm_2d(uu * 1.45, vv_curved * 1.45, seed=seed, octaves=5, ridged=True)
    broad = _fbm_2d(uu * 0.9, vv_curved * 0.9, seed=seed + 101, octaves=4, ridged=False)
    detail = _fbm_2d(uu * 3.6, vv_curved * 3.6, seed=seed + 211, octaves=3, ridged=True)

    height = envelope * peak_height * (0.42 + 0.58 * ridge) * (0.72 + 0.45 * broad) + envelope * peak_height * 0.10 * detail
    # Sink coastline smoothly below sea level so there are never floating edges
    z = height - 2.4 * (1.0 - np.clip(envelope * 3.5, 0.0, 1.0))

    x = cx + uu * (sx * 0.5)
    y = cy + vv * (sy * 0.5)

    verts = np.column_stack((x.ravel(), y.ravel(), z.ravel())).tolist()
    faces = []
    for iy in range(ny - 1):
        row = iy * nx
        nxt = row + nx
        for ix in range(nx - 1):
            faces.append((row + ix, row + ix + 1, nxt + ix + 1, nxt + ix))

    mesh = bpy.data.meshes.new(f"{name}Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def make_coastal_mountain_material():
    """Dark pine-slate coastal cliffs & forested ridges with physically inspired golden-hour aerial perspective."""
    mat = bpy.data.materials.new("CoastalHeadlandMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (1150, 0)

    # Terrain surface BSDF (dark pine forest on gentler slopes, weathered dark basalt rock on steep cliffs)
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-900, 260)

    sep_norm = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_norm.location = (-680, 340)
    nt.links.new(geom.outputs["Normal"], sep_norm.inputs["Vector"])

    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_pos.location = (-680, 120)
    nt.links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])

    rock_noise = nt.nodes.new("ShaderNodeTexNoise")
    rock_noise.location = (-680, -100)
    rock_noise.inputs["Scale"].default_value = 0.14
    rock_noise.inputs["Detail"].default_value = 7.0
    rock_noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(geom.outputs["Position"], rock_noise.inputs["Vector"])

    slope_ramp = nt.nodes.new("ShaderNodeValToRGB")
    slope_ramp.location = (-400, 340)
    slope_ramp.color_ramp.elements[0].position = 0.55
    slope_ramp.color_ramp.elements[0].color = (0.018, 0.024, 0.036, 1.0)  # cool dark coastal slate cliff
    slope_ramp.color_ramp.elements[1].position = 0.84
    slope_ramp.color_ramp.elements[1].color = (0.011, 0.028, 0.036, 1.0)  # deep coastal pine-blue forest
    nt.links.new(sep_norm.outputs["Z"], slope_ramp.inputs["Fac"])

    terrain_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    terrain_bsdf.location = (140, 260)
    terrain_bsdf.inputs["Roughness"].default_value = 0.88
    nt.links.new(slope_ramp.outputs["Color"], terrain_bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-120, -60)
    bump.inputs["Strength"].default_value = 0.38
    bump.inputs["Distance"].default_value = 0.6
    nt.links.new(rock_noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], terrain_bsdf.inputs["Normal"])

    # Aerial Perspective / Warm Golden Atmospheric Haze (distinct depth layers across near/mid/far islands!)
    cam_data = nt.nodes.new("ShaderNodeCameraData")
    cam_data.location = (-680, -340)

    dist_haze = nt.nodes.new("ShaderNodeMapRange")
    dist_haze.location = (-400, -340)
    dist_haze.clamp = True
    dist_haze.interpolation_type = "SMOOTHSTEP"
    dist_haze.inputs["From Min"].default_value = 115.0
    dist_haze.inputs["From Max"].default_value = 365.0
    dist_haze.inputs["To Min"].default_value = 0.14
    dist_haze.inputs["To Max"].default_value = 0.88
    nt.links.new(cam_data.outputs["View Z Depth"], dist_haze.inputs["Value"])

    # Extra low-altitude sea mist hugging the waterline (z in 0..10m)
    low_mist = nt.nodes.new("ShaderNodeMapRange")
    low_mist.location = (-400, -560)
    low_mist.clamp = True
    low_mist.inputs["From Min"].default_value = 0.2
    low_mist.inputs["From Max"].default_value = 12.0
    low_mist.inputs["To Min"].default_value = 0.22
    low_mist.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_pos.outputs["Z"], low_mist.inputs["Value"])

    haze_total = nt.nodes.new("ShaderNodeMath")
    haze_total.operation = "ADD"
    haze_total.use_clamp = True
    haze_total.location = (-120, -380)
    nt.links.new(dist_haze.outputs["Result"], haze_total.inputs[0])
    nt.links.new(low_mist.outputs["Result"], haze_total.inputs[1])

    # Azimuth-dependent atmospheric tint: warm amber-gold near the sun channel, misty pine-blue/lavender further out
    x_shift = nt.nodes.new("ShaderNodeMath")
    x_shift.operation = "SUBTRACT"
    x_shift.inputs[1].default_value = 42.0  # approximate sun X along the distant horizon
    x_shift.location = (-560, -760)
    nt.links.new(sep_pos.outputs["X"], x_shift.inputs[0])

    x_abs = nt.nodes.new("ShaderNodeMath")
    x_abs.operation = "ABSOLUTE"
    x_abs.location = (-380, -760)
    nt.links.new(x_shift.outputs["Value"], x_abs.inputs[0])

    az_fac = nt.nodes.new("ShaderNodeMapRange")
    az_fac.location = (-180, -760)
    az_fac.clamp = True
    az_fac.inputs["From Min"].default_value = 18.0
    az_fac.inputs["From Max"].default_value = 165.0
    nt.links.new(x_abs.outputs["Value"], az_fac.inputs["Value"])

    haze_color = nt.nodes.new("ShaderNodeMix")
    haze_color.data_type = "RGBA"
    haze_color.location = (100, -680)
    haze_color.inputs["A"].default_value = (0.82, 0.45, 0.24, 1.0)  # warm sunlit golden-peach mist near sun
    haze_color.inputs["B"].default_value = (0.14, 0.20, 0.32, 1.0)  # calm misty coastal pine-indigo
    nt.links.new(az_fac.outputs["Result"], haze_color.inputs["Factor"])

    # Soft self-lit atmospheric scatter shader so distant layers dissolve gracefully into the golden horizon
    haze_emit = nt.nodes.new("ShaderNodeEmission")
    haze_emit.location = (380, -520)
    haze_emit.inputs["Strength"].default_value = 0.60
    nt.links.new(haze_color.outputs["Result"], haze_emit.inputs["Color"])

    mix_shader = nt.nodes.new("ShaderNodeMixShader")
    mix_shader.location = (820, 0)
    nt.links.new(haze_total.outputs["Value"], mix_shader.inputs["Fac"])
    nt.links.new(terrain_bsdf.outputs["BSDF"], mix_shader.inputs[1])
    nt.links.new(haze_emit.outputs["Emission"], mix_shader.inputs[2])
    nt.links.new(mix_shader.outputs["Shader"], out.inputs["Surface"])

    return mat


def add_mist_ribbon(name: str, location, width: float, height: float, color, strength: float, max_alpha: float, seed_off: float):
    """Add a soft feathered coastal mist card hugging distant headlands (fast, zero volumetric noise)."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width, height, 1.0)
    obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    obj.visible_shadow = False

    mat = bpy.data.materials.new(f"{name}Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color, 1.0)
    emit.inputs["Strength"].default_value = strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Horizontal soft fade (0 at edges, 1 in center)
    h_ramp = nt.nodes.new("ShaderNodeValToRGB")
    h_ramp.color_ramp.interpolation = "EASE"
    h_ramp.color_ramp.elements[0].position = 0.02
    h_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e_hm = h_ramp.color_ramp.elements.new(0.5)
    e_hm.color = (1.0, 1.0, 1.0, 1.0)
    h_ramp.color_ramp.elements[1].position = 0.98
    h_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["X"], h_ramp.inputs["Fac"])

    # Vertical soft fade (soft at bottom waterline, peaks low, dissolves gently upward)
    v_ramp = nt.nodes.new("ShaderNodeValToRGB")
    v_ramp.color_ramp.interpolation = "EASE"
    v_ramp.color_ramp.elements[0].position = 0.0
    v_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e_vm = v_ramp.color_ramp.elements.new(0.28)
    e_vm.color = (1.0, 1.0, 1.0, 1.0)
    v_ramp.color_ramp.elements[1].position = 0.95
    v_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Y"], v_ramp.inputs["Fac"])

    # Wispy noise modulation
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (2.8, 1.4, 1.0)
    mapping.inputs["Location"].default_value = (seed_off, 0.0, 0.0)
    nt.links.new(tc.outputs["UV"], mapping.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(h_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(v_ramp.outputs["Color"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(noise.outputs["Fac"], m2.inputs[1])

    m3 = nt.nodes.new("ShaderNodeMath")
    m3.operation = "MULTIPLY"
    m3.inputs[1].default_value = max_alpha
    nt.links.new(m2.outputs[0], m3.inputs[0])

    nt.links.new(m3.outputs[0], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    obj.data.materials.append(mat)
    return obj


def build_wooden_boat(location=(-11.2, 41.0, 0.0), yaw_deg=-42.0):
    """Build a serene handcrafted wooden coastal skiff with warm glowing bow lantern."""
    parent = bpy.data.objects.new("CoastalBoatRoot", None)
    bpy.context.collection.objects.link(parent)
    parent.location = location

    mat_wood = common.make_material(
        "WeatheredCedarWood",
        base_color=(0.022, 0.012, 0.008, 1.0),
        roughness=0.62,
        coat=0.14,
    )
    mat_trim = common.make_material(
        "DarkOakTrim",
        base_color=(0.014, 0.008, 0.005, 1.0),
        roughness=0.52,
    )
    mat_lantern = common.make_material(
        "BoatWarmLantern",
        base_color=(1.0, 0.42, 0.06, 1.0),
        roughness=0.2,
        emission_color=(1.0, 0.36, 0.04, 1.0),
        emission_strength=7.8,
    )

    # Sculpt graceful curved wooden skiff hull via parametric loft in bmesh
    bm = bmesh.new()
    n_len = 22
    n_prof = 11
    length = 3.5
    max_beam = 1.05
    depth = 0.44

    rings = []
    for i in range(n_len):
        t = i / (n_len - 1)  # 0 = stern, 1 = bow
        s = 2.0 * t - 1.0  # -1..+1
        y = s * (length * 0.5)
        # Graceful canoe/skiff taper (slightly fuller mid-aft, gracefully pointed bow)
        beam_fac = math.pow(max(0.0, 1.0 - s * s), 0.58)
        if s < -0.55:
            beam_fac = max(beam_fac, 0.24 * (1.0 - abs(s + 0.55) / 0.45))
        sheer_lift = 0.19 * (s * s) + (0.09 if s > 0 else 0.02) * (s * s)
        keel_rocker = 0.14 * (s * s)

        ring = []
        for j in range(n_prof):
            u = j / (n_prof - 1)  # 0..1 from port gunwale -> keel -> starboard gunwale
            ang = (u - 0.5) * math.pi  # -pi/2 .. +pi/2
            x = math.sin(ang) * (max_beam * 0.5) * beam_fac
            # U-shaped cross-section flaring gently to gunwale
            z = -0.18 + keel_rocker + (1.0 - math.cos(ang)) * (depth + sheer_lift)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    for i in range(n_len - 1):
        for j in range(n_prof - 1):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    hull_mesh = bpy.data.meshes.new("CoastalBoatHullMesh")
    bm.to_mesh(hull_mesh)
    bm.free()
    hull_mesh.polygons.foreach_set("use_smooth", [True] * len(hull_mesh.polygons))
    hull_mesh.update()

    hull = bpy.data.objects.new("CoastalBoatHull", hull_mesh)
    bpy.context.collection.objects.link(hull)
    hull.data.materials.append(mat_wood)
    solid = hull.modifiers.new("HullThickness", "SOLIDIFY")
    solid.thickness = 0.045
    solid.offset = -1.0
    hull.parent = parent

    # Two simple wooden thwarts (benches) inside the skiff
    for idx, (ty, tw) in enumerate([(-0.38, 0.85), (0.45, 0.80)]):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, ty, 0.18))
        bench = bpy.context.active_object
        bench.name = f"BoatBench_{idx}"
        bench.scale = (tw, 0.22, 0.04)
        bench.data.materials.append(mat_trim)
        bench.parent = parent

    # Short slender wooden bow post + hanging warm amber lantern for gentle human warmth
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.022, depth=0.62, location=(0.0, 1.32, 0.45))
    post = bpy.context.active_object
    post.name = "BoatLanternPost"
    post.rotation_euler = (math.radians(-10.0), 0.0, 0.0)
    post.data.materials.append(mat_trim)
    post.parent = parent

    # Lantern cap + glowing warm amber glass lantern + subtle resting oar
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.078, location=(0.0, 1.44, 0.72))
    lantern = bpy.context.active_object
    lantern.name = "BoatLanternGlow"
    lantern.scale = (0.88, 0.88, 1.25)
    lantern.data.materials.append(mat_lantern)
    lantern.parent = parent

    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.11, radius2=0.02, depth=0.08, location=(0.0, 1.44, 0.84))
    cap = bpy.context.active_object
    cap.name = "BoatLanternCap"
    cap.data.materials.append(mat_trim)
    cap.parent = parent

    # Resting wooden oar angled gently across the boat gunwale
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.024, depth=2.3, location=(0.24, -0.15, 0.34))
    oar = bpy.context.active_object
    oar.name = "BoatOar"
    oar.rotation_euler = (math.radians(84.0), math.radians(6.0), math.radians(14.0))
    oar.data.materials.append(mat_trim)
    oar.parent = parent

    # Tiny warm point light right at the bow lantern so it kisses the hull and dark water softly
    l_data = bpy.data.lights.new("BoatLanternLight", type="POINT")
    l_data.energy = 34.0
    l_data.color = (1.0, 0.42, 0.08)
    l_data.shadow_soft_size = 0.12
    l_obj = bpy.data.objects.new("BoatLanternLight", l_data)
    bpy.context.collection.objects.link(l_obj)
    l_obj.location = (0.0, 1.44, 0.70)
    l_obj.parent = parent

    parent.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    return parent, math.radians(yaw_deg)


def build_seabird(name: str, base_pos, scale: float = 0.55):
    """Build a subtle, graceful silhouetted coastal seabird (curved gull wings)."""
    mat_bird = common.make_material(
        f"{name}Mat",
        base_color=(0.04, 0.035, 0.042, 1.0),
        roughness=0.85,
    )
    bm = bmesh.new()
    # Sleek minimal curved V-wing silhouette
    pts = [
        (-1.45, -0.18, 0.08),
        (-0.85, 0.06, 0.22),
        (-0.32, 0.12, 0.14),
        (0.0, 0.28, 0.02),
        (0.32, 0.12, 0.14),
        (0.85, 0.06, 0.22),
        (1.45, -0.18, 0.08),
    ]
    pts_back = [
        (-1.42, -0.26, 0.07),
        (-0.82, -0.10, 0.19),
        (-0.30, -0.12, 0.09),
        (0.0, -0.34, 0.0),
        (0.30, -0.12, 0.09),
        (0.82, -0.10, 0.19),
        (1.42, -0.26, 0.07),
    ]
    v_front = [bm.verts.new(p) for p in pts]
    v_back = [bm.verts.new(p) for p in pts_back]
    for i in range(len(pts) - 1):
        bm.faces.new((v_front[i], v_front[i + 1], v_back[i + 1], v_back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = base_pos
    obj.scale = (scale, scale, scale)
    obj.data.materials.append(mat_bird)
    return obj


def main():
    poster_only, samples = parse_args()

    scene = common.reset_scene()
    common.configure_render(
        scene,
        WIDTH,
        HEIGHT,
        frames=FRAMES,
        fps=FPS,
        samples=samples,
        engine="CYCLES",
    )
    # Use balanced photographic AgX look for smooth sunset sky & golden water gradients
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -0.78

    # Allow clean transparent mist layers + crisp water reflections
    scene.cycles.max_bounces = 8
    scene.cycles.glossy_bounces = 5
    scene.cycles.transparent_max_bounces = 10
    scene.cycles.diffuse_bounces = 3

    used_hdri = setup_golden_hour_world(scene)
    setup_compositor(scene)

    # Only add an auxiliary SUN lamp in fallback mode (the CC0 HDRI already has an unclipped 58k-lum HDR sun!)
    if not used_hdri:
        sun_az = math.radians(SUN_AZIMUTH_DEG)
        sun_el = math.radians(SUN_ELEVATION_DEG)
        sun_dir = Vector((math.sin(sun_az) * math.cos(sun_el), math.cos(sun_az) * math.cos(sun_el), math.sin(sun_el)))
        sun_data = bpy.data.lights.new("GoldenHourSun", type="SUN")
        sun_data.energy = 1.6
        sun_data.color = (1.0, 0.60, 0.25)
        sun_data.angle = math.radians(1.5)
        sun_obj = bpy.data.objects.new("GoldenHourSun", sun_data)
        bpy.context.collection.objects.link(sun_obj)
        sun_obj.location = (0.0, 0.0, 40.0)
        sun_obj.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()

    # Build Ocean
    ocean_obj, x0, y0 = build_ocean_grid(nx=210, ny=210)
    ocean_mat, val_off_a, val_off_b, val_weight_b = make_ocean_material()
    ocean_obj.data.materials.append(ocean_mat)

    # Build Asymmetrical Layered Misty Coastal Headlands & Islands framing a wide open golden sea channel
    island_mat = make_coastal_mountain_material()
    build_coastal_island(
        "Headland_Left_Near",
        center_xy=(-94.0, 162.0),
        size_xy=(138.0, 76.0),
        peak_height=23.5,
        seed=17,
        mat=island_mat,
        ridge_skew=0.18,
        steepness=1.35,
    )
    build_coastal_island(
        "SeaStack_Left",
        center_xy=(-33.0, 138.0),
        size_xy=(14.5, 11.5),
        peak_height=5.2,
        seed=42,
        mat=island_mat,
        nx=40,
        ny=32,
        steepness=1.1,
    )
    build_coastal_island(
        "Island_Far_Left",
        center_xy=(-138.0, 325.0),
        size_xy=(235.0, 115.0),
        peak_height=45.0,
        seed=63,
        mat=island_mat,
        ridge_skew=0.12,
        steepness=1.25,
    )
    build_coastal_island(
        "Island_Mid_Horizon",
        center_xy=(-24.0, 388.0),
        size_xy=(118.0, 52.0),
        peak_height=13.5,
        seed=77,
        mat=island_mat,
        ridge_skew=0.06,
        steepness=1.45,
    )
    build_coastal_island(
        "Headland_Right_Far",
        center_xy=(152.0, 260.0),
        size_xy=(188.0, 92.0),
        peak_height=28.0,
        seed=31,
        mat=island_mat,
        ridge_skew=-0.16,
        steepness=1.3,
    )

    # Wide, ultra-subtle low sea-haze ribbons (no visible card edges)
    mist_ribbons = [
        (
            add_mist_ribbon(
                "Mist_Left_Coastal",
                location=(-85.0, 152.0, 4.2),
                width=220.0,
                height=12.0,
                color=(0.88, 0.52, 0.28),
                strength=0.42,
                max_alpha=0.12,
                seed_off=0.4,
            ),
            -85.0,
            1.6,
        ),
        (
            add_mist_ribbon(
                "Mist_Horizon_Glow",
                location=(20.0, 310.0, 7.5),
                width=480.0,
                height=20.0,
                color=(0.95, 0.58, 0.28),
                strength=0.46,
                max_alpha=0.10,
                seed_off=4.7,
            ),
            20.0,
            1.4,
        ),
    ]

    # Gentle silhouetted wooden skiff resting peacefully in the quiet left midground
    boat_base_x, boat_base_y = -12.4, 45.0
    boat_root, boat_yaw = build_wooden_boat(location=(boat_base_x, boat_base_y, 0.0), yaw_deg=-46.0)

    # 3 subtle distant gliding seabirds soaring gracefully against the warm golden-peach sky
    birds_spec = [
        ("Seabird_1", (-12.5, 62.0, 11.2), 0.56, 0.0),
        ("Seabird_2", (-8.8, 68.0, 12.6), 0.48, 1.9),
        ("Seabird_3", (-15.2, 74.0, 11.8), 0.42, 3.8),
    ]
    birds = [(build_seabird(n, pos, sc), Vector(pos), off) for (n, pos, sc, off) in birds_spec]

    # Contemplative low-angle horizon camera (places horizon near upper-third ~60%)
    cam = common.add_camera(
        "OceanHorizonCam",
        location=(0.0, -4.5, 2.75),
        target=(1.5, 160.0, 7.0),
        lens=40.0,
        use_dof=False,
    )
    cam.data.clip_start = 0.1
    cam.data.clip_end = 1500.0

    def animate(sc):
        u = (sc.frame_current - 1) / float(FRAMES)  # [0, 1) exact seamless loop
        phase = 2.0 * math.pi * u

        # 1. Periodic Gerstner ocean swell mesh
        coords = eval_gerstner_arrays(x0, y0, phase)
        ocean_obj.data.vertices.foreach_set("co", coords.ravel())
        ocean_obj.data.update()

        # 2. Seamless C1-smooth dual-phase drifting capillary micro-ripples:
        #    Layer A (offA = u) wraps at u=0/1 where weightA = sin^2(pi*u) = 0;
        #    Layer B (offB = (u+0.5)%1) wraps at u=0.5 where weightB = cos^2(pi*u) = 0!
        val_off_a.outputs[0].default_value = u
        val_off_b.outputs[0].default_value = (u + 0.5) % 1.0
        val_weight_b.outputs[0].default_value = math.cos(math.pi * u) ** 2

        # 3. Physically buoyant wooden boat following local ocean wave height + gentle pitch/roll
        z_boat, n_boat = eval_gerstner_point(boat_base_x, boat_base_y, phase)
        boat_root.location.x = boat_base_x + 0.08 * math.sin(phase)
        boat_root.location.y = boat_base_y + 0.06 * math.cos(phase)
        boat_root.location.z = z_boat + 0.02
        # Softly align boat up-vector with smoothed wave normal
        up_blend = Vector((0.0, 0.0, 1.0)).lerp(n_boat, 0.72).normalized()
        tilt_quat = Vector((0.0, 0.0, 1.0)).rotation_difference(up_blend)
        yaw_quat = Euler((0.0, 0.0, boat_yaw + 0.025 * math.sin(phase)), "XYZ").to_quaternion()
        boat_root.rotation_euler = (tilt_quat @ yaw_quat).to_euler()

        # 4. Gentle periodic horizontal mist breathing
        for mist_obj, base_x, amp_x in mist_ribbons:
            mist_obj.location.x = base_x + amp_x * math.sin(phase)

        # 5. Subtle circling/gliding distant seabirds
        for bird_obj, bpos, boff in birds:
            bird_obj.location.x = bpos.x + 1.35 * math.sin(phase + boff)
            bird_obj.location.y = bpos.y + 0.85 * math.cos(phase + boff)
            bird_obj.location.z = bpos.z + 0.28 * math.sin(2.0 * phase + boff)
            bird_obj.rotation_euler = (
                0.06 * math.sin(2.0 * phase + boff),
                0.14 * math.cos(phase + boff),
                math.radians(-18.0) + 0.12 * math.cos(phase + boff),
            )

        # 6. Slow meditative camera breathing
        cam.location.x = 0.0 + 0.14 * math.sin(phase)
        cam.location.y = -4.5 + 0.10 * math.cos(phase)
        cam.location.z = 2.75 + 0.08 * math.sin(phase)
        common.aim_at(cam, (1.5 + 0.22 * math.sin(phase), 160.0, 7.0 + 0.15 * math.cos(phase)))

    bpy.app.handlers.frame_change_pre.append(animate)
    animate(scene)

    poster_path = OUT_DIR / "pillar-research.webp"
    mp4_path = OUT_DIR / "pillar-research.mp4"
    poster_path.parent.mkdir(parents=True, exist_ok=True)

    if poster_only:
        scene.frame_set(1)
        scene.render.image_settings.media_type = "IMAGE"
        scene.render.image_settings.file_format = "WEBP"
        scene.render.image_settings.quality = 92
        scene.render.filepath = str(poster_path)
        bpy.ops.render.render(write_still=True)
        print(f"[ocean] Poster rendered to {poster_path}")
    else:
        common.render_video_and_poster(
            scene,
            mp4_path,
            poster_path,
            poster_frame=1,
            crf="HIGH",
        )
        print(f"[ocean] Full animation + poster rendered to {mp4_path}")


if __name__ == "__main__":
    main()
