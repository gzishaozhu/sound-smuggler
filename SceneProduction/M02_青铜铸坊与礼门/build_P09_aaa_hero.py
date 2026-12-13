# -*- coding: utf-8 -*-
"""
P09 登台大御道十六米宽阶 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图庄严中轴十六米登台御阶与双侧叠水青铜导声槽：
- 严正中轴对称构图：十六米宏阔二级青石大御阶（下阶+中平台+上阶），左右夹护一对极具周代声学奇观辨识度的
  【阶梯跌水绿锈青铜导声水槽】（多级铜槽堰口倾泻晶莹白沫流水，汇入前景青石水渠！）；
- 御阶两侧为二级【块石基座 + 收分夯土王城高台】与瓦顶夯土院墙，高台左右列置 4 座礼器青铜方鼎/圆鼎；
- 台顶正中矗立巍峨【三门洞灰瓦周代礼门城楼】（粗壮暗褐重木巨柱、斗拱梁架、深阔灰瓦庑殿大顶，
  透过中央敞开礼门遥望内庭正殿屋檐！）；
- 御阶下与门楼前对称肃立 8 名持长戈周代甲士，两翼烟雨青山苍翠！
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


def build_cascading_bronze_flank(name, x_center, y_bot, y_top, z_bot, z_top, mat_bronze, mat_stone, mat_water, mat_foam, col):
    """Stepped cascading patinated bronze acoustic water channel flanking the grand 16m royal stairs."""
    n_t = 10
    dy = (y_top - y_bot) / n_t
    dz = (z_top - z_bot) / n_t
    for i in range(n_t):
        yc = y_bot + (i + 0.5) * dy
        zc = z_bot + (i + 0.5) * dz
        # Stone outer cheek support wall
        cp.add_box(f"{name}_St_{i}", (x_center, yc, zc * 0.5), (1.75, dy * 1.05, max(0.4, zc + 0.3)), (0, 0, 0), mat_stone, col, bevel=0.03)
        # Stepped bronze acoustic U-basin & thick carved rims
        cp.add_box(f"{name}_BrB_{i}", (x_center, yc, zc + 0.24), (1.32, dy * 1.04, 0.20), (0, 0, 0), mat_bronze, col, bevel=0.02)
        for sx in (-0.58, 0.58):
            cp.add_box(f"{name}_BrR_{i}_{sx:+.1f}", (x_center + sx, yc, zc + 0.52), (0.20, dy * 1.06, 0.46), (0, 0, 0), mat_bronze, col, bevel=0.02)
        # Sparkling pool & foaming waterfall lip spilling down to next lower bronze basin!
        cp.add_box(f"{name}_Wat_{i}", (x_center, yc, zc + 0.40), (0.94, dy * 0.96, 0.08), (0, 0, 0), mat_water, col, bevel=0.01)
        cp.add_box(f"{name}_Fom_{i}", (x_center, yc - dy * 0.48, zc + 0.26), (0.72, 0.22, dz * 0.85), (0, 0, 0), mat_foam, col, bevel=0.04)


def build_guard(name, loc, mat_armor, mat_wood, mat_bronze, col):
    lx, ly, lz = loc
    cp.add_cyl(f"{name}_L", (lx, ly, lz), (lx, ly, lz + 0.86), 0.19, 0.17, mat_armor, col, 8)
    cp.add_cyl(f"{name}_U", (lx, ly, lz + 0.82), (lx, ly, lz + 1.50), 0.21, 0.18, mat_armor, col, 8)
    cp.add_cyl(f"{name}_H", (lx, ly, lz + 1.52), (lx, ly, lz + 1.84), 0.11, 0.08, mat_bronze, col, 8)
    sgn = 1 if lx < 0 else -1
    cp.add_cyl(f"{name}_P", (lx + sgn * 0.28, ly - 0.06, lz), (lx + sgn * 0.28, ly - 0.06, lz + 2.65), 0.018, 0.016, mat_wood, col, 6)
    cp.add_box(f"{name}_G", (lx + sgn * 0.28, ly - 0.06, lz + 2.45), (0.34, 0.04, 0.08), (0, 0, 0), mat_bronze, col, bevel=0.005)


def build_p09_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10901)

    cp.setup_overcast_hdri_world(scene, strength=1.45, rot_deg=134.0, sun_elev=36.0, sun_azim=138.0, sun_energy=1.35)
    cp.setup_cinema_render(scene, samples=128, mist_start=24.0, mist_depth=105.0,
                           mist_color=(0.78, 0.82, 0.81), mist_strength=0.44, exposure=0.04)

    c_str = cp.make_col("P09_GrandStairs_Terraces")
    c_gat = cp.make_col("P09_TripleGatehouse")
    c_prp = cp.make_col("P09_BronzeCascades_Guards")
    c_nat = cp.make_col("P09_MistHills_CC0")
    c_cam = cp.make_col("P09_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P09_PlazaFlag",   "monastery_stone_floor", scale=0.44, sat=0.42, val=0.76, rough_bias=-0.04, bump_str=0.48, wet_puddle=0.32, moss_tint=0.22)
    mat_stone  = cp.make_box_pbr_mat("P09_StairStone",  "mossy_stone_wall", scale=0.44, sat=0.42, val=0.80, rough_bias=0.02, bump_str=0.58, moss_tint=0.28)
    mat_earth  = cp.make_box_pbr_mat("P09_TerraceEarth","sandstone_cracks", scale=0.28, sat=0.72, val=0.68, rough_bias=0.12, bump_str=0.60)
    mat_wood   = cp.make_box_pbr_mat("P09_DarkTimber",  "rough_wood", scale=0.54, sat=0.42, val=0.28, rough_bias=0.06, bump_str=0.48)
    mat_tile   = cp.make_box_pbr_mat("P09_RoyalTile",   "clay_roof_tiles_02", scale=0.42, sat=0.18, val=0.42, rough_bias=0.04, bump_str=0.45)
    mat_bronze = cp.make_box_pbr_mat("P09_CascBronze",  "green_metal_rust", scale=0.68, sat=0.72, val=0.44, metallic=0.78, rough_bias=-0.18, bump_str=0.38)
    mat_armor  = cp.make_box_pbr_mat("P09_GuardArmor",  "rust_coarse_01", scale=1.20, sat=0.46, val=0.26, rough_bias=0.04, bump_str=0.32)
    mat_mtn    = cp.make_box_pbr_mat("P09_MistMtn",     "rock_wall_08", scale=0.06, sat=0.55, val=0.38, hue=0.55, rough_bias=0.18, bump_str=0.50, moss_tint=0.74)
    mat_water  = cp.make_clear_shallow_water_mat("P09_CanalWater", ripple_center=None, ripple_amp=0.14)
    mat_foam   = cp.make_box_pbr_mat("P09_WhiteFoam",   "lichen_rock", scale=1.40, sat=0.08, val=1.35, rough_bias=-0.10, bump_str=0.32)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P09")

    cc0 = cp.CC0Library()

    # 1. Foreground Plaza + Twin Narrow Bronze-Edged Water Runoff Channels + Three-Tier Royal Terraces!
    cp.add_box("ForePlaza", (0.0, -4.0, -0.30), (64.0, 24.0, 0.60), (0, 0, 0), mat_flag, c_str, bevel=0.0)
    # 3 Stepped flanking terraces (Lower Stone Z=2.2m, Mid Earth Z=4.2m, Upper Gate Deck Z=5.8m)
    for side in (-1, 1):
        # Lower cyclopean stone terrace (X in [±6.4 .. ±24])
        cp.add_box(f"T1Deck_{side}", (side * 15.2, 6.5, 1.10), (17.6, 12.0, 2.20), (0, 0, 0), mat_flag, c_str, bevel=0.04)
        cp.build_cyclopean_wall(f"T1Wall_{side}", (side * 6.4, 0.6) if side > 0 else (-24.0, 0.6),
                                (24.0, 0.6) if side > 0 else (-6.4, 0.6), 0.0, 2.22, 0.95, mat_stone, c_str, rng, course_h=0.36, block_w=0.72)
        # Mid rammed-earth terrace (Z=2.2..4.2m)
        cp.add_box(f"T2Deck_{side}", (side * 15.6, 11.2, 3.20), (18.0, 9.6, 2.00), (0, 0, 0), mat_flag, c_str, bevel=0.04)
        cp.build_rammed_earth_wall(f"T2Earth_{side}", (side * 6.0, 6.4) if side > 0 else (-24.0, 6.4),
                                   (24.0, 6.4) if side > 0 else (-6.0, 6.4), 2.15, 2.05, 1.15, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.02)
        cp.add_box(f"T2Cope_{side}", (side * 15.0, 6.35, 4.18), (18.2, 0.92, 0.28), (0, 0, 0), mat_stone, c_str, bevel=0.03)
        # Upper gate deck & flanking wing walls (Z=4.2..5.8m)
        cp.add_box(f"T3Deck_{side}", (side * 15.2, 16.5, 4.95), (18.6, 11.2, 1.75), (0, 0, 0), mat_flag, c_str, bevel=0.04)
        cp.build_rammed_earth_wall(f"T3Earth_{side}", (side * 5.6, 11.0) if side > 0 else (-24.0, 11.0),
                                   (24.0, 11.0) if side > 0 else (-5.6, 11.0), 4.15, 1.65, 1.05, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.02)
        # Flanking tile-capped perimeter walls & side wing pavilions at gate level!
        cp.build_rammed_earth_wall(f"GateWingW_{side}", (side * 8.2, 14.2) if side > 0 else (-24.0, 14.2),
                                   (24.0, 14.2) if side > 0 else (-8.2, 14.2), 5.75, 2.85, 0.95, mat_earth, None, c_gat, rng, thatch_cap=False, erode_top=0.02)
        cp.add_box(f"GateWingCap_{side}", (side * 16.0, 14.2, 8.75), (16.0, 1.45, 0.45), (0, 0, 0), mat_tile, c_gat, bevel=0.04)

    # 2. HERO CENTERPIECE: Monumental 11m-Wide Two-Flight Ceremonial Stone Staircase + Twin Cascading Bronze Water Flanks!
    # Lower flight (Y=-2.0..+2.8, Z=0..2.2m) + wide landing + Upper flight (Y=5.2..11.2, Z=2.2..5.8m)
    for i in range(11):
        t = i / 10.0
        sy = -2.2 + t * 5.0
        sz = 0.20 + t * 2.02
        cp.add_box(f"LowStair_{i}", (0.0, sy, sz * 0.5), (11.2, 0.56, sz), (0, 0, 0), mat_stone, c_str, bevel=0.025)
    cp.add_box("MidLanding", (0.0, 4.0, 1.12), (11.2, 2.8, 2.24), (0, 0, 0), mat_flag, c_str, bevel=0.03)
    for i in range(16):
        t = i / 15.0
        sy = 5.2 + t * 6.2
        sz = 2.40 + t * 3.42
        cp.add_box(f"UpStair_{i}", (0.0, sy, sz * 0.5), (10.4, 0.52, sz), (0, 0, 0), mat_stone, c_str, bevel=0.025)
    cp.add_box("UpperGateLanding", (0.0, 16.5, 2.90), (14.5, 11.2, 5.80), (0, 0, 0), mat_flag, c_str, bevel=0.03)

    # Iconic Twin Stepped Cascading Patinated-Bronze Acoustic Water Troughs Flanking Both Sides of the Royal Stairs!
    build_cascading_bronze_flank("CascFlank_L", -6.35, -2.4, 11.2, 0.0, 5.65, mat_bronze, mat_stone, mat_water, mat_foam, c_prp)
    build_cascading_bronze_flank("CascFlank_R",  6.35, -2.4, 11.2, 0.0, 5.65, mat_bronze, mat_stone, mat_water, mat_foam, c_prp)

    # 3. Grand 3-Portal Grey-Tile Zhou Ceremonial Gatehouse Crowning the Top of the Stairs (Z=5.8m)!
    gz, gy = 5.80, 15.2
    col_h = 4.85
    for cx in (-8.2, -5.0, -2.2, 2.2, 5.0, 8.2):
        for cy in (gy - 1.8, gy + 1.8):
            cp.add_box(f"GHPl_{cx:+.1f}_{cy:.1f}", (cx, cy, gz + 0.22), (0.72, 0.72, 0.44), (0, 0, 0), mat_stone, c_gat, bevel=0.04)
            cp.add_box(f"GHCol_{cx:+.1f}_{cy:.1f}", (cx, cy, gz + 0.35 + col_h * 0.5), (0.44, 0.44, col_h), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    # Flanking earthen gate rooms leaving 3 tall open ceremonial portals cleanly visible!
    cp.add_box("GateWall_SideL", (-6.6, gy, gz + col_h * 0.5), (2.8, 3.6, col_h), (0, 0, 0), mat_earth, c_gat, bevel=0.03)
    cp.add_box("GateWall_SideR", ( 6.6, gy, gz + col_h * 0.5), (2.8, 3.6, col_h), (0, 0, 0), mat_earth, c_gat, bevel=0.03)
    # Heavy horizontal gate tie beams + sweeping dark grey-tile hipped roof!
    cp.add_box("GH_MainBeam", (0.0, gy - 1.8, gz + col_h - 0.15), (18.4, 0.42, 0.44), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GH_SubBeam",  (0.0, gy - 1.8, gz + col_h - 0.95), (18.0, 0.34, 0.32), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    # Sweeping hipped grey-tile roof over the Triple Gatehouse!
    bm_r = bmesh.new()
    nx, ny = 20, 12
    rw2, rd2, rh, thick = 11.4, 4.8, 3.25, 0.38
    def rz_f(u, v):
        dx = max(0.0, abs(u) - 0.56) / 0.44
        return rh * ((1.0 - max(dx, abs(v))) ** 1.15)
    tv, bv = [], []
    for iy in range(ny + 1):
        v = -1.0 + 2.0 * iy / ny
        tr, br = [], []
        for ix in range(nx + 1):
            u = -1.0 + 2.0 * ix / nx
            z0 = rz_f(u, v)
            tr.append(bm_r.verts.new((u * rw2, v * rd2, z0 + thick * 0.6)))
            br.append(bm_r.verts.new((u * rw2, v * rd2, z0 - thick * 0.4)))
        tv.append(tr); bv.append(br)
    for iy in range(ny):
        for ix in range(nx):
            bm_r.faces.new((tv[iy][ix], tv[iy][ix + 1], tv[iy + 1][ix + 1], tv[iy + 1][ix]))
            bm_r.faces.new((bv[iy][ix], bv[iy + 1][ix], bv[iy + 1][ix + 1], bv[iy][ix + 1]))
    for ix in range(nx):
        bm_r.faces.new((bv[0][ix], bv[0][ix + 1], tv[0][ix + 1], tv[0][ix]))
        bm_r.faces.new((tv[ny][ix], tv[ny][ix + 1], bv[ny][ix + 1], bv[ny][ix]))
    for iy in range(ny):
        bm_r.faces.new((tv[iy][0], tv[iy + 1][0], bv[iy + 1][0], bv[iy][0]))
        bm_r.faces.new((bv[iy][nx], bv[iy + 1][nx], tv[iy + 1][nx], tv[iy][nx]))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new("P09_GateRoof")
    bm_r.to_mesh(mr)
    bm_r.free()
    or_ = bpy.data.objects.new("P09_GateRoof", mr)
    or_.location = (0.0, gy, gz + col_h + 0.35)
    for p in or_.data.polygons:
        p.use_smooth = True
    or_.data.materials.append(mat_tile)
    c_gat.objects.link(or_)
    cp.add_box("P09_RidgeBeam", (0.0, gy, gz + col_h + 0.35 + rh + 0.30), (rw2 * 1.15, 0.34, 0.34), (0, 0, 0), mat_stone, c_gat, bevel=0.03)
    # Distant Inner Palace Hall Roof glimpsed through the open center gate portal!
    cp.add_box("InnerHallSil", (0.0, gy + 16.0, gz + 3.2), (10.5, 4.5, 2.2), (0, 0, 0), mat_tile, c_gat, bevel=0.05)

    # 4. Symmetrical Bronze Dings, 8 Armored Halberd Guards & Misty Green Mountain Backdrop!
    for side in (-1, 1):
        cp.build_hero_bronze_brazier(f"P09_DingLow_{side}", (side * 8.4, 2.6, 2.20), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
        cp.build_hero_bronze_brazier(f"P09_DingMid_{side}", (side * 7.8, 8.2, 4.20), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
        build_guard(f"P09_GuardFG1_{side}", (side * 9.8, -3.2, 0.0), mat_armor, mat_wood, mat_bronze, c_prp)
        build_guard(f"P09_GuardFG2_{side}", (side * 8.4, -2.4, 0.0), mat_armor, mat_wood, mat_bronze, c_prp)
        build_guard(f"P09_GuardTop1_{side}",(side * 2.2, 12.6, 5.80), mat_armor, mat_wood, mat_bronze, c_prp)
        build_guard(f"P09_GuardTop2_{side}",(side * 6.4, 12.6, 5.80), mat_armor, mat_wood, mat_bronze, c_prp)

    cp.build_layered_mist_mountains(
        "P09_MistMountains", (-58.0, 58.0), (26.0, 96.0), 0.0,
        lambda x, y: (y - 26.0) * 0.26 + 4.8 * math.sin(x * 0.10 + 0.6) + 2.8 * math.cos(x * 0.22),
        mat_mtn, cc0, c_nat, rng, n_trees=34, mist_mat=mat_smoke
    )

    # 22.5mm Strict Symmetrical Axial Royal Staircase Camera
    cam_d = bpy.data.cameras.new("P09_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("P09_HeroCam", cam_d)
    cam_o.location = (0.0, -10.8, 2.75)
    direction = Vector((0.0, 14.0, 6.25)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P09_登台大御道十六米宽阶.jpg")
    out_blend = os.path.join(ZONES_DIR, "P09_登台大御道十六米宽阶.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P09 v1 Cinema 16m Grand Royal Staircase rendered: {out_jpg}")


if __name__ == "__main__":
    build_p09_scene()
