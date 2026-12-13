"""
K18_北后壁至西钟井潜行暗廊 — AAA 1-to-1 Production Build & Render (v65.0)
Bespoke 1-to-1 geometry matching concept art:
- SIGNATURE FOREGROUND LEFT (0%-26% X): Colossal close-up riveted verdigris-bronze secret vault door
  swung ajar in dramatic shallow-angle framing, displaying giant bolted circular lock wheel, hinges & heavy chains!
- Narrow rough-hewn damp cyclopean stone barrel-vault stealth corridor with wet mirror puddle flagstones
- SIGNATURE MIDGROUND T-JUNCTION: Groin-vaulted stone corridor intersection splitting around a stout square
  corner masonry pier carved with 2 glowing warm recessed stone oil-lamp wall niches, leading into a misty blue right turn!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K18", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K18_Stone", "old_stone_wall", scale=0.34, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.32)
m_pier   = make_stone_mat("K18_Pier", "defense_wall", scale=0.40, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.26)
m_floor  = make_wet_floor_mat("K18_WetFloor", moss=0.48, puddle_rough=0.030, val=0.15)
m_copper = make_metal_mat("K18_SecretDoor", "green_metal_rust", scale=0.55, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.64, rough_min=0.26, rough_max=0.60)
m_iron   = make_metal_mat("K18_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K18_Ember", strength=4.8)
m_mist   = make_vol_mat("K18_RightMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.60)

HW = 3.2; Y0, Y_JUN = -5.5, 11.5; Z_SPR = 2.85; RX_V = HW; RZ_V = 2.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL-VAULT + 3D ASHLAR CYCLOPEAN STEALTH TUNNEL (Y = -5.5 .. 11.5)
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_JUN, n_ring=18, course_y=1.08, seed=1810)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 3.2), (8.5, 1.0, 7.5), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 3.0, 1.6), (1.0, 18.0, 3.6), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, Y_JUN, 0.45, Z_SPR + 0.1, course_h=0.56, block_l=1.06, depth=0.36, seed=1820+sx)
    add_bevel_box(bm_pier, (sx*(HW - 0.15), 3.0, 0.24), (0.42, 17.5, 0.48), bevel=0.025)

# Framing 3D voussoir arch rib entering the T-junction (Y = Y_JUN = 11.5)
add_voussoir_arch(bm_pier, Y_JUN, RX_V - 0.20, RZ_V - 0.20, Z_SPR, depth=0.72, thick=0.48, n_stones=17, seed=1830)
for sx in (-1, 1):
    add_bevel_box(bm_pier, (sx*(HW - 0.28), Y_JUN, 1.5), (0.78, 0.95, 3.2), bevel=0.03)

# 2. SIGNATURE FOREGROUND-LEFT HERO: MASSIVE AJAR RIVETED VERDIGRIS-BRONZE SECRET VAULT DOOR!
# Placed right on foreground-left (X=-1.75, Y=-1.85) angled slightly open so camera sees full lock wheel, bolts & chains!
DC = Vector((-1.95, -1.65, 2.35)); DANG = math.radians(-16)
add_bevel_box(bm_cop, DC, (2.65, 0.32, 4.75), rot_euler=(0, 0, DANG), bevel=0.025)
# Heavy bolted crossbars + giant multi-tiered circular lock wheel + vertical door chains!
ca, sa = math.cos(DANG), math.sin(DANG)
def dpt(lx, ly, lz):
    return Vector((DC.x + lx*ca - ly*sa, DC.y + lx*sa + ly*ca, lz))
for hz in (0.95, 2.15, 3.35):
    add_bevel_box(bm_cop, dpt(0.0, -0.18, hz), (2.55, 0.14, 0.26), rot_euler=(0, 0, DANG), bevel=0.015)
    for rx in (-0.95, -0.35, 0.25, 0.85):
        add_cyl_between(bm_iron, dpt(rx, -0.22, hz), dpt(rx, -0.29, hz), 0.045, 0.040, 8)
# Giant Concentric Circular Bronze Lock Boss & Sliding Latch right in foreground-left!
add_bevel_box(bm_cop, dpt(0.55, -0.20, 2.15), (0.85, 0.16, 1.15), rot_euler=(0, 0, DANG), bevel=0.02)
add_cyl_between(bm_cop,  dpt(0.55, -0.22, 2.15), dpt(0.55, -0.46, 2.15), 0.38, 0.28, 22)
add_cyl_between(bm_iron, dpt(0.55, -0.42, 2.15), dpt(0.55, -0.54, 2.15), 0.16, 0.12, 16)
add_cyl_between(bm_iron, dpt(0.55, -0.34, 2.15), dpt(1.32, -0.34, 2.15), 0.05, 0.05, 8)
# Vertical iron chains draped across door leaf + heavy cylindrical hinges on right door edge!
add_chain(bm_iron, dpt(-0.12, -0.26, 0.2), dpt(-0.12, -0.26, 4.4), 0.14, 0.022)
add_chain(bm_iron, dpt( 0.98, -0.26, 0.2), dpt( 0.98, -0.26, 4.4), 0.14, 0.022)
for hz in (0.75, 2.15, 3.55):
    add_cyl_between(bm_iron, dpt(1.28, -0.18, hz - 0.18), dpt(1.28, -0.18, hz + 0.18), 0.085, 0.085, 10)

# 3. GROIN-VAULTED T-JUNCTION CORNER WITH 2 GLOWING RECESSED OIL-LAMP WALL NICHES! (Y = 11.5 .. 19.5)
# Central corner stone pier at (0.35, 17.5) splitting the corridor into left-turn & misty blue right-turn!
add_bevel_box(bm_arch, (-3.6, 17.8, 2.8), (6.5, 1.2, 6.2), bevel=0.02)
add_bevel_box(bm_arch, ( 5.5, 19.5, 2.8), (12.0, 1.2, 6.2), bevel=0.02)
add_bevel_box(bm_arch, ( 0.8, 15.5, 6.1), (16.0, 9.5, 0.8), bevel=0.0)
# Corner masonry abutment wall angled cleanly facing camera with 2 recessed warm oil-lamp niches!
add_bevel_box(bm_pier, (0.25, 17.2, 1.95), (3.4, 2.2, 4.2), rot_euler=(0, 0, -0.15), bevel=0.03)
# 2 Groin Vault Arches springing from the central corner pier!
for cx_a, rot_a in ((-1.65, 0.0), (2.45, 0.0)):
    for it in range(16):
        t0 = math.pi*it/16; t1 = math.pi*(it+1)/16
        add_cyl_between(bm_pier, (cx_a+1.85*math.cos(t0), 16.0, 2.85+1.85*math.sin(t0)),
                        (cx_a+1.85*math.cos(t1), 16.0, 2.85+1.85*math.sin(t1)), 0.26, 0.26, 8, cap=False)

# 2 Glowing Recessed Stone Wall Lamp Niches on the T-junction corner pier!
for ni, (nx, ny) in enumerate([(-1.05, 16.05), (1.75, 16.15)]):
    add_bevel_box(bm_pier, (nx, ny - 0.12, 1.48), (1.25, 0.28, 0.16), bevel=0.015)
    add_bevel_box(bm_pier, (nx, ny - 0.12, 2.48), (1.25, 0.28, 0.18), bevel=0.015)
    add_cyl_between(bm_iron, (nx, ny - 0.10, 1.56), (nx, ny - 0.10, 1.72), 0.10, 0.24, 14)
    add_cyl_between(bm_emb,  (nx, ny - 0.10, 1.70), (nx, ny - 0.10, 1.76), 0.16, 0.08, 10)
    spawn_flame_obj(f"K18_NicheFl_{ni}", (nx, ny - 0.10, 1.74), 0.65, 12, (0.18, 0.38), (0.032, 0.058), 1800+ni)
    ld = bpy.data.lights.new(f"K18_NicheLt_{ni}", 'POINT')
    ld.color = (1.0, 0.40, 0.07); ld.energy = 380.0; ld.shadow_soft_size = 0.20
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (nx, ny - 0.35, 1.98)
    lo.visible_glossy = False
    bpy.context.collection.objects.link(lo)

# 4. WET PUDDLE FLAGSTONE FLOOR & MISTY BLUE RIGHT-TURN SPILL LIGHT!
add_bevel_box(bm_fl, (1.5, 8.0, -0.10), (16.0, 30.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW - 2.5, HW + 4.5, Y0, 18.0, z=0.0, seed=1801)
finish_bm(bm_fl, "K18_WetFlagstones", m_floor, uv_scale=0.38)

finish_bm(bm_arch, "K18_StealthTunnel", m_stone, uv_scale=0.34)
finish_bm(bm_pier, "K18_JunctionPiers", m_pier,  uv_scale=0.40)
finish_bm(bm_cop,  "K18_HeroSecretDoor", m_copper, smooth=False, uv_scale=0.55)
finish_bm(bm_iron, "K18_DoorChainsLock", m_iron,   smooth=True,  uv_scale=1.0)
finish_bm(bm_emb,  "K18_Embers",         m_ember,  auto_uv=False)

# Cool cyan misty daylight spilling around right-hand T-junction + centered overhead cave bounce (ZERO shadow seam!)
add_spot_light("K18_RightTurnCyan", (5.5, 15.8, 5.2), (1.8, 13.5, 0.8), 32000.0,
               color=(0.44, 0.88, 1.0), angle_deg=65, blend=0.68, radius=1.2)
add_area_light("K18_CaveSoftFront", (0.2, -2.5, 4.4), (-0.4, 1.5, 1.4), 1350.0,
               color=(0.38, 0.74, 0.90), size=4.8)
add_area_light("K18_CaveSoftMid",   (0.0,  6.0, 4.4), ( 0.0, 8.5, 1.4), 1050.0,
               color=(0.38, 0.76, 0.92), size=4.8)

bm_v = bmesh.new(); add_bevel_box(bm_v, (2.2, 13.5, 2.8), (11.5, 14.0, 6.2), bevel=0.0)
finish_bm(bm_v, "K18_RightTurnMist", m_mist, auto_uv=False)

setup_camera((0.35, -4.65, 1.70), (-0.15, 15.5, 1.85), lens=17.5)
save_and_render("K18", "K18_北后壁至西钟井潜行暗廊")
