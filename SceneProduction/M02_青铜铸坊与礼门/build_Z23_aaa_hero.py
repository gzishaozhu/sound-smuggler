# -*- coding: utf-8 -*-
"""
Z23 分界大校场与登台御道广场 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图构图与周代“西冶铸、东礼台”宏阔分界校场：
- 湿润反光青石板大校场广场（带车辙泥渍水洼、前后石阶、双低矮木检阅台、戈戟兵器架、青铜鼎与炭火铁笼）；
- 广场右侧巍峨高耸的【收分夯土王城高台】（底部块石基座 + 巨型干砌块石扶壁垛 + 台顶石栏与周代旌旗）；
- 视觉核心焦点：直冲高台的【16 米级壮阔登台大石阶】，左右夹护一对极具辨识度的【青铜导声槽护栏】！
- 高台之上屹立重檐茅草周代王城正门大殿与东西配殿；
- 广场左侧延续周代铸铜工坊区：高烟囱熔炉、下沉浇铸红火范坑、重木敞棚与滚滚青黑熔铜浓烟，远接城垣望楼与烟雨林山！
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


def build_halberd_rack(name, loc, rot_z_deg, mat_wood, mat_bronze, col, n_weapons=6):
    """Zhou bronze halberd/spear weapon rack (戈戟兵器架)."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    w = 2.0
    for sgn in (-1, 1):
        cp.add_box(f"{name}_Foot_{sgn}", to_w(sgn * w * 0.48, 0, 0.04), (0.10, 0.56, 0.08), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)
        cp.add_cyl(f"{name}_Post_{sgn}", to_w(sgn * w * 0.48, 0, 0.05), to_w(sgn * w * 0.48, 0, 1.15), 0.038, 0.035, mat_wood, col, 6)
    for bz in (0.35, 0.92):
        cp.add_box(f"{name}_Bar_{bz:.1f}", to_w(0, 0, bz), (w + 0.15, 0.06, 0.06), (0, 0, rot_z_deg), mat_wood, col, bevel=0.008)
    for i in range(n_weapons):
        wx = -w * 0.40 + (w * 0.80) * (i / max(1, n_weapons - 1))
        h = 2.25 + (i % 2) * 0.25
        cp.add_cyl(f"{name}_Shaft_{i}", to_w(wx, 0.03, 0.02), to_w(wx, 0.03, h), 0.018, 0.016, mat_wood, col, 6)
        cp.add_box(f"{name}_Blade_{i}", to_w(wx, 0.03, h - 0.14), (0.04, 0.26, 0.08), (0, 0, rot_z_deg), mat_bronze, col, bevel=0.005)
        cp.add_cyl(f"{name}_Tip_{i}", to_w(wx, 0.03, h), to_w(wx, 0.03, h + 0.28), 0.024, 0.003, mat_bronze, col, 6)


def build_zhou_banner(name, loc, height, mat_wood, mat_cloth, col):
    """Vertical Zhou bronze-age ritual standard banner (周代旌旗)."""
    lx, ly, lz = loc
    cp.add_cyl(f"{name}_Pole", (lx, ly, lz), (lx, ly, lz + height), 0.045, 0.032, mat_wood, col, 7)
    cp.add_cyl(f"{name}_Cross", (lx - 0.48, ly, lz + height - 0.18), (lx + 0.48, ly, lz + height - 0.18), 0.028, 0.028, mat_wood, col, 6)
    cp.add_box(f"{name}_Cloth", (lx, ly - 0.03, lz + height - 0.92), (0.86, 0.02, 1.45), (0, 0, 0), mat_cloth, col, bevel=0.005)


