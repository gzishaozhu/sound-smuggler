# -*- coding: utf-8 -*-
"""
P15 编钟大堂通藏谱署东侧廊 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图雨润青石庭院与东侧灰瓦重木长廊：
- 雨后微湿青石板庭院 + 低矮收分夯土排水台缘（镶嵌 3 枚极具周代声学/水利辨识度的【绿锈青铜滴水吐口】，
  下承方形石水池！）+ 3 座礼器青铜方鼎/圆鼎；
- 视觉核心焦点：横贯中景连接左右殿宇的【七开间灰瓦重木东侧连廊】（暗褐木柱与扶手栏杆、青铜柱饰、中央石阶）；
- 左侧高台露出【编钟大堂】檐角与悬吊的 3 枚青铜大甬钟，右侧衔接两层【夯土重木藏谱署阁楼】
  （木格窗与斜撑支摘窗），长廊后方瓦顶夯土院墙、苍松翠竹于烟雨中隐现！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


def build_p15_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11501)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.35, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=76.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.42, exposure=0.04)

    c_ct  = cp.make_col("P15_Courtyard_Spouts")
    c_cor = cp.make_col("P15_EastCorridor_Halls")
    c_prp = cp.make_col("P15_Bells_Dings")
    c_nat = cp.make_col("P15_Pines_Bamboo_CC0")
    c_cam = cp.make_col("P15_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P15_WetCourtFlag", "monastery_stone_floor", scale=0.46, sat=0.46, val=0.56, rough_bias=-0.08, bump_str=0.76, wet_puddle=0.45, moss_tint=0.28, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("P15_CycloStone",   "mossy_stone_wall", scale=0.44, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.35, ao_strength=0.72, disp_scale=0.035)
    mat_earth  = cp.make_hero_rammed_earth_mat("P15_WallEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("P15_DarkTimber",   "bark_brown_02", scale=0.56, sat=0.44, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_tile   = cp.make_box_pbr_mat("P15_CorridorTile", "clay_roof_tiles_02", scale=0.44, sat=0.18, val=0.44, rough_bias=0.04, bump_str=0.46)
    mat_bronze = cp.make_sculpted_bronze_mat("P15_PatinaBronze")
    mat_bamb   = cp.make_box_pbr_mat("P15_GreenBamboo",  "moss_wood", scale=1.20, sat=0.86, val=0.42, hue=0.56, rough_bias=-0.12, bump_str=0.25)
    mat_water  = cp.make_clear_shallow_water_mat("P15_BasinWater", ripple_center=None, ripple_amp=0.10)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P15")

    cc0 = cp.CC0Library()

    # 1. Wet Flagstone Courtyard + Low Rammed-Earth Drainage Ledge with 3 Patinated Bronze Water Spouts!
    cp.add_box("CourtyardFloor", (0.0, 4.0, -0.30), (48.0, 40.0, 0.60), (0, 0, 0), mat_flag, c_ct, bevel=0.0)
    # Low rammed-earth drainage terrace ledge running along corridor front (Y=1.2..3.6, Z=0..0.72m)
    cp.build_rammed_earth_wall("DrainLedge_L", (-9.0, 1.4), (-1.2, 1.4), 0.0, 0.72, 0.85, mat_earth, None, c_ct, rng, thatch_cap=False, erode_top=0.04)
    cp.build_rammed_earth_wall("DrainLedge_R", ( 2.2, 1.4), (10.5, 1.4), 0.0, 0.72, 0.85, mat_earth, None, c_ct, rng, thatch_cap=False, erode_top=0.04)
    # 3 Patinated Bronze Water-Spout Gargoyles projecting from the earthen ledge into stone catch basins!
    for i, sx in enumerate((-4.8, -3.0, -1.5)):
        cp.add_box(f"BronzeSpout_{i}", (sx, 0.92, 0.52), (0.36, 0.42, 0.28), (0, 0, 0), mat_bronze, c_ct, bevel=0.025)
        cp.add_cyl(f"WaterTrickle_{i}", (sx, 0.76, 0.46), (sx, 0.74, 0.05), 0.018, 0.022, mat_water, c_ct, 6)
        cp.add_box(f"CatchBasin_{i}", (sx, 0.72, 0.04), (0.95, 0.85, 0.12), (0, 0, 0), mat_stone, c_ct, bevel=0.02)
    # Central stone steps connecting courtyard up to covered East Corridor!
    for st in range(4):
        cp.add_box(f"CorEntryStep_{st}", (0.5, 0.95 + st * 0.36, 0.12 + st * 0.22), (3.4, 0.40, 0.24), (0, 0, 0), mat_stone, c_ct, bevel=0.02)

    # 2. HERO CENTERPIECE: Long 7-Bay Covered Grey-Tile Heavy-Timber East Cloister Corridor (Z=0.95m)!
    cp.add_box("CorridorDeck", (1.2, 4.4, 0.48), (19.5, 3.8, 0.96), (0, 0, 0), mat_stone, c_cor, bevel=0.04)
    cp.build_zhou_timber_shed("P15_EastCorridor", (1.2, 4.4, 0.96), 18.8, 3.4, 3.15, 3.15, 0.0,
                              mat_wood, mat_tile, mat_stone, c_cor, n_cols_x=7, gable=True, ridge_h=1.45)
    # Timber veranda balustrades along corridor front & back (with open center doorway at X=0.5!)
    for x0, x1 in ((-7.8, -1.2), (2.2, 10.2)):
        for rz_h in (1.45, 1.92):
            cp.add_box(f"CorRail_{x0:.0f}_{rz_h:.1f}", ((x0 + x1) * 0.5, 2.85, rz_h), (x1 - x0, 0.12, 0.12), (0, 0, 0), mat_wood, c_cor, bevel=0.01)
    # Rear tile-capped rammed-earth garden wall visible through the open corridor bays!
    cp.build_rammed_earth_wall("RearGardenW", (-14.0, 9.8), (14.0, 9.8), 0.0, 2.85, 0.72, mat_earth, None, c_cor, rng, thatch_cap=False, erode_top=0.02)
    cp.add_box("RearGardenCap", (0.0, 9.8, 2.95), (28.4, 0.98, 0.26), (0, 0, 0), mat_tile, c_cor, bevel=0.03)

    # 3. Left Foreground Elevated Bell Hall Corner (3 Hanging Bronze Bells!) + Right 2-Story Archives Building!
    cp.add_box("BellHallPodium", (-9.2, 1.8, 0.85), (6.5, 6.2, 1.70), (0, 0, 0), mat_stone, c_cor, bevel=0.05)
    cp.build_cyclopean_wall("BellHallBaseF", (-12.5, -1.2), (-6.0, -1.2), 0.0, 1.72, 0.75, mat_stone, c_cor, rng, course_h=0.34, block_w=0.68)
    cp.build_zhou_timber_shed("LeftBellHallEnd", (-9.2, 1.8, 1.70), 6.2, 5.8, 3.85, 3.85, 0.0,
                              mat_wood, mat_tile, mat_stone, c_cor, n_cols_x=3, gable=True, ridge_h=1.85)
    for k, bx in enumerate((-9.8, -8.8, -7.8)):
        cp.build_yongzhong_bell(f"LeftHallBell_{k}", (bx, 0.2, 4.15), 0.68, 0.0, mat_bronze, mat_wood, c_prp, hang_h=0.35)

    # Right 2-Story Mud-Earth & Timber Archives Hall (藏谱署阁楼) with slatted windows & awning!
    ax, ay = 11.8, 4.2
    cp.add_box("ArchHallBase", (ax, ay, 0.48), (7.6, 8.2, 0.96), (0, 0, 0), mat_stone, c_cor, bevel=0.04)
    cp.add_box("ArchHallBody", (ax, ay, 3.85), (7.0, 7.6, 5.80), (0, 0, 0), mat_earth, c_cor, bevel=0.04)
    for sx in (-3.5, 0.0, 3.5):
        cp.add_box(f"ArchPost_{sx:+.1f}", (ax + sx, ay - 3.82, 3.85), (0.28, 0.28, 5.80), (0, 0, 0), mat_wood, c_cor, bevel=0.015)
    for bz in (3.85, 6.65):
        cp.add_box(f"ArchBelt_{bz:.1f}", (ax, ay - 3.82, bz), (7.4, 0.26, 0.28), (0, 0, 0), mat_wood, c_cor, bevel=0.015)
    # Dark slatted windows on ground & 2nd floor
    mat_blk = bpy.data.materials.new("P15_WinDark")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.012, 0.012, 1.0)
    cp.add_box("ArchWin1", (ax - 1.5, ay - 3.82, 2.35), (1.35, 0.24, 1.15), (0, 0, 0), mat_blk, c_cor, bevel=0.0)
    cp.add_box("ArchWin2", (ax - 1.5, ay - 3.82, 5.15), (1.35, 0.24, 1.15), (0, 0, 0), mat_blk, c_cor, bevel=0.0)
    cp.add_box("ArchAwning",(ax + 1.5, ay - 4.15, 5.15), (1.35, 0.85, 0.08), (-35, 0, 0), mat_wood, c_cor, bevel=0.01)
    cp.build_thick_thatch_roof("ArchHallRoof", (ax, ay, 0.96), 7.8, 8.2, 5.85, 5.85, 0.0, mat_tile, mat_wood, c_cor, gable=True, ridge_h=2.15, eave_overhang=0.95)

    # 4. Courtyard Bronze Dings, Towering Pines & Bamboo Groves Behind the Corridor!
    cp.build_hero_bronze_brazier("P15_Ding1", (-0.2, -0.4, 0.0), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P15_Ding2", ( 5.2,  0.4, 0.0), 0.95, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P15_Ding3", ( 8.8,  0.6, 0.96), 0.82, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)

    for i, (k, loc, sc) in enumerate([
        ("tree1", (-2.2, 11.5, 0.0), 2.15), ("tree2", (3.8, 12.2, 0.0), 2.05),
        ("tree1", (11.5, 11.8, 0.0), 2.15), ("tree2", (-9.5, 11.2, 0.0), 1.95),
    ]):
        cc0.spawn(k, f"P15_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(18):
        bx = rng.uniform(3.2, 7.5)
        by = rng.uniform(8.2, 9.4)
        cp.add_cyl(f"P15_Bamb_{i}", (bx, by, 0.0), (bx + rng.uniform(-0.2, 0.2), by, rng.uniform(4.5, 7.2)), 0.028, 0.016, mat_bamb, c_nat, 6)

    # 22.5mm Tranquil Courtyard Oblique Corridor Camera
    cam_d = bpy.data.cameras.new("P15_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 240.0
    cam_o = bpy.data.objects.new("P15_HeroCam", cam_d)
    cam_o.location = (-2.6, -7.85, 2.15)
    direction = Vector((1.6, 4.5, 2.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P15_编钟大堂通藏谱署东侧廊.jpg")
    out_blend = os.path.join(ZONES_DIR, "P15_编钟大堂通藏谱署东侧廊.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P15 v1 Cinema East Cloister Corridor & Bronze Spouts rendered: {out_jpg}")


if __name__ == "__main__":
    build_p15_scene()
