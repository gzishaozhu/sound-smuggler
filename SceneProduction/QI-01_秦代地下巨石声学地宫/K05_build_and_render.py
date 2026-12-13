"""
K05_中央兵道至封声巨门登阶大廊 — AAA 1-to-1 Production Build & Render (v52.0)
Bespoke 1-to-1 geometry matching concept art:
- Grand ascending wet mossy stone ceremonial staircase (Z=0 -> +3.8m) flanked by carved Qin cloud-scroll
  parapets & 10 blazing iron tripod fire braziers (5 symmetrical receding pairs with rising smoke plumes)
- Monumental barrel-vaulted hall with 2-tier arched side wall galleries & 2 converging cyan haunch skylights
- Far focal hero: Colossal arched embossed antique-gold Qin Seal-of-Sound Double Portal (封声巨门)
  flanked by twin ornate gilded dragon-scroll bell racks suspending gleaming bronze Qin guardian bells!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K05", samples=112, exposure=0.08)

m_stone   = make_stone_mat("K05_Stone", "old_stone_wall", scale=0.28, val=0.18, tint=(0.30, 0.52, 0.64), moss=0.24)
m_relief  = make_stone_mat("K05_Relief", "old_stone_wall", scale=0.40, val=0.20, tint=(0.34, 0.54, 0.64), relief_name="qin_relief_height.png", relief_str=0.72)
m_floor   = make_wet_floor_mat("K05_WetFloor", moss=0.46, puddle_rough=0.036, val=0.15)
m_rubble  = make_stone_mat("K05_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.52))
m_gold    = make_metal_mat("K05_PortalGold", "metal_plate_02", scale=0.52, val=0.62, tint=(0.94, 0.74, 0.30), metal=0.82, rough_min=0.24, rough_max=0.52, relief_name="qin_relief_height.png")
m_bell    = make_metal_mat("K05_BellGold", "metal_plate_02", scale=0.80, val=0.64, tint=(0.94, 0.72, 0.28), metal=0.86, relief_name="qin_bell_relief_2k.png")
m_iron    = make_metal_mat("K05_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_ember   = make_ember_mat("K05_Ember", strength=4.8)
m_sky     = make_sky_mat("K05_Sky", color=(0.58, 0.90, 1.0), strength=24.0)
m_smoke   = make_vol_mat("K05_Smoke", color=(0.56, 0.60, 0.64), density=0.085, scale=2.4)
m_mist    = make_vol_mat("K05_PortalMist", color=(0.48, 0.84, 0.96), density=0.016, scale=0.60)

HW = 7.2; Y0, Y_BACK = -5.5, 21.5
Z_SPR = 6.2; RX_V = HW; RZ_V = 5.4

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_fl = bmesh.new()
bm_gold = bmesh.new(); bm_bell = bmesh.new(); bm_iron = bmesh.new()
bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. GRAND BARREL VAULT WITH 2 CONVERGING HAUNCH SKYLIGHTS ABOVE PORTAL!
def vpt(th, y, ro=0.0):
    return Vector(((RX_V+ro)*math.cos(th), y, Z_SPR + (RZ_V+ro)*math.sin(th)))

SKYS = [
    ("SkyL", math.pi*0.5 + 0.36, math.pi*0.5 + 0.64, 14.2, 17.8),
    ("SkyR", math.pi*0.5 - 0.64, math.pi*0.5 - 0.36, 14.2, 17.8),
]
def dedup(vals, eps=0.015):
    s = sorted(vals); out = [s[0]]
    for v in s[1:]:
        if v - out[-1] > eps: out.append(v)
    return out
ths = dedup([math.pi*i/36 for i in range(37)] + [s[1] for s in SKYS] + [s[2] for s in SKYS], 0.012)
ys  = dedup([Y0 + (Y_BACK-Y0)*i/30 for i in range(31)] + [s[3] for s in SKYS] + [s[4] for s in SKYS], 0.05)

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
    add_spot_light(f"K05_{sname}", lp, (0.0, Y_BACK - 0.5, 6.2), 55000.0, color=(0.46, 0.90, 1.0), angle_deg=52, blend=0.68, radius=1.0)
finish_bm(bm_sky, "K05_Skylights", m_sky, auto_uv=False)

# 3D Voussoir Transverse vault ribs & full-hall mist
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 6.0), (18.0, 1.0, 14.0), bevel=0.0)
for py in (-1.0, 5.2, 11.4, 17.6):
    add_voussoir_arch(bm_rel, py, RX_V - 0.28, RZ_V - 0.28, Z_SPR, depth=0.78, thick=0.56, n_stones=21, seed=520+int(py+10))
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 1.4), 8.0, 5.8), (0.8, 29.0, 12.6), bevel=0.0)
    add_bevel_box(bm_rel,  (sx*(HW - 0.15), 8.0, 6.2), (0.85, 28.0, 0.45), bevel=0.03)
    for py in (-1.0, 5.2, 11.4, 17.6):
        add_bevel_box(bm_rel, (sx*(HW - 0.35), py, 3.2), (1.15, 1.35, 6.6), bevel=0.03)
    # Upper recessed gallery arches & balustrades
    for yc in (2.1, 8.3, 14.5):
        for k in range(12):
            a0 = math.pi*k/12; a1 = math.pi*(k+1)/12
            add_cyl_between(bm_rel, (sx*(HW-0.1), yc+1.75*math.cos(a0), 4.2+1.75*math.sin(a0)),
                            (sx*(HW-0.1), yc+1.75*math.cos(a1), 4.2+1.75*math.sin(a1)), 0.18, 0.18, 8, cap=False)

# 2. GRAND ASCENDING CEREMONIAL STAIRCASE & CARVED QIN PARAPETS (Y = -2.0 .. 14.5, Z = 0.0 -> 3.6)
ST_W = 4.6
add_flagstones(bm_fl, -HW, HW, Y0, -1.8, z=0.0, seed=501)
add_stone_stairs(bm_fl, -ST_W, ST_W, -1.8, 14.2, 0.0, 3.6, n_steps=16, seed=502)
add_bevel_box(bm_fl, (0.0, 18.0, 3.40), (HW*2.1, 8.2, 0.45), bevel=0.02)
add_flagstones(bm_fl, -HW + 0.2, HW - 0.2, 14.2, Y_BACK + 0.5, z=3.6, seed=503)

# Sloping carved Qin cloud-scroll parapets ascending alongside the stairs!
for sx in (-1, 1):
    for si in range(6):
        ya = -1.6 + si * 2.60; yb = ya + 2.45
        za = 0.05 + si * 0.58; zb = za + 0.55
        zm = 0.5*(za + zb) + 0.62
        pitch = math.atan2(zb - za, yb - ya)
        add_bevel_box(bm_rel, (sx*(ST_W + 0.35), 0.5*(ya+yb), zm), (0.48, 2.52, 1.24), rot_euler=(pitch, 0, 0), bevel=0.025)
        add_bevel_box(bm_arch, (sx*(ST_W + 0.35), 0.5*(ya+yb), zm + 0.64), (0.60, 2.58, 0.16), rot_euler=(pitch, 0, 0), bevel=0.02)
        if si in (0, 2, 4, 5):
            add_bevel_box(bm_rel, (sx*(ST_W + 0.35), ya, za + 0.72), (0.66, 0.66, 1.56), bevel=0.025)

# 3. HERO FOCAL POINT: COLOSSAL ARCHED EMBOSSED GOLD SEAL-OF-SOUND DOUBLE PORTAL (封声巨门)!
Z_TOP = 3.6; PW = 2.65; PH_SPR = 5.4
add_bevel_box(bm_arch, (0.0, Y_BACK + 0.4, 6.2), (HW*2.2, 0.9, 13.0), bevel=0.0)
# Massive carved stone portal arch surround
for sx in (-1, 1):
    add_bevel_box(bm_rel, (sx*(PW + 0.58), Y_BACK - 0.22, Z_TOP + PH_SPR*0.5), (1.05, 0.65, PH_SPR + 0.2), bevel=0.03)
for k in range(20):
    a0 = math.pi*k/20; a1 = math.pi*(k+1)/20
    add_cyl_between(bm_rel, ((PW+0.25)*math.cos(a0), Y_BACK-0.25, Z_TOP+PH_SPR+(PW+0.25)*math.sin(a0)),
                    ((PW+0.25)*math.cos(a1), Y_BACK-0.25, Z_TOP+PH_SPR+(PW+0.25)*math.sin(a1)), 0.36, 0.36, 10, cap=False)

# Colossal Arched Embossed Antique-Gold Double Doors!
# Lower rectangular leaf halves + upper semicircular arched gold fanlight
add_bevel_box(bm_gold, (-PW*0.50, Y_BACK - 0.05, Z_TOP + PH_SPR*0.5), (PW - 0.06, 0.28, PH_SPR), bevel=0.02)
add_bevel_box(bm_gold, ( PW*0.50, Y_BACK - 0.05, Z_TOP + PH_SPR*0.5), (PW - 0.06, 0.28, PH_SPR), bevel=0.02)
# Arched gold upper tympanum panel
c_arch = bm_gold.verts.new((0.0, Y_BACK - 0.19, Z_TOP + PH_SPR))
a_ring = [bm_gold.verts.new((PW*math.cos(math.pi*i/20), Y_BACK - 0.19, Z_TOP + PH_SPR + PW*math.sin(math.pi*i/20))) for i in range(21)]
for i in range(20):
    bm_gold.faces.new((c_arch, a_ring[i+1], a_ring[i]))
# Center vertical seam rib, raised geometric Qin maze relief bars & giant twin circular door bosses!
add_bevel_box(bm_gold, (0.0, Y_BACK - 0.24, Z_TOP + PH_SPR*0.5 + 1.2), (0.20, 0.16, PH_SPR + PW), bevel=0.018)
for hz in (Z_TOP + 1.4, Z_TOP + 3.4, Z_TOP + PH_SPR):
    add_bevel_box(bm_gold, (0.0, Y_BACK - 0.24, hz), (PW*1.96, 0.16, 0.18), bevel=0.018)
for sx in (-1, 1):
    # Raised labyrinth/cloud frame panels
    add_bevel_box(bm_gold, (sx*1.32, Y_BACK - 0.24, Z_TOP + 2.4), (1.75, 0.14, 1.55), bevel=0.02)
    add_bevel_box(bm_gold, (sx*1.32, Y_BACK - 0.24, Z_TOP + 4.4), (1.75, 0.14, 1.45), bevel=0.02)
    # Twin giant embossed door-knocker bosses!
    add_cyl_between(bm_gold, (sx*0.46, Y_BACK - 0.20, Z_TOP + 2.45), (sx*0.46, Y_BACK - 0.44, Z_TOP + 2.45), 0.32, 0.22, 18)

# TWIN FLANKING ORNATE GILDED GUARDIAN BELL RACKS BESIDE THE SEAL-OF-SOUND PORTAL!
for sx in (-1, 1):
    bx = sx * (PW + 1.85); by = Y_BACK - 1.35
    # Ornate curved dragon-scroll gilded bell stand
    add_bevel_box(bm_bell, (bx, by, Z_TOP + 0.18), (1.55, 0.55, 0.36), bevel=0.02)
    for dx in (-0.62, 0.62):
        add_cyl_between(bm_bell, (bx + dx, by, Z_TOP + 0.35), (bx + dx, by, Z_TOP + 2.55), 0.08, 0.065, 10)
    add_bevel_box(bm_bell, (bx, by, Z_TOP + 2.60), (1.75, 0.22, 0.24), bevel=0.025)
    # Suspended embossed Qin bronze guardian bell!
    add_cyl_between(bm_bell, (bx, by, Z_TOP + 2.48), (bx, by, Z_TOP + 2.15), 0.04, 0.04, 8)
    add_cyl_between(bm_bell, (bx, by, Z_TOP + 2.15), (bx, by, Z_TOP + 1.15), 0.26, 0.40, 18)

# 4. TEN BLAZING IRON TRIPOD FIRE BRAZIERS ASCENDING BOTH SIDES OF THE STAIRS + RUBBLE!
braz_steps = [
    (4.95, -2.2, 0.0,  1.15, 920.0),
    (4.65,  2.2, 0.90, 1.02, 760.0),
    (4.45,  6.4, 1.85, 0.94, 620.0),
    (4.25, 10.6, 2.80, 0.88, 520.0),
    (4.05, 14.4, 3.60, 0.84, 460.0),
]
for idx, (bx_abs, by, bz, sc, pw) in enumerate(braz_steps):
    for side_i, sx in enumerate((-1, 1)):
        add_brazier(bm_iron, bm_emb, bm_flm, (sx*bx_abs, by, bz), scale=sc, light_power=pw,
                    m_smoke=m_smoke if idx < 3 else None, idx=idx*2 + side_i)

bm_rub = bmesh.new()
add_rubble(bm_rub, -3.2, 2.0, 1.2, 2.5, count=16, z=0.65, seed=51)
add_rubble(bm_rub,  3.1, 4.5, 1.2, 2.5, count=14, z=1.35, seed=52)
add_rubble(bm_rub, -2.2, 13.8, 1.4, 1.2, count=14, z=3.60, seed=53)
finish_bm(bm_rub, "K05_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K05_Architecture", m_stone, uv_scale=0.28)
finish_bm(bm_rel,  "K05_CarvedReliefs", m_relief, uv_scale=0.40)
finish_bm(bm_fl,   "K05_GrandStairs", m_floor, uv_scale=0.36)
finish_bm(bm_gold, "K05_SealOfSoundPortal", m_gold, smooth=False, uv_scale=0.52)
finish_bm(bm_bell, "K05_GuardianBells", m_bell, smooth=True, uv_scale=0.80)
finish_bm(bm_iron, "K05_BrazierIron", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K05_Embers", m_ember, auto_uv=False)

# 5. PORTAL HERO LIGHTING & CYAN SKYLIGHT MIST
add_area_light("K05_PortalGoldKey", (0.0, 14.5, 8.8), (0.0, Y_BACK, 6.8), 6500.0,
               color=(0.56, 0.90, 1.0), size=7.0, glossy=True)
add_area_light("K05_VaultCoolBounce", (0.0, 6.0, 2.5), (0.0, 8.0, 11.0), 2800.0,
               color=(0.30, 0.78, 1.0), size=9.0, glossy=False)
bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 16.5, 8.4), (11.0, 9.5, 8.5), bevel=0.0)
finish_bm(bm_v, "K05_PortalMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.85, 1.65), (0.0, Y_BACK, 6.55), lens=15.5)
save_and_render("K05", "K05_中央兵道至封声巨门登阶大廊")
