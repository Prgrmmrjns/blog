"""Export a serene floating Japanese Sanctuary Island GLB + golden dawn poster for Three.js."""

import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

OUT_DIR = Path(__file__).resolve().parent.parent / "public" / "blender"
GLB_PATH = OUT_DIR / "models" / "hybrid-lab-core.glb"
POSTER_PATH = OUT_DIR / "hybrid-lab-core-poster.webp"


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_color(c1, c2, t: float):
    t = clamp(t)
    return (
        lerp(c1[0], c2[0], t),
        lerp(c1[1], c2[1], t),
        lerp(c1[2], c2[2], t),
        1.0,
    )


def fbm2(x: float, y: float, seed: float = 0.0) -> float:
    """Deterministic smooth 2D trigonometric pseudo-noise."""
    v = 0.0
    amp = 0.5
    freq = 1.0
    for i in range(4):
        px = x * freq + seed * (i + 1) * 1.73
        py = y * freq - seed * (i + 1) * 1.29
        v += amp * (math.sin(px * 1.7 + math.cos(py * 1.3)) * math.cos(py * 1.9 - math.sin(px * 1.1)))
        freq *= 2.05
        amp *= 0.48
    return v


def make_vcol_material(
    name: str,
    roughness: float = 0.72,
    metallic: float = 0.0,
    coat: float = 0.0,
    emission_color=None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
    subsurface: float = 0.0,
):
    """Create a glTF-compatible Principled BSDF material driven by vertex color attribute 'Col'."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if not bsdf:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Subsurface Weight" in bsdf.inputs and subsurface > 0.0:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.03
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission_color is not None and emission_strength > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def finalize_bmesh(name: str, bm: bmesh.types.BMesh, color_fn, mat, smooth: bool = True, location=(0.0, 0.0, 0.0)):
    """Convert BMesh to Blender object, bake per-loop vertex colors into 'Col', and assign material."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))

    col_attr = mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    verts = mesh.vertices
    for poly in mesh.polygons:
        for loop_idx in poly.loop_indices:
            v = verts[mesh.loops[loop_idx].vertex_index]
            c = color_fn(v.co, v.normal)
            col_attr.data[loop_idx].color = c if len(c) == 4 else (c[0], c[1], c[2], 1.0)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def pond_distance(x: float, y: float) -> float:
    """Normalized elliptical-kidney distance from the tranquil pond center."""
    cx, cy = 0.22, -0.34
    dx = x - cx
    dy = y - cy
    dy_bend = dy + 0.15 * math.sin(dx * 2.2)
    return math.sqrt((dx / 0.72) ** 2 + (dy_bend / 0.48) ** 2)


def island_radius(theta: float) -> float:
    """Organic sanctuary island silhouette radius in XY."""
    return (
        1.60
        + 0.12 * math.cos(theta - 0.5)
        + 0.08 * math.sin(2.0 * theta + 0.4)
        + 0.05 * math.cos(3.0 * theta - 0.8)
        + 0.03 * math.sin(5.0 * theta + 1.1)
    )


def meadow_height(x: float, y: float) -> float:
    """Undulating top meadow height with inset pond basin and gently raised Fuji foothills."""
    theta = math.atan2(y, x)
    r = math.hypot(x, y)
    rn = r / max(island_radius(theta), 0.1)

    h = 0.11 + 0.045 * fbm2(x * 1.15, y * 1.15, seed=2.3)

    # Gentle knolls under Mount Fuji (back-left) and sakura tree (right)
    d_fuji = math.hypot(x + 0.44, y - 0.42)
    h += 0.10 * math.exp(-(d_fuji / 0.72) ** 2)

    d_sakura = math.hypot(x - 0.86, y - 0.16)
    h += 0.085 * math.exp(-(d_sakura / 0.52) ** 2)

    # Inset pond basin
    pd = pond_distance(x, y)
    if pd < 1.24:
        basin = clamp((1.24 - pd) / 0.50)
        basin_smooth = basin * basin * (3.0 - 2.0 * basin)
        h -= 0.24 * basin_smooth

    # Soft rounded overhang near island cliff rim
    if rn > 0.82:
        edge_t = clamp((rn - 0.82) / 0.18)
        h -= 0.095 * (edge_t ** 2.2)

    return h


