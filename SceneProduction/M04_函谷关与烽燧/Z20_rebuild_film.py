# -*- coding: utf-8 -*-
"""
Z20 东城垣盘山屯兵障城与配重闸井 — 电影级 95+ 实景重构版 (Z20_rebuild_film.py)
严格对标 Z20 AI 电影级概念参考图：
1. 沿险峻云雾山脊蛇形攀升的秦制巨石盘山障城城垣（前景低段垛口走道 + 中景拾级而上的陡峭石阶城墙 + 远景高攀入云的S形蜿蜒城墙）
2. 中景右侧方形巨石障城高台核心机关——『配重闸井』：深邃方形井口之上架设重木与双大青铜齿轮绞盘龙门架，双铁链吊挂一块巨型方凿配重巨石！
3. 沿城墙与配重高台熊熊燃烧的壁火把、四角火盆、迎风黑红秦字战旗与巡防持戟/操机秦甲卫士
4. 左侧万丈云海深谷绝壁与右侧耸峙云雾危崖，构图张力与立体高差直抵 3A 电影级！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_rampart_segment(p1, p2, width, wall_depth, mats, col, steps=False):
    """构建一段沿山脊任意坡度延伸的双侧垛口秦制巨石城墙（可选阶梯路面）"""
    v1 = Vector(p1); v2 = Vector(p2)
    dv = v2 - v1; horiz = math.hypot(dv.x, dv.y)
    ang_z = math.atan2(dv.y, dv.x)
    n_seg = max(8, int(horiz / 1.4))
    bm_w = bmesh.new(); bm_p = bmesh.new()
    hw = width * 0.5
    perp = Vector((-dv.y, dv.x, 0)).normalized()
    for i in range(n_seg):
        t0 = i / n_seg; t1 = (i + 1) / n_seg; tm = (t0 + t1) * 0.5
        c = v1.lerp(v2, tm)
        seg_l = horiz / n_seg + 0.14
        dz = abs(v2.z - v1.z) / n_seg
        # Deep solid stone wall body plunging into the mountain ridge
        m_body = Matrix.Translation((c.x, c.y, c.z - wall_depth * 0.5)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((seg_l, width, wall_depth, 1.0))
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=m_body)
        # Dual crenellated stone parapets on BOTH sides of rampart!
        for side in (-1, 1):
            pc = c + perp * (side * (hw - 0.32))
            m_base = Matrix.Translation((pc.x, pc.y, c.z + 0.36)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((seg_l, 0.62, 0.72, 1.0))
            bmesh.ops.create_cube(bm_p, size=1.0, matrix=m_base)
            if i % 2 == 0:
                m_mer = Matrix.Translation((pc.x, pc.y, c.z + 0.98)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((seg_l * 0.68, 0.62, 0.58, 1.0))
                bmesh.ops.create_cube(bm_p, size=1.0, matrix=m_mer)
        if steps:
            for k in range(3):
                tk = t0 + (t1 - t0) * (k + 0.5) / 3.0
                cs = v1.lerp(v2, tk)
                m_st = Matrix.Translation((cs.x, cs.y, cs.z + 0.04)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((seg_l / 3.0 + 0.05, width - 1.25, 0.24, 1.0))
                bmesh.ops.create_cube(bm_p, size=1.0, matrix=m_st)
    lib.finalize("Z20_RampartBody", bm_w, (0, 0, 0), mats["ashlar"], col, uv=0.85)
    bmesh.ops.bevel(bm_p, geom=bm_p.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z20_RampartParapet", bm_p, (0, 0, 0), mats["monolith"], col, uv=0.95)


def add_counterweight_gantry(cx, cy, z0, mats, col):
    """参考图核心奇观：横跨深井的重木青铜双齿轮配重绞架 + 双铁链悬吊巨型方凿配重巨石！"""
    # Timber A-frame towers on left & right of shaft (y_span = 5.4m)
    bm_t = bmesh.new()
    for sx in (-2.4, 2.4):
        bmesh.ops.create_cube(bm_t, size=1.0, matrix=Matrix.Translation((sx, 0, 2.55)) @ Matrix.Diagonal((0.46, 0.46, 5.1, 1.0)))
        for sy in (-1.2, 1.2):
            p0 = Vector((sx, sy * 1.15, 0.0)); p1 = Vector((sx, 0, 4.4))
            seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cube(bm_t, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.30, 0.30, seg.length, 1.0)))
        bmesh.ops.create_cube(bm_t, size=1.0, matrix=Matrix.Translation((sx, 0, 0.14)) @ Matrix.Diagonal((0.68, 3.2, 0.28, 1.0)))
    # Horizontal timber axle drum
    bmesh.ops.create_cone(bm_t, cap_ends=True, segments=20, radius1=0.46, radius2=0.46, depth=5.8,
                          matrix=Matrix.Translation((0, 0, 4.45)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    lib.finalize("Z20_GantryTimber", bm_t, (cx, cy, z0), mats["timber"], col, uv=0.6)

    # Twin giant cast-bronze spoked gears + crank handle + heavy iron suspension chains!
    bm_g = bmesh.new()
    for sx in (-1.95, 1.95):
        rm = Matrix.Translation((sx, 0, 4.45)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y')
        bmesh.ops.create_cone(bm_g, cap_ends=True, segments=28, radius1=1.18, radius2=1.18, depth=0.22, matrix=rm)
        for t in range(24):
            a = t * math.tau / 24.0
            bmesh.ops.create_cube(bm_g, size=1.0, matrix=rm @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((1.24, 0, 0)) @ Matrix.Diagonal((0.18, 0.12, 0.20, 1.0)))
    # Twin iron chains wrapped around drum descending to the giant counterweight stone!
    for sx in (-0.65, 0.65):
        for k in range(12):
            bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((sx, 0, 2.25 + k * 0.19)) @ Matrix.Rotation((k % 2) * 1.57, 4, 'Z') @ Matrix.Diagonal((0.16, 0.08, 0.22, 1.0)))
    lib.finalize("Z20_GantryBronze", bm_g, (cx, cy, z0), mats["bronze"], col, uv=0.5, smooth=True)

    # Colossal carved cubic stone counterweight suspended menacingly above the dark square shaft!
    lib.add_box("CounterweightStone", cx - 1.15, cx + 1.15, cy - 1.05, cy + 1.05, z0 + 0.35, z0 + 2.35, mats["monolith_light"], col, 0.06)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(42, -22, -26), sun_energy=2.4,
                                 mist_center=(-14, 58, -14), mist_size=(250, 250, 110), mist_density=0.0078, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Foreground Ascending Rampart Walk -> Stepped Ascent -> Mid-Right Square Counterweight Bastion -> Winding Mountain Wall!
    # Segment 1: Foreground-left approach rampart climbing toward bottom-center!
    add_rampart_segment((-10.0, -9.0, 0.0), (1.0, 3.0, 0.8), width=4.8, wall_depth=22.0, mats=mats, col=col, steps=False)
    # Segment 2: Broad ascending stone stairway climbing onto the Counterweight Bastion (z = 0.8 -> 4.6m)
    add_rampart_segment((0.5, 2.5, 0.8), (5.5, 11.5, 4.6), width=5.2, wall_depth=24.0, mats=mats, col=col, steps=True)

    # Mid-Right Square Counterweight Bastion Platform (x = 2.0..14.8, y = 10.5..21.5, z = 4.6m) WITH Open Dark Counterweight Shaft!
    lib.add_box("BastionS", 2.0, 14.8, 10.5, 14.2, -24.0, 4.6, mats["ashlar"], col, 0.06)
    lib.add_box("BastionN", 2.0, 14.8, 17.8, 21.5, -24.0, 4.6, mats["ashlar"], col, 0.06)
    lib.add_box("BastionW", 2.0, 6.2, 14.2, 17.8, -24.0, 4.6, mats["ashlar"], col, 0.06)
    lib.add_box("BastionE", 10.6, 14.8, 14.2, 17.8, -24.0, 4.6, mats["ashlar"], col, 0.06)
    lib.add_box("ShaftDarkBottom", 6.0, 10.8, 14.0, 18.0, -18.0, -15.0, mats["dark_void"], col, 0.0)
    lib.add_parapet_ring("BastionParapet", 2.0, 14.8, 10.5, 21.5, 4.6, mats["monolith"], col, merlon_step=1.85)
    add_counterweight_gantry(8.4, 16.0, 4.6, mats, col)

    # Segment 3 & 4 & 5: Dramatic S-Curving Stepped Great-Wall-style Ridge Rampart snaking left-upward then curving right into the distant peaks!
    add_rampart_segment((3.2, 18.5, 4.8), (-4.5, 26.5, 7.2), width=4.4, wall_depth=22.0, mats=mats, col=col, steps=True)
    add_rampart_segment((-4.5, 26.5, 7.2), (-10.5, 42.0, 15.8), width=4.4, wall_depth=24.0, mats=mats, col=col, steps=True)
    add_rampart_segment((-10.5, 42.0, 15.8), (-1.5, 62.0, 21.0), width=4.2, wall_depth=24.0, mats=mats, col=col, steps=False)
    add_rampart_segment((-1.5, 62.0, 21.0), (14.5, 88.0, 32.0), width=4.0, wall_depth=26.0, mats=mats, col=col, steps=True)

    # 2. Jagged Craggy Limestone Mountain Spine Rock (sharp terraced cliffs + gnarled cliffside pines — NO smooth green sine mounds!)
    bm_sp = bmesh.new(); nx, ny = 84, 84; sg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -20.0 + ty * 150.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -72.0 + tx * 160.0
            cx_r = -4.0 * math.sin(y * 0.055) + 0.12 * y
            z_ridge = -4.5 + max(0.0, y + 6.0) * 0.34
            dx = x - cx_r
            if dx < 0:
                z = z_ridge - (abs(dx) / 14.0) ** 1.32 * 24.0
            else:
                z = z_ridge - min(18.0, abs(dx) * 0.65) + max(0.0, (dx - 24.0) * 1.15)
            # Sharp ridged rock crags + horizontal strata steps!
            r1 = 3.8 * (1.0 - abs(math.sin(x * 0.18 + y * 0.15)))
            r2 = 1.8 * (1.0 - abs(math.sin(x * 0.42 - y * 0.36)))
            strata = 0.85 * math.sin(z * 0.85)
            row.append(bm_sp.verts.new((x, y, z + r1 + r2 + strata)))
        sg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_sp.faces.new((sg[iy][ix], sg[iy][ix + 1], sg[iy + 1][ix + 1], sg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_sp, faces=bm_sp.faces)
    lib.finalize("Z20_MountainSpine", bm_sp, (0, 0, 0), mats["cliff"], col, uv=0.14, smooth=True)
    for px, py, pz, psc in [(-14.0, 6.0, -5.0, 1.5), (-18.0, 20.0, -2.0, 1.8), (18.0, 26.0, 2.5, 1.6), (8.0, 48.0, 12.0, 1.9)]:
        lib.add_cliff_pine(px, py, pz, psc, mats, col, seed=int(abs(px) * 13))

    # Distant misty mountain ranges closing left valley & bottom-left abyss cleanly!
    lib.add_box("ValleyAbyssFloor", -180.0, 180.0, -40.0, 260.0, -56.0, -52.0, mats["cliff_far"], col, 0.0)
    lib.add_mist_mountain("Z20_LeftPeak1", -52.0, 88.0, 115.0, 74.0, mats["cliff_far"], col, seed=201, z_base=-48.0)
    lib.add_mist_mountain("Z20_LeftPeak2", -68.0, 148.0, 145.0, 86.0, mats["cliff_far"], col, seed=207, z_base=-48.0)
    lib.add_mist_mountain("Z20_FarPeakR", 34.0, 155.0, 130.0, 108.0, mats["cliff"], col, seed=213, z_base=-22.0)

    # 3. Warm Wall Torches, Corner Bastion Braziers, Fluttering Qin Banners & Patrolling Garrison Soldiers!
    for bx, by, bz in [(3.6, 15.2, 4.6), (11.6, 13.0, 4.6), (11.2, 19.2, 4.6)]:
        lib.add_ding_brazier(bx, by, bz, mats, col, lcol, scale=0.68, energy=2200.0, sparks=True, plinth=False)
    for tx, ty, tz in [(-4.8, -3.5, 1.3), (-0.4, 1.8, 1.6), (13.4, 15.6, 5.8), (-6.8, 32.0, 11.2), (-9.6, 44.0, 17.5), (1.0, 62.0, 22.5)]:
        lib.add_wall_torch(tx, ty, tz, mats, col, lcol, energy=1100.0, scale=0.95)

    for fx, fy, fz, h in [(-8.0, -5.2, 0.2, 4.6), (2.6, 18.8, 5.4, 5.4), (14.4, 15.4, 5.4, 5.4), (-11.2, 43.0, 17.0, 6.2), (-5.2, 54.0, 19.5, 6.0)]:
        lib.add_qin_banner(fx, fy, fz, h, mats, col, dir_sign=1.0, tilt_x=0.05, mat_key="banner")

    for gx, gy, gz, pose, rz in [
        (-7.4, -5.6, 0.2, "halberd", -15), (-3.8, -2.0, 0.5, "halberd", -35),
        (-1.2, 0.2, 0.7, "stand", 35), (0.0, 0.5, 0.7, "halberd", -45),
        (4.8, 9.2, 3.6, "halberd", 160), (4.5, 13.6, 4.6, "halberd", -25),
        (5.5, 17.2, 4.6, "stand", 80), (11.8, 15.6, 4.6, "stand", -95), (13.2, 16.5, 4.6, "halberd", -120),
        (-8.6, 39.5, 14.8, "halberd", -20), (-9.5, 43.5, 16.2, "halberd", 15),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose=pose, rot_z=math.radians(rz))

    # 4. Concept-Matched Elevated Diagonal Ridge Camera tracing S-Curving Wall & Counterweight Shaft!
    lib.set_camera(scene, "Cam_Z20", loc=(-6.5, -13.5, 12.2), target=(4.2, 22.0, 5.2), lens=24.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z20_东城垣盘山屯兵障城与配重闸井_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z20_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
