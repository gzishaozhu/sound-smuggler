"""
K04_回音天井至中央兵道巨拱过廊 — AAA 1-to-1 Production Build & Render (v51.0)
Bespoke 1-to-1 geometry matching concept art:
- Monumental barrel-vaulted grey-teal stone processional corridor supported by colossal stepped piers
  wrapped in embossed antique-gold Qin cloud-scroll bronze frieze bands at both plinth & capital
- Central sunken mirror-water acoustic canal bordered by riveted verdigris-copper curbs studded with 3D bolts
- 6 blazing iron tripod braziers (3 receding per side) with rising smoke plumes + wet mossy 3D flagstones & rubble
- Opens straight into the colossal misty Central Military Avenue spanned high overhead by the monumental
  L2 single-span carved stone arch bridge with balustrade beneath a radiant circular skylight god-ray!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K04", samples=112, exposure=0.10)

m_stone   = make_stone_mat("K04_Stone", "old_stone_wall", scale=0.28, val=0.20, tint=(0.32, 0.54, 0.64), moss=0.22)
m_relief  = make_stone_mat("K04_Relief", "old_stone_wall", scale=0.38, val=0.22, tint=(0.36, 0.56, 0.64), relief_name="qin_relief_height.png", relief_str=0.68)
m_floor   = make_wet_floor_mat("K04_WetFloor", moss=0.46, puddle_rough=0.036, val=0.16)
m_rubble  = make_stone_mat("K04_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.52))
m_water   = make_mirror_water_mat("K04_CanalWater")
m_copper  = make_metal_mat("K04_CurbCopper", "green_metal_rust", scale=0.75, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.62)
m_gold    = make_metal_mat("K04_FriezeGold", "metal_plate_02", scale=0.65, val=0.62, tint=(0.94, 0.72, 0.28), metal=0.84, relief_name="qin_relief_height.png")
m_iron    = make_metal_mat("K04_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_flame   = make_flame_mat("K04_Flame", strength=3.4)
m_ember   = make_ember_mat("K04_Ember", strength=4.8)
m_sky     = make_sky_mat("K04_OculusSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_smoke   = make_vol_mat("K04_Smoke", color=(0.56, 0.60, 0.64), density=0.085, scale=2.4)
m_mist    = make_vol_mat("K04_AveMist", color=(0.48, 0.84, 0.96), density=0.016, scale=0.58)

HW = 6.2; Y0, Y_OUT = -5.5, 18.5; Y_FAR = 48.0
Z_SPR = 5.4; RX_V = HW; RZ_V = 4.9

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_gold = bmesh.new()
bm_cop  = bmesh.new(); bm_fl  = bmesh.new(); bm_iron = bmesh.new()
bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL-VAULT CORRIDOR (Y = -5.5 .. 18.5)
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_OUT, n_ring=22, course_y=1.25, seed=410)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 5.5), (16.0, 1.0, 12.5), bevel=0.0)

# Colossal Stepped Piers wrapped in Embossed Antique-Gold Qin Cloud-Scroll Bronze Bands + 3D Voussoir Vault Ribs!
PIER_YS = [0.5, 7.5, 14.5]
for py in PIER_YS:
    add_voussoir_arch(bm_rel, py, RX_V - 0.32, RZ_V - 0.32, Z_SPR, depth=0.92, thick=0.64, n_stones=21, seed=420+int(py))
    for sx in (-1, 1):
        px = sx * (HW - 0.55)
        add_bevel_box(bm_arch, (px, py, 0.55), (1.85, 2.25, 1.10), bevel=0.03)
        # Lower embossed gold Qin bronze frieze band!
        add_bevel_box(bm_gold, (px - sx*0.04, py, 1.48), (1.72, 2.08, 0.72), bevel=0.025)
        # Main carved stone pier shaft
        add_bevel_box(bm_arch, (px, py, 3.05), (1.58, 1.92, 2.45), bevel=0.03)
        # Upper embossed gold Qin bronze frieze collar!
        add_bevel_box(bm_gold, (px - sx*0.04, py, 4.58), (1.74, 2.10, 0.74), bevel=0.025)
        # Heavy stone capital supporting arch spring
        add_bevel_box(bm_rel,  (px, py, 5.25), (1.95, 2.32, 0.62), bevel=0.03)

# Side walls & recessed blind arches between piers
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 1.35), 0.5*(Y0+Y_OUT), 3.0), (0.75, Y_OUT-Y0+1.0, 6.4), bevel=0.0)
    for yc in (4.0, 11.0):
        for k in range(14):
            a0 = math.pi*k/14; a1 = math.pi*(k+1)/14
            add_cyl_between(bm_rel, (sx*(HW-0.08), yc+2.1*math.cos(a0), 2.8+2.1*math.sin(a0)),
                            (sx*(HW-0.08), yc+2.1*math.cos(a1), 2.8+2.1*math.sin(a1)), 0.22, 0.22, 8, cap=False)

# 2. CENTRAL SUNKEN MIRROR-WATER CANAL & RIVETED VERDIGRIS-COPPER CURBS! (Y = -5.5 .. 46.0)
CANAL_HW = 1.65
# Left & right wet 3D flagstone walkways flanking the open central mirror-water canal (never overlapping X in [-CANAL_HW, +CANAL_HW]!)
add_bevel_box(bm_fl, (-CANAL_HW - 3.6, 20.0, -0.16), (6.6, 56.0, 0.28), bevel=0.0)
add_bevel_box(bm_fl, ( CANAL_HW + 3.6, 20.0, -0.16), (6.6, 56.0, 0.28), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, -CANAL_HW - 0.35, Y0, Y_OUT + 14.0, z=0.0, seed=401)
add_flagstones(bm_fl,  CANAL_HW + 0.35, HW - 0.1,  Y0, Y_OUT + 14.0, z=0.0, seed=402)

# Riveted Verdigris-Copper Canal Curbs studded with 3D bronze bolt rivets!
for sx in (-1, 1):
    cx = sx * (CANAL_HW + 0.18)
    add_bevel_box(bm_cop, (cx, 18.0, 0.06), (0.38, 48.0, 0.22), bevel=0.025)
    add_bevel_box(bm_cop, (cx - sx*0.18, 18.0, -0.18), (0.10, 48.0, 0.36), bevel=0.01)
    # 3D bronze rivet studs every 0.65m along foreground & mid canal curbs
    yr = -4.5
    while yr < 28.0:
        add_cyl_between(bm_gold, (cx, yr, 0.16), (cx, yr, 0.20), 0.032, 0.028, 6)
        yr += 0.68

# Still mirror-black water inside the central canal (Z = -0.18m)
bm_wat = bmesh.new()
for x0, y0, x1, y1 in [(-CANAL_HW-0.1, Y0, CANAL_HW+0.1, Y_FAR)]:
    v0 = bm_wat.verts.new((x0, y0, -0.18)); v1 = bm_wat.verts.new((x1, y0, -0.18))
    v2 = bm_wat.verts.new((x1, y1, -0.18)); v3 = bm_wat.verts.new((x0, y1, -0.18))
    bm_wat.faces.new((v0, v1, v2, v3))
finish_bm(bm_wat, "K04_MirrorCanalWater", m_water, auto_uv=False)

# 3. FAR COLOSSAL MISTY CENTRAL MILITARY AVENUE + SOARING L2 SINGLE-SPAN ARCH BRIDGE! (Y = 18.5 .. 48.0)
AW = 9.2; H_AVE = 15.5
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*AW, 33.0, H_AVE*0.5), (1.2, 31.0, H_AVE + 1.0), bevel=0.0)
    # Receding colossal avenue piers
    for py in (22.5, 30.5, 38.5):
        add_bevel_box(bm_arch, (sx*(AW - 1.2), py, 6.2), (1.8, 2.2, 12.6), bevel=0.04)
add_bevel_box(bm_arch, (0.0, Y_FAR, H_AVE*0.5), (AW*2.2, 1.2, H_AVE + 1.0), bevel=0.0)
# Far vault ceiling with giant circular oculus opening right above the L2 stone bridge (Y = 27.5)!
BY_BR = 26.8
bm_ac = bmesh.new()
for k in range(32):
    a0 = math.tau*k/32; a1 = math.tau*(k+1)/32
    p00 = (4.8*math.cos(a0), BY_BR+4.8*math.sin(a0), 14.6); p10 = (15.0*math.cos(a0), BY_BR+15.0*math.sin(a0), 14.6)
    p11 = (15.0*math.cos(a1), BY_BR+15.0*math.sin(a1), 14.6); p01 = (4.8*math.cos(a1), BY_BR+4.8*math.sin(a1), 14.6)
    bm_ac.faces.new([bm_ac.verts.new(p) for p in (p00, p01, p11, p10)])
finish_bm(bm_ac, "K04_AveCeiling", m_stone, uv_scale=0.24)
bm_sky = bmesh.new()
add_cyl_between(bm_sky, (0, BY_BR, 15.6), (0, BY_BR, 15.7), 5.2, 5.2, 32)
finish_bm(bm_sky, "K04_AveOculusSky", m_sky, auto_uv=False)

# HERO L2 SINGLE-SPAN CARVED STONE ARCH BRIDGE SPANNING ACROSS THE MISTY AVENUE!
BR_SPAN = 7.8; BR_Z_DECK = 8.4
# Curved single-span stone bridge arch rib & spandrel
for k in range(20):
    t0 = -1.0 + 2.0*k/20; t1 = -1.0 + 2.0*(k+1)/20
    x0 = t0 * BR_SPAN; x1 = t1 * BR_SPAN
    z0 = BR_Z_DECK - 0.55 - 2.4 * (t0*t0); z1 = BR_Z_DECK - 0.55 - 2.4 * (t1*t1)
    add_cyl_between(bm_rel, (x0, BY_BR - 1.2, z0), (x1, BY_BR - 1.2, z1), 0.36, 0.36, 8, cap=False)
    add_bevel_box(bm_arch, (0.5*(x0+x1), BY_BR, 0.5*(z0 + BR_Z_DECK)), (abs(x1-x0)+0.1, 2.4, max(0.3, BR_Z_DECK - z0)), bevel=0.02)
# Central keystone relief plaque on bridge arch!
add_bevel_box(bm_rel, (0.0, BY_BR - 1.35, BR_Z_DECK - 0.55), (1.35, 0.45, 1.25), bevel=0.03)
# Bridge deck cornice & carved balustrade rail
add_bevel_box(bm_rel, (0.0, BY_BR - 1.25, BR_Z_DECK + 0.15), (BR_SPAN*2.1, 0.55, 0.36), bevel=0.025)
add_bevel_box(bm_rel, (0.0, BY_BR - 1.25, BR_Z_DECK + 1.15), (BR_SPAN*2.1, 0.32, 0.16), bevel=0.02)
for bx in range(-7, 8):
    add_bevel_box(bm_rel, (bx * 0.95, BY_BR - 1.25, BR_Z_DECK + 0.68), (0.18, 0.20, 0.86), bevel=0.015)

# 4. SIX RECEDING TRIPOD FIRE BRAZIERS + DISTANT AVENUE BRAZIERS + RUBBLE
for idx, (sx, by, sc, pw) in enumerate([
    (-1, 3.6, 1.05, 880.0), (1, 3.6, 1.05, 880.0),
    (-1, 10.6, 0.94, 680.0), (1, 10.6, 0.94, 680.0),
    (-1, 16.5, 0.85, 520.0), (1, 16.5, 0.85, 520.0),
    (-1, 26.5, 0.82, 460.0), (1, 26.5, 0.82, 460.0),
]):
    bx = sx * (4.15 if by < 18.0 else 5.2)
    add_brazier(bm_iron, bm_emb, bm_flm, (bx, by, 0.0), scale=sc, light_power=pw, m_smoke=m_smoke if idx < 4 else None, idx=idx)

bm_rub = bmesh.new()
add_rubble(bm_rub, -4.4, 0.2, 1.3, 1.8, count=20, z=0.0, seed=41)
add_rubble(bm_rub,  4.4, 0.4, 1.2, 1.6, count=16, z=0.0, seed=42)
finish_bm(bm_rub, "K04_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K04_Architecture", m_stone, uv_scale=0.28)
finish_bm(bm_rel,  "K04_CarvedReliefs", m_relief, uv_scale=0.38)
finish_bm(bm_gold, "K04_GoldPillarBands", m_gold, smooth=False, uv_scale=0.65)
finish_bm(bm_cop,  "K04_CopperCanalCurbs", m_copper, smooth=False, uv_scale=0.72)
finish_bm(bm_fl,   "K04_WetFlagstones", m_floor, uv_scale=0.36)
finish_bm(bm_iron, "K04_BrazierIron", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K04_Embers", m_ember, auto_uv=False)
finish_bm(bm_flm,  "K04_Flames", m_flame, smooth=True, auto_uv=False)

# 5. AVENUE OCULUS GOD-RAY, CORRIDOR BOUNCE & VOLUMETRIC MIST
add_spot_light("K04_AveOculusSpot", (0.0, BY_BR, 15.0), (0.0, BY_BR - 2.0, 0.0), 165000.0,
               color=(0.48, 0.90, 1.0), angle_deg=56, blend=0.65, radius=1.6)
add_area_light("K04_AveCyanFill", (0.0, BY_BR, 12.0), (0.0, BY_BR, 0.0), 7500.0,
               color=(0.44, 0.88, 1.0), size=11.0, glossy=True)
add_area_light("K04_CorridorCoolBounce", (0.0, 12.0, 8.2), (0.0, 2.0, 2.0), 2800.0,
               color=(0.40, 0.86, 1.0), size=7.5, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, BY_BR + 1.5, 7.2), (16.5, 19.0, 15.0), bevel=0.0)
finish_bm(bm_v, "K04_AveMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.65, 2.25), (0.0, BY_BR, 3.85), lens=16.0)
save_and_render("K04", "K04_回音天井至中央兵道巨拱过廊")
