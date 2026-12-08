"""Render Full HD (1920x1080) Mount Fuji at Golden Dawn with Calm Mirror Lake & Foreground Cherry Blossoms.

Outputs:
  - public/blender/hero-hybrid-ai.webp (1920x1080 poster frame)
  - public/blender/hero-hybrid-ai.mp4  (1920x1080, 120 frames @ 30fps, 4.0s exact seamless loop)

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python blender/render_hero_hybrid_ai.py -- --poster-only
  /Applications/Blender.app/Contents/MacOS/Blender --background --python blender/render_hero_hybrid_ai.py
"""

import argparse
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR / "assets"
OUT_DIR = SCRIPT_DIR.parent / "public" / "blender"

WIDTH = 1920
HEIGHT = 1080
FRAMES = 120
FPS = 30
DEFAULT_SAMPLES = 36


# ---------------------------------------------------------------------------
# Deterministic pure-Python multi-octave value & ridged noise (for terrain)
# ---------------------------------------------------------------------------
def _hash3(ix: int, iy: int, iz: int) -> float:
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0x7FFFFFFF) / 2147483647.0


def _fade(t: float) -> float:
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def value_noise_3d(x: float, y: float, z: float) -> float:
    ix = math.floor(x)
    iy = math.floor(y)
    iz = math.floor(z)
    fx = _fade(x - ix)
    fy = _fade(y - iy)
    fz = _fade(z - iz)

    c000 = _hash3(ix, iy, iz)
    c100 = _hash3(ix + 1, iy, iz)
    c010 = _hash3(ix, iy + 1, iz)
    c110 = _hash3(ix + 1, iy + 1, iz)
    c001 = _hash3(ix, iy, iz + 1)
    c101 = _hash3(ix + 1, iy, iz + 1)
    c011 = _hash3(ix, iy + 1, iz + 1)
    c111 = _hash3(ix + 1, iy + 1, iz + 1)

    x00 = c000 + (c100 - c000) * fx
    x10 = c010 + (c110 - c010) * fx
    x01 = c001 + (c101 - c001) * fx
    x11 = c011 + (c111 - c011) * fx

    y0 = x00 + (x10 - x00) * fy
    y1 = x01 + (x11 - x01) * fy
    return y0 + (y1 - y0) * fz


def fbm_3d(x: float, y: float, z: float, octaves: int = 5, lacunarity: float = 2.05, gain: float = 0.5) -> float:
    val = 0.0
    amp = 0.5
    freq = 1.0
    norm = 0.0
    for _ in range(octaves):
        val += amp * (value_noise_3d(x * freq, y * freq, z * freq) * 2.0 - 1.0)
        norm += amp
        amp *= gain
        freq *= lacunarity
    return val / norm if norm > 0.0 else 0.0


def ridged_fbm_3d(x: float, y: float, z: float, octaves: int = 4, lacunarity: float = 2.1, gain: float = 0.52) -> float:
    val = 0.0
    amp = 0.5
    freq = 1.0
    norm = 0.0
    for _ in range(octaves):
        n = value_noise_3d(x * freq, y * freq, z * freq) * 2.0 - 1.0
        r = 1.0 - abs(n)
        r = r * r
        val += amp * r
        norm += amp
        amp *= gain
        freq *= lacunarity
    return val / norm if norm > 0.0 else 0.0


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


# ---------------------------------------------------------------------------
# World & Lighting: CC0 Dawn HDRI (Rose-Gold Horizon + Azure Zenith) + Raking Dawn Sun
# ---------------------------------------------------------------------------
def setup_dawn_world(scene):
    world = bpy.data.worlds.new("MountFujiDawnWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    out.location = (760, 0)
    bg.location = (520, 0)

    hdri_path = ASSETS_DIR / "sky_dawn.hdr"
    if not hdri_path.exists():
        hdri_path = ASSETS_DIR / "sky_dawn.exr"

    if hdri_path.exists():
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        env_tex = nt.nodes.new("ShaderNodeTexEnvironment")
        hsv = nt.nodes.new("ShaderNodeHueSaturation")

        # Elevation-based rose-gold horizon -> soft azure-blue zenith harmony
        sep_z = nt.nodes.new("ShaderNodeSeparateXYZ")
        elev_map = nt.nodes.new("ShaderNodeMapRange")
        elev_map.clamp = True
        elev_map.interpolation_type = "SMOOTHSTEP"
        elev_map.inputs["From Min"].default_value = 0.02
        elev_map.inputs["From Max"].default_value = 0.34

        tint_ramp = nt.nodes.new("ShaderNodeValToRGB")
        tint_ramp.color_ramp.elements[0].position = 0.0
        tint_ramp.color_ramp.elements[0].color = (1.0, 0.78, 0.66, 1.0)  # warm rose-gold dawn horizon
        e_mid = tint_ramp.color_ramp.elements.new(0.45)
        e_mid.color = (1.0, 0.88, 0.84, 1.0)  # soft blush peach transition
        tint_ramp.color_ramp.elements[2].position = 1.0
        tint_ramp.color_ramp.elements[2].color = (0.82, 0.91, 1.0, 1.0)  # serene calm sky-blue zenith

        tint_mix = nt.nodes.new("ShaderNodeMix")
        tint_mix.data_type = "RGBA"
        tint_mix.blend_type = "MULTIPLY"
        tint_mix.inputs["Factor"].default_value = 0.48

        img = bpy.data.images.load(str(hdri_path), check_existing=True)
        env_tex.image = img

        # Align kloppenheim_06_puresky crepuscular sunrise rays gracefully behind-right of Mount Fuji
        mapping.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-116.0))

        hsv.inputs["Hue"].default_value = 0.5
        hsv.inputs["Saturation"].default_value = 1.18
        hsv.inputs["Value"].default_value = 1.0

        bg.inputs["Strength"].default_value = 1.12

        nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
        nt.links.new(tex_coord.outputs["Generated"], sep_z.inputs["Vector"])
        nt.links.new(sep_z.outputs["Z"], elev_map.inputs["Value"])
        nt.links.new(elev_map.outputs["Result"], tint_ramp.inputs["Fac"])
        nt.links.new(mapping.outputs["Vector"], env_tex.inputs["Vector"])
        nt.links.new(env_tex.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], tint_mix.inputs["A"])
        nt.links.new(tint_ramp.outputs["Color"], tint_mix.inputs["B"])
        nt.links.new(tint_mix.outputs["Result"], bg.inputs["Color"])
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
        print(f"[fuji] Loaded CC0 Dawn HDRI: {hdri_path.name}")
    else:
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_disc = True
        sky.sun_size = math.radians(1.2)
        sky.sun_intensity = 0.85
        sky.sun_elevation = math.radians(6.5)
        sky.sun_rotation = math.radians(145.0)
        sky.air_density = 1.25
        sky.aerosol_density = 1.35
        sky.ozone_density = 1.4
        bg.inputs["Strength"].default_value = 0.85
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
        print("[fuji] Using Blender 5.4 MULTIPLE_SCATTERING sky fallback")

    # Raking golden-rose dawn sun grazing Mount Fuji's eastern (right) flank from east-southeast
    # Low dawn elevation gives iconic warm rose-gold alpenglow on the sunlit snow flutes & cool lavender shadows on the west!
    sun_data = bpy.data.lights.new(name="GoldenDawnSun", type="SUN")
    sun_data.energy = 5.8
    sun_data.color = (1.0, 0.66, 0.42)
    sun_data.angle = math.radians(2.2)
    sun_obj = bpy.data.objects.new(name="GoldenDawnSun", object_data=sun_data)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.location = (185.0, 122.0, 29.0)
    common.aim_at(sun_obj, (4.0, 178.0, 14.0))

    # Gentle warm sunrise backlight specifically kissing the translucent foreground sakura petals
    sakura_rim = common.add_area_light(
        "SakuraSunriseKiss",
        location=(4.0, -22.0, 5.0),
        target=(-1.8, -26.4, 3.0),
        energy=55.0,
        size=3.4,
        color=(1.0, 0.78, 0.64),
    )
    sakura_rim.data.spread = math.radians(85.0)


def configure_color_and_cycles(scene, samples: int):
    common.configure_render(scene, WIDTH, HEIGHT, frames=FRAMES, fps=FPS, samples=samples, engine="CYCLES")
    scene.cycles.adaptive_threshold = 0.018
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.sample_clamp_indirect = 8.0

    vs = scene.view_settings
    try:
        vs.view_transform = "AgX"
        try:
            vs.look = "AgX - Medium High Contrast"
        except Exception:
            vs.look = "None"
    except Exception:
        vs.view_transform = "Filmic"
        vs.look = "None"
    vs.exposure = -0.18


