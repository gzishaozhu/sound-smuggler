# -*- coding: utf-8 -*-
"""
Z24 王城三重礼门城阙 · v1 电影级 3A 写实 1:1 精雕版（第03大章《王城合鸣》月夜版！）
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图震撼月夜冷暖双光礼门城阙：
- 阴云月夜冷银天光（深蓝灰阴云夜空 + 冷青银月斜照 + 隐约透云满月）与炽热橙红火把/青铜巨鼎庭燎的极致电影对比；
- 中央巍峨【三重礼门城楼】：收分夯土城墙开三座宏伟重木门洞（青铜柱箍饰板 + 铆钉重木大门半掩透出内庭微光 +
  台顶木栏杆与重木悬山茅草城楼）；
- 左右双翼高耸【收分夯土双阙望楼】（巨石台基 + 狭长箭窗 + 外挑木廊栏杆 + 茅草攒尖四角顶）；
- 前院二级干砌块石/夯土高台与宽阔中央登门大石阶，左右列置 6 座巨型青铜鼎火盆（黑炭橙火与缕缕升烟）+
  4 座高脚铁架火把照亮三门门洞！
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


def setup_moonlit_night_world(scene, moon_elev=32.0, moon_azim=148.0, moon_energy=0.85, bg_strength=0.16):
    """Dramatic cloudy moonlit Zhou night sky (deep indigo-slate clouds + cool silver moonlight key)."""
    world = scene.world or bpy.data.worlds.new("Z24_NightWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Generated"], ns.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30
    cr.color_ramp.elements[0].color = (0.018, 0.032, 0.052, 1.0)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = (0.12, 0.19, 0.26, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Cool silver-blue moonlight directional key
    sd = bpy.data.lights.new("Z24_MoonKey", type='SUN')
    sd.energy = moon_energy
    sd.color = (0.58, 0.76, 1.0)
    sd.angle = math.radians(8.0)
    so = bpy.data.objects.new("Z24_MoonKey", sd)
    so.rotation_euler = (math.radians(90.0 - moon_elev), 0.0, math.radians(moon_azim))
    bpy.context.scene.collection.objects.link(so)


def build_battered_watchtower(name, loc, base_w, h_earth, mat_earth, mat_stone, mat_wood, mat_thatch, col, rng):
    """Iconic Zhou battered rammed-earth flanking watchtower (阙楼) with stone base, slit windows, cantilevered timber gallery & hipped thatch roof."""
    lx, ly, lz = loc
    # Cyclopean stone podium base
    cp.build_cyclopean_wall(f"{name}_BaseF", (lx - base_w * 0.56, ly - base_w * 0.56), (lx + base_w * 0.56, ly - base_w * 0.56), lz, 1.65, 0.95, mat_stone, col, rng, course_h=0.38, block_w=0.72)
    cp.add_box(f"{name}_BaseCore", (lx, ly, lz + 0.80), (base_w * 1.08, base_w * 1.08, 1.65), (0, 0, 0), mat_stone, col, bevel=0.05)

    # Tapered battered rammed-earth shaft
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(base_w, base_w, h_earth), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts:
        t = (v.co.z + h_earth * 0.5) / max(0.01, h_earth)
        taper = 1.0 - 0.22 * t
        v.co.x *= taper
        v.co.y *= taper
        v.co.x += math.sin(v.co.z * 9.0) * 0.03 * (1 if v.co.x > 0 else -1)
        v.co.y += math.sin(v.co.z * 9.0) * 0.03 * (1 if v.co.y > 0 else -1)
    m = bpy.data.meshes.new(f"{name}_Shaft")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Shaft", m)
    o.location = (lx, ly, lz + 1.55 + h_earth * 0.5)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_earth)
    cp.apply_weathering(o, strength=0.06, subdiv=1, tex_name=f"{name}_ED", scale=0.45)
    col.objects.link(o)

    # Arrow slit windows (dark recessed vertical slots)
    top_z = lz + 1.55 + h_earth
    mat_blk = bpy.data.materials.get("Z24_DarkVoid")
    for sx in (-base_w * 0.18, base_w * 0.18):
        cp.add_box(f"{name}_Slit_{sx:+.1f}", (lx + sx, ly - base_w * 0.40, top_z - 1.15), (0.22, 0.25, 0.72), (0, 0, 0), mat_blk, col, bevel=0.0)

    # Cantilevered timber watch gallery deck, balcony railing, corner columns & pyramidal hipped thatch roof!
    gw = base_w * 0.98
    cp.add_box(f"{name}_Deck", (lx, ly, top_z + 0.15), (gw + 0.85, gw + 0.85, 0.28), (0, 0, 0), mat_wood, col, bevel=0.02)
    # Balcony railings
    for rz_h in (0.58, 1.02):
        cp.add_box(f"{name}_RailF_{rz_h:.1f}", (lx, ly - gw * 0.5 - 0.32, top_z + rz_h), (gw + 0.82, 0.12, 0.12), (0, 0, 0), mat_wood, col, bevel=0.01)
        cp.add_box(f"{name}_RailL_{rz_h:.1f}", (lx - gw * 0.5 - 0.32, ly, top_z + rz_h), (0.12, gw + 0.82, 0.12), (0, 0, 0), mat_wood, col, bevel=0.01)
        cp.add_box(f"{name}_RailR_{rz_h:.1f}", (lx + gw * 0.5 + 0.32, ly, top_z + rz_h), (0.12, gw + 0.82, 0.12), (0, 0, 0), mat_wood, col, bevel=0.01)
    # Watchtower gallery posts + warm lantern glow inside watchtower!
    for sx in (-1, 1):
        for sy in (-1, 1):
            cp.add_box(f"{name}_GPost_{sx}_{sy}", (lx + sx * (gw * 0.44), ly + sy * (gw * 0.44), top_z + 1.45), (0.24, 0.24, 2.55), (0, 0, 0), mat_wood, col, bevel=0.015)
    cp.add_safe_point_light(f"{name}_WatchGlow", (lx, ly, top_z + 1.35), 85.0, (1.0, 0.46, 0.12), 0.45, col)

    # Shaggy hipped pyramidal thatch roof
    bm_r = bmesh.new()
    rw = gw * 0.82
    v0 = bm_r.verts.new((-rw, -rw, 0))
    v1 = bm_r.verts.new(( rw, -rw, 0))
    v2 = bm_r.verts.new(( rw,  rw, 0))
    v3 = bm_r.verts.new((-rw,  rw, 0))
    v4 = bm_r.verts.new((-rw * 0.25, 0, 1.85))
    v5 = bm_r.verts.new(( rw * 0.25, 0, 1.85))
    bm_r.faces.new((v0, v1, v5, v4))
    bm_r.faces.new((v2, v3, v4, v5))
    bm_r.faces.new((v1, v2, v5))
    bm_r.faces.new((v3, v0, v4))
    bm_r.faces.new((v3, v2, v1, v0))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new(f"{name}_Roof")
    bm_r.to_mesh(mr)
    bm_r.free()
    or_ = bpy.data.objects.new(f"{name}_Roof", mr)
    or_.location = (lx, ly, top_z + 2.65)
    or_.data.materials.append(mat_thatch)
    cp.apply_weathering(or_, strength=0.06, subdiv=1, tex_name=f"{name}_RD", scale=0.28)
    col.objects.link(or_)


def build_iron_tripod_torch(name, loc, height, mat_iron, mat_flame, mat_smoke, col):
    """Tall iron tripod standing gate torch with blazing orange flame & warm night glow."""
    lx, ly, lz = loc
    for k in range(3):
        a = k * (2 * math.pi / 3.0)
        cp.add_cyl(f"{name}_Leg_{k}", (lx + math.cos(a) * 0.28, ly + math.sin(a) * 0.28, lz),
                   (lx, ly, lz + height * 0.65), 0.022, 0.018, mat_iron, col, 6)
    cp.add_cyl(f"{name}_Stem", (lx, ly, lz + height * 0.4), (lx, ly, lz + height), 0.024, 0.022, mat_iron, col, 7)
    cp.add_cyl(f"{name}_Cage", (lx, ly, lz + height), (lx, ly, lz + height + 0.34), 0.09, 0.17, mat_iron, col, 8)
    cp.add_cyl(f"{name}_Flame", (lx, ly, lz + height + 0.14), (lx, ly, lz + height + 0.68), 0.11, 0.012, mat_flame, col, 7)
    cp.add_safe_point_light(f"{name}_Glow", (lx, ly - 0.25, lz + height + 0.45), 145.0, (1.0, 0.44, 0.10), 0.28, col)


def build_z24_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2401)

    # v2.0 4K Moonlit Night Sky + Dramatic Cool Silver-Blue Moonlight Key illuminating rammed earth & cyclopean stone!
    cp.setup_overcast_hdri_world(scene, strength=0.68, rot_deg=72.0, sun_elev=30.0, sun_azim=-36.0, sun_energy=0.92,
                                 preset="moonlit_night", sky_sat=0.62, sky_contrast=0.38, sun_color=(0.54, 0.70, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=92.0,
                           mist_color=(0.07, 0.11, 0.16), mist_strength=0.45, exposure=0.42)

    c_ter = cp.make_col("Z24_Forecourt_Terraces")
    c_gat = cp.make_col("Z24_TripleRitualGate")
    c_prp = cp.make_col("Z24_Braziers_Torches")
    c_nat = cp.make_col("Z24_NightHills_CC0")
    c_cam = cp.make_col("Z24_Camera")

    # Dark interior void material
    mat_blk = bpy.data.materials.new("Z24_DarkVoid")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.010, 0.012, 0.015, 1.0)
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_stone  = cp.make_box_pbr_mat("Z24_CycloStone",   "mossy_stone_wall", scale=0.42, sat=0.36, val=0.66, rough_bias=0.02, bump_str=0.86, moss_tint=0.26, ao_strength=0.74, disp_scale=0.038)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z24_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.32, sat=0.72, val=0.58, ground_z=0.5, disp_scale=0.040)
    mat_wood   = cp.make_box_pbr_mat("Z24_HeavyTimber",  "bark_brown_02", scale=0.52, sat=0.40, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("Z24_GateThatch",   "reed_roof_04", scale=0.48, sat=0.60, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_bronze = cp.make_sculpted_bronze_mat("Z24_PatinaBronze")
    mat_iron   = cp.make_box_pbr_mat("Z24_TorchIron",    "rust_coarse_01", scale=1.20, sat=0.22, val=0.16, metallic=0.84, rough_bias=-0.12, bump_str=0.45, ao_strength=0.68)
    mat_mtn    = cp.make_box_pbr_mat("Z24_NightHills",   "mud_forest", scale=0.14, sat=0.38, val=0.16, hue=0.56, rough_bias=0.18, bump_str=0.65, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z24")

    # Subtle glowing moon disc peeking behind high overcast clouds on upper-left!
    mat_moon = bpy.data.materials.new("Z24_MoonDisc")
    mat_moon.use_nodes = True
    ntm = mat_moon.node_tree
    ntm.nodes.clear()
    om = ntm.nodes.new("ShaderNodeOutputMaterial")
    em = ntm.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1.0)
    em.inputs["Strength"].default_value = 3.8
    ntm.links.new(em.outputs["Emission"], om.inputs["Surface"])
    bm_m = bmesh.new()
    bmesh.ops.create_icosphere(bm_m, subdivisions=2, radius=2.4)
    mm = bpy.data.meshes.new("Z24_Moon")
    bm_m.to_mesh(mm)
    bm_m.free()
    om_o = bpy.data.objects.new("Z24_Moon", mm)
    om_o.location = (-16.5, 68.0, 26.5)
    om_o.data.materials.append(mat_moon)
    c_nat.objects.link(om_o)

    cc0 = cp.CC0Library()

    # 1. Stepped Two-Tier Rammed-Earth & Cyclopean Stone Forecourt Terraces + Wide Grand Central Stone Staircase!
    cp.add_box("LowerApproach", (0.0, -8.0, -0.35), (60.0, 26.0, 0.70), (0, 0, 0), mat_stone, c_ter, bevel=0.0)
    # Tier 1 Forecourt Terrace (Z = 2.6m, split Left & Right leaving center X in [-3.8, +3.8] clear for grand stairs!)
    cp.add_box("Terr1_DeckL", (-13.0, 6.2, 1.30), (18.4, 10.4, 2.60), (0, 0, 0), mat_stone, c_ter, bevel=0.04)
    cp.add_box("Terr1_DeckR", ( 13.0, 6.2, 1.30), (18.4, 10.4, 2.60), (0, 0, 0), mat_stone, c_ter, bevel=0.04)
    cp.build_cyclopean_wall("Terr1_BaseL", (-22.0, 1.0), (-3.8, 1.0), 0.0, 0.85, 0.85, mat_stone, c_ter, rng, course_h=0.32, block_w=0.68)
    cp.build_cyclopean_wall("Terr1_BaseR", (  3.8, 1.0), (22.0, 1.0), 0.0, 0.85, 0.85, mat_stone, c_ter, rng, course_h=0.32, block_w=0.68)
    cp.build_rammed_earth_wall("Terr1_EarthL", (-22.0, 1.1), (-3.8, 1.1), 0.82, 1.62, 0.92, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.03)
    cp.build_rammed_earth_wall("Terr1_EarthR", (  3.8, 1.1), (22.0, 1.1), 0.82, 1.62, 0.92, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.03)
    # Stone buttress pilasters & coping along Tier 1
    cp.add_box("Terr1_CopeL", (-12.8, 1.05, 2.52), (18.4, 0.72, 0.28), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    cp.add_box("Terr1_CopeR", ( 12.8, 1.05, 2.52), (18.4, 0.72, 0.28), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    for bx in (-11.2, -5.8, 5.8, 11.2):
        cp.build_cyclopean_wall(f"T1Butt_{bx:+.1f}", (bx - 0.55, 0.55), (bx + 0.55, 0.55), 0.0, 2.55, 0.82, mat_stone, c_ter, rng, course_h=0.34, block_w=0.58)

    # Tier 2 Upper Gate Terrace (Z = 4.4m)
    cp.add_box("Terr2_Deck", (0.0, 13.5, 2.20), (46.0, 12.0, 4.40), (0, 0, 0), mat_stone, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("Terr2_EarthL", (-22.0, 7.6), (-4.2, 7.6), 2.55, 1.72, 0.90, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.03)
    cp.build_rammed_earth_wall("Terr2_EarthR", (  4.2, 7.6), (22.0, 7.6), 2.55, 1.72, 0.90, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.03)
    cp.add_box("Terr2_CopeL", (-13.0, 7.55, 4.32), (18.0, 0.72, 0.28), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    cp.add_box("Terr2_CopeR", ( 13.0, 7.55, 4.32), (18.0, 0.72, 0.28), (0, 0, 0), mat_stone, c_ter, bevel=0.03)

    # Grand Continuous Central Stone Staircase climbing cleanly from Lower Approach (Z=0) up to Gate Threshold (Z=4.4m)!
    for i in range(22):
        t = i / 21.0
        sy = -2.2 + t * 9.8
        sz = 0.18 + t * 4.22
        cp.add_box(f"GateGrandStair_{i}", (0.0, sy, sz * 0.5), (7.6, 0.56, sz), (0, 0, 0), mat_stone, c_ter, bevel=0.025)
    # Sloped stone stair cheek walls
    for sgn in (-1, 1):
        cp.add_box(f"StairCheek_{sgn}", (sgn * 4.05, 2.7, 2.25), (0.62, 11.4, 0.72), (24.5, 0, 0), mat_stone, c_ter, bevel=0.04)

    # 2. HERO CENTERPIECE: Monumental Triple-Portal Zhou Royal Ritual Gate (三重礼门城楼)!
    gz = 4.40
    gy = 10.6
    # 4 Massive battered rammed-earth gate piers framing the 3 tall ritual portals!
    pier_xs = (-5.8, -2.0, 2.0, 5.8)
    for i, px in enumerate(pier_xs):
        pw = 2.05 if i in (0, 3) else 1.45
        cp.add_box(f"GatePier_{i}", (px, gy, gz + 2.75), (pw, 3.6, 5.5), (0, 0, 0), mat_earth, c_gat, bevel=0.05)
        # Towering dark timber facade pilaster columns with riveted patinated bronze bracket plates!
        cp.add_box(f"GateCol_{i}", (px, gy - 1.85, gz + 2.95), (0.48, 0.48, 5.9), (0, 0, 0), mat_wood, c_gat, bevel=0.025)
        for bz in (gz + 3.85, gz + 5.15):
            cp.add_box(f"GateBrzPlate_{i}_{bz:.1f}", (px, gy - 1.92, bz), (0.62, 0.56, 0.48), (0, 0, 0), mat_bronze, c_gat, bevel=0.02)
    # Heavy horizontal lintel crossbeams tying all 4 gate piers across the 3 portals!
    for lz_b in (gz + 3.85, gz + 5.15):
        cp.add_box(f"GateLintel_{lz_b:.1f}", (0.0, gy - 1.82, lz_b), (14.4, 0.42, 0.44), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    # Upper earthen parapet header above portals + open studded timber double gate leaves inside the 3 portals!
    cp.add_box("GateHeaderWall", (0.0, gy, gz + 4.75), (13.6, 3.4, 1.75), (0, 0, 0), mat_earth, c_gat, bevel=0.04)
    for p_idx, cx in enumerate((-3.9, 0.0, 3.9)):
        # Heavy open studded timber gate leaves recessed inside each portal
        cp.add_box(f"GateLeafL_{p_idx}", (cx - 1.05, gy + 0.1, gz + 1.85), (0.18, 1.45, 3.65), (0, 0, 12), mat_wood, c_gat, bevel=0.015)
        cp.add_box(f"GateLeafR_{p_idx}", (cx + 1.05, gy + 0.1, gz + 1.85), (0.18, 1.45, 3.65), (0, 0, -12), mat_wood, c_gat, bevel=0.015)
        # Subtle warm distant inner courtyard glow visible through the open ritual gates!
        cp.add_safe_point_light(f"InnerCourtGlow_{p_idx}", (cx, gy + 4.2, gz + 1.8), 65.0, (1.0, 0.52, 0.18), 0.85, c_gat)
    # Distant silhouette inner courtyard pavilion visible through the central open portal!
    cp.add_box("InnerPavilionSil", (0.0, gy + 10.5, gz + 2.8), (12.0, 4.0, 3.6), (0, 0, 0), mat_wood, c_gat, bevel=0.02)

    # Upper Gatehouse Deck Balcony Railing + Solemn Thatched Timber Gate Pavilion (城楼)!
    top_gz = gz + 5.65
    cp.add_box("GateDeck", (0.0, gy, top_gz + 0.14), (14.6, 5.2, 0.30), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    for px in range(-6, 7):
        cp.add_box(f"GateBalPost_{px}", (px * 1.12, gy - 2.35, top_gz + 0.65), (0.14, 0.14, 1.05), (0, 0, 0), mat_wood, c_gat, bevel=0.01)
    cp.add_box("GateBalRail", (0.0, gy - 2.35, top_gz + 1.08), (14.4, 0.14, 0.14), (0, 0, 0), mat_wood, c_gat, bevel=0.01)
    cp.build_zhou_timber_shed("Z24_GatehouseHall", (0.0, gy + 0.2, top_gz + 0.25), 12.6, 4.6, 2.85, 2.85, 0.0,
                              mat_wood, mat_thatch, mat_stone, c_gat, n_cols_x=5, gable=True, ridge_h=1.95)

    # 3. Flanking Twin Battered Rammed-Earth Watchtowers (双阙望楼) + Connecting Thatch-Capped City Walls!
    build_battered_watchtower("Watchtower_Left",  (-11.8, 10.2, gz), 4.6, 5.4, mat_earth, mat_stone, mat_wood, mat_thatch, c_gat, rng)
    build_battered_watchtower("Watchtower_Right", ( 11.8, 10.2, gz), 4.6, 5.4, mat_earth, mat_stone, mat_wood, mat_thatch, c_gat, rng)
    cp.build_rammed_earth_wall("CityWall_ConnL", (-9.8, 10.8), (-6.4, 10.8), gz, 4.6, 1.4, mat_earth, mat_thatch, c_gat, rng, thatch_cap=True, erode_top=0.04)
    cp.build_rammed_earth_wall("CityWall_ConnR", ( 6.4, 10.8), ( 9.8, 10.8), gz, 4.6, 1.4, mat_earth, mat_thatch, c_gat, rng, thatch_cap=True, erode_top=0.04)
    cp.build_rammed_earth_wall("CityWall_FarL", (-24.0, 10.8), (-13.8, 10.8), gz, 4.6, 1.4, mat_earth, mat_thatch, c_gat, rng, thatch_cap=True, erode_top=0.04)
    cp.build_rammed_earth_wall("CityWall_FarR", ( 13.8, 10.8), ( 24.0, 10.8), gz, 4.6, 1.4, mat_earth, mat_thatch, c_gat, rng, thatch_cap=True, erode_top=0.04)

    # 4. Blazing Nighttime Bronze Ding Braziers (庭燎巨鼎) & 4 Iron Tripod Portal Torches!
    brazier_spots = [
        ("Z24_Ding_FGL",  (-3.55, -0.85, 0.55), 1.32, True,  True),
        ("Z24_Ding_FGR",  ( 4.25, -0.85, 0.55), 1.28, True,  True),
        ("Z24_Ding_MidL", (-4.35,  4.45, 2.60), 1.22, True,  True),
        ("Z24_Ding_MidR", ( 4.55,  4.45, 2.60), 1.22, True,  True),
        ("Z24_Ding_FarL", (-9.45,  3.25, 2.60), 1.45, False, False),
        ("Z24_Ding_FarR", ( 9.85,  3.25, 2.60), 1.38, False, False),
    ]
    for bn, bl, bs, blit, bsmk in brazier_spots:
        if bl[2] < 1.0:
            cp.add_box(f"{bn}_Ped", (bl[0], bl[1], 0.28), (1.75, 1.75, 0.56), (0, 0, 0), mat_stone, c_prp, bevel=0.04)
        cp.build_hero_bronze_brazier(bn, bl, bs, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=blit, smoke=bsmk)
        if blit:
            # Extra warm grazing bounce light onto rammed earth & stone stairs!
            cp.add_safe_point_light(f"{bn}_WarmBounce", (bl[0], bl[1] - 0.3, bl[2] + 1.45), 165.0, (1.0, 0.42, 0.08), 0.35, c_prp)

    for idx, tx in enumerate((-5.6, -2.0, 2.0, 5.6)):
        build_iron_tripod_torch(f"GateTorch_{idx}", (tx, gy - 2.45, gz), 2.15, mat_iron, mat_flame, mat_smoke, c_prp)

    # Distant dark moonlit mountain silhouettes behind left & right watchtowers
    cp.build_layered_mist_mountains(
        "Z24_NightMountains", (-58.0, 58.0), (28.0, 95.0), -2.0,
        lambda x, y: (y - 28.0) * 0.25 + 4.5 * math.sin(x * 0.10) + 2.8 * math.cos(x * 0.18),
        mat_mtn, cc0, c_nat, rng, n_trees=20, mist_mat=mat_smoke
    )

    # 21mm Dramatic Low-Angle Monumental Night Gate Camera (looking slightly up at Triple Gate & Twin Towers!)
    cam_d = bpy.data.cameras.new("Z24_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("Z24_HeroCam", cam_d)
    cam_o.location = (-2.6, -9.8, 2.15)
    direction = Vector((0.4, 10.5, 6.8)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z24_王城三重礼门城阙.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z24_王城三重礼门城阙.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z24 v1 Cinema Moonlit Triple Ritual Gate rendered: {out_jpg}")


if __name__ == "__main__":
    build_z24_scene()
