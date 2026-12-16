# -*- coding: utf-8 -*-
"""
M02 青铜铸坊与礼门 · 大世界母体工程 v2.2 深度精修（剔除跨区山坡幕布 + 全城郭围墙 + 北宫东西厢 + 680 株密林实例 + 电影级光影）
=======================================================================================================================
直接打开轻量化后的 `M02_青铜铸坊与礼门_FullWorld_Master.blend`（224 MB，1.5s 秒开）：
  1. 精准清除各独立小场景遗留的 ~50 张“局部山坡/崖壁/远山幕布”，让全部 48 区真实建筑群 100% 完整显露；
  2. 清除误入 Z01 南郭水关中拱洞的河道杂树，打通水关与漕溪河道；
  3. 补筑 420m × 520m 全城东西外郭夯土城墙 + 四隅角楼 + 北宫东西礼乐厢房廊院 + 主干石板大道；
  4. 零显存开销 GPU 实例化扩种 650+ 株成簇周代山谷密林与护岸林带，彻底柔化城郭与山谷接缝；
  5. 升级山谷林地与漕溪水面着色器 + 昼夜双光影对比，覆写保存母体工程并重渲全部 6 张 1600×900 全景图。
"""
import bpy
import math
import os
import re
import sys
import time
import random
from mathutils import Vector

BASE_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


# Exact patterns for local per-zone hillside/cliff/canyon/bank backdrop meshes that overlapped neighboring zones
BACKDROP_SKIP_RE = re.compile(
    r"(LoessRidge|CanyonHills|LeftCanyonBank|RoyalCitadelCliff|TidalMudBank|coastal_cliff|"
    r"FarMistPeaks|FarGorgeHills|MistRidge|LeftOuterHills|BankTerrain|SlopeBase|UpperCutBank|"
    r"LimestoneCliff|LeftGorgeCliff|LeftMistValley|FarCanyonPeaks|RightCliffBody|LeftGorgeWall|"
    r"RearCliffWall|Cliff_Left|Cliff_Right|FarGorgeMist|LeftCliff|RightCanyon|FarGorgeQuarry|"
    r"CliffUpperMass|UpperHillDeck|MainCliffWall|UpperCliffWall|RightHillBank|FarPalace_|"
    r"QuarryCliff|GorgeWall|GorgeCliff|MistHills|ValleySlope|BgCliff|BgHill|FarRidge|"
    r"Z17_Cliff_|Z15_Rock_0_0|Z15_Rock_1_0)",
    re.IGNORECASE,
)

TALL_TERRAIN_RE = re.compile(r"(Cliff|Hill|Ridge|Canyon|Gorge|Valley|Peak|Slope|Bank|Mound)", re.IGNORECASE)


def valley_height(x, y):
    dx = max(0.0, abs(x) - 216.0)
    dy_n = max(0.0, y - 456.0)
    dy_s = max(0.0, -86.0 - y)
    ridge_e = (1.0 - math.exp(-(dx / 145.0) ** 1.55)) * (48.0 if x > 0 else 40.0)
    ridge_n = (1.0 - math.exp(-(dy_n / 185.0) ** 1.45)) * 78.0
    ridge_s = (1.0 - math.exp(-(dy_s / 150.0) ** 1.55)) * 18.0
    noise = (
        math.sin(x * 0.015) * math.cos(y * 0.014) * 9.5
        + math.sin(x * 0.039 + y * 0.029) * 4.2
        + math.cos(x * 0.082 - y * 0.064) * 1.8
    )
    mask = min(1.0, max(dx, dy_n, dy_s) / 52.0)
    z = -0.45 + ridge_e + ridge_n + ridge_s + noise * mask
    creek_y = -39.0 + math.sin(x * 0.0085) * 15.0
    d_c = abs(y - creek_y)
    if d_c < 28.0:
        z = min(z, -0.45 - 2.6 * math.cos((d_c / 28.0) * math.pi * 0.5))
    return z


def world_bbox_dims(o):
    pts = [o.matrix_world @ Vector(b) for b in o.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs),
            Vector(((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5)))


