# -*- coding: utf-8 -*-
"""
Z11 铸后破范与粗修锉磨大场 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 多云阴天 HDRI + 26 套 CC0 实拍模型：
- 彻底剔除塑料小人、平滑泥饼与白光锥，1:1 复刻概念图粗犷真实的周代青铜破范锉磨大场！
- 前景叙事焦点：
  1) 左前与左中两处真实厚壁弧形【砸碎红褐烟熏陶范碎片堆】（带弧度厚胎壳 + 篆带凸棱 + 碎陶渣 + 竹编筐 + 木手推车）；
  2) 左中石墩直立【巨型精雕青铜镈钟】；
  3) 正中滚木枕垫上横卧【特大精雕青铜巨钟】（带枚乳、篆带与深邃中空钟口！）；
  4) 右前粗凿石台雄踞【精雕饕餮青铜三足巨鼎】 + 铁锤石凿 + 滚木 + 右下角双轮木手推车；
- 中景两座高大【重木人字吊架 + 绞盘卷筒 + 滑轮绳索】分别悬吊倾斜与直立巨钟；
- 后景青苔巨石挡墙与双道石阶、三座厚茅草重木大棚、两座石拱炽红鼓风炉（袅袅灰烟）、
  层叠风蚀夯土高台与台顶高亭、苍翠古树与真 4K 阴云天穹！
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


def make_molten_mat(name="Z11_FurnGlow"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.05, 0.015, 0.005, 1.0)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 4.0; ns.inputs["Detail"].default_value = 6.0
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.25; rmp.color_ramp.elements[0].color = (0.88, 0.22, 0.01, 1.0)
    rmp.color_ramp.elements[1].position = 0.78; rmp.color_ramp.elements[1].color = (1.0, 0.65, 0.10, 1.0)
    nt.links.new(geo.outputs["Position"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 6.5
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_hero_bo_bell(name, loc, scale, rot_deg, mat_bronze, col):
    """True hollow oval-section Zhou Bo-bell with relief bands, 36 bosses (Mei) & suspension loop!"""
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    bm = bmesh.new()
    segs = 28
    # Outer + inner hollow profile (z from 0 = mouth to 1.65 = crown)
    outer = [(0.74, 0.0), (0.76, 0.08), (0.68, 0.35), (0.64, 0.72), (0.58, 1.15), (0.52, 1.54), (0.48, 1.64), (0.0, 1.66)]
    inner = [(0.65, 0.0), (0.61, 0.35), (0.55, 0.78), (0.47, 1.38), (0.0, 1.48)]

    def make_ring(r, z):
        verts = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            # Almond / elliptical Zhou bell cross-section
            rx = r * 1.12 * math.cos(a)
            ry = r * 0.84 * math.sin(a)
            verts.append(bm.verts.new((rx * scale, ry * scale, z * scale)))
        return verts

    out_rings = [make_ring(r, z) for r, z in outer[:-1]]
    top_v = bm.verts.new((0, 0, outer[-1][1] * scale))
    for i in range(len(out_rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((out_rings[i][s], out_rings[i][sn], out_rings[i + 1][sn], out_rings[i + 1][s]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((out_rings[-1][s], out_rings[-1][sn], top_v))

    in_rings = [make_ring(r, z) for r, z in inner[:-1]]
    in_top = bm.verts.new((0, 0, inner[-1][1] * scale))
    # Connect mouth lip outer[0] -> inner[0]
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((out_rings[0][sn], out_rings[0][s], in_rings[0][s], in_rings[0][sn]))
    for i in range(len(in_rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((in_rings[i][sn], in_rings[i][s], in_rings[i + 1][s], in_rings[i + 1][sn]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((in_rings[-1][sn], in_rings[-1][s], in_top))

    # Add raised horizontal Zhuandai bands + 3 rows of Mei bosses + top Yong handle directly in local bmesh!
    for bz, br in ((0.42, 0.68), (0.85, 0.62), (1.28, 0.56)):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24,
                              radius1=br * 1.15 * scale, radius2=br * 1.14 * scale, depth=0.055 * scale,
                              matrix=Matrix.Translation((0, 0, bz * scale)) @ Matrix.Diagonal((1.0, 0.76, 1.0, 1.0)))
    for row_z, row_r in ((0.60, 0.66), (0.98, 0.60), (1.36, 0.55)):
        for k in range(12):
            if k in (0, 6):  # skip sharp side seams
                continue
            a = 2.0 * math.pi * k / 12.0
            bx = row_r * 1.12 * math.cos(a) * scale
            by = row_r * 0.84 * math.sin(a) * scale
            nrm = Vector((math.cos(a), math.sin(a) * 1.25, 0.0)).normalized()
            quat = nrm.to_track_quat('Z', 'Y')
            mat_b = Matrix.Translation((bx, by, row_z * scale)) @ quat.to_matrix().to_4x4()
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8,
                                  radius1=0.048 * scale, radius2=0.024 * scale, depth=0.11 * scale, matrix=mat_b)
    # Top suspension shank (Yong) + loop
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14,
                          radius1=0.16 * scale, radius2=0.12 * scale, depth=0.45 * scale,
                          matrix=Matrix.Translation((0, 0, 1.85 * scale)))
    bmesh.ops.create_cube(bm, size=1.0,
                          matrix=Matrix.Translation((0, 0, 1.98 * scale)) @ Matrix.Diagonal((0.36 * scale, 0.14 * scale, 0.24 * scale, 1.0)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat_bronze)
    return obj


def build_mold_shard_pile(name, cx, cy, z_base, radius, count, mat_shard, mat_rubble, col, rng):
    """Authentic pile of curved broken reddish-brown burnt-terracotta outer clay mold shells & clay rubble!"""
    # Low irregular earthen rubble core
    mesh_c = bpy.data.meshes.new(f"{name}_CoreMesh")
    obj_c = bpy.data.objects.new(f"{name}_Core", mesh_c)
    col.objects.link(obj_c)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius * 0.82)
    for v in bm.verts:
        v.co.z = max(0.0, v.co.z * 0.36)
        v.co.x *= 1.18
        v.co.y *= 0.92
    bm.to_mesh(mesh_c); bm.free()
    obj_c.location = (cx, cy, z_base - 0.04)
    obj_c.data.materials.append(mat_rubble)
    cp.apply_weathering(obj_c, strength=0.14, subdiv=1, tex_name=f"{name}_CD", scale=0.65)

    # Thick curved broken pottery/mold shell arcs scattered on & around the pile!
    for i in range(count):
        ang = rng.uniform(0, 2.0 * math.pi)
        dist = radius * (rng.random() ** 0.65)
        sx = cx + dist * math.cos(ang) * 1.15
        sy = cy + dist * math.sin(ang) * 0.90
        sz = z_base + max(0.04, (1.0 - dist / (radius * 1.15)) * radius * 0.34)
        sh_r = rng.uniform(0.28, 0.56)
        sh_h = rng.uniform(0.28, 0.55)
        thick = rng.uniform(0.065, 0.105)
        arc_deg = rng.uniform(75.0, 145.0)

        m = bpy.data.meshes.new(f"{name}_Sh_{i}_M")
        o = bpy.data.objects.new(f"{name}_Sh_{i}", m)
        col.objects.link(o)
        bms = bmesh.new()
        n_arc = 7
        a_span = math.radians(arc_deg)
        ring_bo, ring_to, ring_bi, ring_ti = [], [], [], []
        for k in range(n_arc + 1):
            a = -a_span * 0.5 + a_span * (k / n_arc)
            ca, sa = math.cos(a), math.sin(a)
            jag_t = rng.uniform(-0.045, 0.045)
            jag_b = rng.uniform(-0.035, 0.035)
            ring_bo.append(bms.verts.new((sh_r * ca, sh_r * sa, jag_b)))
            ring_to.append(bms.verts.new((sh_r * 0.92 * ca, sh_r * 0.92 * sa, sh_h + jag_t)))
            ring_bi.append(bms.verts.new(((sh_r - thick) * ca, (sh_r - thick) * sa, jag_b)))
            ring_ti.append(bms.verts.new(((sh_r * 0.92 - thick) * ca, (sh_r * 0.92 - thick) * sa, sh_h + jag_t)))
        for k in range(n_arc):
            bms.faces.new((ring_bo[k], ring_bo[k + 1], ring_to[k + 1], ring_to[k]))
            bms.faces.new((ring_bi[k + 1], ring_bi[k], ring_ti[k], ring_ti[k + 1]))
            bms.faces.new((ring_to[k], ring_to[k + 1], ring_ti[k + 1], ring_ti[k]))
            bms.faces.new((ring_bo[k + 1], ring_bo[k], ring_bi[k], ring_bi[k + 1]))
        bms.faces.new((ring_bo[0], ring_bi[0], ring_ti[0], ring_to[0]))
        bms.faces.new((ring_bo[-1], ring_to[-1], ring_ti[-1], ring_bi[-1]))
        bmesh.ops.recalc_face_normals(bms, faces=bms.faces)
        bms.to_mesh(m); bms.free()
        o.location = (sx, sy, sz)
        o.rotation_euler = (math.radians(rng.uniform(-55, 85)), math.radians(rng.uniform(-45, 45)), math.radians(rng.uniform(0, 360)))
        o.data.materials.append(mat_shard)


def build_aframe_hoist(name, cx, cy, z_base, yaw_deg, mat_bark, mat_wood, mat_rope, col):
    """Tall timber A-frame lifting crane with windlass drum, braced feet & pulley block."""
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, z_base + z)

    apex = to_w(0.0, 0.35, 5.25)
    # 3 heavy timber legs (front A-pair + rear raking prop)
    cp.add_cyl(f"{name}_LegL", to_w(-1.45, 0.0, -0.05), apex, 0.125, 0.095, mat_bark, col, 8)
    cp.add_cyl(f"{name}_LegR", to_w( 1.45, 0.0, -0.05), apex, 0.125, 0.095, mat_bark, col, 8)
    cp.add_cyl(f"{name}_LegB", to_w( 0.0, -2.15, -0.05), apex, 0.120, 0.095, mat_bark, col, 8)
    # Cross tie beams & wooden windlass drum on rear legs
    cp.add_cyl(f"{name}_Cross1", to_w(-1.25, 0.0, 0.85), to_w(1.25, 0.0, 0.85), 0.08, 0.08, mat_bark, col, 6)
    cp.add_cyl(f"{name}_Cross2", to_w(-0.75, 0.18, 2.75), to_w(0.75, 0.18, 2.75), 0.07, 0.07, mat_bark, col, 6)
    # Side windlass winch drum
    wx, wy = -1.65, -0.75
    cp.add_cyl(f"{name}_WPost1", to_w(wx - 0.55, wy, 0.0), to_w(wx - 0.55, wy, 1.15), 0.08, 0.075, mat_bark, col, 6)
    cp.add_cyl(f"{name}_WPost2", to_w(wx + 0.55, wy, 0.0), to_w(wx + 0.55, wy, 1.15), 0.08, 0.075, mat_bark, col, 6)
    cp.add_cyl(f"{name}_WDrum",  to_w(wx - 0.48, wy, 0.92), to_w(wx + 0.48, wy, 0.92), 0.24, 0.24, mat_rope, col, 14)
    # Pulley & hoist ropes
    pul = to_w(0.0, 0.35, 4.65)
    cp.add_cyl(f"{name}_Pulley", to_w(-0.14, 0.35, 4.65), to_w(0.14, 0.35, 4.65), 0.22, 0.22, mat_wood, col, 12)
    cp.add_cyl(f"{name}_RopeBack", to_w(wx, wy, 1.10), apex, 0.025, 0.025, mat_rope, col, 6)
    cp.add_cyl(f"{name}_RopeDrop", pul, to_w(0.0, 0.35, 2.15), 0.028, 0.028, mat_rope, col, 6)
    return to_w(0.0, 0.35, 0.85)


def build_wheelbarrow(name, loc, yaw_deg, mat_wood, mat_bark, col):
    """Rustic Zhou timber wheelbarrow with spoked wheel & plank hopper."""
    cx, cy, cz = loc
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z)

    cp.add_box(f"{name}_Bed", to_w(0.0, 0.0, 0.44), (1.18, 0.78, 0.07), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
    for sy in (-0.38, 0.38):
        cp.add_box(f"{name}_Side_{sy:+.1f}", to_w(0.0, sy, 0.66), (1.22, 0.06, 0.42), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
        cp.add_cyl(f"{name}_Hdl_{sy:+.1f}", to_w(-0.55, sy * 0.85, 0.45), to_w(-1.35, sy * 0.85, 0.56), 0.036, 0.032, mat_bark, col, 6)
        cp.add_cyl(f"{name}_Leg_{sy:+.1f}", to_w(-0.45, sy * 0.78, 0.0), to_w(-0.45, sy * 0.78, 0.44), 0.035, 0.035, mat_bark, col, 6)
    for sx in (-0.58, 0.58):
        cp.add_box(f"{name}_End_{sx:+.1f}", to_w(sx, 0.0, 0.66), (0.06, 0.78, 0.42), (0, 0, yaw_deg), mat_wood, col, bevel=0.01)
    # Front spoked wheel
    wc = to_w(0.68, 0.0, 0.36)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.036, major_segments=18, minor_segments=6,
                                     location=wc, rotation=(math.radians(90), 0, rz))
    rim = bpy.context.active_object; rim.name = f"{name}_Wheel"; rim.data.materials.append(mat_wood)
    for c in list(rim.users_collection): c.objects.unlink(rim)
    col.objects.link(rim)
    for sp in range(8):
        a = 2 * math.pi * sp / 8.0
        cp.add_cyl(f"{name}_Spk_{sp}", wc, to_w(0.68 + 0.33 * math.cos(a), 0.0, 0.36 + 0.33 * math.sin(a)), 0.016, 0.015, mat_wood, col, 5)


def build_z11_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11115)

    cp.setup_overcast_hdri_world(scene, strength=1.20, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0,
                                 sun_energy=1.35, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34,
                                 sun_color=(0.95, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=125.0,
                           mist_color=(0.60, 0.63, 0.62), mist_strength=0.48, exposure=0.04)

    c_grd = cp.make_col("Z11_FinishingYard_Terraces")
    c_brz = cp.make_col("Z11_HeroBells_Ding_Hoists")
    c_shd = cp.make_col("Z11_BrokenMoldShards_Props")
    c_bck = cp.make_col("Z11_Sheds_Furnaces_Bastions")
    c_cam = cp.make_col("Z11_Camera")

    mat_mud    = cp.make_box_pbr_mat("Z11_YardMud",      "stony_dirt_path", scale=0.42, sat=0.68, val=0.48, rough_bias=-0.03, bump_str=0.82, wet_puddle=0.22, moss_tint=0.18, ao_strength=0.70)
    mat_stone  = cp.make_box_pbr_mat("Z11_TerrStone",    "mossy_stone_wall", scale=0.42, sat=0.44, val=0.64, rough_bias=0.05, bump_str=0.84, moss_tint=0.40, ao_strength=0.70, disp_scale=0.035)
    mat_plinth = cp.make_box_pbr_mat("Z11_PlinthRock",   "rock_face",       scale=0.58, sat=0.38, val=0.60, rough_bias=0.08, bump_str=0.86, moss_tint=0.24, ao_strength=0.72, disp_scale=0.03)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z11_BastionEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.76, val=0.66, ground_z=2.0, disp_scale=0.04)
    mat_kiln   = cp.make_hero_rammed_earth_mat("Z11_KilnClay", "clay_plaster", "red_mud_stones", scale=0.72, sat=0.70, val=0.48, ground_z=2.0, disp_scale=0.025)
    mat_shard  = cp.make_box_pbr_mat("Z11_BurntTerracotta", "red_mud_stones", scale=1.15, sat=0.82, val=0.42, hue=0.48, rough_bias=0.12, bump_str=0.85, ao_strength=0.74, disp_scale=0.02)
    mat_rubble = cp.make_box_pbr_mat("Z11_MoldRubble",   "mud_forest",      scale=0.85, sat=0.74, val=0.38, rough_bias=0.14, bump_str=0.88, ao_strength=0.74)
    mat_bark   = cp.make_box_pbr_mat("Z11_TimberLogs",   "bark_brown_02",   scale=0.54, sat=0.44, val=0.28, rough_bias=0.08, bump_str=0.78, ao_strength=0.70)
    mat_wood   = cp.make_box_pbr_mat("Z11_CartPlanks",   "weathered_planks", scale=0.62, sat=0.46, val=0.36, rough_bias=0.06, bump_str=0.68, ao_strength=0.66)
    mat_rope   = cp.make_box_pbr_mat("Z11_HempRope",     "reed_roof_04",    scale=1.65, sat=0.68, val=0.48, rough_bias=0.14, bump_str=0.75, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z11_ShaggyThatch", "reed_roof_04",    scale=0.55, sat=0.68, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_iron   = cp.make_box_pbr_mat("Z11_ForgedIron",   "rust_coarse_01",  scale=1.65, sat=0.45, val=0.22, metallic=0.86, rough_bias=-0.06, bump_str=0.55, ao_strength=0.65)
    mat_bronze = cp.make_sculpted_bronze_mat("Z11_HeroBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z11")
    mat_molt = make_molten_mat("Z11_FurnGlow")

    cc0 = cp.CC0Library()

    # 1. LOWER YARD FLOOR + MID STONE-RETAINED TERRACE (z=2.0m) + TIERED RAMMED-EARTH BASTIONS (z=4.2..7.8m)
    cp.add_box("LowerYard", (0.0, 2.0, -0.35), (64.0, 32.0, 0.70), (0, 0, 0), mat_mud, c_grd, bevel=0.0)
    cp.add_box("MidTerraceDeck", (0.0, 21.5, 0.98), (68.0, 19.0, 2.05), (0, 0, 0), mat_mud, c_grd, bevel=0.04)
    # Cyclopean mossy stone retaining wall with twin stone staircases!
    for x0, x1 in ((-28.0, -6.2), (-3.0, 5.2), (8.4, 28.0)):
        cp.build_cyclopean_wall(f"MidRetWall_{x0:+.0f}", (x0, 12.2), (x1, 12.2), -0.1, 2.15, 1.05, mat_stone, c_grd, rng, course_h=0.35, block_w=0.75)
    for sx_st in (-4.6, 6.8):
        for st in range(7):
            cp.add_box(f"MidStair_{sx_st:+.1f}_{st}", (sx_st, 10.6 + st * 0.38, 0.15 + st * 0.28), (3.1, 0.42, 0.30), (0, 0, 0), mat_stone, c_grd, bevel=0.025)

    # Stepped eroded ochre rammed-earth fortification terraces closing entire horizon cleanly!
    cp.build_rammed_earth_wall("EarthTier1_L", (-32.0, 22.5), (-1.0, 22.5), 1.9, 3.6, 2.4, mat_earth, None, c_bck, rng, thatch_cap=False, erode_top=0.18)
    cp.build_rammed_earth_wall("EarthTier1_R", ( -5.5, 25.5), (32.0, 25.5), 1.9, 4.2, 2.8, mat_earth, None, c_bck, rng, thatch_cap=False, erode_top=0.20)
    cp.build_rammed_earth_wall("EarthTier2",   ( -2.0, 29.5), (34.0, 29.5), 5.6, 3.8, 3.2, mat_earth, None, c_bck, rng, thatch_cap=False, erode_top=0.22)
    cp.add_box("UpperHillDeck", (14.0, 32.5, 7.2), (38.0, 10.0, 4.2), (0, 0, 0), mat_earth, c_bck, bevel=0.12)
    # Stone stair climbing up the central earth bastion to the upper watch-shed!
    for st in range(10):
        cp.add_box(f"UpperStair_{st}", (5.2, 24.0 + st * 0.45, 5.2 + st * 0.38), (2.6, 0.48, 0.38), (0, 0, 0), mat_stone, c_bck, bevel=0.025)

    # 2. HERO FOREGROUND & MIDGROUND BRONZE CASTINGS, SLEEPER LOGS & HOIST CRANES
    # (A) Foreground-left & mid-left piles of shattered burnt-terracotta clay outer mold shards!
    build_mold_shard_pile("HeroShardPile_FG", -5.2, -2.4, 0.0, 2.45, 26, mat_shard, mat_rubble, c_shd, rng)
    build_mold_shard_pile("HeroShardPile_ML", -7.8,  5.2, 0.0, 2.25, 20, mat_shard, mat_rubble, c_shd, rng)
    cp.build_woven_basket("ShardBasket_1", (-2.6, -2.0, 0.0), 0.56, 0.48, mat_rope, mat_shard, c_shd, filled=True)
    cp.build_woven_basket("ShardBasket_2", (-1.8,  4.8, 0.0), 0.48, 0.42, mat_rope, mat_shard, c_shd, filled=True)
    build_wheelbarrow("Cart_ML", (-10.4, 3.2, 0.0), 22.0, mat_wood, mat_bark, c_shd)

    # (B) Mid-left upright sculpted bronze Bo-bell on chiseled stone block
    cp.add_box("LeftBellPlinth", (-5.1, 4.2, 0.32), (1.85, 1.55, 0.65), (0, 0, 10), mat_plinth, c_brz, bevel=0.06)
    build_hero_bo_bell("HeroBell_LeftUpright", (-5.1, 4.2, 0.64), 1.02, (0, 0, -18), mat_bronze, c_brz)
    for lx in (-4.4, -3.5):
        cp.add_cyl(f"LeftRollLog_{lx:.1f}", (lx, 1.6, 0.14), (lx + 1.2, 2.5, 0.14), 0.13, 0.12, mat_bark, c_brz, 9)

    # (C) CENTERPIECE: Colossal sculpted bronze Bo-bell lying horizontally across heavy peeled sleeper logs!
    for li, ly in enumerate((0.45, 1.35, 2.25)):
        cp.add_cyl(f"CenterSleeper_{li}", (-0.55, ly, 0.16), (3.45, ly + 0.55, 0.16), 0.17, 0.16, mat_bark, c_brz, 10)
    build_hero_bo_bell("HeroBell_CenterLying", (0.55, 1.55, 1.06), 1.38, (0, 86, 12), mat_bronze, c_brz)

    # (D) FOREGROUND-RIGHT: Massive sculpted bronze tripod Ding on chiseled stone slab + tools + wheelbarrow!
    cp.add_box("RightDingPlinth", (4.35, -1.65, 0.30), (2.35, 2.05, 0.62), (0, 0, -14), mat_plinth, c_brz, bevel=0.06)
    cp.build_hero_bronze_brazier("HeroDing_FG_Right", (4.35, -1.65, 0.60), 1.55, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)
    for li, off in enumerate((0.0, 0.38)):
        cp.add_cyl(f"RightLog_{li}", (5.65, -1.4 + off, 0.16), (7.65, -2.5 + off, 0.16), 0.16, 0.15, mat_bark, c_brz, 10)
    # Iron finishing hammers & stone whetstone resting on & beside the plinth
    cp.add_box("Whetstone_FG", (2.65, -2.55, 0.12), (0.68, 0.52, 0.24), (0, 0, 18), mat_plinth, c_shd, bevel=0.04)
    for hi, (hx, hy, hz, hyaw) in enumerate([(1.75, -2.25, 0.06, 35), (3.55, -2.35, 0.65, -22), (4.65, -2.45, 0.65, 42)]):
        cp.add_cyl(f"HammerHdl_{hi}", (hx - 0.32, hy, hz), (hx + 0.32, hy + 0.12, hz), 0.025, 0.024, mat_bark, c_shd, 6)
        cp.add_box(f"HammerHead_{hi}", (hx + 0.28, hy + 0.10, hz + 0.03), (0.14, 0.24, 0.12), (0, 0, hyaw), mat_iron, c_shd, bevel=0.015)
    build_wheelbarrow("Cart_FG_Right", (7.2, -3.9, 0.0), 148.0, mat_wood, mat_bark, c_shd)
    # Extra broken mold half & extra Ding on far right
    build_mold_shard_pile("RightMoldPile", 8.2, 1.2, 0.0, 1.35, 10, mat_shard, mat_rubble, c_shd, rng)
    cp.build_hero_bronze_brazier("FarRightDing", (10.6, 6.4, 0.0), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)

    # (E) TWIN MID-BACK TIMBER A-FRAME HOIST CRANES SUSPENDING BRONZE BELLS!
    h1 = build_aframe_hoist("HoistCrane_L", -0.6, 8.2, 0.0, -16.0, mat_bark, mat_wood, mat_rope, c_brz)
    for li in range(3):
        cp.add_cyl(f"HoistL_Log_{li}", (-1.8, 7.6 + li * 0.45, 0.13), (0.6, 7.6 + li * 0.45, 0.13), 0.13, 0.12, mat_bark, c_brz, 8)
    build_hero_bo_bell("HeroBell_HoistL", (-0.85, 8.3, 1.15), 1.05, (0, 72, -25), mat_bronze, c_brz)

    h2 = build_aframe_hoist("HoistCrane_R",  6.8, 7.2, 0.0,  18.0, mat_bark, mat_wood, mat_rope, c_brz)
    build_hero_bo_bell("HeroBell_HoistR", (6.95, 7.55, 0.95), 1.08, (0, 0, 12), mat_bronze, c_brz)

    # Warm foundry braziers & background Ding on lower yard (smoke=False -> zero fireflies)
    cp.build_hero_bronze_brazier("BackYardDing", (1.6, 9.6, 0.0), 1.02, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("YardBraz_1", (3.6, 8.6, 0.0), 0.72, mat_bronze, mat_char, mat_flame, mat_smoke, c_brz, rng, lit=True, smoke=False)

    # 3. UPPER TERRACE SHAGGY-THATCH WORK SHEDS, 2 BLAZING BLAST FURNACES & HILLTOP WATCH SHED!
    cp.build_zhou_timber_shed("UpperShed_Left",  (-9.6, 17.5, 2.0), 11.8, 5.8, 3.65, 3.65, -8.0, mat_bark, mat_thatch, mat_stone, c_bck, n_cols_x=5, gable=True, ridge_h=1.95)
    cp.build_zhou_timber_shed("UpperShed_Mid",   ( 5.8, 18.8, 2.0),  7.8, 4.6, 3.15, 3.15,  0.0, mat_bark, mat_thatch, mat_stone, c_bck, n_cols_x=4, gable=True, ridge_h=1.65)
    cp.build_zhou_timber_shed("UpperShed_Right", (17.2, 16.5, 2.0),  8.8, 5.2, 3.45, 3.45, 12.0, mat_bark, mat_thatch, mat_stone, c_bck, n_cols_x=4, gable=True, ridge_h=1.80)
    cp.build_zhou_timber_shed("HilltopWatchShed",( 6.5, 29.8, 9.3),  6.6, 4.2, 2.75, 2.75,  0.0, mat_bark, mat_thatch, mat_stone, c_bck, n_cols_x=3, gable=True, ridge_h=1.45)

    for fi, (fx, fy) in enumerate([(0.6, 18.2), (11.2, 17.8)]):
        cp.add_cyl(f"FurnBase_{fi}", (fx, fy, 1.95), (fx, fy, 2.65), 1.48, 1.40, mat_stone, c_bck, 16)
        cp.add_cyl(f"FurnDome_{fi}", (fx, fy, 2.60), (fx, fy, 5.15), 1.35, 0.65, mat_kiln, c_bck, 16)
        cp.add_box(f"FurnFire_{fi}", (fx, fy - 1.05, 2.85), (0.82, 0.42, 0.85), (0, 0, 0), mat_molt, c_bck, bevel=0.03)
        cp.add_safe_point_light(f"FurnGlow_{fi}", (fx, fy - 1.75, 3.10), 820.0, (1.0, 0.40, 0.05), 0.65, c_bck)
        cp.build_hero_smoke_plume(f"FurnSmk_{fi}", (fx, fy, 5.05), (fx + 1.2, fy + 0.8, 12.2), 0.55, 2.15, c_bck, dark=0.22, density=0.38)

    # Terracotta jars, barrels & trees framing upper bastions
    for bi, (bx, by, bz) in enumerate([(-11.2, 13.5, 2.0), (-5.2, 14.5, 2.0), (12.8, 13.8, 2.0)]):
        cc0.spawn("barrel", f"TerrBarrel_{bi}", (bx, by, bz), scale=1.05, rot_deg=(0, 0, 25), col=c_bck)
    for ti, (k, loc, sc) in enumerate([("tree1", (-18.5, 23.5, 5.4), 2.5), ("tree2", (-2.2, 26.8, 5.8), 2.0),
                                       ("tree1", ( 16.5, 31.8, 9.2), 2.4), ("tree2", (24.0, 27.0, 6.0), 2.6)]):
        cc0.spawn(k, f"BgTree_{ti}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_bck)

    # 4. HERO CAMERA — Classic wide epic angle matching Z11 concept art!
    cam_d = bpy.data.cameras.new("Z11_HeroCam")
    cam_d.lens = 24.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("Z11_HeroCam", cam_d)
    cam_o.location = (-0.55, -10.4, 3.65)
    direction = Vector((0.85, 7.8, 1.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z11_铸后破范与粗修锉磨大场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z11_铸后破范与粗修锉磨大场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z11 v15 True Photogrammetry Cinema Mold-Breaking & Finishing Yard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z11_photoreal()
