"""
K13_蜂窝消声堂至铸铜炉窟连廊 — AAA 1-to-1 Production Build & Render (v60.0)
Bespoke 1-to-1 geometry matching concept art:
- Deep 3D recessed COFFERED HONEYCOMB STONE walls AND barrel vault (巨石蜂窝消声壁与拱顶) + battered stone piers
- SIGNATURE HERO (Ceiling): TWIN colossal parallel riveted flanged verdigris-copper conduit pipes suspended
  on iron chains running straight down the vault crown toward the blazing foundry!
- SIGNATURE VISTA (Far Foundry H16): Blazing fiery orange-gold Bronze Foundry Cavern with molten crucible
  tilted on chains pouring fiery orange glow & smoke, contrasting violently with the dark cool honeycomb tunnel!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K13", samples=112, exposure=0.10)

m_stone  = make_stone_mat("K13_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.30, 0.48, 0.58), moss=0.26)
m_pier   = make_stone_mat("K13_Pier", "defense_wall", scale=0.36, val=0.18, tint=(0.32, 0.48, 0.56), moss=0.22)
m_floor  = make_wet_floor_mat("K13_WetFloor", moss=0.46, puddle_rough=0.032, val=0.15)
m_copper = make_metal_mat("K13_CopperPipes", "green_metal_rust", scale=0.52, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.66, rough_min=0.24, rough_max=0.58)
m_iron   = make_metal_mat("K13_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.86)
m_ember  = make_ember_mat("K13_Ember", strength=4.8)
m_molten = make_sky_mat("K13_Molten", color=(1.0, 0.42, 0.05), strength=22.0)
m_sky    = make_sky_mat("K13_Sky", color=(0.50, 0.78, 0.90), strength=14.0)
m_fmist  = make_vol_mat("K13_FoundrySmoke", color=(1.0, 0.48, 0.16), density=0.020, scale=0.60)

HW = 4.6; Y0, Y_OUT = -5.5, 19.5; Z_SPR = 3.95; RX_V = HW; RZ_V = 4.05

bm_arch = bmesh.new(); bm_pier = bmesh.new(); bm_fl = bmesh.new()
bm_cop  = bmesh.new(); bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. COFFERED HONEYCOMB BARREL VAULT + COFFERED HONEYCOMB SIDE WALLS!
N_TH = 12; N_Y = 14
def vpt(th, y, ro=0.0):
    return Vector(((RX_V+ro)*math.cos(th), y, Z_SPR + (RZ_V+ro)*math.sin(th)))

vg_b = []
for iy in range(N_Y + 1):
    y = Y0 + (Y_OUT - Y0) * iy / N_Y; row = []
    for it in range(N_TH + 1):
        th = math.pi * it / N_TH
        row.append(bm_arch.verts.new(vpt(th, y, 0.52)))
    vg_b.append(row)
for iy in range(N_Y):
    for it in range(N_TH):
        bm_arch.faces.new((vg_b[iy][it], vg_b[iy+1][it], vg_b[iy+1][it+1], vg_b[iy][it+1]))
for iy in range(N_Y + 1):
    y = Y0 + (Y_OUT - Y0) * iy / N_Y
    for it in range(N_TH):
        t0 = math.pi*it/N_TH; t1 = math.pi*(it+1)/N_TH
        add_cyl_between(bm_pier, vpt(t0, y, 0.14), vpt(t1, y, 0.14), 0.22, 0.22, 6, cap=False)
        if iy < N_Y:
            y_n = Y0 + (Y_OUT - Y0) * (iy + 1) / N_Y
            add_cyl_between(bm_pier, vpt(t0, y, 0.14), vpt(t0, y_n, 0.14), 0.22, 0.22, 6, cap=False)

add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.5), (12.0, 1.0, 10.5), bevel=0.0)

# Coffered Honeycomb Side Walls (3 rows x 10 columns of deep recessed square stone acoustic coffers on BOTH sides!)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.65), 7.0, 2.1), (0.55, 26.0, 4.8), bevel=0.0)
    # Horizontal courses separating 3 rows of coffers
    for hz in (0.35, 1.55, 2.75, 3.95):
        add_bevel_box(bm_pier, (sx*(HW + 0.06), 7.0, hz), (0.65, 25.5, 0.34), bevel=0.025)
    # Vertical mullions forming deep recessed square wall coffers
    yc = -4.2
    while yc < 18.8:
        add_bevel_box(bm_pier, (sx*(HW + 0.06), yc, 2.15), (0.65, 0.34, 3.85), bevel=0.025)
        yc += 1.48

# Battered Megalith Archway Piers & Ribs
for py in (4.5, 12.2, 18.8):
    for it in range(24):
        t0 = math.pi*it/24; t1 = math.pi*(it+1)/24
        add_cyl_between(bm_pier, vpt(t0, py, -0.22), vpt(t1, py, -0.22), 0.36, 0.36, 8, cap=False)
    for sx in (-1, 1):
        for ti, (zc, wx) in enumerate([(0.7, 1.35), (1.9, 1.18), (3.1, 1.02)]):
            add_bevel_box(bm_pier, (sx*(HW - wx*0.32), py, zc), (wx, 1.32 - ti*0.06, 1.25), bevel=0.03)

# 2. TWIN COLOSSAL PARALLEL RIVETED COPPER PIPES SUSPENDED DOWN VAULT CROWN!
for px in (-1.02, 1.02):
    pz = 6.35; pr = 0.62
    add_cyl_between(bm_cop, (px, Y0 - 0.5, pz), (px, 21.8, pz - 0.45), pr, pr*0.92, segs=26)
    yf = -3.8
    while yf < 20.5:
        t = (yf - Y0) / (21.8 - Y0); pz_c = pz - 0.45 * t; pr_c = pr * (1.0 - 0.08 * t)
        add_cyl_between(bm_cop, (px, yf - 0.08, pz_c), (px, yf + 0.08, pz_c), pr_c*1.15, pr_c*1.15, segs=26)
        for bi in range(12):
            a = math.tau*bi/12
            add_cyl_between(bm_iron, (px + math.cos(a)*pr_c*1.08, yf - 0.12, pz_c + math.sin(a)*pr_c*1.08),
                            (px + math.cos(a)*pr_c*1.08, yf + 0.12, pz_c + math.sin(a)*pr_c*1.08), 0.028, 0.028, 6)
        if int(round((yf + 3.8)/1.85)) % 2 == 0:
            add_chain(bm_iron, (px, yf, pz_c + pr_c*0.85), (px, yf, Z_SPR + RZ_V - 0.05), 0.18, 0.024)
        yf += 1.85

# 3. BLAZING FIERY BRONZE FOUNDRY CAVERN BEYOND EXIT ARCH (Y = 20.0 .. 38.0)!
FY = 27.5
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*8.5, 29.0, 5.0), (1.8, 20.0, 20.0), bevel=0.04)
    add_bevel_box(bm_pier, (sx*2.65, 20.4, 0.55), (3.0, 0.38, 1.10), bevel=0.02)
add_bevel_box(bm_arch, (0.0, 38.5, 5.0), (20.0, 1.5, 22.0), bevel=0.0)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, FY, 15.0), (11.0, 11.0, 0.2), bevel=0.0)
finish_bm(bm_sky, "K13_FoundryUpperSky", m_sky, auto_uv=False)

# Tilted Giant Casting Crucible suspended on chains on right-side foundry + blazing molten pit!
add_cyl_between(bm_iron, (3.2, FY - 2.2, 1.8), (2.2, FY - 2.2, 3.8), 1.05, 1.35, 22)
add_chain(bm_iron, (2.4, FY - 2.2, 3.6), (2.8, FY - 2.2, 12.5), 0.24, 0.038)
bm_mol = bmesh.new()
add_bevel_box(bm_mol, (0.5, FY - 1.0, 0.05), (6.5, 5.5, 0.18), bevel=0.0)
# Molten glowing pour stream from tilted crucible!
add_cyl_between(bm_mol, (2.2, FY - 2.2, 2.2), (1.2, FY - 2.2, 0.05), 0.18, 0.32, 12)
finish_bm(bm_mol, "K13_MoltenBronze", m_molten, auto_uv=False)

# 4. WET MOSSY FLOOR, FAR FOUNDRY BRAZIERS & LIGHTING
add_bevel_box(bm_fl, (0.0, 8.5, -0.10), (12.0, 30.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW + 0.1, HW - 0.1, Y0, 20.6, z=0.0, seed=1301)
finish_bm(bm_fl, "K13_WetFlagstones", m_floor, uv_scale=0.36)

add_brazier(bm_iron, bm_emb, bm_flm, (-3.35, 19.6, 0.0), scale=0.84, light_power=780.0, idx=1)
add_brazier(bm_iron, bm_emb, bm_flm, ( 3.35, 19.6, 0.0), scale=0.84, light_power=780.0, idx=2)

finish_bm(bm_arch, "K13_CofferedTunnel", m_stone, uv_scale=0.30)
finish_bm(bm_pier, "K13_CofferRibsPiers", m_pier, uv_scale=0.36)
finish_bm(bm_cop,  "K13_TwinCopperPipes", m_copper, smooth=True, uv_scale=0.52)
finish_bm(bm_iron, "K13_ChainsCrucible", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K13_Embers", m_ember, auto_uv=False)

# Dramatic Dual-Temperature Lighting: Blazing Orange Foundry Furnace vs Cool Cyan Overhead Pipe Glint!
ld_f1 = bpy.data.lights.new("K13_FoundryFireCore", 'POINT')
ld_f1.color = (1.0, 0.38, 0.05); ld_f1.energy = 36000.0; ld_f1.shadow_soft_size = 1.6
lo_f1 = bpy.data.objects.new(ld_f1.name, ld_f1); lo_f1.location = (0.5, FY - 2.0, 2.4)
lo_f1.visible_glossy = False
bpy.context.collection.objects.link(lo_f1)
add_area_light("K13_FoundrySpill", (0.0, 22.5, 3.2), (0.0, 2.0, 1.5), 9500.0, color=(1.0, 0.42, 0.08), size=7.5)
add_area_light("K13_PipeCoolKey", (0.0, 3.5, 2.2), (0.0, 5.5, 6.8), 1800.0, color=(0.34, 0.78, 0.94), size=7.5)
add_area_light("K13_FrontWallSoftFill", (0.0, 0.5, 4.6), (0.0, 3.0, 1.2), 1450.0, color=(0.36, 0.70, 0.86), size=6.5)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, FY - 3.0, 4.5), (16.0, 18.0, 12.0), bevel=0.0)
finish_bm(bm_v, "K13_FoundryHaze", m_fmist, auto_uv=False)

setup_camera((0.0, -4.55, 1.80), (0.0, FY, 3.45), lens=15.5)
save_and_render("K13", "K13_蜂窝消声堂至铸铜炉窟连廊")
