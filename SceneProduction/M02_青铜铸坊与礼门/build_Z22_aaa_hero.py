# -*- coding: utf-8 -*-
"""
Z22 太史竹简藏谱署与校律偏院 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图构图与西周太史校律幽静偏院：
- 细雨微湿青石板与汀步泥径中庭 + 左右对称抬高青石台基的重木敞廊（前景框景）+ 正北茅草悬山顶藏谱正堂；
- 东西敞廊与正堂内立满高大暗木简牍书架（整齐堆叠数十卷周代竹简卷轴！）、草席低矮书案（摆展卷竹简/笔筒/砚台）、
  陶罐与绿锈青铜鼎；右侧偏廊设双层校律小青铜编钟架；
- 庭院中设 2 座石墩炭火青铜炉（黑炭微火柔烟）、青瓦压顶夯土院墙、左中木板偏门、
  石砌花坛苍松与纤细翠竹丛，院墙外灰瓦飞檐与古松隐于烟雨天光中！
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


def build_scroll_shelf(name, loc, width, height, depth, rot_z_deg, mat_wood, mat_bamboo, col, rng):
    """Dark-timber Zhou archive shelving packed with rolled bamboo-slip scrolls (竹简卷轴)."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    # 4 corner uprights
    for sx in (-1, 1):
        for sy in (-1, 1):
            cp.add_box(f"{name}_Post_{sx}_{sy}", to_w(sx * width * 0.48, sy * depth * 0.46, height * 0.5),
                       (0.06, 0.06, height), (0, 0, rot_z_deg), mat_wood, col, bevel=0.008)
    # 5 shelf boards + tightly stacked bamboo scroll rolls on each shelf!
    n_tiers = 5
    for t in range(n_tiers):
        sz = 0.22 + t * ((height - 0.32) / (n_tiers - 1))
        cp.add_box(f"{name}_Board_{t}", to_w(0, 0, sz), (width, depth, 0.045), (0, 0, rot_z_deg), mat_wood, col, bevel=0.005)
        if t < n_tiers - 1:
            # Stack 2 rows of rolled bamboo scrolls along each shelf
            n_rolls = max(4, int(width / 0.17))
            for r in range(n_rolls):
                rx = -width * 0.42 + (width * 0.84) * (r / max(1, n_rolls - 1))
                for layer in range(2):
                    if rng.random() < 0.14 and layer == 1:
                        continue
                    rad = rng.uniform(0.052, 0.068)
                    rz_c = sz + 0.025 + rad + layer * (rad * 1.75)
                    cp.add_cyl(f"{name}_Scroll_{t}_{r}_{layer}",
                               to_w(rx, -depth * 0.42, rz_c), to_w(rx, depth * 0.42, rz_c),
                               rad, rad, mat_bamboo, col, 8)


