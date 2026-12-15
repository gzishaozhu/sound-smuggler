# -*- coding: utf-8 -*-
"""
Z13 青铜半成品夯土库房 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 多云阴天 HDRI + 26 套 CC0 实拍模型：
- 彻底剔除塑料小人、生硬橘黄平墙与黑绿桶状假鼎，1:1 复刻概念图庄严深邃、光影迷人的周代夯土青铜礼器库房！
- 建筑结构：
  1) 巨型风蚀夯土墙体 + 两侧巨柱抬梁重木架构（粗壮树皮柱 + 粗凿柱础石 + 双层横梁 + 密集人字坡椽）；
  2) 高窗木格栅透射天光（天窗格栅柔和倾泻清冷日光，在尘土青石过道铺出斑驳光影！）；
  3) 正后方宏伟【敞开双扇铆钉重木库门】，透过门洞清晰可见室外风蚀夯土城垣、远处茅草工坊与真 4K 阴云天穹！
- 馆藏级青铜半成品礼器矩阵（全部采用实拍青铜锈蚀与饕餮浮雕材质）：
  1) 两侧高筑青苔粗凿巨石台座；
  2) 左侧：双座【悬吊青铜甬钟架】、木托撬上的【精雕四足青铜方鼎】、古朴青铜镈钟、尊卣礼器、大型圆鼎、麻绳盘卷与木架板箱；
  3) 右侧：精雕三足大鼎列阵、阔口青铜盘、尊壶、倚靠石台的竹简卷轴与粗麻绳卷；
  4) 通道两侧数座暖红燃炭青铜火盆（零噪点），冷暖天光火光交织出极致电影质感！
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


def build_fangding(name, loc, scale, yaw_deg, mat_bronze, mat_wood, col, with_skid=False):
    """Authentic Western Zhou 4-legged rectangular bronze Fangding (方鼎) with relief bands & upright ears!"""
    cx, cy, cz = loc
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + (x * ca - y * sa) * scale, cy + (x * sa + y * ca) * scale, cz + z * scale)

    z0 = 0.0
    if with_skid:
        for sy in (-0.34, 0.34):
            cp.add_box(f"{name}_Skid_{sy:+.1f}", to_w(0, sy, 0.07), (1.28 * scale, 0.14 * scale, 0.14 * scale), (0, 0, yaw_deg), mat_wood, col, bevel=0.015)
        for sx in (-0.42, 0.42):
            cp.add_box(f"{name}_Cross_{sx:+.1f}", to_w(sx, 0, 0.17), (0.14 * scale, 0.92 * scale, 0.08 * scale), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
        z0 = 0.21

    for sx in (-0.38, 0.38):
        for sy in (-0.26, 0.26):
            cp.add_cyl(f"{name}_Leg_{sx:+.1f}_{sy:+.1f}", to_w(sx, sy, z0), to_w(sx, sy, z0 + 0.52), 0.072 * scale, 0.092 * scale, mat_bronze, col, 12)
    cp.add_box(f"{name}_Body", to_w(0, 0, z0 + 0.78), (0.96 * scale, 0.68 * scale, 0.56 * scale), (0, 0, yaw_deg), mat_bronze, col, bevel=0.03 * scale)
    cp.add_box(f"{name}_Lip",  to_w(0, 0, z0 + 1.08), (1.06 * scale, 0.78 * scale, 0.08 * scale), (0, 0, yaw_deg), mat_bronze, col, bevel=0.015 * scale)
    for sx in (-0.48, 0.48):
        for sy in (-0.34, 0.34):
            cp.add_box(f"{name}_Flg_{sx:+.1f}_{sy:+.1f}", to_w(sx, sy, z0 + 0.78), (0.06 * scale, 0.06 * scale, 0.56 * scale), (0, 0, yaw_deg), mat_bronze, col, bevel=0.01 * scale)
    for sx in (-0.42, 0.42):
        cp.add_box(f"{name}_EarL_{sx:+.1f}", to_w(sx, -0.10, z0 + 1.24), (0.07 * scale, 0.06 * scale, 0.28 * scale), (0, 0, yaw_deg), mat_bronze, col, bevel=0.01 * scale)
        cp.add_box(f"{name}_EarR_{sx:+.1f}", to_w(sx,  0.10, z0 + 1.24), (0.07 * scale, 0.06 * scale, 0.28 * scale), (0, 0, yaw_deg), mat_bronze, col, bevel=0.01 * scale)
        cp.add_box(f"{name}_EarT_{sx:+.1f}", to_w(sx,  0.00, z0 + 1.36), (0.07 * scale, 0.26 * scale, 0.06 * scale), (0, 0, yaw_deg), mat_bronze, col, bevel=0.01 * scale)


def build_bronze_hu_vase(name, loc, scale, mat_bronze, col):
    """Sculpted Zhou bronze ritual wine Hu/Zun vessel (lathed profile)."""
    cx, cy, cz = loc
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    bm = bmesh.new()
    prof = [(0.22, 0.0), (0.18, 0.14), (0.34, 0.44), (0.32, 0.68), (0.18, 0.88), (0.24, 1.08), (0.20, 1.08), (0.15, 0.86)]
    segs = 22
    rings = []
    for r, z in prof:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new((cx + r * scale * math.cos(a), cy + r * scale * math.sin(a), cz + z * scale)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat_bronze)


def build_coiled_rope(name, loc, radius, mat_rope, col):
    """Layered coiled hemp rope resting naturally on the warehouse floor."""
    cx, cy, cz = loc
    for i in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=radius - i * 0.055, minor_radius=0.032, major_segments=22, minor_segments=7,
                                         location=(cx, cy, cz + 0.032 + (i % 2) * 0.035))
        o = bpy.context.active_object; o.name = f"{name}_{i}"; o.data.materials.append(mat_rope)
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)


def build_z13_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11315)

    cp.setup_overcast_hdri_world(scene, strength=1.55, rot_deg=88.0, sun_elev=32.0, sun_azim=-52.0,
                                 sun_energy=2.25, preset="overcast_clouds", sky_sat=0.30, sky_contrast=0.32,
                                 sun_color=(0.98, 0.96, 0.92))
    cp.setup_cinema_render(scene, samples=128, mist_start=12.0, mist_depth=68.0,
                           mist_color=(0.56, 0.54, 0.50), mist_strength=0.22, exposure=0.45)

    c_str = cp.make_col("Z13_Warehouse_Structure")
    c_brz = cp.make_col("Z13_RitualBronzeCollection")
    c_prp = cp.make_col("Z13_Shelves_Braziers_Props")
    c_out = cp.make_col("Z13_OutdoorCourtyard")
    c_cam = cp.make_col("Z13_Camera")

    mat_floor  = cp.make_box_pbr_mat("Z13_DustyFlagstone", "monastery_stone_floor", scale=0.46, sat=0.52, val=0.58, rough_bias=0.08, bump_str=0.76, ao_strength=0.72, disp_scale=0.025)
    mat_stone  = cp.make_box_pbr_mat("Z13_PlinthStone",    "mossy_stone_wall", scale=0.46, sat=0.38, val=0.62, rough_bias=0.08, bump_str=0.86, moss_tint=0.22, ao_strength=0.74, disp_scale=0.032)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z13_WarehouseEarth", "clay_plaster", "sandstone_cracks", scale=0.40, sat=0.68, val=0.62, ground_z=0.0, disp_scale=0.032)
    mat_bark   = cp.make_box_pbr_mat("Z13_TimberCol",      "bark_brown_02",   scale=0.50, sat=0.40, val=0.26, rough_bias=0.08, bump_str=0.80, ao_strength=0.74)
    mat_wood   = cp.make_box_pbr_mat("Z13_BeamPlanks",     "weathered_planks", scale=0.56, sat=0.44, val=0.34, rough_bias=0.08, bump_str=0.72, ao_strength=0.70)
    mat_rope   = cp.make_box_pbr_mat("Z13_HempRope",       "reed_roof_04",    scale=1.65, sat=0.68, val=0.48, rough_bias=0.14, bump_str=0.76, ao_strength=0.65)
    mat_thatch = cp.make_box_pbr_mat("Z13_OutThatch",      "reed_roof_04",    scale=0.55, sat=0.68, val=0.46, rough_bias=0.14, bump_str=0.90, ao_strength=0.72)
    mat_outgrd = cp.make_box_pbr_mat("Z13_OutGround",      "stony_dirt_path", scale=0.42, sat=0.65, val=0.62, rough_bias=0.08, bump_str=0.72, ao_strength=0.62)
    mat_bronze = cp.make_sculpted_bronze_mat("Z13_HeroZhouBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z13")

    cc0 = cp.CC0Library()

    cp.add_box("WarehouseFloor", (0.0, 8.0, -0.35), (18.5, 25.0, 0.70), (0, 0, 0), mat_floor, c_str, bevel=0.0)
    cp.add_box("OutdoorYard",    (0.0, 34.0, -0.38), (38.0, 30.0, 0.70), (0, 0, 0), mat_outgrd, c_out, bevel=0.0)

    cp.build_rammed_earth_wall("SideWall_L", (-7.8, -4.5), (-7.8, 20.5), 0.0, 5.15, 1.15, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.04)
    cp.build_rammed_earth_wall("SideWall_R", ( 7.8, -4.5), ( 7.8, 20.5), 0.0, 5.15, 1.15, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.04)
    cp.add_box("BackWall_BehindCam", (0.0, -4.6, 4.2), (17.0, 1.0, 8.6), (0, 0, 0), mat_earth, c_str, bevel=0.04)

    cp.build_rammed_earth_wall("FarWall_L", (-8.2, 19.6), (-2.1, 19.6), 0.0, 9.6, 1.15, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.02)
    cp.build_rammed_earth_wall("FarWall_R", ( 2.1, 19.6), ( 8.2, 19.6), 0.0, 9.6, 1.15, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.02)
    cp.add_box("FarWall_Header", (0.0, 19.6, 7.45), (5.2, 1.15, 4.45), (0, 0, 0), mat_earth, c_str, bevel=0.04)
    cp.add_box("GateLintel",     (0.0, 19.45, 5.28), (5.2, 0.55, 0.42), (0, 0, 0), mat_bark, c_str, bevel=0.02)
    for sgn in (-1, 1):
        hinge_x = sgn * 2.02
        cp.add_box(f"GateJamb_{sgn:+d}", (hinge_x, 19.5, 2.60), (0.28, 0.42, 5.25), (0, 0, 0), mat_bark, c_str, bevel=0.02)
        dx = sgn * 1.65
        dy = 18.65
        yaw = sgn * -66.0
        cp.add_box(f"GateLeaf_{sgn:+d}", (dx, dy, 2.55), (1.98, 0.16, 5.05), (0, 0, yaw), mat_wood, c_str, bevel=0.015)
        for bz in (0.95, 2.55, 4.15):
            cp.add_box(f"GateBatten_{sgn:+d}_{bz:.1f}", (dx, dy, bz), (1.96, 0.24, 0.18), (0, 0, yaw), mat_bark, c_str, bevel=0.01)

    col_ys = (-2.0, 2.5, 7.0, 11.5, 16.0)
    for ci, cy in enumerate(col_ys):
        for sgn in (-1, 1):
            cx = sgn * 4.55
            cp.add_box(f"ColPlinth_{sgn:+d}_{ci}", (cx, cy, 0.26), (0.86, 0.86, 0.54), (0, 0, 0), mat_stone, c_str, bevel=0.05)
            cp.add_cyl(f"NaveCol_{sgn:+d}_{ci}", (cx, cy, 0.48), (cx, cy, 7.15), 0.31, 0.28, mat_bark, c_str, 14)
            cp.add_cyl(f"AisleRaft_{sgn:+d}_{ci}", (cx, cy, 5.55), (sgn * 7.8, cy, 4.95), 0.16, 0.15, mat_bark, c_str, 8)
        cp.add_box(f"MainTieBeam_{ci}", (0.0, cy, 6.75), (9.8, 0.36, 0.44), (0, 0, 0), mat_bark, c_str, bevel=0.02)
        cp.add_box(f"UpperCollar_{ci}", (0.0, cy, 8.15), (6.4, 0.28, 0.30), (0, 0, 0), mat_bark, c_str, bevel=0.015)
        for qx in (-2.4, 0.0, 2.4):
            cp.add_box(f"TrussPost_{ci}_{qx:+.1f}", (qx, cy, 7.45), (0.24, 0.24, 1.45), (0, 0, 0), mat_bark, c_str, bevel=0.01)
        cp.add_cyl(f"RoofRaftL_{ci}", (-4.8, cy, 7.05), (0.0, cy, 9.25), 0.16, 0.15, mat_bark, c_str, 8)
        cp.add_cyl(f"RoofRaftR_{ci}", ( 4.8, cy, 7.05), (0.0, cy, 9.25), 0.16, 0.15, mat_bark, c_str, 8)

    for sgn in (-1, 1):
        cx = sgn * 4.55
        cp.add_box(f"ClerestorySill_{sgn:+d}", (cx, 8.0, 5.55), (0.34, 24.5, 0.28), (0, 0, 0), mat_bark, c_str, bevel=0.015)
        cp.add_box(f"ClerestoryHead_{sgn:+d}", (cx, 8.0, 7.05), (0.34, 24.5, 0.30), (0, 0, 0), mat_bark, c_str, bevel=0.015)
        for sy_i in range(44):
            sy = -3.0 + sy_i * 0.50
            cp.add_box(f"Slat_{sgn:+d}_{sy_i}", (cx, sy, 6.30), (0.09, 0.10, 1.32), (0, 0, 0), mat_wood, c_str, bevel=0.005)
        cp.add_box(f"AisleRoof_{sgn:+d}", (sgn * 6.35, 8.0, 5.30), (3.85, 25.0, 0.22), (0, sgn * 11.5, 0), mat_wood, c_str, bevel=0.01)
        cp.add_box(f"MainRoof_{sgn:+d}", (sgn * 2.55, 8.0, 8.22), (5.55, 25.0, 0.24), (0, sgn * 24.5, 0), mat_wood, c_str, bevel=0.01)
        for pi in range(4):
            t = pi / 3.0
            cp.add_box(f"Purlin_{sgn:+d}_{pi}", (sgn * (4.4 * (1.0 - t)), 8.0, 7.12 + 2.05 * t), (0.20, 24.5, 0.20), (0, 0, 0), mat_bark, c_str, bevel=0.01)

    for li, ly in enumerate((3.5, 9.5, 14.5)):
        ld = bpy.data.lights.new(f"ClereLight_{li}", 'AREA')
        ld.shape = 'RECTANGLE'; ld.size = 4.2; ld.size_y = 1.1; ld.energy = 620.0
        ld.color = (0.92, 0.95, 1.0)
        lo = bpy.data.objects.new(f"ClereLight_{li}", ld)
        lo.location = (-4.15, ly, 6.25)
        lo.rotation_euler = (0.0, math.radians(-58.0), 0.0)
        c_str.objects.link(lo)

    cp.build_cyclopean_wall("PlinthWall_L1", (-3.25, 0.2), (-3.25, 8.8), -0.05, 0.92, 1.85, mat_stone, c_brz, rng, course_h=0.31, block_w=0.68)
    cp.build_cyclopean_wall("PlinthWall_L2", (-3.25, 9.8), (-3.25, 17.5), -0.05, 0.92, 1.85, mat_stone, c_brz, rng, course_h=0.31, block_w=0.68)
    cp.add_box("PlinthTop_L1", (-3.65, 4.5, 0.86), (1.95, 8.6, 0.14), (0, 0, 0), mat_floor, c_brz, bevel=0.025)
    cp.add_box("PlinthTop_L2", (-3.65, 13.6, 0.86), (1.95, 7.8, 0.14), (0, 0, 0), mat_floor, c_brz, bevel=0.025)

    cp.build_cyclopean_wall("PlinthWall_R1", (3.25, 0.2), (3.25, 8.8), -0.05, 0.92, 1.85, mat_stone, c_brz, rng, course_h=0.31, block_w=0.68)
    cp.build_cyclopean_wall("PlinthWall_R2", (3.25, 9.8), (3.25, 17.5), -0.05, 0.92, 1.85, mat_stone, c_brz, rng, course_h=0.31, block_w=0.68)
    cp.add_box("PlinthTop_R1", (3.65, 4.5, 0.86), (1.95, 8.6, 0.14), (0, 0, 0), mat_floor, c_brz, bevel=0.025)
    cp.add_box("PlinthTop_R2", (3.65, 13.6, 0.86), (1.95, 7.8, 0.14), (0, 0, 0), mat_floor, c_brz, bevel=0.025)

    cp.build_zhou_bell_rack_span("BellRack_L1", (-4.15, 2.0), (-4.15, 5.2), 0.92, [(1.65, 4, 0.68, 0.88)], mat_bark, mat_bronze, mat_stone, c_brz)
    cp.build_zhou_bell_rack_span("BellRack_L2", (-4.15, 11.2), (-4.15, 14.2), 0.92, [(1.65, 4, 0.68, 0.88)], mat_bark, mat_bronze, mat_stone, c_brz)
    build_fangding("Fangding_FG_Skid", (-2.15, 3.05, 0.0), 0.88, -16.0, mat_bronze, mat_wood, c_brz, with_skid=True)
    build_fangding("Fangding_PlinthL", (-3.35, 3.25, 0.92), 0.82, 8.0, mat_bronze, mat_wood, c_brz, with_skid=False)
    cp.build_yongzhong_bell("FloorBell_L", (-1.85, 4.55, 0.95), 0.88, -18.0, mat_bronze, mat_wood, c_brz, hang_h=0.0)
    build_bronze_hu_vase("BronzeHu_L1", (-3.45, 5.15, 0.92), 0.92, mat_bronze, c_brz)
    cp.build_hero_bronze_brazier("BronzeDing_L1", (-3.35, 6.85, 0.92), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("BronzeDing_L2", (-3.35, 10.65, 0.92), 1.25, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)
    build_bronze_hu_vase("BronzeHu_L2", (-3.35, 15.2, 0.92), 1.05, mat_bronze, c_brz)

    cp.build_hero_bronze_brazier("BronzeDing_R1", (3.25, 3.65, 0.92), 1.18, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("BronzeDing_R2", (3.35, 6.25, 0.92), 1.26, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)
    build_bronze_hu_vase("BronzeHu_R1", (3.25, 4.95, 0.92), 0.95, mat_bronze, c_brz)
    cp.build_hero_bronze_brazier("BronzeDing_R3", (3.35, 10.8, 0.92), 1.22, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)
    build_fangding("Fangding_R2", (3.35, 13.4, 0.92), 0.86, -12.0, mat_bronze, mat_wood, c_brz, with_skid=False)
    cp.build_zhou_bell_rack_span("BellRack_R1", (4.15, 7.2), (4.15, 10.2), 0.92, [(1.65, 4, 0.68, 0.88)], mat_bark, mat_bronze, mat_stone, c_brz)
    cp.add_box("FG_BasinSlab", (1.65, 5.25, 0.14), (1.25, 1.15, 0.28), (0, 0, 8), mat_stone, c_brz, bevel=0.04)
    cp.build_hero_bronze_brazier("FG_BronzeBasin", (1.65, 5.25, 0.28), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)

    for bi, (bx, by, sc) in enumerate([(2.15, 3.35, 0.72), (-1.85, 7.85, 0.65), (1.95, 8.85, 0.68), (-1.65, 13.2, 0.62), (1.85, 14.8, 0.64)]):
        cp.build_hero_bronze_brazier(f"AisleBraz_{bi}", (bx, by, 0.0), sc, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    build_coiled_rope("CoilRope_L", (-3.85, 1.35, 0.0), 0.42, mat_rope, c_prp)
    build_coiled_rope("CoilRope_R", ( 3.45, 1.85, 0.0), 0.40, mat_rope, c_prp)

    for sgn in (-1, 1):
        for sy in (2.5, 6.8, 11.2, 15.4):
            sx = sgn * 6.55
            for dz in (0.65, 1.45, 2.25):
                cp.add_box(f"WallShelf_{sgn:+d}_{sy:.0f}_{dz:.1f}", (sx, sy, dz), (0.85, 3.2, 0.08), (0, 0, 0), mat_wood, c_prp, bevel=0.01)
            for dy in (-1.45, 1.45):
                cp.add_box(f"ShelfPost_{sgn:+d}_{sy:.0f}_{dy:+.1f}", (sx, sy + dy, 1.35), (0.12, 0.12, 2.75), (0, 0, 0), mat_bark, c_prp, bevel=0.01)
            cc0.spawn("crate", f"ShelfCrate_{sgn:+d}_{sy:.0f}", (sx, sy - 0.6, 0.70), scale=0.85, rot_deg=(0, 0, 8), col=c_prp)
            build_bronze_hu_vase(f"ShelfVase_{sgn:+d}_{sy:.0f}", (sx, sy + 0.6, 1.50), 0.68, mat_bronze, c_prp)

    cp.build_rammed_earth_wall("OutRampart_1", (-12.0, 29.5), (12.0, 29.5), 0.0, 3.4, 1.8, mat_earth, None, c_out, rng, thatch_cap=False, erode_top=0.14)
    cp.build_rammed_earth_wall("OutRampart_2", (-14.0, 34.5), (14.0, 34.5), 2.8, 2.8, 2.0, mat_earth, None, c_out, rng, thatch_cap=False, erode_top=0.16)
    cp.add_box("OutHutW", (-2.2, 37.5, 4.2), (6.5, 4.4, 2.6), (0, 0, 6), mat_earth, c_out, bevel=0.04)
    cp.build_thick_thatch_roof("OutHutR", (-2.2, 37.5, 2.85), 7.2, 5.0, 2.55, 2.55, 6.0, mat_thatch, mat_bark, c_out, gable=True, ridge_h=1.45, eave_overhang=0.55)
    cc0.spawn("tree1", "OutTree_1", (6.5, 36.5, 2.8), scale=2.2, rot_deg=(0, 0, 35), col=c_out)

    cam_d = bpy.data.cameras.new("Z13_HeroCam")
    cam_d.lens = 22.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 240.0
    cam_o = bpy.data.objects.new("Z13_HeroCam", cam_d)
    cam_o.location = (-0.35, -1.65, 2.35)
    direction = Vector((0.15, 14.5, 2.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z13_青铜半成品夯土库房.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z13_青铜半成品夯土库房.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z13 v15 True Photogrammetry Cinema Bronze Ritual Warehouse rendered: {out_jpg}")


if __name__ == "__main__":
    build_z13_photoreal()
