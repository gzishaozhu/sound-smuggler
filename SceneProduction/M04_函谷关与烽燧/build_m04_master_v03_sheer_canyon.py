# -*- coding: utf-8 -*-
"""
M04 函谷关与烽燧 (v03 绝壁深切峡谷史诗总装母体 — 100% 对齐 35 张电影级概念图)
落实全部 5 点精准修正：
1) 75°~82° 刀劈斧削分层青岩绝壁 (200x240 高密网格) + 1.4km 秦岭远山剪影
2) 彻底移除圆锥占位树，以裸露分层青岩绝壁 + 密集玄赤秦旗 + 锯齿城垛建立真实 1.8m 比例尺
3) 谷底深切寒涧反光水脉 + 东崖 Z19 瀑布银练
4) Z21 升级为宏伟“巨型承重单大拱 + 双翼连拱重石桥” (对齐 P05 / Z21)
5) Z05 补齐过街石拱桥 (对齐 P02)，Z17 升级双层阶梯收分重台 + 开放式石柱门框托举巨鼓 (对齐 P04 / Z17)
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import m04_world_lib as lib


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def build_sheer_canyon_and_water(mats, col):
    """高密度 200x240 网格精确刻画 75°~82° 刀劈斧削分层青岩绝壁 + 谷底寒涧反光水带 + 东崖飞瀑。"""
    nx, ny = 200, 240
    x0, x1 = -230.0, 230.0
    y0, y1 = -60.0, 500.0
    bm = bmesh.new()
    grid = []
    for iy in range(ny + 1):
        y = y0 + (y1 - y0) * (iy / ny)
        row = []
        for ix in range(nx + 1):
            x = x0 + (x1 - x0) * (ix / nx)
            row.append(bm.verts.new((x, y, lib.canyon_height(x, y))))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("M04_v03_SheerCanyonTerrain", bm, (0, 0, 0), mats["canyon_cliff"], col, uv=0.06, smooth=True)

    # Distant Qinling jagged peaks backdrop
    bm_bg = bmesh.new()
    bnx, bny = 60, 38
    bgrid = []
    for iy in range(bny + 1):
        y = 480.0 + 640.0 * (iy / bny)
        row = []
        for ix in range(bnx + 1):
            x = -720.0 + 1440.0 * (ix / bnx)
            ridge = (
                66.0 + 54.0 * math.sin(x * 0.0085 + 0.5) * math.cos(y * 0.007)
                + 32.0 * math.sin(x * 0.021 - y * 0.015)
                + 18.0 * math.cos(x * 0.042 + y * 0.032)
            )
            gap = 1.0 - 0.58 * math.exp(-((x - 18.0) / 105.0) ** 2) * math.exp(-((y - 510.0) / 115.0) ** 2)
            z = max(8.0, ridge * gap) * lib._smoothstep(475.0, 560.0, y) + 12.0 * (1.0 - lib._smoothstep(475.0, 560.0, y))
            row.append(bm_bg.verts.new((x, y, z)))
        bgrid.append(row)
    for iy in range(bny):
        for ix in range(bnx):
            bm_bg.faces.new((bgrid[iy][ix], bgrid[iy][ix + 1], bgrid[iy + 1][ix + 1], bgrid[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_bg, faces=bm_bg.faces)
    lib.finalize("M04_v03_DistantQinlingPeaks", bm_bg, (0, 0, 0), mats["canyon_cliff"], col, uv=0.02, smooth=True)

    # 560m S-Curved Wet Stone Qin Straight Road
    bm_r = bmesh.new()
    steps = 160
    rows = []
    for iy in range(steps + 1):
        y = -50.0 + 548.0 * (iy / steps)
        ax = lib.canyon_axis_x(y)
        hw = 7.0
        if y < 12.0:
            hw = 21.0
        elif 168.0 <= y <= 222.0:
            hw = 23.0
        elif 284.0 <= y <= 346.0:
            hw = 29.0
        elif y > 455.0:
            hw = 22.0
        # Base road elevation (ignoring stream dip so road stays flat on eastern side of gorge!)
        zc = 0.0
        zc += 9.5 * (1.0 - lib._smoothstep(-18.0, 42.0, y))
        zc += 2.0 * lib._smoothstep(245.0, 315.0, y)
        zc += 8.5 * lib._smoothstep(405.0, 442.0, y)
        zc += 3.5 * lib._smoothstep(455.0, 500.0, y)
        zc += 0.15
        rows.append((bm_r.verts.new((ax - hw * 0.55, y, zc)), bm_r.verts.new((ax + hw, y, zc))))
    for iy in range(steps):
        bm_r.faces.new((rows[iy][0], rows[iy][1], rows[iy + 1][1], rows[iy + 1][0]))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    lib.finalize("M04_v03_QinStraightRoad", bm_r, (0, 0, 0), mats["wet_flagstone"], col, uv=0.22)

    # Cold Mountain Stream Ribbon flowing through cut gorge trench (Z02 -> Z08)
    bm_w = bmesh.new()
    wsteps = 80
    wrows = []
    for iy in range(wsteps + 1):
        y = 18.0 + 255.0 * (iy / wsteps)
        ax = lib.canyon_axis_x(y)
        sx = ax - 10.5 - 3.0 * math.sin(y * 0.025)
        wrows.append((bm_w.verts.new((sx - 5.5, y, -2.6)), bm_w.verts.new((sx + 5.5, y, -2.6))))
    for iy in range(wsteps):
        bm_w.faces.new((wrows[iy][0], wrows[iy][1], wrows[iy + 1][1], wrows[iy + 1][0]))
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    lib.finalize("M04_v03_ColdMountainStream", bm_w, (0, 0, 0), mats["shallow_water"], col)

    # East Cliff Z19 Misty Waterfall Curtain (aligning with P05 & Z19!)
    mwf = bpy.data.materials.new("M04_WaterfallMist")
    mwf.use_nodes = True
    bsdf = mwf.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.68, 0.86, 0.96, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.45, 0.72, 0.88, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.45
    lib.add_box("Z19_EastCliffWaterfall", 68.0, 74.0, 290.0, 298.0, 4.0, 38.0, mwf, col, bevel=0.2)


def add_banner_array(pts_xyz, mats, col):
    """沿城墙、双阙、跨谷桥布设秦军玄赤高杆旌旗阵（强化真实 1.8m 比例尺！）。"""
    bm_p = bmesh.new()
    bm_b = bmesh.new()
    for x, y, z in pts_xyz:
        bmesh.ops.create_cone(bm_p, cap_ends=True, segments=6, radius1=0.09, radius2=0.05, depth=6.2,
                              matrix=Matrix.Translation((x, y, z + 3.1)))
        bmesh.ops.create_cube(bm_b, size=1.0,
                              matrix=Matrix.Translation((x + 0.85, y, z + 4.7)) @ Matrix.Diagonal((1.6, 0.08, 2.3, 1.0)))
    lib.finalize("M04_QinBannerPoles", bm_p, (0, 0, 0), mats["heavy_timber"], col)
    lib.finalize("M04_QinCrimsonBanners", bm_b, (0, 0, 0), mats["qin_banner"], col)


def add_monumental_cross_valley_arch_bridge(name, p_start, p_end, width, mats, col):
    """对齐 P05 / Z21 概念图：宏伟巨型承重单大拱 + 粗壮石墩 + 双翼连拱 + 锯齿女墙跨谷重石桥！"""
    bm = bmesh.new()
    ps, pe = Vector(p_start), Vector(p_end)
    span_vec = pe - ps
    L = span_vec.length
    ang_z = math.atan2(span_vec.y, span_vec.x)
    mid_xy = (ps + pe) * 0.5
    deck_z = max(ps.z, pe.z) + 2.0
    hw = width * 0.5

    # 1) Roadway deck slab + twin 0.95m parapets & merlons
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, deck_z - 1.2)) @ Matrix.Diagonal((L, width, 2.4, 1.0)))
    lib.add_merlons_to_bm(bm, (-L * 0.48, -hw + 0.35), (L * 0.48, -hw + 0.35), deck_z)
    lib.add_merlons_to_bm(bm, (-L * 0.48, hw - 0.35), (L * 0.48, hw - 0.35), deck_z)

    # 2) Monumental central semicircular load-bearing stone arch (span 64m, deep stone voussoir ring!)
    arch_r = 32.0
    spring_z = deck_z - 34.0
    segs = 28
    for i in range(segs):
        a0 = math.pi * (i / segs)
        a1 = math.pi * ((i + 1) / segs)
        x0, z0 = -math.cos(a0) * arch_r, spring_z + math.sin(a0) * arch_r
        x1, z1 = -math.cos(a1) * arch_r, spring_z + math.sin(a1) * arch_r
        # Spandrel masonry filling from arch extrados up to deck_z
        vs = [
            bm.verts.new((x0, -hw, z0)), bm.verts.new((x1, -hw, z1)),
            bm.verts.new((x1, -hw, deck_z - 1.0)), bm.verts.new((x0, -hw, deck_z - 1.0)),
            bm.verts.new((x0, hw, z0)), bm.verts.new((x1, hw, z1)),
            bm.verts.new((x1, hw, deck_z - 1.0)), bm.verts.new((x0, hw, deck_z - 1.0)),
        ]
        bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
        bm.faces.new((vs[0], vs[4], vs[5], vs[1]))
        bm.faces.new((vs[3], vs[2], vs[6], vs[7]))

    # 3) Massive twin main stone piers anchored deep into the canyon cliffs (left & right of central arch)
    for sx in (-arch_r - 4.0, arch_r + 4.0):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, 0, deck_z - 22.0)) @ Matrix.Diagonal((8.5, width + 1.8, 44.0, 1.0)))

    # 4) Wing support piers anchoring into West & East ridges
    for sx in (-arch_r - 24.0, -arch_r - 44.0, arch_r + 24.0, arch_r + 44.0):
        if abs(sx) < L * 0.48:
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, 0, deck_z - 14.0)) @ Matrix.Diagonal((5.5, width + 0.8, 28.0, 1.0)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(name, bm, (mid_xy.x, mid_xy.y, 0.0), mats["qin_ashlar"], col, uv=0.14, rot=(0, 0, ang_z))


def add_cliff_plankway(name, pts, width, mats, col):
    bm_d = bmesh.new()
    bm_p = bmesh.new()
    for i in range(len(pts) - 1):
        p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
        seg = p1 - p0
        L = seg.length
        if L < 0.5:
            continue
        mid = (p0 + p1) * 0.5
        ang_z = math.atan2(seg.y, seg.x) - math.pi * 0.5
        bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation(mid) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((width, L + 0.6, 0.45, 1.0)))
        side_sign = 1.0 if mid.x < 0 else -1.0
        par_off = Vector((math.cos(ang_z) * (width * 0.46) * side_sign, math.sin(ang_z) * (width * 0.46) * side_sign, 0.68))
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation(mid + par_off) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((0.35, L + 0.6, 0.95, 1.0)))
        n_sup = max(2, int(L / 5.5))
        for k in range(n_sup):
            sp = p0.lerp(p1, (k + 0.5) / n_sup)
            bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation(sp + Vector((-side_sign * 1.4, 0, -2.2))) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Rotation(side_sign * 0.55, 4, 'Y') @ Matrix.Diagonal((0.45, 0.45, 5.2, 1.0)))
    lib.finalize(f"{name}_TimberDeck", bm_d, (0, 0, 0), mats["heavy_timber"], col)
    lib.finalize(f"{name}_Parapet95cm", bm_p, (0, 0, 0), mats["qin_ashlar"], col)


def build_all_7_zones_v03(mats, root_col, light_col):
    banners = []

    # ==================== P01: 关南秦驿大营与外关峡口 (Z01-Z04) ====================
    c1 = make_collection("P01_SouthPass_Z01_Z04", root_col)
    x01 = lib.canyon_axis_x(-18.0)
    lib.add_box("Z01_CampTerrace", x01 - 24, x01 + 24, -34, 2, 4.0, 9.5, mats["qin_ashlar"], c1, 0.12)
    lib.add_qin_flat_tower("Z01_TallyPavilionW", x01 - 15, -16, 9.5, 9.0, 9.0, 8.0, mats, c1)
    lib.add_qin_flat_tower("Z01_TallyPavilionE", x01 + 15, -16, 9.5, 9.0, 9.0, 8.0, mats, c1)
    banners += [(x01 - 12, -2, 9.5), (x01 + 12, -2, 9.5), (x01 - 12, -22, 9.5), (x01 + 12, -22, 9.5)]
    lib.add_beacon_fire_node("Z01_BrazierW", x01 - 9, -2, 9.5, 0.65, 16000, mats, c1, light_col)
    lib.add_beacon_fire_node("Z01_BrazierE", x01 + 9, -2, 9.5, 0.65, 16000, mats, c1, light_col)

    # Z02 双涧石桥
    x02 = lib.canyon_axis_x(64.0)
    ang02 = lib.canyon_axis_angle(64.0)
    lib.add_semicircular_arch_gatewall("Z02_TwinArchStreamBridge", x02 - 6.0, 64.0, -4.5, 28.0, 10.0, 5.2, 8.0, 1.0, mats, c1, rot_z=ang02)

    # Z03 南外关阻马石壕与真半圆拱寨门 (Y=125m)
    x03, y03 = lib.canyon_axis_x(125.0), 125.0
    ang03 = lib.canyon_axis_angle(y03)
    lib.add_semicircular_arch_gatewall("Z03_OuterPassGate", x03, y03, 0.0, 58.0, 8.5, 12.5, 10.0, 4.5, mats, c1, rot_z=ang03)
    banners += [(x03 - 14, y03, 12.5), (x03 + 14, y03, 12.5)]
    lib.add_beacon_fire_node("Z03_BrazierW", x03 - 11, y03 - 7, 0.2, 0.65, 16000, mats, c1, light_col)
    lib.add_beacon_fire_node("Z03_BrazierE", x03 + 11, y03 - 7, 0.2, 0.65, 16000, mats, c1, light_col)

    # ==================== P02: 狭谷中段·传声双阙与过街石拱桥 (Z05-Z08, 对齐 P02 / Z05) ====================
    c2 = make_collection("P02_MidTwinQue_Z05_Z08", root_col)
    x05, y05 = lib.canyon_axis_x(195.0), 195.0
    ang05 = lib.canyon_axis_angle(y05)
    # 阶梯收分台基 + 高阙 + 顶层平顶石亭
    lib.add_qin_flat_tower("Z05_WestAcousticQueBase", x05 - 17.5, y05, 0.0, 13.0, 13.0, 16.5, mats, c2, rot_z=ang05)
    lib.add_qin_flat_tower("Z05_WestAcousticQueTop", x05 - 17.5, y05, 16.5, 8.5, 8.5, 6.0, mats, c2, rot_z=ang05)
    lib.add_qin_flat_tower("Z05_EastAcousticQueBase", x05 + 17.5, y05, 0.0, 13.0, 13.0, 16.5, mats, c2, rot_z=ang05)
    lib.add_qin_flat_tower("Z05_EastAcousticQueTop", x05 + 17.5, y05, 16.5, 8.5, 8.5, 6.0, mats, c2, rot_z=ang05)
    # 对齐 P02 概念图：双阙之间宏伟过街石拱桥！
    lib.add_semicircular_arch_gatewall("Z05_OverpassArchBridge", x05, y05 + 2.0, 0.0, 26.0, 5.5, 13.5, 14.0, 4.5, mats, c2, rot_z=ang05)
    lib.add_bronze_mega_horn("Z05_HornWS", (x05 - 17.5, y05 - 6.6, 14.2), math.pi + ang05, 1.15, mats, c2)
    lib.add_bronze_mega_horn("Z05_HornWE", (x05 - 11.2, y05, 14.2), -math.pi * 0.5 + ang05, 1.10, mats, c2)
    lib.add_bronze_mega_horn("Z05_HornES", (x05 + 17.5, y05 - 6.6, 14.2), math.pi + ang05, 1.15, mats, c2)
    lib.add_bronze_mega_horn("Z05_HornEW", (x05 + 11.2, y05, 14.2), math.pi * 0.5 + ang05, 1.10, mats, c2)
    banners += [(x05 - 17.5, y05, 22.8), (x05 + 17.5, y05, 22.8)]
    for dy in (-18.0, -5.0, 10.0):
        lib.add_beacon_fire_node(f"Z05_BW_{int(dy)}", x05 - 10.5, y05 + dy, 0.2, 0.65, 18000, mats, c2, light_col)
        lib.add_beacon_fire_node(f"Z05_BE_{int(dy)}", x05 + 10.5, y05 + dy, 0.2, 0.65, 18000, mats, c2, light_col)

    # Z06 西崖律令署 & Z07 东崖铸铜坊（紧贴 78° 绝壁半山台地）
    lib.add_qin_flat_tower("Z06_WestLawHall", x05 - 38, y05 - 6, 4.0, 16.0, 24.0, 10.5, mats, c2)
    lib.add_qin_flat_tower("Z07_EastFoundryHall", x05 + 38, y05 - 6, 4.0, 16.0, 24.0, 10.5, mats, c2)
    lib.add_beacon_fire_node("Z07_FoundryGlow", x05 + 29, y05 - 6, 6.0, 0.85, 28000, mats, c2, light_col)

    # Z08 中段多孔石桥 (Y=252m)
    x08, y08 = lib.canyon_axis_x(252.0), 252.0
    lib.add_box("Z08_MidStoneBridge", x08 - 32, x08 + 32, y08 - 6, y08 + 6, -3.0, 2.5, mats["qin_ashlar"], c2, 0.08)

    # ==================== P03: 西绝壁栈道群与西脊烽燧链 (Z09-Z14) ====================
    c3 = make_collection("P03_WestCliffRidge_Z09_Z14", root_col)
    add_cliff_plankway("Z09_West180mPlank", [
        (-24, 130, 16.0), (-26, 175, 17.5), (-32, 225, 19.0), (-44, 275, 21.0), (-54, 325, 23.0), (-58, 365, 25.0)
    ], 4.2, mats, c3)
    bm_sh = bmesh.new()
    bmesh.ops.create_cone(bm_sh, cap_ends=True, segments=24, radius1=9.5, radius2=9.0, depth=46.0)
    lib.finalize("Z11_WestSpiralShaft", bm_sh, (-62, 355, 22.0), mats["qin_ashlar"], c3, smooth=True)
    lib.add_qin_flat_tower("Z13_MegaHornTerrace", -115, 352, 36.0, 22.0, 20.0, 9.5, mats, c3)
    lib.add_bronze_mega_horn("Z13_ColossalMegaHorn", (-110, 352, 48.5), -math.pi * 0.42, 2.0, mats, c3)
    lib.add_beacon_fire_node("Z13_HornBrazier", -106, 344, 46.5, 0.75, 22000, mats, c3, light_col)
    lib.add_qin_flat_tower("Z14_WestSubBeacon", -86, 388, 42.0, 17.0, 17.0, 13.5, mats, c3)
    lib.add_beacon_fire_node("Z14_SubBeaconFire", -86, 388, 56.6, 1.25, 48000, mats, c3, light_col)
    banners += [(-82, 382, 56.0), (-90, 394, 56.0)]

    # ==================== P04: 函谷核心雄关、大瓮城与双层主更鼓重台 (Z15-Z18, 对齐 P04 / Z17) ====================
    c4 = make_collection("P04_MainPassBarbican_Z15_Z18", root_col)
    x15, y15 = lib.canyon_axis_x(315.0), 315.0
    lib.add_semicircular_arch_gatewall("Z15_BarbicanSouthGate", x15, y15 - 32, 2.0, 74.0, 7.5, 14.5, 12.0, 5.5, mats, c4)
    for sx in (-37.0, 37.0):
        bm_sw = bmesh.new()
        bmesh.ops.create_cube(bm_sw, size=1.0, matrix=Matrix.Translation((0, 0, 7.25)) @ Matrix.Diagonal((6.0, 68.0, 14.5, 1.0)))
        lib.add_merlons_to_bm(bm_sw, (-2.6, -34.0), (-2.6, 34.0), 14.5)
        lib.add_merlons_to_bm(bm_sw, (2.6, -34.0), (2.6, 34.0), 14.5)
        lib.finalize("Z15_BarbicanSideWall", bm_sw, (x15 + sx, y15 + 2.0, 2.0), mats["qin_ashlar"], c4)
    for sx in (-37.0, 37.0):
        for sy in (-32.0, 26.0):
            lib.add_qin_flat_tower("Z15_CornerBastion", x15 + sx, y15 + sy, 2.0, 11.0, 11.0, 17.5, mats, c4)
            banners.append((x15 + sx, y15 + sy, 20.5))
    lib.add_box("Z15_CrossNS", x15 - 1.5, x15 + 1.5, y15 - 26, y15 + 32, 2.08, 2.24, mats["bronze_patina"], c4, 0.02)
    lib.add_box("Z15_CrossEW", x15 - 28, x15 + 28, y15 - 1.5, y15 + 1.5, 2.08, 2.24, mats["bronze_patina"], c4, 0.02)
    for bx in (-22.0, 22.0):
        for by in (-18.0, 18.0):
            lib.add_beacon_fire_node(f"Z15_Br_{int(bx)}_{int(by)}", x15 + bx, y15 + by, 2.2, 0.72, 24000, mats, c4, light_col)

    # Z17 函谷巨石雄关与主更鼓重台 (严格对齐 P04 & Z17 概念图：双层阶梯收分重台 + 开放式石柱门楼框 + 对称小阙!)
    x17, y17 = lib.canyon_axis_x(380.0), 380.0
    lib.add_semicircular_arch_gatewall("Z17_MainFortressBase", x17, y17, 2.0, 82.0, 24.0, 22.0, 14.0, 7.5, mats, c4)
    lib.add_box("Z17_GiantBronzeGate", x17 - 7.0, x17 + 7.0, y17 - 1.5, y17 + 1.5, 2.2, 16.0, mats["bronze_dark"], c4, 0.05)
    # Tier 1 stepped stone plinth
    lib.add_qin_flat_tower("Z17_GrandDrumPlinth1", x17, y17, 24.0, 42.0, 22.0, 8.5, mats, c4)
    # Tier 2 stepped stone plinth
    lib.add_qin_flat_tower("Z17_GrandDrumPlinth2", x17, y17, 32.5, 26.0, 16.0, 5.5, mats, c4)
    # Open monumental Qin stone portal frame holding the colossal war drum (exact Z17 silhouette!)
    for px in (-6.0, 6.0):
        lib.add_box("Z17_DrumPortalPier", x17 + px - 1.2, x17 + px + 1.2, y17 - 1.5, y17 + 1.5, 38.0, 48.0, mats["qin_ashlar"], c4, 0.06)
    lib.add_box("Z17_DrumPortalLintel1", x17 - 9.0, x17 + 9.0, y17 - 2.0, y17 + 2.0, 46.5, 48.5, mats["qin_brick"], c4, 0.08)
    lib.add_box("Z17_DrumPortalLintel2", x17 - 7.0, x17 + 7.0, y17 - 1.6, y17 + 1.6, 48.5, 49.8, mats["qin_ashlar"], c4, 0.06)
    bm_dr = bmesh.new()
    bmesh.ops.create_cone(bm_dr, cap_ends=True, segments=32, radius1=3.2, radius2=3.2, depth=2.6)
    lib.finalize("Z17_GrandWarDrum", bm_dr, (x17, y17, 42.5), mats["drum_skin"], c4, smooth=True, rot=(math.pi * 0.5, 0, 0))
    # Flanking symmetrical flat-topped Que towers
    lib.add_qin_flat_tower("Z17_FlankQueW", x17 - 32.0, y17, 16.0, 13.0, 15.0, 17.0, mats, c4)
    lib.add_qin_flat_tower("Z17_FlankQueE", x17 + 32.0, y17, 16.0, 13.0, 15.0, 17.0, mats, c4)
    banners += [(x17 - 14, y17 - 6, 38.5), (x17 + 14, y17 - 6, 38.5), (x17 - 32, y17, 34.0), (x17 + 32, y17, 34.0)]
    lib.add_beacon_fire_node("Z17_DrumBrazierW", x17 - 10.5, y17 - 6.5, 38.5, 0.78, 34000, mats, c4, light_col)
    lib.add_beacon_fire_node("Z17_DrumBrazierE", x17 + 10.5, y17 - 6.5, 38.5, 0.78, 34000, mats, c4, light_col)

    # ==================== P05: 东脊盘山秦长城、巨型大拱跨谷桥与 +74m 最高主烽燧 (Z19-Z23) ====================
    c5 = make_collection("P05_EastRidgeBeacon_Z19_Z23", root_col)
    wall_pts = [(56, 200), (66, 245), (72, 290), (82, 335), (96, 375), (120, 400), (142, 415)]
    for i in range(len(wall_pts) - 1):
        wx0, wy0 = wall_pts[i]
        wx1, wy1 = wall_pts[i + 1]
        wz0, wz1 = lib.canyon_height(wx0, wy0), lib.canyon_height(wx1, wy1)
        seg = Vector((wx1 - wx0, wy1 - wy0, wz1 - wz0))
        L = seg.length
        ang_z = math.atan2(seg.y, seg.x) - math.pi * 0.5
        mid = Vector(((wx0 + wx1) * 0.5, (wy0 + wy1) * 0.5, (wz0 + wz1) * 0.5 + 3.5))
        bm_w = bmesh.new()
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Diagonal((5.5, L + 2.0, 12.0, 1.0)))
        lib.add_merlons_to_bm(bm_w, (-2.3, -L * 0.5), (-2.3, L * 0.5), 6.0)
        lib.add_merlons_to_bm(bm_w, (2.3, -L * 0.5), (2.3, L * 0.5), 6.0)
        lib.finalize("Z20_QinGreatWallSeg", bm_w, mid, mats["qin_ashlar"], c5, rot=(0, 0, ang_z))
        lib.add_qin_flat_tower(f"Z20_WallBastion_{i}", wx0, wy0, wz0 - 1.5, 11.5, 11.5, 13.0, mats, c5)
        banners.append((wx0, wy0, wz0 + 12.2))

    # Z21 升级：宏伟巨型承重单大拱 + 双翼重石桥 (100% 对齐 P05 & Z21!)
    add_monumental_cross_valley_arch_bridge("Z21_MonumentalCrossValleyArchBridge", (-80.0, 388.0, 50.0), (98.0, 385.0, 52.0), 6.0, mats, c5)
    for bx in (-42, -16, 16, 42):
        banners.append((bx, 386.5, 54.0))

    # Z22 东脊狼烟柴草囤台 (+52m)
    lib.add_qin_flat_tower("Z22_FuelTerrace", 106, 385, 45.0, 20.0, 18.0, 9.0, mats, c5)
    lib.add_beacon_fire_node("Z22_Torch", 102, 380, 55.2, 0.85, 26000, mats, c5, light_col)

    # Z23 东山巅最高主烽燧台 (+62m 山巅 -> +76m 狼烟巨炉!)
    lib.add_qin_flat_tower("Z23_MainBeaconBase", 142, 415, 54.0, 26.0, 26.0, 12.0, mats, c5)
    lib.add_qin_flat_tower("Z23_MainBeaconUpper", 142, 415, 66.0, 16.0, 16.0, 9.5, mats, c5)
    lib.add_beacon_fire_node("Z23_SUMMIT_WOLFSMOKE_FURNACE", 142, 415, 76.8, 2.2, 180000, mats, c5, light_col)
    banners += [(134, 408, 76.0), (150, 422, 76.0)]

    # ==================== P06: 关北望秦大阙与关外秦川 (Z24-Z25) ====================
    c6 = make_collection("P06_NorthExit_Z24_Z25", root_col)
    x24, y24 = lib.canyon_axis_x(438.0), 438.0
    lib.add_semicircular_arch_gatewall("Z24_NorthExitGate", x24, y24, 9.0, 62.0, 10.0, 15.0, 12.0, 5.5, mats, c6)
    lib.add_qin_flat_tower("Z24_NorthQueW", x24 - 22, y24, 9.0, 12.0, 12.0, 21.0, mats, c6)
    lib.add_qin_flat_tower("Z24_NorthQueE", x24 + 22, y24, 9.0, 12.0, 12.0, 21.0, mats, c6)
    lib.add_qin_flat_tower("Z25_FarOuterBeacon", x24 + 48, 488, 16.0, 11.0, 11.0, 13.0, mats, c6)
    lib.add_beacon_fire_node("Z25_FarBeaconFire", x24 + 48, 488, 30.2, 1.1, 38000, mats, c6, light_col)

    # ==================== P07: 东绝壁 170m 快撤悬栈 (Z26-Z28) ====================
    c7 = make_collection("P07_ExtractionShortcuts_Z26_Z28", root_col)
    add_cliff_plankway("Z27_East170mEscapePlank", [
        (44, 355, 22.0), (54, 305, 20.0), (52, 250, 18.0), (46, 195, 15.5), (36, 145, 12.0)
    ], 4.2, mats, c7)

    add_banner_array(banners, mats, root_col)


def setup_camera_and_render(scene, name, loc, target, lens, out_jpg):
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam_d.clip_start = 0.5
    cam_d.clip_end = 2500.0
    cam_o = bpy.data.objects.new(name, cam_d)
    cam_o.location = loc
    cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    scene.render.filepath = out_jpg
    bpy.ops.render.render(write_still=True)


def main():
    lib.ensure_dir(lib.OUT_ROOT)
    render_dir = lib.ensure_dir(os.path.join(lib.OUT_ROOT, "00_Master_Overview_v03_SheerCanyon"))

    clear_scene()
    scene = bpy.context.scene
    lib.setup_cycles_optix(scene, width=1280, height=720, samples=128)
    lib.setup_canyon_twilight_world(scene, fog_density=0.00055)

    mats = lib.build_m04_materials()
    terrain_col = make_collection("00_v03_SheerCanyonTerrain")
    zones_col = make_collection("01_All_7_Zones_28_Landmarks")
    light_col = make_collection("02_Master_Lights")

    build_sheer_canyon_and_water(mats, terrain_col)
    build_all_7_zones_v03(mats, zones_col, light_col)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(lib.OUT_ROOT, "M04_Master_Epic_SheerCanyon_v03.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[M04 v03] Saved sheer canyon master assembly: {blend_path}")

    setup_camera_and_render(
        scene, "Cam_01_v03_SheerBirdEye",
        loc=(-54.0, -125.0, 128.0), target=(14.0, 265.0, 24.0), lens=26.0,
        out_jpg=os.path.join(render_dir, "01_v03_SheerCanyon_BirdEye.jpg")
    )
    x01 = lib.canyon_axis_x(-12.0)
    setup_camera_and_render(
        scene, "Cam_02_v03_HumanEyeSouthCamp",
        loc=(x01 - 2.0, -2.0, 12.0), target=(10.0, 245.0, 22.0), lens=26.0,
        out_jpg=os.path.join(render_dir, "02_v03_HumanEye_SouthCamp.jpg")
    )
    x05 = lib.canyon_axis_x(195.0)
    setup_camera_and_render(
        scene, "Cam_03_v03_TwinQueToMainPass",
        loc=(x05 - 2.0, 168.0, 3.2), target=(-10.0, 380.0, 34.0), lens=24.0,
        out_jpg=os.path.join(render_dir, "03_v03_TwinQue_To_MainPass.jpg")
    )
    setup_camera_and_render(
        scene, "Cam_04_v03_EastRidgeArchBridge",
        loc=(158.0, 325.0, 82.0), target=(-24.0, 385.0, 38.0), lens=26.0,
        out_jpg=os.path.join(render_dir, "04_v03_EastRidge_ArchBridge_Overlook.jpg")
    )
    print("[M04 v03] All 4 sheer canyon verification renders finished!")


if __name__ == "__main__":
    main()