def build_scholar_desk_mat(name, loc, rot_z_deg, mat_wood, mat_rush, mat_bamboo, mat_iron, col):
    """Woven rush floor mat + low Zhou lacquered/wooden scholar writing desk with open scroll & inkstone."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    cp.add_box(f"{name}_Mat", to_w(0, 0, 0.015), (1.75, 1.35, 0.03), (0, 0, rot_z_deg), mat_rush, col, bevel=0.008)
    cp.add_box(f"{name}_Cushion", to_w(-0.42, 0, 0.045), (0.58, 0.56, 0.05), (0, 0, rot_z_deg), mat_rush, col, bevel=0.01)
    # Low writing desk (几案)
    cp.add_box(f"{name}_Top", to_w(0.18, 0, 0.40), (0.64, 1.08, 0.055), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)
    for sy in (-0.42, 0.42):
        cp.add_box(f"{name}_Leg_{sy:+.2f}", to_w(0.18, sy, 0.20), (0.52, 0.06, 0.38), (0, 0, rot_z_deg), mat_wood, col, bevel=0.008)
    # Open bamboo scroll + inkstone + brush cup on desk
    cp.add_box(f"{name}_OpenScroll", to_w(0.18, 0.06, 0.44), (0.34, 0.48, 0.016), (0, 0, rot_z_deg + 8), mat_bamboo, col, bevel=0.004)
    cp.add_cyl(f"{name}_ScrollRol", to_w(0.18, -0.18, 0.45), to_w(0.18, 0.24, 0.45), 0.025, 0.025, mat_bamboo, col, 7)
    cp.add_box(f"{name}_Inkstone", to_w(0.32, -0.34, 0.44), (0.14, 0.22, 0.035), (0, 0, rot_z_deg), mat_iron, col, bevel=0.005)


def build_bamboo_clump(name, loc, n_stalks, mat_bamb_g, col, rng):
    """Graceful slender green bamboo grove beside courtyard walls."""
    lx, ly, lz = loc
    for i in range(n_stalks):
        ox = rng.uniform(-0.65, 0.65)
        oy = rng.uniform(-0.55, 0.55)
        h = rng.uniform(3.2, 5.2)
        lean_x = rng.uniform(-0.35, 0.35)
        lean_y = rng.uniform(-0.35, 0.35)
        cp.add_cyl(f"{name}_Stalk_{i}", (lx + ox, ly + oy, lz),
                   (lx + ox + lean_x, ly + oy + lean_y, lz + h), 0.026, 0.015, mat_bamb_g, col, 6)


def build_tile_capped_earth_wall(name, p_start, p_end, z_bot, height, mat_earth, mat_tile, mat_stone, col, rng):
    """Zhou rammed-earth courtyard wall on cyclopean stone base with grey ceramic ridge tile coping."""
    cp.build_cyclopean_wall(f"{name}_Base", p_start, p_end, z_bot, 0.45, 0.68, mat_stone, col, rng, course_h=0.22, block_w=0.55)
    cp.build_rammed_earth_wall(name, p_start, p_end, z_bot + 0.42, height, 0.58, mat_earth, None, col, rng, thatch_cap=False, erode_top=0.02)
    v1, v2 = Vector((p_start[0], p_start[1], 0)), Vector((p_end[0], p_end[1], 0))
    dv = v2 - v1
    L = dv.length
    ang = math.degrees(math.atan2(dv.y, dv.x))
    mid = (v1 + v2) * 0.5
    # Pitched grey-tile wall coping cap
    bm = bmesh.new()
    w2, d2 = L * 0.505, 0.44
    v0 = bm.verts.new((-w2, -d2, 0))
    v1_ = bm.verts.new((w2, -d2, 0))
    v2_ = bm.verts.new((w2,  d2, 0))
    v3 = bm.verts.new((-w2,  d2, 0))
    v4 = bm.verts.new((-w2, 0.0, 0.24))
    v5 = bm.verts.new(( w2, 0.0, 0.24))
    bm.faces.new((v0, v1_, v5, v4))
    bm.faces.new((v2_, v3, v4, v5))
    bm.faces.new((v3, v2_, v1_, v0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mc = bpy.data.meshes.new(f"{name}_TileCap")
    bm.to_mesh(mc)
    bm.free()
    oc = bpy.data.objects.new(f"{name}_TileCap", mc)
    oc.location = (mid.x, mid.y, z_bot + 0.42 + height - 0.04)
    oc.rotation_euler = (0, 0, math.radians(ang))
    oc.data.materials.append(mat_tile)
    col.objects.link(oc)


def build_z22_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2201)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=66.0, sun_elev=34.0, sun_azim=-34.0, sun_energy=1.35,
                                 preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=76.0,
                           mist_color=(0.64, 0.68, 0.67), mist_strength=0.42, exposure=0.04)

    c_ter = cp.make_col("Z22_Courtyard_Walls")
    c_arc = cp.make_col("Z22_Verandas_ArchiveHall")
    c_prp = cp.make_col("Z22_Scrolls_Desks_Bells")
    c_nat = cp.make_col("Z22_Trees_Bamboo_CC0")
    c_cam = cp.make_col("Z22_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_dirt   = cp.make_box_pbr_mat("Z22_WetYardDirt",   "stony_dirt_path", scale=0.44, sat=0.58, val=0.48, rough_bias=-0.04, bump_str=0.80, wet_puddle=0.32, moss_tint=0.25, ao_strength=0.72)
    mat_flag   = cp.make_box_pbr_mat("Z22_WetFlagstone",  "monastery_stone_floor", scale=0.48, sat=0.42, val=0.58, rough_bias=-0.14, bump_str=0.76, wet_puddle=0.46, moss_tint=0.24, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("Z22_CutStone",      "mossy_stone_wall", scale=0.46, sat=0.42, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.34, ao_strength=0.72, disp_scale=0.032)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z22_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.38, sat=0.72, val=0.60, ground_z=0.3, disp_scale=0.035)
    mat_wood   = cp.make_box_pbr_mat("Z22_DarkTimber",    "bark_brown_02", scale=0.54, sat=0.40, val=0.25, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("Z22_ArchiveThatch", "reed_roof_04", scale=0.52, sat=0.66, val=0.48, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_tile   = cp.make_box_pbr_mat("Z22_GreyTile",      "clay_roof_tiles_02", scale=0.55, sat=0.18, val=0.42, rough_bias=0.04, bump_str=0.72, ao_strength=0.70)
    mat_bamboo = cp.make_box_pbr_mat("Z22_BambooScroll",  "weathered_planks", scale=1.20, sat=0.66, val=0.58, rough_bias=0.08, bump_str=0.62, ao_strength=0.68)
    mat_rush   = cp.make_box_pbr_mat("Z22_RushMat",       "reed_roof_04", scale=1.80, sat=0.72, val=0.58, rough_bias=0.16, bump_str=0.72, ao_strength=0.66)
    mat_iron   = cp.make_box_pbr_mat("Z22_Inkstone",      "rust_coarse_01", scale=1.20, sat=0.15, val=0.14, rough_bias=-0.18, bump_str=0.38, ao_strength=0.65)
    mat_bronze = cp.make_sculpted_bronze_mat("Z22_PatinaBronze")
    mat_bamb_g = cp.make_box_pbr_mat("Z22_GreenBamboo",   "mud_forest", scale=1.20, sat=0.72, val=0.38, hue=0.54, rough_bias=-0.08, bump_str=0.45, moss_tint=0.75)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z22")

    cc0 = cp.CC0Library()

    # 1. Courtyard Damp Mud Ground + Center Wet Flagstone Plaza + Stepping Stones!
    cp.add_box("CourtyardMud", (0.0, 6.0, -0.20), (34.0, 34.0, 0.40), (0, 0, 0), mat_dirt, c_ter, bevel=0.0)
    cp.add_box("CenterFlagPlaza", (0.2, 5.2, 0.03), (9.6, 8.2, 0.08), (0, 0, 0), mat_flag, c_ter, bevel=0.02)
    # Irregular stepping stones leading from foreground camera onto the flagstone plaza!
    for i, (sx, sy) in enumerate([
        (-0.2, -5.2), (0.35, -4.35), (0.15, -3.45), (0.55, -2.55),
        (-0.15, -1.65), (0.25, -0.75), (-0.05, 0.15),
    ]):
        cp.add_box(f"StepStone_{i}", (sx, sy, 0.04), (0.72 + rng.uniform(-0.1, 0.15), 0.56, 0.10),
                   (0, 0, rng.uniform(-12, 12)), mat_stone, c_ter, bevel=0.025)

    # 2. Symmetrical Left & Right Raised Veranda Galleries (Wide Open Framing like Concept Art!)
    mat_jar = cp.make_box_pbr_mat("Z22_StonewareJar", "clay_plaster", scale=0.85, sat=0.68, val=0.28, hue=0.48, rough_bias=-0.22, bump_str=0.25)
    for side, s_name in ((-1, "Left"), (1, "Right")):
        vx = side * 6.35
        # Raised stone veranda platform (Z=0.58m) + cyclopean front curb & stone steps
        cp.add_box(f"VerDeck_{s_name}", (vx, -2.8, 0.28), (4.6, 8.4, 0.58), (0, 0, 0), mat_flag, c_arc, bevel=0.04)
        cp.build_cyclopean_wall(f"VerCurb_{s_name}", (side * 4.05, -7.0), (side * 4.05, 1.4), 0.0, 0.60, 0.48, mat_stone, c_ter, rng, course_h=0.22, block_w=0.62)
        for st in range(3):
            cp.add_box(f"VerStep_{s_name}_{st}", (side * (3.95 - st * 0.34), -4.5, 0.44 - st * 0.16),
                       (0.36, 2.2, 0.18), (0, 0, 0), mat_stone, c_ter, bevel=0.02)
        # Heavy timber veranda columns, tie beams & pitched shaggy thatch eaves overhanging courtyard
        cp.build_zhou_timber_shed(f"Veranda_{s_name}", (vx, -2.8, 0.58), 4.0, 8.2, 3.35, 2.85,
                                  (90.0 if side < 0 else -90.0), mat_wood, mat_thatch, mat_stone, c_arc, n_cols_x=3)
        # Packed Bamboo-Slip Archive Shelves along outer gallery wall + Scholar Desk & Rush Mat!
        build_scroll_shelf(f"Shelf_{s_name}_1", (side * 7.45, -4.4, 0.58), 2.4, 2.45, 0.52, (90.0 if side < 0 else -90.0), mat_wood, mat_bamboo, c_prp, rng)
        build_scroll_shelf(f"Shelf_{s_name}_2", (side * 7.45, -1.5, 0.58), 2.4, 2.45, 0.52, (90.0 if side < 0 else -90.0), mat_wood, mat_bamboo, c_prp, rng)
        build_scholar_desk_mat(f"ScholarDesk_{s_name}", (side * 5.65, -3.65, 0.58), (0.0 if side < 0 else 180.0),
                               mat_wood, mat_rush, mat_bamboo, mat_iron, c_prp)
        # Ceramic jars & bronze vessels on veranda (dark stoneware glaze!)
        cc0.spawn("vase", f"VerJar_{s_name}_1", (side * 5.85, -5.25, 0.58), scale=1.95, rot_deg=(0, 0, 20), col=c_nat, mat_override=mat_jar)
        cc0.spawn("vase", f"VerJar_{s_name}_2", (side * 6.25, -1.45, 0.58), scale=2.15, rot_deg=(0, 0, -40), col=c_nat, mat_override=mat_jar)

    # Bronze Ding vessels on left & right verandas + Calibration Bell Rack on mid-right wall!
    cp.build_hero_bronze_brazier("Z22_Ding_VerR", (4.55, -5.25, 0.58), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z22_Ding_VerL", (-5.55, -2.55, 0.58), 0.65, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_zhou_bell_rack_span(
        "Z22_CalibBellRack", (4.65, 3.25), (6.55, 3.25), 0.04,
        tiers=[(0.95, 5, 0.30, 0.38), (1.58, 5, 0.22, 0.28)],
        mat_wood=mat_wood, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_prp
    )

    # 3. HERO REAR PAVILION: Central Thatched Bamboo-Slip Archives Hall (藏谱正堂)!
    cp.add_box("RearHall_Deck", (1.6, 12.2, 0.36), (10.2, 5.8, 0.74), (0, 0, 0), mat_flag, c_arc, bevel=0.04)
    cp.build_cyclopean_wall("RearHall_Curb", (-3.5, 9.3), (6.7, 9.3), 0.0, 0.76, 0.55, mat_stone, c_ter, rng, course_h=0.24, block_w=0.64)
    for i in range(4):
        cp.add_box(f"RearHall_Stair_{i}", (1.6, 8.2 + i * 0.34, 0.12 + i * 0.19), (3.6, 0.38, 0.20), (0, 0, 0), mat_stone, c_ter, bevel=0.02)
    cp.build_zhou_timber_shed("Z22_ArchiveHall", (1.6, 12.2, 0.74), 9.4, 5.2, 3.35, 3.35, 0.0,
                              mat_wood, mat_thatch, mat_stone, c_arc, n_cols_x=4, gable=True, ridge_h=1.95)
    # Rear earth wall & interior packed bamboo scroll shelves + small chime racks inside Archive Hall!
    cp.build_rammed_earth_wall("RearHall_BackW", (-3.2, 14.5), (6.4, 14.5), 0.74, 3.35, 0.52, mat_earth, None, c_arc, rng, thatch_cap=False, erode_top=0.02)
    build_scroll_shelf("HallShelf_L", (-0.8, 12.6, 0.74), 2.4, 2.45, 0.55, 0.0, mat_wood, mat_bamboo, c_prp, rng)
    build_scroll_shelf("HallShelf_C", ( 1.8, 13.4, 0.74), 2.2, 2.45, 0.55, 0.0, mat_wood, mat_bamboo, c_prp, rng)
    build_scroll_shelf("HallShelf_R", ( 4.4, 12.6, 0.74), 2.4, 2.45, 0.55, 0.0, mat_wood, mat_bamboo, c_prp, rng)
    cp.build_chime_rack("HallSmallRack_L", (-1.1, 10.6, 0.74), 1.65,  4.0, 4, mat_wood, mat_rush, mat_stone, c_prp, height=1.22)
    cp.build_chime_rack("HallSmallRack_R", ( 4.3, 10.6, 0.74), 1.65, -4.0, 4, mat_wood, mat_rush, mat_stone, c_prp, height=1.22)

    # 4. Tile-Capped Rammed-Earth Perimeter Courtyard Walls + Left Covered Wooden Side Gate!
    build_tile_capped_earth_wall("Perim_Left1",  (-7.4, -7.0), (-7.4,  5.6), 0.0, 2.55, mat_earth, mat_tile, mat_stone, c_ter, rng)
    build_tile_capped_earth_wall("Perim_Left2",  (-7.4,  5.6), (-4.6,  8.6), 0.0, 2.55, mat_earth, mat_tile, mat_stone, c_ter, rng)
    build_tile_capped_earth_wall("Perim_BackL",  (-2.8,  9.8), (-1.4,  9.8), 0.0, 2.55, mat_earth, mat_tile, mat_stone, c_ter, rng)
    build_tile_capped_earth_wall("Perim_Right1", ( 7.4, -7.0), ( 7.4,  9.8), 0.0, 2.55, mat_earth, mat_tile, mat_stone, c_ter, rng)
    # Left covered wooden side gate (偏门) with pitched grey-tile gable roof!
    gx, gy = -3.7, 9.2
    cp.add_box("SideGate_PostL", (gx - 0.95, gy, 1.65), (0.24, 0.24, 3.3), (0, 0, 18), mat_wood, c_arc, bevel=0.02)
    cp.add_box("SideGate_PostR", (gx + 0.95, gy, 1.65), (0.24, 0.24, 3.3), (0, 0, 18), mat_wood, c_arc, bevel=0.02)
    cp.add_box("SideGate_Door",  (gx - 0.15, gy + 0.12, 1.35), (1.35, 0.10, 2.6), (0, 0, 32), mat_wood, c_arc, bevel=0.01)
    cp.add_box("SideGate_Roof",  (gx, gy, 3.42), (2.75, 1.55, 0.42), (0, 0, 18), mat_tile, c_arc, bevel=0.04)

    # 5. Two Warm Courtyard Bronze Braziers on Stone Pedestals (charcoal + low flames + soft smoke!)
    for idx, (bx, by) in enumerate([(1.85, -0.85), (3.45, 2.65)]):
        cp.add_box(f"BrazPlinth_{idx}", (bx, by, 0.18), (0.98, 0.98, 0.36), (0, 0, 12), mat_stone, c_prp, bevel=0.03)
        cp.build_hero_bronze_brazier(f"Z22_Brazier_{idx}", (bx, by, 0.36), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True, rot_z=18)

    # 6. Courtyard Planter Pines, Graceful Bamboo Clumps, Distant Trees & Ferns!
    # Stone planters with bonsai-like gnarled tree on left & green bamboo groves
    cp.add_box("Planter_Left", (-5.5, 4.8, 0.22), (2.6, 1.8, 0.44), (0, 0, 16), mat_stone, c_ter, bevel=0.03)
    cc0.spawn("tree2", "Z22_CourtPine", (-5.4, 4.8, 0.40), scale=0.68, rot_deg=(0, 0, 42), col=c_nat)
    build_bamboo_clump("Bamboo_LeftBack", (-1.8, 9.2, 0.0), 16, mat_bamb_g, c_nat, rng)
    build_bamboo_clump("Bamboo_Right",    ( 6.6, 5.2, 0.0), 18, mat_bamb_g, c_nat, rng)

    # Background pines rising gracefully behind the courtyard walls
    for i, (k, loc, sc) in enumerate([
        ("tree1", (-2.2, 16.5, 0.5), 1.75),
        ("tree2", (-8.8, 13.5, 0.4), 1.45),
        ("tree1", ( 9.5, 14.5, 0.4), 1.65),
        ("tree2", ( 5.8, 18.2, 0.5), 1.50),
    ]):
        cc0.spawn(k, f"Z22_BgTree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # Grass & fern tufts nestled along courtyard stepping stones
    for i in range(14):
        cc0.spawn(rng.choice(["grass", "fern"]), f"Z22_Tuft_{i}",
                  (rng.uniform(-2.6, 2.6), rng.uniform(-5.8, 2.2), 0.0),
                  scale=rng.uniform(0.55, 0.95), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 21.5mm Tranquil Official Courtyard Perspective Camera
    cam_d = bpy.data.cameras.new("Z22_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 220.0
    cam_o = bpy.data.objects.new("Z22_HeroCam", cam_d)
    cam_o.location = (0.05, -7.85, 2.35)
    direction = Vector((0.45, 7.5, 1.95)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z22_太史竹简藏谱署与校律偏院.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z22_太史竹简藏谱署与校律偏院.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z22 v1 Cinema Archives & Calibration Courtyard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z22_scene()
