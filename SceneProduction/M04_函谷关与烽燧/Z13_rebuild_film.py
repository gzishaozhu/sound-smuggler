# -*- coding: utf-8 -*-
"""
Z13 西脊青铜传声巨号台 — 电影级 95+ 实景重构版 (Z13_rebuild_film.py)
严格对标 Z13 AI 电影级概念参考图：
1. 悬崖峭壁之巅的方形垛口巨石观声主台（外侧下行石阶 + 粗凿青石板湿润台面 + 完整四围垛口）
2. 中央圆形双级石座 + 精雕齿圈青铜大转盘轨道 + 双大齿轮青铜俯仰炮架 + 13m 铜绿包浆巨型青铜传声大号（昂首指向右上方云雾深谷！）
3. 巨号左后方两道弧形收分巨石聚音挡风反射壁（声学反射屏）
4. 前景右侧双座木铜绞盘与操作秦卒 + 后排三名吹号/指挥官 + 四角炽燃青铜大鼎与三面玄黑秦字战旗 + 四周云雾缭绕的绝壁重山与深谷寒涧！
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


def add_bronze_gear(bm, cx, cy, cz, radius, thickness, n_teeth=24, axis='Y'):
    """添加带轮辐与齿牙的写实青铜大齿轮（支持 Y 轴或 Z 轴方向）"""
    rot_m = Matrix.Rotation(math.pi * 0.5, 4, 'X') if axis == 'Y' else Matrix.Identity(4)
    base_m = Matrix.Translation((cx, cy, cz)) @ rot_m
    # Outer rim & inner hub
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=radius, radius2=radius, depth=thickness, matrix=base_m)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=radius * 0.30, radius2=radius * 0.30, depth=thickness * 1.35, matrix=base_m)
    # 6 Heavy spokes
    for k in range(6):
        a = k * math.pi / 3.0
        sm = base_m @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((radius * 1.82, radius * 0.14, thickness * 0.72, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=sm)
    # Peripheral gear teeth
    for t in range(n_teeth):
        a = t * math.tau / n_teeth
        tm = base_m @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((radius + 0.08, 0, 0)) @ Matrix.Diagonal((0.18, (math.tau * radius / n_teeth) * 0.46, thickness * 0.92, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=tm)


def add_winch_windlass(cx, cy, z0, mats, col, rot_z=0.0):
    """参考图前景右侧双座木铜绞盘（A字底座 + 辐条摇轮 + 绕绳卷筒）"""
    bm_w = bmesh.new()
    for sx in (-0.65, 0.65):
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((sx, 0, 0.65)) @ Matrix.Diagonal((0.16, 0.95, 1.30, 1.0)))
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((0, 0, 0.08)) @ Matrix.Diagonal((1.55, 1.10, 0.16, 1.0)))
    lib.finalize("Z13_WinchFrame", bm_w, (cx, cy, z0), mats["timber"], col, uv=0.6, rot=(0, 0, rot_z))

    bm_m = bmesh.new()
    # Drum axle + twin spoked iron/bronze handwheels
    bmesh.ops.create_cone(bm_m, cap_ends=True, segments=16, radius1=0.22, radius2=0.22, depth=1.55,
                          matrix=Matrix.Translation((0, 0, 0.95)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    for sx in (-0.82, 0.82):
        # Spoked wheel rim
        for k in range(16):
            a0 = k * math.tau / 16.0
            bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Translation((sx, math.cos(a0) * 0.68, 0.95 + math.sin(a0) * 0.68)) @ Matrix.Rotation(a0, 4, 'X') @ Matrix.Diagonal((0.08, 0.09, 0.30, 1.0)))
        for k in range(4):
            a = k * math.pi / 4.0
            bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Translation((sx, 0, 0.95)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Diagonal((0.06, 1.36, 0.07, 1.0)))
    lib.finalize("Z13_WinchWheel", bm_m, (cx, cy, z0), mats["iron"], col, uv=0.6, rot=(0, 0, rot_z))


def add_curved_acoustic_shield(cx, cy, z0, r_in, r_out, ang_start, ang_end, height, mats, col):
    """参考图巨号左后方的弧形阶梯巨石聚音挡风反射壁"""
    bm = bmesh.new()
    n_seg = 12; n_courses = 8
    dh = height / n_courses
    for ci in range(n_courses):
        z1 = z0 + ci * dh; z2 = z1 + dh - 0.03
        # Stepped batter inward slightly as wall rises
        ri = r_in + ci * 0.06; ro = r_out - ci * 0.04
        for s in range(n_seg):
            a0 = ang_start + (ang_end - ang_start) * (s / n_seg) + 0.008
            a1 = ang_start + (ang_end - ang_start) * ((s + 1) / n_seg) - 0.008
            pts = [
                (cx + math.cos(a0) * ri, cy + math.sin(a0) * ri, z1),
                (cx + math.cos(a1) * ri, cy + math.sin(a1) * ri, z1),
                (cx + math.cos(a1) * ro, cy + math.sin(a1) * ro, z1),
                (cx + math.cos(a0) * ro, cy + math.sin(a0) * ro, z1),
                (cx + math.cos(a0) * ri, cy + math.sin(a0) * ri, z2),
                (cx + math.cos(a1) * ri, cy + math.sin(a1) * ri, z2),
                (cx + math.cos(a1) * ro, cy + math.sin(a1) * ro, z2),
                (cx + math.cos(a0) * ro, cy + math.sin(a0) * ro, z2),
            ]
            vs = [bm.verts.new(p) for p in pts]
            bm.faces.new((vs[0], vs[3], vs[2], vs[1])); bm.faces.new((vs[4], vs[5], vs[6], vs[7]))
            bm.faces.new((vs[0], vs[1], vs[5], vs[4])); bm.faces.new((vs[2], vs[3], vs[7], vs[6]))
            bm.faces.new((vs[1], vs[2], vs[6], vs[5])); bm.faces.new((vs[3], vs[0], vs[4], vs[7]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z13_AcousticReflector", bm, (0, 0, 0), mats["ashlar"], col, uv=0.8)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(42, -24, -26), sun_energy=2.45,
                                 mist_center=(8, 65, -24), mist_size=(260, 260, 110), mist_density=0.0075, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Square Cliff-Peak Crenellated Megalithic Bastion Platform (x=-10..+10, y=-9..+9, z=0) + Descending South-West Stone Stairs!
    lib.add_box("BastionBase", -10.5, 10.5, -9.5, 9.5, -36.0, 0.0, mats["ashlar"], col, 0.08)
    lib.add_flagstones(-10.0, 10.0, -9.0, 9.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.35, tile_h=1.25, seed=130)
    lib.add_parapet_ring("BastionParapet", -10.2, 10.2, -9.2, 9.2, 0.0, mats["monolith"], col, merlon_step=2.15)
    # Exterior climbing stone staircase entering bottom-left of platform!
    bm_st = bmesh.new()
    for s in range(16):
        zh = -0.15 - s * 0.34
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-10.4 - s * 0.52, -4.6, zh - 2.0)) @ Matrix.Diagonal((0.58, 3.6, 4.0, 1.0)))
    lib.finalize("Z13_EntryStairs", bm_st, (0, 0, 0), mats["monolith_light"], col, uv=1.0)
    lib.add_box("EntryRail", -18.5, -10.0, -6.7, -6.1, -6.0, 0.6, mats["ashlar"], col, 0.04, rot=(0, 0.56, 0))

    # 2. Central Circular Stepped Pedestal + Intricate Gear-Toothed Bronze Turntable Ring Track!
    bm_ped = bmesh.new()
    bmesh.ops.create_cone(bm_ped, cap_ends=True, segments=48, radius1=5.5, radius2=5.35, depth=0.68, matrix=Matrix.Translation((0, 0.5, 0.34)))
    bmesh.ops.create_cone(bm_ped, cap_ends=True, segments=48, radius1=4.85, radius2=4.75, depth=0.42, matrix=Matrix.Translation((0, 0.5, 0.88)))
    lib.finalize("Z13_CircularPedestal", bm_ped, (0, 0, 0), mats["monolith_light"], col, uv=0.7, smooth=True)
    # Access stone steps up to turntable on front-left & rear-right
    for sx, sy, rotz in [(-5.4, -1.8, 0.35), (4.6, 3.2, -2.5)]:
        for st in range(3):
            lib.add_box(f"PedStep_{sx}_{st}", -0.4, 0.4, -1.1, 1.1, 0.0, 0.28 + st * 0.28, mats["monolith"], col, 0.02)

    bm_tt = bmesh.new()
    add_bronze_gear(bm_tt, 0.0, 0.5, 1.18, 4.45, 0.24, n_teeth=48, axis='Z')
    # Central square riveted turntable deck plate + twin heavy A-frame trunnion cheeks + large spoked elevation gears!
    bmesh.ops.create_cube(bm_tt, size=1.0, matrix=Matrix.Translation((0, 0.5, 1.48)) @ Matrix.Rotation(math.radians(18), 4, 'Z') @ Matrix.Diagonal((4.6, 3.4, 0.36, 1.0)))
    rot_h = Matrix.Translation((0, 0.5, 1.65)) @ Matrix.Rotation(math.radians(18), 4, 'Z')
    for sy in (-1.28, 1.28):
        bmesh.ops.create_cube(bm_tt, size=1.0, matrix=rot_h @ Matrix.Translation((0, sy, 1.65)) @ Matrix.Diagonal((2.8, 0.36, 3.3, 1.0)))
        add_bronze_gear(bm_tt, 0.45, 0.5 + sy * 1.12, 2.75, 1.38, 0.24, n_teeth=24, axis='Y')
        add_bronze_gear(bm_tt, -1.05, 0.5 + sy * 1.12, 2.25, 0.72, 0.22, n_teeth=16, axis='Y')
    bmesh.ops.bevel(bm_tt, geom=bm_tt.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z13_BronzeTurntable", bm_tt, (0, 0, 0), mats["bronze"], col, uv=0.45, smooth=True)

    # 3. HERO CENTERPIECE: Colossal 13.5m Verdigris-Patinated Rotating Bronze Mega-Horn (angled skyward-right over the misty chasm!)
    lib.add_bronze_horn(0.35, 0.65, 5.25, inward_sign=1.0, scale=1.26, yaw_rad=math.radians(18), pitch_rad=math.radians(-21), mats=mats, col=col)
    # Subtle warm rim bounce under the flared copper bell mouth so the verdigris-patina glows like the concept!
    ld_rim = bpy.data.lights.new("Z13_HornBellWarmRim", type='POINT')
    ld_rim.energy = 1900.0; ld_rim.color = (1.0, 0.44, 0.08); ld_rim.shadow_soft_size = 1.2
    lo_rim = bpy.data.objects.new(ld_rim.name, ld_rim); lo_rim.location = (5.4, 1.2, 4.4); lo_rim.visible_glossy = True
    lcol.objects.link(lo_rim)

    # 4. Twin Curved Stepped Megalithic Stone Acoustic Reflector Shield Walls behind left of horn!
    add_curved_acoustic_shield(-0.8, 1.2, 0.0, 6.2, 7.6, math.radians(118), math.radians(164), 5.6, mats, col)
    add_curved_acoustic_shield(-0.8, 1.2, 0.0, 6.2, 7.6, math.radians(66), math.radians(108), 5.4, mats, col)

    # 5. Twin Right-Foreground Spoked Winches + 4 Corner Blazing Bronze Ding Braziers + 3 Qin Banners + 9 Garrison Operators!
    add_winch_windlass(2.8, -4.4, 0.0, mats, col, rot_z=math.radians(15))
    add_winch_windlass(4.6, -3.5, 0.0, mats, col, rot_z=math.radians(15))

    for bx, by in [(-7.8, -2.5), (-3.8, -6.8), (7.6, -2.6), (1.2, 6.8)]:
        lib.add_ding_brazier(bx, by, 0.0, mats, col, lcol, scale=0.88, energy=2200.0, sparks=True, plinth=False)

    lib.add_qin_banner(-8.2, -0.5, 0.0, 5.8, mats, col, dir_sign=1.0, tilt_x=0.05, mat_key="banner")
    lib.add_qin_banner(-8.8, -6.8, 0.0, 5.2, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    lib.add_qin_banner(8.8, -0.8, 0.0, 5.6, mats, col, dir_sign=1.0, tilt_x=0.08, mat_key="banner")

    for gx, gy, gz, pose, rz in [
        (-5.2, -6.4, 0.0, "stand", -40), (-7.2, -4.2, 0.0, "stand", 30), (-6.8, -1.6, 0.0, "halberd", 10),
        (1.6, -4.4, 0.0, "stand", -85), (5.8, -3.4, 0.0, "stand", 95), (6.4, -2.4, 0.0, "halberd", 130),
        (2.6, 3.8, 1.0, "stand", -25), (3.8, 4.2, 1.0, "stand", -25), (5.2, 4.0, 1.0, "signaler", -30),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose=pose, rot_z=math.radians(rz))

    # 6. Continuous 3D Craggy Canyon Gorge Terrain + Layered Misty Qinling Peaks (ZERO sky gaps under mountains!)
    bm_g = bmesh.new(); gnx, gny = 60, 60; gg = []
    for iy in range(gny + 1):
        ty = iy / gny; y = -50.0 + ty * 340.0; row = []
        for ix in range(gnx + 1):
            tx = ix / gnx; x = -180.0 + tx * 380.0
            d_val = abs(x - 18.0 - 14.0 * math.sin(y * 0.015))
            flank = min(68.0, (max(0.0, d_val - 24.0) / 55.0) ** 1.2 * 56.0)
            crag = 7.5 * (1.0 - abs(math.sin(x * 0.045 + y * 0.032))) + 3.5 * math.cos(x * 0.09 - y * 0.07)
            row.append(bm_g.verts.new((x, y, -58.0 + flank + crag)))
        gg.append(row)
    for iy in range(gny):
        for ix in range(gnx):
            bm_g.faces.new((gg[iy][ix], gg[iy][ix + 1], gg[iy + 1][ix + 1], gg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    lib.finalize("Z13_CanyonTerrain", bm_g, (0, 0, 0), mats["cliff"], col, uv=0.06, smooth=True)
    lib.add_mist_mountain("Z13_LeftCragNear", -68.0, 58.0, 145.0, 82.0, mats["cliff"], col, seed=131, z_base=-58.0)
    lib.add_mist_mountain("Z13_RightCragNear", 98.0, 72.0, 155.0, 76.0, mats["cliff"], col, seed=137, z_base=-58.0)
    lib.add_mist_mountain("Z13_FarPeakL", -52.0, 165.0, 230.0, 76.0, mats["cliff_far"], col, seed=139, z_base=-54.0)
    lib.add_mist_mountain("Z13_FarPeakC",  32.0, 220.0, 260.0, 72.0, mats["cliff_far"], col, seed=149, z_base=-54.0)
    lib.add_mist_mountain("Z13_FarPeakR", 142.0, 185.0, 250.0, 82.0, mats["cliff_far"], col, seed=157, z_base=-54.0)

    # 7. Concept-Matched Elevated 3/4 Hero Camera showcasing the Colossal Rotating Bronze Mega-Horn & Misty Chasm!
    lib.set_camera(scene, "Cam_Z13", loc=(-14.8, -17.2, 11.2), target=(2.4, 3.8, 4.9), lens=24.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z13_西脊青铜传声巨号台_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z13_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
