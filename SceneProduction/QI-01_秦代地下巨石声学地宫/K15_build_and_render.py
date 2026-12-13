"""
K15_东配重井至铜壁暗窖铜门廊 — AAA 1-to-1 Production Build & Render (v62.0)
Bespoke 1-to-1 geometry matching concept art:
- ENTIRELY RIVETED VERDIGRIS-COPPER PLATE VAULTED CORRIDOR (全铜板铆钉拱顶通道) with bolted seam ribs,
  massive 3D rivets & embossed Qin cloud-scroll bronze wainscot panels on left wall
- SIGNATURE HERO (Right Wall): Recessed octagonal-beveled BARRED BRONZE OBSERVATION WINDOW (铁栅格视窗)
  revealing warm firelit giant bronze clockwork gears turning inside the secret copper chamber!
- SIGNATURE HERO (Far Back): Monumental closed riveted verdigris-bronze double vault door locked with
  vertical heavy iron chains, crossbar latch & giant concentric circular bronze wheel lock!
- Twin blazing iron wall torch sconces on stone-based bronze pilasters + wet puddle flagstones!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K15", samples=112, exposure=0.08)

m_copper = make_metal_mat("K15_CopperPlates", "green_metal_rust", scale=0.55, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.62, rough_min=0.28, rough_max=0.66)
m_relief = make_metal_mat("K15_CopperRelief", "green_metal_rust", scale=0.62, val=0.46, tint=(0.26, 0.72, 0.64), metal=0.62, relief_name="qin_relief_height.png")
m_gear   = make_metal_mat("K15_SecretGear", "rust_coarse_01", scale=0.85, val=0.28, tint=(0.42, 0.34, 0.22), metal=0.82)
m_stone  = make_stone_mat("K15_StoneBase", "defense_wall", scale=0.42, val=0.16, tint=(0.30, 0.48, 0.56))
m_floor  = make_wet_floor_mat("K15_WetFloor", moss=0.44, puddle_rough=0.036, val=0.14)
m_iron   = make_metal_mat("K15_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K15_Ember", strength=4.8)
m_mist   = make_vol_mat("K15_Haze", color=(0.44, 0.74, 0.84), density=0.010, scale=0.65)

HW = 4.2; Y0, Y_DOOR = -5.5, 16.5; Z_SPR = 3.85; RX_V = HW; RZ_V = 3.65

bm_cop  = bmesh.new(); bm_rel = bmesh.new(); bm_rib = bmesh.new()
bm_st   = bmesh.new(); bm_fl  = bmesh.new(); bm_gear = bmesh.new()
bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm  = bmesh.new()

# 1. FULL RIVETED VERDIGRIS-COPPER PLATE BARREL VAULT WITH 3D BOLTED RIBS & RIVET STUDS!
N_T = 24; N_Y = 16
vg = []
for iy in range(N_Y + 1):
    y = Y0 + (Y_DOOR - Y0) * iy / N_Y; row = []
    for it in range(N_T + 1):
        th = math.pi * it / N_T
        row.append(bm_cop.verts.new((RX_V*math.cos(th), y, Z_SPR + RZ_V*math.sin(th))))
    vg.append(row)
for iy in range(N_Y):
    for it in range(N_T):
        bm_cop.faces.new((vg[iy][it], vg[iy+1][it], vg[iy+1][it+1], vg[iy][it+1]))
add_bevel_box(bm_cop, (0.0, Y0 - 0.5, 4.2), (10.5, 1.0, 9.5), bevel=0.0)

# Riveted Transverse Vault Rib Straps & Longitudinal Seam Bars + 3D Rivet Heads along EVERY arch rib!
for ry in (-2.5, 1.5, 5.5, 9.5, 13.5):
    for it in range(24):
        t0 = math.pi*it/24; t1 = math.pi*(it+1)/24; tm = 0.5*(t0+t1)
        p0 = ((RX_V-0.12)*math.cos(t0), ry, Z_SPR+(RZ_V-0.12)*math.sin(t0))
        p1 = ((RX_V-0.12)*math.cos(t1), ry, Z_SPR+(RZ_V-0.12)*math.sin(t1))
        add_cyl_between(bm_rib, p0, p1, 0.16, 0.16, 8, cap=False)
        if it % 2 == 0:
            rm_p = Vector(((RX_V-0.25)*math.cos(tm), ry, Z_SPR+(RZ_V-0.25)*math.sin(tm)))
            rn_p = Vector(((RX_V-0.31)*math.cos(tm), ry, Z_SPR+(RZ_V-0.31)*math.sin(tm)))
            add_cyl_between(bm_iron, rm_p, rn_p, 0.042, 0.036, 6)
for it in (4, 8, 12, 16, 20):
    th = math.pi*it/24
    add_cyl_between(bm_rib, ((RX_V-0.08)*math.cos(th), Y0, Z_SPR+(RZ_V-0.08)*math.sin(th)),
                    ((RX_V-0.08)*math.cos(th), Y_DOOR, Z_SPR+(RZ_V-0.08)*math.sin(th)), 0.09, 0.09, 6)

# Vertical riveted plate seam strips along left copper wall (breaking up wall into authentic armored bronze sheets!)
for vy in (-0.8, 2.2, 8.2, 11.2):
    add_bevel_box(bm_rib, (-HW + 0.09, vy, 2.75), (0.14, 0.20, 2.15), bevel=0.012)
    for rz in (1.9, 2.4, 2.9, 3.4):
        add_cyl_between(bm_iron, (-HW + 0.16, vy, rz), (-HW + 0.22, vy, rz), 0.038, 0.032, 6)

# 2. LEFT RIVETED COPPER WALL WITH EMBOSSED QIN CLOUD-SCROLL WAINSCOT + PILASTERS!
add_bevel_box(bm_cop, (-HW - 0.35, 5.5, 2.0), (0.65, 24.0, 4.4), bevel=0.0)
# Lower embossed Qin cloud-scroll relief bronze wainscot panels!
add_bevel_box(bm_rel, (-HW + 0.04, 5.5, 0.92), (0.16, 22.0, 1.35), bevel=0.02)
# Riveted horizontal framing rails along left wall
for hz in (0.20, 1.65, 3.75):
    add_bevel_box(bm_rib, (-HW + 0.10, 5.5, hz), (0.18, 22.0, 0.24), bevel=0.015)
    yr = -4.0
    while yr < 15.8:
        add_cyl_between(bm_iron, (-HW + 0.18, yr, hz), (-HW + 0.24, yr, hz), 0.042, 0.036, 6)
        yr += 0.65

# 3. RIGHT RIVETED COPPER WALL WITH BARRED OBSERVATION WINDOW INTO SECRET GEAR CHAMBER!
# Wall around barred window opening (opening at Y = -1.2 .. +4.2, Z = 0.85 .. 3.15)
add_bevel_box(bm_cop, (HW + 0.35, -3.5, 2.0), (0.65, 4.8, 4.4), bevel=0.0)
add_bevel_box(bm_cop, (HW + 0.35, 10.5, 2.0), (0.65, 12.8, 4.4), bevel=0.0)
add_bevel_box(bm_cop, (HW + 0.35,  1.5, 0.42), (0.65, 5.8, 0.90), bevel=0.0)
add_bevel_box(bm_cop, (HW + 0.35,  1.5, 3.65), (0.65, 5.8, 1.05), bevel=0.0)
# Heavy riveted bronze observation window frame + vertical forged iron security bars!
for wz in (0.88, 3.12):
    add_bevel_box(bm_rib, (HW - 0.08, 1.5, wz), (0.34, 5.65, 0.28), bevel=0.02)
for wy in (-1.25, 4.25):
    add_bevel_box(bm_rib, (HW - 0.08, wy, 2.0), (0.34, 0.28, 2.50), bevel=0.02)
for bi in range(11):
    by = -0.85 + 4.7 * bi / 10.0
    add_cyl_between(bm_iron, (HW + 0.05, by, 0.95), (HW + 0.05, by, 3.05), 0.042, 0.042, 8)
add_cyl_between(bm_iron, (HW + 0.05, -1.2, 2.0), (HW + 0.05, 4.2, 2.0), 0.048, 0.048, 8)

# Secret Gear Chamber behind the barred window (X = +4.6 .. +9.5) with warm-lit interlocking giant gears!
add_bevel_box(bm_st, (9.2, 1.5, 2.2), (0.6, 10.0, 6.0), bevel=0.0)
add_bevel_box(bm_st, (7.0, 1.5, 4.8), (5.0, 10.0, 0.5), bevel=0.0)
add_bevel_box(bm_st, (7.0, 1.5, -0.2), (5.0, 10.0, 0.4), bevel=0.0)
for gx, gy, gz, gr in ((6.8, 1.6, 2.2, 1.35), (7.6, 3.2, 1.6, 1.05)):
    for k in range(20):
        a0 = math.tau*k/20; a1 = math.tau*(k+1)/20
        add_cyl_between(bm_gear, (gx, gy+gr*math.cos(a0), gz+gr*math.sin(a0)),
                        (gx, gy+gr*math.cos(a1), gz+gr*math.sin(a1)), 0.10, 0.10, 8, cap=False)
    for sp in range(6):
        a = math.tau*sp/6
        add_cyl_between(bm_gear, (gx, gy, gz), (gx, gy+gr*math.cos(a), gz+gr*math.sin(a)), 0.06, 0.06, 6)
# Dim moody candle flicker behind the barred window (NEVER overblown bright yellow!)
ld_sec = bpy.data.lights.new("K15_SecretRoomGlow", 'POINT')
ld_sec.color = (1.0, 0.44, 0.08); ld_sec.energy = 190.0; ld_sec.shadow_soft_size = 0.25
lo_sec = bpy.data.objects.new(ld_sec.name, ld_sec); lo_sec.location = (6.0, 2.2, 1.35)
lo_sec.visible_glossy = False
bpy.context.collection.objects.link(lo_sec)
spawn_flame_obj("K15_SecretCandle", (6.0, 2.2, 1.15), 0.42, 8, (0.16, 0.32), (0.025, 0.048), 1588)

# Stone-Plinth Copper Pilasters along both walls
for py in (-2.5, 5.5, 13.5):
    for sx in (-1, 1):
        add_bevel_box(bm_st,  (sx*(HW - 0.30), py, 0.72), (0.95, 1.15, 1.45), bevel=0.035)
        add_bevel_box(bm_rib, (sx*(HW - 0.20), py, 2.65), (0.72, 0.92, 2.45), bevel=0.025)

# 4. HERO FAR CLOSED MONUMENTAL RIVETED VERDIGRIS-BRONZE DOUBLE VAULT DOOR!
add_bevel_box(bm_cop, (0.0, Y_DOOR + 0.35, 3.8), (HW*2.2, 0.8, 8.5), bevel=0.0)
DW = 2.75; DH = 5.15
# Heavy bolted door surround frame
for sx in (-1, 1):
    add_bevel_box(bm_rib, (sx*(DW + 0.32), Y_DOOR - 0.14, DH*0.5), (0.58, 0.44, DH + 0.4), bevel=0.025)
add_bevel_box(bm_rib, (0.0, Y_DOOR - 0.14, DH + 0.28), (DW*2.0 + 1.2, 0.44, 0.56), bevel=0.025)
# Double riveted copper door leaves with recessed coffer grids
add_bevel_box(bm_cop, (0.0, Y_DOOR - 0.04, DH*0.5), (DW*2.0, 0.26, DH), bevel=0.02)
add_bevel_box(bm_rib, (0.0, Y_DOOR - 0.18, DH*0.5), (0.28, 0.14, DH), bevel=0.015)
for hz in (1.1, 2.55, 4.0):
    add_bevel_box(bm_rib, (0.0, Y_DOOR - 0.18, hz), (DW*1.96, 0.14, 0.30), bevel=0.015)
# Heavy rivet studs across the entire double bronze vault door + perimeter frame!
for rz in (0.45, 1.1, 1.8, 2.55, 3.3, 4.0, 4.7):
    for rx in (-2.95, -2.35, -1.65, -0.85, -0.15, 0.15, 0.85, 1.65, 2.35, 2.95):
        add_cyl_between(bm_iron, (rx, Y_DOOR - 0.18, rz), (rx, Y_DOOR - 0.26, rz), 0.048, 0.040, 6)
# Giant Concentric Circular Bronze Wheel Lock + Heavy Sliding Bolt Bar + Twin Vertical Door Chains!
add_cyl_between(bm_rib, (0.0, Y_DOOR - 0.18, 2.55), (0.0, Y_DOOR - 0.48, 2.55), 0.52, 0.38, 24)
add_cyl_between(bm_iron, (0.0, Y_DOOR - 0.42, 2.55), (0.0, Y_DOOR - 0.56, 2.55), 0.18, 0.14, 16)
add_bevel_box(bm_iron, (1.15, Y_DOOR - 0.34, 2.55), (2.2, 0.14, 0.16), bevel=0.015)
for sx in (-1, 1):
    add_chain(bm_iron, (sx*1.12, Y_DOOR - 0.28, 0.9), (sx*1.12, Y_DOOR - 0.28, 4.9), 0.18, 0.026)

# 5. WET MOSSY FLOOR, TWIN WALL SCONCES & BALANCED COOL MOODY LIGHTING
add_bevel_box(bm_fl, (0.0, 5.5, -0.10), (10.5, 26.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, Y_DOOR, z=0.0, seed=1501)
finish_bm(bm_fl, "K15_WetFlagstones", m_floor, uv_scale=0.36)

add_wall_sconce(bm_iron, bm_emb, bm_flm, (-HW + 0.58, 5.5, 2.45), wall_dir=( 1, 0, 0), scale=0.92, light_power=520.0, idx=1)
add_wall_sconce(bm_iron, bm_emb, bm_flm, ( HW - 0.58, 5.5, 2.45), wall_dir=(-1, 0, 0), scale=0.92, light_power=520.0, idx=2)

finish_bm(bm_cop,  "K15_CopperVaultAndDoor", m_copper, smooth=False, uv_scale=0.45)
finish_bm(bm_rel,  "K15_CopperCloudReliefs", m_relief, smooth=False, uv_scale=0.55)
finish_bm(bm_rib,  "K15_RivetedSeamRibs",    m_copper, smooth=True,  uv_scale=0.65)
finish_bm(bm_gear, "K15_SecretGears",        m_gear,   smooth=True,  uv_scale=0.75)
finish_bm(bm_st,   "K15_StoneBases",         m_stone,  smooth=False, uv_scale=0.42)
finish_bm(bm_iron, "K15_BarsChainsRivets",   m_iron,   smooth=True,  uv_scale=1.0)
finish_bm(bm_emb,  "K15_Embers",             m_ember,  auto_uv=False)

# Even moody slate-blue corridor vault fill (ZERO harsh cyan spot ring or muddy foreground!)
add_area_light("K15_VaultFillFront", (0.0, -0.5, 5.6), (0.0,  2.5, 1.5), 1450.0, color=(0.38, 0.72, 0.88), size=6.0)
add_area_light("K15_VaultFillMid",   (0.0,  6.5, 5.8), (0.0,  8.5, 1.8), 1650.0, color=(0.40, 0.76, 0.90), size=6.5)
add_area_light("K15_VaultFillDoor",  (0.0, 12.5, 4.8), (0.0, Y_DOOR, 2.4), 1950.0, color=(0.42, 0.78, 0.92), size=5.5)
bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 5.5, 3.6), (9.5, 22.0, 7.6), bevel=0.0)
finish_bm(bm_v, "K15_VaultHaze", m_mist, auto_uv=False)

setup_camera((0.0, -4.45, 1.75), (0.0, Y_DOOR, 2.55), lens=15.5)
save_and_render("K15", "K15_东配重井至铜壁暗窖铜门廊")
