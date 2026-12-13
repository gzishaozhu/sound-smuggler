"""
K23_B2_东西横贯泄洪石拱主暗渠 — AAA 1-to-1 Production Build & Render (v70.0)
Bespoke 1-to-1 geometry matching concept art:
- Monumental barrel-vaulted subterranean flood culvert canal with dark mirror water running dead-center
  between twin wet mossy flagstone maintenance walkways
- SIGNATURE HERO (Midground): Low flat stone & riveted bronze-clamped single-arch footbridge spanning
  across the dark flood canal!
- SIGNATURE HERO (Ceiling): Colossal riveted flanged verdigris-copper acoustic/ventilation pipe suspended
  on iron chains running down the vault crown straight to the far floodgate!
- SIGNATURE VISTA (Far End): Massive riveted verdigris-bronze flood sluice gate suspended on heavy vertical
  iron chains bathed in luminous icy-cyan mist, flanked by 6 blazing wall torch sconces reflecting in the canal!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K23", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K23_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.30)
m_pier   = make_stone_mat("K23_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.24)
m_floor  = make_wet_floor_mat("K23_WetLedge", moss=0.46, puddle_rough=0.036, val=0.15)
m_water  = make_mirror_water_mat("K23_CulvertWater")
m_copper = make_metal_mat("K23_CopperPipeGate", "green_metal_rust", scale=0.52, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.64, rough_min=0.26, rough_max=0.60)
m_iron   = make_metal_mat("K23_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K23_Ember", strength=4.8)
m_sky    = make_sky_mat("K23_GateSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K23_CulvertMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 4.6; CANAL_HW = 2.05; Y0, Y_GATE = -5.5, 24.5
Z_SPR = 3.95; RX_V = HW; RZ_V = 4.05

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D VOUSSOIR BARREL VAULT + 3D ASHLAR FLOOD CULVERT TUNNEL
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_GATE, n_ring=20, course_y=1.22, seed=2310)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (12.0, 1.0, 10.5), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 9.5, 2.2), (1.0, 32.0, 4.8), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, Y_GATE, 0.1, Z_SPR + 0.1, course_h=0.60, block_l=1.18, depth=0.38, seed=2320+sx)

for py in (4.8, 12.2, 19.2):
    add_voussoir_arch(bm_pier, py, RX_V - 0.22, RZ_V - 0.22, Z_SPR, depth=0.76, thick=0.52, n_stones=19, seed=2330+int(py))
    for sx in (-1, 1):
        add_bevel_box(bm_pier, (sx*(HW - 0.35), py, 2.0), (1.05, 1.25, 4.2), bevel=0.03)

# 2. CENTRAL DARK FLOOD CANAL + TWIN WET FLAGSTONE WALKWAY LEDGES!
for sx in (-1, 1):
    lx = sx * (CANAL_HW + (HW - CANAL_HW)*0.5)
    lw = HW - CANAL_HW + 0.2
    add_bevel_box(bm_fl, (lx, 9.5, -0.35), (lw, 32.0, 0.85), bevel=0.025)
    add_flagstones(bm_fl, min(sx*CANAL_HW, sx*HW), max(sx*CANAL_HW, sx*HW), Y0, Y_GATE, z=0.08, seed=2301+sx)
    # Beveled inner canal stone coping curb
    add_bevel_box(bm_pier, (sx*(CANAL_HW + 0.14), 9.5, 0.14), (0.34, 31.0, 0.18), bevel=0.02)

bm_wat = bmesh.new()
for v in [(-CANAL_HW-0.1, Y0, -0.22), (CANAL_HW+0.1, Y0, -0.22), (CANAL_HW+0.1, Y_GATE+2.0, -0.22), (-CANAL_HW-0.1, Y_GATE+2.0, -0.22)]:
    bm_wat.verts.new(v)
bm_wat.faces.new(bm_wat.verts)
finish_bm(bm_wat, "K23_MirrorCanalWater", m_water, auto_uv=False)

# 3. HERO MIDGROUND LOW STONE & RIVETED BRONZE-CLAMPED FOOTBRIDGE SPANNING THE FLOOD CANAL! (Y = 7.6)
BY_BR = 7.6
# Low flat arched stone bridge spanning X = -CANAL_HW-0.3 .. +CANAL_HW+0.3
for k in range(14):
    t0 = -1.0 + 2.0*k/14; t1 = -1.0 + 2.0*(k+1)/14
    x0 = t0 * (CANAL_HW + 0.25); x1 = t1 * (CANAL_HW + 0.25)
    zb0 = 0.82 - 0.65*(t0*t0); zb1 = 0.82 - 0.65*(t1*t1)
    add_bevel_box(bm_pier, (0.5*(x0+x1), BY_BR, 0.5*(zb0 + 1.32)), (abs(x1-x0)+0.06, 1.45, max(0.32, 1.32 - zb0)), bevel=0.025)
# Riveted verdigris-copper bridge clamp brackets & central bronze seam straps!
for bx in (-1.95, 1.95):
    add_bevel_box(bm_cop, (bx, BY_BR - 0.74, 1.12), (0.58, 0.10, 0.44), bevel=0.015)
    for dy_r in (-0.12, 0.12):
        add_cyl_between(bm_iron, (bx + dy_r, BY_BR - 0.78, 1.12), (bx + dy_r, BY_BR - 0.84, 1.12), 0.032, 0.032, 6)
add_bevel_box(bm_cop, (-3.15, BY_BR - 0.74, 1.12), (1.8, 0.10, 0.26), bevel=0.015)
add_bevel_box(bm_cop, ( 3.15, BY_BR - 0.74, 1.12), (1.8, 0.10, 0.26), bevel=0.015)

# 4. COLOSSAL SUSPENDED CEILING COPPER PIPE + FAR MASSIVE RIVETED BRONZE FLOOD SLUICE GATE!
PZ_P = 6.45; PR_P = 0.64
add_cyl_between(bm_cop, (0.0, Y0 - 0.5, PZ_P), (0.0, 21.8, PZ_P - 0.45), PR_P, PR_P*0.92, segs=26)
yf = -3.6
while yf < 20.8:
    t = (yf - Y0) / (21.8 - Y0); pz_c = PZ_P - 0.45*t; pr_c = PR_P * (1.0 - 0.08*t)
    add_cyl_between(bm_cop, (0.0, yf - 0.08, pz_c), (0.0, yf + 0.08, pz_c), pr_c*1.16, pr_c*1.16, segs=26)
    if int(round((yf + 3.6)/1.85)) % 2 == 0:
        for sx in (-1, 1):
            add_chain(bm_iron, (sx*pr_c*0.85, yf, pz_c+pr_c*0.5), (sx*pr_c*1.1, yf, Z_SPR+RZ_V-0.05), 0.18, 0.024)
    yf += 1.85

# Far Monumental Riveted Bronze Flood Sluice Gate hanging on vertical iron chains in glowing cyan shaft!
add_bevel_box(bm_cop, (0.0, Y_GATE, 2.35), (6.4, 0.42, 4.45), bevel=0.03)
for hz in (0.65, 1.85, 3.05, 4.25):
    add_bevel_box(bm_cop, (0.0, Y_GATE - 0.24, hz), (6.3, 0.14, 0.26), bevel=0.015)
for gx in (-2.4, -1.2, 0.0, 1.2, 2.4):
    add_bevel_box(bm_cop, (gx, Y_GATE - 0.24, 2.35), (0.24, 0.14, 4.40), bevel=0.015)
for sx in (-1, 1):
    add_chain(bm_iron, (sx*2.15, Y_GATE - 0.22, 4.45), (sx*2.15, Y_GATE - 0.22, 10.5), 0.22, 0.036)
    add_bevel_box(bm_pier, (sx*3.65, Y_GATE - 0.15, 4.2), (1.4, 1.2, 8.8), bevel=0.03)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, Y_GATE - 2.2, 10.2), (8.5, 6.5, 0.2), bevel=0.0)
sky_o = finish_bm(bm_sky, "K23_GateShaftSky", m_sky, auto_uv=False)
sky_o.visible_glossy = False

# 5. SIX BLAZING WALL TORCH SCONCES REFLECTING IN DARK CANAL + LIGHTING!
for idx, (sx, sy) in enumerate([(-1, 4.5), (1, 4.5), (-1, 11.8), (1, 11.8), (-1, 18.8), (1, 18.8)]):
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (sx*(HW - 0.65), sy, 2.45), wall_dir=(-sx, 0, 0), scale=0.88, light_power=540.0, idx=idx)

finish_bm(bm_arch, "K23_CulvertTunnel", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K23_BridgeAndRibs", m_pier,  uv_scale=0.36)
finish_bm(bm_fl,   "K23_WalkwayLedges", m_floor, uv_scale=0.36)
finish_bm(bm_cop,  "K23_PipeGateClamps", m_copper, smooth=True, uv_scale=0.52)
finish_bm(bm_iron, "K23_ChainsSconces",  m_iron,   smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K23_Embers",         m_ember,  auto_uv=False)

add_spot_light("K23_GateShaftSpot", (0.0, Y_GATE - 2.2, 9.8), (0.0, Y_GATE, 1.5), 145000.0,
               color=(0.48, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.5)
add_area_light("K23_GateFaceKey", (0.0, Y_GATE - 6.5, 4.2), (0.0, Y_GATE, 2.4), 9500.0,
               color=(0.46, 0.90, 1.0), size=6.5, glossy=True)
add_area_light("K23_GateBackGlow", (0.0, Y_GATE - 4.0, 4.8), (0.0, 2.0, 2.2), 4200.0,
               color=(0.44, 0.88, 1.0), size=8.0)
add_area_light("K23_FrontCulvertBounce", (0.0, 1.5, 5.2), (0.0, 4.5, 1.4), 1400.0,
               color=(0.36, 0.74, 0.90), size=6.0)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, Y_GATE - 3.5, 4.2), (14.0, 18.0, 11.0), bevel=0.0)
finish_bm(bm_v, "K23_GateMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.55), (0.0, Y_GATE, 2.55), lens=15.5)
save_and_render("K23", "K23_B2_东西横贯泄洪石拱主暗渠")
