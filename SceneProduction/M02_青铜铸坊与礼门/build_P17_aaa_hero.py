# -*- coding: utf-8 -*-
"""
P17 东城垣马道与观礼连桥 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图蓝金暮色下的巍峨东城垣马道与观礼高架连桥：
- 暮色冷暖交汇天光（左冷蓝暮云、右暖金晚霞），斜贯画面的【高耸夯土城墙与青石马道连桥】
  （两侧带射孔石堞墙垛、右侧周期性伸出石质排水吐口、桥体下方开拱形石框穿墙门洞通向内院！）；
- 桥面矗立【两座绿锈青铜箍饰重木牌坊框架】+【3 座熊熊燃烧的青铜三足火盆】；
- 桥左纵深列阵【三座双檐灰瓦重木望楼】（巍峨收分夯土台基、石框城门与青铜铺首衔环、挑出木栏回廊）；
- 桥右远端收尾于【崇高夯土悬钟观礼台】（石阶登台 + 巨型户外五枚编钟双梁大钟架 + 左右燃火炬台！）；
- 右下内院青石地坪、瓦顶院墙、两架钟磬架与燃烧青铜火鼎层次拉满！
"""
import bpy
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


def build_double_eave_tower(name, center_xy, base_z, tower_w, tower_h, yaw_deg,
                            mat_earth, mat_stone, mat_wood, mat_tile, mat_bronze, mat_blk, col, rng, has_gate=False):
    cx, cy = center_xy
    # Battered rammed-earth bastion podium
    for i in range(6):
        t = i / 5.0
        w = tower_w * (1.0 - 0.14 * t)
        sh = tower_h / 6.0
        cp.add_box(f"{name}_Base_{i}", (cx, cy, base_z + (i + 0.5) * sh), (w, w, sh + 0.04),
                   (0, 0, yaw_deg), mat_earth, col, bevel=0.05)
    top_z = base_z + tower_h
    tw = tower_w * 0.84
    if has_gate:
        rz = math.radians(yaw_deg)
        fx, fy = math.sin(rz), -math.cos(rz)
        gx, gy = cx + fx * (tower_w * 0.48), cy + fy * (tower_w * 0.48)
        cp.add_box(f"{name}_GateRec", (gx, gy, base_z + 2.2), (2.2, 0.55, 3.4), (0, 0, yaw_deg), mat_blk, col, bevel=0.0)
        cp.add_box(f"{name}_GateLin", (gx, gy, base_z + 4.05), (2.8, 0.72, 0.42), (0, 0, yaw_deg), mat_stone, col, bevel=0.03)
        cp.add_box(f"{name}_Plaque",  (gx, gy, base_z + 4.95), (1.85, 0.25, 0.72), (0, 0, yaw_deg), mat_bronze, col, bevel=0.02)
    # Perimeter timber balcony deck & balustrade
    cp.add_box(f"{name}_Deck", (cx, cy, top_z + 0.16), (tw + 1.3, tw + 1.3, 0.32), (0, 0, yaw_deg), mat_wood, col, bevel=0.03)
    for side in (-1, 1):
        rad = math.radians(yaw_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        off = tw * 0.5 + 0.55
        cp.add_box(f"{name}_BalX_{side}", (cx - sa * off * side, cy + ca * off * side, top_z + 0.92),
                   (tw + 1.2, 0.14, 0.16), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
        cp.add_box(f"{name}_BalY_{side}", (cx + ca * off * side, cy + sa * off * side, top_z + 0.92),
                   (0.14, tw + 1.2, 0.16), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
    # Lower timber story + sweeping pitched grey-tile gable/hip roof (SEATED SOLIDLY!)
    cp.add_box(f"{name}_Core1", (cx, cy, top_z + 1.45), (tw * 0.78, tw * 0.78, 2.75), (0, 0, yaw_deg), mat_wood, col, bevel=0.03)
    cp.build_zhou_timber_shed(f"{name}_Tier1", (cx, cy, top_z + 0.24), tw + 0.7, tw + 0.7, 2.65, 2.65, yaw_deg,
                              mat_wood, mat_tile, mat_stone, col, n_cols_x=4, gable=True, ridge_h=1.25)
    # Upper narrower watchtower story seated DIRECTLY INTO Tier1 roof (zero floating gap!) + crowning pitched roof
    u_z = top_z + 2.85
    uw = tw * 0.66
    cp.add_box(f"{name}_Core2", (cx, cy, u_z + 1.25), (uw * 0.86, uw * 0.86, 2.50), (0, 0, yaw_deg), mat_wood, col, bevel=0.02)
    cp.build_zhou_timber_shed(f"{name}_Tier2", (cx, cy, u_z + 0.15), uw + 0.4, uw + 0.4, 2.05, 2.05, yaw_deg,
                              mat_wood, mat_tile, mat_stone, col, n_cols_x=3, gable=True, ridge_h=1.35)


def build_p17_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11701)

    # Rich blue-gold dusk twilight so glowing bronze braziers & stone battlements pop!
    cp.setup_overcast_hdri_world(scene, strength=0.92, rot_deg=62.0, sun_elev=12.0, sun_azim=-40.0, sun_energy=1.35, preset="dusk_twilight", sky_sat=0.62, sky_contrast=0.34, sun_color=(1.0, 0.72, 0.44))
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=125.0,
                           mist_color=(0.22, 0.25, 0.32), mist_strength=0.42, exposure=0.10)

    c_via = cp.make_col("P17_Viaduct_Parapet")
    c_twr = cp.make_col("P17_Watchtowers_BellBastion")
    c_crt = cp.make_col("P17_LowerCourtyard")
    c_prp = cp.make_col("P17_Portals_Braziers_Bells")
    c_nat = cp.make_col("P17_Foliage_Hills")
    c_cam = cp.make_col("P17_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P17_BridgeFlag",   "monastery_stone_floor", scale=0.44, sat=0.42, val=0.56, rough_bias=0.02, bump_str=0.76, moss_tint=0.20, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("P17_MerlonStone",  "mossy_stone_wall", scale=0.48, sat=0.38, val=0.64, rough_bias=0.04, bump_str=0.84, moss_tint=0.22, ao_strength=0.72, disp_scale=0.035)
    mat_earth  = cp.make_hero_rammed_earth_mat("P17_RampartEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("P17_DarkTimber",   "bark_brown_02", scale=0.56, sat=0.40, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_tile   = cp.make_box_pbr_mat("P17_GreyTile",     "clay_roof_tiles_02", scale=0.42, sat=0.16, val=0.36, rough_bias=0.02, bump_str=0.46)
    mat_bronze = cp.make_sculpted_bronze_mat("P17_PatinaBronze")
    mat_dirt   = cp.make_box_pbr_mat("P17_CourtDirt",    "stony_dirt_path", scale=0.38, sat=0.54, val=0.48, rough_bias=0.08, bump_str=0.80, moss_tint=0.32, ao_strength=0.70)
    mat_blk = bpy.data.materials.new("P17_DarkVoid")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1.0)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P17")

    cc0 = cp.CC0Library()

    # Local Viaduct Bridge Coordinate Helper (bridge runs straight along +Y, camera looks diagonally from front-left)
    bz = 6.20
    # 1. Monumental Battered Rammed-Earth Viaduct Wall + Flagstone Roadway + Crenellated Stone Parapets!
    cp.add_box("LowerWorldGround", (0.0, 26.0, -0.40), (140.0, 140.0, 0.80), (0, 0, 0), mat_dirt, c_crt, bevel=0.0)
    # Battered viaduct earth body (Y = -8..42, Z = 0..6.2m, X = -2.4..+2.4 at top, widening to 6.8m at base)
    for i in range(6):
        t = i / 5.0
        w = 6.8 - 1.6 * t
        sh = bz / 6.0
        cp.add_box(f"ViaductBody_{i}", (0.0, 17.0, (i + 0.5) * sh), (w, 50.0, sh + 0.04), (0, 0, 0), mat_earth, c_via, bevel=0.05)
    # Roadway flagstone top deck
    cp.add_box("ViaductDeck", (0.0, 17.0, bz + 0.06), (5.2, 50.2, 0.16), (0, 0, 0), mat_flag, c_via, bevel=0.02)
    # Stone parapet curb + rhythmic crenellated merlons with square loopholes along BOTH sides + stone drain spouts!
    for sx in (-2.38, 2.38):
        cp.add_box(f"ParapetBase_{sx:+.1f}", (sx, 17.0, bz + 0.36), (0.58, 50.0, 0.56), (0, 0, 0), mat_stone, c_via, bevel=0.03)
        for iy in range(-6, 41, 2):
            cp.add_box(f"Merlon_{sx:+.1f}_{iy}", (sx, float(iy), bz + 0.86), (0.54, 1.32, 0.52), (0, 0, 0), mat_stone, c_via, bevel=0.03)
            cp.add_box(f"Loophole_{sx:+.1f}_{iy}", (sx, float(iy), bz + 0.82), (0.60, 0.24, 0.24), (0, 0, 0), mat_blk, c_via, bevel=0.0)
    # Protruding stone gutter drain spouts along the right viaduct wall face
    for sy in range(-2, 38, 4):
        cp.add_box(f"DrainSpout_{sy}", (2.92, float(sy), bz - 0.12), (0.92, 0.34, 0.24), (0, 0, 0), mat_stone, c_via, bevel=0.02)

    # Arched stone-framed tunnel gate piercing the right viaduct flank down in the lower courtyard!
    cp.add_box("ViaductGateRec", (2.95, 19.0, 2.1), (1.1, 3.2, 4.2), (0, 0, 0), mat_blk, c_via, bevel=0.0)
    cp.add_box("ViaductGateLin", (2.95, 19.0, 4.35), (1.25, 4.0, 0.48), (0, 0, 0), mat_stone, c_via, bevel=0.03)
    cp.add_box("ViaductGatePlq", (3.12, 19.0, 5.15), (0.28, 1.65, 0.72), (0, 0, 0), mat_bronze, c_via, bevel=0.02)

    # 2. Twin Bronze-Bracketed Timber Archway Portals Straddling the Bridge + 3 Lit Braziers!
    for p_idx, py in enumerate((3.5, 17.5)):
        for sx in (-1.78, 1.78):
            cp.add_box(f"PortalPost_{p_idx}_{sx:+.1f}", (sx, py, bz + 1.85), (0.34, 0.34, 3.70), (0, 0, 0), mat_wood, c_prp, bevel=0.02)
            for cz in (bz + 0.35, bz + 1.85, bz + 2.75):
                cp.add_box(f"PortalCollar_{p_idx}_{sx:+.1f}_{cz:.1f}", (sx, py, cz), (0.42, 0.42, 0.26), (0, 0, 0), mat_bronze, c_prp, bevel=0.015)
        for lz in (bz + 2.05, bz + 2.95):
            cp.add_box(f"PortalBeam_{p_idx}_{lz:.1f}", (0.0, py, lz), (4.65, 0.28, 0.34), (0, 0, 0), mat_wood, c_prp, bevel=0.02)
            for ex in (-2.25, 2.25):
                cp.add_box(f"PortalCap_{p_idx}_{lz:.1f}_{ex:+.1f}", (ex, py, lz), (0.28, 0.34, 0.40), (0, 0, 0), mat_bronze, c_prp, bevel=0.015)
        for kx in (-0.85, 0.0, 0.85):
            cp.add_box(f"PortalStrut_{p_idx}_{kx:+.1f}", (kx, py, bz + 2.50), (0.20, 0.20, 0.72), (0, 0, 0), mat_wood, c_prp, bevel=0.01)

    for b_idx, by in enumerate((11.5, 24.5, 33.5)):
        cp.build_hero_bronze_brazier(f"BridgeBrazier_{b_idx}", (1.32, by, bz + 0.14), 0.76, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)

    # 3. Left Receding Curtain Wall + 3 Towering Double-Eave Grey-Tile Watchtowers!
    cp.add_box("LeftCurtainWall", (-11.5, 20.0, 4.2), (16.0, 3.2, 8.4), (0, 0, 90), mat_earth, c_twr, bevel=0.06)
    cp.add_box("BackCurtainWall", (-2.0, 40.0, 4.2), (24.0, 2.8, 8.4), (0, 0, 0), mat_earth, c_twr, bevel=0.06)
    for iy in range(-6, 38, 2):
        cp.add_box(f"LeftMerlon_{iy}", (-10.2, float(iy), 8.65), (0.52, 1.25, 0.56), (0, 0, 0), mat_stone, c_twr, bevel=0.02)
    build_double_eave_tower("WatchTwr_1", (-8.8,  5.0), 0.0, 7.6, 8.8, 0.0, mat_earth, mat_stone, mat_wood, mat_tile, mat_bronze, mat_blk, c_twr, rng, has_gate=False)
    build_double_eave_tower("WatchTwr_2", (-8.8, 19.5), 0.0, 7.6, 8.8, 0.0, mat_earth, mat_stone, mat_wood, mat_tile, mat_bronze, mat_blk, c_twr, rng, has_gate=True)
    build_double_eave_tower("WatchTwr_3", (-8.8, 33.5), 0.0, 7.2, 8.4, 0.0, mat_earth, mat_stone, mat_wood, mat_tile, mat_bronze, mat_blk, c_twr, rng, has_gate=False)

    # 4. Far-Right Monumental Outdoor 5-Bell Bianzhong Bastion Crowning the Viaduct End!
    bx_c, by_c = 1.6, 44.5
    for i in range(5):
        t = i / 4.0
        w = 10.6 - 1.8 * t
        sh = 8.4 / 5.0
        cp.add_box(f"BellBastion_{i}", (bx_c, by_c, (i + 0.5) * sh), (w, 9.8 - 1.5 * t, sh + 0.04), (0, 0, 0), mat_earth, c_twr, bevel=0.05)
    # Stone stair ramp rising from viaduct deck (Z=6.2) up to Bell Bastion (Z=8.4)
    for st in range(8):
        cp.add_box(f"BastionStep_{st}", (0.2, 37.5 + st * 0.42, bz + 0.14 + st * 0.28), (3.4, 0.46, 0.30), (0, 0, 0), mat_stone, c_twr, bevel=0.02)
    # Monumental 5-Bell Bronze & Timber Frame atop Bastion!
    cp.build_zhou_bell_rack_span("BastionBianzhong", (bx_c - 3.6, by_c), (bx_c + 3.6, by_c), 8.4,
                                 tiers=[(3.55, 5, 0.92, 1.35)], mat_wood=mat_bronze, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_prp)
    cp.build_hero_bronze_brazier("BastionTorch_L", (bx_c - 4.2, by_c - 3.0, 8.4), 0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    cp.build_hero_bronze_brazier("BastionTorch_R", (bx_c + 4.2, by_c - 3.0, 8.4), 0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)

    # 5. Lower-Right Inner Courtyard: Stone Walkways, Tile-Capped Walls, Chime Racks & Lit Braziers!
    cp.add_box("CourtFlagWalk", (11.5, 18.0, 0.05), (14.5, 22.0, 0.10), (0, 0, 0), mat_flag, c_crt, bevel=0.02)
    cp.add_box("CourtWallFore", (12.5, 8.5, 1.35), (16.0, 0.55, 2.70), (0, 0, 0), mat_earth, c_crt, bevel=0.03)
    cp.add_box("CourtCapFore",  (12.5, 8.5, 2.78), (16.4, 0.85, 0.26), (0, 0, 0), mat_tile, c_crt, bevel=0.02)
    cp.add_box("CourtWallBack", (13.0, 29.0, 1.45), (18.0, 0.55, 2.90), (0, 0, 0), mat_earth, c_crt, bevel=0.03)
    cp.add_box("CourtCapBack",  (13.0, 29.0, 2.98), (18.4, 0.85, 0.26), (0, 0, 0), mat_tile, c_crt, bevel=0.02)
    cp.build_zhou_timber_shed("CourtSideHall", (19.5, 24.5, 0.0), 6.2, 12.0, 3.4, 3.4, 0.0,
                              mat_wood, mat_tile, mat_stone, c_crt, n_cols_x=3, gable=True, ridge_h=1.85)
    cp.build_hero_bronze_brazier("CourtDing_1", (5.4, 16.5, 0.0), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    cp.build_hero_bronze_brazier("CourtDing_2", (5.4, 21.8, 0.0), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    cp.build_zhou_bell_rack_span("CourtBellRack_1", (11.0, 14.5), (14.5, 14.5), 0.0,
                                 tiers=[(1.75, 5, 0.36, 0.42)], mat_wood=mat_wood, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_prp)
    cp.build_zhou_bell_rack_span("CourtBellRack_2", (12.0, 24.0), (15.5, 24.0), 0.0,
                                 tiers=[(1.75, 5, 0.36, 0.42)], mat_wood=mat_wood, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_prp)

    # Distant rolling twilight trees & hills
    for i, (k, loc, sc) in enumerate([
        ("tree1", (-18.0, 12.0, 0.0), 2.8), ("tree2", (14.0, 42.0, 0.0), 2.5),
        ("tree1", ( 22.0, 48.0, 0.0), 2.6), ("tree2", (-16.0, 48.0, 0.0), 2.9),
    ]):
        cc0.spawn(k, f"P17_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    cp.build_layered_mist_mountains("P17_DuskHills", (-85.0, 95.0), (58.0, 125.0), -1.0,
                                    lambda x, y: 8.5 + 5.5 * math.sin(x * 0.05) + 4.2 * math.cos(y * 0.06),
                                    mat_dirt, cc0, c_nat, rng, n_trees=16)

    # 24mm Cinematic Elevated Diagonal Rampart Viaduct Camera (matching concept art framing!)
    cam_d = bpy.data.cameras.new("P17_HeroCam")
    cam_d.lens = 24.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 360.0
    cam_o = bpy.data.objects.new("P17_HeroCam", cam_d)
    cam_o.location = (5.85, -4.85, 9.65)
    direction = Vector((-1.45, 22.0, 8.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P17_东城垣马道与观礼连桥.jpg")
    out_blend = os.path.join(ZONES_DIR, "P17_东城垣马道与观礼连桥.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P17 v1 Cinema Dusk East Rampart Viaduct & Bell Bastion rendered: {out_jpg}")


if __name__ == "__main__":
    build_p17_scene()