# ---------------------------------------------------------------------------
# Mount Fuji: High-Res Radial Catenary Mesh + Authentic Crater Plateau + Alpenglow Shader
# ---------------------------------------------------------------------------
def build_mount_fuji_material():
    mat = bpy.data.materials.new("MountFujiVolcanoMat")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_nrm = nt.nodes.new("ShaderNodeSeparateXYZ")

    nt.links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])
    nt.links.new(geom.outputs["Normal"], sep_nrm.inputs["Vector"])

    # Stretched multifractal noise for dramatic volcanic flutes & snow tongues
    mapping_flute = nt.nodes.new("ShaderNodeMapping")
    mapping_flute.inputs["Scale"].default_value = (0.16, 0.16, 0.048)
    nt.links.new(tex_coord.outputs["Object"], mapping_flute.inputs["Vector"])

    noise_flute = nt.nodes.new("ShaderNodeTexNoise")
    noise_flute.noise_type = "MULTIFRACTAL"
    noise_flute.inputs["Scale"].default_value = 1.75
    noise_flute.inputs["Detail"].default_value = 9.0
    noise_flute.inputs["Roughness"].default_value = 0.60
    nt.links.new(mapping_flute.outputs["Vector"], noise_flute.inputs["Vector"])

    # Fine rocky volcanic micro-detail
    noise_rock = nt.nodes.new("ShaderNodeTexNoise")
    noise_rock.inputs["Scale"].default_value = 0.72
    noise_rock.inputs["Detail"].default_value = 10.0
    noise_rock.inputs["Roughness"].default_value = 0.70
    nt.links.new(tex_coord.outputs["Object"], noise_rock.inputs["Vector"])

    # Forest canopy micro-texture on lower slopes
    noise_forest = nt.nodes.new("ShaderNodeTexNoise")
    noise_forest.inputs["Scale"].default_value = 2.8
    noise_forest.inputs["Detail"].default_value = 8.0
    noise_forest.inputs["Roughness"].default_value = 0.74
    nt.links.new(tex_coord.outputs["Object"], noise_forest.inputs["Vector"])

    # ---- 1. Forest-to-Volcanic-Scree blend (world Z ~ 6.5 to 13.5) ----
    forest_noise_add = nt.nodes.new("ShaderNodeMath")
    forest_noise_add.operation = "MULTIPLY_ADD"
    forest_noise_add.inputs[1].default_value = 3.2
    forest_noise_add.inputs[2].default_value = -1.6
    nt.links.new(noise_flute.outputs["Fac"], forest_noise_add.inputs[0])

    z_for_scree = nt.nodes.new("ShaderNodeMath")
    z_for_scree.operation = "ADD"
    nt.links.new(sep_pos.outputs["Z"], z_for_scree.inputs[0])
    nt.links.new(forest_noise_add.outputs["Value"], z_for_scree.inputs[1])

    scree_mask = nt.nodes.new("ShaderNodeMapRange")
    scree_mask.clamp = True
    scree_mask.interpolation_type = "SMOOTHSTEP"
    scree_mask.inputs["From Min"].default_value = 6.0
    scree_mask.inputs["From Max"].default_value = 13.0
    nt.links.new(z_for_scree.outputs["Value"], scree_mask.inputs["Value"])

    # Lush deep Japanese cedar-blue-green lower foothills
    ramp_forest = nt.nodes.new("ShaderNodeValToRGB")
    ramp_forest.color_ramp.elements[0].position = 0.22
    ramp_forest.color_ramp.elements[0].color = (0.016, 0.038, 0.042, 1.0)
    ramp_forest.color_ramp.elements[1].position = 0.78
    ramp_forest.color_ramp.elements[1].color = (0.032, 0.062, 0.046, 1.0)
    nt.links.new(noise_forest.outputs["Fac"], ramp_forest.inputs["Fac"])

    # Dark volcanic basalt & Aka-Fuji warm iron-oxide scree
    ramp_scree = nt.nodes.new("ShaderNodeValToRGB")
    ramp_scree.color_ramp.elements[0].position = 0.18
    ramp_scree.color_ramp.elements[0].color = (0.034, 0.034, 0.054, 1.0)
    e_mid = ramp_scree.color_ramp.elements.new(0.55)
    e_mid.color = (0.065, 0.052, 0.066, 1.0)
    ramp_scree.color_ramp.elements[2].position = 0.86
    ramp_scree.color_ramp.elements[2].color = (0.125, 0.072, 0.062, 1.0)
    nt.links.new(noise_rock.outputs["Fac"], ramp_scree.inputs["Fac"])

    mix_base = nt.nodes.new("ShaderNodeMix")
    mix_base.data_type = "RGBA"
    nt.links.new(scree_mask.outputs["Result"], mix_base.inputs["Factor"])
    nt.links.new(ramp_forest.outputs["Color"], mix_base.inputs["A"])
    nt.links.new(ramp_scree.outputs["Color"], mix_base.inputs["B"])

    # ---- 2. Crisp Fluted Snow Cap Mask (height + gully flutes + slope shedding) ----
    snow_flute_offset = nt.nodes.new("ShaderNodeMath")
    snow_flute_offset.operation = "MULTIPLY_ADD"
    snow_flute_offset.inputs[1].default_value = 10.5
    snow_flute_offset.inputs[2].default_value = -5.0
    nt.links.new(noise_flute.outputs["Fac"], snow_flute_offset.inputs[0])

    slope_boost = nt.nodes.new("ShaderNodeMapRange")
    slope_boost.clamp = True
    slope_boost.inputs["From Min"].default_value = 0.60
    slope_boost.inputs["From Max"].default_value = 0.87
    slope_boost.inputs["To Min"].default_value = -4.6
    slope_boost.inputs["To Max"].default_value = 3.0
    nt.links.new(sep_nrm.outputs["Z"], slope_boost.inputs["Value"])

    z_snow_1 = nt.nodes.new("ShaderNodeMath")
    z_snow_1.operation = "ADD"
    nt.links.new(sep_pos.outputs["Z"], z_snow_1.inputs[0])
    nt.links.new(snow_flute_offset.outputs["Value"], z_snow_1.inputs[1])

    z_snow_2 = nt.nodes.new("ShaderNodeMath")
    z_snow_2.operation = "ADD"
    nt.links.new(z_snow_1.outputs["Value"], z_snow_2.inputs[0])
    nt.links.new(slope_boost.outputs["Result"], z_snow_2.inputs[1])

    snow_mask = nt.nodes.new("ShaderNodeMapRange")
    snow_mask.clamp = True
    snow_mask.interpolation_type = "SMOOTHSTEP"
    snow_mask.inputs["From Min"].default_value = 17.5
    snow_mask.inputs["From Max"].default_value = 20.4
    nt.links.new(z_snow_2.outputs["Value"], snow_mask.inputs["Value"])

    # Pure crisp snow that catches golden-rose sunlight cleanly on the east side and lavender-blue in shadow
    mix_snow = nt.nodes.new("ShaderNodeMix")
    mix_snow.data_type = "RGBA"
    nt.links.new(snow_mask.outputs["Result"], mix_snow.inputs["Factor"])
    nt.links.new(mix_base.outputs["Result"], mix_snow.inputs["A"])
    mix_snow.inputs["B"].default_value = (0.96, 0.94, 0.96, 1.0)

    # Atmospheric dawn mist haze softening the lower base of Mount Fuji into the valley
    haze_mask = nt.nodes.new("ShaderNodeMapRange")
    haze_mask.clamp = True
    haze_mask.interpolation_type = "SMOOTHSTEP"
    haze_mask.inputs["From Min"].default_value = 0.0
    haze_mask.inputs["From Max"].default_value = 12.5
    haze_mask.inputs["To Min"].default_value = 0.44
    haze_mask.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_pos.outputs["Z"], haze_mask.inputs["Value"])

    mix_haze = nt.nodes.new("ShaderNodeMix")
    mix_haze.data_type = "RGBA"
    nt.links.new(haze_mask.outputs["Result"], mix_haze.inputs["Factor"])
    nt.links.new(mix_snow.outputs["Result"], mix_haze.inputs["A"])
    mix_haze.inputs["B"].default_value = (0.42, 0.36, 0.42, 1.0)  # soft lavender-peach morning valley mist

    # Roughness
    rough_mix = nt.nodes.new("ShaderNodeMapRange")
    rough_mix.clamp = True
    rough_mix.inputs["From Min"].default_value = 0.0
    rough_mix.inputs["From Max"].default_value = 1.0
    rough_mix.inputs["To Min"].default_value = 0.90
    rough_mix.inputs["To Max"].default_value = 0.46
    nt.links.new(snow_mask.outputs["Result"], rough_mix.inputs["Value"])

    # Snow subsurface scattering for luminous rose-gold highlight / cool blue shadow transition
    sss_mix = nt.nodes.new("ShaderNodeMath")
    sss_mix.operation = "MULTIPLY"
    sss_mix.inputs[1].default_value = 0.24
    nt.links.new(snow_mask.outputs["Result"], sss_mix.inputs[0])

    # Strong multi-scale volcanic ridge & scree bump so raking sunrise light sculpts the face!
    bump_val = nt.nodes.new("ShaderNodeMath")
    bump_val.operation = "MULTIPLY_ADD"
    bump_val.inputs[1].default_value = 0.62
    nt.links.new(noise_flute.outputs["Fac"], bump_val.inputs[0])
    nt.links.new(noise_rock.outputs["Fac"], bump_val.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.62
    bump.inputs["Distance"].default_value = 0.85
    nt.links.new(bump_val.outputs["Value"], bump.inputs["Height"])

    nt.links.new(mix_haze.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(rough_mix.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(sss_mix.outputs["Value"], bsdf.inputs["Subsurface Weight"])
    bsdf.inputs["Subsurface Radius"].default_value = (0.45, 0.58, 0.95)
    bsdf.inputs["Subsurface Scale"].default_value = 0.16
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_mount_fuji(center=(4.5, 178.0, -0.35)):
    """Build high-resolution sculpted radial Mount Fuji with authentic flat-topped volcanic crater & catenary flanks."""
    n_ang = 240
    n_rad = 136
    r_max = 128.0
    r_crater = 5.6  # iconic flat-topped Fuji caldera summit plateau!
    peak_h = 33.8

    bm = bmesh.new()

    def eval_fuji_z(x: float, y: float, r: float, theta: float) -> float:
        r_eff = math.hypot(x * 0.90, y * 1.06)

        # Authentic subtle Mount Fuji summit crater rim (Kengamine high point on west/left, subtle notch in middle)
        rim_jagged = (
            0.46 * math.sin(theta - 2.45)
            + 0.24 * math.cos(3.0 * theta + 0.5)
            + 0.14 * math.sin(5.0 * theta - 0.7)
        )

        if r_eff <= r_crater:
            t_in = r_eff / r_crater
            # Flat-topped shallow volcanic caldera dip
            rim_profile = 1.0 - 0.032 * (1.0 - t_in * t_in)
            z = peak_h * rim_profile + rim_jagged * (t_in ** 1.6)
        else:
            u = (r_eff - r_crater) / 34.0
            catenary = 0.67 * math.exp(-u * 1.24) + 0.33 / (1.0 + (u * 1.38) ** 1.72)
            z = peak_h * catenary + rim_jagged * math.exp(-u * 3.5)

            # Subtle Hoei-zan secondary shoulder on the southeastern flank
            dx_h = x - 22.5
            dy_h = y + 13.5
            d2_h = dx_h * dx_h + dy_h * dy_h
            hoei_bump = 1.75 * math.exp(-d2_h / 135.0) - 0.90 * math.exp(-((x - 17.5) ** 2 + (y + 10.0) ** 2) / 40.0)
            z += hoei_bump

            # Multi-octave eroded radial gullies (Osawa Kuzure ridges & flutes)
            flank_env = smoothstep(0.02, 0.20, u) * (1.0 - smoothstep(1.35, 3.1, u))
            ca = math.cos(theta)
            sa = math.sin(theta)
            gully_major = ridged_fbm_3d(ca * 4.2 + 1.3, sa * 4.2 - 0.7, r_eff * 0.026, octaves=4)
            gully_fine = ridged_fbm_3d(ca * 10.5 - 2.1, sa * 10.5 + 1.9, r_eff * 0.052, octaves=3)
            buttress = fbm_3d(x * 0.032 + 4.1, y * 0.032 - 2.3, 0.7, octaves=4)

            erosion = (gully_major - 0.48) * 2.85 + (gully_fine - 0.45) * 1.05 + buttress * 1.50
            z += erosion * flank_env

        skirt = 1.0 - smoothstep(r_max * 0.72, r_max, r)
        return z * skirt - 0.4 * (1.0 - skirt)

    center_v = bm.verts.new((0.0, 0.0, eval_fuji_z(0.0, 0.0, 0.0, 0.0)))
    rings = []
    for ir in range(1, n_rad + 1):
        t = ir / n_rad
        r = r_max * (t ** 1.38)
        ring = []
        for ia in range(n_ang):
            theta = (math.tau * ia) / n_ang
            x = r * math.cos(theta)
            y = r * math.sin(theta)
            z = eval_fuji_z(x, y, r, theta)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    first_ring = rings[0]
    for ia in range(n_ang):
        ia_next = (ia + 1) % n_ang
        bm.faces.new((center_v, first_ring[ia], first_ring[ia_next]))

    for ir in range(len(rings) - 1):
        r0 = rings[ir]
        r1 = rings[ir + 1]
        for ia in range(n_ang):
            ia_next = (ia + 1) % n_ang
            bm.faces.new((r0[ia], r1[ia], r1[ia_next], r0[ia_next]))

    bm.normal_update()
    mesh = bpy.data.meshes.new("MountFujiMesh")
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True

    obj = bpy.data.objects.new("MountFuji", mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = center
    obj.data.materials.append(build_mount_fuji_material())
    return obj


# ---------------------------------------------------------------------------
# Lake Kawaguchiko Flanking Ridges, Mossy Shorelines & Organic Japanese Cedar Trees
# ---------------------------------------------------------------------------
def build_foothill_material(name: str, haze_tint=(0.30, 0.28, 0.38, 1.0), haze_amt: float = 0.42, is_shore: bool = False):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_z = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep_z.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2 if is_shore else 1.8
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.76
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    if is_shore:
        # Rich mossy lakeside earth, dark pebbles, and deep olive-moss grass
        ramp.color_ramp.elements[0].position = 0.22
        ramp.color_ramp.elements[0].color = (0.022, 0.028, 0.018, 1.0)
        e1 = ramp.color_ramp.elements.new(0.55)
        e1.color = (0.036, 0.056, 0.024, 1.0)
        ramp.color_ramp.elements[2].position = 0.85
        ramp.color_ramp.elements[2].color = (0.058, 0.072, 0.034, 1.0)
    else:
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (0.015, 0.032, 0.030, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (0.032, 0.058, 0.042, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    # Dark wet shoreline rim right at water level (Z = 0.0..0.28)
    if is_shore:
        wet_mask = nt.nodes.new("ShaderNodeMapRange")
        wet_mask.clamp = True
        wet_mask.inputs["From Min"].default_value = 0.0
        wet_mask.inputs["From Max"].default_value = 0.26
        wet_mask.inputs["To Min"].default_value = 0.0
        wet_mask.inputs["To Max"].default_value = 1.0
        nt.links.new(sep_z.outputs["Z"], wet_mask.inputs["Value"])

        wet_mix = nt.nodes.new("ShaderNodeMix")
        wet_mix.data_type = "RGBA"
        nt.links.new(wet_mask.outputs["Result"], wet_mix.inputs["Factor"])
        wet_mix.inputs["A"].default_value = (0.014, 0.016, 0.016, 1.0)
        nt.links.new(ramp.outputs["Color"], wet_mix.inputs["B"])
        base_col_out = wet_mix.outputs["Result"]
    else:
        base_col_out = ramp.outputs["Color"]

    mist_fac = nt.nodes.new("ShaderNodeMapRange")
    mist_fac.clamp = True
    mist_fac.interpolation_type = "SMOOTHSTEP"
    mist_fac.inputs["From Min"].default_value = 0.0
    mist_fac.inputs["From Max"].default_value = 8.5
    mist_fac.inputs["To Min"].default_value = haze_amt
    mist_fac.inputs["To Max"].default_value = haze_amt * 0.35
    nt.links.new(sep_z.outputs["Z"], mist_fac.inputs["Value"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mist_fac.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(base_col_out, mix.inputs["A"])
    mix.inputs["B"].default_value = haze_tint

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.72
    bump.inputs["Distance"].default_value = 0.35
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88 if is_shore else 0.92
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_ridge_mesh(name: str, center, size_x: float, size_y: float, max_h: float, seed: float, mat):
    nx, ny = 76, 48
    bm = bmesh.new()
    verts = []
    for iy in range(ny):
        vy = (iy / (ny - 1) - 0.5) * size_y
        ny_norm = (iy / (ny - 1)) * 2.0 - 1.0
        row = []
        for ix in range(nx):
            vx = (ix / (nx - 1) - 0.5) * size_x
            nx_norm = (ix / (nx - 1)) * 2.0 - 1.0
            env_x = max(0.0, 1.0 - nx_norm * nx_norm) ** 1.35
            env_y = max(0.0, 1.0 - ny_norm * ny_norm) ** 1.45
            n1 = fbm_3d(vx * 0.042 + seed, vy * 0.042 - seed, 0.5, octaves=5)
            n2 = ridged_fbm_3d(vx * 0.08 - seed, vy * 0.08 + seed, 1.2, octaves=3)
            z = max_h * env_x * env_y * (0.62 + 0.35 * n1 + 0.32 * n2) - 0.45
            row.append(bm.verts.new((vx, vy, z)))
        verts.append(row)

    for iy in range(ny - 1):
        for ix in range(nx - 1):
            bm.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))

    bm.normal_update()
    mesh = bpy.data.meshes.new(name + "Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = center
    obj.data.materials.append(mat)
    return obj


def build_organic_japanese_cedar_meshes():
    """Build 3 feathery, crisp-silhouetted Japanese cedar/pine meshes (thin needle-frond clusters, NO puffy balls!) + shoreline reed tufts."""
    mat_trunk = common.make_material("CedarTrunkMat", base_color=(0.038, 0.025, 0.020, 1.0), roughness=0.90)

    # Rich evergreen Japanese cedar/black-pine needle shader with subtle backlit warmth
    mat_foliage = bpy.data.materials.new("JapaneseCedarFoliageMat")
    nt = mat_foliage.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 9.0
    noise.inputs["Roughness"].default_value = 0.80
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.010, 0.024, 0.019, 1.0)
    e1 = ramp.color_ramp.elements.new(0.62)
    e1.color = (0.022, 0.044, 0.026, 1.0)
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = (0.042, 0.064, 0.032, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.85
    bump.inputs["Distance"].default_value = 0.08
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Subsurface Weight"].default_value = 0.16
    bsdf.inputs["Subsurface Scale"].default_value = 0.04
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    def add_frond_blade(bm, mat_idx, origin, rot_mat, length, width, arch=0.06):
        """Add a crisp feathery jagged needle-sprig frond (thin angled foliage fan, NOT a round blob)."""
        pts = [
            Vector((0.0, 0.0, 0.0)),
            Vector((-width * 0.45, length * 0.28, arch * 0.6)),
            Vector((0.0, length * 0.34, arch * 0.85)),
            Vector((width * 0.45, length * 0.28, arch * 0.6)),
            Vector((-width * 0.52, length * 0.65, arch * 0.3)),
            Vector((0.0, length * 0.72, arch * 0.55)),
            Vector((width * 0.52, length * 0.65, arch * 0.3)),
            Vector((0.0, length, -arch * 0.45)),
        ]
        vs = [bm.verts.new(origin + (rot_mat @ p)) for p in pts]
        faces = [
            (vs[0], vs[1], vs[2]),
            (vs[0], vs[2], vs[3]),
            (vs[1], vs[4], vs[5], vs[2]),
            (vs[2], vs[5], vs[6], vs[3]),
            (vs[4], vs[7], vs[5]),
            (vs[5], vs[7], vs[6]),
        ]
        for fverts in faces:
            f = bm.faces.new(fverts)
            f.material_index = mat_idx
            f.smooth = False

    tree_meshes = []
    for variant in range(3):
        rng = random.Random(310 + variant * 73)
        bm = bmesh.new()

        total_h = rng.uniform(3.4, 4.5)
        # Organic curved tapered trunk
        trunk_segs = 7
        prev_ring = None
        cx, cy = 0.0, 0.0
        trunk_pts = []
        for s in range(trunk_segs + 1):
            frac = s / trunk_segs
            z = frac * total_h * 0.94
            rad = 0.105 * (1.0 - 0.82 * frac)
            cx += rng.uniform(-0.04, 0.04) * frac
            cy += rng.uniform(-0.04, 0.04) * frac
            trunk_pts.append(Vector((cx, cy, z)))
            ring = []
            for k in range(7):
                a = k * math.tau / 7.0
                ring.append(bm.verts.new((cx + rad * math.cos(a), cy + rad * math.sin(a), z)))
            if prev_ring is not None:
                for k in range(7):
                    kn = (k + 1) % 7
                    f = bm.faces.new((prev_ring[k], prev_ring[kn], ring[kn], ring[k]))
                    f.material_index = 0
                    f.smooth = True
            prev_ring = ring

        def trunk_pos_at(t):
            idx_f = t * (len(trunk_pts) - 1)
            i0 = min(len(trunk_pts) - 2, int(idx_f))
            return trunk_pts[i0].lerp(trunk_pts[i0 + 1], idx_f - i0)

        # 26-34 radiating irregular horizontal/sweeping boughs populated with 240+ feathery jagged needle fronds!
        n_boughs = rng.randint(28, 34)
        for bi in range(n_boughs):
            t_h = bi / max(1, n_boughs - 1)
            base_pt = trunk_pos_at(0.22 + 0.76 * t_h)
            base_pt.z += rng.uniform(-0.08, 0.08)
            ang = bi * 2.39996 + rng.uniform(-0.4, 0.4)
            # Natural irregular pine/cedar crown envelope with airy gaps
            bough_len = (1.35 - 1.12 * (t_h ** 1.08)) * rng.uniform(0.68, 1.32)
            pitch = math.radians(rng.uniform(-16.0, 12.0) + 18.0 * t_h)

            # Radiating sub-sprigs along each bough arm (crisp lacy pine silhouette!)
            n_sprigs = max(4, int(10 - 6 * t_h))
            for si in range(n_sprigs):
                sf = (si + 0.4) / n_sprigs
                b_dir = Vector((math.cos(ang), math.sin(ang), math.sin(pitch)))
                sprig_origin = base_pt + b_dir * (bough_len * sf * 0.85)
                # Spread fan of 2-3 crossed jagged needle blades per sprig
                for cross in range(2):
                    yaw = ang + rng.uniform(-0.85, 0.85)
                    tilt = pitch + rng.uniform(-0.45, 0.45)
                    roll = math.radians(rng.uniform(-45.0, 45.0) + cross * 55.0)
                    rot = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
                    flen = rng.uniform(0.32, 0.58) * (1.1 - 0.52 * t_h)
                    fwid = flen * rng.uniform(0.45, 0.72)
                    add_frond_blade(bm, mat_idx=1, origin=sprig_origin, rot_mat=rot, length=flen, width=fwid, arch=flen * 0.14)

        # Feathery spire crown tips at the very top
        top_pt = trunk_pts[-1]
        for k in range(6):
            ya = k * math.tau / 6.0 + rng.uniform(-0.2, 0.2)
            rot = Matrix.Rotation(ya, 4, "Z") @ Matrix.Rotation(math.radians(rng.uniform(42.0, 72.0)), 4, "X")
            add_frond_blade(bm, mat_idx=1, origin=top_pt, rot_mat=rot, length=0.38, width=0.22, arch=0.04)

        bm.normal_update()
        mesh = bpy.data.meshes.new(f"JapaneseCedarMesh_{variant}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat_trunk)
        mesh.materials.append(mat_foliage)
        tree_meshes.append(mesh)

    # Feathery shoreline lakeside grass/reed & fern tuft mesh (replaces smooth round pillow shrubs!)
    mat_reed = common.make_material("ShorelineReedMat", base_color=(0.032, 0.048, 0.022, 1.0), roughness=0.82)
    bm_sh = bmesh.new()
    rng_s = random.Random(555)
    for k in range(26):
        ang = rng_s.uniform(0.0, math.tau)
        dist = rng_s.uniform(0.0, 0.65)
        ox = dist * math.cos(ang)
        oy = dist * math.sin(ang)
        blade_h = rng_s.uniform(0.38, 0.92)
        blade_w = rng_s.uniform(0.045, 0.095)
        lean = math.radians(rng_s.uniform(14.0, 48.0))
        rot = Matrix.Rotation(ang + rng_s.uniform(-0.5, 0.5), 4, "Z") @ Matrix.Rotation(lean, 4, "X")
        add_frond_blade(bm_sh, mat_idx=0, origin=Vector((ox, oy, -0.05)), rot_mat=rot, length=blade_h, width=blade_w, arch=blade_h * 0.22)
    bm_sh.normal_update()
    shrub_mesh = bpy.data.meshes.new("ShorelineReedTuftMesh")
    bm_sh.to_mesh(shrub_mesh)
    bm_sh.free()
    shrub_mesh.materials.append(mat_reed)

    return tree_meshes, shrub_mesh


def build_shoreline_peninsulas_and_pines():
    mat_left_far = build_foothill_material("LeftFoothillMat", haze_tint=(0.30, 0.28, 0.40, 1.0), haze_amt=0.48, is_shore=False)
    mat_right_far = build_foothill_material("RightFoothillMat", haze_tint=(0.38, 0.32, 0.36, 1.0), haze_amt=0.46, is_shore=False)
    mat_shore = build_foothill_material("MidShoreMat", haze_tint=(0.24, 0.24, 0.32, 1.0), haze_amt=0.22, is_shore=True)

    # Far-left and far-right misty lake-embracing foothills
    build_ridge_mesh("FoothillLeftFar", center=(-64.0, 110.0, 0.0), size_x=112.0, size_y=52.0, max_h=12.4, seed=1.7, mat=mat_left_far)
    build_ridge_mesh("FoothillRightFar", center=(68.0, 116.0, 0.0), size_x=108.0, size_y=52.0, max_h=10.2, seed=5.3, mat=mat_right_far)

    # Natural mossy shoreline peninsulas (kept low and grounded)
    build_ridge_mesh("ShoreBankLeft", center=(-35.0, 58.0, 0.0), size_x=54.0, size_y=18.0, max_h=1.75, seed=9.1, mat=mat_shore)
    build_ridge_mesh("ToriiPromontory", center=(24.5, 41.0, 0.0), size_x=29.0, size_y=14.0, max_h=1.55, seed=3.4, mat=mat_shore)

    tree_meshes, shrub_mesh = build_organic_japanese_cedar_meshes()
    rng = random.Random(42)

    # Organic woodland grove along far-left shoreline (dense natural clusters, varied heights)
    for i in range(42):
        px = rng.uniform(-56.0, -14.5)
        py = rng.uniform(51.5, 63.0)
        s = rng.uniform(0.62, 1.32)
        obj = bpy.data.objects.new(f"CedarLeft_{i}", rng.choice(tree_meshes))
        bpy.context.collection.objects.link(obj)
        obj.location = (px, py, 0.12)
        obj.rotation_euler = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), rng.uniform(0, math.tau))
        obj.scale = (s * rng.uniform(0.85, 1.18), s * rng.uniform(0.85, 1.18), s * rng.uniform(0.88, 1.24))

    # Undergrowth shrubs carpeting the left shoreline edge
    for i in range(28):
        px = rng.uniform(-52.0, -13.5)
        py = rng.uniform(50.2, 58.5)
        s = rng.uniform(0.8, 1.7)
        obj = bpy.data.objects.new(f"ShrubLeft_{i}", shrub_mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = (px, py, 0.08)
        obj.rotation_euler = (0.0, 0.0, rng.uniform(0, math.tau))
        obj.scale = (s * rng.uniform(0.9, 1.3), s * rng.uniform(0.9, 1.3), s * rng.uniform(0.7, 1.1))

    # Organic cedar grove framing behind the right shoreline Torii gate
    for i in range(34):
        px = rng.uniform(16.2, 35.5)
        py = rng.uniform(37.2, 46.5)
        s = rng.uniform(0.65, 1.28)
        obj = bpy.data.objects.new(f"CedarRight_{i}", rng.choice(tree_meshes))
        bpy.context.collection.objects.link(obj)
        obj.location = (px, py, 0.15)
        obj.rotation_euler = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), rng.uniform(0, math.tau))
        obj.scale = (s * rng.uniform(0.85, 1.18), s * rng.uniform(0.85, 1.18), s * rng.uniform(0.88, 1.24))

    # Undergrowth shrubs carpeting the right promontory bank so no bare clay shows
    for i in range(26):
        px = rng.uniform(14.5, 33.0)
        py = rng.uniform(35.0, 44.0)
        s = rng.uniform(0.75, 1.55)
        obj = bpy.data.objects.new(f"ShrubRight_{i}", shrub_mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = (px, py, 0.05)
        obj.rotation_euler = (0.0, 0.0, rng.uniform(0, math.tau))
        obj.scale = (s * rng.uniform(0.9, 1.35), s * rng.uniform(0.9, 1.35), s * rng.uniform(0.65, 1.0))


# ---------------------------------------------------------------------------
# Traditional Vermilion Torii Gate & Warm Glowing Stone Shoreline Lantern (Tōrō)
# ---------------------------------------------------------------------------
def build_torii_and_lantern():
    mat_vermilion = bpy.data.materials.new("ToriiVermilionMat")
    nt = mat_vermilion.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.48, 0.052, 0.028, 1.0)
    ramp.color_ramp.elements[1].color = (0.68, 0.098, 0.048, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Coat Weight"].default_value = 0.16

    mat_cap = common.make_material("ToriiBlackCapMat", base_color=(0.022, 0.025, 0.032, 1.0), roughness=0.40)

    # Mossy wet volcanic shoreline rock material
    mat_rock = bpy.data.materials.new("MossyVolcanicRockMat")
    ntr = mat_rock.node_tree
    bsdf_r = ntr.nodes.get("Principled BSDF")
    tc_r = ntr.nodes.new("ShaderNodeTexCoord")
    geom_r = ntr.nodes.new("ShaderNodeNewGeometry")
    sep_rn = ntr.nodes.new("ShaderNodeSeparateXYZ")
    sep_rp = ntr.nodes.new("ShaderNodeSeparateXYZ")
    ntr.links.new(geom_r.outputs["Normal"], sep_rn.inputs["Vector"])
    ntr.links.new(geom_r.outputs["Position"], sep_rp.inputs["Vector"])

    nr = ntr.nodes.new("ShaderNodeTexNoise")
    nr.inputs["Scale"].default_value = 4.5
    nr.inputs["Detail"].default_value = 9.0
    nr.inputs["Roughness"].default_value = 0.72
    ntr.links.new(tc_r.outputs["Object"], nr.inputs["Vector"])

    moss_mask = ntr.nodes.new("ShaderNodeMapRange")
    moss_mask.clamp = True
    moss_mask.inputs["From Min"].default_value = 0.62
    moss_mask.inputs["From Max"].default_value = 0.88
    ntr.links.new(sep_rn.outputs["Z"], moss_mask.inputs["Value"])

    rock_mix = ntr.nodes.new("ShaderNodeMix")
    rock_mix.data_type = "RGBA"
    ntr.links.new(moss_mask.outputs["Result"], rock_mix.inputs["Factor"])
    rock_mix.inputs["A"].default_value = (0.042, 0.044, 0.048, 1.0)  # dark wet basalt
    rock_mix.inputs["B"].default_value = (0.046, 0.068, 0.032, 1.0)  # soft mossy top

    # Wet glossy waterline rim
    wet_r = ntr.nodes.new("ShaderNodeMapRange")
    wet_r.clamp = True
    wet_r.inputs["From Min"].default_value = 0.0
    wet_r.inputs["From Max"].default_value = 0.24
    wet_r.inputs["To Min"].default_value = 0.25
    wet_r.inputs["To Max"].default_value = 0.84
    ntr.links.new(sep_rp.outputs["Z"], wet_r.inputs["Value"])

    bump_r = ntr.nodes.new("ShaderNodeBump")
    bump_r.inputs["Strength"].default_value = 0.65
    bump_r.inputs["Distance"].default_value = 0.12
    ntr.links.new(nr.outputs["Fac"], bump_r.inputs["Height"])

    ntr.links.new(rock_mix.outputs["Result"], bsdf_r.inputs["Base Color"])
    ntr.links.new(wet_r.outputs["Result"], bsdf_r.inputs["Roughness"])
    ntr.links.new(bump_r.outputs["Normal"], bsdf_r.inputs["Normal"])

    mat_stone = common.make_material("CarvedLanternGraniteMat", base_color=(0.15, 0.155, 0.145, 1.0), roughness=0.84)
    mat_lantern_glow = common.make_material(
        "LanternPaperGlowMat",
        base_color=(1.0, 0.72, 0.32, 1.0),
        roughness=0.5,
        emission_color=(1.0, 0.44, 0.10, 1.0),
        emission_strength=7.5,
    )

    torii_root = bpy.data.objects.new("ToriiGateRoot", None)
    bpy.context.collection.objects.link(torii_root)
    torii_root.location = (12.4, 31.2, 0.0)
    torii_root.rotation_euler = (0.0, 0.0, math.radians(-20.0))

    def add_part(name, obj, mat):
        obj.name = name
        obj.parent = torii_root
        obj.data.materials.append(mat)
        for p in obj.data.polygons:
            p.use_smooth = True
        return obj

    for side, sx in (("L", -1.16), ("R", 1.16)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.145, depth=0.45, location=(sx, 0.0, 0.16))
        add_part(f"ToriiPlinth_{side}", bpy.context.active_object, mat_cap)

        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.112, depth=3.02, location=(sx * 0.96, 0.0, 1.54))
        pillar = bpy.context.active_object
        pillar.rotation_euler = (0.0, math.radians(-3.2 if sx < 0 else 3.2), 0.0)
        add_part(f"ToriiPillar_{side}", pillar, mat_vermilion)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 2.36))
    nuki = bpy.context.active_object
    nuki.scale = (3.32, 0.15, 0.19)
    add_part("ToriiNuki", nuki, mat_vermilion)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 2.72))
    plaque = bpy.context.active_object
    plaque.scale = (0.28, 0.18, 0.56)
    add_part("ToriiPlaque", plaque, mat_cap)

    def build_curved_lintel(name, width, depth, height, z_base, lift, mat):
        bm = bmesh.new()
        segs = 24
        rings = []
        for i in range(segs + 1):
            t = (i / segs) * 2.0 - 1.0
            x = t * (width * 0.5)
            curve_z = z_base + lift * (t ** 2) * (0.4 + 0.6 * abs(t))
            h_loc = height * (1.0 + 0.15 * (t ** 2))
            d_loc = depth * (1.0 + 0.08 * (t ** 2))
            v0 = bm.verts.new((x, -d_loc * 0.5, curve_z))
            v1 = bm.verts.new((x, d_loc * 0.5, curve_z))
            v2 = bm.verts.new((x, d_loc * 0.5, curve_z + h_loc))
            v3 = bm.verts.new((x, -d_loc * 0.5, curve_z + h_loc))
            rings.append((v0, v1, v2, v3))

        for i in range(segs):
            a = rings[i]
            b = rings[i + 1]
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((a[k], b[k], b[kn], a[kn]))
        bm.faces.new((rings[0][0], rings[0][3], rings[0][2], rings[0][1]))
        bm.faces.new((rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]))
        bm.normal_update()
        mesh = bpy.data.meshes.new(name + "Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return add_part(name, obj, mat)

    build_curved_lintel("ToriiShimaki", width=3.82, depth=0.22, height=0.16, z_base=2.90, lift=0.24, mat=mat_vermilion)
    build_curved_lintel("ToriiKasagiCap", width=4.02, depth=0.30, height=0.13, z_base=3.05, lift=0.29, mat=mat_cap)

    # Mossy volcanic shoreline boulders
    rng = random.Random(108)
    rock_spots = [
        (9.75, 29.0, 0.10, (0.95, 0.72, 0.40)),
        (10.8, 30.6, 0.05, (0.65, 0.55, 0.28)),
        (14.8, 33.4, 0.14, (1.15, 0.85, 0.44)),
        (16.2, 35.2, 0.22, (1.35, 0.95, 0.52)),
        (13.8, 35.8, 0.12, (0.90, 0.70, 0.36)),
    ]
    for idx, (rx, ry, rz, rsc) in enumerate(rock_spots):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(rx, ry, rz))
        rock = bpy.context.active_object
        rock.name = f"ShoreRock_{idx}"
        for v in rock.data.vertices:
            n = fbm_3d(v.co.x * 2.1 + idx * 3.1, v.co.y * 2.1, v.co.z * 2.1, octaves=4)
            v.co *= 1.0 + 0.30 * n
        rock.scale = rsc
        rock.rotation_euler = (0.0, 0.0, rng.uniform(0, math.tau))
        for p in rock.data.polygons:
            p.use_smooth = True
        rock.data.materials.append(mat_rock)

    # Stone Shoreline Lantern (Tōrō)
    lantern_root = bpy.data.objects.new("StoneLanternRoot", None)
    bpy.context.collection.objects.link(lantern_root)
    lantern_root.location = (9.75, 28.95, 0.36)

    def add_lantern_part(name, obj, mat):
        obj.name = name
        obj.parent = lantern_root
        obj.data.materials.append(mat)
        return obj

    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.28, depth=0.14, location=(0, 0, 0.07))
    add_lantern_part("LanternBase", bpy.context.active_object, mat_stone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.11, depth=0.52, location=(0, 0, 0.38))
    add_lantern_part("LanternStem", bpy.context.active_object, mat_stone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.26, depth=0.10, location=(0, 0, 0.67))
    add_lantern_part("LanternPlatform", bpy.context.active_object, mat_stone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.16, depth=0.28, location=(0, 0, 0.85))
    add_lantern_part("LanternFirebox", bpy.context.active_object, mat_lantern_glow)

    for k in range(6):
        ang = k * math.pi / 3.0
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=6, radius=0.022, depth=0.30,
            location=(0.175 * math.cos(ang), 0.175 * math.sin(ang), 0.85),
        )
        add_lantern_part(f"LanternStrut_{k}", bpy.context.active_object, mat_stone)

    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.44, radius2=0.08, depth=0.24, location=(0, 0, 1.11))
    add_lantern_part("LanternRoof", bpy.context.active_object, mat_stone)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.065, location=(0, 0, 1.26))
    add_lantern_part("LanternFinial", bpy.context.active_object, mat_stone)

    pt_data = bpy.data.lights.new("LanternWarmPoint", type="POINT")
    pt_data.energy = 26.0
    pt_data.color = (1.0, 0.58, 0.20)
    pt_data.shadow_soft_size = 0.20
    pt_obj = bpy.data.objects.new("LanternWarmPoint", pt_data)
    bpy.context.collection.objects.link(pt_obj)
    pt_obj.location = (9.75, 28.95, 1.22)


