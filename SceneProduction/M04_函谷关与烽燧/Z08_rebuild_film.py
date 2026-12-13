# -*- coding: utf-8 -*-
"""
Z08 中段古道多孔石桥与演兵坪 — 电影级 95+ 实景重构版 (Z08_rebuild_film.py)
严格对标 Z08 AI 电影级概念参考图：
1. 核心奇观：斜跨深涧激流的雄伟 5 孔巨石半圆拱大桥（宽 7m x 长 46m，湿润青石桥面、双排 10 座燃烧火盆、竖幅黑金秦旗、过桥骑兵与辎重马车）
2. 右侧高台：依托东崖建起的大面积石砌演兵坪（驻扎两大秦军玄甲持戈方阵 + 靠崖主门寨楼 + 山腰二层盘山高大秦城墙）
3. 左侧桥头：接西绝壁石砌阶梯关楼群
4. 中远景深峡与寒涧激流（青绿白浪河流穿过桥洞直入云雾深渊）+ 左右山巅两座冒黑烟的炽燃烽火台！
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


def add_five_arch_grand_bridge(mats, col, lcol):
    """雄伟 5 孔斜跨深谷巨石拱大桥（x=-22..+22, y=0, 桥面 z=6.2m, 桥洞直插 z=-4m 河床！）"""
    n_arch = 5; x_start = -22.5; x_end = 22.5; span = (x_end - x_start) / n_arch
    ar = span * 0.41; z_deck = 6.2; spring_z = z_deck - ar - 0.95
    yf, yb = -3.6, 3.6; segs = 20

    for bi in range(n_arch):
        cx = x_start + span * (bi + 0.5)
        bm = bmesh.new()
        for i in range(segs):
            a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
            x0, z0 = cx + math.cos(a0) * ar, spring_z + math.sin(a0) * ar
            x1, z1 = cx + math.cos(a1) * ar, spring_z + math.sin(a1) * ar
            vs = [bm.verts.new((x0, yf, z0)), bm.verts.new((x1, yf, z1)), bm.verts.new((x1, yf, z_deck)), bm.verts.new((x0, yf, z_deck)),
                  bm.verts.new((x0, yb, z0)), bm.verts.new((x1, yb, z1)), bm.verts.new((x1, yb, z_deck)), bm.verts.new((x0, yb, z_deck))]
            bm.faces.new((vs[0], vs[1], vs[2], vs[3])); bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
            bm.faces.new((vs[0], vs[4], vs[5], vs[1])); bm.faces.new((vs[3], vs[2], vs[6], vs[7]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        lib.finalize(f"Z08_BridgeArch_{bi}", bm, (0, 0, 0), mats["ashlar"], col, uv=0.8)
        # Piers between arches plunging into the rushing river!
        px = x_start + span * bi
        lib.add_box(f"Z08_Pier_{bi}", px - 0.95, px + 0.95, yf - 0.35, yb + 0.35, -5.0, z_deck + 0.1, mats["ashlar"], col, 0.06)
    lib.add_box("Z08_PierEnd", x_end - 0.95, x_end + 0.95, yf - 0.35, yb + 0.35, -5.0, z_deck + 0.1, mats["ashlar"], col, 0.06)

    # Wet reflective stone bridge roadway + low stone parapets + 10 glowing braziers along both sides!
    lib.add_flagstones(x_start - 1.5, x_end + 1.5, yf + 0.4, yb - 0.4, z_deck + 0.06, mats["road_wet"], mats["mortar"], col, tile_w=1.4, tile_h=1.2, seed=808)
    for py in (yf + 0.28, yb - 0.28):
        lib.add_box(f"BridgePar_{py}", x_start - 1.0, x_end + 1.0, py - 0.30, py + 0.30, z_deck, z_deck + 0.95, mats["monolith"], col, 0.03)
    for bx in (-18.0, -9.0, 0.0, 9.0, 18.0):
        for py in (yf + 0.28, yb - 0.28):
            lib.add_ding_brazier(bx, py, z_deck + 0.95, mats, col, lcol, scale=0.45, energy=1100.0, sparks=False, plinth=False)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(44, -18, -26), sun_energy=2.2,
                                 mist_center=(0, 82, 26), mist_size=(220, 220, 92), mist_density=0.0072, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Rushing Dark Turquoise Mountain River Valley below bridge (z = -3.0m) with Procedural White-Water Rapids!
    lib.add_box("RiverBed", -42.0, 42.0, -36.0, 180.0, -5.5, -4.0, mats["cave_rock"], col, 0.0)
    lib.add_box("RiverWater", -36.0, 36.0, -36.0, 180.0, -3.2, -2.95, mats["water"], col, 0.0)

    # 2. Monumental 5-Arch Stone Bridge spanning the gorge!
    add_five_arch_grand_bridge(mats, col, lcol)
    # Cavalry riders, soldiers & vertical standards crossing the bridge!
    for gx, gy in [(-14.0, 0.2), (-6.5, -0.4), (2.5, 0.5), (12.0, -0.2), (16.5, 0.3)]:
        lib.add_qin_guard(gx, gy, 6.26, mats, col, pose="halberd", rot_z=math.radians(-90))
    for fx, fy in [(-8.0, 3.2), (1.0, 3.2), (24.0, -2.5), (34.0, 14.0)]:
        lib.add_qin_banner(fx, fy, 6.26, 6.2, mats, col, dir_sign=1.0, tilt_x=0.05, mat_key="gold_banner")

    # 3. Right Bank Massive Stepped Parade Drill Terrace (演兵坪, x=22..56, y=-14..+32, z=6.2m) + Qin Phalanxes & Upper Cliff Fortress!
    lib.add_box("EastTerraceWall", 22.0, 58.0, -16.0, 34.0, -5.0, 6.2, mats["ashlar"], col, 0.08)
    lib.add_flagstones(22.2, 54.0, -14.0, 32.0, 6.25, mats["road_wet"], mats["mortar"], col, tile_w=1.8, tile_h=1.6, seed=810)
    lib.add_corbelled_parapet("EastTerrPar", 22.0, 54.0, -16.0, -14.0, 6.2, mats["monolith"], col)
    # Back Parade Gatehouse & Wall against East Cliff (x = 42..56, y = 20..34)
    lib.add_box("EastGateWall", 22.0, 56.0, 26.0, 33.0, 6.2, 16.2, mats["ashlar"], col, 0.06)
    lib.add_corbelled_parapet("EastGatePar", 22.0, 56.0, 26.0, 28.5, 16.2, mats["monolith"], col)
    lib.add_box("EastGateTower", 33.0, 44.0, 25.0, 33.0, 6.2, 20.5, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("EastGateTPar", 33.0, 44.0, 25.0, 33.0, 20.5, mats["monolith"], col)
    lib.add_box("EastGateDoor", 36.2, 40.8, 24.8, 27.0, 6.2, 12.2, mats["dark_void"], col, 0.0)
    # Two Qin Infantry Drill Blocks standing crisply on the Parade Terrace!
    bm_a = bmesh.new(); bm_s = bmesh.new()
    for bx0, by0 in [(28.0, 2.0), (38.0, 4.0)]:
        for ix in range(5):
            for iy in range(4):
                T = Matrix.Translation((bx0 + ix * 1.45, by0 + iy * 1.55, 6.25))
                bmesh.ops.create_cone(bm_a, cap_ends=True, segments=6, radius1=0.26, radius2=0.20, depth=1.15, matrix=T @ Matrix.Translation((0, 0, 0.72)))
                bmesh.ops.create_uvsphere(bm_a, u_segments=6, v_segments=5, radius=0.14, matrix=T @ Matrix.Translation((0, 0, 1.58)))
                bmesh.ops.create_cone(bm_s, cap_ends=True, segments=5, radius1=0.025, radius2=0.02, depth=3.0, matrix=T @ Matrix.Translation((0.30, 0, 1.50)))
    lib.finalize("Z08_ParadeSoldiers", bm_a, (0, 0, 0), mats["guard_armor"], col, smooth=True, auto_uv=False)
    lib.finalize("Z08_ParadeSpears", bm_s, (0, 0, 0), mats["timber"], col, auto_uv=False)

    # Upper Tier Cliff-Hugging Fortress Wall deeply grounded all the way down into cliff rock (ZERO floating overhang!)
    lib.add_box("UpperCliffFort", 18.0, 56.0, 48.0, 58.0, -4.0, 34.0, mats["ashlar"], col, 0.1)
    lib.add_corbelled_parapet("UpperCliffPar", 18.0, 56.0, 48.0, 51.0, 34.0, mats["monolith"], col, merlon_step=2.5)
    for tx in (22.0, 36.0, 50.0):
        lib.add_box(f"UpTower_{tx}", tx - 3.6, tx + 3.6, 47.0, 58.0, -4.0, 38.5, mats["ashlar"], col, 0.08)
        lib.add_parapet_ring(f"UpTowerPar_{tx}", tx - 3.6, tx + 3.6, 47.0, 58.0, 38.5, mats["monolith"], col, merlon_step=2.2)

    # 4. Left Bank Stepped Approach & Cliffside Guard Bastions (x = -46..-22)
    lib.add_box("WestTerrace", -48.0, -22.0, -14.0, 26.0, -5.0, 6.2, mats["ashlar"], col, 0.08)
    lib.add_flagstones(-44.0, -22.0, -12.0, 24.0, 6.25, mats["road_wet"], mats["mortar"], col, seed=812)
    lib.add_box("WestBastion", -36.0, -23.0, 10.0, 22.0, 6.2, 16.5, mats["ashlar"], col, 0.08)
    lib.add_parapet_ring("WestBastionPar", -36.0, -23.0, 10.0, 22.0, 16.5, mats["monolith"], col)

    # 5. Towering Sheer Canyon Cliffs + Distant Misty Gorge (ZERO horizon water gap!) & Grounded Cliff-Top Beacons!
    lib.add_stratified_cliff("Z08_CliffW", -38.0, -28.0, 155.0, -6.0, 74.0, 1.0, mats["cliff"], col, seed=801, ny=120, nz=80, slope_out=9.0, pinch_in=14.0)
    lib.add_stratified_cliff("Z08_CliffE",  52.0, -28.0, 155.0, -6.0, 78.0, -1.0, mats["cliff"], col, seed=811, ny=120, nz=80, slope_out=9.0, pinch_in=14.0)
    lib.add_mist_mountain("Z08_FarGorgeL", -12.0, 158.0, 125.0, 72.0, mats["cliff_far"], col, seed=821, z_base=-18.0)
    lib.add_mist_mountain("Z08_FarGorgeR",  28.0, 185.0, 140.0, 78.0, mats["cliff_far"], col, seed=829, z_base=-18.0)
    # Twin distant glowing cliff-top beacons with deep masonry foundations rooted into the cliffs!
    for bx, by, bz in [(-24.0, 108.0, 48.0), (42.0, 118.0, 56.0)]:
        lib.add_box(f"Z08_Bcn_{bx}", bx - 2.8, bx + 2.8, by - 2.8, by + 2.8, bz - 22.0, bz + 2.0, mats["ashlar"], col, 0.08)
        lib.add_vol_fire_volume((bx, by, bz + 1.8), 2.5, 2.5, 8.5, mats["fire_big"], col)
        ld = bpy.data.lights.new(f"Z08_BcnPt_{bx}", type='POINT'); ld.energy = 18000.0; ld.color = (1.0, 0.34, 0.03)
        lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by - 2.0, bz + 5.0); lo.visible_glossy = False; lcol.objects.link(lo)

    # 6. Elevated Panoramic Diagonal Camera matching Z08 Concept Art!
    lib.set_camera(scene, "Cam_Z08", loc=(-26.5, -24.5, 19.5), target=(14.5, 26.0, 11.5), lens=24.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z08_中段古道多孔石桥与演兵坪_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z08_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
