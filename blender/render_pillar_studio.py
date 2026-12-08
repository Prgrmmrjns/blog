"""Render breathtaking Japanese Cherry Blossom Grove & Tranquil Pond at Dusk.

Outputs:
  - public/blender/pillar-studio.webp (1280x800 HD poster)
  - public/blender/pillar-studio.mp4  (1280x800, 120 frames, 4.0s @ 30fps seamless loop)

Usage:
  blender --background --python render_pillar_studio.py -- --poster-only
  blender --background --python render_pillar_studio.py
"""

import argparse
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

OUT_DIR = Path(__file__).resolve().parent.parent / "public" / "blender"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
WIDTH = 1280
HEIGHT = 800
FRAMES = 120
FPS = 30
DEFAULT_SAMPLES = 28


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Render Sakura Lantern Pond at Dusk")
    parser.add_argument("--poster-only", action="store_true", help="Render only pillar-studio.webp")
    parser.add_argument("--samples", type=int, default=DEFAULT_SAMPLES, help="Cycles samples")
    parser.add_argument("--poster-frame", type=int, default=18, help="Frame index for poster")
    return parser.parse_args(argv)


# ---------------------------------------------------------------------------
# Deterministic terrain heightfield
# ---------------------------------------------------------------------------

def pond_center_x(y: float) -> float:
    return -0.25 * math.sin((y - 1.2) * 0.40) + 0.14 * math.cos(y * 0.22)


def terrain_height(x: float, y: float) -> float:
    """Natural garden pond basin curving between mossy banks and secluded temple-garden hills."""
    cx = pond_center_x(y)
    dx = x - cx

    # Pond half-width stays open in foreground, curves naturally into a tranquil cove around y = 6.2
    if y < 6.1:
        pond_hw = 2.85 + 0.42 * math.sin((y + 1.2) * 0.52)
    else:
        pond_hw = max(0.15, 2.85 * math.exp(-((y - 6.1) * 0.52) ** 2))

    side_dist = abs(dx) - pond_hw
    far_dist = (y - 6.35) * 1.10 - 0.65 * math.cos(x * 0.38)

    if side_dist < 0.0 and far_dist < 0.0:
        edge_d = max(side_dist, far_dist)
    else:
        edge_d = math.sqrt(max(0.0, side_dist) ** 2 + max(0.0, far_dist) ** 2)

    # Natural mossy rock promontory on right edge for the hero Yukimi-doro lantern at (2.15, 2.25)
    prom_d = math.hypot((x - 2.48) / 1.20, (y - 2.25) / 1.15)
    prom_lift = 0.55 * math.exp(-(prom_d ** 2) * 1.45)

    # Gentle left bank rise for hero left sakura
    left_mound = 0.36 * math.exp(-(((x + 4.35) / 2.3) ** 2 + ((y - 1.8) / 2.5) ** 2))

    if edge_d < 0.0:
        h = -0.58 * math.tanh(-edge_d * 1.10)
    else:
        h = 0.05 + 0.48 * math.tanh(edge_d * 0.52) + 0.048 * edge_d

    h += prom_lift + left_mound

    # Gentle dark-forested distant hills (y > 10.0) with a wide serene central saddle for twilight sky
    if y > 10.0:
        t = (y - 10.0) / 16.0
        hill_ridge = (
            0.85 * (t ** 1.30)
            + 0.42 * t * math.sin(x * 0.22 + 0.5)
            + 0.25 * t * math.cos(x * 0.44 - 0.3)
        )
        valley_dip = 0.78 * t * math.exp(-((x - 0.10) / 5.2) ** 2)
        h += max(0.0, hill_ridge - valley_dip)

    micro = (
        0.055 * math.sin(x * 1.35 + y * 0.92)
        + 0.038 * math.cos(x * 2.5 - y * 1.90)
        + 0.022 * math.sin(x * 4.3 + y * 3.8)
    )
    h += micro

    if y < -3.2 and abs(dx) < 2.4:
        h = min(h, -0.38)

    return h


# ---------------------------------------------------------------------------
# Shader helpers (Blender 5.4 compatible)
# ---------------------------------------------------------------------------

def mix_rgba(nt, fac_sock, col_a, col_b):
    """Create a Blender 4.x/5.x ShaderNodeMix in RGBA mode."""
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.clamp_factor = True
    if isinstance(fac_sock, (int, float)):
        mix.inputs[0].default_value = float(fac_sock)
    else:
        nt.links.new(fac_sock, mix.inputs[0])

    a_inp = mix.inputs[6]
    b_inp = mix.inputs[7]
    if isinstance(col_a, (tuple, list)):
        a_inp.default_value = col_a
    else:
        nt.links.new(col_a, a_inp)
    if isinstance(col_b, (tuple, list)):
        b_inp.default_value = col_b
    else:
        nt.links.new(col_b, b_inp)
    return mix, mix.outputs[2]


def setup_dusk_world_and_compositor(scene):
    """Configure pastel indigo-to-peach twilight sky (CC0 HDRI) + soft Blender 5.4 Bloom glow."""
    world = bpy.data.worlds.new("SakuraDuskWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    # Procedural pastel indigo-to-peach dusk fallback / tint layer
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])

    elev_ramp = nt.nodes.new("ShaderNodeValToRGB")
    elev_ramp.color_ramp.interpolation = "B_SPLINE"
    els = elev_ramp.color_ramp.elements
    els[0].position = 0.0
    els[0].color = (0.14, 0.09, 0.18, 1.0)
    els[1].position = 0.08
    els[1].color = (1.00, 0.50, 0.38, 1.0)   # Warm peach-apricot twilight horizon
    e2 = elev_ramp.color_ramp.elements.new(0.24)
    e2.color = (0.62, 0.38, 0.62, 1.0)       # Soft rose-lavender mid-dusk
    e3 = elev_ramp.color_ramp.elements.new(0.46)
    e3.color = (0.18, 0.24, 0.62, 1.0)       # Pastel twilight periwinkle-indigo
    e4 = elev_ramp.color_ramp.elements.new(0.75)
    e4.color = (0.055, 0.09, 0.28, 1.0)      # Deep serene indigo twilight overhead

    clamp_z = nt.nodes.new("ShaderNodeMapRange")
    clamp_z.inputs["From Min"].default_value = -0.01
    clamp_z.inputs["From Max"].default_value = 0.28
    clamp_z.inputs["To Min"].default_value = 0.0
    clamp_z.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], clamp_z.inputs["Value"])
    nt.links.new(clamp_z.outputs["Result"], elev_ramp.inputs["Fac"])

    hdri_path = None
    for candidate in ("sky_twilight.hdr", "sky_twilight.exr"):
        p = ASSETS_DIR / candidate
        if p.exists() and p.stat().st_size > 10_000:
            hdri_path = p
            break

    if hdri_path is not None:
        print(f"[sakura] Using CC0 twilight HDRI: {hdri_path}")
        env_map = nt.nodes.new("ShaderNodeMapping")
        # Rotate peak warm twilight horizon glow (u=0.606) softly behind the central grove (+Y)
        env_map.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-124.0))
        nt.links.new(tex_coord.outputs["Generated"], env_map.inputs["Vector"])

        env_tex = nt.nodes.new("ShaderNodeTexEnvironment")
        env_tex.image = bpy.data.images.load(str(hdri_path))
        nt.links.new(env_map.outputs["Vector"], env_tex.inputs["Vector"])

        # Real HDRI clouds & lighting harmonized with pastel peach-to-indigo dusk gradient
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 1.20
        hsv.inputs["Value"].default_value = 1.0
        nt.links.new(env_tex.outputs["Color"], hsv.inputs["Color"])

        # 52% blend with crisp pastel peach->lavender->indigo ramp so the full twilight gradient shines in frame!
        _, rich_dusk = mix_rgba(nt, 0.52, hsv.outputs["Color"], elev_ramp.outputs["Color"])

        light_path = nt.nodes.new("ShaderNodeLightPath")

        is_vis = nt.nodes.new("ShaderNodeMath")
        is_vis.operation = "MAXIMUM"
        nt.links.new(light_path.outputs["Is Camera Ray"], is_vis.inputs[0])
        nt.links.new(light_path.outputs["Is Glossy Ray"], is_vis.inputs[1])

        bg_vis = nt.nodes.new("ShaderNodeBackground")
        bg_vis.inputs["Strength"].default_value = 0.64
        nt.links.new(rich_dusk, bg_vis.inputs["Color"])

        bg_diff = nt.nodes.new("ShaderNodeBackground")
        bg_diff.inputs["Strength"].default_value = 0.36
        nt.links.new(rich_dusk, bg_diff.inputs["Color"])

        mix_s = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(is_vis.outputs["Value"], mix_s.inputs["Fac"])
        nt.links.new(bg_diff.outputs["Background"], mix_s.inputs[1])
        nt.links.new(bg_vis.outputs["Background"], mix_s.inputs[2])
        nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    else:
        print("[sakura] Using procedural pastel indigo-to-peach twilight sky")
        bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Strength"].default_value = 0.65
        nt.links.new(elev_ramp.outputs["Color"], bg.inputs["Color"])
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # AgX filmic color management tuned for luminous, warm, peaceful dusk
    vs = scene.view_settings
    try:
        vs.view_transform = "AgX"
        try:
            vs.look = "AgX - Medium High Contrast"
        except Exception:
            vs.look = "None"
    except Exception:
        vs.view_transform = "Filmic"
    vs.exposure = 0.22

    # Blender 5.4 Compositor: soft natural golden Bloom halation (NO star streaks!)
    try:
        cnt = getattr(scene, "compositing_node_group", None)
        if cnt is None:
            cnt = bpy.data.node_groups.new("Compositor", "CompositorNodeTree")
            scene.compositing_node_group = cnt
        cnt.nodes.clear()
        if hasattr(cnt, "interface") and not any(
            s.name == "Image" and s.in_out == "OUTPUT" for s in cnt.interface.items_tree
        ):
            cnt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

        rl = cnt.nodes.new("CompositorNodeRLayers")
        glare = cnt.nodes.new("CompositorNodeGlare")
        out_c = cnt.nodes.new("NodeGroupOutput")

        if "Type" in glare.inputs:
            glare.inputs["Type"].default_value = "Bloom"
        if "Quality" in glare.inputs:
            glare.inputs["Quality"].default_value = "High"
        if "Threshold" in glare.inputs:
            glare.inputs["Threshold"].default_value = 1.30
        if "Smoothness" in glare.inputs:
            glare.inputs["Smoothness"].default_value = 0.40
        if "Strength" in glare.inputs:
            glare.inputs["Strength"].default_value = 0.34
        if "Size" in glare.inputs:
            glare.inputs["Size"].default_value = 0.72
        if "Tint" in glare.inputs:
            glare.inputs["Tint"].default_value = (1.0, 0.80, 0.56, 1.0)

        cnt.links.new(rl.outputs[0], glare.inputs[0])
        cnt.links.new(glare.outputs[0], out_c.inputs[0])
    except Exception as exc:
        print(f"[sakura] Compositor bloom skipped: {exc}")


# ---------------------------------------------------------------------------
# Procedural Natural Materials
# ---------------------------------------------------------------------------

