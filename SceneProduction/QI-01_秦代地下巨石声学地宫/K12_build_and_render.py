"""
K12_兵道至东蜂窝消声堂三拱横廊 — AAA 1-to-1 Production Build & Render (v59.0)
Bespoke 1-to-1 geometry matching concept art:
- Monumental ascending wet mossy stone staircase climbing through 2 grand receding battered stone archways
- SIGNATURE HERO (Ceiling): Real 3D recessed COFFERED HONEYCOMB STONE BARREL VAULT (巨石方格蜂窝消声拱顶)
  with deep bevelled square acoustic coffers wrapping across the entire curved ceiling!
- Rough cyclopean stone side walls with blazing iron wall torch sconces mounted on battered archway piers
- Opens straight into the misty cyan towering East Honeycomb Anechoic Hall (H15) bathed in overhead skylight rays!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K12", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K12_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.30)
m_pier   = make_stone_mat("K12_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.62), moss=0.24)
m_floor  = make_wet_floor_mat("K12_WetFloor", moss=0.46, puddle_rough=0.036, val=0.15)
m_rubble = make_stone_mat("K12_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.50))
m_iron   = make_metal_mat("K12_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K12_Ember", strength=4.8)
m_sky    = make_sky_mat("K12_HallSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K12_HallMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 5.4; Y0, Y_OUT = -5.5, 19.5; Z_TOP = 3.2
RX_V = HW; RZ_V = 4.6

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_iron = bmesh.new(); bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D RECESSED COFFERED HONEYCOMB ACOUSTIC BARREL VAULT! (Y = -5.5 .. 19.5)
N_TH = 12; N_Y = 14
def vpt(th, y, ro=0.0):
    z_sp = 4.10 + 1.65 * max(0.0, (y - Y0) / (Y_OUT - Y0))
    return Vector(((RX_V+ro)*math.cos(th), y, z_sp + (RZ_V+ro)*math.sin(th)))

# Outer backing shell of vault (at ro=+0.55 so every coffer has real deep 0.55m shadow recesses!)
vg_back = []
for iy in range(N_Y + 1):
    y = Y0 + (Y_OUT - Y0) * iy / N_Y; row = []
    for it in range(N_TH + 1):
        th = math.pi * it / N_TH
        row.append(bm_arch.verts.new(vpt(th, y, 0.55)))
    vg_back.append(row)
for iy in range(N_Y):
    for it in range(N_TH):
        bm_arch.faces.new((vg_back[iy][it], vg_back[iy+1][it], vg_back[iy+1][it+1], vg_back[iy][it+1]))

# Raised 3D Transverse & Longitudinal Coffer Ribs forming deep sunken square acoustic coffers across ENTIRE vault!
for iy in range(N_Y + 1):
    y = Y0 + (Y_OUT - Y0) * iy / N_Y
    for it in range(N_TH):
        t0 = math.pi*it/N_TH; t1 = math.pi*(it+1)/N_TH
        # Transverse rib bar
        p0 = vpt(t0, y, 0.16); p1 = vpt(t1, y, 0.16)
        add_cyl_between(bm_pier, p0, p1, 0.24, 0.24, 6, cap=False)
        # Inner coffer step frame
        if iy < N_Y:
            y_n = Y0 + (Y_OUT - Y0) * (iy + 1) / N_Y
            tm0 = t0 + 0.04; tm1 = t1 - 0.04
            ym0 = y + 0.28; ym1 = y_n - 0.28
            # Longitudinal rib bar
            add_cyl_between(bm_pier, vpt(t0, y, 0.16), vpt(t0, y_n, 0.16), 0.24, 0.24, 6, cap=False)
            # Inner stepped acoustic coffer sub-frame
            add_cyl_between(bm_arch, vpt(tm0, ym0, 0.34), vpt(tm1, ym0, 0.34), 0.11, 0.11, 6, cap=False)
            add_cyl_between(bm_arch, vpt(tm0, ym1, 0.34), vpt(tm1, ym1, 0.34), 0.11, 0.11, 6, cap=False)
            add_cyl_between(bm_arch, vpt(tm0, ym0, 0.34), vpt(tm0, ym1, 0.34), 0.11, 0.11, 6, cap=False)
            add_cyl_between(bm_arch, vpt(tm1, ym0, 0.34), vpt(tm1, ym1, 0.34), 0.11, 0.11, 6, cap=False)

# Front wall backstop & Real 3D Cyclopean Ashlar Side Walls
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 5.0), (14.0, 1.0, 12.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 7.5, 4.5), (1.0, 28.0, 11.5), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, 19.5, 0.0, 6.2, course_h=0.62, block_l=1.22, depth=0.38, seed=1220+sx)
    add_bevel_box(bm_pier, (sx*(HW - 0.12), 7.5, 4.75), (0.65, 27.0, 0.45), rot_euler=(0.065, 0, 0), bevel=0.025)

# 2. TWO MONUMENTAL RECEDING 3D VOUSSOIR STONE ARCHWAYS!
for ay, ar in ((3.2, 4.55), (11.5, 4.15), (18.8, 3.85)):
    z_sp = 4.10 + 1.65 * max(0.0, (ay - Y0) / (Y_OUT - Y0))
    add_voussoir_arch(bm_pier, ay, ar, ar, z_sp, depth=0.88, thick=0.64, n_stones=21, seed=1230+int(ay))
    for sx in (-1, 1):
        pw = max(0.95, HW - ar + 0.3)
        for ti, (z_c, sx_w) in enumerate([(1.0, pw+0.3), (2.4, pw+0.15), (3.8, pw)]):
            add_bevel_box(bm_pier, (sx*(HW - sx_w*0.42), ay, z_c + 0.6*(ay/18.0)), (sx_w, 1.45 - ti*0.08, 1.45), bevel=0.03)

# 3. BROAD ASCENDING WET MOSSY STONE STAIRCASE!
add_flagstones(bm_fl, -HW, HW, Y0, -1.8, z=0.0, seed=1201)
add_stone_stairs(bm_fl, -HW + 0.2, HW - 0.2, -1.8, 18.8, 0.0, Z_TOP, n_steps=18, seed=1202)
add_bevel_box(bm_fl, (0.0, 28.5, Z_TOP - 0.2), (18.0, 20.0, 0.4), bevel=0.0)
add_flagstones(bm_fl, -6.5, 6.5, 18.8, 34.0, z=Z_TOP, seed=1203)

# 4. FAR MISTY EAST HONEYCOMB ANECHOIC HALL VISTA (H15) + HANGING CHAIN!
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*8.5, 29.0, Z_TOP + 6.0), (1.2, 20.0, 16.0), bevel=0.0)
    for py in (22.5, 29.5):
        add_bevel_box(bm_pier, (sx*5.2, py, Z_TOP + 5.0), (1.8, 2.0, 11.0), bevel=0.04)
add_bevel_box(bm_arch, (0.0, 39.0, Z_TOP + 6.0), (18.0, 1.2, 16.0), bevel=0.0)
# Receding vaulted far hall arches
for ay in (26.5, 33.0):
    for it in range(20):
        t0 = math.pi*it/20; t1 = math.pi*(it+1)/20
        add_cyl_between(bm_pier, (4.8*math.cos(t0), ay, Z_TOP+4.8+4.2*math.sin(t0)),
                        (4.8*math.cos(t1), ay, Z_TOP+4.8+4.2*math.sin(t1)), 0.42, 0.42, 8, cap=False)
# Dangling chain silhouette in far skylight beam
add_chain(bm_iron, (1.4, 24.5, Z_TOP + 12.0), (1.4, 24.5, Z_TOP + 7.2), 0.22, 0.032)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, 24.5, Z_TOP + 12.8), (8.5, 8.5, 0.2), bevel=0.0)
finish_bm(bm_sky, "K12_FarHallSky", m_sky, auto_uv=False)

# 5. BLAZING WALL TORCH SCONCES ON ARCHWAY PIERS + RUBBLE
for idx, (sx, sy) in enumerate([(-1, 3.2), (1, 3.2), (-1, 11.5), (1, 11.5)]):
    sz = 2.65 + Z_TOP * max(0.0, (sy + 1.8) / 20.6)
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (sx*(HW - 1.15), sy - 0.55, sz), wall_dir=(0, -1, 0), scale=0.95, light_power=620.0, idx=idx)
add_brazier(bm_iron, bm_emb, bm_flm, (-3.6, 22.5, Z_TOP), scale=0.82, light_power=520.0, idx=10)
add_brazier(bm_iron, bm_emb, bm_flm, ( 3.6, 22.5, Z_TOP), scale=0.82, light_power=520.0, idx=11)

bm_rub = bmesh.new()
add_rubble(bm_rub, -3.2, 2.5, 1.3, 2.2, count=14, z=0.65, seed=121)
add_rubble(bm_rub,  3.2, 3.2, 1.2, 2.0, count=12, z=0.75, seed=122)
finish_bm(bm_rub, "K12_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K12_CofferedVaultHall", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K12_CofferRibsArches", m_pier, uv_scale=0.36)
finish_bm(bm_fl,   "K12_GrandStairs", m_floor, uv_scale=0.36)
finish_bm(bm_iron, "K12_IronHardware", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K12_Embers", m_ember, auto_uv=False)

add_spot_light("K12_FarHallSpot", (0.0, 24.5, Z_TOP + 12.2), (0.0, 23.0, Z_TOP), 155000.0,
               color=(0.48, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.6)
add_area_light("K12_FarBackGlow", (0.0, 21.0, Z_TOP + 4.8), (0.0, 3.0, 2.5), 6200.0,
               color=(0.44, 0.88, 1.0), size=8.5, glossy=True)
add_area_light("K12_CofferUpFill", (0.0, 5.5, 2.2), (0.0, 6.0, 9.5), 2000.0,
               color=(0.30, 0.72, 0.86), size=7.5)
add_area_light("K12_FrontStairCoolFill", (0.0, -0.5, 5.4), (0.0, 3.0, 0.5), 1650.0,
               color=(0.36, 0.76, 0.92), size=6.5)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 25.0, Z_TOP + 4.5), (12.0, 15.0, 12.0), bevel=0.0)
finish_bm(bm_v, "K12_FarMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.65, 1.55), (0.0, 24.5, Z_TOP + 2.85), lens=15.5)
save_and_render("K12", "K12_兵道至东蜂窝消声堂三拱横廊")
