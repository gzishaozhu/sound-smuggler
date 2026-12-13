# -*- coding: utf-8 -*-
"""
Z01 函谷南口秦驿大营与验符台 — 电影级 95+ 实景重构版 v2 (Z01_rebuild_film.py)
严格对标 Z01 AI 电影级概念参考图：
1. 前景左侧（仅覆盖左半幅 56%，右半幅完全敞开向冷蓝暮色长空！）：高耸 5.4m 冷青巨石验符石亭（3 根厚重粗凿分段巨石柱 + 巨石过梁与粗凿梯级石板顶檐 + 悬崖垛口墙）
2. 亭内核心叙事：粗石长案、竹简符节与卷轴、坐案文吏与垂手受验秦甲军官、两座脚边低矮暖火青铜小鼎（克制暖火，冷蓝暮光为主调！）
3. 中景左后方：湿润泥石秦驿大营空地、3 座平顶巨石营房、遮雨布篷、木箱粮草、3 匹拴桩战马、微弱营火与 3 面玄黑秦字战旗
4. 画面右侧壮阔 200m 绝壁大峡谷全景：凭垛俯瞰的持戟卫士、深渊冷雾寒涧、远方横锁峡口的宏大雄关巨堤双阙城垣，以及左右悬崖之巅两座冲天狼烟炽燃烽火台！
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


def add_horse_standing(x, y, z, rot_z, mat, col):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.40, matrix=Matrix.Translation((0, 0, 1.12)) @ Matrix.Diagonal((0.86, 2.05, 0.90, 1.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.22, radius2=0.13, depth=0.78, matrix=Matrix.Translation((0, -0.78, 1.38)) @ Matrix.Rotation(math.radians(-52), 4, 'X'))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.13, radius2=0.075, depth=0.48, matrix=Matrix.Translation((0, -1.08, 1.46)) @ Matrix.Rotation(math.radians(-125), 4, 'X'))
    for lx, ly in [(-0.18, -0.54), (0.18, -0.51), (-0.18, 0.54), (0.18, 0.51)]:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.038, radius2=0.095, depth=0.96, matrix=Matrix.Translation((lx, ly, 0.48)))
    lib.finalize("Z01_PostHorse", bm, (x, y, z), mat, col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(46, -22, -34), sun_energy=2.3,
                                 mist_center=(28, 72, -16), mist_size=(200, 240, 90), mist_density=0.0075, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Foreground Elevated Cliffside Tally-Inspection Terrace (x=-12..+3.8, y=-7..+11, z=0) & Sheer Retaining Cliff Fortress Wall!
    lib.add_flagstones(-11.0, 3.6, -6.5, 11.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.22, tile_h=1.12, seed=101)
    lib.add_box("TerraceDropWall", -12.0, 3.8, -7.0, 11.5, -28.0, 0.0, mats["ashlar"], col, 0.06)
    # Crenellated stone parapet along the right cliff edge (x=3.3) & turning south-west at front-right corner!
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((3.35, 2.2, 0.52)) @ Matrix.Diagonal((0.78, 17.5, 1.04, 1.0)))
    for ym in range(-5, 11, 2):
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((3.35, float(ym), 1.38)) @ Matrix.Diagonal((0.78, 1.06, 0.72, 1.0)))
    # Front-right returning parapet wall framing bottom-right foreground!
    bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((0.8, -5.8, 0.48)) @ Matrix.Diagonal((5.4, 0.78, 0.96, 1.0)))
    for xm in (0.4, 2.2):
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((xm, -5.8, 1.28)) @ Matrix.Diagonal((1.05, 0.78, 0.68, 1.0)))
    bmesh.ops.bevel(bm_p, geom=bm_p.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z01_CliffParapet", bm_p, (0, 0, 0), mats["monolith"], col, uv=1.0)

    # 2. Tall Megalithic Stone Portico (STRICTLY covering LEFT 52% so RIGHT 48% opens wide to stormy blue sky & twin beacons!)
    for px, py in [(-6.8, -1.6), (-3.0, 4.6), (-0.4, 0.6)]:
        for ci in range(7):
            lib.add_box(f"PavPillar_{px}_{ci}", px - 0.48, px + 0.48, py - 0.48, py + 0.48, ci * 0.72, (ci + 1) * 0.72 - 0.025, mats["ashlar"], col, 0.04)
        lib.add_box(f"PavCap_{px}", px - 0.64, px + 0.64, py - 0.64, py + 0.64, 5.02, 5.42, mats["monolith_light"], col, 0.04)
    # Chunky segmented stone lintels & overhanging chiseled roof slabs ending cleanly at x = +0.55m!
    lib.add_box("PavBeamFront", -7.8, 0.35, -2.5, 1.4, 5.40, 6.08, mats["monolith"], col, 0.05)
    lib.add_box("PavBeamBack", -7.8, 0.35, 1.4, 5.2, 5.40, 6.08, mats["monolith"], col, 0.05)
    for si, sx1 in enumerate((-8.0, -5.6, -3.2, -1.0)):
        lib.add_box(f"PavRoofSlab_{si}", sx1, min(0.55, sx1 + 2.34), -2.8, 5.5, 6.08, 6.82, mats["ashlar"], col, 0.07)

    # 3. Tally-Inspection Stone Desk + Unrolled Bamboo Scrolls + Seated Qin Official & Standing Officer + Subtle Low Braziers!
    lib.add_box("DeskTop", -4.4, -1.6, -1.3, -0.35, 0.84, 1.02, mats["monolith_light"], col, 0.03)
    lib.add_box("DeskLegL", -4.15, -3.75, -1.2, -0.45, 0.0, 0.84, mats["monolith"], col, 0.03)
    lib.add_box("DeskLegR", -2.25, -1.85, -1.2, -0.45, 0.0, 0.84, mats["monolith"], col, 0.03)
    bm_sc = bmesh.new()
    for sx, sy, rl in [(-3.8, -0.82, 0.55), (-3.5, -0.76, 0.52), (-2.3, -0.78, 0.48)]:
        bmesh.ops.create_cone(bm_sc, cap_ends=True, segments=10, radius1=0.062, radius2=0.062, depth=rl,
                              matrix=Matrix.Translation((sx, sy, 1.08)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X') @ Matrix.Rotation(0.25, 4, 'Z'))
    bmesh.ops.create_cube(bm_sc, size=1.0, matrix=Matrix.Translation((-2.95, -0.82, 1.04)) @ Matrix.Diagonal((0.78, 0.46, 0.03, 1.0)))
    lib.finalize("Z01_BambooScrolls", bm_sc, (0, 0, 0), mats["bamboo"], col, smooth=True)

    lib.add_qin_guard(-3.1, 0.15, -0.25, mats, col, pose="stand", rot_z=math.radians(170))
    lib.add_qin_guard(-2.1, -1.85, 0.0, mats, col, pose="stand", rot_z=math.radians(-22))
    lib.add_qin_guard(-0.6, 3.8, 0.0, mats, col, pose="halberd", rot_z=math.radians(160))
    lib.add_qin_guard(2.25, 2.0, 0.0, mats, col, pose="halberd", rot_z=math.radians(-62))

    # Restrained warm bronze braziers (650W each — crisp warm rim on desk & floor, keeping Qin stone cold steel-blue!)
    lib.add_ding_brazier(-4.8, -2.6, 0.0, mats, col, lcol, scale=0.58, energy=620.0, sparks=True, plinth=False)
    lib.add_ding_brazier(-0.55, -1.65, 0.0, mats, col, lcol, scale=0.58, energy=650.0, sparks=True, plinth=False)

    # 4. Midground Left Post-Station Camp Courtyard (y = 8..34, x = -28..+2): Stone Barracks, Canvas Tents, Crates, Horses & Campfire!
    lib.add_box("CampGround", -34.0, 3.5, 7.0, 42.0, -4.0, -0.15, mats["mud_wet"], col, 0.0)
    # Courtyard cliff retaining edge wall continuing back along the canyon rim
    lib.add_box("CampRimWall", 2.6, 3.6, 11.0, 38.0, -24.0, 1.4, mats["ashlar"], col, 0.05)
    for hx, hy, hw, hd, hh in [(-14.5, 19.0, 8.5, 6.2, 4.2), (-23.0, 23.0, 7.8, 5.5, 4.0), (-5.2, 22.0, 7.6, 5.8, 4.3)]:
        lib.add_box(f"Barrack_{hx}", hx - hw * 0.5, hx + hw * 0.5, hy - hd * 0.5, hy + hd * 0.5, -0.2, hh, mats["ashlar"], col, 0.06)
        lib.add_box(f"BarrackCap_{hx}", hx - hw * 0.52, hx + hw * 0.52, hy - hd * 0.52, hy + hd * 0.52, hh, hh + 0.35, mats["monolith"], col, 0.04)
        lib.add_box(f"BarrackDoor_{hx}", hx - 0.9, hx + 0.9, hy - hd * 0.5 - 0.1, hy - hd * 0.5 + 0.3, -0.2, 2.4, mats["dark_void"], col, 0.02)
        lib.add_wall_torch(hx + 1.4, hy - hd * 0.5 - 0.25, 1.5, mats, col, lcol, energy=420.0)
    for tx, ty in [(-17.0, 12.2), (-8.5, 17.5)]:
        lib.add_box(f"TentRoof_{tx}", tx - 2.6, tx + 2.6, ty - 2.2, ty + 2.2, 2.55, 2.70, mats["tent_dark"], col, 0.02, rot=(0.18, 0.0, 0.0))
        for cx_o in (-2.4, 2.4):
            lib.add_box(f"TentPost_{tx}_{cx_o}", tx + cx_o - 0.08, tx + cx_o + 0.08, ty - 2.0, ty - 1.84, -0.2, 2.75, mats["timber"], col, 0.01)
    # Cargo crates & grain sacks under tents
    for crx, cry in [(-16.2, 11.4), (-15.0, 11.8), (-16.8, 12.6), (-7.8, 16.4)]:
        lib.add_box(f"Crate_{crx}", crx - 0.55, crx + 0.55, cry - 0.55, cry + 0.55, -0.15, 0.85, mats["planks"], col, 0.02)
    add_horse_standing(-12.2, 12.6, -0.15, math.radians(65), mats["horse_bay"], col)
    add_horse_standing(-14.0, 14.0, -0.15, math.radians(40), mats["horse_dark"], col)
    add_horse_standing(-6.6, 14.2, -0.15, math.radians(-75), mats["horse_dark"], col)
    lib.add_vol_fire_volume((-10.2, 15.0, 0.05), 0.65, 0.65, 1.65, mats["fire"], col, 0.6)
    ld_cf = bpy.data.lights.new("Z01_CampFirePt", type='POINT')
    ld_cf.energy = 1100.0; ld_cf.color = (1.0, 0.36, 0.045); ld_cf.shadow_soft_size = 0.45
    lo_cf = bpy.data.objects.new(ld_cf.name, ld_cf); lo_cf.location = (-10.2, 15.0, 1.0); lo_cf.visible_glossy = False
    lcol.objects.link(lo_cf)
    lib.add_qin_banner(-16.0, 14.8, 2.5, 7.2, mats, col, dir_sign=1.0, tilt_x=0.05, mat_key="gold_banner")
    lib.add_qin_banner(-8.2, 22.5, 3.8, 6.8, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="gold_banner")
    lib.add_qin_banner(2.2, 15.5, 1.8, 7.0, mats, col, dir_sign=1.0, tilt_x=0.05, mat_key="gold_banner")

    # 5. Sweeping 200m Deep Misty Canyon Gorge on the Right Half + Distant Pass Dam-Wall + Twin Cliff-Top Smoking Beacons!
    # Also close left camp horizon hillside behind barracks so ZERO flat sky gap under tents!
    lib.add_mist_mountain("Z01_CampHillBack", -28.0, 56.0, 75.0, 24.0, mats["cliff"], col, seed=103, z_base=-6.0)
    lib.add_box("GorgeFloor", 6.0, 120.0, -10.0, 280.0, -48.0, -46.0, mats["cliff_far"], col, 0.0)
    lib.add_box("GorgeStream", 24.0, 38.0, -10.0, 260.0, -45.9, -45.5, mats["water"], col, 0.0)
    # West cliff ridge continuing behind the camp (tops at z=+12m so LEFT beacon sits squarely in upper-center sky!)
    lib.add_stratified_cliff("Z01_CliffW", 4.0, 36.0, 175.0, -48.0, 11.5, 1.0, mats["cliff"], col, seed=101, ny=100, nz=68, slope_out=6.5, pinch_in=12.0)
    # East opposite sheer chasm cliff well across the gorge (starts at y=-16 so ZERO white sliver on right edge!)
    lib.add_stratified_cliff("Z01_CliffE", 68.0, -16.0, 185.0, -48.0, 16.0, -1.0, mats["cliff"], col, seed=107, ny=120, nz=72, slope_out=7.5, pinch_in=10.0)
    lib.add_mist_mountain("Z01_FarPeak1", 34.0, 215.0, 140.0, 54.0, mats["cliff_far"], col, seed=113, z_base=-36.0)
    lib.add_mist_mountain("Z01_FarPeak2", 68.0, 265.0, 170.0, 62.0, mats["cliff_far"], col, seed=127, z_base=-38.0)

    # Distant Towering Megalithic Pass Dam-Wall spanning the valley chasm cleanly at y = 112m!
    lib.add_box("DistPassWall", 14.0, 60.0, 108.0, 115.0, -46.0, -4.0, mats["ashlar"], col, 0.15)
    lib.add_corbelled_parapet("DistPassPar", 14.0, 60.0, 108.0, 115.0, -4.0, mats["monolith"], col, merlon_step=2.6)
    for tx in (26.0, 44.0):
        lib.add_box(f"DistPassTower_{tx}", tx - 4.2, tx + 4.2, 107.0, 116.0, -4.0, 3.8, mats["ashlar"], col, 0.12)
        lib.add_parapet_ring(f"DistPassTPar_{tx}", tx - 4.2, tx + 4.2, 107.0, 116.0, 3.8, mats["monolith"], col, merlon_step=2.2)
    for bx in (20.0, 31.0, 40.0, 50.0):
        lib.add_vol_fire_volume((bx, 107.0, -2.8), 0.9, 0.9, 2.6, mats["fire_big"], col)
        ld = bpy.data.lights.new(f"DistPassPt_{bx}", type='POINT'); ld.energy = 1500.0; ld.color = (1.0, 0.34, 0.03)
        lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, 105.5, -1.8); lo.visible_glossy = False; lcol.objects.link(lo)

    # Twin Cliff-Top Smoking Fire Beacons rooted SOLIDLY onto rocky cliff summits (ZERO floating cubes!)
    mats_bcn_smoke = lib.make_volumetric_smoke_plume("Z01_PeakWolfSmoke", density=2.6, color=(0.04, 0.05, 0.06))
    for bx, by, bz in [(14.0, 74.0, 11.2), (56.0, 82.0, 14.8)]:
        # Natural rocky cliff summit pedestal rooted down to z=-46m!
        lib.add_mist_mountain(f"BcnCrag_{bx}", bx, by, 28.0, bz + 44.0, mats["cliff"], col, seed=int(bx * 3), z_base=-46.0)
        lib.add_box(f"PeakBcn_{bx}", bx - 3.2, bx + 3.2, by - 3.2, by + 3.2, bz - 14.0, bz + 1.8, mats["ashlar"], col, 0.08)
        lib.add_parapet_ring(f"PeakBcnPar_{bx}", bx - 3.2, bx + 3.2, by - 3.2, by + 3.2, bz + 1.8, mats["monolith"], col, merlon_step=1.8)
        lib.add_vol_fire_volume((bx, by, bz + 2.0), 2.5, 2.5, 7.6, mats["fire_big"], col)
        bm_s = bmesh.new(); bmesh.ops.create_cube(bm_s, size=2.0)
        for v in bm_s.verts: v.co.z = (v.co.z + 1.0) * 0.5
        ms = bpy.data.meshes.new(f"Z01_PeakSmoke_{lib.next_idx()}"); bm_s.to_mesh(ms); bm_s.free()
        os_o = bpy.data.objects.new(ms.name, ms); os_o.location = (bx, by, bz + 5.0); os_o.scale = (6.8, 6.8, 22.0)
        os_o.rotation_euler = (0.0, math.radians(-26 if bx > 35 else 24), 0.0); os_o.data.materials.append(mats_bcn_smoke); col.objects.link(os_o)
        ld = bpy.data.lights.new(f"PeakBcnPt_{bx}", type='POINT'); ld.energy = 9500.0; ld.color = (1.0, 0.34, 0.03)
        lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by - 2.5, bz + 5.2); lo.visible_glossy = False; lcol.objects.link(lo)

    # 6. Concept-Matched Elevated Camera: Stone Portico & Post Camp Left (48%) + Open Stormy Sky, Gorge, Pass Wall & Twin Beacons Right (52%)!
    lib.set_camera(scene, "Cam_Z01", loc=(-3.8, -7.8, 3.05), target=(13.5, 22.0, 3.5), lens=20.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z01_函谷南口秦驿大营与验符台_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z01_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
