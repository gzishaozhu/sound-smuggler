# -*- coding: utf-8 -*-
"""
P05 西崖阴干窑洞连廊坡道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图绝壁双层窑洞与依崖斜坡茅草木楼梯连廊：
- 左侧巍峨层叠黄褐/灰褐石灰岩砂岩悬崖，开凿上下两层共 4 座幽深拱形陶范阴干窑洞
  （洞内设木陶范架、烧炭小窑、陶罐与升腾青烟）；
- 视觉核心焦点：从左下【收分夯土与块石角垛高台】腾空斜上至右上高崖的【重木茅草顶斜坡阶梯连廊】
  （粗木高脚支桩、阶梯木踏板与栏杆、悬挂竹帘、廊下炭火青铜炉与压石厚茅草斜顶）；
- 前景石阶入口、3 座青铜大鼎、木橇、柴垛、藤筐与陶罐，右侧远景雾霭峡谷绝壁与苍松！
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


def build_cliff_cave_arch(name, loc, w, h, mat_blk, mat_wood, mat_jar, cc0, col, rng):
    """Deep recessed arched kiln cave carved into cliff face with visible timber drying racks, jars & warm kiln bounce."""
    lx, ly, lz = loc
    cp.add_box(f"{name}_Recess", (lx, ly + 0.75, lz + h * 0.38), (w * 0.94, 1.4, h * 0.76), (0, 0, 0), mat_blk, col, bevel=0.0)
    cp.add_cyl(f"{name}_ArchTop", (lx, ly + 0.15, lz + h * 0.72), (lx, ly + 1.35, lz + h * 0.72), w * 0.47, w * 0.47, mat_blk, col, 14)
    for sx in (-w * 0.44, w * 0.44):
        cp.add_cyl(f"{name}_DoorP_{sx:+.1f}", (lx + sx, ly - 0.12, lz), (lx + sx, ly - 0.12, lz + h * 0.72), 0.12, 0.11, mat_wood, col, 7)
    cp.add_box(f"{name}_DoorL", (lx, ly - 0.12, lz + h * 0.72), (w * 0.96, 0.24, 0.22), (0, 0, 0), mat_wood, col, bevel=0.02)
    for sx in (-w * 0.30, w * 0.30):
        cp.add_cyl(f"{name}_RackP_{sx:+.1f}", (lx + sx, ly - 0.32, lz), (lx + sx, ly - 0.32, lz + h * 0.66), 0.055, 0.05, mat_wood, col, 6)
    for rz in (0.65, 1.35):
        cp.add_box(f"{name}_Shelf_{rz:.1f}", (lx, ly - 0.32, lz + rz), (w * 0.68, 0.45, 0.06), (0, 0, 0), mat_wood, col, bevel=0.01)
        for k in range(3):
            cc0.spawn("vase", f"{name}_Pot_{rz:.1f}_{k}", (lx - w * 0.22 + k * w * 0.22, ly - 0.32, lz + rz + 0.04),
                      scale=1.45, rot_deg=(0, 0, rng.uniform(0, 360)), col=col, mat_override=mat_jar)
    cp.add_safe_point_light(f"{name}_CaveGlow", (lx, ly - 0.55, lz + 1.4), 55.0, (1.0, 0.62, 0.28), 0.45, col)


def build_p05_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10501)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.55, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=20.0, mist_depth=92.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.46, exposure=0.05)

    c_clf = cp.make_col("P05_Cliff_Caves")
    c_cor = cp.make_col("P05_CoveredStairCorridor")
    c_prp = cp.make_col("P05_Kilns_Dings_Props")
    c_nat = cp.make_col("P05_Canyon_Trees_CC0")
    c_cam = cp.make_col("P05_Camera")

    mat_blk = bpy.data.materials.new("P05_CaveVoid")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.011, 0.010, 1.0)
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96

    # World-Space BOX PBR Materials
    mat_cliff  = cp.make_box_pbr_mat("P05_SandstoneClf", "cliff_side", scale=0.15, sat=0.62, val=0.62, rough_bias=0.06, bump_str=0.88, moss_tint=0.35, ao_strength=0.72, disp_scale=0.055)
    mat_stone  = cp.make_box_pbr_mat("P05_CycloStone",   "mossy_stone_wall", scale=0.44, sat=0.46, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.32, ao_strength=0.72, disp_scale=0.035)
    mat_earth  = cp.make_hero_rammed_earth_mat("P05_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_dirt   = cp.make_box_pbr_mat("P05_ForeDirt",     "stony_dirt_path", scale=0.42, sat=0.62, val=0.48, rough_bias=0.06, bump_str=0.80, moss_tint=0.28, ao_strength=0.70)
    mat_wood   = cp.make_box_pbr_mat("P05_DarkTimber",   "bark_brown_02", scale=0.56, sat=0.44, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("P05_CorridorTh",   "reed_roof_04", scale=0.52, sat=0.68, val=0.48, rough_bias=0.16, bump_str=0.95, moss_tint=0.22, ao_strength=0.74, disp_scale=0.055)
    mat_bronze = cp.make_sculpted_bronze_mat("P05_PatinaBronze")
    mat_jar    = cp.make_box_pbr_mat("P05_Stoneware",    "clay_plaster", scale=0.85, sat=0.65, val=0.30, hue=0.48, rough_bias=-0.18, bump_str=0.28)
    mat_mtn    = cp.make_box_pbr_mat("P05_FarCanyon",    "mud_forest", scale=0.14, sat=0.46, val=0.44, hue=0.55, rough_bias=0.18, bump_str=0.52, moss_tint=0.62, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P05")

    cc0 = cp.CC0Library()

    # 1. Foreground Dirt Yard + Towering Craggy Cliff Wall Hosting 2-Story Arched Cave Kilns!
    cp.add_box("ForeYardGround", (2.0, -2.0, -0.35), (46.0, 28.0, 0.70), (0, 0, 0), mat_dirt, c_clf, bevel=0.05)
    bm_cf = bmesh.new()
    bmesh.ops.create_grid(bm_cf, x_segments=48, y_segments=26, size=1.0)
    for v in bm_cf.verts:
        u = (v.co.x + 1.0) * 0.5  # X from -20 to +22
        w = (v.co.y + 1.0) * 0.5  # Z from -2 to +22
        wx = -20.0 + u * 42.0
        wz = -2.0 + w * 24.0
        wy = 12.0 + max(0.0, wx - 4.0) * 0.45 + 1.2 * math.sin(wx * 0.25 + wz * 0.35) + 0.6 * math.cos(wz * 1.2)
        v.co = Vector((wx, wy, wz))
    mcf = bpy.data.meshes.new("P05_MainCliffWall")
    bm_cf.to_mesh(mcf)
    bm_cf.free()
    ocf = bpy.data.objects.new("P05_MainCliffWall", mcf)
    for p in ocf.data.polygons:
        p.use_smooth = True
    ocf.data.materials.append(mat_cliff)
    cp.apply_weathering(ocf, strength=0.65, subdiv=1, tex_name="P05_CfD", ttype='VORONOI', scale=1.5)
    c_clf.objects.link(ocf)

    # 4 Deep Recessed Arched Cave Kilns (2 lower tier Z=2.1m, 2 upper tier Z=6.8m!)
    build_cliff_cave_arch("Cave_LowL", (-7.6, 11.4, 2.1), 4.6, 3.6, mat_blk, mat_wood, mat_jar, cc0, c_clf, rng)
    build_cliff_cave_arch("Cave_LowR", (-2.2, 11.6, 2.1), 4.2, 3.4, mat_blk, mat_wood, mat_jar, cc0, c_clf, rng)
    build_cliff_cave_arch("Cave_UpL",  (-7.4, 11.5, 6.8), 4.8, 3.8, mat_blk, mat_wood, mat_jar, cc0, c_clf, rng)
    build_cliff_cave_arch("Cave_UpR",  (-1.8, 11.8, 6.8), 4.4, 3.5, mat_blk, mat_wood, mat_jar, cc0, c_clf, rng)
    # Stone ledge walkway in front of upper caves
    cp.add_box("UpperCaveLedge", (-4.8, 10.2, 6.45), (12.5, 2.8, 0.72), (0, 0, 0), mat_cliff, c_clf, bevel=0.08)

    # 2. Foreground-Left Raised Rammed-Earth & Cyclopean Stone Forecourt Platform (Z=2.1m)!
    cp.add_box("ForeTerrace_Deck", (-4.8, 4.8, 1.05), (13.8, 11.2, 2.10), (0, 0, 0), mat_dirt, c_cor, bevel=0.05)
    cp.build_cyclopean_wall("ForeTerr_Base", (-9.8, -0.8), (2.2, -0.8), 0.0, 0.65, 0.72, mat_stone, c_cor, rng, course_h=0.25, block_w=0.62)
    cp.build_rammed_earth_wall("ForeTerr_EarthF", (-4.8, -0.7), (2.2, -0.7), 0.60, 1.50, 0.92, mat_earth, None, c_cor, rng, thatch_cap=False, erode_top=0.03)
    cp.build_cyclopean_wall("ForeTerr_Corner", (-5.1, -0.9), (-4.3, -0.9), 0.0, 2.18, 0.95, mat_stone, c_cor, rng, course_h=0.32, block_w=0.65)
    # Timber terrace railing around forecourt platform
    for rx in range(-4, 3):
        cp.add_box(f"TerrPost_{rx}", (rx, -0.45, 2.55), (0.14, 0.14, 1.05), (0, 0, 0), mat_wood, c_cor, bevel=0.01)
    cp.add_box("TerrRail1", (-1.0, -0.45, 2.95), (6.6, 0.12, 0.12), (0, 0, 0), mat_wood, c_cor, bevel=0.01)
    cp.add_box("TerrRail2", (-1.0, -0.45, 2.52), (6.6, 0.12, 0.12), (0, 0, 0), mat_wood, c_cor, bevel=0.01)

    # 3. HERO CENTERPIECE: Sloped Covered Thatched Wooden Stairway Corridor Climbing Diagonally Up the Cliff!
    # Lower horizontal entry porch pavilion on terrace (X in [-2.0, +2.4], Z=2.1m)
    cp.build_zhou_timber_shed("Corridor_EntryPorch", (0.2, 1.4, 2.10), 4.6, 3.6, 2.65, 2.65, 0.0,
                              mat_wood, mat_thatch, mat_stone, c_cor, n_cols_x=2, gable=True, ridge_h=1.25)

    # Diagonal rising covered stairway corridor from (X=2.2, Y=2.4, Z=2.1) up to (X=11.8, Y=8.6, Z=8.4)!
    p_bot = Vector((2.2, 2.4, 2.1))
    p_top = Vector((11.8, 8.6, 8.4))
    dv = p_top - p_bot
    L_cor = dv.length
    yaw_cor = math.degrees(math.atan2(dv.y, dv.x))
    pitch_cor = math.degrees(math.atan2(dv.z, math.hypot(dv.x, dv.y)))
    n_steps = 26
    for i in range(n_steps):
        pt = p_bot.lerp(p_top, i / (n_steps - 1))
        cp.add_box(f"CorStair_{i}", pt, (0.55, 2.6, 0.24), (0, 0, yaw_cor), mat_wood, c_cor, bevel=0.01)
    # Tall timber trestle stilts & stone cliff abutment supporting the elevated corridor!
    for k in range(6):
        pt = p_bot.lerp(p_top, (k + 0.5) / 6.0)
        for sgn in (-1, 1):
            nx = -math.sin(math.radians(yaw_cor)) * sgn * 1.25
            ny =  math.cos(math.radians(yaw_cor)) * sgn * 1.25
            cp.add_cyl(f"CorStilt_{k}_{sgn}", (pt.x + nx, pt.y + ny, -0.2), (pt.x + nx, pt.y + ny, pt.z + 2.65), 0.11, 0.095, mat_wood, c_cor, 8)
        # Diagonal rail beams & horizontal cross-braces
        cp.add_cyl(f"CorCross_{k}", (pt.x - 1.1, pt.y + 0.6, pt.z * 0.5), (pt.x + 1.1, pt.y - 0.6, pt.z * 0.5), 0.07, 0.07, mat_wood, c_cor, 6)
    # Sloped pitched shaggy thatch roof canopy covering the entire climbing stairway!
    mid_c = (p_bot + p_top) * 0.5 + Vector((0, 0, 3.05))
    cp.add_box("CorridorSlopedRoof", mid_c, (L_cor + 1.2, 3.6, 0.34), (0, -pitch_cor, yaw_cor), mat_thatch, c_cor, bevel=0.05)
    # Upper cliffside landing pavilion at the top of the corridor (Z=8.4m)!
    cp.add_box("UpperAbutment", (12.6, 9.4, 4.1), (4.8, 4.8, 8.4), (0, 0, 0), mat_stone, c_cor, bevel=0.08)
    cp.build_zhou_timber_shed("UpperCliffPav", (13.4, 9.8, 8.4), 5.2, 3.4, 2.55, 2.55, -24.0,
                              mat_wood, mat_thatch, mat_stone, c_cor, n_cols_x=3, gable=True, ridge_h=1.20)

    # 4. Storytelling Craft Props: 3 Patinated Bronze Dings, Blazing Corridor Braziers, Firewood, Baskets & Jars!
    for idx, (dx, dy) in enumerate([(-7.4, 2.8), (-5.2, 1.8), (-4.2, -0.4)]):
        cp.add_box(f"DPed_{idx}", (dx, dy, 2.28), (0.92, 0.92, 0.36), (0, 0, 0), mat_stone, c_prp, bevel=0.03)
        cp.build_hero_bronze_brazier(f"P05_Ding_{idx}", (dx, dy, 2.46), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P05_PorchFire", (1.2, 1.2, 2.10), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)
    cp.build_hero_bronze_brazier("P05_StairFire", (6.8, 5.2, 5.15), 0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)
    # Smoking outdoor kiln mouth at base of lower caves
    cp.add_cyl("CaveKiln1", (-7.2, 8.8, 2.1), (-7.2, 8.8, 3.6), 0.95, 0.45, mat_earth, c_prp, 12)
    cp.build_hero_bronze_brazier("CaveKilnFire", (-2.2, 8.8, 2.1), 0.65, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)

    # Stacked firewood, baskets & dark stoneware jars in foreground dirt yard!
    for row in range(3):
        for col_i in range(5 - row):
            ox = 1.6 + col_i * 0.16 + row * 0.08
            oz = 0.08 + row * 0.13
            cp.add_cyl(f"FW_{row}_{col_i}", (ox, -2.8, oz), (ox + 0.85, -3.4, oz), 0.068, 0.064, mat_wood, c_prp, 6)
    for i, bl in enumerate([(0.2, -3.6, 0.0), (0.8, -3.4, 0.0), (6.5, -1.2, 0.0)]):
        cp.build_woven_basket(f"P05_Bask_{i}", bl, 0.34, 0.42, mat_thatch, None, c_prp, filled=False)
    for i, jl in enumerate([(3.6, -2.8, 0.0), (4.1, -2.5, 0.0), (-8.2, 2.2, 2.1)]):
        cc0.spawn("vase", f"P05_Jar_{i}", jl, scale=1.85, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_jar)

    # 5. Distant Right Misty Canyon Cliffs & Grounded Cliff-Top Pines!
    cp.build_layered_mist_mountains(
        "P05_RightCanyon", (14.0, 58.0), (14.0, 76.0), -2.0,
        lambda x, y: (x - 14.0) * 0.36 + (y - 14.0) * 0.18 + 3.2 * math.sin(y * 0.14),
        mat_mtn, cc0, c_nat, rng, n_trees=22, mist_mat=mat_smoke
    )
    for i in range(12):
        cc0.spawn(rng.choice(["tree1", "tree2"]), f"P05_TopTree_{i}",
                  (rng.uniform(-12.0, 14.0), rng.uniform(13.5, 19.0), rng.uniform(13.5, 17.5)),
                  scale=rng.uniform(0.9, 1.45), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 21.5mm Dramatic 3/4 Cliffside Corridor Camera
    cam_d = bpy.data.cameras.new("P05_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("P05_HeroCam", cam_d)
    cam_o.location = (0.85, -9.85, 3.15)
    direction = Vector((1.65, 9.5, 4.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P05_西崖阴干窑洞连廊坡道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P05_西崖阴干窑洞连廊坡道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P05 v1 Cinema Cliffside Kiln Caves & Covered Stair Corridor rendered: {out_jpg}")


if __name__ == "__main__":
    build_p05_scene()