def build_acoustic_stair_flank(name, p_bot, p_top, mat_bronze, mat_stone, col):
    """Monumental sloped U-channel patinated bronze acoustic sound-guide rail flanking the grand royal stairs!"""
    v1, v2 = Vector(p_bot), Vector(p_top)
    dv = v2 - v1
    L = dv.length
    mid = (v1 + v2) * 0.5
    pitch = math.degrees(math.atan2(dv.z, math.hypot(dv.x, dv.y)))
    yaw = math.degrees(math.atan2(dv.y, dv.x))

    # Stone masonry support cheek wall underneath the sloped bronze channel
    bm_st = bmesh.new()
    vs = [
        bm_st.verts.new((v1.x, v1.y, v1.z)),
        bm_st.verts.new((v2.x, v2.y, v2.z)),
        bm_st.verts.new((v2.x, v2.y, v1.z - 0.2)),
        bm_st.verts.new((v1.x, v1.y, v1.z - 0.2)),
    ]
    bm_st.faces.new(vs)
    bmesh.ops.solidify(bm_st, geom=bm_st.faces[:], thickness=1.15)
    bmesh.ops.recalc_face_normals(bm_st, faces=bm_st.faces)
    mst = bpy.data.meshes.new(f"{name}_Cheek")
    bm_st.to_mesh(mst)
    bm_st.free()
    ost = bpy.data.objects.new(f"{name}_Cheek", mst)
    ost.location = (-0.57, 0, 0)
    ost.data.materials.append(mat_stone)
    col.objects.link(ost)

    # Sloped bronze U-shaped acoustic trough (bottom floor + twin thick raised ribs)
    cp.add_box(f"{name}_TroughB", (mid.x, mid.y, mid.z + 0.16), (L + 0.6, 1.18, 0.22), (0, -pitch, yaw), mat_bronze, col, bevel=0.03)
    for side in (-0.48, 0.48):
        nx = -math.sin(math.radians(yaw)) * side
        ny =  math.cos(math.radians(yaw)) * side
        cp.add_box(f"{name}_Rim_{side:+.2f}", (mid.x + nx, mid.y + ny, mid.z + 0.44), (L + 0.6, 0.22, 0.48),
                   (0, -pitch, yaw), mat_bronze, col, bevel=0.035)
    # Sculpted bronze terminal trumpet scroll box at stair foot!
    cp.add_box(f"{name}_FootBox", (v1.x, v1.y - 0.55, v1.z + 0.52), (1.35, 1.45, 0.92), (0, 0, 0), mat_bronze, col, bevel=0.06)


