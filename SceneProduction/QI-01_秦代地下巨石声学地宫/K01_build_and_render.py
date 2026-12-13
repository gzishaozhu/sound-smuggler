"""
K01_南门厅至西司声署石廊 — AAA 1-to-1 Production Build & Render (v48.0)
Bespoke 1-to-1 geometry matching concept art:
- 4-tier stepped rectangular Qin corbelled coffer ceiling rising to open icy-cyan skylight shaft
- Symmetrical 3-bay recessed archive stone shelving walls separated by carved Qin relief pilasters
- Hundreds of rolled bamboo-slip scroll bundles, carved stone inscription tablets & bronze scroll tubes
- Monumental carved Qin doorway framed by vertical copper pipes revealing warm inner archive room & table
- 4 blazing pilaster torch sconces, 2 foreground + 1 doorway tripod braziers, wet mossy flagstones & rubble
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K01", samples=112, exposure=0.06)

# Materials
m_stone   = make_stone_mat("K01_Stone", "old_stone_wall", scale=0.32, val=0.18, tint=(0.28, 0.50, 0.62), moss=0.22)
m_relief  = make_stone_mat("K01_Relief", "old_stone_wall", scale=0.38, val=0.20, tint=(0.30, 0.52, 0.64), relief_name="qin_relief_height.png", relief_str=0.72)
m_floor   = make_wet_floor_mat("K01_WetFloor", moss=0.45, puddle_rough=0.035, val=0.14)
m_rubble  = make_stone_mat("K01_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.28, 0.44, 0.52))
m_scroll  = make_scroll_wood_mat("K01_Scrolls", color=(0.11, 0.072, 0.032), rough=0.82)
m_tablet  = make_stone_mat("K01_StoneTablet", "defense_wall", scale=0.65, val=0.18, tint=(0.38, 0.48, 0.52), relief_name="qin_relief_height.png", relief_str=0.55)
m_copper  = make_metal_mat("K01_Copper", "green_metal_rust", scale=0.65, val=0.48, tint=(0.28, 0.72, 0.62), metal=0.62)
m_iron    = make_metal_mat("K01_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_flame   = make_flame_mat("K01_Flame", strength=3.4)
m_ember   = make_ember_mat("K01_Ember", strength=4.8)
m_sky     = make_sky_mat("K01_Sky", color=(0.56, 0.88, 1.0), strength=22.0)
m_smoke   = make_vol_mat("K01_Smoke", color=(0.56, 0.60, 0.64), density=0.09, scale=2.4)
m_mist    = make_vol_mat("K01_SkyMist", color=(0.48, 0.82, 0.96), density=0.015, scale=0.55)

# Corridor dimensions
HW = 5.4     # Half-width
Y0, Y1 = -5.5, 17.5
H_WALL = 5.8

bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_scroll = bmesh.new()
bm_tab  = bmesh.new(); bm_cop = bmesh.new(); bm_iron   = bmesh.new()
bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. FOUR-TIER STEPPED RECTANGULAR CORBELLED COFFER CEILING (藻井阶梯叠涩顶)
tiers = [
    (HW,       Y0,   Y1,   H_WALL,       H_WALL + 0.65),
    (HW - 0.9, -2.5, 15.0, H_WALL + 0.65, H_WALL + 1.35),
    (HW - 1.8,  0.2, 12.6, H_WALL + 1.35, H_WALL + 2.05),
    (HW - 2.6,  2.5, 10.4, H_WALL + 2.05, H_WALL + 2.85),
    (HW - 3.3,  4.4,  8.6, H_WALL + 2.85, H_WALL + 4.20),
]
for ti, (w_in, ya, yb, za, zb) in enumerate(tiers):
    w_out = tiers[ti-1][0] + 0.6 if ti > 0 else HW + 1.4
    ya_o  = tiers[ti-1][1] - 0.4 if ti > 0 else Y0 - 0.8
    yb_o  = tiers[ti-1][2] + 0.4 if ti > 0 else Y1 + 0.8
    # Horizontal ledge ceiling frame around opening
    add_bevel_box(bm_arch, (-(w_in + w_out)*0.5, 0.5*(ya_o+yb_o), za), (w_out - w_in, yb_o - ya_o, 0.28), bevel=0.025)
    add_bevel_box(bm_arch, ( (w_in + w_out)*0.5, 0.5*(ya_o+yb_o), za), (w_out - w_in, yb_o - ya_o, 0.28), bevel=0.025)
    add_bevel_box(bm_arch, (0.0, 0.5*(ya_o + ya), za), (w_in*2.0 + 0.2, max(0.3, ya - ya_o), 0.28), bevel=0.025)
    add_bevel_box(bm_arch, (0.0, 0.5*(yb + yb_o), za), (w_in*2.0 + 0.2, max(0.3, yb_o - yb), 0.28), bevel=0.025)
    # Vertical riser sides
    zh = zb - za; zm = 0.5*(za + zb)
    add_bevel_box(bm_arch, (-w_in - 0.18, 0.5*(ya+yb), zm), (0.36, yb - ya + 0.5, zh), bevel=0.02)
    add_bevel_box(bm_arch, ( w_in + 0.18, 0.5*(ya+yb), zm), (0.36, yb - ya + 0.5, zh), bevel=0.02)
    add_bevel_box(bm_arch, (0.0, ya - 0.18, zm), (w_in*2.0 + 0.5, 0.36, zh), bevel=0.02)
    add_bevel_box(bm_arch, (0.0, yb + 0.18, zm), (w_in*2.0 + 0.5, 0.36, zh), bevel=0.02)

# Glowing skylight emitter at top of corbelled shaft
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, 6.5, H_WALL + 4.15), (4.5, 4.5, 0.12), bevel=0.0)
finish_bm(bm_sky, "K01_Skylight", m_sky, auto_uv=False)

# Front wall behind camera
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 3.5), (HW*2.5, 1.0, 8.0), bevel=0.0)

# 2. SYMMETRICAL 3-BAY ARCHIVE SCROLL SHELVING WALLS + CARVED PILASTERS
BAYS = [(-2.2, 2.2), (3.8, 8.2), (9.8, 14.2)]
PIL_YS = [-3.0, 3.0, 9.0, 15.0]
rng = random.Random(10101)

for sx in (-1, 1):
    # Solid backing wall behind shelf niches
    add_bevel_box(bm_arch, (sx*(HW + 1.15), 0.5*(Y0+Y1), H_WALL*0.5), (0.55, Y1 - Y0 + 1.0, H_WALL + 0.8), bevel=0.0)
    # Top cornice beam
    add_bevel_box(bm_rel, (sx*(HW - 0.15), 0.5*(Y0+Y1), H_WALL - 0.12), (0.85, Y1 - Y0, 0.42), bevel=0.025)
    # 4 Carved Qin Relief Pilasters
    for py in PIL_YS:
        add_bevel_box(bm_rel, (sx*(HW - 0.18), py, 0.45), (1.10, 1.48, 0.90), bevel=0.03)
        add_bevel_box(bm_rel, (sx*(HW - 0.14), py, 2.85), (0.88, 1.18, 4.10), bevel=0.03)
        add_bevel_box(bm_rel, (sx*(HW - 0.22), py, 5.15), (1.12, 1.48, 0.55), bevel=0.03)

    # 3 Deep Shelved Archive Bays filled with Bamboo Scrolls, Stone Tablets & Bronze Tubes!
    for bi, (ya, yb) in enumerate(BAYS):
        yc = 0.5*(ya + yb); bw = yb - ya
        # Carved lower plinth bench
        add_bevel_box(bm_rel, (sx*(HW + 0.35), yc, 0.42), (1.15, bw, 0.84), bevel=0.025)
        # 4 horizontal stone shelves
        shelf_zs = [0.88, 2.02, 3.16, 4.30]
        for sz in shelf_zs:
            add_bevel_box(bm_arch, (sx*(HW + 0.42), yc, sz), (1.05, bw + 0.1, 0.14), bevel=0.015)
            # Populate every shelf with pyramid stacks of rolled Qin bamboo-slip scrolls & carved stone tablets!
            cur_y = ya + 0.28
            while cur_y < yb - 0.35:
                kind = rng.choice(["scroll_stack", "scroll_stack", "tablet", "bronze_tubes"])
                if kind == "scroll_stack":
                    cols = rng.randint(3, 5)
                    r_sc = 0.095
                    for row in range(3):
                        n_in_row = max(1, cols - row)
                        for ci in range(n_in_row):
                            sy_s = cur_y + (ci + row*0.5) * (r_sc*2.05)
                            if sy_s > yb - 0.22: break
                            sz_s = sz + 0.08 + r_sc + row * (r_sc*1.78)
                            add_cyl_between(bm_scroll, (sx*(HW + 0.02), sy_s, sz_s), (sx*(HW + 0.78), sy_s, sz_s), r_sc, r_sc, segs=10)
                    cur_y += cols * 0.21 + 0.22
                elif kind == "tablet":
                    tw = rng.uniform(0.45, 0.65); th = rng.uniform(0.70, 0.92)
                    add_bevel_box(bm_tab, (sx*(HW + 0.38), cur_y + tw*0.5, sz + 0.08 + th*0.5),
                                  (0.16, tw, th), rot_euler=(0, 0, rng.uniform(-0.08, 0.08)), bevel=0.018)
                    cur_y += tw + 0.20
                else:
                    # Stacked horizontal bronze scroll canisters
                    for row in range(2):
                        add_cyl_between(bm_cop, (sx*(HW + 0.35), cur_y + 0.08, sz + 0.19 + row*0.24),
                                        (sx*(HW + 0.35), min(yb - 0.15, cur_y + 0.95), sz + 0.19 + row*0.24), 0.11, 0.11, segs=12)
                    cur_y += 1.05

# 3. FAR CARVED QIN DOORWAY + WARM AMBER-LIT INNER ARCHIVE CHAMBER!
DOOR_W = 2.65; DOOR_H = 3.85
for sx in (-1, 1):
    # Back wall flanks
    add_bevel_box(bm_arch, (sx*(DOOR_W*0.5 + (HW - DOOR_W*0.5)*0.5), Y1 + 0.4, H_WALL*0.5), (HW - DOOR_W*0.5 + 0.4, 0.85, H_WALL + 0.6), bevel=0.02)
    # Monumental carved doorway jamb pilasters
    add_bevel_box(bm_rel, (sx*(DOOR_W*0.5 + 0.58), Y1 - 0.15, DOOR_H*0.5 + 0.2), (1.05, 0.65, DOOR_H + 0.5), bevel=0.03)
    # Flanking vertical verdigris copper conduit pipes beside doorway
    add_cyl_between(bm_cop, (sx*(DOOR_W*0.5 + 1.48), Y1 - 0.10, 0.0), (sx*(DOOR_W*0.5 + 1.48), Y1 - 0.10, H_WALL), 0.16, 0.16, 16)
    add_cyl_between(bm_iron, (sx*(DOOR_W*0.5 + 1.48), Y1 - 0.10, 2.2), (sx*(DOOR_W*0.5 + 1.48), Y1 - 0.10, 2.34), 0.21, 0.21, 16)
# Carved lintel & frieze above doorway
add_bevel_box(bm_rel, (0.0, Y1 - 0.15, DOOR_H + 0.65), (DOOR_W + 2.35, 0.72, 1.25), bevel=0.035)
add_bevel_box(bm_arch, (0.0, Y1 + 0.4, DOOR_H + 1.55), (DOOR_W + 1.0, 0.85, 1.8), bevel=0.0)

# Warm Inner Archive Chamber visible straight through doorway (Y = 17.5 .. 24.5)
add_bevel_box(bm_arch, (0.0, Y1 + 6.8, 3.0), (7.5, 0.6, 6.5), bevel=0.0)
add_bevel_box(bm_arch, (-3.6, Y1 + 3.4, 3.0), (0.6, 7.2, 6.5), bevel=0.0)
add_bevel_box(bm_arch, ( 3.6, Y1 + 3.4, 3.0), (0.6, 7.2, 6.5), bevel=0.0)
add_bevel_box(bm_arch, (0.0, Y1 + 3.4, 5.8), (7.6, 7.2, 0.5), bevel=0.0)
# Inner room illuminated scroll bookcase + wooden scholar table + lamp
for sz in (1.2, 2.0, 2.8, 3.6):
    add_bevel_box(bm_arch, (0.0, Y1 + 6.1, sz), (3.4, 0.65, 0.10), bevel=0.01)
    for si in range(9):
        add_cyl_between(bm_scroll, (-1.4 + si*0.35, Y1 + 5.85, sz + 0.16), (-1.4 + si*0.35, Y1 + 6.32, sz + 0.16), 0.10, 0.10, 8)
add_bevel_box(bm_scroll, (0.0, Y1 + 3.8, 0.92), (2.4, 1.0, 0.12), bevel=0.015)
for lx in (-1.0, 1.0):
    add_bevel_box(bm_scroll, (lx, Y1 + 3.8, 0.45), (0.14, 0.85, 0.90), bevel=0.01)

# 4. WET MOSSY 3D FLAGSTONE FLOOR & FOREGROUND RUBBLE
bm_fl = bmesh.new()
add_bevel_box(bm_fl, (0.0, 9.5, -0.10), (14.0, 32.0, 0.12), bevel=0.0)
add_flagstones(bm_fl, -HW - 0.2, HW + 0.2, Y0, Y1 + 6.5, z=0.0, seed=101)
finish_bm(bm_fl, "K01_WetFlagstones", m_floor, uv_scale=0.38)

bm_rub = bmesh.new()
add_rubble(bm_rub, -4.2, -0.5, 1.3, 1.8, count=22, z=0.0, seed=11)
add_rubble(bm_rub,  3.8, 13.8, 1.2, 1.6, count=16, z=0.0, seed=12)
add_rubble(bm_rub, -3.6, 13.8, 1.0, 1.4, count=14, z=0.0, seed=13)
finish_bm(bm_rub, "K01_Rubble", m_rubble, uv_scale=0.80)

# 5. TORCH SCONCES & TRIPOD FIRE BRAZIERS
for idx, (sx, py) in enumerate([(-1, 3.0), (1, 3.0), (-1, 9.0), (1, 9.0)]):
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (sx*(HW - 0.72), py, 2.55), wall_dir=(-sx, 0, 0),
                    scale=0.92, light_power=420.0, m_smoke=m_smoke if idx < 2 else None, idx=idx)
# Doorway jamb sconces
for idx, sx in enumerate((-1, 1)):
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (sx*(DOOR_W*0.5 + 0.62), Y1 - 0.58, 2.25), wall_dir=(0, -1, 0),
                    scale=0.72, light_power=260.0, idx=10+idx)
# 2 Foreground tripod braziers + 1 far-right doorway brazier
add_brazier(bm_iron, bm_emb, bm_flm, (-3.65, 3.6, 0.0), scale=0.96, light_power=780.0, m_smoke=m_smoke, idx=20)
add_brazier(bm_iron, bm_emb, bm_flm, ( 3.65, 3.6, 0.0), scale=0.96, light_power=780.0, m_smoke=m_smoke, idx=21)
add_brazier(bm_iron, bm_emb, bm_flm, ( 1.85, Y1 - 1.1, 0.0), scale=0.78, light_power=520.0, m_smoke=None, idx=22)

finish_bm(bm_arch,   "K01_Architecture", m_stone, uv_scale=0.32)
finish_bm(bm_rel,    "K01_ReliefPilasters", m_relief, uv_scale=0.40)
finish_bm(bm_scroll, "K01_BambooScrolls", m_scroll, smooth=True, uv_scale=1.2)
finish_bm(bm_tab,    "K01_StoneTablets", m_tablet, uv_scale=0.65)
finish_bm(bm_cop,    "K01_CopperDetails", m_copper, smooth=True, uv_scale=0.65)
finish_bm(bm_iron,   "K01_IronHardware", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,    "K01_Embers", m_ember, auto_uv=False)
finish_bm(bm_flm,    "K01_Flames", m_flame, smooth=True, auto_uv=False)

# 6. LIGHTING & FULL-DEPTH COOL CYAN SKYLIGHT MIST
add_spot_light("K01_SkySpot", (0.0, 6.5, H_WALL + 3.8), (0.0, 7.2, 0.0), 58000.0,
               color=(0.42, 0.84, 1.0), angle_deg=60, blend=0.68, radius=1.2)
add_area_light("K01_SkyFill", (0.0, 6.5, H_WALL + 0.5), (0.0, 6.5, 0.0), 2200.0,
               color=(0.34, 0.78, 0.98), size=6.5)
add_area_light("K01_FrontCoolBounce", (0.0, -3.2, 4.0), (0.0, 4.5, 2.2), 1400.0,
               color=(0.32, 0.72, 0.94), size=7.5)
add_area_light("K01_CeilingCoolUp", (0.0, 4.0, 1.8), (0.0, 6.0, 9.5), 2200.0,
               color=(0.28, 0.74, 0.98), size=8.0)
# Warm golden amber light inside far archive room!
ld_in = bpy.data.lights.new("K01_InnerRoomWarm", 'POINT')
ld_in.color = (1.0, 0.56, 0.16); ld_in.energy = 2800.0; ld_in.shadow_soft_size = 0.85
lo_in = bpy.data.objects.new(ld_in.name, ld_in); lo_in.location = (0.0, Y1 + 3.6, 2.8)
lo_in.visible_glossy = False
bpy.context.collection.objects.link(lo_in)

# Full-hall atmospheric depth haze so skylight spot carves real volumetric god-rays (ZERO floating fog ball!)
bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 8.5, 4.8), (13.0, 22.0, 10.5), bevel=0.0)
finish_bm(bm_v, "K01_SkylightMist", m_mist, auto_uv=False)

# Camera (symmetrical wide archive corridor perspective!)
setup_camera((0.0, -4.45, 2.05), (0.0, 17.5, 2.75), lens=16.5)
save_and_render("K01", "K01_南门厅至西司声署石廊")
