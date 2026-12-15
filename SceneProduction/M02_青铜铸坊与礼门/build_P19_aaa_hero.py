# -*- coding: utf-8 -*-
"""
P19 东城垣单向撤离栈道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图晨光峡谷崖畔单向撤离石阶木栈与暗门：
- 清冽温暖晨光自左前方斜照，将暗门重木牌坊的利落长影投射在右侧【夯层黄土外城墙与乱石砌基】上！
- 左侧万丈【层理灰岩大峡谷】与谷底蜿蜒反光的【漕溪峡谷河流】、卵石滩、滚落巨石、芦苇与远山晨雾！
- 视觉核心焦点：沿悬崖绝壁拾级而上的【前景老木栈桥 + 粗糙青苔石阶 + 悬挑木架栈道】（左侧原木双横杠护栏）；
- 必经关隘：【绿锈青铜箍饰重木单向暗门架】与半掩的铜钉木门，门后石阶继续攀升，左侧悬崖沿线夯土城墙与远方敌台绵延远去！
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


def build_p19_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11901)

    # Crisp golden morning sunlight from front-left casting crisp gate shadow onto the right rammed-earth wall!
    cp.setup_overcast_hdri_world(scene, strength=0.98, rot_deg=210.0, sun_elev=20.0, sun_azim=245.0, sun_energy=5.10, preset="golden_sun", sky_sat=0.58, sky_contrast=0.32, sun_color=(1.0, 0.86, 0.62))
    cp.setup_cinema_render(scene, samples=128, mist_start=34.0, mist_depth=180.0,
                           mist_color=(0.88, 0.86, 0.78), mist_strength=0.40, exposure=0.02)

    c_can = cp.make_col("P19_Canyon_River")
    c_wal = cp.make_col("P19_Citadel_Rampart")
    c_pth = cp.make_col("P19_EscapePath_Gate")
    c_nat = cp.make_col("P19_Rocks_Foliage_CC0")
    c_cam = cp.make_col("P19_Camera")

    # World-Space BOX PBR Materials
    mat_earth  = cp.make_hero_rammed_earth_mat("P19_CitadelEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_stone  = cp.make_box_pbr_mat("P19_CliffStone",   "mossy_stone_wall", scale=0.40, sat=0.48, val=0.64, rough_bias=0.06, bump_str=0.84, moss_tint=0.34, ao_strength=0.72, disp_scale=0.035)
    mat_cliff  = cp.make_box_pbr_mat("P19_CanyonCliff",  "lichen_rock", scale=0.18, sat=0.58, val=0.62, rough_bias=0.10, bump_str=0.72, moss_tint=0.32)
    mat_dirt   = cp.make_box_pbr_mat("P19_BankGravel",   "stony_dirt_path", scale=0.34, sat=0.60, val=0.48, rough_bias=0.08, bump_str=0.80, moss_tint=0.40, ao_strength=0.70)
    mat_wood   = cp.make_box_pbr_mat("P19_WeathTimber",  "bark_brown_02", scale=0.60, sat=0.42, val=0.26, rough_bias=0.08, bump_str=0.80, ao_strength=0.74)
    mat_bronze = cp.make_sculpted_bronze_mat("P19_PatinaBronze")
    mat_water  = cp.make_clear_shallow_water_mat("P19_CanyonRiver", ripple_center=None, ripple_amp=0.16)

    cc0 = cp.CC0Library()

    # 1. Deep Limestone River Canyon (Left Side) + Winding Glistening Canyon River VISIBLY Flowing Below (Z = -5.4m)!
    cp.add_box("RiverBedBase", (-13.5, 48.0, -6.2), (28.0, 145.0, 1.4), (0, 0, 0), mat_dirt, c_can, bevel=0.0)
    # Single continuous seamless winding canyon river ribbon mesh (ZERO box seams!)
    bm_r = bmesh.new()
    rows = []
    for i in range(48):
        y0 = -8.0 + i * 2.8
        xc = -11.4 - 2.6 * math.sin(i * 0.16)
        hw = 3.8 + 0.6 * math.cos(i * 0.22)
        rows.append([bm_r.verts.new((xc - hw + (2 * hw) * (j / 4.0), y0, -5.32)) for j in range(5)])
    for i in range(len(rows) - 1):
        for j in range(4):
            bm_r.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new("P19_ContinuousRiver")
    bm_r.to_mesh(mr)
    bm_r.free()
    or_ = bpy.data.objects.new("P19_ContinuousRiver", mr)
    for p in or_.data.polygons:
        p.use_smooth = True
    or_.data.materials.append(mat_water)
    c_can.objects.link(or_)
    # Organic craggy opposite canyon hillside (NO boxy vertical rectangles!) using displaced terrain + CC0 boulders!
    cp.build_layered_mist_mountains("P19_LeftCanyonBank", (-48.0, -16.5), (-6.0, 115.0), -5.8,
                                    lambda x, y: max(0.0, (-16.5 - x) * 0.55) + 2.2 * math.sin(y * 0.12) + 1.5 * math.cos(x * 0.18),
                                    mat_cliff, cc0, c_can, rng, n_trees=10)
    # Steep right rocky cliff slope directly under the escape path & citadel rim (sloping naturally down into river!)
    cp.add_box("RightCliffBody", (3.8, 22.0, -3.2), (11.5, 68.0, 8.2), (0, 0, 0), mat_cliff, c_can, bevel=0.25)
    for i in range(16):
        yc = -2.0 + i * 4.2
        cc0.spawn(rng.choice(["moss_rk", "boulder"]), f"CliffCrag_{i}",
                  (-3.6 + rng.uniform(-1.4, 0.8), yc, rng.uniform(-4.2, -0.6)),
                  scale=rng.uniform(1.15, 2.25), rot_deg=(rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(0, 360)), col=c_can)
    # Tumbled boulders & pebble banks along the canyon river floor
    for i in range(16):
        cc0.spawn(rng.choice(["moss_rk", "boulder"]), f"P19_RiverRk_{i}",
                  (rng.uniform(-16.0, -6.5), rng.uniform(-2.0, 56.0), rng.uniform(-5.4, -4.6)),
                  scale=rng.uniform(0.75, 1.55), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    cp.build_layered_mist_mountains("P19_CanyonHills", (-85.0, 45.0), (68.0, 155.0), -5.0,
                                    lambda x, y: 10.0 + 6.0 * math.sin(x * 0.05) + 5.0 * math.cos(y * 0.045) + (y - 68.0) * 0.12,
                                    mat_cliff, cc0, c_can, rng, n_trees=12)

    # 2. HERO RIGHT & FAR-CLIFF BATTERED RAMMED-EARTH CITADEL WALL (with Mossy Stone Base!)
    # Right towering rammed-earth outer citadel wall (X = +3.2..+7.0, Y = -4..26, Z = 0.6..7.2m)
    cp.build_rammed_earth_wall("RightCitadelWall", (4.6, -4.5), (4.6, 28.0), 1.45, 5.6, 2.25,
                               mat_earth, None, c_wal, rng, thatch_cap=False, erode_top=0.14)
    cp.build_cyclopean_wall("RightWallStoneBase", (3.55, -4.5), (3.55, 28.0), 0.35, 1.45, 0.82,
                            mat_stone, c_wal, rng, course_h=0.30, block_w=0.62)
    # Left outer cliff-rim bastion wall beyond the postern gate (extending along cliff edge Y = 11..52)
    cp.build_rammed_earth_wall("LeftCliffWall_1", (-2.1, 11.2), (-2.1, 24.0), 2.85, 3.6, 1.45,
                               mat_earth, None, c_wal, rng, thatch_cap=False, erode_top=0.12)
    cp.build_cyclopean_wall("LeftCliffBase_1", (-2.75, 11.2), (-2.75, 24.0), 1.65, 1.40, 0.72,
                            mat_stone, c_wal, rng, course_h=0.28, block_w=0.58)
    # Projecting rampart buttress bastion & distant watchtower along the cliff edge (Y = 25 & Y = 44)
    for b_idx, (bx, by, bz, bw, bh) in enumerate([
        (-2.6, 25.5, 1.8, 3.8, 6.2),
        (-3.4, 44.0, 2.0, 4.2, 6.8),
    ]):
        cp.add_box(f"CliffBastBase_{b_idx}", (bx, by, bz + 0.8), (bw, bw, 1.8), (0, 0, 0), mat_stone, c_wal, bevel=0.06)
        cp.add_box(f"CliffBastEarth_{b_idx}", (bx, by, bz + 1.6 + bh * 0.5), (bw * 0.90, bw * 0.90, bh), (0, 0, 0), mat_earth, c_wal, bevel=0.08)
        cp.add_box(f"CliffBastBeam_{b_idx}", (bx - bw * 0.46, by - 0.8, bz + bh + 0.6), (0.85, 0.24, 0.24), (0, 0, 0), mat_wood, c_wal, bevel=0.02)
    cp.build_rammed_earth_wall("LeftCliffWall_2", (-2.8, 27.5), (-3.2, 42.5), 2.85, 3.8, 1.45,
                               mat_earth, None, c_wal, rng, thatch_cap=False, erode_top=0.12)

    # 3. HERO FOREGROUND PATH: Weathered Timber Plank Bridge -> Mossy Cliff Stone Steps -> Overhanging Catwalk -> Postern Gate!
    # A. Foreground weathered wooden plank bridge (Y = -2.8..+1.0, Z = 0.88)
    for pi in range(14):
        py = -2.6 + pi * 0.26
        cp.add_box(f"FG_Plank_{pi}", (0.35 + rng.uniform(-0.04, 0.04), py, 0.88 + rng.uniform(-0.015, 0.015)),
                   (2.45, 0.21, 0.075), (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-2, 2)),
                   mat_wood, c_pth, bevel=0.01)
    # B. Rough-hewn ascending mossy stone stairs (Y = 1.2..11.2, climbing Z = 0.95 -> 2.75)
    for st in range(12):
        sy = 1.35 + st * 0.84
        sz = 0.98 + st * 0.15
        cp.add_box(f"CliffStep_{st}", (0.55 + rng.uniform(-0.06, 0.06), sy, sz - 0.35),
                   (2.95, 0.88, 0.72), (0, 0, rng.uniform(-2.5, 2.5)), mat_stone, c_pth, bevel=0.04)
    # C. Overhanging left timber-trestle shelf supporting the outer cliffside walkway edge (Y = 4.2..10.5)
    for ti in range(14):
        py = 4.4 + ti * 0.44
        pz = 1.45 + ti * 0.095
        cp.add_box(f"SideCatPlank_{ti}", (-1.35, py, pz), (1.25, 0.36, 0.07), (0, 0, 0), mat_wood, c_pth, bevel=0.01)
    for px_y, pz in ((4.8, 1.55), (7.6, 2.05), (10.2, 2.55)):
        cp.add_box(f"SideTrestleV_{px_y:.1f}", (-1.85, px_y, pz - 1.35), (0.18, 0.18, 2.70), (0, 0, 0), mat_wood, c_pth, bevel=0.015)
        cp.add_cyl(f"SideTrestleD_{px_y:.1f}", (-1.82, px_y, pz - 2.35), (-0.75, px_y, pz - 0.18), 0.07, 0.07, mat_wood, c_pth, 6)
    # D. Rustic lashed-log cliffside twin-rail guardrails running along left edge of foreground bridge & stairs!
    rail_pts = [(-1.35, -3.2, 0.88), (-0.95, -0.5, 0.92), (-0.85, 2.2, 1.18), (-1.45, 5.2, 1.65), (-1.75, 8.2, 2.15), (-1.75, 10.8, 2.65)]
    for i, (rx, ry, rz) in enumerate(rail_pts):
        cp.add_cyl(f"RailPost_{i}", (rx, ry, rz - 0.45), (rx, ry, rz + 1.02), 0.075, 0.07, mat_wood, c_pth, 7)
        if i > 0:
            x0, y0, z0 = rail_pts[i - 1]
            for rh in (0.48, 0.92):
                cp.add_cyl(f"LogRail_{i}_{rh:.1f}", (x0, y0, z0 + rh), (rx, ry, rz + rh), 0.058, 0.055, mat_wood, c_pth, 7)

    # E. HERO BRONZE-STRAPPED TIMBER POSTERN GATE PORTAL (Y = 11.4, Z = 2.75) + Half-Open Studded Wooden Door!
    gy, gz = 11.4, 2.75
    for sx in (-1.25, 1.55):
        cp.add_box(f"GatePost_{sx:+.1f}", (sx, gy, gz + 2.25), (0.34, 0.34, 4.55), (0, 0, 0), mat_wood, c_pth, bevel=0.02)
        for cz in (gz + 0.45, gz + 1.85, gz + 3.15, gz + 4.10):
            cp.add_box(f"GateStrap_{sx:+.1f}_{cz:.1f}", (sx, gy, cz), (0.42, 0.42, 0.24), (0, 0, 0), mat_bronze, c_pth, bevel=0.015)
    for lz in (gz + 3.15, gz + 3.92):
        cp.add_box(f"GateLintel_{lz:.1f}", (0.15, gy, lz), (4.25, 0.28, 0.32), (0, 0, 0), mat_wood, c_pth, bevel=0.02)
    for kx in (-0.55, 0.15, 0.85):
        cp.add_box(f"GateStrut_{kx:+.1f}", (kx, gy, gz + 3.54), (0.18, 0.18, 0.62), (0, 0, 0), mat_wood, c_pth, bevel=0.01)
    # Half-open vertical-plank timber gate door with bronze hinges & cross-battens!
    cp.add_box("GateDoorLeaf", (0.92, gy + 0.55, gz + 1.48), (0.14, 1.32, 2.95), (0, 0, -28), mat_wood, c_pth, bevel=0.02)
    for hz in (gz + 0.72, gz + 2.25):
        cp.add_box(f"DoorHinge_{hz:.1f}", (0.98, gy + 0.48, hz), (0.20, 1.24, 0.14), (0, 0, -28), mat_bronze, c_pth, bevel=0.01)
    # Ascending stone steps continuing beyond the open postern gate!
    for st in range(10):
        cp.add_box(f"BeyondStep_{st}", (0.15, 12.6 + st * 0.92, gz + 0.18 + st * 0.24), (2.7, 0.96, 0.42), (0, 0, 0), mat_stone, c_pth, bevel=0.03)

    # 4. Strictly Grounded Riverside Trees & Path-Edge Grass Tufts (ZERO floating ferns over canyon!)
    for i, (k, loc, sc) in enumerate([
        ("tree1", (-18.5, 22.0, -4.5), 1.85), ("tree2", (-8.8, 30.0, -5.2), 1.55),
        ("tree1", (-14.5, 48.0, -5.0), 1.95), ("tree2", (-21.0, 10.0, -2.5), 1.75),
    ]):
        cc0.spawn(k, f"P19_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(18):
        vy = rng.uniform(0.8, 10.8)
        vz = 0.96 + max(0.0, (vy - 1.2) / 0.84) * 0.15
        cc0.spawn("grass", f"P19_EdgeGrass_{i}",
                  (rng.uniform(2.05, 3.10), vy, vz - 0.08),
                  scale=rng.uniform(0.65, 1.15), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 21.5mm Dramatic Canyon-River & Cliffside Postern-Gate Camera (clearly framing BOTH the canyon river on left & gate/wall on right!)
    cam_d = bpy.data.cameras.new("P19_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 420.0
    cam_o = bpy.data.objects.new("P19_HeroCam", cam_d)
    cam_o.location = (-2.45, -4.45, 3.85)
    direction = Vector((-3.25, 16.5, 2.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P19_东城垣单向撤离栈道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P19_东城垣单向撤离栈道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P19 v1 Cinema Canyon Cliff Escape Steps & Postern Gate rendered: {out_jpg}")


if __name__ == "__main__":
    build_p19_scene()