def make_mossy_bank_material():
    """Deep Kyoto temple-garden velvety emerald moss with damp dark banks & speckled fallen petals."""
    mat = bpy.data.materials.new("MossyGardenBank")
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])

    # Macro mossy patchiness + soil variation
    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 1.4
    n_macro.inputs["Detail"].default_value = 8.0
    n_macro.inputs["Roughness"].default_value = 0.68
    nt.links.new(geom.outputs["Position"], n_macro.inputs["Vector"])

    # Fine moss micro-grain
    n_micro = nt.nodes.new("ShaderNodeTexNoise")
    n_micro.inputs["Scale"].default_value = 28.0
    n_micro.inputs["Detail"].default_value = 10.0
    n_micro.inputs["Roughness"].default_value = 0.78
    nt.links.new(geom.outputs["Position"], n_micro.inputs["Vector"])

    # Deep lush Japanese moss palette (rich forest emerald -> warm mossy olive)
    moss_ramp = nt.nodes.new("ShaderNodeValToRGB")
    moss_ramp.color_ramp.elements[0].position = 0.25
    moss_ramp.color_ramp.elements[0].color = (0.014, 0.042, 0.012, 1.0)
    e_mid = moss_ramp.color_ramp.elements.new(0.55)
    e_mid.color = (0.036, 0.088, 0.020, 1.0)
    moss_ramp.color_ramp.elements[2].position = 0.82
    moss_ramp.color_ramp.elements[2].color = (0.068, 0.138, 0.030, 1.0)
    nt.links.new(n_macro.outputs["Fac"], moss_ramp.inputs["Fac"])

    # Tiny speckled fallen sakura petals dusted softly over the mossy ground
    n_speck = nt.nodes.new("ShaderNodeTexVoronoi")
    n_speck.inputs["Scale"].default_value = 14.0
    nt.links.new(geom.outputs["Position"], n_speck.inputs["Vector"])

    speck_mask = nt.nodes.new("ShaderNodeMapRange")
    speck_mask.inputs["From Min"].default_value = 0.0
    speck_mask.inputs["From Max"].default_value = 0.14
    speck_mask.inputs["To Min"].default_value = 1.0
    speck_mask.inputs["To Max"].default_value = 0.0
    nt.links.new(n_speck.outputs["Distance"], speck_mask.inputs["Value"])

    # Modulate petal dust by macro patches so petals gather in natural drifts
    n_drift = nt.nodes.new("ShaderNodeTexNoise")
    n_drift.inputs["Scale"].default_value = 0.65
    nt.links.new(geom.outputs["Position"], n_drift.inputs["Vector"])

    drift_ramp = nt.nodes.new("ShaderNodeMapRange")
    drift_ramp.inputs["From Min"].default_value = 0.48
    drift_ramp.inputs["From Max"].default_value = 0.72
    nt.links.new(n_drift.outputs["Fac"], drift_ramp.inputs["Value"])

    petal_dust_fac = nt.nodes.new("ShaderNodeMath")
    petal_dust_fac.operation = "MULTIPLY"
    nt.links.new(speck_mask.outputs["Result"], petal_dust_fac.inputs[0])
    nt.links.new(drift_ramp.outputs["Result"], petal_dust_fac.inputs[1])

    _, moss_with_petals = mix_rgba(
        nt,
        petal_dust_fac.outputs["Value"],
        moss_ramp.outputs["Color"],
        (0.85, 0.56, 0.65, 1.0),
    )

    # Wet shoreline transition (z from -0.02 to +0.20)
    shore_mask = nt.nodes.new("ShaderNodeMapRange")
    shore_mask.inputs["From Min"].default_value = -0.02
    shore_mask.inputs["From Max"].default_value = 0.22
    nt.links.new(sep_pos.outputs["Z"], shore_mask.inputs["Value"])

    _, base_col = mix_rgba(
        nt,
        shore_mask.outputs["Result"],
        (0.010, 0.012, 0.011, 1.0),  # Dark wet riverbed stone/silt
        moss_with_petals,
    )
    nt.links.new(base_col, bsdf.inputs["Base Color"])

    rough_map = nt.nodes.new("ShaderNodeMapRange")
    rough_map.inputs["From Min"].default_value = 0.0
    rough_map.inputs["From Max"].default_value = 1.0
    rough_map.inputs["To Min"].default_value = 0.14
    rough_map.inputs["To Max"].default_value = 0.88
    nt.links.new(shore_mask.outputs["Result"], rough_map.inputs["Value"])
    nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])

    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.08

    # Layered macro + micro velvety moss bump
    mix_h = nt.nodes.new("ShaderNodeMath")
    mix_h.operation = "ADD"
    nt.links.new(n_macro.outputs["Fac"], mix_h.inputs[0])
    nt.links.new(n_micro.outputs["Fac"], mix_h.inputs[1])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.65
    bump.inputs["Distance"].default_value = 0.045
    nt.links.new(mix_h.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_pond_water_material(ripple_centers):
    """Dark mirror-like garden pond water with seamless concentric & gentle breeze ripples."""
    mat = bpy.data.materials.new("TranquilPondWater")
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    bsdf.inputs["Base Color"].default_value = (0.004, 0.012, 0.016, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.014
    bsdf.inputs["IOR"].default_value = 1.333
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.62
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.18
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.40
        bsdf.inputs["Coat Roughness"].default_value = 0.010

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    n_phase_cos = nt.nodes.new("ShaderNodeValue")
    n_phase_cos.name = "LoopCos"
    n_phase_cos.outputs[0].default_value = 0.22

    n_phase_sin = nt.nodes.new("ShaderNodeValue")
    n_phase_sin.name = "LoopSin"
    n_phase_sin.outputs[0].default_value = 0.0

    n_phase_ang = nt.nodes.new("ShaderNodeValue")
    n_phase_ang.name = "LoopPhase"
    n_phase_ang.outputs[0].default_value = 0.0

    # 1. Gentle seamless 4D wind micro-ripples
    sx = nt.nodes.new("ShaderNodeMath")
    sx.operation = "MULTIPLY"
    sx.inputs[1].default_value = 0.90
    nt.links.new(sep.outputs["X"], sx.inputs[0])

    sy = nt.nodes.new("ShaderNodeMath")
    sy.operation = "MULTIPLY"
    sy.inputs[1].default_value = 1.45
    nt.links.new(sep.outputs["Y"], sy.inputs[0])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sx.outputs["Value"], comb.inputs["X"])
    nt.links.new(sy.outputs["Value"], comb.inputs["Y"])
    nt.links.new(n_phase_cos.outputs[0], comb.inputs["Z"])

    noise_wind = nt.nodes.new("ShaderNodeTexNoise")
    noise_wind.noise_dimensions = "4D"
    noise_wind.inputs["Scale"].default_value = 2.6
    noise_wind.inputs["Detail"].default_value = 4.0
    noise_wind.inputs["Roughness"].default_value = 0.42
    nt.links.new(comb.outputs["Vector"], noise_wind.inputs["Vector"])
    nt.links.new(n_phase_sin.outputs[0], noise_wind.inputs["W"])

    wind_scaled = nt.nodes.new("ShaderNodeMath")
    wind_scaled.operation = "MULTIPLY"
    wind_scaled.inputs[1].default_value = 0.11
    nt.links.new(noise_wind.outputs["Fac"], wind_scaled.inputs[0])

    total_height = wind_scaled.outputs["Value"]

    # 2. Delicate concentric ring ripples radiating around stepping stones & water-edge lantern
    for cx, cy, freq, decay, amp, phase_off in ripple_centers:
        dx = nt.nodes.new("ShaderNodeMath")
        dx.operation = "SUBTRACT"
        dx.inputs[1].default_value = cx
        nt.links.new(sep.outputs["X"], dx.inputs[0])

        dy = nt.nodes.new("ShaderNodeMath")
        dy.operation = "SUBTRACT"
        dy.inputs[1].default_value = cy
        nt.links.new(sep.outputs["Y"], dy.inputs[0])

        dx2 = nt.nodes.new("ShaderNodeMath")
        dx2.operation = "MULTIPLY"
        nt.links.new(dx.outputs["Value"], dx2.inputs[0])
        nt.links.new(dx.outputs["Value"], dx2.inputs[1])

        dy2 = nt.nodes.new("ShaderNodeMath")
        dy2.operation = "MULTIPLY"
        nt.links.new(dy.outputs["Value"], dy2.inputs[0])
        nt.links.new(dy.outputs["Value"], dy2.inputs[1])

        r2 = nt.nodes.new("ShaderNodeMath")
        r2.operation = "ADD"
        nt.links.new(dx2.outputs["Value"], r2.inputs[0])
        nt.links.new(dy2.outputs["Value"], r2.inputs[1])

        dist = nt.nodes.new("ShaderNodeMath")
        dist.operation = "SQRT"
        nt.links.new(r2.outputs["Value"], dist.inputs[0])

        arg_d = nt.nodes.new("ShaderNodeMath")
        arg_d.operation = "MULTIPLY"
        arg_d.inputs[1].default_value = freq
        nt.links.new(dist.outputs["Value"], arg_d.inputs[0])

        ph_shift = nt.nodes.new("ShaderNodeMath")
        ph_shift.operation = "ADD"
        ph_shift.inputs[1].default_value = phase_off
        nt.links.new(n_phase_ang.outputs[0], ph_shift.inputs[0])

        arg = nt.nodes.new("ShaderNodeMath")
        arg.operation = "SUBTRACT"
        nt.links.new(arg_d.outputs["Value"], arg.inputs[0])
        nt.links.new(ph_shift.outputs["Value"], arg.inputs[1])

        wave = nt.nodes.new("ShaderNodeMath")
        wave.operation = "SINE"
        nt.links.new(arg.outputs["Value"], wave.inputs[0])

        neg_d = nt.nodes.new("ShaderNodeMath")
        neg_d.operation = "MULTIPLY"
        neg_d.inputs[1].default_value = -decay
        nt.links.new(dist.outputs["Value"], neg_d.inputs[0])

        atten = nt.nodes.new("ShaderNodeMath")
        atten.operation = "EXPONENT"
        nt.links.new(neg_d.outputs["Value"], atten.inputs[0])

        ring = nt.nodes.new("ShaderNodeMath")
        ring.operation = "MULTIPLY"
        nt.links.new(wave.outputs["Value"], ring.inputs[0])
        nt.links.new(atten.outputs["Value"], ring.inputs[1])

        ring_amp = nt.nodes.new("ShaderNodeMath")
        ring_amp.operation = "MULTIPLY"
        ring_amp.inputs[1].default_value = amp
        nt.links.new(ring.outputs["Value"], ring_amp.inputs[0])

        add_h = nt.nodes.new("ShaderNodeMath")
        add_h.operation = "ADD"
        nt.links.new(total_height, add_h.inputs[0])
        nt.links.new(ring_amp.outputs["Value"], add_h.inputs[1])
        total_height = add_h.outputs["Value"]

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.088  # Crisp delicate concentric shimmer in golden reflections
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(total_height, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat, n_phase_cos, n_phase_sin, n_phase_ang


def make_mossy_stone_material(name="MossyRiverStone", moss_amount=0.65, stone_brightness=0.88):
    """Weathered dark Japanese granite with glossy wet waterline collar and velvety emerald moss."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])
    nt.links.new(geom.outputs["Normal"], sep_nrm.inputs["Vector"])

    n_stone = nt.nodes.new("ShaderNodeTexNoise")
    n_stone.inputs["Scale"].default_value = 9.0
    n_stone.inputs["Detail"].default_value = 10.0
    n_stone.inputs["Roughness"].default_value = 0.72
    nt.links.new(geom.outputs["Position"], n_stone.inputs["Vector"])

    n_crag = nt.nodes.new("ShaderNodeTexVoronoi")
    n_crag.feature = "DISTANCE_TO_EDGE"
    n_crag.inputs["Scale"].default_value = 3.8
    nt.links.new(geom.outputs["Position"], n_crag.inputs["Vector"])

    stone_ramp = nt.nodes.new("ShaderNodeValToRGB")
    b = stone_brightness
    stone_ramp.color_ramp.elements[0].position = 0.25
    stone_ramp.color_ramp.elements[0].color = (0.045 * b, 0.048 * b, 0.052 * b, 1.0)
    stone_ramp.color_ramp.elements[1].position = 0.78
    stone_ramp.color_ramp.elements[1].color = (0.165 * b, 0.160 * b, 0.152 * b, 1.0)
    nt.links.new(n_stone.outputs["Fac"], stone_ramp.inputs["Fac"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 3.6
    n_moss.inputs["Detail"].default_value = 7.0
    nt.links.new(geom.outputs["Position"], n_moss.inputs["Vector"])

    up_mask = nt.nodes.new("ShaderNodeMapRange")
    up_mask.inputs["From Min"].default_value = 0.48
    up_mask.inputs["From Max"].default_value = 0.85
    nt.links.new(sep_nrm.outputs["Z"], up_mask.inputs["Value"])

    above_water = nt.nodes.new("ShaderNodeMapRange")
    above_water.inputs["From Min"].default_value = 0.025
    above_water.inputs["From Max"].default_value = 0.11
    nt.links.new(sep_pos.outputs["Z"], above_water.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(up_mask.outputs["Result"], m1.inputs[0])
    nt.links.new(above_water.outputs["Result"], m1.inputs[1])

    moss_noise_ramp = nt.nodes.new("ShaderNodeMapRange")
    moss_noise_ramp.inputs["From Min"].default_value = 0.34
    moss_noise_ramp.inputs["From Max"].default_value = 0.64
    nt.links.new(n_moss.outputs["Fac"], moss_noise_ramp.inputs["Value"])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(moss_noise_ramp.outputs["Result"], m2.inputs[1])

    m3 = nt.nodes.new("ShaderNodeMath")
    m3.operation = "MULTIPLY"
    m3.inputs[1].default_value = moss_amount
    nt.links.new(m2.outputs["Value"], m3.inputs[0])

    wet_mask = nt.nodes.new("ShaderNodeMapRange")
    wet_mask.inputs["From Min"].default_value = -0.01
    wet_mask.inputs["From Max"].default_value = 0.08
    nt.links.new(sep_pos.outputs["Z"], wet_mask.inputs["Value"])

    _, wet_stone = mix_rgba(nt, wet_mask.outputs["Result"], (0.016, 0.018, 0.020, 1.0), stone_ramp.outputs["Color"])
    _, final_col = mix_rgba(nt, m3.outputs["Value"], wet_stone, (0.026, 0.072, 0.016, 1.0))
    nt.links.new(final_col, bsdf.inputs["Base Color"])

    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.0
    r_map.inputs["From Max"].default_value = 1.0
    r_map.inputs["To Min"].default_value = 0.14
    r_map.inputs["To Max"].default_value = 0.82
    nt.links.new(wet_mask.outputs["Result"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    # Craggy granite micro + fracture bump
    h_mix = nt.nodes.new("ShaderNodeMath")
    h_mix.operation = "MULTIPLY_ADD"
    h_mix.inputs[1].default_value = 0.35
    nt.links.new(n_crag.outputs["Distance"], h_mix.inputs[0])
    nt.links.new(n_stone.outputs["Fac"], h_mix.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.56
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(h_mix.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_cherry_bark_material():
    """Authentic dark Japanese sakura bark with horizontal lenticels and mossy fissures."""
    mat = bpy.data.materials.new("SakuraCherryBark")
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_nrm.inputs["Vector"])

    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.8, 18.0, 1.0)
    nt.links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])

    lenticel_noise = nt.nodes.new("ShaderNodeTexNoise")
    lenticel_noise.inputs["Scale"].default_value = 3.8
    lenticel_noise.inputs["Detail"].default_value = 9.0
    lenticel_noise.inputs["Roughness"].default_value = 0.68
    nt.links.new(mapping.outputs["Vector"], lenticel_noise.inputs["Vector"])

    bark_ramp = nt.nodes.new("ShaderNodeValToRGB")
    bark_ramp.color_ramp.elements[0].position = 0.28
    bark_ramp.color_ramp.elements[0].color = (0.032, 0.018, 0.017, 1.0)
    bark_ramp.color_ramp.elements[1].position = 0.72
    bark_ramp.color_ramp.elements[1].color = (0.125, 0.076, 0.062, 1.0)
    nt.links.new(lenticel_noise.outputs["Fac"], bark_ramp.inputs["Fac"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 2.8
    nt.links.new(geom.outputs["Position"], n_moss.inputs["Vector"])

    up_m = nt.nodes.new("ShaderNodeMapRange")
    up_m.inputs["From Min"].default_value = 0.58
    up_m.inputs["From Max"].default_value = 0.90
    nt.links.new(sep_nrm.outputs["Z"], up_m.inputs["Value"])

    m_fac = nt.nodes.new("ShaderNodeMath")
    m_fac.operation = "MULTIPLY"
    nt.links.new(up_m.outputs["Result"], m_fac.inputs[0])
    nt.links.new(n_moss.outputs["Fac"], m_fac.inputs[1])

    m_scl = nt.nodes.new("ShaderNodeMath")
    m_scl.operation = "MULTIPLY"
    m_scl.inputs[1].default_value = 0.50
    nt.links.new(m_fac.outputs["Value"], m_scl.inputs[0])

    _, bark_col = mix_rgba(nt, m_scl.outputs["Value"], bark_ramp.outputs["Color"], (0.025, 0.062, 0.018, 1.0))
    nt.links.new(bark_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.58
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(lenticel_noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_sakura_petal_material():
    """Translucent pastel-pink & ivory sakura petals glowing warmly in dusk & lantern light."""
    mat = bpy.data.materials.new("SakuraBlossomPetal")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    trans = nt.nodes.new("ShaderNodeBsdfTranslucent")
    mix_s = nt.nodes.new("ShaderNodeMixShader")

    obj_info = nt.nodes.new("ShaderNodeObjectInfo")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_coord.outputs["UV"], sep_uv.inputs["Vector"])

    # Per-sprig variation: delicate sakura rose, classic pastel pink, soft luminous ivory-blush
    rand_ramp = nt.nodes.new("ShaderNodeValToRGB")
    rand_ramp.color_ramp.elements[0].position = 0.0
    rand_ramp.color_ramp.elements[0].color = (1.0, 0.66, 0.76, 1.0)
    e_mid = rand_ramp.color_ramp.elements.new(0.48)
    e_mid.color = (1.0, 0.82, 0.88, 1.0)
    rand_ramp.color_ramp.elements[2].position = 1.0
    rand_ramp.color_ramp.elements[2].color = (1.0, 0.94, 0.96, 1.0)
    nt.links.new(obj_info.outputs["Random"], rand_ramp.inputs["Fac"])

    _, petal_col = mix_rgba(
        nt,
        sep_uv.outputs["Y"],
        (0.96, 0.44, 0.58, 1.0),  # Rosy petal heart
        rand_ramp.outputs["Color"],
    )

    nt.links.new(petal_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.72
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.03
    if "Subsurface Radius" in bsdf.inputs:
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.46, 0.56)
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.22

    nt.links.new(petal_col, trans.inputs["Color"])

    mix_s.inputs["Fac"].default_value = 0.38
    nt.links.new(bsdf.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_washi_paper_material():
    """Rich 2400K warm golden-amber rice-paper lantern glow with textured paper fibers."""
    mat = bpy.data.materials.new("WarmWashiLantern")
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 34.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])

    # Warm candle core (golden honey) fading to deep warm amber at top/bottom of paper screen
    sep_obj = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_coord.outputs["Generated"], sep_obj.inputs["Vector"])

    v_ramp = nt.nodes.new("ShaderNodeValToRGB")
    v_ramp.color_ramp.elements[0].position = 0.0
    v_ramp.color_ramp.elements[0].color = (0.85, 0.26, 0.04, 1.0)  # Deep warm amber rim
    e_c = v_ramp.color_ramp.elements.new(0.48)
    e_c.color = (1.0, 0.62, 0.16, 1.0)                              # Glowing 2400K honey-gold candle heart
    v_ramp.color_ramp.elements[2].position = 1.0
    v_ramp.color_ramp.elements[2].color = (0.82, 0.24, 0.04, 1.0)
    nt.links.new(sep_obj.outputs["Z"], v_ramp.inputs["Fac"])

    _, warm_col = mix_rgba(
        nt,
        noise.outputs["Fac"],
        v_ramp.outputs["Color"],
        (1.0, 0.72, 0.24, 1.0),
    )
    nt.links.new(warm_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.70
    if "Emission Color" in bsdf.inputs:
        nt.links.new(warm_col, bsdf.inputs["Emission Color"])

    em_val = nt.nodes.new("ShaderNodeValue")
    em_val.name = "LanternEmission"
    em_val.outputs[0].default_value = 5.4
    if "Emission Strength" in bsdf.inputs:
        nt.links.new(em_val.outputs[0], bsdf.inputs["Emission Strength"])

    return mat, em_val


def make_foliage_shrub_material():
    """Deep twilight evergreen & mossy Japanese garden shrub foliage."""
    mat = bpy.data.materials.new("KyotoGardenShrub")
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 7.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.015, 0.044, 0.016, 1.0)
    ramp.color_ramp.elements[1].position = 0.76
    ramp.color_ramp.elements[1].color = (0.045, 0.102, 0.028, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.58
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.30

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.03
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mist_material():
    """Ultra-soft twilight pond mist ribbon (feathered transparent noise)."""
    mat = bpy.data.materials.new("TwilightMist")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.68, 0.48, 0.64, 1.0)
    em.inputs["Strength"].default_value = 0.18

    mix_s = nt.nodes.new("ShaderNodeMixShader")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    dx = nt.nodes.new("ShaderNodeMath")
    dx.operation = "SUBTRACT"
    dx.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], dx.inputs[0])

    dy = nt.nodes.new("ShaderNodeMath")
    dy.operation = "SUBTRACT"
    dy.inputs[1].default_value = 0.42
    nt.links.new(sep.outputs["Y"], dy.inputs[0])

    dx2 = nt.nodes.new("ShaderNodeMath")
    dx2.operation = "MULTIPLY"
    nt.links.new(dx.outputs["Value"], dx2.inputs[0])
    nt.links.new(dx.outputs["Value"], dx2.inputs[1])

    dy2 = nt.nodes.new("ShaderNodeMath")
    dy2.operation = "MULTIPLY"
    nt.links.new(dy.outputs["Value"], dy2.inputs[0])
    nt.links.new(dy.outputs["Value"], dy2.inputs[1])

    dist2 = nt.nodes.new("ShaderNodeMath")
    dist2.operation = "ADD"
    nt.links.new(dx2.outputs["Value"], dist2.inputs[0])
    nt.links.new(dy2.outputs["Value"], dist2.inputs[1])

    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 0.02
    fade.inputs["From Max"].default_value = 0.22
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    nt.links.new(dist2.outputs["Value"], fade.inputs["Value"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(fade.outputs["Result"], m1.inputs[0])
    nt.links.new(noise.outputs["Fac"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = 0.075
    nt.links.new(m1.outputs["Value"], m2.inputs[0])

    nt.links.new(m2.outputs["Value"], mix_s.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Geometry Builders
# ---------------------------------------------------------------------------

def smooth_shade(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def build_garden_terrain(mat_bank):
    """Build sculpted 140x140 pond basin, mossy banks, and gentle far temple-garden hills."""
    nx, ny = 140, 140
    x_min, x_max = -22.0, 22.0
    y_min, y_max = -9.5, 26.0

    bm = bmesh.new()
    verts = []
    for iy in range(ny):
        row = []
        y = y_min + (y_max - y_min) * iy / (ny - 1)
        for ix in range(nx):
            x = x_min + (x_max - x_min) * ix / (nx - 1)
            z = terrain_height(x, y)
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)

    for iy in range(ny - 1):
        for ix in range(nx - 1):
            bm.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))

    mesh = bpy.data.meshes.new("GardenTerrainMesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("GardenTerrain", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_bank)
    smooth_shade(obj)
    return obj


def build_pond_water(mat_water):
    """Build calm mirror pond water surface at z = 0.0."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=64, y_segments=64, size=14.5)
    for v in bm.verts:
        v.co.y += 1.6
        v.co.z = 0.0
    mesh = bpy.data.meshes.new("PondWaterMesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("PondWater", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_water)
    smooth_shade(obj)
    return obj


def build_sculpted_rock(name, location, scale, seed, mat, flat_top=False):
    """Create a craggy weathered natural Japanese granite rock or flat stepping stone."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)

    # Planar fracture normals for authentic faceted granite boulders (not smooth eggs!)
    cut_planes = []
    for _ in range(5):
        n = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 1.0))).normalized()
        d = rng.uniform(0.68, 0.92)
        cut_planes.append((n, d))

    phases = [(rng.uniform(0, 6.28), rng.uniform(1.6, 3.8), rng.uniform(0.05, 0.14)) for _ in range(5)]
    rot_z = rng.uniform(0, math.tau)
    cz, sz = math.cos(rot_z), math.sin(rot_z)

    for v in bm.verts:
        p = v.co.copy()
        # Softly clip against random granite cleavage planes
        for n, d in cut_planes:
            proj = p.dot(n)
            if proj > d:
                p -= n * ((proj - d) * 0.62)

        x, y, z = p.x, p.y, p.z
        disp = 1.0
        for i, (ph, freq, amp) in enumerate(phases):
            if i % 3 == 0:
                disp += amp * math.sin(x * freq + y * (freq * 0.75) + ph)
            elif i % 3 == 1:
                disp += amp * math.cos(y * freq - z * (freq * 0.9) + ph)
            else:
                disp += amp * math.sin(z * freq + x * (freq * 1.15) + ph)

        x *= disp * scale[0]
        y *= disp * scale[1]
        z *= disp * scale[2]

        if flat_top and z > scale[2] * 0.30:
            excess = z - scale[2] * 0.30
            z = scale[2] * 0.30 + excess * 0.12

        rx = x * cz - y * sz
        ry = x * sz + y * cz
        v.co = Vector((rx, ry, z))

    mesh = bpy.data.meshes.new(f"{name}Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(mat)
    smooth_shade(obj)
    return obj


def make_fern_spray_mesh(name, seed, mat_shrub, frond_count=16):
    """Build a feathery botanical Japanese woodland fern / garden foliage spray (zero blobby core!)."""
    rng = random.Random(seed)
    bm = bmesh.new()

    for fi in range(frond_count):
        az = math.tau * fi / frond_count + rng.uniform(-0.22, 0.22)
        dx, dy = math.cos(az), math.sin(az)
        px, py = -dy, dx
        f_len = rng.uniform(0.38, 0.68)
        f_arch = rng.uniform(0.34, 0.62)
        n_pairs = rng.randint(5, 8)

        # Build delicate arching rachis with paired tapering fern pinnae (leaflets)
        for pi in range(n_pairs):
            t = (pi + 0.6) / (n_pairs + 0.5)
            r_dist = f_len * t
            z_h = f_arch * math.sin(t * math.pi * 0.78)
            base_pt = Vector((dx * r_dist, dy * r_dist, z_h))

            # Pinna width tapers smoothly toward base and frond tip
            envelope = math.sin(t * math.pi)
            pin_len = rng.uniform(0.09, 0.16) * (0.45 + 0.85 * envelope)
            pin_wid = pin_len * 0.34

            for side in (-1.0, 1.0):
                # Sweep leaflet gently outward & forward along frond
                ldir = Vector((px * side * 0.82 + dx * 0.55, py * side * 0.82 + dy * 0.55, rng.uniform(-0.08, 0.12))).normalized()
                lwid = Vector((dx * 0.80 - px * side * 0.55, dy * 0.80 - py * side * 0.55, 0.0)).normalized()
                v0 = bm.verts.new(base_pt)
                v1 = bm.verts.new(base_pt + ldir * (pin_len * 0.45) + lwid * (pin_wid * 0.5) + Vector((0, 0, 0.01)))
                v2 = bm.verts.new(base_pt + ldir * pin_len)
                v3 = bm.verts.new(base_pt + ldir * (pin_len * 0.45) - lwid * (pin_wid * 0.5) + Vector((0, 0, 0.01)))
                bm.faces.new((v0, v1, v2, v3))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_shrub)
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def build_garden_shrubs_and_hillside_grove(mat_shrub, seed=303):
    """Scatter delicate botanical Japanese woodland ferns & soft hillside greenery around the mossy banks."""
    rng = random.Random(seed)
    fern_meshes = [make_fern_spray_mesh(f"FernSprayMesh_{i}", seed + i * 23, mat_shrub, frond_count=16) for i in range(4)]
    col = bpy.data.collections.new("GardenFerns")
    bpy.context.collection.children.link(col)

    # Lush fern clusters nestled organically around tree trunks, mossy rocks & lantern bases
    bank_spots = [
        (-4.35, 0.95, 1.15), (-3.85, 2.15, 1.05), (-4.75, 3.15, 1.35), (-3.45, 4.35, 0.98),
        (-3.15, 5.85, 1.15), (-1.95, 6.25, 0.92), (-0.75, 6.65, 0.85), (1.15, 6.55, 0.95),
        (2.35, 5.95, 1.05), (3.55, 4.35, 1.18), (4.55, 2.25, 1.25), (3.85, 1.05, 1.02),
        (3.45, -0.85, 1.10), (-3.55, -1.25, 1.00), (-4.25, -2.35, 1.18), (4.05, -2.15, 1.08),
        (-3.05, 5.05, 0.78), (-2.15, 5.55, 0.74), (2.75, 2.65, 0.82), (1.45, 2.85, 0.70),
        (-0.10, 7.20, 0.85), (0.85, 7.45, 0.82),
    ]
    for i, (sx, sy, sc) in enumerate(bank_spots):
        sz = terrain_height(sx, sy)
        sobj = bpy.data.objects.new(f"BankFern_{i:02d}", fern_meshes[i % len(fern_meshes)])
        col.objects.link(sobj)
        sobj.location = (sx, sy, sz - 0.03)
        sobj.rotation_euler = (rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), rng.uniform(0, math.tau))
        sobj.scale = (sc * rng.uniform(0.9, 1.25), sc * rng.uniform(0.9, 1.25), sc * rng.uniform(0.85, 1.20))

    # Subtle fern accents tucked strictly near tree bases & boulders (keeping distant mossy hills velvety clean!)
    for i in range(14):
        hx = rng.choice([-1, 1]) * rng.uniform(2.8, 7.5)
        hy = rng.uniform(7.6, 10.8)
        hz = terrain_height(hx, hy)
        sc = rng.uniform(0.85, 1.35)
        sobj = bpy.data.objects.new(f"HillFern_{i:02d}", fern_meshes[i % len(fern_meshes)])
        col.objects.link(sobj)
        sobj.location = (hx, hy, hz - 0.05)
        sobj.rotation_euler = (0.0, 0.0, rng.uniform(0, math.tau))
        sobj.scale = (sc, sc, sc * 0.9)


def build_shore_reeds(mat_grass, seed=101):
    """Build delicate clusters of arching Japanese water-iris / sedge blades near banks & rocks."""
    rng = random.Random(seed)
    bm = bmesh.new()

    clump_spots = [
        (-2.85, -2.2), (-3.05, -0.5), (-3.15, 1.1), (-2.95, 3.1), (-2.45, 4.9),
        (2.65, -1.7), (2.95, 0.15), (1.72, 2.72), (2.82, 2.85), (3.10, 4.1),
        (1.05, 5.85), (-0.95, 6.05), (3.35, 1.45), (-1.95, -2.75), (2.35, 1.45),
    ]

    for cx, cy in clump_spots:
        n_blades = rng.randint(18, 28)
        for _ in range(n_blades):
            ox = cx + rng.uniform(-0.32, 0.32)
            oy = cy + rng.uniform(-0.32, 0.32)
            oz = terrain_height(ox, oy) - 0.04
            height = rng.uniform(0.30, 0.72)
            width = rng.uniform(0.014, 0.025)
            ang = rng.uniform(0, math.tau)
            lean = rng.uniform(0.16, 0.42)
            dx, dy = math.cos(ang), math.sin(ang)
            px, py = -dy, dx

            segs = 5
            prev_l = prev_r = None
            for s in range(segs + 1):
                t = s / segs
                w = width * (1.0 - 0.88 * (t ** 1.4))
                bend = lean * (t ** 1.8)
                x = ox + dx * bend
                y = oy + dy * bend
                z = oz + height * (t - 0.16 * (t ** 2.4))
                vl = bm.verts.new((x - px * w * 0.5, y - py * w * 0.5, z))
                vr = bm.verts.new((x + px * w * 0.5, y + py * w * 0.5, z))
                if prev_l is not None:
                    bm.faces.new((prev_l, prev_r, vr, vl))
                prev_l, prev_r = vl, vr

    mesh = bpy.data.meshes.new("ShoreReedsMesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("ShoreReeds", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_grass)
    smooth_shade(obj)
    return obj


# ---------------------------------------------------------------------------
# Sculpted Traditional Japanese Stone Lanterns (Yukimi-doro & Tachi-gata)
# ---------------------------------------------------------------------------

def add_lathe_profile(bm, profile_rz, segments=6, z_offset=0.0, rot_offset=0.0):
    rings = []
    for r, z in profile_rz:
        ring = []
        if r <= 1e-5:
            v = bm.verts.new((0.0, 0.0, z + z_offset))
            rings.append([v])
        else:
            for i in range(segments):
                a = rot_offset + math.tau * i / segments
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z + z_offset)))
            rings.append(ring)

    for ri in range(len(rings) - 1):
        r0 = rings[ri]
        r1 = rings[ri + 1]
        if len(r0) == 1 and len(r1) > 1:
            for i in range(len(r1)):
                bm.faces.new((r0[0], r1[(i + 1) % len(r1)], r1[i]))
        elif len(r1) == 1 and len(r0) > 1:
            for i in range(len(r0)):
                bm.faces.new((r0[i], r0[(i + 1) % len(r0)], r1[0]))
        elif len(r0) == len(r1) and len(r0) > 1:
            n = len(r0)
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((r0[i], r0[j], r1[j], r1[i]))


def add_tube_along_points(bm, points, radii, sides=8, uv_layer=None, v_start=0.0):
    rings = []
    cum_len = v_start
    prev_up = Vector((0.0, 0.0, 1.0))

    for i, pt in enumerate(points):
        if i == 0:
            tangent = (points[1] - points[0]).normalized()
        elif i == len(points) - 1:
            tangent = (points[-1] - points[-2]).normalized()
        else:
            tangent = (points[i + 1] - points[i - 1]).normalized()

        if tangent.length < 1e-6:
            tangent = Vector((0.0, 0.0, 1.0))

        if abs(tangent.dot(prev_up)) > 0.96:
            ref = Vector((1.0, 0.0, 0.0))
        else:
            ref = prev_up
        side = tangent.cross(ref).normalized()
        up = side.cross(tangent).normalized()
        prev_up = up

        r = radii[i]
        ring = []
        for s in range(sides):
            ang = math.tau * s / sides
            flute = 1.0 + 0.055 * math.sin(ang * 3.0 + i * 0.7) if r > 0.08 else 1.0
            offset = (side * math.cos(ang) + up * math.sin(ang)) * (r * flute)
            ring.append(bm.verts.new(pt + offset))
        rings.append((ring, cum_len))
        if i < len(points) - 1:
            cum_len += (points[i + 1] - pt).length

    for i in range(len(rings) - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for s in range(sides):
            sn = (s + 1) % sides
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            if uv_layer is not None:
                u0 = s / sides
                u1 = (s + 1) / sides
                f.loops[0][uv_layer].uv = (u0, v0)
                f.loops[1][uv_layer].uv = (u1, v0)
                f.loops[2][uv_layer].uv = (u1, v1)
                f.loops[3][uv_layer].uv = (u0, v1)

    tip_ring, _ = rings[-1]
    if len(tip_ring) >= 3:
        center_tip = bm.verts.new(points[-1])
        for s in range(sides):
            sn = (s + 1) % sides
            bm.faces.new((tip_ring[s], tip_ring[sn], center_tip))


def build_yukimi_lantern(name, location, yaw, mat_stone, mat_washi, mat_flame, light_energy=155.0):
    """Sculpt an authentic Yukimi-doro (Japanese snow-viewing water-edge stone lantern) with fine lattice."""
    parent = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(parent)
    parent.location = location
    parent.rotation_euler = (0.0, 0.0, yaw)

    bm = bmesh.new()

    # 1. Four gracefully arched carved legs (sao)
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        ca, sa = math.cos(ang), math.sin(ang)
        leg_pts = [
            Vector((0.36 * ca, 0.36 * sa, -0.08)),
            Vector((0.34 * ca, 0.34 * sa, 0.14)),
            Vector((0.26 * ca, 0.26 * sa, 0.34)),
            Vector((0.15 * ca, 0.15 * sa, 0.48)),
            Vector((0.10 * ca, 0.10 * sa, 0.56)),
        ]
        add_tube_along_points(bm, leg_pts, [0.064, 0.056, 0.050, 0.048, 0.052], sides=8)

    # 2. Hexagonal lotus platform (chudai)
    chudai_profile = [
        (0.0, 0.52),
        (0.18, 0.52),
        (0.24, 0.57),
        (0.36, 0.64),
        (0.38, 0.69),
        (0.34, 0.72),
        (0.22, 0.72),
        (0.0, 0.72),
    ]
    add_lathe_profile(bm, chudai_profile, segments=6)

    # 3. Firebox (hibukuro): 6 carved stone corner pillars + delicate Japanese shoji lattice mullions
    pillar_r = 0.24
    z_bot, z_top = 0.71, 1.09
    for i in range(6):
        ang = math.tau * i / 6
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            Vector((pillar_r * ca, pillar_r * sa, z_bot)),
            Vector((pillar_r * ca, pillar_r * sa, z_bot + 0.06)),
            Vector((pillar_r * ca, pillar_r * sa, z_top - 0.06)),
            Vector((pillar_r * ca, pillar_r * sa, z_top)),
        ]
        add_tube_along_points(bm, pts, [0.034, 0.026, 0.026, 0.034], sides=6)

        # Delicate shoji-style cross lattice on each window face
        a0 = math.tau * i / 6
        a1 = math.tau * ((i + 1) % 6) / 6
        p0_xy = Vector((pillar_r * 0.92 * math.cos(a0), pillar_r * 0.92 * math.sin(a0), 0.0))
        p1_xy = Vector((pillar_r * 0.92 * math.cos(a1), pillar_r * 0.92 * math.sin(a1), 0.0))
        mid_xy = (p0_xy + p1_xy) * 0.5
        # Central vertical mullion
        add_tube_along_points(
            bm,
            [Vector((mid_xy.x, mid_xy.y, z_bot + 0.03)), Vector((mid_xy.x, mid_xy.y, z_top - 0.03))],
            [0.011, 0.011],
            sides=5,
        )
        # Horizontal mullions (bottom sill, center bar, top sill)
        for z_bar, r_bar in ((z_bot + 0.04, 0.018), ((z_bot + z_top) * 0.5, 0.011), (z_top - 0.04, 0.018)):
            add_tube_along_points(
                bm,
                [Vector((p0_xy.x, p0_xy.y, z_bar)), Vector((p1_xy.x, p1_xy.y, z_bar))],
                [r_bar, r_bar],
                sides=5,
            )

    # 4. Wide sweeping hexagonal snow-viewing umbrella roof (kasa)
    kasa_profile = [
        (0.0, 1.07),
        (0.27, 1.07),
        (0.66, 1.05),
        (0.70, 1.09),
        (0.64, 1.13),
        (0.47, 1.21),
        (0.28, 1.31),
        (0.14, 1.38),
        (0.0, 1.39),
    ]
    add_lathe_profile(bm, kasa_profile, segments=6)

    for i in range(6):
        ang = math.tau * i / 6
        ca, sa = math.cos(ang), math.sin(ang)
        rib_pts = [
            Vector((0.15 * ca, 0.15 * sa, 1.38)),
            Vector((0.37 * ca, 0.37 * sa, 1.26)),
            Vector((0.60 * ca, 0.60 * sa, 1.14)),
            Vector((0.70 * ca, 0.70 * sa, 1.11)),
            Vector((0.69 * ca, 0.69 * sa, 1.16)),
        ]
        add_tube_along_points(bm, rib_pts, [0.022, 0.022, 0.024, 0.028, 0.022], sides=6)

    # 5. Carved lotus-bud jewel finial (hoju)
    hoju_profile = [
        (0.0, 1.38),
        (0.14, 1.38),
        (0.16, 1.42),
        (0.09, 1.46),
        (0.12, 1.52),
        (0.08, 1.60),
        (0.03, 1.66),
        (0.0, 1.70),
    ]
    add_lathe_profile(bm, hoju_profile, segments=10)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}StoneMesh")
    bm.to_mesh(mesh)
    bm.free()

    stone_obj = bpy.data.objects.new(f"{name}_Stone", mesh)
    bpy.context.collection.objects.link(stone_obj)
    stone_obj.parent = parent
    stone_obj.data.materials.append(mat_stone)
    smooth_shade(stone_obj)

    # Inner glowing warm washi rice-paper diffuser
    bm_w = bmesh.new()
    add_lathe_profile(bm_w, [(0.175, z_bot + 0.03), (0.175, z_top - 0.03)], segments=6)
    wmesh = bpy.data.meshes.new(f"{name}WashiMesh")
    bm_w.to_mesh(wmesh)
    bm_w.free()
    washi_obj = bpy.data.objects.new(f"{name}_Washi", wmesh)
    bpy.context.collection.objects.link(washi_obj)
    washi_obj.parent = parent
    washi_obj.data.materials.append(mat_washi)
    smooth_shade(washi_obj)

    # Disable shadow casting on washi screen so the internal 2400K point light shines cleanly through!
    if hasattr(washi_obj, "visible_shadow"):
        washi_obj.visible_shadow = False

    # Warm candle flame core inside
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.05, location=(0, 0, 0.89))
    flame = bpy.context.active_object
    flame.name = f"{name}_Flame"
    flame.scale = (0.65, 0.65, 1.4)
    flame.parent = parent
    flame.data.materials.append(mat_flame)
    if hasattr(flame, "visible_shadow"):
        flame.visible_shadow = False
    smooth_shade(flame)

    # Real warm 2400K candlelight POINT light inside the firebox (hide glossy sphere so washi reflects cleanly!)
    ldata = bpy.data.lights.new(name=f"{name}_Light", type="POINT")
    ldata.energy = light_energy
    ldata.color = (1.0, 0.48, 0.13)
    ldata.shadow_soft_size = 0.16
    lobj = bpy.data.objects.new(name=f"{name}_Light", object_data=ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.parent = parent
    lobj.location = (0.0, 0.0, 0.90)
    if hasattr(lobj, "visible_glossy"):
        lobj.visible_glossy = False

    return parent, ldata


def build_tachi_lantern(name, location, yaw, mat_stone, mat_washi, light_energy=85.0, scale=1.0):
    """Sculpt a tall classic Tachi-gata / Kasuga stone garden lantern."""
    parent = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(parent)
    parent.location = location
    parent.rotation_euler = (0.0, 0.0, yaw)
    parent.scale = (scale, scale, scale)

    bm = bmesh.new()
    base_prof = [
        (0.0, -0.08),
        (0.33, -0.08),
        (0.31, 0.08),
        (0.24, 0.16),
        (0.14, 0.24),
        (0.115, 0.56),
        (0.138, 0.60),
        (0.112, 0.64),
        (0.110, 0.96),
        (0.18, 1.03),
        (0.29, 1.12),
        (0.30, 1.18),
        (0.26, 1.21),
        (0.0, 1.21),
    ]
    add_lathe_profile(bm, base_prof, segments=6)

    pr = 0.195
    zb, zt = 1.20, 1.56
    for i in range(6):
        a = math.tau * i / 6
        ca, sa = math.cos(a), math.sin(a)
        add_tube_along_points(
            bm,
            [Vector((pr * ca, pr * sa, zb)), Vector((pr * ca, pr * sa, zt))],
            [0.028, 0.028],
            sides=6,
        )
        a1 = math.tau * ((i + 1) % 6) / 6
        p0 = Vector((pr * 0.92 * ca, pr * 0.92 * sa, (zb + zt) * 0.5))
        p1 = Vector((pr * 0.92 * math.cos(a1), pr * 0.92 * math.sin(a1), (zb + zt) * 0.5))
        add_tube_along_points(bm, [p0, p1], [0.010, 0.010], sides=5)

    roof_prof = [
        (0.0, 1.55),
        (0.22, 1.55),
        (0.47, 1.53),
        (0.50, 1.57),
        (0.38, 1.67),
        (0.20, 1.78),
        (0.11, 1.84),
        (0.13, 1.88),
        (0.07, 1.93),
        (0.09, 1.99),
        (0.04, 2.06),
        (0.0, 2.10),
    ]
    add_lathe_profile(bm, roof_prof, segments=6)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}StoneMesh")
    bm.to_mesh(mesh)
    bm.free()

    sobj = bpy.data.objects.new(f"{name}_Stone", mesh)
    bpy.context.collection.objects.link(sobj)
    sobj.parent = parent
    sobj.data.materials.append(mat_stone)
    smooth_shade(sobj)

    bm_w = bmesh.new()
    add_lathe_profile(bm_w, [(0.145, zb + 0.03), (0.145, zt - 0.03)], segments=6)
    wm = bpy.data.meshes.new(f"{name}WashiMesh")
    bm_w.to_mesh(wm)
    bm_w.free()
    wobj = bpy.data.objects.new(f"{name}_Washi", wm)
    bpy.context.collection.objects.link(wobj)
    wobj.parent = parent
    wobj.data.materials.append(mat_washi)
    if hasattr(wobj, "visible_shadow"):
        wobj.visible_shadow = False
    smooth_shade(wobj)

    ldata = bpy.data.lights.new(name=f"{name}_Light", type="POINT")
    ldata.energy = light_energy
    ldata.color = (1.0, 0.48, 0.14)
    ldata.shadow_soft_size = 0.15
    lobj = bpy.data.objects.new(name=f"{name}_Light", object_data=ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.parent = parent
    lobj.location = (0.0, 0.0, 1.38)
    if hasattr(lobj, "visible_glossy"):
        lobj.visible_glossy = False

    return parent, ldata


# ---------------------------------------------------------------------------
# Sculpted 5-Petal Sakura Flower Sprig Meshes & Organic Cherry Blossom Trees
# ---------------------------------------------------------------------------

def add_single_petal(bm, uv_layer, matrix, length=0.052, width=0.036, cup=0.011, mat_idx=0):
    local_pts = [
        (0.0, 0.0, 0.0),
        (-width * 0.44, length * 0.36, cup),
        (width * 0.44, length * 0.36, cup),
        (-width * 0.38, length * 0.88, cup * 0.55),
        (0.0, length * 0.74, cup * 0.35),
        (width * 0.38, length * 0.88, cup * 0.55),
    ]
    uvs = [
        (0.5, 0.0),
        (0.1, 0.4),
        (0.9, 0.4),
        (0.15, 0.96),
        (0.5, 0.78),
        (0.85, 0.96),
    ]
    vs = [bm.verts.new(matrix @ Vector(p)) for p in local_pts]
    for fidx in ((0, 2, 4, 1), (1, 4, 3), (2, 5, 4)):
        f = bm.faces.new([vs[i] for i in fidx])
        f.material_index = mat_idx
        for loop, vi in zip(f.loops, fidx):
            loop[uv_layer].uv = uvs[vi]


def make_sakura_sprig_mesh(name, seed, mat_petal, mat_bark, mat_stamen, flower_count=16):
    """Build a lush reusable 3D sakura blossom sprig with real 5-petal cherry flowers."""
    rng = random.Random(seed)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    twig_len = 0.42
    add_tube_along_points(
        bm,
        [Vector((0, 0, 0)), Vector((0.04, 0.14, 0.03)), Vector((-0.02, 0.28, 0.05)), Vector((0.02, twig_len, 0.04))],
        [0.008, 0.006, 0.0045, 0.0028],
        sides=5,
        uv_layer=uv_layer,
    )
    for f in bm.faces:
        f.material_index = 1

    for _ in range(flower_count):
        t = rng.uniform(0.05, 1.0)
        rad = rng.uniform(0.05, 0.31) * (0.65 + 0.55 * math.sin(t * math.pi))
        ang = rng.uniform(0, math.tau)
        center = Vector((
            rad * math.cos(ang),
            t * twig_len + rng.uniform(-0.08, 0.12),
            rad * math.sin(ang) * 0.72 + rng.uniform(-0.04, 0.08),
        ))
        rot = Euler((rng.uniform(-0.95, 0.95), rng.uniform(-0.95, 0.95), rng.uniform(0, math.tau)), "XYZ").to_matrix().to_4x4()
        base_m = Matrix.Translation(center) @ rot

        fscale = rng.uniform(0.85, 1.38)
        p_len = 0.068 * fscale
        p_wid = 0.048 * fscale

        for pi in range(5):
            pa = math.tau * pi / 5.0 + rng.uniform(-0.08, 0.08)
            tilt = rng.uniform(0.30, 0.52)
            pm = base_m @ Matrix.Rotation(pa, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
            add_single_petal(bm, uv_layer, pm, length=p_len, width=p_wid, cup=0.012 * fscale, mat_idx=0)

        st_v = []
        sr = 0.013 * fscale
        for si in range(5):
            sa = math.tau * si / 5.0
            st_v.append(bm.verts.new(base_m @ Vector((sr * math.cos(sa), sr * math.sin(sa), 0.012 * fscale))))
        f_st = bm.faces.new(st_v)
        f_st.material_index = 2

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    mesh.materials.append(mat_petal)
    mesh.materials.append(mat_bark)
    mesh.materials.append(mat_stamen)
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def make_single_falling_petal_mesh(name, mat_petal):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    add_single_petal(bm, uv_layer, Matrix.Identity(4), length=0.064, width=0.044, cup=0.013, mat_idx=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_petal)
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def build_sakura_tree(
    name,
    location,
    lean_vec,
    height,
    trunk_radius,
    seed,
    mat_bark,
    sprig_meshes,
    sprig_density=1.0,
    spread=1.0,
):
    """Build an organic multi-level branching Japanese cherry tree + layered blossom canopy."""
    rng = random.Random(seed)
    tree_root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(tree_root)
    tree_root.location = location

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    blossom_anchors = []

    trunk_steps = 12
    trunk_pts = []
    trunk_rads = []
    lean = Vector(lean_vec)
    for i in range(trunk_steps):
        t = i / (trunk_steps - 1)
        bend_x = lean.x * (t ** 1.30) + 0.18 * math.sin(t * math.pi * 1.5 + seed)
        bend_y = lean.y * (t ** 1.30) + 0.14 * math.cos(t * math.pi * 1.2 + seed)
        z = height * 0.45 * t - 0.18 * (1.0 - t)
        trunk_pts.append(Vector((bend_x, bend_y, z)))
        root_flare = 1.35 * math.exp(-t * 8.5)
        r = trunk_radius * ((1.0 - 0.45 * t) + root_flare * 0.30)
        trunk_rads.append(r)

    add_tube_along_points(bm, trunk_pts, trunk_rads, sides=12, uv_layer=uv_layer)

    # Low grounded root flares nestled smoothly into the mossy soil (no spiky spider legs!)
    for ri in range(5):
        ra = math.tau * ri / 5.0 + rng.uniform(-0.30, 0.30)
        ca, sa = math.cos(ra), math.sin(ra)
        r_pts = [
            Vector((trunk_radius * 0.35 * ca, trunk_radius * 0.35 * sa, 0.18)),
            Vector((trunk_radius * 1.05 * ca, trunk_radius * 1.05 * sa, 0.04)),
            Vector((trunk_radius * 1.95 * ca, trunk_radius * 1.95 * sa, -0.14)),
            Vector((trunk_radius * 2.65 * ca, trunk_radius * 2.65 * sa, -0.32)),
        ]
        add_tube_along_points(bm, r_pts, [trunk_radius * 0.45, trunk_radius * 0.34, trunk_radius * 0.22, trunk_radius * 0.10], sides=7, uv_layer=uv_layer)

    def grow_branch(start_pt, init_dir, length, r_start, level, max_level):
        steps = 8 if level == 1 else (6 if level == 2 else 4)
        pts = [start_pt.copy()]
        rads = [r_start]
        cur = start_pt.copy()
        d = init_dir.normalized()

        for s in range(1, steps + 1):
            t = s / steps
            seg_len = length / steps
            arch_z = (0.15 - 0.24 * t) if level == 1 else (0.16 - 0.16 * t)
            jitter = Vector((
                rng.uniform(-0.14, 0.14),
                rng.uniform(-0.14, 0.14),
                arch_z + rng.uniform(-0.08, 0.10),
            ))
            d = (d + jitter * 0.44).normalized()
            cur = cur + d * seg_len
            pts.append(cur.copy())
            rads.append(max(0.008, r_start * (1.0 - 0.68 * (t ** 0.9))))

        sides = 9 if level == 1 else (7 if level == 2 else 5)
        add_tube_along_points(bm, pts, rads, sides=sides, uv_layer=uv_layer)

        if level < max_level:
            n_children = rng.randint(3, 4) if level == 1 else rng.randint(2, 3)
            for ci in range(n_children):
                frac = 0.36 + 0.58 * (ci / max(1, n_children - 1)) + rng.uniform(-0.06, 0.06)
                idx = min(len(pts) - 2, max(1, int(frac * (len(pts) - 1))))
                parent_tan = (pts[idx + 1] - pts[idx]).normalized()
                az = math.atan2(parent_tan.y, parent_tan.x) + rng.choice([-1, 1]) * rng.uniform(0.42, 0.98)
                elev = rng.uniform(0.10, 0.48) if level == 1 else rng.uniform(-0.06, 0.42)
                cdir = Vector((math.cos(az) * math.cos(elev), math.sin(az) * math.cos(elev), math.sin(elev)))
                cdir = (cdir * 0.72 + parent_tan * 0.28).normalized()

                grow_branch(
                    pts[idx],
                    cdir,
                    length * rng.uniform(0.56, 0.74),
                    rads[idx] * 0.72,
                    level + 1,
                    max_level,
                )

        if level >= 2:
            count_here = int(round((4 if level == 2 else 7) * sprig_density))
            for _ in range(count_here):
                frac = rng.uniform(0.28, 1.0)
                idx = min(len(pts) - 1, int(frac * (len(pts) - 1)))
                p_anchor = pts[idx] + Vector((
                    rng.uniform(-0.34, 0.34),
                    rng.uniform(-0.34, 0.34),
                    rng.uniform(-0.14, 0.28),
                ))
                sc = rng.uniform(0.85, 1.40) * (1.06 if level == 2 else 0.92)
                blossom_anchors.append((p_anchor, d.copy(), sc))

    n_primary = 6
    lean_az = math.atan2(lean.y, lean.x) if lean.length > 0.05 else 0.0
    for bi in range(n_primary):
        frac = 0.62 + 0.38 * (bi / (n_primary - 1))
        idx = min(len(trunk_pts) - 1, max(4, int(frac * (len(trunk_pts) - 1))))
        az = lean_az + (bi - (n_primary - 1) * 0.5) * 0.96 + rng.uniform(-0.20, 0.20)
        elev = rng.uniform(0.24, 0.58)
        bdir = Vector((math.cos(az) * math.cos(elev), math.sin(az) * math.cos(elev), math.sin(elev)))
        blen = height * rng.uniform(0.45, 0.62) * spread
        grow_branch(trunk_pts[idx], bdir, blen, trunk_rads[idx] * 0.66, level=1, max_level=3)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bark_mesh = bpy.data.meshes.new(f"{name}_WoodMesh")
    bm.to_mesh(bark_mesh)
    bm.free()

    bark_obj = bpy.data.objects.new(f"{name}_Wood", bark_mesh)
    bpy.context.collection.objects.link(bark_obj)
    bark_obj.parent = tree_root
    bark_obj.data.materials.append(mat_bark)
    smooth_shade(bark_obj)

    canopy_col = bpy.data.collections.new(f"{name}_Blossoms")
    bpy.context.collection.children.link(canopy_col)

    for si, (pos, _, sc) in enumerate(blossom_anchors):
        smesh = sprig_meshes[si % len(sprig_meshes)]
        sobj = bpy.data.objects.new(f"{name}_Sprig_{si:03d}", smesh)
        canopy_col.objects.link(sobj)
        sobj.parent = tree_root
        sobj.location = pos
        sobj.rotation_euler = (
            rng.uniform(-0.55, 0.55),
            rng.uniform(-0.55, 0.55),
            rng.uniform(0.0, math.tau),
        )
        sobj.scale = (sc, sc, sc * rng.uniform(0.85, 1.15))

    return tree_root


def build_foreground_framing_branch(mat_bark, sprig_meshes, seed=777):
    """Delicate arching sakura bough framing the upper-left corner."""
    rng = random.Random(seed)
    root = bpy.data.objects.new("ForegroundSakuraBranch", None)
    bpy.context.collection.objects.link(root)
    root.location = (-3.15, -4.35, 2.88)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    main_pts = [
        Vector((0.0, 0.0, 0.0)),
        Vector((0.52, 0.12, -0.12)),
        Vector((1.05, 0.24, -0.22)),
        Vector((1.52, 0.36, -0.18)),
        Vector((1.92, 0.48, -0.06)),
    ]
    add_tube_along_points(bm, main_pts, [0.034, 0.026, 0.019, 0.013, 0.006], sides=7, uv_layer=uv_layer)

    sub_pts = [
        Vector((0.72, 0.15, -0.16)),
        Vector((1.04, 0.28, -0.38)),
        Vector((1.38, 0.40, -0.46)),
    ]
    add_tube_along_points(bm, sub_pts, [0.016, 0.011, 0.005], sides=6, uv_layer=uv_layer)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("ForegroundBranchMesh")
    bm.to_mesh(mesh)
    bm.free()

    bobj = bpy.data.objects.new("ForegroundBranchWood", mesh)
    bpy.context.collection.objects.link(bobj)
    bobj.parent = root
    bobj.data.materials.append(mat_bark)
    smooth_shade(bobj)

    sprig_spots = [
        (0.48, 0.12, -0.10, 0.68),
        (0.84, 0.20, -0.20, 0.76),
        (1.22, 0.28, -0.24, 0.72),
        (1.56, 0.38, -0.18, 0.65),
        (1.86, 0.46, -0.08, 0.58),
        (1.02, 0.28, -0.40, 0.64),
        (1.34, 0.38, -0.46, 0.56),
        (0.70, 0.14, 0.00, 0.66),
    ]
    for i, (x, y, z, sc) in enumerate(sprig_spots):
        sobj = bpy.data.objects.new(f"FgSprig_{i:02d}", sprig_meshes[i % len(sprig_meshes)])
        bpy.context.collection.objects.link(sobj)
        sobj.parent = root
        sobj.location = (x, y, z)
        sobj.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, math.tau))
        sobj.scale = (sc, sc, sc)

    return root


# ---------------------------------------------------------------------------
# Main Scene Assembly & Animation Loop
# ---------------------------------------------------------------------------

def main():
    args = parse_args()
    scene = common.reset_scene()
    common.configure_render(scene, WIDTH, HEIGHT, frames=FRAMES, fps=FPS, samples=args.samples, engine="CYCLES")
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.adaptive_threshold = 0.012

    setup_dusk_world_and_compositor(scene)

    # --- Materials ---
    mat_bank = make_mossy_bank_material()
    mat_stone = make_mossy_stone_material("MossyRiverStone", moss_amount=0.68, stone_brightness=0.88)
    mat_lantern_stone = make_mossy_stone_material("CarvedLanternGranite", moss_amount=0.40, stone_brightness=1.18)
    mat_bark = make_cherry_bark_material()
    mat_petal = make_sakura_petal_material()
    mat_washi, washi_em_node = make_washi_paper_material()
    mat_shrub = make_foliage_shrub_material()
    mat_flame = common.make_material(
        "CandleFlameCore",
        base_color=(1.0, 0.72, 0.20, 1.0),
        emission_color=(1.0, 0.60, 0.16, 1.0),
        emission_strength=11.0,
    )
    mat_stamen = common.make_material(
        "SakuraGoldStamen",
        base_color=(0.95, 0.68, 0.22, 1.0),
        roughness=0.55,
    )
    mat_grass = common.make_material(
        "ShoreSedgeGreen",
        base_color=(0.022, 0.064, 0.020, 1.0),
        roughness=0.52,
    )
    mat_firefly = common.make_material(
        "GoldenFirefly",
        base_color=(1.0, 0.82, 0.30, 1.0),
        emission_color=(1.0, 0.70, 0.18, 1.0),
        emission_strength=8.5,
    )
    mat_mist = make_mist_material()

    # Concentric ripple centers around key stepping stones & water-edge stone lantern
    ripple_centers = [
        (-1.18, -0.95, 11.8, 0.68, 0.082, 0.0),
        (-0.32, 0.25, 10.6, 0.64, 0.075, 2.1),
        (1.68, 2.10, 9.6, 0.54, 0.095, 4.2),
    ]
    mat_water, water_cos_node, water_sin_node, water_phase_node = make_pond_water_material(ripple_centers)

    # --- Terrain, Pond & Lush Kyoto Garden Foliage ---
    build_garden_terrain(mat_bank)
    build_pond_water(mat_water)
    build_garden_shrubs_and_hillside_grove(mat_shrub)

    # --- Stepping Stones (Tobi-ishi) nested softly into the pond ---
    stepping_stones = [
        (-2.35, -2.55, 0.025, (0.48, 0.36, 0.21), 101),
        (-1.68, -1.78, 0.015, (0.41, 0.34, 0.19), 102),
        (-1.12, -0.92, 0.012, (0.38, 0.30, 0.18), 103),
        (-0.34, 0.22, 0.010, (0.44, 0.33, 0.19), 104),
        (0.42, 1.12, 0.012, (0.37, 0.29, 0.18), 105),
        (1.22, 1.82, 0.020, (0.42, 0.34, 0.20), 106),
    ]
    for idx, (sx, sy, sz, ssc, sd) in enumerate(stepping_stones):
        build_sculpted_rock(f"SteppingStone_{idx:02d}", (sx, sy, sz), ssc, sd, mat_stone, flat_top=True)

    # --- Asymmetric Natural Craggy Granite Boulders (varied sizes, natural open mossy gaps) ---
    shore_rocks = [
        # Sculpted flat-ish boulder shelf supporting Hero Yukimi-doro lantern
        (2.15, 2.22, -0.02, (1.05, 0.92, 0.40), 201, True),
        (1.50, 2.55, 0.02, (0.42, 0.34, 0.26), 202, False),
        (2.88, 1.55, 0.14, (0.85, 0.62, 0.48), 203, False),
        (2.75, 0.85, 0.02, (0.34, 0.28, 0.22), 204, False),
        (2.92, -1.65, 0.04, (0.62, 0.46, 0.32), 205, False),
        (2.38, -2.25, 0.01, (0.34, 0.28, 0.20), 206, False),
        # Left bank asymmetric rock groupings
        (-3.05, -1.85, 0.12, (0.92, 0.68, 0.50), 207, False),
        (-2.62, -1.25, 0.02, (0.36, 0.28, 0.22), 208, False),
        (-3.25, 1.55, 0.16, (1.08, 0.78, 0.55), 209, False),
        (-2.82, 2.35, 0.04, (0.44, 0.36, 0.26), 210, False),
        (-2.35, 4.95, 0.12, (0.78, 0.56, 0.42), 211, False),
        # Far cove accent boulders (leaving soft open mossy shore in between)
        (-0.92, 6.05, 0.08, (0.82, 0.52, 0.38), 212, False),
        (-0.22, 6.18, 0.02, (0.36, 0.28, 0.20), 213, False),
        (1.55, 5.45, 0.10, (0.88, 0.60, 0.42), 214, False),
        (2.95, 3.65, 0.14, (0.68, 0.50, 0.36), 215, False),
    ]
    for idx, (rx, ry, rz, rsc, sd, flt) in enumerate(shore_rocks):
        build_sculpted_rock(f"ShoreRock_{idx:02d}", (rx, ry, rz), rsc, sd, mat_stone, flat_top=flt)

    build_shore_reeds(mat_grass)

    # --- Warm Sculpted Stone Lanterns (2400K Hero Warmth) ---
    _, light_hero = build_yukimi_lantern(
        "HeroYukimiLantern",
        location=(2.12, 2.20, 0.12),
        yaw=math.radians(-24),
        mat_stone=mat_lantern_stone,
        mat_washi=mat_washi,
        mat_flame=mat_flame,
        light_energy=165.0,
    )
    z_left_l = terrain_height(-2.55, 5.45)
    _, light_left = build_tachi_lantern(
        "FarLeftTachiLantern",
        location=(-2.55, 5.45, z_left_l - 0.04),
        yaw=math.radians(28),
        mat_stone=mat_lantern_stone,
        mat_washi=mat_washi,
        light_energy=95.0,
        scale=0.92,
    )
    # Distant cozy sanctuary lantern nestled cleanly across the far cove (distinct silhouette from hero!)
    z_deep_l = terrain_height(0.35, 7.65)
    _, light_deep = build_tachi_lantern(
        "DeepGroveLantern",
        location=(0.35, 7.65, z_deep_l - 0.04),
        yaw=math.radians(-12),
        mat_stone=mat_lantern_stone,
        mat_washi=mat_washi,
        light_energy=64.0,
        scale=0.76,
    )

    # --- Sculpted Sakura Blossom Sprig Meshes ---
    sprig_meshes = [
        make_sakura_sprig_mesh(
            f"SakuraSprigMesh_{i}",
            seed=500 + i * 17,
            mat_petal=mat_petal,
            mat_bark=mat_bark,
            mat_stamen=mat_stamen,
            flower_count=16,
        )
        for i in range(4)
    ]

    # --- Sculpted Multi-Level Cherry Blossom Grove (Graceful Cathedral Archway to Pastel Twilight Sky!) ---
    # 1. Hero Left Sakura leaning gracefully toward pond while framing the twilight sky window
    z_t1 = terrain_height(-4.50, 1.55)
    hero_left_tree = build_sakura_tree(
        "HeroSakuraLeft",
        location=(-4.50, 1.55, z_t1 - 0.12),
        lean_vec=(1.32, 0.20, 0.0),
        height=5.45,
        trunk_radius=0.30,
        seed=401,
        mat_bark=mat_bark,
        sprig_meshes=sprig_meshes,
        sprig_density=1.16,
        spread=1.02,
    )

    # 2. Hero Right Sakura arching warmly over the Yukimi-doro stone lantern
    z_t2 = terrain_height(4.65, 2.75)
    hero_right_tree = build_sakura_tree(
        "HeroSakuraRight",
        location=(4.65, 2.75, z_t2 - 0.12),
        lean_vec=(-1.32, -0.30, 0.0),
        height=5.55,
        trunk_radius=0.29,
        seed=402,
        mat_bark=mat_bark,
        sprig_meshes=sprig_meshes,
        sprig_density=1.16,
        spread=1.02,
    )

    # 3. Midground Left Sakura framing behind the Tachi-gata lantern
    z_t3 = terrain_height(-3.45, 7.65)
    build_sakura_tree(
        "MidSakuraLeft",
        location=(-3.45, 7.65, z_t3 - 0.12),
        lean_vec=(0.75, -0.30, 0.0),
        height=5.8,
        trunk_radius=0.26,
        seed=403,
        mat_bark=mat_bark,
        sprig_meshes=sprig_meshes,
        sprig_density=0.92,
        spread=0.96,
    )

    # 4. Midground Right Sakura framing the far right cove
    z_t4 = terrain_height(3.65, 8.10)
    build_sakura_tree(
        "MidSakuraRight",
        location=(3.65, 8.10, z_t4 - 0.12),
        lean_vec=(-0.82, -0.30, 0.0),
        height=5.7,
        trunk_radius=0.25,
        seed=404,
        mat_bark=mat_bark,
        sprig_meshes=sprig_meshes,
        sprig_density=0.92,
        spread=0.96,
    )

    # 5. Soft Background Grove Framing Trees (open central twilight sky window!)
    for idx, (tx, ty, lean_v, h, sd) in enumerate([
        (-6.4, 10.6, (0.8, -0.2, 0.0), 6.2, 405),
        (6.6, 10.4, (-0.8, -0.2, 0.0), 6.1, 406),
        (-2.8, 13.4, (0.35, -0.2, 0.0), 5.0, 407),
        (3.2, 13.6, (-0.35, -0.2, 0.0), 4.9, 408),
    ]):
        zt = terrain_height(tx, ty)
        build_sakura_tree(
            f"BackSakura_{idx}",
            location=(tx, ty, zt - 0.12),
            lean_vec=lean_v,
            height=h,
            trunk_radius=0.23,
            seed=sd,
            mat_bark=mat_bark,
            sprig_meshes=sprig_meshes,
            sprig_density=0.72,
            spread=0.92,
        )

    # 6. Delicate Foreground Upper-Left Sakura Framing Branch
    fg_branch = build_foreground_framing_branch(mat_bark, sprig_meshes)

    # --- Floating Fallen Sakura Petals on Pond + Ground Drifts ---
    petal_mesh = make_single_falling_petal_mesh("SingleSakuraPetalMesh", mat_petal)
    rng_p = random.Random(901)
    floating_petals = []
    float_col = bpy.data.collections.new("FloatingPetals")
    bpy.context.collection.children.link(float_col)

    for i in range(185):
        for _ in range(12):
            py = rng_p.uniform(-4.5, 5.4)
            cx = pond_center_x(py)
            px = cx + rng_p.uniform(-2.65, 2.55)
            if terrain_height(px, py) < -0.04:
                # Keep golden lantern mirror corridor lightly sprinkled so reflection gleams
                if not (0.85 < px < 1.95 and -2.6 < py < 1.4 and rng_p.random() < 0.72):
                    break
        else:
            continue

        pobj = bpy.data.objects.new(f"FloatPetal_{i:03d}", petal_mesh)
        float_col.objects.link(pobj)
        sc = rng_p.uniform(0.85, 1.48)
        pobj.scale = (sc, sc, sc * 0.5)
        rot_z = rng_p.uniform(0, math.tau)
        pobj.location = (px, py, 0.005)
        pobj.rotation_euler = (rng_p.uniform(-0.08, 0.08), rng_p.uniform(-0.08, 0.08), rot_z)
        floating_petals.append((pobj, px, py, rot_z, rng_p.uniform(0.025, 0.062), rng_p.uniform(0, math.tau)))

    # 3D fallen sakura petals resting softly on mossy shoreline & stepping stones
    for i in range(95):
        py = rng_p.uniform(-3.0, 5.5)
        px = rng_p.choice([-1, 1]) * rng_p.uniform(2.3, 4.6)
        pz = terrain_height(px, py)
        if pz > 0.04:
            pobj = bpy.data.objects.new(f"BankPetal_{i:03d}", petal_mesh)
            float_col.objects.link(pobj)
            sc = rng_p.uniform(0.75, 1.35)
            pobj.scale = (sc, sc, sc * 0.6)
            pobj.location = (px, py, pz + 0.015)
            pobj.rotation_euler = (rng_p.uniform(-0.2, 0.2), rng_p.uniform(-0.2, 0.2), rng_p.uniform(0, math.tau))

    # --- Slow-Drifting Falling Sakura Petals (Seamless 120-frame loop) ---
    drifting_petals = []
    drift_col = bpy.data.collections.new("DriftingPetals")
    bpy.context.collection.children.link(drift_col)
    for i in range(88):
        pobj = bpy.data.objects.new(f"DriftPetal_{i:03d}", petal_mesh)
        drift_col.objects.link(pobj)
        x0 = rng_p.uniform(-4.4, 4.4)
        y0 = rng_p.uniform(-4.0, 6.4)
        z_top = rng_p.uniform(3.2, 4.9)
        z_bot = rng_p.uniform(0.06, 0.55)
        sc = rng_p.uniform(0.82, 1.38)
        phase = rng_p.uniform(0.0, 1.0)
        sway_x = rng_p.uniform(0.22, 0.58)
        sway_y = rng_p.uniform(0.12, 0.32)
        rot_speed = (rng_p.choice([-2, -1, 1, 2]), rng_p.choice([-1, 1]), rng_p.choice([-2, -1, 1, 2]))
        rot_init = (rng_p.uniform(0, math.tau), rng_p.uniform(0, math.tau), rng_p.uniform(0, math.tau))
        drifting_petals.append((pobj, x0, y0, z_top, z_bot, sc, phase, sway_x, sway_y, rot_speed, rot_init))

    # --- Gentle Golden Fireflies (Hotaru) ---
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.016, location=(0, 0, -10))
    ff_proto = bpy.context.active_object
    ff_mesh = ff_proto.data
    ff_mesh.materials.append(mat_firefly)
    bpy.data.objects.remove(ff_proto, do_unlink=True)

    fireflies = []
    ff_col = bpy.data.collections.new("GoldenFireflies")
    bpy.context.collection.children.link(ff_col)
    rng_f = random.Random(1203)
    for i in range(24):
        fobj = bpy.data.objects.new(f"Firefly_{i:02d}", ff_mesh)
        ff_col.objects.link(fobj)
        side = rng_f.choice([-1, 1]) if i < 18 else 0
        if side == 1:
            fx = rng_f.uniform(0.9, 3.6)
            fy = rng_f.uniform(-1.5, 4.8)
        elif side == -1:
            fx = rng_f.uniform(-3.6, -0.9)
            fy = rng_f.uniform(-1.5, 5.4)
        else:
            fx = rng_f.uniform(-1.5, 1.5)
            fy = rng_f.uniform(1.6, 6.2)
        fz = max(0.32, terrain_height(fx, fy) + rng_f.uniform(0.25, 1.65))
        fireflies.append((
            fobj, fx, fy, fz,
            rng_f.uniform(0.16, 0.36),
            rng_f.uniform(0.14, 0.30),
            rng_f.uniform(0.10, 0.24),
            rng_f.uniform(0.0, math.tau),
            rng_f.uniform(0.75, 1.35),
        ))

    # --- Subtle Feathered Twilight Mist Ribbons over the Far Pond ---
    for idx, (mx, my, mz, mw, mh) in enumerate([
        (-0.7, 5.8, 0.65, 6.8, 1.45),
        (1.2, 8.2, 0.85, 8.0, 1.85),
        (-1.5, 10.6, 1.15, 9.5, 2.20),
    ]):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(mx, my, mz))
        mp = bpy.context.active_object
        mp.name = f"TwilightMist_{idx}"
        mp.scale = (mw, mh, 1.0)
        mp.rotation_euler = (math.radians(90), 0.0, 0.0)
        mp.data.materials.append(mat_mist)
        if hasattr(mp, "visible_shadow"):
            mp.visible_shadow = False

    # --- Natural Twilight Lighting (Luminous Pastel Dusk + Enveloping Warm Lantern Glow!) ---
    # 1. Soft low peach-rose dusk sun rim behind the grove (hide huge sun disc from pond glossy reflection!)
    sun_data = bpy.data.lights.new("DuskPeachRimSun", type="SUN")
    sun_data.energy = 0.72
    sun_data.color = (1.0, 0.56, 0.40)
    sun_data.angle = math.radians(11.0)
    sun_obj = bpy.data.objects.new("DuskPeachRimSun", sun_data)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(80), math.radians(-10), math.radians(170))
    if hasattr(sun_obj, "visible_glossy"):
        sun_obj.visible_glossy = False

    # 2. Gentle pastel lavender-periwinkle twilight sky fill (hidden from glossy water reflections!)
    sky_fill = common.add_area_light(
        "TwilightSkyFill",
        location=(-1.4, -5.8, 6.4),
        target=(0.0, 2.0, 1.4),
        energy=36.0,
        size=12.0,
        color=(0.62, 0.64, 1.0),
    )
    if hasattr(sky_fill, "visible_glossy"):
        sky_fill.visible_glossy = False
    if hasattr(sky_fill, "visible_camera"):
        sky_fill.visible_camera = False

    # 3. Warm golden lantern bounce onto overhanging right sakura petals (hidden from pond glossy!)
    warm_kiss = common.add_area_light(
        "LanternUpwardWarmKiss",
        location=(2.12, 2.20, 1.45),
        target=(2.35, 2.55, 3.25),
        energy=44.0,
        size=0.90,
        color=(1.0, 0.52, 0.16),
    )
    if hasattr(warm_kiss, "visible_glossy"):
        warm_kiss.visible_glossy = False
    if hasattr(warm_kiss, "visible_camera"):
        warm_kiss.visible_camera = False

    # --- Camera ---
    cam_base = Vector((0.0, -7.20, 1.38))
    cam_target = Vector((0.12, 2.35, 1.52))
    cam = common.add_camera("SakuraDuskCam", cam_base, target=cam_target, lens=35.0, fstop=6.3, use_dof=True)
    cam.data.clip_end = 150.0
    cam.data.dof.focus_distance = (Vector((1.9, 2.2, 1.0)) - cam_base).length

    # --- Seamless 120-frame (4.0s @ 30fps) Periodic Animation ---
    def animate(sc):
        u = (sc.frame_current - 1) / FRAMES
        p = math.tau * u

        # 1. Seamless looping pond ripples
        water_cos_node.outputs[0].default_value = 0.22 * math.cos(p)
        water_sin_node.outputs[0].default_value = 0.22 * math.sin(p)
        water_phase_node.outputs[0].default_value = p * 2.0

        # 2. Warm gentle candle breathing in the stone lanterns
        flicker1 = 1.0 + 0.06 * math.sin(p * 3.0) + 0.035 * math.cos(p * 5.0 + 0.7)
        flicker2 = 1.0 + 0.05 * math.sin(p * 2.0 + 1.4) + 0.03 * math.sin(p * 4.0)
        light_hero.energy = 175.0 * flicker1
        light_left.energy = 100.0 * flicker2
        light_deep.energy = 64.0 * (1.0 + 0.04 * math.cos(p * 2.0 + 2.3))
        washi_em_node.outputs[0].default_value = 5.4 * flicker1

        # 3. Gentle evening breeze sway
        fg_branch.rotation_euler = (
            0.014 * math.sin(p),
            0.010 * math.cos(p + 0.5),
            0.018 * math.sin(p - 0.4),
        )
        hero_left_tree.rotation_euler.y = 0.006 * math.sin(p + 0.3)
        hero_right_tree.rotation_euler.y = 0.006 * math.sin(p + 1.6)

        # 4. Floating petals gently eddying on the water surface
        for pobj, px, py, rz, rad, ph in floating_petals:
            pobj.location.x = px + rad * math.cos(p + ph)
            pobj.location.y = py + rad * 0.65 * math.sin(p + ph)
            pobj.rotation_euler.z = rz + 0.16 * math.sin(p + ph)

        # 5. Drifting falling sakura petals (seamless vertical wrap with smooth cubic envelope)
        for pobj, x0, y0, z_top, z_bot, sc, phase, sx, sy, rspd, rinit in drifting_petals:
            t = (u + phase) % 1.0
            if t < 0.12:
                env = (t / 0.12) ** 2 * (3.0 - 2.0 * (t / 0.12))
            elif t > 0.88:
                s = (1.0 - t) / 0.12
                env = s * s * (3.0 - 2.0 * s)
            else:
                env = 1.0
            cur_sc = max(1e-4, sc * env)
            pobj.scale = (cur_sc, cur_sc, cur_sc)

            ang = math.tau * t
            pobj.location.x = x0 + 0.65 * (t - 0.5) + sx * math.sin(ang + phase * 6.28)
            pobj.location.y = y0 + sy * math.cos(ang + phase * 3.14)
            pobj.location.z = z_top + (z_bot - z_top) * t + 0.08 * math.sin(ang * 2.0)
            pobj.rotation_euler = (
                rinit[0] + rspd[0] * ang,
                rinit[1] + rspd[1] * ang,
                rinit[2] + rspd[2] * ang,
            )

        # 6. Golden fireflies drifting on smooth 3D Lissajous loops & softly pulsing
        for fobj, fx, fy, fz, rx, ry, rz, ph, bsc in fireflies:
            fobj.location.x = fx + rx * math.sin(p + ph)
            fobj.location.y = fy + ry * math.cos(p + ph * 1.3)
            fobj.location.z = fz + rz * math.sin(p * 2.0 + ph)
            pulse = 0.55 + 0.45 * math.sin(p * 2.0 + ph * 2.1)
            fsc = bsc * (0.45 + 0.75 * pulse)
            fobj.scale = (fsc, fsc, fsc)

        # 7. Serene breathing camera drift
        cam.location.x = cam_base.x + 0.11 * math.sin(p)
        cam.location.z = cam_base.z + 0.032 * math.cos(p)
        common.aim_at(cam, cam_target)

    bpy.app.handlers.frame_change_pre.append(animate)
    animate(scene)

    poster_path = OUT_DIR / "pillar-studio.webp"
    mp4_path = OUT_DIR / "pillar-studio.mp4"

    if args.poster_only:
        poster_path.parent.mkdir(parents=True, exist_ok=True)
        scene.frame_set(args.poster_frame)
        scene.render.image_settings.media_type = "IMAGE"
        scene.render.image_settings.file_format = "WEBP"
        scene.render.image_settings.quality = 92
        scene.render.filepath = str(poster_path)
        bpy.ops.render.render(write_still=True)
        print(f"[sakura] Poster rendered to {poster_path}")
    else:
        common.render_video_and_poster(
            scene,
            mp4_path,
            poster_path,
            poster_frame=args.poster_frame,
            crf="HIGH",
        )


if __name__ == "__main__":
    main()
