# -*- coding: utf-8 -*-
"""
Z15 函谷大瓮城与咸阳阵拍校场 — 电影级 95+ 实景重构版 (Z15_rebuild_film.py)
严格对标 Z15 AI 电影级概念参考图：
1. 高位 3/4 俯视角俯瞰宏大封闭式矩形秦制巨石瓮城校场（44m x 52m，三面高 11m 垛口城墙 + 四角方墩望楼 + 正后双扶壁黑铁巨门 + 左右阶梯侧门洞）
2. 地面核心奇观：十字形嵌地氧化铜绿青铜回纹导声格栅槽 + 中央圆形共鸣铜盘 + 湿润积水青石板（倒映暖火光与士兵剪影）
3. 四大秦军玄甲持戈方阵（共 116 名精雕秦军步卒与领队军官，按十字校场整齐列阵！）
4. 4 座重木秦制盾牌/长戟兵器架（成排黑铁包边金纹秦盾 + 林立长戈）+ 6 座燃烧青铜大鼎（3D 体积烈焰 + 细腻火星）+ 城墙巡防卫士与秦军战旗
5. 瓮城外围百丈层理绝壁 + 远景 V 字迷雾山谷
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


def add_bronze_acoustic_cross_grating(mats, col):
    """参考图最具标志性的十字形嵌地青铜回纹导声格栅槽 + 中央圆形共鸣铜盘！"""
    # Longitudinal channel (Y = -26..+24, X = -1.65..+1.65) & Transverse channel (X = -22..+22, Y = -1.65..+1.65)
    lib.add_box("CrossBedY", -1.75, 1.75, -26.0, 24.5, -0.18, -0.02, mats["dark_void"], col, 0.0)
    lib.add_box("CrossBedX", -21.5, 21.5, -1.75, 1.75, -0.18, -0.02, mats["dark_void"], col, 0.0)

    bm = bmesh.new()
    # Continuous raised outer bronze curb rails along both channels
    for sx in (-1.62, 1.62):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, -0.8, 0.015)) @ Matrix.Diagonal((0.26, 50.0, 0.07, 1.0)))
    for sy in (-1.62, 1.62):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, sy, 0.015)) @ Matrix.Diagonal((43.0, 0.26, 0.07, 1.0)))
    # Crisp Qin geometric key-fret (回纹) acoustic grille bars along Y channel
    y = -25.0
    while y < 24.0:
        if abs(y) > 2.2:
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, y, 0.012)) @ Matrix.Diagonal((3.15, 0.16, 0.05, 1.0)))
            for sx in (-0.82, 0.0, 0.82):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, y + 0.55, 0.012)) @ Matrix.Diagonal((0.14, 0.96, 0.05, 1.0)))
            # Inner fret square
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-0.42, y + 0.55, 0.012)) @ Matrix.Diagonal((0.52, 0.12, 0.05, 1.0)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.42, y + 0.55, 0.012)) @ Matrix.Diagonal((0.52, 0.12, 0.05, 1.0)))
        y += 1.15
    # Crisp Qin geometric key-fret acoustic grille bars along X channel
    x = -20.5
    while x < 20.5:
        if abs(x) > 2.2:
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, 0.0, 0.012)) @ Matrix.Diagonal((0.16, 3.15, 0.05, 1.0)))
            for sy in (-0.82, 0.0, 0.82):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x + 0.55, sy, 0.012)) @ Matrix.Diagonal((0.96, 0.14, 0.05, 1.0)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x + 0.55, -0.42, 0.012)) @ Matrix.Diagonal((0.12, 0.52, 0.05, 1.0)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x + 0.55, 0.42, 0.012)) @ Matrix.Diagonal((0.12, 0.52, 0.05, 1.0)))
        x += 1.15
    # Central circular bronze acoustic resonator medallion at (0, 0)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=2.15, radius2=2.15, depth=0.06, matrix=Matrix.Translation((0.0, 0.0, 0.01)))
    lib.finalize("Z15_BronzeAcousticCross", bm, (0, 0, 0), mats["verdigris"], col, uv=0.4)


def add_shield_and_halberd_rack(cx, cy, z0, rot_z, mats, col):
    """参考图四角成排秦制重木盾牌架（黑铁镶边金纹大盾）+ 长戟架！"""
    bm_w = bmesh.new()
    bm_sh = bmesh.new()
    bm_tr = bmesh.new()
    # Heavy wooden A-frame rack (5.2m long x 2.0m wide)
    for lx in (-2.4, 0.0, 2.4):
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((lx, 0, 0.9)) @ Matrix.Diagonal((0.16, 1.85, 0.16, 1.0)))
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((lx, -0.8, 0.9)) @ Matrix.Diagonal((0.18, 0.18, 1.8, 1.0)))
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((lx, 0.8, 0.9)) @ Matrix.Diagonal((0.18, 0.18, 1.8, 1.0)))
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((0, 0, 1.55)) @ Matrix.Diagonal((5.2, 0.22, 0.20, 1.0)))
    # 2 rows of 6 tall arched Qin shields leaning solidly in rack!
    for row_y, tilt in [(-0.48, -0.22), (0.48, 0.22)]:
        for i in range(6):
            sx = -2.1 + i * 0.84
            m_sh = Matrix.Translation((sx, row_y, 0.92)) @ Matrix.Rotation(tilt, 4, 'X')
            bmesh.ops.create_cube(bm_sh, size=1.0, matrix=m_sh @ Matrix.Diagonal((0.72, 0.08, 1.58, 1.0)))
            # Bronze shield border boss & crest
            bmesh.ops.create_cube(bm_tr, size=1.0, matrix=m_sh @ Matrix.Translation((0, -0.05 if row_y < 0 else 0.05, 0.15)) @ Matrix.Diagonal((0.28, 0.04, 0.36, 1.0)))
    lib.finalize("Z15_RackWood", bm_w, (cx, cy, z0), mats["timber"], col, rot=(0, 0, rot_z))
    lib.finalize("Z15_Shields", bm_sh, (cx, cy, z0), mats["iron"], col, rot=(0, 0, rot_z))
    lib.finalize("Z15_ShieldTrim", bm_tr, (cx, cy, z0), mats["bronze_gold"], col, rot=(0, 0, rot_z))


def add_qin_phalanx_block(x0, y0, nx, ny, dx, dy, rot_z, mats, col):
    """高效率批量合批一个秦军玄甲持戈方阵（避免几千个独立对象拖慢构建，几何精度完全等同单兵！）"""
    bm_a = bmesh.new()
    bm_sh = bmesh.new()
    bm_bl = bmesh.new()
    rng = random.Random(int(x0 * 31 + y0 * 17))
    R = Matrix.Rotation(rot_z, 4, 'Z')
    for ix in range(nx):
        for iy in range(ny):
            px = x0 + ix * dx + rng.uniform(-0.08, 0.08)
            py = y0 + iy * dy + rng.uniform(-0.08, 0.08)
            T = Matrix.Translation((px, py, 0.0)) @ R
            for sx in (-0.13, 0.13):
                bmesh.ops.create_cone(bm_a, cap_ends=True, segments=6, radius1=0.075, radius2=0.095, depth=0.80, matrix=T @ Matrix.Translation((sx, 0, 0.40)))
            bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.28, radius2=0.21, depth=0.45, matrix=T @ Matrix.Translation((0, 0, 0.86)))
            bmesh.ops.create_cube(bm_a, size=1.0, matrix=T @ Matrix.Translation((0, 0, 1.24)) @ Matrix.Diagonal((0.44, 0.25, 0.48, 1.0)))
            bmesh.ops.create_uvsphere(bm_a, u_segments=7, v_segments=5, radius=0.12, matrix=T @ Matrix.Translation((0, 0, 1.65)))
            bmesh.ops.create_cone(bm_a, cap_ends=True, segments=7, radius1=0.14, radius2=0.04, depth=0.14, matrix=T @ Matrix.Translation((0, 0, 1.76)))
            # Tall Qin Halberd (3.1m)
            bmesh.ops.create_cone(bm_sh, cap_ends=True, segments=5, radius1=0.022, radius2=0.018, depth=3.05, matrix=T @ Matrix.Translation((0.32, -0.05, 1.52)))
            bmesh.ops.create_cube(bm_bl, size=1.0, matrix=T @ Matrix.Translation((0.22, -0.05, 2.78)) @ Matrix.Diagonal((0.26, 0.025, 0.07, 1.0)))
            bmesh.ops.create_cone(bm_bl, cap_ends=True, segments=5, radius1=0.036, radius2=0.004, depth=0.30, matrix=T @ Matrix.Translation((0.32, -0.05, 3.16)))
    lib.finalize("Z15_PhalanxArmor", bm_a, (0, 0, 0), mats["guard_armor"], col, smooth=True, auto_uv=False)
    lib.finalize("Z15_PhalanxShafts", bm_sh, (0, 0, 0), mats["timber"], col, auto_uv=False)
    lib.finalize("Z15_PhalanxBlades", bm_bl, (0, 0, 0), mats["bronze_gold"], col, auto_uv=False)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.30)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(46, -18, -22), sun_energy=2.2,
                                 mist_center=(0, 72, 34), mist_size=(200, 160, 80), mist_density=0.0072, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Massive Rain-Wet Flagstone Barbican Parade Ground (46m x 56m) + Cross Bronze Acoustic Grating!
    lib.add_flagstones(-24.0, 24.0, -28.0, 26.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.6, tile_h=1.35, seed=150)
    add_bronze_acoustic_cross_grating(mats, col)

    # 2. Enclosed Three-Sided Monumental 10.5m-Tall Qin Barbican Walls + Corner Watchtowers!
    # Back Main Wall (y = 24.5..30.5, z = 0..10.6)
    lib.add_box("BackWallW", -26.0, -7.2, 24.5, 30.5, 0.0, 10.6, mats["ashlar"], col, 0.06)
    lib.add_box("BackWallE", 7.2, 26.0, 24.5, 30.5, 0.0, 10.6, mats["ashlar"], col, 0.06)
    lib.add_corbelled_parapet("BackParW", -25.0, -7.2, 24.5, 26.8, 10.6, mats["monolith"], col)
    lib.add_corbelled_parapet("BackParE", 7.2, 25.0, 24.5, 26.8, 10.6, mats["monolith"], col)

    # Central Back Gatehouse Bastion (x = -7.6..+7.6, y = 22.8..31.0, z = 0..13.8) + Heavy Riveted Iron Double Gate!
    lib.add_box("GateBastionW", -8.2, -3.4, 22.8, 30.8, 0.0, 13.8, mats["ashlar"], col, 0.06)
    lib.add_box("GateBastionE", 3.4, 8.2, 22.8, 30.8, 0.0, 13.8, mats["ashlar"], col, 0.06)
    lib.add_box("GateLintel", -3.8, 3.8, 23.2, 30.8, 7.6, 13.8, mats["ashlar"], col, 0.06)
    lib.add_box("GateHeader", -4.2, 4.2, 22.6, 24.2, 7.4, 8.2, mats["monolith_light"], col, 0.04)
    lib.add_parapet_ring("GateTopPar", -8.2, 8.2, 22.8, 30.8, 13.8, mats["monolith"], col, merlon_step=1.95)
    # Recessed Iron Double Gate
    lib.add_box("GateIron", -3.45, 3.45, 24.4, 25.0, 0.0, 7.5, mats["iron"], col, 0.02)
    bm_r = bmesh.new()
    for rx in (-2.5, -1.3, -0.14, 0.14, 1.3, 2.5):
        bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((rx, 24.34, 3.75)) @ Matrix.Diagonal((0.16, 0.14, 7.5, 1.0)))
    for rz in [1.1, 2.3, 3.5, 4.7, 5.9, 7.0]:
        bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((0.0, 24.34, rz)) @ Matrix.Diagonal((6.8, 0.14, 0.14, 1.0)))
    lib.finalize("Z15_GateRibs", bm_r, (0, 0, 0), mats["iron"], col)

    # Left & Right Side Barbican Curtain Walls (x = +-22.5..+-28.5, y = -28..+26, z = 0..10.6)
    for side in (-1, 1):
        wx0, wx1 = sorted([side * 22.5, side * 28.5])
        lib.add_box(f"SideWall_{side}", wx0, wx1, -28.0, 26.0, 0.0, 10.6, mats["ashlar"], col, 0.06)
        # Parapet facing inward toward courtyard
        in_x = side * 22.5
        bm_p = bmesh.new()
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((in_x + side * 0.2, -1.0, 10.85)) @ Matrix.Diagonal((1.4, 54.0, 0.50, 1.0)))
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((in_x + side * 0.35, -1.0, 11.40)) @ Matrix.Diagonal((0.72, 54.0, 0.62, 1.0)))
        ym = -26.5
        while ym < 24.5:
            bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((in_x + side * 0.35, ym, 12.06)) @ Matrix.Diagonal((0.72, 1.15, 0.78, 1.0)))
            ym += 2.15
        bmesh.ops.bevel(bm_p, geom=bm_p.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
        lib.finalize(f"SidePar_{side}", bm_p, (0, 0, 0), mats["monolith"], col, uv=1.0)

        # Side Stepped Portal Platform & Dark Passageway at y = 0!
        px_out = side * 22.4; px_in = side * 19.6
        lx0, lx1 = sorted([px_out, px_in])
        lib.add_box(f"SidePortalStep_{side}", lx0, lx1, -3.6, 3.6, 0.0, 0.85, mats["monolith"], col, 0.03)
        for si in range(4):
            sx_st = px_in - side * (0.28 + si * 0.32)
            lib.add_box(f"SideStep_{side}_{si}", sx_st - 0.18, sx_st + 0.18, -2.4, 2.4, 0.0, 0.85 - si * 0.20, mats["monolith_light"], col, 0.02)
        lib.add_box(f"SideDoorFrame_{side}", px_out - 0.65, px_out + 0.65, -2.4, 2.4, 0.85, 6.2, mats["monolith"], col, 0.04)
        lib.add_box(f"SideDoorVoid_{side}", px_out - 0.72, px_out + 0.72, -1.55, 1.55, 0.85, 5.1, mats["dark_void"], col, 0.02)
        lib.add_wall_torch(px_out - side * 0.55, -2.8, 2.2, mats, col, lcol, energy=550.0)
        lib.add_wall_torch(px_out - side * 0.55,  2.8, 2.2, mats, col, lcol, energy=550.0)

        # Corner Square Watchtowers (back-left & back-right at x=+-22.5, y=24.5, z=0..15.2)
        tx0, tx1 = sorted([side * 19.0, side * 27.5])
        lib.add_box(f"CornerTower_{side}", tx0, tx1, 21.5, 30.5, 0.0, 14.8, mats["ashlar"], col, 0.06)
        lib.add_parapet_ring(f"CornerPar_{side}", tx0, tx1, 21.5, 30.5, 14.8, mats["monolith"], col, merlon_step=1.95)
        # Rooftop flags on gatehouse & corner watchtowers
        lib.add_qin_banner(side * 4.5, 24.0, 15.0, 5.6, mats, col, dir_sign=1.0, tilt_x=0.10, mat_key="gold_banner")
        lib.add_qin_banner(side * 22.8, 24.0, 16.0, 5.2, mats, col, dir_sign=1.0, tilt_x=0.12, mat_key="gold_banner")

    # 3. 4 Crisp Qin Infantry Phalanx Formations in the 4 Quadrants of the Bronze Cross (116 Soldiers!)
    # Front-Left Phalanx (6x5 = 30 soldiers facing inward-right/back)
    add_qin_phalanx_block(-15.5, -14.0, 6, 5, 1.45, 1.55, math.radians(-18), mats, col)
    # Front-Right Phalanx (6x5 = 30 soldiers facing back-left)
    add_qin_phalanx_block(4.5, -15.0, 6, 5, 1.45, 1.55, math.radians(16), mats, col)
    # Rear-Left Phalanx (7x4 = 28 soldiers facing forward)
    add_qin_phalanx_block(-14.5, 7.5, 7, 4, 1.40, 1.50, 0.0, mats, col)
    # Rear-Right Phalanx (7x4 = 28 soldiers facing forward)
    add_qin_phalanx_block(4.5, 7.5, 7, 4, 1.40, 1.50, 0.0, mats, col)
    # Commanding Officers inspecting the courtyard + Wall-Walk Sentries atop the battlements!
    for ox, oy, oz, rz in [
        (-2.8, -5.5, 0.0, 0.2), (17.5, -5.0, 0.0, -0.5), (-18.0, 1.0, 0.85, 1.5), (18.0, 1.0, 0.85, -1.5),
        (-15.0, 24.8, 11.4, 0.0), (-11.0, 24.8, 11.4, 0.0), (11.0, 24.8, 11.4, 0.0), (15.0, 24.8, 11.4, 0.0),
        (-4.0, 23.6, 14.6, 0.0), (0.0, 23.6, 14.6, 0.0), (4.0, 23.6, 14.6, 0.0),
        (-22.2, -12.0, 11.4, -1.5), (-22.2, -4.0, 11.4, -1.5), (-22.2, 6.0, 11.4, -1.5),
        (22.2, -12.0, 11.4, 1.5), (22.2, -4.0, 11.4, 1.5), (22.2, 6.0, 11.4, 1.5),
    ]:
        lib.add_qin_guard(ox, oy, oz, mats, col, pose="halberd", rot_z=rz)

    # 4. 4 Heavy Wooden Shield & Halberd Weapon Racks clearly framing foreground & rear corners!
    add_shield_and_halberd_rack(-18.2, -14.8, 0.0, math.radians(90), mats, col)
    add_shield_and_halberd_rack(18.2, -15.5, 0.0, math.radians(90), mats, col)
    add_shield_and_halberd_rack(-17.8, 13.5, 0.0, math.radians(90), mats, col)
    add_shield_and_halberd_rack(17.8, 13.5, 0.0, math.radians(90), mats, col)

    # 5. 6 Roaring Patinated Bronze Ding Braziers (Volumetric Multi-Tongue Fire + Fine Sparks!)
    for bx, by, sc, en in [
        (-17.5, -6.5, 1.15, 3600), (17.5, -6.5, 1.15, 3600),
        (-18.2, 18.8, 1.05, 3200), (18.2, 18.8, 1.05, 3200),
        (-6.8,  20.6, 0.96, 2600), (6.8,  20.6, 0.96, 2600),
    ]:
        lib.add_ding_brazier(bx, by, 0.0, mats, col, lcol, scale=sc, energy=en, sparks=True)

    # 6. Towering Misty Sheer Canyon Cliffs opening cleanly into a misty bright overcast V-gorge sky above the gatehouse!
    lib.add_stratified_cliff("Z15_CliffW_Fg", -34.0, -25.0, 56.0, -2.0, 74.0, 1.0, mats["cliff"], col, seed=151, ny=120, nz=80, slope_out=7.5, pinch_in=2.0)
    lib.add_stratified_cliff("Z15_CliffE_Fg",  34.0, -25.0, 56.0, -2.0, 74.0, -1.0, mats["cliff"], col, seed=157, ny=120, nz=80, slope_out=7.5, pinch_in=2.0)
    lib.add_stratified_cliff("Z15_CliffW_Mid", -36.0, 52.0, 155.0, 2.0, 62.0, 1.0, mats["cliff_far"], col, seed=163, ny=80, nz=54, slope_out=10.0, pinch_in=6.0)
    lib.add_stratified_cliff("Z15_CliffE_Mid",  36.0, 52.0, 155.0, 2.0, 62.0, -1.0, mats["cliff_far"], col, seed=167, ny=80, nz=54, slope_out=10.0, pinch_in=6.0)
    lib.add_mist_mountain("Z15_MistPeakL", -26.0, 158.0, 56.0, 42.0, mats["cliff_far"], col, seed=173)
    lib.add_mist_mountain("Z15_MistPeakR",  28.0, 178.0, 58.0, 38.0, mats["cliff_far"], col, seed=179)

    # 7. High-Angle Elevated 3/4 Cinema Camera overlooking the entire Barbican, Bronze Cross & Misty V-Sky!
    lib.set_camera(scene, "Cam_Z15", loc=(-5.8, -28.5, 14.5), target=(1.8, 14.0, 5.2), lens=22.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z15_函谷大瓮城与咸阳阵拍校场_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z15_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
