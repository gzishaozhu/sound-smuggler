# -*- coding: utf-8 -*-
"""
Z15 东溪采石场与粗凿石坯坡 · v3 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库彻底重构：
- 真实陡峭青雾峡谷与层叠林山（CC0 实拍悬崖 + 松林 + 柔雾层，彻底消除圆球山与右下角白缝）；
- 高耸明朗灰赭色石灰岩采石大崖壁（rock_face_03 + CC0 coastal_cliff_01 + 崖顶苍松）；
- 3 级干砌块石台地（真实逐块倒角石砌挡墙）+ 滚木运石斜道 + 巨石吊架 + 二层木绞车塔 + 夯土工坊屋；
- 3 座重木斜坡茅草采石敞棚（石柱础+斜撑+椽木+无缝厚茅草）+ 前景凿石木桌/石桌/木槌 + 真实炭火青铜鼎火盆！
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


def build_roller_ramp(name, p_bot, p_top, width, mat_wood, mat_stone, mat_rope, col, with_block=True):
    v1, v2 = Vector(p_bot), Vector(p_top)
    dv = v2 - v1
    L = dv.length
    fwd = dv.normalized()
    side = Vector((-fwd.y, fwd.x, 0)).normalized()
    # Twin side stringer logs + support trestle posts
    for sgn in (-1, 1):
        off = side * (sgn * width * 0.48)
        cp.add_cyl(f"{name}_Rail_{sgn}", v1 + off, v2 + off, 0.085, 0.080, mat_wood, col, 8)
        for k in range(1, 5):
            pt = v1.lerp(v2, k / 5.0) + off
            cp.add_cyl(f"{name}_Post_{sgn}_{k}", (pt.x, pt.y, pt.z - 4.2), pt, 0.068, 0.062, mat_wood, col, 7)
    # Tightly spaced log rollers
    n_roll = max(10, int(L / 0.34))
    for i in range(n_roll + 1):
        c = v1.lerp(v2, i / n_roll) + Vector((0, 0, 0.05))
        cp.add_cyl(f"{name}_Roll_{i}", c - side * (width * 0.56), c + side * (width * 0.56),
                   0.062, 0.058, mat_wood, col, 7)
    if with_block:
        # Heavy rope-lashed dressed limestone block mid-haul
        bc = v1.lerp(v2, 0.42) + Vector((0, 0, 0.48))
        pitch = -math.asin(max(-0.99, min(0.99, fwd.z)))
        yaw = math.atan2(fwd.y, fwd.x)
        blk = cp.add_box(f"{name}_QuarryBlock", bc, (1.28, 0.96, 0.78),
                         (0, math.degrees(pitch), math.degrees(yaw)), mat_stone, col, bevel=0.05)
        cp.apply_weathering(blk, strength=0.045, subdiv=1, tex_name=f"{name}_BlkD", scale=0.38)
        # Hauling rope up to winch tower
        cp.add_cyl(f"{name}_HaulRope", bc + fwd * 0.62, v2 + Vector((0, 0, 0.8)), 0.020, 0.020, mat_rope, col, 6)


def build_plank_stair(name, p_bot, p_top, width, mat_wood, col):
    v1, v2 = Vector(p_bot), Vector(p_top)
    dv = v2 - v1
    L = dv.length
    fwd = dv.normalized()
    side = Vector((-fwd.y, fwd.x, 0)).normalized()
    yaw = math.degrees(math.atan2(fwd.y, fwd.x))
    for sgn in (-1, 1):
        off = side * (sgn * width * 0.46)
        cp.add_cyl(f"{name}_Str_{sgn}", v1 + off, v2 + off, 0.08, 0.08, mat_wood, col, 7)
    n_st = max(8, int(L / 0.30))
    for i in range(n_st + 1):
        c = v1.lerp(v2, i / n_st) + Vector((0, 0, 0.04))
        cp.add_box(f"{name}_Tread_{i}", c, (0.26, width * 1.04, 0.06), (0, 0, yaw), mat_wood, col, bevel=0.01)


def build_rope_fence(name, pts, mat_wood, mat_rope, col):
    for i, p in enumerate(pts):
        cp.add_cyl(f"{name}_Post_{i}", (p[0], p[1], p[2] - 0.25), (p[0], p[1], p[2] + 0.98),
                   0.058, 0.050, mat_wood, col, 7)
        if i > 0:
            p0 = pts[i - 1]
            # Slightly sagging catenary rope in 4 segments
            for s in range(4):
                t0, t1 = s / 4.0, (s + 1) / 4.0
                sag0 = -0.14 * math.sin(math.pi * t0)
                sag1 = -0.14 * math.sin(math.pi * t1)
                a = Vector(p0).lerp(Vector(p), t0) + Vector((0, 0, 0.84 + sag0))
                b = Vector(p0).lerp(Vector(p), t1) + Vector((0, 0, 0.84 + sag1))
                cp.add_cyl(f"{name}_Rope_{i}_{s}", a, b, 0.018, 0.018, mat_rope, col, 5)


def build_z15_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(1503)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=68.0, sun_elev=35.0, sun_azim=-34.0, sun_energy=1.45,
                                 preset="misty_valley", sky_sat=0.34, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=90.0,
                           mist_color=(0.64, 0.69, 0.69), mist_strength=0.56, exposure=0.04)

    c_ter = cp.make_col("Z15_Terrain_Cliffs")
    c_str = cp.make_col("Z15_Terraces_Sheds")
    c_prp = cp.make_col("Z15_Props_Tools")
    c_nat = cp.make_col("Z15_Nature_CC0")
    c_cam = cp.make_col("Z15_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials (59 PBR library + AO + Displacement!)
    mat_cliff  = cp.make_box_pbr_mat("Z15_LimestoneCliff", "cliff_side", scale=0.18, sat=0.44, val=0.68, rough_bias=0.06, bump_str=0.88, moss_tint=0.38, ao_strength=0.74, disp_scale=0.065)
    mat_stone  = cp.make_box_pbr_mat("Z15_CyclopeanStone", "mossy_stone_wall", scale=0.44, sat=0.44, val=0.66, rough_bias=0.04, bump_str=0.84, moss_tint=0.36, ao_strength=0.72, disp_scale=0.035)
    mat_block  = cp.make_box_pbr_mat("Z15_QuarrySlab",     "rock_face", scale=0.55, sat=0.32, val=0.72, rough_bias=0.04, bump_str=0.82, moss_tint=0.16, ao_strength=0.70, disp_scale=0.025)
    mat_ground = cp.make_box_pbr_mat("Z15_QuarryDirt",     "stony_dirt_path", scale=0.42, sat=0.64, val=0.52, rough_bias=0.02, bump_str=0.80, wet_puddle=0.20, moss_tint=0.20, ao_strength=0.70)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z15_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.38, sat=0.72, val=0.62, ground_z=2.5, disp_scale=0.035)
    mat_wood   = cp.make_box_pbr_mat("Z15_WeatheredWood",  "bark_brown_02", scale=0.54, sat=0.44, val=0.30, rough_bias=0.08, bump_str=0.78, ao_strength=0.72)
    mat_thatch = cp.make_box_pbr_mat("Z15_ShaggyThatch",   "reed_roof_04", scale=0.54, sat=0.68, val=0.50, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_rope   = cp.make_box_pbr_mat("Z15_HempRope",       "reed_roof_04", scale=1.50, sat=0.68, val=0.54, rough_bias=0.16, bump_str=0.72, ao_strength=0.64)
    mat_bronze = cp.make_sculpted_bronze_mat("Z15_PatinaBronze")
    mat_mtn    = cp.make_box_pbr_mat("Z15_ForestMountain", "mud_forest", scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.70, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z15")

    cc0 = cp.CC0Library()

    # 1. Foreground Quarry Yard Floor (extends deep right & down so ZERO sky gaps!)
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=44, y_segments=38, size=1.0)
    for v in bm_g.verts:
        wx = -10.0 + (v.co.x + 1.0) * 18.0   # -10 .. +26
        wy = -16.0 + (v.co.y + 1.0) * 20.0   # -16 .. +24
        wz = 0.0
        # Cliff drop-off on far left gorge side (X < -6.5)
        if wx < -6.2:
            wz = -0.8 * ((-6.2 - wx) ** 1.35)
        # Gentle rise on far right toward quarry cliff
        if wx > 9.5:
            wz += (wx - 9.5) * 0.25
        wz += 0.06 * math.sin(wx * 0.7) * math.cos(wy * 0.6)
        v.co = Vector((wx, wy, wz))
    mg = bpy.data.meshes.new("Z15_YardGround")
    bm_g.to_mesh(mg)
    bm_g.free()
    og = bpy.data.objects.new("Z15_YardGround", mg)
    for p in og.data.polygons:
        p.use_smooth = True
    og.data.materials.append(mat_ground)
    c_ter.objects.link(og)

    # 2. Towering Craggy Limestone Quarry Cliff Wall (back & right side, extending Z=-8..+26!)
    bm_cf = bmesh.new()
    bmesh.ops.create_grid(bm_cf, x_segments=52, y_segments=30, size=1.0)
    for v in bm_cf.verts:
        u = (v.co.x + 1.0) * 0.5  # 0..1 along cliff sweep from center-left to foreground-right
        w = (v.co.y + 1.0) * 0.5  # 0 bottom .. 1 top
        # Curved quarry cliff sweep wrapping behind upper sheds and around right side
        ang = math.radians(-18.0 + u * 102.0)  # wraps from back-left (-18°) around to right (+84°)
        wx = -6.0 + u * 30.0
        wy = 18.5 - max(0.0, u - 0.55) * 32.0 + math.sin(u * 9.0) * 1.4
        wz = -6.0 + w * 31.0
        # Stepped horizontal limestone quarry benches & jagged crags
        strata = math.sin(wz * 1.45) * 0.55 + math.cos(wx * 0.65 + wz * 0.5) * 0.85
        wy += strata * (0.4 + 0.6 * w)
        if u > 0.68:
            wx = 11.5 + (1.0 - (u - 0.68) / 0.32) * 3.5 + strata * 0.6
            wy = 16.0 - ((u - 0.68) / 0.32) * 30.0
        v.co = Vector((wx, wy, wz))
    mcf = bpy.data.meshes.new("Z15_LimestoneCliffMain")
    bm_cf.to_mesh(mcf)
    bm_cf.free()
    ocf = bpy.data.objects.new("Z15_LimestoneCliffMain", mcf)
    for p in ocf.data.polygons:
        p.use_smooth = True
    ocf.data.materials.append(mat_cliff)
    cp.apply_weathering(ocf, strength=0.65, subdiv=1, tex_name="Z15_CfDisp", ttype='VORONOI', scale=1.6)
    c_ter.objects.link(ocf)

    # Layer real photogrammetry CC0 crags onto the limestone cliff & foreground left cliff drop (measured native scales!)
    cliff_placements = [
        ("cliff",   ( 4.0, 21.5,  6.5), 0.36, (0, 0, -10)),
        ("cliff",   (16.5,  8.5,  4.5), 0.32, (0, 0, -82)),
        ("moss_rk", (-5.5, 16.5,  6.2), 2.8,  (0, 0,  22)),
        ("moss_rk", ( 2.5, 16.2,  8.5), 3.0,  (0, 0, -14)),
        ("moss_rk", (11.2, 13.5,  6.8), 3.2,  (0, 0, -52)),
        ("moss_rk", (12.8,  3.5,  3.2), 2.6,  (0, 0, -88)),
        ("moss_rk", (12.6, -5.5,  1.8), 2.4,  (0, 0, -96)),
        ("moss_rk", (-9.8, -2.5, -1.8), 2.2,  (0, 0,  35)),
        ("moss_rk", (-8.8, -9.2, -2.0), 2.0,  (0, 0,  18)),
        ("moss_rk", ( 8.8,  5.8,  2.8), 1.8,  (0, 0, -35)),
        ("boulder", ( 6.5, -5.8, -0.1), 1.1,  (0, 0,  40)),
        ("boulder", (-1.8, -6.4, -0.1), 1.1,  (0, 0,  12)),
        ("boulder", (-4.8, -8.6, -0.2), 1.3,  (0, 0,  75)),
    ]
    for idx, (k, loc, sc, rot) in enumerate(cliff_placements):
        cc0.spawn(k, f"Z15_Rock_{idx}", loc, scale=sc, rot_deg=rot, col=c_nat,
                  mat_override=mat_cliff)

    # 3. Dramatic Misty Left Gorge Valley & Layered Mountain Peaks (NO balloon spheres!)
    cp.build_layered_mist_mountains(
        "Z15_LeftGorgeWall", (-52.0, -13.0), (-8.0, 58.0), -10.0,
        lambda x, y: max(0.0, (-14.0 - x) * 0.62) + max(0.0, y - 10.0) * 0.14 + 3.2 * math.sin(y * 0.14) + 2.4 * math.cos(x * 0.18),
        mat_mtn, cc0, c_nat, rng, n_trees=34, mist_mat=mat_smoke
    )
    cp.build_layered_mist_mountains(
        "Z15_FarCanyonPeaks", (-62.0, 8.0), (42.0, 105.0), -6.0,
        lambda x, y: 12.0 + (y - 42.0) * 0.34 + 6.5 * math.sin(x * 0.11 + 0.6) + 4.2 * math.cos(x * 0.22),
        mat_mtn, cc0, c_nat, rng, n_trees=22, mist_mat=mat_smoke
    )
    # Pine & broadleaf forest crowning the quarry cliff crest (firmly embedded in top ridge!)
    for i in range(14):
        tx = rng.uniform(-6.0, 12.0)
        ty = rng.uniform(18.5, 22.5)
        tz = rng.uniform(16.2, 18.8)
        cc0.spawn(rng.choice(["pine", "tree1", "tree2", "shrub"]), f"Z15_CliffTree_{i}",
                  (tx, ty, tz), scale=rng.uniform(0.95, 1.55), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 4. Stepped Cyclopean Stone Quarry Terraces (Mid Z=2.6m, Upper Z=5.4m)
    # Mid Terrace platform
    cp.add_box("MidTerrace_Deck", (1.2, 6.2, 1.3), (15.5, 8.4, 2.6), (0, 0, 0), mat_ground, c_str, bevel=0.05)
    cp.build_cyclopean_wall("MidWall_Front", (-6.5, 2.0), (5.8, 2.0), 0.0, 2.65, 0.85, mat_stone, c_str, rng)
    cp.build_cyclopean_wall("MidWall_Left",  (-6.5, 2.0), (-6.5, 9.8), -1.0, 3.65, 0.85, mat_stone, c_str, rng)

    # Upper Terrace platform
    cp.add_box("UpTerrace_Deck", (3.8, 12.4, 4.0), (14.8, 6.8, 2.8), (0, 0, 0), mat_ground, c_str, bevel=0.05)
    cp.build_cyclopean_wall("UpWall_Front", (-3.5, 9.0), (11.0, 9.0), 2.55, 2.90, 0.85, mat_stone, c_str, rng)

    # 5. Mid-Left Weathered Rammed-Earth Quarry Blockhouse (with doorway, window & earth parapet!)
    bx, by, bz = -3.4, 6.4, 2.6
    cp.build_rammed_earth_wall("BH_FrontL", (bx - 2.3, by - 1.7), (bx - 0.55, by - 1.7), bz, 2.35, 0.52, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.04)
    cp.build_rammed_earth_wall("BH_FrontR", (bx + 0.55, by - 1.7), (bx + 2.3, by - 1.7), bz, 2.35, 0.52, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.04)
    cp.add_box("BH_Lintel", (bx, by - 1.7, bz + 2.02), (1.45, 0.56, 0.65), (0, 0, 0), mat_earth, c_str, bevel=0.03)
    cp.add_box("BH_DoorFrame", (bx, by - 1.72, bz + 1.68), (1.35, 0.62, 0.16), (0, 0, 0), mat_wood, c_str, bevel=0.01)
    mat_dark = bpy.data.materials.new("Z15_DarkVoid")
    mat_dark.use_nodes = True
    mat_dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.011, 0.010, 1.0)
    mat_dark.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96
    cp.add_box("BH_DarkVoid", (bx, by - 0.55, bz + 1.1), (3.4, 1.8, 2.0), (0, 0, 0), mat_dark, c_str, bevel=0.0)
    cp.build_rammed_earth_wall("BH_SideL", (bx - 2.2, by - 1.7), (bx - 2.2, by + 1.7), bz, 2.35, 0.50, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.04)
    cp.build_rammed_earth_wall("BH_SideR", (bx + 2.2, by - 1.7), (bx + 2.2, by + 1.7), bz, 2.35, 0.50, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.04)
    # Thick overhanging thatch/earth roof cap on blockhouse
    cp.build_thick_thatch_roof("BH_Roof", (bx, by, bz + 2.22), 4.6, 3.6, 0.25, 0.35, 0.0, mat_thatch, mat_wood, c_str, gable=False, eave_overhang=0.25)

    # 6. Timber Scaffolding Winch Tower (front-left of Blockhouse) & Far-Left Lifting Gantry
    wx, wy, wz = -5.6, 2.6, 0.0
    for dx in (-1.2, 1.2):
        for dy in (-1.1, 1.1):
            cp.add_cyl(f"WinchPost_{dx:+.1f}_{dy:+.1f}", (wx + dx, wy + dy, wz - 0.4), (wx + dx, wy + dy, 4.15),
                       0.095, 0.085, mat_wood, c_str, 8)
    # Cross-bracing & deck planks at Z=3.2
    cp.add_box("WinchDeck", (wx, wy, 3.15), (2.8, 2.5, 0.14), (0, 0, 0), mat_wood, c_str, bevel=0.01)
    cp.add_cyl("WinchBoom", (wx - 0.3, wy, 3.25), (wx - 1.85, wy - 0.9, 6.25), 0.09, 0.068, mat_wood, c_str, 8)
    cp.add_cyl("WinchBackStay", (wx - 1.85, wy - 0.9, 6.25), (wx + 1.0, wy + 0.8, 3.25), 0.024, 0.024, mat_rope, c_str, 6)
    cp.add_cyl("WinchDrum", (wx - 0.6, wy + 0.4, 3.65), (wx + 0.7, wy + 0.4, 3.65), 0.16, 0.16, mat_wood, c_str, 10)
    cp.add_cyl("WinchDropRope", (wx - 1.85, wy - 0.9, 6.25), (wx - 1.85, wy - 0.9, 2.1), 0.022, 0.022, mat_rope, c_str, 6)

    # Far-left cliffside A-frame stone gantry
    gx, gy, gz = -8.4, -3.5, 0.0
    cp.add_cyl("GantryL", (gx - 0.4, gy - 1.3, gz - 0.3), (gx - 0.4, gy - 1.3, gz + 2.4), 0.09, 0.08, mat_wood, c_str, 7)
    cp.add_cyl("GantryR", (gx + 0.5, gy + 1.1, gz - 0.3), (gx + 0.5, gy + 1.1, gz + 2.4), 0.09, 0.08, mat_wood, c_str, 7)
    cp.add_cyl("GantryTop", (gx - 0.6, gy - 1.6, gz + 2.35), (gx + 0.7, gy + 1.4, gz + 2.35), 0.085, 0.085, mat_wood, c_str, 7)
    cp.add_box("GantrySlab", (gx + 0.05, gy - 0.1, gz + 1.05), (0.35, 1.35, 0.78), (0, 0, -20), mat_block, c_prp, bevel=0.04)
    cp.add_cyl("GantryRope1", (gx - 0.1, gy - 0.45, gz + 2.35), (gx - 0.1, gy - 0.45, gz + 1.4), 0.020, 0.020, mat_rope, c_prp, 5)
    cp.add_cyl("GantryRope2", (gx + 0.2, gy + 0.25, gz + 2.35), (gx + 0.2, gy + 0.25, gz + 1.4), 0.020, 0.020, mat_rope, c_prp, 5)

    # 7. Roller Ramp + Upper Plank Staircase + Mid-Right Ramp
    build_roller_ramp("MainRollerRamp", (-8.8, -11.2, -1.6), (-3.6, 2.3, 2.75), 1.42, mat_wood, mat_block, mat_rope, c_str, with_block=True)
    build_plank_stair("UpperStair", (0.2, 4.2, 2.62), (4.6, 9.6, 5.45), 1.45, mat_wood, c_str)
    build_plank_stair("MidShortRamp", (1.6, 0.1, 0.02), (0.4, 2.2, 2.55), 1.35, mat_wood, c_str)

    # 8. 3 Heavy-Timber Pitched Thatch Quarry Sheds (Hero Right FG + 2 Upper Cliff Sheds)
    cp.build_zhou_timber_shed("FG_RightShed",   (7.2, -1.2, 0.0),  6.8, 4.4, 2.85, 3.45, -18.0, mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=3)
    cp.build_zhou_timber_shed("UpperShed_Main", (5.6, 12.2, 5.4),  5.8, 3.6, 2.70, 3.25, -8.0,  mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=3)
    cp.build_zhou_timber_shed("UpperShed_Left", (-0.6, 11.8, 5.4), 4.4, 3.0, 2.25, 2.75, 4.0,   mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=2)

    # Props inside FG_RightShed (workbench, CC0 barrel, timber stack)
    cp.add_box("ShedBench_Top", (6.2, -1.6, 0.78), (2.2, 0.95, 0.10), (0, 0, -18), mat_wood, c_prp, bevel=0.015)
    for sx in (-0.85, 0.85):
        for sy in (-0.34, 0.34):
            cp.add_cyl(f"SB_Leg_{sx:+.1f}_{sy:+.1f}", (6.2 + sx, -1.6 + sy, 0), (6.2 + sx, -1.6 + sy, 0.76), 0.048, 0.045, mat_wood, c_prp, 6)
    cc0.spawn("barrel", "Z15_ShedBarrel", (4.5, -2.5, 0.0), scale=0.92, rot_deg=(0, 0, 25), col=c_nat)

    # 9. Foreground Hero Stone-Dressing Tables, Stone Blanks, Tools, Rope Railings & Cinema Bronze Braziers
    # Center timber dressing table
    cp.add_box("FG_WoodTable", (1.6, -5.6, 0.80), (2.4, 1.05, 0.10), (0, 0, 12), mat_wood, c_prp, bevel=0.015)
    for lx in (-0.92, 0.92):
        for ly in (-0.38, 0.38):
            cp.add_cyl(f"WT_Leg_{lx:+.1f}_{ly:+.1f}", (1.6 + lx, -5.6 + ly, 0), (1.6 + lx, -5.6 + ly, 0.78), 0.055, 0.052, mat_wood, c_prp, 6)
    cp.add_box("WT_BlankSlab", (1.4, -5.55, 0.96), (0.98, 0.62, 0.22), (0, 0, 18), mat_block, c_prp, bevel=0.03)
    cp.add_cyl("WT_Mallet", (1.95, -5.65, 0.88), (2.35, -5.55, 0.88), 0.022, 0.020, mat_wood, c_prp, 6)

    # Right foreground hero thick stone-slab dressing bench + blank stone + wooden mallets + log stool
    st_top = cp.add_box("FG_StoneBench", (4.15, -7.65, 0.76), (2.35, 1.18, 0.26), (0, 0, -14), mat_block, c_prp, bevel=0.045)
    cp.apply_weathering(st_top, strength=0.03, subdiv=1, tex_name="Z15_StBench", scale=0.35)
    for lx in (-0.82, 0.82):
        for ly in (-0.38, 0.38):
            cp.add_cyl(f"SB2_Leg_{lx:+.1f}_{ly:+.1f}", (4.15 + lx, -7.65 + ly, 0), (4.15 + lx, -7.65 + ly, 0.68), 0.068, 0.062, mat_wood, c_prp, 7)
    cp.add_box("SB2_StoneBlank", (4.15, -7.55, 0.98), (1.10, 0.64, 0.20), (0, 0, -10), mat_block, c_prp, bevel=0.03)
    cp.add_cyl("SB2_Mallet1", (3.45, -7.85, 0.91), (3.95, -7.75, 0.91), 0.022, 0.020, mat_wood, c_prp, 6)
    cp.add_cyl("SB2_Mallet2", (4.65, -7.65, 0.91), (5.05, -7.45, 0.91), 0.022, 0.020, mat_wood, c_prp, 6)
    cp.add_cyl("FG_LogStool", (6.25, -7.25, 0.0), (6.25, -7.25, 0.54), 0.22, 0.20, mat_wood, c_prp, 10)

    # Scattered dressed quarry blocks on yard & terraces
    for idx, (loc, sz, rot) in enumerate([
        ((-2.6, -5.8, 0.38), (1.35, 0.92, 0.76),  22),
        (( 2.4,  3.6, 2.98), (1.15, 0.82, 0.72), -14),
        (( 4.2,  3.8, 2.94), (0.95, 0.78, 0.64),  32),
    ]):
        b = cp.add_box(f"QuarryBlock_{idx}", loc, sz, (0, 0, rot), mat_block, c_prp, bevel=0.045)
        cp.apply_weathering(b, strength=0.04, subdiv=1, tex_name=f"Z15_QB_{idx}", scale=0.35)

    # Rope safety railings along cliff & terrace edges
    build_rope_fence("FG_SafetyRope", [(-4.8, -8.2, 0.0), (-2.6, -6.9, 0.0), (-0.4, -5.6, 0.0)], mat_wood, mat_rope, c_prp)
    build_rope_fence("Mid_SafetyRope", [(0.4, 1.8, 2.6), (2.2, 1.8, 2.6), (4.2, 1.8, 2.6)], mat_wood, mat_rope, c_prp)

    # 4 Cinema-Grade Patinated Zhou Bronze Ding Braziers (charcoal + low orange fire + smoke wisps!)
    cp.build_hero_bronze_brazier("Z15_Brazier_FGR", (6.95, -5.15, 0.0),  1.12, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, rot_z=25)
    cp.build_hero_bronze_brazier("Z15_Brazier_FGL", (-0.15, -6.55, 0.0), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, rot_z=-18)
    cp.build_hero_bronze_brazier("Z15_Brazier_Mid", (3.65,  0.45, 0.0),  0.76, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, rot_z=40)
    cp.build_hero_bronze_brazier("Z15_Brazier_UpR", (9.65,  8.85, 5.4),  0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, rot_z=-30)
    cp.build_hero_bronze_brazier("Z15_Brazier_UpL", (1.65,  9.25, 5.4),  0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, rot_z=15)

    # Sparse weeds/ferns along stone ledges
    for i in range(14):
        fx = rng.uniform(-5.5, 6.5)
        fy = rng.uniform(-8.5, 1.8)
        cc0.spawn(rng.choice(["fern", "grass"]), f"Z15_Weed_{i}", (fx, fy, 0.0),
                  scale=rng.uniform(0.65, 1.15), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 21mm Cinema Hero Camera (elevated 3/4 quarry panorama)
    cam_d = bpy.data.cameras.new("Z15_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("Z15_HeroCam", cam_d)
    cam_o.location = (1.65, -12.6, 3.65)
    direction = Vector((-0.65, 4.5, 2.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z15_东溪采石场与粗凿石坯坡.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z15_东溪采石场与粗凿石坯坡.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z15 v3 Cinema Quarry rendered: {out_jpg}")


if __name__ == "__main__":
    build_z15_scene()
