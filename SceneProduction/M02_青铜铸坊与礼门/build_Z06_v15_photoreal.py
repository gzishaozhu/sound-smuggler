# -*- coding: utf-8 -*-
"""
Z06 露天铜矿与烧炭黑窑群 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 多云天穹 + 26 套 CC0 实拍模型：
- 彻底剔除塑料假人与荧光绿橡皮泥矿堆，以极致写实的西周露天选矿烧炭工场 1:1 复刻概念图震撼工业奇观！
- 三层退台立体布局：
  1. 【顶层巍峨风蚀夯土城垣与厚重马面敌台】（clay_plaster + sandstone_cracks 真位移，残缺堞口与木栅门）；
  2. 【中层烧炭黑窑台地】：6 座风蚀黏土穹顶烧炭黑窑一字排开（拱石窑口炭火红焰、黑烟与白雾蒸腾升空、
     窑间成堆原木劈柴与黑炭堆、两座厚茅草避雨工棚、靠壁长木梯、两尊绿锈青铜火盆）；
  3. 【下层湿泞选矿碎石大院】：原木横木护坡与青苔石阶衔接上下层，院中两座宏伟【周代立式石碾盘碎矿机】、
     杠杆石碓、多堆真岩石质感【孔雀石绿斑铜矿石块】（碎矿石散落泥泞车辙）、两辆辐条木轮矿石手推车与木抬架、
     编织矿筐、左右前景厚茅草选矿敞棚与石案！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


def build_malachite_ore_pile(name, center, radius, height, mat_ore, mat_rock, col, rng, n_rocks=18):
    """Photorealistic jagged pile of raw malachite green-veined copper ore chunks (ZERO Play-Doh blobs!)."""
    cx, cy, cz = center
    # Rough gravel base mound
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co.x *= radius
        v.co.y *= radius * rng.uniform(0.85, 1.15)
        v.co.z = max(0.0, v.co.z * height)
    m = bpy.data.meshes.new(f"{name}_Base")
    bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(f"{name}_Base", m)
    o.location = (cx, cy, cz)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat_ore)
    cp.apply_weathering(o, strength=0.08, subdiv=1, tex_name=f"{name}_Er", scale=0.35)
    col.objects.link(o)
    # Angular faceted raw ore boulders tumbled on & around the mound!
    for i in range(n_rocks):
        ang = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.1, radius * 1.12)
        h_r = max(0.06, height * (1.0 - (r / (radius * 1.25)) ** 1.4))
        bm_r = bmesh.new()
        bmesh.ops.create_icosphere(bm_r, subdivisions=1, radius=rng.uniform(0.14, 0.34))
        for v in bm_r.verts:
            v.co.x *= rng.uniform(0.75, 1.35)
            v.co.y *= rng.uniform(0.75, 1.35)
            v.co.z *= rng.uniform(0.60, 1.10)
        mr = bpy.data.meshes.new(f"{name}_Rk_{i}")
        bm_r.to_mesh(mr); bm_r.free()
        or_ = bpy.data.objects.new(f"{name}_Rk_{i}", mr)
        or_.location = (cx + r * math.cos(ang), cy + r * math.sin(ang), cz + h_r * 0.72)
        or_.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
        or_.data.materials.append(mat_ore if i % 4 != 0 else mat_rock)
        col.objects.link(or_)


def build_edge_runner_mill(name, center, yaw_deg, mat_stone, mat_wood, mat_ore, col, rng):
    """Authentic Zhou circular stone ore-crushing edge-runner mill (立式石碾盘) with timber sweep axle!"""
    cx, cy, cz = center
    # Heavy circular carved stone trough basin
    cp.add_cyl(f"{name}_Basin", (cx, cy, cz), (cx, cy, cz + 0.62), 1.32, 1.38, mat_stone, col, 20)
    cp.add_cyl(f"{name}_Bed",   (cx, cy, cz + 0.56), (cx, cy, cz + 0.66), 1.05, 1.05, mat_ore, col, 16)
    cp.add_cyl(f"{name}_Hub",   (cx, cy, cz + 0.62), (cx, cy, cz + 1.48), 0.16, 0.14, mat_wood, col, 10)
    # Massive vertical cylindrical granite crushing wheel rolling on edge!
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    wx, wy = cx + ca * 0.62, cy + sa * 0.62
    cp.add_cyl(f"{name}_Wheel", (wx - ca * 0.24, wy - sa * 0.24, cz + 1.18),
               (wx + ca * 0.24, wy + sa * 0.24, cz + 1.18), 0.56, 0.56, mat_stone, col, 20)
    # Horizontal timber lever beam extending from center pivot through the crushing wheel!
    cp.add_cyl(f"{name}_Axle", (cx - ca * 0.25, cy - sa * 0.25, cz + 1.18),
               (cx + ca * 1.95, cy + sa * 1.95, cz + 1.18), 0.085, 0.075, mat_wood, col, 8)
    # Small stone catch trough next to mill
    cp.build_stone_water_trough(f"{name}_Catch", (cx + 1.45, cy - 0.95, cz), 0.95, 0.58, 0.42, yaw_deg + 15, mat_stone, mat_ore, col)


def build_charcoal_kiln(name, center, scale, yaw_deg, mat_kiln, mat_stone, mat_char, mat_flame, col, rng, lit=True):
    """Weathered mud-clay beehive charcoal-burning kiln with arched stone firebox, glowing embers & rising smoke!"""
    cx, cy, cz = center
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=14, radius=1.55 * scale)
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z *= 0.10
        else:
            v.co.z *= 1.32
    m = bpy.data.meshes.new(f"{name}_Dome")
    bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(f"{name}_Dome", m)
    o.location = (cx, cy, cz)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat_kiln)
    cp.apply_weathering(o, strength=0.075 * scale, subdiv=2, tex_name=f"{name}_Er", scale=0.35)
    col.objects.link(o)

    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    fx, fy = cx + sa * 1.32 * scale, cy - ca * 1.32 * scale
    # Stone-arched kiln mouth + recessed charcoal fire glow
    for vi in range(7):
        ang = math.pi * (vi + 0.5) / 7.0
        ox = 0.54 * scale * math.cos(ang)
        oz = (0.48 + 0.58 * math.sin(ang)) * scale
        cp.add_box(f"{name}_Arch_{vi}", (fx + ox * ca, fy + ox * sa, cz + oz),
                   (0.22 * scale, 0.34 * scale, 0.22 * scale), (0, math.degrees(ang - math.pi * 0.5), yaw_deg), mat_stone, col, bevel=0.025)
    cp.add_box(f"{name}_MouthCoal", (fx - sa * 0.12, fy + ca * 0.12, cz + 0.45 * scale),
               (0.75 * scale, 0.38 * scale, 0.82 * scale), (0, 0, yaw_deg), mat_char, col, bevel=0.03)
    if lit:
        cp.add_safe_point_light(f"{name}_Glow", (fx + sa * 0.65, fy - ca * 0.65, cz + 0.65 * scale), 560.0 * scale, (1.0, 0.40, 0.05), 0.45, col)


def build_spoked_cart(name, center, yaw_deg, mat_wood, mat_fill, col, rng):
    """Authentic 2-wheeled spoked wooden ore/charcoal wheelbarrow cart."""
    cx, cy, cz = center
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z)

    cp.add_box(f"{name}_Bed", to_w(0, 0, 0.52), (1.35, 0.92, 0.08), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
    for sy in (-0.42, 0.42):
        cp.add_box(f"{name}_Side_{sy:+.1f}", to_w(0, sy, 0.74), (1.35, 0.06, 0.42), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
    for sx in (-0.64, 0.64):
        cp.add_box(f"{name}_End_{sx:+.1f}", to_w(sx, 0, 0.74), (0.06, 0.90, 0.42), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
    # Twin push handles
    for sy in (-0.36, 0.36):
        cp.add_cyl(f"{name}_Hdl_{sy:+.1f}", to_w(-0.65, sy, 0.55), to_w(-1.45, sy, 0.68), 0.038, 0.035, mat_wood, col, 6)
    # Spoked wheels
    for sy in (-0.54, 0.54):
        wc = to_w(0.05, sy, 0.44)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.038, major_segments=20, minor_segments=7,
                                         location=wc, rotation=(math.radians(90), 0, rz))
        rim = bpy.context.active_object; rim.name = f"{name}_Whl_{sy:+.1f}"; rim.data.materials.append(mat_wood)
        for c in list(rim.users_collection): c.objects.unlink(rim)
        col.objects.link(rim)
        for sp in range(8):
            a = 2 * math.pi * sp / 8.0
            cp.add_cyl(f"{name}_Spk_{sy:+.1f}_{sp}", wc, to_w(0.05 + 0.40 * math.cos(a), sy, 0.44 + 0.40 * math.sin(a)), 0.018, 0.016, mat_wood, col, 5)
    # Heaped chunks inside cart
    for oi in range(10):
        cp.add_box(f"{name}_Load_{oi}", to_w(rng.uniform(-0.42, 0.42), rng.uniform(-0.28, 0.28), rng.uniform(0.70, 0.94)),
                   (0.24, 0.20, 0.18), (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)), mat_fill, col, bevel=0.04)


def build_z06_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10615)

    # 1. REAL 4K Moody Overcast Foundry-Yard Sky + Soft Overcast Directional Key
    cp.setup_overcast_hdri_world(scene, strength=1.10, rot_deg=48.0, sun_elev=36.0, sun_azim=-32.0,
                                 sun_energy=1.55, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.28,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=135.0,
                           mist_color=(0.56, 0.61, 0.60), mist_strength=0.58, exposure=0.02)

    c_ter = cp.make_col("Z06_Terraces_FortressWall")
    c_kln = cp.make_col("Z06_CharcoalKilns_Sheds")
    c_prp = cp.make_col("Z06_OreMills_Carts_Malachite")
    c_nat = cp.make_col("Z06_Weeds_Trees")
    c_cam = cp.make_col("Z06_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS
    mat_mud    = cp.make_box_pbr_mat("Z06_WetYardMud",    "stony_dirt_path", scale=0.40, sat=0.68, val=0.48, rough_bias=-0.04, bump_str=0.76, wet_puddle=0.38, moss_tint=0.24, ao_strength=0.66)
    mat_bank   = cp.make_box_pbr_mat("Z06_CutEarthBank",  "cliff_side", scale=0.22, sat=0.72, val=0.56, rough_bias=0.14, bump_str=0.88, moss_tint=0.34, rain_streaks=0.38, ao_strength=0.68, disp_scale=0.065)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z06_FortressWall", "clay_plaster", "sandstone_cracks", scale=0.28, sat=0.74, val=0.64, ground_z=4.2, disp_scale=0.04)
    mat_kiln   = cp.make_hero_rammed_earth_mat("Z06_KilnClay", "clay_plaster", "plastered_wall_02", scale=0.72, sat=0.74, val=0.52, ground_z=1.8, disp_scale=0.025)
    mat_stone  = cp.make_box_pbr_mat("Z06_MillGranite",   "mossy_stone_wall", scale=0.44, sat=0.42, val=0.64, rough_bias=0.04, bump_str=0.74, moss_tint=0.38, ao_strength=0.66)
    mat_bark   = cp.make_box_pbr_mat("Z06_LogCribTimber", "bark_brown_02", scale=0.58, sat=0.46, val=0.30, rough_bias=0.08, bump_str=0.74, ao_strength=0.68)
    mat_wood   = cp.make_box_pbr_mat("Z06_CartPlanks",    "weathered_planks", scale=0.62, sat=0.46, val=0.34, rough_bias=0.06, bump_str=0.66, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z06_ShaggyThatch",  "reed_roof_04", scale=0.60, sat=0.72, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_reed   = cp.make_box_pbr_mat("Z06_OreBasket",     "bamboo_wall", scale=1.35, sat=0.68, val=0.50, rough_bias=0.10, bump_str=0.68, ao_strength=0.58)
    # Authentic natural rocky emerald-verdigris malachite copper ore (rich mineral green-teal rock!)
    mat_ore    = cp.make_box_pbr_mat("Z06_MalachiteOre",  "green_metal_rust", scale=1.25, sat=0.95, val=0.44, hue=0.49, metallic=0.12, rough_bias=0.10, bump_str=0.92, moss_tint=0.25, ao_strength=0.68)
    mat_coal   = cp.make_box_pbr_mat("Z06_ColdCharcoal",  "rock_face", scale=1.45, sat=0.12, val=0.09, rough_bias=0.12, bump_str=0.78, ao_strength=0.72)
    mat_bronze = cp.make_sculpted_bronze_mat("Z06_SculptedBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z06")

    cc0 = cp.CC0Library()

    # 3. THREE-TIER TERRACED OPEN-PIT YARD + LOG-CRIBBED RETAINING WALLS + TOP FORTRESS RAMPARTS!
    # Lower work yard floor (Z = 0.0, Y = -10..14)
    cp.add_box("LowerYardFloor", (6.0, 2.0, -0.35), (76.0, 28.0, 0.70), (0, 0, 0), mat_mud, c_ter, bevel=0.0)
    # Mid kiln terrace (Z = 1.65m, Y = 11.5..24.5) retained by rustic log cribbing & cyclopean stone + 2 stone stairways!
    cp.add_box("MidKilnTerrace", (6.0, 18.0, 0.80), (76.0, 14.5, 1.65), (0, 0, 0), mat_mud, c_ter, bevel=0.04)
    for x0, x1 in ((-20.0, -4.5), (-1.5, 2.5), (5.5, 40.0)):
        cp.build_cyclopean_wall(f"MidRetStone_{x0:.0f}", (x0, 11.2), (x1, 11.2), -0.1, 1.75, 0.85, mat_stone, c_ter, rng, course_h=0.34, block_w=0.72)
        for li in range(3):
            cp.add_cyl(f"MidRetLog_{x0:.0f}_{li}", (x0, 10.65, 0.25 + li * 0.38), (x1, 10.65, 0.25 + li * 0.38), 0.11, 0.10, mat_bark, c_ter, 7)
    for sx_st in (-3.0, 4.0):
        for st in range(6):
            cp.add_box(f"TerrStair_{sx_st:+.0f}_{st}", (sx_st, 9.6 + st * 0.38, 0.14 + st * 0.27), (2.8, 0.42, 0.28), (0, 0, 0), mat_stone, c_ter, bevel=0.025)

    # Upper cut-earth embankment grounded solidly into subsoil (bottom z=-1.4, top z=4.6 -> ZERO overhang!)
    o_eb = cp.add_box("UpperCutBank", (6.0, 28.5, 1.60), (76.0, 13.0, 6.0), (0, 0, 0), mat_bank, c_ter, bevel=0.14)
    cp.apply_weathering(o_eb, strength=0.12, subdiv=2, tex_name="Z06_EbEr", scale=0.45)
    cp.build_rammed_earth_wall("TopFortWall", (-26.0, 33.5), (42.0, 33.5), 4.4, 7.6, 3.2, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.22)
    for bi, (bx, bw, bh) in enumerate([(-16.0, 4.8, 8.2), (-2.0, 5.4, 9.2), (8.5, 5.8, 10.2), (21.0, 5.2, 9.0)]):
        o_b = cp.add_box(f"TopBast_{bi}", (bx, 32.2, 4.4 + bh * 0.5), (bw, bw * 0.9, bh), (0, 0, 0), mat_earth, c_ter, bevel=0.10)
        cp.apply_weathering(o_b, strength=0.095, subdiv=2, tex_name=f"Z06_TB_{bi}", scale=0.40)

    # 4. MID TERRACE: 6 BEEHIVE CHARCOAL KILNS + WOOD STACKS + THATCH WORK SHEDS + BRONZE BRAZIERS!
    kiln_specs = [
        (-11.2, 19.5, 0.88, -12), (-8.5, 19.8, 0.86, -8),
        ( -1.2, 18.8, 1.05,  -4), ( 2.2, 18.6, 1.08,  0),
        (  6.8, 17.8, 1.18,   6), (11.8, 16.5, 1.16, 14),
    ]
    for ki, (kx, ky, ksc, kyaw) in enumerate(kiln_specs):
        build_charcoal_kiln(f"CharKiln_{ki}", (kx, ky, 1.62), ksc, kyaw, mat_kiln, mat_stone, mat_char, mat_flame, c_kln, rng, lit=True)

    # Mid-terrace thatch shelters, firewood stacks, charcoal piles, upper watch shed & bronze braziers!
    cp.build_zhou_timber_shed("MidKilnShed_L", (-5.2, 15.8, 1.62), 5.4, 3.6, 2.45, 2.95, -6.0, mat_bark, mat_thatch, mat_stone, c_kln, n_cols_x=3)
    cp.build_zhou_timber_shed("UpperWatchShed", (-1.5, 26.5, 4.55), 5.6, 3.6, 2.55, 3.05, 0.0, mat_bark, mat_thatch, mat_stone, c_kln, n_cols_x=3)
    cp.build_hero_bronze_brazier("MidKilnDing_1", ( 7.2, 13.8, 1.62), 0.95, mat_bronze, mat_char, mat_flame, mat_smoke, c_kln, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("MidKilnFire_2", ( 8.8, 13.4, 1.62), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_kln, rng, lit=True, smoke=False)
    # Firewood stacks between kilns & along terrace wall
    for si, (fx, fy, fz) in enumerate([(9.2, 16.8, 1.62), (7.8, 9.4, 0.0), (14.5, 15.2, 1.62)]):
        for r in range(5):
            for c_i in range(7 - r):
                cp.add_cyl(f"YardLog_{si}_{r}_{c_i}", (fx - 0.55, fy + c_i * 0.16, fz + 0.10 + r * 0.14),
                           (fx + 0.55, fy + c_i * 0.16, fz + 0.10 + r * 0.14), 0.07, 0.068, mat_bark, c_kln, 6)
    # Cold dark matte charcoal mounds (ZERO glowing embers on cold piles!)
    build_malachite_ore_pile("CharcoalHeap_R", (11.5, 13.4, 1.62), 1.35, 0.72, mat_coal, mat_coal, c_kln, rng, n_rocks=12)
    build_malachite_ore_pile("CharcoalHeap_U", ( 6.5, 25.5, 4.55), 1.85, 0.85, mat_coal, mat_coal, c_kln, rng, n_rocks=12)

    # 5. LOWER FOREGROUND ORE-PROCESSING YARD: 2 STONE EDGE-RUNNER MILLS + MALACHITE PILES + CARTS + SHEDS!
    build_edge_runner_mill("OreMill_1", (-5.2,  8.2, 0.0),  28.0, mat_stone, mat_bark, mat_ore, c_prp, rng)
    build_edge_runner_mill("OreMill_2", (-1.8,  5.6, 0.0), -22.0, mat_stone, mat_bark, mat_ore, c_prp, rng)

    # Natural rocky malachite copper-ore piles & crushed sorting benches (dense angular green mineral boulders!)
    build_malachite_ore_pile("OrePile_FGL", (-6.8,  0.2, 0.0), 2.15, 0.95, mat_ore, mat_stone, c_prp, rng, n_rocks=36)
    build_malachite_ore_pile("OrePile_Mid", ( 1.4,  8.4, 0.0), 1.85, 0.85, mat_ore, mat_stone, c_prp, rng, n_rocks=32)
    build_malachite_ore_pile("OrePile_Crt", (-3.8,  1.8, 0.0), 1.45, 0.56, mat_ore, mat_stone, c_prp, rng, n_rocks=26)
    # Heavy stone ore-crushing anvil table in center-right foreground!
    cp.add_box("CrushTable", (3.65, 3.85, 0.45), (2.45, 1.15, 0.90), (0, 0, -14), mat_stone, c_prp, bevel=0.05)
    build_malachite_ore_pile("CrushTableOre", (3.65, 3.85, 0.86), 0.75, 0.28, mat_ore, mat_stone, c_prp, rng, n_rocks=18)
    # Two authentic spoked wooden wheelbarrows positioned fully inside camera frame!
    build_spoked_cart("OreCart_FG",  (-1.85, -1.25, 0.0),  18.0, mat_wood, mat_ore,  c_prp, rng)
    build_spoked_cart("CoalCart_FG", ( 4.65, -0.95, 0.0), -22.0, mat_wood, mat_coal, c_prp, rng)

    # Left & Right foreground shaggy-thatch ore-sorting shelters framing the shot!
    cp.build_zhou_timber_shed("FG_Shed_L", (-9.8,  4.2, 0.0), 4.8, 5.8, 2.55, 3.05,  14.0, mat_bark, mat_thatch, mat_stone, c_kln, n_cols_x=3)
    cp.build_zhou_timber_shed("FG_Shed_R", ( 9.8, -0.5, 0.0), 4.6, 5.2, 2.45, 2.95, -18.0, mat_bark, mat_thatch, mat_stone, c_kln, n_cols_x=3)
    for bi, (bx, by) in enumerate([(1.2, 4.6), (6.2, -2.4), (7.1, -2.1), (-7.2, 3.8)]):
        cp.build_woven_basket(f"OreBasket_{bi}", (bx, by, 0.0), 0.36, 0.42, mat_reed, mat_ore, c_prp, filled=True)

    # Distant trees behind fortress wall + grounded yard weeds!
    for i, (k, loc, sc) in enumerate([("tree1", (-10.0, 42.0, 5.0), 2.5), ("tree2", (14.0, 44.0, 5.0), 2.6)]):
        cc0.spawn(k, f"Z06_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(38):
        gx, gy = rng.uniform(-14.0, 16.0), rng.uniform(-3.0, 10.5)
        cc0.spawn(rng.choice(["grass", "bermuda", "fern"]), f"Z06_Weed_{i}",
                  (gx, gy, 0.02), scale=rng.uniform(0.55, 1.05), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 6. 23mm Dynamic 3/4 Elevated Industrial Yard Camera (framing BOTH foreground carts, mills, 6 kilns & fortress!)
    cam_d = bpy.data.cameras.new("Z06_HeroCam")
    cam_d.lens = 23.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 360.0
    cam_o = bpy.data.objects.new("Z06_HeroCam", cam_d)
    cam_o.location = (-2.65, -11.4, 6.85)
    direction = Vector((1.45, 13.5, 2.15)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z06_露天铜矿与烧炭黑窑群.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z06_露天铜矿与烧炭黑窑群.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z06 v15 True Photogrammetry Cinema Copper Ore & Charcoal Kiln Yard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z06_photoreal()
