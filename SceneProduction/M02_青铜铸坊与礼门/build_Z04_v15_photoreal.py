# -*- coding: utf-8 -*-
"""
Z04 护坊运铜石埠码头 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 雾云天穹 + 26 套 CC0 实拍模型：
- 彻底清除塑料假人与平面泥岸，1:1 复刻概念图宏伟的周代青铜漕运石埠码头！
- 左侧退潮泥泞卵石河滩（mud_forest + stony_dirt_path + 湿洼反光 + 芦苇草丛）+ 雾气弥漫的暗绿波纹漕溪 + 远景跨河木石桥！
- 视觉核心 1：停泊于石埠阶前的【3 艘沧桑老木板漕运平底大驳船】（船身满载成垛氧化铜锭、凿切青石块、实拍木箱与盘绕麻绳缆，跳板架接石阶！）；
- 视觉核心 2：矗立石埠码头中央的宏伟【周代重木配重绞盘大吊机】（A 字斜撑木架、绳索卷筒、八辐绞盘轮、高悬巨石重锤与吊钩滑轮正悬吊一方粗凿巨石！）；
- 右侧多层立体建筑群：3D 块石砌筑的【湿苔青石码头埠头与多道登台石阶】、3 座厚茅草货棚、沿码头一字排开的【5 根悬灯木灯架】（暖黄微光灯笼）、
  右前景石墩上熊熊燃烧的【绿锈浮雕青铜大鼎】、后方高耸原木栅栏与巍峨风蚀夯土铸坊城垣 + 远景双座炽热冒烟冶铜竖窑！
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


def build_copper_barge(name, center_xy, water_z, yaw_deg, length, width, mat_wood, mat_ingot, mat_stone, mat_rope, cc0, col, rng, has_mast=False):
    """Authentic weathered flat-bottom Zhou wooden cargo barge loaded with bronze ingots, stone blocks & crates."""
    cx, cy = center_xy
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, water_z + z)

    # Tapered flat-bottomed plank hull (bow & stern gently flared upward)
    bm = bmesh.new()
    segs = 10
    top_l, top_r, bot_l, bot_r = [], [], [], []
    for i in range(segs + 1):
        u = -0.5 + i / segs  # -0.5 stern -> +0.5 bow
        ly = u * length
        taper = 1.0 - 0.58 * (abs(u) * 2.0) ** 2.2
        hw_t = width * 0.50 * taper
        hw_b = width * 0.36 * taper
        sheer = 0.22 * (abs(u) * 2.0) ** 2.4
        top_l.append(bm.verts.new((-hw_t, ly, 0.52 + sheer)))
        top_r.append(bm.verts.new(( hw_t, ly, 0.52 + sheer)))
        bot_l.append(bm.verts.new((-hw_b, ly, -0.18 + sheer * 0.6)))
        bot_r.append(bm.verts.new(( hw_b, ly, -0.18 + sheer * 0.6)))
    for i in range(segs):
        bm.faces.new((bot_l[i], bot_r[i], bot_r[i + 1], bot_l[i + 1]))  # Hull bottom
        bm.faces.new((bot_l[i], bot_l[i + 1], top_l[i + 1], top_l[i]))  # Left gunwale
        bm.faces.new((bot_r[i], top_r[i], top_r[i + 1], bot_r[i + 1]))  # Right gunwale
        bm.faces.new((top_l[i], top_r[i], top_r[i + 1], top_l[i + 1]))  # Deck surface
    bm.faces.new((bot_l[0], top_l[0], top_r[0], bot_r[0]))
    bm.faces.new((bot_l[-1], bot_r[-1], top_r[-1], top_l[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(f"{name}_Hull")
    bm.to_mesh(m); bm.free()
    o_h = bpy.data.objects.new(f"{name}_Hull", m)
    o_h.location = (cx, cy, water_z)
    o_h.rotation_euler = (0, 0, rz)
    for p in o_h.data.polygons: p.use_smooth = True
    o_h.data.materials.append(mat_wood)
    col.objects.link(o_h)

    # Raised wooden gunwale side rails
    for sgn in (-1, 1):
        cp.add_box(f"{name}_Gunwale_{sgn}", to_w(sgn * width * 0.44, 0.0, 0.64), (0.10, length * 0.72, 0.24), (0, 0, yaw_deg), mat_wood, col, bevel=0.015)

    # Cargo 1: Hewn limestone blocks in front hold
    for ix in (-0.36, 0.36):
        for iy in (-1.45, -0.72):
            o_sb = cp.add_box(f"{name}_Stone_{ix:+.1f}_{iy:+.1f}", to_w(ix, iy, 0.76), (0.64, 0.64, 0.50), (0, 0, yaw_deg + rng.uniform(-4, 4)), mat_stone, col, bevel=0.03)
            cp.apply_weathering(o_sb, strength=0.025, subdiv=1, tex_name=f"{name}_St_{ix:.1f}", scale=0.45)

    # Cargo 2: Stacked oxidized trapezoidal copper/bronze ingots in center hold!
    for lay in range(3):
        for ix in range(4):
            for iy in range(3):
                lx = -0.48 + ix * 0.32
                ly = 0.25 + iy * 0.36
                cp.add_box(f"{name}_Ing_{lay}_{ix}_{iy}", to_w(lx, ly, 0.60 + lay * 0.13), (0.28, 0.18, 0.12),
                           (0, 0, yaw_deg + rng.uniform(-3, 3)), mat_ingot, col, bevel=0.02)

    # Cargo 3: Scanned wooden crate in rear hold + mooring rope & optional mast!
    cc0.spawn("crate", f"{name}_Crate", to_w(0.0, 1.55, 0.52), scale=0.95, rot_deg=(0, 0, yaw_deg + 8), col=col)
    if has_mast:
        cp.add_cyl(f"{name}_Mast", to_w(0.0, 0.3, 0.5), to_w(0.0, 0.3, 5.4), 0.08, 0.05, mat_wood, col, 8)
        cp.add_cyl(f"{name}_Yard", to_w(-1.4, 0.3, 4.2), to_w(1.4, 0.3, 4.6), 0.04, 0.035, mat_wood, col, 6)


def build_zhou_timber_crane(name, base_loc, yaw_deg, mat_bark, mat_wood, mat_stone, mat_rope, col):
    """Monumental Zhou heavy-timber A-frame counterweight cargo crane with spoked winch wheel & suspended stone block!"""
    cx, cy, cz = base_loc
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z)

    # Heavy timber sill base beams
    for sy in (-1.25, 1.25):
        cp.add_box(f"{name}_SillY_{sy:+.1f}", to_w(0.0, sy, 0.14), (3.4, 0.28, 0.28), (0, 0, yaw_deg), mat_bark, col, bevel=0.02)
    for sx in (-1.35, 1.35):
        cp.add_box(f"{name}_SillX_{sx:+.1f}", to_w(sx, 0.0, 0.14), (0.28, 2.9, 0.28), (0, 0, yaw_deg), mat_bark, col, bevel=0.02)
    # Central kingpost & 4 heavy A-frame diagonal struts!
    cp.add_box(f"{name}_KingPost", to_w(0.0, 0.0, 3.05), (0.36, 0.36, 6.1), (0, 0, yaw_deg), mat_bark, col, bevel=0.025)
    for sx in (-1.3, 1.3):
        for sy in (-1.15, 1.15):
            cp.add_cyl(f"{name}_Strut_{sx:+.1f}_{sy:+.1f}", to_w(sx, sy, 0.18), to_w(0.0, 0.0, 5.25), 0.14, 0.12, mat_bark, col, 8)
    # Pivoting heavy timber jib boom + counter-brace + heavy carved counterweight drum!
    cp.add_cyl(f"{name}_JibBoom", to_w(2.6, 0.0, 4.15), to_w(-4.6, 0.0, 7.65), 0.18, 0.15, mat_bark, col, 8)
    cp.add_cyl(f"{name}_JibBrace", to_w(-0.1, 0.0, 2.25), to_w(-2.9, 0.0, 6.75), 0.13, 0.12, mat_bark, col, 8)
    cp.add_cyl(f"{name}_TopStay",  to_w(0.0, 0.0, 6.05), to_w(-4.4, 0.0, 7.55), 0.045, 0.045, mat_rope, col, 6)
    cp.add_cyl(f"{name}_CounterWt", to_w(2.2, -0.55, 4.25), to_w(2.2, 0.55, 4.25), 0.52, 0.52, mat_bark, col, 14)
    # Rope windlass drum & spoked hand-crank wheel at base!
    cp.add_cyl(f"{name}_WinchDrum", to_w(0.0, -0.95, 1.15), to_w(0.0, 0.95, 1.15), 0.28, 0.28, mat_rope, col, 14)
    for i in range(8):
        a = 2 * math.pi * i / 8.0
        cp.add_cyl(f"{name}_WheelSpk_{i}", to_w(0.0, 1.12, 1.15),
                   to_w(0.92 * math.cos(a), 1.12, 1.15 + 0.92 * math.sin(a)), 0.045, 0.04, mat_wood, col, 6)
    # Hoisting ropes, pulley block & suspended hewn stone block hovering above the stone quay!
    cp.add_cyl(f"{name}_HoistR1", to_w(-4.45, -0.18, 7.55), to_w(-4.45, -0.18, 2.05), 0.032, 0.032, mat_rope, col, 6)
    cp.add_cyl(f"{name}_HoistR2", to_w(-4.45,  0.18, 7.55), to_w(-4.45,  0.18, 2.05), 0.032, 0.032, mat_rope, col, 6)
    o_load = cp.add_box(f"{name}_SuspendedStone", to_w(-4.45, 0.0, 1.48), (1.18, 1.05, 0.96), (0, 0, yaw_deg + 14), mat_stone, col, bevel=0.04)
    cp.apply_weathering(o_load, strength=0.035, subdiv=1, tex_name=f"{name}_LdEr", scale=0.4)


def build_z04_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10415)

    # 1. REAL 4K Moody Overcast River-Mist Clouds + Soft Directional Overcast Daylight
    cp.setup_overcast_hdri_world(scene, strength=1.10, rot_deg=56.0, sun_elev=36.0, sun_azim=-30.0,
                                 sun_energy=1.55, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.28,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=135.0,
                           mist_color=(0.58, 0.63, 0.62), mist_strength=0.62, exposure=0.02)

    c_wat = cp.make_col("Z04_River_Mudbank")
    c_qay = cp.make_col("Z04_StoneWharf_Ramparts")
    c_crn = cp.make_col("Z04_Crane_Barges")
    c_prp = cp.make_col("Z04_Lanterns_Sheds_Dings")
    c_nat = cp.make_col("Z04_Trees_Reeds")
    c_cam = cp.make_col("Z04_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS
    mat_mud    = cp.make_box_pbr_mat("Z04_TidalMudBank",  "mud_forest", scale=0.40, sat=0.62, val=0.48, rough_bias=-0.06, bump_str=0.78, wet_puddle=0.48, moss_tint=0.28, ao_strength=0.65)
    mat_stone  = cp.make_box_pbr_mat("Z04_WharfMasonry",  "mossy_stone_wall", scale=0.38, sat=0.44, val=0.68, rough_bias=0.02, bump_str=0.76, moss_tint=0.44, rain_streaks=0.30, ground_dirt_z=0.0, ao_strength=0.64, disp_scale=0.03)
    mat_flag   = cp.make_box_pbr_mat("Z04_WharfFlagstone","grey_stone_path", scale=0.44, sat=0.36, val=0.46, rough_bias=-0.06, bump_str=0.72, wet_puddle=0.42, moss_tint=0.36, ao_strength=0.68)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z04_FoundryCliff", "clay_plaster", "sandstone_cracks", scale=0.30, sat=0.74, val=0.64, ground_z=4.2, disp_scale=0.04)
    mat_bark   = cp.make_box_pbr_mat("Z04_CraneTimber",   "bark_brown_02", scale=0.56, sat=0.46, val=0.32, rough_bias=0.08, bump_str=0.72, ao_strength=0.68)
    mat_wood   = cp.make_box_pbr_mat("Z04_BargePlanks",   "weathered_planks", scale=0.58, sat=0.46, val=0.34, rough_bias=0.04, bump_str=0.66, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z04_DockThatch",    "reed_roof_04", scale=0.58, sat=0.72, val=0.46, rough_bias=0.14, bump_str=0.92, ao_strength=0.72, disp_scale=0.05)
    mat_rope   = cp.make_box_pbr_mat("Z04_HempRope",      "bamboo_wall", scale=1.65, sat=0.62, val=0.50, rough_bias=0.14, bump_str=0.75, ao_strength=0.58)
    mat_ingot  = cp.make_box_pbr_mat("Z04_CopperIngot",   "rust_coarse_01", scale=1.55, sat=0.78, val=0.38, hue=0.49, metallic=0.82, rough_bias=-0.12, bump_str=0.48, moss_tint=0.22, ao_strength=0.65)
    mat_bronze = cp.make_sculpted_bronze_mat("Z04_SculptedBronze")
    mat_river  = cp.make_hero_river_mat("Z04_CanalWater", foam_box=(-99, -98, -99, -98))
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z04")

    # Warm amber glowing lantern paper material (soft amber, NOT clipped white LED!)
    mat_lant = bpy.data.materials.new("Z04_LanternGlow")
    mat_lant.use_nodes = True
    bs_l = mat_lant.node_tree.nodes["Principled BSDF"]
    bs_l.inputs["Base Color"].default_value = (1.0, 0.56, 0.14, 1.0)
    bs_l.inputs["Emission Color"].default_value = (1.0, 0.48, 0.10, 1.0)
    bs_l.inputs["Emission Strength"].default_value = 4.2

    cc0 = cp.CC0Library()
    zw = 0.0

    # 3. CHOPPY OLIVE-JADE CANAL + MUDDY TIDAL PEBBLE LEFT BANK + DISTANT TIMBER-STONE BRIDGE!
    cp.add_box("CanalBed", (-8.0, 26.0, -1.8), (44.0, 120.0, 1.0), (0, 0, 0), mat_mud, c_wat, bevel=0.0)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=36, y_segments=64, size=1.0)
    bmesh.ops.scale(bm_w, vec=(14.0, 62.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("Z04_CanalWater")
    bm_w.to_mesh(mw); bm_w.free()
    ow = bpy.data.objects.new("Z04_CanalWater", mw)
    ow.location = (-7.5, 28.0, zw)
    for p in ow.data.polygons: p.use_smooth = True
    ow.data.materials.append(mat_river)
    c_wat.objects.link(ow)

    # Organic sculpted muddy left tidal bank (wet mudflat sloping gently down into canal — ZERO flat smooth slope!)
    cp.build_layered_mist_mountains("LeftTidalMudBank", (-34.0, -7.2), (-14.0, 82.0), -0.45,
                                    lambda x, y: max(0.0, (-7.8 - x) * 0.16) + 0.18 * math.sin(x * 0.9 + y * 0.45) + 0.12 * math.cos(y * 0.7),
                                    mat_mud, cc0, c_wat, rng, n_trees=0)
    # Distant misty bridge crossing canal at Y = 58m!
    cp.add_box("DistBridgeDeck", (-8.5, 58.0, 2.85), (22.0, 3.2, 0.55), (0, 0, 0), mat_wood, c_wat, bevel=0.03)
    for bx in (-14.5, -8.5, -2.5):
        cp.add_box(f"DistBridgePier_{bx:.0f}", (bx, 58.0, 1.25), (1.45, 3.6, 3.2), (0, 0, 0), mat_stone, c_wat, bevel=0.04)

    # 4. HERO MULTI-TIER CYCLOPEAN MOSSY STONE WHARF + STAIRS + UPPER FOUNDRY RAMMED-EARTH FORTRESS!
    # Lower stone wharf quay deck (Z = 0..1.95m, X = 0.0..11.5, Y = -6..54)
    cp.add_box("WharfDeck", (5.8, 24.0, 0.95), (11.6, 62.0, 1.90), (0, 0, 0), mat_flag, c_qay, bevel=0.04)
    # Staggered 3D cyclopean mossy stone quay wall facing the river (leaving recessed landing stair cuts!)
    cp.build_cyclopean_wall("QuayWall_FG",   (0.0, -6.0), (0.0,  2.0), -0.2, 2.15, 0.95, mat_stone, c_qay, rng, course_h=0.38, block_w=0.82)
    cp.build_cyclopean_wall("QuayWall_Mid",  (0.0,  6.2), (0.0, 52.0), -0.2, 2.15, 0.95, mat_stone, c_qay, rng, course_h=0.38, block_w=0.82)
    # Stepped water-landing stone stairs descending to foreground barge gangplank (Y = 2.0..6.2)!
    for st in range(5):
        cp.add_box(f"LandingStep_{st}", (0.25 + st * 0.42, 4.1, 0.25 + st * 0.36), (0.48, 4.2, 0.38), (0, 0, 0), mat_stone, c_qay, bevel=0.03)

    # Upper retaining stone wall + 2 broad ascending stone stairs (Z = 1.95 -> 4.6m, X = 8.2)
    cp.build_cyclopean_wall("UpperRetWall", (8.4, -6.0), (8.4, 54.0), 1.85, 2.85, 0.95, mat_stone, c_qay, rng, course_h=0.36, block_w=0.76)
    cp.add_box("UpperTerrDeck", (16.5, 24.0, 3.2), (16.5, 62.0, 2.8), (0, 0, 0), mat_flag, c_qay, bevel=0.04)
    for stair_y in (4.5, 19.5):
        for st in range(8):
            cp.add_box(f"UpStair_{stair_y:.0f}_{st}", (5.8 + st * 0.36, stair_y, 2.08 + st * 0.32), (0.42, 3.4, 0.34), (0, 0, 0), mat_stone, c_qay, bevel=0.025)
    # Jagged vertical split-log defensive palisade along upper terrace edge (X = 8.8)!
    for pi in range(62):
        py = -4.0 + pi * 0.85
        cp.add_cyl(f"UpperPalisade_{pi}", (8.9, py, 4.55), (8.9, py, 4.55 + rng.uniform(1.45, 2.15)), 0.11, 0.08, mat_bark, c_qay, 6)

    # Towering battered horizontal-strata rammed-earth foundry citadel wall & bastions rising behind the wharf (X = 13.5..22)!
    cp.build_rammed_earth_wall("FoundryUpperWall", (14.2, -4.0), (14.2, 56.0), 4.5, 8.2, 3.8, mat_earth, None, c_qay, rng, thatch_cap=False, erode_top=0.16)
    for bi, (bx, by, bw, bh) in enumerate([(13.2, 6.5, 6.8, 11.2), (13.6, 26.0, 6.2, 9.8)]):
        o_b = cp.add_box(f"WharfBastion_{bi}", (bx, by, 4.5 + bh * 0.5), (bw, bw, bh), (0, 0, 0), mat_earth, c_qay, bevel=0.10)
        cp.apply_weathering(o_b, strength=0.09, subdiv=2, tex_name=f"Z04_WB_{bi}", scale=0.42)

    # Distant blazing foundry smelting kilns perched on the far canal headland (Y = 38 & Y = 45) with dark rising smoke!
    for ki, (kx, ky, kz, sc) in enumerate([(5.8, 38.5, 4.4, 1.25), (3.6, 46.5, 4.2, 1.15)]):
        cp.add_cyl(f"DockKiln_{ki}", (kx, ky, kz), (kx, ky, kz + 4.4 * sc), 1.55 * sc, 0.65 * sc, mat_earth, c_qay, 14)
        cp.add_safe_point_light(f"DockKilnGlow_{ki}", (kx - 1.4, ky - 1.2, kz + 1.2), 1100.0, (1.0, 0.42, 0.05), 0.75, c_qay)
        for pi in range(4):
            t_p = pi / 3.0
            cp.build_hero_smoke_plume(f"DockKilnSmk_{ki}_{pi}", (kx - t_p * 3.0, ky, kz + 4.5 * sc + t_p * 7.5),
                                      (kx - 1.8 - t_p * 3.8, ky + 1.2, kz + 7.5 * sc + t_p * 8.5), 1.0 + t_p * 1.2, 1.8 + t_p * 1.8, c_qay, dark=0.15, density=0.45 - t_p * 0.08)

    # 5. HERO CENTERPIECES: 3 LOADED WOODEN CARGO BARGES + MONUMENTAL TIMBER COUNTERWEIGHT CRANE!
    build_copper_barge("HeroBarge_FG",  (-3.1,  3.2), zw,  14.0, 9.2, 2.65, mat_wood, mat_ingot, mat_stone, mat_rope, cc0, c_crn, rng, has_mast=False)
    build_copper_barge("MidBarge_2",    (-4.2, 17.5), zw,   8.0, 8.2, 2.35, mat_wood, mat_ingot, mat_stone, mat_rope, cc0, c_crn, rng, has_mast=False)
    build_copper_barge("DistBarge_3",   (-4.8, 31.5), zw,   5.0, 7.6, 2.15, mat_wood, mat_ingot, mat_stone, mat_rope, cc0, c_crn, rng, has_mast=True)
    # Sloped heavy plank gangplank bridging HeroBarge_FG up to the stone landing steps!
    cp.add_box("Gangplank", (-0.85, 3.45, 0.95), (3.45, 0.92, 0.12), (0, -14, -8), mat_wood, c_crn, bevel=0.015)
    # Mooring bollards & heavy hemp mooring line tying barge bow to stone quay bollard!
    for by in (0.4, 9.8, 22.5):
        cp.add_cyl(f"Bollard_{by:.1f}", (0.65, by, 1.90), (0.65, by, 2.65), 0.20, 0.18, mat_bark, c_crn, 10)
    cp.add_cyl("MooringLine_FG", (-1.9, -0.4, 0.65), (0.65, 0.4, 2.35), 0.042, 0.042, mat_rope, c_crn, 6)

    # HERO MONUMENTAL TIMBER COUNTERWEIGHT CARGO CRANE dominating center wharf!
    build_zhou_timber_crane("Z04_HeroCrane", (3.65, 11.8, 1.92), -14.0, mat_bark, mat_wood, mat_stone, mat_rope, c_crn)

    # 6. DOCKSIDE THATCH CARGO SHEDS, 5 GLOWING WOODEN LANTERN POSTS, SCULPTED BRONZE DINGS & CRATES!
    for si, (sx, sy, sw, sd) in enumerate([(6.2, -1.2, 4.4, 4.8), (6.0, 11.5, 4.4, 5.2), (5.8, 24.5, 4.2, 4.8)]):
        cp.build_zhou_timber_shed(f"DockShed_{si}", (sx, sy, 1.92), sw, sd, 2.65, 3.15, 0.0, mat_bark, mat_thatch, mat_stone, c_prp, n_cols_x=3)
    # 5 Hanging wooden-framed dock lanterns receding along the quay edge!
    for li, ly in enumerate((0.8, 14.8, 21.8, 28.8, 35.8)):
        lx = 2.65 if li == 0 else 1.45
        cp.add_box(f"LantPost_{li}", (lx, ly, 3.65), (0.24, 0.24, 3.55), (0, 0, 0), mat_bark, c_prp, bevel=0.02)
        cp.add_box(f"LantArm_{li}",  (lx - 0.55, ly, 5.05), (1.35, 0.18, 0.18), (0, 0, 0), mat_bark, c_prp, bevel=0.015)
        cp.add_box(f"LantCap_{li}",  (lx - 0.98, ly, 4.76), (0.50, 0.50, 0.10), (0, 0, 0), mat_bark, c_prp, bevel=0.015)
        cp.add_box(f"LantBot_{li}",  (lx - 0.98, ly, 4.18), (0.44, 0.44, 0.08), (0, 0, 0), mat_bark, c_prp, bevel=0.01)
        cp.add_box(f"LantBox_{li}",  (lx - 0.98, ly, 4.46), (0.30, 0.30, 0.48), (0, 0, 0), mat_lant, c_prp, bevel=0.01)
        for cx_f in (-0.17, 0.17):
            for cy_f in (-0.17, 0.17):
                cp.add_box(f"LantRib_{li}_{cx_f:+.2f}_{cy_f:+.2f}", (lx - 0.98 + cx_f, ly + cy_f, 4.46), (0.045, 0.045, 0.52), (0, 0, 0), mat_bark, c_prp, bevel=0.005)
        cp.add_safe_point_light(f"LantLight_{li}", (lx - 0.98, ly, 4.35), 220.0, (1.0, 0.56, 0.14), 0.38, c_prp)

    # Hero right foreground sculpted Zhou bronze Ding burning vividly on stacked mossy stones (clearly in right foreground!)
    cp.add_box("FG_DingStoneBase", (2.65, -1.65, 2.18), (1.28, 1.28, 0.52), (0, 0, 8), mat_stone, c_prp, bevel=0.04)
    cp.build_hero_bronze_brazier("Z04_HeroDing_FG", (2.65, -1.65, 2.44), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)
    cp.build_hero_bronze_brazier("Z04_MidDing",     (1.65, 20.5,  1.92), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    for ci, (cx_p, cy_p) in enumerate([(5.6, -3.2), (3.8, 8.2), (4.6, 8.8), (3.4, 15.2)]):
        cc0.spawn("crate", f"DockCrate_{ci}", (cx_p, cy_p, 1.92), scale=rng.uniform(0.95, 1.25), rot_deg=(0, 0, rng.uniform(-25, 25)), col=c_prp)
    cc0.spawn("barrel", "DockBarrels", (4.8, 14.5, 1.92), scale=1.05, rot_deg=(0, 0, 18), col=c_prp)

    # 7. MISTY RIVERSIDE TREES, MUDFLAT BOULDERS & SHORELINE REEDS!
    for i, (k, loc, sc) in enumerate([
        ("tree1", (-16.5, 24.0, 0.8), 2.55), ("tree2", (-14.8, 42.0, 0.6), 2.35),
        ("tree1", ( 16.5, 24.0, 12.2), 2.15), ("tree2", (-18.0, 8.0, 1.2), 2.45),
    ]):
        cc0.spawn(k, f"Z04_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(42):
        gx = rng.uniform(-14.5, -7.8)
        gy = rng.uniform(-4.0, 38.0)
        cc0.spawn(rng.choice(["grass", "bermuda", "fern"]), f"Z04_MudWeed_{i}",
                  (gx, gy, max(0.02, (-7.8 - gx) * 0.16 - 0.15)), scale=rng.uniform(0.75, 1.45), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 8. 22.5mm Epic Wharf Perspective Camera (framing left mudbank/canal, 3 barges, central crane & right fortress!)
    cam_d = bpy.data.cameras.new("Z04_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 360.0
    cam_o = bpy.data.objects.new("Z04_HeroCam", cam_d)
    cam_o.location = (-3.85, -7.65, 4.45)
    direction = Vector((1.65, 16.5, 3.65)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z04_护坊运铜石埠码头.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z04_护坊运铜石埠码头.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z04 v15 True Photogrammetry Cinema Copper Wharf rendered: {out_jpg}")


if __name__ == "__main__":
    build_z04_photoreal()
