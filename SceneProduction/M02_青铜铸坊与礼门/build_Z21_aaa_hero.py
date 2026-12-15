# -*- coding: utf-8 -*-
"""
Z21 钟堂地底听音土窖 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图构图与周代地听声学密室氛围：
- 潮湿夯土回廊地窖：水平夯层黄土壁（带雨水渗渍）、湿润苔泥地坪、左右贴壁粗圆暗木柱（带铆钉绿锈青铜箍环）；
- 厅心两列巨石叠砌方柱（每柱由 3-4 块粗凿巨岩叠压于石础之上）+ 厚重暗木纵横大梁密顶；
- 顶部 2 座石砌方形采光听音天井（倾泻冷青天光光柱与水滴雾气）；
- 核心视觉焦点：7 口巨型带弦纹暗釉红陶地听共鸣大瓮，半埋于圆形干砌苔石凹坑中！
- 两侧低木条案陈设绿锈青铜鼎、陶罐与微燃青铜油灯，在夯土壁与湿润陶瓮肩部映出冷暖电影对比光！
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


def build_resonator_urn_pit(name, loc, scale, mat_urn, mat_stone, col, rng):
    """Giant ribbed terracotta subterranean acoustic resonator urn sunk inside a circular mossy stone-curbed pit."""
    lx, ly, lz = loc
    s = scale
    # Circular ring of rough mossy flagstones lining the sunken acoustic pit
    n_st = 14
    r_pit = 1.08 * s
    for i in range(n_st):
        a = 2 * math.pi * i / n_st
        sx = lx + math.cos(a) * r_pit
        sy = ly + math.sin(a) * r_pit
        cp.add_box(f"{name}_RingSt_{i}", (sx, sy, lz + 0.04),
                   (0.46 * s * rng.uniform(0.85, 1.15), 0.36 * s, 0.16),
                   (0, 0, math.degrees(a) + 90), mat_stone, col, bevel=0.03)
        # Inner sunken pit lining stones
        cp.add_box(f"{name}_PitWall_{i}", (lx + math.cos(a) * (r_pit - 0.14 * s),
                                           ly + math.sin(a) * (r_pit - 0.14 * s), lz - 0.24),
                   (0.42 * s, 0.24 * s, 0.42), (0, 0, math.degrees(a) + 90), mat_stone, col, bevel=0.025)

    # Lathe giant thick-lipped ribbed terracotta resonator urn (地听大瓮)
    bm = bmesh.new()
    segs = 28
    prof = [
        (0.42, -0.45), (0.72, -0.25), (0.82, 0.02), (0.78, 0.24),
        (0.68, 0.42), (0.56, 0.56), (0.44, 0.65), (0.49, 0.72),
        (0.49, 0.79), (0.42, 0.80), (0.37, 0.72), (0.38, 0.50), (0.05, -0.35)
    ]
    rings = []
    for k, (r, z) in enumerate(prof):
        # Subtle horizontal wheel-thrown ceramic ribbing on upper shoulder
        rib = 0.015 * math.sin(k * 2.6) if 2 <= k <= 6 else 0.0
        ring = [bm.verts.new(((r + rib) * s * math.cos(2 * math.pi * i / segs),
                              (r + rib) * s * math.sin(2 * math.pi * i / segs), z * s)) for i in range(segs)]
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (lx, ly, lz)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_urn)
    col.objects.link(o)
    return o


def build_stacked_stone_pillar(name, loc, height, mat_stone, col, rng):
    """Monumental rough-hewn Zhou stacked cyclopean stone block pillar (3-4 massive carved blocks)."""
    lx, ly, lz = loc
    # Wide chamfered stone plinth
    cp.add_box(f"{name}_Base", (lx, ly, lz + 0.16), (1.18, 1.18, 0.34), (0, 0, rng.uniform(-3, 3)), mat_stone, col, bevel=0.05)
    n_blk = 4
    bh = (height - 0.30) / n_blk
    for i in range(n_blk):
        zc = lz + 0.30 + (i + 0.5) * bh
        w = 0.82 * (1.0 - i * 0.03)
        b = cp.add_box(f"{name}_Blk_{i}", (lx + rng.uniform(-0.02, 0.02), ly + rng.uniform(-0.02, 0.02), zc),
                       (w, w, bh * 0.99), (0, 0, rng.uniform(-2.5, 2.5)), mat_stone, col, bevel=0.055)
        cp.apply_weathering(b, strength=0.042, subdiv=1, tex_name=f"{name}_BD_{i}", scale=0.38)


def build_bronze_banded_timber_col(name, loc, height, mat_wood, mat_bronze, mat_stone, col):
    """Heavy dark round timber wall column clamped with riveted patinated bronze structural collar bands."""
    lx, ly, lz = loc
    cp.add_box(f"{name}_Plinth", (lx, ly, lz + 0.16), (0.86, 0.86, 0.32), (0, 0, 0), mat_stone, col, bevel=0.045)
    cp.add_cyl(f"{name}_Shaft", (lx, ly, lz + 0.30), (lx, ly, lz + height), 0.31, 0.29, mat_wood, col, 16)
    for bz in (0.78, 2.55, 3.65):
        if bz < height - 0.15:
            cp.add_cyl(f"{name}_Band_{bz:.1f}", (lx, ly, lz + bz), (lx, ly, lz + bz + 0.24), 0.335, 0.335, mat_bronze, col, 16)


def build_z21_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2101)

    cp.setup_overcast_hdri_world(scene, strength=1.85, rot_deg=88.0, sun_elev=55.0, sun_azim=-34.0, sun_energy=1.65,
                                 preset="overcast_clouds", sky_sat=0.30, sky_contrast=0.30)
    cp.setup_cinema_render(scene, samples=128, mist_start=8.0, mist_depth=36.0,
                           mist_color=(0.38, 0.43, 0.44), mist_strength=0.28, exposure=0.38)

    c_str = cp.make_col("Z21_Vault_Structure")
    c_urn = cp.make_col("Z21_AcousticUrns")
    c_prp = cp.make_col("Z21_Benches_Lamps")
    c_nat = cp.make_col("Z21_Props_CC0")
    c_cam = cp.make_col("Z21_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_floor  = cp.make_box_pbr_mat("Z21_DampEarthFloor", "stony_dirt_path", scale=0.44, sat=0.58, val=0.44, rough_bias=-0.06, bump_str=0.80, wet_puddle=0.48, moss_tint=0.36, ao_strength=0.74)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z21_LoessVaultWall", "clay_plaster", "sandstone_cracks", scale=0.38, sat=0.68, val=0.58, ground_z=-0.2, disp_scale=0.036)
    mat_stone  = cp.make_box_pbr_mat("Z21_PillarStone",    "rock_face", scale=0.48, sat=0.34, val=0.68, rough_bias=0.06, bump_str=0.88, moss_tint=0.34, ao_strength=0.74, disp_scale=0.042)
    mat_wood   = cp.make_box_pbr_mat("Z21_HeavyTimber",    "bark_brown_02", scale=0.52, sat=0.42, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_urn    = cp.make_box_pbr_mat("Z21_GlazedClayUrn",  "clay_plaster", scale=0.72, sat=0.76, val=0.40, hue=0.47, rough_bias=-0.22, bump_str=0.58, wet_puddle=0.38, ao_strength=0.72)
    mat_bronze = cp.make_sculpted_bronze_mat("Z21_PatinaBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z21")

    cc0 = cp.CC0Library()

    # 1. Subterranean Chamber Shell (Damp Earth Floor + Layered Loess Side/Back Walls + Heavy Beamed Ceiling with 2 Skylight Wells!)
    cp.add_box("VaultFloor", (0.0, 6.0, -0.55), (14.5, 24.0, 0.90), (0, 0, 0), mat_floor, c_str, bevel=0.02)
    cp.build_rammed_earth_wall("VaultWall_Left",  (-5.6, -6.0), (-5.6, 17.5), -0.2, 4.6, 0.9, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.02)
    cp.build_rammed_earth_wall("VaultWall_Right", ( 5.6, -6.0), ( 5.6, 17.5), -0.2, 4.6, 0.9, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.02)
    cp.build_rammed_earth_wall("VaultWall_Back",  (-5.8, 17.2), ( 5.8, 17.2), -0.2, 4.6, 0.9, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.02)
    # Behind camera wall so no rear light leaks in!
    cp.add_box("VaultWall_RearClose", (0.0, -6.8, 2.2), (12.5, 0.6, 5.2), (0, 0, 0), mat_earth, c_str, bevel=0.0)

    # Heavy timber ceiling slabs leaving 2 square stone-lined skylight sound-wells open to overcast sky!
    ceil_z = 4.25
    # Skylight 1: X in [0.4, 3.2], Y in [0.8, 3.8]; Skylight 2: X in [-3.8, -1.2], Y in [2.6, 5.4]
    ceil_panels = [
        (( 0.0, -2.6, ceil_z + 0.35), (12.4, 6.8, 0.45)),   # Front solid roof above camera
        ((-4.8,  2.3, ceil_z + 0.35), ( 2.2, 3.4, 0.45)),   # Far left strip
        ((-0.4,  2.3, ceil_z + 0.35), ( 1.8, 3.4, 0.45)),   # Center bridge between skylights
        (( 4.7,  2.3, ceil_z + 0.35), ( 2.8, 3.4, 0.45)),   # Far right strip
        (( 0.0, 11.4, ceil_z + 0.35), (12.4, 12.2, 0.45)),  # Rear ceiling
    ]
    for i, (loc, sz) in enumerate(ceil_panels):
        cp.add_box(f"CeilSlab_{i}", loc, sz, (0, 0, 0), mat_wood, c_str, bevel=0.02)

    # Stone-lined skylight shafts projecting upward + cool overcast AREA skylight beams pouring down!
    for idx, (sx, sy, sw, sd) in enumerate([(1.8, 2.3, 2.8, 3.0), (-2.5, 4.0, 2.6, 2.8), (1.4, 9.8, 2.4, 2.4)]):
        # 4 stone shaft walls above ceiling opening
        cp.build_cyclopean_wall(f"Shaft_{idx}_N", (sx - sw * 0.5, sy + sd * 0.5), (sx + sw * 0.5, sy + sd * 0.5), ceil_z, 2.2, 0.45, mat_stone, c_str, rng, course_h=0.35, block_w=0.65)
        cp.build_cyclopean_wall(f"Shaft_{idx}_S", (sx - sw * 0.5, sy - sd * 0.5), (sx + sw * 0.5, sy - sd * 0.5), ceil_z, 2.2, 0.45, mat_stone, c_str, rng, course_h=0.35, block_w=0.65)
        cp.build_cyclopean_wall(f"Shaft_{idx}_W", (sx - sw * 0.5, sy - sd * 0.5), (sx - sw * 0.5, sy + sd * 0.5), ceil_z, 2.2, 0.45, mat_stone, c_str, rng, course_h=0.35, block_w=0.65)
        cp.build_cyclopean_wall(f"Shaft_{idx}_E", (sx + sw * 0.5, sy - sd * 0.5), (sx + sw * 0.5, sy + sd * 0.5), ceil_z, 2.2, 0.45, mat_stone, c_str, rng, course_h=0.35, block_w=0.65)
        # Cool overcast skylight AREA portal light streaming down brightly through stone shafts!
        ld = bpy.data.lights.new(f"Skylight_{idx}", type='AREA')
        ld.energy = 1150.0 if idx < 2 else 760.0
        ld.color = (0.86, 0.92, 0.98)
        ld.size = sw * 0.9
        lo = bpy.data.objects.new(f"Skylight_{idx}", ld)
        lo.location = (sx, sy, ceil_z + 1.45)
        lo.rotation_euler = (math.radians(8), math.radians(-6), 0)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_volume_scatter = False
        c_str.objects.link(lo)
        # Subtle clean skylight pool (skip noisy volume cone so underground vault stays razor-crisp!)

    # Heavy dark exposed ceiling tie beams & joists
    for by in (-3.2, -0.8, 0.7, 3.9, 7.2, 10.6, 14.0):
        cp.add_box(f"CeilBeamX_{by:+.1f}", (0.0, by, ceil_z - 0.16), (11.8, 0.36, 0.38), (0, 0, 0), mat_wood, c_str, bevel=0.025)
    for bx in (-4.8, -1.6, 0.4, 3.2, 4.8):
        cp.add_box(f"CeilBeamY_{bx:+.1f}", (bx, 5.5, ceil_z + 0.08), (0.34, 22.0, 0.34), (0, 0, 0), mat_wood, c_str, bevel=0.02)

    # 2. Central Stacked Cyclopean Stone Pillars + Bronze-Banded Perimeter Round Timber Columns!
    for i, (px, py) in enumerate([(-1.45, 0.75), (0.25, 4.85), (0.55, 9.25), (1.65, 13.4)]):
        build_stacked_stone_pillar(f"StonePillar_{i}", (px, py, -0.12), ceil_z + 0.10, mat_stone, c_str, rng)
    for i, (tx, ty) in enumerate([
        (-4.95, 0.65), (-4.95, 5.2), (-4.95, 9.8),
        ( 4.65, -0.85), (4.85, 3.8), (4.85, 8.6), (4.85, 13.2),
    ]):
        build_bronze_banded_timber_col(f"BandedCol_{i}", (tx, ty, -0.12), ceil_z + 0.05, mat_wood, mat_bronze, mat_stone, c_str)

    # 3. HERO CENTERPIECE: 7 Giant Buried Ribbed Terracotta Acoustic Resonator Urns in Circular Stone Pits!
    urn_specs = [
        ("Urn_FGR_Hero", ( 1.05, -0.95, -0.05), 1.16),
        ("Urn_FGL_Hero", (-3.25,  1.25, -0.05), 1.08),
        ("Urn_MidR",     ( 2.35,  3.65, -0.05), 1.02),
        ("Urn_MidL",     (-1.85,  6.25, -0.05), 0.96),
        ("Urn_FarR1",    ( 2.95,  7.45, -0.05), 0.94),
        ("Urn_FarL",     ( 0.85, 11.45, -0.05), 0.88),
        ("Urn_FarR2",    ( 3.25, 11.85, -0.05), 0.88),
    ]
    for un, uloc, usc in urn_specs:
        build_resonator_urn_pit(un, uloc, usc, mat_urn, mat_stone, c_urn, rng)

    # 4. Left & Right Wall Wooden Benches with Patinated Bronze Dings, Jars & Warm Flickering Oil Lamps!
    bench_specs = [
        ("Bench_Left1",  (-4.35,  2.85, 0.0), 2.2, 0.65, 90.0),
        ("Bench_Left2",  (-4.45,  8.25, 0.0), 2.0, 0.62, 90.0),
        ("Bench_Right1", ( 4.35,  1.15, 0.0), 2.1, 0.62, 90.0),
        ("Bench_FGR",    ( 4.35, -2.55, 0.0), 1.8, 0.68, 90.0),
    ]
    for bn, bloc, bl, bw, byaw in bench_specs:
        cp.add_box(f"{bn}_Top", (bloc[0], bloc[1], 0.68), (bl, bw, 0.09), (0, 0, byaw), mat_wood, c_prp, bevel=0.015)
        for d in (-bl * 0.38, bl * 0.38):
            cp.add_box(f"{bn}_Leg_{d:+.1f}", (bloc[0], bloc[1] + d, 0.32), (bw * 0.78, 0.10, 0.64), (0, 0, 0), mat_wood, c_prp, bevel=0.01)

    # Bronze Dings & warm oil lamps casting golden pools onto damp earthen walls & urn shoulders!
    lamp_spots = [(-4.15, 2.35, 0.74), (-4.25, 7.85, 0.74), (4.15, 0.65, 0.74), (4.25, 6.25, 0.74)]
    for i, ll in enumerate(lamp_spots):
        cp.add_cyl(f"OilLampDish_{i}", (ll[0], ll[1], ll[2]), (ll[0], ll[1], ll[2] + 0.08), 0.08, 0.14, mat_bronze, c_prp, 10)
        cp.add_cyl(f"OilFlame_{i}", (ll[0], ll[1], ll[2] + 0.08), (ll[0], ll[1], ll[2] + 0.22), 0.025, 0.004, mat_flame, c_prp, 6)
        cp.add_safe_point_light(f"LampGlow_{i}", (ll[0] + (0.25 if ll[0] < 0 else -0.25), ll[1], ll[2] + 0.28),
                                68.0, (1.0, 0.56, 0.18), 0.18, c_prp)

    cp.build_hero_bronze_brazier("Z21_Ding_L1", (-4.25, 3.05, 0.72), 0.55, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z21_Ding_L2", (-4.35, 8.45, 0.72), 0.48, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z21_Ding_R1", ( 4.25, 1.35, 0.72), 0.58, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z21_Ding_FloorR", (3.55, -0.35, -0.05), 0.52, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)

    # CC0 ceramic stoneware jars tucked beside benches (dark stoneware glaze override!)
    for i, (jl, sc) in enumerate([((-4.6, 1.4, -0.05), 1.6), ((3.9, 2.2, -0.05), 1.45), ((3.8, -0.9, -0.05), 1.25)]):
        cc0.spawn("vase", f"Z21_Jar_{i}", jl, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_urn)

    # 21.5mm Cinema Low Interior Perspective Camera
    cam_d = bpy.data.cameras.new("Z21_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 120.0
    cam_o = bpy.data.objects.new("Z21_HeroCam", cam_d)
    cam_o.location = (0.35, -4.65, 1.85)
    direction = Vector((0.25, 6.5, 1.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z21_钟堂地底听音土窖.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z21_钟堂地底听音土窖.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z21 v1 Cinema Subterranean Acoustic Vault rendered: {out_jpg}")


if __name__ == "__main__":
    build_z21_scene()
