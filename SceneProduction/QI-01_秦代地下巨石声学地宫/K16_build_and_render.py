"""
K16_封声巨门至八角穹顶仪仗甬道 — AAA 1-to-1 Production Build & Render (v63.0)
Bespoke 1-to-1 geometry matching concept art:
- Foreground riveted verdigris-copper ceremonial vestibule with embossed Qin cloud-scroll panels & twin bronze floor rails
- SIGNATURE FRAME: Colossal riveted verdigris-bronze double vault doors (with vertical chains & giant circular lock wheel)
  swung WIDE OPEN inward, framing the monumental sunlit sanctuary beyond!
- SIGNATURE VISTA (Octagonal Dome Rotunda H07): Soaring octagonal coffered stone dome pouring brilliant diagonal
  cyan-white god-rays from octagonal skylight windows straight onto the grand central 3-TIER IMPERIAL BIANZHONG
  BELL CHIME ALTAR on its stepped stone dais, surrounded by radial flared bronze wall listening horns & mist!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K16", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K16_Stone", "old_stone_wall", scale=0.26, val=0.19, tint=(0.32, 0.54, 0.64), moss=0.22)
m_relief = make_stone_mat("K16_Relief", "old_stone_wall", scale=0.38, val=0.21, tint=(0.36, 0.56, 0.64), relief_name="qin_relief_height.png", relief_str=0.65)
m_floor  = make_wet_floor_mat("K16_WetFloor", moss=0.44, puddle_rough=0.035, val=0.15)
m_copper = make_metal_mat("K16_CopperDoors", "green_metal_rust", scale=0.45, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.62, rough_min=0.26, rough_max=0.60)
m_crel   = make_metal_mat("K16_CopperRelief", "green_metal_rust", scale=0.55, val=0.46, tint=(0.26, 0.72, 0.64), metal=0.62, relief_name="qin_relief_height.png")
m_gold   = make_metal_mat("K16_AltarBronze", "metal_plate_02", scale=0.75, val=0.56, tint=(0.82, 0.70, 0.40), metal=0.82, relief_name="qin_bell_relief_2k.png")
m_iron   = make_metal_mat("K16_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_sky    = make_sky_mat("K16_DomeSky", color=(0.64, 0.92, 1.0), strength=26.0)
m_mist   = make_vol_mat("K16_RotundaMist", color=(0.56, 0.86, 0.96), density=0.016, scale=0.55)

bm_st   = bmesh.new(); bm_rel = bmesh.new(); bm_fl  = bmesh.new()
bm_cop  = bmesh.new(); bm_crel = bmesh.new(); bm_gld = bmesh.new(); bm_iron = bmesh.new()

# 1. FOREGROUND RIVETED COPPER VESTIBULE & WIDE-OPEN COLOSSAL BRONZE VAULT DOORS! (Y = -5.5 .. +5.5)
VH = 6.2; VW = 5.4
add_bevel_box(bm_st,  (0.0, -5.8, 3.8), (13.0, 1.0, 9.0), bevel=0.0)
add_bevel_box(bm_st,  (0.0,  0.0, VH + 0.5), (13.0, 12.0, 1.0), bevel=0.0)
add_bevel_box(bm_cop, (0.0,  5.2, VH + 0.1), (12.0, 0.8, 0.7), bevel=0.02)
for sx in (-1, 1):
    add_bevel_box(bm_cop,  (sx*(VW + 0.3), 0.0, 3.2), (0.6, 12.0, 6.8), bevel=0.0)
    add_bevel_box(bm_crel, (sx*(VW - 0.05), 0.0, 1.15), (0.18, 11.2, 1.65), bevel=0.02)
    add_bevel_box(bm_cop,  (sx*(VW - 0.12), 0.0, 2.08), (0.24, 11.2, 0.22), bevel=0.015)

# Colossal Wide-Open Riveted Bronze Double Doors swinging inward (framing left & right edges of the sanctuary vista!)
for sx in (-1, 1):
    # Massive open door leaf angled slightly inward (pivot at X = ±3.8, Y = 4.6)
    ang = sx * math.radians(-78)
    dc = Vector((sx * 3.75, 2.65, 3.10))
    add_bevel_box(bm_cop, dc, (4.0, 0.42, 6.10), rot_euler=(0, 0, ang), bevel=0.03)
    # Crossbars & giant circular lock boss + vertical chains on the open doors!
    for hz in (1.2, 3.1, 4.9):
        add_bevel_box(bm_cop, (dc.x - sx*0.24, dc.y, hz), (3.85, 0.14, 0.30), rot_euler=(0, 0, ang), bevel=0.015)
    add_cyl_between(bm_cop, (dc.x - sx*0.22, dc.y - 0.3, 3.1), (dc.x - sx*0.58, dc.y - 0.3, 3.1), 0.52, 0.38, 20)
    add_chain(bm_iron, (dc.x - sx*0.30, dc.y - 0.7, 0.8), (dc.x - sx*0.30, dc.y - 0.7, 5.6), 0.18, 0.026)
    add_chain(bm_iron, (dc.x - sx*0.30, dc.y + 0.5, 0.8), (dc.x - sx*0.30, dc.y + 0.5, 5.6), 0.18, 0.026)

# Twin Embedded Bronze Chariot/Processional Floor Rails leading straight to the Bianzhong Altar!
for rx in (-1.35, 1.35):
    add_bevel_box(bm_cop, (rx, 8.5, 0.04), (0.14, 28.0, 0.08), bevel=0.01)
    add_bevel_box(bm_cop, (rx + (0.28 if rx < 0 else -0.28), 8.5, 0.04), (0.10, 28.0, 0.06), bevel=0.01)

# 2. SOARING OCTAGONAL DOME SANCTUARY ROTUNDA BEYOND THE DOORS! (Center at Y = 22.0, R = 14.5m)
RY = 22.0; R_ROT = 14.2; Z_DRUM = 9.2; Z_TOP = 17.5
# 8-Sided Octagonal Drum Wall & 8 Massive Corner Pilasters
for i in range(8):
    a0 = math.tau*i/8 + math.pi/8; a1 = math.tau*(i+1)/8 + math.pi/8
    # Skip front south opening facing corridor (angle near -90 deg)
    am = 0.5*(a0 + a1)
    if math.sin(am) < -0.75: continue
    p0 = (R_ROT*math.cos(a0), RY+R_ROT*math.sin(a0), 0.0); p1 = (R_ROT*math.cos(a1), RY+R_ROT*math.sin(a1), 0.0)
    p2 = (R_ROT*math.cos(a1), RY+R_ROT*math.sin(a1), Z_DRUM); p3 = (R_ROT*math.cos(a0), RY+R_ROT*math.sin(a0), Z_DRUM)
    bm_st.faces.new([bm_st.verts.new(p) for p in (p1, p0, p3, p2)])
    # Corner pilaster + upper Qin relief frieze band
    add_bevel_box(bm_rel, (R_ROT*0.95*math.cos(a0), RY+R_ROT*0.95*math.sin(a0), Z_DRUM*0.5), (1.35, 1.35, Z_DRUM), rot_euler=(0,0,a0), bevel=0.04)
    mid_x, mid_y = 0.5*(p0[0]+p1[0]), 0.5*(p0[1]+p1[1])
    add_bevel_box(bm_rel, (mid_x*0.97, RY + (mid_y-RY)*0.97, Z_DRUM - 0.45), (0.65, 10.5, 0.95), rot_euler=(0,0,am), bevel=0.03)

# Octagonal Sloping Coffered Dome & Bright Skylight Windows at Top!
R_OC = 4.6
bm_sky = bmesh.new()
for i in range(8):
    a0 = math.tau*i/8 + math.pi/8; a1 = math.tau*(i+1)/8 + math.pi/8; am = 0.5*(a0+a1)
    # Dome facet from Z_DRUM (R_ROT) to Z_TOP (R_OC)
    b0 = (R_ROT*math.cos(a0), RY+R_ROT*math.sin(a0), Z_DRUM); b1 = (R_ROT*math.cos(a1), RY+R_ROT*math.sin(a1), Z_DRUM)
    m0 = ((R_ROT*0.62)*math.cos(a0), RY+(R_ROT*0.62)*math.sin(a0), 13.8)
    m1 = ((R_ROT*0.62)*math.cos(a1), RY+(R_ROT*0.62)*math.sin(a1), 13.8)
    t0 = (R_OC*math.cos(a0), RY+R_OC*math.sin(a0), Z_TOP); t1 = (R_OC*math.cos(a1), RY+R_OC*math.sin(a1), Z_TOP)
    bm_st.faces.new([bm_st.verts.new(p) for p in (b1, b0, m0, m1)])
    # Dome rib along each octagon corner
    add_cyl_between(bm_rel, b0, t0, 0.48, 0.36, 8)
    # Bright glowing octagonal skylight aperture between m0..m1..t1..t0!
    bm_sky.faces.new([bm_sky.verts.new(p) for p in (m1, m0, t0, t1)])
add_cyl_between(bm_sky, (0, RY, Z_TOP + 0.4), (0, RY, Z_TOP + 0.5), R_OC + 0.2, R_OC + 0.2, 8)
finish_bm(bm_sky, "K16_OctagonalSkylights", m_sky, auto_uv=False)

# 3. RADIAL FLARED BRONZE ACOUSTIC LISTENING HORNS MOUNTED AROUND THE ROTUNDA WALLS!
for ang_deg, z_h, sc_h in [(160, 7.6, 1.15), (125, 7.8, 1.05), (90, 7.8, 1.05), (55, 7.8, 1.05), (155, 3.8, 1.0), (132, 3.8, 0.78), (118, 3.8, 0.78), (48, 3.8, 0.78)]:
    a = math.radians(ang_deg); rd = Vector((math.cos(a), math.sin(a), 0))
    p_w = Vector((rd.x*(R_ROT - 0.2), RY + rd.y*(R_ROT - 0.2), z_h))
    p_m = p_w - rd * (2.2 * sc_h)
    add_cyl_between(bm_cop, p_w, p_m, 0.28*sc_h, 0.95*sc_h, 22, cap=False)
    add_cyl_between(bm_gld, p_m - rd*0.08, p_m + rd*0.04, 0.98*sc_h, 0.96*sc_h, 22, cap=False)

# 4. GRAND CENTRAL 3-TIER IMPERIAL BIANZHONG BELL CHIME ALTAR ON STEPPED DAIS!
AY = 24.5
# Stepped stone dais & low carved balustrade framing the altar
add_bevel_box(bm_st, (0.0, AY, 0.45), (11.5, 7.5, 0.90), bevel=0.03)
add_stone_stairs(bm_st, -2.6, 2.6, AY - 5.2, AY - 3.6, 0.0, 0.90, n_steps=5, seed=1605)
for sx in (-1, 1):
    add_bevel_box(bm_rel, (sx*4.2, AY - 3.6, 1.35), (3.2, 0.32, 0.95), bevel=0.02)
# Central stone offering altar in front of bell chime rack
add_bevel_box(bm_rel, (0.0, AY - 1.6, 1.45), (3.2, 1.4, 1.15), bevel=0.03)
# 3-Tier Ornate Qin Bianzhong Chime Frame + 25 Suspended Bronze Bells!
for sx in (-3.2, 3.2):
    add_cyl_between(bm_gld, (sx, AY + 0.6, 0.90), (sx, AY + 0.6, 7.25), 0.22, 0.16, 12)
for tz, nb, rb, hb, bw in [(6.55, 9, 0.16, 0.52, 6.2), (5.05, 9, 0.20, 0.68, 7.0), (3.45, 7, 0.28, 0.92, 7.8)]:
    add_bevel_box(bm_gld, (0.0, AY + 0.6, tz), (bw, 0.28, 0.34), bevel=0.025)
    for bi in range(nb):
        bx = -(bw*0.36) + (bw*0.72) * bi / max(1, nb - 1)
        add_cyl_between(bm_gld, (bx, AY + 0.6, tz - 0.15), (bx, AY + 0.6, tz - 0.15 - hb), rb*0.65, rb, 12)

# 5. WET MOSSY FLOOR, LIGHTING & GOD-RAYS!
add_bevel_box(bm_fl, (0.0, 14.0, -0.10), (32.0, 44.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -6.5, 6.5, -5.5, 22.0, z=0.0, seed=1601)
finish_bm(bm_fl, "K16_WetFlagstones", m_floor, uv_scale=0.36)

finish_bm(bm_st,   "K16_RotundaDome",       m_stone,  uv_scale=0.26)
finish_bm(bm_rel,  "K16_RotundaReliefs",    m_relief, uv_scale=0.38)
finish_bm(bm_cop,  "K16_DoorsRailsHorns",   m_copper, smooth=True,  uv_scale=0.45)
finish_bm(bm_crel, "K16_VestibuleReliefs",  m_crel,   smooth=False, uv_scale=0.55)
finish_bm(bm_gld,  "K16_BianzhongAltar",    m_gold,   smooth=True,  uv_scale=0.75)
finish_bm(bm_iron, "K16_DoorChains",        m_iron,   smooth=True,  uv_scale=1.0)

add_spot_light("K16_DomeGodRay", (0.0, RY, Z_TOP - 0.2), (0.0, AY - 1.0, 1.5), 240000.0,
               color=(0.70, 0.92, 1.0), angle_deg=60, blend=0.65, radius=2.2)
add_area_light("K16_RotundaFill", (0.0, RY, 13.5), (0.0, AY, 2.0), 11000.0,
               color=(0.64, 0.90, 1.0), size=12.0, glossy=True)
add_area_light("K16_DoorRimSpill", (0.0, 8.5, 4.5), (0.0, -1.5, 2.0), 3800.0,
               color=(0.56, 0.88, 1.0), size=6.5, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, RY, 7.5), (22.0, 22.0, 16.5), bevel=0.0)
finish_bm(bm_v, "K16_RotundaMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.25, 1.75), (0.0, AY, 4.15), lens=15.0)
save_and_render("K16", "K16_封声巨门至八角穹顶仪仗甬道")
