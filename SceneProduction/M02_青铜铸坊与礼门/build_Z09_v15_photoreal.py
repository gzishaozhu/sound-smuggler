# -*- coding: utf-8 -*-
"""
Z09 百步熔铜连炉大棚 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 多云阴天 HDRI + 26 套 CC0 实拍模型：
- 彻底剔除塑料假人与刺眼白光锥，1:1 复刻概念图气吞山河的周代百步七开间巨型熔铜连炉大棚！
- 视觉核心焦点：绵延 40 米的宏伟【七开间悬山厚茅草重木大棚】（粗大树皮巨柱 + 苔石柱础 + 双层人字桁架 +
  屋脊探出 6 座黏土烟囱！），棚下高筑青苔块石台基并一字列阵【6 座两段式黏土鼓风熔铜竖炉】
  （石拱炽热余烬炉膛 + 环炉木架加料平台与木梯 + 炉前炽红铜火盆！）；
- 前景浇铸操作区：下沉方形石砌陶范浇铸地坑、两座重木悬吊坩埚浇铸吊架（倾倒熔融金橙铜液流！）、
  青苔石水槽、码放氧化铜锭、实拍木桶与陶坩埚群，大棚后方巍峨风蚀夯土挡崖，远左烟雨工坊茅屋群与雾林青山！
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


def build_blast_furnace(name, cx, cy, z_base, mat_kiln, mat_stone, mat_bark, mat_wood, mat_char, mat_molt, col, rng):
    """Monumental 2-stage Zhou clay blast furnace with stone base, arched ember hearth, timber charging scaffold & chimney!"""
    cp.add_cyl(f"{name}_StRing", (cx, cy, z_base), (cx, cy, z_base + 0.55), 1.92, 1.85, mat_stone, col, 16)
    cp.add_cyl(f"{name}_Belly",  (cx, cy, z_base + 0.50), (cx, cy, z_base + 2.85), 1.78, 1.42, mat_kiln, col, 18)
    cp.add_cyl(f"{name}_Upper",  (cx, cy, z_base + 2.80), (cx, cy, z_base + 6.45), 1.38, 0.88, mat_kiln, col, 16)
    cp.add_cyl(f"{name}_Chim",   (cx, cy, z_base + 6.40), (cx, cy, z_base + 9.25), 0.72, 0.62, mat_kiln, col, 14)
    for bz in (2.85, 4.45):
        cp.add_cyl(f"{name}_Band_{bz:.1f}", (cx, cy, z_base + bz), (cx, cy, z_base + bz + 0.16), 1.46 if bz < 3.5 else 1.24, 1.44 if bz < 3.5 else 1.22, mat_bark, col, 16)
    for vi in range(7):
        ang = math.pi * (vi + 0.5) / 7.0
        oy = 0.68 * math.cos(ang)
        oz = 0.55 + 0.72 * math.sin(ang)
        cp.add_box(f"{name}_Arch_{vi}", (cx - 1.58, cy + oy, z_base + oz), (0.42, 0.24, 0.24),
                   (math.degrees(ang - math.pi * 0.5), 0, 0), mat_stone, col, bevel=0.025)
    cp.add_box(f"{name}_HearthCoal", (cx - 1.42, cy, z_base + 0.62), (0.45, 0.92, 0.98), (0, 0, 0), mat_molt, col, bevel=0.03)
    cp.add_safe_point_light(f"{name}_FireKey", (cx - 2.25, cy, z_base + 0.95), 780.0, (1.0, 0.40, 0.05), 0.58, col)

    cp.add_box(f"{name}_ScaffDeck", (cx - 0.15, cy - 1.65, z_base + 2.65), (3.4, 0.92, 0.10), (0, 0, 0), mat_wood, col, bevel=0.01)
    for sx in (-1.65, 1.45):
        cp.add_cyl(f"{name}_ScPost_{sx:+.1f}", (cx + sx, cy - 1.95, z_base), (cx + sx, cy - 1.95, z_base + 3.55), 0.085, 0.08, mat_bark, col, 6)
    cp.add_cyl(f"{name}_ScRail", (cx - 1.65, cy - 1.95, z_base + 3.45), (cx + 1.45, cy - 1.95, z_base + 3.45), 0.055, 0.055, mat_bark, col, 6)
    for lo in (-0.22, 0.22):
        cp.add_cyl(f"{name}_LadR_{lo:+.2f}", (cx - 1.25, cy - 2.55 + lo, z_base), (cx - 0.85, cy - 1.95 + lo, z_base + 2.95), 0.04, 0.038, mat_bark, col, 5)
    for ri in range(7):
        t = (ri + 0.5) / 7.0
        cp.add_cyl(f"{name}_LadSt_{ri}", (cx - 1.25 + 0.40 * t, cy - 2.75 + 0.60 * t, z_base + 2.95 * t),
                   (cx - 1.25 + 0.40 * t, cy - 2.35 + 0.60 * t, z_base + 2.95 * t), 0.025, 0.025, mat_bark, col, 5)


def build_crucible_hoist(name, loc, yaw_deg, mat_bark, mat_stone, mat_molt, mat_bronze, col):
    """Heavy timber A-frame pouring crane suspending a glowing molten-bronze crucible over a floor mold basin!"""
    cx, cy, cz = loc
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z)

    cp.add_box(f"{name}_Sill", to_w(0.0, 0.0, 0.12), (2.8, 0.30, 0.24), (0, 0, yaw_deg), mat_bark, col, bevel=0.02)
    cp.add_box(f"{name}_Post", to_w(-0.95, 0.0, 1.65), (0.24, 0.24, 3.2), (0, 0, yaw_deg), mat_bark, col, bevel=0.015)
    cp.add_cyl(f"{name}_Arm",  to_w(-1.15, 0.0, 2.75), to_w(1.55, 0.0, 3.45), 0.12, 0.10, mat_bark, col, 8)
    cp.add_cyl(f"{name}_Diag", to_w(-0.90, 0.0, 1.45), to_w(0.65, 0.0, 3.20), 0.09, 0.08, mat_bark, col, 6)
    cp.add_cyl(f"{name}_Chain", to_w(1.25, 0.0, 3.38), to_w(1.25, 0.0, 1.85), 0.025, 0.025, mat_bronze, col, 6)
    cp.add_cyl(f"{name}_Cruc", to_w(1.25, 0.0, 1.42), to_w(1.25, 0.0, 1.95), 0.26, 0.34, mat_stone, col, 14)
    cp.add_cyl(f"{name}_CrucGlow", to_w(1.25, 0.0, 1.92), to_w(1.25, 0.0, 1.98), 0.26, 0.26, mat_molt, col, 12)
    cp.add_cyl(f"{name}_PourStream", to_w(1.42, 0.0, 1.82), to_w(1.52, 0.0, 0.62), 0.042, 0.032, mat_molt, col, 8)
    cp.add_cyl(f"{name}_MoldBasin", to_w(1.52, 0.0, 0.0), to_w(1.52, 0.0, 0.72), 0.52, 0.56, mat_stone, col, 16)
    cp.add_cyl(f"{name}_PoolGlow", to_w(1.52, 0.0, 0.66), to_w(1.52, 0.0, 0.74), 0.42, 0.42, mat_molt, col, 14)
    cp.add_safe_point_light(f"{name}_PourLight", to_w(1.52, 0.0, 1.25), 520.0, (1.0, 0.42, 0.05), 0.45, col)


def build_z09_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10915)

    cp.setup_overcast_hdri_world(scene, strength=1.15, rot_deg=52.0, sun_elev=36.0, sun_azim=-34.0,
                                 sun_energy=1.55, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.30,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=28.0, mist_depth=145.0,
                           mist_color=(0.56, 0.61, 0.60), mist_strength=0.60, exposure=0.04)

    c_hal = cp.make_col("Z09_HundredPaceSmeltingHall")
    c_frn = cp.make_col("Z09_SixBlastFurnaces")
    c_cst = cp.make_col("Z09_CastingYard_Hoists_Pits")
    c_env = cp.make_col("Z09_Cliff_Village_Hills")
    c_cam = cp.make_col("Z09_Camera")

    mat_mud    = cp.make_box_pbr_mat("Z09_FoundryYardMud", "stony_dirt_path", scale=0.40, sat=0.68, val=0.46, rough_bias=0.04, bump_str=0.80, wet_puddle=0.14, moss_tint=0.20, ao_strength=0.68)
    mat_stone  = cp.make_box_pbr_mat("Z09_PodiumStone",    "mossy_stone_wall", scale=0.42, sat=0.44, val=0.66, rough_bias=0.04, bump_str=0.78, moss_tint=0.42, ao_strength=0.66, disp_scale=0.028)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z09_RearCliffEarth", "clay_plaster", "sandstone_cracks", scale=0.38, sat=0.76, val=0.62, ground_z=1.0, disp_scale=0.045)
    mat_kiln   = cp.make_hero_rammed_earth_mat("Z09_FurnaceClay", "clay_plaster", "red_mud_stones", scale=0.65, sat=0.72, val=0.50, ground_z=1.0, disp_scale=0.025)
    mat_bark   = cp.make_box_pbr_mat("Z09_HallTimber",     "bark_brown_02", scale=0.52, sat=0.44, val=0.28, rough_bias=0.08, bump_str=0.74, ao_strength=0.68)
    mat_wood   = cp.make_box_pbr_mat("Z09_ScaffPlanks",    "weathered_planks", scale=0.58, sat=0.46, val=0.34, rough_bias=0.06, bump_str=0.66, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z09_GiantThatch",    "reed_roof_04", scale=0.54, sat=0.70, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_mold   = cp.make_box_pbr_mat("Z09_ClayCrucible",   "clay_plaster", scale=1.35, sat=0.72, val=0.52, rough_bias=0.10, bump_str=0.58, ao_strength=0.62)
    mat_mtn    = cp.make_box_pbr_mat("Z09_ForestMtn",      "mud_forest", scale=0.14, sat=0.52, val=0.46, rough_bias=0.14, bump_str=0.65, moss_tint=0.68, ao_strength=0.45)
    mat_ingot  = cp.make_box_pbr_mat("Z09_CopperIngot",    "rust_coarse_01", scale=1.55, sat=0.78, val=0.38, hue=0.49, metallic=0.82, rough_bias=-0.12, bump_str=0.48, moss_tint=0.22, ao_strength=0.65)
    mat_bronze = cp.make_sculpted_bronze_mat("Z09_SculptedBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z09")

    mat_molt = bpy.data.materials.new("Z09_MoltenBronze")
    mat_molt.use_nodes = True
    ntm = mat_molt.node_tree; ntm.nodes.clear()
    om = ntm.nodes.new("ShaderNodeOutputMaterial")
    bs_m = ntm.nodes.new("ShaderNodeBsdfPrincipled")
    bs_m.inputs["Base Color"].default_value = (0.06, 0.02, 0.01, 1.0)
    geo_m = ntm.nodes.new("ShaderNodeNewGeometry")
    ns_m = ntm.nodes.new("ShaderNodeTexNoise"); ns_m.inputs["Scale"].default_value = 4.2; ns_m.inputs["Detail"].default_value = 6.0
    rmp = ntm.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.25; rmp.color_ramp.elements[0].color = (0.85, 0.22, 0.01, 1.0)
    rmp.color_ramp.elements[1].position = 0.72; rmp.color_ramp.elements[1].color = (1.0, 0.62, 0.08, 1.0)
    ntm.links.new(geo_m.outputs["Position"], ns_m.inputs["Vector"])
    ntm.links.new(ns_m.outputs["Fac"], rmp.inputs["Fac"])
    ntm.links.new(rmp.outputs["Color"], bs_m.inputs["Emission Color"])
    bs_m.inputs["Emission Strength"].default_value = 6.5
    ntm.links.new(bs_m.outputs["BSDF"], om.inputs["Surface"])

    cc0 = cp.CC0Library()

    cp.add_box("FoundryYardGround", (0.0, 18.0, -0.35), (68.0, 78.0, 0.70), (0, 0, 0), mat_mud, c_cst, bevel=0.0)
    cp.add_box("FurnacePodiumDeck", (6.5, 17.0, 0.55), (12.0, 42.0, 1.15), (0, 0, 0), mat_mud, c_hal, bevel=0.04)
    cp.build_cyclopean_wall("PodiumFront_1", (0.5, -4.0), (0.5,  5.5), -0.1, 1.25, 0.85, mat_stone, c_hal, rng, course_h=0.32, block_w=0.72)
    cp.build_cyclopean_wall("PodiumFront_2", (0.5,  8.5), (0.5, 21.5), -0.1, 1.25, 0.85, mat_stone, c_hal, rng, course_h=0.32, block_w=0.72)
    cp.build_cyclopean_wall("PodiumFront_3", (0.5, 24.5), (0.5, 38.0), -0.1, 1.25, 0.85, mat_stone, c_hal, rng, course_h=0.32, block_w=0.72)
    cp.build_cyclopean_wall("PodiumEnd_S",   (0.5, -4.0), (12.5, -4.0), -0.1, 1.25, 0.85, mat_stone, c_hal, rng, course_h=0.32, block_w=0.72)
    for st_y in (7.0, 23.0):
        for st in range(5):
            cp.add_box(f"PodStep_{st_y:.0f}_{st}", (-0.85 + st * 0.34, st_y, 0.12 + st * 0.22), (0.38, 2.8, 0.24), (0, 0, 0), mat_stone, c_hal, bevel=0.025)
    for st in range(5):
        cp.add_box(f"PodStepS_{st}", (6.5, -5.4 + st * 0.34, 0.12 + st * 0.22), (2.8, 0.38, 0.24), (0, 0, 0), mat_stone, c_hal, bevel=0.025)

    cp.build_rammed_earth_wall("RearCliffWall", (13.4, -10.0), (13.4, 48.0), 0.8, 6.2, 3.6, mat_earth, None, c_env, rng, thatch_cap=False, erode_top=0.24)
    cp.add_box("RearCliffGrassCap", (16.2, 19.0, 6.95), (7.5, 62.0, 0.85), (0, 0, 0), mat_mtn, c_env, bevel=0.14)

    cp.build_zhou_timber_shed("Z09_HundredPaceHall", (6.2, 17.0, 1.12), 40.5, 9.6, 5.45, 5.45, 90.0,
                              mat_bark, mat_thatch, mat_stone, c_hal, n_cols_x=8, gable=True, ridge_h=2.85)
    for fi in range(6):
        fy = 0.0 + fi * 6.4
        build_blast_furnace(f"BlastFurn_{fi}", 7.4, fy, 1.12, mat_kiln, mat_stone, mat_bark, mat_wood, mat_char, mat_molt, c_frn, rng)
        cp.build_hero_bronze_brazier(f"FurnBraz_{fi}", (3.1, fy - 1.4, 1.12), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_frn, rng, lit=(fi % 2 == 0), smoke=False)
        cp.build_hero_smoke_plume(f"ChimSmoke_{fi}", (7.4, fy, 10.30), (6.2 + fi * 0.25, fy + 1.4, 17.5), 0.58, 2.25, c_frn, dark=0.20, density=0.38)

    build_crucible_hoist("PourHoist_1", (-5.2,  8.5, 0.0), -18.0, mat_bark, mat_stone, mat_molt, mat_bronze, c_cst)
    build_crucible_hoist("PourHoist_2", (-4.8, 17.5, 0.0), -12.0, mat_bark, mat_stone, mat_molt, mat_bronze, c_cst)

    for pi, (px, py) in enumerate([(-2.8, 3.2), (-0.8, 2.2)]):
        cp.add_box(f"CastPitCurb_{pi}", (px, py, 0.14), (2.2, 1.85, 0.30), (0, 0, 8), mat_stone, c_cst, bevel=0.03)
        cp.add_cyl(f"CastPitMold_{pi}", (px, py, 0.0), (px, py, 1.15), 0.46, 0.34, mat_mold, c_cst, 14)

    cp.build_stone_water_trough("QuenchTrough_FG", ( 0.65, -0.45, 0.0), 1.45, 0.85, 0.54, 12, mat_stone, mat_mud, c_cst)
    cp.build_stone_water_trough("QuenchTrough_M",  (-1.85,  8.25, 0.0), 1.35, 0.78, 0.50,  8, mat_stone, mat_mud, c_cst)
    cp.build_hero_bronze_brazier("FG_CastDing", (-6.2, 3.4, 0.0), 0.98, mat_bronze, mat_char, mat_flame, mat_smoke, c_cst, rng, lit=False, smoke=False)
    for ii in range(8):
        cp.add_box(f"FG_Ingot_{ii}", (1.85 + (ii % 4) * 0.28, -2.65 + (ii // 4) * 0.24, 0.08), (0.24, 0.16, 0.12), (0, 0, 12), mat_ingot, c_cst, bevel=0.02)
    for bi, (bx, by) in enumerate([(4.2, -2.6), (-3.8, 12.2)]):
        cc0.spawn("barrel", f"FoundryBarrel_{bi}", (bx, by, 1.12 if bx > 0.5 else 0.0), scale=1.05, rot_deg=(0, 0, 22), col=c_cst)
    for ji, (jx, jy, jz) in enumerate([(2.4, -1.6, 0.0), (2.9, -1.3, 0.0), (1.8, 3.2, 1.12), (2.2, 3.6, 1.12)]):
        cc0.spawn("vase", f"CrucPot_{ji}", (jx, jy, jz), scale=1.55, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_cst, mat_override=mat_mold)

    for vi, (vx, vy) in enumerate([(-13.5, 34.0), (-8.5, 42.0)]):
        cp.add_box(f"DistHutPad_{vi}", (vx, vy, 0.20), (6.4, 5.6, 0.45), (0, 0, 12), mat_stone, c_env, bevel=0.04)
        cp.add_box(f"DistHutW_{vi}", (vx, vy, 1.75), (5.2, 4.4, 2.7), (0, 0, 12), mat_earth, c_env, bevel=0.05)
        cp.build_thick_thatch_roof(f"DistHutR_{vi}", (vx, vy, 0.40), 5.6, 4.8, 2.65, 2.65, 12.0, mat_thatch, mat_bark, c_env, gable=True, ridge_h=1.45, eave_overhang=0.55)
    cp.build_layered_mist_mountains("Z09_ValleyMtns", (-65.0, 55.0), (48.0, 135.0), -1.0,
                                    lambda x, y: 11.5 + 6.5 * math.sin(x * 0.045) + 5.2 * math.cos(y * 0.05),
                                    mat_mtn, cc0, c_env, rng, n_trees=22)
    for i, (k, loc, sc) in enumerate([("tree1", (16.5, 2.5, 7.2), 2.1), ("tree2", (-14.5, 26.0, 0.0), 2.3), ("tree1", (16.0, 32.0, 7.2), 2.2)]):
        cc0.spawn(k, f"Z09_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_env)

    cam_d = bpy.data.cameras.new("Z09_HeroCam")
    cam_d.lens = 24.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 360.0
    cam_o = bpy.data.objects.new("Z09_HeroCam", cam_d)
    cam_o.location = (-6.2, -14.8, 4.95)
    direction = Vector((3.8, 8.8, 3.75)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z09_百步熔铜连炉大棚.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z09_百步熔铜连炉大棚.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z09 v15 True Photogrammetry Cinema Hundred-Pace Smelting Hall rendered: {out_jpg}")


if __name__ == "__main__":
    build_z09_photoreal()
