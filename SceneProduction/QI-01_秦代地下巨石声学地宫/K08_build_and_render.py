"""
K08_清音堂至碑林双门连廊 — AAA 1-to-1 Production Build & Render (v55.0)
Bespoke 1-to-1 geometry matching concept art:
- Symmetrical barrel-vaulted passage with twin glowing icy-cyan haunch skylights & carved stone blind arches
- SIGNATURE HERO (Walls): Long horizontal recessed concave semi-cylindrical verdigris-copper acoustic
  resonance troughs along BOTH left and right walls beneath gilded Qin cloud-scroll friezes
- 4 blazing iron tripod fire braziers (2 foreground + 2 portal-flanking) with smoke plumes & wet mossy flagstones
- SIGNATURE VISTA (Center): Monumental square carved Qin stone gateway opening straight into the misty
  cyan Forest of Steles (碑林 H09) with rows of towering monolithic carved stone steles under cyan skylight shafts!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K08", samples=112, exposure=0.08)

m_stone   = make_stone_mat("K08_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.28, 0.52, 0.62), moss=0.26)
m_relief  = make_stone_mat("K08_Relief", "old_stone_wall", scale=0.42, val=0.20, tint=(0.34, 0.54, 0.64), relief_name="qin_relief_height.png", relief_str=0.72)
m_stele   = make_stone_mat("K08_Stele", "defense_wall", scale=0.45, val=0.20, tint=(0.34, 0.54, 0.64), relief_name="qin_relief_height.png", relief_str=0.65)
m_floor   = make_wet_floor_mat("K08_WetFloor", moss=0.48, puddle_rough=0.036, val=0.15)
m_rubble  = make_stone_mat("K08_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.52))
m_trough  = make_metal_mat("K08_ConcaveCopper", "green_metal_rust", scale=0.55, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.72, rough_min=0.24, rough_max=0.54)
m_gold    = make_metal_mat("K08_GoldTrim", "metal_plate_02", scale=0.65, val=0.58, tint=(0.88, 0.68, 0.30), metal=0.80, relief_name="qin_relief_height.png")
m_iron    = make_metal_mat("K08_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_ember   = make_ember_mat("K08_Ember", strength=4.8)
m_sky     = make_sky_mat("K08_Sky", color=(0.58, 0.90, 1.0), strength=24.0)
m_smoke   = make_vol_mat("K08_Smoke", color=(0.56, 0.60, 0.64), density=0.085, scale=2.4)
m_mist    = make_vol_mat("K08_SteleMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.60)

HW = 5.4; Y0, Y_GATE = -5.5, 13.5; Y_FAR = 34.0
Z_SPR = 4.6; RX_V = HW; RZ_V = 4.4

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_fl = bmesh.new()
bm_trgh = bmesh.new(); bm_gold = bmesh.new(); bm_stele = bmesh.new()
bm_iron = bmesh.new(); bm_emb = bmesh.new(); bm_flm = bmesh.new()

# 1. FOREGROUND BARREL VAULT WITH TWIN HAUNCH SKYLIGHTS (Y = -5.5 .. 13.5)
def vpt(th, y, ro=0.0):
    return Vector(((RX_V+ro)*math.cos(th), y, Z_SPR + (RZ_V+ro)*math.sin(th)))

SKYS = [
    ("SkyL", math.pi*0.5+0.36, math.pi*0.5+0.64, 5.2, 8.8),
    ("SkyR", math.pi*0.5-0.64, math.pi*0.5-0.36, 5.2, 8.8),
]
def dedup(vals, eps=0.015):
    s = sorted(vals); out = [s[0]]
    for v in s[1:]:
        if v - out[-1] > eps: out.append(v)
    return out
ths = dedup([math.pi*i/32 for i in range(33)] + [s[1] for s in SKYS] + [s[2] for s in SKYS], 0.012)
ys  = dedup([Y0 + (Y_GATE-Y0)*i/22 for i in range(23)] + [s[3] for s in SKYS] + [s[4] for s in SKYS], 0.05)

vg_i, vg_o = [], []
for y in ys:
    ri, ro = [], []
    for th in ths:
        ri.append(bm_arch.verts.new(vpt(th, y, 0.0))); ro.append(bm_arch.verts.new(vpt(th, y, 0.65)))
    vg_i.append(ri); vg_o.append(ro)
for yi in range(len(ys)-1):
    ym = 0.5*(ys[yi]+ys[yi+1])
    for ti in range(len(ths)-1):
        tm = 0.5*(ths[ti]+ths[ti+1])
        if any(t0 <= tm <= t1 and y0 <= ym <= y1 for _, t0, t1, y0, y1 in SKYS): continue
        bm_arch.faces.new((vg_i[yi][ti], vg_i[yi+1][ti], vg_i[yi+1][ti+1], vg_i[yi][ti+1]))
        bm_arch.faces.new((vg_o[yi][ti], vg_o[yi][ti+1], vg_o[yi+1][ti+1], vg_o[yi+1][ti]))

bm_sky = bmesh.new()
for sname, t0, t1, y0, y1 in SKYS:
    for th_s, fl in ((t0, False), (t1, True)):
        p = [bm_arch.verts.new(vpt(th_s, y0, -0.05)), bm_arch.verts.new(vpt(th_s, y1, -0.05)),
             bm_arch.verts.new(vpt(th_s, y1, 0.55)),  bm_arch.verts.new(vpt(th_s, y0, 0.55))]
        bm_arch.faces.new(p if not fl else p[::-1])
    for y_s, fl in ((y0, True), (y1, False)):
        p = [bm_arch.verts.new(vpt(t0, y_s, -0.05)), bm_arch.verts.new(vpt(t1, y_s, -0.05)),
             bm_arch.verts.new(vpt(t1, y_s, 0.55)),  bm_arch.verts.new(vpt(t0, y_s, 0.55))]
        bm_arch.faces.new(p if not fl else p[::-1])
    v = [bm_sky.verts.new(vpt(t0, y0, 0.52)), bm_sky.verts.new(vpt(t1, y0, 0.52)),
         bm_sky.verts.new(vpt(t1, y1, 0.52)), bm_sky.verts.new(vpt(t0, y1, 0.52))]
    bm_sky.faces.new((v[0], v[3], v[2], v[1]))
    lp = vpt(0.5*(t0+t1), 0.5*(y0+y1), -0.35)
    add_spot_light(f"K08_{sname}", lp, (0.0, 7.5, 0.0), 36000.0, color=(0.46, 0.90, 1.0), angle_deg=56, blend=0.68, radius=1.0)

add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 4.8), (14.0, 1.0, 10.5), bevel=0.0)

# 2. SIGNATURE SIDE WALLS: HORIZONTAL CONCAVE VERDIGRIS-COPPER RESONANCE TROUGHS + BLIND ARCHES!
N_ARC = 14; TR_R = 0.85; Z_TR = 1.65
for sx in (-1, 1):
    # Solid lower & upper wall masonry around trough recess
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 4.0, 0.42), (1.1, 20.0, 0.85), bevel=0.02)
    add_bevel_box(bm_arch, (sx*(HW + 0.55), 4.0, 3.85), (1.1, 20.0, 2.75), bevel=0.02)
    add_bevel_box(bm_arch, (sx*(HW + 1.15), 4.0, Z_TR), (0.5, 20.0, 2.20), bevel=0.0)
    # Recessed concave semi-cylindrical copper resonance trough (Y = -2.2 .. 9.5)
    r0, r1 = [], []
    for ia in range(N_ARC + 1):
        ang = -math.pi*0.5 + math.pi * (ia / N_ARC)
        px = sx * (HW + TR_R * math.cos(ang))
        pz = Z_TR + TR_R * math.sin(ang)
        r0.append(bm_trgh.verts.new((px, -2.2, pz)))
        r1.append(bm_trgh.verts.new((px,  9.5, pz)))
    for ia in range(N_ARC):
        if sx > 0:
            bm_trgh.faces.new((r0[ia], r1[ia], r1[ia+1], r0[ia+1]))
        else:
            bm_trgh.faces.new((r0[ia], r0[ia+1], r1[ia+1], r1[ia]))
    # End caps & horizontal gilded Qin relief frieze molding crowning the acoustic trough!
    add_bevel_box(bm_gold, (sx*(HW - 0.08), 3.65, Z_TR + TR_R + 0.28), (0.36, 13.8, 0.46), bevel=0.02)
    add_bevel_box(bm_rel,  (sx*(HW - 0.10), 3.65, Z_TR - TR_R - 0.16), (0.42, 13.8, 0.32), bevel=0.02)
    add_bevel_box(bm_rel,  (sx*(HW - 0.12), 4.0, 4.60), (0.58, 19.5, 0.36), bevel=0.025)
    # Blind recessed wall arches above the gilded frieze
    for yc in (0.5, 6.8):
        for k in range(12):
            a0 = math.pi*k/12; a1 = math.pi*(k+1)/12
            add_cyl_between(bm_rel, (sx*(HW-0.06), yc+2.2*math.cos(a0), 2.8+1.65*math.sin(a0)),
                            (sx*(HW-0.06), yc+2.2*math.cos(a1), 2.8+1.65*math.sin(a1)), 0.16, 0.16, 8, cap=False)

# 3. MONUMENTAL SQUARE CARVED QIN GATEWAY OPENING INTO MISTY FOREST OF STELES (碑林 H09)!
GW = 2.45; GH = 5.15
for sx in (-1, 1):
    fw = HW - GW + 0.5
    add_bevel_box(bm_arch, (sx*(GW + fw*0.5), Y_GATE + 0.5, 4.8), (fw, 1.1, 10.0), bevel=0.02)
    add_bevel_box(bm_rel,  (sx*(GW + 0.52), Y_GATE - 0.18, GH*0.5), (0.98, 0.68, GH + 0.2), bevel=0.03)
add_bevel_box(bm_rel,  (0.0, Y_GATE - 0.18, GH + 0.72), (GW*2.0 + 2.25, 0.76, 1.38), bevel=0.035)
add_bevel_box(bm_arch, (0.0, Y_GATE + 0.5,  GH + 2.55), (GW*2.0 + 1.0,  1.1,  3.2), bevel=0.0)
# Grand framing vaulted arch rib right above the square gateway!
for k in range(22):
    a0 = math.pi*k/22; a1 = math.pi*(k+1)/22
    add_cyl_between(bm_gold, ((RX_V-0.28)*math.cos(a0), Y_GATE-0.38, Z_SPR+(RZ_V-0.28)*math.sin(a0)),
                    ((RX_V-0.28)*math.cos(a1), Y_GATE-0.38, Z_SPR+(RZ_V-0.28)*math.sin(a1)), 0.28, 0.28, 8, cap=False)

# VAST MISTY FOREST OF STELES HALL BEYOND THE GATEWAY (Y = 14.0 .. 34.0)!
add_bevel_box(bm_arch, (0.0, Y_FAR, 5.5), (18.0, 0.8, 12.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*8.8, 24.0, 5.5), (0.8, 21.0, 12.0), bevel=0.0)
add_bevel_box(bm_arch, (0.0, 24.0, 10.6), (18.0, 21.0, 0.6), bevel=0.0)
# Glowing twin skylight strips inside the Stele Forest hall (clearly visible through the square gateway!)
for sx in (-1, 1):
    add_bevel_box(bm_sky, (sx*2.6, 21.5, 9.8), (0.85, 4.2, 0.15), rot_euler=(0, sx*0.45, 0), bevel=0.0)
finish_bm(bm_sky, "K08_Skylights", m_sky, auto_uv=False)

# Rows of Towering Monolithic Carved Qin Stone Steles silhouetted in the misty Stele Forest!
steles = [
    (-2.3, 18.2, 1.35, 0.52, 4.15), ( 2.3, 18.2, 1.35, 0.52, 4.15),
    (-1.8, 22.8, 1.25, 0.48, 3.85), ( 1.8, 22.8, 1.25, 0.48, 3.85),
    ( 0.0, 26.8, 1.45, 0.55, 4.25),
    (-3.2, 26.5, 1.30, 0.50, 3.95), ( 3.2, 26.5, 1.30, 0.50, 3.95),
]
for sx_s, sy_s, sw_s, sd_s, sh_s in steles:
    add_bevel_box(bm_stele, (sx_s, sy_s, 0.22), (sw_s + 0.35, sd_s + 0.35, 0.44), bevel=0.025)
    add_bevel_box(bm_stele, (sx_s, sy_s, 0.44 + sh_s*0.5), (sw_s, sd_s, sh_s), bevel=0.03)
    add_bevel_box(bm_stele, (sx_s, sy_s, 0.44 + sh_s + 0.18), (sw_s*0.85, sd_s*0.95, 0.36), bevel=0.04)

# 4. WET MOSSY FLAGSTONES, 4 BRAZIERS & RUBBLE
add_bevel_box(bm_fl, (0.0, 14.0, -0.10), (20.0, 42.0, 0.14), bevel=0.0)
add_flagstones(bm_fl, -HW, HW, Y0, Y_GATE + 18.0, z=0.0, seed=801)
finish_bm(bm_fl, "K08_WetFlagstones", m_floor, uv_scale=0.36)

add_brazier(bm_iron, bm_emb, bm_flm, (-3.65,  0.4, 0.0), scale=1.08, light_power=920.0, m_smoke=m_smoke, idx=1)
add_brazier(bm_iron, bm_emb, bm_flm, ( 3.65,  0.4, 0.0), scale=1.08, light_power=920.0, m_smoke=m_smoke, idx=2)
add_brazier(bm_iron, bm_emb, bm_flm, (-2.85, 11.4, 0.0), scale=0.86, light_power=580.0, m_smoke=m_smoke, idx=3)
add_brazier(bm_iron, bm_emb, bm_flm, ( 2.85, 11.4, 0.0), scale=0.86, light_power=580.0, m_smoke=m_smoke, idx=4)

bm_rub = bmesh.new()
add_rubble(bm_rub, -3.2, 4.5, 1.4, 2.5, count=18, z=0.0, seed=81)
add_rubble(bm_rub,  3.2, 5.0, 1.4, 2.5, count=16, z=0.0, seed=82)
add_rubble(bm_rub,  0.0, 19.5, 3.0, 3.5, count=20, z=0.0, seed=83)
finish_bm(bm_rub, "K08_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch,  "K08_Architecture", m_stone, uv_scale=0.30)
finish_bm(bm_rel,   "K08_CarvedReliefs", m_relief, uv_scale=0.42)
finish_bm(bm_stele, "K08_MonolithSteles", m_stele, uv_scale=0.45)
finish_bm(bm_trgh,  "K08_ConcaveCopperTroughs", m_trough, smooth=True, uv_scale=0.55)
finish_bm(bm_gold,  "K08_GoldFriezes", m_gold, smooth=True, uv_scale=0.65)
finish_bm(bm_iron,  "K08_BrazierIron", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,   "K08_Embers", m_ember, auto_uv=False)

# 5. STELE FOREST CYAN BACKLIGHT & VOLUMETRIC MIST!
add_spot_light("K08_SteleForestSpot", (0.0, 21.5, 9.5), (0.0, 22.0, 1.5), 115000.0,
               color=(0.48, 0.92, 1.0), angle_deg=60, blend=0.68, radius=1.5)
add_area_light("K08_SteleForestFill", (0.0, 22.5, 7.5), (0.0, 22.5, 0.0), 6500.0,
               color=(0.46, 0.90, 1.0), size=9.0, glossy=True)
add_area_light("K08_CorridorCoolBounce", (0.0, 5.5, 2.0), (0.0, 6.0, 8.8), 2200.0,
               color=(0.30, 0.78, 1.0), size=7.5, glossy=False)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 21.5, 4.8), (12.0, 15.0, 9.8), bevel=0.0)
finish_bm(bm_v, "K08_SteleForestMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.55, 1.95), (0.0, 22.0, 3.05), lens=15.5)
save_and_render("K08", "K08_清音堂至碑林双门连廊")