def build_island_base():
    """Build layered floating mossy cliff base + lush grassy meadow cap + small hovering rocks."""
    bm_top = bmesh.new()
    seg_theta = 60
    seg_r = 18
    rings = []

    center_v = bm_top.verts.new((0.0, 0.0, meadow_height(0.0, 0.0)))
    for ir in range(1, seg_r + 1):
        t_r = ir / seg_r
        ring = []
        for it in range(seg_theta):
            theta = (2.0 * math.pi * it) / seg_theta
            rmax = island_radius(theta)
            r = rmax * t_r
            x = r * math.cos(theta)
            y = r * math.sin(theta)
            z = meadow_height(x, y)
            if ir == seg_r:
                z -= 0.05 + 0.03 * math.sin(theta * 7.0 + 0.4)
            ring.append(bm_top.verts.new((x, y, z)))
        rings.append(ring)

    # Mossy overhanging turf underside lip
    lip_ring = []
    for it in range(seg_theta):
        theta = (2.0 * math.pi * it) / seg_theta
        rmax = island_radius(theta) * 0.96
        x = rmax * math.cos(theta)
        y = rmax * math.sin(theta)
        z = meadow_height(x, y) - 0.15 - 0.035 * math.sin(theta * 6.0)
        lip_ring.append(bm_top.verts.new((x, y, z)))
    rings.append(lip_ring)

    for it in range(seg_theta):
        it_next = (it + 1) % seg_theta
        bm_top.faces.new((center_v, rings[0][it], rings[0][it_next]))
    for ir in range(len(rings) - 1):
        for it in range(seg_theta):
            it_next = (it + 1) % seg_theta
            bm_top.faces.new((rings[ir][it], rings[ir + 1][it], rings[ir + 1][it_next], rings[ir][it_next]))

    def meadow_color(co, nrm):
        pd = pond_distance(co.x, co.y)
        n = fbm2(co.x * 2.1, co.y * 2.1, seed=7.1)
        deep_moss = (0.075, 0.21, 0.095)
        lush_grass = (0.16, 0.37, 0.13)
        sunlit_olive = (0.28, 0.45, 0.14)
        shore_pebble = (0.42, 0.39, 0.30)
        pond_teal_bed = (0.05, 0.26, 0.30)

        base = lerp_color(deep_moss, lush_grass, clamp(0.48 + n * 0.45 + co.z * 1.1))
        base = lerp_color(base, sunlit_olive, clamp(0.22 + 0.38 * nrm.z * (-co.x * 0.35 + 0.55)))

        # Rich shadowed moss under overhanging lip
        if co.z < -0.02 and pd > 1.05:
            base = lerp_color(base, (0.06, 0.16, 0.075), 0.65)

        if pd < 1.14:
            shore_t = clamp((1.14 - pd) / 0.28)
            base = lerp_color(base, shore_pebble, shore_t * 0.72)
        if pd < 0.88:
            bed_t = clamp((0.88 - pd) / 0.32)
            base = lerp_color(base, pond_teal_bed, bed_t * 0.88)
        return base

    mat_meadow = make_vcol_material("Mat_SanctuaryMeadow", roughness=0.86, metallic=0.0)
    finalize_bmesh("Island_Meadow", bm_top, meadow_color, mat_meadow, smooth=True)

    # 2. Sculpted Layered Volcanic-Stone Cliff Underside
    bm_cliff = bmesh.new()
    c_theta = 48
    level_specs = [
        (-0.07, 0.96, 0.03),
        (-0.17, 0.98, 0.05),
        (-0.28, 0.90, 0.075),
        (-0.39, 0.92, 0.085),   # terrace shelf 1
        (-0.52, 0.78, 0.095),
        (-0.63, 0.74, 0.085),
        (-0.76, 0.60, 0.09),    # terrace shelf 2
        (-0.88, 0.50, 0.08),
        (-1.00, 0.36, 0.07),
        (-1.11, 0.23, 0.05),
        (-1.21, 0.12, 0.03),
        (-1.30, 0.045, 0.015),
    ]
    c_rings = []
    for lvl_idx, (z_base, r_scale, crag) in enumerate(level_specs):
        ring = []
        for it in range(c_theta):
            theta = (2.0 * math.pi * it) / c_theta
            rmax = island_radius(theta) * r_scale
            rib = (
                0.55 * math.sin(theta * 5.0 + lvl_idx * 0.45)
                + 0.35 * math.cos(theta * 9.0 - lvl_idx * 0.3)
                + 0.25 * math.sin(theta * 13.0 + lvl_idx * 0.8)
            )
            r = max(0.02, rmax * (1.0 + crag * rib))
            drift = (1.0 - r_scale) * 0.11
            x = r * math.cos(theta) - drift * 0.65
            y = r * math.sin(theta) + drift * 0.45
            z = z_base + 0.035 * math.cos(theta * 4.0 + lvl_idx * 0.5)
            ring.append(bm_cliff.verts.new((x, y, z)))
        c_rings.append(ring)

    tip_v = bm_cliff.verts.new((-0.08, 0.05, -1.36))
    top_center = bm_cliff.verts.new((0.0, 0.0, -0.07))

    for it in range(c_theta):
        it_next = (it + 1) % c_theta
        bm_cliff.faces.new((top_center, c_rings[0][it_next], c_rings[0][it]))
    for il in range(len(c_rings) - 1):
        for it in range(c_theta):
            it_next = (it + 1) % c_theta
            bm_cliff.faces.new((c_rings[il][it], c_rings[il][it_next], c_rings[il + 1][it_next], c_rings[il + 1][it]))
    for it in range(c_theta):
        it_next = (it + 1) % c_theta
        bm_cliff.faces.new((c_rings[-1][it], c_rings[-1][it_next], tip_v))

    def cliff_color(co, nrm):
        t_depth = clamp((-co.z - 0.08) / 1.25)
        n = fbm2(co.x * 2.5 + co.z * 2.2, co.y * 2.5 - co.z * 1.8, seed=11.4)
        warm_earth = (0.24, 0.17, 0.13)
        warm_stone = (0.31, 0.26, 0.23)
        cool_slate = (0.13, 0.15, 0.21)
        moss_streak = (0.10, 0.24, 0.11)

        col = lerp_color(warm_earth, warm_stone, clamp(0.45 + 0.45 * n))
        col = lerp_color(col, cool_slate, clamp(t_depth * 0.88))
        # Mossy ledges along upper rock strata
        if co.z > -0.52 and nrm.z > 0.18:
            col = lerp_color(col, moss_streak, clamp((0.52 + co.z) * 1.35 * nrm.z))
        # Subtle mineral strata bands
        band = 0.5 + 0.5 * math.sin(co.z * 22.0 + n * 3.0)
        if band > 0.78:
            col = lerp_color(col, (0.40, 0.34, 0.29), 0.28)
        return col

    mat_cliff = make_vcol_material("Mat_SanctuaryCliff", roughness=0.90, metallic=0.02)
    finalize_bmesh("Island_Cliff", bm_cliff, cliff_color, mat_cliff, smooth=False)

    # 3. Miniature floating satellite rocks hovering beneath the island spire
    bm_peb = bmesh.new()
    pebble_specs = [
        ((-1.06, -0.56, -0.82), (0.17, 0.14, 0.21), 0.4),
        ((1.02, -0.44, -0.94), (0.15, 0.13, 0.19), 1.9),
        ((0.20, 0.68, -1.20), (0.12, 0.11, 0.15), 3.1),
        ((-0.44, 0.42, -1.36), (0.09, 0.08, 0.12), 4.7),
    ]
    for loc, scl, rot in pebble_specs:
        ret = bmesh.ops.create_icosphere(bm_peb, subdivisions=1, radius=1.0)
        for v in ret["verts"]:
            n = 1.0 + 0.22 * math.sin(v.co.x * 4.0 + rot) * math.cos(v.co.y * 4.0 - rot)
            z_scale = scl[2] * (1.35 if v.co.z < 0 else 0.72)
            v.co = Vector((
                v.co.x * scl[0] * n + loc[0],
                v.co.y * scl[1] * n + loc[1],
                v.co.z * z_scale + loc[2],
            ))
    finalize_bmesh("Island_FloatingRocks", bm_peb, cliff_color, mat_cliff, smooth=False)


