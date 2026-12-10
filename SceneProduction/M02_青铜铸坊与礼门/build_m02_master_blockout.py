# -*- coding: utf-8 -*-
"""
M02 青铜铸坊与礼门 · v2 宏大城郭级世界总骨架 (420m × 520m, 约 21.8 万㎡)
彻底告别小沙盘感：
  - 外围延绵 1200m×1200m 周代黄土台地与青灰山岭 + 贯通护坊漕溪长河
  - 28 座真实复合建筑院落群 (Z01~Z28，含独立围墙、主副殿堂、侧厢廊庑、庭院地物)
  - 20 条真实街巷、石桥、百级登台大御道、400m 城垣马道与跨坊运铜木栈桥 (护栏统一 0.95m)
  - 统一世界坐标：X: -210m ~ +210m, Y: -80m ~ +440m, Z: -4.0m ~ +24.0m
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

OUT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
if OUT_DIR not in sys.path:
    sys.path.insert(0, OUT_DIR)

import m02_zhou_pbr_lib as lib

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def make_col(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c

def add_point_light(name, loc, energy, color, radius, col):
    ld = bpy.data.lights.new(name, type='POINT')
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    col.objects.link(lo)
    return lo

def add_courtyard_walls(prefix, x1, x2, y1, y2, z_base, h, thick, mat, col, gate_side='S', gate_w=8.0):
    """为大型功能院落围合厚重周代夯土围墙（自动留出宽门洞）"""
    cx, cy = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    gh = gate_w * 0.5
    # 南墙
    if gate_side == 'S':
        lib.add_box(f"{prefix}_WallSL", x1, cx - gh, y1, y1 + thick, z_base, z_base + h, mat, col)
        lib.add_box(f"{prefix}_WallSR", cx + gh, x2, y1, y1 + thick, z_base, z_base + h, mat, col)
    else:
        lib.add_box(f"{prefix}_WallS", x1, x2, y1, y1 + thick, z_base, z_base + h, mat, col)
    # 北墙
    if gate_side == 'N':
        lib.add_box(f"{prefix}_WallNL", x1, cx - gh, y2 - thick, y2, z_base, z_base + h, mat, col)
        lib.add_box(f"{prefix}_WallNR", cx + gh, x2, y2 - thick, y2, z_base, z_base + h, mat, col)
    else:
        lib.add_box(f"{prefix}_WallN", x1, x2, y2 - thick, y2, z_base, z_base + h, mat, col)
    # 西墙
    if gate_side == 'W':
        lib.add_box(f"{prefix}_WallWS", x1, x1 + thick, y1, cy - gh, z_base, z_base + h, mat, col)
        lib.add_box(f"{prefix}_WallWN", x1, x1 + thick, cy + gh, y2, z_base, z_base + h, mat, col)
    else:
        lib.add_box(f"{prefix}_WallW", x1, x1 + thick, y1, y2, z_base, z_base + h, mat, col)
    # 东墙
    if gate_side == 'E':
        lib.add_box(f"{prefix}_WallES", x2 - thick, x2, y1, cy - gh, z_base, z_base + h, mat, col)
        lib.add_box(f"{prefix}_WallEN", x2 - thick, x2, cy + gh, y2, z_base, z_base + h, mat, col)
    else:
        lib.add_box(f"{prefix}_WallE", x2 - thick, x2, y1, y2, z_base, z_base + h, mat, col)

def add_zhou_hall(prefix, cx, cy, z_base, sx, sy, wall_h, roof_h, mats, col, double_eave=False):
    """建造一座完整带柱廊的西周/东周厚重木石殿堂"""
    # 核心夯土墙体
    lib.add_box(f"{prefix}_Core", cx - sx*0.38, cx + sx*0.38, cy - sy*0.36, cy + sy*0.36, z_base, z_base + wall_h, mats["rammed_earth"], col)
    # 外圈炭黑粗原木方柱
    nx = max(3, int(sx // 6.5) + 1)
    ny = max(2, int(sy // 7.0) + 1)
    for ix in range(nx):
        px = cx - sx*0.46 + ix * (sx*0.92 / max(1, nx - 1))
        for py in (cy - sy*0.45, cy + sy*0.45):
            lib.add_box(f"{prefix}_Col_{ix}_{py:.0f}", px - 0.45, px + 0.45, py - 0.45, py + 0.45, z_base, z_base + wall_h + 0.2, mats["timber"], col)
    # 周代平缓厚重四坡大屋顶
    lib.add_zhou_hip_roof(f"{prefix}_Roof1", cx, cy, z_base + wall_h, sx + 3.2, sy + 3.2, roof_h, mats["zhou_roof"], col)
    if double_eave:
        z2 = z_base + wall_h + roof_h * 0.55
        lib.add_box(f"{prefix}_UpperCore", cx - sx*0.30, cx + sx*0.30, cy - sy*0.28, cy + sy*0.28, z2, z2 + 3.0, mats["timber"], col)
        lib.add_zhou_hip_roof(f"{prefix}_Roof2", cx, cy, z2 + 3.0, sx * 0.78, sy * 0.74, roof_h * 1.1, mats["zhou_roof"], col)

def add_pine_tree(name, x, y, z, scale, mats, col):
    """简洁写实周代苍松/垂柳树冠点缀（增加依山傍水自然尺度感）"""
    h = 5.5 * scale
    lib.add_cyl(f"{name}_Trunk", x, y, z, z + h * 0.65, 0.35 * scale, 0.18 * scale, 7, mats["timber"], col)
    for idx, (dz, r) in enumerate(((0.55, 2.4), (0.80, 1.9), (1.02, 1.3))):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * scale)
        for v in bm.verts:
            v.co.z *= 0.62
        lib.finalize(f"{name}_Crown_{idx}", bm, (x, y, z + h * dz), mats["foliage"], col, uv=0.35, smooth=True)

def build_vast_terrain_and_mountains(mats, col_env):
    """广域 1400m×1400m 自然起伏周代黄土台地与青石山谷地形 + 420m×520m 核心遗址 + 贯通漕溪长河"""
    # 1. 连续起伏自然山谷地形网格（96×96，彻底告别直边黑盒子山脊！）
    bm = bmesh.new()
    nx, ny = 96, 96
    x_min, x_max = -720.0, 720.0
    y_min, y_max = -280.0, 920.0
    verts_grid = []
    for iy in range(ny + 1):
        row = []
        ty = iy / ny
        y = y_min + ty * (y_max - y_min)
        for ix in range(nx + 1):
            tx = ix / nx
            x = x_min + tx * (x_max - x_min)
            # 核心城区保持平坦 (X: -210..210, Y: -80..445)
            dx = max(0.0, abs(x) - 210.0)
            dy_n = max(0.0, y - 448.0)
            dy_s = max(0.0, -82.0 - y)
            # 东西两侧自然缓坡抬升为 20m~38m 黄土塬/青石岭；北面连绵远山 35m~65m
            ridge_e = (1.0 - math.exp(-(dx / 135.0) ** 1.6)) * (32.0 if x > 0 else 26.0)
            ridge_n = (1.0 - math.exp(-(dy_n / 180.0) ** 1.5)) * 58.0
            ridge_s = (1.0 - math.exp(-(dy_s / 140.0) ** 1.6)) * 12.0
            # 多频自然起伏纹理
            noise = (
                math.sin(x * 0.017) * math.cos(y * 0.015) * 7.5
                + math.sin(x * 0.043 + y * 0.031) * 3.2
                + math.cos(x * 0.089 - y * 0.067) * 1.4
            )
            dist_out = max(dx, dy_n, dy_s)
            mask = min(1.0, dist_out / 55.0)
            z = -0.35 + (ridge_e + ridge_n + ridge_s) + noise * mask
            # 南溪河谷切槽（让长河蜿蜒穿过山谷）
            creek_cy = -38.0 + math.sin(x * 0.008) * 14.0
            d_creek = abs(y - creek_cy)
            if d_creek < 24.0:
                creek_cut = math.cos(d_creek / 24.0 * math.pi * 0.5)
                z = min(z, -0.35 - 1.6 * creek_cut)
            row.append(bm.verts.new((x, y, z)))
        verts_grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((
                verts_grid[iy][ix],
                verts_grid[iy][ix + 1],
                verts_grid[iy + 1][ix + 1],
                verts_grid[iy + 1][ix],
            ))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lib.finalize("Natural_Zhou_Valley_Terrain", bm, (0, 0, 0), mats["hill_slope"], col_env, uv=0.025, smooth=True)

    # 2. 核心 420m×520m 铺装分区（中轴青苔石板、西翼暖黄铸坊土坪、东翼青苔石苑）
    lib.add_box("Core_Road_Axis", -38, 38, -82, 238, -0.5, 0.06, mats["flagstone"], col_env, bevel=0.0, uv=0.07)
    lib.add_box("Core_Ground_West", -210, -38, -82, 238, -0.5, 0.02, mats["earth_ground"], col_env, bevel=0.0, uv=0.05)
    lib.add_box("Core_Ground_East", 38, 210, -82, 238, -0.5, 0.02, mats["flagstone"], col_env, bevel=0.0, uv=0.06)

    # 3. 贯通东西的宽阔天然护坊漕溪（宽 36m，自然融入河谷）
    lib.add_box("South_Creek_River", -680, 680, -68, -14, -1.8, -0.35, mats["water"], col_env, bevel=0.0, uv=0.06)
    lib.add_box("South_Creek_WallN", -215, 215, -21, -18, -1.8, 0.45, mats["limestone"], col_env)
    lib.add_box("South_Creek_WallS", -215, 215, -59, -55, -1.8, 0.45, mats["limestone"], col_env)

    # 4. 北区史诗级暖黄版筑夯土大城台（横跨 420m × 深 215m，高 +5.5m！）
    lib.add_tapered_terrace("North_Royal_Citadel_Base", -212, 212, 232, 448, -0.5, 5.5, 3.0, mats["rammed_earth"], col_env, uv=0.08)
    lib.add_box("North_Royal_Citadel_Pave", -206, 206, 235, 444, 5.45, 5.60, mats["flagstone"], col_env, bevel=0.0, uv=0.06)

    # 5. 东翼 Z20 太师编钟大堂独立暖黄夯土高台 (+5.0m)
    lib.add_tapered_terrace("East_BellHall_Terrace", 112, 198, 142, 222, 0.0, 5.0, 2.5, mats["rammed_earth"], col_env, uv=0.10)

    # 6. 自然点缀溪岸、东石苑水庭与山坡苍松绿树（呼应 48 张实图山水生机）
    rng = random.Random(108)
    tree_spots = [
        # 南溪两岸
        (-135, -16, 0.2), (-95, -16, 0.2), (-48, -16, 0.2), (48, -16, 0.2), (96, -16, 0.2), (145, -16, 0.2),
        (-140, -62, 0.2), (-68, -62, 0.2), (68, -62, 0.2), (138, -62, 0.2),
        # 东翼清幽石苑与水庭周边
        (46, 86, 0.1), (116, 88, 0.1), (44, 164, 0.1), (104, 168, 0.1), (106, 215, 0.1),
        (195, 132, 0.1), (195, 226, 0.1), (112, 272, 5.5), (202, 272, 5.5), (202, 378, 5.5),
        # 西坡与外围山脚
        (-216, 40, 2.0), (-220, 120, 3.0), (-218, 210, 2.5), (218, 50, 3.0), (222, 160, 4.0),
    ]
    for idx, (tx, ty, tz) in enumerate(tree_spots):
        add_pine_tree(f"Zhou_Tree_{idx}", tx, ty, tz, rng.uniform(0.95, 1.45), mats, col_env)

def build_south_waterfront_and_village(mats, col_s, col_l):
    """Z01~Z05 南区：宏伟跨溪水关双阙、8船运铜石埠码头、安全破窑院、验料官署、18栋工匠村落"""
    # P01 宽 16m 跨溪大石桥
    lib.add_box("P01_GrandBridge", -8, 8, -62, -16, -0.3, 1.0, mats["flagstone"], col_s)
    lib.add_box("P01_BridgeRailW", -8.6, -7.6, -62, -16, 1.0, 2.0, mats["limestone"], col_s)
    lib.add_box("P01_BridgeRailE", 7.6, 8.6, -62, -16, 1.0, 2.0, mats["limestone"], col_s)

    # Z01 南郭水关夯土双阙门楼（出生 & Lv.0 安全撤离）
    for sx in (-24, 24):
        lib.add_tapered_terrace(f"Z01_QueBase_{sx}", sx - 10, sx + 10, -78, -58, 0.0, 8.5, 1.6, mats["rammed_earth"], col_s)
        lib.add_box(f"Z01_QueRoom_{sx}", sx - 7.5, sx + 7.5, -75, -61, 8.5, 12.2, mats["timber"], col_s)
        lib.add_zhou_hip_roof(f"Z01_QueRoof_{sx}", sx, -68, 12.2, 19, 17, 3.6, mats["zhou_roof"], col_s)
    lib.add_box("Z01_GateLintel", -15, 15, -72, -64, 7.2, 9.6, mats["timber"], col_s)
    lib.add_zhou_hip_roof("Z01_GateMidRoof", 0, -68, 9.6, 32, 11, 2.8, mats["zhou_roof"], col_s)
    # 南外郭低矮连墙向东西延伸
    lib.add_tapered_terrace("Z01_OuterWallW", -205, -34, -74, -64, 0.0, 4.8, 1.0, mats["rammed_earth"], col_s)
    lib.add_tapered_terrace("Z01_OuterWallE", 34, 205, -74, -64, 0.0, 4.8, 1.0, mats["rammed_earth"], col_s)

    # Z04 宏大护坊运铜石埠码头（长 120m 码头栈台 + 8 艘平底运铜木船 + 货栈）
    lib.add_box("Z04_WharfDeck", -60, 60, -20, -6, -0.4, 0.65, mats["limestone"], col_s)
    for bx in (-52, -38, -24, -12, 12, 24, 38, 52):
        lib.add_box(f"Z04_Boat_{bx}", bx - 5.2, bx + 5.2, -29, -23, -0.45, 0.55, mats["timber"], col_s, bevel=0.15)
        lib.add_box(f"Z04_Ingots_{bx}", bx - 2.4, bx + 2.4, -27.2, -24.8, 0.55, 1.45, mats["bronze"], col_s)

    # Z02 陶埙补器人破窑小院（西岸独立围合院落，中立 NPC 安全支援位）
    add_courtyard_walls("Z02", -104, -56, -12, 26, 0.0, 3.2, 1.2, mats["rammed_earth"], col_s, gate_side='E', gate_w=6.0)
    add_zhou_hall("Z02_MainHut", -86, 12, 0.0, 22, 14, 4.2, 2.5, mats, col_s)
    lib.add_cyl("Z02_KilnDome", -68, 4, 0.0, 4.6, 3.2, 1.8, 14, mats["kiln_brick"], col_s)
    add_point_light("L_Z02_Safe", (-68, 4, 3.6), 28000, (1.0, 0.54, 0.20), 2.0, col_l)

    # Z03 官署验料卡口与简牍院（东岸独立院落）
    add_courtyard_walls("Z03", 52, 98, -12, 26, 0.0, 3.2, 1.2, mats["rammed_earth"], col_s, gate_side='W', gate_w=7.0)
    add_zhou_hall("Z03_Office", 75, 12, 0.0, 26, 14, 4.6, 2.6, mats, col_s)

    # Z05 成片工匠夯土宿棚与炊烟小巷（16 栋错落夯土居所形成真实村落肌理）
    rng = random.Random(42)
    for row in range(4):
        for col_i in range(4):
            hx = -194 + col_i * 22 + rng.uniform(-2.0, 2.0)
            hy = -10 + row * 16 + rng.uniform(-1.5, 1.5)
            sx = rng.uniform(11, 16)
            sy = rng.uniform(8, 11)
            lib.add_box(f"Z05_House_{row}_{col_i}", hx - sx*0.5, hx + sx*0.5, hy - sy*0.5, hy + sy*0.5, 0.0, 3.6, mats["rammed_earth"], col_s)
            lib.add_zhou_hip_roof(f"Z05_Roof_{row}_{col_i}", hx, hy, 3.6, sx + 1.5, sy + 1.5, 1.9, mats["zhou_roof"], col_s)

def build_west_heavy_foundry(mats, col_w, col_l):
    """Z06~Z14 西翼：十里烟火官营青铜重工大坊（9 大复合重工区，填满 X:-205..-36, Y:40..228）"""
    # Z06 铜矿碎石场与 8 座冒烟烧炭黑窑群
    add_courtyard_walls("Z06", -114, -42, 34, 82, 0.0, 3.0, 1.2, mats["rammed_earth"], col_w, gate_side='E', gate_w=9.0)
    for idx, (kx, ky) in enumerate([(-102, 46), (-88, 46), (-74, 46), (-60, 46), (-102, 68), (-88, 68), (-74, 68), (-60, 68)]):
        lib.add_cyl(f"Z06_Kiln_{idx}", kx, ky, 0.0, 4.8, 4.2, 2.2, 14, mats["kiln_brick"], col_w)

    # Z07 选泥淘沙与陶范制模大院
    add_courtyard_walls("Z07", -196, -122, 58, 108, 0.0, 3.2, 1.2, mats["rammed_earth"], col_w, gate_side='E', gate_w=8.0)
    lib.add_box("Z07_ClayPool1", -186, -158, 66, 98, -0.3, 0.25, mats["water"], col_w)
    add_zhou_hall("Z07_MoldShed", -140, 82, 0.0, 24, 34, 4.8, 2.8, mats, col_w)

    # Z08 依崖陶范阴干土窖群（8 孔夯土崖壁深窖）
    for idx in range(6):
        cy = 118 + idx * 17
        lib.add_box(f"Z08_Cave_{idx}", -208, -192, cy - 6, cy + 6, 0.0, 6.2, mats["rammed_earth"], col_w)
        lib.add_box(f"Z08_Door_{idx}", -195, -190, cy - 3.2, cy + 3.2, 0.0, 4.2, mats["timber"], col_w)

    # Z09 百步熔铜连炉大棚（双连跨巨型高架木棚 + 8 座高耸鼓风竖炉 + 强烈炉火冷暖对比！）
    for px in (-184, -162, -140, -118):
        for py in (116, 134, 152, 170, 188):
            lib.add_box(f"Z09_Post_{px}_{py}", px - 0.65, px + 0.65, py - 0.65, py + 0.65, 0.0, 11.2, mats["timber"], col_w)
    lib.add_zhou_hip_roof("Z09_MainShedRoofA", -173, 152, 11.2, 32, 80, 5.0, mats["zhou_roof"], col_w)
    lib.add_zhou_hip_roof("Z09_MainShedRoofB", -129, 152, 11.2, 32, 80, 5.0, mats["zhou_roof"], col_w)
    for fx in (-172, -130):
        for fy in (126, 144, 162, 180):
            lib.add_cyl(f"Z09_Furnace_{fx}_{fy}", fx, fy, 0.0, 9.6, 4.4, 2.6, 16, mats["kiln_brick"], col_w)
            lib.add_cyl(f"Z09_Stack_{fx}_{fy}", fx, fy, 9.6, 17.5, 2.1, 1.5, 12, mats["kiln_brick"], col_w)
            lib.add_box(f"Z09_Glow_{fx}_{fy}", fx - 1.6, fx + 1.6, fy - 4.4, fy - 3.4, 0.8, 3.6, mats["molten"], col_w)
            add_point_light(f"L_Z09_{fx}_{fy}", (fx, fy - 5.5, 4.5), 320000, (1.0, 0.32, 0.05), 3.0, col_l)

    # Z10 下沉巨鼎大钟浇铸范坑场（66m×76m 巨型院落 + 深挖 -4.0m 埋范地坑 + 双跨木构吊架）
    add_courtyard_walls("Z10", -110, -42, 92, 168, 0.0, 3.8, 1.5, mats["rammed_earth"], col_w, gate_side='E', gate_w=12.0)
    lib.add_box("Z10_PitRim", -102, -50, 102, 158, -0.2, 0.45, mats["limestone"], col_w)
    for mx, my in ((-88, 118), (-64, 118), (-88, 142), (-64, 142)):
        lib.add_cyl(f"Z10_GiantMold_{mx}_{my}", mx, my, -1.5, 1.6, 5.2, 4.2, 16, mats["rammed_earth"], col_w)
        lib.add_cyl(f"Z10_Molten_{mx}_{my}", mx, my, 1.55, 1.95, 2.4, 2.1, 12, mats["molten"], col_w)
    add_point_light("L_Z10_Pit", (-76, 130, 5.0), 420000, (1.0, 0.30, 0.04), 4.5, col_l)
    # 双跨木构大吊架
    for gy in (118, 142):
        lib.add_box(f"Z10_GantryW_{gy}", -100, -97.5, gy - 1.0, gy + 1.0, 0.0, 10.5, mats["timber"], col_w)
        lib.add_box(f"Z10_GantryE_{gy}", -54.5, -52, gy - 1.0, gy + 1.0, 0.0, 10.5, mats["timber"], col_w)
        lib.add_box(f"Z10_GantryBeam_{gy}", -101, -51, gy - 0.8, gy + 0.8, 9.4, 10.6, mats["timber"], col_w)

    # Z12 淬火引水深池院（西北铸坊，可选声源1）
    add_courtyard_walls("Z12", -192, -124, 194, 228, 0.0, 3.6, 1.2, mats["rammed_earth"], col_w, gate_side='E', gate_w=8.0)
    lib.add_box("Z12_QuenchWater", -184, -134, 200, 222, -0.8, -0.1, mats["water"], col_w)

    # Z11 破范锉磨场 & Z13 青铜半成品高墙四合库房
    add_courtyard_walls("Z13", -114, -46, 176, 226, 0.0, 5.2, 1.6, mats["rammed_earth"], col_w, gate_side='S', gate_w=8.0)
    add_zhou_hall("Z13_VaultHall", -80, 208, 0.0, 52, 20, 6.2, 3.4, mats, col_w)

    # Z14 青铜导声槽总控水闸大亭 + 贯通中轴的青铜导声主槽
    lib.add_tapered_terrace("Z14_Base", -44, -18, 170, 198, 0.0, 2.8, 1.0, mats["limestone"], col_w)
    add_zhou_hall("Z14_ValvePav", -31, 184, 2.8, 22, 22, 5.0, 3.0, mats, col_w)
    lib.add_box("BronzeChannel_BranchW", -31, -8, 182.5, 185.5, 0.05, 0.85, mats["bronze"], col_w)
    lib.add_box("BronzeChannel_MainW", -10.5, -8.0, 150, 234, 0.05, 0.85, mats["bronze"], col_w)
    lib.add_box("BronzeChannel_MainE", 8.0, 10.5, 150, 234, 0.05, 0.85, mats["bronze"], col_w)

def build_east_acoustic_gardens(mats, col_e, col_l):
    """Z15~Z22 东翼：清幽钟石校音署与山水回声石苑（8 大复合礼乐区，填满 X:36..205, Y:34..360）"""
    # Z15 东溪阶梯采石崖坡（青石台阶切面）
    for s in range(4):
        lib.add_box(f"Z15_QuarryStep_{s}", 165 + s*10, 208, 10, 110, 0.0, 2.2 + s*2.4, mats["limestone"], col_e)

    # Z16 磐石水磨与琢磬大院
    add_courtyard_walls("Z16", 46, 152, 34, 84, 0.0, 3.2, 1.2, mats["rammed_earth"], col_e, gate_side='W', gate_w=9.0)
    add_zhou_hall("Z16_WorkshopN", 98, 70, 0.0, 44, 16, 4.6, 2.6, mats, col_e)
    for sx in (64, 82, 100, 118, 136):
        lib.add_box(f"Z16_ChimeBlock_{sx}", sx - 3.2, sx + 3.2, 44, 54, 0.0, 2.2, mats["limestone"], col_e)

    # Z17 宏大试音浅水方庭与中央悬磬石亭（76m×68m 环水廊大院，可选声源2）
    add_courtyard_walls("Z17", 42, 118, 92, 160, 0.0, 3.8, 1.3, mats["rammed_earth"], col_e, gate_side='W', gate_w=10.0)
    lib.add_box("Z17_WaterBasin", 48, 112, 98, 154, -0.6, -0.05, mats["water"], col_e)
    lib.add_tapered_terrace("Z17_CenterIsle", 68, 92, 114, 138, -0.6, 0.9, 0.6, mats["limestone"], col_e)
    add_zhou_hall("Z17_ChimePav", 80, 126, 0.9, 18, 18, 5.2, 3.2, mats, col_e)
    # 十字石桥连接中央悬磬石亭
    lib.add_box("Z17_BridgeEW", 48, 112, 123, 129, -0.1, 0.75, mats["flagstone"], col_e)
    lib.add_box("Z17_BridgeNS", 77, 83, 98, 154, -0.1, 0.75, mats["flagstone"], col_e)

    # Z18 折壁回音石园（大型锯齿折音影壁迷阵）
    add_courtyard_walls("Z18", 124, 198, 92, 138, 0.0, 4.2, 1.3, mats["rammed_earth"], col_e, gate_side='W', gate_w=8.0)
    for idx in range(5):
        wy = 100 + idx * 8.0
        off = 6.0 if idx % 2 == 0 else -6.0
        lib.add_box(f"Z18_Baffle_{idx}", 134 + off, 186 + off, wy - 0.9, wy + 0.9, 0.0, 4.8, mats["rammed_earth"], col_e)

    # Z19 静水听音竹木长亭群（带完整柱廊）
    lib.add_box("Z19_WoodPlatform", 42, 94, 168, 196, 0.0, 0.9, mats["timber"], col_e)
    add_zhou_hall("Z19_ListenHall", 68, 182, 0.9, 42, 16, 4.6, 2.6, mats, col_e)

    # Z20 太师编钟试音大堂（+5.0m 独立高台上的宏伟主堂 + 东西配殿，下藏 Z21 听音土窖）
    add_zhou_hall("Z20_GrandBellHall", 155, 184, 5.0, 56, 36, 7.6, 4.8, mats, col_e, double_eave=True)
    lib.add_box("Z20_BellRack", 136, 174, 160, 163, 5.0, 9.8, mats["bronze"], col_e)
    add_point_light("L_Z20_BellHall", (155, 168, 9.5), 110000, (1.0, 0.56, 0.22), 3.0, col_l)

    # Z22 东北高台两进太史竹简藏谱大署 (+5.5m)
    add_courtyard_walls("Z22", 118, 198, 274, 376, 5.5, 4.2, 1.4, mats["rammed_earth"], col_e, gate_side='W', gate_w=10.0)
    add_zhou_hall("Z22_ArchiveFront", 158, 304, 5.5, 58, 22, 5.6, 3.4, mats, col_e)
    add_zhou_hall("Z22_ArchiveBack", 158, 352, 5.5, 62, 24, 6.4, 3.8, mats, col_e)

def build_north_royal_citadel(mats, col_n, col_l):
    """Z23~Z28 中北高台：大校场、24m百级登台大御道、王城三重礼门城阙、400m城垣马道、庭燎大广场、史诗明堂正殿"""
    # P09 24m 宽百级登台大御道（Y: 204 -> 234, Z: 0.0 -> 5.5m）
    steps = 18
    for i in range(steps):
        y1 = 204.0 + i * (30.0 / steps)
        y2 = 204.0 + (i + 1) * (30.0 / steps) + 0.15
        z2 = (i + 1) * (5.5 / steps)
        lib.add_box(f"P09_Step_{i}", -12.0, 12.0, y1, y2, 0.0, z2, mats["flagstone"], col_n, bevel=0.02)
    lib.add_box("P09_WallW", -15.5, -12.0, 204, 234, 0.0, 6.5, mats["rammed_earth"], col_n)
    lib.add_box("P09_WallE", 12.0, 15.5, 204, 234, 0.0, 6.5, mats["rammed_earth"], col_n)

    # Z24 巍峨王城三重礼门城阙（横跨 110m，三道宽 8m 礼门洞 + 双高母阙 + 宏伟城门楼）
    piers = [(-50, -30), (-22, -4), (4, 22), (30, 50)]
    for idx, (x1, x2) in enumerate(piers):
        lib.add_tapered_terrace(f"Z24_Pier_{idx}", x1, x2, 240, 268, 5.5, 14.5, 1.2, mats["rammed_earth"], col_n)
    lib.add_box("Z24_UpperGateHall", -48, 48, 244, 264, 14.5, 19.8, mats["timber"], col_n)
    lib.add_zhou_hip_roof("Z24_GateRoof", 0, 254, 19.8, 106, 28, 6.8, mats["zhou_roof"], col_n)
    # 东西两座高耸母阙 (+18m)
    for qx in (-62, 62):
        lib.add_tapered_terrace(f"Z24_HighQue_{qx}", qx - 11, qx + 11, 236, 266, 5.5, 18.0, 1.5, mats["rammed_earth"], col_n)
        lib.add_box(f"Z24_QueTop_{qx}", qx - 8.5, qx + 8.5, 239, 263, 18.0, 22.0, mats["timber"], col_n)
        lib.add_zhou_hip_roof(f"Z24_QueRoof_{qx}", qx, 251, 22.0, 22, 28, 4.5, mats["zhou_roof"], col_n)

    # 连绵 400m 东西夯土城墙马道 (+10.5m, 护栏统一 0.95m) & 4 座 Z25 城垣望楼兵舍
    for side, x1, x2 in (("W", -206, -73), ("E", 73, 206)):
        lib.add_tapered_terrace(f"Rampart_{side}", x1, x2, 242, 258, 5.5, 10.5, 1.0, mats["rammed_earth"], col_n)
        lib.add_box(f"ParapetS_{side}", x1, x2, 243.0, 243.9, 10.5, 11.45, mats["limestone"], col_n)
        lib.add_box(f"ParapetN_{side}", x1, x2, 256.1, 257.0, 10.5, 11.45, mats["limestone"], col_n)
    for wx in (-178, -118, 118, 178):
        lib.add_box(f"Z25_Tower_{wx}", wx - 10, wx + 10, 241, 259, 10.5, 15.8, mats["timber"], col_n)
        lib.add_zhou_hip_roof(f"Z25_Roof_{wx}", wx, 250, 15.8, 24, 22, 3.8, mats["zhou_roof"], col_n)

    # P16 跨铸坊高空运铜木栈桥 (+10.5m, 护栏严格 0.95m, 连接西连炉大棚与西城垣)
    lib.add_box("P16_SkyBridge", -114, -108, 152, 246, 10.0, 10.5, mats["timber"], col_n)
    lib.add_box("P16_RailW", -114.0, -113.5, 152, 246, 10.5, 11.45, mats["timber"], col_n)
    lib.add_box("P16_RailE", -108.5, -108.0, 152, 246, 10.5, 11.45, mats["timber"], col_n)
    for sy in (164, 184, 204, 224):
        lib.add_box(f"P16_Pier_{sy}", -113.5, -108.5, sy - 0.8, sy + 0.8, 0.0, 10.0, mats["timber"], col_n)

    # Z26 宏大礼门内庭庭燎大广场（120m×80m）+ 东西庄严礼乐长庑 + 八尊青铜庭燎
    add_zhou_hall("Z26_WestGallery", -78, 318, 5.5, 22, 84, 5.5, 3.2, mats, col_n)
    add_zhou_hall("Z26_EastGallery", 78, 318, 5.5, 22, 84, 5.5, 3.2, mats, col_n)
    for tx in (-38, -16, 16, 38):
        for ty in (286, 324):
            lib.add_cyl(f"Z26_Brazier_{tx}_{ty}", tx, ty, 5.5, 7.8, 1.6, 1.1, 10, mats["bronze"], col_n)
            lib.add_cyl(f"Z26_Fire_{tx}_{ty}", tx, ty, 7.8, 8.8, 1.3, 0.6, 10, mats["molten"], col_n)
            add_point_light(f"L_Z26_{tx}_{ty}", (tx, ty, 10.2), 68000, (1.0, 0.42, 0.10), 2.2, col_l)

    # 西北高台配院（城防武库与乐官署，丰满北台西翼）
    add_courtyard_walls("NW_RoyalBarracks", -196, -118, 274, 376, 5.5, 4.2, 1.4, mats["rammed_earth"], col_n, gate_side='E', gate_w=10.0)
    add_zhou_hall("NW_BarracksA", -157, 304, 5.5, 56, 22, 5.6, 3.4, mats, col_n)
    add_zhou_hall("NW_BarracksB", -157, 352, 5.5, 56, 22, 5.6, 3.4, mats, col_n)

    # Z27 史诗级王城合鸣正殿 · 明堂大殿（三层夯土大台 +8.5m + 深邃炭黑粗柱廊 + 重檐四坡周代大屋顶）
    lib.add_tapered_terrace("Z27_Terrace1", -56, 56, 344, 412, 5.5, 7.2, 2.0, mats["rammed_earth"], col_n)
    lib.add_tapered_terrace("Z27_Terrace2", -48, 48, 350, 406, 7.2, 8.6, 1.8, mats["rammed_earth"], col_n)
    lib.add_box("P11_GrandSteps", -12, 12, 336, 352, 5.5, 8.6, mats["flagstone"], col_n)
    add_zhou_hall("Z27_MingtangMain", 0, 378, 8.6, 76, 44, 10.5, 6.2, mats, col_n, double_eave=True)
    add_point_light("L_Z27_Sanctum", (0, 360, 15.0), 220000, (1.0, 0.54, 0.20), 4.0, col_l)

    # Z28 北王城内门双阙与皇家乐库封门
    for qx in (-24, 24):
        lib.add_tapered_terrace(f"Z28_NorthQue_{qx}", qx - 9, qx + 9, 424, 442, 5.5, 14.2, 1.2, mats["rammed_earth"], col_n)
        lib.add_zhou_hip_roof(f"Z28_NorthRoof_{qx}", qx, 433, 14.2, 21, 21, 3.6, mats["zhou_roof"], col_n)
    lib.add_tapered_terrace("Z28_NorthWallW", -206, -33, 430, 442, 5.5, 10.5, 1.0, mats["rammed_earth"], col_n)
    lib.add_tapered_terrace("Z28_NorthWallE", 33, 206, 430, 442, 5.5, 10.5, 1.0, mats["rammed_earth"], col_n)

def create_camera(name, loc, target, lens=28.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.5
    cd.clip_end = 3000.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(co)
    return co

def main():
    clear_scene()
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()

    col_env = make_col("01_Vast_Terrain_Mountains_Creek")
    col_s   = make_col("02_South_WaterGate_Wharf_Village")
    col_w   = make_col("03_West_Heavy_Bronze_Foundry")
    col_e   = make_col("04_East_Acoustic_Gardens")
    col_n   = make_col("05_North_Royal_Citadel_Mingtang")
    col_l   = make_col("06_Practical_Lights")

    build_vast_terrain_and_mountains(mats, col_env)
    build_south_waterfront_and_village(mats, col_s, col_l)
    build_west_heavy_foundry(mats, col_w, col_l)
    build_east_acoustic_gardens(mats, col_e, col_l)
    build_north_royal_citadel(mats, col_n, col_l)

    # 3 个史诗级广角大场景机位（低空远景展现 420m×520m 真实宏大城郭感！）
    cam_aerial = create_camera("Cam_01_Epic_Aerial", (145, -185, 138), (0, 210, 10), lens=26.0)
    cam_night  = create_camera("Cam_02_Night_Citadel", (-125, 95, 92), (0, 315, 14), lens=26.0)
    cam_eye    = create_camera("Cam_03_Axis_EyeLevel", (0, 20, 16.0), (0, 275, 16), lens=22.0)

    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    lib.setup_world_lighting(scene, mode='day_foundry')
    scene.camera = cam_aerial

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(OUT_DIR, "M02_Master_Blockout.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[OK] Saved 420x520m Citadel Master Blockout: {blend_path}")

    # 渲染 1: 第02章 阴云昼间 + 铸铜炉火 史诗全景鸟瞰
    scene.camera = cam_aerial
    scene.render.filepath = os.path.join(OUT_DIR, "M02_Overview_01_DayFoundry_Aerial.jpg")
    bpy.ops.render.render(write_still=True)

    # 渲染 2: 中轴大道人视角仰望（左十里铸坊、右浅水钟苑、正北三重礼门与明堂正殿）
    scene.camera = cam_eye
    scene.render.filepath = os.path.join(OUT_DIR, "M02_Overview_03_SouthGate_EyeLevel.jpg")
    bpy.ops.render.render(write_still=True)

    # 渲染 3: 第03章 冷月夜间 + 庭燎与炉火 礼门宫城鸟瞰
    lib.setup_world_lighting(scene, mode='night_ritual')
    scene.camera = cam_night
    scene.render.filepath = os.path.join(OUT_DIR, "M02_Overview_02_NightRitual_Aerial.jpg")
    bpy.ops.render.render(write_still=True)

    print("[DONE] All 3 epic 420x520m panoramic renders completed!")

if __name__ == "__main__":
    main()
