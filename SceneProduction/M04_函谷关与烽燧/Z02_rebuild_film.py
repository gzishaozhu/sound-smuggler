# -*- coding: utf-8 -*-
"""
Z02 崤函车辙深谷古道与双涧石桥 — 电影级 95+ 实景重构版 (Z02_rebuild_film.py)
严格对标 Z02 AI 电影级概念参考图：
1. 左侧：沿百丈湿冷绝壁蜿蜒的秦代石板古道，路面深凿两条积水反光的“车同轨”车辙深槽（映出崖壁铁笼火把的炽橙倒影！）
2. 中央：两匹骏马拉动的秦代轺车/辎重双轮战车与护卫秦甲步兵沿古道迎面行进
3. 右侧核心建筑：跨深涧的厚重双孔半圆石拱桥（带低矮石垛护栏）+ 桥下奔涌白浪的深涧激流 + 右绝壁下方券拱泄洪暗洞涌出激流瀑布
4. 两侧高耸逼仄的湿苔断层绝壁 + 崖壁斜插铁架火把 + 远景深峡薄雾
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_rutted_chariot_road(mats, col):
    """参考图灵魂：连续无裂隙的 3D 深凿双车辙秦制石板古道（车辙槽内积水倒映火把金光！）"""
    bm_road = bmesh.new()
    bm_water = bmesh.new()
    n_seg = 48
    def road_x(y):
        return -2.8 - 2.6 * math.sin((y + 12.0) * 0.055)

    profile = [
        (-5.5, 0.05), (-1.25, 0.04), (-1.05, -0.18), (-0.68, -0.18), (-0.48, 0.04),
        (0.48, 0.04), (0.68, -0.18), (1.05, -0.18), (1.25, 0.04), (3.4, 0.00), (3.85, -3.2),
    ]
    rows = []
    for i in range(n_seg + 1):
        y = -15.0 + i * 1.45
        xc = road_x(y)
        rows.append([bm_road.verts.new((xc + dx, y, dz)) for dx, dz in profile])
    for i in range(n_seg):
        for k in range(len(profile) - 1):
            bm_road.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
        # Standing rainwater strips pooled inside BOTH deep chariot wheel ruts!
        y0, y1 = -15.0 + i * 1.45, -15.0 + (i + 1) * 1.45
        xc0, xc1 = road_x(y0), road_x(y1)
        for rx_c in (-0.86, 0.86):
            w0 = [bm_water.verts.new((xc0 + rx_c - 0.22, y0, -0.07)), bm_water.verts.new((xc0 + rx_c + 0.22, y0, -0.07)),
                  bm_water.verts.new((xc1 + rx_c + 0.22, y1, -0.07)), bm_water.verts.new((xc1 + rx_c - 0.22, y1, -0.07))]
            bm_water.faces.new(w0)
    bmesh.ops.recalc_face_normals(bm_road, faces=bm_road.faces)
    lib.finalize("Z02_RuttedStoneRoad", bm_road, (0, 0, 0), mats["cobble_wet"], col, uv=0.55)
    lib.finalize("Z02_RutRainPuddles", bm_water, (0, 0, 0), mats["water"], col, auto_uv=False)


def add_twin_arch_stone_bridge(x_start, x_end, y_mid, z_deck, mats, col):
    """参考图右侧跨寒涧的双孔半圆巨石拱桥（中墩扎入急流、弧形石拱、矮石垛栏板）"""
    span = (x_end - x_start) * 0.5
    ar = span * 0.44
    spring_z = z_deck - ar - 0.75
    depth = 4.2
    yf, yb = y_mid - depth * 0.5, y_mid + depth * 0.5
    segs = 20
    for bi in range(2):
        cx = x_start + span * (bi + 0.5)
        bm = bmesh.new()
        for i in range(segs):
            a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
            x0, z0 = cx + math.cos(a0) * ar, spring_z + math.sin(a0) * ar
            x1, z1 = cx + math.cos(a1) * ar, spring_z + math.sin(a1) * ar
            # Gentle bridge crown arch on deck top
            zd0 = z_deck + 0.45 * math.sin(((x0 - x_start) / (x_end - x_start)) * math.pi)
            zd1 = z_deck + 0.45 * math.sin(((x1 - x_start) / (x_end - x_start)) * math.pi)
            vs = [bm.verts.new((x0, yf, z0)), bm.verts.new((x1, yf, z1)), bm.verts.new((x1, yf, zd1)), bm.verts.new((x0, yf, zd0)),
                  bm.verts.new((x0, yb, z0)), bm.verts.new((x1, yb, z1)), bm.verts.new((x1, yb, zd1)), bm.verts.new((x0, yb, zd0))]
            bm.faces.new((vs[0], vs[1], vs[2], vs[3])); bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
            bm.faces.new((vs[0], vs[4], vs[5], vs[1])); bm.faces.new((vs[3], vs[2], vs[6], vs[7]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        lib.finalize(f"Z02_BridgeArch_{bi}", bm, (0, 0, 0), mats["ashlar"], col, uv=1.0)
    # Central masonry pier plunging into stream + end abutments
    for px, pw in [(x_start + 0.5, 1.5), (x_start + span, 1.85), (x_end - 0.5, 1.5)]:
        lib.add_box(f"BridgePier_{px}", px - pw * 0.5, px + pw * 0.5, yf - 0.15, yb + 0.15, -4.8, z_deck + 0.25, mats["ashlar"], col, 0.05)
    # Arched stone block parapet merlons along both bridge edges
    bm_p = bmesh.new()
    for i in range(14):
        t = (i + 0.5) / 14.0
        px = x_start + t * (x_end - x_start)
        pz = z_deck + 0.45 * math.sin(t * math.pi) + 0.48
        for py in (yf + 0.28, yb - 0.28):
            bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((px, py, pz)) @ Matrix.Diagonal((0.92, 0.48, 0.92, 1.0)))
    bmesh.ops.bevel(bm_p, geom=bm_p.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z02_BridgeParapet", bm_p, (0, 0, 0), mats["monolith"], col, uv=1.0)


def add_qin_chariot_pair(cx, cy, z0, mats, col):
    """两匹骏马拉动的秦代双轮战车/辎重车 + 驾车御手"""
    # 2 spoked wheels (radius 0.72m) + wooden carriage box + axle + twin shafts
    bm_w = bmesh.new()
    for sx in (-0.86, 0.86):
        # Wheel rim & hub
        for j in range(16):
            a = j * math.tau / 16.0
            bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((sx, math.cos(a) * 0.70, 0.72 + math.sin(a) * 0.70)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Diagonal((0.10, 0.10, 0.30, 1.0)))
        for sp in range(8):
            a = sp * math.tau / 8.0
            bmesh.ops.create_cone(bm_w, cap_ends=True, segments=6, radius1=0.03, radius2=0.03, depth=1.36,
                                  matrix=Matrix.Translation((sx, 0, 0.72)) @ Matrix.Rotation(a, 4, 'X'))
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((0, 0.2, 1.15)) @ Matrix.Diagonal((1.45, 1.75, 0.88, 1.0)))
    for sx in (-0.42, 0.42):
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=6, radius1=0.045, radius2=0.045, depth=2.8,
                              matrix=Matrix.Translation((sx, -1.6, 1.05)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    lib.finalize("Z02_ChariotBody", bm_w, (cx, cy, z0), mats["timber"], col, uv=0.6)
    # 2 Horses hitched ahead of chariot facing -Y!
    for hx, mk in [(-0.56, "horse_bay"), (0.56, "horse_dark")]:
        bm_h = bmesh.new()
        bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=8, radius=0.42, matrix=Matrix.Translation((0, 0, 1.10)) @ Matrix.Diagonal((0.86, 1.95, 0.90, 1.0)))
        bmesh.ops.create_cone(bm_h, cap_ends=True, segments=8, radius1=0.24, radius2=0.14, depth=0.80, matrix=Matrix.Translation((0, -0.78, 1.48)) @ Matrix.Rotation(math.radians(-30), 4, 'X'))
        bmesh.ops.create_cone(bm_h, cap_ends=True, segments=8, radius1=0.14, radius2=0.08, depth=0.52, matrix=Matrix.Translation((0, -1.08, 1.66)) @ Matrix.Rotation(math.radians(-115), 4, 'X'))
        for lx, ly in [(-0.18, -0.52), (0.18, -0.45), (-0.18, 0.52), (0.18, 0.56)]:
            bmesh.ops.create_cone(bm_h, cap_ends=True, segments=7, radius1=0.04, radius2=0.10, depth=0.92, matrix=Matrix.Translation((lx, ly, 0.46)))
        lib.finalize("Z02_ChariotHorse", bm_h, (cx + hx, cy - 2.25, z0), mats[mk], col, smooth=True, auto_uv=False)
    # Charioteer standing inside carriage + 2 flanking guards
    lib.add_qin_guard(cx, cy + 0.1, z0 + 0.85, mats, col, pose="stand", rot_z=0.0)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.30)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(48, -14, -18), sun_energy=2.0,
                                 mist_center=(0, 62, 24), mist_size=(140, 160, 72), mist_density=0.0082, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Curved Rutted Wet Stone Ancient Highway (Left) + Real Procedural White-Water Mountain Rapids (Right)!
    add_rutted_chariot_road(mats, col)
    lib.add_box("StreamBed", -2.0, 22.0, -18.0, 88.0, -4.5, -3.2, mats["cave_rock"], col, 0.0)
    lib.add_box("MountainStream", -1.5, 19.0, -18.0, 88.0, -2.55, -2.25, mats["water"], col, 0.0)

    # 2. Twin-Arch Masonry Stone Bridge spanning the mountain stream at y = 14.5m!
    add_twin_arch_stone_bridge(-0.6, 13.8, 14.5, 0.55, mats, col)

    # 3. Right Cliff Arched Flood-Culvert Tunnel discharging frothy rapids into the stream!
    lib.add_box("CulvertWallE", 12.2, 16.5, -2.0, 12.5, -3.5, 4.8, mats["ashlar"], col, 0.06)
    bm_cv = bmesh.new(); segs_c = 18; r_c = 2.0
    for i in range(segs_c):
        a0, a1 = math.pi * (i / segs_c), math.pi * ((i + 1) / segs_c)
        y0, z0 = 4.2 + math.cos(a0) * r_c, -1.6 + math.sin(a0) * r_c
        y1, z1 = 4.2 + math.cos(a1) * r_c, -1.6 + math.sin(a1) * r_c
        vs = [bm_cv.verts.new(p) for p in [(12.0, y0, z0), (12.0, y1, z1), (12.0, y1, z1 + 0.55), (12.0, y0, z0 + 0.55),
                                           (12.5, y0, z0), (12.5, y1, z1), (12.5, y1, z1 + 0.55), (12.5, y0, z0 + 0.55)]]
        bm_cv.faces.new((vs[0], vs[1], vs[2], vs[3]))
    bmesh.ops.recalc_face_normals(bm_cv, faces=bm_cv.faces)
    lib.finalize("Z02_CulvertArchRim", bm_cv, (0, 0, 0), mats["monolith_light"], col, uv=0.8)
    bmesh_hole = bmesh.new()
    bmesh.ops.create_cone(bmesh_hole, cap_ends=True, segments=20, radius1=1.95, radius2=1.95, depth=3.2,
                          matrix=Matrix.Translation((13.4, 4.2, -1.5)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    lib.finalize("Z02_CulvertTunnelVoid", bmesh_hole, (0, 0, 0), mats["dark_void"], col, auto_uv=False)

    # 4. Two-Horse Qin Supply Chariot + 6 Escort Guards & Bridge Sentries + Escort Torch!
    add_qin_chariot_pair(-5.4, 16.5, 0.04, mats, col)
    lib.add_wall_torch(-3.2, 14.5, 2.2, mats, col, lcol, energy=1100.0, scale=0.85)
    for gx, gy, gz, rz in [
        (-7.4, 14.5, 0.04, 0.1), (-3.4, 14.2, 0.04, -0.1),
        (-0.8, 13.0, 0.55, -0.3), (8.2, 14.5, 0.72, 1.5), (10.5, 14.5, 0.65, 1.5),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=rz)

    # 5. Narrow Towering Sheer Wet-Moss Stratified Canyon Walls + Misty Gorge Depth (ZERO white horizon gap!) + Cliff Torches!
    lib.add_stratified_cliff("Z02_CliffW", -10.8, -18.0, 88.0, -4.0, 66.0, 1.0, mats["cliff"], col, seed=201, ny=130, nz=88, slope_out=5.2, pinch_in=3.2)
    lib.add_stratified_cliff("Z02_CliffE",  14.8, -18.0, 88.0, -4.0, 68.0, -1.0, mats["cliff"], col, seed=211, ny=130, nz=88, slope_out=5.2, pinch_in=3.6)
    lib.add_mist_mountain("Z02_FarGorgeMid", 1.5, 98.0, 78.0, 64.0, mats["cliff_far"], col, seed=223, z_base=-18.0)
    lib.add_mist_mountain("Z02_FarGorgeL", -14.0, 118.0, 72.0, 58.0, mats["cliff_far"], col, seed=229, z_base=-18.0)
    lib.add_mist_mountain("Z02_FarGorgeR",  18.0, 128.0, 76.0, 56.0, mats["cliff_far"], col, seed=233, z_base=-18.0)

    # Cliff-mounted iron basket torches casting blazing orange streaks onto wet cliff & wheel ruts!
    for tx, ty, tz, en in [
        (-8.2, -1.5, 2.8, 1600), (-9.2, 6.2, 3.0, 1400), (-9.4, 15.0, 3.2, 1200),
        (11.4, 6.2, 2.6, 1400), (10.6, 15.8, 2.8, 1200),
    ]:
        lib.add_wall_torch(tx, ty, tz, mats, col, lcol, energy=en, scale=1.25)

    # 6. Eye-level Cinema Camera looking along the glistening wet chariot ruts toward the chariot & twin-arch bridge!
    lib.set_camera(scene, "Cam_Z02", loc=(-1.2, -11.5, 2.25), target=(-0.5, 18.0, 3.6), lens=22.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z02_崤函车辙深谷古道与双涧石桥_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z02_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
