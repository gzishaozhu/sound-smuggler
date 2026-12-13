# -*- coding: utf-8 -*-
"""
P11 合鸣正殿仪仗大阶与后廊 · v1 电影级 3A 写实 1:1 精雕版（蓝调暮夜仪仗版！）
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图幽蓝薄暮与炽热仪仗火盆交辉的周王城正殿大阶：
- 深蓝灰蓝调暮色天光 + 湿滑反光青石广场（倒映炽热橙红仪仗火光！）；
- 二级收分夯土与石压顶崇台 + 宽阔双段中央仪仗大石阶；
- 巍峨九开间【灰瓦重木合鸣正殿】（粗壮暗褐圆木柱+青铜柱头饰板+斗拱梁架+深阔灰瓦庑殿顶，
  敞开殿门内透出金暖烛火宫殿幽光！）与左右衔接的灰瓦回廊；
- 阶前与崇台列置 6 座熊熊燃烧的高脚青铜火盆 + 4 座礼器青铜鼎 + 9 名持长戈与举火把肃立的周代甲士与礼官！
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


def setup_blue_hour_world(scene):
    world = scene.world or bpy.data.worlds.new("P11_BlueHourWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.62
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.14, 0.22, 0.30, 1.0)
    cr.color_ramp.elements[1].position = 0.55
    cr.color_ramp.elements[1].color = (0.04, 0.09, 0.16, 1.0)
    nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sd = bpy.data.lights.new("P11_BlueKey", type='SUN')
    sd.energy = 0.95
    sd.color = (0.58, 0.78, 1.0)
    sd.angle = math.radians(14.0)
    so = bpy.data.objects.new("P11_BlueKey", sd)
    so.rotation_euler = (math.radians(52.0), 0.0, math.radians(138.0))
    bpy.context.scene.collection.objects.link(so)


def build_guard_or_official(name, loc, is_guard, holds_torch, mat_armor, mat_robe, mat_wood, mat_bronze, mat_flame, col):
    lx, ly, lz = loc
    mb = mat_armor if is_guard else mat_robe
    cp.add_cyl(f"{name}_L", (lx, ly, lz), (lx, ly, lz + 0.85), 0.19, 0.17, mb, col, 8)
    cp.add_cyl(f"{name}_U", (lx, ly, lz + 0.82), (lx, ly, lz + 1.50), 0.21, 0.17, mb, col, 8)
    cp.add_cyl(f"{name}_H", (lx, ly, lz + 1.52), (lx, ly, lz + 1.84), 0.105, 0.085, mat_bronze if is_guard else mat_robe, col, 8)
    if is_guard:
        cp.add_cyl(f"{name}_P", (lx - 0.26, ly - 0.06, lz), (lx - 0.26, ly - 0.06, lz + 2.65), 0.018, 0.016, mat_wood, col, 6)
        cp.add_box(f"{name}_G", (lx - 0.26, ly - 0.06, lz + 2.45), (0.32, 0.04, 0.08), (0, 0, 0), mat_bronze, col, bevel=0.005)
    if holds_torch:
        cp.add_cyl(f"{name}_TP", (lx + 0.26, ly - 0.10, lz + 0.75), (lx + 0.26, ly - 0.10, lz + 2.35), 0.022, 0.024, mat_wood, col, 6)
        cp.add_cyl(f"{name}_TF", (lx + 0.26, ly - 0.10, lz + 2.32), (lx + 0.26, ly - 0.10, lz + 2.75), 0.09, 0.01, mat_flame, col, 6)
        cp.add_safe_point_light(f"{name}_TL", (lx + 0.26, ly - 0.25, lz + 2.55), 85.0, (1.0, 0.48, 0.10), 0.20, col)


def build_p11_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11101)

    setup_blue_hour_world(scene)
    cp.setup_cinema_render(scene, samples=128, mist_start=24.0, mist_depth=105.0,
                           mist_color=(0.12, 0.19, 0.26), mist_strength=0.46, exposure=0.22)

    c_ter = cp.make_col("P11_Plaza_Terraces")
    c_hal = cp.make_col("P11_RoyalHall_Cloisters")
    c_prp = cp.make_col("P11_Braziers_HonorGuard")
    c_nat = cp.make_col("P11_BlueHills_CC0")
    c_cam = cp.make_col("P11_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P11_WetPlaza",     "monastery_stone_floor", scale=0.42, sat=0.40, val=0.66, rough_bias=-0.10, bump_str=0.48, wet_puddle=0.48, moss_tint=0.18)
    mat_stone  = cp.make_box_pbr_mat("P11_CutStone",     "mossy_stone_wall", scale=0.42, sat=0.38, val=0.76, rough_bias=0.02, bump_str=0.55, moss_tint=0.18)
    mat_earth  = cp.make_box_pbr_mat("P11_TerraceEarth", "sandstone_cracks", scale=0.28, sat=0.70, val=0.66, rough_bias=0.12, bump_str=0.58)
    mat_wood   = cp.make_box_pbr_mat("P11_DarkTimber",   "rough_wood", scale=0.52, sat=0.40, val=0.26, rough_bias=0.06, bump_str=0.48)
    mat_tile   = cp.make_box_pbr_mat("P11_SlateTile",    "clay_roof_tiles_02", scale=0.40, sat=0.18, val=0.36, rough_bias=-0.04, bump_str=0.46)
    mat_bronze = cp.make_box_pbr_mat("P11_PatinaBronze", "green_metal_rust", scale=0.76, sat=0.70, val=0.44, metallic=0.76, rough_bias=-0.16, bump_str=0.36)
    mat_armor  = cp.make_box_pbr_mat("P11_GuardArmor",   "rust_coarse_01", scale=1.20, sat=0.46, val=0.26, rough_bias=0.04, bump_str=0.32)
    mat_robe   = cp.make_box_pbr_mat("P11_OfficialRobe", "clay_plaster", scale=1.20, sat=0.32, val=0.46, rough_bias=0.14, bump_str=0.22)
    mat_mtn    = cp.make_box_pbr_mat("P11_BlueHills",    "rock_wall_08", scale=0.06, sat=0.38, val=0.22, hue=0.58, rough_bias=0.18, bump_str=0.45)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P11")

    cc0 = cp.CC0Library()

    # 1. Wet Flagstone Forecourt + Two-Tier Rammed-Earth Royal Terrace + Two-Flight Grand Ceremonial Stairs!
    cp.add_box("ForecourtPlaza", (0.0, 2.0, -0.30), (90.0, 64.0, 0.60), (0, 0, 0), mat_flag, c_ter, bevel=0.0)
    # Tier 1 Terrace (Z=0..2.15m) & Tier 2 Terrace (Z=2.15..4.10m)
    cp.add_box("Tier1_Deck", (0.0, 12.0, 1.05), (36.0, 16.0, 2.10), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("Tier1_EarthF", (-18.0, 4.1), (18.0, 4.1), 0.0, 1.95, 1.05, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.02)
    cp.add_box("Tier1_Cope", (0.0, 4.05, 2.02), (36.4, 0.92, 0.34), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    cp.add_box("Tier2_Deck", (0.0, 14.5, 3.10), (30.0, 13.0, 2.00), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("Tier2_EarthF", (-15.0, 8.1), (15.0, 8.1), 2.10, 1.85, 0.98, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.02)
    cp.add_box("Tier2_Cope", (0.0, 8.05, 3.98), (30.4, 0.92, 0.34), (0, 0, 0), mat_stone, c_ter, bevel=0.03)

    # Grand Two-Flight Ceremonial Stone Staircase (slightly left of center like concept art!)
    sx0 = -1.6
    for i in range(11):
        t = i / 10.0
        sy = 0.2 + t * 4.0
        sz = 0.20 + t * 1.92
        cp.add_box(f"LowSt_{i}", (sx0, sy, sz * 0.5), (9.6, 0.46, sz), (0, 0, 0), mat_stone, c_ter, bevel=0.025)
    for i in range(10):
        t = i / 9.0
        sy = 4.6 + t * 3.8
        sz = 2.30 + t * 1.82
        cp.add_box(f"UpSt_{i}", (sx0, sy, sz * 0.5), (8.2, 0.46, sz), (0, 0, 0), mat_stone, c_ter, bevel=0.025)

    # 2. HERO CENTERPIECE: Grand 9-Bay Grey-Tile Zhou Royal Hall with Patinated Bronze Column Capitals & Candlelit Sanctuary!
    hz = 4.10
    col_xs = [-11.4 + i * 2.85 for i in range(9)]
    col_h = 5.45
    for ix, cx in enumerate(col_xs):
        for cy in (10.2, 18.8):
            cp.add_box(f"HPl_{ix}_{cy:.0f}", (cx, cy, hz + 0.22), (0.72, 0.72, 0.44), (0, 0, 0), mat_stone, c_hal, bevel=0.04)
            cp.add_cyl(f"HCol_{ix}_{cy:.0f}", (cx, cy, hz + 0.40), (cx, cy, hz + col_h + 0.2), 0.26, 0.24, mat_wood, c_hal, 14)
            # Patinated bronze ornamental column capital sleeve!
            cp.add_cyl(f"HCap_{ix}_{cy:.0f}", (cx, cy, hz + col_h - 0.65), (cx, cy, hz + col_h - 0.15), 0.29, 0.29, mat_bronze, c_hal, 14)
    cp.add_box("HMainBeamF", (0.0, 10.2, hz + col_h - 0.08), (24.6, 0.42, 0.44), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
    # Recessed sanctuary hall wall with open central ceremonial doors & warm candlelit glow!
    cp.add_box("HSanctWallL", (-7.6, 13.8, hz + col_h * 0.5), (7.6, 0.55, col_h), (0, 0, 0), mat_earth, c_hal, bevel=0.02)
    cp.add_box("HSanctWallR", ( 7.6, 13.8, hz + col_h * 0.5), (7.6, 0.55, col_h), (0, 0, 0), mat_earth, c_hal, bevel=0.02)
    cp.add_box("HSanctBack",  ( 0.0, 18.6, hz + col_h * 0.5), (23.0, 0.65, col_h), (0, 0, 0), mat_earth, c_hal, bevel=0.02)
    # Warm inviting sanctuary candle lights inside the open hall!
    for ix, lx in enumerate((-2.2, 0.0, 2.2)):
        cp.add_safe_point_light(f"SanctCandle_{ix}", (lx, 15.2, hz + 2.4), 280.0, (1.0, 0.50, 0.14), 0.65, c_hal)

    # Sweeping Grand Grey-Tile Hipped Roof Crowning the Hall!
    bm_r = bmesh.new()
    nx, ny = 24, 14
    rw2, rd2, rh, thick = 14.8, 7.2, 4.35, 0.40
    def rz_f(u, v):
        dx = max(0.0, abs(u) - 0.55) / 0.45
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
    mr = bpy.data.meshes.new("P11_HallGrandRoof")
    bm_r.to_mesh(mr)
    bm_r.free()
    or_ = bpy.data.objects.new("P11_HallGrandRoof", mr)
    or_.location = (0.0, 14.5, hz + col_h + 0.35)
    for p in or_.data.polygons:
        p.use_smooth = True
    or_.data.materials.append(mat_tile)
    c_hal.objects.link(or_)
    cp.add_box("P11_RoofRidge", (0.0, 14.5, hz + col_h + 0.35 + rh + 0.30), (rw2 * 1.12, 0.36, 0.34), (0, 0, 0), mat_stone, c_hal, bevel=0.03)

    # Flanking grey-tile rear cloister wings on far left & far right
    cp.build_zhou_timber_shed("WingCloister_L", (-19.5, 16.5, 2.1), 12.0, 5.2, 3.2, 3.2, 0.0, mat_wood, mat_tile, mat_stone, c_hal, n_cols_x=4, gable=True, ridge_h=1.4)
    cp.build_zhou_timber_shed("WingCloister_R", ( 20.5, 16.5, 2.1), 12.0, 5.2, 3.2, 3.2, 0.0, mat_wood, mat_tile, mat_stone, c_hal, n_cols_x=4, gable=True, ridge_h=1.4)

    # 3. Blazing Ceremonial Fire Braziers, Bronze Dings & 9 Honor Guards / Torch-Bearing Officials!
    for idx, (bl, bs, blit) in enumerate([
        ((-7.2,  0.6, 0.0),  1.15, True),  (( 3.8,  0.6, 0.0),  1.18, True),
        ((-6.8,  4.8, 2.10), 0.96, True),  (( 3.6,  4.8, 2.10), 0.96, True),
        ((-5.8,  9.2, 4.10), 0.92, True),  (( 4.8,  9.2, 4.10), 0.92, True),
        ((-9.2,  5.6, 2.10), 1.12, False), (( 9.6,  5.6, 2.10), 1.18, False),
    ]):
        cp.build_hero_bronze_brazier(f"P11_Braz_{idx}", bl, bs, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=blit, smoke=blit)
        if blit:
            cp.add_safe_point_light(f"P11_FireG_{idx}", (bl[0], bl[1] - 0.3, bl[2] + 1.4), 195.0, (1.0, 0.44, 0.08), 0.35, c_prp)

    # Honor Guard & Ceremonial Officials lined up symmetrically in the blue-hour firelight!
    for i, (fl, g, t) in enumerate([
        ((-10.4, -0.4, 0.0), True,  True),  ((-9.2, -0.4, 0.0), False, False), ((-8.2, -0.4, 0.0), True,  False),
        ((  6.2, -0.4, 0.0), False, False), (( 7.6, -0.4, 0.0), True,  False), (( 9.0, -0.4, 0.0), False, False),
        (( 10.4, -0.4, 0.0), True,  False), ((11.8, -0.4, 0.0), False, True),  ((13.0, -0.4, 0.0), True,  True),
    ]):
        build_guard_or_official(f"P11_Honor_{i}", fl, g, t, mat_armor, mat_robe, mat_wood, mat_bronze, mat_flame, c_prp)

    # Misty blue dusk hills behind the palace eaves
    cp.build_layered_mist_mountains(
        "P11_DuskHills", (-58.0, 58.0), (26.0, 96.0), -2.0,
        lambda x, y: (y - 26.0) * 0.24 + 4.5 * math.sin(x * 0.10) + 2.6 * math.cos(x * 0.20),
        mat_mtn, cc0, c_nat, rng, n_trees=26, mist_mat=mat_smoke
    )

    # 24mm Blue-Hour Ceremonial Hall Camera
    cam_d = bpy.data.cameras.new("P11_HeroCam")
    cam_d.lens = 24.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("P11_HeroCam", cam_d)
    cam_o.location = (1.6, -11.8, 2.55)
    direction = Vector((-0.6, 13.5, 5.25)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P11_合鸣正殿仪仗大阶与后廊.jpg")
    out_blend = os.path.join(ZONES_DIR, "P11_合鸣正殿仪仗大阶与后廊.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P11 v1 Cinema Blue-Hour Ceremonial Hall Stairs rendered: {out_jpg}")


if __name__ == "__main__":
    build_p11_scene()