def strip_local_backdrop_sheets():
    root = bpy.data.collections.get("01_All_48_Photoreal_Zones")
    if not root:
        print("[WARN] 01_All_48_Photoreal_Zones not found!", flush=True)
        return
    to_remove = []
    for col in root.children:
        for o in list(col.objects):
            if o.type != 'MESH' or not o.data:
                continue
            dx, dy, dz, ctr = world_bbox_dims(o)
            xy = max(dx, dy)
            # 1. Remove known local zone backdrop cliffs/hills/banks/ridges
            if BACKDROP_SKIP_RE.search(o.name):
                to_remove.append((o, f"name-match ({xy:.0f}x{dz:.0f}m)"))
                continue
            # 2. Remove any oversized (>24m) terrain-named hill/cliff/slope
            if xy > 24.0 and dz > 6.5 and TALL_TERRAIN_RE.search(o.name):
                to_remove.append((o, f"tall-terrain ({xy:.0f}x{dz:.0f}m)"))
                continue
            # 3. Remove any stray tree blocking Z01 South Watergate central arch!
            if ("tree" in o.name.lower() or "bush" in o.name.lower() or "fern" in o.name.lower()):
                if -18.0 < ctr.x < 18.0 and -76.0 < ctr.y < -36.0 and ctr.z < 9.0:
                    to_remove.append((o, f"arch-blocker at ({ctr.x:.1f},{ctr.y:.1f})"))
                    continue

    print(f"[CLEANUP] Removing {len(to_remove)} overlapping local backdrop sheets & arch blockers:", flush=True)
    for o, reason in to_remove[:45]:
        print(f"    - {o.name} [{reason}]", flush=True)
    if len(to_remove) > 45:
        print(f"    ... and {len(to_remove) - 45} more", flush=True)

    bpy.data.batch_remove(ids=[o for o, _ in to_remove])

    # Purge any meshes orphaned by backdrop removal
    orphans = [me for me in bpy.data.meshes if me.users == 0]
    if orphans:
        bpy.data.batch_remove(ids=orphans)
    print(f"[CLEANUP DONE] Removed {len(to_remove)} backdrop objects & {len(orphans)} orphan meshes", flush=True)