def build_mount_fuji():
    """Sculpt an authentic, noble catenary-profile snow-capped Mount Fuji on the back-left."""
    bm = bmesh.new()
    seg_theta = 56
    seg_h = 26
    base_center = Vector((-0.46, 0.44, 0.04))
    max_h = 0.98
    base_r = 1.02
    crater_r = 0.125

    rings = []
    for ih in range(seg_h + 1):
        t = ih / seg_h
        # Graceful sweeping Mount Fuji catenary silhouette (broad majestic base, flat-topped caldera)
        r_profile = crater_r + (base_r - crater_r) * ((1.0 - t) ** 1.50)
        z_local = max_h * (t ** 0.94)
        ring = []
        for it in range(seg_theta):
            theta = (2.0 * math.pi * it) / seg_theta
            ridge_env = math.sin(math.pi * clamp(t * 1.10))
            gully = (
                0.042 * math.sin(theta * 7.0 + 0.4)
                + 0.030 * math.cos(theta * 11.0 - 1.1)
                + 0.018 * math.sin(theta * 17.0 + 2.3)
            ) * ridge_env
            foot_swell = 1.0 + 0.06 * math.cos(theta - 0.85) * (1.0 - t)
            r = r_profile * foot_swell * (1.0 + gully)
            rim_wave = 0.015 * math.sin(theta * 3.0 + 0.6) * (t ** 3.0)
            x = base_center.x + r * math.cos(theta)
            y = base_center.y + r * math.sin(theta)
            z = base_center.z + z_local + rim_wave
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    crater_floor = bm.verts.new((base_center.x, base_center.y, base_center.z + max_h - 0.04))
    for ih in range(seg_h):
        for it in range(seg_theta):
            it_next = (it + 1) % seg_theta
            bm.faces.new((rings[ih][it], rings[ih][it_next], rings[ih + 1][it_next], rings[ih + 1][it]))
    for it in range(seg_theta):
        it_next = (it + 1) % seg_theta
        bm.faces.new((rings[-1][it], rings[-1][it_next], crater_floor))

    def fuji_color(co, nrm):
        rel = co - base_center
        h_norm = clamp(rel.z / max_h)
        theta = math.atan2(rel.y, rel.x)

        snow_finger = (
            0.095 * math.sin(theta * 7.0 + 0.4)
            + 0.055 * math.cos(theta * 11.0 - 1.1)
            + 0.032 * math.sin(theta * 17.0 + 2.3)
        )
        snow_line = 0.56 + snow_finger

        pine_green = (0.075, 0.20, 0.13)
        misty_indigo = (0.11, 0.15, 0.26)
        volcanic_scree = (0.17, 0.15, 0.21)
        warm_snow = (0.98, 0.93, 0.90)
        shadow_snow = (0.76, 0.82, 0.94)

        if h_norm < 0.26:
            col = lerp_color(pine_green, misty_indigo, clamp((h_norm - 0.05) / 0.21))
        else:
            col = lerp_color(misty_indigo, volcanic_scree, clamp((h_norm - 0.26) / 0.30))

        snow_t = clamp((h_norm - (snow_line - 0.05)) / 0.075)
        snow_t = snow_t * snow_t * (3.0 - 2.0 * snow_t)
        snow_shade = lerp_color(shadow_snow, warm_snow, clamp(0.55 + 0.45 * (-nrm.x * 0.65 - nrm.y * 0.45 + nrm.z * 0.45)))
        return lerp_color(col, snow_shade, snow_t)

    mat_fuji = make_vcol_material("Mat_MountFuji", roughness=0.78, metallic=0.0)
    finalize_bmesh("Mount_Fuji", bm, fuji_color, mat_fuji, smooth=True)


def build_pond_and_stones():
    """Create the tranquil reflective turquoise pond, mossy river stones, stepping stones, and zen shrubs."""
    # 1. Tranquil reflective turquoise pond
    bm_water = bmesh.new()
    seg_theta = 44
    seg_r = 7
    water_z = 0.035
    cx, cy = 0.22, -0.34
    center_v = bm_water.verts.new((cx, cy, water_z))
    w_rings = []
    for ir in range(1, seg_r + 1):
        tr = (ir / seg_r) * 1.04
        ring = []
        for it in range(seg_theta):
            theta = (2.0 * math.pi * it) / seg_theta
            dx = 0.72 * tr * math.cos(theta)
            dy_base = 0.48 * tr * math.sin(theta)
            dy = dy_base - 0.15 * math.sin(dx * 2.2)
            ripple = 0.0020 * math.sin(dx * 15.0 + dy * 12.0)
            ring.append(bm_water.verts.new((cx + dx, cy + dy, water_z + ripple)))
        w_rings.append(ring)

    for it in range(seg_theta):
        it_next = (it + 1) % seg_theta
        bm_water.faces.new((center_v, w_rings[0][it], w_rings[0][it_next]))
    for ir in range(len(w_rings) - 1):
        for it in range(seg_theta):
            it_next = (it + 1) % seg_theta
            bm_water.faces.new((w_rings[ir][it], w_rings[ir + 1][it], w_rings[ir + 1][it_next], w_rings[ir][it_next]))

    def water_color(co, nrm):
        pd = pond_distance(co.x, co.y)
        deep_turq = (0.03, 0.34, 0.46)
        bright_aqua = (0.14, 0.64, 0.70)
        return lerp_color(deep_turq, bright_aqua, clamp(pd * 0.90))

    mat_water = make_vcol_material(
        "Mat_TranquilPond",
        roughness=0.025,
        metallic=0.14,
        coat=0.95,
        alpha=0.90,
    )
    if hasattr(mat_water, "blend_method"):
        mat_water.blend_method = "BLEND"
    finalize_bmesh("Sanctuary_Pond", bm_water, water_color, mat_water, smooth=True)

    # 2. River stones around shoreline + stepping stones + tiny lily pads
    bm_stones = bmesh.new()
    rng = random.Random(42)
    stone_placements = [
        (0.92, -0.44, 0.10, 0.078, 0.062),
        (0.78, -0.66, 0.082, 0.065, 0.050),
        (0.52, -0.78, 0.092, 0.066, 0.048),
        (-0.08, -0.76, 0.090, 0.070, 0.052),
        (-0.36, -0.54, 0.082, 0.064, 0.052),
        (-0.38, -0.20, 0.095, 0.075, 0.056),
        (-0.06, 0.08, 0.085, 0.068, 0.050),
        (0.36, 0.16, 0.092, 0.070, 0.052),
        (0.74, 0.04, 0.105, 0.082, 0.064),
        (0.96, -0.16, 0.086, 0.070, 0.054),
        # Zen stepping stones from Torii toward pond
        (-0.44, -0.84, 0.088, 0.064, 0.022),
        (-0.28, -0.72, 0.082, 0.060, 0.022),
        (-0.12, -0.62, 0.076, 0.056, 0.022),
    ]
    for sx, sy, rx, ry, rz in stone_placements:
        sz = meadow_height(sx, sy) + rz * 0.42
        rot = rng.uniform(0.0, math.pi)
        ret = bmesh.ops.create_icosphere(bm_stones, subdivisions=2, radius=1.0)
        ca, sa = math.cos(rot), math.sin(rot)
        for v in ret["verts"]:
            p = v.co
            n = 1.0 + 0.12 * math.sin(p.x * 3.5 + rot) * math.cos(p.y * 3.5)
            lx = p.x * rx * n
            ly = p.y * ry * n
            lz = p.z * rz * (0.62 if p.z > 0 else 1.0)
            v.co = Vector((sx + lx * ca - ly * sa, sy + lx * sa + ly * ca, sz + lz))

    def stone_color(co, nrm):
        base = (0.32, 0.33, 0.36)
        moss = (0.12, 0.29, 0.13)
        warm = (0.40, 0.37, 0.34)
        c = lerp_color(base, warm, clamp(0.5 + 0.4 * math.sin(co.x * 7.0 + co.y * 5.0)))
        if nrm.z > 0.52:
            c = lerp_color(c, moss, clamp((nrm.z - 0.52) * 1.25))
        return c

    mat_stone = make_vcol_material("Mat_PondStones", roughness=0.80, metallic=0.0)
    finalize_bmesh("Pond_Stones", bm_stones, stone_color, mat_stone, smooth=True)

    # 3. Sculpted mossy garden shrubs & pond lily pads for organic richness
    bm_shrub = bmesh.new()
    shrub_clusters = [
        (-0.98, -0.58, 0.14, 0.12, 0.095),
        (-0.85, -0.66, 0.11, 0.10, 0.080),
        (1.06, 0.34, 0.15, 0.13, 0.105),
        (1.16, 0.22, 0.11, 0.10, 0.082),
        (0.54, 0.44, 0.13, 0.12, 0.090),
        (-0.08, -0.92, 0.12, 0.10, 0.078),
        (0.76, -0.78, 0.13, 0.11, 0.085),
    ]
    for idx, (sx, sy, rx, ry, rz) in enumerate(shrub_clusters):
        sz = meadow_height(sx, sy) + rz * 0.48
        ret = bmesh.ops.create_icosphere(bm_shrub, subdivisions=2, radius=1.0)
        for v in ret["verts"]:
            p = v.co
            bump = 1.0 + 0.14 * math.sin(p.x * 5.0 + idx) * math.cos(p.y * 5.0 - idx)
            v.co = Vector((sx + p.x * rx * bump, sy + p.y * ry * bump, sz + p.z * rz * bump))

    # Add 5 floating green lily pads on the turquoise pond
    lily_spots = [
        (0.46, -0.24, 0.055),
        (0.54, -0.34, 0.044),
        (0.02, -0.44, 0.050),
        (0.14, -0.50, 0.038),
        (0.32, -0.14, 0.046),
    ]
    for lx, ly, lr in lily_spots:
        lz = water_z + 0.005
        segs = 10
        c_v = bm_shrub.verts.new((lx, ly, lz))
        ring = []
        for s in range(segs):
            a = 0.25 + (2.0 * math.pi - 0.50) * (s / (segs - 1))
            ring.append(bm_shrub.verts.new((lx + lr * math.cos(a), ly + lr * math.sin(a), lz)))
        for s in range(segs - 1):
            bm_shrub.faces.new((c_v, ring[s], ring[s + 1]))

    def shrub_color(co, nrm):
        deep = (0.06, 0.19, 0.08)
        bright = (0.20, 0.42, 0.15)
        return lerp_color(deep, bright, clamp(0.35 + 0.60 * nrm.z))

    mat_shrub = make_vcol_material("Mat_ZenShrubs", roughness=0.84, metallic=0.0)
    finalize_bmesh("Sanctuary_Shrubs", bm_shrub, shrub_color, mat_shrub, smooth=True)


