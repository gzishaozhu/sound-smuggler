# -*- coding: utf-8 -*-
"""
P06 铸坊主运料车石板大道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图双轨青石运料大道与路旁沸腾熔铜敞棚：
- 贯穿中轴微微右弯的【双轨车辙青石板运料大道】（磨损石板、深辙泥水洼、路旁赤褐铜矿石堆与漆黑木炭堆）；
- 右侧核心视觉焦点：【三开间带高气窗排烟脊的周代重木茅草铸铜敞棚】，棚内矗立 3 座熊熊烈焰【黏土鼓风熔铜炉】
  与倾注炽热金橙铜水的浇铸范坑，滚滚青烟自气窗腾空！路边停放木轮运料手推车与圆木垛；
- 左侧干砌青石高台与石阶、列置多座绿锈青铜巨鼎、木陶范架与层叠夯土工坊茅草屋；
- 远景巍峨青苔石灰岩绝壁与烟雨山谷！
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


def build_spoked_cart(name, loc, rot_z_deg, mat_wood, col):
    """Rustic two-wheel Zhou wooden ore/ingot handcart."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    cp.add_box(f"{name}_Bed", to_w(0, 0, 0.54), (1.35, 0.88, 0.10), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)
    for sy in (-0.42, 0.42):
        cp.add_box(f"{name}_Side_{sy:+.1f}", to_w(0, sy, 0.72), (1.35, 0.06, 0.30), (0, 0, rot_z_deg), mat_wood, col, bevel=0.008)
        cp.add_cyl(f"{name}_Handle_{sy:+.1f}", to_w(-0.65, sy * 0.8, 0.54), to_w(-1.45, sy * 0.72, 0.42), 0.032, 0.028, mat_wood, col, 6)
        # Wooden cart wheel
        cp.add_cyl(f"{name}_Wheel_{sy:+.1f}", to_w(0.05, sy * 1.18, 0.42), to_w(0.05, sy * 1.32, 0.42), 0.42, 0.42, mat_wood, col, 14)