def upgrade_master_city_architecture(rng):
    """Add continuous West/East outer curtain walls, corner watchtowers, North Royal Palace Wing Cloisters & stone avenues."""
    # Remove previous polish collection if re-running idempotently
    old_col = bpy.data.collections.get("00_Master_Polish_Walls_PalaceWings")
    if old_col:
        objs = list(old_col.objects)
        if objs:
            bpy.data.batch_remove(ids=objs)
        bpy.data.collections.remove(old_col)

    c_pol = cp.make_col("00_Master_Polish_Walls_PalaceWings")
    mat_earth  = bpy.data.materials.get("M02_MasterCitadelEarth") or cp.make_hero_rammed_earth_mat("M02_MasterCitadelEarth", "clay_plaster", "sandstone_cracks", scale=0.16, sat=0.72, val=0.58, ground_z=0.0, disp_scale=0.0)
    mat_stone  = bpy.data.materials.get("M02_MasterCycloStone")   or cp.make_box_pbr_mat("M02_MasterCycloStone", "mossy_stone_wall", scale=0.32, sat=0.42, val=0.62, rough_bias=0.04, bump_str=0.84, moss_tint=0.36, ao_strength=0.70)
    mat_flag   = bpy.data.materials.get("M02_MasterAxisStone")    or cp.make_box_pbr_mat("M02_MasterAxisStone", "monastery_stone_floor", scale=0.22, sat=0.42, val=0.56, rough_bias=-0.06, bump_str=0.72, wet_puddle=0.24, moss_tint=0.24, ao_strength=0.68)
    mat_wood   = bpy.data.materials.get("M02_MasterTimber")       or cp.make_box_pbr_mat("M02_MasterTimber", "bark_brown_02", scale=0.46, sat=0.40, val=0.26, rough_bias=0.08, bump_str=0.78, ao_strength=0.72)
    mat_thatch = bpy.data.materials.get("M02_MasterThatch")       or cp.make_box_pbr_mat("M02_MasterThatch", "reed_roof_04", scale=0.42, sat=0.66, val=0.48, rough_bias=0.14, bump_str=0.90, ao_strength=0.72)
    mat_bronze = bpy.data.materials.get("M02_MasterAcousticBronze") or cp.make_sculpted_bronze_mat("M02_MasterAcousticBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("M02_MasterWing")

    # 1. Continuous West & East Outer Rammed-Earth Curtain Walls (y = -68 .. +244, sealing the 420m x 520m citadel!)
    for sgn, nm in ((-1, "West"), (1, "East")):
        wx = sgn * 212.0
        # Stone plinth + tapered earth curtain wall + parapet walk + timber crenellations
        cp.add_box(f"OuterWallBase_{nm}_S", (wx,  92.0, 0.70), (7.6, 316.0, 1.8), (0, 0, 0), mat_stone, c_pol, bevel=0.0)
        cp.add_box(f"OuterWallBody_{nm}_S", (wx,  92.0, 3.60), (6.0, 314.0, 4.4), (0, 0, 0), mat_earth, c_pol, bevel=0.0)
        cp.add_box(f"OuterWallWalk_{nm}_S", (wx,  92.0, 5.88), (5.4, 314.0, 0.22), (0, 0, 0), mat_flag, c_pol, bevel=0.0)
        cp.add_box(f"OuterWallRail_{nm}_O", (wx + sgn * 2.4, 92.0, 6.45), (0.65, 314.0, 0.98), (0, 0, 0), mat_stone, c_pol, bevel=0.0)
        # 4 Perimeter Watchtowers along each flank + corner bastions
        for ty in (-68.0, 35.0, 145.0, 250.0, 440.0):
            tz = 5.5 if ty >= 250.0 else 0.0
            cp.add_box(f"CornerBastion_{nm}_{ty:.0f}", (wx, ty, tz + 3.6), (13.0, 13.0, 7.6), (0, 0, 0), mat_earth, c_pol, bevel=0.0)
            cp.add_box(f"CornerBase_{nm}_{ty:.0f}",    (wx, ty, tz + 0.8), (14.4, 14.4, 1.8), (0, 0, 0), mat_stone, c_pol, bevel=0.0)
            cp.build_zhou_timber_shed(
                f"CornerTowerPav_{nm}_{ty:.0f}", (wx, ty, tz + 7.4), 11.4, 11.4, 3.8, 3.8, 0.0,
                mat_wood, mat_thatch, mat_stone, c_pol, n_cols_x=3, gable=True, ridge_h=2.4
            )
            cp.add_safe_point_light(f"CornerGlow_{nm}_{ty:.0f}", (wx, ty, tz + 9.2), 75000, (1.0, 0.48, 0.12), 2.0, c_pol)

    # 2. North Royal Palace East & West Ceremonial Wing Cloisters (filling bare plazas around Z26/Z27/Z28!)
    #    West Wing (x = -170..-62, y = 288..422, z = 5.5): Royal Foundry Archives, Ritual Armory & Bell-Guard Barracks
    #    East Wing (x = +62..+180, y = 350..422, z = 5.5) + framing around Z22 (at x=156, y=316)
    wing_halls = [
        # West Royal Ritual Cloister Compound (symmetric Zhou courtyard halls)
        ("WestPalace_FrontHall",  (-118.0, 310.0, 5.5), 42.0, 16.0, 4.6, 0.0),
        ("WestPalace_RearHall",   (-118.0, 392.0, 5.5), 46.0, 18.0, 5.0, 0.0),
        ("WestPalace_LeftClois",  (-164.0, 352.0, 5.5), 14.0, 66.0, 3.8, 0.0),
        ("WestPalace_RightClois", ( -72.0, 352.0, 5.5), 14.0, 66.0, 3.8, 0.0),
        ("WestPalace_NorthPav",   (-155.0, 418.0, 5.5), 26.0, 14.0, 4.2, 0.0),
        # East Royal Ritual Cloister Compound (complementing Z22 Music Archives at x=156,y=316)
        ("EastPalace_InnerClois", (  74.0, 352.0, 5.5), 14.0, 66.0, 3.8, 0.0),
        ("EastPalace_RearHall",   ( 126.0, 396.0, 5.5), 52.0, 18.0, 5.0, 0.0),
        ("EastPalace_OuterClois", ( 184.0, 376.0, 5.5), 14.0, 52.0, 3.8, 0.0),
        # Central South-of-Axis Processional Gateways & Side Pavilions
        ("AxisPavilion_W",        ( -36.0,  72.0, 0.0), 18.0, 12.0, 3.8, 0.0),
        ("AxisPavilion_E",        (  36.0,  72.0, 0.0), 18.0, 12.0, 3.8, 0.0),
    ]
    for name, (hx, hy, hz), w, d, h, rot in wing_halls:
        # Stone plinth + rammed earth platform + timber columned Zhou pavilion
        cp.add_box(f"{name}_Plinth", (hx, hy, hz + 0.55), (w + 3.2, d + 3.2, 1.15), (0, 0, rot), mat_stone, c_pol, bevel=0.0)
        cp.add_box(f"{name}_Earth",  (hx, hy, hz + 1.35), (w + 1.6, d + 1.6, 0.65), (0, 0, rot), mat_earth, c_pol, bevel=0.0)
        n_cols = max(3, min(9, int(max(w, d) / 6.5)))
        if d > w:
            cp.build_zhou_timber_shed(name, (hx, hy, hz + 1.65), d, w, h, h, 90.0,
                                      mat_wood, mat_thatch, mat_stone, c_pol, n_cols_x=n_cols, gable=True, ridge_h=2.6)
        else:
            cp.build_zhou_timber_shed(name, (hx, hy, hz + 1.65), w, d, h, h, rot,
                                      mat_wood, mat_thatch, mat_stone, c_pol, n_cols_x=n_cols, gable=True, ridge_h=2.6)
        cp.add_safe_point_light(f"{name}_WarmGlow", (hx, hy, hz + h + 0.5), 115000, (1.0, 0.46, 0.12), 2.8, c_pol)

    # Courtyard dividing walls & ritual bronze braziers in West/East Palace courts
    for sgn, nm in ((-1, "WestCourt"), (1, "EastCourt")):
        cx = sgn * 118.0
        cp.add_box(f"{nm}_NorthWall", (cx, 424.0, 7.6), (112.0, 2.2, 4.2), (0, 0, 0), mat_earth, c_pol, bevel=0.0)
        for bx, by in ((cx - 18.0, 352.0), (cx + 18.0, 352.0), (sgn * 44.0, 316.0), (sgn * 44.0, 372.0)):
            cp.build_hero_bronze_brazier(f"{nm}_Brazier_{bx:.0f}_{by:.0f}", (bx, by, 5.5), 1.45,
                                         mat_bronze, mat_char, mat_flame, mat_smoke, c_pol, rng, lit=True, smoke=False)
            cp.add_safe_point_light(f"{nm}_BrazierL_{bx:.0f}_{by:.0f}", (bx, by, 7.8), 85000, (1.0, 0.44, 0.09), 1.8, c_pol)

    # 3. Formal Stone-Bordered Arterial Avenues connecting all districts
    cp.add_box("MasterAvenue_SouthNorth",  (  0.0,  62.0, 0.04), (18.0, 166.0, 0.14), (0, 0, 0), mat_flag, c_pol, bevel=0.0)
    cp.add_box("MasterAvenue_CrossSouth",  (  0.0,  42.0, 0.03), (340.0, 10.5, 0.12), (0, 0, 0), mat_flag, c_pol, bevel=0.0)
    cp.add_box("MasterAvenue_CrossMid",    (  0.0, 152.0, 0.03), (360.0, 10.5, 0.12), (0, 0, 0), mat_flag, c_pol, bevel=0.0)
    cp.add_box("MasterAvenue_PalaceCross", (  0.0, 326.0, 5.52), (350.0, 12.0, 0.14), (0, 0, 0), mat_flag, c_pol, bevel=0.0)

    print("[ARCH POLISH DONE] Outer curtain walls + 10 corner towers + North Palace Wing Cloisters + Avenues built", flush=True)


def scatter_650_instanced_forest_trees(rng):
    """ZERO extra VRAM: reuse already-instanced CC0 tree meshes from MasterForest_0/1 to build lush Zhou mountain forest!"""
    c_for = bpy.data.collections.get("00_Master_Forest_CC0")
    if not c_for:
        c_for = cp.make_col("00_Master_Forest_CC0")

    # Find the canonical instanced tree mesh datablocks already in the scene
    tree_meshes = []
    for o in c_for.objects:
        if o.type == 'MESH' and o.data and o.data not in tree_meshes:
            tree_meshes.append(o.data)
    if not tree_meshes:
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data and ("tree" in o.name.lower() or "island_tree" in o.data.name.lower()):
                if o.data not in tree_meshes:
                    tree_meshes.append(o.data)
                if len(tree_meshes) >= 2:
                    break
    if not tree_meshes:
        print("[WARN] No CC0 tree meshes found for instancing!", flush=True)
        return

    # Remove previously scattered dense trees if re-running
    prev = [o for o in c_for.objects if o.name.startswith("DenseForest_")]
    if prev:
        bpy.data.batch_remove(ids=prev)

    # Also remove any old MasterForest_ trees inside Z01 arch corridor
    arch_trees = []
    for o in list(c_for.objects):
        if -22.0 < o.location.x < 22.0 and -76.0 < o.location.y < -30.0:
            arch_trees.append(o)
    if arch_trees:
        bpy.data.batch_remove(ids=arch_trees)

    spots = []
    # A. 95 dense clusters across North, East, West mountain ridges (~460 trees!)
    for _ in range(95):
        ang = rng.uniform(-0.30, math.pi + 0.30)
        rad = rng.uniform(228.0, 560.0)
        cx = rad * math.cos(ang) * 1.15
        cy = 185.0 + rad * math.sin(ang) * 1.05
        # Keep clear of river channel center & city core
        if abs(cx) < 218.0 and -78.0 < cy < 452.0:
            continue
        n_clump = rng.randint(4, 7)
        for _k in range(n_clump):
            tx = cx + rng.uniform(-22.0, 22.0)
            ty = cy + rng.uniform(-22.0, 22.0)
            if abs(tx) < 218.0 and -78.0 < ty < 452.0:
                continue
            tz = valley_height(tx, ty)
            if tz < -0.9:
                continue
            spots.append((tx, ty, tz - 0.35, rng.uniform(3.4, 6.2)))

    # B. Perimeter forest belt hugging outside of West/East/North city walls (~110 trees)
    for y_w in range(-64, 448, 16):
        for sgn in (-1, 1):
            tx = sgn * rng.uniform(222.0, 246.0)
            ty = y_w + rng.uniform(-6.0, 6.0)
            tz = valley_height(tx, ty)
            spots.append((tx, ty, tz - 0.3, rng.uniform(3.2, 5.2)))
    for x_n in range(-210, 215, 18):
        tx = x_n + rng.uniform(-6.0, 6.0)
        ty = rng.uniform(452.0, 488.0)
        tz = valley_height(tx, ty)
        spots.append((tx, ty, tz - 0.3, rng.uniform(3.8, 5.8)))

    # C. Lush riverbanks (outside Z01 gate arch!) + East Acoustic Garden & Palace Wing groves (~90 trees)
    for x_r in range(-220, 225, 16):
        if -26 <= x_r <= 26:
            continue
        for y_bank in (-68.0, -14.0):
            tx = x_r + rng.uniform(-5.0, 5.0)
            ty = y_bank + rng.uniform(-4.0, 4.0)
            spots.append((tx, ty, -0.25, rng.uniform(2.4, 3.8)))

    courtyard_groves = [
        # West & East Royal Palace courtyards (z=5.5)
        (-136, 352, 5.5, 2.8), (-100, 352, 5.5, 2.7), (-148, 282, 5.5, 2.9), (-82, 282, 5.5, 2.6),
        ( 104, 352, 5.5, 2.8), ( 146, 366, 5.5, 2.7), (  96, 282, 5.5, 2.8), (186, 286, 5.5, 3.0),
        ( -42, 340, 5.5, 2.5), (  42, 340, 5.5, 2.5), ( -52, 412, 5.5, 2.8), ( 52, 412, 5.5, 2.8),
        # East Acoustic Gardens (z=0.0)
        (  56,  66, 0.0, 2.5), ( 136,  72, 0.0, 2.8), ( 184,  96, 0.0, 3.0), (114, 146, 0.0, 2.7),
        (  46, 128, 0.0, 2.4), (  50, 198, 0.0, 2.6), ( 188, 178, 0.0, 2.9), (192, 224, 0.0, 2.8),
        # South courtyard flanking trees
        ( -44,  18, 0.0, 2.6), (  24,  16, 0.0, 2.5), (  78,  18, 0.0, 2.7), (-114, 18, 0.0, 2.6),
    ]
    spots.extend(courtyard_groves)

    for idx, (tx, ty, tz, sc) in enumerate(spots):
        me = tree_meshes[idx % len(tree_meshes)]
        o = bpy.data.objects.new(f"DenseForest_{idx:04d}", me)
        o.location = (tx, ty, tz)
        o.rotation_euler = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), rng.uniform(0.0, math.tau))
        o.scale = (sc * rng.uniform(0.88, 1.14), sc * rng.uniform(0.88, 1.14), sc * rng.uniform(0.88, 1.18))
        c_for.objects.link(o)

    print(f"[FOREST DONE] Scattered {len(spots)} ZERO-VRAM GPU-instanced CC0 trees across valley, walls & gardens!", flush=True)


