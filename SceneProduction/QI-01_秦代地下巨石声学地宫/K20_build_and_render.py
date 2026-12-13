"""
K20_回音天井至窃听地窖暗梯廊 — AAA 1-to-1 Production Build & Render (v67.0)
Bespoke 1-to-1 geometry matching concept art:
- Steeply descending rough damp stone barrel-vault secret stair tunnel (Z=3.2m -> 0.0m)
- SIGNATURE HERO (Ceiling): 4 ornate recessed square bronze/iron acoustic eavesdropping ceiling grates
  embedded in the barrel vault crown overhead!
- Wall-mounted heavy forged-iron rings, warm mid-left wall oil-lamp sconce casting golden bounce across wet steps
- Opens at bottom of stairs into misty subterranean listening crypt chamber with far ascending stone steps!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K20", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K20_Stone", "old_stone_wall", scale=0.34, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.34)
m_pier   = make_stone_mat("K20_Pier", "defense_wall", scale=0.40, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.26)
m_floor  = make_wet_floor_mat("K20_WetFloor", moss=0.48, puddle_rough=0.032, val=0.15)
m_grate  = make_metal_mat("K20_CeilingGrate", "green_metal_rust", scale=0.80, val=0.44, tint=(0.26, 0.68, 0.58), metal=0.78)
m_iron   = make_metal_mat("K20_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K20_Ember", strength=4.8)
m_mist   = make_vol_mat("K20_CryptMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 3.0; Y0, Y_BOT = -5.5, 14.5; Z_TOP = 3.0
RX_V = HW; RZ_V = 2.85

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_grt  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D VOUSSOIR DESCENDING BARREL VAULT + 3D ASHLAR WALLS!
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_TOP + 2.55, Y0, Y_BOT, n_ring=18, course_y=1.12, seed=2010, z_slope=-Z_TOP)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 5.2), (8.5, 1.0, 9.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 4.5, 3.2), (1.0, 22.0, 9.5), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, Y_BOT, 0.0, Z_TOP + 2.6, course_h=0.56, block_l=1.08, depth=0.36, seed=2020+sx)
    pitch = math.atan2(-Z_TOP, Y_BOT - Y0)
    add_bevel_box(bm_pier, (sx*(HW - 0.12), 4.5, Z_TOP*0.5 + 2.55), (0.36, 21.0, 0.28), rot_euler=(pitch, 0, 0), bevel=0.02)
    add_bevel_box(bm_pier, (sx*(HW - 0.14), 4.5, Z_TOP*0.5 + 0.22), (0.42, 21.0, 0.44), rot_euler=(pitch, 0, 0), bevel=0.02)

# Transverse 3D voussoir arch ribs framing the ceiling listening grates
for ry in (3.8, 10.5, 14.2):
    t = (ry - Y0) / (Y_BOT - Y0); z_sp = Z_TOP * (1.0 - t) + 2.55
    add_voussoir_arch(bm_pier, ry, RX_V - 0.20, RZ_V - 0.20, z_sp, depth=0.68, thick=0.46, n_stones=17, seed=2030+int(ry))
    for sx in (-1, 1):
        add_bevel_box(bm_pier, (sx*(HW - 0.25), ry, z_sp*0.52), (0.68, 0.85, z_sp + 0.2), bevel=0.03)

# 2. SIGNATURE HERO: 4 RECESSED SQUARE ACOUSTIC CEILING EAVESDROPPING GRATES OVERHEAD!
pitch = math.atan2(-Z_TOP, Y_BOT - Y0)
for gy in (5.6, 8.2):
    t = (gy - Y0) / (Y_BOT - Y0); z_cr = Z_TOP * (1.0 - t) + 2.55 + RZ_V - 0.16
    for sx in (-1, 1):
        gx = sx * 0.92; gz = z_cr - 0.12
        # Outer bronze grate frame + 4x4 filigree lattice bars!
        add_bevel_box(bm_grt, (gx, gy, gz), (1.35, 1.75, 0.14), rot_euler=(pitch, -sx*0.28, 0), bevel=0.015)
        for bi in range(-2, 3):
            add_bevel_box(bm_iron, (gx + bi*0.24, gy, gz - 0.06), (0.06, 1.60, 0.06), rot_euler=(pitch, -sx*0.28, 0), bevel=0.005)
            add_bevel_box(bm_iron, (gx, gy + bi*0.32, gz - 0.06), (1.20, 0.06, 0.06), rot_euler=(pitch, -sx*0.28, 0), bevel=0.005)

# 3. STEEPLY DESCENDING WET STONE STAIRS + LOWER CRYPT CHAMBER WITH FAR STAIRS!
add_stone_stairs(bm_fl, -HW + 0.1, HW - 0.1, Y0, 12.5, Z_TOP, 0.0, n_steps=16, seed=2001)
add_bevel_box(bm_fl, (0.0, 18.0, -0.16), (12.0, 12.0, 0.28), bevel=0.0)
add_flagstones(bm_fl, -4.5, 4.5, 12.5, 22.0, z=0.0, seed=2002)
# Far crypt chamber ascending steps silhouetted in cyan mist!
add_stone_stairs(bm_fl, -3.5, 3.5, 21.5, 26.5, 0.0, 2.6, n_steps=10, seed=2003)
add_bevel_box(bm_arch, (0.0, 27.2, 3.5), (12.0, 1.0, 9.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*5.5, 20.5, 3.5), (1.0, 14.0, 9.0), bevel=0.0)
add_bevel_box(bm_arch, (0.0, 20.5, 7.2), (12.0, 14.0, 0.6), bevel=0.0)

# 4. WALL MOORING RINGS & WARM MID-LEFT WALL SCONCE!
for sx in (-1, 1):
    for ry in (4.5, 9.2):
        t = (ry - Y0) / (Y_BOT - Y0); rz = Z_TOP * (1.0 - t) + 1.55
        wx = sx * (HW - 0.10)
        add_bevel_box(bm_iron, (wx, ry, rz), (0.12, 0.36, 0.38), bevel=0.015)
        for k in range(14):
            a0 = math.tau*k/14; a1 = math.tau*(k+1)/14
            add_cyl_between(bm_iron, (wx-sx*0.14, ry+0.18*math.cos(a0), rz-0.18+0.18*math.sin(a0)),
                            (wx-sx*0.14, ry+0.18*math.cos(a1), rz-0.18+0.18*math.sin(a1)), 0.036, 0.036, 6, cap=False)

add_wall_sconce(bm_iron, bm_emb, bm_flm, (-HW + 0.45, 9.8, 1.85), wall_dir=(1, 0, 0), scale=0.82, light_power=520.0, idx=1)
add_brazier(bm_iron, bm_emb, bm_flm, (-2.6, 17.5, 0.0), scale=0.72, light_power=380.0, idx=2)

finish_bm(bm_arch, "K20_TunnelAndCrypt", m_stone, uv_scale=0.34)
finish_bm(bm_pier, "K20_ArchesCurbs",    m_pier,  uv_scale=0.40)
finish_bm(bm_fl,   "K20_DescendingStairs", m_floor, uv_scale=0.38)
finish_bm(bm_grt,  "K20_AcousticGrates", m_grate, smooth=False, uv_scale=0.80)
finish_bm(bm_iron, "K20_RingsSconces",   m_iron,  smooth=True,  uv_scale=1.0)
finish_bm(bm_emb,  "K20_Embers",         m_ember, auto_uv=False)

# Upper cool cyan entrance spill + lower misty cyan crypt illumination!
add_spot_light("K20_UpperShaftCyan", (-1.0, 1.5, 6.8), (0.0, 5.5, 1.5), 14000.0,
               color=(0.44, 0.88, 1.0), angle_deg=60, blend=0.68, radius=1.0)
add_spot_light("K20_LowerCryptSpot", (0.0, 21.0, 6.5), (0.0, 20.0, 0.5), 42000.0,
               color=(0.44, 0.88, 1.0), angle_deg=62, blend=0.68, radius=1.2)
add_area_light("K20_GrateHighlight", (0.0, 7.0, 2.2), (0.0, 7.0, 5.5), 1400.0,
               color=(0.38, 0.82, 0.96), size=5.5, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 20.5, 2.8), (9.5, 11.0, 6.5), bevel=0.0)
finish_bm(bm_v, "K20_CryptMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.45, Z_TOP + 1.65), (0.0, 21.0, 1.35), lens=15.5)
save_and_render("K20", "K20_回音天井至窃听地窖暗梯廊")
