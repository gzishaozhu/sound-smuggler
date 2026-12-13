# -*- coding: utf-8 -*-
"""
Z12 西山腰秦军屯兵石窟与粮窖 — 电影级 95+ 实景重构版 (Z12_rebuild_film.py)
严格对标 Z12 AI 电影级概念参考图：
1. 纵深 42m 的凿山长廊式屯兵大石窟：左侧 4 根厚重巨石方柱撑起粗犷天然岩顶，右侧 6 扇巨型凿岩矩形眺望大窗洞直面云雾大峡谷与远关，冷青天光斜射进厅！
2. 左侧粮窖与军械区：双层木架密排数十只深褐陶瓮大粮坛、粮袋麻包、黑铁木箱、成排黑铁金纹秦盾与长戈兵器架
3. 中央湿润青石通道：3 座熊熊燃烧的青铜大鼎火盆（暖金炭火映照冷青天光斜影），8 名烤火、整理兵器与倚窗眺望的秦甲守兵！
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


def add_granary_jars_shelf(x0, y0, n_cols, mats, col):
    """双层重木粮架 + 成排秦制大口陶瓮粮坛！"""
    bm_sh = bmesh.new(); bm_j = bmesh.new()
    length = n_cols * 0.92
    for z_sh in (0.08, 1.35):
        bmesh.ops.create_cube(bm_sh, size=1.0, matrix=Matrix.Translation((x0, y0 + length * 0.5, z_sh)) @ Matrix.Diagonal((1.05, length + 0.3, 0.10, 1.0)))
    for k in range(n_cols + 1):
        if k % 2 == 0 or k == n_cols:
            bmesh.ops.create_cube(bm_sh, size=1.0, matrix=Matrix.Translation((x0 + 0.45, y0 + k * 0.92, 1.35)) @ Matrix.Diagonal((0.12, 0.12, 2.7, 1.0)))
    # Sculpted fat Qin terracotta grain urns on both tiers!
    segs = 14
    prof = [(0.0, 0.22), (0.35, 0.38), (0.72, 0.36), (0.90, 0.24), (1.0, 0.27)]
    for z_base in (0.14, 1.42):
        for k in range(n_cols):
            jy = y0 + (k + 0.5) * 0.92
            rings = [[bm_j.verts.new((x0 + math.cos(j * math.tau / segs) * r, jy + math.sin(j * math.tau / segs) * r, z_base + t * 1.02)) for j in range(segs)] for t, r in prof]
            for i in range(len(rings) - 1):
                for j in range(segs):
                    jn = (j + 1) % segs; bm_j.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm_j, faces=bm_j.faces)
    lib.finalize("Z12_GranaryShelf", bm_sh, (0, 0, 0), mats["timber"], col, uv=0.6)
    lib.finalize("Z12_GrainUrns", bm_j, (0, 0, 0), mats["ashlar_warm"], col, uv=0.6, smooth=True)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.30)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(32, -38, -58), sun_energy=2.8,
                                 mist_center=(22, 24, 2), mist_size=(120, 140, 68), mist_density=0.0085, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Long Rock-Cut Garrison Gallery Floor (x=-7.5..+5.5, y=-8..+42) + Rough Rock Ceiling & Back Left Wall!
    lib.add_flagstones(-7.5, 5.4, -8.0, 40.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.25, tile_h=1.20, seed=1212)
    lib.add_box("CaveRoof", -9.0, 7.2, -10.0, 44.0, 5.4, 11.5, mats["cave_rock"], col, 0.22)
    lib.add_box("CaveWallLeft", -10.5, -7.2, -10.0, 44.0, -1.0, 6.2, mats["cave_rock"], col, 0.18)
    lib.add_box("CaveBackWall", -10.0, 6.5, 40.0, 44.0, -1.0, 6.2, mats["cave_rock"], col, 0.15)
    # 5 Heavy Dressed-Stone Square Support Pillars dividing Left Granary Bay from Central Patrol Aisle!
    for py in (-1.5, 7.5, 16.5, 25.5, 34.5):
        lib.add_box(f"HallPillar_{py}", -4.2, -2.8, py - 0.72, py + 0.72, 0.0, 5.5, mats["ashlar"], col, 0.05)
        lib.add_box(f"HallCap_{py}", -4.4, -2.6, py - 0.85, py + 0.85, 5.0, 5.5, mats["monolith"], col, 0.04)

    # 2. Right Cliff Wall with 6 Tall Rectangular Rock-Hewn Embrasure Windows letting Diagonal Daylight Beams Pour Inside!
    lib.add_box("RightSill", 4.6, 7.0, -10.0, 42.0, -16.0, 1.15, mats["cave_rock"], col, 0.10)
    for wy in (-7.5, -1.5, 4.5, 10.5, 16.5, 22.5, 28.5, 34.5):
        lib.add_box(f"WinPier_{wy}", 4.6, 7.2, wy - 0.95, wy + 0.95, 1.15, 5.6, mats["cave_rock"], col, 0.12)

    # 3. Left Granary & Armory Zone: Terracotta Urn Shelves + Shield Racks + Halberd Racks + Grain Sacks!
    add_granary_jars_shelf(-6.4, -5.0, 6, mats, col)
    add_granary_jars_shelf(-6.4, 5.0, 6, mats, col)
    add_granary_jars_shelf(-6.4, 15.0, 6, mats, col)
    add_granary_jars_shelf(-6.4, 25.0, 6, mats, col)
    # Row of angled iron-rimmed Qin shields & halberd rack along the central pillars
    bm_sh = bmesh.new(); bm_h = bmesh.new()
    for i in range(9):
        bmesh.ops.create_cube(bm_sh, size=1.0, matrix=Matrix.Translation((-2.2, 2.5 + i * 0.42, 0.72)) @ Matrix.Rotation(0.22, 4, 'X') @ Matrix.Diagonal((0.78, 0.08, 1.48, 1.0)))
    for i in range(8):
        bmesh.ops.create_cone(bm_h, cap_ends=True, segments=6, radius1=0.022, radius2=0.018, depth=2.9, matrix=Matrix.Translation((-2.8, -3.5 + i * 0.34, 1.45)))
    lib.finalize("Z12_ShieldRow", bm_sh, (0, 0, 0), mats["iron"], col)
    lib.finalize("Z12_SpearRack", bm_h, (0, 0, 0), mats["timber"], col)

    # 4. 3 Warm Glowing Bronze Tripod Braziers down the center aisle + 9 Armored Qin Garrison Soldiers!
    for by in (0.5, 9.8, 19.5):
        lib.add_ding_brazier(1.6, by, 0.0, mats, col, lcol, scale=0.72, energy=2400.0, plinth=False)
    for gx, gy, pose, rz in [
        (0.5, 1.2, "stand", -1.4), (2.4, 10.2, "stand", 1.8), (4.0, -0.5, "stand", -1.5),
        (4.1, 6.2, "stand", -1.5), (4.1, 13.5, "stand", -1.5), (-1.4, 5.8, "stand", 1.5),
        (-5.2, -1.8, "stand", 1.2), (0.8, 18.8, "halberd", 0.0), (1.2, 28.0, "halberd", 0.0),
    ]:
        lib.add_qin_guard(gx, gy, 0.0, mats, col, pose=pose, rot_z=rz)

    # 5. Exterior Misty Canyon Cliffs & Distant Fortress Gate Tower visible through the right cliff windows!
    lib.add_box("OutPassWall", 18.0, 42.0, 26.0, 31.0, -14.0, 2.5, mats["ashlar"], col, 0.1)
    lib.add_box("OutPassTower", 24.0, 32.0, 25.0, 32.0, -14.0, 7.5, mats["ashlar"], col, 0.1)
    lib.add_parapet_ring("OutPassPar", 24.0, 32.0, 25.0, 32.0, 7.5, mats["monolith"], col)
    lib.add_stratified_cliff("Z12_OutCliffE", 42.0, -10.0, 95.0, -24.0, 44.0, -1.0, mats["cliff"], col, seed=1201, ny=70, nz=50, slope_out=7.0)
    lib.add_mist_mountain("Z12_OutPeak", 26.0, 96.0, 62.0, 52.0, mats["cliff_far"], col, seed=1213, z_base=-18.0)

    # Diagonal Daylight Spotlights pouring through the cliff windows into the smoky hall!
    for wy in (1.5, 10.5, 19.5):
        sp = bpy.data.lights.new(f"Z12_WinRay_{wy}", type='SPOT')
        sp.energy = 28000.0; sp.color = (0.72, 0.86, 1.0); sp.spot_size = math.radians(58); sp.spot_blend = 0.55; sp.shadow_soft_size = 1.4
        so = bpy.data.objects.new(sp.name, sp); so.location = (11.5, wy, 5.2)
        so.rotation_euler = (0.0, math.radians(62), 0.0)
        lcol.objects.link(so)

    # 6. Dramatic Perspective Hall Camera (Left: Granary Jars & Shields; Center: Braziers; Right: Sunlit Cliff Windows!)
    lib.set_camera(scene, "Cam_Z12", loc=(0.6, -6.8, 2.35), target=(0.2, 22.0, 2.15), lens=20.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z12_西山腰秦军屯兵石窟与粮窖_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z12_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