def add_curved_tube(bm: bmesh.types.BMesh, points, radii, segs: int = 8):
    """Append a smooth tapered organic branch tube along 3D control points."""
    rings = []
    n_pts = len(points)
    prev_up = Vector((0.0, 0.0, 1.0))

    for i, (pt, rad) in enumerate(zip(points, radii)):
        p = Vector(pt)
        if i == 0:
            tangent = (Vector(points[1]) - p).normalized()
        elif i == n_pts - 1:
            tangent = (p - Vector(points[i - 1])).normalized()
        else:
            tangent = (Vector(points[i + 1]) - Vector(points[i - 1])).normalized()

        ref = Vector((1.0, 0.0, 0.0)) if abs(tangent.dot(prev_up)) > 0.94 else prev_up
        side = tangent.cross(ref).normalized()
        up = side.cross(tangent).normalized()
        prev_up = up

        ring = []
        for s in range(segs):
            ang = (2.0 * math.pi * s) / segs
            offset = (side * math.cos(ang) + up * math.sin(ang)) * rad
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for i in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))

    tip_center = bm.verts.new(Vector(points[-1]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((rings[-1][s], rings[-1][sn], tip_center))


def build_sakura_tree():
    """Sculpt a graceful curved Japanese cherry blossom tree leaning gently over the turquoise pond."""
    base_x, base_y = 0.86, 0.16
    base_z = meadow_height(base_x, base_y) - 0.02
    O = Vector((base_x, base_y, base_z))

    bm_bark = bmesh.new()

    trunk_pts = [
        O + Vector((0.00, 0.00, 0.00)),
        O + Vector((-0.03, -0.02, 0.15)),
        O + Vector((-0.10, -0.05, 0.31)),
        O + Vector((-0.19, -0.09, 0.47)),
        O + Vector((-0.26, -0.11, 0.61)),
        O + Vector((-0.30, -0.12, 0.72)),
    ]
    trunk_r = [0.102, 0.080, 0.066, 0.052, 0.040, 0.026]
    add_curved_tube(bm_bark, trunk_pts, trunk_r, segs=10)

    root_specs = [
        ([O + Vector((0.0, 0.0, 0.07)), O + Vector((0.10, 0.07, 0.02)), O + Vector((0.19, 0.12, -0.03))], [0.050, 0.032, 0.014]),
        ([O + Vector((0.0, 0.0, 0.07)), O + Vector((-0.11, 0.06, 0.02)), O + Vector((-0.19, 0.10, -0.03))], [0.046, 0.028, 0.014]),
        ([O + Vector((0.0, 0.0, 0.06)), O + Vector((0.02, -0.12, 0.01)), O + Vector((0.04, -0.22, -0.04))], [0.044, 0.026, 0.013]),
    ]
    for rpts, rrad in root_specs:
        add_curved_tube(bm_bark, rpts, rrad, segs=6)

    branches = [
        # Sweeping pond-overhang bough
        (
            [
                O + Vector((-0.16, -0.08, 0.42)),
                O + Vector((-0.36, -0.16, 0.49)),
                O + Vector((-0.54, -0.25, 0.52)),
                O + Vector((-0.66, -0.29, 0.50)),
            ],
            [0.042, 0.030, 0.020, 0.011],
        ),
        # Upper crown arch (back-left)
        (
            [
                O + Vector((-0.24, -0.09, 0.56)),
                O + Vector((-0.36, 0.06, 0.72)),
                O + Vector((-0.46, 0.16, 0.81)),
            ],
            [0.034, 0.022, 0.012],
        ),
        # Right sunlit bough
        (
            [
                O + Vector((-0.14, -0.06, 0.40)),
                O + Vector((0.06, -0.08, 0.54)),
                O + Vector((0.25, -0.05, 0.62)),
                O + Vector((0.37, -0.01, 0.64)),
            ],
            [0.040, 0.028, 0.018, 0.010],
        ),
        # Back-right crown bough
        (
            [
                O + Vector((-0.19, -0.06, 0.50)),
                O + Vector((-0.04, 0.14, 0.66)),
                O + Vector((0.10, 0.28, 0.74)),
            ],
            [0.034, 0.022, 0.012],
        ),
        # Front drooping twig
        (
            [
                O + Vector((-0.21, -0.10, 0.52)),
                O + Vector((-0.16, -0.28, 0.59)),
                O + Vector((-0.12, -0.40, 0.60)),
            ],
            [0.028, 0.019, 0.010],
        ),
        # Top center spire bough
        (
            [
                O + Vector((-0.28, -0.10, 0.66)),
                O + Vector((-0.21, -0.02, 0.84)),
                O + Vector((-0.12, 0.04, 0.93)),
            ],
            [0.026, 0.018, 0.010],
        ),
    ]
    for bpts, brad in branches:
        add_curved_tube(bm_bark, bpts, brad, segs=7)

    def bark_color(co, nrm):
        n = fbm2(co.x * 12.0, co.z * 14.0, seed=3.7)
        dark_cherry = (0.10, 0.055, 0.05)
        warm_bark = (0.21, 0.115, 0.095)
        return lerp_color(dark_cherry, warm_bark, clamp(0.42 + 0.45 * n + 0.18 * nrm.z))

    mat_bark = make_vcol_material("Mat_SakuraBark", roughness=0.88, metallic=0.0)
    finalize_bmesh("Sakura_Trunk", bm_bark, bark_color, mat_bark, smooth=True)

    # Rich, lush, multi-tiered sakura blossom cloud clusters
    bm_blossom = bmesh.new()
    rng = random.Random(108)
    canopy_clusters = [
        # Overhanging pond bough blossoms (layered airy cloud pads)
        (-0.58, -0.26, 0.56, 0.21, 0.18, 0.13),
        (-0.42, -0.19, 0.59, 0.20, 0.17, 0.13),
        (-0.70, -0.31, 0.52, 0.14, 0.13, 0.095),
        (-0.50, -0.35, 0.52, 0.15, 0.14, 0.10),
        (-0.63, -0.16, 0.60, 0.14, 0.13, 0.10),
        # Upper crown dome
        (-0.19, 0.00, 0.93, 0.23, 0.20, 0.14),
        (-0.37, 0.13, 0.84, 0.22, 0.19, 0.14),
        (-0.02, 0.18, 0.83, 0.21, 0.18, 0.14),
        (-0.27, -0.12, 0.79, 0.23, 0.19, 0.14),
        (-0.08, -0.05, 0.87, 0.18, 0.16, 0.12),
        # Right sunlit bough
        (0.22, -0.05, 0.67, 0.22, 0.19, 0.14),
        (0.38, -0.01, 0.65, 0.18, 0.16, 0.12),
        (0.08, -0.13, 0.65, 0.19, 0.17, 0.13),
        (0.29, 0.12, 0.69, 0.17, 0.15, 0.12),
        (0.46, -0.09, 0.59, 0.13, 0.12, 0.09),
        # Back-right crown
        (0.12, 0.30, 0.76, 0.21, 0.18, 0.14),
        (-0.11, 0.28, 0.77, 0.19, 0.17, 0.13),
        (-0.48, 0.22, 0.78, 0.16, 0.14, 0.11),
        # Front drooping blossoms
        (-0.12, -0.38, 0.63, 0.19, 0.17, 0.13),
        (-0.26, -0.32, 0.66, 0.17, 0.15, 0.12),
        (0.06, -0.34, 0.60, 0.15, 0.14, 0.11),
        # Soft outer petal puffs
        (-0.33, -0.04, 0.94, 0.15, 0.14, 0.10),
        (0.02, 0.03, 0.95, 0.15, 0.14, 0.10),
        (-0.56, -0.11, 0.65, 0.15, 0.13, 0.10),
        (0.24, -0.22, 0.61, 0.14, 0.13, 0.10),
        (-0.22, 0.20, 0.88, 0.15, 0.14, 0.11),
    ]

    for idx, (dx, dy, dz, rx, ry, rz) in enumerate(canopy_clusters):
        center = O + Vector((dx, dy, dz))
        ret = bmesh.ops.create_icosphere(bm_blossom, subdivisions=2, radius=1.0)
        ph = idx * 1.37
        for v in ret["verts"]:
            p = v.co
            puff = (
                1.0
                + 0.15 * math.sin(p.x * 4.5 + ph) * math.cos(p.y * 4.5 - ph)
                + 0.08 * math.sin(p.z * 6.0 + ph)
            )
            # Slightly flatter cloud pad bottoms
            zf = rz * (0.78 if p.z < 0 else 1.0)
            v.co = Vector((
                center.x + p.x * rx * puff,
                center.y + p.y * ry * puff,
                center.z + p.z * zf * puff,
            ))

    # Scattered fallen sakura petals on the turquoise pond & mossy meadow + drifting petals
    petal_spots = [
        (0.42, -0.22, 0.041), (0.56, -0.30, 0.041), (0.28, -0.14, 0.041), (0.12, -0.34, 0.041),
        (0.48, -0.44, 0.041), (0.04, -0.24, 0.041), (0.64, -0.18, 0.041), (0.34, -0.52, 0.041),
        (-0.14, -0.40, 0.041), (0.22, -0.58, 0.041), (0.68, -0.36, 0.041),
        (0.82, 0.04, None), (0.98, 0.10, None), (0.72, 0.30, None), (0.94, 0.38, None),
        (0.58, 0.28, None), (1.04, -0.10, None), (0.50, 0.42, None), (0.06, -0.70, None),
        (0.62, -0.68, None), (-0.32, -0.64, None), (-0.18, -0.56, None),
        # Gentle mid-air drifting petals
        (0.40, -0.18, 0.36), (0.20, -0.32, 0.27), (0.62, -0.22, 0.42), (-0.02, -0.26, 0.34),
    ]
    for px, py, pz_override in petal_spots:
        pz = pz_override if pz_override is not None else meadow_height(px, py) + 0.012
        rot = rng.uniform(0.0, math.pi * 2.0)
        ca, sa = math.cos(rot), math.sin(rot)
        r_len = rng.uniform(0.024, 0.036)
        r_wid = r_len * 0.65
        pts = [
            Vector((0.0, -r_len, 0.0)),
            Vector((r_wid, 0.0, 0.005)),
            Vector((0.0, r_len, 0.002)),
            Vector((-r_wid, 0.0, 0.005)),
        ]
        verts = []
        for q in pts:
            verts.append(bm_blossom.verts.new((px + q.x * ca - q.y * sa, py + q.x * sa + q.y * ca, pz + q.z)))
        bm_blossom.faces.new(verts)

    def blossom_color(co, nrm):
        # Rich romantic sakura palette that stays unmistakably pastel-pink under AgX golden dawn light
        deep_rose = (0.66, 0.17, 0.34)
        sakura_pink = (0.95, 0.44, 0.59)
        warm_blush = (1.00, 0.78, 0.85)
        light_dir = Vector((-0.55, -0.40, 0.73)).normalized()
        ndotl = clamp(nrm.dot(light_dir) * 0.55 + 0.45)
        h_boost = clamp((co.z - 0.48) / 0.58)
        t = clamp(ndotl * 0.62 + h_boost * 0.38)
        if t < 0.52:
            return lerp_color(deep_rose, sakura_pink, t / 0.52)
        return lerp_color(sakura_pink, warm_blush, (t - 0.52) / 0.48)

    mat_blossom = make_vcol_material(
        "Mat_SakuraBlossoms",
        roughness=0.66,
        metallic=0.0,
        subsurface=0.16,
    )
    finalize_bmesh("Sakura_Blossoms", bm_blossom, blossom_color, mat_blossom, smooth=True)


def add_box_to_bmesh(bm: bmesh.types.BMesh, center, size, rot_z: float = 0.0, rot_y: float = 0.0):
    """Add a positioned & rotated box primitive directly into bm."""
    mat = (
        Matrix.Translation(Vector(center))
        @ Matrix.Rotation(rot_z, 4, "Z")
        @ Matrix.Rotation(rot_y, 4, "Y")
        @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    )
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)


def build_torii_gate():
    """Build a classic Myojin-style deep vermilion Japanese Torii gate beside the pond."""
    gx, gy = -0.54, -0.60
    gz = meadow_height(gx, gy) - 0.01
    yaw = math.radians(26.0)

    bm = bmesh.new()
    half_span = 0.195
    pillar_h = 0.48
    pillar_r = 0.029

    for side in (-1.0, 1.0):
        p_bot = Vector((side * (half_span + 0.016), 0.0, 0.02))
        p_top = Vector((side * half_span, 0.0, pillar_h))
        add_curved_tube(bm, [p_bot, (p_bot + p_top) * 0.5, p_top], [pillar_r * 1.06, pillar_r, pillar_r * 0.94], segs=12)
        # Dark basalt stone base (kamebara)
        add_curved_tube(
            bm,
            [Vector((side * (half_span + 0.016), 0.0, -0.02)), Vector((side * (half_span + 0.016), 0.0, 0.078))],
            [pillar_r * 1.50, pillar_r * 1.34],
            segs=10,
        )

    # Lower horizontal tie beam (nuki)
    add_box_to_bmesh(bm, (0.0, 0.0, 0.372), (0.56, 0.034, 0.038))
    # Central strut (gakuzuka) + lacquered nameplate
    add_box_to_bmesh(bm, (0.0, 0.0, 0.432), (0.044, 0.028, 0.095))
    add_box_to_bmesh(bm, (0.0, -0.017, 0.432), (0.058, 0.014, 0.084))

    # Upward-curving upper lintel (shimaki vermilion + kasagi charcoal roof cap)
    n_seg = 16
    span_top = 0.36
    for is_cap in (False, True):
        z_off = 0.514 if is_cap else 0.484
        w_y = 0.062 if is_cap else 0.046
        h_z = 0.028 if is_cap else 0.028
        span = span_top * (1.07 if is_cap else 0.96)
        rings = []
        for i in range(n_seg + 1):
            u = (i / n_seg) * 2.0 - 1.0
            x = u * span
            curve_z = 0.050 * (abs(u) ** 2.5)
            flare_z = 1.0 + 0.34 * (abs(u) ** 2.1)
            hz = h_z * flare_z * 0.5
            wy = w_y * (1.0 + 0.14 * abs(u)) * 0.5
            zc = z_off + curve_z
            r_verts = [
                bm.verts.new((x, -wy, zc - hz)),
                bm.verts.new((x, wy, zc - hz)),
                bm.verts.new((x, wy, zc + hz)),
                bm.verts.new((x, -wy, zc + hz)),
            ]
            rings.append(r_verts)
        for i in range(n_seg):
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][kn], rings[i][kn]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])

    world_mat = Matrix.Translation(Vector((gx, gy, gz))) @ Matrix.Rotation(yaw, 4, "Z")
    inv_mat = world_mat.inverted()
    bmesh.ops.transform(bm, matrix=world_mat, verts=bm.verts)

    def torii_color(co, nrm):
        loc = inv_mat @ co
        vermilion = (0.72, 0.075, 0.045)
        vermilion_lit = (0.86, 0.13, 0.065)
        charcoal_roof = (0.08, 0.09, 0.12)
        stone_base = (0.12, 0.13, 0.15)
        gold_plaque = (0.86, 0.66, 0.24)

        if loc.z < 0.082:
            return stone_base
        u = abs(loc.x) / (span_top * 1.07)
        cap_curve = 0.498 + 0.050 * (min(u, 1.1) ** 2.5)
        if loc.z > cap_curve:
            return charcoal_roof
        if abs(loc.x) < 0.032 and loc.y < -0.011 and 0.388 < loc.z < 0.475:
            if abs(loc.x) < 0.016 and 0.404 < loc.z < 0.458:
                return gold_plaque
            return charcoal_roof
        return lerp_color(vermilion, vermilion_lit, clamp(0.35 + 0.50 * nrm.z))

    mat_torii = make_vcol_material("Mat_ToriiVermilion", roughness=0.38, metallic=0.05, coat=0.30)
    finalize_bmesh("Torii_Gate", bm, torii_color, mat_torii, smooth=False)


