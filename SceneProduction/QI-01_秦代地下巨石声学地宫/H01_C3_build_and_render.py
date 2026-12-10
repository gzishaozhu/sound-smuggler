# -*- coding: utf-8 -*-
"""
QI-01 v12.3 Scene 01/50: H01_C3_南入口检声门厅 (True Monumental Scale & Slender 9:1 Column Proportions)
- 37m wide x 56m deep x 18m tall cavernous cathedral-scale Qin underground hall
- Slender soaring 9:1 cylindrical carved cloud-relief columns (r=0.68m, h=11.8m) framing wide misty side aisles
- ALL 4 central skylights + side skylights clearly visible in 18mm wide cinematic framing
- 3D beveled wet mossy flagstones + crisp fiery orange-gold flames + distant misty verdigris gate
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

V12_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_秦代地下巨石声学地宫_v12_精雕逐厅版"
if V12_DIR not in sys.path:
    sys.path.insert(0, V12_DIR)

import qi01_v12_lib as lib

OUT_BLEND = os.path.join(V12_DIR, "H01_C3_南入口检声门厅_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H01_C3_南入口检声门厅_v12.jpg")
os.makedirs(V12_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H01_Architecture")
col_prop = bpy.data.collections.new("02_H01_HeroProps")
col_lgt = bpy.data.collections.new("03_H01_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# 1. VAST 37m x 56m FLOOR WITH 3D BEVELED WET MOSSY FLAGSTONES & CENTRAL ECHO PIT
# ==============================================================================
PIT_X = 6.6
PIT_Y1, PIT_Y2 = 12.6, 39.0
lib.add_3d_flagstone_paving(-15.5, 15.5, -1.5, PIT_Y1, 0.0, mats, col_arch, tile_w=1.15, tile_h=0.95)
lib.add_3d_flagstone_paving(-15.5, -PIT_X, PIT_Y1, 28.0, 0.0, mats, col_arch, tile_w=1.20, tile_h=1.05)
lib.add_3d_flagstone_paving(PIT_X, 15.5, PIT_Y1, 28.0, 0.0, mats, col_arch, tile_w=1.20, tile_h=1.05)
lib.add_bevel_box("Floor_North", -19.0, 19.0, PIT_Y2, 56.0, -0.8, 0.0, mats["floor"], col_arch, 0.02, uv=0.22)
lib.add_bevel_box("Floor_WestFar", -19.0, -PIT_X, 28.0, PIT_Y2, -0.8, 0.0, mats["floor"], col_arch, 0.02, uv=0.22)
lib.add_bevel_box("Floor_EastFar", PIT_X, 19.0, 28.0, PIT_Y2, -0.8, 0.0, mats["floor"], col_arch, 0.02, uv=0.22)

# Deep subterranean sunken pit
lib.add_bevel_box("Pit_WallS", -PIT_X - 0.3, PIT_X + 0.3, PIT_Y1 - 0.2, PIT_Y1 + 0.2, -7.0, 0.0, mats["granite"], col_arch, 0.02)
lib.add_bevel_box("Pit_WallN", -PIT_X - 0.3, PIT_X + 0.3, PIT_Y2 - 0.2, PIT_Y2 + 0.2, -7.0, 0.0, mats["granite"], col_arch, 0.02)
lib.add_bevel_box("Pit_WallW", -PIT_X - 0.4, -PIT_X, PIT_Y1 - 0.2, PIT_Y2 + 0.2, -7.0, 0.0, mats["granite"], col_arch, 0.02)
lib.add_bevel_box("Pit_WallE", PIT_X, PIT_X + 0.4, PIT_Y1 - 0.2, PIT_Y2 + 0.2, -7.0, 0.0, mats["granite"], col_arch, 0.02)
lib.add_bevel_box("Pit_Floor", -PIT_X - 0.5, PIT_X + 0.5, PIT_Y1 - 0.5, PIT_Y2 + 0.5, -7.5, -7.0, mats["floor"], col_arch, 0.02)

# Outer enclosing masonry walls (37m wide cavernous aisles!)
lib.add_bevel_box("Wall_OuterW", -19.5, -18.2, -4.0, 56.0, 0.0, 15.0, mats["granite"], col_arch, 0.03)
lib.add_bevel_box("Wall_OuterE", 18.2, 19.5, -4.0, 56.0, 0.0, 15.0, mats["granite"], col_arch, 0.03)
lib.add_bevel_box("Wall_OuterS", -19.5, 19.5, -4.8, -3.8, 0.0, 19.0, mats["granite"], col_arch, 0.03)
lib.add_bevel_box("Wall_OuterN", -19.5, 19.5, 53.6, 55.5, 0.0, 19.0, mats["granite"], col_arch, 0.03)

# ==============================================================================
# 2. SEVEN PAIRS OF SLENDER SOARING 9:1 CYLINDRICAL CARVED CLOUD-RELIEF COLUMNS
# ==============================================================================
COL_X = 8.4
COL_H = 11.8
COL_R = 0.68
COL_YS = [4.8, 11.4, 18.0, 24.6, 31.2, 37.8, 44.4]
for idx, cy in enumerate(COL_YS):
    use_disp = (idx < 2)
    lib.add_round_qin_column(-COL_X, cy, 0.0, COL_H, COL_R, mats, col_arch, high_detail_disp=use_disp)
    lib.add_round_qin_column(COL_X, cy, 0.0, COL_H, COL_R, mats, col_arch, high_detail_disp=use_disp)
    lib.add_bevel_box("WallPilasterW", -18.3, -17.0, cy - 0.85, cy + 0.85, 0.0, 13.0, mats["relief"], col_arch, 0.04)
    lib.add_bevel_box("WallPilasterE", 17.0, 18.3, cy - 0.85, cy + 0.85, 0.0, 13.0, mats["relief"], col_arch, 0.04)

# ==============================================================================
# 3. 4-TIER STEPPED CORBELLED COFFERED CEILING (11.8m -> 17.6m) + ALL 4 VISIBLE SKYLIGHTS!
# ==============================================================================
lib.add_bevel_box("Beam_MainW", -COL_X - 1.2, -COL_X + 1.2, -4.0, 54.0, COL_H, COL_H + 1.1, mats["ceiling"], col_arch, 0.04)
lib.add_bevel_box("Beam_MainE", COL_X - 1.2, COL_X + 1.2, -4.0, 54.0, COL_H, COL_H + 1.1, mats["ceiling"], col_arch, 0.04)

tiers = [
    (7.0, 12.9, 14.1),
    (5.5, 14.1, 15.3),
    (4.0, 15.3, 16.5),
    (2.5, 16.5, 17.7),
]
for tx, z0, z1 in tiers:
    lib.add_bevel_box("CorbelW", -tx - 1.8, -tx, -4.0, 54.0, z0, z1, mats["ceiling"], col_arch, 0.04)
    lib.add_bevel_box("CorbelE", tx, tx + 1.8, -4.0, 54.0, z0, z1, mats["ceiling"], col_arch, 0.04)
    for by in range(-2, 52, 3):
        lib.add_bevel_box("BracketW", -tx - 0.85, -tx + 0.14, by - 0.28, by + 0.28, z0 - 0.28, z0 + 0.35, mats["relief"], col_arch, 0.02)
        lib.add_bevel_box("BracketE", tx - 0.14, tx + 0.85, by - 0.28, by + 0.28, z0 - 0.28, z0 + 0.35, mats["relief"], col_arch, 0.02)

SKYLIGHT_YS = [12.5, 20.5, 28.5, 36.5]
y_cursor = -4.0
for sy in SKYLIGHT_YS:
    y_open_a, y_open_b = sy - 2.2, sy + 2.2
    lib.add_bevel_box("RidgeSolid", -2.8, 2.8, y_cursor, y_open_a, 17.5, 18.8, mats["ceiling"], col_arch, 0.03)
    lib.add_bevel_box("SkyFrameS", -2.6, 2.6, y_open_a - 0.28, y_open_a, 17.5, 19.6, mats["relief"], col_arch, 0.02)
    lib.add_bevel_box("SkyFrameN", -2.6, 2.6, y_open_b, y_open_b + 0.28, 17.5, 19.6, mats["relief"], col_arch, 0.02)
    lib.add_bevel_box("SkyGlow", -2.45, 2.45, y_open_a, y_open_b, 19.1, 19.3, mats["skylight"], col_arch, 0.0)
    ld = bpy.data.lights.new(f"SkySpot_{int(sy)}", type='SPOT')
    ld.energy = 125000.0
    ld.color = (0.44, 0.86, 1.0)
    ld.spot_size = math.radians(32.0)
    ld.spot_blend = 0.68
    ld.shadow_soft_size = 1.6
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (0.0, sy, 18.8)
    lo.rotation_euler = (Vector((0.0, sy + 1.0, 0.0)) - Vector(lo.location)).to_track_quat('-Z', 'Y').to_euler()
    col_lgt.objects.link(lo)
    y_cursor = y_open_b
lib.add_bevel_box("RidgeSolidEnd", -2.8, 2.8, y_cursor, 54.5, 17.5, 18.8, mats["ceiling"], col_arch, 0.03)

for side in (-1, 1):
    xa, xb = (side * 9.5, side * 18.4)
    xlo, xhi = min(xa, xb), max(xa, xb)
    s_cur = -4.0
    for sy in (11.5, 26.5, 41.5):
        lib.add_bevel_box("AisleCeil", xlo, xhi, s_cur, sy - 2.4, 12.2, 13.2, mats["ceiling"], col_arch, 0.03)
        lib.add_bevel_box("AisleSkyGlow", xlo + 1.4, xhi - 1.4, sy - 2.4, sy + 2.4, 13.8, 14.0, mats["skylight"], col_arch, 0.0)
        lib.add_bevel_box("AisleSkyW", xlo, xlo + 1.4, sy - 2.4, sy + 2.4, 12.2, 14.0, mats["ceiling"], col_arch, 0.02)
        lib.add_bevel_box("AisleSkyE", xhi - 1.4, xhi, sy - 2.4, sy + 2.4, 12.2, 14.0, mats["ceiling"], col_arch, 0.02)
        ld = bpy.data.lights.new(f"SideSky_{side}_{int(sy)}", type='SPOT')
        ld.energy = 75000.0
        ld.color = (0.42, 0.85, 1.0)
        ld.spot_size = math.radians(48.0)
        ld.spot_blend = 0.72
        ld.shadow_soft_size = 1.8
        lo = bpy.data.objects.new(ld.name, ld)
        lo.location = (side * 13.6, sy, 13.5)
        lo.rotation_euler = (Vector((side * 12.0, sy, 2.0)) - Vector(lo.location)).to_track_quat('-Z', 'Y').to_euler()
        col_lgt.objects.link(lo)
        s_cur = sy + 2.4
    lib.add_bevel_box("AisleCeilEnd", xlo, xhi, s_cur, 54.5, 12.2, 13.2, mats["ceiling"], col_arch, 0.03)

# ==============================================================================
# 4. CENTRAL RECESSED PIT CARVED OPEN-BALUSTER STONE RAILING
# ==============================================================================
def add_balustrade_run(p1, p2, posts=4):
    v1, v2 = Vector(p1), Vector(p2)
    d = v2 - v1
    length = d.length
    ang = math.atan2(d.y, d.x)
    for z0, z1, w in ((0.0, 0.22, 0.34), (0.94, 1.12, 0.36)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((length, w, z1 - z0, 1.0)))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.022, segments=2, affect='EDGES', clamp_overlap=True)
        lib.finalize("Balustrade_Rail", bm, ((v1 + v2) * 0.5).to_tuple()[:2] + ((z0 + z1) * 0.5,),
                     mats["relief"], col_arch, rot=(0, 0, ang))
    for i in range(posts + 1):
        pt = v1.lerp(v2, i / posts)
        lib.add_bevel_box("NewelPost", pt.x - 0.24, pt.x + 0.24, pt.y - 0.24, pt.y + 0.24, 0.0, 1.32, mats["relief"], col_arch, 0.028)
        lib.add_bevel_box("NewelCap", pt.x - 0.28, pt.x + 0.28, pt.y - 0.28, pt.y + 0.28, 1.32, 1.44, mats["relief"], col_arch, 0.022)
        if i < posts:
            p_next = v1.lerp(v2, (i + 1) / posts)
            for bi in range(1, 4):
                bp = pt.lerp(p_next, bi / 4.0)
                lib.add_bevel_box("Baluster", bp.x - 0.09, bp.x + 0.09, bp.y - 0.09, bp.y + 0.09, 0.22, 0.94, mats["granite"], col_arch, 0.018)

add_balustrade_run((-PIT_X, PIT_Y1, 0.0), (PIT_X, PIT_Y1, 0.0), posts=4)
add_balustrade_run((-PIT_X, PIT_Y2, 0.0), (PIT_X, PIT_Y2, 0.0), posts=4)
add_balustrade_run((-PIT_X, PIT_Y1, 0.0), (-PIT_X, PIT_Y2, 0.0), posts=7)
add_balustrade_run((PIT_X, PIT_Y1, 0.0), (PIT_X, PIT_Y2, 0.0), posts=7)

# ==============================================================================
# 5. DISTANT FOCAL MONUMENT — DEEP ANTIQUE VERDIGRIS BRONZE DOUBLE-LEAF GATE
# ==============================================================================
GY = 53.2
lib.add_bevel_box("Gate_JambL", -5.6, -3.9, GY - 0.8, GY + 0.8, 0.0, 9.2, mats["relief"], col_arch, 0.05)
lib.add_bevel_box("Gate_JambR", 3.9, 5.6, GY - 0.8, GY + 0.8, 0.0, 9.2, mats["relief"], col_arch, 0.05)
lib.add_bevel_box("Gate_Lintel", -6.0, 6.0, GY - 1.0, GY + 0.8, 9.0, 10.8, mats["relief"], col_arch, 0.05)
lib.add_bevel_box("Gate_LeafL", -3.9, -0.05, GY - 0.2, GY + 0.4, 0.0, 9.0, mats["bronze_verd"], col_prop, 0.03)
lib.add_bevel_box("Gate_LeafR", 0.05, 3.9, GY - 0.2, GY + 0.4, 0.0, 9.0, mats["bronze_verd"], col_prop, 0.03)
lib.add_bevel_box("Gate_Seam", -0.14, 0.14, GY - 0.35, GY + 0.4, 0.0, 9.0, mats["bronze_gold"], col_prop, 0.02)
for sx in (-1.95, 1.95):
    for sz in (2.3, 6.4):
        lib.add_bevel_box("Gate_PanelFrame", sx - 1.38, sx + 1.38, GY - 0.32, GY - 0.15, sz - 1.5, sz + 1.5, mats["bronze_gold"], col_prop, 0.02)
        lib.add_bevel_box("Gate_PanelInner", sx - 1.08, sx + 1.08, GY - 0.38, GY - 0.28, sz - 1.2, sz + 1.2, mats["bronze_verd"], col_prop, 0.02)
for mr, md, mm in ((1.50, 0.24, mats["bronze_gold"]), (1.08, 0.34, mats["bronze_verd"]), (0.58, 0.44, mats["bronze_gold"])):
    bm_m = bmesh.new()
    bmesh.ops.create_cone(bm_m, cap_ends=True, segments=28, radius1=mr, radius2=mr * 0.94, depth=md)
    lib.finalize("Gate_Medallion", bm_m, (0.0, GY - 0.32, 4.0), mm, col_prop, smooth=True, rot=(math.radians(90), 0, 0))
lib.add_hero_brazier(-6.4, GY - 3.0, 0.0, mats, col_prop, col_lgt, scale=0.82, energy=950.0)
lib.add_hero_brazier(6.4, GY - 3.0, 0.0, mats, col_prop, col_lgt, scale=0.82, energy=950.0)
ld_g = bpy.data.lights.new("GateKeySpot", type='SPOT')
ld_g.energy = 18000.0
ld_g.color = (0.34, 0.86, 0.92)
ld_g.spot_size = math.radians(36.0)
ld_g.spot_blend = 0.65
lo_g = bpy.data.objects.new(ld_g.name, ld_g)
lo_g.location = (0.0, GY - 8.5, 13.0)
lo_g.rotation_euler = (Vector((0.0, GY, 4.4)) - Vector(lo_g.location)).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(lo_g)

# ==============================================================================
# 6. FOREGROUND HERO — CARVED STONE ACOUSTIC INSPECTION DESK (检声石案)
# ==============================================================================
DY = 4.2
lib.add_bevel_box("Desk_Top", -1.95, 1.95, DY - 0.72, DY + 0.72, 0.88, 1.08, mats["relief"], col_prop, 0.025, uv=0.65)
lib.add_bevel_box("Desk_Apron", -1.85, 1.85, DY - 0.68, DY + 0.68, 0.64, 0.88, mats["relief"], col_prop, 0.02, uv=0.75)
lib.add_bevel_box("Desk_CurbL", -1.95, -1.78, DY - 0.72, DY + 0.72, 1.08, 1.18, mats["relief"], col_prop, 0.015)
lib.add_bevel_box("Desk_CurbR", 1.78, 1.95, DY - 0.72, DY + 0.72, 1.08, 1.18, mats["relief"], col_prop, 0.015)
lib.add_bevel_box("Desk_LegL", -1.65, -1.15, DY - 0.56, DY + 0.56, 0.0, 0.66, mats["granite"], col_prop, 0.03)
lib.add_bevel_box("Desk_LegR", 1.15, 1.65, DY - 0.56, DY + 0.56, 0.0, 0.66, mats["granite"], col_prop, 0.03)

for si in range(24):
    sx = -0.58 + si * 0.050
    lib.add_bevel_box("Desk_BambooSlip", sx - 0.019, sx + 0.019, DY - 0.34, DY + 0.34, 1.08, 1.105, mats["bamboo"], col_prop, 0.003)
for cord_y in (DY - 0.18, DY + 0.18):
    lib.add_bevel_box("Desk_Cord", -0.62, 0.62, cord_y - 0.012, cord_y + 0.012, 1.102, 1.114, mats["bronze_dark"], col_prop, 0.002)
for ex in (-0.64, 0.64):
    bm_sp = bmesh.new()
    bmesh.ops.create_cone(bm_sp, cap_ends=True, segments=14, radius1=0.048, radius2=0.048, depth=0.72)
    lib.finalize("Desk_ScrollEnd", bm_sp, (ex, DY, 1.125), mats["bamboo"], col_prop, smooth=True, rot=(math.radians(90), 0, 0))

for sx, sz in ((-0.98, 1.135), (-0.84, 1.135), (-0.91, 1.235)):
    bm_sc = bmesh.new()
    bmesh.ops.create_cone(bm_sc, cap_ends=True, segments=14, radius1=0.056, radius2=0.056, depth=0.74)
    lib.finalize("Desk_ScrollRoll", bm_sc, (sx, DY + 0.02, sz), mats["bamboo"], col_prop, smooth=True, rot=(math.radians(90), 0, 0.16))

fx, fy, fz = 0.96, DY - 0.04, 1.095
lib.add_bevel_box("Fork_ProngL", fx - 0.06, fx - 0.03, fy - 0.24, fy + 0.14, fz, fz + 0.025, mats["bronze_dark"], col_prop, 0.004)
lib.add_bevel_box("Fork_ProngR", fx + 0.03, fx + 0.06, fy - 0.24, fy + 0.14, fz, fz + 0.025, mats["bronze_dark"], col_prop, 0.004)
lib.add_bevel_box("Fork_Bridge", fx - 0.06, fx + 0.06, fy + 0.12, fy + 0.16, fz, fz + 0.025, mats["bronze_dark"], col_prop, 0.004)
lib.add_bevel_box("Fork_Handle", fx - 0.02, fx + 0.02, fy + 0.15, fy + 0.34, fz, fz + 0.025, mats["bronze_dark"], col_prop, 0.004)

lib.add_oil_lamp(-1.26, DY + 0.20, 1.08, mats, col_prop, col_lgt)
lib.add_oil_lamp(1.30, DY + 0.22, 1.08, mats, col_prop, col_lgt)
bm_bowl = bmesh.new()
bmesh.ops.create_cone(bm_bowl, cap_ends=True, segments=16, radius1=0.07, radius2=0.14, depth=0.09)
lib.finalize("Desk_Bowl", bm_bowl, (1.42, DY - 0.18, 1.125), mats["bronze_dark"], col_prop, smooth=True)

# ==============================================================================
# 7. SIX SYMMETRICAL DARK BRONZE DING BRAZIERS RECEDING IN WIDE GRAND PERSPECTIVE
# ==============================================================================
for side in (-1, 1):
    lib.add_hero_brazier(side * 6.8, 4.2, 0.0, mats, col_prop, col_lgt, scale=0.88, energy=1150.0)
    lib.add_hero_brazier(side * 7.2, 10.6, 0.0, mats, col_prop, col_lgt, scale=0.84, energy=950.0)
    lib.add_hero_brazier(side * 7.5, 17.6, 0.0, mats, col_prop, col_lgt, scale=0.80, energy=850.0)

# ==============================================================================
# 8. BILLOWING 3D VOLUMETRIC MIST BANKS, SCULPTURAL RIM LIGHTS, COMPOSITOR BLOOM & RENDER
# ==============================================================================
# Add billowing 3D heterogeneous volumetric mist clouds in the mid-hall & side aisles (leaving foreground crystal sharp!)
mist_banks = [
    ((0.0, 22.0, 11.5), (14.0, 22.0, 11.0)),   # Central nave upper skylight mist cloud
    ((0.0, 34.0, 8.5),  (13.0, 18.0, 10.0)),   # Far nave mist cloud in front of verdigris gate
    ((-12.5, 13.0, 8.2), (10.0, 14.0, 8.5)),   # West aisle skylight billowing mist
    ((12.5, 13.0, 8.2),  (10.0, 14.0, 8.5)),   # East aisle skylight billowing mist
    ((-12.5, 28.0, 8.0), (10.0, 16.0, 8.5)),   # Far west aisle mist
    ((12.5, 28.0, 8.0),  (10.0, 16.0, 8.5)),   # Far east aisle mist
]
for m_loc, m_sz in mist_banks:
    bm_m = bmesh.new()
    bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((m_sz[0], m_sz[1], m_sz[2], 1.0)))
    lib.finalize("Vol_BillowingMist", bm_m, m_loc, mats["mist_cloud"], col_lgt)

# PURE PHYSICAL NATURAL LIGHTING (NO fake floating area fill lights!)
# Only real skylights, real billowing mist clouds, and real incandescent firelight + true 6-bounce GI!
world = bpy.data.worlds.new("H01_v12_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.010, 0.022, 0.032, 1.0)
wbg.inputs["Strength"].default_value = 0.035
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.46, 0.82, 0.96, 1.0)
wvol.inputs["Density"].default_value = 0.0020
wvol.inputs["Anisotropy"].default_value = 0.74
wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])
wnt.links.new(wvol.outputs["Volume"], wout.inputs["Volume"])

scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'OPTIX')
    scene.cycles.device = 'GPU'
except Exception:
    scene.cycles.device = 'CPU'

scene.cycles.samples = 112
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 3
scene.cycles.transparent_max_bounces = 12
scene.cycles.volume_bounces = 0
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 96
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'

# Optical cinema lens bloom (Fog Glow) in Compositor (safe across Blender 4.x/5.x)
try:
    scene.use_nodes = True
    cnt = scene.node_tree
    if cnt is not None:
        rl = next((n for n in cnt.nodes if n.type == 'R_LAYERS'), None)
        comp = next((n for n in cnt.nodes if n.type == 'COMPOSITE'), None)
        if rl and comp:
            glare = cnt.nodes.new("CompositorNodeGlare")
            glare.glare_type = 'FOG_GLOW'
            glare.quality = 'HIGH'
            glare.threshold = 1.15
            glare.size = 7
            glare.mix = -0.35
            cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
            cnt.links.new(glare.outputs["Image"], comp.inputs["Image"])
except Exception as ex:
    print(f"COMPOSITOR_SKIP: {ex}", flush=True)

cam_d = bpy.data.cameras.new("H01_HeroCam")
cam_d.lens = 18.0
cam_d.clip_end = 500.0
cam_o = bpy.data.objects.new("H01_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((0.0, 0.15, 2.25))
cam_o.rotation_euler = (Vector((0.0, 28.0, 5.20)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"H01_V12_4_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"H01_V12_4_RENDERED: {OUT_RENDER}", flush=True)
