"""
K06_西司声署至西兵营下沉阶廊 — AAA 1-to-1 Production Build & Render (v53.0)
Bespoke 1-to-1 geometry matching concept art:
- Broad wet mossy weathered stone staircase descending from West Acoustic Office into sunken West Barracks
- Sloping carved Qin cloud-scroll relief stone parapets with square newel posts on both flanks
- Hero blazing bronze wall torch sconce on foreground-left wall + recessed stone shield/weapon niche on left landing
- Intersecting stone barrel/groin-vault archway supported by massive central square pier opening onto right-center vista
- Vast misty cyan pillared subterranean West Barracks hall below with wooden armor tables, weapon racks,
  clustered Qin terracotta jars, far bookshelves, glowing floor brazier & overhead cyan skylight god-ray!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K06", samples=112, exposure=0.08)

m_stone   = make_stone_mat("K06_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.34)
m_relief  = make_stone_mat("K06_Relief", "old_stone_wall", scale=0.45, val=0.20, tint=(0.34, 0.54, 0.62), relief_name="qin_relief_height.png", relief_str=0.72)
m_floor   = make_wet_floor_mat("K06_WetFloor", moss=0.52, puddle_rough=0.036, val=0.15)
m_rubble  = make_stone_mat("K06_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.52))
m_wood    = make_scroll_wood_mat("K06_BarrackWood", color=(0.14, 0.09, 0.045), rough=0.78)
m_clay    = make_scroll_wood_mat("K06_QinClay", color=(0.18, 0.09, 0.055), rough=0.82)
m_copper  = make_metal_mat("K06_BronzeShield", "green_metal_rust", scale=0.80, val=0.46, tint=(0.24, 0.70, 0.60), metal=0.68)
m_iron    = make_metal_mat("K06_Iron", "rust_coarse_01", scale=1.3, val=0.16, tint=(0.50, 0.38, 0.26), metal=0.84)
m_ember   = make_ember_mat("K06_Ember", strength=4.8)
m_sky     = make_sky_mat("K06_Sky", color=(0.58, 0.90, 1.0), strength=24.0)
m_smoke   = make_vol_mat("K06_Smoke", color=(0.56, 0.60, 0.64), density=0.085, scale=2.4)
m_mist    = make_vol_mat("K06_BarracksMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.60)

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_fl = bmesh.new()
bm_wood = bmesh.new(); bm_clay = bmesh.new(); bm_cop = bmesh.new()
bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. FOREGROUND DESCENDING STONE STAIRWAY (Y = -4.5 .. 6.5, Z = 3.0 -> 0.5) + LANDING (Y = 6.5 .. 11.0, Z = 0.5)
ST_W = 3.4
add_stone_stairs(bm_fl, -ST_W, ST_W, -4.5, 6.5, 3.0, 0.5, n_steps=12, seed=601)
add_bevel_box(bm_fl, (0.0, 8.8, 0.25), (8.2, 5.0, 0.45), bevel=0.02)
add_flagstones(bm_fl, -ST_W - 0.2, ST_W + 0.2, 6.5, 11.2, z=0.5, seed=602)
# Secondary short step down into lower barracks hall at Z = -1.2m
add_stone_stairs(bm_fl, -0.5, 5.2, 10.6, 13.8, 0.5, -1.2, n_steps=6, seed=603)
add_bevel_box(bm_fl, (4.5, 22.0, -1.45), (24.0, 24.0, 0.45), bevel=0.0)
add_flagstones(bm_fl, -4.5, 14.0, 13.5, 30.0, z=-1.2, seed=604)

# Sloping Carved Qin Relief Parapets & Rough Masonry Side Walls along Descending Stairway
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(ST_W + 1.45), 1.5, 3.8), (1.2, 14.5, 10.0), bevel=0.02)
    for si in range(5):
        ya = -4.2 + si * 2.15; yb = ya + 2.02
        za = 2.95 - si * 0.48; zb = za - 0.46
        zm = 0.5*(za + zb) + 0.55
        pitch = math.atan2(zb - za, yb - ya)
        add_bevel_box(bm_rel, (sx*(ST_W + 0.25), 0.5*(ya+yb), zm), (0.44, 2.10, 1.12), rot_euler=(pitch, 0, 0), bevel=0.025)
        add_bevel_box(bm_arch, (sx*(ST_W + 0.25), 0.5*(ya+yb), zm + 0.58), (0.54, 2.15, 0.15), rot_euler=(pitch, 0, 0), bevel=0.02)
        if si in (1, 4):
            add_bevel_box(bm_rel, (sx*(ST_W + 0.25), yb, zb + 0.65), (0.60, 0.60, 1.42), bevel=0.025)

# REAL 3D VOUSSOIR DESCENDING BARREL VAULT + 3D CYCLOPEAN ASHLAR STAIR WALLS (Y = -5.5 .. 9.5)
RX_V = ST_W + 1.25; RZ_V = 3.85
add_voussoir_vault(bm_arch, RX_V, RZ_V, 5.4, -5.5, 9.5, n_ring=20, course_y=1.15, seed=610, z_slope=-1.6)
for sx in (-1, 1):
    add_ashlar_wall(bm_arch, sx*(ST_W + 0.95), -sx, -5.5, 9.5, 0.5, 5.6, course_h=0.58, block_l=1.12, depth=0.38, seed=620+sx)
add_bevel_box(bm_arch, (0.0, -5.8, 5.5), (12.0, 1.0, 12.0), bevel=0.0)

# 2. MIDGROUND INTERSECTING ARCH JUNCTION + LEFT LANDING SHIELD NICHE!
# Left solid back wall of landing (X = -4.8..0.0, Y = 11.4) with carved recessed weapon niche!
add_bevel_box(bm_arch, (-2.6, 11.8, 3.8), (5.6, 1.0, 8.0), bevel=0.02)
# Carved stone niche surround on left landing wall
add_bevel_box(bm_rel, (-2.2, 11.2, 3.25), (2.6, 0.42, 0.36), bevel=0.02)
add_bevel_box(bm_rel, (-2.2, 11.2, 0.72), (2.6, 0.48, 0.32), bevel=0.02)
for dx in (-1.15, 1.15):
    add_bevel_box(bm_rel, (-2.2 + dx, 11.2, 1.98), (0.36, 0.42, 2.35), bevel=0.02)
# Leaning ancient Qin shields & vertical halberd polearms inside left niche!
for dx in (-0.42, 0.38):
    add_bevel_box(bm_cop, (-2.2 + dx, 11.08, 1.72), (0.58, 0.10, 1.38), rot_euler=(0.14, 0, 0.08*dx), bevel=0.03)
add_cyl_between(bm_iron, (-2.85, 10.95, 0.85), (-2.65, 11.15, 2.95), 0.028, 0.025, 8)

# Central Square Junction Pier at (0.0, 11.2) + Grand Open Right Archway framing the West Barracks!
add_bevel_box(bm_arch, (-0.15, 11.2, 2.5), (1.15, 1.15, 5.8), bevel=0.035)
add_bevel_box(bm_rel,  (-0.15, 11.2, 5.1), (1.38, 1.38, 0.45), bevel=0.03)
# Heavy semicircular arch spanning from central pier (X=-0.15) to right pier (X=+5.4) into West Barracks!
for k in range(18):
    a0 = math.pi*k/18; a1 = math.pi*(k+1)/18
    xc = 2.65; ar = 2.85; sz = 3.85
    add_cyl_between(bm_rel, (xc+ar*math.cos(a0), 11.2, sz+ar*math.sin(a0)),
                    (xc+ar*math.cos(a1), 11.2, sz+ar*math.sin(a1)), 0.34, 0.34, 10, cap=False)
# Diagonal secondary arch & spandrel wall above the arch
add_bevel_box(bm_arch, (2.65, 11.3, 7.6), (6.4, 1.1, 2.2), bevel=0.02)
add_bevel_box(bm_arch, (5.5, 11.2, 2.5), (1.2, 1.2, 6.2), bevel=0.03)
# Low stone parapet railing guarding the drop on the left landing edge!
add_bevel_box(bm_rel, (1.4, 11.6, 0.65), (2.2, 0.36, 0.95), rot_euler=(0, 0, -0.35), bevel=0.02)

# 3. VAST MISTY PILLARED WEST BARRACKS HALL VISIBLE THROUGH THE ARCH! (Y = 12.0 .. 31.0, Z = -1.2)
# Vaulted barracks ceiling with bright cyan skylight shaft at (3.8, 18.5, 8.2)
add_bevel_box(bm_arch, (4.5, 31.0, 3.8), (22.0, 1.0, 11.0), bevel=0.0)
add_bevel_box(bm_arch, (-5.5, 21.5, 3.8), (1.0, 20.0, 11.0), bevel=0.0)
add_bevel_box(bm_arch, (14.5, 21.5, 3.8), (1.0, 20.0, 11.0), bevel=0.0)
# Ceiling slabs framing skylight opening (X = 2.0..5.8, Y = 16.5..20.5)
add_bevel_box(bm_arch, (-1.8, 21.5, 8.2), (7.6, 20.0, 0.8), bevel=0.0)
add_bevel_box(bm_arch, (10.2, 21.5, 8.2), (8.8, 20.0, 0.8), bevel=0.0)
add_bevel_box(bm_arch, (3.9, 13.8, 8.2), (4.2, 5.4, 0.8), bevel=0.0)
add_bevel_box(bm_arch, (3.9, 25.8, 8.2), (4.2, 10.8, 0.8), bevel=0.0)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (3.9, 18.5, 8.9), (4.2, 4.4, 0.12), bevel=0.0)
finish_bm(bm_sky, "K06_BarracksSkylight", m_sky, auto_uv=False)

# 6 Monumental Barracks Columns + Connecting Vault Arches
for cx, cy in ((1.8, 18.2), (7.2, 18.2), (1.8, 25.2), (7.2, 25.2), (-2.8, 21.5)):
    add_bevel_box(bm_arch, (cx, cy, 3.4), (1.15, 1.15, 9.4), bevel=0.03)
    add_bevel_box(bm_rel,  (cx, cy, 4.6), (1.38, 1.38, 0.42), bevel=0.02)
for ay in (18.2, 25.2):
    for k in range(14):
        a0 = math.pi*k/14; a1 = math.pi*(k+1)/14
        add_cyl_between(bm_rel, (4.5+2.65*math.cos(a0), ay, 4.8+2.65*math.sin(a0)),
                        (4.5+2.65*math.cos(a1), ay, 4.8+2.65*math.sin(a1)), 0.28, 0.28, 8, cap=False)

# Barracks Props visible through arch: Wooden armor/weapon tables, racks, Qin jars & round bronze shields!
for tx, ty in ((0.6, 16.5), (5.0, 17.5), (4.5, 22.8), (0.5, 23.0)):
    add_bevel_box(bm_wood, (tx, ty, -0.35), (2.4, 1.35, 0.14), bevel=0.015)
    for lx in (-1.0, 1.0):
        for ly in (-0.52, 0.52):
            add_bevel_box(bm_wood, (tx+lx, ty+ly, -0.78), (0.14, 0.14, 0.84), bevel=0.01)
# Weapon rack with vertical halberds/spears + clustered terracotta Qin jars near bottom of stairs!
add_bevel_box(bm_wood, (2.3, 15.2, -0.25), (0.16, 1.65, 0.12), bevel=0.01)
for si in range(7):
    add_cyl_between(bm_iron, (2.3, 14.5 + si*0.22, -1.2), (2.3, 14.5 + si*0.22, 0.65), 0.025, 0.022, 6)
for jx, jy, jr, jh in ((5.8, 15.6, 0.24, 0.65), (6.3, 15.9, 0.20, 0.52), (5.5, 16.2, 0.26, 0.72), (6.1, 16.5, 0.22, 0.58)):
    add_cyl_between(bm_clay, (jx, jy, -1.2), (jx, jy, -1.2 + jh*0.72), jr*0.75, jr, 12)
    add_cyl_between(bm_clay, (jx, jy, -1.2 + jh*0.72), (jx, jy, -1.2 + jh), jr*0.55, jr*0.62, 12)
# Far barracks wooden bookshelves along back wall
for bx in (-1.5, 3.8, 8.5):
    for sz in (-0.2, 0.9, 2.0, 3.1):
        add_bevel_box(bm_wood, (bx, 30.2, sz), (3.6, 0.65, 0.12), bevel=0.01)

# 4. HERO TORCH SCONCES, BARRACKS BRAZIER & FOREGROUND RUBBLE
add_wall_sconce(bm_iron, bm_emb, bm_flm, (-ST_W - 0.18, 4.2, 3.15), wall_dir=(1, 0, 0), scale=1.12, light_power=920.0, m_smoke=m_smoke, idx=1)
add_wall_sconce(bm_iron, bm_emb, bm_flm, ( 0.45, 10.6, 2.55), wall_dir=(0, -1, 0), scale=0.82, light_power=420.0, idx=2)
add_brazier(bm_iron, bm_emb, bm_flm, (3.2, 16.2, -1.2), scale=0.92, light_power=680.0, m_smoke=None, idx=3)

bm_rub = bmesh.new()
add_rubble(bm_rub, -2.5, 1.5, 1.0, 1.4, count=14, z=1.75, seed=61)
add_rubble(bm_rub, -0.8, 9.2, 1.3, 1.1, count=16, z=0.50, seed=62)
finish_bm(bm_rub, "K06_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K06_Architecture", m_stone, uv_scale=0.30)
finish_bm(bm_rel,  "K06_CarvedReliefs", m_relief, uv_scale=0.42)
finish_bm(bm_fl,   "K06_StairsAndFloor", m_floor, uv_scale=0.36)
finish_bm(bm_wood, "K06_BarrackWood", m_wood, uv_scale=0.90)
finish_bm(bm_clay, "K06_QinJars", m_clay, smooth=True, uv_scale=1.0)
finish_bm(bm_cop,  "K06_BronzeShields", m_copper, smooth=False, uv_scale=0.80)
finish_bm(bm_iron, "K06_IronHardware", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K06_Embers", m_ember, auto_uv=False)

# 5. BARRACKS SKYLIGHT GOD-RAY & VOLUMETRIC MIST
add_spot_light("K06_BarracksSpot", (3.9, 18.5, 8.4), (3.5, 19.5, -1.2), 75000.0,
               color=(0.46, 0.90, 1.0), angle_deg=60, blend=0.68, radius=1.2)
add_area_light("K06_BarracksFill", (3.8, 19.0, 6.2), (3.5, 19.0, -1.2), 4500.0,
               color=(0.42, 0.88, 1.0), size=8.0, glossy=True)
add_area_light("K06_StairCoolBounce", (0.5, 8.5, 5.2), (0.0, 0.5, 1.5), 1800.0,
               color=(0.36, 0.82, 1.0), size=5.5, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (4.2, 19.5, 3.6), (11.5, 12.0, 9.8), bevel=0.0)
finish_bm(bm_v, "K06_BarracksMist", m_mist, auto_uv=False)

setup_camera((-0.15, -3.85, 4.85), (1.35, 17.5, 1.35), lens=15.5)
save_and_render("K06", "K06_西司声署至西兵营下沉阶廊")