def upgrade_terrain_and_river_shaders():
    # Deepen MasterValleyMtn so mountain ridges read as rich misty Zhou forest slopes, not pale mint!
    m_mtn = bpy.data.materials.get("M02_MasterValleyMtn")
    if m_mtn and m_mtn.node_tree:
        for n in m_mtn.node_tree.nodes:
            if n.type == 'HUE_SAT':
                n.inputs['Saturation'].default_value = 0.62
                n.inputs['Value'].default_value = 0.24
            elif n.type == 'MAPPING':
                n.inputs['Scale'].default_value = (0.11, 0.11, 0.11)

    # Enhance Caoxi River reflections & jade depth
    m_riv = bpy.data.materials.get("M02_MasterCaoxiRiver")
    if m_riv and m_riv.node_tree:
        for n in m_riv.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Roughness'].default_value = 0.06
                if 'Specular IOR Level' in n.inputs:
                    n.inputs['Specular IOR Level'].default_value = 0.68
                if 'Coat Weight' in n.inputs:
                    n.inputs['Coat Weight'].default_value = 0.55

    # Boost macro city warm lights slightly so Day hearth glow & Night ritual fire shine clearly!
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith("Macro"):
            o.data.energy *= 1.45


def tune_cameras():
    cam_specs = {
        # Panoramic hero day view showing South Gate + River + West Foundry + East Acoustic Gardens + North Mingtang Palace!
        "Cam_01_DayFoundry_Aerial":     (( 178.0, -210.0, 146.0), (  -4.0, 185.0,  10.0), 26.0),
        # Chapter 03 Moonlit Night Ritual Citadel — pitched cleanly down to frame Mingtang + Triple Gate + Torchlit Ramparts with zero top cloud artifact!
        "Cam_02_NightRitual_Aerial":    ((-168.0,   64.0, 108.0), (   8.0, 315.0,   6.0), 27.0),
        # South Watergate Eye-Level looking straight through Z01 twin towers toward the sunlit citadel!
        "Cam_03_SouthGate_EyeLevel":    ((  10.0, -118.0,  14.5), (   0.0, 210.0,  15.0), 25.0),
        # West Heavy Bronze Foundry Overview (Z06-Z14 kilns, casting pits, furnace halls!)
        "Cam_04_WestFoundry_Overview":  ((  -6.0,    4.0,  86.0), (-124.0, 154.0,   4.0), 25.0),
        # East Acoustic Gardens & Bell Hall Overview (Z15-Z22 chime courtyards & Grand Bell Hall!)
        "Cam_05_EastAcoustic_Overview": ((  10.0,    4.0,  86.0), ( 128.0, 166.0,   4.0), 25.0),
        # Top-Down Master Map showing ALL 48 zones + River + Outer Walls cleanly!
        "Cam_06_TopDown_MasterMap":     ((   0.0,  172.0, 620.0), (   0.0, 178.0,   0.0), 34.0),
    }
    for name, (loc, tgt, lens) in cam_specs.items():
        cam = bpy.data.objects.get(name)
        if not cam:
            continue
        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens


