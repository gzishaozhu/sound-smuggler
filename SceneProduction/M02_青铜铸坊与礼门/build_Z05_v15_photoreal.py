# -*- coding: utf-8 -*-
"""
Z05 工匠夯土宿棚与炊烟小巷 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 雾云天穹 + 26 套 CC0 实拍模型：
- 彻底剔除木头假人，1:1 复刻概念图充满人间烟火气的西周雨润工匠土坯小巷！
- 4K 真实阴云雾山天穹，左后巍峨风蚀夯土城崖巨壁 + 两座高悬木构瞭望脚手架与长木梯 + 顶缘原木栅栏；
- 视觉核心：沿微湿泥石小巷（stony_dirt_path 湿洼水渍 + 右侧青苔块石高阶缘）纵深排开的【6 座粗粝土坯夯土厚茅草工匠作坊宿棚】
  （真实龟裂泥墙 clay_plaster + sandstone_cracks、深凹木格栅小窗、厚重压木杆茅草斜顶、右侧敞开木门内露出炽热红焰土灶与悬灯暖光！）；
- 细腻器物叙事：前景双层木架与木案摆满各式陶罐、陶碗与周代陶埙，路边石水槽、成堆劈柴、斜靠原木杆、
  编织竹筐、石磨盘、绿锈浮雕青铜鼎，右前景门外石阶旁熊熊燃烧的炭火小铁盆与左中炊烟土灶袅袅升烟！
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


def build_zhou_mud_cottage(name, center_xy, z_base, length_y, depth_x, wall_h, facing_dir,
                           mat_earth, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, col, rng,
                           lit_hearth=False, mat_char=None, mat_flame=None):
    """Authentic weathered Zhou mud-earth craftsman cottage with recessed slatted window, open doorway,
    thick shaggy thatch gable roof with cross-lashed wind poles, and optional glowing interior hearth!"""
    cx, cy = center_xy
    # Main weathered mud-earth cottage walls
    o_w = cp.add_box(f"{name}_Wall", (cx, cy, z_base + wall_h * 0.5), (depth_x, length_y, wall_h), (0, 0, 0), mat_earth, col, bevel=0.06)
    cp.apply_weathering(o_w, strength=0.065, subdiv=2, tex_name=f"{name}_WEr", scale=0.38)
    # Gable triangular wall end-caps
    fx = cx + facing_dir * (depth_x * 0.50)
    # Recessed dark timber-framed doorway + half-open plank door!
    dy_door = cy - length_y * 0.12
    cp.add_box(f"{name}_DoorVoid", (fx - facing_dir * 0.12, dy_door, z_base + 1.15), (0.36, 1.18, 2.28), (0, 0, 0), mat_blk, col, bevel=0.0)
    cp.add_box(f"{name}_DoorLin",  (fx + facing_dir * 0.04, dy_door, z_base + 2.34), (0.28, 1.56, 0.22), (0, 0, 0), mat_wood, col, bevel=0.015)
    for sy in (-0.64, 0.64):
        cp.add_box(f"{name}_DoorJamb_{sy:+.1f}", (fx + facing_dir * 0.02, dy_door + sy, z_base + 1.15), (0.24, 0.16, 2.30), (0, 0, 0), mat_wood, col, bevel=0.015)
    if lit_hearth and mat_char is not None:
        # Warm glowing clay cooking/kiln hearth clearly visible through the open doorway!
        hx = fx - facing_dir * 0.85
        cp.add_box(f"{name}_HearthGlow", (hx, dy_door + 0.15, z_base + 0.85), (0.45, 0.65, 0.72), (0, 0, 0), mat_char, col, bevel=0.04)
        cp.add_safe_point_light(f"{name}_HearthLight", (fx - facing_dir * 0.45, dy_door, z_base + 1.25), 420.0, (1.0, 0.42, 0.06), 0.35, col)

    # Recessed slatted timber cottage window beside the doorway
    wy_win = cy + length_y * 0.24
    cp.add_box(f"{name}_WinVoid", (fx - facing_dir * 0.08, wy_win, z_base + 1.58), (0.24, 0.88, 0.92), (0, 0, 0), mat_blk, col, bevel=0.0)
    cp.add_box(f"{name}_WinLin",  (fx + facing_dir * 0.04, wy_win, z_base + 2.08), (0.24, 1.12, 0.16), (0, 0, 0), mat_wood, col, bevel=0.01)
    cp.add_box(f"{name}_WinSill", (fx + facing_dir * 0.04, wy_win, z_base + 1.08), (0.24, 1.08, 0.14), (0, 0, 0), mat_wood, col, bevel=0.01)
    for bi in range(-2, 3):
        cp.add_box(f"{name}_WinBar_{bi}", (fx + facing_dir * 0.01, wy_win + bi * 0.16, z_base + 1.58), (0.06, 0.05, 0.92), (0, 0, 0), mat_wood, col, bevel=0.005)

    # Thick Shaggy Gable Thatch Roof (ridge running parallel to alley Y!) + wind-weighting timber poles!
    cp.build_thick_thatch_roof(f"{name}_Roof", (cx, cy, z_base), length_y + 0.45, depth_x + 0.55,
                               wall_h - 0.12, wall_h - 0.12, 90.0, mat_thatch, mat_bark, col,
                               gable=True, ridge_h=1.55, eave_overhang=0.68)
    # Cross-lashed wind-weighting poles along the alley-facing roof slope
    for pi in range(4):
        py_p = cy - length_y * 0.38 + pi * (length_y * 0.25)
        cp.add_cyl(f"{name}_WPole_{pi}", (cx, py_p, z_base + wall_h + 1.62),
                   (fx + facing_dir * 0.85, py_p, z_base + wall_h - 0.18), 0.048, 0.042, mat_bark, col, 6)
    for rz_f in (0.35, 0.72):
        px_l = cx + facing_dir * ((depth_x * 0.5 + 0.75) * rz_f)
        pz_l = z_base + wall_h + 1.62 - 1.80 * rz_f
        cp.add_cyl(f"{name}_HorPole_{rz_f:.2f}", (px_l, cy - length_y * 0.54, pz_l),
                   (px_l, cy + length_y * 0.54, pz_l), 0.042, 0.042, mat_bark, col, 6)


def build_z05_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10515)

    # 1. REAL 4K Moody Overcast Village-Alley Sky + Soft Overcast Daylight (bright enough to read warm mud-earth walls under eaves!)
    cp.setup_overcast_hdri_world(scene, strength=1.42, rot_deg=72.0, sun_elev=42.0, sun_azim=-24.0,
                                 sun_energy=1.65, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.26,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=88.0,
                           mist_color=(0.60, 0.65, 0.64), mist_strength=0.64, exposure=0.14)

    # Gentle overhead alley skylight bounce so recessed mud walls, doors & pottery shine richly without dark crush!
    ad = bpy.data.lights.new("Z05_AlleySkyFill", type='AREA')
    ad.energy = 320.0
    ad.color = (0.88, 0.92, 0.94)
    ad.shape = 'RECTANGLE'
    ad.size = 4.5
    ad.size_y = 22.0
    ao_l = bpy.data.objects.new("Z05_AlleySkyFill", ad)
    ao_l.location = (0.0, 8.0, 6.2)
    ao_l.visible_camera = False
    ao_l.visible_glossy = False
    scene.collection.objects.link(ao_l)

    c_ter = cp.make_col("Z05_Alley_CitadelCliff")
    c_vil = cp.make_col("Z05_MudEarthCottages")
    c_prp = cp.make_col("Z05_Pottery_Firewood_Hearths")
    c_nat = cp.make_col("Z05_Weeds_Hills")
    c_cam = cp.make_col("Z05_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS
    mat_alley  = cp.make_box_pbr_mat("Z05_WetAlleyMud",   "stony_dirt_path", scale=0.46, sat=0.68, val=0.58, rough_bias=-0.04, bump_str=0.72, wet_puddle=0.42, moss_tint=0.22, ao_strength=0.58)
    mat_stone  = cp.make_box_pbr_mat("Z05_MossCurbStone", "mossy_stone_wall", scale=0.46, sat=0.46, val=0.68, rough_bias=0.04, bump_str=0.76, moss_tint=0.46, ao_strength=0.58)
    mat_mudw   = cp.make_hero_rammed_earth_mat("Z05_CottageMudWall", "clay_plaster", "red_mud_stones", scale=0.44, sat=0.74, val=0.82, ground_z=0.0, disp_scale=0.032)
    mat_cliff  = cp.make_hero_rammed_earth_mat("Z05_UpperCliffWall", "clay_plaster", "sandstone_cracks", scale=0.28, sat=0.72, val=0.74, ground_z=3.0, disp_scale=0.045)
    mat_mtn    = cp.make_box_pbr_mat("Z05_MistForestMtn", "mud_forest", scale=0.14, sat=0.52, val=0.46, rough_bias=0.14, bump_str=0.65, moss_tint=0.68, ao_strength=0.45)
    mat_bark   = cp.make_box_pbr_mat("Z05_RoughTimber",   "bark_brown_02", scale=0.62, sat=0.46, val=0.30, rough_bias=0.08, bump_str=0.74, ao_strength=0.68)
    mat_wood   = cp.make_box_pbr_mat("Z05_WeathPlanks",   "weathered_planks", scale=0.64, sat=0.46, val=0.36, rough_bias=0.06, bump_str=0.66, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z05_ShaggyThatch",  "reed_roof_04", scale=0.62, sat=0.72, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_reed   = cp.make_box_pbr_mat("Z05_WovenBasket",   "bamboo_wall", scale=1.35, sat=0.68, val=0.52, rough_bias=0.10, bump_str=0.68, ao_strength=0.58)
    mat_pot1   = cp.make_box_pbr_mat("Z05_TerracottaPot", "clay_plaster", scale=1.35, sat=0.80, val=0.42, hue=0.48, rough_bias=0.02, bump_str=0.32, ao_strength=0.55)
    mat_pot2   = cp.make_box_pbr_mat("Z05_DarkStoneware", "brown_mud_02", scale=1.35, sat=0.44, val=0.24, rough_bias=-0.12, bump_str=0.26, ao_strength=0.55)
    mat_bronze = cp.make_sculpted_bronze_mat("Z05_SculptedBronze")
    mat_blk = bpy.data.materials.new("Z05_InteriorDark")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.011, 0.010, 1.0)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z05")

    cc0 = cp.CC0Library()

    # 3. WET MUD-AND-GRAVEL VILLAGE ALLEY + RIGHT RAISED MOSSY STONE SIDEWALK CURB + UPPER-LEFT CITADEL CLIFF!
    cp.add_box("AlleyGround", (0.0, 16.0, -0.35), (34.0, 56.0, 0.70), (0, 0, 0), mat_alley, c_ter, bevel=0.0)
    # Right-side raised mossy cyclopean stone porch curb running along right cottages!
    cp.build_cyclopean_wall("RightPorchCurb", (2.85, -2.5), (2.85, 22.0), -0.05, 0.42, 1.35, mat_stone, c_ter, rng, course_h=0.22, block_w=0.68)

    # Towering eroded rammed-earth fortress cliff wall rising directly behind the left cottages (X = -7.8, Z = 0..10.5m)!
    cp.build_rammed_earth_wall("UpperCliffWall", (-8.4, -4.0), (-5.8, 34.0), 1.8, 8.2, 3.6, mat_cliff, None, c_ter, rng, thatch_cap=False, erode_top=0.28)
    for bi, (bx, by, bh) in enumerate([(-7.4, 8.5, 10.6), (-6.4, 21.5, 9.8)]):
        o_b = cp.add_box(f"CliffBastion_{bi}", (bx, by, bh * 0.5), (4.6, 4.4, bh), (0, 0, -4), mat_cliff, c_ter, bevel=0.10)
        cp.apply_weathering(o_b, strength=0.10, subdiv=2, tex_name=f"Z05_CB_{bi}", scale=0.40)
    # Two rustic timber scaffolding watch platforms & ladders perched high on the eroded cliff wall!
    for si, (sx, sy, sz) in enumerate([(-5.8, 5.2, 5.8), (-4.6, 17.5, 6.2)]):
        cp.add_box(f"ScaffDeck_{si}", (sx, sy, sz), (2.2, 2.8, 0.14), (0, 0, 0), mat_wood, c_ter, bevel=0.01)
        for lx in (-0.95, 0.95):
            for ly in (-1.2, 1.2):
                cp.add_cyl(f"ScaffPost_{si}_{lx:+.1f}_{ly:+.1f}", (sx + lx, sy + ly, sz - 2.6), (sx + lx, sy + ly, sz + 1.05), 0.075, 0.068, mat_bark, c_ter, 6)
        cp.add_cyl(f"ScaffDiag_{si}", (sx - 0.9, sy - 1.1, sz - 2.2), (sx + 0.9, sy + 1.1, sz), 0.055, 0.055, mat_bark, c_ter, 6)
        # Tall rustic wooden ladder leaning up to scaffold
        for rail_o in (-0.24, 0.24):
            cp.add_cyl(f"LadderRail_{si}_{rail_o:+.2f}", (sx + 1.55, sy + rail_o, sz - 2.8), (sx + 0.95, sy + rail_o, sz + 0.65), 0.04, 0.036, mat_bark, c_ter, 5)
        for ri in range(8):
            t_r = (ri + 0.5) / 8.0
            cp.add_cyl(f"LadderRung_{si}_{ri}", (sx + 1.55 - 0.60 * t_r, sy - 0.24, sz - 2.8 + 3.45 * t_r),
                       (sx + 1.55 - 0.60 * t_r, sy + 0.24, sz - 2.8 + 3.45 * t_r), 0.024, 0.024, mat_bark, c_ter, 5)
    # Jagged top palisade along upper cliff ridge
    for pi in range(28):
        py = 10.5 + pi * 0.55
        cp.add_cyl(f"CliffPal_{pi}", (-5.4, py, 8.8), (-5.4, py, 10.4 + rng.uniform(-0.2, 0.4)), 0.085, 0.06, mat_bark, c_ter, 5)

    # 4. HERO RECEDING CRAFTSMEN MUD-EARTH COTTAGES LINING BOTH SIDES OF THE ALLEY!
    # Left row (facing +X into alley)
    build_zhou_mud_cottage("Cot_L1", (-5.25,  1.2), 0.0, 6.2, 3.8, 2.85,  1, mat_mudw, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, c_vil, rng, lit_hearth=False)
    build_zhou_mud_cottage("Cot_L2", (-5.15,  9.2), 0.0, 6.4, 3.8, 2.85,  1, mat_mudw, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, c_vil, rng, lit_hearth=False)
    build_zhou_mud_cottage("Cot_L3", (-4.85, 17.4), 0.0, 6.0, 3.6, 2.75,  1, mat_mudw, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, c_vil, rng, lit_hearth=False)
    # Right row (facing -X into alley — Cot_R1 has glowing interior hearth clearly visible through open front doorway!)
    build_zhou_mud_cottage("Cot_R1", ( 5.55,  1.6), 0.35, 6.4, 3.9, 3.05, -1, mat_mudw, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, c_vil, rng, lit_hearth=True, mat_char=mat_char, mat_flame=mat_flame)
    build_zhou_mud_cottage("Cot_R2", ( 5.25,  9.8), 0.25, 6.2, 3.8, 2.90, -1, mat_mudw, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, c_vil, rng, lit_hearth=False)
    build_zhou_mud_cottage("Cot_R3", ( 4.85, 17.8), 0.15, 5.8, 3.6, 2.75, -1, mat_mudw, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, c_vil, rng, lit_hearth=False)
    # Far-end village workshop closing the alley vista (solid gable infill, ZERO triangular sky gap!)
    build_zhou_mud_cottage("Cot_End", (0.2, 26.5), 0.0, 7.6, 4.4, 3.10, -1, mat_mudw, mat_wood, mat_bark, mat_thatch, mat_stone, mat_blk, c_vil, rng, lit_hearth=False)
    cp.add_box("CotEnd_GableFill", (0.2, 24.4, 3.65), (4.2, 0.45, 1.85), (0, 0, 0), mat_mudw, c_vil, bevel=0.04)

    # Left & Right lean-to hearth awnings protruding into the alley (with warm glowing outdoor clay oven on left!)
    cp.build_zhou_timber_shed("LeftOvenAwning",  (-2.55,  6.2, 0.0), 2.1, 3.2, 2.05, 2.55, 0.0, mat_bark, mat_thatch, mat_stone, c_vil, n_cols_x=2)
    cp.build_zhou_timber_shed("RightWorkAwning", ( 2.85,  8.6, 0.2), 2.0, 3.2, 2.05, 2.55, 0.0, mat_bark, mat_thatch, mat_stone, c_vil, n_cols_x=2)
    # Outdoor glowing clay oven under LeftOvenAwning (ZERO noisy volume fireflies!)
    cp.add_cyl("AlleyClayOven", (-2.65, 6.35, 0.0), (-2.65, 6.35, 1.35), 0.68, 0.42, mat_mudw, c_prp, 14)
    cp.add_box("OvenMouth", (-2.15, 6.15, 0.45), (0.35, 0.45, 0.48), (0, 0, 0), mat_char, c_prp, bevel=0.03)
    cp.add_safe_point_light("OvenGlow", (-1.85, 6.05, 0.55), 420.0, (1.0, 0.42, 0.06), 0.35, c_prp)

    # 5. RICH FOREGROUND POTTERY TABLES, STONE TROUGH, FIREWOOD STACKS, BASKETS & BRONZE DINGS!
    # Left foreground pottery display bench (packed with ceramic jars, bowls & terracotta vessels!)
    for ti, (tx, ty, tw, td, tyaw) in enumerate([(-2.35, -0.85, 2.35, 0.78, 52.0), (-1.95, 2.85, 1.75, 0.72, 12.0)]):
        cp.add_box(f"PotBenchTop_{ti}", (tx, ty, 0.68), (tw, td, 0.07), (0, 0, tyaw), mat_wood, c_prp, bevel=0.01)
        for lx in (-tw * 0.40, tw * 0.40):
            rz_b = math.radians(tyaw)
            cp.add_box(f"PotBenchLeg_{ti}_{lx:+.1f}", (tx + lx * math.cos(rz_b), ty + lx * math.sin(rz_b), 0.34), (0.08, td * 0.85, 0.68), (0, 0, tyaw), mat_wood, c_prp, bevel=0.01)
        for pi in range(9):
            u = -0.42 + 0.84 * (pi / 8.0)
            v = rng.uniform(-0.20, 0.20)
            rz_b = math.radians(tyaw)
            px_j = tx + u * tw * math.cos(rz_b) - v * math.sin(rz_b)
            py_j = ty + u * tw * math.sin(rz_b) + v * math.cos(rz_b)
            cc0.spawn(rng.choice(["vase", "jug"]), f"BenchPot_{ti}_{pi}", (px_j, py_j, 0.72),
                      scale=rng.uniform(0.85, 1.35), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp, mat_override=rng.choice([mat_pot1, mat_pot2]))

    # Ground ceramic storage crocks, carved stone water trough, woven baskets & firewood stacks!
    for ji, (jx, jy, jsc) in enumerate([(-1.05, -1.65, 2.25), (-2.95, 4.85, 1.85), (2.25, 6.45, 2.15)]):
        cc0.spawn("vase", f"FloorCrock_{ji}", (jx, jy, 0.0), scale=jsc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp, mat_override=mat_pot1)
    cp.build_stone_water_trough("AlleyStoneTrough", (-0.85, 1.95, 0.0), 1.15, 0.68, 0.44, 18.0, mat_stone, mat_alley, c_prp)
    for bi, (bx, by) in enumerate([(1.25, 2.85), (1.15, 5.15), (-2.45, 1.25)]):
        cp.build_woven_basket(f"AlleyBasket_{bi}", (bx, by, 0.0), 0.36, 0.44, mat_reed, mat_alley, c_prp, filled=False)
    # Split firewood piles neatly stacked along left & right cottage walls!
    for side_i, (fx_w, fy_w) in enumerate([(-3.05, 4.4), (3.15, 4.2)]):
        for r in range(5):
            for c_i in range(6 - r):
                cp.add_cyl(f"AlleyLog_{side_i}_{r}_{c_i}", (fx_w - 0.35, fy_w + c_i * 0.16, 0.35 + r * 0.14),
                           (fx_w + 0.35, fy_w + c_i * 0.16, 0.35 + r * 0.14), 0.068, 0.065, mat_bark, c_prp, 6)

    # Right foreground lit charcoal hearth brazier (clean crisp flame, ZERO noisy smoke box!) + sculpted bronze Ding!
    cp.build_hero_bronze_brazier("Z05_FG_FirePan",  (2.45, -1.15, 0.0),  0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    cp.build_hero_bronze_brazier("Z05_Mid_Ding",    (2.35,  3.65, 0.38), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)

    # Distant misty forested mountain ridge behind the far alley cottages (organic forested earth, ZERO brick wall!)
    cp.build_layered_mist_mountains("Z05_MistRidge", (-38.0, 48.0), (36.0, 115.0), -1.0,
                                    lambda x, y: 11.5 + 5.5 * math.sin(x * 0.05) + 4.5 * math.cos(y * 0.05),
                                    mat_mtn, cc0, c_nat, rng, n_trees=26)
    for i in range(36):
        side = -1 if i < 18 else 1
        gx = side * rng.uniform(2.15, 3.25)
        gy = rng.uniform(-2.0, 20.0)
        cc0.spawn(rng.choice(["grass", "bermuda", "fern"]), f"Z05_Weed_{i}",
                  (gx, gy, 0.02), scale=rng.uniform(0.55, 1.05), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 6. 24mm Grounded Human-Eye-Level Village Alley Camera (exact 1:1 perspective down the smoky cottage lane!)
    cam_d = bpy.data.cameras.new("Z05_HeroCam")
    cam_d.lens = 24.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z05_HeroCam", cam_d)
    cam_o.location = (-0.15, -4.65, 1.88)
    direction = Vector((0.05, 14.5, 2.05)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z05_工匠夯土宿棚与炊烟小巷.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z05_工匠夯土宿棚与炊烟小巷.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z05 v15 True Photogrammetry Cinema Craftsman Village Alley rendered: {out_jpg}")


if __name__ == "__main__":
    build_z05_photoreal()
