# -*- coding: utf-8 -*-
"""
Z26 礼门内庭庭燎大广场 · v1 电影级 3A 写实 1:1 精雕版（第03大章《王城合鸣》月夜庭燎版！）
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图深蓝月夜 + 炽烈庭燎青铜巨鼎 + 水渠映火大广场：
- 深蓝黑月夜冷天光 + 左右前景深暗重木回廊挑檐框景；
- 广场中轴湿润古老青石板大坪，左右两侧开凿【深邃青石砌明渠水道】（清水倒映炽热橙红庭燎火光！带石板小桥）；
- 广场阵列 10 座宏伟【浮雕绿锈青铜巨鼎庭燎】（柴堆熊熊燃烧高挑橙黄烈焰 + 强烈暖光映照湿石坪与水渠 + 袅袅升烟）；
- 广场正北：收分夯土与块石高台 + 宽阔中央大石阶 + 巍峨【重檐王城内殿】（殿门暖光透出 + 双鼎 + 旌旗）与角落望楼；
- 广场右侧：庄严茅草/灰瓦东侧长廊 + 廊下垂挂旌旗与肃立周代甲士/司礼官剪影！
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


def setup_deep_night_world(scene):
    """Deep indigo-black royal ceremony night sky with crisp cool silver moonlight key."""
    world = scene.world or bpy.data.worlds.new("Z26_NightWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.26

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.6
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Generated"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.010, 0.022, 0.042, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (0.065, 0.115, 0.185, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z26_MoonKey", type='SUN')
    sd.energy = 1.25
    sd.color = (0.55, 0.74, 1.0)
    sd.angle = math.radians(10.0)
    so = bpy.data.objects.new("Z26_MoonKey", sd)
    so.rotation_euler = (math.radians(52.0), 0.0, math.radians(142.0))
    bpy.context.scene.collection.objects.link(so)


def build_blazing_tingliao_ding(name, loc, scale, mat_bronze, mat_char, mat_flame, mat_smoke, col, rng):
    """Ceremonial Zhou Tingliao giant bronze Ding blazing tall roaring woodfire for nighttime royal assembly!"""
    cp.build_hero_bronze_brazier(name, loc, scale, mat_bronze, mat_char, mat_flame, mat_smoke, col, rng, lit=True, smoke=True)
    bx, by, bz = loc
    s = scale
    # Add taller layered golden-orange ceremonial fire tongues & bright fiery point light reflecting off wet plaza & canals!
    for k in range(6):
        ang = k * 1.05 + rng.uniform(-0.2, 0.2)
        rr = rng.uniform(0.02, 0.16) * s
        fh = rng.uniform(0.45, 0.92) * s
        fw = rng.uniform(0.06, 0.11) * s
        bm = bmesh.new()
        v0 = bm.verts.new((-fw, 0, 0))
        v1 = bm.verts.new(( fw, 0, 0))
        v2 = bm.verts.new(( fw * 0.55, 0.02 * s, fh * 0.55))
        v3 = bm.verts.new((-fw * 0.55, -0.02 * s, fh * 0.55))
        v4 = bm.verts.new((rng.uniform(-0.08, 0.08) * s, rng.uniform(-0.05, 0.05) * s, fh))
        bm.faces.new((v0, v1, v2, v3))
        bm.faces.new((v3, v2, v4))
        mf = bpy.data.meshes.new(f"{name}_TallFl_{k}")
        bm.to_mesh(mf)
        bm.free()
        of = bpy.data.objects.new(f"{name}_TallFl_{k}", mf)
        of.location = (bx + math.cos(ang) * rr, by + math.sin(ang) * rr, bz + 0.84 * s)
        of.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        of.data.materials.append(mat_flame)
        of.visible_shadow = False
        of.visible_glossy = False
        of.visible_transmission = False
        of.visible_volume_scatter = False
        col.objects.link(of)
    cp.add_safe_point_light(f"{name}_RoarGlow", (bx, by, bz + 1.55 * s), 290.0 * s * s, (1.0, 0.44, 0.08), 0.35 * s, col)


def build_royal_inner_hall(name, loc, width, depth, h_col, mat_wood, mat_tile, mat_stone, mat_bronze, col):
    """Solemn double-tier Zhou Royal Inner Hall perched above the grand staircase with warm sanctuary glow."""
    lx, ly, lz = loc
    cp.add_box(f"{name}_Base", (lx, ly, lz + 0.65), (width + 2.4, depth + 2.4, 1.30), (0, 0, 0), mat_stone, col, bevel=0.05)
    hz = lz + 1.30
    cp.add_box(f"{name}_Core", (lx, ly + 0.8, hz + h_col * 0.5), (width * 0.84, depth * 0.70, h_col), (0, 0, 0), mat_wood, col, bevel=0.02)
    for i in range(6):
        ox = -width * 0.44 + width * 0.88 * (i / 5.0)
        cp.add_box(f"{name}_Col_{i}", (lx + ox, ly - depth * 0.42, hz + h_col * 0.5), (0.38, 0.38, h_col), (0, 0, 0), mat_wood, col, bevel=0.02)
    # Warm inviting ceremonial glow inside hall portal
    cp.add_safe_point_light(f"{name}_SanctGlow", (lx, ly - depth * 0.25, hz + 2.2), 420.0, (1.0, 0.48, 0.12), 1.2, col)
    # Double-tier hipped dark grey-slate roof
    for ti, (rw, rd, rh, rz_off) in enumerate([
        (width + 3.0, depth + 3.0, 1.9, hz + h_col),
        (width * 0.76, depth * 0.68, 2.4, hz + h_col + 2.2),
    ]):
        if ti == 1:
            cp.add_box(f"{name}_Cler", (lx, ly, hz + h_col + 1.6), (width * 0.68, depth * 0.56, 1.4), (0, 0, 0), mat_wood, col, bevel=0.02)
        bm = bmesh.new()
        w2, d2 = rw * 0.5, rd * 0.5
        v0 = bm.verts.new((-w2, -d2, 0))
        v1 = bm.verts.new(( w2, -d2, 0))
        v2 = bm.verts.new(( w2,  d2, 0))
        v3 = bm.verts.new((-w2,  d2, 0))
        v4 = bm.verts.new((-w2 * 0.56, 0, rh))
        v5 = bm.verts.new(( w2 * 0.56, 0, rh))
        bm.faces.new((v0, v1, v5, v4))
        bm.faces.new((v2, v3, v4, v5))
        bm.faces.new((v1, v2, v5))
        bm.faces.new((v3, v0, v4))
        bm.faces.new((v3, v2, v1, v0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mr = bpy.data.meshes.new(f"{name}_Roof_{ti}")
        bm.to_mesh(mr)
        bm.free()
        or_ = bpy.data.objects.new(f"{name}_Roof_{ti}", mr)
        or_.location = (lx, ly, rz_off)
        or_.data.materials.append(mat_tile)
        col.objects.link(or_)


def build_z26_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2601)

    setup_deep_night_world(scene)
    cp.setup_cinema_render(scene, samples=128, mist_start=20.0, mist_depth=95.0,
                           mist_color=(0.04, 0.08, 0.14), mist_strength=0.45, exposure=0.26)

    c_plz = cp.make_col("Z26_Plaza_Canals")
    c_arc = cp.make_col("Z26_RoyalHall_Cloisters")
    c_prp = cp.make_col("Z26_Tingliao_Sentries")
    c_cam = cp.make_col("Z26_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z26_PlazaFlagstone", "monastery_stone_floor", scale=0.42, sat=0.42, val=0.68, rough_bias=-0.04, bump_str=0.50, wet_puddle=0.26, moss_tint=0.22)
    mat_stone  = cp.make_box_pbr_mat("Z26_CanalStone",     "mossy_stone_wall", scale=0.44, sat=0.40, val=0.72, rough_bias=0.02, bump_str=0.58, moss_tint=0.25)
    mat_earth  = cp.make_box_pbr_mat("Z26_TerraceEarth",   "sandstone_cracks", scale=0.30, sat=0.74, val=0.66, rough_bias=0.12, bump_str=0.58)
    mat_wood   = cp.make_box_pbr_mat("Z26_DarkTimber",     "rough_wood", scale=0.54, sat=0.44, val=0.28, rough_bias=0.06, bump_str=0.48)
    mat_thatch = cp.make_box_pbr_mat("Z26_CloisterThatch", "reed_roof_04", scale=0.50, sat=0.62, val=0.68, rough_bias=0.16, bump_str=0.65)
    mat_tile   = cp.make_box_pbr_mat("Z26_NightTile",      "clay_roof_tiles_02", scale=0.44, sat=0.20, val=0.36, rough_bias=-0.04, bump_str=0.45)
    mat_bronze = cp.make_box_pbr_mat("Z26_PatinaBronze",   "green_metal_rust", scale=0.78, sat=0.70, val=0.46, metallic=0.76, rough_bias=-0.18, bump_str=0.38)
    mat_water  = cp.make_clear_shallow_water_mat("Z26_CanalWater", ripple_center=None, ripple_amp=0.08)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z26")

    # 1. Central Raised Wet Flagstone Plaza Island + Twin Sunken Stone Water Canals Reflecting Firelight!
    # Canal bed (Z=-0.65m) & reflective water surface (Z=-0.22m)
    cp.add_box("CanalBed_All", (0.0, 12.0, -0.75), (48.0, 48.0, 0.30), (0, 0, 0), mat_stone, c_plz, bevel=0.0)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=48, y_segments=48, size=1.0)
    bmesh.ops.scale(bm_w, vec=(24.0, 24.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("Z26_CanalWaterPlane")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("Z26_CanalWaterPlane", mw)
    ow.location = (0.0, 10.0, -0.22)
    ow.data.materials.append(mat_water)
    c_plz.objects.link(ow)

    # Central Flagstone Plaza Platform (X in [-7.2, +7.2], Y in [-4.0, 18.5], Z=0.0)
    cp.add_box("CentralPlaza_Deck", (0.0, 7.2, -0.32), (14.4, 22.4, 0.64), (0, 0, 0), mat_flag, c_plz, bevel=0.04)
    # Stone curbing lining left, front, and right water canals!
    cp.build_cyclopean_wall("CanalCurb_L", (-7.2, -4.0), (-7.2, 18.4), -0.60, 0.66, 0.55, mat_stone, c_plz, rng, course_h=0.28, block_w=0.68)
    cp.build_cyclopean_wall("CanalCurb_R", ( 7.2, -4.0), ( 7.2, 18.4), -0.60, 0.66, 0.55, mat_stone, c_plz, rng, course_h=0.28, block_w=0.68)
    cp.build_cyclopean_wall("CanalCurb_F", (-7.2, -4.0), ( 7.2, -4.0), -0.60, 0.66, 0.55, mat_stone, c_plz, rng, course_h=0.28, block_w=0.68)
    # Outer walkways outside the 2.2m-wide water canals (X < -9.4 and X > +9.4) + stone slab footbridges!
    cp.add_box("OuterWalk_Left",  (-13.5, 8.0, -0.32), (8.2, 34.0, 0.64), (0, 0, 0), mat_flag, c_plz, bevel=0.04)
    cp.add_box("OuterWalk_Right", ( 13.5, 8.0, -0.32), (8.2, 34.0, 0.64), (0, 0, 0), mat_flag, c_plz, bevel=0.04)
    cp.add_box("OuterWalk_Front", (  0.0, -8.8, -0.32), (34.0, 5.6, 0.64), (0, 0, 0), mat_flag, c_plz, bevel=0.04)
    # Stone bridges crossing the canals on left & right
    for side in (-1, 1):
        cp.add_box(f"CanalBridge_{side}", (side * 8.3, 1.8, -0.04), (2.4, 2.2, 0.22), (0, 0, 0), mat_stone, c_plz, bevel=0.03)

    # 2. Foreground Left & Right Dark Framing Cloister Eaves & Columns (firmly grounded framing columns!)
    for side in (-1, 1):
        cp.add_box(f"FG_FramePlinth_{side}", (side * 5.8, -5.8, 0.18), (0.68, 0.68, 0.36), (0, 0, 0), mat_stone, c_arc, bevel=0.04)
        cp.add_cyl(f"FG_FrameCol_{side}", (side * 5.8, -5.8, 0.34), (side * 5.8, -5.8, 5.2), 0.28, 0.26, mat_wood, c_arc, 12)
        cp.build_thick_thatch_roof(f"FG_FrameEave_{side}", (side * 8.2, -5.0, 0.0), 6.2, 10.5, 4.75, 6.2,
                                   (90.0 if side < 0 else -90.0), mat_thatch, mat_wood, c_arc, gable=False)
    # West Cloister Wall closing left perimeter cleanly (no open black void on left!)
    cp.build_zhou_timber_shed("WestCloister_Wing", (-12.2, 9.5, 0.0), 22.0, 4.4, 3.6, 4.4, 90.0,
                              mat_wood, mat_thatch, mat_stone, c_arc, n_cols_x=7)
    cp.build_rammed_earth_wall("WestCloister_BackW", (-14.2, -2.0), (-14.2, 20.5), 0.0, 3.6, 0.72, mat_earth, None, c_arc, rng, thatch_cap=False, erode_top=0.02)

    # 3. Rear North Royal Hall Terrace + Grand Stone Staircase + Solemn Double-Tier Royal Hall + Watchtower!
    cp.add_box("NorthTerrace_Deck", (-4.0, 24.5, 1.35), (26.0, 12.0, 2.70), (0, 0, 0), mat_flag, c_arc, bevel=0.04)
    cp.build_cyclopean_wall("NorthTerrBase", (-16.5, 18.5), (8.5, 18.5), 0.0, 0.85, 0.80, mat_stone, c_arc, rng, course_h=0.30, block_w=0.68)
    cp.build_rammed_earth_wall("NorthTerrEarth", (-16.5, 18.6), (8.5, 18.6), 0.82, 1.88, 0.90, mat_earth, None, c_arc, rng, thatch_cap=False, erode_top=0.03)
    # Grand stone staircase ascending to Royal Inner Hall
    for i in range(12):
        cp.add_box(f"HallStair_{i}", (-3.2, 14.5 + i * 0.36, 0.12 + i * 0.22), (5.6, 0.42, 0.24), (0, 0, 0), mat_stone, c_arc, bevel=0.02)
    build_royal_inner_hall("Z26_RoyalInnerHall", (-3.8, 23.8, 2.70), 14.5, 8.2, 4.2, mat_wood, mat_tile, mat_stone, mat_bronze, c_arc)
    # Square rammed-earth corner watchtower beside the hall
    cp.add_box("CornerTower_Earth", (5.8, 21.5, 3.2), (3.8, 3.8, 6.4), (0, 0, 0), mat_earth, c_arc, bevel=0.05)
    cp.build_zhou_timber_shed("CornerTower_Top", (5.8, 21.5, 6.4), 3.6, 3.6, 1.8, 1.8, 0.0, mat_wood, mat_tile, mat_stone, c_arc, n_cols_x=2, gable=True, ridge_h=1.4)

    # Right East Cloister Gallery Wing (Thatched & Grey-Tile Wing lining the right side of the plaza!)
    cp.build_zhou_timber_shed("EastCloister_Wing", (12.2, 9.5, 0.0), 22.0, 4.4, 3.6, 4.4, -90.0,
                              mat_wood, mat_thatch, mat_stone, c_arc, n_cols_x=7)
    cp.build_rammed_earth_wall("EastCloister_BackW", (14.2, -2.0), (14.2, 20.5), 0.0, 3.6, 0.72, mat_earth, None, c_arc, rng, thatch_cap=False, erode_top=0.02)

    # 4. HERO CENTERPIECE: 10 Blazing Monumental Tingliao Bronze Ding Braziers Lining the Night Plaza!
    tingliao_spots = [
        ("Tingliao_FGL1",  (-3.8, -0.5, 0.0), 1.48),
        ("Tingliao_FGR1",  ( 4.0, -0.4, 0.0), 1.48),
        ("Tingliao_MidL2", (-5.6,  5.2, 0.0), 1.28),
        ("Tingliao_MidR2", ( 5.6,  5.2, 0.0), 1.28),
        ("Tingliao_FarL3", (-4.8, 11.2, 0.0), 1.15),
        ("Tingliao_FarR3", ( 5.2, 11.2, 0.0), 1.15),
        ("Tingliao_RearC1",(-1.2, 13.8, 0.0), 1.05),
        ("Tingliao_RearC2",( 2.4, 13.8, 0.0), 1.05),
        ("Tingliao_HallL", (-6.2, 19.6, 2.70), 1.18),
        ("Tingliao_HallR", (-0.8, 19.6, 2.70), 1.18),
    ]
    for tn, tl, ts in tingliao_spots:
        build_blazing_tingliao_ding(tn, tl, ts, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng)

    # Standing Zhou Ceremonial Sentries & Ritual Officials along perimeter galleries!
    mat_robe = cp.make_box_pbr_mat("Z26_CeremonialRobe", "clay_plaster", scale=1.20, sat=0.35, val=0.42, rough_bias=0.14, bump_str=0.22)
    for idx, (gx, gy, gz) in enumerate([
        (-8.8, 7.5, 0.0), (-8.8, 11.5, 0.0), (-7.2, 14.5, 0.0),
        (10.2, 4.5, 0.0), (10.2,  8.5, 0.0), (10.2, 12.5, 0.0), (10.2, 16.5, 0.0),
    ]):
        cp.add_cyl(f"SentryBody_{idx}", (gx, gy, gz), (gx, gy, gz + 1.55), 0.22, 0.16, mat_robe, c_prp, 8)
        cp.add_cyl(f"SentryHead_{idx}", (gx, gy, gz + 1.55), (gx, gy, gz + 1.82), 0.11, 0.09, mat_bronze, c_prp, 8)
        cp.add_cyl(f"SentryHalb_{idx}", (gx + 0.26, gy, gz), (gx + 0.26, gy, gz + 2.45), 0.018, 0.016, mat_wood, c_prp, 6)

    # 21mm Dramatic Low-Angle Ceremonial Plaza Camera
    cam_d = bpy.data.cameras.new("Z26_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z26_HeroCam", cam_d)
    cam_o.location = (0.2, -9.2, 2.35)
    direction = Vector((-0.6, 12.5, 3.25)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z26_礼门内庭庭燎大广场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z26_礼门内庭庭燎大广场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z26 v1 Cinema Nighttime Tingliao Inner Plaza rendered: {out_jpg}")


if __name__ == "__main__":
    build_z26_scene()
