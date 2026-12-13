"""
K11_东司声署至铜车甬道阶廊 — AAA 1-to-1 Production Build & Render (v58.0)
Bespoke 1-to-1 geometry matching concept art:
- Ascending rough-hewn stone barrel-vault corridor split down the middle:
  LEFT half: wide wet mossy weathered stone ceremonial stairs climbing upward
  RIGHT half (SIGNATURE HERO): raised riveted verdigris-copper flanged chariot ramp track with
  twin low bolted bronze guard curbs ascending straight toward the misty Chariot Hall!
- Giant forged-iron mooring rings mounted on heavy iron wall plates + blazing wall torch sconces along both walls
- Opens at the top into the misty icy-cyan East Bronze Chariot Hall crossed by a high stone beam & cyan god-rays!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K11", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K11_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.52, 0.62), moss=0.30)
m_pier   = make_stone_mat("K11_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.52, 0.60), moss=0.24)
m_floor  = make_wet_floor_mat("K11_WetFloor", moss=0.46, puddle_rough=0.036, val=0.15)
m_rubble = make_stone_mat("K11_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.50))
m_copper = make_metal_mat("K11_RampCopper", "green_metal_rust", scale=0.58, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.66)
m_iron   = make_metal_mat("K11_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K11_Ember", strength=4.8)
m_sky    = make_sky_mat("K11_HallSky", color=(0.58, 0.90, 1.0), strength=24.0)
m_mist   = make_vol_mat("K11_HallMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.58)

HW = 4.6; Y0, Y_TOP = -5.5, 22.0; Z_TOP = 3.8
RX_V = HW; RZ_V = 3.85

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. REAL 3D VOUSSOIR ASCENDING BARREL VAULT + 3D ASHLAR SIDE WALLS!
add_voussoir_vault(bm_arch, RX_V, RZ_V, 3.45, Y0, Y_TOP, n_ring=20, course_y=1.22, seed=1110, z_slope=Z_TOP)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (12.0, 1.0, 10.5), bevel=0.0)

# Side Walls + 3D Ashlar Stone Courses + 3D Voussoir Arch Ribs
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 9.0, 5.2), (1.0, 30.0, 12.0), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, Y_TOP, 0.0, 7.2, course_h=0.60, block_l=1.18, depth=0.38, seed=1120+sx)
for py in (2.5, 9.5, 16.5, 21.5):
    z_sp = 3.45 + Z_TOP * max(0.0, (py - Y0) / (Y_TOP - Y0))
    add_voussoir_arch(bm_pier, py, RX_V - 0.24, RZ_V - 0.24, z_sp, depth=0.76, thick=0.52, n_stones=19, seed=1130+int(py))
    for sx in (-1, 1):
        add_bevel_box(bm_pier, (sx*(HW - 0.38), py, z_sp*0.52), (1.05, 1.25, z_sp + 0.5), bevel=0.03)

# 2. SPLIT FLOOR: LEFT STONE STAIRCASE + RIGHT RIVETED BRONZE-CURBED CHARIOT RAMP!
# Left half (X = -HW .. -0.35): wide ascending wet stone staircase!
add_flagstones(bm_fl, -HW, -0.35, Y0, -1.5, z=0.0, seed=1101)
add_stone_stairs(bm_fl, -HW + 0.1, -0.35, -1.5, Y_TOP, 0.0, Z_TOP, n_steps=20, seed=1102)
# Right half (X = +0.15 .. +3.25): smooth sloping flagstone Bronze Chariot Ramp + Twin Riveted Verdigris-Copper Curbs!
RAMP_L = 0.05; RAMP_R = 3.05
pitch = math.atan2(Z_TOP, Y_TOP + 1.5)
ramp_len = math.hypot(Y_TOP + 1.5, Z_TOP)
# Sloping ramp pavement slab
add_bevel_box(bm_fl, (0.5*(RAMP_L+RAMP_R), 0.5*(-1.5+Y_TOP), Z_TOP*0.5 - 0.15),
              (RAMP_R - RAMP_L + 0.2, ramp_len + 0.4, 0.42), rot_euler=(pitch, 0, 0), bevel=0.02)
# Individual sloping stone pavers along chariot ramp!
rng = random.Random(1105)
for ri in range(22):
    t = (ri + 0.5) / 22.0; ym = -1.5 + (Y_TOP + 1.5) * t; zm = Z_TOP * t
    for ci in range(3):
        xc = RAMP_L + 0.18 + (RAMP_R - RAMP_L - 0.36) * (ci + 0.5) / 3.0
        add_bevel_box(bm_fl, (xc, ym, zm + rng.uniform(-0.008, 0.008)), (0.86, 1.02, 0.08), rot_euler=(pitch, 0, 0), bevel=0.015)

# Twin Low Bolted Riveted Verdigris-Copper Guard Curbs framing the Chariot Ramp!
for rx in (RAMP_L - 0.18, RAMP_R + 0.18):
    # Main sloping riveted copper curb beam
    add_bevel_box(bm_cop, (rx, 0.5*(-1.5+Y_TOP), Z_TOP*0.5 + 0.36), (0.36, ramp_len + 0.5, 0.68), rot_euler=(pitch, 0, 0), bevel=0.028)
    # Beveled flared front ramp nose
    add_bevel_box(bm_cop, (rx, -2.15, 0.12), (0.36, 1.15, 0.52), rot_euler=(0.45, 0, 0), bevel=0.025)
    # 3D flange ribs & bolts every 1.2m up the chariot ramp!
    for bi in range(18):
        t = (bi + 0.3) / 18.0; ym = -1.5 + (Y_TOP + 1.5) * t; zm = Z_TOP * t + 0.38
        add_bevel_box(bm_cop, (rx, ym, zm), (0.44, 0.14, 0.74), rot_euler=(pitch, 0, 0), bevel=0.015)
        add_cyl_between(bm_iron, (rx - 0.24, ym, zm + 0.15), (rx + 0.24, ym, zm + 0.15), 0.032, 0.032, 6)

# 3. GIANT FORGED-IRON MOORING RINGS ON WALL PLATES + BLAZING WALL TORCH SCONCES!
for sx in (-1, 1):
    for ry, rz in [(-1.0, 2.25), (1.8, 2.65), (6.5, 3.25)]:
        wx = sx * (HW - 0.08)
        add_bevel_box(bm_iron, (wx, ry, rz), (0.14, 0.52, 0.56), bevel=0.02)
        # Heavy hanging iron ring torus (cap=False smooth!)
        rc = Vector((wx - sx*0.18, ry, rz - 0.26)); rr = 0.26
        for k in range(16):
            a0 = math.tau*k/16; a1 = math.tau*(k+1)/16
            add_cyl_between(bm_iron, rc + Vector((0, rr*math.cos(a0), rr*math.sin(a0))),
                            rc + Vector((0, rr*math.cos(a1), rr*math.sin(a1))), 0.048, 0.048, 8, cap=False)

for idx, (sx, sy) in enumerate([(-1, 4.8), (1, 4.8), (-1, 11.8), (1, 11.8), (-1, 18.2), (1, 18.2)]):
    sz = 2.15 + Z_TOP * max(0.0, (sy + 1.5) / (Y_TOP + 1.5))
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (sx*(HW - 0.58), sy, sz), wall_dir=(-sx, 0, 0), scale=0.88, light_power=520.0, idx=idx)

# 4. FAR MISTY EAST BRONZE CHARIOT HALL AT TOP OF RAMP (Y = 22.0 .. 38.0)!
add_bevel_box(bm_fl, (0.0, 29.5, Z_TOP - 0.2), (18.0, 16.0, 0.4), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*8.5, 30.0, Z_TOP + 5.5), (1.2, 18.0, 14.0), bevel=0.0)
    add_bevel_box(bm_pier, (sx*5.2, 26.5, Z_TOP + 4.5), (1.6, 1.8, 9.5), bevel=0.04)
add_bevel_box(bm_arch, (0.0, 38.5, Z_TOP + 5.5), (18.0, 1.2, 14.0), bevel=0.0)
# High cross-stone gantry beam silhouetted in misty skylight rays!
add_bevel_box(bm_pier, (0.0, 26.5, Z_TOP + 6.4), (12.0, 0.95, 0.95), bevel=0.03)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, 28.0, Z_TOP + 12.5), (10.0, 10.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K11_FarHallSky", m_sky, auto_uv=False)

bm_rub = bmesh.new()
add_rubble(bm_rub, -2.8, 3.2, 1.2, 2.0, count=14, z=0.85, seed=111)
finish_bm(bm_rub, "K11_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K11_VaultAndHall", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K11_RibsAndBeams", m_pier, uv_scale=0.36)
finish_bm(bm_fl,   "K11_StairsAndRamp", m_floor, uv_scale=0.36)
finish_bm(bm_cop,  "K11_CopperRampCurbs", m_copper, smooth=False, uv_scale=0.58)
finish_bm(bm_iron, "K11_RingsSconces", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K11_Embers", m_ember, auto_uv=False)

add_spot_light("K11_FarHallSpot", (0.0, 28.0, Z_TOP + 11.8), (0.0, 25.0, Z_TOP), 145000.0,
               color=(0.48, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.6)
add_area_light("K11_FarBackGlow", (0.0, 24.5, Z_TOP + 5.2), (0.0, 4.0, 2.2), 5200.0,
               color=(0.44, 0.88, 1.0), size=8.0)
add_area_light("K11_FrontRampFill", (0.0, 1.5, 5.2), (0.0, 4.0, 1.2), 1450.0,
               color=(0.36, 0.74, 0.90), size=6.0)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 26.5, Z_TOP + 5.0), (18.0, 20.0, 14.0), bevel=0.0)
finish_bm(bm_v, "K11_FarMist", m_mist, auto_uv=False)

setup_camera((0.35, -4.55, 1.75), (0.15, 25.0, Z_TOP + 2.45), lens=15.5)
save_and_render("K11", "K11_东司声署至铜车甬道阶廊")
