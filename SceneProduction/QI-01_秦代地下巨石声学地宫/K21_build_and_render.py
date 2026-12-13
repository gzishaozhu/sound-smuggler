"""
K21_窃听地窖至西石牢横向暗道 — AAA 1-to-1 Production Build & Render (v68.0)
Bespoke 1-to-1 geometry matching concept art:
- Subterranean rough-hewn damp stone barrel-vault prison corridor with wet mirror puddle flagstones
- SIGNATURE HERO (Foreground Walls): Ornate riveted filigree verdigris-bronze wall listening grilles
  (浮雕青铜听声窗格) + heavy forged-iron prisoner shackle mooring rings mounted on both walls!
- SIGNATURE HERO (Midground Bays): Arched rusted forged-iron barred prison cell doors on BOTH left & right
  glowing warmly from dim fires inside the cells, receding down toward a misty cyan subterranean cell block!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K21", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K21_Stone", "old_stone_wall", scale=0.34, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.34)
m_pier   = make_stone_mat("K21_Pier", "defense_wall", scale=0.40, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.26)
m_floor  = make_wet_floor_mat("K21_WetFloor", moss=0.48, puddle_rough=0.030, val=0.15)
m_copper = make_metal_mat("K21_BronzeGrille", "green_metal_rust", scale=0.75, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.66, relief_name="qin_relief_height.png")
m_iron   = make_metal_mat("K21_CellIron", "rust_coarse_01", scale=1.3, val=0.16, tint=(0.52, 0.36, 0.24), metal=0.86)
m_ember  = make_ember_mat("K21_Ember", strength=4.8)
m_mist   = make_vol_mat("K21_PrisonMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 3.2; Y0, Y_END = -5.5, 24.5; Z_SPR = 2.85; RX_V = HW; RZ_V = 2.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL VAULT PRISON CORRIDOR & 3D VOUSSOIR ARCH RIBS
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_END, n_ring=18, course_y=1.12, seed=2110)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 3.2), (8.5, 1.0, 7.5), bevel=0.0)
add_bevel_box(bm_arch, (0.0, Y_END + 0.5, 3.2), (9.5, 1.0, 7.5), bevel=0.0)

for ry in (2.2, 8.2, 14.2, 19.5):
    add_voussoir_arch(bm_pier, ry, RX_V - 0.20, RZ_V - 0.20, Z_SPR, depth=0.68, thick=0.46, n_stones=17, seed=2120+int(ry))
    for sx in (-1, 1):
        add_bevel_box(bm_pier, (sx*(HW - 0.25), ry, 1.5), (0.72, 0.90, 3.1), bevel=0.03)

# 2. FOREGROUND WALLS WITH FILIGREE BRONZE LISTENING GRILLES & SHACKLE RINGS + MIDGROUND BARRED PRISON CELLS!
for sx in (-1, 1):
    # Solid foreground masonry wall (Y = -5.5 .. +2.2) & far backing wall behind cells
    add_bevel_box(bm_arch, (sx*(HW + 0.5), -1.6, 1.6), (1.0, 7.8, 3.6), bevel=0.0)
    add_bevel_box(bm_arch, (sx*(HW + 2.4), 13.0, 1.8), (0.6, 22.0, 4.2), bevel=0.0)
    add_bevel_box(bm_arch, (sx*(HW + 0.5), 11.2, 1.6), (1.0, 4.2, 3.6), bevel=0.0)
    add_bevel_box(bm_arch, (sx*(HW + 0.5), 21.5, 1.6), (1.0, 6.0, 3.6), bevel=0.0)
    add_bevel_box(bm_pier, (sx*(HW - 0.14), 9.5, 0.22), (0.40, 30.0, 0.44), bevel=0.02)

    # HERO FOREGROUND FILIGREE VERDIGRIS-BRONZE ACOUSTIC LISTENING GRILLES (Y = -0.5)
    gx = sx * (HW - 0.08)
    add_bevel_box(bm_cop, (gx, -0.5, 2.05), (0.16, 1.25, 1.25), bevel=0.02)
    for bi in range(-2, 3):
        add_cyl_between(bm_iron, (gx - sx*0.08, -0.5 + bi*0.22, 1.52), (gx - sx*0.08, -0.5 + bi*0.22, 2.58), 0.03, 0.03, 6)
        add_cyl_between(bm_iron, (gx - sx*0.08, -1.02, 2.05 + bi*0.22), (gx - sx*0.08, 0.02, 2.05 + bi*0.22), 0.03, 0.03, 6)
    # Heavy forged-iron prisoner shackle mooring rings flanking the listening grille!
    for ry in (-2.0, 0.8):
        add_bevel_box(bm_cop, (gx, ry, 1.15), (0.14, 0.44, 0.46), bevel=0.015)
        for k in range(14):
            a0 = math.tau*k/14; a1 = math.tau*(k+1)/14
            add_cyl_between(bm_iron, (gx-sx*0.16, ry+0.20*math.cos(a0), 0.96+0.20*math.sin(a0)),
                            (gx-sx*0.16, ry+0.20*math.cos(a1), 0.96+0.20*math.sin(a1)), 0.042, 0.042, 6, cap=False)

    # ARCHED IRON-BARRED PRISON CELLS ON BOTH SIDES (Y = 2.6..7.8 AND Y = 14.6..19.0)!
    for ci, (ya, yb) in enumerate([(2.6, 7.8), (14.6, 19.0)]):
        yc = 0.5*(ya + yb); cw = yb - ya
        # Horizontal iron lock rail & vertical iron prison gate bars!
        for hz in (0.45, 1.45, 2.45):
            add_bevel_box(bm_iron, (sx*(HW + 0.05), yc, hz), (0.14, cw, 0.12), bevel=0.01)
        n_bars = 12
        for bi in range(n_bars):
            by = ya + 0.25 + (cw - 0.50) * bi / (n_bars - 1)
            add_cyl_between(bm_iron, (sx*(HW + 0.05), by, 0.0), (sx*(HW + 0.05), by, 3.65), 0.038, 0.038, 8)
        # Warm glowing dim firelight inside the foreground prison cells!
        if ci == 0:
            ld_c = bpy.data.lights.new(f"K21_CellWarm_{sx}", 'POINT')
            ld_c.color = (1.0, 0.40, 0.08); ld_c.energy = 680.0; ld_c.shadow_soft_size = 0.30
            lo_c = bpy.data.objects.new(ld_c.name, ld_c); lo_c.location = (sx*(HW + 1.15), yc, 1.35)
            lo_c.visible_glossy = False
            bpy.context.collection.objects.link(lo_c)

# Far wall sconces + wet puddle flagstones
add_wall_sconce(bm_iron, bm_emb, bm_flm, (-HW + 0.42, 16.5, 1.85), wall_dir=( 1, 0, 0), scale=0.72, light_power=360.0, idx=1)
add_wall_sconce(bm_iron, bm_emb, bm_flm, ( HW - 0.42, 16.5, 1.85), wall_dir=(-1, 0, 0), scale=0.72, light_power=360.0, idx=2)

add_bevel_box(bm_fl, (0.0, 9.5, -0.10), (11.0, 32.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, Y_END, z=0.0, seed=2101)
finish_bm(bm_fl, "K21_WetFlagstones", m_floor, uv_scale=0.38)

finish_bm(bm_arch, "K21_PrisonTunnel", m_stone, uv_scale=0.34)
finish_bm(bm_pier, "K21_ArchesCurbs",  m_pier,  uv_scale=0.40)
finish_bm(bm_cop,  "K21_ListeningGrilles", m_copper, smooth=False, uv_scale=0.75)
finish_bm(bm_iron, "K21_CellBarsRings",    m_iron,   smooth=True,  uv_scale=1.0)
finish_bm(bm_emb,  "K21_Embers",           m_ember,  auto_uv=False)

add_spot_light("K21_FarMistSpot", (0.0, 21.0, 5.2), (0.0, 20.0, 0.5), 32000.0,
               color=(0.44, 0.88, 1.0), angle_deg=60, blend=0.68, radius=1.2)
add_area_light("K21_ForeGrilleFill", (0.0, -0.5, 3.8), (0.0, -0.5, 1.2), 1400.0,
               color=(0.40, 0.82, 0.96), size=4.5, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 20.5, 2.5), (7.5, 10.0, 5.8), bevel=0.0)
finish_bm(bm_v, "K21_FarMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.55), (0.0, 22.0, 1.75), lens=15.5)
save_and_render("K21", "K21_窃听地窖至西石牢横向暗道")