def build_mini_pines_and_stone_lantern():
    """Add miniature pine trees near Fuji's base and a warm Japanese stone lantern by the pond."""
    bm_pine = bmesh.new()
    pine_specs = [
        (-1.12, 0.18, 0.32, 0.145),
        (-0.98, 0.56, 0.28, 0.125),
        (-0.14, 0.92, 0.28, 0.13),
        (0.18, 0.78, 0.24, 0.11),
        (-1.18, -0.18, 0.24, 0.115),
        (0.42, 0.66, 0.22, 0.10),
    ]
    pine_bases = []
    for px, py, h, rad in pine_specs:
        pz = meadow_height(px, py) - 0.01
        pine_bases.append((px, py, pz, h))
        add_curved_tube(bm_pine, [Vector((px, py, pz)), Vector((px, py, pz + h * 0.42))], [rad * 0.18, rad * 0.11], segs=6)
        for tier in range(3):
            tz0 = pz + h * (0.24 + tier * 0.24)
            tz1 = tz0 + h * (0.42 - tier * 0.06)
            tr = rad * (1.0 - tier * 0.24)
            segs = 9
            ring = []
            for s in range(segs):
                a = (2.0 * math.pi * s) / segs + tier * 0.5
                r_j = tr * (1.0 + 0.10 * math.sin(s * 3.0 + tier))
                ring.append(bm_pine.verts.new((px + r_j * math.cos(a), py + r_j * math.sin(a), tz0)))
            tip = bm_pine.verts.new((px, py, tz1))
            bot = bm_pine.verts.new((px, py, tz0 + 0.01))
            for s in range(segs):
                sn = (s + 1) % segs
                bm_pine.faces.new((ring[s], ring[sn], tip))
                bm_pine.faces.new((ring[sn], ring[s], bot))

    def pine_color(co, nrm):
        deep_pine = (0.06, 0.19, 0.11)
        sun_pine = (0.15, 0.34, 0.16)
        trunk_col = (0.18, 0.11, 0.08)
        for px, py, pz, h in pine_bases:
            if math.hypot(co.x - px, co.y - py) < 0.032 and co.z < pz + h * 0.25:
                return trunk_col
        return lerp_color(deep_pine, sun_pine, clamp(0.35 + 0.55 * nrm.z))

    mat_pine = make_vcol_material("Mat_JapanesePines", roughness=0.82, metallic=0.0)
    finalize_bmesh("Sanctuary_Pines", bm_pine, pine_color, mat_pine, smooth=False)

    # Mossy Japanese stone lantern (Toro) on the front-right pond shore
    lx, ly = 0.88, -0.52
    lz = meadow_height(lx, ly) - 0.005
    bm_toro = bmesh.new()
    add_curved_tube(
        bm_toro,
        [
            Vector((lx, ly, lz)),
            Vector((lx, ly, lz + 0.036)),
            Vector((lx, ly, lz + 0.048)),
            Vector((lx, ly, lz + 0.150)),
            Vector((lx, ly, lz + 0.170)),
        ],
        [0.060, 0.052, 0.026, 0.023, 0.058],
        segs=6,
    )
    add_curved_tube(
        bm_toro,
        [
            Vector((lx, ly, lz + 0.232)),
            Vector((lx, ly, lz + 0.252)),
            Vector((lx, ly, lz + 0.298)),
            Vector((lx, ly, lz + 0.320)),
        ],
        [0.092, 0.074, 0.024, 0.011],
        segs=6,
    )

    def toro_color(co, nrm):
        stone = (0.36, 0.35, 0.34)
        moss = (0.15, 0.31, 0.14)
        return lerp_color(stone, moss, clamp((nrm.z - 0.45) * 1.2))

    mat_toro = make_vcol_material("Mat_StoneToro", roughness=0.86, metallic=0.0)
    finalize_bmesh("Pond_StoneLantern", bm_toro, toro_color, mat_toro, smooth=False)

    # Warm candlelight core inside the stone lantern
    bm_glow = bmesh.new()
    add_curved_tube(
        bm_glow,
        [Vector((lx, ly, lz + 0.170)), Vector((lx, ly, lz + 0.234))],
        [0.036, 0.036],
        segs=6,
    )
    mat_candle = common.make_material(
        "Mat_ToroCandle",
        base_color=(1.0, 0.78, 0.32, 1.0),
        roughness=0.25,
        emission_color=(1.0, 0.65, 0.20, 1.0),
        emission_strength=2.2,
    )
    finalize_bmesh("Pond_StoneLanternGlow", bm_glow, lambda c, n: (1.0, 0.78, 0.32, 1.0), mat_candle, smooth=True)


