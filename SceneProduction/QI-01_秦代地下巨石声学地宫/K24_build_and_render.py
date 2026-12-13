"""
K24_L2_跨兵道单孔巨石拱桥廊 — AAA 1-to-1 Production Build & Render (v71.0)
Bespoke 1-to-1 geometry matching concept art:
- SIGNATURE HERO (Diagonal Foreground-to-Mid): Elevated single-span carved stone arch bridge sweeping
  diagonally across a colossal misty sunlit subterranean chasm!
- Bridge parapets carved with Qin cloud-scroll relief panels & riveted verdigris-copper post cap brackets,
  wet mossy beveled flagstone bridge deck
- Far end enters a monumental 3-ARCH CARVED STONE VIADUCT FACADE built into massive craggy cliff walls!
- Lower cavern chasm visible far below: misty monumental square pillars & warm distant stairs/braziers
  on BOTH left and right depths beneath dramatic diagonal cyan skylight god-rays!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K24", samples=112, exposure=0.08, bg_color=(0.014, 0.032, 0.044), bg_strength=0.45)

m_stone  = make_stone_mat("K24_Stone", "old_stone_wall", scale=0.28, val=0.17, tint=(0.30, 0.50, 0.58), moss=0.34)
m_relief = make_stone_mat("K24_Relief", "old_stone_wall", scale=0.44, val=0.20, tint=(0.32, 0.52, 0.60), relief_name="qin_relief_height.png", relief_str=0.78)
m_rock   = make_stone_mat("K24_CliffRock", "rock_face_03", scale=0.24, val=0.13, tint=(0.24, 0.38, 0.46), moss=0.28)
m_floor  = make_wet_floor_mat("K24_BridgeDeck", moss=0.50, puddle_rough=0.036, val=0.14)
m_copper = make_metal_mat("K24_BronzeCaps", "green_metal_rust", scale=0.75, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.66)
m_iron   = make_metal_mat("K24_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K24_Ember", strength=4.8)
m_mist   = make_vol_mat("K24_ChasmMist", color=(0.50, 0.86, 0.96), density=0.017, scale=0.45)

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_rock = bmesh.new()
bm_fl   = bmesh.new(); bm_cop = bmesh.new(); bm_iron = bmesh.new()
bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. ELEVATED SINGLE-SPAN CARVED QIN STONE ARCH BRIDGE (Z = 8.0m, Y = -6.0 .. 18.0, Width = 3.9m)
Z_BR = 8.0; BW = 1.95
add_bevel_box(bm_arch, (0.0, 6.0, Z_BR - 0.85), (BW*2.0 + 0.4, 24.5, 1.70), bevel=0.04)
add_flagstones(bm_fl, -BW + 0.1, BW - 0.1, -6.0, 26.0, z=Z_BR + 0.02, seed=2401)
for k in range(16):
    t0 = -1.0 + 2.0*k/16; t1 = -1.0 + 2.0*(k+1)/16
    y0 = 6.0 + t0 * 11.5; y1 = 6.0 + t1 * 11.5
    z0 = Z_BR - 1.65 - 5.2 * (t0*t0)
    add_bevel_box(bm_arch, (0.0, 0.5*(y0+y1), 0.5*(z0 + Z_BR - 1.5)), (BW*2.0 + 0.2, abs(y1-y0)+0.1, max(0.5, Z_BR-1.5-z0)), bevel=0.03)

# Carved Qin Cloud-Scroll Relief Parapet Walls + Riveted Verdigris-Copper Post Cap Clamps on BOTH sides!
for sx in (-1, 1):
    px = sx * (BW + 0.24)
    add_bevel_box(bm_rel,  (px, 6.0, Z_BR + 0.52), (0.44, 24.2, 1.05), bevel=0.025)
    add_bevel_box(bm_arch, (px, 6.0, Z_BR + 1.12), (0.58, 24.4, 0.18), bevel=0.022)
    for py in (-4.5, -1.0, 2.5, 6.0, 9.5, 13.0, 16.5):
        add_bevel_box(bm_rel, (px, py, Z_BR + 0.62), (0.60, 0.66, 1.24), bevel=0.025)
        add_bevel_box(bm_cop, (px, py, Z_BR + 1.20), (0.66, 0.72, 0.24), bevel=0.02)
        add_bevel_box(bm_cop, (px, py, Z_BR + 0.55), (0.64, 0.54, 0.96), bevel=0.015)

# 2. MONUMENTAL 3-ARCH CARVED STONE VIADUCT FACADE AT FAR END OF BRIDGE (Y = 18.2)!
VY = 18.2
for ax in (-7.2, 0.0, 7.2):
    ar = 2.65; az = Z_BR + 2.65
    for k in range(18):
        a0 = math.pi*k/18; a1 = math.pi*(k+1)/18
        add_cyl_between(bm_rel, (ax+ar*math.cos(a0), VY-0.25, az+ar*math.sin(a0)),
                        (ax+ar*math.cos(a1), VY-0.25, az+ar*math.sin(a1)), 0.34, 0.34, 8, cap=False)
    add_bevel_box(bm_rel, (ax, VY - 0.35, az + ar + 0.15), (0.85, 0.45, 0.92), bevel=0.025)
    for sx in (-1, 1):
        add_bevel_box(bm_arch, (ax + sx*(ar + 0.95), VY, 8.2), (1.85, 2.25, 17.5), bevel=0.04)
        add_bevel_box(bm_rel,  (ax + sx*(ar + 0.95), VY - 0.15, Z_BR + 2.65), (2.15, 2.45, 0.65), bevel=0.03)
    if ax != 0.0:
        add_bevel_box(bm_rel, (ax, VY - 0.15, Z_BR + 0.45), (4.8, 0.55, 1.15), bevel=0.025)
        add_bevel_box(bm_arch, (ax, VY, Z_BR - 0.55), (5.2, 2.0, 0.95), bevel=0.03)
add_bevel_box(bm_arch, (0.0, VY + 0.3, Z_BR + 7.4), (24.0, 1.8, 4.2), bevel=0.02)
add_bevel_box(bm_arch, (0.0, VY + 8.5, Z_BR + 3.5), (14.0, 1.2, 10.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*3.6, VY + 4.5, Z_BR + 3.5), (1.0, 9.0, 10.0), bevel=0.0)

# 3. COLOSSAL SUBTERRANEAN CAVERN CHASM, ANGULAR FRACTURED BASALT CLIFFS & LOWER AVENUE FLOOR (Z = 0.0)!
add_bevel_box(bm_fl, (0.0, 10.0, -0.25), (44.0, 46.0, 0.45), bevel=0.0)
rng = random.Random(2424)
# Angular fractured basalt cliff blocks & overhanging cave roof enclosing the chasm around ragged skylight fissures!
cliff_blocks = [
    (-16.5,  3.5, 10.5, 9.5, 16.5, 25.0), (-17.5, 16.5, 10.0, 9.5, 16.0, 24.0),
    ( 16.8,  8.5, 10.5, 8.2, 24.0, 25.0), (-15.0, 25.5, 10.5, 12.0, 14.0, 24.0),
    # Cavern roof rock arches framing dramatic diagonal skylight shafts (ZERO flat white rectangle!)
    (-13.5,  4.5, 21.5, 10.5, 14.0, 7.2), ( -2.2,  3.2, 21.8, 9.0, 11.0, 6.8),
    (  9.5,  9.5, 21.2, 13.5, 18.0, 7.5), (  0.5, 17.5, 21.5, 18.0, 9.5, 7.0),
]
for bi, (bx, by, bz, sx_b, sy_b, sz_b) in enumerate(cliff_blocks):
    # Layered stepped angular rock outcrops instead of smooth balloons!
    for sub in range(3):
        ret = bmesh.ops.create_icosphere(bm_rock, subdivisions=3, radius=1.0)
        ox = rng.uniform(-1.6, 1.6); oy = rng.uniform(-2.0, 2.0); oz = rng.uniform(-2.4, 2.4)
        for v in ret["verts"]:
            px, py, pz = v.co.x, v.co.y, v.co.z
            # Sharp ridged basalt fracture ledges (abs(sin) creates crisp rock facets!)
            strata = 0.16 * abs(math.sin(pz * 9.5 + px * 2.2 + bi))
            ridge  = 0.24 * abs(math.sin(px*3.8 + bx + sub) * math.cos(py*3.5 + by))
            crag   = 0.12 * math.sin(px*8.7 + pz*7.1 + sub*2.1)
            f = 0.78 + strata + ridge + crag
            v.co.x = bx + ox + px * sx_b * 0.42 * f
            v.co.y = by + oy + py * sy_b * 0.42 * f
            v.co.z = bz + oz + pz * sz_b * 0.42 * f

for lx, ly in ((-11.2, 11.5), (-7.8, 13.5)):
    add_bevel_box(bm_rel, (lx, ly, 3.8), (1.45, 1.45, 7.6), bevel=0.04)
    add_bevel_box(bm_rel, (lx, ly, 7.7), (1.75, 1.75, 0.45), bevel=0.03)
add_stone_stairs(bm_arch, -11.5, -7.8, 15.5, 18.5, 0.0, 1.6, n_steps=6, seed=2411)
add_stone_stairs(bm_arch, 4.8, 9.5, 13.5, 18.5, 0.0, 2.2, n_steps=8, seed=2412)
add_brazier(bm_iron, bm_emb, bm_flm, ( 5.2, 13.8, 0.0), scale=0.90, light_power=880.0, idx=1)
add_brazier(bm_iron, bm_emb, bm_flm, ( 8.8, 13.8, 0.0), scale=0.90, light_power=880.0, idx=2)
add_brazier(bm_iron, bm_emb, bm_flm, (-9.5, 16.5, 1.6), scale=0.85, light_power=820.0, idx=3)
add_brazier(bm_iron, bm_emb, bm_flm, (-1.4, 20.5, Z_BR), scale=0.82, light_power=540.0, idx=4)

finish_bm(bm_arch, "K24_BridgeViaduct", m_stone, uv_scale=0.28)
finish_bm(bm_rel,  "K24_QinParapetReliefs", m_relief, uv_scale=0.44)
finish_bm(bm_rock, "K24_CavernCliffs", m_rock, smooth=False, uv_scale=0.24)
finish_bm(bm_fl,   "K24_DeckAndChasmFloor", m_floor, uv_scale=0.36)
finish_bm(bm_cop,  "K24_BronzePostCaps", m_copper, smooth=False, uv_scale=0.75)
finish_bm(bm_iron, "K24_BrazierIron", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K24_Embers", m_ember, auto_uv=False)

# Dramatic diagonal icy-cyan sunbeams pouring through ragged cavern ceiling fissures!
add_spot_light("K24_ChasmSunbeam1", (-9.2,  8.5, 22.8), (-4.2, 13.5, 1.5), 420000.0,
               color=(0.50, 0.88, 1.0), angle_deg=44, blend=0.58, radius=1.5)
add_spot_light("K24_ChasmSunbeam2", ( 2.5, 11.5, 22.8), ( 0.8, 19.5, 7.5), 240000.0,
               color=(0.50, 0.88, 1.0), angle_deg=46, blend=0.62, radius=1.4)
add_spot_light("K24_ChasmSunbeam3", (-7.5,  5.5, 22.0), (-8.8, 12.0, 2.0), 220000.0,
               color=(0.48, 0.86, 1.0), angle_deg=38, blend=0.55, radius=1.2)
add_area_light("K24_BridgeSkyFill", (-4.5, 6.0, 16.0), (0.0, 8.0, Z_BR), 5500.0,
               color=(0.42, 0.82, 0.98), size=12.0)

bm_v = bmesh.new(); add_bevel_box(bm_v, (-2.5, 11.5, 10.0), (30.0, 28.0, 20.0), bevel=0.0)
finish_bm(bm_v, "K24_ChasmMist", m_mist, auto_uv=False)

# Dramatic elevated diagonal sweep: shows wet stone bridge deck top + BOTH left pillar chasm & right lower stairwell!
setup_camera((-3.15, -3.85, Z_BR + 2.95), (1.45, 18.2, Z_BR + 0.95), lens=15.0)
save_and_render("K24", "K24_L2_跨兵道单孔巨石拱桥廊")
