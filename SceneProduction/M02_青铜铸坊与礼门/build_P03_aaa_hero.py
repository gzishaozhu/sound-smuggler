# -*- coding: utf-8 -*-
"""
P03 漕溪东岸采石滩道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图石灰岩峡谷溪滩采石道与依崖悬山敞亭：
- 左侧清澈浅石溪流（水底乱石与涌动白沫水纹）+ 左侧陡峭苔石溪崖与崖顶苍松；
- 中轴砾石采石运石滩道（低矮原木护栏、石坯、木橇、远处分层采石场绝壁与木脚手架）；
- 右侧巍峨层叠石灰岩大峭壁下，建于【干砌块石基座 + 收分夯土高台】之上的【三连间阶梯式重木茅草采石督造敞亭】
  （木护栏、竹帘檐下遮阳、青铜柱脚套、石阶、台前 2 座青铜鼎与炭火炉）！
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


def build_p03_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10301)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.55, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=88.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.48, exposure=0.05)

    c_ter = cp.make_col("P03_Creek_Cliffs")
    c_pav = cp.make_col("P03_CliffsidePavilions")
    c_prp = cp.make_col("P03_QuarryProps_Dings")
    c_nat = cp.make_col("P03_Rocks_Trees_CC0")
    c_cam = cp.make_col("P03_Camera")

    # World-Space BOX PBR Materials
    mat_gravel = cp.make_box_pbr_mat("P03_GravelPath",   "stony_dirt_path", scale=0.44, sat=0.58, val=0.48, rough_bias=0.04, bump_str=0.80, wet_puddle=0.28, moss_tint=0.22, ao_strength=0.70)
    mat_cliff  = cp.make_box_pbr_mat("P03_LimestoneClf", "cliff_side", scale=0.16, sat=0.38, val=0.62, rough_bias=0.06, bump_str=0.88, moss_tint=0.38, ao_strength=0.72, disp_scale=0.055)
    mat_stone  = cp.make_box_pbr_mat("P03_CycloStone",   "mossy_stone_wall", scale=0.44, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.32, ao_strength=0.72, disp_scale=0.035)
    mat_earth  = cp.make_hero_rammed_earth_mat("P03_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("P03_DarkTimber",   "bark_brown_02", scale=0.56, sat=0.44, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("P03_ShaggyThatch", "reed_roof_04", scale=0.52, sat=0.68, val=0.48, rough_bias=0.16, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_blind  = cp.make_box_pbr_mat("P03_BambooBlind",  "reed_roof_04", scale=1.60, sat=0.72, val=0.48, rough_bias=0.16, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_bronze = cp.make_sculpted_bronze_mat("P03_PatinaBronze")
    mat_water  = cp.make_clear_shallow_water_mat("P03_CreekWater", ripple_center=None, ripple_amp=0.16)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P03")

    cc0 = cp.CC0Library()

    # 1. Left Shallow Mountain Creek + Center Gravel Quarry Towpath + Steep Limestone Gorge Walls!
    cp.add_box("CreekBed", (-6.2, 22.0, -0.75), (12.0, 96.0, 0.50), (0, 0, 0), mat_gravel, c_ter, bevel=0.0)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=32, y_segments=64, size=1.0)
    bmesh.ops.scale(bm_w, vec=(5.6, 48.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("P03_CreekWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("P03_CreekWater", mw)
    ow.location = (-5.8, 22.0, -0.25)
    ow.data.materials.append(mat_water)
    c_ter.objects.link(ow)

    # Center gravelly quarry road rising gently along the right bank (X in [-2.8, +14])
    cp.add_box("QuarryRoad", (5.5, 22.0, -0.10), (16.8, 96.0, 0.72), (0, 0, 0), mat_gravel, c_ter, bevel=0.08)

    # Towering Right Craggy Limestone Cliff Backdrop (X > 9.0) & Left Gorge Cliff Wall (X < -9.5)!
    bm_rc = bmesh.new()
    bmesh.ops.create_grid(bm_rc, x_segments=42, y_segments=24, size=1.0)
    for v in bm_rc.verts:
        u = (v.co.x + 1.0) * 0.5  # Y from -10 to +68
        w = (v.co.y + 1.0) * 0.5  # Z from -2 to +22
        wy = -10.0 + u * 78.0
        wz = -2.0 + w * 24.0
        wx = 9.2 - max(0.0, u - 0.55) * 14.0 + 1.2 * math.sin(wy * 0.22 + wz * 0.35) + 0.5 * math.cos(wz * 1.4)
        v.co = Vector((wx, wy, wz))
    mrc = bpy.data.meshes.new("P03_RightLimestoneCliff")
    bm_rc.to_mesh(mrc)
    bm_rc.free()
    orc = bpy.data.objects.new("P03_RightLimestoneCliff", mrc)
    for p in orc.data.polygons:
        p.use_smooth = True
    orc.data.materials.append(mat_cliff)
    cp.apply_weathering(orc, strength=0.65, subdiv=1, tex_name="P03_RCD", ttype='VORONOI', scale=1.5)
    c_ter.objects.link(orc)

    bm_lc = bmesh.new()
    bmesh.ops.create_grid(bm_lc, x_segments=36, y_segments=20, size=1.0)
    for v in bm_lc.verts:
        u = (v.co.x + 1.0) * 0.5
        w = (v.co.y + 1.0) * 0.5
        wy = -10.0 + u * 76.0
        wz = -2.0 + w * 18.0
        wx = -9.6 - 1.2 * math.sin(wy * 0.25) - w * 1.8
        v.co = Vector((wx, wy, wz))
    mlc = bpy.data.meshes.new("P03_LeftGorgeCliff")
    bm_lc.to_mesh(mlc)
    bm_lc.free()
    olc = bpy.data.objects.new("P03_LeftGorgeCliff", mlc)
    for p in olc.data.polygons:
        p.use_smooth = True
    olc.data.materials.append(mat_cliff)
    cp.apply_weathering(olc, strength=0.58, subdiv=1, tex_name="P03_LCD", ttype='VORONOI', scale=1.4)
    c_ter.objects.link(olc)

    # Organic misty tiered quarry mountain backdrop closing the gorge vista cleanly (NO flat wall top!)
    mat_mtn = cp.make_box_pbr_mat("P03_FarMtn", "mud_forest", scale=0.14, sat=0.44, val=0.44, hue=0.54, rough_bias=0.18, bump_str=0.52, moss_tint=0.58, ao_strength=0.48)
    cp.build_layered_mist_mountains(
        "P03_FarGorgeQuarry", (-24.0, 22.0), (42.0, 92.0), -1.0,
        lambda x, y: (y - 42.0) * 0.34 + 3.8 * math.sin(x * 0.16) + 2.4 * math.cos(x * 0.28),
        mat_mtn, cc0, c_nat, rng, n_trees=24, mist_mat=mat_smoke
    )

    # 2. HERO CENTERPIECE: 3-Bay Stepped Cliffside Zhou Thatched Quarry Inspection Pavilions on Stone/Rammed-Earth Terrace!
    # Lower cyclopean stone retaining base + battered rammed-earth terrace platform (Z=0.2..2.25m)
    cp.add_box("PavTerrace_Deck", (5.8, 5.2, 1.12), (6.4, 15.6, 2.25), (0, 0, 0), mat_stone, c_pav, bevel=0.04)
    cp.build_cyclopean_wall("PavTerr_BaseF", (2.6, -2.6), (2.6, 13.0), 0.1, 0.92, 0.72, mat_stone, c_pav, rng, course_h=0.28, block_w=0.64)
    cp.build_rammed_earth_wall("PavTerr_Earth1", (2.8,  0.2), (2.8, 6.4), 0.98, 1.28, 0.95, mat_earth, None, c_pav, rng, thatch_cap=False, erode_top=0.04)
    cp.build_rammed_earth_wall("PavTerr_Earth2", (2.8,  8.6), (2.8, 12.8), 0.98, 1.28, 0.95, mat_earth, None, c_pav, rng, thatch_cap=False, erode_top=0.04)
    # Stone stair flights climbing from quarry road up onto pavilion terrace!
    for sy_c in (-1.2, 7.5):
        for st in range(5):
            cp.add_box(f"TerrSt_{sy_c:+.1f}_{st}", (1.8 + st * 0.34, sy_c, 0.38 + st * 0.36), (0.38, 2.2, 0.38), (0, 0, 0), mat_stone, c_pav, bevel=0.025)
    # Timber terrace balustrade posts & rails
    for ty in range(-2, 13, 2):
        cp.add_box(f"BalPost_{ty}", (2.95, ty, 2.75), (0.14, 0.14, 1.05), (0, 0, 0), mat_wood, c_pav, bevel=0.01)
    for tz in (2.65, 3.12):
        cp.add_box(f"BalRail_{tz:.1f}", (2.95, 5.2, tz), (0.12, 15.2, 0.12), (0, 0, 0), mat_wood, c_pav, bevel=0.01)

    # 3 Stepped Gable Thatched Pavilions (Lower Front + Tall Center + Lower Rear — matching concept art 1:1!)
    cp.build_zhou_timber_shed("PavBay_Front",  (5.6,  0.4, 2.25), 5.2, 4.4, 2.95, 2.95, 0.0, mat_wood, mat_thatch, mat_stone, c_pav, n_cols_x=2, gable=True, ridge_h=1.35)
    cp.build_zhou_timber_shed("PavBay_Center", (5.6,  5.6, 2.25), 5.6, 5.2, 3.75, 3.75, 0.0, mat_wood, mat_thatch, mat_stone, c_pav, n_cols_x=2, gable=True, ridge_h=1.55)
    cp.build_zhou_timber_shed("PavBay_Rear",   (5.6, 11.0, 2.25), 5.0, 4.4, 2.85, 2.85, 0.0, mat_wood, mat_thatch, mat_stone, c_pav, n_cols_x=2, gable=True, ridge_h=1.30)
    # Hanging woven bamboo sun-blinds under front pavilion eaves!
    for by in (0.4, 5.6, 11.0):
        cp.add_box(f"BambooBlind_{by:.1f}", (3.25, by, 4.55), (0.06, 3.4, 0.85), (0, 0, 0), mat_blind, c_pav, bevel=0.008)

    # 3. Road Guardrails, Bronze Dings, Blazing Quarry Braziers, Cut Stone Blocks & Creek Boulders!
    for seg_y in (-3.2, 5.5, 14.5):
        cp.add_cyl(f"RoadPostA_{seg_y:+.1f}", (-2.2, seg_y, 0.0), (-2.2, seg_y, 0.92), 0.075, 0.07, mat_wood, c_prp, 6)
        cp.add_cyl(f"RoadPostB_{seg_y:+.1f}", (-2.2, seg_y + 3.2, 0.0), (-2.2, seg_y + 3.2, 0.92), 0.075, 0.07, mat_wood, c_prp, 6)
        cp.add_cyl(f"RoadRail1_{seg_y:+.1f}", (-2.2, seg_y, 0.72), (-2.2, seg_y + 3.2, 0.72), 0.055, 0.055, mat_wood, c_prp, 6)
        cp.add_cyl(f"RoadRail2_{seg_y:+.1f}", (-2.2, seg_y, 0.42), (-2.2, seg_y + 3.2, 0.42), 0.055, 0.055, mat_wood, c_prp, 6)

    # 2 Standing Bronze Dings on stone pedestals + 2 Glowing Quarry Braziers further along road!
    for idx, (dx, dy) in enumerate([(1.15, 5.8), (1.15, 9.6)]):
        cp.add_box(f"DingPed_{idx}", (dx, dy, 0.48), (1.05, 1.05, 0.48), (0, 0, 0), mat_stone, c_prp, bevel=0.03)
        cp.build_hero_bronze_brazier(f"P03_Ding_{idx}", (dx, dy, 0.72), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P03_RoadBraz1", ( 0.4, 17.5, 0.24), 0.85, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)
    cp.build_hero_bronze_brazier("P03_RoadBraz2", (-2.6, 24.5, 0.24), 0.82, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)

    # Cut quarry stone blocks & distant timber quarry scaffolding further down the canyon road!
    for i, (bx, by) in enumerate([(1.6, 1.6), (-1.2, 18.2), (-0.4, 21.5), (-1.8, 28.5)]):
        cp.add_box(f"CutBlock_{i}", (bx, by, 0.58), (0.95, 1.35, 0.68), (0, 0, rng.uniform(-15, 15)), mat_stone, c_prp, bevel=0.04)
    cp.build_zhou_timber_shed("FarQuarryScaff", (-0.8, 25.5, 0.25), 3.6, 2.8, 3.2, 3.2, 10.0, mat_wood, mat_wood, mat_stone, c_prp, n_cols_x=2)

    # 4. CC0 Photogrammetry Creek Boulders, Cliff Crags, Ferns & Cliff-Crest Pines!
    for i, (k, loc, sc, rot) in enumerate([
        ("boulder", (-6.2, -2.5, -0.35), 1.3, (0, 0,  22)),
        ("boulder", (-4.2,  3.5, -0.35), 1.1, (0, 0, -40)),
        ("boulder", (-7.4,  8.2, -0.30), 1.4, (0, 0,  65)),
        ("moss_rk", ( 8.8, -1.5,  2.2),  2.2, (0, 0, -35)),
        ("moss_rk", ( 9.2, 12.5,  5.5),  2.8, (0, 0, -52)),
        ("moss_rk", (-9.5,  5.5,  2.8),  2.5, (0, 0,  42)),
    ]):
        cc0.spawn(k, f"P03_Rock_{i}", loc, scale=sc, rot_deg=rot, col=c_nat,
                  mat_override=mat_cliff)
    for i in range(18):
        tx = rng.uniform(7.5, 13.5) if i < 12 else rng.uniform(-13.5, -8.5)
        ty = rng.uniform(0.0, 48.0)
        tz = rng.uniform(10.5, 16.5) if i < 12 else rng.uniform(6.5, 11.5)
        cc0.spawn(rng.choice(["tree1", "tree2"]), f"P03_CliffTree_{i}", (tx, ty, tz),
                  scale=rng.uniform(0.9, 1.55), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(14):
        cc0.spawn(rng.choice(["fern", "grass"]), f"P03_Veg_{i}",
                  (rng.uniform(-3.5, 3.8), rng.uniform(-5.5, 12.0), 0.25),
                  scale=rng.uniform(0.65, 1.15), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 21.5mm Scenic Gorge Road Perspective Camera
    cam_d = bpy.data.cameras.new("P03_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("P03_HeroCam", cam_d)
    cam_o.location = (-1.65, -7.85, 2.35)
    direction = Vector((1.85, 12.0, 3.45)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P03_漕溪东岸采石滩道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P03_漕溪东岸采石滩道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P03 v1 Cinema East Bank Quarry Gorge Road rendered: {out_jpg}")


if __name__ == "__main__":
    build_p03_scene()
