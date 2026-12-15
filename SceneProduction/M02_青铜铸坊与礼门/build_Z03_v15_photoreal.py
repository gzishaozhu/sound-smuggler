# -*- coding: utf-8 -*-
"""
Z03 官署验料卡口与简牍棚 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 真实多云天穹 + 26 套 CC0 实拍模型：
- 彻底剔除塑料假人与气球假牛，以极致写实的青铜冶铸后勤器物叙事 1:1 复刻概念图震撼氛围！
- 左侧巍峨风蚀夯土城崖巨壁（clay_plaster + sandstone_cracks 真位移 + 底部 3D 青苔乱石砌基 + 顶缘参差原木栅栏与纵深两座收分夯土敌台）；
- 视觉核心焦点：左前庄严古朴的【悬山厚茅草验料简牍棚】（粗砺树皮原木柱 + 苔石柱础 + 外露人字桁架 + 压顶交叉原木杆），
  前檐显眼悬吊【绿锈青铜大天平秤】（左盘铜矿石、右盘成套青铜砝码！），棚内木案摊开周代竹简册、陶罐、竹筐、铜量桶！
- 左前景两座木托盘码满厚重【氧化青铜/红铜梯形铜锭】+ 两轮辐条木手推车满载铜锭；
- 中景湿润泥土镶嵌不规则青石板运料大道，停驻装满铜锭与麻袋的木轮大货车，右侧参差原木栅栏卡口、立戈武器架与远方冒黑烟冶铜窑；
- 右前景锚点：苔石墩座上矗立【绿锈浮雕青铜大鼎火盆】（炭火红焰），远山烟云层层递进！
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


def build_copper_ingot_stack(name, base_loc, yaw_deg, mat_wood, mat_ingot, col, rng, n_layers=3):
    """Weathered wooden pallet neatly stacked with oxidized trapezoidal Zhou copper/bronze ingots!"""
    cx, cy, cz = base_loc
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z)

    # Rustic timber pallet runners & slats
    for sy in (-0.42, 0.0, 0.42):
        cp.add_box(f"{name}_Run_{sy:+.1f}", to_w(0.0, sy, 0.05), (1.28, 0.10, 0.10), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
    for si in range(6):
        sx = -0.54 + si * 0.216
        cp.add_box(f"{name}_Slat_{si}", to_w(sx, 0.0, 0.12), (0.17, 1.05, 0.045), (0, 0, yaw_deg), mat_wood, col, bevel=0.008)

    # Stacked heavy beveled trapezoidal cast copper ingots (slight rustic misalignment!)
    for lay in range(n_layers):
        cols_x = 4 - (lay // 2)
        rows_y = 3
        for ix in range(cols_x):
            for iy in range(rows_y):
                lx = -(cols_x - 1) * 0.145 + ix * 0.29 + rng.uniform(-0.012, 0.012)
                ly = -(rows_y - 1) * 0.165 + iy * 0.33 + rng.uniform(-0.012, 0.012)
                lz = 0.195 + lay * 0.115
                cp.add_box(f"{name}_Ing_{lay}_{ix}_{iy}", to_w(lx, ly, lz), (0.24, 0.14, 0.105),
                           (0, 0, yaw_deg + rng.uniform(-3.5, 3.5)), mat_ingot, col, bevel=0.022)


def build_spoked_wheel(name, center, radius, yaw_deg, mat_wood, mat_metal, col, n_spokes=10):
    """Authentic spoked Zhou wooden cart wheel (NO solid cylinder disks!)."""
    cx, cy, cz = center
    rz = math.radians(yaw_deg)
    # Torus rim lying in XZ plane (axle along Y), rotated by yaw_deg around Z
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=radius * 0.085,
                                     major_segments=24, minor_segments=8,
                                     location=(cx, cy, cz), rotation=(math.radians(90), 0, rz))
    rim = bpy.context.active_object
    rim.name = f"{name}_Rim"
    rim.data.materials.append(mat_wood)
    for c in list(rim.users_collection): c.objects.unlink(rim)
    col.objects.link(rim)
    # Hub
    ax = Vector((-math.sin(rz), math.cos(rz), 0.0))
    cp.add_cyl(f"{name}_Hub", Vector(center) - ax * 0.12, Vector(center) + ax * 0.12, radius * 0.18, radius * 0.18, mat_metal, col, 10)
    # Spokes
    t_dir = Vector((math.cos(rz), math.sin(rz), 0.0))
    for i in range(n_spokes):
        a = 2.0 * math.pi * i / n_spokes
        p_end = Vector(center) + (t_dir * math.cos(a) + Vector((0, 0, math.sin(a)))) * (radius * 0.94)
        cp.add_cyl(f"{name}_Spk_{i}", center, p_end, radius * 0.036, radius * 0.032, mat_wood, col, 5)


def build_z03_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10315)

    # 1. REAL 4K Moody Overcast Stormy Clouds + Directional Soft Overcast Key
    cp.setup_overcast_hdri_world(scene, strength=1.08, rot_deg=62.0, sun_elev=36.0, sun_azim=-34.0,
                                 sun_energy=1.55, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.30,
                                 sun_color=(0.93, 0.96, 0.99))
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=135.0,
                           mist_color=(0.56, 0.61, 0.60), mist_strength=0.62, exposure=0.02)

    c_ter = cp.make_col("Z03_Road_CliffWall_Ramparts")
    c_shd = cp.make_col("Z03_InspectionPavilion_Scale")
    c_prp = cp.make_col("Z03_Ingots_Carts_Dings")
    c_nat = cp.make_col("Z03_Trees_Weeds_Hills")
    c_cam = cp.make_col("Z03_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS
    mat_dirt   = cp.make_box_pbr_mat("Z03_MuddyRoadBed",  "stony_dirt_path", scale=0.44, sat=0.66, val=0.52, rough_bias=0.02, bump_str=0.72, wet_puddle=0.28, moss_tint=0.28, ao_strength=0.62)
    mat_flag   = cp.make_box_pbr_mat("Z03_WetFlagstone",  "grey_stone_path", scale=0.42, sat=0.34, val=0.62, rough_bias=-0.06, bump_str=0.68, wet_puddle=0.40, moss_tint=0.32, ao_strength=0.65)
    mat_stone  = cp.make_box_pbr_mat("Z03_CycloFooting",  "medieval_wall_02", scale=0.48, sat=0.44, val=0.64, rough_bias=0.04, bump_str=0.76, moss_tint=0.46, ao_strength=0.66, disp_scale=0.025)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z03_CitadelCliff", "clay_plaster", "sandstone_cracks", scale=0.32, sat=0.74, val=0.64, ground_z=1.5, disp_scale=0.04)
    mat_bark   = cp.make_box_pbr_mat("Z03_TimberPosts",   "bark_brown_02", scale=0.58, sat=0.44, val=0.30, rough_bias=0.08, bump_str=0.72, ao_strength=0.68)
    mat_wood   = cp.make_box_pbr_mat("Z03_WeathPlanks",   "weathered_planks", scale=0.62, sat=0.46, val=0.34, rough_bias=0.06, bump_str=0.64, ao_strength=0.65)
    mat_thatch = cp.make_box_pbr_mat("Z03_ShaggyThatch",  "reed_roof_04", scale=0.60, sat=0.72, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_reed   = cp.make_box_pbr_mat("Z03_WovenBasket",   "bamboo_wall", scale=1.35, sat=0.68, val=0.52, rough_bias=0.10, bump_str=0.68, ao_strength=0.58)
    mat_cloth  = cp.make_box_pbr_mat("Z03_HempSack",      "plastered_wall_02", scale=0.95, sat=0.44, val=0.48, rough_bias=0.18, bump_str=0.45, ao_strength=0.58)
    mat_jar    = cp.make_box_pbr_mat("Z03_DarkJar",       "brown_mud_02", scale=1.15, sat=0.48, val=0.22, rough_bias=-0.18, bump_str=0.28, ao_strength=0.55)
    mat_bronze = cp.make_sculpted_bronze_mat("Z03_SculptedBronze")
    # Oxidized raw cast copper-bronze ingots (rich warm reddish-bronze with verdigris flecks!)
    mat_ingot  = cp.make_box_pbr_mat("Z03_CopperIngot",   "rust_coarse_01", scale=1.65, sat=0.78, val=0.38, hue=0.49, metallic=0.82, rough_bias=-0.12, bump_str=0.48, moss_tint=0.22, ao_strength=0.65)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z03")

    cc0 = cp.CC0Library()

    # 3. MUDDY WET ROADWAY WITH ORGANIC SUNKEN HAND-SPLIT FLAGSTONES (ZERO floating bathroom tiles!)
    cp.add_box("RoadMudBase", (0.0, 22.0, -0.35), (36.0, 72.0, 0.70), (0, 0, 0), mat_dirt, c_ter, bevel=0.0)
    # Recessed weathered irregular stone slabs hugging the muddy cartway center (X = -0.8..+4.2, Y = -4..46)
    for row in range(38):
        ry = -3.8 + row * 1.24
        for col_i in range(4):
            rx = -0.55 + col_i * 1.18 + rng.uniform(-0.14, 0.14)
            w = rng.uniform(0.82, 1.12)
            d = rng.uniform(0.88, 1.18)
            # Sunk cleanly INTO mud (top surface only 2-5cm above mud, tilted slightly organically!)
            cp.add_box(f"RoadSlab_{row}_{col_i}", (rx, ry + rng.uniform(-0.08, 0.08), rng.uniform(-0.02, 0.025)),
                       (w, d, 0.14), (rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), rng.uniform(-6, 6)),
                       mat_flag, c_ter, bevel=0.03)

    # 4. TOWERING LEFT BATTERED RAMMED-EARTH CITADEL CLIFF WALL + CYCLOPEAN FOOTING + LOG PALISADE CROWN!
    # Main battered rammed-earth cliff wall sweeping along left side (X = -8.5..-6.2, Y = -4..48)
    cp.build_rammed_earth_wall("LeftCitadelWall", (-7.6, -6.0), (-6.8, 48.0), 1.45, 7.2, 3.2,
                               mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.18)
    cp.build_cyclopean_wall("LeftCycloFoot", (-5.95, -6.0), (-5.35, 48.0), -0.1, 1.85, 0.95,
                            mat_stone, c_ter, rng, course_h=0.36, block_w=0.72)
    # Jagged vertical split-log defensive palisade crowning the top of the left rammed-earth wall!
    for pi in range(48):
        py = -2.0 + pi * 0.55
        px = -6.9 + (py / 48.0) * 0.65
        h_p = rng.uniform(1.35, 1.95)
        cp.add_cyl(f"TopPalisade_{pi}", (px, py, 8.35), (px + rng.uniform(-0.04, 0.04), py, 8.35 + h_p), 0.095, 0.068, mat_bark, c_ter, 6)
    # Two massive projecting battered rammed-earth bastion towers receding along the left wall (Y = 18 & Y = 34)!
    for bi, (bx, by, bw, bh) in enumerate([(-6.4, 18.5, 5.2, 9.6), (-5.8, 34.0, 5.6, 10.4)]):
        o_b = cp.add_box(f"LeftBastion_{bi}", (bx, by, bh * 0.5), (bw, bw * 0.92, bh), (0, 0, -2), mat_earth, c_ter, bevel=0.10)
        cp.apply_weathering(o_b, strength=0.095, subdiv=2, tex_name=f"Z03_LB_{bi}", scale=0.42)
        # Crenellated earthen merlons on top of bastion!
        for mx in (-1.5, 0.0, 1.5):
            cp.add_box(f"BastMerl_{bi}_{mx:+.1f}", (bx + mx, by - bw * 0.36, bh + 0.45), (1.05, 0.72, 0.95), (0, 0, 0), mat_earth, c_ter, bevel=0.06)

    # 5. HERO CENTERPIECE: Gable-Roofed Shaggy-Thatch Timber Inspection Pavilion + Hanging Bronze Balance Scale!
    px_c, py_c = -3.15, 4.65
    # Heavy gable timber pavilion (3 bays deep along Y, facing camera along -Y!)
    cp.build_zhou_timber_shed("Z03_InspectPavilion", (px_c, py_c, 0.0), 4.65, 7.65, 3.05, 3.05, 90.0,
                              mat_bark, mat_thatch, mat_stone, c_shd, n_cols_x=4, gable=True, ridge_h=1.75)
    # Cross-lashed wind-weighting poles along the thatch roof slope (signature concept-art silhouette!)
    for pi in range(5):
        py_p = py_c - 3.2 + pi * 1.6
        cp.add_cyl(f"RoofWeightR_{pi}", (px_c + 0.1, py_p, 4.95), (px_c + 2.85, py_p, 3.02), 0.055, 0.048, mat_bark, c_shd, 6)
        cp.add_cyl(f"RoofWeightL_{pi}", (px_c - 0.1, py_p, 4.95), (px_c - 2.85, py_p, 3.02), 0.055, 0.048, mat_bark, c_shd, 6)

    # HERO HANGING PATINATED BRONZE BALANCE SCALE (天平秤) suspended in front bay (X = -3.45, Y = 1.65)!
    sx_b, sy_b, sz_b = -3.45, 1.55, 2.55
    cp.add_cyl("ScaleHangRope", (sx_b, sy_b, 3.15), (sx_b, sy_b, sz_b + 0.12), 0.032, 0.032, mat_reed, c_shd, 6)
    cp.add_box("ScaleBeam",     (sx_b, sy_b, sz_b), (1.72, 0.08, 0.12), (0, 0, 6), mat_bronze, c_shd, bevel=0.015)
    cp.add_box("ScalePointer",  (sx_b, sy_b, sz_b + 0.22), (0.08, 0.06, 0.36), (0, 0, 6), mat_bronze, c_shd, bevel=0.01)
    for side, ox in (("L", -0.78), ("R", 0.78)):
        px_s, py_s = sx_b + ox, sy_b + ox * 0.10
        pan_z = sz_b - 1.15
        cp.add_cyl(f"ScalePan_{side}", (px_s, py_s, pan_z - 0.05), (px_s, py_s, pan_z + 0.04), 0.34, 0.38, mat_bronze, c_shd, 16)
        for ci in range(3):
            ca_c = 2 * math.pi * ci / 3.0
            cp.add_cyl(f"ScaleChain_{side}_{ci}", (px_s, py_s, sz_b - 0.04),
                       (px_s + 0.34 * math.cos(ca_c), py_s + 0.34 * math.sin(ca_c), pan_z + 0.02), 0.012, 0.012, mat_bronze, c_shd, 5)
        if side == "L":
            # Raw bronze ore lumps on left weighing pan!
            for oi in range(5):
                cp.add_box(f"PanOre_{oi}", (px_s + rng.uniform(-0.14, 0.14), py_s + rng.uniform(-0.14, 0.14), pan_z + 0.10),
                           (0.16, 0.14, 0.13), (rng.uniform(0, 45), rng.uniform(0, 45), rng.uniform(0, 90)), mat_ingot, c_shd, bevel=0.03)
        else:
            # Graduated circular Zhou bronze calibration weights on right pan!
            cp.add_cyl("PanWeight_1", (px_s - 0.08, py_s, pan_z + 0.04), (px_s - 0.08, py_s, pan_z + 0.22), 0.14, 0.12, mat_bronze, c_shd, 12)
            cp.add_cyl("PanWeight_2", (px_s + 0.12, py_s + 0.06, pan_z + 0.04), (px_s + 0.12, py_s + 0.06, pan_z + 0.18), 0.10, 0.09, mat_bronze, c_shd, 12)

    # Inspection Scribes' Timber Desk + Bamboo-Slip Scrolls (简牍) + Stoneware Jars + Bronze Bucket!
    dx_t, dy_t = -2.25, 4.95
    cp.add_box("ScribeDeskTop", (dx_t, dy_t, 0.78), (1.95, 0.88, 0.08), (0, 0, -14), mat_wood, c_shd, bevel=0.015)
    for lx in (-0.78, 0.78):
        for ly in (-0.34, 0.34):
            cp.add_box(f"DeskLeg_{lx:+.1f}_{ly:+.1f}", (dx_t + lx * 0.96, dy_t + ly, 0.38), (0.09, 0.09, 0.76), (0, 0, -14), mat_wood, c_shd, bevel=0.01)
    # Rolled & unrolled bamboo-slip scroll bundles on desk!
    for si in range(5):
        cp.add_cyl(f"BambooScroll_{si}", (dx_t - 0.55 + si * 0.24, dy_t - 0.15, 0.85),
                   (dx_t - 0.45 + si * 0.24, dy_t + 0.20, 0.85), 0.035, 0.035, mat_reed, c_shd, 8)
    cp.add_cyl("BronzeBucket", (-0.65, 5.15, 0.0), (-0.65, 5.15, 0.52), 0.20, 0.24, mat_bronze, c_prp, 14)
    for ji, (jx, jy, jsc) in enumerate([(-2.05, 1.95, 1.95), (-1.45, 2.35, 1.55), (4.65, 6.2, 2.05)]):
        cc0.spawn(rng.choice(["vase", "jug"]), f"Z03_Jar_{ji}", (jx, jy, 0.0), scale=jsc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp, mat_override=mat_jar)
    cp.build_woven_basket("PavBasket_1", (-1.35, 1.85, 0.0), 0.32, 0.38, mat_reed, mat_dirt, c_prp, filled=False)
    cp.build_woven_basket("PavBasket_2", (-4.15, 2.15, 0.0), 0.36, 0.42, mat_reed, mat_dirt, c_prp, filled=False)

    # 6. FOREGROUND LEFT COPPER INGOT PALLETS + SPOKED HANDCART + MIDGROUND LOADED SUPPLY WAGON!
    build_copper_ingot_stack("IngotPallet_FG1", (-3.55, -2.25, 0.0), -18.0, mat_wood, mat_ingot, c_prp, rng, n_layers=3)
    build_copper_ingot_stack("IngotPallet_FG2", (-3.15,  0.15, 0.0),  -8.0, mat_wood, mat_ingot, c_prp, rng, n_layers=3)
    # Left foreground 2-wheeled spoked wooden handcart brimming with copper ingots!
    hx, hy = -5.15, -0.85
    cp.add_box("HandCartBed", (hx, hy, 0.48), (1.35, 0.92, 0.10), (0, 0, -24), mat_wood, c_prp, bevel=0.015)
    for sy in (-0.42, 0.42):
        cp.add_box(f"HandCartSide_{sy:+.1f}", (hx - sy * 0.4, hy + sy * 0.9, 0.68), (1.35, 0.07, 0.36), (0, 0, -24), mat_wood, c_prp, bevel=0.01)
    build_spoked_wheel("HandWheel_R", (hx + 0.25, hy - 0.56, 0.44), 0.44, -24.0, mat_wood, mat_bronze, c_prp, n_spokes=8)
    build_spoked_wheel("HandWheel_L", (hx - 0.25, hy + 0.56, 0.44), 0.44, -24.0, mat_wood, mat_bronze, c_prp, n_spokes=8)
    build_copper_ingot_stack("CartIngots", (hx, hy, 0.48), -24.0, mat_wood, mat_ingot, c_prp, rng, n_layers=2)

    # Midground heavy 2-wheeled spoked wooden supply wagon parked along road (loaded with ingots & hemp sacks!)
    wx_c, wy_c = 1.65, 9.85
    cp.add_box("WagonBed", (wx_c, wy_c, 0.78), (2.35, 1.35, 0.12), (0, 0, 82), mat_wood, c_prp, bevel=0.02)
    for sx in (-0.64, 0.64):
        cp.add_box(f"WagonSide_{sx:+.1f}", (wx_c + sx, wy_c, 1.08), (0.08, 2.35, 0.56), (0, 0, -8), mat_wood, c_prp, bevel=0.015)
    build_spoked_wheel("WagonWheel_L", (wx_c - 0.78, wy_c, 0.68), 0.68, 82.0, mat_wood, mat_bronze, c_prp, n_spokes=12)
    build_spoked_wheel("WagonWheel_R", (wx_c + 0.78, wy_c, 0.68), 0.68, 82.0, mat_wood, mat_bronze, c_prp, n_spokes=12)
    build_copper_ingot_stack("WagonIngots", (wx_c, wy_c - 0.45, 0.78), 82.0, mat_wood, mat_ingot, c_prp, rng, n_layers=2)
    for si in range(4):
        o_sk = cp.add_box(f"HempSack_{si}", (wx_c + rng.uniform(-0.32, 0.32), wy_c + 0.45 + rng.uniform(-0.25, 0.25), 1.05 + (si // 2) * 0.28),
                          (0.56, 0.42, 0.30), (0, 0, rng.uniform(-25, 25)), mat_cloth, c_prp, bevel=0.10)
        cp.apply_weathering(o_sk, strength=0.04, subdiv=1, tex_name=f"Z03_Sk_{si}", scale=0.45)

    # 7. RIGHT DEFENSIVE TIMBER PALISADE + HERO FOREGROUND SCULPTED BRONZE DING + DISTANT SMELTING KILN!
    for pi in range(36):
        py = 2.2 + pi * 0.52
        h_p = rng.uniform(2.55, 3.35)
        cp.add_cyl(f"RightPalisade_{pi}", (5.15, py, -0.1), (5.15 + rng.uniform(-0.04, 0.04), py, h_p), 0.11, 0.082, mat_bark, c_ter, 6)
    for rz_h in (0.95, 2.15):
        cp.add_box(f"PalisadeRail_{rz_h:.1f}", (5.05, 11.5, rz_h), (0.14, 18.8, 0.16), (0, 0, 0), mat_wood, c_ter, bevel=0.01)

    # HERO RIGHT FOREGROUND SCULPTED BRONZE DING ON MOSSY CHIPPED STONE PLINTH (signature concept-art foreground anchor!)
    o_pl = cp.add_box("FG_DingPlinth", (3.65, -0.85, 0.18), (1.35, 1.35, 0.40), (0, 0, 12), mat_stone, c_prp, bevel=0.045)
    cp.apply_weathering(o_pl, strength=0.03, subdiv=1, tex_name="Z03_PlEr", scale=0.4)
    cp.build_hero_bronze_brazier("Z03_HeroDing_FG", (3.65, -0.85, 0.38), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)
    cp.build_hero_bronze_brazier("Z03_MidDing_R",   (4.15,  8.55, 0.0),  0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)

    # Distant background clay smelting kiln glowing warmly with rising charcoal smoke plume & misty mountain valley!
    cp.add_cyl("DistKilnBody", (6.5, 32.0, 0.0), (6.5, 32.0, 5.8), 1.85, 0.85, mat_earth, c_ter, 14)
    cp.add_safe_point_light("DistKilnGlow", (5.6, 30.2, 1.4), 1200.0, (1.0, 0.42, 0.06), 0.8, c_ter)
    for pi in range(4):
        t_p = pi / 3.0
        cp.build_hero_smoke_plume(f"DistKilnSmoke_{pi}", (6.5 - t_p * 3.5, 32.0, 5.8 + t_p * 8.0),
                                  (5.5 - t_p * 4.5, 33.0, 9.2 + t_p * 9.0), 1.2 + t_p * 1.4, 2.2 + t_p * 2.0, c_ter, dark=0.14, density=0.45 - t_p * 0.08)

    cp.build_layered_mist_mountains("Z03_MistHills", (-45.0, 75.0), (42.0, 135.0), -1.0,
                                    lambda x, y: 8.5 + 6.5 * math.sin(x * 0.05) + 5.2 * math.cos(y * 0.05) + max(0.0, (x - 10.0) * 0.16),
                                    mat_stone, cc0, c_nat, rng, n_trees=18)

    # Grounded roadside trees, ferns & wild weeds tucked along wall foot & road edges!
    for i, (k, loc, sc) in enumerate([
        ("tree1", (11.5, 18.0, 0.0), 2.45), ("tree2", (9.5, 28.0, 0.0), 2.35),
        ("tree1", (-11.5, 38.0, 8.2), 2.15),
    ]):
        cc0.spawn(k, f"Z03_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(46):
        if i < 24:
            gx, gy, gz = rng.uniform(-5.4, -4.4), rng.uniform(-3.0, 26.0), 0.04
        else:
            gx, gy, gz = rng.uniform(3.8, 5.2), rng.uniform(-2.0, 24.0), 0.04
        cc0.spawn(rng.choice(["grass", "bermuda", "fern"]), f"Z03_Weed_{i}",
                  (gx, gy, gz), scale=rng.uniform(0.65, 1.35), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 8. 24mm Grounded Human-Eye-Level Checkpoint Road Camera (exact 1:1 composition matching concept art!)
    cam_d = bpy.data.cameras.new("Z03_HeroCam")
    cam_d.lens = 24.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 360.0
    cam_o = bpy.data.objects.new("Z03_HeroCam", cam_d)
    cam_o.location = (0.55, -5.65, 2.05)
    direction = Vector((-0.65, 14.0, 2.25)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z03_官署验料卡口与简牍棚.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z03_官署验料卡口与简牍棚.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z03 v15 True Photogrammetry Cinema Inspection Post rendered: {out_jpg}")


if __name__ == "__main__":
    build_z03_photoreal()
