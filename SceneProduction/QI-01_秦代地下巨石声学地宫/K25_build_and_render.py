"""
K25_L2_环壁观声石廊与铜管检修廊 — AAA 1-to-1 Production Build & Render (v72.0)
Bespoke 1-to-1 geometry matching concept art:
- Elevated damp rough-hewn stone barrel-vault observation & pipe-maintenance corridor with glossy wet puddle floor
- SIGNATURE HERO (Left Wall): 3 deeply recessed arched open stone viewing windows with thick stone sills
  looking out into a misty sunlit subterranean cavern chasm, pouring diagonal icy-cyan light beams into the corridor!
- SIGNATURE HERO (Right Wall): 2 colossal stacked bolted flanged riveted verdigris-copper conduit pipes
  sweeping along the upper right wall & vault haunch from extreme foreground-right straight to the far wall!
- SIGNATURE HERO (Far Back): Closed monumental riveted verdigris-bronze double vault door locked with heavy
  horizontal slide-bolt bar, vertical iron chains & oversized bolted corner hinges!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K25", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K25_Stone", "old_stone_wall", scale=0.34, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.32)
m_pier   = make_stone_mat("K25_Pier", "defense_wall", scale=0.40, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.26)
m_floor  = make_wet_floor_mat("K25_WetFloor", moss=0.48, puddle_rough=0.030, val=0.15)
m_copper = make_metal_mat("K25_CopperPipesDoor", "green_metal_rust", scale=0.52, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.64, rough_min=0.26, rough_max=0.60)
m_iron   = make_metal_mat("K25_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_sky    = make_sky_mat("K25_ChasmSky", color=(0.60, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K25_WindowMist", color=(0.50, 0.86, 0.96), density=0.017, scale=0.58)

HW = 3.2; Y0, Y_DOOR = -5.5, 16.5; Z_SPR = 2.85; RX_V = HW; RZ_V = 2.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL VAULT + 3D ASHLAR RIGHT WALL & VOUSSOIR ARCH RIBS
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_DOOR, n_ring=18, course_y=1.10, seed=2510)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 3.2), (8.5, 1.0, 7.5), bevel=0.0)
add_bevel_box(bm_arch, (HW + 0.55, 5.5, 1.6), (1.0, 24.0, 3.6), bevel=0.0)
add_ashlar_wall(bm_arch, HW, -1, Y0, Y_DOOR, 0.45, Z_SPR + 0.1, course_h=0.56, block_l=1.08, depth=0.36, seed=2520)
add_bevel_box(bm_pier, (HW - 0.14, 5.5, 0.24), (0.40, 23.5, 0.48), bevel=0.02)

for ry in (3.2, 9.6, 15.8):
    add_voussoir_arch(bm_pier, ry, RX_V - 0.20, RZ_V - 0.20, Z_SPR, depth=0.68, thick=0.46, n_stones=17, seed=2530+int(ry))
    add_bevel_box(bm_pier, (HW - 0.25, ry, 1.5), (0.68, 0.88, 3.1), bevel=0.03)

# 2. LEFT WALL: 3 DEEPLY RECESSED OPEN ARCHED STONE VIEWING WINDOWS LOOKING INTO MISTY CAVERN CHASM!
WIN_BAYS = [(-1.8, 2.2), (4.4, 8.2), (10.6, 14.2)]
# Solid lower wall & sills beneath windows (Z = 0.0 .. 1.05) + massive piers between windows
add_bevel_box(bm_arch, (-HW - 0.55, 5.5, 0.52), (1.35, 24.0, 1.08), bevel=0.025)
add_bevel_box(bm_pier, (-HW - 0.35, 5.5, 1.08), (1.55, 23.5, 0.18), bevel=0.02)
for wy in (-3.6, 3.3, 9.4, 15.6):
    add_bevel_box(bm_pier, (-HW - 0.52, wy, 2.15), (1.35, 2.25, 4.4), bevel=0.035)
for ya, yb in WIN_BAYS:
    yc = 0.5*(ya + yb); ar = 0.5*(yb - ya) - 0.12; sz = 2.05
    for k in range(14):
        a0 = math.pi*k/14; a1 = math.pi*(k+1)/14
        add_cyl_between(bm_pier, (-HW-0.08, yc+ar*math.cos(a0), sz+ar*math.sin(a0)),
                        (-HW-0.08, yc+ar*math.cos(a1), sz+ar*math.sin(a1)), 0.22, 0.22, 8, cap=False)
        # Deep outer arch reveal lining
        add_cyl_between(bm_pier, (-HW-1.05, yc+ar*math.cos(a0), sz+ar*math.sin(a0)),
                        (-HW-1.05, yc+ar*math.cos(a1), sz+ar*math.sin(a1)), 0.22, 0.22, 8, cap=False)

# Outer Misty Cavern Chasm visible through the 3 left viewing windows! (X = -14.0 .. -4.5)
add_bevel_box(bm_arch, (-13.5, 5.5, 2.0), (1.2, 28.0, 18.0), bevel=0.0)
add_bevel_box(bm_pier, (-8.5, 1.5, 1.0), (1.4, 1.4, 9.5), bevel=0.04)  # Cavern pillar seen through fore-left window!
add_bevel_box(bm_pier, (-9.2, 8.5, 1.0), (1.4, 1.4, 9.5), bevel=0.04)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (-8.5, 5.5, 11.5), (8.0, 22.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K25_ChasmSky", m_sky, auto_uv=False)
# Tiny warm glowing lower chasm brazier visible far below left window!
ld_lw = bpy.data.lights.new("K25_ChasmWarmHint", 'POINT'); ld_lw.color = (1.0, 0.48, 0.10); ld_lw.energy = 850.0; ld_lw.shadow_soft_size = 0.4
lo_lw = bpy.data.objects.new(ld_lw.name, ld_lw); lo_lw.location = (-8.5, 2.8, 0.45); bpy.context.collection.objects.link(lo_lw)

# 3. RIGHT WALL HERO: 2 COLOSSAL STACKED BOLTED FLANGED VERDIGRIS-COPPER PIPES SWEEPING OVERHEAD!
for px, pz, pr in ((HW - 0.58, 2.35, 0.56), (HW - 1.38, 3.85, 0.50)):
    add_cyl_between(bm_cop, (px, Y0 - 0.5, pz), (px, Y_DOOR - 0.2, pz - 0.20), pr, pr*0.88, segs=26)
    yf = -3.8
    while yf < Y_DOOR - 0.5:
        t = (yf - Y0) / (Y_DOOR - Y0); pz_c = pz - 0.20*t; pr_c = pr * (1.0 - 0.12*t)
        add_cyl_between(bm_cop, (px, yf - 0.08, pz_c), (px, yf + 0.08, pz_c), pr_c*1.16, pr_c*1.16, segs=26)
        for bi in range(12):
            a = math.tau*bi/12
            add_cyl_between(bm_iron, (px + math.cos(a)*pr_c*1.08, yf - 0.12, pz_c + math.sin(a)*pr_c*1.08),
                            (px + math.cos(a)*pr_c*1.08, yf + 0.12, pz_c + math.sin(a)*pr_c*1.08), 0.028, 0.028, 6)
        yf += 1.65

# 4. FAR BACK CLOSED MONUMENTAL RIVETED VERDIGRIS-BRONZE DOUBLE VAULT DOOR!
add_bevel_box(bm_arch, (0.0, Y_DOOR + 0.4, 3.2), (8.5, 0.9, 7.5), bevel=0.0)
DW = 2.15; DH = 4.25
add_bevel_box(bm_cop, (0.0, Y_DOOR - 0.05, DH*0.5), (DW*2.0, 0.26, DH), bevel=0.02)
add_bevel_box(bm_cop, (0.0, Y_DOOR - 0.18, DH*0.5), (0.24, 0.14, DH), bevel=0.015)
for hz in (0.95, 2.15, 3.35):
    add_bevel_box(bm_cop, (0.0, Y_DOOR - 0.18, hz), (DW*1.96, 0.14, 0.26), bevel=0.015)
# Heavy horizontal iron slide-bolt bar & vertical locking chains!
add_bevel_box(bm_iron, (0.0, Y_DOOR - 0.28, 1.85), (3.45, 0.14, 0.16), bevel=0.015)
add_chain(bm_iron, (0.0, Y_DOOR - 0.26, 0.8), (0.0, Y_DOOR - 0.26, 4.1), 0.14, 0.022)

# 5. WET PUDDLE FLAGSTONE FLOOR & DIAGONAL WINDOW LIGHT SHAFTS!
add_bevel_box(bm_fl, (0.0, 5.5, -0.10), (8.5, 26.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, Y_DOOR, z=0.0, seed=2501)
finish_bm(bm_fl, "K25_WetFlagstones", m_floor, uv_scale=0.38)

finish_bm(bm_arch, "K25_GalleryVault", m_stone, uv_scale=0.34)
finish_bm(bm_pier, "K25_WindowArches", m_pier,  uv_scale=0.40)
finish_bm(bm_cop,  "K25_HeroPipesDoor", m_copper, smooth=True, uv_scale=0.52)
finish_bm(bm_iron, "K25_BoltsChains",   m_iron,   smooth=True, uv_scale=1.0)

# Diagonal icy-cyan daylight beams pouring through all 3 left viewing windows + centered cool vault bounce!
for wy in (0.2, 6.2, 12.2):
    add_spot_light(f"K25_WinRay_{int(wy)}", (-8.2, wy, 7.2), (2.2, wy + 1.2, 1.4), 56000.0,
                   color=(0.48, 0.88, 1.0), angle_deg=54, blend=0.68, radius=1.2)
add_area_light("K25_PipesAndVaultFill", (0.0, 2.0, 4.4), (0.6, 3.5, 1.5), 2200.0,
               color=(0.42, 0.84, 0.96), size=6.0)
add_area_light("K25_DoorCoolWash", (0.0, 11.0, 4.2), (0.0, Y_DOOR, 2.0), 2600.0,
               color=(0.44, 0.86, 0.98), size=5.5)

bm_v = bmesh.new(); add_bevel_box(bm_v, (-2.5, 5.5, 2.8), (13.0, 22.0, 7.2), bevel=0.0)
finish_bm(bm_v, "K25_WindowMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.55), (0.0, Y_DOOR, 1.95), lens=15.5)
save_and_render("K25", "K25_L2_环壁观声石廊与铜管检修廊")