def clear_sun_lights():
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' and o.data and o.data.type == 'SUN':
            bpy.data.objects.remove(o, do_unlink=True)


def apply_macro_cycles_caps(scene, persistent=True):
    scene.render.use_simplify = True
    scene.render.simplify_subdivision_render = 0
    for attr in ("texture_limit_render", "texture_limit"):
        if hasattr(scene.cycles, attr):
            try:
                setattr(scene.cycles, attr, '1024')
            except Exception:
                pass
    scene.cycles.use_denoising = True
    scene.cycles.samples = 96
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.render.use_persistent_data = persistent
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900


def render_all_6_views(scene):
    # DAY SHOTS (1, 3, 4, 5, 6): Crisp dramatic overcast-break sunlight + painterly valley depth mist
    clear_sun_lights()
    cp.setup_overcast_hdri_world(scene, strength=1.10, rot_deg=62.0, sun_elev=26.0, sun_azim=-48.0,
                                 sun_energy=3.20, preset="overcast_clouds", sky_sat=0.38, sky_contrast=0.40,
                                 sun_color=(1.00, 0.95, 0.88))
    cp.setup_cinema_render(scene, samples=96, mist_start=180.0, mist_depth=920.0,
                           mist_color=(0.56, 0.62, 0.65), mist_strength=0.26, exposure=0.06)
    apply_macro_cycles_caps(scene, persistent=True)

    day_shots = [
        ("Cam_01_DayFoundry_Aerial",     "M02_FullWorld_01_DayFoundry_Aerial.jpg"),
        ("Cam_03_SouthGate_EyeLevel",    "M02_FullWorld_03_SouthGate_EyeLevel.jpg"),
        ("Cam_04_WestFoundry_Overview",  "M02_FullWorld_04_WestFoundry_Overview.jpg"),
        ("Cam_05_EastAcoustic_Overview", "M02_FullWorld_05_EastAcoustic_Overview.jpg"),
    ]
    for cam_name, fname in day_shots:
        cam = bpy.data.objects.get(cam_name)
        if not cam:
            continue
        tr = time.time()
        scene.camera = cam
        scene.render.filepath = os.path.join(BASE_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"[RENDERED DAY] {fname} ({time.time()-tr:.1f}s)", flush=True)

    # Top-Down Master Map with ultra-clean minimal mist so every single roof & courtyard reads razor-sharp!
    cp.setup_cinema_render(scene, samples=96, mist_start=450.0, mist_depth=1400.0,
                           mist_color=(0.56, 0.62, 0.65), mist_strength=0.10, exposure=0.08)
    apply_macro_cycles_caps(scene, persistent=True)
    cam_top = bpy.data.objects.get("Cam_06_TopDown_MasterMap")
    if cam_top:
        tr = time.time()
        scene.camera = cam_top
        scene.render.filepath = os.path.join(BASE_DIR, "M02_FullWorld_06_TopDown_MasterMap.jpg")
        bpy.ops.render.render(write_still=True)
        print(f"[RENDERED TOPDOWN] M02_FullWorld_06_TopDown_MasterMap.jpg ({time.time()-tr:.1f}s)", flush=True)

    # NIGHT SHOT (2): Chapter 03 Moonlit Royal Citadel
    clear_sun_lights()
    cp.setup_overcast_hdri_world(scene, strength=0.34, rot_deg=76.0, sun_elev=26.0, sun_azim=-38.0,
                                 sun_energy=0.82, preset="moonlit_night", sky_sat=0.68, sky_contrast=0.52,
                                 sun_color=(0.46, 0.66, 1.00))
    cp.setup_cinema_render(scene, samples=96, mist_start=120.0, mist_depth=680.0,
                           mist_color=(0.04, 0.08, 0.15), mist_strength=0.36, exposure=0.34)
    apply_macro_cycles_caps(scene, persistent=False)
    cam_night = bpy.data.objects.get("Cam_02_NightRitual_Aerial")
    if cam_night:
        tr = time.time()
        scene.camera = cam_night
        scene.render.filepath = os.path.join(BASE_DIR, "M02_FullWorld_02_NightRitual_Aerial.jpg")
        bpy.ops.render.render(write_still=True)
        print(f"[RENDERED NIGHT] M02_FullWorld_02_NightRitual_Aerial.jpg ({time.time()-tr:.1f}s)", flush=True)


def main():
    t0 = time.time()
    rng = random.Random(202612162)
    scene = bpy.context.scene

    strip_local_backdrop_sheets()
    upgrade_master_city_architecture(rng)
    scatter_650_instanced_forest_trees(rng)
    upgrade_terrain_and_river_shaders()
    tune_cameras()

    # Reset scene camera to hero aerial and save polished lightweight Master .blend!
    scene.camera = bpy.data.objects.get("Cam_01_DayFoundry_Aerial")
    master_blend = os.path.join(BASE_DIR, "M02_青铜铸坊与礼门_FullWorld_Master.blend")
    bpy.ops.wm.save_as_mainfile(filepath=master_blend, compress=True)
    sz_mb = os.path.getsize(master_blend) / 1048576.0
    print(f"[SAVED POLISHED MASTER BLEND] {master_blend} ({sz_mb:.1f} MB, elapsed {time.time()-t0:.1f}s)", flush=True)

    render_all_6_views(scene)
    print(f"[ALL 6 POLISHED FULL-WORLD PANORAMAS DONE] Total elapsed: {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