def build_dawn_clouds():
    """Sculpt 3 soft stylized golden-dawn cloud wisps drifting gently around the island flanks."""
    bm = bmesh.new()
    cloud_groups = [
        [
            (-1.68, 0.32, -0.44, 0.28, 0.18, 0.10),
            (-1.46, 0.38, -0.40, 0.21, 0.15, 0.09),
            (-1.86, 0.27, -0.47, 0.17, 0.13, 0.08),
        ],
        [
            (1.56, -0.50, -0.52, 0.26, 0.16, 0.095),
            (1.34, -0.44, -0.48, 0.20, 0.14, 0.085),
            (1.74, -0.54, -0.55, 0.16, 0.12, 0.075),
        ],
        [
            (-1.04, 1.24, 0.44, 0.26, 0.14, 0.075),
            (-0.80, 1.30, 0.48, 0.20, 0.13, 0.070),
            (-1.24, 1.18, 0.41, 0.16, 0.11, 0.060),
        ],
    ]
    for grp in cloud_groups:
        for cx, cy, cz, rx, ry, rz in grp:
            ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
            for v in ret["verts"]:
                p = v.co
                zf = rz * (0.60 if p.z < 0 else 1.0)
                v.co = Vector((cx + p.x * rx, cy + p.y * ry, cz + p.z * zf))

    def cloud_color(co, nrm):
        cream_gold = (1.0, 0.90, 0.80)
        rose_under = (0.76, 0.56, 0.64)
        return lerp_color(rose_under, cream_gold, clamp(0.42 + 0.58 * nrm.z))

    mat_cloud = make_vcol_material("Mat_DawnClouds", roughness=0.94, metallic=0.0)
    finalize_bmesh("Sanctuary_Clouds", bm, cloud_color, mat_cloud, smooth=True)


