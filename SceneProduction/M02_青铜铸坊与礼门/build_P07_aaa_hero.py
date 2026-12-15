# -*- coding: utf-8 -*-
"""
P07 破范场通库房与导声槽道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图山坡青铜导声水槽与阶梯石道：
- 右侧由高坡盘旋而下的宽阔湿润【青苔粗石板山阶】（石阶中段嵌有铆钉青铜声学盖板），右靠青苔干砌石护坡与山林；
- 核心视觉焦点：紧贴石阶左侧倾斜奔流而下的【带饕餮回纹厚边青铜 U 形导声水槽】
  （逐级青铜跌水堰口 + 晶莹涌动白沫流水，自上方高台闸口奔涌直入左前景！）；
- 高台之上屹立五开间重木【茅草水闸控制长亭】，台下为二级收分夯土与块石台基；
- 左侧下沉破范碾料小院：巨型青石碾盘与石碾磙、杠杆木碓与石臼、矿渣柴堆，极目远眺左侧青雾缭绕的苍翠山谷！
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


def build_p07_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10701)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.35, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=85.0,
                           mist_color=(0.76, 0.80, 0.79), mist_strength=0.46, exposure=0.05)

    c_ter = cp.make_col("P07_HillStairs_Terraces")
    c_chl = cp.make_col("P07_BronzeAcousticChannel")
    c_pav = cp.make_col("P07_UpperSluicePavilion")
    c_prp = cp.make_col("P07_StoneMills_Props")
    c_nat = cp.make_col("P07_MistValley_CC0")
    c_cam = cp.make_col("P07_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P07_MossStairStone", "monastery_stone_floor", scale=0.48, sat=0.48, val=0.56, rough_bias=-0.06, bump_str=0.76, wet_puddle=0.48, moss_tint=0.40, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("P07_CycloStone",     "mossy_stone_wall", scale=0.44, sat=0.46, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.42, ao_strength=0.72, disp_scale=0.035)
    mat_mill   = cp.make_box_pbr_mat("P07_MillLimestone",  "lichen_rock", scale=0.58, sat=0.36, val=0.92, rough_bias=0.02, bump_str=0.48, moss_tint=0.22)
    mat_earth  = cp.make_hero_rammed_earth_mat("P07_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_dirt   = cp.make_box_pbr_mat("P07_YardDirt",       "stony_dirt_path", scale=0.44, sat=0.66, val=0.48, rough_bias=0.04, bump_str=0.80, moss_tint=0.30, ao_strength=0.70)
    mat_wood   = cp.make_box_pbr_mat("P07_DarkTimber",     "bark_brown_02", scale=0.56, sat=0.44, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("P07_SluiceThatch",   "reed_roof_04", scale=0.52, sat=0.66, val=0.48, rough_bias=0.16, bump_str=0.95, moss_tint=0.25, ao_strength=0.74, disp_scale=0.055)
    mat_bronze = cp.make_sculpted_bronze_mat("P07_AcousticBronze")
    mat_mtn    = cp.make_box_pbr_mat("P07_MistMountain",   "mud_forest", scale=0.14, sat=0.62, val=0.44, hue=0.55, rough_bias=0.18, bump_str=0.50, moss_tint=0.78, ao_strength=0.48)
    mat_water  = cp.make_clear_shallow_water_mat("P07_ChannelWater", ripple_center=None, ripple_amp=0.28)
    mat_foam   = cp.make_box_pbr_mat("P07_WhiteFoam",      "lichen_rock", scale=1.40, sat=0.08, val=1.35, rough_bias=-0.10, bump_str=0.35)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P07")

    cc0 = cp.CC0Library()

    # 1. Left Lower Grinding Courtyard (Z=0.0) + Stepped Rammed-Earth Terraces + Right Mossy Stone Stairway Climbing Hillside!
    cp.add_box("LowerMillYard", (-4.8, 4.0, -0.35), (14.5, 28.0, 0.70), (0, 0, 0), mat_dirt, c_ter, bevel=0.04)
    # Right uphill sloped ground embankment BEHIND the cyclopean mossy stone retaining wall!
    cp.add_box("RightHillBank", (10.5, 10.0, 2.2), (10.0, 32.0, 7.6), (0, 0, 0), mat_dirt, c_ter, bevel=0.12)
    cp.build_cyclopean_wall("RightRetWall", (4.8, -6.0), (5.2, 22.0), 0.0, 6.2, 0.85, mat_stone, c_ter, rng, course_h=0.34, block_w=0.68)

    # Broad Mossy Stone Steps climbing from foreground (Y=-6.0, Z=0.0) up to Upper Sluice Deck (Y=16.0, Z=5.6m)!
    for i in range(24):
        t = i / 23.0
        sy = -5.8 + t * 21.8
        sx = 0.2 + t * 2.8
        sz = 0.14 + t * 5.45
        # Wider flat landing in foreground-mid with riveted bronze acoustic inspection plates!
        if 4 <= i <= 9:
            sz = 1.15
        cp.add_box(f"HillStep_{i}", (sx + 1.8, sy, sz * 0.5), (4.6, 1.05, sz), (0, 0, -8), mat_flag, c_ter, bevel=0.04)
    # Riveted patinated bronze acoustic floor inspection plates set into foreground landing!
    cp.add_box("BronzeFloorPlate1", (1.65, -0.65, 1.18), (1.85, 0.95, 0.06), (0, 0, -8), mat_bronze, c_chl, bevel=0.015)
    cp.add_box("BronzeFloorPlate2", (3.55, -0.92, 1.18), (1.75, 0.95, 0.06), (0, 0, -8), mat_bronze, c_chl, bevel=0.015)

    # Stepped Rammed-Earth Terraces Supporting the Upper Sluice Pavilion (Left-Center Back!)
    cp.add_box("MidTerr_Deck", (-1.8, 12.5, 1.25), (9.5, 8.5, 2.50), (0, 0, 0), mat_dirt, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("MidTerr_Wall", (-6.4, 8.2), (2.2, 8.2), 0.0, 2.55, 0.95, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.06)
    cp.add_box("UpTerr_Deck", (0.2, 18.0, 2.75), (12.0, 9.5, 5.50), (0, 0, 0), mat_dirt, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("UpTerr_Wall", (-4.2, 13.2), (2.2, 13.2), 2.45, 3.05, 0.95, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.06)
    cp.build_cyclopean_wall("UpTerr_StoneR", (0.2, 13.1), (4.6, 13.1), 2.45, 3.08, 0.85, mat_stone, c_ter, rng, course_h=0.32, block_w=0.65)

    # 2. HERO CENTERPIECE: Diagonal Carved Patinated-Bronze U-Shaped Acoustic Water Channel Cascading Down the Hillside!
    p_top = Vector((3.2, 15.8, 5.65))
    p_bot = Vector((-2.4, -7.2, 0.25))
    dv = p_top - p_bot
    L_ch = dv.length
    mid_ch = (p_top + p_bot) * 0.5
    yaw_ch = math.degrees(math.atan2(dv.y, dv.x))
    pitch_ch = math.degrees(math.atan2(dv.z, math.hypot(dv.x, dv.y)))
    nx = -math.sin(math.radians(yaw_ch))
    ny =  math.cos(math.radians(yaw_ch))

    # Solid stone foundation cradle under the entire sloped bronze aqueduct
    for i in range(18):
        pt = p_bot.lerp(p_top, i / 17.0)
        cp.add_box(f"ChCradle_{i}", (pt.x, pt.y, pt.z * 0.5 - 0.05), (1.45, 1.35, max(0.3, pt.z)), (0, 0, yaw_ch), mat_stone, c_chl, bevel=0.03)

    # Bronze U-channel floor + twin thick embossed side walls + rushing whitewater ribbon + stepped cascade baffles!
    cp.add_box("BronzeCh_Floor", (mid_ch.x, mid_ch.y, mid_ch.z + 0.08), (L_ch, 1.18, 0.16), (0, -pitch_ch, yaw_ch), mat_bronze, c_chl, bevel=0.02)
    for side in (-0.54, 0.54):
        cp.add_box(f"BronzeCh_Side_{side:+.2f}", (mid_ch.x + nx * side, mid_ch.y + ny * side, mid_ch.z + 0.36),
                   (L_ch, 0.18, 0.54), (0, -pitch_ch, yaw_ch), mat_bronze, c_chl, bevel=0.025)
    # Rushing sparkling water ribbon inside the bronze U-channel!
    cp.add_box("BronzeCh_Water", (mid_ch.x, mid_ch.y, mid_ch.z + 0.30), (L_ch, 0.88, 0.10), (0, -pitch_ch, yaw_ch), mat_water, c_chl, bevel=0.01)
    # 7 stepped acoustic water-weir foam cascades down the bronze trough!
    for k in range(7):
        pt = p_bot.lerp(p_top, (k + 0.6) / 7.5)
        cp.add_box(f"WeirStep_{k}", (pt.x, pt.y, pt.z + 0.34), (0.55, 0.84, 0.14), (0, -pitch_ch, yaw_ch), mat_foam, c_chl, bevel=0.04)

    # 3. Upper 5-Bay Heavy-Timber Thatched Sluice Control Pavilion Crowning the Top Terrace (Z=5.5m)!
    cp.build_zhou_timber_shed("P07_UpperSluicePav", (0.2, 17.5, 5.50), 10.6, 4.4, 3.15, 3.15, 4.0,
                              mat_wood, mat_thatch, mat_stone, c_pav, n_cols_x=5, gable=True, ridge_h=1.65)
    # Wooden sluice-gate winch mechanism visible inside open pavilion + front guardrail
    cp.add_box("PavRail", (0.2, 15.4, 6.45), (10.2, 0.12, 0.12), (0, 0, 4), mat_wood, c_pav, bevel=0.01)

    # 4. Left Lower Ore-Crushing Courtyard Props: Giant Circular Stone Roller Mill (石碾), Tilt-Hammer Mortar & Basins!
    # Giant circular stone mill table + heavy cylindrical stone grinding roller!
    mx, my = -4.2, 1.8
    cp.add_cyl("MillBase",  (mx, my, 0.0), (mx, my, 0.55), 0.72, 0.78, mat_stone, c_prp, 16)
    cp.add_cyl("MillTable", (mx, my, 0.52), (mx, my, 0.76), 1.05, 1.05, mat_mill, c_prp, 20)
    cp.add_cyl("MillRoll",  (mx - 0.15, my, 1.18), (mx + 0.65, my, 1.18), 0.42, 0.42, mat_mill, c_prp, 16)
    cp.add_cyl("MillPivot", (mx, my, 0.75), (mx, my, 1.28), 0.08, 0.08, mat_wood, c_prp, 8)
    # Foreground-left carved stone mortar basin & wooden lever tilt-hammer pestle (脚踏碓)!
    cp.add_cyl("StoneMortar", (-4.4, -2.6, 0.0), (-4.4, -2.6, 0.72), 0.52, 0.56, mat_mill, c_prp, 16)
    cp.add_cyl("LeverFulcrum",(-5.8, -2.6, 0.0), (-5.8, -2.6, 0.95), 0.10, 0.09, mat_wood, c_prp, 7)
    cp.add_cyl("LeverBeam",   (-6.6, -2.6, 0.72), (-4.4, -2.6, 0.96), 0.075, 0.068, mat_wood, c_prp, 7)
    cp.add_cyl("LeverPestle", (-4.4, -2.6, 0.94), (-4.4, -2.6, 0.48), 0.085, 0.075, mat_wood, c_prp, 8)
    # Additional stone mortar basins & wooden fence rail
    cp.add_cyl("Mortar2", (-2.8, 5.2, 0.0), (-2.8, 5.2, 0.62), 0.42, 0.45, mat_mill, c_prp, 14)

    # 5. Sweeping Misty Green Mountain Valley on Far Left & Dense Pines Behind Sluice Pavilion!
    cp.build_layered_mist_mountains(
        "P07_LeftMistValley", (-52.0, 26.0), (18.0, 88.0), -4.0,
        lambda x, y: max(0.0, (-6.0 - x) * 0.42) + (y - 18.0) * 0.24 + 3.4 * math.sin(x * 0.12) + 2.6 * math.cos(y * 0.11),
        mat_mtn, cc0, c_nat, rng, n_trees=38, mist_mat=mat_smoke
    )
    for i in range(14):
        tx = rng.uniform(-6.0, 12.0)
        ty = rng.uniform(20.0, 28.0)
        tz = rng.uniform(5.2, 8.5)
        cc0.spawn(rng.choice(["tree1", "tree2"]), f"P07_HillTree_{i}", (tx, ty, tz),
                  scale=rng.uniform(1.0, 1.75), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(16):
        cc0.spawn(rng.choice(["fern", "grass"]), f"P07_StairFern_{i}",
                  (rng.uniform(-1.5, 5.2), rng.uniform(-5.5, 12.0), rng.uniform(0.2, 3.2)),
                  scale=rng.uniform(0.65, 1.15), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 21.5mm Sweeping Diagonal Stair & Bronze Aqueduct Camera
    cam_d = bpy.data.cameras.new("P07_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("P07_HeroCam", cam_d)
    cam_o.location = (-0.85, -8.85, 2.55)
    direction = Vector((-0.65, 12.5, 4.15)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P07_破范场通库房与导声槽道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P07_破范场通库房与导声槽道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P07 v1 Cinema Bronze Acoustic Channel Stairway rendered: {out_jpg}")


if __name__ == "__main__":
    build_p07_scene()