def build_p06_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10601)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.45, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=88.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.46, exposure=0.05)

    c_rd  = cp.make_col("P06_CartAvenue_Terraces")
    c_fnd = cp.make_col("P06_RightSmeltingHall")
    c_prp = cp.make_col("P06_Ore_Coal_Carts_Dings")
    c_nat = cp.make_col("P06_Cliffs_Trees_CC0")
    c_cam = cp.make_col("P06_Camera")

    # World-Space BOX PBR Materials
    mat_dirt   = cp.make_box_pbr_mat("P06_AvenueDirt",   "stony_dirt_path", scale=0.42, sat=0.64, val=0.48, rough_bias=-0.02, bump_str=0.80, wet_puddle=0.42, moss_tint=0.20, ao_strength=0.70)
    mat_flag   = cp.make_box_pbr_mat("P06_CartSlabs",    "monastery_stone_floor", scale=0.48, sat=0.44, val=0.56, rough_bias=-0.04, bump_str=0.76, wet_puddle=0.35, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("P06_CycloStone",   "mossy_stone_wall", scale=0.44, sat=0.46, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.28, ao_strength=0.72, disp_scale=0.035)
    mat_earth  = cp.make_hero_rammed_earth_mat("P06_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_cliff  = cp.make_box_pbr_mat("P06_GorgeCliff",   "cliff_side", scale=0.15, sat=0.40, val=0.62, rough_bias=0.06, bump_str=0.88, moss_tint=0.45, ao_strength=0.72, disp_scale=0.055)
    mat_wood   = cp.make_box_pbr_mat("P06_DarkTimber",   "bark_brown_02", scale=0.56, sat=0.44, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("P06_FoundryThatch","reed_roof_04", scale=0.52, sat=0.68, val=0.48, rough_bias=0.16, bump_str=0.95, moss_tint=0.20, ao_strength=0.74, disp_scale=0.055)
    mat_ore    = cp.make_box_pbr_mat("P06_CopperOre",    "rust_coarse_01", scale=0.85, sat=0.78, val=0.46, rough_bias=0.06, bump_str=0.65)
    mat_bronze = cp.make_sculpted_bronze_mat("P06_PatinaBronze")
    mat_mtn    = cp.make_box_pbr_mat("P06_MistHills",    "mud_forest", scale=0.14, sat=0.52, val=0.44, hue=0.55, rough_bias=0.18, bump_str=0.50, moss_tint=0.70, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P06")

    # Molten pouring bronze glow shader (rich fiery orange-gold, NOT white!)
    mat_molt = bpy.data.materials.new("P06_MoltenBronze")
    mat_molt.use_nodes = True
    ntm = mat_molt.node_tree
    ntm.nodes.clear()
    om = ntm.nodes.new("ShaderNodeOutputMaterial")
    em = ntm.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.42, 0.04, 1.0)
    em.inputs["Strength"].default_value = 14.0
    ntm.links.new(em.outputs["Emission"], om.inputs["Surface"])

    cc0 = cp.CC0Library()

    # 1. Broad Cart Avenue Ground + Twin Wheel-Track Stone Slab Roadway Curving Gently Right!
    cp.add_box("AvenueBaseGround", (0.0, 18.0, -0.30), (54.0, 80.0, 0.60), (0, 0, 0), mat_dirt, c_rd, bevel=0.0)
    for i in range(44):
        sy = -8.5 + i * 1.12
        sx = -0.5 + 1.8 * math.sin(max(0.0, sy + 6.0) * 0.055)
        yaw = math.degrees(math.atan2(1.8 * 0.055 * math.cos(max(0.0, sy + 6.0) * 0.055), 1.0))
        # Wide stone cart paving slab + twin raised wheel-track wear stones!
        cp.add_box(f"RoadSlab_{i}", (sx, sy, 0.03), (2.75, 1.02, 0.09), (0, 0, -yaw), mat_flag, c_rd, bevel=0.025)

    # 2. HERO RIGHT SIDE: 3-Bay Open Heavy-Timber Thatched Smelting Hall with Roof Vent Monitors & 3 Blazing Clay Furnaces!
    cp.build_zhou_timber_shed("P06_RightSmeltHall", (6.6, 4.2, 0.0), 11.2, 6.2, 3.65, 3.65, -82.0,
                              mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=4, gable=True, ridge_h=2.05)
    # Twin elevated ridge smoke vent monitors atop the smelting hall roof!
    for my in (2.2, 6.4):
        cp.build_zhou_timber_shed(f"RoofMonitor_{my:.1f}", (6.6, my, 5.45), 2.8, 1.8, 0.85, 0.85, -82.0,
                                  mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=2, gable=True, ridge_h=0.65)
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=1.0)
        bmesh.ops.scale(bm_s, vec=(1.6, 1.8, 4.2), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"HallPlume_{my:.1f}")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"HallPlume_{my:.1f}", ms)
        os_.location = (6.2, my, 8.8)
        os_.data.materials.append(mat_smoke)
        os_.visible_shadow = False
        os_.visible_glossy = False
        c_fnd.objects.link(os_)

    # 3 Blazing Clay Blast Furnaces & Molten Bronze Sand Casting Pits Inside the Open Smelting Hall!
    for idx, (fx, fy) in enumerate([(6.8, 1.2), (6.4, 4.6), (6.0, 8.0)]):
        cp.add_cyl(f"SmeltFurn_{idx}", (fx, fy, 0.0), (fx, fy, 1.65), 1.05, 0.58, mat_earth, c_fnd, 14)
        cp.add_box(f"FurnMouth_{idx}", (fx - 0.72, fy - 0.15, 0.62), (0.52, 0.58, 0.72), (0, 0, -15), mat_molt, c_fnd, bevel=0.04)
        cp.add_safe_point_light(f"FurnGlow_{idx}", (fx - 1.35, fy - 0.35, 1.15), 420.0, (1.0, 0.42, 0.06), 0.55, c_fnd)
        # Adjacent sand-molded molten bronze casting trough glowing bright orange!
        cp.add_box(f"CastPit_{idx}", (fx - 2.35, fy - 0.35, 0.24), (1.35, 1.15, 0.48), (0, 0, 8), mat_earth, c_fnd, bevel=0.04)
        cp.add_box(f"MoltenPool_{idx}", (fx - 2.35, fy - 0.35, 0.44), (0.88, 0.72, 0.12), (0, 0, 8), mat_molt, c_fnd, bevel=0.02)

    # Secondary thatched foundry sheds receding down the avenue
    cp.build_zhou_timber_shed("FarShed_R", ( 3.2, 22.0, 0.0), 6.2, 4.2, 2.85, 2.85, -86.0, mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=3, gable=True, ridge_h=1.45)

    # 3. LEFT SIDE: Stepped Stone Retaining Terrace, Stairs, Bronze Dings, Pottery Drying Racks & Artisan Cottages!
    cp.add_box("LeftTerr_Deck", (-8.5, 5.5, 0.55), (10.5, 26.0, 1.10), (0, 0, 0), mat_dirt, c_rd, bevel=0.04)
    cp.build_cyclopean_wall("LeftTerr_Wall", (-3.4, -7.0), (-3.4, 18.0), 0.0, 1.12, 0.72, mat_stone, c_rd, rng, course_h=0.28, block_w=0.64)
    for st in range(4):
        cp.add_box(f"LeftStair_{st}", (-3.4 - st * 0.32, -1.6, 0.14 + st * 0.24), (0.38, 2.6, 0.26), (0, 0, 0), mat_stone, c_rd, bevel=0.02)
    # Upper mud-earth workshop terraces & thatched roofs on left (extended cleanly past House2!)
    cp.build_rammed_earth_wall("LeftUpEarth", (-6.2, -5.0), (-6.2, 22.0), 1.05, 1.85, 1.35, mat_earth, None, c_rd, rng, thatch_cap=False, erode_top=0.05)
    cp.add_box("LeftUpDeck", (-9.5, 8.5, 1.95), (6.8, 28.0, 1.85), (0, 0, 0), mat_dirt, c_rd, bevel=0.04)
    cp.build_zhou_timber_shed("LeftWorkHouse1", (-8.8,  2.5, 2.85), 7.8, 4.6, 2.65, 2.65, 86.0, mat_wood, mat_thatch, mat_stone, c_rd, n_cols_x=3, gable=True, ridge_h=1.45)
    cp.build_zhou_timber_shed("LeftWorkHouse2", (-8.4, 15.5, 2.85), 6.8, 4.4, 2.55, 2.55, 84.0, mat_wood, mat_thatch, mat_stone, c_rd, n_cols_x=3, gable=True, ridge_h=1.40)

    # 4. Foreground Storytelling Props: Reddish Copper Ore Mound, Cold Matte Charcoal Mound, Logs, Handcarts & Bronze Dings!
    mat_coal = cp.make_box_pbr_mat("P06_ColdCoal", "stony_dirt_path", scale=1.10, sat=0.12, val=0.48, rough_bias=0.14, bump_str=0.80, ao_strength=0.70)
    for name_m, loc_m, sc_m, mat_m in [
        ("CopperOreHeap_FGL", (-3.6, -5.2, 0.0), (1.85, 1.45, 0.75), mat_ore),
        ("CopperOreHeap_Mid", ( 1.8, 12.2, 0.0), (1.95, 1.55, 0.85), mat_ore),
        ("CharcoalHeap_FGR",  ( 4.2, -4.8, 0.0), (1.75, 1.45, 0.82), mat_coal),
        ("CharcoalHeap_MidL", (-3.2,  6.5, 0.0), (1.35, 1.15, 0.58), mat_coal),
    ]:
        bm_h = bmesh.new()
        bmesh.ops.create_icosphere(bm_h, subdivisions=3, radius=1.0)
        for v in bm_h.verts:
            if v.co.z < 0:
                v.co.z = 0.0
            v.co.x *= sc_m[0]; v.co.y *= sc_m[1]; v.co.z *= sc_m[2]
        mh = bpy.data.meshes.new(name_m)
        bm_h.to_mesh(mh)
        bm_h.free()
        oh = bpy.data.objects.new(name_m, mh)
        oh.location = loc_m
        oh.data.materials.append(mat_m)
        cp.apply_weathering(oh, strength=0.14, subdiv=1, tex_name=f"{name_m}_D", ttype='VORONOI', scale=0.25)
        c_prp.objects.link(oh)

    # Two-wheel wooden ore carts along the avenue + Bronze Dings on left stone terrace!
    build_spoked_cart("OreCart_1", ( 2.2, 6.2, 0.0), -62.0, mat_wood, c_prp)
    build_spoked_cart("OreCart_2", (-2.2, 11.5, 0.0), 48.0, mat_wood, c_prp)
    cp.build_hero_bronze_brazier("P06_TerrDing1", (-5.2, -2.8, 1.10), 1.18, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P06_TerrDing2", (-4.4,  2.2, 1.10), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P06_RoadDing3", (-3.2, -3.4, 0.25), 0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_woven_basket("P06_CastBasket", (5.0, -0.8, 0.0), 0.36, 0.45, mat_thatch, None, c_prp, filled=False)

    # Stacked smelting logs right foreground
    for row in range(3):
        for col_i in range(4 - row):
            cp.add_cyl(f"SmeltLog_{row}_{col_i}", (5.2 + col_i * 0.22 + row * 0.11, -3.6, 0.10 + row * 0.18),
                       (7.4 + col_i * 0.22 + row * 0.11, -3.6, 0.10 + row * 0.18), 0.095, 0.090, mat_wood, c_prp, 7)

    # 5. Towering Left Misty Limestone Gorge Cliffs & Background Mountains!
    bm_lc = bmesh.new()
    bmesh.ops.create_grid(bm_lc, x_segments=38, y_segments=20, size=1.0)
    for v in bm_lc.verts:
        u = (v.co.x + 1.0) * 0.5
        w = (v.co.y + 1.0) * 0.5
        wy = 4.0 + u * 62.0
        wz = 0.0 + w * 24.0
        wx = -14.5 + u * 8.0 - w * 1.2 + 1.4 * math.sin(wy * 0.22 + wz * 0.35)
        v.co = Vector((wx, wy, wz))
    mlc = bpy.data.meshes.new("P06_LeftCliff")
    bm_lc.to_mesh(mlc)
    bm_lc.free()
    olc = bpy.data.objects.new("P06_LeftCliff", mlc)
    for p in olc.data.polygons:
        p.use_smooth = True
    olc.data.materials.append(mat_cliff)
    cp.apply_weathering(olc, strength=0.68, subdiv=1, tex_name="P06_CD", ttype='VORONOI', scale=1.5)
    c_nat.objects.link(olc)

    cp.build_layered_mist_mountains(
        "P06_FarGorgeHills", (-36.0, 56.0), (28.0, 96.0), -1.0,
        lambda x, y: (y - 28.0) * 0.28 + 4.2 * math.sin(x * 0.12) + 2.4 * math.cos(x * 0.24),
        mat_mtn, cc0, c_nat, rng, n_trees=32, mist_mat=mat_smoke
    )

    # 21.5mm Broad Industrial Cart Avenue Camera
    cam_d = bpy.data.cameras.new("P06_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("P06_HeroCam", cam_d)
    cam_o.location = (-0.85, -9.25, 2.55)
    direction = Vector((1.25, 14.0, 2.35)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P06_铸坊主运料车石板大道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P06_铸坊主运料车石板大道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P06 v1 Cinema Main Foundry Cart Avenue rendered: {out_jpg}")


if __name__ == "__main__":
    build_p06_scene()