def build_waypoint_lanterns():
    """Build 4 delicate floating Japanese paper-lantern waypoints with EXACT Node_* names."""
    # Positioned gracefully around the perimeter so Fuji, Torii, Pond, and Sakura stay 100% unobstructed.
    lantern_specs = [
        # (name, world_pos, paper_tint, glow_color, emission_strength)
        ("Node_Research", (-1.62, -0.18, 0.64), (0.28, 0.86, 0.96), (0.14, 0.72, 0.86, 1.0), 0.78),
        ("Node_Projects", (1.66, -0.08, 0.60), (0.34, 0.90, 0.64), (0.18, 0.76, 0.48, 1.0), 0.78),
        ("Node_PaperClub", (0.18, 1.32, 0.92), (0.98, 0.48, 0.66), (0.94, 0.30, 0.52, 1.0), 0.82),
        ("Node_Consulting", (1.32, -1.24, 0.24), (1.00, 0.80, 0.34), (0.98, 0.66, 0.18, 1.0), 0.88),
    ]

    for name, loc, paper_rgb, glow_rgba, em_str in lantern_specs:
        bm = bmesh.new()
        seg_u = 20
        seg_v = 14
        h_half = 0.135
        r_max = 0.098

        rings = []
        for iv in range(seg_v + 1):
            t = iv / seg_v
            z = lerp(-h_half, h_half, t)
            if t < 0.14 or t > 0.86:
                rad = r_max * 0.56
            else:
                tm = (t - 0.14) / 0.72
                rad = r_max * (0.58 + 0.42 * (math.sin(math.pi * tm) ** 0.70))
                # Distinct horizontal bamboo rib rings
                rad *= 1.0 + 0.045 * math.sin(tm * math.pi * 6.0)
            ring = []
            for iu in range(seg_u):
                ang = (2.0 * math.pi * iu) / seg_u
                pleat = 1.0 + 0.025 * math.cos(ang * 10.0) if 0.14 <= t <= 0.86 else 1.0
                ring.append(bm.verts.new((rad * pleat * math.cos(ang), rad * pleat * math.sin(ang), z)))
            rings.append(ring)

        bot_v = bm.verts.new((0.0, 0.0, -h_half - 0.015))
        top_v = bm.verts.new((0.0, 0.0, h_half + 0.022))

        for iu in range(seg_u):
            iun = (iu + 1) % seg_u
            bm.faces.new((bot_v, rings[0][iun], rings[0][iu]))
            bm.faces.new((rings[-1][iu], rings[-1][iun], top_v))
        for iv in range(seg_v):
            for iu in range(seg_u):
                iun = (iu + 1) % seg_u
                bm.faces.new((rings[iv][iu], rings[iv][iun], rings[iv + 1][iun], rings[iv + 1][iu]))

        def make_lantern_color(p_rgb):
            def _fn(co, nrm):
                if abs(co.z) > h_half * 0.70:
                    return (0.10, 0.07, 0.07, 1.0)
                warm_core = (1.0, 0.96, 0.86)
                mid = clamp(1.0 - abs(co.z) / (h_half * 0.76))
                return lerp_color(p_rgb, warm_core, mid * 0.35)
            return _fn

        mat = make_vcol_material(
            f"Mat_{name}",
            roughness=0.32,
            metallic=0.02,
            emission_color=glow_rgba,
            emission_strength=em_str,
        )
        finalize_bmesh(name, bm, make_lantern_color(paper_rgb), mat, smooth=True, location=loc)


