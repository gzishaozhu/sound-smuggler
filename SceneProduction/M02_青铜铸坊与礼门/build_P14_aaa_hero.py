# -*- coding: utf-8 -*-
"""
P14 折壁登台编钟石阶 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图斜倚夯土崇台的大石阶与高台悬钟正堂：
- 苍茫斜阳照耀粗犷古朴的【水平夯层收分夯土高台墙】（带嵌入式十字穿木拉筋、青苔石块压顶与低矮苔石花坛基座）；
- 视觉核心焦点：紧贴夯土台壁斜坡而上的【宽阔青苔青石板登台大石阶】（厚重块石斜栏与方石望柱，
  阶下绿草蕨类、左前青铜大鼎、右前青铜水盆与小石碑！）；
- 高台之上屹立庄严【灰瓦重木编钟正堂】，敞廊正面显眼悬吊【两排共 6 枚绿锈周代青铜甬钟】！
- 左右苍劲古松与翠竹框景，背景烟雨远林！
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


def build_p14_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11401)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=32.0, sun_azim=-34.0, sun_energy=2.25, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=20.0, mist_depth=88.0,
                           mist_color=(0.80, 0.83, 0.81), mist_strength=0.38, exposure=0.04)

    c_ter = cp.make_col("P14_Terrace_Stairs")
    c_hal = cp.make_col("P14_UpperBellHall")
    c_prp = cp.make_col("P14_Dings_Bells")
    c_nat = cp.make_col("P14_Pines_Bamboo_CC0")
    c_cam = cp.make_col("P14_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P14_MossFlag",    "monastery_stone_floor", scale=0.46, sat=0.48, val=0.56, rough_bias=0.0, bump_str=0.76, moss_tint=0.32, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("P14_CycloStone",  "mossy_stone_wall", scale=0.44, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.36, ao_strength=0.72, disp_scale=0.035)
    mat_earth  = cp.make_hero_rammed_earth_mat("P14_TerrEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_dirt   = cp.make_box_pbr_mat("P14_ForeDirt",    "stony_dirt_path", scale=0.42, sat=0.60, val=0.48, rough_bias=0.06, bump_str=0.80, moss_tint=0.42, ao_strength=0.70)
    mat_wood   = cp.make_box_pbr_mat("P14_DarkTimber",  "bark_brown_02", scale=0.54, sat=0.42, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_tile   = cp.make_box_pbr_mat("P14_HallTile",    "clay_roof_tiles_02", scale=0.42, sat=0.18, val=0.44, rough_bias=0.04, bump_str=0.46)
    mat_bronze = cp.make_sculpted_bronze_mat("P14_PatinaBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P14")

    cc0 = cp.CC0Library()

    # 1. Foreground Courtyard + Monumental Diagonal Battered Rammed-Earth Terrace Wall (Z=0..4.4m)!
    cp.add_box("ForeGround", (0.0, 4.0, -0.30), (64.0, 56.0, 0.60), (0, 0, 0), mat_dirt, c_ter, bevel=0.0)
    cp.add_box("ForeFlagPath", (1.2, -3.5, 0.04), (5.5, 5.2, 0.08), (0, 0, -14), mat_flag, c_ter, bevel=0.02)

    # Diagonal main rammed-earth terrace wall sweeping across frame (yaw = +16°)
    tyaw = 16.0
    rz = math.radians(tyaw)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_t(x, y, z):
        return (x * ca - y * sa, 4.5 + x * sa + y * ca, z)

    cp.add_box("UpperTerrDeck", to_t(0.0, 6.2, 2.2), (32.0, 12.6, 4.4), (0, 0, tyaw), mat_flag, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("MainTerrEarth", to_t(-15.5, 0.0, 0)[:2], to_t(15.5, 0.0, 0)[:2], 0.0, 4.25, 1.35, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.04)
    cp.add_box("MainTerrCope", to_t(0.0, 0.0, 4.28), (31.4, 0.96, 0.36), (0, 0, tyaw), mat_stone, c_ter, bevel=0.04)
    # Embedded timber cross-anchors protruding subtly in the rammed-earth wall face (like concept art!)
    for tx in (0.5, 6.2):
        cp.add_box(f"EarthTieH_{tx:.1f}", to_t(tx, -0.62, 2.4), (2.2, 0.14, 0.14), (0, 0, tyaw), mat_wood, c_ter, bevel=0.01)
        cp.add_box(f"EarthTieV_{tx:.1f}", to_t(tx, -0.62, 2.4), (0.14, 0.14, 1.45), (0, 0, tyaw), mat_wood, c_ter, bevel=0.01)

    # Low mossy stone garden retaining curb along foreground base
    cp.build_cyclopean_wall("LowCurb_L", (-11.0, -0.8), (-4.2, -0.8), 0.0, 0.72, 0.65, mat_stone, c_ter, rng, course_h=0.26, block_w=0.62)
    cp.build_cyclopean_wall("LowCurb_R", (  3.6,  0.4), (12.0,  2.2), 0.0, 0.72, 0.65, mat_stone, c_ter, rng, course_h=0.26, block_w=0.62)

    # 2. HERO CENTERPIECE: Grand Diagonal Mossy Stone Staircase Climbing Up the Rammed-Earth Wall Face!
    # Runs from foreground-center (X=1.6, Y=-2.2, Z=0.0) diagonally left-up to (X=-4.6, Y=3.2, Z=4.3m)!
    p_bot = Vector((1.6, -2.2, 0.0))
    p_top = Vector((-4.6, 3.2, 4.35))
    dv = p_top - p_bot
    L_st = dv.length
    yaw_st = math.degrees(math.atan2(dv.y, dv.x))
    pitch_st = math.degrees(math.atan2(dv.z, math.hypot(dv.x, dv.y)))
    nx = -math.sin(math.radians(yaw_st))
    ny =  math.cos(math.radians(yaw_st))

    for i in range(18):
        t = i / 17.0
        pt = p_bot.lerp(p_top, t)
        cp.add_box(f"DiagStair_{i}", (pt.x, pt.y, pt.z * 0.5 + 0.10), (0.58, 2.65, max(0.24, pt.z + 0.20)),
                   (0, 0, yaw_st), mat_stone, c_ter, bevel=0.03)
    # Chunky sloped stone stair balustrades & square terminal stone newel posts!
    mid_st = (p_bot + p_top) * 0.5
    for side in (-1.45, 1.45):
        cp.add_box(f"StairBal_{side:+.2f}", (mid_st.x + nx * side, mid_st.y + ny * side, mid_st.z + 0.52),
                   (L_st + 0.4, 0.44, 0.68), (0, -pitch_st, yaw_st), mat_stone, c_ter, bevel=0.04)
        cp.add_box(f"NewelBot_{side:+.2f}", (p_bot.x + nx * side, p_bot.y + ny * side, 0.62), (0.52, 0.52, 1.24), (0, 0, yaw_st), mat_stone, c_ter, bevel=0.04)
        cp.add_box(f"NewelTop_{side:+.2f}", (p_top.x + nx * side, p_top.y + ny * side, 4.95), (0.52, 0.52, 1.15), (0, 0, yaw_st), mat_stone, c_ter, bevel=0.04)

    # 3. Elevated Grey-Tile Zhou Bell Hall Crowning the Terrace (with 2 Prominent Hanging Bronze Bell Racks!)
    hz = 4.40
    cp.build_zhou_timber_shed("P14_UpperBellHall", to_t(1.2, 5.2, hz), 14.5, 6.4, 3.85, 3.85, tyaw,
                              mat_wood, mat_tile, mat_stone, c_hal, n_cols_x=6, gable=True, ridge_h=2.35)
    cp.add_box("HallBackWall", to_t(1.2, 7.6, hz + 1.9), (13.6, 0.55, 3.8), (0, 0, tyaw), mat_earth, c_hal, bevel=0.02)
    # 2 Prominent Bronze Bell Racks visible right along the elevated hall front colonnade!
    cp.build_zhou_bell_rack_span("UpperBellRack_L", to_t(-4.2, 1.8, 0)[:2], to_t(-1.6, 1.8, 0)[:2], hz,
                                 tiers=[(2.35, 3, 0.58, 0.68)], mat_wood=mat_wood, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_prp)
    cp.build_zhou_bell_rack_span("UpperBellRack_R", to_t( 1.2, 1.8, 0)[:2], to_t( 3.8, 1.8, 0)[:2], hz,
                                 tiers=[(2.35, 3, 0.58, 0.68)], mat_wood=mat_wood, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_prp)

    # 4. Foreground Ritual Bronze Dings, Grounded Jian Water Basin, Framing Gnarled Pines & Ferns!
    cp.build_hero_bronze_brazier("P14_Ding_FGL", (-5.8, -1.65, 0.0), 1.08, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P14_Ding_UpR", to_t(8.2, 0.8, hz), 0.96, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.add_box("FG_BasinPlinth", (5.1, -0.35, 0.14), (1.28, 1.28, 0.28), (0, 0, -12), mat_stone, c_prp, bevel=0.03)
    cp.add_cyl("FG_BronzeBasin", (5.1, -0.35, 0.26), (5.1, -0.35, 0.78), 0.44, 0.58, mat_bronze, c_prp, 18)

    for i, (k, loc, sc, rot) in enumerate([
        ("tree1", (-9.5,  0.5, 0.4), 2.15, (0, 0,  28)),
        ("tree2", ( 9.8,  4.2, 4.2), 1.65, (0, 0, -42)),
        ("tree1", (-9.2, 12.5, 4.2), 1.85, (0, 0,  95)),
        ("tree2", ( 8.5, 14.5, 4.2), 1.75, (0, 0, -80)),
    ]):
        cc0.spawn(k, f"P14_Pine_{i}", loc, scale=sc, rot_deg=rot, col=c_nat)
    for i in range(22):
        cc0.spawn(rng.choice(["fern", "grass"]), f"P14_Veg_{i}",
                  (rng.uniform(-7.5, 7.5), rng.uniform(-3.8, 3.2), 0.05),
                  scale=rng.uniform(0.75, 1.35), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 22.5mm Monumental Low-Angle Staircase & Terrace Camera
    cam_d = bpy.data.cameras.new("P14_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("P14_HeroCam", cam_d)
    cam_o.location = (0.45, -8.85, 2.35)
    direction = Vector((-0.65, 5.5, 4.15)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P14_折壁登台编钟石阶.jpg")
    out_blend = os.path.join(ZONES_DIR, "P14_折壁登台编钟石阶.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P14 v1 Cinema Rammed-Earth Bell Terrace Stairs rendered: {out_jpg}")


if __name__ == "__main__":
    build_p14_scene()
