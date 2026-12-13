"""
K19_北后壁至东配重井潜行暗廊 — AAA 1-to-1 Production Build & Render (v66.0)
Bespoke 1-to-1 geometry matching concept art:
- Damp rough-hewn stone barrel-vault stealth corridor with wet mirror puddle flagstones & curb stones
- SIGNATURE HERO (Right Wall): Colossal bolted flanged riveted verdigris-copper pipe mounted high along
  the right wall sweeping from extreme foreground-right straight toward the far doors!
- Left recessed glowing wall lamp niche + half-cracked open monumental riveted bronze double vault doors
  revealing warm amber glow inside, bathed by a dramatic icy-cyan ceiling breach light shaft right above the doors!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K19", samples=104, exposure=0.22)

m_stone  = make_stone_mat("K19_Stone", "old_stone_wall", scale=0.34, val=0.20, tint=(0.34, 0.56, 0.64), moss=0.32)
m_pier   = make_stone_mat("K19_Pier", "defense_wall", scale=0.40, val=0.22, tint=(0.36, 0.54, 0.62), moss=0.26)
m_floor  = make_wet_floor_mat("K19_WetFloor", moss=0.56, puddle_rough=0.028, val=0.16)
m_copper = make_metal_mat("K19_CopperPipeDoor", "green_metal_rust", scale=0.52, val=0.60, tint=(0.28, 0.82, 0.70), metal=0.64, rough_min=0.24, rough_max=0.54)
m_iron   = make_metal_mat("K19_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K19_Ember", strength=6.5)
m_sky    = make_sky_mat("K19_BreachSky", color=(0.68, 0.94, 1.0), strength=28.0)
m_mist   = make_vol_mat("K19_BreachMist", color=(0.52, 0.90, 1.0), density=0.030, scale=0.90)

HW = 3.2; Y0, Y_DOOR = -5.5, 16.5; Z_SPR = 2.85; RX_V = HW; RZ_V = 2.95

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new()

# 1. REAL 3D VOUSSOIR STONE BARREL VAULT + 3D CYCLOPEAN ASHLAR STONE WALLS!
add_voussoir_vault(bm_arch, RX_V, RZ_V, Z_SPR, Y0, Y_DOOR + 4.0, n_ring=18, course_y=1.10, seed=1910)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 3.2), (8.5, 1.0, 7.5), bevel=0.0)
add_bevel_box(bm_arch, (0.0, Y_DOOR + 4.5, 3.2), (9.5, 1.0, 7.5), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 7.5, 1.6), (0.6, 27.0, 3.6), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, Y_DOOR + 3.0, 0.45, Z_SPR + 0.1, course_h=0.56, block_l=1.08, depth=0.36, seed=1920+sx)
    add_bevel_box(bm_pier, (sx*(HW - 0.14), 7.5, 0.24), (0.44, 26.5, 0.48), bevel=0.025)
    add_bevel_box(bm_pier, (sx*(HW - 0.10), 7.5, 2.85), (0.38, 26.5, 0.28), bevel=0.02)

# Midground stone voussoir arch ribs framing the doorway vista
for ry in (9.5, 15.8):
    add_voussoir_arch(bm_pier, ry, RX_V - 0.22, RZ_V - 0.22, Z_SPR, depth=0.68, thick=0.46, n_stones=17, seed=1930+int(ry))
    for sx in (-1, 1):
        add_bevel_box(bm_pier, (sx*(HW - 0.26), ry, 1.5), (0.72, 0.88, 3.1), bevel=0.03)

# 2. SIGNATURE HERO: COLOSSAL BOLTED FLANGED COPPER PIPE MOUNTED HIGH ON RIGHT WALL!
PX = HW - 0.62; PZ = 2.45; PR = 0.58
add_cyl_between(bm_cop, (PX, Y0 - 0.5, PZ), (PX, 15.6, PZ - 0.25), PR, PR*0.88, segs=26)
yf = -3.8
while yf < 15.2:
    t = (yf - Y0) / (15.6 - Y0); pz_c = PZ - 0.25 * t; pr_c = PR * (1.0 - 0.12 * t)
    add_cyl_between(bm_cop, (PX, yf - 0.08, pz_c), (PX, yf + 0.08, pz_c), pr_c*1.16, pr_c*1.16, segs=26)
    for bi in range(12):
        a = math.tau*bi/12
        add_cyl_between(bm_iron, (PX + math.cos(a)*pr_c*1.08, yf - 0.12, pz_c + math.sin(a)*pr_c*1.08),
                        (PX + math.cos(a)*pr_c*1.08, yf + 0.12, pz_c + math.sin(a)*pr_c*1.08), 0.028, 0.028, 6)
    yf += 1.65

# 3. CRACKED-OPEN RIVETED BRONZE DOUBLE VAULT DOORS AT Y_DOOR + LEFT WALL LAMP NICHE!
DW = 2.15; DH = 4.25
# Left leaf cracked slightly inward, right leaf closed -> glowing amber slit right down center!
add_bevel_box(bm_cop, (-1.15, Y_DOOR + 0.18, DH*0.5), (2.05, 0.26, DH), rot_euler=(0, 0, math.radians(-16)), bevel=0.025)
add_bevel_box(bm_cop, ( 1.15, Y_DOOR, DH*0.5), (2.05, 0.26, DH), bevel=0.025)
for hz in (0.95, 2.15, 3.35):
    add_bevel_box(bm_cop, (1.15, Y_DOOR - 0.16, hz), (1.95, 0.12, 0.24), bevel=0.015)
add_cyl_between(bm_cop, (-1.25, Y_DOOR - 0.08, 2.15), (-1.25, Y_DOOR - 0.36, 2.15), 0.34, 0.26, 18)
add_bevel_box(bm_iron, (0.95, Y_DOOR - 0.24, 2.15), (1.8, 0.12, 0.14), bevel=0.01)
add_chain(bm_iron, (1.05, Y_DOOR - 0.22, 0.5), (1.05, Y_DOOR - 0.22, 4.0), 0.15, 0.022)

# Left glowing recessed stone wall lamp niche at Y = 11.8
add_bevel_box(bm_pier, (-HW + 0.12, 11.8, 1.35), (0.35, 1.15, 0.16), bevel=0.015)
add_cyl_between(bm_iron, (-HW + 0.16, 11.8, 1.44), (-HW + 0.16, 11.8, 1.58), 0.08, 0.20, 14)
add_cyl_between(bm_emb,  (-HW + 0.16, 11.8, 1.56), (-HW + 0.16, 11.8, 1.62), 0.14, 0.08, 10)
spawn_flame_obj("K19_NicheFl", (-HW + 0.16, 11.8, 1.60), 0.55, 5, (0.18, 0.36), (0.03, 0.055), 1901)
ld_n = bpy.data.lights.new("K19_NicheLt", 'POINT'); ld_n.color = (1.0, 0.48, 0.12); ld_n.energy = 320.0; ld_n.shadow_soft_size = 0.2
lo_n = bpy.data.objects.new(ld_n.name, ld_n); lo_n.location = (-HW + 0.45, 11.8, 1.85); bpy.context.collection.objects.link(lo_n)

# Warm amber glow behind cracked-open vault doors + natural jagged rocky ceiling breach shaft (ZERO floating white card!)
ld_bk = bpy.data.lights.new("K19_InnerDoorWarm", 'POINT'); ld_bk.color = (1.0, 0.50, 0.14); ld_bk.energy = 2600.0; ld_bk.shadow_soft_size = 0.65
lo_bk = bpy.data.objects.new(ld_bk.name, ld_bk); lo_bk.location = (0.0, Y_DOOR + 2.2, 2.0); lo_bk.visible_glossy = False
bpy.context.collection.objects.link(lo_bk)

# Jagged fractured rock lip framing the upper-right ceiling breach (matches concept art!)
for ri, (rx, ry, rz, rad) in enumerate([(1.95, 13.4, 4.65, 0.58), (2.45, 14.2, 4.25, 0.62), (1.45, 14.6, 5.05, 0.54), (2.25, 12.6, 4.45, 0.48)]):
    ret = bmesh.ops.create_icosphere(bm_pier, subdivisions=2, radius=rad)
    for v in ret["verts"]:
        v.co.x *= 1.15; v.co.z *= 0.68
    bmesh.ops.translate(bm_pier, vec=(rx, ry, rz), verts=ret["verts"])

# 4. WET PUDDLE FLAGSTONE FLOOR & BALANCED MOODY CAVE LIGHTING
add_bevel_box(bm_fl, (0.0, 7.5, -0.10), (8.5, 28.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, Y_DOOR + 3.0, z=0.0, seed=1901)
finish_bm(bm_fl, "K19_WetFlagstones", m_floor, uv_scale=0.38)

finish_bm(bm_arch, "K19_StealthTunnel", m_stone, uv_scale=0.34)
finish_bm(bm_pier, "K19_ArchesCurbs",   m_pier,  uv_scale=0.40)
finish_bm(bm_cop,  "K19_HeroPipeDoors", m_copper, smooth=True, uv_scale=0.52)
finish_bm(bm_iron, "K19_BoltsChains",   m_iron,   smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K19_Embers",        m_ember,  auto_uv=False)

# Volumetric cyan god-ray from upper-right breach + centered soft cave bounce (NO vertical shadow seam!)
add_spot_light("K19_BreachCyanSpot", (2.15, 13.8, 5.05), (-0.6, 15.6, 1.0), 34000.0,
               color=(0.48, 0.88, 1.0), angle_deg=52, blend=0.72, radius=0.85)
add_area_light("K19_CaveSoftFillFront", (0.0, 0.5, 4.6), (0.0, 2.5, 1.2), 1150.0,
               color=(0.36, 0.72, 0.90), size=5.2)
add_area_light("K19_CaveSoftFillMid",   (0.0, 7.5, 4.6), (0.0, 9.5, 1.4), 1050.0,
               color=(0.38, 0.76, 0.92), size=5.2)
# Full-tunnel subtle volumetric mist so breach spot carves a crisp cyan shaft!
bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 7.5, 3.0), (7.6, 24.0, 6.2), bevel=0.0)
finish_bm(bm_v, "K19_BreachMist", make_vol_mat("K19_FullMist", color=(0.50, 0.86, 0.98), density=0.015, scale=0.65), auto_uv=False)

setup_camera((-0.15, -4.55, 1.55), (0.0, Y_DOOR, 1.95), lens=15.5)
save_and_render("K19", "K19_北后壁至东配重井潜行暗廊")
