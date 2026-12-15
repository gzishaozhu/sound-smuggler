# -*- coding: utf-8 -*-
"""
Z18 折壁回音石园 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图构图与周代声学园林美学：
- 湿滑青苔青石板错层石园庭院 + 块石干砌台基与石阶 + 蕨类杂草点缀石缝；
- 折线形收分夯土草顶回音折壁（顶部厚实蓬松茅草护顶）+ 10 余通约 18° 斜倚楔石固基的粗凿石灰岩回音石碑；
- 4 座无顶重木方柱斗枋框架亭（含右前景高大柱廊框景、左中及右后重木架）+ 青石柱础；
- 中左石台上 3 座悬磬/悬片木架拱卫 3 座焚香青铜鼎（黑炭微火与缕缕青烟）；
- 后院连绵草顶夯土围墙 + 古松苍树（CC0 pine_tree_01 / island_tree_01）+ 远景云雾林山！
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


def build_timber_portal_frame(name, loc, w, d, h, rot_z_deg, mat_wood, mat_stone, col):
    """Authentic Zhou open-top heavy dark-timber square portal frame with stone plinths & protruding mortise-tenon double beams."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * w * 0.5, sy * d * 0.5
            cp.add_box(f"{name}_Plinth_{sx}_{sy}", to_w(px, py, 0.16), (0.52, 0.52, 0.32),
                       (0, 0, rot_z_deg), mat_stone, col, bevel=0.04)
            cp.add_box(f"{name}_Post_{sx}_{sy}", to_w(px, py, h * 0.5 + 0.12), (0.28, 0.28, h),
                       (0, 0, rot_z_deg), mat_wood, col, bevel=0.025)
    # Double-tier protruding top tie beams on all 4 sides (classic Zhou mortise-tenon joinery!)
    for bz_off in (-0.18, -0.68):
        for sy in (-1, 1):
            cp.add_box(f"{name}_BeamX_{sy}_{bz_off:+.2f}", to_w(0, sy * d * 0.5, h + bz_off),
                       (w + 0.85, 0.22, 0.24), (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
        for sx in (-1, 1):
            cp.add_box(f"{name}_BeamY_{sx}_{bz_off:+.2f}", to_w(sx * w * 0.5, 0, h + bz_off - 0.10),
                       (0.22, d + 0.85, 0.24), (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
    # Short vertical strut blocks between double beams
    for sx in (-1, 1):
        for sy in (-1, 1):
            cp.add_box(f"{name}_BlkX_{sx}_{sy}", to_w(0, sy * d * 0.5, h - 0.43), (0.18, 0.18, 0.34),
                       (0, 0, rot_z_deg), mat_wood, col, bevel=0.015)


def build_leaning_echo_stele(name, loc, height, width, thick, rot_z_deg, lean_deg, mat_stele, col, rng):
    """Chiseled monolithic limestone acoustic baffle stele propped at an angle with a small stone wedge buttress."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(width, thick, height), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        t = (v.co.z + height * 0.5) / max(0.01, height)
        # Slightly irregular tapered monolithic silhouette
        v.co.x *= (1.0 - 0.16 * t) + rng.uniform(-0.02, 0.02)
        v.co.y += rng.uniform(-0.025, 0.025)
        if t > 0.88:
            v.co.z -= abs(v.co.x) * 0.18
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (loc[0], loc[1], loc[2] + height * 0.46)
    o.rotation_euler = (math.radians(lean_deg), math.radians(rng.uniform(-4, 4)), math.radians(rot_z_deg))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_stele)
    cp.apply_weathering(o, strength=0.055, subdiv=1, tex_name=f"{name}_StD", scale=0.38)
    col.objects.link(o)

    # Small stone buttress wedge propping the leaning side
    rz = math.radians(rot_z_deg)
    bx = loc[0] - math.sin(rz) * 0.24
    by = loc[1] + math.cos(rz) * 0.24
    cp.add_box(f"{name}_Wedge", (bx, by, loc[2] + 0.34), (width * 0.65, 0.24, 0.72),
               (-lean_deg * 0.8, 0, rot_z_deg), mat_stele, col, bevel=0.03)
    return o


def build_z18_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(1801)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=34.0, sun_azim=-34.0, sun_energy=1.40,
                                 preset="misty_valley", sky_sat=0.34, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=82.0,
                           mist_color=(0.64, 0.69, 0.68), mist_strength=0.52, exposure=0.04)

    c_ter = cp.make_col("Z18_Terraces_Walls")
    c_str = cp.make_col("Z18_TimberFrames_Stelae")
    c_prp = cp.make_col("Z18_Chimes_Braziers")
    c_nat = cp.make_col("Z18_Trees_Mountains_CC0")
    c_cam = cp.make_col("Z18_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z18_WetFlagstone", "monastery_stone_floor", scale=0.48, sat=0.44, val=0.54, rough_bias=-0.16, bump_str=0.76, wet_puddle=0.56, moss_tint=0.32, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("Z18_CycloStone",   "mossy_stone_wall", scale=0.45, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.42, ao_strength=0.72, disp_scale=0.035)
    mat_stele  = cp.make_box_pbr_mat("Z18_EchoStele",    "rock_face", scale=0.55, sat=0.28, val=0.68, rough_bias=0.06, bump_str=0.84, moss_tint=0.26, ao_strength=0.74, disp_scale=0.032)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z18_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.38, sat=0.72, val=0.56, ground_z=0.5, disp_scale=0.038)
    mat_thatch = cp.make_box_pbr_mat("Z18_ThatchCap",    "reed_roof_04", scale=0.60, sat=0.68, val=0.48, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.05)
    mat_wood   = cp.make_box_pbr_mat("Z18_DarkTimber",   "bark_brown_02", scale=0.54, sat=0.40, val=0.25, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_rope   = cp.make_box_pbr_mat("Z18_HempRope",     "reed_roof_04", scale=1.55, sat=0.66, val=0.52, rough_bias=0.16, bump_str=0.74, ao_strength=0.65)
    mat_bronze = cp.make_sculpted_bronze_mat("Z18_PatinaBronze")
    mat_mtn    = cp.make_box_pbr_mat("Z18_MistMountain", "mud_forest", scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.72, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z18")

    cc0 = cp.CC0Library()

    # 1. Stepped Wet Flagstone Acoustic Garden Ground (Lower Z=0.0, Mid Z=0.85m, Upper Chime Deck Z=1.50m)
    cp.add_box("GardenGround_Low", (0.0, 2.0, -0.25), (38.0, 32.0, 0.50), (0, 0, 0), mat_flag, c_ter, bevel=0.02)

    # Foreground-Right & Mid-Center raised terrace (Z=0.82m)
    cp.add_box("Terrace_MidR", (4.6, -2.5, 0.40), (11.5, 11.5, 0.82), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    cp.build_cyclopean_wall("Curb_FGC",  (-1.2, -5.2), ( 2.5, -5.2), 0.0, 0.84, 0.55, mat_stone, c_ter, rng, course_h=0.28, block_w=0.62)
    cp.build_cyclopean_wall("Curb_MidL", (-1.2, -5.2), (-1.2,  1.2), 0.0, 0.84, 0.55, mat_stone, c_ter, rng, course_h=0.28, block_w=0.62)
    # Stone steps climbing foreground right to mid terrace
    for i in range(4):
        cp.add_box(f"FG_Steps_{i}", (1.65 + i * 0.12, -6.3 + i * 0.36, 0.10 + i * 0.20),
                   (2.4, 0.40, 0.22), (0, 0, -24), mat_stone, c_ter, bevel=0.025)

    # Mid-Left raised terrace (Z=0.92m) + Central-Left Acoustic Chime Platform (Z=1.55m)
    cp.add_box("Terrace_Left", (-7.5, 3.2, 0.45), (10.5, 12.5, 0.92), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    cp.build_cyclopean_wall("Curb_LeftF", (-12.0, -2.8), (-3.2, -2.8), 0.0, 0.94, 0.60, mat_stone, c_ter, rng, course_h=0.28, block_w=0.64)
    cp.add_box("ChimePlatform", (-2.6, 7.6, 0.76), (7.6, 5.8, 1.54), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    cp.build_cyclopean_wall("ChimePlat_F", (-6.4, 4.7), (1.2, 4.7), 0.0, 1.56, 0.62, mat_stone, c_ter, rng, course_h=0.28, block_w=0.62)
    # Rear stone walkway & steps connecting mid-right to upper rear
    cp.add_box("Terrace_RearR", (7.2, 7.8, 0.72), (14.5, 10.5, 1.48), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    for i in range(4):
        cp.add_box(f"Mid_Steps_{i}", (2.2, 2.6 + i * 0.36, 0.88 + i * 0.18),
                   (2.2, 0.40, 0.20), (0, 0, 0), mat_stone, c_ter, bevel=0.025)

    # 2. Iconic Zigzagging Thatch-Capped Rammed-Earth Acoustic Echo Walls!
    # Foreground-center iconic zigzag baffle wall
    cp.build_rammed_earth_wall("ZigWall_FG1", (-1.15, -4.4), (-1.15,  0.4), 0.80, 1.65, 0.68, mat_earth, mat_thatch, c_ter, rng, thatch_cap=True, erode_top=0.04)
    cp.build_rammed_earth_wall("ZigWall_FG2", (-1.15,  0.4), ( 0.85,  1.2), 0.80, 1.65, 0.68, mat_earth, mat_thatch, c_ter, rng, thatch_cap=True, erode_top=0.04)
    # Mid-right zigzag baffle wall
    cp.build_rammed_earth_wall("ZigWall_MR1", ( 3.4,  2.2), ( 6.2,  3.2), 0.80, 1.65, 0.68, mat_earth, mat_thatch, c_ter, rng, thatch_cap=True, erode_top=0.04)
    cp.build_rammed_earth_wall("ZigWall_MR2", ( 6.2,  3.2), ( 9.6,  2.4), 0.80, 1.65, 0.68, mat_earth, mat_thatch, c_ter, rng, thatch_cap=True, erode_top=0.04)
    # Continuous rear perimeter thatch-capped rammed-earth enclosure wall
    cp.build_rammed_earth_wall("Perim_BackL", (-15.0, 12.2), (-2.0, 12.2), 1.45, 2.35, 0.78, mat_earth, mat_thatch, c_ter, rng, thatch_cap=True, erode_top=0.05)
    cp.build_rammed_earth_wall("Perim_BackC", ( -2.0, 12.2), ( 9.0, 12.8), 1.45, 2.35, 0.78, mat_earth, mat_thatch, c_ter, rng, thatch_cap=True, erode_top=0.05)
    cp.build_rammed_earth_wall("Perim_BackR", (  9.0, 12.8), (15.5,  6.5), 1.45, 2.35, 0.78, mat_earth, mat_thatch, c_ter, rng, thatch_cap=True, erode_top=0.05)

    # 3. 11 Iconic Leaning Carved Acoustic Reflector Stelae (斜立回音石碑) propped at wall corners!
    stele_specs = [
        ((-0.35, -3.75, 0.80), 2.15, 0.68, 0.28, -28.0, 16.0),  # Hero foreground-center leaning stele clear of wall!
        (( 3.3,  1.6, 0.82), 2.05, 0.64, 0.26,  24.0, 15.0),  # Mid-right leaning stele
        ((-4.2, -0.8, 0.90), 2.10, 0.62, 0.26, -42.0, 17.0),  # Mid-left leaning stele
        ((-6.8,  0.4, 0.90), 1.95, 0.60, 0.25,  32.0, 16.0),  # Far-left leaning stele
        (( 0.8,  2.2, 0.82), 1.85, 0.56, 0.24, -18.0, 14.0),  # Behind center zigzag
        (( 2.4,  4.4, 1.45), 1.75, 0.54, 0.24,  28.0, 15.0),  # Rear step stele
        (( 5.8,  3.8, 1.45), 1.85, 0.58, 0.25, -22.0, 16.0),  # Rear-right stele
        ((-5.2, -6.2, 0.0),  2.35, 0.82, 0.42,  25.0, 10.0),  # Foreground-left framing boulder stele
    ]
    for i, (sloc, sh, sw, st, syaw, slean) in enumerate(stele_specs):
        build_leaning_echo_stele(f"EchoStele_{i}", sloc, sh, sw, st, syaw, slean, mat_stele, c_str, rng)

    # 4. 4 Heavy Dark-Timber Open-Top Pavilion Portal Frames (Zhou Mortise-Tenon Architecture!)
    build_timber_portal_frame("Portal_FGR",   ( 5.6, -3.2, 0.82), 4.2, 3.8, 4.45, -18.0, mat_wood, mat_stone, c_str)
    build_timber_portal_frame("Portal_MidL",  (-8.4,  1.2, 0.92), 4.0, 3.6, 3.85,  14.0, mat_wood, mat_stone, c_str)
    build_timber_portal_frame("Portal_RearR", ( 5.2,  8.6, 1.48), 3.8, 3.4, 3.65, -12.0, mat_wood, mat_stone, c_str)

    # 5. Center-Left Acoustic Chime Platform: 3 Chime/Plate Racks + 5 Cinema Bronze Ding Braziers!
    cp.build_chime_rack("GardenRack_L", (-4.4, 6.4, 1.54), 2.85,  32.0, 5, mat_wood, mat_rope, mat_stele, c_prp, height=2.25)
    cp.build_chime_rack("GardenRack_C", (-2.2, 8.6, 1.54), 2.95,   4.0, 5, mat_wood, mat_rope, mat_stele, c_prp, height=2.35)
    cp.build_chime_rack("GardenRack_R", ( 0.4, 7.2, 1.54), 2.75, -26.0, 5, mat_wood, mat_rope, mat_stele, c_prp, height=2.20)

    # 6 Patinated Zhou Bronze Ding Incense/Fire Braziers with soft rising smoke wisps
    cp.build_hero_bronze_brazier("Z18_Ding_CenterHero", (-2.25, 5.45, 1.54), 1.22, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True, rot_z=12)
    cp.build_hero_bronze_brazier("Z18_Ding_PlatL",      (-3.85, 5.65, 1.54), 0.82, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False, rot_z=30)
    cp.build_hero_bronze_brazier("Z18_Ding_PlatR",      (-0.65, 5.65, 1.54), 0.82, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False, rot_z=-20)
    cp.build_hero_bronze_brazier("Z18_Ding_FGR",        ( 4.85, -3.95, 0.82), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True, rot_z=-25)
    cp.build_hero_bronze_brazier("Z18_Ding_MidL",       (-8.25, -0.55, 0.92), 0.98, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True, rot_z=18)
    cp.build_hero_bronze_brazier("Z18_Ding_RearR",      ( 5.15,  7.45, 1.48), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True, rot_z=-12)

    # 6. Grounded Gnarled Ancient Pines & Broadleaf Trees + Misty Layered Mountains + Ferns in Stone Joints!
    hero_trees = [
        ("tree1", (-9.5, 13.8, 1.2), 2.15, (0, 0,  28)),
        ("pine",  ( 1.2, 15.6, 1.4), 1.85, (0, 0, -40)),
        ("tree2", (12.8, 11.2, 1.4), 1.95, (0, 0,  65)),
        ("pine",  (-4.5, 16.5, 1.8), 1.45, (0, 0, 120)),
        ("tree1", ( 9.5, 15.8, 1.6), 1.55, (0, 0, -85)),
    ]
    for i, (k, loc, sc, rot) in enumerate(hero_trees):
        cc0.spawn(k, f"Z18_HeroTree_{i}", loc, scale=sc, rot_deg=rot, col=c_nat)

    cp.build_layered_mist_mountains(
        "Z18_FarMistMountains", (-48.0, 48.0), (20.0, 82.0), -2.5,
        lambda x, y: (y - 20.0) * 0.30 + 3.8 * math.sin(x * 0.12 + 0.4) + 2.6 * math.cos(x * 0.22),
        mat_mtn, cc0, c_nat, rng, n_trees=34, mist_mat=mat_smoke
    )

    # Ferns & moss grass tufts tucked along stone terrace joints & rammed-earth bases
    fern_spots = [
        (-2.2, -4.6, 0.0), (0.2, -5.6, 0.0), (-3.8, -3.2, 0.0), (-0.8, -1.8, 0.82),
        (3.8, -4.4, 0.82), (4.6, 1.8, 0.82), (-5.2, 3.8, 0.92), (1.8, -4.2, 0.82),
        (-2.8, -6.2, 0.0), (2.4, -7.2, 0.0), (6.8, 2.2, 0.82), (-6.2, -2.5, 0.0),
    ]
    for i, fl in enumerate(fern_spots):
        cc0.spawn(rng.choice(["fern", "grass"]), f"Z18_Fern_{i}", fl,
                  scale=rng.uniform(0.65, 1.15), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 22.5mm Cinema Garden Perspective Camera
    cam_d = bpy.data.cameras.new("Z18_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z18_HeroCam", cam_d)
    cam_o.location = (0.45, -9.65, 2.55)
    direction = Vector((-0.65, 4.5, 2.15)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z18_折壁回音石园.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z18_折壁回音石园.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z18 v1 Cinema Acoustic Baffle Garden rendered: {out_jpg}")


if __name__ == "__main__":
    build_z18_scene()