# ---------------------------------------------------------------------------
# Calm Mirror Lake (Lake Kawaguchiko) with Seamless Periodic Wind Ripples
# ---------------------------------------------------------------------------
def build_mirror_lake():
    mat = bpy.data.materials.new("LakeKawaguchikoWaterMat")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    val_sin = nt.nodes.new("ShaderNodeValue")
    val_sin.name = "WaterPhaseSin"
    val_sin.outputs[0].default_value = 0.0

    val_cos = nt.nodes.new("ShaderNodeValue")
    val_cos.name = "WaterPhaseCos"
    val_cos.outputs[0].default_value = 1.0

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_coord.outputs["Object"], sep.inputs["Vector"])

    # Gentle horizontal morning lake swell (4D periodic noise)
    mul_x1 = nt.nodes.new("ShaderNodeMath")
    mul_x1.operation = "MULTIPLY"
    mul_x1.inputs[1].default_value = 0.26
    nt.links.new(sep.outputs["X"], mul_x1.inputs[0])

    mul_y1 = nt.nodes.new("ShaderNodeMath")
    mul_y1.operation = "MULTIPLY"
    mul_y1.inputs[1].default_value = 1.05
    nt.links.new(sep.outputs["Y"], mul_y1.inputs[0])

    mul_s1 = nt.nodes.new("ShaderNodeMath")
    mul_s1.operation = "MULTIPLY"
    mul_s1.inputs[1].default_value = 0.30
    nt.links.new(val_sin.outputs[0], mul_s1.inputs[0])

    mul_c1 = nt.nodes.new("ShaderNodeMath")
    mul_c1.operation = "MULTIPLY"
    mul_c1.inputs[1].default_value = 0.30
    nt.links.new(val_cos.outputs[0], mul_c1.inputs[0])

    comb1 = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mul_x1.outputs["Value"], comb1.inputs["X"])
    nt.links.new(mul_y1.outputs["Value"], comb1.inputs["Y"])
    nt.links.new(mul_s1.outputs["Value"], comb1.inputs["Z"])

    noise_swell = nt.nodes.new("ShaderNodeTexNoise")
    noise_swell.noise_dimensions = "4D"
    noise_swell.inputs["Scale"].default_value = 0.58
    noise_swell.inputs["Detail"].default_value = 3.0
    noise_swell.inputs["Roughness"].default_value = 0.45
    nt.links.new(comb1.outputs["Vector"], noise_swell.inputs["Vector"])
    nt.links.new(mul_c1.outputs["Value"], noise_swell.inputs["W"])

    # Fine dawn breeze micro-ripples stretched horizontally across the lake
    mul_x2 = nt.nodes.new("ShaderNodeMath")
    mul_x2.operation = "MULTIPLY"
    mul_x2.inputs[1].default_value = 1.05
    nt.links.new(sep.outputs["X"], mul_x2.inputs[0])

    mul_y2 = nt.nodes.new("ShaderNodeMath")
    mul_y2.operation = "MULTIPLY"
    mul_y2.inputs[1].default_value = 4.2
    nt.links.new(sep.outputs["Y"], mul_y2.inputs[0])

    mul_s2 = nt.nodes.new("ShaderNodeMath")
    mul_s2.operation = "MULTIPLY"
    mul_s2.inputs[1].default_value = 0.45
    nt.links.new(val_sin.outputs[0], mul_s2.inputs[0])

    mul_c2 = nt.nodes.new("ShaderNodeMath")
    mul_c2.operation = "MULTIPLY"
    mul_c2.inputs[1].default_value = 0.45
    nt.links.new(val_cos.outputs[0], mul_c2.inputs[0])

    comb2 = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mul_x2.outputs["Value"], comb2.inputs["X"])
    nt.links.new(mul_y2.outputs["Value"], comb2.inputs["Y"])
    nt.links.new(mul_s2.outputs["Value"], comb2.inputs["Z"])

    noise_cap = nt.nodes.new("ShaderNodeTexNoise")
    noise_cap.noise_dimensions = "4D"
    noise_cap.inputs["Scale"].default_value = 1.75
    noise_cap.inputs["Detail"].default_value = 4.0
    noise_cap.inputs["Roughness"].default_value = 0.52
    nt.links.new(comb2.outputs["Vector"], noise_cap.inputs["Vector"])
    nt.links.new(mul_c2.outputs["Value"], noise_cap.inputs["W"])

    # Calm mirror-band breeze mask
    noise_band = nt.nodes.new("ShaderNodeTexNoise")
    noise_band.inputs["Scale"].default_value = 0.055
    noise_band.inputs["Detail"].default_value = 2.0
    nt.links.new(tex_coord.outputs["Object"], noise_band.inputs["Vector"])

    band_map = nt.nodes.new("ShaderNodeMapRange")
    band_map.clamp = True
    band_map.inputs["From Min"].default_value = 0.34
    band_map.inputs["From Max"].default_value = 0.68
    band_map.inputs["To Min"].default_value = 0.25
    band_map.inputs["To Max"].default_value = 1.0
    nt.links.new(noise_band.outputs["Fac"], band_map.inputs["Value"])

    cap_weighted = nt.nodes.new("ShaderNodeMath")
    cap_weighted.operation = "MULTIPLY"
    nt.links.new(noise_cap.outputs["Fac"], cap_weighted.inputs[0])
    nt.links.new(band_map.outputs["Result"], cap_weighted.inputs[1])

    ripple_mix = nt.nodes.new("ShaderNodeMath")
    ripple_mix.operation = "MULTIPLY_ADD"
    ripple_mix.inputs[1].default_value = 0.42
    nt.links.new(cap_weighted.outputs["Value"], ripple_mix.inputs[0])
    nt.links.new(noise_swell.outputs["Fac"], ripple_mix.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.032
    bump.inputs["Distance"].default_value = 0.09
    nt.links.new(ripple_mix.outputs["Value"], bump.inputs["Height"])

    rough_map = nt.nodes.new("ShaderNodeMapRange")
    rough_map.clamp = True
    rough_map.inputs["From Min"].default_value = 0.25
    rough_map.inputs["From Max"].default_value = 1.0
    rough_map.inputs["To Min"].default_value = 0.012
    rough_map.inputs["To Max"].default_value = 0.030
    nt.links.new(band_map.outputs["Result"], rough_map.inputs["Value"])

    bsdf.inputs["Base Color"].default_value = (0.008, 0.018, 0.030, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=16, y_segments=16, size=260.0)
    mesh = bpy.data.meshes.new("LakeKawaguchikoMesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    lake = bpy.data.objects.new("LakeKawaguchiko", mesh)
    bpy.context.collection.objects.link(lake)
    lake.location = (0.0, 90.0, 0.0)
    lake.data.materials.append(mat)
    return lake, val_sin, val_cos


# ---------------------------------------------------------------------------
# Fast, Silky Sunlit Morning Mist Ribbons (Translucent Cards -> 3x Faster GPU!)
# ---------------------------------------------------------------------------
def build_morning_mist_ribbons():
    """Create 3 layered feathered sunlit morning mist veils hugging the lake base (fast GPU rendering)."""
    mat = bpy.data.materials.new("MorningMistRibbonMat")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    diffuse = nt.nodes.new("ShaderNodeBsdfDiffuse")
    emit = nt.nodes.new("ShaderNodeEmission")
    add_sh = nt.nodes.new("ShaderNodeAddShader")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Soft horizontal edge fade (U: 0..1) and vertical fade (V: 0=water, 1=top)
    u_l = nt.nodes.new("ShaderNodeMapRange")
    u_l.clamp = True
    u_l.interpolation_type = "SMOOTHSTEP"
    u_l.inputs["From Min"].default_value = 0.0
    u_l.inputs["From Max"].default_value = 0.18
    nt.links.new(sep.outputs["X"], u_l.inputs["Value"])

    u_r = nt.nodes.new("ShaderNodeMapRange")
    u_r.clamp = True
    u_r.interpolation_type = "SMOOTHSTEP"
    u_r.inputs["From Min"].default_value = 1.0
    u_r.inputs["From Max"].default_value = 0.82
    nt.links.new(sep.outputs["X"], u_r.inputs["Value"])

    v_bot = nt.nodes.new("ShaderNodeMapRange")
    v_bot.clamp = True
    v_bot.interpolation_type = "SMOOTHSTEP"
    v_bot.inputs["From Min"].default_value = 0.0
    v_bot.inputs["From Max"].default_value = 0.22
    nt.links.new(sep.outputs["Y"], v_bot.inputs["Value"])

    v_top = nt.nodes.new("ShaderNodeMapRange")
    v_top.clamp = True
    v_top.interpolation_type = "SMOOTHSTEP"
    v_top.inputs["From Min"].default_value = 1.0
    v_top.inputs["From Max"].default_value = 0.18
    nt.links.new(sep.outputs["Y"], v_top.inputs["Value"])

    m_u = nt.nodes.new("ShaderNodeMath")
    m_u.operation = "MULTIPLY"
    nt.links.new(u_l.outputs["Result"], m_u.inputs[0])
    nt.links.new(u_r.outputs["Result"], m_u.inputs[1])

    m_v = nt.nodes.new("ShaderNodeMath")
    m_v.operation = "MULTIPLY"
    nt.links.new(v_bot.outputs["Result"], m_v.inputs[0])
    nt.links.new(v_top.outputs["Result"], m_v.inputs[1])

    m_env = nt.nodes.new("ShaderNodeMath")
    m_env.operation = "MULTIPLY"
    nt.links.new(m_u.outputs["Value"], m_env.inputs[0])
    nt.links.new(m_v.outputs["Value"], m_env.inputs[1])

    # Seamless periodic 4D wispy cloud noise
    val_sin = nt.nodes.new("ShaderNodeValue")
    val_sin.name = "MistPhaseSin"
    val_cos = nt.nodes.new("ShaderNodeValue")
    val_cos.name = "MistPhaseCos"
    val_cos.outputs[0].default_value = 1.0

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (4.8, 1.8, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Combine with phase for periodic drifting wisps
    sep_m = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep_m.inputs["Vector"])

    mul_ms = nt.nodes.new("ShaderNodeMath")
    mul_ms.operation = "MULTIPLY"
    mul_ms.inputs[1].default_value = 0.22
    nt.links.new(val_sin.outputs[0], mul_ms.inputs[0])

    mul_mc = nt.nodes.new("ShaderNodeMath")
    mul_mc.operation = "MULTIPLY"
    mul_mc.inputs[1].default_value = 0.22
    nt.links.new(val_cos.outputs[0], mul_mc.inputs[0])

    comb_m = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_m.outputs["X"], comb_m.inputs["X"])
    nt.links.new(sep_m.outputs["Y"], comb_m.inputs["Y"])
    nt.links.new(mul_ms.outputs["Value"], comb_m.inputs["Z"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 2.0
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.58
    nt.links.new(comb_m.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(mul_mc.outputs["Value"], noise.inputs["W"])

    wisp = nt.nodes.new("ShaderNodeMapRange")
    wisp.clamp = True
    wisp.interpolation_type = "SMOOTHSTEP"
    wisp.inputs["From Min"].default_value = 0.36
    wisp.inputs["From Max"].default_value = 0.78
    nt.links.new(noise.outputs["Fac"], wisp.inputs["Value"])

    op1 = nt.nodes.new("ShaderNodeMath")
    op1.operation = "MULTIPLY"
    nt.links.new(m_env.outputs["Value"], op1.inputs[0])
    nt.links.new(wisp.outputs["Result"], op1.inputs[1])

    op_final = nt.nodes.new("ShaderNodeMath")
    op_final.operation = "MULTIPLY"
    op_final.inputs[1].default_value = 0.28  # dreamy sunlit golden morning mist veil
    nt.links.new(op1.outputs["Value"], op_final.inputs[0])

    # Warm sunlit rose-peach dawn mist scatter
    diffuse.inputs["Color"].default_value = (1.0, 0.86, 0.76, 1.0)
    emit.inputs["Color"].default_value = (1.0, 0.78, 0.64, 1.0)
    emit.inputs["Strength"].default_value = 0.36
    nt.links.new(diffuse.outputs["BSDF"], add_sh.inputs[0])
    nt.links.new(emit.outputs["Emission"], add_sh.inputs[1])

    nt.links.new(op_final.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(add_sh.outputs["Shader"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    # Place 3 layered vertical mist cards hugging the far shoreline & Mount Fuji foothills
    ribbons = []
    for idx, (x, y, z, w, h) in enumerate([
        (-8.0, 68.0, 2.2, 130.0, 4.8),
        (12.0, 92.0, 3.1, 165.0, 6.6),
        (2.0, 122.0, 4.2, 200.0, 8.8),
    ]):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(x, y, z))
        plane = bpy.context.active_object
        plane.name = f"MorningMistRibbon_{idx}"
        plane.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        plane.scale = (w, h, 1.0)
        plane.data.materials.append(mat)
        # Mist cards must NEVER cast dark shadows onto the lake or mountains!
        plane.visible_shadow = False
        ribbons.append(plane)

    return ribbons, val_sin, val_cos


# ---------------------------------------------------------------------------
# Foreground Sculpted Cherry Blossom (Sakura) Branch + Real 5-Petal Blossoms
# ---------------------------------------------------------------------------
def build_sakura_materials():
    # 1. Dark Japanese Cherry Bark with lenticels & organic bump
    mat_bark = bpy.data.materials.new("SakuraBarkMat")
    nt = mat_bark.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (18.0, 3.2, 18.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.70
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.036, 0.020, 0.018, 1.0)
    e1 = ramp.color_ramp.elements.new(0.70)
    e1.color = (0.075, 0.042, 0.034, 1.0)
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = (0.15, 0.10, 0.088, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.52
    bump.inputs["Distance"].default_value = 0.016
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.74
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Richer Luminous Pastel-Pink Sakura Petal (stays distinctly blush-pink against dawn sky!)
    mat_petal = bpy.data.materials.new("SakuraPetalMat")
    ntp = mat_petal.node_tree
    ntp.nodes.clear()
    out_p = ntp.nodes.new("ShaderNodeOutputMaterial")
    bsdf_p = ntp.nodes.new("ShaderNodeBsdfPrincipled")
    transl_p = ntp.nodes.new("ShaderNodeBsdfTranslucent")
    mix_p = ntp.nodes.new("ShaderNodeMixShader")

    tc_p = ntp.nodes.new("ShaderNodeTexCoord")
    len_p = ntp.nodes.new("ShaderNodeVectorMath")
    len_p.operation = "LENGTH"
    ntp.links.new(tc_p.outputs["Object"], len_p.inputs[0])

    grad = ntp.nodes.new("ShaderNodeValToRGB")
    grad.color_ramp.elements[0].position = 0.012
    grad.color_ramp.elements[0].color = (0.92, 0.42, 0.58, 1.0)  # deep cherry-rose heart
    e_mid = grad.color_ramp.elements.new(0.035)
    e_mid.color = (0.99, 0.70, 0.80, 1.0)  # classic sakura pastel pink
    grad.color_ramp.elements[2].position = 0.078
    grad.color_ramp.elements[2].color = (1.0, 0.86, 0.91, 1.0)  # soft blush-ivory tips
    ntp.links.new(len_p.outputs["Value"], grad.inputs["Fac"])

    ntp.links.new(grad.outputs["Color"], bsdf_p.inputs["Base Color"])
    bsdf_p.inputs["Roughness"].default_value = 0.34
    bsdf_p.inputs["Specular IOR Level"].default_value = 0.35
    bsdf_p.inputs["Subsurface Weight"].default_value = 0.52
    bsdf_p.inputs["Subsurface Scale"].default_value = 0.020
    bsdf_p.inputs["Subsurface Radius"].default_value = (1.0, 0.56, 0.70)
    if "Sheen Weight" in bsdf_p.inputs:
        bsdf_p.inputs["Sheen Weight"].default_value = 0.35
        bsdf_p.inputs["Sheen Tint"].default_value = (1.0, 0.84, 0.90, 1.0)

    ntp.links.new(grad.outputs["Color"], transl_p.inputs["Color"])

    mix_p.inputs["Fac"].default_value = 0.48
    ntp.links.new(bsdf_p.outputs["BSDF"], mix_p.inputs[1])
    ntp.links.new(transl_p.outputs["BSDF"], mix_p.inputs[2])
    ntp.links.new(mix_p.outputs["Shader"], out_p.inputs["Surface"])

    # 3. Warm Golden Stamens
    mat_stamen = common.make_material(
        "SakuraStamenMat",
        base_color=(0.98, 0.72, 0.18, 1.0),
        roughness=0.40,
        emission_color=(1.0, 0.76, 0.24, 1.0),
        emission_strength=0.28,
    )

    # 4. Richer Rose-Pink Sakura Bud
    mat_bud = common.make_material(
        "SakuraBudMat",
        base_color=(0.86, 0.34, 0.52, 1.0),
        roughness=0.44,
    )
    mat_bud.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.35

    # 5. Tender Young Spring Sakura Leaf
    mat_leaf = common.make_material(
        "SakuraYoungLeafMat",
        base_color=(0.18, 0.28, 0.12, 1.0),
        roughness=0.46,
    )
    mat_leaf.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.35

    return mat_bark, mat_petal, mat_stamen, mat_bud, mat_leaf


def _add_notched_petal_to_bm(bm, mat_idx: int, length=0.072, width=0.052, cup=0.014, rot_mat=None):
    u_vals = [0.0, 0.28, 0.62, 0.88, 1.0]
    w_prof = [0.16, 0.62, 0.98, 0.90, 0.55]
    v_vals = [-1.0, -0.45, 0.0, 0.45, 1.0]

    grid = []
    for iu, u in enumerate(u_vals):
        row = []
        hw = 0.5 * width * w_prof[iu]
        for v in v_vals:
            x = v * hw
            y = u * length
            if iu == len(u_vals) - 1 and abs(v) < 0.1:
                y -= length * 0.17
            elif iu == len(u_vals) - 1 and abs(v) < 0.6:
                y += length * 0.04
            z = cup * (u * 0.75 + 0.45 * (v * v) * u) - 0.004 * (u * u)
            co = Vector((x, y, z))
            if rot_mat is not None:
                co = rot_mat @ co
            row.append(bm.verts.new(co))
        grid.append(row)

    for iu in range(len(u_vals) - 1):
        for iv in range(len(v_vals) - 1):
            f = bm.faces.new((grid[iu][iv], grid[iu][iv + 1], grid[iu + 1][iv + 1], grid[iu + 1][iv]))
            f.material_index = mat_idx
            f.smooth = True


def build_sakura_blossom_meshes(mat_petal, mat_stamen, mat_bud, mat_leaf):
    blossom_meshes = []
    for variant, (scale_f, tilt_deg, cup_f) in enumerate([
        (1.0, 16.0, 0.015),
        (0.86, 26.0, 0.020),
        (1.12, 10.0, 0.012),
    ]):
        bm = bmesh.new()
        for k in range(5):
            ang = k * (math.tau / 5.0) + variant * 0.25
            rot = Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(math.radians(tilt_deg), 4, "X")
            _add_notched_petal_to_bm(
                bm, mat_idx=0,
                length=0.078 * scale_f,
                width=0.058 * scale_f,
                cup=cup_f * scale_f,
                rot_mat=rot,
            )

        res_c = bmesh.ops.create_icosphere(
            bm, subdivisions=1, radius=0.011 * scale_f,
            matrix=Matrix.Translation((0.0, 0.0, 0.006 * scale_f)),
        )
        for v in res_c["verts"]:
            for f in v.link_faces:
                f.material_index = 1
                f.smooth = True

        for s in range(9):
            sa = s * (math.tau / 9.0) + 0.15
            rad = 0.022 * scale_f
            tip = Vector((rad * math.cos(sa), rad * math.sin(sa), 0.028 * scale_f))
            res_a = bmesh.ops.create_icosphere(
                bm, subdivisions=1, radius=0.0046 * scale_f,
                matrix=Matrix.Translation(tip),
            )
            for v in res_a["verts"]:
                for f in v.link_faces:
                    f.material_index = 1
                    f.smooth = True

        bm.normal_update()
        mesh = bpy.data.meshes.new(f"SakuraBlossomMesh_{variant}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat_petal)
        mesh.materials.append(mat_stamen)
        blossom_meshes.append(mesh)

    bm_bud = bmesh.new()
    res_b = bmesh.ops.create_uvsphere(bm_bud, u_segments=8, v_segments=6, radius=0.024)
    for v in res_b["verts"]:
        v.co.z *= 1.45
        if v.co.z > 0:
            v.co.x *= 1.0 - 0.35 * (v.co.z / 0.036)
            v.co.y *= 1.0 - 0.35 * (v.co.z / 0.036)
    bm_bud.normal_update()
    bud_mesh = bpy.data.meshes.new("SakuraBudMesh")
    bm_bud.to_mesh(bud_mesh)
    bm_bud.free()
    for p in bud_mesh.polygons:
        p.use_smooth = True
    bud_mesh.materials.append(mat_bud)

    bm_leaf = bmesh.new()
    _add_notched_petal_to_bm(bm_leaf, mat_idx=0, length=0.115, width=0.044, cup=0.010, rot_mat=None)
    bm_leaf.normal_update()
    leaf_mesh = bpy.data.meshes.new("SakuraLeafMesh")
    bm_leaf.to_mesh(leaf_mesh)
    bm_leaf.free()
    leaf_mesh.materials.append(mat_leaf)

    bm_pet = bmesh.new()
    _add_notched_petal_to_bm(
        bm_pet, mat_idx=0, length=0.076, width=0.054, cup=0.016,
        rot_mat=Matrix.Translation((0.0, -0.038, 0.0)),
    )
    bm_pet.normal_update()
    petal_mesh = bpy.data.meshes.new("DriftingSakuraPetalMesh")
    bm_pet.to_mesh(petal_mesh)
    bm_pet.free()
    petal_mesh.materials.append(mat_petal)

    return blossom_meshes, bud_mesh, leaf_mesh, petal_mesh


def create_tapered_branch_curve(name: str, pts_with_rad, material, parent):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.resolution_u = 18
    curve_data.bevel_depth = 1.0
    curve_data.bevel_resolution = 5
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new("NURBS")
    spline.points.add(len(pts_with_rad) - 1)
    for i, (x, y, z, r) in enumerate(pts_with_rad):
        spline.points[i].co = (x, y, z, 1.0)
        spline.points[i].radius = r
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(pts_with_rad))

    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    obj.parent = parent
    return obj


def build_foreground_sakura_branch(mat_bark, blossom_meshes, bud_mesh, leaf_mesh):
    """Sculpt a graceful organic S-curved Japanese cherry blossom branch framing the upper-left sky cleanly."""
    root = bpy.data.objects.new("SakuraBranchRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (-3.65, -26.4, 3.80)

    # Organic sumi-e S-curve arch (no harsh straight bar; clears Mount Fuji's left slope cleanly!)
    main_bough = [
        (-0.25, 0.15, 0.34, 0.054),
        (0.45, 0.06, -0.02, 0.042),
        (1.15, -0.08, -0.22, 0.032),
        (1.88, -0.16, -0.14, 0.023),
        (2.58, -0.06, -0.24, 0.015),
        (3.18, 0.06, -0.12, 0.007),
    ]
    create_tapered_branch_curve("SakuraMainBough", main_bough, mat_bark, root)

    sub_branches = [
        # Upper-left cascading spray hugging the left margin
        [
            (0.75, 0.00, -0.10, 0.024),
            (1.06, -0.26, -0.54, 0.016),
            (1.32, -0.38, -0.94, 0.011),
            (1.48, -0.32, -1.20, 0.005),
        ],
        # Mid-left graceful arching spray (lifted cleanly above Fuji's left snowline!)
        [
            (1.40, -0.10, -0.20, 0.022),
            (1.82, -0.34, -0.50, 0.015),
            (2.24, -0.44, -0.68, 0.010),
            (2.56, -0.34, -0.74, 0.005),
        ],
        # High delicate upper twig arching gracefully along the top sky border
        [
            (1.75, -0.14, -0.16, 0.018),
            (2.28, 0.10, 0.08, 0.013),
            (2.88, 0.22, 0.18, 0.009),
            (3.35, 0.26, 0.14, 0.004),
        ],
        # Near foreground left twig for rich optical depth
        [
            (0.52, 0.04, -0.04, 0.022),
            (0.70, -0.44, -0.48, 0.015),
            (0.84, -0.74, -0.88, 0.009),
            (1.00, -0.82, -1.14, 0.005),
        ],
        # Delicate tip fork reaching gently toward upper-center-left
        [
            (2.42, -0.08, -0.22, 0.014),
            (2.86, -0.28, -0.40, 0.009),
            (3.22, -0.34, -0.50, 0.005),
        ],
        # Back depth twig
        [
            (1.08, -0.04, -0.20, 0.016),
            (1.52, 0.30, -0.08, 0.011),
            (1.98, 0.42, 0.02, 0.006),
        ],
    ]

    for idx, pts in enumerate(sub_branches):
        create_tapered_branch_curve(f"SakuraSubBranch_{idx}", pts, mat_bark, root)

    rng = random.Random(2026)

    def sample_polyline(pts, t):
        seg_f = t * (len(pts) - 1)
        i0 = min(len(pts) - 2, int(seg_f))
        frac = seg_f - i0
        p0 = Vector(pts[i0][:3])
        p1 = Vector(pts[i0 + 1][:3])
        return p0.lerp(p1, frac)

    cluster_nodes = []
    for t in [0.24, 0.36, 0.48, 0.60, 0.72, 0.82, 0.91, 1.0]:
        cluster_nodes.append((sample_polyline(main_bough, t), 5))

    for pts in sub_branches:
        for t in [0.22, 0.42, 0.62, 0.78, 0.90, 1.0]:
            cluster_nodes.append((sample_polyline(pts, t), rng.randint(4, 6)))

    flower_idx = 0
    for node_pos, count in cluster_nodes:
        for _ in range(count):
            offset = Vector((
                rng.uniform(-0.11, 0.11),
                rng.uniform(-0.11, 0.11),
                rng.uniform(-0.09, 0.09),
            ))
            pos = node_pos + offset
            mesh = rng.choice(blossom_meshes)
            f_obj = bpy.data.objects.new(f"SakuraBlossom_{flower_idx}", mesh)
            bpy.context.collection.objects.link(f_obj)
            f_obj.parent = root
            f_obj.location = pos
            f_obj.rotation_euler = (
                math.radians(rng.uniform(-115.0, -35.0)),
                math.radians(rng.uniform(-45.0, 45.0)),
                math.radians(rng.uniform(-180.0, 180.0)),
            )
            sc = rng.uniform(0.90, 1.44)
            f_obj.scale = (sc, sc, sc)
            flower_idx += 1

        for b in range(rng.randint(1, 2)):
            b_obj = bpy.data.objects.new(f"SakuraBud_{flower_idx}_{b}", bud_mesh)
            bpy.context.collection.objects.link(b_obj)
            b_obj.parent = root
            b_obj.location = node_pos + Vector((
                rng.uniform(-0.08, 0.08),
                rng.uniform(-0.08, 0.08),
                rng.uniform(-0.07, 0.07),
            ))
            b_obj.rotation_euler = (rng.uniform(0, math.tau), rng.uniform(0, math.tau), rng.uniform(0, math.tau))
            bsc = rng.uniform(0.82, 1.25)
            b_obj.scale = (bsc, bsc, bsc)

        if rng.random() < 0.34:
            l_obj = bpy.data.objects.new(f"SakuraLeaf_{flower_idx}", leaf_mesh)
            bpy.context.collection.objects.link(l_obj)
            l_obj.parent = root
            l_obj.location = node_pos + Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(-0.05, 0.05)))
            l_obj.rotation_euler = (
                math.radians(rng.uniform(-60, 40)),
                math.radians(rng.uniform(-50, 50)),
                math.radians(rng.uniform(0, 360)),
            )
            lsc = rng.uniform(0.75, 1.15)
            l_obj.scale = (lsc, lsc, lsc)

    print(f"[fuji] Built foreground sakura branch with {flower_idx} sculpted 5-petal blossoms")
    return root


# ---------------------------------------------------------------------------
# 78 Drifting Sakura Petals in an Exact Seamless 120-Frame Periodic Loop
# ---------------------------------------------------------------------------
def build_drifting_petals(petal_mesh, count: int = 78):
    rng = random.Random(777)
    petals = []

    for i in range(count):
        obj = bpy.data.objects.new(f"DriftingPetal_{i}", petal_mesh)
        bpy.context.collection.objects.link(obj)
        mode = "drift" if i < 46 else "orbit"
        sc_base = rng.uniform(0.65, 1.22)

        if mode == "drift":
            y_depth = rng.uniform(-28.4, -18.5)
            depth_scale = (y_depth - (-32.0)) / 5.6
            x_start = rng.uniform(-2.6, 0.8) * depth_scale
            z_start = rng.uniform(2.6, 4.1) * (0.65 + 0.35 * depth_scale)
            dx = rng.uniform(1.6, 3.6) * depth_scale
            dz = -rng.uniform(1.2, 2.5) * depth_scale
            phase_off = rng.random()
            sway_amp = rng.uniform(0.08, 0.24) * depth_scale
            sway_freq = rng.choice([1, 2])
            rot0 = (rng.uniform(0, math.tau), rng.uniform(0, math.tau), rng.uniform(0, math.tau))
            rot_k = (rng.choice([-2, -1, 1, 2]), rng.choice([-2, -1, 1, 2]), rng.choice([-1, 1]))
            petals.append({
                "obj": obj, "mode": mode, "scale": sc_base,
                "x0": x_start, "y0": y_depth, "z0": z_start,
                "dx": dx, "dz": dz, "off": phase_off,
                "sway_amp": sway_amp, "sway_freq": sway_freq,
                "rot0": rot0, "rot_k": rot_k,
            })
        else:
            y_depth = rng.uniform(-27.8, -16.0)
            depth_scale = (y_depth - (-32.0)) / 5.6
            x0 = rng.uniform(-2.1, 2.2) * depth_scale
            z0 = rng.uniform(0.95, 3.5) * (0.65 + 0.35 * depth_scale)
            ax = rng.uniform(0.18, 0.55) * depth_scale
            az = rng.uniform(0.10, 0.30) * depth_scale
            ay = rng.uniform(0.08, 0.25)
            phi = rng.uniform(0, math.tau)
            rot0 = (rng.uniform(0, math.tau), rng.uniform(0, math.tau), rng.uniform(0, math.tau))
            rot_k = (rng.choice([-1, 1]), rng.choice([-1, 1]), rng.choice([-2, -1, 1, 2]))
            petals.append({
                "obj": obj, "mode": mode, "scale": sc_base,
                "x0": x0, "y0": y_depth, "z0": z0,
                "ax": ax, "ay": ay, "az": az, "phi": phi,
                "rot0": rot0, "rot_k": rot_k,
            })
    return petals


def update_petals(petals, frame_idx_0: int):
    u_global = (frame_idx_0 % FRAMES) / FRAMES
    p = math.tau * u_global

    for item in petals:
        obj = item["obj"]
        sc_base = item["scale"]
        r0 = item["rot0"]
        rk = item["rot_k"]

        if item["mode"] == "drift":
            u = (u_global + item["off"]) % 1.0
            env = smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.86, 1.0, u))
            sway = math.sin(u * math.tau * item["sway_freq"] + item["off"] * math.tau) * item["sway_amp"]
            x = item["x0"] + item["dx"] * u + sway * 0.45
            y = item["y0"] + math.cos(u * math.tau + item["off"] * 5.0) * 0.14
            z = item["z0"] + item["dz"] * u + sway
            obj.location = (x, y, max(0.08, z))
            s = max(0.0001, sc_base * env)
            obj.scale = (s, s, s)
            obj.rotation_euler = (
                r0[0] + rk[0] * u * math.tau,
                r0[1] + rk[1] * u * math.tau,
                r0[2] + rk[2] * u * math.tau,
            )
        else:
            phi = item["phi"]
            x = item["x0"] + item["ax"] * math.sin(p + phi)
            y = item["y0"] + item["ay"] * math.cos(p + phi)
            z = item["z0"] + item["az"] * math.sin(2.0 * p + phi) * 0.5 + item["az"] * math.cos(p + phi) * 0.5
            obj.location = (x, y, max(0.12, z))
            obj.scale = (sc_base, sc_base, sc_base)
            obj.rotation_euler = (
                r0[0] + rk[0] * p + 0.35 * math.sin(p + phi),
                r0[1] + rk[1] * p + 0.35 * math.cos(p + phi),
                r0[2] + rk[2] * p,
            )


# ---------------------------------------------------------------------------
# Camera & Main Orchestration
# ---------------------------------------------------------------------------
def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Render Mount Fuji Golden Dawn hero asset.")
    parser.add_argument("--poster-only", action="store_true", help="Render only the 1920x1080 WebP poster frame.")
    parser.add_argument("--samples", type=int, default=DEFAULT_SAMPLES, help="Cycles samples per frame.")
    parser.add_argument("--poster-frame", type=int, default=1, help="Frame index for the poster image.")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    scene = common.reset_scene()
    configure_color_and_cycles(scene, samples=args.samples)
    setup_dawn_world(scene)

    build_mount_fuji(center=(4.5, 178.0, -0.35))
    build_shoreline_peninsulas_and_pines()
    build_torii_and_lantern()
    _, water_sin, water_cos = build_mirror_lake()
    _, mist_sin, mist_cos = build_morning_mist_ribbons()

    mat_bark, mat_petal, mat_stamen, mat_bud, mat_leaf = build_sakura_materials()
    blossom_meshes, bud_mesh, leaf_mesh, petal_mesh = build_sakura_blossom_meshes(
        mat_petal, mat_stamen, mat_bud, mat_leaf
    )
    sakura_root = build_foreground_sakura_branch(mat_bark, blossom_meshes, bud_mesh, leaf_mesh)
    petals = build_drifting_petals(petal_mesh, count=78)

    cam_base_loc = Vector((0.0, -32.0, 2.35))
    cam_target = Vector((1.5, 65.0, 5.2))
    cam = common.add_camera("FujiDawnCam", cam_base_loc, target=cam_target, lens=45.0, use_dof=True, fstop=11.0)
    cam.data.clip_start = 0.1
    cam.data.clip_end = 1500.0
    cam.data.dof.focus_distance = 160.0

    def animate(sc):
        frame_0 = sc.frame_current - 1
        p = math.tau * (frame_0 % FRAMES) / FRAMES

        sp = math.sin(p)
        cp = math.cos(p)
        water_sin.outputs[0].default_value = sp
        water_cos.outputs[0].default_value = cp
        mist_sin.outputs[0].default_value = sp
        mist_cos.outputs[0].default_value = cp

        sakura_root.rotation_euler = (
            math.radians(0.85 * math.sin(p) + 0.35 * math.sin(2.0 * p + 0.6)),
            math.radians(1.15 * math.cos(p - 0.3)),
            math.radians(0.65 * math.sin(p + 0.8)),
        )

        update_petals(petals, frame_0)

        cam.location = (
            cam_base_loc.x + 0.12 * math.sin(p),
            cam_base_loc.y + 0.08 * math.cos(p),
            cam_base_loc.z + 0.045 * math.sin(p + 0.4),
        )
        common.aim_at(cam, cam_target)

    bpy.app.handlers.frame_change_pre.append(animate)
    scene.frame_set(args.poster_frame)
    animate(scene)

    poster_path = OUT_DIR / "hero-hybrid-ai.webp"
    mp4_path = OUT_DIR / "hero-hybrid-ai.mp4"
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.poster_only:
        scene.frame_set(args.poster_frame)
        animate(scene)
        scene.render.image_settings.media_type = "IMAGE"
        scene.render.image_settings.file_format = "WEBP"
        scene.render.image_settings.quality = 92
        scene.render.filepath = str(poster_path)
        bpy.ops.render.render(write_still=True)
        print(f"[fuji] Poster rendered: {poster_path}")
    else:
        common.render_video_and_poster(
            scene,
            mp4_path=mp4_path,
            poster_path=poster_path,
            poster_frame=args.poster_frame,
            crf="HIGH",
        )
        print(f"[fuji] Poster & 120-frame MP4 rendered: {mp4_path}")


if __name__ == "__main__":
    main()
