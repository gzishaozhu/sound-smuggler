"""
K14_铸铜炉窟至东配重井传声廊 — AAA 1-to-1 Production Build & Render (v61.0)
Bespoke 1-to-1 geometry matching concept art:
- Heavy rusticated barrel-vaulted stone conduit tunnel with battered megalith piers & wet puddle floor
- SIGNATURE HERO (Ceiling): TWIN colossal parallel riveted copper pipes + 2 flanking side ceiling pipes
  suspended on iron chains running all the way into the far vertical shaft!
- SIGNATURE HERO (Walls): Left & right industrial-hydraulic copper wall pipe loops, giant spoked bronze
  valve handwheels & circular brass acoustic-pressure dial gauges mounted on masonry walls!
- SIGNATURE VISTA (Far East Counterweight Shaft H18): Misty cyan chasm showing 3 colossal hanging stone
  counterweight monolith blocks suspended on heavy iron chains in the glowing mist!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K14", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K14_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.28)
m_pier   = make_stone_mat("K14_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.22)
m_floor  = make_wet_floor_mat("K14_WetFloor", moss=0.46, puddle_rough=0.032, val=0.15)
m_copper = make_metal_mat("K14_CopperPipes", "green_metal_rust", scale=0.52, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.66, rough_min=0.24, rough_max=0.58)
m_brass  = make_metal_mat("K14_ValveBrass", "metal_plate_02", scale=0.90, val=0.54, tint=(0.78, 0.70, 0.42), metal=0.80)
m_iron   = make_metal_mat("K14_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K14_Ember", strength=4.8)
m_sky    = make_sky_mat("K14_ShaftSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K14_ShaftMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 4.6; Y0, Y_OUT = -5.5, 19.5; Z_SPR = 3.95; RX_V = HW; RZ_V = 4.05

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_brs  = bmesh.new(); bm_iron = bmesh.new()
bm_emb  = bmesh.new(); bm_flm  = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL VAULT + 3D ASHLAR WALLS & BATTERED PIERS
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_OUT, n_ring=20, course_y=1.18, seed=1410)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (12.0, 1.0, 10.5), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 7.0, 2.2), (1.0, 26.0, 4.8), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, Y_OUT, 0.0, Z_SPR + 0.1, course_h=0.58, block_l=1.12, depth=0.36, seed=1420+sx)

for py in (5.2, 12.2, 18.8):
    add_voussoir_arch(bm_pier, py, RX_V - 0.24, RZ_V - 0.24, Z_SPR, depth=0.76, thick=0.52, n_stones=19, seed=1430+int(py))
    for sx in (-1, 1):
        for ti, (zc, wx) in enumerate([(0.7, 1.35), (1.9, 1.18), (3.1, 1.02)]):
            add_bevel_box(bm_pier, (sx*(HW - wx*0.32), py, zc), (wx, 1.32 - ti*0.06, 1.25), bevel=0.03)

# 2. TWIN COLOSSAL CEILING PIPES + 2 FLANKING SECONDARY CONDUIT PIPES!
for px, pz, pr in ((-1.02, 6.45, 0.60), (1.02, 6.45, 0.60), (-2.65, 5.25, 0.24), (2.65, 5.25, 0.24)):
    add_cyl_between(bm_cop, (px, Y0 - 0.5, pz), (px, 21.6, pz - 0.42), pr, pr*0.92, segs=22)
    yf = -3.6
    while yf < 20.4:
        t = (yf - Y0) / (21.6 - Y0); pz_c = pz - 0.42 * t; pr_c = pr * (1.0 - 0.08 * t)
        add_cyl_between(bm_cop, (px, yf - 0.07, pz_c), (px, yf + 0.07, pz_c), pr_c*1.16, pr_c*1.16, segs=22)
        if pr > 0.4 and int(round((yf + 3.6)/1.85)) % 2 == 0:
            add_chain(bm_iron, (px, yf, pz_c + pr_c*0.85), (px, yf, Z_SPR + RZ_V - 0.05), 0.18, 0.024)
        yf += 1.85

# 3. WALL-MOUNTED COPPER PIPE LOOPS, SPOKED VALVE HANDWHEELS & BRASS PRESSURE DIAL GAUGES!
def add_valve_wheel(bm, center, normal_x, radius):
    cx, cy, cz = center
    # Mounting flange + axle stem
    add_cyl_between(bm_cop, (cx, cy, cz), (cx + normal_x*0.32, cy, cz), radius*0.95, radius*0.92, 20)
    add_cyl_between(bm, (cx + normal_x*0.25, cy, cz), (cx + normal_x*0.62, cy, cz), 0.09, 0.08, 12)
    # Smooth rim (cap=False!) + 6 radial spokes!
    wx = cx + normal_x*0.56
    for k in range(20):
        a0 = math.tau*k/20; a1 = math.tau*(k+1)/20
        add_cyl_between(bm, (wx, cy+radius*math.cos(a0), cz+radius*math.sin(a0)),
                        (wx, cy+radius*math.cos(a1), cz+radius*math.sin(a1)), 0.052, 0.052, 8, cap=False)
    for sp in range(6):
        a = math.tau*sp/6
        add_cyl_between(bm, (wx, cy, cz), (wx, cy+radius*math.cos(a), cz+radius*math.sin(a)), 0.036, 0.034, 6)

for sx in (-1, 1):
    nx = -sx; wx = sx * (HW - 0.25)
    # Fore bay pipe loop (Y = -2.2 .. +4.0): vertical drop pipe + lower horizontal run + elbow
    pts = [(wx, -2.0, 3.25), (wx, -2.0, 0.95), (wx, 3.8, 0.95), (wx, 3.8, 2.85)]
    add_swept_tube(bm_cop, pts, [0.22, 0.22, 0.22, 0.20], segs=18, cap_end=True)
    for fy in (-1.2, 0.6, 2.4):
        add_cyl_between(bm_cop, (wx, fy-0.06, 0.95), (wx, fy+0.06, 0.95), 0.28, 0.28, 18)
    # Giant spoked bronze valve handwheels & brass pressure dial gauges on both foreground walls!
    add_valve_wheel(bm_brs, (sx*(HW - 0.05), 1.65, 1.95), nx, 0.62)
    add_valve_wheel(bm_brs, (sx*(HW - 0.05), 8.65, 1.95), nx, 0.56)
    for gy, gz, gr in ((-1.8, 2.15, 0.24), (-0.2, 2.35, 0.18), (-0.2, 1.65, 0.20)):
        add_cyl_between(bm_brs, (sx*(HW - 0.08), gy, gz), (sx*(HW - 0.36), gy, gz), gr, gr, 18)

# 4. FAR MISTY EAST COUNTERWEIGHT SHAFT (H18) WITH 3 SUSPENDED MONOLITH COUNTERWEIGHT BLOCKS!
SH_Y = 27.8
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*8.5, 29.0, 5.0), (2.2, 20.0, 24.0), bevel=0.05)
    add_bevel_box(bm_pier, (sx*2.65, 20.2, 0.55), (3.2, 0.40, 1.10), bevel=0.025)
add_bevel_box(bm_arch, (0.0, 38.5, 5.0), (20.0, 1.5, 24.0), bevel=0.0)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, SH_Y, 15.5), (12.0, 12.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K14_ShaftSky", m_sky, auto_uv=False)

# 3 Staggered Giant Suspended Carved Stone Counterweight Monolith Blocks hanging on Colossal Chains!
for cw_x, cw_y, cw_z, cw_w, cw_h in [(-1.85, 26.8, 2.9, 1.25, 2.1), (1.75, 25.5, 3.9, 1.45, 2.5), (-0.45, 30.2, 5.4, 1.15, 1.9)]:
    add_bevel_box(bm_pier, (cw_x, cw_y, cw_z), (cw_w, cw_w, cw_h), bevel=0.04)
    add_bevel_box(bm_cop,  (cw_x, cw_y, cw_z + cw_h*0.35), (cw_w+0.08, cw_w+0.08, 0.22), bevel=0.02)
    add_chain(bm_iron, (cw_x, cw_y, cw_z + cw_h*0.5), (cw_x, cw_y, 14.8), 0.24, 0.042)

# 5. WET MOSSY FLOOR, FAR SHAFT BRAZIERS & LIGHTING
add_bevel_box(bm_fl, (0.0, 7.5, -0.10), (12.0, 28.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, 20.4, z=0.0, seed=1401)
finish_bm(bm_fl, "K14_WetFlagstones", m_floor, uv_scale=0.36)

add_brazier(bm_iron, bm_emb, bm_flm, (-3.45, 19.6, 0.0), scale=0.80, light_power=520.0, idx=1)
add_brazier(bm_iron, bm_emb, bm_flm, ( 3.45, 19.6, 0.0), scale=0.80, light_power=520.0, idx=2)

finish_bm(bm_arch, "K14_VaultAndShaft", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K14_PiersAndWeights", m_pier, uv_scale=0.36)
finish_bm(bm_cop,  "K14_CopperPipes", m_copper, smooth=True, uv_scale=0.52)
finish_bm(bm_brs,  "K14_ValvesDials", m_brass, smooth=True, uv_scale=0.90)
finish_bm(bm_iron, "K14_ChainsHardware", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K14_Embers", m_ember, auto_uv=False)

add_spot_light("K14_ShaftSkySpot", (0.0, SH_Y, 14.5), (0.0, SH_Y - 1.5, 2.0), 165000.0,
               color=(0.50, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.8)
add_area_light("K14_ShaftBackGlow", (0.0, SH_Y - 3.5, 6.0), (0.0, 2.0, 2.8), 7500.0,
               color=(0.46, 0.90, 1.0), size=9.0, glossy=True)
add_area_light("K14_ValveHighlight", (0.0, 2.5, 4.8), (0.0, 3.5, 1.5), 1600.0,
               color=(0.38, 0.80, 0.94), size=7.0)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, SH_Y - 2.0, 5.2), (20.0, 22.0, 16.0), bevel=0.0)
finish_bm(bm_v, "K14_ShaftMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.80), (0.0, SH_Y, 3.65), lens=15.5)
save_and_render("K14", "K14_铸铜炉窟至东配重井传声廊")
