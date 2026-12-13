"""
K22_窃听地窖至东蓄水库横向暗道 — AAA 1-to-1 Production Build & Render (v69.0)
Bespoke 1-to-1 geometry matching concept art:
- Damp rough-hewn stone barrel-vault water-conduit tunnel with glossy wet puddle flagstones
- SIGNATURE HERO (Right Wall): TWIN parallel stacked horizontal bolted flanged riveted verdigris-copper
  hydraulic conduit pipes mounted on bracket cradles along the right wall, with an upright bronze valve T-wheel!
- Twin warm flickering iron wall sconces flanking the exit arch opening into the misty cyan vaulted
  East Underground Reservoir chamber (H20) bathed in overhead skylight fog!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K22", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K22_Stone", "old_stone_wall", scale=0.34, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.32)
m_pier   = make_stone_mat("K22_Pier", "defense_wall", scale=0.40, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.26)
m_floor  = make_wet_floor_mat("K22_WetFloor", moss=0.48, puddle_rough=0.030, val=0.15)
m_copper = make_metal_mat("K22_TwinPipes", "green_metal_rust", scale=0.55, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.64, rough_min=0.26, rough_max=0.60)
m_iron   = make_metal_mat("K22_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K22_Ember", strength=4.8)
m_sky    = make_sky_mat("K22_ResSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K22_ResMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 3.2; Y0, Y_OUT = -5.5, 13.5; Z_SPR = 2.85; RX_V = HW; RZ_V = 2.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL-VAULT + 3D ASHLAR CONDUIT TUNNEL
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_OUT, n_ring=18, course_y=1.10, seed=2210)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 3.2), (8.5, 1.0, 7.5), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 4.0, 1.6), (1.0, 20.0, 3.6), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, Y_OUT, 0.42, Z_SPR + 0.1, course_h=0.56, block_l=1.08, depth=0.36, seed=2220+sx)
    add_bevel_box(bm_pier, (sx*(HW - 0.14), 4.0, 0.22), (0.40, 19.5, 0.44), bevel=0.02)

# Heavy 3D voussoir exit archways framing the misty reservoir chamber
for ry in (9.8, 13.2):
    add_voussoir_arch(bm_pier, ry, RX_V - 0.20, RZ_V - 0.20, Z_SPR, depth=0.68, thick=0.46, n_stones=17, seed=2230+int(ry))
    for sx in (-1, 1):
        add_bevel_box(bm_pier, (sx*(HW - 0.26), ry, 1.5), (0.72, 0.88, 3.1), bevel=0.03)

# 2. SIGNATURE HERO: TWIN PARALLEL STACKED BOLTED FLANGED COPPER WATER PIPES ALONG RIGHT WALL!
PX = HW - 0.52
for pz, pr in ((0.88, 0.42), (1.92, 0.42)):
    add_cyl_between(bm_cop, (PX, Y0 - 0.5, pz), (PX, 13.4, pz), pr, pr, segs=24)
    yf = -3.8
    while yf < 13.0:
        add_cyl_between(bm_cop, (PX, yf - 0.08, pz), (PX, yf + 0.08, pz), pr*1.18, pr*1.18, segs=24)
        for bi in range(10):
            a = math.tau*bi/10
            add_cyl_between(bm_iron, (PX + math.cos(a)*pr*1.10, yf - 0.12, pz + math.sin(a)*pr*1.10),
                            (PX + math.cos(a)*pr*1.10, yf + 0.12, pz + math.sin(a)*pr*1.10), 0.025, 0.025, 6)
        # Wall support bracket clamps
        if int(round((yf + 3.8)/1.55)) % 2 == 0:
            add_bevel_box(bm_iron, (HW - 0.22, yf + 0.75, pz - pr - 0.06), (0.92, 0.16, 0.12), bevel=0.01)
        yf += 1.55
# Vertical bronze T-valve wheel mounted atop the upper copper pipe at Y = 5.2!
add_cyl_between(bm_iron, (PX, 5.2, 2.34), (PX, 5.2, 2.82), 0.08, 0.07, 12)
for k in range(16):
    a0 = math.tau*k/16; a1 = math.tau*(k+1)/16
    add_cyl_between(bm_iron, (PX+0.26*math.cos(a0), 5.2+0.26*math.sin(a0), 2.82),
                    (PX+0.26*math.cos(a1), 5.2+0.26*math.sin(a1), 2.82), 0.032, 0.032, 6, cap=False)

# 3. MISTY CYAN VAULTED EAST RESERVOIR CHAMBER BEYOND EXIT ARCH (Y = 13.5 .. 30.0)!
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*6.8, 22.0, 4.5), (1.0, 18.0, 11.0), bevel=0.0)
add_bevel_box(bm_arch, (0.0, 30.5, 4.5), (15.0, 1.0, 11.0), bevel=0.0)
for ay in (19.5, 25.5):
    for it in range(20):
        t0 = math.pi*it/20; t1 = math.pi*(it+1)/20
        add_cyl_between(bm_pier, (4.8*math.cos(t0), ay, 3.6+4.2*math.sin(t0)),
                        (4.8*math.cos(t1), ay, 3.6+4.2*math.sin(t1)), 0.36, 0.36, 8, cap=False)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, 19.5, 9.8), (7.5, 8.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K22_ReservoirSky", m_sky, auto_uv=False)

# 4. TWIN EXIT WALL SCONCES, WET PUDDLE FLOOR & LIGHTING!
add_wall_sconce(bm_iron, bm_emb, bm_flm, (-HW + 0.42, 10.6, 1.95), wall_dir=( 1, 0, 0), scale=0.80, light_power=480.0, idx=1)
add_wall_sconce(bm_iron, bm_emb, bm_flm, ( HW - 0.42, 10.6, 1.95), wall_dir=(-1, 0, 0), scale=0.80, light_power=480.0, idx=2)
add_wall_sconce(bm_iron, bm_emb, bm_flm, (-3.6, 16.5, 1.85), wall_dir=(1, 0, 0), scale=0.72, light_power=360.0, idx=3)

add_bevel_box(bm_fl, (0.0, 11.5, -0.10), (14.0, 36.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, 26.0, z=0.0, seed=2201)
finish_bm(bm_fl, "K22_WetFlagstones", m_floor, uv_scale=0.38)

finish_bm(bm_arch, "K22_ConduitTunnel", m_stone, uv_scale=0.34)
finish_bm(bm_pier, "K22_ArchesCurbs",   m_pier,  uv_scale=0.40)
finish_bm(bm_cop,  "K22_TwinCopperPipes", m_copper, smooth=True, uv_scale=0.55)
finish_bm(bm_iron, "K22_ValvesBrackets",  m_iron,   smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K22_Embers",          m_ember,  auto_uv=False)

add_spot_light("K22_ResSpot", (0.0, 19.5, 9.4), (0.0, 18.5, 0.5), 95000.0,
               color=(0.48, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.4)
add_area_light("K22_ResBackSpill", (0.0, 15.5, 3.8), (0.0, 1.0, 1.8), 4400.0,
               color=(0.44, 0.88, 1.0), size=6.5)
add_area_light("K22_CaveSoftFront", (0.0, 1.5, 4.4), (0.0, 3.0, 1.2), 1250.0,
               color=(0.38, 0.76, 0.92), size=5.0)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 18.5, 3.8), (15.0, 18.0, 10.0), bevel=0.0)
finish_bm(bm_v, "K22_ReservoirMist", m_mist, auto_uv=False)

setup_camera((-0.10, -4.55, 1.55), (0.0, 20.0, 1.95), lens=15.5)
save_and_render("K22", "K22_窃听地窖至东蓄水库横向暗道")
