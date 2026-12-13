"""
K03_南门厅至回音天井仪仗阶廊 — AAA 1-to-1 Production Build & Render (v50.0)
Bespoke 1-to-1 geometry matching concept art:
- Broad wet mossy weathered stone stairs descending from elevated South Portal into Echo Courtyard
- Low carved Qin cloud-scroll relief stone parapets with square newel posts on both flanks
- Monumental thick rusticated stone barrel-vault archway framing upper shot + 2 blazing bronze wall sconces with smoke
- Vast misty cyan two-story colonnaded Echo Courtyard visible beyond the arch with central circular recessed
  mirror-water reflection well, twin side staircases, glowing courtyard torches & overhead circular oculus god-ray!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K03", samples=112, exposure=0.10)

m_stone   = make_stone_mat("K03_Stone", "old_stone_wall", scale=0.30, val=0.20, tint=(0.32, 0.54, 0.64), moss=0.28)
m_relief  = make_stone_mat("K03_Relief", "old_stone_wall", scale=0.45, val=0.22, tint=(0.36, 0.56, 0.64), relief_name="qin_relief_height.png", relief_str=0.72)
m_floor   = make_wet_floor_mat("K03_WetFloor", moss=0.48, puddle_rough=0.036, val=0.16)
m_rubble  = make_stone_mat("K03_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.52))
m_water   = make_mirror_water_mat("K03_WellWater")
m_iron    = make_metal_mat("K03_Iron", "rust_coarse_01", scale=1.3, val=0.16, tint=(0.56, 0.40, 0.24), metal=0.84)
m_flame   = make_flame_mat("K03_Flame", strength=3.4)
m_ember   = make_ember_mat("K03_Ember", strength=4.8)
m_sky     = make_sky_mat("K03_OculusSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_smoke   = make_vol_mat("K03_Smoke", color=(0.56, 0.60, 0.64), density=0.085, scale=2.4)
m_mist    = make_vol_mat("K03_CourtMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.60)

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_fl = bmesh.new()
bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. FOREGROUND DESCENDING CEREMONIAL STAIRWAY & CARVED QIN PARAPETS (Y = -4.5 .. +10.5, Z = 3.2 -> 0.0)
STAIR_W = 4.6
add_stone_stairs(bm_fl, -STAIR_W, STAIR_W, -4.5, 9.5, 3.2, 0.0, n_steps=16, seed=301)
# Flat landing & lower courtyard paving (Y = 9.5 .. 38.0, Z = 0.0)
add_bevel_box(bm_fl, (0.0, 24.0, -0.25), (30.0, 32.0, 0.40), bevel=0.0)
add_flagstones(bm_fl, -12.0, 12.0, 9.5, 34.0, z=0.0, seed=302)

# Sloping Carved Qin Relief Parapet Walls along both flanks of the descending stairway!
for sx in (-1, 1):
    # Main side walls flanking the descending stair tunnel (Y = -5.5 .. +11.5)
    add_bevel_box(bm_arch, (sx*(STAIR_W + 2.4), 2.5, 3.5), (1.2, 18.0, 10.5), bevel=0.02)
    # Massive archway abutment piers at Y = 5.5 and Y = 10.2
    add_bevel_box(bm_arch, (sx*(STAIR_W + 1.05), 4.2, 3.2), (1.85, 2.2, 7.6), bevel=0.03)
    add_bevel_box(bm_arch, (sx*(STAIR_W + 1.05), 9.6, 2.8), (1.85, 2.2, 7.2), bevel=0.03)
    # Sloping carved Qin relief parapet segments stepping down the stairs!
    for si in range(6):
        ya = -4.2 + si * 2.35; yb = ya + 2.20
        za = 3.15 - si * 0.52; zb = za - 0.50
        zm = 0.5*(za + zb) + 0.55
        pitch = math.atan2(zb - za, yb - ya)
        add_bevel_box(bm_rel, (sx*(STAIR_W + 0.35), 0.5*(ya+yb), zm), (0.48, 2.28, 1.15), rot_euler=(pitch, 0, 0), bevel=0.025)
        add_bevel_box(bm_arch, (sx*(STAIR_W + 0.35), 0.5*(ya+yb), zm + 0.62), (0.58, 2.32, 0.16), rot_euler=(pitch, 0, 0), bevel=0.02)
        # Carved square newel post at intervals
        if si in (1, 3, 5):
            add_bevel_box(bm_rel, (sx*(STAIR_W + 0.35), yb, zb + 0.68), (0.64, 0.64, 1.48), bevel=0.025)
            add_bevel_box(bm_rel, (sx*(STAIR_W + 0.35), yb, zb + 1.48), (0.52, 0.52, 0.24), bevel=0.02)

# 2. REAL 3D VOUSSOIR BARREL-VAULT FRAMING ARCHWAY + 3D ASHLAR STAIR WALLS (Y = -5.5 .. +11.2)
RX_V = STAIR_W + 1.95; RZ_V = 4.65; Z_SPR = 4.60
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, -5.5, 11.2, n_ring=22, course_y=1.18, seed=330)
for sx in (-1, 1):
    add_ashlar_wall(bm_arch, sx*(STAIR_W + 1.75), -sx, -5.5, 11.2, 0.0, Z_SPR + 0.2, course_h=0.62, block_l=1.22, depth=0.40, seed=340+sx)
for ry, dp, tk in ((2.5, 0.85, 0.62), (5.2, 0.72, 0.54), (10.6, 0.95, 0.68)):
    add_voussoir_arch(bm_rel, ry, RX_V - 0.26, RZ_V - 0.26, Z_SPR, depth=dp, thick=tk, n_stones=21, seed=350+int(ry))
add_bevel_box(bm_arch, (0.0, -5.8, 5.5), (16.0, 1.0, 12.0), bevel=0.0)

# 3. VAST TWO-STORY COLONNADED ECHO COURTYARD & CENTRAL CIRCULAR REFLECTION WELL! (Y = 11.2 .. 36.0)
CY = 22.8; CW = 13.5; H_CT = 13.2
# Central Circular Recessed Echo Reflection Well at (0, CY, 0)
R_WELL = 3.85
for k in range(36):
    a0 = math.tau*k/36; a1 = math.tau*(k+1)/36
    # Outer raised beveled ring curb
    add_cyl_between(bm_rel, (R_WELL*math.cos(a0), CY+R_WELL*math.sin(a0), 0.14),
                    (R_WELL*math.cos(a1), CY+R_WELL*math.sin(a1), 0.14), 0.38, 0.38, 8, cap=False)
    add_cyl_between(bm_arch, ((R_WELL+0.85)*math.cos(a0), CY+(R_WELL+0.85)*math.sin(a0), 0.05),
                    ((R_WELL+0.85)*math.cos(a1), CY+(R_WELL+0.85)*math.sin(a1), 0.05), 0.22, 0.22, 6, cap=False)
bm_wat = bmesh.new()
w_ring = [bm_wat.verts.new((R_WELL*math.cos(math.tau*i/32), CY+R_WELL*math.sin(math.tau*i/32), 0.04)) for i in range(32)]
bm_wat.faces.new(w_ring)
finish_bm(bm_wat, "K03_EchoWellWater", m_water, auto_uv=False)

# Two-Story Arched Courtyard Perimeter Walls (Back at Y=34.5, Left/Right at X=±12.5)
for z_lv in (0.0, 5.4):
    # Back courtyard colonnade (5 grand arches across X = -10 .. +10 at Y = 34.0)
    add_bevel_box(bm_arch, (0.0, 35.6, z_lv + 2.7), (27.0, 0.8, 5.6), bevel=0.0)
    add_bevel_box(bm_rel,  (0.0, 33.8, z_lv + 5.15), (25.5, 0.9, 0.55), bevel=0.03)
    for ai in range(-2, 3):
        xc = ai * 4.4
        add_bevel_box(bm_arch, (xc - 2.2, 33.8, z_lv + 2.55), (1.05, 1.15, 5.1), bevel=0.03)
        for k in range(12):
            a0 = math.pi*k/12; a1 = math.pi*(k+1)/12
            add_cyl_between(bm_rel, (xc+1.65*math.cos(a0), 33.6, z_lv+2.85+1.65*math.sin(a0)),
                            (xc+1.65*math.cos(a1), 33.6, z_lv+2.85+1.65*math.sin(a1)), 0.18, 0.18, 8, cap=False)
    # Left & right side courtyard walls + twin grand side staircases rising to L2!
    for sx in (-1, 1):
        add_bevel_box(bm_arch, (sx*12.6, 23.0, z_lv + 2.7), (1.0, 24.0, 5.6), bevel=0.0)
        add_bevel_box(bm_rel,  (sx*11.8, 23.0, z_lv + 5.15), (0.8, 23.0, 0.52), bevel=0.03)
        for y_p in (16.5, 22.5, 28.5):
            add_bevel_box(bm_arch, (sx*11.8, y_p, z_lv + 2.55), (1.15, 1.15, 5.1), bevel=0.03)
# Tall monumental right-back portal arch (matching reference!)
add_bevel_box(bm_rel, (7.6, 30.8, 4.4), (5.2, 1.4, 8.8), bevel=0.04)
# Twin flanking side staircases climbing up to second floor gallery
for sx in (-1, 1):
    add_stone_stairs(bm_arch, sx*9.2, sx*11.4, 21.0, 31.5, 0.0, 5.2, n_steps=14, seed=310+sx)

# Courtyard Ceiling with Colossal Open Circular Oculus Skylight right above the Echo Well!
bm_ceil = bmesh.new()
OC_R = 5.4; OC_Z = 12.8
for k in range(36):
    a0 = math.tau*k/36; a1 = math.tau*(k+1)/36
    p00 = (OC_R*math.cos(a0), CY+OC_R*math.sin(a0), OC_Z); p10 = (16.0*math.cos(a0), CY+16.0*math.sin(a0), OC_Z)
    p11 = (16.0*math.cos(a1), CY+16.0*math.sin(a1), OC_Z); p01 = (OC_R*math.cos(a1), CY+OC_R*math.sin(a1), OC_Z)
    bm_ceil.faces.new([bm_ceil.verts.new(p) for p in (p00, p01, p11, p10)])
    add_cyl_between(bm_rel, (OC_R*math.cos(a0), CY+OC_R*math.sin(a0), OC_Z-0.1),
                    (OC_R*math.cos(a1), CY+OC_R*math.sin(a1), OC_Z-0.1), 0.36, 0.36, 8, cap=False)
finish_bm(bm_ceil, "K03_CourtyardCeiling", m_stone, uv_scale=0.25)

bm_sky = bmesh.new()
add_cyl_between(bm_sky, (0, CY, OC_Z + 1.2), (0, CY, OC_Z + 1.3), OC_R + 0.4, OC_R + 0.4, 32)
finish_bm(bm_sky, "K03_OculusSky", m_sky, auto_uv=False)

# 4. HERO WALL TORCH SCONCES, COURTYARD LIGHTS & RUBBLE
add_wall_sconce(bm_iron, bm_emb, bm_flm, (-STAIR_W - 0.15, 3.8, 3.45), wall_dir=(1, 0, 0), scale=1.18, light_power=950.0, m_smoke=m_smoke, idx=1)
add_wall_sconce(bm_iron, bm_emb, bm_flm, ( STAIR_W + 0.15, 3.8, 3.45), wall_dir=(-1, 0, 0), scale=1.18, light_power=950.0, m_smoke=m_smoke, idx=2)
# Courtyard perimeter warm fire sconces
for idx, (lx, ly, lz) in enumerate([(-6.4, 15.5, 2.2), (6.4, 15.5, 2.2), (-9.2, 23.0, 2.2), (9.2, 23.0, 2.2), (-4.4, 32.8, 2.2), (4.4, 32.8, 2.2)]):
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (lx, ly, lz), wall_dir=(-lx, 0, 0), scale=0.82, light_power=380.0, idx=10+idx)

bm_rub = bmesh.new()
add_rubble(bm_rub, -3.2, 2.8, 1.1, 1.4, count=14, z=1.55, seed=31)
add_rubble(bm_rub, -2.5, 9.8, 1.4, 1.2, count=18, z=0.0,  seed=32)
add_rubble(bm_rub,  2.8, 9.8, 1.1, 1.0, count=12, z=0.0,  seed=33)
finish_bm(bm_rub, "K03_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K03_Architecture", m_stone, uv_scale=0.30)
finish_bm(bm_rel,  "K03_CarvedReliefs", m_relief, uv_scale=0.42)
finish_bm(bm_fl,   "K03_StairsAndFloor", m_floor, uv_scale=0.36)
finish_bm(bm_iron, "K03_SconceIron", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K03_Embers", m_ember, auto_uv=False)
finish_bm(bm_flm,  "K03_Flames", m_flame, smooth=True, auto_uv=False)

# 5. OCULUS GOD-RAY SPOTLIGHT & COURTYARD VOLUMETRIC MIST
add_spot_light("K03_OculusSpot", (0.0, CY, OC_Z + 0.8), (0.0, CY, 0.0), 145000.0,
               color=(0.48, 0.90, 1.0), angle_deg=54, blend=0.65, radius=1.5)
add_area_light("K03_CourtFill", (0.0, CY, 10.5), (0.0, CY, 0.0), 6500.0,
               color=(0.44, 0.88, 1.0), size=10.0, glossy=True)
add_area_light("K03_StairBlueGrazing", (0.0, 11.5, 6.5), (0.0, 1.0, 1.5), 2200.0,
               color=(0.42, 0.86, 1.0), size=6.0, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, CY, 6.5), (22.0, 22.0, 14.0), bevel=0.0)
finish_bm(bm_v, "K03_CourtyardMist", m_mist, auto_uv=False)

# Camera standing at top of descending ceremonial stairway looking straight through framing arch onto Echo Well!
setup_camera((0.0, -3.65, 5.15), (0.0, CY, 2.35), lens=15.5)
save_and_render("K03", "K03_南门厅至回音天井仪仗阶廊")
