"""
K02_南门厅至东司声署石廊 — AAA 1-to-1 Production Build & Render (v49.0)
Bespoke 1-to-1 geometry matching concept art:
- 4-tier stepped rectangular Qin corbelled coffer ceiling topped by grated louver cyan skylight
- Left wall: 3 recessed semicircular arched niches with shelves holding embossed verdigris-bronze Qin jars
- Right wall (HERO): Colossal flanged riveted verdigris-copper acoustic conduit pipe running along floor
  from foreground right all the way to doorway, beneath 3 arched acoustic rack/scroll niches
- Far back doorway opening directly into blazing orange-gold Foundry Chamber with giant suspended
  gold Qin Great Bell, molten casting pit & silhouetted bronze gears!
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qi01_aaa_lib import *

scene = setup_scene("K02", samples=112, exposure=0.06)

m_stone   = make_stone_mat("K02_Stone", "old_stone_wall", scale=0.32, val=0.18, tint=(0.28, 0.50, 0.62), moss=0.22)
m_relief  = make_stone_mat("K02_Relief", "old_stone_wall", scale=0.38, val=0.20, tint=(0.30, 0.52, 0.64), relief_name="qin_relief_height.png", relief_str=0.72)
m_floor   = make_wet_floor_mat("K02_WetFloor", moss=0.46, puddle_rough=0.036, val=0.14)
m_rubble  = make_stone_mat("K02_Rubble", "rock_face_03", scale=0.75, val=0.12, tint=(0.28, 0.44, 0.52))
m_copper  = make_metal_mat("K02_HeroCopper", "green_metal_rust", scale=0.58, val=0.46, tint=(0.24, 0.72, 0.64), metal=0.64, rough_min=0.26, rough_max=0.62)
m_gold    = make_metal_mat("K02_BellGold", "metal_plate_02", scale=0.75, val=0.62, tint=(0.94, 0.70, 0.28), metal=0.86, relief_name="qin_bell_relief_2k.png")
m_iron    = make_metal_mat("K02_Iron", "rust_coarse_01", scale=1.3, val=0.14, tint=(0.46, 0.36, 0.28), metal=0.84)
m_scroll  = make_scroll_wood_mat("K02_WoodScroll", color=(0.13, 0.08, 0.035), rough=0.80)
m_flame   = make_flame_mat("K02_Flame", strength=3.4)
m_ember   = make_ember_mat("K02_Ember", strength=4.8)
m_molten  = make_sky_mat("K02_Molten", color=(1.0, 0.42, 0.05), strength=18.0)
m_sky     = make_sky_mat("K02_Sky", color=(0.56, 0.88, 1.0), strength=22.0)
m_smoke   = make_vol_mat("K02_Smoke", color=(0.56, 0.60, 0.64), density=0.085, scale=2.4)
m_mist    = make_vol_mat("K02_SkyMist", color=(0.48, 0.82, 0.96), density=0.015, scale=0.55)

HW = 5.4; Y0, Y1 = -5.5, 17.5; H_WALL = 5.8
bm_arch = bmesh.new(); bm_rel = bmesh.new(); bm_cop = bmesh.new()
bm_gold = bmesh.new(); bm_iron = bmesh.new(); bm_scr = bmesh.new()
bm_emb  = bmesh.new(); bm_flm = bmesh.new()

# 1. 4-TIER STEPPED CORBELLED CEILING + GRATED LOUVER SKYLIGHT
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
    add_bevel_box(bm_arch, (-(w_in + w_out)*0.5, 0.5*(ya_o+yb_o), za), (w_out - w_in, yb_o - ya_o, 0.28), bevel=0.025)
    add_bevel_box(bm_arch, ( (w_in + w_out)*0.5, 0.5*(ya_o+yb_o), za), (w_out - w_in, yb_o - ya_o, 0.28), bevel=0.025)
    add_bevel_box(bm_arch, (0.0, 0.5*(ya_o + ya), za), (w_in*2.0 + 0.2, max(0.3, ya - ya_o), 0.28), bevel=0.025)
    add_bevel_box(bm_arch, (0.0, 0.5*(yb + yb_o), za), (w_in*2.0 + 0.2, max(0.3, yb_o - yb), 0.28), bevel=0.025)
    zh = zb - za; zm = 0.5*(za + zb)
    add_bevel_box(bm_arch, (-w_in - 0.18, 0.5*(ya+yb), zm), (0.36, yb - ya + 0.5, zh), bevel=0.02)
    add_bevel_box(bm_arch, ( w_in + 0.18, 0.5*(ya+yb), zm), (0.36, yb - ya + 0.5, zh), bevel=0.02)
    add_bevel_box(bm_arch, (0.0, ya - 0.18, zm), (w_in*2.0 + 0.5, 0.36, zh), bevel=0.02)
    add_bevel_box(bm_arch, (0.0, yb + 0.18, zm), (w_in*2.0 + 0.5, 0.36, zh), bevel=0.02)

# Grated stone/iron louvers across skylight shaft
for li in range(9):
    lx = -1.8 + 3.6 * li / 8.0
    add_bevel_box(bm_arch, (lx, 6.5, H_WALL + 3.75), (0.14, 4.3, 0.32), bevel=0.01)
add_bevel_box(bm_arch, (0.0, 6.5, H_WALL + 3.75), (4.2, 0.16, 0.32), bevel=0.01)
bm_sky = bmesh.new()
add_bevel_box(bm_sky, (0.0, 6.5, H_WALL + 4.18), (4.5, 4.5, 0.12), bevel=0.0)
finish_bm(bm_sky, "K02_Skylight", m_sky, auto_uv=False)
add_bevel_box(bm_arch, (0.0, Y0 - 0.5, 3.5), (HW*2.5, 1.0, 8.0), bevel=0.0)

# 2. ARCHED SIDE WALL NICHES WITH BRONZE JARS (LEFT) & ACOUSTIC FRAMES (RIGHT)
BAYS = [(-2.2, 2.2), (3.8, 8.2), (9.8, 14.2)]
PIL_YS = [-3.0, 3.0, 9.0, 15.0]
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(HW + 1.15), 0.5*(Y0+Y1), H_WALL*0.5), (0.55, Y1 - Y0 + 1.0, H_WALL + 0.8), bevel=0.0)
    add_bevel_box(bm_rel, (sx*(HW - 0.15), 0.5*(Y0+Y1), H_WALL - 0.12), (0.85, Y1 - Y0, 0.42), bevel=0.025)
    for py in PIL_YS:
        add_bevel_box(bm_rel, (sx*(HW - 0.18), py, 0.45), (1.10, 1.48, 0.90), bevel=0.03)
        add_bevel_box(bm_rel, (sx*(HW - 0.14), py, 2.85), (0.88, 1.18, 4.10), bevel=0.03)
        add_bevel_box(bm_rel, (sx*(HW - 0.22), py, 5.15), (1.12, 1.48, 0.55), bevel=0.03)
    for bi, (ya, yb) in enumerate(BAYS):
        yc = 0.5*(ya + yb); ar = 1.95; spr_z = 3.25
        # Semicircular arch spandrel & archivolt molding
        for k in range(14):
            a0 = math.pi*k/14; a1 = math.pi*(k+1)/14
            ya0, za0 = yc + ar*math.cos(a0), spr_z + ar*math.sin(a0)
            ya1, za1 = yc + ar*math.cos(a1), spr_z + ar*math.sin(a1)
            add_cyl_between(bm_rel, (sx*(HW - 0.08), ya0, za0), (sx*(HW - 0.08), ya1, za1), 0.18, 0.18, 8, cap=False)
            v0 = bm_arch.verts.new((sx*HW, ya0, za0)); v1 = bm_arch.verts.new((sx*HW, ya1, za1))
            v2 = bm_arch.verts.new((sx*HW, ya1, H_WALL)); v3 = bm_arch.verts.new((sx*HW, ya0, H_WALL))
            bm_arch.faces.new((v0, v1, v2, v3) if sx > 0 else (v0, v3, v2, v1))
        # Shelves inside arched bay
        add_bevel_box(bm_rel, (sx*(HW + 0.38), yc, 0.45), (1.05, yb - ya, 0.90), bevel=0.025)
        for sz in (1.75, 2.85):
            add_bevel_box(bm_arch, (sx*(HW + 0.42), yc, sz), (0.98, yb - ya, 0.14), bevel=0.015)
        if sx < 0:
            # Left wall: Embossed bronze acoustic jars & canisters!
            for sz in (0.92, 2.92):
                for ji, dy in enumerate((-1.2, -0.3, 0.6, 1.3)):
                    jr = 0.24 if ji % 2 == 0 else 0.18; jh = 0.62 if ji % 2 == 0 else 0.48
                    add_cyl_between(bm_cop, (sx*(HW + 0.35), yc + dy, sz), (sx*(HW + 0.35), yc + dy, sz + jh*0.75), jr*0.82, jr, 14)
                    add_cyl_between(bm_cop, (sx*(HW + 0.35), yc + dy, sz + jh*0.75), (sx*(HW + 0.35), yc + dy, sz + jh), jr*0.58, jr*0.64, 14)
        else:
            # Right wall: wooden frame rack + bronze acoustic tubes + scrolls
            for sz in (1.82, 2.92):
                add_bevel_box(bm_scr, (sx*(HW + 0.38), yc, sz + 0.45), (0.35, 2.4, 0.10), bevel=0.01)
                for dy in (-0.9, 0.0, 0.9):
                    add_bevel_box(bm_scr, (sx*(HW + 0.38), yc + dy, sz + 0.28), (0.14, 0.12, 0.56), bevel=0.01)

# 3. HERO FOREGROUND-TO-BACK GIANT FLANGED RIVETED COPPER PIPE ON RIGHT FLOOR!
PX_PIPE = 3.55; PZ_PIPE = 0.72; PR_PIPE = 0.54
add_cyl_between(bm_cop, (PX_PIPE, Y0 - 0.5, PZ_PIPE), (PX_PIPE, Y1 - 0.2, PZ_PIPE), PR_PIPE, PR_PIPE, segs=28)
yf = -4.2
while yf < Y1 - 0.4:
    # Raised bolted flange collar
    add_cyl_between(bm_cop, (PX_PIPE, yf - 0.09, PZ_PIPE), (PX_PIPE, yf + 0.09, PZ_PIPE), PR_PIPE*1.16, PR_PIPE*1.16, segs=28)
    # 12 3D flange bolt heads!
    for bi in range(12):
        a = math.tau*bi/12
        bx = PX_PIPE + math.cos(a)*(PR_PIPE*1.10); bz = PZ_PIPE + math.sin(a)*(PR_PIPE*1.10)
        add_cyl_between(bm_iron, (bx, yf - 0.13, bz), (bx, yf + 0.13, bz), 0.032, 0.032, 6)
    # Stone cradle support block every other flange
    if int(round((yf + 4.2)/1.45)) % 2 == 0:
        add_bevel_box(bm_arch, (PX_PIPE, yf + 0.7, 0.18), (1.18, 0.42, 0.38), bevel=0.02)
    yf += 1.45

# 4. FAR DOORWAY + BLAZING INNER FOUNDRY CHAMBER WITH GIANT GOLD QIN BELL & GEARS!
DOOR_W = 2.65; DOOR_H = 3.85
for sx in (-1, 1):
    add_bevel_box(bm_arch, (sx*(DOOR_W*0.5 + (HW - DOOR_W*0.5)*0.5), Y1 + 0.4, H_WALL*0.5), (HW - DOOR_W*0.5 + 0.4, 0.85, H_WALL + 0.6), bevel=0.02)
    add_bevel_box(bm_rel, (sx*(DOOR_W*0.5 + 0.58), Y1 - 0.15, DOOR_H*0.5 + 0.2), (1.05, 0.65, DOOR_H + 0.5), bevel=0.03)
    add_cyl_between(bm_cop, (sx*(DOOR_W*0.5 + 1.48), Y1 - 0.10, 0.0), (sx*(DOOR_W*0.5 + 1.48), Y1 - 0.10, H_WALL), 0.16, 0.16, 16)
add_bevel_box(bm_rel, (0.0, Y1 - 0.15, DOOR_H + 0.65), (DOOR_W + 2.35, 0.72, 1.25), bevel=0.035)
add_bevel_box(bm_arch, (0.0, Y1 + 0.4, DOOR_H + 1.55), (DOOR_W + 1.0, 0.85, 1.8), bevel=0.0)

# Inner Foundry Room (Y = 17.5 .. 25.5)
add_bevel_box(bm_arch, (0.0, Y1 + 7.5, 3.2), (9.5, 0.6, 7.5), bevel=0.0)
add_bevel_box(bm_arch, (-4.5, Y1 + 3.8, 3.2), (0.6, 8.0, 7.5), bevel=0.0)
add_bevel_box(bm_arch, ( 4.5, Y1 + 3.8, 3.2), (0.6, 8.0, 7.5), bevel=0.0)
add_bevel_box(bm_arch, (0.0, Y1 + 3.8, 6.4), (9.5, 8.0, 0.5), bevel=0.0)
# Hero Suspended Embossed Gold Qin Great Bell!
add_cyl_between(bm_gold, (0.0, Y1 + 3.8, 1.55), (0.0, Y1 + 3.8, 2.95), 0.68, 0.44, 24)
add_cyl_between(bm_gold, (0.0, Y1 + 3.8, 2.95), (0.0, Y1 + 3.8, 3.40), 0.18, 0.14, 14)
add_chain(bm_iron, (-0.18, Y1 + 3.8, 3.25), (-0.18, Y1 + 3.8, 6.2), 0.18, 0.025)
add_chain(bm_iron, ( 0.18, Y1 + 3.8, 3.25), ( 0.18, Y1 + 3.8, 6.2), 0.18, 0.025)
# Silhouetted giant foundry gears behind the hanging bell
for gx, gz, gr in ((-1.15, 2.65, 1.05), (1.15, 2.95, 1.20)):
    for k in range(20):
        a0 = math.tau*k/20; a1 = math.tau*(k+1)/20
        add_cyl_between(bm_gold, (gx+gr*math.cos(a0), Y1+5.8, gz+gr*math.sin(a0)),
                        (gx+gr*math.cos(a1), Y1+5.8, gz+gr*math.sin(a1)), 0.11, 0.11, 8, cap=False)
    for sp in range(6):
        a = math.tau*sp/6
        add_cyl_between(bm_gold, (gx, Y1+5.8, gz), (gx+gr*math.cos(a), Y1+5.8, gz+gr*math.sin(a)), 0.06, 0.06, 6)
# Molten crucible pit glowing right beneath the suspended bell!
bm_mol = bmesh.new()
add_cyl_between(bm_mol, (0.0, Y1 + 3.8, 0.02), (0.0, Y1 + 3.8, 0.14), 1.15, 1.15, 24)
finish_bm(bm_mol, "K02_MoltenCrucible", m_molten, auto_uv=False)

# 5. WET MOSSY FLOOR, RUBBLE, SCONCES & BRAZIERS
bm_fl = bmesh.new()
add_bevel_box(bm_fl, (0.0, 10.0, -0.10), (14.0, 34.0, 0.12), bevel=0.0)
add_flagstones(bm_fl, -HW - 0.2, HW + 0.2, Y0, Y1 + 7.2, z=0.0, seed=102)
finish_bm(bm_fl, "K02_WetFlagstones", m_floor, uv_scale=0.38)

bm_rub = bmesh.new()
add_rubble(bm_rub, -4.1, -0.4, 1.3, 1.9, count=24, z=0.0, seed=21)
add_rubble(bm_rub, -3.5, 13.8, 1.1, 1.5, count=14, z=0.0, seed=22)
finish_bm(bm_rub, "K02_Rubble", m_rubble, uv_scale=0.80)

for idx, (sx, py) in enumerate([(-1, 3.0), (1, 3.0), (-1, 9.0), (1, 9.0)]):
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (sx*(HW - 0.72), py, 2.55), wall_dir=(-sx, 0, 0),
                    scale=0.92, light_power=420.0, m_smoke=m_smoke if idx == 0 else None, idx=idx)
for idx, sx in enumerate((-1, 1)):
    add_wall_sconce(bm_iron, bm_emb, bm_flm, (sx*(DOOR_W*0.5 + 0.62), Y1 - 0.58, 2.25), wall_dir=(0, -1, 0),
                    scale=0.72, light_power=260.0, idx=10+idx)
# Left foreground brazier + far-right doorway brazier (no front-right brazier since giant copper pipe occupies right floor!)
add_brazier(bm_iron, bm_emb, bm_flm, (-3.65, 3.6, 0.0), scale=0.96, light_power=780.0, m_smoke=m_smoke, idx=20)
add_brazier(bm_iron, bm_emb, bm_flm, ( 1.85, Y1 - 1.1, 0.0), scale=0.78, light_power=520.0, m_smoke=None, idx=21)

finish_bm(bm_arch, "K02_Architecture", m_stone, uv_scale=0.32)
finish_bm(bm_rel,  "K02_ReliefPilasters", m_relief, uv_scale=0.40)
finish_bm(bm_cop,  "K02_CopperPipeAndJars", m_copper, smooth=True, uv_scale=0.58)
finish_bm(bm_gold, "K02_FoundryBellGears", m_gold, smooth=True, uv_scale=0.75)
finish_bm(bm_scr,  "K02_WoodRacks", m_scroll, uv_scale=1.0)
finish_bm(bm_iron, "K02_IronHardware", m_iron, smooth=True, uv_scale=1.0)
finish_bm(bm_emb,  "K02_Embers", m_ember, auto_uv=False)
finish_bm(bm_flm,  "K02_Flames", m_flame, smooth=True, auto_uv=False)

# 6. LIGHTING & FULL-DEPTH VOLUMETRIC SKYLIGHT MIST
add_spot_light("K02_SkySpot", (0.0, 6.5, H_WALL + 3.8), (0.0, 7.2, 0.0), 58000.0,
               color=(0.42, 0.84, 1.0), angle_deg=60, blend=0.68, radius=1.2)
add_area_light("K02_SkyFill", (0.0, 6.5, H_WALL + 0.5), (0.0, 6.5, 0.0), 2200.0,
               color=(0.36, 0.78, 0.98), size=6.5)
add_area_light("K02_FrontCoolBounce", (0.0, -3.2, 4.0), (0.0, 4.5, 2.0), 1500.0,
               color=(0.34, 0.74, 0.94), size=7.5)
add_area_light("K02_CeilingCoolUp", (0.0, 4.0, 1.8), (0.0, 6.0, 9.5), 2200.0,
               color=(0.28, 0.74, 0.98), size=8.0)
# Blazing molten orange glow inside far Foundry Bell Room!
ld_f = bpy.data.lights.new("K02_FoundryGlow", 'POINT')
ld_f.color = (1.0, 0.44, 0.08); ld_f.energy = 6200.0; ld_f.shadow_soft_size = 0.85
lo_f = bpy.data.objects.new(ld_f.name, ld_f); lo_f.location = (0.0, Y1 + 3.6, 1.45)
lo_f.visible_glossy = False
bpy.context.collection.objects.link(lo_f)

bm_v = bmesh.new(); add_bevel_box(bm_v, (0.0, 8.5, 4.8), (13.0, 22.0, 10.5), bevel=0.0)
finish_bm(bm_v, "K02_SkylightMist", m_mist, auto_uv=False)

setup_camera((0.0, -4.45, 2.05), (0.0, 17.5, 2.75), lens=16.5)
save_and_render("K02", "K02_南门厅至东司声署石廊")
