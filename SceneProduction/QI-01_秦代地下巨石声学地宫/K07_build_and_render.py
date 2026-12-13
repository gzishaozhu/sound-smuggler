"""
K07_兵道至西清音堂三拱听声横廊 — AAA 1-to-1 Production Build & Render (v54.0)
Bespoke 1-to-1 geometry matching concept art:
- Broad wet mossy stone staircase ascending through 3 receding monumental semicircular stone archways
  framed with carved gilded-verdigris Qin relief archivolt bands
- SIGNATURE HERO: Twin sweeping concave semi-cylindrical verdigris-bronze acoustic sound-collector troughs
  recessed into the ascending stair parapets beneath gilded Qin cloud-scroll rail moldings
- 8 blazing iron tripod fire braziers (4 receding pairs) casting rich golden reflections along the concave bronze troughs
- Paired cyan haunch skylight shafts pouring dreamy volumetric mist across the upper triple-arch vista!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K07", samples=112, exposure=0.08)

m_stone   = make_stone_mat("K07_Stone", "old_stone_wall", scale=0.30, val=0.18, tint=(0.28, 0.52, 0.62), moss=0.26)
m_relief  = make_stone_mat("K07_Relief", "old_stone_wall", scale=0.42, val=0.20, tint=(0.34, 0.54, 0.64), relief_name="qin_relief_height.png", relief_str=0.72)
m_floor   = make_wet_floor_mat("K07_WetFloor", moss=0.46, puddle_rough=0.036, val=0.15)
m_rubble  = make_stone_mat("K07_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.30, 0.44, 0.52))
m_trough  = make_metal_mat("K07_ConcaveBronze", "green_metal_rust", scale=0.55, val=0.46, tint=(0.24, 0.72, 0.62), metal=0.74, rough_min=0.22, rough_max=0.52)
m_gold    = make_metal_mat("K07_GoldTrim", "metal_plate_02", scale=0.65, val=0.58, tint=(0.88, 0.68, 0.30), metal=0.80, relief_name="qin_relief_height.png")
m_iron    = make_metal_mat("K07_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_ember   = make_ember_mat("K07_Ember", strength=4.8)
m_sky     = make_sky_mat("K07_Sky", color=(0.58, 0.90, 1.0), strength=24.0)
m_smoke   = make_vol_mat("K07_Smoke", color=(0.56, 0.60, 0.64), density=0.085, scale=2.4)
m_mist    = make_vol_mat("K07_TripleMist", color=(0.48, 0.84, 0.96), density=0.017, scale=0.60)

HW = 6.2; Y0, Y_BACK = -5.5, 25.5
Z_SPR = 4.8; RX_V = HW; RZ_V = 5.0

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_fl = bmesh.new()
bm_trgh = bmesh.new(); bm_gold = bmesh.new(); bm_iron = bmesh.new()
bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. BARREL VAULT WITH 2 PAIRS OF HAUNCH SKYLIGHTS BETWEEN THE TRIPLE ARCHES!
def vpt(th, y, ro=0.0):
    return Vector(((RX_V+ro)*math.cos(th), y, Z_SPR + (RZ_V+ro)*math.sin(th)))

SKYS = [
    ("S1L", math.pi*0.5+0.34, math.pi*0.5+0.64,  2.5,  5.5),
    ("S1R", math.pi*0.5-0.64, math.pi*0.5-0.34,  2.5,  5.5),
    ("S2L", math.pi*0.5+0.34, math.pi*0.5+0.64, 10.5, 13.8),
    ("S2R", math.pi*0.5-0.64, math.pi*0.5-0.34, 10.5, 13.8),
]
def dedup(vals, eps=0.015):
    s = sorted(vals); out = [s[0]]
    for v in s[1:]:
        if v - out[-1] > eps: out.append(v)
    return out
ths = dedup([math.pi*i/36 for i in range(37)] + [s[1] for s in SKYS] + [s[2] for s in SKYS], 0.012)
ys  = dedup([Y0 + (Y_BACK-Y0)*i/34 for i in range(35)] + [s[3] for s in SKYS] + [s[4] for s in SKYS], 0.05)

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
    add_spot_light(f"K07_{sname}", lp, (0.0, 0.5*(y0+y1)+2.0, 2.5), 38000.0, color=(0.46, 0.90, 1.0), angle_deg=56, blend=0.68, radius=1.0)
finish_bm(bm_sky, "K07_Skylights", m_sky, auto_uv=False)

# Solid side walls + 3D Ashlar upper courses + front backstop
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 5.5), (15.0, 1.0, 12.0), bevel=0.0)
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 0.5), 10.0, 4.8), (1.0, 33.0, 10.5), bevel=0.0)
    add_ashlar_wall(bm_arch, sx*HW, -sx, Y0, 22.0, 2.2, 6.2, course_h=0.64, block_l=1.25, depth=0.36, seed=720+sx)
    add_bevel_box(bm_rel,  (sx*(HW - 0.12), 10.0, 4.55), (0.65, 31.0, 0.42), bevel=0.025)

# 2. THREE RECEDING MONUMENTAL GILDED-RELIEF SEMICIRCULAR ARCHWAYS (三拱听声廊!)
for ai, (ay, ar, az) in enumerate([(6.5, 4.85, 4.65), (14.8, 4.35, 4.85), (22.5, 3.65, 5.15)]):
    # Thick masonry arch wall diaphragm with semicircular opening
    for k in range(22):
        a0 = math.pi*k/22; a1 = math.pi*(k+1)/22
        x0, z0 = ar*math.cos(a0), az + ar*math.sin(a0)
        x1, z1 = ar*math.cos(a1), az + ar*math.sin(a1)
        # Carved gilded-verdigris archivolt molding ring!
        add_cyl_between(bm_gold, (x0, ay - 0.35, z0), (x1, ay - 0.35, z1), 0.28, 0.28, 10, cap=False)
        add_cyl_between(bm_rel,  ((ar+0.36)*math.cos(a0), ay - 0.28, az + (ar+0.36)*math.sin(a0)),
                        ((ar+0.36)*math.cos(a1), ay - 0.28, az + (ar+0.36)*math.sin(a1)), 0.26, 0.26, 8, cap=False)
        # Spandrel wall above arch
        v0 = bm_arch.verts.new((x0, ay-0.25, z0)); v1 = bm_arch.verts.new((x1, ay-0.25, z1))
        v2 = bm_arch.verts.new((x1, ay-0.25, 10.5)); v3 = bm_arch.verts.new((x0, ay-0.25, 10.5))
        bm_arch.faces.new((v0, v1, v2, v3))
    # Flanking massive piers
    for sx in (-1, 1):
        pw = max(0.8, HW - ar)
        add_bevel_box(bm_arch, (sx*(ar + pw*0.5), ay, az*0.55), (pw + 0.3, 0.85, az + 0.8), bevel=0.03)
# Misty far backstop behind 3rd arch
add_bevel_box(bm_arch, (0.0, Y_BACK + 5.5, 4.5), (14.0, 0.8, 11.0), bevel=0.0)

# 3. ASCENDING STAIRCASE + SIGNATURE TWIN CONCAVE BRONZE ACOUSTIC PARAPET TROUGHS!
ST_W = 4.05
add_flagstones(bm_fl, -HW, HW, Y0, -1.5, z=0.0, seed=701)
add_stone_stairs(bm_fl, -ST_W, ST_W, -1.5, 16.5, 0.0, 3.4, n_steps=16, seed=702)
add_bevel_box(bm_fl, (0.0, 22.5, 3.20), (14.0, 14.0, 0.45), bevel=0.0)
add_flagstones(bm_fl, -ST_W, ST_W, 16.5, Y_BACK + 4.5, z=3.4, seed=703)

# Sweeping Concave Semi-Cylindrical Verdigris-Bronze Acoustic Troughs running up BOTH sides of the stairs!
N_SEG_Y = 20; N_ARC = 14; TR_R = 0.78
for sx in (-1, 1):
    t_rings = []
    for iy in range(N_SEG_Y + 1):
        t = iy / N_SEG_Y
        y = -4.2 + 20.5 * t
        z_base = max(0.0, (y + 1.5) / 18.0 * 3.4) + 1.15
        cx = sx * (ST_W + 0.95)
        ring = []
        for ia in range(N_ARC + 1):
            # Concave semicircle opening inward toward corridor center!
            ang = -math.pi*0.5 + math.pi * (ia / N_ARC)
            px = cx + sx * (TR_R * math.cos(ang))
            pz = z_base + TR_R * math.sin(ang)
            ring.append(bm_trgh.verts.new((px, y, pz)))
        t_rings.append(ring)
    for iy in range(N_SEG_Y):
        for ia in range(N_ARC):
            if sx > 0:
                bm_trgh.faces.new((t_rings[iy][ia], t_rings[iy+1][ia], t_rings[iy+1][ia+1], t_rings[iy][ia+1]))
            else:
                bm_trgh.faces.new((t_rings[iy][ia], t_rings[iy][ia+1], t_rings[iy+1][ia+1], t_rings[iy+1][ia]))
    # Gilded carved Qin cloud-scroll top handrail & stone base curb framing the concave bronze channel!
    p_bot0 = Vector((sx*(ST_W + 0.35), -4.2, 0.35)); p_bot1 = Vector((sx*(ST_W + 0.35), 16.3, 3.75))
    p_top0 = Vector((sx*(ST_W + 0.35), -4.2, 1.98)); p_top1 = Vector((sx*(ST_W + 0.35), 16.3, 5.38))
    pitch = math.atan2(3.4, 20.5)
    add_bevel_box(bm_gold, 0.5*(p_top0+p_top1), (0.62, 20.8, 0.42), rot_euler=(pitch, 0, 0), bevel=0.025)
    add_bevel_box(bm_rel,  0.5*(p_bot0+p_bot1), (0.58, 20.8, 0.48), rot_euler=(pitch, 0, 0), bevel=0.025)

# 4. EIGHT BLAZING TRIPOD BRAZIERS STEPPING UP ALONG THE CONCAVE BRONZE TROUGHS + RUBBLE!
braz_pos = [
    (4.35, -2.0, 0.0,  1.08, 920.0),
    (3.95,  3.2, 0.90, 0.96, 760.0),
    (3.75,  8.5, 1.90, 0.88, 620.0),
    (3.55, 13.8, 2.90, 0.82, 520.0),
]
for idx, (bx_a, by, bz, sc, pw) in enumerate(braz_pos):
    for si, sx in enumerate((-1, 1)):
        add_brazier(bm_iron, bm_emb, bm_flm, (sx*bx_a, by, bz), scale=sc, light_power=pw,
                    m_smoke=m_smoke if idx < 2 else None, idx=idx*2 + si)

bm_rub = bmesh.new()
add_rubble(bm_rub, -2.4, 1.8, 1.2, 1.8, count=16, z=0.55, seed=71)
add_rubble(bm_rub,  2.5, 2.4, 1.1, 1.6, count=14, z=0.65, seed=72)
finish_bm(bm_rub, "K07_Rubble", m_rubble, uv_scale=0.80)

finish_bm(bm_arch, "K07_Architecture", m_stone, uv_scale=0.30)
finish_bm(bm_rel,  "K07_CarvedReliefs", m_relief, uv_scale=0.42)
finish_bm(bm_fl,   "K07_StairsAndFloor", m_floor, uv_scale=0.36)
finish_bm(bm_trgh, "K07_ConcaveBronzeTroughs", m_trough, smooth=True, uv_scale=0.55)
finish_bm(bm_gold, "K07_GildedFriezes", m_gold, smooth=True, uv_scale=0.65)
finish_bm(bm_iron, "K07_BrazierIron", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K07_Embers", m_ember, auto_uv=False)

# 5. ATMOSPHERIC MIST & TRIPLE-ARCH LIGHTING
add_area_light("K07_FarMistGlow", (0.0, 21.0, 7.5), (0.0, 25.5, 4.5), 8500.0, color=(0.48, 0.92, 1.0), size=7.5, glossy=True)
add_area_light("K07_CoolBounce", (0.0, 6.0, 2.2), (0.0, 8.0, 9.5), 2400.0, color=(0.30, 0.78, 1.0), size=8.0, glossy=False)
bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 15.5, 5.8), (11.0, 18.0, 8.5), bevel=0.0)
finish_bm(bm_v, "K07_TripleArchMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.75, 1.55), (0.0, 22.5, 4.85), lens=15.5)
save_and_render("K07", "K07_兵道至西清音堂三拱听声横廊")
