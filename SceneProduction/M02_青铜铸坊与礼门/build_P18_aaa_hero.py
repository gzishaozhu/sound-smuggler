# -*- coding: utf-8 -*-
"""
P18 西城垣单向撤离栈道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图夕阳斜照黄土高墙与悬崖木构单向撤离栈道：
- 明亮斜阳自右侧斜射，左半画面巍峨【高耸收分黄土夯层城垣巨墙】（底部粗犷青苔乱石砌基、上部探出穿墙方木拉筋头！）；
- 视觉核心焦点：紧贴夯土城脚向远方陡崖逐级跌落的【沧桑老木板单向撤离栈道】
  （逐块留缝老旧木板踏面、错落阶梯段与平台、下方撑地斜撑木柱架、右侧 0.95m 高双横杠原木扶手护栏！）；
- 栈道终点直穿【双墩夯土暗门敌台】（深阴影重木过梁门架、半掩铜钉木门、探出挑梁木头、右侧蜿蜒堞墙）；
- 右远景黄土丘陵峡谷与沿山脊蜿蜒远去的夯土城垣与两座望楼，苍凉厚重的西周风貌一览无余！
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


def build_p18_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11801)

    # Warm golden late-afternoon sunlight raking from right-front across the loess fortress wall!
    cp.setup_overcast_hdri_world(scene, strength=0.92, rot_deg=55.0, sun_elev=19.0, sun_azim=68.0, sun_energy=5.20, preset="golden_sun", sky_sat=0.58, sky_contrast=0.32, sun_color=(1.0, 0.86, 0.62))
    cp.setup_cinema_render(scene, samples=128, mist_start=42.0, mist_depth=190.0,
                           mist_color=(0.86, 0.82, 0.72), mist_strength=0.38, exposure=-0.04)

    c_wal = cp.make_col("P18_LoessFortressWall")
    c_cat = cp.make_col("P18_TimberCatwalk")
    c_gat = cp.make_col("P18_PosternGate")
    c_ter = cp.make_col("P18_LoessHills_DistantWall")
    c_cam = cp.make_col("P18_Camera")

    # World-Space BOX PBR Materials (warm sun-baked loess strata, mossy stone footing, weathered dark timber!)
    mat_loess = cp.make_hero_rammed_earth_mat("P18_LoessStrata", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_stone = cp.make_box_pbr_mat("P18_MossFooting", "mossy_stone_wall", scale=0.46, sat=0.48, val=0.64, rough_bias=0.06, bump_str=0.84, moss_tint=0.38, ao_strength=0.72, disp_scale=0.035)
    mat_wood  = cp.make_box_pbr_mat("P18_WeathPlank",  "bark_brown_02", scale=0.62, sat=0.38, val=0.26, rough_bias=0.10, bump_str=0.80, ao_strength=0.74)
    mat_cliff = cp.make_box_pbr_mat("P18_LoessSlope",  "stony_dirt_path", scale=0.32, sat=0.76, val=0.48, rough_bias=0.14, bump_str=0.80, moss_tint=0.18, ao_strength=0.70)
    mat_tile  = cp.make_box_pbr_mat("P18_DistTile",    "clay_roof_tiles_02", scale=0.44, sat=0.22, val=0.38, rough_bias=0.05, bump_str=0.42)
    mat_blk = bpy.data.materials.new("P18_GateShadow")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.015, 0.014, 0.012, 1.0)

    cc0 = cp.CC0Library()

    # 1. Steep Rocky Loess Slope Cleanly Below the Catwalk (Z_top = -2.8..-3.1m under catwalk, anchoring trestle legs!)
    cp.add_box("SlopeBase", (10.5, 22.0, -7.2), (36.0, 78.0, 3.0), (0, 16, 0), mat_cliff, c_ter, bevel=0.0)
    for i in range(16):
        cc0.spawn(rng.choice(["moss_rk", "boulder"]), f"P18_SlopeRk_{i}",
                  (rng.uniform(2.2, 11.0), rng.uniform(-1.0, 20.0), rng.uniform(-4.6, -2.8)),
                  scale=rng.uniform(0.85, 1.65), rot_deg=(rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(0, 360)), col=c_ter)

    # 2. Towering Left Battered Horizontal-Strata Loess Fortress Wall (Z = -1.5..15.5m!)
    # Stepped battered slabs + cyclopean mossy stone masonry base (Z = 0..2.5m) + protruding timber tie-beams!
    for i in range(10):
        t = i / 9.0
        wx = -4.2 - 1.35 * t
        sh = 1.65
        cp.add_box(f"MainFortWall_{i}", (wx, 4.5, -0.5 + (i + 0.5) * sh), (5.2, 23.0, sh + 0.06),
                   (0, 0, 0), mat_loess, c_wal, bevel=0.08)
    cp.build_cyclopean_wall("WallStoneFoot", (-1.58, -6.5), (-1.58, 15.8), 0.0, 2.35, 0.78,
                            mat_stone, c_wal, rng, course_h=0.34, block_w=0.68)
    # Protruding weathered square timber tie-beam ends along upper face of the wall!
    for ty in (4.5, 7.2, 9.8, 12.2, 14.5):
        cp.add_box(f"WallTieBeam_{ty:.1f}", (-2.15, ty, 12.8), (1.35, 0.28, 0.28), (0, 0, 0), mat_wood, c_wal, bevel=0.02)

    # 3. HERO CENTERPIECE: Stepped Weathered Timber Plank Cliffside One-Way Catwalk on Trestle Legs!
    # Segment A (Landing 1: Y = -4.0..2.4, Z = 2.05) -> Stair 1 (Y = 2.4..5.2, Z = 2.05 -> 1.15)
    # -> Segment B (Landing 2: Y = 5.2..8.6, Z = 1.15) -> Stair 2 (Y = 8.6..12.2, Z = 1.15 -> 0.10)
    # -> Segment C (Gate Approach Deck: Y = 12.2..19.5, Z = 0.10)
    def get_walk_z(y):
        if y <= 2.4:
            return 2.05
        elif y <= 5.2:
            return 2.05 - 0.90 * ((y - 2.4) / 2.8)
        elif y <= 8.6:
            return 1.15
        elif y <= 12.2:
            return 1.15 - 1.05 * ((y - 8.6) / 3.6)
        return 0.10

    # Individual weathered cross-planks with authentic rustic gaps & jitter!
    y_cur = -4.2
    p_idx = 0
    while y_cur < 19.2:
        wz = get_walk_z(y_cur)
        pw = 2.15 if y_cur < 12.5 else 2.25
        cx = -0.35 if y_cur < 12.5 else -0.25
        cp.add_box(f"CatPlank_{p_idx}", (cx + rng.uniform(-0.04, 0.04), y_cur, wz + rng.uniform(-0.015, 0.015)),
                   (pw, 0.24, 0.075), (rng.uniform(-1.5, 1.5), rng.uniform(-1.0, 1.0), rng.uniform(-1.5, 1.5)),
                   mat_wood, c_cat, bevel=0.01)
        y_cur += 0.295
        p_idx += 1

    # Longitudinal stringer beams under the planks
    for seg_y0, seg_y1 in ((-4.2, 2.4), (2.4, 5.2), (5.2, 8.6), (8.6, 12.2), (12.2, 19.2)):
        z0, z1 = get_walk_z(seg_y0) - 0.14, get_walk_z(seg_y1) - 0.14
        for sx in (-1.15, 0.52):
            cp.add_cyl(f"Stringer_{seg_y0:.1f}_{sx:+.1f}", (sx, seg_y0, z0), (sx, seg_y1, z1), 0.10, 0.10, mat_wood, c_cat, 6)

    # Tall vertical trestle legs, X-braces, and sturdy 0.95m-high twin-rail cliffside guardrails!
    post_ys = [-3.0, -0.5, 2.3, 5.2, 8.5, 12.0, 15.2]
    for i, py in enumerate(post_ys):
        wz = get_walk_z(py)
        # Outer trestle leg reaching deep into slope + continuing up as 0.98m guardrail post
        cp.add_box(f"TrestlePostR_{i}", (0.68, py, (wz + 1.02 - 4.2) * 0.5), (0.18, 0.18, wz + 5.22), (0, 0, 0), mat_wood, c_cat, bevel=0.015)
        cp.add_box(f"TrestlePostL_{i}", (-1.22, py, (wz - 3.6) * 0.5), (0.16, 0.16, wz + 3.6), (0, 0, 0), mat_wood, c_cat, bevel=0.015)
        # Cross-ledger & diagonal knee strut under deck
        cp.add_box(f"CrossLedger_{i}", (-0.28, py, wz - 0.24), (2.25, 0.16, 0.18), (0, 0, 0), mat_wood, c_cat, bevel=0.01)
        cp.add_cyl(f"KneeBrace_{i}", (0.64, py, wz - 1.55), (-0.85, py, wz - 0.22), 0.065, 0.065, mat_wood, c_cat, 6)
        if i > 0:
            py0 = post_ys[i - 1]
            wz0 = get_walk_z(py0)
            for rh in (0.50, 0.94):
                cp.add_cyl(f"GuardRail_{i}_{rh:.1f}", (0.68, py0, wz0 + rh), (0.68, py, wz + rh), 0.055, 0.055, mat_wood, c_cat, 6)
            cp.add_cyl(f"LongBrace_{i}", (0.68, py0, wz0 - 1.85), (0.68, py, wz - 0.35), 0.06, 0.06, mat_wood, c_cat, 6)

    # 4. Fortified Rammed-Earth Postern Exit Gatehouse (Y = 16.5..21.5) — Stone Foundations Deeply Rooted to Z=-5.5m!
    for side, gx in (("L", -2.85), ("R", 2.95)):
        cp.add_box(f"GateBastStone_{side}", (gx, 18.8, -1.75), (3.4, 4.4, 6.8), (0, 0, 0), mat_stone, c_gat, bevel=0.05)
        cp.add_box(f"GateBastEarth_{side}", (gx, 18.8,  3.65), (3.1, 4.1, 4.4), (0, 0, 0), mat_loess, c_gat, bevel=0.06)
        cp.add_box(f"GateParapet_{side}",   (gx, 18.8,  6.20), (3.15, 0.85, 0.85), (0, 0, 0), mat_loess, c_gat, bevel=0.05)
    # Overhead earthen bridge arch & protruding lintel beams
    cp.add_box("GateBridgeTop", (0.05, 18.8, 5.25), (3.6, 3.9, 1.55), (0, 0, 0), mat_loess, c_gat, bevel=0.05)
    cp.add_box("GateHeaderBeam", (0.05, 16.75, 4.48), (6.8, 0.34, 0.32), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    for bx in (-2.4, -1.2, 0.0, 1.2, 2.4, 3.8):
        cp.add_box(f"GateBeamEnd_{bx:+.1f}", (bx, 16.45, 4.48), (0.24, 0.72, 0.24), (0, 0, 0), mat_wood, c_gat, bevel=0.015)
    # Heavy recessed timber portal frame + half-open plank door revealing passage beyond
    for sx in (-1.22, 1.32):
        cp.add_box(f"GateJamb_{sx:+.1f}", (sx, 16.95, 2.25), (0.34, 0.42, 4.4), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GateCrossTruss", (0.05, 16.95, 3.65), (2.75, 0.32, 0.32), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GateDoorHalfL", (-0.82, 17.65, 1.80), (0.14, 1.25, 3.55), (0, 0,  18), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GateDoorHalfR", ( 0.78, 17.55, 1.80), (0.14, 1.25, 3.55), (0, 0, -52), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GatePassageBack", (0.05, 22.8, 0.4), (3.8, 0.4, 8.2), (0, 0, 0), mat_blk, c_gat, bevel=0.0)
    cp.add_box("GateFloorDeck",   (0.05, 19.8, -0.25), (3.4, 6.4, 0.7), (0, 0, 0), mat_stone, c_gat, bevel=0.02)
    # Continuation outer bastion wall deeply rooted into slope extending right from gatehouse!
    cp.add_box("RightOuterWallBase", (10.2, 19.6, -2.2), (16.5, 2.8, 7.6), (0, 0, -14), mat_stone, c_gat, bevel=0.05)
    cp.add_box("RightOuterWall",     (10.2, 19.6,  2.6), (16.5, 2.5, 4.4), (0, 0, -14), mat_loess, c_gat, bevel=0.06)

    # 5. Rolling Sunlit Loess Canyon Hills + Continuous Winding Distant Rampart Wall & 2 Watchtowers!
    def loess_h(x, y):
        return 3.5 + 4.2 * math.sin(x * 0.035) + 3.0 * math.cos((y - 75.0) * 0.03) + max(0.0, (y - 70.0) * 0.10)

    cp.build_layered_mist_mountains("P18_LoessRidge", (-45.0, 145.0), (55.0, 195.0), -5.0,
                                    loess_h, mat_loess, cc0, c_ter, rng, n_trees=6)
    # Clean continuous winding rampart curtain wall seated solidly along the sunlit loess ridge!
    wpts = [(-8.0, 74.0), (6.0, 70.0), (18.0, 62.0), (28.0, 56.0), (42.0, 60.0)]
    for i in range(len(wpts) - 1):
        (x1, y1), (x2, y2) = wpts[i], wpts[i + 1]
        z_wall = -5.0 + min(loess_h(x1, y1), loess_h(x2, y2)) - 2.0
        cp.build_rammed_earth_wall(f"DistWallSeg_{i}", (x1, y1), (x2, y2), z_wall, 5.2, 1.55,
                                   mat_loess, None, c_ter, rng, thatch_cap=False, erode_top=0.05)
    # Distant Watchtower 1 & 2 seated solidly on the ridge wall!
    tx1, ty1 = 6.0, 70.0
    tz1 = -5.0 + loess_h(tx1, ty1)
    cp.add_box("DistTower1_Base", (tx1, ty1, tz1 + 2.2), (4.4, 4.4, 7.6), (0, 0, 10), mat_loess, c_ter, bevel=0.05)
    cp.add_box("DistTower1_Roof", (tx1, ty1, tz1 + 6.4), (5.2, 5.2, 1.0), (0, 0, 10), mat_tile,  c_ter, bevel=0.04)
    tx2, ty2 = 28.0, 56.0
    tz2 = -5.0 + loess_h(tx2, ty2)
    cp.add_box("DistTower2_Base", (tx2, ty2, tz2 + 2.2), (4.8, 4.8, 7.8), (0, 0, -18), mat_loess, c_ter, bevel=0.05)

    # 22mm High-Vantage Cliffside Catwalk Camera (looking down along the towering wall toward the postern gate & loess hills!)
    cam_d = bpy.data.cameras.new("P18_HeroCam")
    cam_d.lens = 22.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 420.0
    cam_o = bpy.data.objects.new("P18_HeroCam", cam_d)
    cam_o.location = (2.85, -3.65, 5.55)
    direction = Vector((-0.65, 17.5, 3.35)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P18_西城垣单向撤离栈道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P18_西城垣单向撤离栈道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P18 v1 Cinema Sunlit Loess Wall & Cliffside Escape Catwalk rendered: {out_jpg}")


if __name__ == "__main__":
    build_p18_scene()
