# -*- coding: utf-8 -*-
"""
Z12 淬火引水池与冷雾石槽场 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 多云阴天 HDRI + 26 套 CC0 实拍模型：
- 彻底剔除塑料小人、密集体素雪花噪点、扁白水片与墙底漏空，1:1 复刻概念图寒水炽铜蒸汽弥漫的周代淬火石池！
- 视觉核心焦点：
  1) 湿润反光【精凿青石板地坪】环绕下沉矩形【重木石砌淬火深池】（实拍翡翠暗绿波纹水体 + 飞溅泡沫环）；
  2) 池上横跨宏伟【麻绳捆扎重木龙门吊梁】（双层斜撑巨柱 + 双重木滑轮组 + 粗麻悬索），正将一只刚出炉的
     【巨型炽热乌红精雕青铜三足巨鼎】半浸入冷水中（鼎腹暗赤余热微光 + 鼎口柔和红橙辉光 + 轻盈零噪点上升水雾！）；
  3) 左侧两座阶梯式【青苔粗凿石引水槽】奔流注水入池（真实翡翠白沫跌水瀑布），配斜靠石墙的长柄锻铁火钳与实拍木桶；
  4) 右前湿石地上陈列长铁钳、铁锤与枕木上的【两尊精雕青铜编钟】；
  5) 三面环绕石台【L形厚茅草重木连廊工坊】+ 连续封闭风蚀夯土后墙（零漏白缝！）+ 3 座炽红砖泥回火炉与暖火盆，真 4K 阴云天空！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


def make_hot_quench_bronze_mat(name="Z12_HotQuenchBronze"):
    """Fire-blackened antique bronze with subtle realistic cherry-red heat glow near the upper belly & rim (zero cartoonish lava blotches!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Metallic"].default_value = 0.82
    bs.inputs["Roughness"].default_value = 0.42

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(geo.outputs["Position"], ns.inputs["Vector"])

    # Dark scorched bronze base color
    rmp_c = nt.nodes.new("ShaderNodeValToRGB")
    rmp_c.color_ramp.elements[0].position = 0.25; rmp_c.color_ramp.elements[0].color = (0.045, 0.035, 0.028, 1.0)
    rmp_c.color_ramp.elements[1].position = 0.78; rmp_c.color_ramp.elements[1].color = (0.14, 0.08, 0.045, 1.0)
    nt.links.new(ns.outputs["Fac"], rmp_c.inputs["Fac"])
    nt.links.new(rmp_c.outputs["Color"], bs.inputs["Base Color"])

    # Height-driven subtle cherry-red heat glow concentrated on upper belly only (NOT glowing neon orange!)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.52
    mr.inputs["From Max"].default_value = 1.05
    mr.clamp = True
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])

    mul_h = nt.nodes.new("ShaderNodeMath"); mul_h.operation = 'MULTIPLY'
    nt.links.new(mr.outputs["Result"], mul_h.inputs[0])
    nt.links.new(ns.outputs["Fac"], mul_h.inputs[1])

    rmp_e = nt.nodes.new("ShaderNodeValToRGB")
    rmp_e.color_ramp.elements[0].position = 0.38; rmp_e.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = rmp_e.color_ramp.elements.new(0.65); e1.color = (0.48, 0.07, 0.005, 1.0)
    rmp_e.color_ramp.elements[2].position = 0.90; rmp_e.color_ramp.elements[2].color = (0.85, 0.24, 0.02, 1.0)
    nt.links.new(mul_h.outputs["Value"], rmp_e.inputs["Fac"])
    nt.links.new(rmp_e.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.95

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ember_mat(name="Z12_EmberGlow", strength=6.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.05, 0.015, 0.005, 1.0)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.8; ns.inputs["Detail"].default_value = 6.0
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.25; rmp.color_ramp.elements[0].color = (0.85, 0.20, 0.01, 1.0)
    rmp.color_ramp.elements[1].position = 0.78; rmp.color_ramp.elements[1].color = (1.0, 0.62, 0.10, 1.0)
    nt.links.new(geo.outputs["Position"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = strength
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_cascade_water_mat(name="Z12_CascadeWater"):
    """Translucent turbulent whitewater cascade shader (never flat plastic white!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.16
    bs.inputs["IOR"].default_value = 1.333
    bs.inputs["Transmission Weight"].default_value = 0.55

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.8, 2.8, 0.75)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.30; rmp.color_ramp.elements[0].color = (0.14, 0.22, 0.20, 1.0)
    rmp.color_ramp.elements[1].position = 0.72; rmp.color_ramp.elements[1].color = (0.72, 0.78, 0.76, 1.0)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bs.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.03
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_iron_tongs(name, p_handle, p_jaws, mat_iron, col):
    """Realistic long forged-iron Zhou foundry tongs."""
    v0, v1 = Vector(p_handle), Vector(p_jaws)
    d = v1 - v0
    side = Vector((-d.y, d.x, 0.0))
    if side.length < 1e-4:
        side = Vector((1.0, 0.0, 0.0))
    side.normalize()
    pivot = v0.lerp(v1, 0.78)
    for sgn in (-1, 1):
        cp.add_cyl(f"{name}_Arm_{sgn:+d}", v0 + side * (sgn * 0.055), pivot, 0.016, 0.018, mat_iron, col, 6)
        cp.add_cyl(f"{name}_Jaw_{sgn:+d}", pivot, v1 + side * (sgn * 0.065), 0.018, 0.012, mat_iron, col, 6)


def build_quench_ding(name, cx, cy, z_water, mat_hot, mat_ear, mat_ember, col):
    """Hero monumental sculpted bronze tripod Ding suspended half-submerged in the quenching pool!"""
    z_bot = z_water - 0.55
    # 3 curved bronze legs dipping into water
    for li in range(3):
        ang = math.radians(li * 120.0 + 30.0)
        lx, ly = cx + 0.68 * math.cos(ang), cy + 0.68 * math.sin(ang)
        cp.add_cyl(f"{name}_Leg_{li}", (lx, ly, z_bot - 0.25), (lx * 0.92 + cx * 0.08, ly * 0.92 + cy * 0.08, z_bot + 0.82), 0.16, 0.21, mat_hot, col, 12)
    # Sculpted rounded Zhou Ding body (bmesh lathe)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    bm = bmesh.new()
    profile = [(0.65, 0.55), (0.98, 0.85), (1.12, 1.25), (1.06, 1.65), (1.16, 1.82), (1.16, 1.94), (0.98, 1.94), (0.92, 1.45)]
    segs = 28
    rings = []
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
    obj.data.materials.append(mat_hot)
    cp.apply_weathering(obj, strength=0.025, subdiv=1, tex_name=f"{name}_D", scale=0.65)

    # Raised bronze belly rib + two cooled dark-bronze upright ear loops (Er) for the hoist hooks!
    cp.add_cyl(f"{name}_RimBand", (cx, cy, z_bot + 1.48), (cx, cy, z_bot + 1.56), 1.13, 1.13, mat_ear, col, 24)
    for sgn in (-1, 1):
        ex = cx + sgn * 1.02
        cp.add_box(f"{name}_EarL_{sgn:+d}", (ex, cy - 0.14, z_bot + 2.15), (0.12, 0.10, 0.50), (0, 0, 0), mat_ear, col, bevel=0.02)
        cp.add_box(f"{name}_EarR_{sgn:+d}", (ex, cy + 0.14, z_bot + 2.15), (0.12, 0.10, 0.50), (0, 0, 0), mat_ear, col, bevel=0.02)
        cp.add_box(f"{name}_EarT_{sgn:+d}", (ex, cy,        z_bot + 2.38), (0.12, 0.38, 0.10), (0, 0, 0), mat_ear, col, bevel=0.02)

    # Soft inner ember glow inside the freshly-cast Ding mouth (low-key cinema glow, NOT blinding white!)
    cp.add_cyl(f"{name}_HotCore", (cx, cy, z_bot + 1.66), (cx, cy, z_bot + 1.72), 0.88, 0.88, mat_ember, col, 20)
    cp.add_safe_point_light(f"{name}_HeatGlow", (cx, cy, z_bot + 2.18), 750.0, (1.0, 0.36, 0.04), 0.72, col)
    return z_bot + 2.38


def build_z12_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11215)

    cp.setup_overcast_hdri_world(scene, strength=1.18, rot_deg=78.0, sun_elev=34.0, sun_azim=-36.0,
                                 sun_energy=1.30, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=95.0,
                           mist_color=(0.58, 0.62, 0.62), mist_strength=0.45, exposure=0.04)

    c_pol = cp.make_col("Z12_QuenchingPool_Chutes")
    c_gnt = cp.make_col("Z12_TimberGantry_HotDing")
    c_gal = cp.make_col("Z12_SurroundingGalleries_Furnaces")
    c_prp = cp.make_col("Z12_Tools_Bells_Buckets")
    c_cam = cp.make_col("Z12_Camera")

    # Glistening wet dark grey chiseled flagstones mirroring sky & furnace glow!
    mat_flag   = cp.make_box_pbr_mat("Z12_WetFlagstone",  "monastery_stone_floor", scale=0.45, sat=0.38, val=0.46, rough_bias=-0.26, bump_str=0.72, wet_puddle=0.58, moss_tint=0.22, ao_strength=0.70, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("Z12_MossyStone",    "mossy_stone_wall", scale=0.44, sat=0.42, val=0.58, rough_bias=-0.04, bump_str=0.84, moss_tint=0.44, ao_strength=0.72, disp_scale=0.032)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z12_BackWallEarth", "clay_plaster", "sandstone_cracks", scale=0.36, sat=0.74, val=0.56, ground_z=1.0, disp_scale=0.035)
    mat_kiln   = cp.make_hero_rammed_earth_mat("Z12_FurnaceClay", "clay_plaster", "red_mud_stones", scale=0.75, sat=0.70, val=0.46, ground_z=1.0, disp_scale=0.025)
    mat_bark   = cp.make_box_pbr_mat("Z12_WetTimber",     "bark_brown_02",   scale=0.50, sat=0.40, val=0.24, rough_bias=-0.04, bump_str=0.80, ao_strength=0.74)
    mat_wood   = cp.make_box_pbr_mat("Z12_CurbBeams",     "weathered_planks", scale=0.55, sat=0.42, val=0.28, rough_bias=-0.08, bump_str=0.72, ao_strength=0.70)
    mat_rope   = cp.make_box_pbr_mat("Z12_HempRope",      "reed_roof_04",    scale=1.70, sat=0.68, val=0.46, rough_bias=0.14, bump_str=0.78, ao_strength=0.65)
    mat_thatch = cp.make_box_pbr_mat("Z12_GalleryThatch", "reed_roof_04",    scale=0.54, sat=0.66, val=0.44, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_iron   = cp.make_box_pbr_mat("Z12_ForgedIron",    "rust_coarse_01",  scale=1.65, sat=0.42, val=0.18, metallic=0.88, rough_bias=-0.08, bump_str=0.55, ao_strength=0.66)
    mat_bronze = cp.make_sculpted_bronze_mat("Z12_ColdBronze")
    mat_hot    = make_hot_quench_bronze_mat("Z12_HotQuenchBronze")
    mat_ember  = make_ember_mat("Z12_EmberGlow", strength=6.2)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z12")
    # Choppy dark jade quenching water with white splash foam around chutes & hot Ding!
    mat_water  = cp.make_hero_river_mat("Z12_QuenchWater", foam_box=(-3.4, 2.2, -1.6, 2.4))
    mat_casc   = make_cascade_water_mat("Z12_CascadeWater")

    cc0 = cp.CC0Library()

    # 1. EXCAVATED SUNKEN QUENCHING POOL (x in [-3.4, 3.4], y in [-2.6, 3.8], water at z = -0.22m, pool bottom at z = -1.65m)
    cp.add_box("PoolFloor", (0.0, 0.6, -1.75), (8.2, 7.6, 0.40), (0, 0, 0), mat_stone, c_pol, bevel=0.0)
    # 4 surrounding wet flagstone decks leaving pool open
    cp.add_box("Deck_Front", ( 0.0, -7.8, -0.85), (28.0, 10.4, 1.70), (0, 0, 0), mat_flag, c_pol, bevel=0.04)
    cp.add_box("Deck_Back",  ( 0.0,  9.2, -0.85), (28.0, 10.8, 1.70), (0, 0, 0), mat_flag, c_pol, bevel=0.04)
    cp.add_box("Deck_Left",  (-8.6,  0.6, -0.85), (10.4,  6.8, 1.70), (0, 0, 0), mat_flag, c_pol, bevel=0.04)
    cp.add_box("Deck_Right", ( 8.6,  0.6, -0.85), (10.4,  6.8, 1.70), (0, 0, 0), mat_flag, c_pol, bevel=0.04)
    # Heavy wet timber curbing framing the 4 pool edges
    cp.add_box("PoolCurb_F", ( 0.0, -2.75, 0.04), (7.4, 0.42, 0.22), (0, 0, 0), mat_wood, c_pol, bevel=0.02)
    cp.add_box("PoolCurb_B", ( 0.0,  3.95, 0.04), (7.4, 0.42, 0.22), (0, 0, 0), mat_wood, c_pol, bevel=0.02)
    cp.add_box("PoolCurb_L", (-3.55, 0.60, 0.04), (0.42, 6.8, 0.22), (0, 0, 0), mat_wood, c_pol, bevel=0.02)
    cp.add_box("PoolCurb_R", ( 3.55, 0.60, 0.04), (0.42, 6.8, 0.22), (0, 0, 0), mat_wood, c_pol, bevel=0.02)
    # Rippling displaced water surface
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=42, y_subdivisions=42, size=1.0, location=(0.0, 0.6, -0.22))
    w_obj = bpy.context.active_object; w_obj.name = "QuenchPoolWater"
    w_obj.scale = (6.95, 6.55, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    for c in list(w_obj.users_collection): c.objects.unlink(w_obj)
    c_pol.objects.link(w_obj)
    w_obj.data.materials.append(mat_water)
    cp.apply_weathering(w_obj, strength=0.055, subdiv=0, tex_name="Z12_WatW", scale=0.45)

    # Twin stepped mossy chiseled stone water aqueduct chutes on the left feeding cascading cold water into the pool!
    for ci, (cy, cz_hi, cz_lo, tilt_y) in enumerate([(1.35, 1.25, 0.52, -13.0), (-1.45, 0.42, 0.14, -5.0)]):
        # U-shaped stone channel (bottom + 2 thick side walls)
        cp.add_box(f"ChuteBot_{ci}",  (-5.2, cy, (cz_hi + cz_lo) * 0.5), (3.8, 0.92, 0.22), (0, tilt_y, 0), mat_stone, c_pol, bevel=0.03)
        cp.add_box(f"ChuteSideN_{ci}", (-5.2, cy + 0.42, (cz_hi + cz_lo) * 0.5 + 0.24), (3.8, 0.22, 0.48), (0, tilt_y, 0), mat_stone, c_pol, bevel=0.03)
        cp.add_box(f"ChuteSideS_{ci}", (-5.2, cy - 0.42, (cz_hi + cz_lo) * 0.5 + 0.24), (3.8, 0.22, 0.48), (0, tilt_y, 0), mat_stone, c_pol, bevel=0.03)
        # Flowing water strip inside stone chute
        cp.add_box(f"ChuteStream_{ci}", (-5.1, cy, (cz_hi + cz_lo) * 0.5 + 0.18), (3.7, 0.54, 0.08), (0, tilt_y, 0), mat_casc, c_pol, bevel=0.01)
        # Smooth continuous parabolic bmesh waterfall curtain pouring seamlessly from chute lip into pool!
        wm = bpy.data.meshes.new(f"ChuteArc_{ci}_M")
        wo = bpy.data.objects.new(f"ChuteArc_{ci}", wm)
        c_pol.objects.link(wo)
        bmw = bmesh.new()
        w_rows = []
        for wi in range(10):
            t = wi / 9.0
            wx = -3.40 + t * 0.65
            wz = cz_lo + 0.12 - (t * t) * (cz_lo + 0.42)
            row = []
            for yi in range(6):
                u = (yi / 5.0) - 0.5
                wy = cy + u * (0.48 + t * 0.18)
                rip = 0.022 * math.sin(yi * 2.4 + wi * 1.1)
                row.append(bmw.verts.new((wx + rip, wy, wz)))
            w_rows.append(row)
        for wi in range(len(w_rows) - 1):
            for yi in range(len(w_rows[0]) - 1):
                bmw.faces.new((w_rows[wi][yi], w_rows[wi][yi + 1], w_rows[wi + 1][yi + 1], w_rows[wi + 1][yi]))
        bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
        bmw.to_mesh(wm); bmw.free()
        for p in wm.polygons:
            p.use_smooth = True
        wo.data.materials.append(mat_casc)

    # 2. COLOSSAL TIMBER GANTRY CRANE + DOUBLE PULLEY BLOCKS + HALF-SUBMERGED HOT BRONZE DING!
    p_l = (-2.65, 3.65)
    p_r = ( 4.35, -1.65)
    g_h = 5.45
    # Two colossal rope-lashed timber gantry posts with A-frame foot braces & knee brackets
    for pn, (px, py) in (("GantryL", p_l), ("GantryR", p_r)):
        cp.add_box(f"{pn}_Post", (px, py, g_h * 0.5), (0.46, 0.46, g_h + 0.55), (0, 0, -35), mat_bark, c_gnt, bevel=0.03)
        # Rope lashings wrapping column mid & top
        for rz in (2.35, 3.25, 4.95):
            cp.add_cyl(f"{pn}_Rope_{rz:.1f}", (px, py, rz), (px, py, rz + 0.24), 0.32, 0.32, mat_rope, c_gnt, 16)
        # Angled foot struts anchoring gantry column
        for sx, sy in ((-0.95, -0.45), (0.85, 0.65)):
            cp.add_cyl(f"{pn}_Foot_{sx:+.1f}", (px + sx, py + sy, -0.05), (px, py, 1.85), 0.14, 0.12, mat_bark, c_gnt, 8)
    # Massive main crossbeam spanning across pool from left post to right post
    vL, vR = Vector((p_l[0], p_l[1], g_h)), Vector((p_r[0], p_r[1], g_h))
    mid_g = (vL + vR) * 0.5
    dg = vR - vL
    Lg = dg.length
    yaw_g = math.degrees(math.atan2(dg.y, dg.x))
    cp.add_box("GantryCrossBeam", mid_g, (Lg + 1.8, 0.44, 0.52), (0, 0, yaw_g), mat_bark, c_gnt, bevel=0.03)
    # Diagonal knee braces under main crossbeam
    cp.add_cyl("GantryKneeL", (p_l[0], p_l[1], g_h - 1.55), vL.lerp(vR, 0.22), 0.14, 0.13, mat_bark, c_gnt, 8)
    cp.add_cyl("GantryKneeR", (p_r[0], p_r[1], g_h - 1.55), vR.lerp(vL, 0.22), 0.14, 0.13, mat_bark, c_gnt, 8)

    # Double heavy pulley block + rope lashings + iron/rope hoist sling suspending the HOT DING!
    ding_x, ding_y = 0.85, 1.00
    cp.add_cyl("BeamLashC", (ding_x - 0.18, ding_y, g_h), (ding_x + 0.18, ding_y, g_h), 0.36, 0.36, mat_rope, c_gnt, 14)
    # Upper & lower wooden pulley sheaves
    for pz in (4.55, 2.75):
        cp.add_cyl(f"Pulley_{pz:.1f}", (ding_x - 0.16, ding_y, pz), (ding_x + 0.16, ding_y, pz), 0.28, 0.28, mat_wood, c_gnt, 16)
        cp.add_box(f"PulleyFrame_{pz:.1f}", (ding_x, ding_y, pz), (0.38, 0.18, 0.66), (0, 0, yaw_g), mat_iron, c_gnt, bevel=0.02)
    # Twin vertical tackle ropes between pulleys + haul rope off to right post
    for off in (-0.16, 0.16):
        cp.add_cyl(f"TackleR_{off:+.2f}", (ding_x + off, ding_y, 4.55), (ding_x + off, ding_y, 2.75), 0.026, 0.026, mat_rope, c_gnt, 6)
    cp.add_cyl("HaulRopeR", (ding_x, ding_y, 4.75), (p_r[0] - 0.15, p_r[1] + 0.15, 2.45), 0.024, 0.024, mat_rope, c_gnt, 6)
    cp.add_cyl("HaulRopeL", (ding_x, ding_y, 4.75), (p_l[0] + 0.15, p_l[1] - 0.15, 2.55), 0.024, 0.024, mat_rope, c_gnt, 6)

    # Hero Half-Submerged Glowing-Hot Sculpted Bronze Ding!
    ear_z = build_quench_ding("Z12_HeroQuenchDing", ding_x, ding_y, -0.22, mat_hot, mat_iron, mat_ember, c_gnt)
    # Sling ropes from lower pulley hook down to the Ding's two bronze ears
    for sgn in (-1, 1):
        cp.add_cyl(f"DingSling_{sgn:+d}", (ding_x, ding_y, 2.45), (ding_x + sgn * 1.02, ding_y, ear_z), 0.028, 0.028, mat_rope, c_gnt, 6)

    # 3. SURROUNDING L-SHAPED RAISED STONE GALLERY PLINTHS, SHAGGY-THATCH SHEDS, CONTINUOUS BACK WALLS & 3 GLOWING FURNACES!
    # Raised stone plinths left (x=-7.2), back (y=6.8), right (x=7.2)
    cp.add_box("GalDeck_L", (-10.2,  3.2, 0.52), ( 7.2, 18.0, 1.10), (0, 0, 0), mat_flag, c_gal, bevel=0.03)
    cp.add_box("GalDeck_B", (  0.0, 10.6, 0.52), (24.0,  7.6, 1.10), (0, 0, 0), mat_flag, c_gal, bevel=0.03)
    cp.add_box("GalDeck_R", ( 10.2,  3.2, 0.52), ( 7.2, 18.0, 1.10), (0, 0, 0), mat_flag, c_gal, bevel=0.03)
    cp.build_cyclopean_wall("GalCurb_L", (-6.6, -4.5), (-6.6, 6.8), -0.1, 1.15, 0.82, mat_stone, c_gal, rng, course_h=0.30, block_w=0.68)
    cp.build_cyclopean_wall("GalCurb_B1", (-6.6, 6.8), ( 1.2, 6.8), -0.1, 1.15, 0.82, mat_stone, c_gal, rng, course_h=0.30, block_w=0.68)
    cp.build_cyclopean_wall("GalCurb_B2", ( 4.4, 6.8), ( 7.2, 6.8), -0.1, 1.15, 0.82, mat_stone, c_gal, rng, course_h=0.30, block_w=0.68)
    for st in range(5):
        cp.add_box(f"GalStair_{st}", (2.8, 5.4 + st * 0.34, 0.12 + st * 0.22), (3.0, 0.38, 0.24), (0, 0, 0), mat_stone, c_gal, bevel=0.025)

    # Continuous eroded rammed-earth perimeter walls BEHIND all 3 galleries (ZERO white horizon leaks!)
    cp.build_rammed_earth_wall("BackPerim_B", (-14.5, 13.8), (14.5, 13.8), 0.95, 4.4, 1.35, mat_earth, None, c_gal, rng, thatch_cap=False, erode_top=0.10)
    cp.build_rammed_earth_wall("BackPerim_L", (-13.2, -5.5), (-13.2, 14.0), 0.95, 4.2, 1.30, mat_earth, None, c_gal, rng, thatch_cap=False, erode_top=0.10)
    cp.build_rammed_earth_wall("BackPerim_R", ( 13.2, -5.5), ( 13.2, 14.0), 0.95, 4.2, 1.30, mat_earth, None, c_gal, rng, thatch_cap=False, erode_top=0.10)

    # 3 Shaggy-Thatch Open Foundry Galleries wrapping Left, Back & Right
    cp.build_zhou_timber_shed("GalShed_Back",  (  0.0, 10.2, 1.05), 18.5, 5.8, 3.85, 3.25,   0.0, mat_bark, mat_thatch, mat_stone, c_gal, n_cols_x=6)
    cp.build_zhou_timber_shed("GalShed_Left",  ( -9.8,  2.8, 1.05), 15.5, 5.6, 3.85, 3.25, -90.0, mat_bark, mat_thatch, mat_stone, c_gal, n_cols_x=5)
    cp.build_zhou_timber_shed("GalShed_Right", (  9.8,  2.8, 1.05), 15.5, 5.6, 3.85, 3.25,  90.0, mat_bark, mat_thatch, mat_stone, c_gal, n_cols_x=5)

    # 3 Glowing Arched Brick/Clay Reheating Furnaces inside the galleries + warm floor braziers
    for fi, (fx, fy, fyaw) in enumerate([(-6.2, 8.8, -18), (-3.8, 10.2, -8), (5.2, 9.6, 12)]):
        cp.add_cyl(f"ReheatBase_{fi}", (fx, fy, 1.05), (fx, fy, 1.65), 1.25, 1.18, mat_stone, c_gal, 14)
        cp.add_cyl(f"ReheatDome_{fi}", (fx, fy, 1.60), (fx, fy, 3.65), 1.15, 0.56, mat_kiln, c_gal, 14)
        cp.add_box(f"ReheatFire_{fi}", (fx, fy - 0.88, 1.82), (0.68, 0.36, 0.72), (0, 0, fyaw), mat_ember, c_gal, bevel=0.025)
        cp.add_safe_point_light(f"ReheatL_{fi}", (fx, fy - 1.55, 2.05), 760.0, (1.0, 0.38, 0.04), 0.58, c_gal)
    cp.build_hero_bronze_brazier("GalBraz_1", (-4.8, 7.6, 1.05), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_gal, rng, lit=True, smoke=False)
    cp.build_hero_bronze_brazier("GalBraz_2", ( 0.4, 8.2, 1.05), 0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_gal, rng, lit=True, smoke=False)

    # 4. FOREGROUND & SIDES: FORGED IRON TONGS, SCULPTED BRONZE BELLS ON WET BLOCKS, CC0 WOODEN BUCKETS & TABLES!
    # Long iron forging tongs leaning against left stone wall & resting on wet foreground-right flagstones
    build_iron_tongs("Tongs_Wall1", (-6.1, -1.8, 0.05), (-6.45, -1.5, 1.55), mat_iron, c_prp)
    build_iron_tongs("Tongs_Wall2", (-5.9, -0.8, 0.05), (-6.40, -0.5, 1.62), mat_iron, c_prp)
    build_iron_tongs("Tongs_FG1",   ( 2.8, -4.4, 0.06), ( 0.95, -3.1, 0.06), mat_iron, c_prp)
    build_iron_tongs("Tongs_FG2",   ( 4.1, -3.2, 0.06), ( 2.25, -2.5, 0.06), mat_iron, c_prp)
    build_iron_tongs("Tongs_Left",  (-4.2, -2.4, 0.06), (-2.45, -2.6, 0.06), mat_iron, c_prp)

    # Foreground-right pair of sculpted verdigris bronze bells resting proudly ON TOP of wet timber blocks!
    for bi, (bx, by) in enumerate([(4.15, -2.55), (4.95, -1.95)]):
        cp.add_box(f"BellTimber_{bi}", (bx, by, 0.14), (0.68, 0.95, 0.28), (0, 0, -24), mat_wood, c_prp, bevel=0.02)
        cp.build_yongzhong_bell(f"FG_BronzeBell_{bi}", (bx, by, 1.18), 0.92, -24 + bi * 18, mat_bronze, mat_wood, c_prp, hang_h=0.0)

    # Scanned CC0 wooden buckets, barrels & worktables under gallery eaves
    for bi, (bx, by, bz) in enumerate([(-5.3, -1.4, 0.0), (3.65, -0.65, 0.0), (5.55, -2.15, 0.0)]):
        cc0.spawn("bucket", f"QuenchBucket_{bi}", (bx, by, bz), scale=1.45, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp)
    cc0.spawn("table", "GalTable_L", (-9.6, 1.8, 1.05), scale=1.25, rot_deg=(0, 0, 90), col=c_prp)
    cc0.spawn("barrel", "GalBarrel_R", (7.8, 4.2, 1.05), scale=1.05, rot_deg=(0, 0, 15), col=c_prp)

    # Distant trees peeking subtly above back rammed-earth wall
    for ti, (k, loc, sc) in enumerate([("tree1", (-11.5, 16.5, 2.2), 2.2), ("tree2", (10.5, 16.5, 2.2), 2.2)]):
        cc0.spawn(k, f"BgTree_{ti}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_gal)

    # 5. HERO CAMERA — Dramatic low 3/4 view across wet flagstones & quenching pool looking up at gantry & hot Ding!
    cam_d = bpy.data.cameras.new("Z12_HeroCam")
    cam_d.lens = 23.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("Z12_HeroCam", cam_d)
    cam_o.location = (-2.45, -7.85, 2.55)
    direction = Vector((0.85, 1.85, 1.45)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z12_淬火引水池与冷雾石槽场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z12_淬火引水池与冷雾石槽场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z12 v15 True Photogrammetry Cinema Quenching Pool & Stone Chutes rendered: {out_jpg}")


if __name__ == "__main__":
    build_z12_photoreal()
