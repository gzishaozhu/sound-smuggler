"""
K26_L3_双井至八角穹顶高空连桥 — AAA 1-to-1 Production Build & Render (v73.0)
Bespoke 1-to-1 geometry matching concept art (GRAND FINALE 50TH SCENE!):
- Elevated high-altitude stone barrel-vault skybridge lined with riveted weathered bronze wainscot & embossed
  Qin cloud-scroll relief panels, crossed overhead by 2 horizontal bolted verdigris-bronze tie-beams on iron chains!
- Opens directly onto the soaring sunlit OCTAGONAL DOME ROTUNDA (H07/H24) high gallery rim!
- SIGNATURE HERO (Rotunda Exit): 3 COLOSSAL flared verdigris-bronze acoustic listening horn cannons
  (2 massive horns flanking left & right right at the bridge exit + 1 centered on the far octagonal wall!)
  suspended by heavy iron chains beneath streaming cyan-white octagonal dome god-rays!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K26", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K26_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.26)
m_pier   = make_stone_mat("K26_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.62), moss=0.20)
m_floor  = make_wet_floor_mat("K26_WetFloor", moss=0.46, puddle_rough=0.030, val=0.15)
m_copper = make_metal_mat("K26_HeroCopper", "green_metal_rust", scale=0.50, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.66, rough_min=0.26, rough_max=0.60)
m_crel   = make_metal_mat("K26_BronzeRelief", "green_metal_rust", scale=0.55, val=0.46, tint=(0.26, 0.70, 0.60), metal=0.60, relief_name="qin_relief_height.png")
m_gold   = make_metal_mat("K26_HornLipGold", "metal_plate_02", scale=0.80, val=0.58, tint=(0.82, 0.72, 0.42), metal=0.84)
m_iron   = make_metal_mat("K26_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_sky    = make_sky_mat("K26_DomeSky", color=(0.64, 0.92, 1.0), strength=26.0)
m_mist   = make_vol_mat("K26_DomeMist", color=(0.54, 0.88, 0.98), density=0.017, scale=0.55)

HW = 4.4; Y0, Y_OUT = -5.5, 13.5; Z_SPR = 3.95; RX_V = HW; RZ_V = 3.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl   = bmesh.new()
bm_cop  = bmesh.new(); bm_crel = bmesh.new(); bm_gld  = bmesh.new(); bm_iron = bmesh.new()

# 1. REAL 3D VOUSSOIR HIGH-ALTITUDE VAULTED SKYBRIDGE WITH BRONZE WAINSCOT & OVERHEAD TIE-BEAMS!
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_OUT, n_ring=20, course_y=1.18, seed=2610)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (11.5, 1.0, 10.0), bevel=0.0)

for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.5), 4.0, 2.2), (1.0, 20.0, 4.8), bevel=0.0)
    # Riveted bronze wall cladding + embossed Qin cloud-scroll lower wainscot!
    add_bevel_box(bm_crel, (sx*(HW - 0.04), 4.0, 1.15), (0.16, 18.5, 1.65), bevel=0.02)
    add_bevel_box(bm_cop,  (sx*(HW - 0.10), 4.0, 2.08), (0.20, 18.5, 0.24), bevel=0.015)

# Battered exit piers & 3D voussoir arch ribs + 2 Horizontal Bolted Tie-Beams hung by chains across the vault!
for py in (5.2, 12.8):
    add_voussoir_arch(bm_pier, py, RX_V - 0.22, RZ_V - 0.22, Z_SPR, depth=0.74, thick=0.50, n_stones=19, seed=2620+int(py))
    for sx in (-1, 1):
        for ti, (zc, wx) in enumerate([(0.7, 1.25), (1.9, 1.10), (3.1, 0.96)]):
            add_bevel_box(bm_pier, (sx*(HW - wx*0.32), py, zc), (wx, 1.28 - ti*0.06, 1.25), bevel=0.03)

for ty, tz in ((1.8, 5.45), (10.5, 5.45)):
    add_bevel_box(bm_cop, (0.0, ty, tz), (HW*1.85, 0.24, 0.28), bevel=0.02)
    for sx in (-1, 1):
        add_chain(bm_iron, (sx*1.85, ty, tz + 0.14), (sx*1.85, ty, Z_SPR + RZ_V - 0.2), 0.16, 0.024)

# 2. SOARING OCTAGONAL DOME ROTUNDA BEYOND SKYBRIDGE EXIT! (Center at Y = 23.5, R = 12.8m)
RY = 23.5; R_ROT = 12.6; Z_DRUM = 7.2; Z_TOP = 15.2
for i in range(8):
    a0 = math.tau*i/8 + math.pi/8; a1 = math.tau*(i+1)/8 + math.pi/8; am = 0.5*(a0+a1)
    if math.sin(am) < -0.75: continue
    p0 = (R_ROT*math.cos(a0), RY+R_ROT*math.sin(a0), -6.0); p1 = (R_ROT*math.cos(a1), RY+R_ROT*math.sin(a1), -6.0)
    p2 = (R_ROT*math.cos(a1), RY+R_ROT*math.sin(a1), Z_DRUM); p3 = (R_ROT*math.cos(a0), RY+R_ROT*math.sin(a0), Z_DRUM)
    bm_arch.faces.new([bm_arch.verts.new(p) for p in (p1, p0, p3, p2)])
    add_bevel_box(bm_pier, (R_ROT*0.95*math.cos(a0), RY+R_ROT*0.95*math.sin(a0), 1.5), (1.35, 1.35, 14.0), rot_euler=(0,0,a0), bevel=0.04)

R_OC = 4.2
bm_sky = bmesh.new()
for i in range(8):
    a0 = math.tau*i/8 + math.pi/8; a1 = math.tau*(i+1)/8 + math.pi/8
    b0 = (R_ROT*math.cos(a0), RY+R_ROT*math.sin(a0), Z_DRUM); b1 = (R_ROT*math.cos(a1), RY+R_ROT*math.sin(a1), Z_DRUM)
    m0 = ((R_ROT*0.60)*math.cos(a0), RY+(R_ROT*0.60)*math.sin(a0), 11.8)
    m1 = ((R_ROT*0.60)*math.cos(a1), RY+(R_ROT*0.60)*math.sin(a1), 11.8)
    t0 = (R_OC*math.cos(a0), RY+R_OC*math.sin(a0), Z_TOP); t1 = (R_OC*math.cos(a1), RY+R_OC*math.sin(a1), Z_TOP)
    bm_arch.faces.new([bm_arch.verts.new(p) for p in (b1, b0, m0, m1)])
    add_cyl_between(bm_pier, b0, t0, 0.44, 0.34, 8)
    bm_sky.faces.new([bm_sky.verts.new(p) for p in (m1, m0, t0, t1)])
add_cyl_between(bm_sky, (0, RY, Z_TOP + 0.4), (0, RY, Z_TOP + 0.5), R_OC + 0.2, R_OC + 0.2, 8)
finish_bm(bm_sky, "K26_OctagonalSkylights", m_sky, auto_uv=False)

# Low stone parapet edges guarding bridge drop into chasm
for sx in (-1, 1):
    add_bevel_box(bm_pier, (sx*2.65, 14.2, 0.52), (2.4, 0.38, 1.05), bevel=0.025)

# 3. SIGNATURE HERO: 3 COLOSSAL FLARED VERDIGRIS-BRONZE ACOUSTIC LISTENING HORN CANNONS!
def add_hero_horn(p_back, p_mouth, r_back, r_mouth, add_chains=True):
    vb, vm = Vector(p_back), Vector(p_mouth)
    dv = (vm - vb).normalized()
    # Multi-step smooth flared riveted acoustic horn barrel!
    p1 = vb.lerp(vm, 0.35); p2 = vb.lerp(vm, 0.72)
    add_cyl_between(bm_cop, vb, p1, r_back, r_back*1.18, 26, cap=True)
    add_cyl_between(bm_cop, p1, p2, r_back*1.18, r_mouth*0.68, 26, cap=False)
    add_cyl_between(bm_cop, p2, vm, r_mouth*0.68, r_mouth, 26, cap=False)
    # Bolted flange collar & antique-gold bell rim!
    add_cyl_between(bm_cop, p1 - dv*0.07, p1 + dv*0.07, r_back*1.32, r_back*1.32, 26)
    add_cyl_between(bm_gld, vm - dv*0.08, vm + dv*0.04, r_mouth*1.04, r_mouth*1.02, 26, cap=False)
    if add_chains:
        add_chain(bm_iron, p1 + Vector((0,0,r_back*1.1)), p1 + Vector((0,0,r_back*1.1 + 3.2)), 0.18, 0.028)
        add_chain(bm_iron, p1 - Vector((0,0,r_back*1.1)), p1 - Vector((0,0,r_back*1.1 + 4.5)), 0.18, 0.026)

# 1) HERO LEFT EXIT HORN (aimed dramatically inward-right!)
add_hero_horn((-4.6, 15.2, 3.85), (-1.45, 16.2, 3.65), 0.42, 1.25, add_chains=True)
# 2) HERO RIGHT EXIT HORN (aimed dramatically inward-left!)
add_hero_horn(( 4.6, 15.2, 3.85), ( 1.45, 16.2, 3.65), 0.42, 1.25, add_chains=True)
# 3) FAR CENTER OCTAGONAL WALL HORN (silhouetted dead-center in cyan god-rays!)
add_hero_horn(( 0.0, RY + R_ROT - 0.5, 4.65), (0.0, RY + R_ROT - 3.2, 4.45), 0.36, 1.05, add_chains=False)

# 4. WET PUDDLE BRIDGE DECK & STREAMING OCTAGONAL DOME GOD-RAYS!
add_bevel_box(bm_fl, (0.0, 4.5, -0.10), (10.5, 22.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, 14.5, z=0.0, seed=2601)
finish_bm(bm_fl, "K26_WetBridgeDeck", m_floor, uv_scale=0.36)

finish_bm(bm_arch, "K26_BridgeAndDome",  m_stone,  uv_scale=0.30)
finish_bm(bm_pier, "K26_PiersAndRibs",   m_pier,   uv_scale=0.36)
finish_bm(bm_cop,  "K26_HornsAndBeams",  m_copper, smooth=True,  uv_scale=0.50)
finish_bm(bm_crel, "K26_BronzeWainscot", m_crel,   smooth=False, uv_scale=0.55)
finish_bm(bm_gld,  "K26_HornGoldLips",   m_gold,   smooth=True,  uv_scale=0.80)
finish_bm(bm_iron, "K26_Chains",         m_iron,   smooth=True,  uv_scale=1.0)

add_spot_light("K26_DomeGodRay", (0.0, RY, Z_TOP - 0.2), (0.0, RY - 2.0, -2.0), 240000.0,
               color=(0.66, 0.94, 1.0), angle_deg=60, blend=0.65, radius=2.2)
add_area_light("K26_RotundaSpill", (0.0, 16.8, 5.2), (0.0, 2.0, 2.2), 6800.0,
               color=(0.54, 0.90, 1.0), size=8.5, glossy=True)
add_area_light("K26_HornRimFill",  (0.0, 11.5, 3.8), (0.0, 16.5, 3.8), 2800.0,
               color=(0.48, 0.88, 1.0), size=6.0, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, RY - 1.5, 4.5), (18.0, 18.0, 15.5), bevel=0.0)
finish_bm(bm_v, "K26_DomeMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.45, 1.75), (0.0, RY, 3.65), lens=15.0)
save_and_render("K26", "K26_L3_双井至八角穹顶高空连桥")
