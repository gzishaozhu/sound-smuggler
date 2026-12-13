# -*- coding: utf-8 -*-
"""
Z09 西绝壁南段悬空插梁栈道 — 电影级 95+ 实景重构版 (Z09_rebuild_film.py)
严格对标 Z09 AI 电影级概念参考图：
1. 左侧百丈湿苔垂直绝壁，凿石孔插入 8 组巨型重木挑梁与斜撑（带铁箍与下托石墩），沿壁悬空铺设 3.4m 宽湿润原木栈道（木板映出崖壁火把橙红反光！）
2. 栈道外沿 1.0m 高粗壮双层原木栏杆（铁箍捆扎 + 石墩立柱），5 名手持长戈与盾牌的秦军巡栈卫士迎面巡逻
3. 栈道右侧百米垂直深渊俯瞰：深谷寒涧与云雾中清晰可见遥远下方的双阙关墙与驰道！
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


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(42, -20, -28), sun_energy=2.2,
                                 mist_center=(22, 62, -16), mist_size=(180, 200, 96), mist_density=0.0078, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Sheer Wet West Cliff Wall hugging the left edge of the suspended plankway (x ~ -3.2)
    lib.add_stratified_cliff("Z09_WestCliff", -4.2, -16.0, 56.0, -56.0, 54.0, 1.0, mats["cliff"], col, seed=901, ny=130, nz=90, slope_out=2.8, pinch_in=0.0)

    # 2. Curved High-Altitude Wet Timber Plankway (y = -12 -> +36m, gentle natural cliff-hugging S-curve!)
    def path_x(y):
        return 0.0 + 1.8 * math.sin((y + 6.0) * 0.075) + 0.05 * max(0.0, y - 8.0)

    bm_pl = bmesh.new(); bm_rail = bmesh.new(); bm_br = bmesh.new(); bm_st = bmesh.new()
    rng = random.Random(909)
    # Individual beveled weathered wet timber deck planks + underneath support stringers & cliff-socketed diagonal struts!
    y = -12.0
    while y < 36.0:
        px = path_x(y)
        pw = 3.45 + rng.uniform(-0.08, 0.08)
        dz = rng.uniform(-0.014, 0.014)
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((px, y, dz)) @ Matrix.Diagonal((pw, 0.36, 0.12, 1.0)))
        y += 0.40
    # Continuous longitudinal underside timber beams & outer railing (height 1.02m!)
    for bi in range(18):
        y0 = -11.0 + bi * 2.6; y1 = y0 + 2.65
        x0, x1 = path_x(y0), path_x(y1)
        mid_x, mid_y = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        ang = math.atan2(x1 - x0, y1 - y0)
        # Outer rail posts + carved stone post bases + double rounded timber handrails!
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((x0 + 1.58, y0, 0.22)) @ Matrix.Diagonal((0.36, 0.36, 0.40, 1.0)))
        bmesh.ops.create_cube(bm_rail, size=1.0, matrix=Matrix.Translation((x0 + 1.58, y0, 0.58)) @ Matrix.Diagonal((0.20, 0.20, 1.15, 1.0)))
        for rz in (0.58, 1.02):
            bmesh.ops.create_cone(bm_rail, cap_ends=True, segments=10, radius1=0.075, radius2=0.075, depth=2.72,
                                  matrix=Matrix.Translation((mid_x + 1.58, mid_y, rz)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X') @ Matrix.Rotation(-ang, 4, 'Y'))
        # Underneath socketed timber cantilever beam & angled rock-brace strut!
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((x0 - 0.1, y0, -0.22)) @ Matrix.Diagonal((4.2, 0.28, 0.28, 1.0)))
        p0 = Vector((x0 - 2.1, y0, -2.4)); p1 = Vector((x0 + 1.35, y0, -0.22))
        seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.24, 0.24, seg.length, 1.0)))

    # 8 Iconic OVERHEAD Cliff-Socketed Timber Cantilever Brackets (悬空插梁上挑架, exact match to Z09 concept!)
    for oi in range(8):
        oy = -5.5 + oi * 4.8
        ox = path_x(oy)
        # Stone corbel pocket base + horizontal heavy beam sticking out of cliff at z=3.55m + diagonal knee brace!
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((ox - 2.1, oy, 1.95)) @ Matrix.Diagonal((0.85, 0.72, 0.55, 1.0)))
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((ox - 1.1, oy, 3.55)) @ Matrix.Diagonal((3.1, 0.34, 0.36, 1.0)))
        p0 = Vector((ox - 2.1, oy, 2.05)); p1 = Vector((ox - 0.15, oy, 3.45))
        seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.26, 0.26, seg.length, 1.0)))

    lib.finalize("Z09_WetPlanks", bm_pl, (0, 0, 0), mats["planks"], col, uv=0.6)
    lib.finalize("Z09_Railings", bm_rail, (0, 0, 0), mats["timber"], col, uv=0.6, smooth=True)
    lib.finalize("Z09_Cantilevers", bm_br, (0, 0, 0), mats["timber"], col, uv=0.5)
    lib.finalize("Z09_SocketStones", bm_st, (0, 0, 0), mats["monolith"], col, uv=0.8)

    # 3. Cliff-Mounted Torches & 5 Armored Qin Patrol Guards walking the wet plankway!
    for ty in (-6.2, 2.0, 10.5, 19.5):
        lib.add_wall_torch(path_x(ty) - 1.85, ty, 2.25, mats, col, lcol, energy=1250.0, scale=1.1)
    for gy, dx in [(2.8, -0.35), (5.5, 0.25), (12.5, -0.1), (20.5, 0.1), (26.5, -0.1)]:
        lib.add_qin_guard(path_x(gy) + dx, gy, 0.06, mats, col, pose="halberd", rot_z=0.05)

    # 4. Dizzying 120m Canyon Abyss on Right: Distant Twin-Tower Pass Wall, Acoustic Horns & Mountain Stream Far Below!
    z_bot = -34.0
    lib.add_box("AbyssFloor", 4.0, 56.0, -20.0, 140.0, z_bot - 2.0, z_bot, mats["road_wet"], col, 0.0)
    lib.add_box("AbyssRiver", 8.0, 22.0, -20.0, 140.0, z_bot + 0.05, z_bot + 0.25, mats["water"], col, 0.0)
    # Distant Twin-Tower Pass Gate far below at y = 34m, x = 22..44m!
    lib.add_box("LowPassWall", 14.0, 48.0, 32.0, 36.5, z_bot, z_bot + 8.5, mats["ashlar"], col, 0.08)
    lib.add_corbelled_parapet("LowPassPar", 14.0, 48.0, 32.0, 36.5, z_bot + 8.5, mats["monolith"], col)
    lib.add_box("LowPassGate", 26.5, 32.5, 31.8, 36.8, z_bot, z_bot + 5.6, mats["dark_void"], col, 0.0)
    for tx in (22.5, 36.5):
        lib.add_box(f"LowQue_{tx}", tx - 2.8, tx + 2.8, 31.2, 37.2, z_bot, z_bot + 16.5, mats["ashlar"], col, 0.08)
        lib.add_parapet_ring(f"LowQuePar_{tx}", tx - 2.8, tx + 2.8, 31.2, 37.2, z_bot + 16.5, mats["monolith"], col)
        lib.add_bronze_horn(tx, 34.0, z_bot + 19.2, 1.0 if tx < 30 else -1.0, 0.42, 0.0, 0.0, mats, col)
    for bx in (26.0, 33.0):
        lib.add_vol_fire_volume((bx, 32.8, z_bot + 9.2), 0.75, 0.75, 2.2, mats["fire_big"], col)
        ld = bpy.data.lights.new(f"LowPt_{bx}", type='POINT'); ld.energy = 6500.0; ld.color = (1.0, 0.36, 0.04)
        lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, 32.2, z_bot + 10.5); lo.visible_glossy = False; lcol.objects.link(lo)

    # Massive Opposite East Canyon Cliff & Distant Misty Mountain Gorge!
    lib.add_stratified_cliff("Z09_EastCliff", 44.0, -16.0, 125.0, -40.0, 62.0, -1.0, mats["cliff"], col, seed=911, ny=110, nz=76, slope_out=7.5, pinch_in=8.0)
    lib.add_mist_mountain("Z09_FarPeak", 14.0, 125.0, 74.0, 68.0, mats["cliff_far"], col, seed=919, z_base=-26.0)

    # 5. Dramatic Eye-Level Cliffside Plankway Camera (Left: Wet Planks & Overhead Cantilevers; Right: Dizzying Canyon Drop!)
    lib.set_camera(scene, "Cam_Z09", loc=(-0.2, -9.8, 1.95), target=(4.2, 18.0, 0.85), lens=20.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z09_西绝壁南段悬空插梁栈道_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z09_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
