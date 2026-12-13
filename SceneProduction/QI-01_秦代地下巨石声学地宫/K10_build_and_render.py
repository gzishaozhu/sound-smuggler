"""
K10_西钟井至磐石悬磬厅静谧石廊 — AAA 1-to-1 Production Build & Render (v57.0)
Bespoke 1-to-1 geometry matching concept art:
- Heavy rusticated barrel-vaulted stone corridor with battered megalith piers & wet puddle flagstones
- Side walls feature distinctive stepped concentric recessed trapezoidal megalith acoustic wall niches
  capped by heavy bolted verdigris-copper lintel beams!
- SIGNATURE HERO (Far Gate): Massive riveted verdigris-bronze & stone double vault doors standing HALF-OPEN
  with colossal embossed bronze lock-plates & hinges
- SIGNATURE VISTA (Through Half-Open Door): Misty cyan Suspended Stone Chime Hall (H11 磐石悬磬厅) revealing
  a monumental beam suspending rows of dark vertical Qin stone chimes on iron chains!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K10", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K10_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.28)
m_pier   = make_stone_mat("K10_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.24)
m_chime  = make_stone_mat("K10_StoneChime", "rock_face_03", scale=0.65, val=0.12, tint=(0.24, 0.34, 0.38))
m_floor  = make_wet_floor_mat("K10_WetFloor", moss=0.48, puddle_rough=0.034, val=0.15)
m_copper = make_metal_mat("K10_BronzeDoor", "green_metal_rust", scale=0.55, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.64)
m_iron   = make_metal_mat("K10_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_ember  = make_ember_mat("K10_Ember", strength=4.8)
m_sky    = make_sky_mat("K10_HallSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K10_HallMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 4.6; Y0, Y_DOOR = -5.5, 16.5; Y_FAR = 34.0
Z_SPR = 3.85; RX_V = HW; RZ_V = 3.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_chm  = bmesh.new(); bm_iron = bmesh.new()
bm_emb  = bmesh.new(); bm_flm  = bmesh.new()

# 1. REAL 3D VOUSSOIR STONE BARREL VAULT CORRIDOR (Y = -5.5 .. 16.5)
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_DOOR, n_ring=20, course_y=1.18, seed=1010)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (12.0, 1.0, 10.0), bevel=0.0)

PIER_YS = [-1.8, 5.2, 11.6, 16.2]
for py in PIER_YS:
    add_voussoir_arch(bm_pier, py, RX_V - 0.24, RZ_V - 0.24, Z_SPR, depth=0.76, thick=0.52, n_stones=19, seed=1020+int(py+10))
    for sx in (-1, 1):
        for ti, (z_c, w_x) in enumerate([(0.6, 1.35), (1.7, 1.20), (2.8, 1.06), (3.7, 0.94)]):
            add_bevel_box(bm_pier, (sx*(HW - w_x*0.35), py, z_c), (w_x, 1.25 - ti*0.06, 1.05), bevel=0.03)

# 2. CONCENTRIC STEPPED TRAPEZOIDAL ACOUSTIC WALL NICHES CAPPED BY RIVETED COPPER LINTELS!
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 1.8), 5.5, 2.2), (0.6, 24.0, 5.0), bevel=0.0)
    add_bevel_box(bm_arch, (sx*(HW + 0.5), 5.5, 3.65), (1.1, 24.0, 1.1), bevel=0.02)
    for yc in (1.7, 8.4, 13.9):
        # 3 concentric stepped inward-leaning trapezoidal stone frames receding into acoustic niche!
        for lv in range(3):
            dx_in = sx * (HW - 0.05 + lv * 0.42)
            span_y = 1.65 - lv * 0.38
            h_tr = 3.25 - lv * 0.45
            add_bevel_box(bm_pier, (dx_in, yc - span_y, h_tr*0.48), (0.55, 0.42, h_tr), rot_euler=(-0.22, 0, 0), bevel=0.025)
            add_bevel_box(bm_pier, (dx_in, yc + span_y, h_tr*0.48), (0.55, 0.42, h_tr), rot_euler=( 0.22, 0, 0), bevel=0.025)
            add_bevel_box(bm_pier, (dx_in, yc, h_tr - 0.15), (0.55, span_y*2.0, 0.38), bevel=0.02)
            # Stepped stone sill at bottom of niche
            add_bevel_box(bm_pier, (dx_in, yc, 0.22 + lv*0.22), (0.55, span_y*2.2, 0.24), bevel=0.02)
        # Bolted verdigris-copper lintel beam crowning the outer trapezoidal frame!
        add_bevel_box(bm_cop, (sx*(HW - 0.25), yc, 3.20), (0.42, 3.95, 0.46), bevel=0.02)
        for ri in range(6):
            ry = yc - 1.55 + 3.1 * ri / 5.0
            add_cyl_between(bm_iron, (sx*(HW - 0.44), ry, 3.20), (sx*(HW - 0.52), ry, 3.20), 0.055, 0.048, 8)
        add_bevel_box(bm_arch, (sx*(HW + 0.45), yc - 2.45, 1.75), (0.95, 1.4, 3.6), bevel=0.02)
        add_bevel_box(bm_arch, (sx*(HW + 0.45), yc + 2.45, 1.75), (0.95, 1.4, 3.6), bevel=0.02)

# 3. MASSIVE HALF-OPEN RIVETED BRONZE-BANDED STONE VAULT DOORS AT Y_DOOR!
DW = 3.25; DH = 5.45
# Solid portal wall surrounding doorway opening
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(DW + 1.2), Y_DOOR + 0.35, 4.2), (2.5, 0.9, 8.8), bevel=0.02)
add_bevel_box(bm_arch, (0.0, Y_DOOR + 0.35, DH + 1.65), (10.0, 0.9, 3.4), bevel=0.02)
# Left Door Leaf: swung mostly open into the far hall (leaving wide bright gap on left-center!)
add_bevel_box(bm_pier, (-DW + 0.35, Y_DOOR + 0.65, DH*0.5), (0.75, 2.2, DH), rot_euler=(0, 0, -1.15), bevel=0.03)
# Right Door Leaf: CLOSED blocking the right half of portal — showing MASSIVE riveted verdigris-bronze hinges & lock clasp!
add_bevel_box(bm_pier, (1.58, Y_DOOR, DH*0.5), (3.10, 0.45, DH), bevel=0.03)
for hz in (1.1, 2.75, 4.4):
    add_bevel_box(bm_cop, (1.58, Y_DOOR - 0.24, hz), (2.95, 0.14, 0.42), bevel=0.02)
    for rx in (0.4, 1.2, 2.0, 2.7):
        add_cyl_between(bm_iron, (rx, Y_DOOR - 0.28, hz), (rx, Y_DOOR - 0.36, hz), 0.055, 0.048, 8)
# Monumental central embossed bronze lock clasp on right door edge!
add_bevel_box(bm_cop, (0.48, Y_DOOR - 0.28, 2.75), (0.85, 0.20, 1.35), bevel=0.025)
add_cyl_between(bm_cop, (0.28, Y_DOOR - 0.35, 2.75), (0.28, Y_DOOR - 0.52, 2.75), 0.26, 0.22, 16)

# 4. FAR MISTY SUSPENDED STONE CHIME HALL (H11 磐石悬磬厅) VISIBLE THROUGH HALF-OPEN DOOR!
add_bevel_box(bm_arch, (0.0, Y_FAR, 6.5), (18.0, 1.0, 16.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*9.2, 25.5, 6.5), (1.0, 19.0, 16.0), bevel=0.0)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (-0.5, 23.5, 13.5), (9.0, 10.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K10_HallSky", m_sky, auto_uv=False)

# Monumental Stone Crossbeam & Rows of Hanging Dark Qin Stone Chimes (石磬) on Iron Chains!
for row_i, (ry, bz) in enumerate([(22.5, 5.25), (27.2, 5.05)]):
    add_bevel_box(bm_pier, (-0.8, ry, bz), (8.8, 0.65, 0.65), bevel=0.03)
    for dx in (-3.6, 2.4):
        add_bevel_box(bm_pier, (-0.8 + dx, ry, bz*0.5), (0.85, 0.85, bz), bevel=0.03)
    for ci in range(6):
        cx = -2.6 + ci * 0.72
        add_chain(bm_iron, (cx, ry, bz - 0.2), (cx, ry, bz - 1.55), 0.16, 0.024)
        # Signature flared Qin stone chime slab silhouette!
        add_bevel_box(bm_chm, (cx, ry, bz - 2.35), (0.48, 0.12, 1.45), bevel=0.02)

# 5. WET MOSSY FLOOR, FAR HALL BRAZIERS & LIGHTING
add_bevel_box(bm_fl, (0.0, 12.0, -0.10), (14.0, 38.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, 28.0, z=0.0, seed=1001)
finish_bm(bm_fl, "K10_WetFlagstones", m_floor, uv_scale=0.36)

add_brazier(bm_iron, bm_emb, bm_flm, (-2.65, 20.8, 0.0), scale=0.82, light_power=520.0, idx=1)
add_brazier(bm_iron, bm_emb, bm_flm, (-1.85, 24.5, 0.0), scale=0.76, light_power=420.0, idx=2)

finish_bm(bm_arch, "K10_VaultAndHall", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K10_BatteredNichesDoor", m_pier, uv_scale=0.36)
finish_bm(bm_chm,  "K10_HangingStoneChimes", m_chime, uv_scale=0.65)
finish_bm(bm_cop,  "K10_BronzeLintelsLocks", m_copper, smooth=False, uv_scale=0.55)
finish_bm(bm_iron, "K10_ChainsRivets", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K10_Embers", m_ember, auto_uv=False)

add_spot_light("K10_ChimeHallSpot", (-0.8, 23.5, 13.0), (-0.8, 22.0, 1.0), 145000.0,
               color=(0.50, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.6)
add_area_light("K10_PortalSpill", (-0.8, 19.5, 3.8), (0.0, 2.0, 1.8), 6500.0,
               color=(0.46, 0.90, 1.0), size=6.0, glossy=True)
add_area_light("K10_CorridorCoolAmbient", (0.0, 4.5, 5.4), (0.0, 4.5, 1.2), 1450.0,
               color=(0.34, 0.76, 0.88), size=7.0)

bm_v = bmesh.new(); add_bevel_box(bm_v, (-0.5, 22.5, 5.0), (18.0, 20.0, 14.0), bevel=0.0)
finish_bm(bm_v, "K10_ChimeHallMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.75), (0.0, 22.0, 2.85), lens=15.5)
save_and_render("K10", "K10_西钟井至磐石悬磬厅静谧石廊")
