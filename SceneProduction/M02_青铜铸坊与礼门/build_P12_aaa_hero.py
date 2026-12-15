# -*- coding: utf-8 -*-
"""
P12 东苑石料通浅水方庭石道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图烟雨翠竹双溪石道与悬钟听水园门：
- 蜿蜒湿润青苔青石板石道，左右对称开凿【双侧青石砌山涧流水明渠】（晶莹跌水白沫、乱石苔岩与蕨草）；
- 左侧林间矗立一座【灰瓦重木悬钟小亭】，檐下悬吊 3 枚绿锈周代青铜甬钟，钟下正对一座承接山泉滴水的圆形石水钵！
- 右侧青石坪立一座【3 枚 L 形石编磬试音木架】；
- 正前横贯【灰瓦压顶水平夯土园墙】与敞开双扉木板的【灰瓦重木门楼】，透过敞门远眺内庭石径与远阁，
  四周古松苍竹（翠竹丛+CC0 苍树+苔岩）环绕烟雨天光！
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


def build_bamboo_grove(name, loc, n_stalks, mat_bamb, col, rng):
    lx, ly, lz = loc
    for i in range(n_stalks):
        ox, oy = rng.uniform(-0.85, 0.85), rng.uniform(-0.85, 0.85)
        h = rng.uniform(3.8, 6.2)
        cp.add_cyl(f"{name}_St_{i}", (lx + ox, ly + oy, lz),
                   (lx + ox + rng.uniform(-0.35, 0.35), ly + oy + rng.uniform(-0.35, 0.35), lz + h),
                   0.028, 0.016, mat_bamb, col, 6)


def build_p12_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11201)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.35, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=16.0, mist_depth=65.0,
                           mist_color=(0.76, 0.80, 0.78), mist_strength=0.44, exposure=0.04)

    c_pth = cp.make_col("P12_Path_TwinStreams")
    c_gat = cp.make_col("P12_GardenWall_Gate")
    c_prp = cp.make_col("P12_BellPav_QingRack")
    c_nat = cp.make_col("P12_Bamboo_Pines_CC0")
    c_cam = cp.make_col("P12_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P12_MossPath",     "monastery_stone_floor", scale=0.52, sat=0.52, val=0.56, rough_bias=-0.08, bump_str=0.76, wet_puddle=0.52, moss_tint=0.42, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("P12_StreamStone",  "mossy_stone_wall", scale=0.46, sat=0.48, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.48, ao_strength=0.72, disp_scale=0.035)
    mat_qing   = cp.make_box_pbr_mat("P12_LimestoneQing","lichen_rock", scale=0.68, sat=0.30, val=0.96, rough_bias=-0.02, bump_str=0.38, moss_tint=0.22)
    mat_earth  = cp.make_hero_rammed_earth_mat("P12_GardenEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("P12_DarkTimber",   "bark_brown_02", scale=0.56, sat=0.44, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_tile   = cp.make_box_pbr_mat("P12_GardenTile",   "clay_roof_tiles_02", scale=0.50, sat=0.18, val=0.44, rough_bias=0.04, bump_str=0.45)
    mat_bronze = cp.make_sculpted_bronze_mat("P12_PatinaBronze")
    mat_rope   = cp.make_box_pbr_mat("P12_HempRope",     "reed_roof_04", scale=1.50, sat=0.70, val=0.84, rough_bias=0.18, bump_str=0.40)
    mat_bamb   = cp.make_box_pbr_mat("P12_GreenBamboo",  "moss_wood", scale=1.20, sat=0.86, val=0.42, hue=0.56, rough_bias=-0.12, bump_str=0.25)
    mat_water  = cp.make_clear_shallow_water_mat("P12_StreamWater", ripple_center=None, ripple_amp=0.18)
    mat_foam   = cp.make_box_pbr_mat("P12_CascadeFoam",  "lichen_rock", scale=1.40, sat=0.08, val=1.35, rough_bias=-0.10, bump_str=0.35)

    cc0 = cp.CC0Library()

    # 1. Winding Mossy Flagstone Path Flanked by Twin Bubbling Stone-Curbed Mountain Streams!
    cp.add_box("StreamBedAll", (0.0, 4.0, -0.55), (34.0, 36.0, 0.50), (0, 0, 0), mat_stone, c_pth, bevel=0.0)
    cp.add_box("TwinStreamWater", (0.0, 3.0, -0.22), (18.0, 26.0, 0.04), (0, 0, 0), mat_water, c_pth, bevel=0.0)
    # Central winding flagstone walkway (X in [-1.5, +1.5]) + outer mossy stone garden banks (X < -3.0, X > +3.0)
    for i in range(18):
        sy = -7.5 + i * 0.95
        sx = 0.45 * math.sin(sy * 0.28)
        cp.add_box(f"PathDeck_{i}", (sx, sy, -0.04), (2.75, 0.98, 0.42), (0, 0, math.degrees(0.12 * math.cos(sy * 0.28))), mat_flag, c_pth, bevel=0.04)
    cp.add_box("OuterBank_Left",  (-8.5, 4.0, 0.02), (10.5, 28.0, 0.62), (0, 0, 0), mat_flag, c_pth, bevel=0.06)
    cp.add_box("OuterBank_Right", ( 8.5, 4.0, 0.02), (10.5, 28.0, 0.62), (0, 0, 0), mat_flag, c_pth, bevel=0.06)
    # Tiny foaming stone cascade weirs in left & right foreground streams!
    for side in (-1, 1):
        cp.add_box(f"StreamWeir_{side}", (side * 2.25, -3.2, -0.18), (1.35, 0.42, 0.24), (0, 0, 0), mat_foam, c_pth, bevel=0.05)

    # 2. HERO MID-LEFT: Covered Grey-Tile Bell Pavilion Suspending 3 Bronze Yongzhong Bells Over a Stone Water Basin!
    cp.add_box("BellPav_Plinth", (-4.4, 2.2, 0.38), (3.2, 1.8, 0.28), (0, 0, 12), mat_stone, c_prp, bevel=0.03)
    for sx in (-1.15, 1.15):
        cp.add_box(f"BellPav_Post_{sx:+.1f}", (-4.4 + sx, 2.2, 1.68), (0.20, 0.20, 2.35), (0, 0, 12), mat_wood, c_prp, bevel=0.015)
        cp.add_cyl(f"BellPav_Strut_{sx:+.1f}", (-4.4 + sx * 1.18, 1.55, 0.52), (-4.4 + sx, 2.2, 1.45), 0.055, 0.05, mat_wood, c_prp, 6)
    cp.add_box("BellPav_Beam", (-4.4, 2.2, 2.75), (3.1, 0.22, 0.22), (0, 0, 12), mat_wood, c_prp, bevel=0.015)
    cp.build_thick_thatch_roof("BellPav_Roof", (-4.4, 2.2, 0.52), 3.3, 1.9, 2.35, 2.35, 12.0, mat_tile, mat_wood, c_prp, gable=True, ridge_h=0.68, eave_overhang=0.25)
    for k, bx in enumerate((-5.15, -4.40, -3.65)):
        cp.build_yongzhong_bell(f"GardenBell_{k}", (bx, 2.2, 2.65), 0.58, 12.0, mat_bronze, mat_wood, c_prp, hang_h=0.35)
    cp.add_cyl("BellWaterBasin", (-4.4, 2.2, 0.50), (-4.4, 2.2, 1.02), 0.36, 0.44, mat_stone, c_prp, 14)

    # HERO MID-RIGHT: 3-Stone Limestone Qing Chime Rack on Right Bank!
    cp.build_chime_rack("P12_RightQingRack", (3.85, -1.65, 0.32), 2.35, -36.0, 3, mat_wood, mat_rope, mat_qing, c_prp, height=1.68)

    # 3. Tile-Capped Horizontal-Strata Rammed-Earth Garden Wall + Open Covered Grey-Tile Portal Gate!
    wy = 7.4
    for side, x0, x1 in (("L", -14.0, -1.45), ("R", 2.55, 14.0)):
        cp.build_cyclopean_wall(f"GWallBase_{side}", (x0, wy), (x1, wy), 0.0, 0.72, 0.72, mat_stone, c_gat, rng, course_h=0.26, block_w=0.60)
        cp.build_rammed_earth_wall(f"GWallEarth_{side}", (x0, wy), (x1, wy), 0.68, 2.25, 0.65, mat_earth, None, c_gat, rng, thatch_cap=False, erode_top=0.02)
        cp.add_box(f"GWallTileCap_{side}", ((x0 + x1) * 0.5, wy, 3.02), (x1 - x0 + 0.2, 0.96, 0.26), (0, 0, 0), mat_tile, c_gat, bevel=0.04)

    # Open Covered Grey-Tile Zhou Garden Portal Gate (X in [-1.45, +2.55])!
    gx = 0.55
    for sx in (-1.95, 1.95):
        cp.add_box(f"GPost_{sx:+.1f}", (gx + sx, wy, 1.95), (0.34, 0.34, 3.9), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
        cp.add_box(f"GBrzBase_{sx:+.1f}", (gx + sx, wy, 0.35), (0.42, 0.42, 0.46), (0, 0, 0), mat_bronze, c_gat, bevel=0.02)
    cp.add_box("GLintel", (gx, wy, 3.65), (4.65, 0.38, 0.38), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GOpenDoor", (gx - 1.55, wy + 0.55, 1.75), (0.14, 1.35, 3.25), (0, 0, 14), mat_wood, c_gat, bevel=0.015)
    cp.build_thick_thatch_roof("GGateRoof", (gx, wy, 0.0), 4.8, 2.2, 3.92, 3.92, 0.0, mat_tile, mat_wood, c_gat, gable=True, ridge_h=1.15, eave_overhang=0.45)

    # Distant Inner Courtyard & Second Garden Gate Visible Through the Open Portal!
    cp.add_box("InnerCourtPath", (0.55, 14.5, -0.05), (14.0, 14.0, 0.42), (0, 0, 0), mat_flag, c_gat, bevel=0.02)
    cp.build_zhou_timber_shed("FarInnerGate", (2.2, 18.5, 0.2), 5.2, 3.2, 3.2, 3.2, 0.0, mat_wood, mat_tile, mat_stone, c_gat, n_cols_x=2, gable=True, ridge_h=1.15)

    # 4. Lush Bamboo Groves, Mossy Garden Boulders, Ferns & Gnarled Pines Framing the Shot!
    build_bamboo_grove("Bamboo_LeftFG",  (-6.2, -1.5, 0.3), 18, mat_bamb, c_nat, rng)
    build_bamboo_grove("Bamboo_LeftMid", (-2.6,  5.5, 0.3), 12, mat_bamb, c_nat, rng)
    build_bamboo_grove("Bamboo_RightFG", ( 6.4,  2.2, 0.3), 18, mat_bamb, c_nat, rng)
    for i, (k, loc, sc, rot) in enumerate([
        ("moss_rk", (-4.8, -3.5, 0.1), 1.3, (0, 0,  22)),
        ("moss_rk", ( 5.4, -3.2, 0.1), 1.4, (0, 0, -35)),
        ("boulder", (-1.8,  4.8, 0.1), 1.1, (0, 0,  15)),
        ("moss_rk", (-5.5,  9.5, 2.2), 2.4, (0, 0,  40)),
        ("tree1",   (-4.8,  9.2, 0.4), 1.85, (0, 0,  35)),
        ("tree2",   ( 5.8,  2.5, 0.4), 1.65, (0, 0, -45)),
        ("tree1",   ( 6.8, 12.5, 0.4), 1.95, (0, 0,  80)),
        ("tree2",   (-1.5, 16.5, 0.4), 1.75, (0, 0, -25)),
    ]):
        cc0.spawn(k, f"P12_Nat_{i}", loc, scale=sc, rot_deg=rot, col=c_nat)
    for i in range(20):
        cc0.spawn(rng.choice(["fern", "grass"]), f"P12_Fern_{i}",
                  (rng.uniform(-5.5, 5.5), rng.uniform(-5.5, 6.2), 0.30),
                  scale=rng.uniform(0.75, 1.25), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 22.5mm Tranquil Garden Stone Path Camera
    cam_d = bpy.data.cameras.new("P12_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 220.0
    cam_o = bpy.data.objects.new("P12_HeroCam", cam_d)
    cam_o.location = (0.05, -6.85, 1.95)
    direction = Vector((0.35, 7.5, 1.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P12_东苑石料通浅水方庭石道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P12_东苑石料通浅水方庭石道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P12 v1 Cinema East Garden Twin-Stream Stone Path rendered: {out_jpg}")


if __name__ == "__main__":
    build_p12_scene()
