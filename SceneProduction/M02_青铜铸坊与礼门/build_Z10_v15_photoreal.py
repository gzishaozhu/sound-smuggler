# -*- coding: utf-8 -*-
"""
Z10 下沉巨鼎大钟浇铸范坑场 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 多云阴天 HDRI + 26 套 CC0 实拍模型：
- 彻底剔除塑料小人与刺眼白光锥，1:1 复刻概念图气势磅礴的周代下沉式重型范坑浇铸大棚！
- 建筑空间：三面环绕青苔块石台基与巨木排架高棚（粗大树皮巨柱 + 密集椽条与双层梁架，棚外衔接夯土围墙、两座炽热鼓风炉与茅草工坊）；
- 中央下沉 3.4 米深泥土范坑：四周重木挡土排桩与护板、多架下坑木梯与左下木板坡道；
- 坑内核心叙事：
  1) 中央巨型【钟范外模】（带周代篆带与凸起枚乳，后方阶梯石槽滚烫金红铜液直注钟顶浇口！）；
  2) 右前巨型【三足巨鼎陶范】（麻绳箍紧、木撑斜抵，鼎口满盛炽热翻涌熔铜！）；
  3) 坑底分叉 Y 形熔铜流道（余烬橘红微光映照坑壁）；
  4) 左右悬挑木桩吊台 + 双座重木滑轮吊架，悬吊炽红熔铜大坩埚（右侧配巨石配重）；
- 周边丰富写实细节：成堆劈柴、乌黑炭堆、大陶瓮、青铜精雕方鼎与圆鼎、暖橙火盆（零噪点），真 4K 阴云天空。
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


def make_molten_mat(name="Z10_MoltenBronze", strength=7.2):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.05, 0.015, 0.005, 1.0)
    bs.inputs["Roughness"].default_value = 0.28
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.6
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.62
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.22; rmp.color_ramp.elements[0].color = (0.88, 0.18, 0.008, 1.0)
    e1 = rmp.color_ramp.elements.new(0.55); e1.color = (1.0, 0.45, 0.03, 1.0)
    rmp.color_ramp.elements[2].position = 0.80; rmp.color_ramp.elements[2].color = (1.0, 0.82, 0.28, 1.0)
    nt.links.new(geo.outputs["Position"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = strength
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_hero_bell_mold(name, cx, cy, z_bot, mat_clay, mat_molt, mat_rope, col):
    """Monumental Zhou clay bell outer-mold standing in pit with relief ribs, bosses & glowing top pouring gate."""
    # Stepped clay plinth + tapered oval bell mold body
    cp.add_cyl(f"{name}_Base", (cx, cy, z_bot), (cx, cy, z_bot + 0.35), 1.38, 1.30, mat_clay, col, 20)
    cp.add_cyl(f"{name}_Body", (cx, cy, z_bot + 0.30), (cx, cy, z_bot + 3.05), 1.24, 0.82, mat_clay, col, 22)
    # Mold collar & horizontal clay rib bands + vertical seam flanges
    for bi, (bz, br) in enumerate([(0.92, 1.20), (1.58, 1.09), (2.24, 0.97), (2.82, 0.86)]):
        cp.add_cyl(f"{name}_Rib_{bi}", (cx, cy, z_bot + bz), (cx, cy, z_bot + bz + 0.12), br, br * 0.99, mat_rope if bi in (0, 2) else mat_clay, col, 20)
    for fi in range(4):
        ang = math.radians(fi * 90 + 35)
        fx, fy = cx + 1.05 * math.cos(ang), cy + 1.05 * math.sin(ang)
        cp.add_box(f"{name}_Flange_{fi}", (fx, fy, z_bot + 1.68), (0.14, 0.16, 2.55), (0, 0, math.degrees(ang)), mat_clay, col, bevel=0.02)
    # 3 rows of Zhou bell bosses (Mei) around mold
    for row_i, (bz, br) in enumerate([(1.22, 1.15), (1.88, 1.03), (2.52, 0.91)]):
        for k in range(12):
            ang = math.radians(k * 30.0 + 12.0)
            bx, by = cx + br * math.cos(ang), cy + br * math.sin(ang)
            cp.add_cyl(f"{name}_Boss_{row_i}_{k}", (bx, by, z_bot + bz), (bx + 0.10 * math.cos(ang), by + 0.10 * math.sin(ang), z_bot + bz), 0.055, 0.032, mat_clay, col, 8)
    # Top funnel gate brimming with molten bronze
    cp.add_cyl(f"{name}_GateRim", (cx, cy, z_bot + 2.98), (cx, cy, z_bot + 3.22), 0.78, 0.72, mat_clay, col, 18)
    cp.add_cyl(f"{name}_GateMolten", (cx, cy, z_bot + 3.12), (cx, cy, z_bot + 3.20), 0.56, 0.54, mat_molt, col, 16)
    cp.add_safe_point_light(f"{name}_GateGlow", (cx, cy, z_bot + 3.65), 620.0, (1.0, 0.44, 0.06), 0.55, col)


def build_hero_ding_mold(name, cx, cy, z_bot, mat_clay, mat_molt, mat_rope, mat_wood, col):
    """Colossal tripod clay Ding outer-mold bound with rope & braced by heavy timber props, brimming with glowing bronze."""
    # 3 massive clay leg molds
    for li in range(3):
        ang = math.radians(li * 120.0 + 28.0)
        lx, ly = cx + 0.92 * math.cos(ang), cy + 0.92 * math.sin(ang)
        cp.add_cyl(f"{name}_Leg_{li}", (lx, ly, z_bot), (lx * 0.94 + cx * 0.06, ly * 0.94 + cy * 0.06, z_bot + 1.42), 0.30, 0.36, mat_clay, col, 14)
    # Deep rounded belly mold (bmesh lathe for authentic Zhou Ding profile)
    mesh = bpy.data.meshes.new(f"{name}_BellyMesh")
    obj = bpy.data.objects.new(f"{name}_Belly", mesh)
    col.objects.link(obj)
    bm = bmesh.new()
    profile = [(1.12, 0.95), (1.36, 1.38), (1.42, 1.88), (1.35, 2.38), (1.48, 2.62), (1.48, 2.78), (1.16, 2.78), (1.10, 2.35)]
    rings = []
    segs = 28
    for r, z in profile:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), z_bot + z)))
        rings.append(ring)
    for ri in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[ri][s], rings[ri][sn], rings[ri + 1][sn], rings[ri + 1][s]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat_clay)
    cp.apply_weathering(obj, strength=0.04, subdiv=1, tex_name=f"{name}_Disp", scale=0.45)

    # 2 upright ear-mold blocks on the rim
    for sgn in (-1, 1):
        cp.add_box(f"{name}_Ear_{sgn:+d}", (cx + sgn * 1.24, cy, z_bot + 3.05), (0.34, 0.44, 0.72), (0, 0, 0), mat_clay, col, bevel=0.04)
    # Heavy rope bindings & timber shore struts bracing the mold
    for rz, rr in [(1.55, 1.44), (2.22, 1.40)]:
        cp.add_cyl(f"{name}_Rope_{rz:.1f}", (cx, cy, z_bot + rz), (cx, cy, z_bot + rz + 0.10), rr, rr, mat_rope, col, 24)
    for si in range(5):
        ang = math.radians(si * 72.0 + 15.0)
        cp.add_cyl(f"{name}_Prop_{si}",
                   (cx + 1.88 * math.cos(ang), cy + 1.88 * math.sin(ang), z_bot),
                   (cx + 1.36 * math.cos(ang), cy + 1.36 * math.sin(ang), z_bot + 2.38),
                   0.075, 0.065, mat_wood, col, 8)
    # Glowing molten bronze pool filling the Ding mouth
    cp.add_cyl(f"{name}_MoltenPool", (cx, cy, z_bot + 2.46), (cx, cy, z_bot + 2.54), 1.15, 1.14, mat_molt, col, 24)
    cp.add_safe_point_light(f"{name}_PoolGlow", (cx, cy, z_bot + 3.05), 1150.0, (1.0, 0.44, 0.05), 0.85, col)


def build_crane_platform(name, px, py, z_deck, z_pit, side_sgn, mat_bark, mat_wood, mat_rope, mat_clay, mat_molt, mat_stone, col):
    """Cantilevered timber crane platform on stilts jutting over the sunken casting pit with pulley hoist & glowing crucible."""
    # Platform deck & heavy beams
    cp.add_box(f"{name}_Deck", (px, py, z_deck), (3.4, 3.8, 0.16), (0, 0, 0), mat_wood, col, bevel=0.02)
    for dy in (-1.55, 0.0, 1.55):
        cp.add_box(f"{name}_Joist_{dy:+.1f}", (px, py + dy, z_deck - 0.18), (3.5, 0.20, 0.22), (0, 0, 0), mat_bark, col, bevel=0.015)
    # Front stilts standing down on pit floor
    front_x = px - side_sgn * 1.25
    for dy in (-1.45, 1.45):
        cp.add_cyl(f"{name}_Stilt_{dy:+.1f}", (front_x, py + dy, z_pit - 0.1), (front_x, py + dy, z_deck - 0.08), 0.16, 0.15, mat_bark, col, 10)
        # Diagonal knee brace back into pit wall
        cp.add_cyl(f"{name}_Brace_{dy:+.1f}", (front_x, py + dy, z_pit + 1.15), (px + side_sgn * 0.95, py + dy, z_deck - 0.15), 0.11, 0.10, mat_bark, col, 8)
    # Cross bracing between front stilts
    cp.add_cyl(f"{name}_XBr1", (front_x, py - 1.45, z_pit + 0.5), (front_x, py + 1.45, z_deck - 0.35), 0.09, 0.09, mat_bark, col, 6)
    cp.add_cyl(f"{name}_XBr2", (front_x, py + 1.45, z_pit + 0.5), (front_x, py - 1.45, z_deck - 0.35), 0.09, 0.09, mat_bark, col, 6)

    # Tall A-frame timber jib crane on deck
    mast_x = px + side_sgn * 0.35
    for dy in (-0.85, 0.85):
        cp.add_cyl(f"{name}_Post_{dy:+.1f}", (mast_x, py + dy, z_deck + 0.05), (mast_x, py + dy * 0.55, z_deck + 4.05), 0.13, 0.11, mat_bark, col, 8)
    cp.add_cyl(f"{name}_CrossTop", (mast_x, py - 0.72, z_deck + 3.45), (mast_x, py + 0.72, z_deck + 3.45), 0.11, 0.11, mat_bark, col, 8)
    # Angled jib boom reaching over pit
    tip_x = px - side_sgn * 2.25
    tip_y = py - 0.25
    tip_z = z_deck + 5.15
    cp.add_cyl(f"{name}_Boom1", (mast_x + side_sgn * 0.75, py - 0.55, z_deck + 0.25), (tip_x, tip_y, tip_z), 0.12, 0.095, mat_bark, col, 8)
    cp.add_cyl(f"{name}_Boom2", (mast_x + side_sgn * 0.75, py + 0.55, z_deck + 0.25), (tip_x, tip_y, tip_z), 0.12, 0.095, mat_bark, col, 8)
    cp.add_cyl(f"{name}_RopeTie", (tip_x, tip_y, tip_z), (px + side_sgn * 1.45, py, z_deck + 0.75), 0.035, 0.035, mat_rope, col, 6)
    # Counterweight stone block on back of platform
    cp.add_box(f"{name}_CounterWt", (px + side_sgn * 1.35, py, z_deck + 0.58), (0.85, 0.92, 0.95), (0, 0, 8), mat_stone, col, bevel=0.06)

    # Pulley block + twin hoist ropes + suspended glowing clay crucible!
    pul_z = tip_z - 0.45
    cp.add_cyl(f"{name}_Pulley", (tip_x, tip_y - 0.14, pul_z), (tip_x, tip_y + 0.14, pul_z), 0.24, 0.24, mat_wood, col, 14)
    cruc_z = z_deck + 1.05
    for dy in (-0.28, 0.28):
        cp.add_cyl(f"{name}_HoistR_{dy:+.2f}", (tip_x, tip_y + dy * 0.4, pul_z - 0.12), (tip_x, tip_y + dy * 1.4, cruc_z + 0.65), 0.025, 0.025, mat_rope, col, 6)
    # Crucible body tilted slightly toward pit
    tilt = side_sgn * 14.0
    cp.add_cyl(f"{name}_CrucBody", (tip_x, tip_y, cruc_z - 0.45), (tip_x - side_sgn * 0.14, tip_y, cruc_z + 0.68), 0.46, 0.60, mat_clay, col, 18)
    cp.add_cyl(f"{name}_CrucBand", (tip_x - side_sgn * 0.06, tip_y, cruc_z + 0.12), (tip_x - side_sgn * 0.08, tip_y, cruc_z + 0.24), 0.56, 0.57, mat_rope, col, 18)
    cp.add_cyl(f"{name}_CrucGlow", (tip_x - side_sgn * 0.13, tip_y, cruc_z + 0.58), (tip_x - side_sgn * 0.15, tip_y, cruc_z + 0.66), 0.48, 0.48, mat_molt, col, 16)
    cp.add_safe_point_light(f"{name}_CrucLight", (tip_x - side_sgn * 0.20, tip_y, cruc_z + 1.05), 480.0, (1.0, 0.42, 0.05), 0.45, col)


def build_ladder(name, p_bot, p_top, width, mat_bark, col, n_rungs=8):
    v0, v1 = Vector(p_bot), Vector(p_top)
    d = v1 - v0
    side = Vector((-d.y, d.x, 0.0))
    if side.length < 1e-4:
        side = Vector((1.0, 0.0, 0.0))
    side.normalize()
    for sgn in (-0.5, 0.5):
        off = side * (sgn * width)
        cp.add_cyl(f"{name}_Rail_{sgn:+.1f}", v0 + off, v1 + off, 0.042, 0.038, mat_bark, col, 6)
    for i in range(n_rungs):
        t = (i + 0.5) / n_rungs
        p = v0.lerp(v1, t)
        cp.add_cyl(f"{name}_Rung_{i}", p - side * (width * 0.52), p + side * (width * 0.52), 0.024, 0.024, mat_bark, col, 6)


def build_z10_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11015)

    cp.setup_overcast_hdri_world(scene, strength=1.18, rot_deg=118.0, sun_elev=36.0, sun_azim=-32.0,
                                 sun_energy=1.35, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.32,
                                 sun_color=(0.95, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=24.0, mist_depth=110.0,
                           mist_color=(0.58, 0.61, 0.59), mist_strength=0.42, exposure=0.06)

    c_pit = cp.make_col("Z10_SunkenCastingPit")
    c_mld = cp.make_col("Z10_HeroMolds_MoltenRunners")
    c_crn = cp.make_col("Z10_TwinCranes_HallRoof")
    c_prp = cp.make_col("Z10_Terraces_Props_Furnaces")
    c_cam = cp.make_col("Z10_Camera")

    mat_mud    = cp.make_box_pbr_mat("Z10_PitEarth",      "stony_dirt_path", scale=0.44, sat=0.72, val=0.44, rough_bias=-0.02, bump_str=0.82, wet_puddle=0.25, moss_tint=0.14, ao_strength=0.72, disp_scale=0.035)
    mat_pitw   = cp.make_box_pbr_mat("Z10_PitCutWall",    "mud_forest",      scale=0.46, sat=0.68, val=0.38, rough_bias=0.06, bump_str=0.86, ao_strength=0.74, disp_scale=0.042)
    mat_stone  = cp.make_box_pbr_mat("Z10_TerraceStone",  "mossy_stone_wall", scale=0.42, sat=0.44, val=0.64, rough_bias=0.04, bump_str=0.82, moss_tint=0.38, ao_strength=0.70, disp_scale=0.032)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z10_CourtWall", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.76, val=0.66, ground_z=0.5, disp_scale=0.035)
    mat_clay   = cp.make_hero_rammed_earth_mat("Z10_ClayMold",  "clay_plaster", "red_mud_stones",   scale=0.88, sat=0.72, val=0.46, ground_z=-3.4, disp_scale=0.022)
    mat_jar    = cp.make_box_pbr_mat("Z10_TerracottaJar", "clay_plaster",    scale=1.25, sat=0.78, val=0.44, hue=0.48, rough_bias=0.08, bump_str=0.55, ao_strength=0.65)
    mat_bark   = cp.make_box_pbr_mat("Z10_HeavyTimber",   "bark_brown_02",   scale=0.52, sat=0.42, val=0.26, rough_bias=0.08, bump_str=0.76, ao_strength=0.72)
    mat_wood   = cp.make_box_pbr_mat("Z10_Planks",        "weathered_planks", scale=0.58, sat=0.44, val=0.34, rough_bias=0.06, bump_str=0.68, ao_strength=0.66)
    mat_rope   = cp.make_box_pbr_mat("Z10_HempRope",      "reed_roof_04",    scale=1.65, sat=0.68, val=0.48, rough_bias=0.14, bump_str=0.75, ao_strength=0.62)
    mat_thatch = cp.make_box_pbr_mat("Z10_Thatch",        "reed_roof_04",    scale=0.55, sat=0.68, val=0.46, rough_bias=0.14, bump_str=0.92, ao_strength=0.74, disp_scale=0.05)
    mat_bronze = cp.make_sculpted_bronze_mat("Z10_HeroBronze")
    mat_coal   = cp.make_box_pbr_mat("Z10_ColdCoal", "rock_face", scale=1.4, sat=0.12, val=0.06, rough_bias=0.22, bump_str=0.88, ao_strength=0.78)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z10")
    mat_molt = make_molten_mat("Z10_MoltenBronze", strength=6.4)

    cc0 = cp.CC0Library()

    # 1. EXCAVATED SUNKEN CASTING PIT (pit cavity: x in [-6.0, 6.0], y in [-3.8, 7.6], floor at z=-3.4)
    z_pit = -3.40
    # Pit floor slab
    cp.add_box("PitFloor", (0.0, 1.9, z_pit - 0.35), (13.2, 12.6, 0.70), (0, 0, 0), mat_mud, c_pit, bevel=0.0)
    # 4 surrounding ground decks at z=0.0 leaving the pit cleanly open!
    cp.add_box("RimDeck_Front", (0.0,  -9.8, -1.75), (34.0, 12.0, 3.50), (0, 0, 0), mat_mud, c_pit, bevel=0.06)
    cp.add_box("RimDeck_Back",  (0.0,  18.6, -1.75), (42.0, 22.0, 3.50), (0, 0, 0), mat_mud, c_pit, bevel=0.06)
    cp.add_box("RimDeck_Left",  (-12.5, 1.9, -1.75), (13.0, 13.5, 3.50), (0, 0, 0), mat_mud, c_pit, bevel=0.06)
    cp.add_box("RimDeck_Right", ( 12.5, 1.9, -1.75), (13.0, 13.5, 3.50), (0, 0, 0), mat_mud, c_pit, bevel=0.06)

    # Eroded sloped earthen pit walls + heavy timber shoring stakes & horizontal boards
    for wall_name, p0, p1, nx, ny in [
        ("PitWall_L", (-6.0, -3.8), (-6.0, 7.6),  1.0,  0.0),
        ("PitWall_R", ( 6.0, -3.8), ( 6.0, 7.6), -1.0,  0.0),
        ("PitWall_B", (-6.0,  7.6), ( 6.0, 7.6),  0.0, -1.0),
        ("PitWall_F", (-6.0, -3.8), ( 6.0, -3.8), 0.0,  1.0),
    ]:
        v0, v1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
        L = (v1 - v0).length
        mid = (v0 + v1) * 0.5
        ang = math.degrees(math.atan2(v1.y - v0.y, v1.x - v0.x))
        # Rough displaced earth bank behind shoring
        bank = cp.add_box(f"{wall_name}_Earth", (mid.x - nx * 0.25, mid.y - ny * 0.25, -1.70), (L + 0.6, 0.85, 3.50), (0, 0, ang), mat_pitw, c_pit, bevel=0.08)
        cp.apply_weathering(bank, strength=0.14, subdiv=2, tex_name=f"{wall_name}_D", scale=0.35)
        # Horizontal shoring planks + vertical timber stakes
        for pz in (-2.95, -2.30, -1.65, -1.00):
            cp.add_box(f"{wall_name}_Plk_{pz:.1f}", (mid.x + nx * 0.10, mid.y + ny * 0.10, pz), (L - 0.2, 0.10, 0.44), (0, 0, ang), mat_wood, c_pit, bevel=0.01)
        n_stk = max(4, int(L / 1.45))
        for si in range(n_stk + 1):
            t = si / n_stk
            sp = v0.lerp(v1, t)
            cp.add_cyl(f"{wall_name}_Stk_{si}", (sp.x + nx * 0.22, sp.y + ny * 0.22, z_pit - 0.1), (sp.x + nx * 0.22, sp.y + ny * 0.22, -0.35), 0.11, 0.095, mat_bark, c_pit, 8)

    # Pit ladders & bottom-left stepped plank ramp matching concept art
    build_ladder("PitLadder_FL", (-4.9, -2.8, z_pit), (-5.85, -3.5, 0.05), 0.58, mat_bark, c_pit, 8)
    build_ladder("PitLadder_BL", (-1.4,  6.5, z_pit), (-1.4,   7.45, 0.05), 0.58, mat_bark, c_pit, 9)
    build_ladder("PitLadder_FR", ( 4.7, -2.2, z_pit), ( 5.85, -2.4, 0.05), 0.58, mat_bark, c_pit, 8)
    for ri in range(11):
        t = ri / 10.0
        cp.add_box(f"RampPlank_{ri}", (-4.8 + t * 3.8, -3.0 - t * 0.4, -0.95 - t * 2.35), (0.36, 1.35, 0.09), (0, 18, -12), mat_wood, c_pit, bevel=0.01)

    # 2. HERO MOLDS & GLOWING MOLTEN BRONZE RUNNERS INSIDE PIT
    build_hero_bell_mold("Z10_HeroBellMold", 1.15, 3.65, z_pit, mat_clay, mat_molt, mat_rope, c_mld)
    build_hero_ding_mold("Z10_HeroDingMold", 2.45, 0.15, z_pit, mat_clay, mat_molt, mat_rope, mat_bark, c_mld)

    # Fiery stone-lined molten runner channel pouring from upper rear furnace straight down the stone steps into the bell mold!
    run_pts = [
        (3.6, 15.8, 1.48), (3.1, 12.2, 1.32), (2.4, 9.2, 0.25),
        (1.6, 6.2, -0.10), (1.18, 4.05, -0.16)
    ]
    for ri in range(len(run_pts) - 1):
        p0, p1 = Vector(run_pts[ri]), Vector(run_pts[ri + 1])
        mid = (p0 + p1) * 0.5
        d = p1 - p0
        L = d.length
        yaw = math.degrees(math.atan2(d.y, d.x))
        pitch = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
        # Clay/stone trough curbs + molten center stream
        cp.add_box(f"UpperRunBase_{ri}", mid - Vector((0, 0, 0.14)), (L + 0.15, 0.68, 0.22), (0, pitch, yaw), mat_stone, c_mld, bevel=0.02)
        cp.add_box(f"UpperRunGlow_{ri}", mid + Vector((0, 0, 0.01)), (L + 0.10, 0.28, 0.09), (0, pitch, yaw), mat_molt, c_mld, bevel=0.01)
    # Molten waterfall spout dropping into bell mold top gate!
    cp.add_cyl("MoltenPourDrop", (1.18, 4.00, -0.14), (1.15, 3.72, z_pit + 3.16), 0.085, 0.065, mat_molt, c_mld, 10)
    cp.add_safe_point_light("UpperRunnerGlow", (2.1, 8.8, 1.25), 550.0, (1.0, 0.42, 0.05), 0.65, c_mld)

    # Y-shaped molten bronze floor channel across pit floor
    floor_segs = [
        ((0.45, 2.55, z_pit + 0.06), (-0.85, 0.55, z_pit + 0.06)),
        ((-0.85, 0.55, z_pit + 0.06), (-3.85, 1.45, z_pit + 0.06)),
        ((-0.85, 0.55, z_pit + 0.06), (-0.25, -2.65, z_pit + 0.06)),
        ((-0.25, -2.65, z_pit + 0.06), (1.45, -2.55, z_pit + 0.06)),
    ]
    for si, (a, b) in enumerate(floor_segs):
        va, vb = Vector(a), Vector(b)
        mid = (va + vb) * 0.5
        L = (vb - va).length
        yaw = math.degrees(math.atan2(vb.y - va.y, vb.x - va.x))
        cp.add_box(f"FloorRunCurb_{si}", mid - Vector((0, 0, 0.02)), (L + 0.12, 0.52, 0.14), (0, 0, yaw), mat_clay, c_mld, bevel=0.02)
        cp.add_box(f"FloorRunGlow_{si}", mid + Vector((0, 0, 0.03)), (L + 0.08, 0.20, 0.08), (0, 0, yaw), mat_molt, c_mld, bevel=0.01)
    cp.add_safe_point_light("FloorYGlow", (-0.85, 0.35, z_pit + 0.85), 720.0, (1.0, 0.38, 0.04), 0.75, c_mld)

    # 3. TWIN CANTILEVERED TIMBER CRANE PLATFORMS & MASSIVE OPEN-TIMBER HALL ROOF
    build_crane_platform("CraneL", -5.2, 2.2, 0.12, z_pit, -1.0, mat_bark, mat_wood, mat_rope, mat_clay, mat_molt, mat_stone, c_crn)
    build_crane_platform("CraneR",  5.2, 1.4, 0.12, z_pit,  1.0, mat_bark, mat_wood, mat_rope, mat_clay, mat_molt, mat_stone, c_crn)

    # Colossal open-timber hall columns, tie beams, king posts & pitched rafters overhead!
    col_xs = (-9.2, 9.2)
    col_ys = (-6.5, -0.5, 5.5, 11.5)
    for ci, cy in enumerate(col_ys):
        for sx in col_xs:
            cp.add_box(f"HallPlinth_{sx:+.0f}_{ci}", (sx, cy, 0.25), (0.95, 0.95, 0.55), (0, 0, 0), mat_stone, c_crn, bevel=0.04)
            cp.add_cyl(f"HallCol_{sx:+.0f}_{ci}", (sx, cy, 0.45), (sx, cy, 7.65), 0.36, 0.32, mat_bark, c_crn, 14)
        # Heavy main tie beam spanning across pit
        cp.add_box(f"HallTieBeam_{ci}", (0.0, cy, 7.45), (19.6, 0.42, 0.46), (0, 0, 0), mat_bark, c_crn, bevel=0.02)
        # Upper collar beam & king/queen posts
        cp.add_box(f"HallCollar_{ci}", (0.0, cy, 9.25), (12.4, 0.32, 0.34), (0, 0, 0), mat_bark, c_crn, bevel=0.02)
        for qx in (-4.2, 0.0, 4.2):
            cp.add_box(f"HallQPost_{ci}_{qx:+.0f}", (qx, cy, 8.35), (0.26, 0.26, 1.85), (0, 0, 0), mat_bark, c_crn, bevel=0.015)
        # Left & right pitched principal rafters
        cp.add_cyl(f"HallRaftL_{ci}", (-10.8, cy, 6.85), (0.0, cy, 10.65), 0.18, 0.17, mat_bark, c_crn, 8)
        cp.add_cyl(f"HallRaftR_{ci}", ( 10.8, cy, 6.85), (0.0, cy, 10.65), 0.18, 0.17, mat_bark, c_crn, 8)
    # Longitudinal purlins + dense roof rafters + underside timber decking + thatch roof
    for sgn in (-1, 1):
        for pi in range(5):
            t = pi / 4.0
            px = sgn * (10.2 * (1.0 - t))
            pz = 7.05 + 3.45 * t
            cp.add_box(f"HallPurlin_{sgn:+d}_{pi}", (px, 2.5, pz), (0.24, 21.5, 0.24), (0, 0, 0), mat_bark, c_crn, bevel=0.01)
        # Roof sheathing slab (tilted)
        cp.add_box(f"HallRoofDeck_{sgn:+d}", (sgn * 5.4, 2.5, 8.95), (11.8, 22.0, 0.26), (0, sgn * 19.2, 0), mat_wood, c_crn, bevel=0.01)
    # Side eave beams
    for sx in col_xs:
        cp.add_box(f"HallEaveBeam_{sx:+.0f}", (sx, 2.5, 7.25), (0.36, 21.0, 0.38), (0, 0, 0), mat_bark, c_crn, bevel=0.015)

    # 4. TERRACED CYCLOPEAN STONE WALLS, REAR STAIRS, FURNACES & RICH FOUNDRY PROPS
    # Raised stone terrace walls on left, right, and rear behind pit
    cp.build_cyclopean_wall("TerrWall_L", (-10.8, -5.5), (-10.8, 12.0), -0.1, 1.55, 1.15, mat_stone, c_prp, rng, course_h=0.34, block_w=0.72)
    cp.build_cyclopean_wall("TerrWall_R", ( 10.8, -5.5), ( 10.8, 12.0), -0.1, 1.55, 1.15, mat_stone, c_prp, rng, course_h=0.34, block_w=0.72)
    cp.build_cyclopean_wall("TerrWall_BL", (-10.8, 12.0), (-0.8, 12.0), -0.1, 1.45, 1.05, mat_stone, c_prp, rng, course_h=0.32, block_w=0.68)
    cp.build_cyclopean_wall("TerrWall_BR", (  5.4, 12.0), (10.8, 12.0), -0.1, 1.45, 1.05, mat_stone, c_prp, rng, course_h=0.32, block_w=0.68)
    cp.add_box("UpperDeck_L", (-14.5, 3.0, 0.72), (7.0, 19.0, 1.45), (0, 0, 0), mat_mud, c_prp, bevel=0.04)
    cp.add_box("UpperDeck_R", ( 14.5, 3.0, 0.72), (7.0, 19.0, 1.45), (0, 0, 0), mat_mud, c_prp, bevel=0.04)
    cp.add_box("UpperDeck_B", (  0.0, 20.5, 0.72), (38.0, 17.5, 1.45), (0, 0, 0), mat_mud, c_prp, bevel=0.04)

    # Stone staircases flanking the fiery rear molten runner
    for st_x in (-2.6, 0.9, 4.2):
        for st in range(6):
            cp.add_box(f"RearStair_{st_x:+.1f}_{st}", (st_x, 10.2 + st * 0.36, 0.12 + st * 0.22), (2.2, 0.40, 0.24), (0, 0, 0), mat_stone, c_prp, bevel=0.025)

    # 2 Blazing Clay Blast Furnaces + Thatched Workshop Sheds + Rammed-Earth Perimeter Wall in rear courtyard
    cp.build_rammed_earth_wall("CourtWall_Back", (-22.0, 26.5), (24.0, 26.5), 1.35, 3.8, 1.4, mat_earth, mat_thatch, c_prp, rng, thatch_cap=True, erode_top=0.14)
    cp.build_rammed_earth_wall("CourtWall_L", (-18.5, -6.0), (-18.5, 26.5), 1.35, 3.5, 1.3, mat_earth, mat_thatch, c_prp, rng, thatch_cap=True, erode_top=0.14)
    cp.build_rammed_earth_wall("CourtWall_R", ( 18.5, -6.0), ( 18.5, 26.5), 1.35, 3.5, 1.3, mat_earth, mat_thatch, c_prp, rng, thatch_cap=True, erode_top=0.14)

    # Background thatched workshops (left, center-back)
    cp.add_box("BackHut_L_W", (-13.8, 16.5, 2.75), (5.8, 4.6, 2.8), (0, 0, 8), mat_earth, c_prp, bevel=0.04)
    cp.build_thick_thatch_roof("BackHut_L_R", (-13.8, 16.5, 1.40), 6.4, 5.2, 2.75, 2.75, 8.0, mat_thatch, mat_bark, c_prp, gable=True, ridge_h=1.55, eave_overhang=0.6)
    cp.add_box("BackHut_C_W", (-1.5, 22.8, 2.75), (7.2, 4.4, 2.8), (0, 0, 0), mat_earth, c_prp, bevel=0.04)
    cp.build_thick_thatch_roof("BackHut_C_R", (-1.5, 22.8, 1.40), 7.8, 5.0, 2.75, 2.75, 0.0, mat_thatch, mat_bark, c_prp, gable=True, ridge_h=1.65, eave_overhang=0.6)

    for fi, (fx, fy) in enumerate([(3.6, 17.5), (9.8, 17.8)]):
        cp.add_cyl(f"RearFurnBase_{fi}", (fx, fy, 1.38), (fx, fy, 1.95), 1.55, 1.48, mat_stone, c_prp, 16)
        cp.add_cyl(f"RearFurnDome_{fi}", (fx, fy, 1.90), (fx, fy, 4.35), 1.42, 0.72, mat_clay, c_prp, 16)
        cp.add_box(f"RearFurnFire_{fi}", (fx, fy - 1.15, 2.15), (0.85, 0.45, 0.85), (0, 0, 0), mat_molt, c_prp, bevel=0.03)
        cp.add_safe_point_light(f"RearFurnL_{fi}", (fx, fy - 1.85, 2.45), 880.0, (1.0, 0.40, 0.05), 0.65, c_prp)
        cp.build_hero_smoke_plume(f"RearFurnSmk_{fi}", (fx, fy, 4.30), (fx + 0.8, fy + 0.5, 9.2), 0.55, 1.85, c_prp, dark=0.22, density=0.38)

    # Rich foreground & side-terrace foundry storytelling props
    # Stacked split firewood on left rim & terrace
    for si, (sx, sy, sz) in enumerate([(-8.8, -1.8, 0.12), (-12.2, 0.8, 1.55)]):
        for li in range(14):
            row = li // 5; col_i = li % 5
            cp.add_cyl(f"Log_{si}_{li}", (sx - 0.9, sy + (col_i - 2) * 0.19, sz + row * 0.17),
                       (sx + 0.9, sy + (col_i - 2) * 0.19, sz + row * 0.17), 0.085, 0.08, mat_bark, c_prp, 7)
    # Cold matte dark charcoal heaps left & right foreground (ZERO glowing dots on cold coal!)
    for ci, (cx, cy) in enumerate([(-7.4, -1.6), (7.6, -2.5)]):
        for k in range(24):
            rx = cx + rng.uniform(-0.85, 0.85)
            ry = cy + rng.uniform(-0.65, 0.65)
            r = rng.uniform(0.08, 0.18)
            cp.add_box(f"CharChunk_{ci}_{k}", (rx, ry, r * 0.55), (r * 1.4, r, r * 0.85),
                       (rng.uniform(0, 360), rng.uniform(0, 360), rng.uniform(0, 360)), mat_coal, c_prp, bevel=0.02)
    # Large clay storage jars & molds along rims
    jar_locs = [(-8.2, 1.2, 0.0), (-7.2, 1.6, 0.0), (-11.6, 4.2, 1.45), (-11.5, 5.4, 1.45),
                (8.6, 0.2, 0.0), (9.2, 1.2, 0.0), (8.8, 2.2, 0.0), (-3.8, 11.2, 1.45), (-2.9, 11.2, 1.45)]
    for ji, (jx, jy, jz) in enumerate(jar_locs):
        cc0.spawn("vase", f"ClayJar_{ji}", (jx, jy, jz), scale=rng.uniform(1.65, 2.15), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp, mat_override=mat_jar)
    # Sculpted antique bronze Dings staged on right rim & terrace
    for di, (dx, dy, dz, sc) in enumerate([(8.4, -1.2, 0.0, 1.05), (9.6, 4.2, 0.0, 1.15), (12.2, 7.2, 1.45, 1.10), (-5.5, 13.5, 1.45, 0.95)]):
        cp.build_hero_bronze_brazier(f"CastDing_{di}", (dx, dy, dz), sc, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    # Warm lit bronze braziers (smoke=False so zero fireflies!)
    for bi, (bx, by, bz) in enumerate([(-6.8, -0.2, 0.0), (7.6, 0.4, 0.0), (-4.2, 9.2, 0.0)]):
        cp.build_hero_bronze_brazier(f"RimBraz_{bi}", (bx, by, bz), 0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)

    # Background green trees rising behind perimeter courtyard wall
    for ti, (k, loc, sc) in enumerate([("tree1", (-16.0, 29.5, 1.4), 2.4), ("tree2", (-4.5, 31.0, 1.4), 2.6),
                                       ("tree1", ( 12.5, 29.8, 1.4), 2.5), ("tree2", (18.5, 24.0, 1.4), 2.2)]):
        cc0.spawn(k, f"BgTree_{ti}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp)

    # Overhead soft skylight bounce inside the open-timber hall so pit details & timbers read with crisp cinema depth
    ld = bpy.data.lights.new("Z10_HallBounce", 'AREA')
    ld.shape = 'RECTANGLE'; ld.size = 11.0; ld.size_y = 10.0; ld.energy = 380.0
    ld.color = (0.86, 0.91, 0.96)
    lo = bpy.data.objects.new("Z10_HallBounce", ld)
    lo.location = (0.0, 2.2, 6.2)
    c_crn.objects.link(lo)

    # 5. HERO CAMERA — Elevated 3/4 view from front-left rim looking down across the sunken pit & dual cranes!
    cam_d = bpy.data.cameras.new("Z10_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z10_HeroCam", cam_d)
    cam_o.location = (-2.45, -10.8, 5.15)
    direction = Vector((0.85, 3.8, -0.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z10_下沉巨鼎大钟浇铸范坑场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z10_下沉巨鼎大钟浇铸范坑场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z10 v15 True Photogrammetry Cinema Sunken Casting Pit rendered: {out_jpg}")


if __name__ == "__main__":
    build_z10_photoreal()
