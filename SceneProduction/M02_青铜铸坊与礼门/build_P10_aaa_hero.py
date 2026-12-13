# -*- coding: utf-8 -*-
"""
P10 三重礼门穿堂门道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图震撼中轴对称三重礼门内穿堂与巨石悬闸机关：
- 湿滑反光青石板穿堂地坪，左右耸立高大【粗凿块石门墩巨柱】与厚重暗木交叉斜撑梁架（绿锈青铜包铁箍饰）；
- 视觉核心焦点：中央门道上方以双条粗铁链悬吊于重木横梁之下的【万斤粗凿巨石落闸门】（千斤断龙石！），
  两侧副门上方对称安装【大型重木滑轮绞盘与铁链牵引机构】；
- 三重门洞皆见厚重铆钉重木大门敞开，透过中央敞门清晰映出阳光朗照的王城内庭城墙、门洞与肃立甲士！
- 门墩与侧壁列置 6 支跃动橙焰的铁架壁炬与高脚火盆，冷暖交辉映照湿石地坪！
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


def build_pulley_drum(name, loc, radius, width, mat_wood, mat_iron, col):
    """Heavy overhead wooden chain hoisting pulley drum mounted on timber brackets."""
    lx, ly, lz = loc
    cp.add_cyl(f"{name}_Drum", (lx - width * 0.5, ly, lz), (lx + width * 0.5, ly, lz), radius * 0.72, radius * 0.72, mat_wood, col, 14)
    for sx in (-width * 0.45, width * 0.45):
        cp.add_cyl(f"{name}_Flange_{sx:+.2f}", (lx + sx - 0.05, ly, lz), (lx + sx + 0.05, ly, lz), radius, radius, mat_wood, col, 14)
    cp.add_cyl(f"{name}_Axle", (lx - width * 0.8, ly, lz), (lx + width * 0.8, ly, lz), 0.09, 0.09, mat_iron, col, 10)


def build_wall_torch(name, loc, side, mat_iron, mat_flame, col):
    """Iron wall sconce torch casting warm firelight on mossy cyclopean stone piers."""
    lx, ly, lz = loc
    cp.add_box(f"{name}_Brk", (lx, ly, lz), (0.08, 0.16, 0.36), (0, 0, 0), mat_iron, col, bevel=0.01)
    cp.add_cyl(f"{name}_Arm", (lx, ly, lz - 0.05), (lx - side * 0.32, ly, lz + 0.25), 0.025, 0.022, mat_iron, col, 6)
    cp.add_cyl(f"{name}_Cup", (lx - side * 0.32, ly, lz + 0.22), (lx - side * 0.32, ly, lz + 0.40), 0.05, 0.11, mat_iron, col, 8)
    cp.add_cyl(f"{name}_Flm", (lx - side * 0.32, ly, lz + 0.38), (lx - side * 0.32, ly, lz + 0.78), 0.08, 0.01, mat_flame, col, 7)
    cp.add_safe_point_light(f"{name}_L", (lx - side * 0.42, ly, lz + 0.55), 115.0, (1.0, 0.46, 0.10), 0.22, col)


def build_p10_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11001)

    cp.setup_overcast_hdri_world(scene, strength=1.55, rot_deg=135.0, sun_elev=42.0, sun_azim=140.0, sun_energy=1.85)
    cp.setup_cinema_render(scene, samples=128, mist_start=20.0, mist_depth=95.0,
                           mist_color=(0.76, 0.80, 0.81), mist_strength=0.35, exposure=0.14)

    c_hal = cp.make_col("P10_GatePassage_Piers")
    c_mch = cp.make_col("P10_Portcullis_Winches")
    c_prp = cp.make_col("P10_Torches_Doors")
    c_out = cp.make_col("P10_SunlitInnerCourt")
    c_cam = cp.make_col("P10_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("P10_WetFlagstone", "monastery_stone_floor", scale=0.46, sat=0.44, val=0.66, rough_bias=-0.16, bump_str=0.48, wet_puddle=0.72, moss_tint=0.22)
    mat_stone  = cp.make_box_pbr_mat("P10_PierStone",    "mossy_stone_wall", scale=0.42, sat=0.44, val=0.78, rough_bias=0.04, bump_str=0.62, moss_tint=0.28)
    mat_slab   = cp.make_box_pbr_mat("P10_PortcullisSt", "lichen_rock", scale=0.36, sat=0.26, val=0.72, rough_bias=0.08, bump_str=0.68, moss_tint=0.18)
    mat_earth  = cp.make_box_pbr_mat("P10_WallEarth",    "sandstone_cracks", scale=0.32, sat=0.72, val=0.68, rough_bias=0.12, bump_str=0.58)
    mat_wood   = cp.make_box_pbr_mat("P10_HeavyTimber",  "rough_wood", scale=0.52, sat=0.44, val=0.30, rough_bias=0.06, bump_str=0.50)
    mat_bronze = cp.make_box_pbr_mat("P10_BracketBronze","green_metal_rust", scale=0.78, sat=0.70, val=0.44, metallic=0.76, rough_bias=-0.16, bump_str=0.36)
    mat_iron   = cp.make_box_pbr_mat("P10_ChainIron",    "rust_coarse_01", scale=1.00, sat=0.24, val=0.22, metallic=0.86, rough_bias=-0.15, bump_str=0.28)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P10")

    # 1. Wet Flagstone Passageway Floor + Monumental Cyclopean Stone Gate Piers & Outer Side Walls!
    cp.add_box("PassageFloor", (0.0, 8.0, -0.30), (36.0, 56.0, 0.60), (0, 0, 0), mat_flag, c_hal, bevel=0.0)
    # 2 Central Monumental Cyclopean Stone Gate Piers (X = ±2.45, Y = 1.5..6.8) framing the 3 passage lanes!
    for side in (-1, 1):
        cp.add_box(f"CenterPierCore_{side}", (side * 2.55, 4.2, 3.6), (1.65, 5.4, 7.2), (0, 0, 0), mat_stone, c_hal, bevel=0.06)
        cp.build_cyclopean_wall(f"CenterPierFace_{side}", (side * 1.72, 1.5) if side > 0 else (-3.38, 1.5),
                                (side * 3.38, 1.5) if side > 0 else (-1.72, 1.5), 0.0, 7.2, 0.55, mat_stone, c_hal, rng, course_h=0.38, block_w=0.62)
        # Outer passage stone-and-earth side walls (X = ±6.4) + foreground stone jambs framing camera!
        cp.build_cyclopean_wall(f"OuterBase_{side}", (side * 6.4, -6.0), (side * 6.4, 8.5), 0.0, 1.45, 0.95, mat_stone, c_hal, rng, course_h=0.34, block_w=0.68)
        cp.build_rammed_earth_wall(f"OuterEarth_{side}", (side * 6.5, -6.0), (side * 6.5, 8.5), 1.40, 5.8, 1.05, mat_earth, None, c_hal, rng, thatch_cap=False, erode_top=0.02)
        cp.build_cyclopean_wall(f"FG_FramePier_{side}", (side * 5.2, -3.5), (side * 5.2, -0.5), 0.0, 6.8, 1.45, mat_stone, c_hal, rng, course_h=0.38, block_w=0.68)

    # Overhead Heavy Timber Ceiling Truss & Slatted Roof Leaving a Narrow Central Skylight Slit!
    for by in (-2.5, 0.2, 2.2, 4.4, 6.6):
        cp.add_box(f"RoofBeamX_{by:+.1f}", (0.0, by, 6.15), (13.6, 0.38, 0.42), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
    for bx in (-5.6, -2.55, 2.55, 5.6):
        cp.add_box(f"RoofBeamY_{bx:+.1f}", (bx, 1.5, 5.75), (0.40, 15.2, 0.42), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
        # Patinated bronze structural strap plates clamping beams!
        for by in (0.2, 2.2, 4.4):
            cp.add_box(f"BrzClamp_{bx:+.1f}_{by:.1f}", (bx, by, 5.95), (0.50, 0.46, 0.56), (0, 0, 0), mat_bronze, c_mch, bevel=0.02)
    # Sloped dark timber ceiling wings over left & right passage lanes (solid shade inside!)
    cp.add_box("CeilRoof_L", (-4.8, 1.5, 6.85), (5.8, 16.0, 0.40), (0,  18, 0), mat_wood, c_hal, bevel=0.02)
    cp.add_box("CeilRoof_R", ( 4.8, 1.5, 6.85), (5.8, 16.0, 0.40), (0, -18, 0), mat_wood, c_hal, bevel=0.02)
    cp.add_box("CeilRoof_Rear", (0.0, -5.5, 4.5), (14.0, 0.8, 9.0), (0, 0, 0), mat_earth, c_hal, bevel=0.0)

    # 2. HERO CENTERPIECE: Colossal Rough-Hewn Stone Portcullis Drop-Gate Suspended Over Center Portal by Iron Chains + Twin Overhead Pulley Winches!
    slab = cp.add_box("Hero_StonePortcullis", (0.0, 2.45, 4.18), (3.55, 0.65, 2.55), (0, 0, 0), mat_slab, c_mch, bevel=0.06)
    cp.apply_weathering(slab, strength=0.075, subdiv=2, tex_name="P10_SlabD", ttype='VORONOI', scale=0.65)
    # Heavy patinated bronze hanging brackets & forged iron lifting chains connecting portcullis to overhead beam!
    for sx in (-1.05, 1.05):
        cp.add_box(f"PortBrk_{sx:+.2f}", (sx, 2.12, 5.15), (0.32, 0.14, 0.68), (0, 0, 0), mat_bronze, c_mch, bevel=0.015)
        cp.add_cyl(f"LiftChain_{sx:+.2f}", (sx, 2.15, 5.45), (sx, 2.15, 6.35), 0.045, 0.045, mat_iron, c_mch, 8)
        cp.add_box(f"BeamHook_{sx:+.2f}", (sx, 2.15, 6.20), (0.38, 0.46, 0.48), (0, 0, 0), mat_bronze, c_mch, bevel=0.015)
    # Twin Overhead Wooden Hoisting Pulley Drums & Diagonal Chains in Left & Right Side Lanes!
    for side in (-1, 1):
        build_pulley_drum(f"HoistPulley_{side}", (side * 4.25, 2.6, 4.85), 0.58, 0.85, mat_wood, mat_iron, c_mch)
        cp.add_cyl(f"WinchChain_{side}", (side * 4.25, 2.6, 4.45), (side * 5.85, 1.8, 1.25), 0.032, 0.032, mat_iron, c_mch, 7)
        cp.add_box(f"WinchPost_{side}",  (side * 5.85, 1.8, 2.2), (0.32, 0.32, 4.4), (0, 0, 0), mat_wood, c_mch, bevel=0.02)

    # 3. Open Studded Timber Gate Leaves in All 3 Portals + Blazing Wall Torches & Tripod Standing Braziers!
    for cx in (-4.4, 0.0, 4.4):
        w_p = 1.65 if cx == 0.0 else 1.25
        for side in (-1, 1):
            cp.add_box(f"GateLeaf_{cx:+.1f}_{side}", (cx + side * (w_p - 0.12), 5.6, 1.65), (0.16, 1.85, 3.25), (0, 0, 0), mat_wood, c_prp, bevel=0.015)

    for side in (-1, 1):
        # Foreground flanking wall torches + pier torches + standing iron tripod braziers!
        build_wall_torch(f"WallTorchFG_{side}", (side * 4.45, -2.0, 2.65), side, mat_iron, mat_flame, c_prp)
        build_wall_torch(f"WallTorchMid_{side}",(side * 6.25,  4.2, 2.15), side, mat_iron, mat_flame, c_prp)
        build_wall_torch(f"PierTorch_{side}",   (side * 2.55,  1.2, 2.55), side, mat_iron, mat_flame, c_prp)
        # Standing tripod fire brazier at foot of each central stone pier
        cp.add_cyl(f"TripodStem_{side}", (side * 2.45, 0.75, 0.0), (side * 2.45, 0.75, 1.35), 0.18, 0.06, mat_iron, c_prp, 8)
        cp.add_cyl(f"TripodBowl_{side}", (side * 2.45, 0.75, 1.32), (side * 2.45, 0.75, 1.55), 0.14, 0.34, mat_iron, c_prp, 12)
        cp.add_cyl(f"TripodFlm_{side}",  (side * 2.45, 0.75, 1.52), (side * 2.45, 0.75, 2.02), 0.16, 0.02, mat_flame, c_prp, 7)
        cp.add_safe_point_light(f"TripodGlow_{side}", (side * 2.35, 0.55, 1.85), 140.0, (1.0, 0.44, 0.08), 0.25, c_prp)

    # 4. Sunlit Outer Courtyard Citadel Wall & Second Distant Portal Framed Through the Center Gate!
    cp.add_box("SunlitOuterCourt", (0.0, 20.0, -0.28), (44.0, 24.0, 0.58), (0, 0, 0), mat_earth, c_out, bevel=0.0)
    # Distant sunlit inner citadel wall with centered open doorway & battlements!
    cp.build_rammed_earth_wall("FarGateW_L", (-14.0, 22.0), (-1.8, 22.0), 0.0, 5.2, 1.6, mat_earth, None, c_out, rng, thatch_cap=False, erode_top=0.03)
    cp.build_rammed_earth_wall("FarGateW_R", (  1.8, 22.0), (14.0, 22.0), 0.0, 5.2, 1.6, mat_earth, None, c_out, rng, thatch_cap=False, erode_top=0.03)
    cp.add_box("FarGateHeader", (0.0, 22.0, 4.35), (4.2, 1.6, 1.75), (0, 0, 0), mat_earth, c_out, bevel=0.03)
    # Silhouetted guards outside the sunlit portal
    for gx in (-1.2, 1.2, -3.8, 3.8):
        cp.add_cyl(f"OutGuard_{gx:+.1f}", (gx, 12.5, 0.0), (gx, 12.5, 1.75), 0.18, 0.14, mat_iron, c_out, 7)

    # 20.5mm Dramatic Interior Axial Passageway Camera
    cam_d = bpy.data.cameras.new("P10_HeroCam")
    cam_d.lens = 20.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 220.0
    cam_o = bpy.data.objects.new("P10_HeroCam", cam_d)
    cam_o.location = (0.0, -4.65, 2.05)
    direction = Vector((0.0, 8.0, 2.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P10_三重礼门穿堂门道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P10_三重礼门穿堂门道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P10 v1 Cinema Triple Gate Passageway & Stone Portcullis rendered: {out_jpg}")


if __name__ == "__main__":
    build_p10_scene()