def setup_golden_dawn_world(scene):
    """Set up a smooth, atmospheric golden-dawn gradient sky without hard horizon seams."""
    world = bpy.data.worlds.new("SanctuaryDawnWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    map_r = nt.nodes.new("ShaderNodeMapRange")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")

    # Smooth continuous vertical sky gradient + subtle warm golden sunrise glow behind Mount Fuji
    map_r.interpolation_type = "SMOOTHSTEP"
    map_r.inputs["From Min"].default_value = -0.52
    map_r.inputs["From Max"].default_value = 0.40
    map_r.inputs["To Min"].default_value = 0.0
    map_r.inputs["To Max"].default_value = 1.0

    ramp.color_ramp.interpolation = "B_SPLINE"
    elems = ramp.color_ramp.elements
    elems[0].position = 0.00
    elems[0].color = (0.055, 0.080, 0.175, 1.0)  # serene deep twilight blue below island
    elems[1].position = 1.00
    elems[1].color = (0.12, 0.20, 0.38, 1.0)     # tranquil dawn-blue upper sky

    e1 = ramp.color_ramp.elements.new(0.28)
    e1.color = (0.20, 0.19, 0.34, 1.0)           # soft dusk lavender-indigo
    e2 = ramp.color_ramp.elements.new(0.50)
    e2.color = (0.84, 0.48, 0.44, 1.0)           # warm sakura-apricot horizon
    e3 = ramp.color_ramp.elements.new(0.66)
    e3.color = (1.00, 0.72, 0.50, 1.0)           # luminous golden dawn band behind Fuji
    e4 = ramp.color_ramp.elements.new(0.84)
    e4.color = (0.44, 0.43, 0.60, 1.0)           # soft periwinkle transition

    bg.inputs["Strength"].default_value = 0.72

    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def setup_golden_dawn_lighting():
    """Add directional golden-hour sunlight, cool sky-blue fill, and delicate sakura-pink rim light."""
    # Warm golden dawn directional Sun from low left-front casting crisp painterly shadows
    sun_data = bpy.data.lights.new(name="GoldenDawnSun", type="SUN")
    sun_data.energy = 2.85
    sun_data.color = (1.0, 0.78, 0.50)
    sun_data.angle = math.radians(2.8)
    sun_obj = bpy.data.objects.new(name="GoldenDawnSun", object_data=sun_data)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.location = (-5.0, -2.2, 2.2)
    common.aim_at(sun_obj, (0.0, 0.0, 0.05))

    # Warm golden key bounce from left
    common.add_area_light(
        "DawnKey",
        (-4.8, -3.4, 2.2),
        target=(0.0, 0.0, 0.15),
        energy=95.0,
        size=3.0,
        color=(1.0, 0.80, 0.55),
    )
    # Soft sky-blue hemisphere fill from opposite upper side (restrained so shadows stay rich)
    common.add_area_light(
        "SkyFill",
        (4.2, -1.6, 3.6),
        target=(0.0, 0.0, 0.0),
        energy=42.0,
        size=4.8,
        color=(0.64, 0.80, 1.0),
    )
    # Gentle sakura-pink rim light from behind-right to outline snow peak & cherry blossoms
    common.add_area_light(
        "SakuraRim",
        (3.4, 4.0, 1.8),
        target=(0.0, 0.0, 0.20),
        energy=72.0,
        size=3.0,
        color=(1.0, 0.62, 0.75),
    )
    # Subtle warm under-fill so layered floating cliff facets gleam gently
    common.add_area_light(
        "CliffBounce",
        (0.0, -3.4, -2.8),
        target=(0.0, 0.0, -0.55),
        energy=28.0,
        size=3.5,
        color=(0.90, 0.68, 0.56),
    )


def main():
    scene = common.reset_scene()
    common.configure_render(scene, 1200, 750, frames=1, fps=30, samples=52, engine="CYCLES")
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    setup_golden_dawn_world(scene)

    build_island_base()
    build_mount_fuji()
    build_pond_and_stones()
    build_sakura_tree()
    build_torii_gate()
    build_mini_pines_and_stone_lantern()
    build_dawn_clouds()
    build_waypoint_lanterns()

    # Export clean GLB (< 1.5 MB) with only meshes & materials
    GLB_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=str(GLB_PATH),
        export_format="GLB",
        use_selection=True,
        export_materials="EXPORT",
        export_lights=False,
        export_cameras=False,
        export_apply=True,
    )
    glb_kb = GLB_PATH.stat().st_size / 1024.0
    print(f"[sanctuary-glb] Exported {GLB_PATH} ({glb_kb:.1f} KB)")

    # Golden dawn lighting & balanced full-island hero camera
    setup_golden_dawn_lighting()
    common.add_camera(
        "PosterCam",
        location=(0.15, -5.85, 2.02),
        target=(0.0, 0.0, -0.06),
        lens=44.0,
        use_dof=False,
    )

    POSTER_PATH.parent.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 92
    scene.render.filepath = str(POSTER_PATH)
    bpy.ops.render.render(write_still=True)
    print(f"[sanctuary-glb] Rendered poster {POSTER_PATH}")


if __name__ == "__main__":
    main()
