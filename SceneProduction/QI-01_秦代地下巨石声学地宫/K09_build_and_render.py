"""
K09_清音堂至西钟井北耳廊 — AAA 1-to-1 Production Build & Render (v56.0)
Bespoke 1-to-1 geometry matching concept art:
- Heavy rusticated barrel-vaulted stone corridor with battered trapezoidal megalith piers & ribs
- Side walls feature distinctive trapezoidal battered dark doorways capped by bolted verdigris-copper lintel beams
- SIGNATURE HERO (Ceiling): Colossal riveted flanged verdigris-copper acoustic pipe suspended on heavy iron
  chains running dead-center down the entire vault crown straight into the far chasm!
- SIGNATURE VISTA (Far Chasm): Opens into the misty cyan West Bell Shaft (西钟井) where a GIANT embossed
  verdigris-bronze Qin Great Bell hangs on colossal iron chains above a foggy subterranean pit!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K09", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K09_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.28)
m_pier   = make_stone_mat("K09_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.24)
m_floor  = make_wet_floor_mat("K09_WetFloor", moss=0.48, puddle_rough=0.034, val=0.15)
m_rubble = make_stone_mat("K09_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.50))
m_copper = make_metal_mat("K09_CopperPipe", "green_metal_rust", scale=0.52, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.64, rough_min=0.26, rough_max=0.60)
m_bell   = make_metal_mat("K09_GreatBell", "green_metal_rust", scale=0.45, val=0.46, tint=(0.26, 0.68, 0.60), metal=0.72, relief_name="qin_bell_relief_2k.png")
m_iron   = make_metal_mat("K09_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_ember  = make_ember_mat("K09_Ember", strength=4.8)
m_sky    = make_sky_mat("K09_ShaftSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K09_ShaftMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 4.6; Y0, Y_OUT = -5.5, 19.5
Z_SPR = 3.85; RX_V = HW; RZ_V = 3.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_bell = bmesh.new(); bm_iron = bmesh.new()
bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D VOUSSOIR STONE BARREL VAULT CORRIDOR (Y = -5.5 .. 19.5)
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_OUT, n_ring=20, course_y=1.18, seed=910)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (12.0, 1.0, 10.0), bevel=0.0)

# Battered Megalith Wall Piers & 3D Voussoir Transverse Vault Ribs
PIER_YS = [-1.8, 5.2, 11.8, 17.8]
for py in PIER_YS:
    add_voussoir_arch(bm_pier, py, RX_V - 0.24, RZ_V - 0.24, Z_SPR, depth=0.76, thick=0.52, n_stones=19, seed=920+int(py+10))
    for sx in (-1, 1):
        # Tapered battered pier blocks stepping inward slightly toward top!
        for ti, (z_c, w_x) in enumerate([(0.6, 1.35), (1.7, 1.20), (2.8, 1.06), (3.7, 0.94)]):
            add_bevel_box(bm_pier, (sx*(HW - w_x*0.35), py, z_c), (w_x, 1.25 - ti*0.06, 1.05), bevel=0.03)

# Side Walls with Trapezoidal Battered Dark Doorways capped by Bolted Verdigris-Copper Lintels!
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 1.8), 7.0, 2.2), (0.6, 26.0, 5.0), bevel=0.0)
    add_bevel_box(bm_arch, (sx*(HW + 0.5), 7.0, 3.65), (1.1, 26.0, 1.1), bevel=0.02)
    for yc in (1.7, 8.5, 14.8):
        # Two battered inward-leaning trapezoidal jamb posts!
        add_bevel_box(bm_pier, (sx*(HW - 0.05), yc - 1.55, 1.55), (0.85, 0.55, 3.35), rot_euler=(-0.18, 0, 0), bevel=0.03)
        add_bevel_box(bm_pier, (sx*(HW - 0.05), yc + 1.55, 1.55), (0.85, 0.55, 3.35), rot_euler=( 0.18, 0, 0), bevel=0.03)
        # Bolted riveted verdigris-copper lintel beam spanning across top of battered doorway!
        add_bevel_box(bm_cop,  (sx*(HW - 0.25), yc, 3.15), (0.42, 3.85, 0.44), bevel=0.02)
        for ri in range(6):
            ry = yc - 1.5 + 3.0 * ri / 5.0
            add_cyl_between(bm_iron, (sx*(HW - 0.44), ry, 3.15), (sx*(HW - 0.52), ry, 3.15), 0.055, 0.048, 8)
        # Wall blocks flanking doorway up to piers
        add_bevel_box(bm_arch, (sx*(HW + 0.45), yc - 2.45, 1.75), (0.95, 1.4, 3.6), bevel=0.02)
        add_bevel_box(bm_arch, (sx*(HW + 0.45), yc + 2.45, 1.75), (0.95, 1.4, 3.6), bevel=0.02)

# 2. SIGNATURE HERO: COLOSSAL SUSPENDED FLANGED RIVETED COPPER ACOUSTIC PIPE DOWN VAULT CROWN!
PZ_PIPE = 6.35; PR_PIPE = 0.72
add_cyl_between(bm_cop, (0.0, Y0 - 0.5, PZ_PIPE), (0.0, 21.8, PZ_PIPE - 0.45), PR_PIPE, PR_PIPE*0.92, segs=28)
yf = -3.8
while yf < 20.5:
    t = (yf - Y0) / (21.8 - Y0)
    pz_c = PZ_PIPE - 0.45 * t; pr_c = PR_PIPE * (1.0 - 0.08 * t)
    # Bolted flange collar ring
    add_cyl_between(bm_cop, (0.0, yf - 0.09, pz_c), (0.0, yf + 0.09, pz_c), pr_c*1.15, pr_c*1.15, segs=28)
    for bi in range(14):
        a = math.tau*bi/14
        add_cyl_between(bm_iron, (math.cos(a)*pr_c*1.08, yf - 0.13, pz_c + math.sin(a)*pr_c*1.08),
                        (math.cos(a)*pr_c*1.08, yf + 0.13, pz_c + math.sin(a)*pr_c*1.08), 0.030, 0.030, 6)
    # Iron suspension chains hanging pipe from barrel vault crown!
    if int(round((yf + 3.8)/1.85)) % 2 == 0:
        for sx in (-1, 1):
            add_chain(bm_iron, (sx*pr_c*0.85, yf, pz_c + pr_c*0.5), (sx*pr_c*1.15, yf, Z_SPR + RZ_V - 0.05), 0.18, 0.024)
    yf += 1.85

# 3. FAR MISTY WEST BELL SHAFT + COLOSSAL SUSPENDED EMBOSSED BRONZE GREAT BELL! (Y = 20.0 .. 38.0)
SH_Y = 27.5
# Rocky chasm walls & deep pit surround
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*8.5, 29.0, 4.5), (2.2, 20.0, 22.0), bevel=0.05)
    # Low stone railing guarding chasm drop at end of corridor (Y = 20.2)
    add_bevel_box(bm_pier, (sx*2.65, 20.2, 0.55), (3.2, 0.42, 1.10), bevel=0.025)
add_bevel_box(bm_arch, (0.0, 38.5, 4.5), (20.0, 1.5, 24.0), bevel=0.0)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, SH_Y, 15.5), (12.0, 12.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K09_ShaftSky", m_sky, auto_uv=False)

# GIANT SUSPENDED QIN GREAT BELL HANGING OVER THE MISTY CHASM!
BZ_BOT = 2.65; BZ_TOP = 6.85
# Scalloped flared bronze bell body + embossed collar bands + suspension loop
add_cyl_between(bm_bell, (0.0, SH_Y, BZ_BOT), (0.0, SH_Y, BZ_BOT + 1.2), 2.45, 2.05, 32)
add_cyl_between(bm_bell, (0.0, SH_Y, BZ_BOT + 1.2), (0.0, SH_Y, BZ_TOP), 2.05, 1.38, 32)
add_cyl_between(bm_bell, (0.0, SH_Y, BZ_TOP), (0.0, SH_Y, BZ_TOP + 0.95), 0.65, 0.42, 20)
for fz, fr in ((BZ_BOT + 0.2, 2.52), (BZ_BOT + 1.4, 2.08), (BZ_BOT + 3.2, 1.65)):
    add_cyl_between(bm_bell, (0.0, SH_Y, fz - 0.08), (0.0, SH_Y, fz + 0.08), fr, fr, 32)
# Colossal diagonal iron suspension chains anchoring the Great Bell!
for sx in (-1, 1):
    add_chain(bm_iron, (sx*1.55, SH_Y - 0.4, BZ_TOP - 0.2), (sx*4.8, SH_Y - 1.5, 11.8), 0.26, 0.042)
    add_chain(bm_iron, (sx*0.45, SH_Y, BZ_TOP + 0.8), (sx*0.55, SH_Y, 14.5), 0.26, 0.045)

# 4. WET MOSSY FLAGSTONE FLOOR, FAR BRAZIERS & RUBBLE
add_bevel_box(bm_fl, (0.0, 7.5, -0.10), (11.5, 28.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, 20.4, z=0.0, seed=901)
finish_bm(bm_fl, "K09_WetFlagstones", m_floor, uv_scale=0.36)

add_brazier(bm_iron, bm_emb, bm_flm, (-3.45, 19.6, 0.0), scale=0.82, light_power=520.0, idx=1)
add_brazier(bm_iron, bm_emb, bm_flm, ( 3.45, 19.6, 0.0), scale=0.82, light_power=520.0, idx=2)

bm_rub = bmesh.new()
add_rubble(bm_rub, -3.5, 4.0, 0.9, 3.0, count=16, z=0.0, seed=91)
add_rubble(bm_rub,  3.5, 5.0, 0.9, 3.0, count=14, z=0.0, seed=92)
finish_bm(bm_rub, "K09_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K09_VaultAndShaft", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K09_BatteredPiers", m_pier, uv_scale=0.36)
finish_bm(bm_cop,  "K09_HeroPipeAndLintels", m_copper, smooth=True, uv_scale=0.52)
finish_bm(bm_bell, "K09_GiantGreatBell", m_bell, smooth=True, uv_scale=0.45)
finish_bm(bm_iron, "K09_ChainsHardware", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K09_Embers", m_ember, auto_uv=False)

# 5. CHASM BACKLIGHTING & VOLUMETRIC MIST (dramatic silhouette on Great Bell & specular gleam on overhead copper pipe!)
add_spot_light("K09_ShaftSkySpot", (0.0, SH_Y, 14.5), (0.0, SH_Y - 1.5, 2.0), 165000.0,
               color=(0.50, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.8)
add_area_light("K09_ShaftBackGlow", (0.0, SH_Y - 3.5, 6.2), (0.0, 2.0, 3.2), 7500.0,
               color=(0.46, 0.90, 1.0), size=9.0, glossy=True)
add_area_light("K09_PipeGrazingFill", (0.0, 6.0, 2.2), (0.0, 6.0, 6.5), 1800.0,
               color=(0.36, 0.80, 0.92), size=7.0)
add_area_light("K09_FrontCaveBounce", (0.0, 0.0, 5.4), (0.0, 3.5, 1.8), 1350.0,
               color=(0.34, 0.72, 0.88), size=6.0)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, SH_Y - 2.0, 5.2), (20.0, 22.0, 16.0), bevel=0.0)
finish_bm(bm_v, "K09_BellShaftMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.85), (0.0, SH_Y, 3.85), lens=15.5)
save_and_render("K09", "K09_清音堂至西钟井北耳廊")
