"""
K17_八角穹顶至北后壁秘厅后殿廊 — AAA 1-to-1 Production Build & Render (v64.0)
Bespoke 1-to-1 geometry matching concept art:
- Monumental barrel-vaulted ceremonial stone rear-sanctuary corridor with battered stone piers & ribs
- Side walls lined with riveted weathered bronze wainscot panels & embossed Qin cloud-scroll relief bands
- SIGNATURE HERO: 4 towering monolithic carved Qin cloud-scroll relief stone steles standing symmetrically
  on stepped stone plinths along both walls, flanked by 8 tall slender antique-bronze standing oil-lamp pedestals!
- Opens into a dreamy receding misty triple-arched rear sanctuary passage!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K17", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K17_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.26)
m_pier   = make_stone_mat("K17_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.20)
m_stele  = make_stone_mat("K17_CarvedStele", "defense_wall", scale=0.45, val=0.22, tint=(0.42, 0.50, 0.50), relief_name="qin_relief_height.png", relief_str=0.82)
m_floor  = make_wet_floor_mat("K17_WetFloor", moss=0.46, puddle_rough=0.032, val=0.15)
m_copper = make_metal_mat("K17_WallBronze", "green_metal_rust", scale=0.50, val=0.44, tint=(0.26, 0.68, 0.58), metal=0.64, relief_name="qin_relief_height.png")
m_lamp   = make_metal_mat("K17_LampBronze", "metal_plate_02", scale=0.85, val=0.46, tint=(0.68, 0.60, 0.36), metal=0.82)
m_ember  = make_ember_mat("K17_Ember", strength=4.8)
m_sky    = make_sky_mat("K17_FarSky", color=(0.56, 0.88, 0.98), strength=22.0)
m_mist   = make_vol_mat("K17_SanctuaryMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 4.6; Y0, Y_OUT = -5.5, 20.5; Z_SPR = 3.95; RX_V = HW; RZ_V = 4.05

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_stl  = bmesh.new()
bm_cop  = bmesh.new(); bm_lamp = bmesh.new(); bm_fl   = bmesh.new()
bm_emb  = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL VAULT CORRIDOR & BATTERED ARCHWAY PIERS
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_OUT, n_ring=20, course_y=1.18, seed=1710)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (12.0, 1.0, 10.5), bevel=0.0)

for py in (5.2, 12.8, 19.6):
    add_voussoir_arch(bm_pier, py, RX_V - 0.24, RZ_V - 0.24, Z_SPR, depth=0.76, thick=0.52, n_stones=19, seed=1720+int(py))
    for sx in (-1, 1):
        for ti, (zc, wx) in enumerate([(0.7, 1.35), (1.9, 1.18), (3.1, 1.02)]):
            add_bevel_box(bm_pier, (sx*(HW - wx*0.32), py, zc), (wx, 1.32 - ti*0.06, 1.25), bevel=0.03)

# Side Walls with Riveted Weathered Bronze Wainscot Panels & Cloud-Scroll Frieze!
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.5), 7.5, 2.2), (1.0, 27.0, 4.8), bevel=0.0)
    add_bevel_box(bm_cop,  (sx*(HW - 0.04), 7.5, 2.0), (0.14, 25.0, 3.8), bevel=0.015)
    add_bevel_box(bm_cop,  (sx*(HW - 0.12), 7.5, 1.65), (0.16, 25.0, 0.22), bevel=0.015)

# 2. SIGNATURE HERO: 4 TOWERING CARVED QIN RELIEF MONOLITHIC STELES + 8 TALL BRONZE OIL-LAMP PEDESTALS!
for sx in (-1, 1):
    for sy in (1.5, 9.2):
        # Stepped stone stele plinth + tall beveled carved Qin relief stone stele tablet!
        stx = sx * (HW - 0.85)
        add_bevel_box(bm_pier, (stx, sy, 0.26), (1.15, 2.15, 0.52), bevel=0.03)
        add_bevel_box(bm_stl,  (stx, sy, 1.95), (0.58, 1.55, 2.95), bevel=0.04)
        add_bevel_box(bm_stl,  (stx, sy, 3.55), (0.48, 1.25, 0.34), bevel=0.04)
    # 4 Tall Slender Antique-Bronze Standing Oil-Lamp Pedestals flanking every stele!
    for li, ly in enumerate((-0.4, 3.4, 7.2, 11.2)):
        lx = sx * (HW - 1.15); lh = 2.08
        add_cyl_between(bm_lamp, (lx, ly, 0.0), (lx, ly, 0.14), 0.30, 0.22, 16)
        add_cyl_between(bm_lamp, (lx, ly, 0.14), (lx, ly, lh - 0.22), 0.075, 0.048, 12)
        add_cyl_between(bm_lamp, (lx, ly, lh - 0.22), (lx, ly, lh), 0.12, 0.32, 18)
        add_cyl_between(bm_emb,  (lx, ly, lh - 0.02), (lx, ly, lh + 0.06), 0.22, 0.10, 12)
        spawn_flame_obj(f"K17_LampFl_{sx}_{li}", (lx, ly, lh + 0.03), 0.72, 12, (0.20, 0.44), (0.038, 0.068), 1700+li*3+sx)
        ld = bpy.data.lights.new(f"K17_LampLt_{sx}_{li}", 'POINT')
        ld.color = (1.0, 0.40, 0.07); ld.energy = 380.0; ld.shadow_soft_size = 0.20
        lo = bpy.data.objects.new(ld.name, ld); lo.location = (lx - sx*0.18, ly, lh + 0.35)
        lo.visible_glossy = False
        bpy.context.collection.objects.link(lo)

# 3. FAR MISTY RECEDING TRIPLE-ARCHED SANCTUARY PASSAGE (Y = 20.5 .. 38.0)!
for ay, ar in ((25.2, 3.85), (30.8, 3.45), (36.0, 3.05)):
    for it in range(20):
        t0 = math.pi*it/20; t1 = math.pi*(it+1)/20
        add_cyl_between(bm_pier, (ar*math.cos(t0), ay, 3.8+ar*math.sin(t0)),
                        (ar*math.cos(t1), ay, 3.8+ar*math.sin(t1)), 0.38, 0.38, 8, cap=False)
    for sx in (-1, 1):
        add_bevel_box(bm_pier, (sx*(ar + 0.9), ay, 3.2), (1.8, 1.4, 6.8), bevel=0.03)
add_bevel_box(bm_arch, (0.0, 38.5, 4.5), (14.0, 1.0, 12.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*6.2, 29.5, 4.5), (1.0, 19.0, 12.0), bevel=0.0)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, 26.5, 11.2), (8.0, 10.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K17_FarSky", m_sky, auto_uv=False)

# 4. WET MOSSY FLOOR & ATMOSPHERIC LIGHTING
add_bevel_box(bm_fl, (0.0, 14.0, -0.10), (14.0, 44.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, 34.0, z=0.0, seed=1701)
finish_bm(bm_fl, "K17_WetFlagstones", m_floor, uv_scale=0.36)

finish_bm(bm_arch, "K17_VaultAndHall", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K17_PiersArches",  m_pier,  uv_scale=0.36)
finish_bm(bm_stl,  "K17_CarvedSteles", m_stele, uv_scale=0.45)
finish_bm(bm_cop,  "K17_BronzePanels", m_copper, smooth=False, uv_scale=0.50)
finish_bm(bm_lamp, "K17_BronzeLamps",  m_lamp,  smooth=True,  uv_scale=0.85)
finish_bm(bm_emb,  "K17_Embers",       m_ember, auto_uv=False)

add_spot_light("K17_FarSpot", (0.0, 26.5, 10.8), (0.0, 25.0, 0.5), 115000.0,
               color=(0.48, 0.90, 1.0), angle_deg=60, blend=0.68, radius=1.5)
add_area_light("K17_FarBackGlow", (0.0, 22.5, 4.2), (0.0, 2.0, 2.2), 5200.0,
               color=(0.44, 0.88, 1.0), size=7.5, glossy=True)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 26.5, 3.8), (11.0, 16.0, 9.5), bevel=0.0)
finish_bm(bm_v, "K17_FarMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.75), (0.0, 26.5, 2.65), lens=15.5)
save_and_render("K17", "K17_八角穹顶至北后壁秘厅后殿廊")