def build_royal_thatch_hall(name, loc, width, depth, h_col, rot_z_deg, mat_wood, mat_thatch, mat_stone, col, double_tier=True):
    """Solemn high-terrace Zhou royal thatched timber hall with double-tier hipped roof."""
    lx, ly, lz = loc
    # Stone podium + colonnade
    cp.add_box(f"{name}_Base", (lx, ly, lz + 0.45), (width + 1.8, depth + 1.8, 0.90), (0, 0, rot_z_deg), mat_stone, col, bevel=0.05)
    cp.add_box(f"{name}_Core", (lx, ly + 0.4, lz + 0.90 + h_col * 0.5), (width * 0.84, depth * 0.72, h_col), (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
    for i in range(5):
        ox = -width * 0.44 + width * 0.88 * (i / 4.0)
        cp.add_box(f"{name}_Col_{i}", (lx + ox, ly - depth * 0.42, lz + 0.90 + h_col * 0.5), (0.34, 0.34, h_col), (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
    # Lower hipped thatch roof + optional upper clerestory tier
    tiers = [(width + 2.6, depth + 2.6, 1.85, lz + 0.90 + h_col)]
    if double_tier:
        tiers.append((width * 0.74, depth * 0.66, 2.25, lz + 0.90 + h_col + 1.95))
        cp.add_box(f"{name}_Clerestory", (lx, ly, lz + 0.90 + h_col + 1.45), (width * 0.66, depth * 0.56, 1.35), (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
    for ti, (rw, rd, rh, rz_off) in enumerate(tiers):
        bm = bmesh.new()
        w2, d2 = rw * 0.5, rd * 0.5
        v0 = bm.verts.new((-w2, -d2, 0))
        v1 = bm.verts.new(( w2, -d2, 0))
        v2 = bm.verts.new(( w2,  d2, 0))
        v3 = bm.verts.new((-w2,  d2, 0))
        v4 = bm.verts.new((-w2 * 0.58, 0, rh))
        v5 = bm.verts.new(( w2 * 0.58, 0, rh))
        bm.faces.new((v0, v1, v5, v4))
        bm.faces.new((v2, v3, v4, v5))
        bm.faces.new((v1, v2, v5))
        bm.faces.new((v3, v0, v4))
        bm.faces.new((v3, v2, v1, v0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mr = bpy.data.meshes.new(f"{name}_Roof_{ti}")
        bm.to_mesh(mr)
        bm.free()
        or_ = bpy.data.objects.new(f"{name}_Roof_{ti}", mr)
        or_.location = (lx, ly, rz_off)
        or_.rotation_euler = (0, 0, math.radians(rot_z_deg))
        or_.data.materials.append(mat_thatch)
        cp.apply_weathering(or_, strength=0.06, subdiv=1, tex_name=f"{name}_R_{ti}", scale=0.30)
        col.objects.link(or_)


def build_z23_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2301)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.45,
                                 preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=125.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.48, exposure=0.04)

    c_plz = cp.make_col("Z23_Plaza_Terrace")
    c_roy = cp.make_col("Z23_RoyalCitadel_Stairs")
    c_fnd = cp.make_col("Z23_LeftFoundryZone")
    c_prp = cp.make_col("Z23_Props_Weapons_Dings")
    c_nat = cp.make_col("Z23_Mountains_CC0")
    c_cam = cp.make_col("Z23_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z23_PlazaFlagstone", "monastery_stone_floor", scale=0.40, sat=0.42, val=0.58, rough_bias=-0.06, bump_str=0.76, wet_puddle=0.28, moss_tint=0.22, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("Z23_CycloStone",     "mossy_stone_wall", scale=0.38, sat=0.42, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.34, ao_strength=0.72, disp_scale=0.036)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z23_CitadelEarth", "clay_plaster", "sandstone_cracks", scale=0.28, sat=0.72, val=0.56, ground_z=2.0, disp_scale=0.042)
    mat_wood   = cp.make_box_pbr_mat("Z23_DarkTimber",     "bark_brown_02", scale=0.52, sat=0.40, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("Z23_RoyalThatch",    "reed_roof_04", scale=0.46, sat=0.66, val=0.48, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_bronze = cp.make_sculpted_bronze_mat("Z23_AcousticBronze")
    mat_cloth  = cp.make_box_pbr_mat("Z23_ZhouBanner",     "clay_plaster", scale=1.20, sat=0.60, val=0.52, hue=0.48, rough_bias=0.18, bump_str=0.45, ao_strength=0.65)
    mat_mtn    = cp.make_box_pbr_mat("Z23_MistMountain",   "mud_forest", scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.72, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z23")

    # Dark foundry chimney smoke material
    mat_dksmk = mat_smoke.copy()
    mat_dksmk.name = "Z23_FoundryDarkSmoke"
    for n in mat_dksmk.node_tree.nodes:
        if n.type == 'VOLUME_PRINCIPLED':
            n.inputs["Color"].default_value = (0.14, 0.14, 0.15, 1.0)
        elif n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.42) < 0.05:
            n.inputs[1].default_value = 1.15

    cc0 = cp.CC0Library()

    # 1. Vast Wet Flagstone Parade Plaza + Raised Foreground Steps & Low Wooden Inspection Platforms!
    cp.add_box("ParadePlaza_Ground", (0.0, 10.0, -0.30), (95.0, 80.0, 0.60), (0, 0, 0), mat_flag, c_plz, bevel=0.0)
    # Foreground low stepped stone retaining lip
    cp.build_cyclopean_wall("FG_CurbL", (-14.0, -10.5), (-4.5, -10.5), -0.8, 0.92, 0.85, mat_stone, c_plz, rng, course_h=0.28, block_w=0.72)
    cp.build_cyclopean_wall("FG_CurbR", ( -0.5, -10.5), (14.0, -10.5), -0.8, 0.92, 0.85, mat_stone, c_plz, rng, course_h=0.28, block_w=0.72)
    for i in range(4):
        cp.add_box(f"FG_PlzStep_{i}", (-2.5, -11.4 + i * 0.36, -0.60 + i * 0.20), (4.2, 0.40, 0.22), (0, 0, 0), mat_stone, c_plz, bevel=0.02)

    # Two low wooden parade review platforms
    for idx, (px, py, pw, pd) in enumerate([(-6.5, 4.5, 4.2, 2.4), (7.5, -6.5, 4.0, 2.8)]):
        cp.add_box(f"WoodPlat_{idx}", (px, py, 0.42), (pw, pd, 0.14), (0, 0, 0), mat_wood, c_prp, bevel=0.015)
        for sx in (-pw * 0.42, 0, pw * 0.42):
            for sy in (-pd * 0.40, pd * 0.40):
                cp.add_box(f"WPLeg_{idx}_{sx:+.1f}_{sy:+.1f}", (px + sx, py + sy, 0.20), (0.16, 0.16, 0.40), (0, 0, 0), mat_wood, c_prp, bevel=0.01)

    # 2. Towering Monumental Battered Rammed-Earth Royal Citadel Podium (Z = 0..8.8m!)
    # Lower cyclopean stone base course (Z=0..2.8m) + massive battered rammed-earth upper wall (Z=2.6..8.8m)
    cp.add_box("CitadelMass_Core", (12.0, 26.5, 4.4), (48.0, 20.0, 8.8), (0, 0, 0), mat_earth, c_roy, bevel=0.08)
    cp.build_cyclopean_wall("CitadelBase_L", (-11.5, 16.5), ( 0.8, 16.5), 0.0, 3.0, 1.35, mat_stone, c_roy, rng, course_h=0.45, block_w=0.95)
    cp.build_cyclopean_wall("CitadelBase_R", ( 10.2, 16.5), (32.0, 16.5), 0.0, 3.0, 1.35, mat_stone, c_roy, rng, course_h=0.45, block_w=0.95)
    cp.build_rammed_earth_wall("CitadelEarth_L", (-11.5, 16.6), ( 0.8, 16.6), 2.8, 6.0, 2.2, mat_earth, None, c_roy, rng, thatch_cap=False, erode_top=0.08)
    cp.build_rammed_earth_wall("CitadelEarth_R", ( 10.2, 16.6), (32.0, 16.6), 2.8, 6.0, 2.2, mat_earth, None, c_roy, rng, thatch_cap=False, erode_top=0.08)
    # 3 Massive tapered cyclopean stone wall buttresses (扶壁石垛)
    for bx in (-1.6, 13.8, 22.5):
        cp.build_cyclopean_wall(f"Buttress_{bx:+.1f}", (bx - 0.9, 15.8), (bx + 0.9, 15.8), 0.0, 8.6, 1.65, mat_stone, c_roy, rng, course_h=0.48, block_w=0.85)
    # Upper stone parapet balustrade along citadel podium crest (Z=8.8m)
    for px in range(-10, 30, 2):
        if 0 <= px <= 10:
            continue
        cp.add_box(f"ParapetPost_{px}", (px, 16.2, 9.35), (0.28, 0.28, 1.10), (0, 0, 0), mat_stone, c_roy, bevel=0.02)
    cp.add_box("ParapetRail_L", (-5.5, 16.2, 9.75), (12.0, 0.24, 0.18), (0, 0, 0), mat_stone, c_roy, bevel=0.02)
    cp.add_box("ParapetRail_R", (19.5, 16.2, 9.75), (18.0, 0.24, 0.18), (0, 0, 0), mat_stone, c_roy, bevel=0.02)

    # 3. HERO CENTERPIECE: Grand 10m-Wide Royal Stone Staircase + Twin Sloped Patinated Bronze Acoustic Guide Rails!
    n_steps = 32
    st_x = 5.5
    for i in range(n_steps):
        t = i / (n_steps - 1)
        sy = 2.6 + t * 14.0
        sz = 0.14 + t * 8.66
        cp.add_box(f"RoyalStair_{i}", (st_x, sy, sz * 0.5), (7.6, 0.58, sz), (0, 0, 0), mat_stone, c_roy, bevel=0.025)
    # Iconic twin curved patinated bronze acoustic guide channels (青铜导声槽护栏!) flanking left & right of stairs!
    build_acoustic_stair_flank("AcousticRail_L", (st_x - 4.35, 2.2, 0.20), (st_x - 4.35, 16.6, 8.95), mat_bronze, mat_stone, c_roy)
    build_acoustic_stair_flank("AcousticRail_R", (st_x + 4.35, 2.2, 0.20), (st_x + 4.35, 16.6, 8.95), mat_bronze, mat_stone, c_roy)

    # 4. Royal High-Terrace Thatched Zhou Gate Hall + Flanking Pavilions + Ritual Banners!
    build_royal_thatch_hall("RoyalGateHall_Main",  ( 7.2, 22.8, 8.8), 13.5, 7.8, 4.2, 0.0, mat_wood, mat_thatch, mat_stone, c_roy, double_tier=True)
    build_royal_thatch_hall("RoyalPavilion_Left",  (-4.2, 21.8, 8.8),  8.5, 6.2, 3.4, 0.0, mat_wood, mat_thatch, mat_stone, c_roy, double_tier=False)
    build_royal_thatch_hall("RoyalPavilion_Right", (20.8, 22.2, 8.8),  9.2, 6.4, 3.6, 0.0, mat_wood, mat_thatch, mat_stone, c_roy, double_tier=False)
    for idx, bl in enumerate([(-8.8, 16.5, 9.2), (-0.8, 16.5, 9.2), (16.2, 16.5, 9.2), (-0.4, 2.4, 0.0), (11.2, 1.2, 0.0)]):
        build_zhou_banner(f"ZhouBanner_{idx}", bl, 4.2, mat_wood, mat_cloth, c_prp)

    # 5. Left Foundry District Continuation: Chimney Furnace, Glowing Casting Pit, Smelting Sheds & Black Smoke Plumes!
    cp.build_zhou_timber_shed("FoundryShed_Mid",  (-7.2, 11.8, 0.0), 7.8, 4.4, 3.2, 3.6, 8.0, mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=3, gable=True, ridge_h=1.4)
    cp.build_zhou_timber_shed("FoundryShed_Left", (-16.5, 5.2, 0.0), 7.2, 4.8, 3.2, 3.6, 78.0, mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=3, gable=True, ridge_h=1.4)
    # Towering clay smelting chimney furnace with glowing blast hearth & billowing dark smoke!
    cp.add_cyl("SmeltChimney", (-15.2, 12.2, 0.0), (-15.2, 12.2, 5.6), 1.45, 0.65, mat_earth, c_fnd, 16)
    cp.add_box("SmeltPit_Curb", (-10.8, 7.6, 0.25), (3.8, 3.2, 0.50), (0, 0, 12), mat_stone, c_fnd, bevel=0.04)
    cp.add_box("SmeltPit_Glow", (-10.8, 7.6, 0.42), (2.4, 1.8, 0.14), (0, 0, 12), mat_flame, c_fnd, bevel=0.02)
    cp.add_safe_point_light("SmeltPit_Light", (-10.8, 7.6, 1.2), 320.0, (1.0, 0.42, 0.08), 0.65, c_fnd)
    cp.add_safe_point_light("Chimney_Light",  (-14.6, 11.4, 1.2), 260.0, (1.0, 0.40, 0.08), 0.50, c_fnd)
    cp.add_safe_point_light("ShedFire_Light", (-7.6, 10.6, 1.2), 280.0, (1.0, 0.42, 0.08), 0.55, c_fnd)
    # Billowing dark industrial foundry smoke plumes rising high against the overcast sky!
    for idx, (sx, sy, sz, rx, ry, rz_s) in enumerate([
        (-15.5, 12.2, 8.8, 2.2, 2.2, 4.8),
        (-16.8, 12.6, 12.5, 3.2, 3.0, 4.2),
        (-8.2,  10.8, 7.6, 2.0, 2.0, 4.2),
        (-9.6,  11.2, 11.4, 2.8, 2.6, 4.0),
    ]):
        bm_sm = bmesh.new()
        bmesh.ops.create_icosphere(bm_sm, subdivisions=2, radius=1.0)
        bmesh.ops.scale(bm_sm, vec=(rx, ry, rz_s), verts=bm_sm.verts)
        msm = bpy.data.meshes.new(f"FoundryPlume_{idx}")
        bm_sm.to_mesh(msm)
        bm_sm.free()
        osm = bpy.data.objects.new(f"FoundryPlume_{idx}", msm)
        osm.location = (sx, sy, sz)
        osm.data.materials.append(mat_dksmk)
        osm.visible_shadow = False
        osm.visible_glossy = False
        c_fnd.objects.link(osm)

    # Rear distant fortress wall & watchtower closing the left foundry horizon
    cp.build_rammed_earth_wall("FarFortWall_L", (-28.0, 20.5), (-11.0, 20.5), 0.0, 5.2, 1.8, mat_earth, None, c_fnd, rng, thatch_cap=False, erode_top=0.06)
    cp.build_zhou_timber_shed("FarWatchtower_L", (-17.5, 20.5, 5.2), 4.8, 3.8, 2.6, 2.6, 0.0, mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=2, gable=True, ridge_h=1.3)

    # 6. Parade Plaza Bronze Dings, Blazing Braziers & Halberd Weapon Racks!
    for idx, (hl, hyaw) in enumerate([
        ((-8.8, -7.8, 0.0),  14), ((-1.2, -10.2, 0.0), 12), (( 1.8, -10.8, 0.0), 10),
        ((-2.2,  2.2, 0.0),   4), ((11.6,  0.6, 0.0),  -8), ((14.2, -0.4, 0.0), -10),
    ]):
        build_halberd_rack(f"HalberdRack_{idx}", hl, hyaw, mat_wood, mat_bronze, c_prp)

    cp.build_hero_bronze_brazier("Z23_Ding_FGL1",   (-7.6, -7.2, 0.0), 1.25, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z23_Ding_FGL2",   (-3.6, -9.2, 0.0), 1.25, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z23_Ding_StairR", (13.2,  5.5, 0.0), 1.48, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z23_Braz_StairL", ( 0.4,  1.8, 0.0), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True)
    cp.build_hero_bronze_brazier("Z23_Braz_StairR", (10.5,  1.6, 0.0), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True)
    cp.build_hero_bronze_brazier("Z23_Braz_FGR",    ( 8.8, -9.6, 0.0), 0.86, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True)

    # Misty forested mountains behind left foundry horizon
    cp.build_layered_mist_mountains(
        "Z23_LeftFarHills", (-58.0, 12.0), (26.0, 95.0), -3.0,
        lambda x, y: (y - 26.0) * 0.24 + 3.8 * math.sin(x * 0.10) + 2.4 * math.cos(x * 0.20),
        mat_mtn, cc0, c_nat, rng, n_trees=26, mist_mat=mat_smoke
    )

    # 21mm Sweeping Elevated Plaza Camera
    cam_d = bpy.data.cameras.new("Z23_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 350.0
    cam_o = bpy.data.objects.new("Z23_HeroCam", cam_d)
    cam_o.location = (-3.2, -16.5, 5.45)
    direction = Vector((2.6, 12.0, 4.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z23_分界大校场与登台御道广场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z23_分界大校场与登台御道广场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z23 v1 Cinema Boundary Parade Plaza rendered: {out_jpg}")


if __name__ == "__main__":
    build_z23_scene()
