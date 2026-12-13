# -*- coding: utf-8 -*-
"""
Z07 选泥淘沙与陶范制模大院 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代青铜铸坊“选泥淘沙 + 泥范雕花 + 烘范陶窑”全工序大院：
1. 【23mm 人眼低机位工坊院落构图】：
   - 前景右下：粗壮缠绳木柱挑檐大作坊木棚 + 沧桑厚木板制范长桌，满桌分瓣青铜鼎陶范（带内壁饕餮云雷浮雕纹）、编钟内范芯、陶碗范、刻刀与木凳；
   - 院心三级苔石淘泥沉淀水池（上池->中池->左下前景深石池）：浑浊泥浆水面倒映天光、两级跌水白沫瀑布、横架木水槽、前景苔石池沿摆放双圆木框细目淘泥筛与长木勺；
   - 院左：冒烟蹲踞式烤范小土窑 + 青铜鼎 + 长排茅草晒范木棚（满架未烧泥范、长木桌、大陶缸）；
   - 院后右：大型茅草烤范窑棚（两座拱门红火烘范窑、青铜鼎、劈柴、炭堆与飘渺淡烟）；
   - 背景高台：巍峨错落的周代版筑夯土高台城垣、中央石阶与两座高踞台顶的周代重木茅草敞亭！
2. 【零塑料感 / 零悬空 / 零火萤】：全 2K 实拍世界空间 BOX PBR + 湿润水洼反射 + 柔和无噪点窑烟。
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix, Euler

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
CC0_DIR   = os.path.join(BASE_DIR, "cc0_models")
HDRI_PATH = os.path.join(CC0_DIR, "overcast_soil_puresky_2k.exr")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_zhou_pbr_lib as lib
import m02_assets_detail as det


def make_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


_TEX_CACHE = {}
def get_disp_tex(name, ttype='CLOUDS', scale=0.30, depth=4):
    if name not in _TEX_CACHE:
        t = bpy.data.textures.new(name, type=ttype)
        t.noise_scale = scale
        if hasattr(t, "noise_depth"):
            t.noise_depth = depth
        _TEX_CACHE[name] = t
    return _TEX_CACHE[name]


def apply_weathering(obj, strength=0.04, subdiv=2, tex_name="Z07_Disp", ttype='CLOUDS', scale=0.28):
    if not obj or obj.type != 'MESH':
        return
    sub = obj.modifiers.new("SubdivW", 'SUBSURF')
    sub.subdivision_type = 'SIMPLE'
    sub.levels = subdiv
    sub.render_levels = subdiv
    disp = obj.modifiers.new("DisplaceW", 'DISPLACE')
    disp.texture = get_disp_tex(tex_name, ttype=ttype, scale=scale)
    disp.texture_coords = 'GLOBAL'
    disp.strength = strength
    disp.mid_level = 0.5


def add_safe_point_light(name, loc, energy, color, radius, col):
    ld = bpy.data.lights.new(name, type='POINT')
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    col.objects.link(lo)
    return lo


def _add_box_tex(nt, path, cs, vec_out, blend=0.25):
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = lib.load_img(path, cs)
    tex.projection = 'BOX'
    tex.projection_blend = blend
    nt.links.new(vec_out, tex.inputs["Vector"])
    return tex


def add_cyl(name, p1, p2, r1, r2, mat, col, segs=10):
    v1, v2 = Vector(p1), Vector(p2)
    dv = v2 - v1
    L = dv.length
    if L < 1e-4:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (v1 + v2) * 0.5
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    col.objects.link(o)
    return o


# ==============================================================================
# 1. 阴云湿润大院天光 + Blender 5.1 Mist & Fog Glow 合成
# ==============================================================================
def setup_z07_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z07_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.38

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(120.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.20
        hsv.inputs["Value"].default_value = 0.94
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.30
        tint.inputs[7].default_value = (0.68, 0.72, 0.72, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.68, 0.72, 0.72, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 柔和阴天漫射主光（左前上方斜照，勾勒夯土高台与右前陶范浮雕立体感）
    sd = bpy.data.lights.new("Z07_OvercastSun", type='SUN')
    sd.energy = 1.55
    sd.angle = math.radians(26.0)
    sd.color = (0.95, 0.94, 0.90)
    so = bpy.data.objects.new("Z07_OvercastSun", sd)
    so.rotation_euler = (math.radians(48.0), math.radians(16.0), math.radians(-38.0))
    scene.collection.objects.link(so)

    # 前景右棚下柔和天光漫反射补光（让陶范细纹清晰锐利）
    ad = bpy.data.lights.new("Z07_PorchBounce", type='AREA')
    ad.energy = 115.0
    ad.shape = 'RECTANGLE'
    ad.size = 3.2
    ad.size_y = 2.6
    ad.color = (0.88, 0.90, 0.92)
    ao = bpy.data.objects.new("Z07_PorchBounce", ad)
    ao.location = (1.6, -6.2, 2.65)
    ao.rotation_euler = (math.radians(48.0), math.radians(-18.0), math.radians(-42.0))
    ao.visible_camera = False
    ao.visible_glossy = False
    ao.visible_volume_scatter = False
    scene.collection.objects.link(ao)

    # 左晒范长棚内柔和天光漫射补光（让陶范架与木桌清晰透亮、绝不死黑）
    ad2 = bpy.data.lights.new("Z07_LeftShedFill", type='AREA')
    ad2.energy = 110.0
    ad2.shape = 'RECTANGLE'
    ad2.size = 5.5
    ad2.size_y = 2.4
    ad2.color = (0.84, 0.87, 0.88)
    ao2 = bpy.data.objects.new("Z07_LeftShedFill", ad2)
    ao2.location = (-3.2, 3.6, 2.2)
    ao2.rotation_euler = (math.radians(72.0), math.radians(0.0), math.radians(90.0))
    ao2.visible_camera = False
    ao2.visible_glossy = False
    ao2.visible_volume_scatter = False
    scene.collection.objects.link(ao2)

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = 128
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.015
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPTIX'
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 0.95
    scene.cycles.volume_max_steps = 64
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 94
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.08

    vl = scene.view_layers[0]
    vl.use_pass_mist = True
    scene.world.mist_settings.use_mist = True
    scene.world.mist_settings.start = 18.0
    scene.world.mist_settings.depth = 65.0
    scene.world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z07_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    scene.compositing_node_group = ng
    cnt, cl = ng.nodes, ng.links
    rl = cnt.new("CompositorNodeRLayers")
    out_n = cnt.new("NodeGroupOutput")

    m_mul = cnt.new("ShaderNodeMath")
    m_mul.operation = 'MULTIPLY'
    m_mul.inputs[1].default_value = 0.36
    cl.new(rl.outputs["Mist"], m_mul.inputs[0])

    m_mix = cnt.new("ShaderNodeMix")
    m_mix.data_type = 'RGBA'
    m_mix.inputs[7].default_value = (0.68, 0.72, 0.72, 1.0)
    cl.new(m_mul.outputs["Value"], m_mix.inputs["Factor"])
    cl.new(rl.outputs["Image"], m_mix.inputs[6])

    final_out = m_mix.outputs[2]
    try:
        gl = cnt.new("CompositorNodeGlare")
        if "Type" in gl.inputs: gl.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in gl.inputs: gl.inputs["Threshold"].default_value = 1.40
        if "Strength" in gl.inputs: gl.inputs["Strength"].default_value = 0.25
        if "Size" in gl.inputs: gl.inputs["Size"].default_value = 0.65
        cl.new(m_mix.outputs[2], gl.inputs["Image"])
        final_out = gl.outputs["Image"]
    except Exception:
        pass
    cl.new(final_out, out_n.inputs["Image"])


# ==============================================================================
# 2. 世界空间 BOX 2K PBR 材质矩阵
# ==============================================================================
def make_wet_courtyard_mud_mat():
    """潮湿淘泥院落地面（brown_mud_02 + brown_mud_rocks_01 + 强烈明镜雨水洼反射！）"""
    m = bpy.data.materials.new("Z07_WetYardMud")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.54
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (0.68, 0.68, 0.68)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])

    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_02", "Diffuse.jpg"), 'sRGB', mp1.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_rocks_01", "Diffuse.jpg"), 'sRGB', mp2.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.48
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.56
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
    tint.inputs[7].default_value = (0.76, 0.66, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 明显湿漉水洼反光区（粗糙度 0.05..0.88）
    ns_p = nt.nodes.new("ShaderNodeTexNoise")
    ns_p.inputs["Scale"].default_value = 0.58
    ns_p.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns_p.inputs["Vector"])

    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.42
    cr_r.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1.0)
    cr_r.color_ramp.elements[1].position = 0.54
    cr_r.color_ramp.elements[1].color = (0.86, 0.86, 0.86, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    # 水洼处微压暗以增强天空倒影
    cr_d = nt.nodes.new("ShaderNodeValToRGB")
    cr_d.color_ramp.elements[0].position = 0.42
    cr_d.color_ramp.elements[0].color = (0.52, 0.50, 0.46, 1.0)
    cr_d.color_ramp.elements[1].position = 0.54
    cr_d.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_d.inputs["Fac"])
    mix_p = nt.nodes.new("ShaderNodeMix")
    mix_p.data_type = 'RGBA'
    mix_p.blend_type = 'MULTIPLY'
    mix_p.inputs["Factor"].default_value = 0.85
    nt.links.new(tint.outputs[2], mix_p.inputs[6])
    nt.links.new(cr_d.outputs["Color"], mix_p.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(mix_p.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # 干泥凹凸、水洼平滑如镜
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    mul_b = nt.nodes.new("ShaderNodeMath")
    mul_b.operation = 'MULTIPLY'
    nt.links.new(bw.outputs["Val"], mul_b.inputs[0])
    nt.links.new(cr_r.outputs["Color"], mul_b.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.65
    bp.inputs["Distance"].default_value = 0.035
    nt.links.new(mul_b.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_silty_clay_water_mat():
    """浑浊赭黄淘泥沉淀池水（高度镜面反射阴天天光 + 细微水流涟漪 + 泥浆微浊色调）"""
    m = bpy.data.materials.new("Z07_SiltyClayWater")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.68
    bsdf.inputs["Roughness"].default_value = 0.06
    bsdf.inputs["Coat Weight"].default_value = 0.65
    bsdf.inputs["Coat Roughness"].default_value = 0.03

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns_c = nt.nodes.new("ShaderNodeTexNoise")
    ns_c.inputs["Scale"].default_value = 1.4
    ns_c.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns_c.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.145, 0.112, 0.072, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (0.235, 0.185, 0.122, 1.0)
    nt.links.new(ns_c.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 细微水波涟漪法线
    ns_w = nt.nodes.new("ShaderNodeTexNoise")
    ns_w.inputs["Scale"].default_value = 5.5
    ns_w.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns_w.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.055
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(ns_w.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_waterfall_foam_mat():
    """跌水溢流泥浆白沫瀑布（顺流竖向条纹 + 浑浊白沫光泽）"""
    m = bpy.data.materials.new("Z07_WaterfallFoam")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Specular IOR Level"].default_value = 0.55

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (4.5, 4.5, 1.0)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30
    cr.color_ramp.elements[0].color = (0.28, 0.23, 0.16, 1.0)
    cr.color_ramp.elements[1].position = 0.68
    cr.color_ramp.elements[1].color = (0.64, 0.60, 0.52, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mossy_curb_stone_mat():
    """湿润苔藓淘泥池石砌池壁（mossy_stone_wall + lichen_rock + 潮湿苔绿浸润！）"""
    m = bpy.data.materials.new("Z07_MossyPoolStone")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.32
    bsdf.inputs["Roughness"].default_value = 0.78
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.72, 0.72, 0.72)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "mossy_stone_wall", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_l = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "lichen_rock", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.48
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_l.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.52
    hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])

    # 局部青苔滋生斑块
    ns_m = nt.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 1.6
    ns_m.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns_m.inputs["Vector"])
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.52
    cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_m.color_ramp.elements[1].position = 0.74
    cr_m.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    nt.links.new(ns_m.outputs["Fac"], cr_m.inputs["Fac"])
    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = 'RGBA'
    mix_moss.inputs[7].default_value = (0.095, 0.135, 0.062, 1.0)
    nt.links.new(cr_m.outputs["Color"], mix_moss.inputs["Factor"])
    nt.links.new(hsv.outputs["Color"], mix_moss.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.9
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_moss.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.15
    bp.inputs["Distance"].default_value = 0.048
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_rammed_earth_mat():
    """巍峨周代版筑夯土高台（清晰水平夯层 + 暖黄土色调 + 侵蚀裂隙）"""
    m = bpy.data.materials.new("Z07_RammedEarth")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.93
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.34, 0.34, 0.52)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "sandstone_cracks", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "clay_plaster", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.45
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_c.outputs["Color"], mix0.inputs[7])

    mp_str = nt.nodes.new("ShaderNodeMapping")
    mp_str.inputs["Scale"].default_value = (0.04, 0.04, 2.5)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise")
    ns_str.inputs["Scale"].default_value = 1.6
    ns_str.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.28
    cr_str.color_ramp.elements[0].color = (0.62, 0.50, 0.35, 1.0)
    cr_str.color_ramp.elements[1].position = 0.74
    cr_str.color_ramp.elements[1].color = (1.06, 0.92, 0.72, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.52
    hsv.inputs["Value"].default_value = 0.66
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6])
    nt.links.new(cr_str.outputs["Color"], mix_c.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 0.88
    b1.inputs["Distance"].default_value = 0.065
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = 0.62
    b2.inputs["Distance"].default_value = 0.045
    nt.links.new(ns_str.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_clay_mold_mat(name="Z07_ClayMold", val=0.68, carved=False):
    """精细陶范泥坯材质（clay_plaster 细密温润陶土 + 可选云雷饕餮暗纹凹凸！）"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.86
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 2.2)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "clay_plaster", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.44
    hsv.inputs["Value"].default_value = val
    nt.links.new(a_c.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.78
    tint.inputs[7].default_value = (0.86, 0.72, 0.54, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.35
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_c.outputs["Color"], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 0.45
    b1.inputs["Distance"].default_value = 0.012
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])

    if carved:
        # 细腻雅致的周代云雷饕餮阴刻浮雕（精致浅浮雕凹凸，绝不画成斑马纹！）
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = 'BANDS'
        wv.bands_direction = 'Z'
        wv.inputs["Scale"].default_value = 7.5
        wv.inputs["Distortion"].default_value = 4.2
        wv.inputs["Detail"].default_value = 3.5
        nt.links.new(geom.outputs["Position"], wv.inputs["Vector"])
        b2 = nt.nodes.new("ShaderNodeBump")
        b2.inputs["Strength"].default_value = 0.28
        b2.inputs["Distance"].default_value = 0.005
        nt.links.new(wv.outputs["Fac"], b2.inputs["Height"])
        nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
        nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(b1.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wood_mat(name, folder="rough_wood", val=0.45, sat=0.46, tint_rgb=(0.76, 0.66, 0.54), scale=0.82):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.86
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_w = _add_box_tex(nt, os.path.join(lib.TEX_AAA, folder, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(a_w.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.78
    tint.inputs[7].default_value = (*tint_rgb, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.7
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_w.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.95
    bp.inputs["Distance"].default_value = 0.028
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    """明亮自然的风化芦苇茅草屋顶（绝不发黑，清晰展现枯苇质感与压草木杆！）"""
    m = bpy.data.materials.new("Z07_ReedThatch")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.93

    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns_w = nt.nodes.new("ShaderNodeTexNoise")
    ns_w.inputs["Scale"].default_value = 0.75
    ns_w.inputs["Detail"].default_value = 4.0
    nt.links.new(geom.outputs["Position"], ns_w.inputs["Vector"])

    mix_uv = nt.nodes.new("ShaderNodeMix")
    mix_uv.data_type = 'VECTOR'
    mix_uv.inputs["Factor"].default_value = 0.07
    nt.links.new(tc.outputs["UV"], mix_uv.inputs[4])
    nt.links.new(ns_w.outputs["Color"], mix_uv.inputs[5])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(90.0))
    mp.inputs["Scale"].default_value = (3.4, 2.2, 1.0)
    nt.links.new(mix_uv.outputs[1], mp.inputs["Vector"])

    a_r = nt.nodes.new("ShaderNodeTexImage")
    a_r.image = lib.load_img(os.path.join(lib.TEX_AAA, "reed_roof_04", "Diffuse.jpg"), 'sRGB')
    nt.links.new(mp.outputs["Vector"], a_r.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.42
    hsv.inputs["Value"].default_value = 1.12
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.55
    tint.inputs[7].default_value = (0.96, 0.87, 0.70, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.75
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.56
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_r.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.45
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_fire_mat(strength=18.0):
    m = bpy.data.materials.new("Z07_KilnFire")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.5
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.75, 0.14, 0.01, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (1.0, 0.52, 0.10, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_soft_smoke_mat(name="Z07_SoftSmoke", col=(0.74, 0.76, 0.78), density=0.30):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*col, 1.0)
    pv.inputs["Anisotropy"].default_value = 0.40

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"])
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'QUADRATIC_SPHERE'
    nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.55
    ns.inputs["Detail"].default_value = 3.5
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul1.inputs[0])
    nt.links.new(cr.outputs["Color"], mul1.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = 'MULTIPLY'
    mul2.inputs[1].default_value = density
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(mul2.outputs["Value"], pv.inputs["Density"])
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    return m


def make_dark_iron_mat():
    m = bpy.data.materials.new("Z07_DarkIron")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.055, 0.052, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.78
    bsdf.inputs["Roughness"].default_value = 0.58
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ==============================================================================
# 3. 三级苔石淘泥沉淀池 + 跌水瀑布 + 木水槽 + 淘泥筛
# ==============================================================================
def build_stone_curb_wall(name, p0, p1, z_bot, height, thick, mat_stone, col, rng, n_blocks=None):
    """由一块块错缝粗凿青石砌成的淘泥池壁（风化起伏 + 砖缝 AO！）"""
    v0, v1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    dv = v1 - v0
    L = dv.length
    if L < 0.2:
        return
    ang = math.atan2(dv.y, dv.x)
    nb = n_blocks if n_blocks else max(2, int(L / 0.85))
    bl = L / nb
    for i in range(nb):
        t = (i + 0.5) / nb
        pos = v0.lerp(v1, t)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(bl * 0.96, thick * rng.uniform(0.92, 1.08), height * rng.uniform(0.94, 1.06)), verts=bm.verts)
        m = bpy.data.meshes.new(f"{name}_B{i}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"{name}_B{i}", m)
        o.location = (pos.x, pos.y, z_bot + height * 0.5)
        o.rotation_euler = (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), ang + rng.uniform(-0.025, 0.025))
        o.data.materials.append(mat_stone)
        apply_weathering(o, strength=0.042, subdiv=2, tex_name="Z07_CurbDisp", scale=0.35)
        col.objects.link(o)


def build_wooden_sluice(name, loc, length, width, yaw_deg, pitch_deg, mat_wood, mat_water, col):
    """木板导泥水槽（底板+两侧高挡板+横档+流淌泥水）"""
    cx, cy, cz = loc
    rot_m = Euler((math.radians(pitch_deg), 0, math.radians(yaw_deg)), 'XYZ').to_matrix().to_4x4()
    base = Vector((cx, cy, cz))

    bm = bmesh.new()
    for p_loc, p_sc in [
        ((0, 0, 0.04), (width, length, 0.05)),
        ((-width * 0.48, 0, 0.19), (0.055, length, 0.28)),
        ((width * 0.48, 0, 0.19), (0.055, length, 0.28)),
        ((0, -length * 0.32, 0.30), (width + 0.08, 0.06, 0.05)),
        ((0, length * 0.32, 0.30), (width + 0.08, 0.06, 0.05)),
    ]:
        r = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=p_sc, verts=r["verts"])
        bmesh.ops.translate(bm, vec=p_loc, verts=r["verts"])
    m = bpy.data.meshes.new(f"{name}_Wood")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Wood", m)
    o.matrix_world = Matrix.Translation(base) @ rot_m
    o.data.materials.append(mat_wood)
    col.objects.link(o)

    # 槽内流动泥水
    bm_w = bmesh.new()
    bmesh.ops.create_cube(bm_w, size=1.0)
    bmesh.ops.scale(bm_w, vec=(width - 0.08, length * 0.96, 0.06), verts=bm_w.verts)
    bmesh.ops.translate(bm_w, vec=(0, 0, 0.12), verts=bm_w.verts)
    mw = bpy.data.meshes.new(f"{name}_Flow")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new(f"{name}_Flow", mw)
    ow.matrix_world = Matrix.Translation(base) @ rot_m
    ow.data.materials.append(mat_water)
    col.objects.link(ow)


def build_settling_pools(col, mat_stone, mat_water, mat_foam, mat_wood, mat_wicker, rng):
    """核心地标：3 级跌水苔石淘泥沉淀池（上池 -> 中宽池 -> 前景左深池）"""
    # 1. 上级后池（X=-1.4..3.2, Y=4.8..8.2, 石壁高 0.92m, 水位 0.78m）
    build_stone_curb_wall("PoolTop_N", (-1.4, 8.2), (3.2, 8.2), -0.08, 0.98, 0.58, mat_stone, col, rng)
    build_stone_curb_wall("PoolTop_E", (3.2, 4.8), (3.2, 8.2), -0.08, 0.98, 0.58, mat_stone, col, rng)
    build_stone_curb_wall("PoolTop_W", (-1.4, 4.8), (-1.4, 8.2), -0.08, 0.98, 0.58, mat_stone, col, rng)
    # 前缘留出溢流缺口（X=0.4..1.3）供跌水瀑布倾泻而下！
    build_stone_curb_wall("PoolTop_SL", (-1.4, 4.8), (0.4, 4.8), -0.08, 0.98, 0.58, mat_stone, col, rng)
    build_stone_curb_wall("PoolTop_SR", (1.3, 4.8), (3.2, 4.8), -0.08, 0.98, 0.58, mat_stone, col, rng)
    build_stone_curb_wall("PoolTop_Weir", (0.4, 4.8), (1.3, 4.8), -0.08, 0.72, 0.56, mat_stone, col, rng, n_blocks=2)

    # 上池泥浆水面
    bm_w1 = bmesh.new()
    bmesh.ops.create_grid(bm_w1, x_segments=10, y_segments=10, size=1.0)
    bmesh.ops.scale(bm_w1, vec=(2.3, 1.7, 1.0), verts=bm_w1.verts)
    mw1 = bpy.data.meshes.new("PoolTop_Water")
    bm_w1.to_mesh(mw1)
    bm_w1.free()
    ow1 = bpy.data.objects.new("PoolTop_Water", mw1)
    ow1.location = (0.9, 6.5, 0.76)
    ow1.data.materials.append(mat_water)
    col.objects.link(ow1)

    # 上->中跌水白沫瀑布曲面
    bm_f1 = bmesh.new()
    for iy in range(7):
        t = iy / 6.0
        wy = 4.9 - t * 0.72
        wz = 0.76 - (t ** 1.6) * 0.42
        bm_f1.verts.new((0.46, wy, wz))
        bm_f1.verts.new((1.24, wy, wz))
    bm_f1.verts.ensure_lookup_table()
    for iy in range(6):
        v = bm_f1.verts
        f = bm_f1.faces.new((v[iy * 2], v[iy * 2 + 1], v[(iy + 1) * 2 + 1], v[(iy + 1) * 2]))
        f.smooth = True
    mf1 = bpy.data.meshes.new("Waterfall_TopToMid")
    bm_f1.to_mesh(mf1)
    bm_f1.free()
    of1 = bpy.data.objects.new("Waterfall_TopToMid", mf1)
    of1.data.materials.append(mat_foam)
    col.objects.link(of1)

    # 2. 中级大沉淀池（斜向伸展 X=-4.6..1.8, Y=-2.6..4.8，矮苔石池沿高 0.44m，水位 0.30m）
    # 分两阶（后中阶 Y=1.2..4.8 水位 0.34m，前中阶 Y=-2.8..1.2 水位 0.16m，中间再跌一次水！）
    build_stone_curb_wall("PoolMid_W", (-3.8, -2.8), (-1.4, 4.8), -0.10, 0.48, 0.52, mat_stone, col, rng)
    build_stone_curb_wall("PoolMid_E", (0.2, -2.8), (2.2, 4.8), -0.10, 0.48, 0.52, mat_stone, col, rng)
    build_stone_curb_wall("PoolMid_S", (-3.8, -2.8), (0.2, -2.8), -0.10, 0.44, 0.52, mat_stone, col, rng)
    # 中间跌水石槛（Y=1.0）
    build_stone_curb_wall("PoolMid_DivL", (-2.6, 1.0), (-1.2, 1.0), -0.10, 0.42, 0.44, mat_stone, col, rng)
    build_stone_curb_wall("PoolMid_DivR", (-0.1, 1.0), (1.3, 1.0), -0.10, 0.42, 0.44, mat_stone, col, rng)

    def _add_water_quad(wname, p_sw, p_se, p_ne, p_nw, wz):
        """严格按石池内壁四拐角生成泥水曲面，绝不外溢穿模！"""
        bm_w = bmesh.new()
        nx, ny = 8, 8
        verts = []
        for iy in range(ny + 1):
            ty = iy / ny
            p_l = Vector(p_sw).lerp(Vector(p_nw), ty)
            p_r = Vector(p_se).lerp(Vector(p_ne), ty)
            row = []
            for ix in range(nx + 1):
                tx = ix / nx
                p = p_l.lerp(p_r, tx)
                row.append(bm_w.verts.new((p.x, p.y, wz)))
            verts.append(row)
        for iy in range(ny):
            for ix in range(nx):
                f = bm_w.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))
                f.smooth = True
        mw = bpy.data.meshes.new(wname)
        bm_w.to_mesh(mw)
        bm_w.free()
        ow = bpy.data.objects.new(wname, mw)
        ow.data.materials.append(mat_water)
        col.objects.link(ow)

    # 后中阶水面（精确贴合 W/E/Div 内沿）与前中阶水面（绝无三角穿出！）
    _add_water_quad("PoolMid_Water_Back", (-2.45, 1.05), (1.05, 1.05), (2.05, 4.75), (-1.25, 4.75), 0.34)
    _add_water_quad("PoolMid_Water_Front", (-3.65, -2.65), (0.05, -2.65), (1.05, 0.95), (-2.45, 0.95), 0.16)

    # 中阶中央小瀑布（参考图正中偏左非常吸睛的白沫跌水！）
    bm_f2 = bmesh.new()
    for iy in range(6):
        t = iy / 5.0
        wy = 1.15 - t * 0.55
        wz = 0.34 - (t ** 1.5) * 0.19
        bm_f2.verts.new((-1.25, wy, wz))
        bm_f2.verts.new((-0.05, wy, wz))
    bm_f2.verts.ensure_lookup_table()
    for iy in range(5):
        v = bm_f2.verts
        f = bm_f2.faces.new((v[iy * 2], v[iy * 2 + 1], v[(iy + 1) * 2 + 1], v[(iy + 1) * 2]))
        f.smooth = True
    mf2 = bpy.data.meshes.new("Waterfall_MidStep")
    bm_f2.to_mesh(mf2)
    bm_f2.free()
    of2 = bpy.data.objects.new("Waterfall_MidStep", mf2)
    of2.data.materials.append(mat_foam)
    col.objects.link(of2)

    # 两座架在石池沿上的木导泥水槽（左槽+右槽，参考图标志性道具！）
    build_wooden_sluice("Sluice_Left", (-2.6, 1.4, 0.36), 1.55, 0.52, -72, 6, mat_wood, mat_water, col)
    build_wooden_sluice("Sluice_Right", (0.85, 0.45, 0.36), 1.65, 0.50, 68, -7, mat_wood, mat_water, col)

    # 3. 前景左下厚重苔石洗泥深池（精确闭合四边 + 内嵌水面，绝不穿出三角翼！）
    build_stone_curb_wall("PoolFG_Front", (-6.8, -6.8), (-2.3, -5.2), -0.12, 0.92, 0.72, mat_stone, col, rng)
    build_stone_curb_wall("PoolFG_Right", (-2.3, -5.2), (-3.4, -2.5), -0.12, 0.88, 0.68, mat_stone, col, rng)
    build_stone_curb_wall("PoolFG_Back", (-6.8, -3.4), (-3.4, -2.5), -0.12, 0.86, 0.65, mat_stone, col, rng)
    build_stone_curb_wall("PoolFG_Left", (-6.8, -6.8), (-6.8, -3.4), -0.12, 0.88, 0.65, mat_stone, col, rng)
    # 池内分隔矮石堰
    build_stone_curb_wall("PoolFG_MidWeir", (-6.5, -4.7), (-3.0, -3.7), -0.12, 0.64, 0.42, mat_stone, col, rng)

    _add_water_quad("PoolFG_Water", (-6.55, -6.50), (-2.55, -5.08), (-3.52, -2.72), (-6.55, -3.55), 0.62)

    # 前景苔石池沿上放置两只标志性圆木框淘泥筛 + 长柄淘泥木勺 + 靠池木桨！
    for idx, (sx, sy, sz, rad) in enumerate([(-3.9, -5.65, 0.86, 0.34), (-3.15, -5.25, 0.86, 0.31)]):
        # 圆形弯木筛框（空心圆环）
        bm_s = bmesh.new()
        segs = 22
        r_out, r_in, h = rad, rad - 0.035, 0.11
        for i in range(segs):
            th0 = 2 * math.pi * i / segs
            th1 = 2 * math.pi * ((i + 1) % segs) / segs
            for r_a, r_b in [(r_out, r_out), (r_in, r_in)]:
                v0 = bm_s.verts.new((r_a * math.cos(th0), r_a * math.sin(th0), 0))
                v1 = bm_s.verts.new((r_b * math.cos(th1), r_b * math.sin(th1), 0))
                v2 = bm_s.verts.new((r_b * math.cos(th1), r_b * math.sin(th1), h))
                v3 = bm_s.verts.new((r_a * math.cos(th0), r_a * math.sin(th0), h))
                bm_s.faces.new((v0, v1, v2, v3))
        ms = bpy.data.meshes.new(f"FG_ClaySieve_{idx}")
        bm_s.to_mesh(ms)
        bm_s.free()
        osv = bpy.data.objects.new(f"FG_ClaySieve_{idx}", ms)
        osv.location = (sx, sy, sz)
        osv.data.materials.append(mat_wood)
        col.objects.link(osv)
        # 细目竹丝筛网底
        bm_m = bmesh.new()
        bmesh.ops.create_cone(bm_m, cap_ends=True, cap_tris=False, segments=18, radius1=r_in, radius2=r_in, depth=0.015)
        mm = bpy.data.meshes.new(f"FG_SieveMesh_{idx}")
        bm_m.to_mesh(mm)
        bm_m.free()
        om = bpy.data.objects.new(f"FG_SieveMesh_{idx}", mm)
        om.location = (sx, sy, sz + 0.03)
        om.data.materials.append(mat_wicker)
        col.objects.link(om)

    # 长柄木勺斜搭在第二个筛子上
    add_cyl("FG_LadleHandle", (-3.15, -5.25, 0.94), (-2.15, -4.65, 1.06), 0.022, 0.018, mat_wood, col, 7)
    # 左池靠立大木搅泥桨
    add_cyl("FG_PaddleShaft", (-5.5, -3.9, 0.58), (-6.3, -3.5, 1.82), 0.028, 0.026, mat_wood, col, 7)
    bm_pd = bmesh.new()
    bmesh.ops.create_cube(bm_pd, size=1.0)
    bmesh.ops.scale(bm_pd, vec=(0.28, 0.04, 0.44), verts=bm_pd.verts)
    mpd = bpy.data.meshes.new("FG_PaddleBlade")
    bm_pd.to_mesh(mpd)
    bm_pd.free()
    opd = bpy.data.objects.new("FG_PaddleBlade", mpd)
    opd.location = (-5.4, -3.95, 0.58)
    opd.rotation_euler = (math.radians(24), math.radians(-26), math.radians(18))
    opd.data.materials.append(mat_wood)
    col.objects.link(opd)


# ==============================================================================
# 4. 重型周代茅草制范大棚（含粗缠绳立柱、挑檐斜椽、明亮枯苇屋顶与高台敞亭！）
# ==============================================================================
def build_zhou_pavilion_or_shed(name, loc, width, depth, h_front, h_back, yaw_deg,
                                mat_wood, mat_thatch, mat_stone, mat_rope, col, rng,
                                gable=False, rope_wrap=False):
    """
    真实周代木构架棚/高台敞亭：
    - gable=False: 单坡大挑檐（h_front 低、h_back 高则坡面朝向镜头，明亮展示顺坡芦苇纹理！）
    - gable=True : 双坡悬山顶（高台敞亭、后院窑棚）
    """
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    hw, hd = width * 0.5, depth * 0.5
    n_cols = max(2, int(width / 2.9) + 1)
    xs = [(-hw + 0.25) + (width - 0.50) * i / (n_cols - 1) for i in range(n_cols)]

    for ix, px in enumerate(xs):
        for iy, (py, ph) in enumerate([(-hd + 0.25, h_front), (hd - 0.25, h_back)]):
            # 石柱础
            bm_s = bmesh.new()
            bmesh.ops.create_cone(bm_s, cap_ends=True, cap_tris=False, segments=8, radius1=0.22, radius2=0.19, depth=0.22)
            ms = bpy.data.meshes.new(f"{name}_Base_{ix}_{iy}")
            bm_s.to_mesh(ms)
            bm_s.free()
            so = bpy.data.objects.new(f"{name}_Base_{ix}_{iy}", ms)
            so.location = to_w(px, py, 0.08)
            so.data.materials.append(mat_stone)
            col.objects.link(so)

            # 粗壮木立柱
            r_col = 0.145 if rope_wrap else 0.115
            add_cyl(f"{name}_Post_{ix}_{iy}", to_w(px, py, 0.0), to_w(px, py, ph), r_col, r_col * 0.90, mat_wood, col, 10)

            # 标志性粗麻绳多圈缠绕立柱（前景右主柱还原参考图高光细节！）
            if rope_wrap and iy == 0:
                for rk in range(5):
                    rz = ph * 0.54 + rk * 0.042
                    bm_r = bmesh.new()
                    segs = 18
                    tr = r_col + 0.018
                    tube = 0.022
                    rings = []
                    for s in range(segs):
                        th = 2 * math.pi * s / segs
                        c_p = Vector((tr * math.cos(th), tr * math.sin(th), 0))
                        rad_v = Vector((math.cos(th), math.sin(th), 0))
                        rv = []
                        for j in range(6):
                            ph_j = 2 * math.pi * j / 6
                            rv.append(bm_r.verts.new(c_p + rad_v * (tube * math.cos(ph_j)) + Vector((0, 0, tube * math.sin(ph_j)))))
                        rings.append(rv)
                    for s in range(segs):
                        ns = (s + 1) % segs
                        for j in range(6):
                            nj = (j + 1) % 6
                            bm_r.faces.new((rings[s][j], rings[ns][j], rings[ns][nj], rings[s][nj]))
                    mr = bpy.data.meshes.new(f"{name}_Rope_{ix}_{rk}")
                    bm_r.to_mesh(mr)
                    bm_r.free()
                    ro = bpy.data.objects.new(f"{name}_Rope_{ix}_{rk}", mr)
                    ro.location = to_w(px, py, rz)
                    ro.data.materials.append(mat_rope)
                    col.objects.link(ro)

            # 双向斜撑雀替
            if ix < n_cols - 1:
                add_cyl(f"{name}_BrR_{ix}_{iy}", to_w(px, py, ph - 0.72), to_w(px + 0.72, py, ph - 0.04), 0.068, 0.064, mat_wood, col, 7)
            if ix > 0:
                add_cyl(f"{name}_BrL_{ix}_{iy}", to_w(px, py, ph - 0.72), to_w(px - 0.72, py, ph - 0.04), 0.068, 0.064, mat_wood, col, 7)

    # 纵横大额枋
    add_cyl(f"{name}_BeamF", to_w(-hw - 0.35, -hd + 0.25, h_front), to_w(hw + 0.35, -hd + 0.25, h_front), 0.125, 0.125, mat_wood, col, 9)
    add_cyl(f"{name}_BeamB", to_w(-hw - 0.35, hd - 0.25, h_back), to_w(hw + 0.35, hd - 0.25, h_back), 0.125, 0.125, mat_wood, col, 9)
    for ix, px in enumerate(xs):
        add_cyl(f"{name}_Tie_{ix}", to_w(px, -hd + 0.25, h_front), to_w(px, hd - 0.25, h_back), 0.105, 0.105, mat_wood, col, 8)

    # 辅助生成一坡厚茅草与顺坡椽条
    def _build_slope(sname, y_lo, z_lo, y_hi, z_hi):
        n_raf = max(6, int(width / 0.56) + 1)
        for ir in range(n_raf):
            rx = -hw - 0.42 + (width + 0.84) * ir / (n_raf - 1)
            add_cyl(f"{sname}_Raf_{ir}", to_w(rx, y_lo, z_lo + 0.05), to_w(rx, y_hi, z_hi + 0.05), 0.052, 0.052, mat_wood, col, 7)
        for ip, tp in enumerate([0.18, 0.52, 0.86]):
            py_p = y_lo + (y_hi - y_lo) * tp
            pz_p = z_lo + (z_hi - z_lo) * tp + 0.11
            add_cyl(f"{sname}_Pur_{ip}", to_w(-hw - 0.48, py_p, pz_p), to_w(hw + 0.48, py_p, pz_p), 0.052, 0.052, mat_wood, col, 7)

        bm_t = bmesh.new()
        uv_l = bm_t.loops.layers.uv.new("UVMap")
        nx_t, ny_t = 22, 10
        w_ov = width + 1.05
        thick = 0.22
        top_v, bot_v = [], []
        for iy in range(ny_t + 1):
            ty = iy / ny_t
            ly = y_lo + (y_hi - y_lo) * ty
            lz = z_lo + (z_hi - z_lo) * ty + 0.15
            tr, br = [], []
            for ix in range(nx_t + 1):
                tx = ix / nx_t
                lx = -w_ov * 0.5 + w_ov * tx
                jit = rng.uniform(-0.08, 0.08) if (iy == 0 or iy == ny_t) else 0.0
                shag = 0.045 * math.sin(tx * 20.0 + ty * 8.0) + rng.uniform(-0.025, 0.025)
                tr.append(bm_t.verts.new((lx, ly + jit, lz + thick + shag)))
                br.append(bm_t.verts.new((lx, ly + jit * 0.4, lz)))
            top_v.append(tr)
            bot_v.append(br)

        def _q(v0, v1, v2, v3, u0, u1, w0, w1):
            f = bm_t.faces.new((v0, v1, v2, v3))
            f.smooth = True
            for lp, uv in zip(f.loops, [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]):
                lp[uv_l].uv = uv

        for iy in range(ny_t):
            for ix in range(nx_t):
                u0, u1, w0, w1 = ix / nx_t, (ix + 1) / nx_t, iy / ny_t, (iy + 1) / ny_t
                _q(top_v[iy][ix], top_v[iy][ix + 1], top_v[iy + 1][ix + 1], top_v[iy + 1][ix], u0, u1, w0, w1)
                _q(bot_v[iy][ix], bot_v[iy + 1][ix], bot_v[iy + 1][ix + 1], bot_v[iy][ix + 1], u0, u1, w0, w1)
        for ix in range(nx_t):
            _q(bot_v[0][ix], bot_v[0][ix + 1], top_v[0][ix + 1], top_v[0][ix], 0, 1, 0, 0.2)
            _q(bot_v[ny_t][ix + 1], bot_v[ny_t][ix], top_v[ny_t][ix], top_v[ny_t][ix + 1], 0, 1, 0, 0.2)
        for iy in range(ny_t):
            _q(bot_v[iy + 1][0], bot_v[iy][0], top_v[iy][0], top_v[iy + 1][0], 0, 1, 0, 0.2)
            _q(bot_v[iy][nx_t], bot_v[iy + 1][nx_t], top_v[iy + 1][nx_t], top_v[iy][nx_t], 0, 1, 0, 0.2)
        mt = bpy.data.meshes.new(f"{sname}_Thatch")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new(f"{sname}_Thatch", mt)
        ot.location = base
        ot.rotation_euler = (0, 0, ang)
        ot.data.materials.append(mat_thatch)
        col.objects.link(ot)

        # 表面压草横杆
        for ip, tp in enumerate([0.24, 0.76]):
            py_p = y_lo + (y_hi - y_lo) * tp
            pz_p = z_lo + (z_hi - z_lo) * tp + 0.40
            add_cyl(f"{sname}_Pole_{ip}", to_w(-w_ov * 0.48, py_p, pz_p), to_w(w_ov * 0.48, py_p, pz_p), 0.04, 0.036, mat_wood, col, 7)

    if gable:
        ridge_z = max(h_front, h_back) + depth * 0.34
        add_cyl(f"{name}_Ridge", to_w(-hw - 0.55, 0.0, ridge_z + 0.16), to_w(hw + 0.55, 0.0, ridge_z + 0.16), 0.09, 0.09, mat_wood, col, 8)
        for ix, px in enumerate(xs):
            add_cyl(f"{name}_KingPost_{ix}", to_w(px, 0.0, max(h_front, h_back)), to_w(px, 0.0, ridge_z + 0.12), 0.08, 0.075, mat_wood, col, 7)
        _build_slope(f"{name}_Front", -hd - 0.65, h_front - 0.22, 0.02, ridge_z)
        _build_slope(f"{name}_Back", hd + 0.65, h_back - 0.22, -0.02, ridge_z)
    else:
        eave_f = -hd - 0.62
        eave_b = hd + 0.52
        slope = (h_back - h_front) / max(0.5, (hd - 0.25) - (-hd + 0.25))
        zf = h_front + slope * (eave_f - (-hd + 0.25))
        zb = h_back + slope * (eave_b - (hd - 0.25))
        _build_slope(f"{name}_Mono", eave_f, zf, eave_b, zb)


# ==============================================================================
# 5. 前景右英雄级制范长木桌 + 分瓣青铜鼎陶范（内刻饕餮纹）、编钟内范芯与雕刀！
# ==============================================================================
def build_plank_workbench(name, loc, length, width, height, yaw_deg, mat_plank, mat_wood, col, rng):
    """由 5 块风化裂隙厚木板拼成的制范大长桌 + 四脚横档 + 旁侧木长凳"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    n_planks = 5
    pw = width / n_planks
    for i in range(n_planks):
        ly = -width * 0.5 + (i + 0.5) * pw
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(length * rng.uniform(0.99, 1.02), pw * 0.94, 0.065), verts=bm.verts)
        m = bpy.data.meshes.new(f"{name}_Plank_{i}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"{name}_Plank_{i}", m)
        o.location = to_w(0.0, ly, height)
        o.rotation_euler = (0, 0, ang)
        o.data.materials.append(mat_plank)
        apply_weathering(o, strength=0.008, subdiv=1, tex_name="Z07_PlankDisp", scale=0.4)
        col.objects.link(o)

    # 粗厚木桌腿与横撑
    hx, hy = length * 0.42, width * 0.38
    for sx in (-hx, hx):
        for sy in (-hy, hy):
            add_cyl(f"{name}_Leg_{sx:+.1f}_{sy:+.1f}", to_w(sx, sy, 0.0), to_w(sx, sy, height - 0.02), 0.062, 0.058, mat_wood, col, 8)
        add_cyl(f"{name}_CrossY_{sx:+.1f}", to_w(sx, -hy, height * 0.32), to_w(sx, hy, height * 0.32), 0.042, 0.042, mat_wood, col, 7)
    add_cyl(f"{name}_CrossX", to_w(-hx, 0.0, height * 0.32), to_w(hx, 0.0, height * 0.32), 0.045, 0.045, mat_wood, col, 7)


def build_split_piece_mold(name, loc, radius, height, yaw_deg, mat_mold, col, tilt_deg=0.0):
    """写实周代分瓣青铜鼎陶范（半月厚壁空心陶壳，内壁带饕餮云雷阴刻浮雕！）"""
    bm = bmesh.new()
    segs = 18
    rings = 8
    thick = radius * 0.22
    outer, inner = [], []
    for ir in range(rings + 1):
        v = ir / rings
        # 半球碗形轮廓（上口宽、底略平收）
        z = v * height
        r_o = radius * (0.58 + 0.42 * math.sin(v * math.pi * 0.55))
        r_i = max(0.03, r_o - thick)
        ro_row, ri_row = [], []
        for iseg in range(segs + 1):
            # 185° 半瓣切口
            th = -math.pi * 0.52 + math.pi * 1.04 * (iseg / segs)
            ro_row.append(bm.verts.new((r_o * math.cos(th), r_o * math.sin(th), z)))
            ri_row.append(bm.verts.new((r_i * math.cos(th), r_i * math.sin(th), z + (0.04 if ir == 0 else 0.0))))
        outer.append(ro_row)
        inner.append(ri_row)

    for ir in range(rings):
        for iseg in range(segs):
            f1 = bm.faces.new((outer[ir][iseg], outer[ir][iseg + 1], outer[ir + 1][iseg + 1], outer[ir + 1][iseg]))
            f2 = bm.faces.new((inner[ir][iseg + 1], inner[ir][iseg], inner[ir + 1][iseg], inner[ir + 1][iseg + 1]))
            f1.smooth = True
            f2.smooth = True
    # 顶缘、底缘与左右厚剖断面封闭
    for iseg in range(segs):
        bm.faces.new((outer[rings][iseg], outer[rings][iseg + 1], inner[rings][iseg + 1], inner[rings][iseg]))
        bm.faces.new((inner[0][iseg], inner[0][iseg + 1], outer[0][iseg + 1], outer[0][iseg]))
    for ir in range(rings):
        bm.faces.new((inner[ir][0], outer[ir][0], outer[ir + 1][0], inner[ir + 1][0]))
        bm.faces.new((outer[ir][segs], inner[ir][segs], inner[ir + 1][segs], outer[ir + 1][segs]))

    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (math.radians(tilt_deg), 0.0, math.radians(yaw_deg))
    o.data.materials.append(mat_mold)
    col.objects.link(o)


def build_bell_core_mold(name, loc, r_bot, r_top, height, yaw_deg, mat_mold, col):
    """周代扁圆合瓦形编钟陶范内芯（带清晰云雷饕餮纹带！）"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=r_bot, radius2=r_top, depth=height)
    for v in bm.verts:
        v.co.y *= 0.72  # 合瓦形扁椭圆截面
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (loc[0], loc[1], loc[2] + height * 0.5)
    o.rotation_euler = (0, 0, math.radians(yaw_deg))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_mold)
    col.objects.link(o)


def populate_hero_mold_table(table_loc, yaw_deg, mat_mold_carved, mat_mold_plain, mat_wood, mat_iron, col, rng):
    """在前景右英雄制范长桌上密密麻麻摆放分瓣鼎范、编钟芯、陶碗范、刻刀与碎范片！"""
    cx, cy, tz = table_loc[0], table_loc[1], table_loc[2] + 0.035
    rot_m = Matrix.Rotation(math.radians(yaw_deg), 4, 'Z')
    base = Vector((cx, cy, tz))

    def to_w(lx, ly, lz=0.0):
        return rot_m @ Vector((lx, ly, lz)) + base

    # 4 只醒目的半瓣青铜鼎陶范（内壁朝向镜头展示云雷浮雕纹！）
    split_specs = [
        (-0.88, -0.26, 0.22, 0.21, 145, 22),
        (-0.36, -0.34, 0.23, 0.22, 165, 18),
        (0.22,  -0.30, 0.24, 0.23, 195, 26),
        (-0.56,  0.14, 0.21, 0.20, 125, 16),
        (0.68,   0.12, 0.20, 0.19, 210, 12),
    ]
    for i, (lx, ly, r, h, yw, tl) in enumerate(split_specs):
        build_split_piece_mold(f"HeroSplitMold_{i}", to_w(lx, ly, 0.02), r, h, yaw_deg + yw, mat_mold_carved, col, tilt_deg=tl)

    # 2 座直立雕刻编钟内范芯（参考图桌面中央高耸醒目的雕刻钟芯！）
    build_bell_core_mold("HeroBellCore_1", to_w(-0.18, 0.34, 0.0), 0.17, 0.12, 0.44, yaw_deg + 18, mat_mold_carved, col)
    build_bell_core_mold("HeroBellCore_2", to_w(0.18,  0.42, 0.0), 0.15, 0.13, 0.34, yaw_deg - 24, mat_mold_plain, col)

    # 陶碗坯与圆盒范
    for i, (lx, ly, r, h) in enumerate([
        (0.45, 0.06, 0.15, 0.16), (0.85, 0.26, 0.16, 0.14),
        (-0.12, 0.04, 0.13, 0.09), (0.62, -0.18, 0.14, 0.12),
    ]):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=18, radius1=r * 0.72, radius2=r, depth=h)
        m = bpy.data.meshes.new(f"HeroClayBowl_{i}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"HeroClayBowl_{i}", m)
        o.location = to_w(lx, ly, h * 0.5)
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(mat_mold_plain)
        col.objects.link(o)

    # 前桌沿木柄青铜雕范刻刀与修坯刮尺（参考图右下角点睛静物细节！）
    add_cyl("CarveKnife_Handle", to_w(0.28, -0.52, 0.02), to_w(0.50, -0.60, 0.02), 0.018, 0.016, mat_wood, col, 7)
    add_cyl("CarveKnife_Blade", to_w(0.10, -0.45, 0.015), to_w(0.28, -0.52, 0.018), 0.006, 0.014, mat_iron, col, 6)
    add_cyl("CarveKnife2_Handle", to_w(0.55, -0.44, 0.02), to_w(0.80, -0.32, 0.02), 0.014, 0.012, mat_wood, col, 7)
    # 桌沿几块修范泥屑
    for k in range(5):
        bm_sh = bmesh.new()
        bmesh.ops.create_icosphere(bm_sh, subdivisions=1, radius=rng.uniform(0.03, 0.06))
        bmesh.ops.scale(bm_sh, vec=(1.3, 0.9, 0.35), verts=bm_sh.verts)
        msh = bpy.data.meshes.new(f"ClayShard_{k}")
        bm_sh.to_mesh(msh)
        bm_sh.free()
        osh = bpy.data.objects.new(f"ClayShard_{k}", msh)
        osh.location = to_w(rng.uniform(-0.65, 0.45), rng.uniform(-0.56, -0.42), 0.02)
        osh.data.materials.append(mat_mold_plain)
        col.objects.link(osh)


def build_wooden_stool(name, loc, yaw_deg, mat_wood, col):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.68, 0.30, 0.055), verts=bm.verts)
    m = bpy.data.meshes.new(f"{name}_Top")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Top", m)
    o.location = to_w(0, 0, 0.48)
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_wood)
    col.objects.link(o)
    for sx in (-0.24, 0.24):
        for sy in (-0.10, 0.10):
            add_cyl(f"{name}_Leg_{sx:+.1f}_{sy:+.1f}", to_w(sx * 1.15, sy * 1.25, 0.0), to_w(sx, sy, 0.48), 0.032, 0.032, mat_wood, col, 6)


# ==============================================================================
# 6. 烘范土窑、晒范木架、大陶缸、炭盆与夯土高台城垣
# ==============================================================================
def build_squat_mold_kiln(name, loc, radius, height, yaw_deg, mat_earth, mat_fire, mat_smoke, col, rng):
    """矮壮平顶方圆烘范土窑（参考图院左前 & 后院窑棚下标志性的红火烘范窑！）"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')

    bm = bmesh.new()
    segs, rings = 24, 10
    rv = []
    for ir in range(rings + 1):
        v = ir / rings
        z = v * height
        r = radius * (1.0 - 0.26 * (v ** 1.4))
        row = []
        for iseg in range(segs):
            th = 2 * math.pi * iseg / segs
            lx, ly = r * math.cos(th), r * math.sin(th)
            # 拱形窑火口朝 local -Y 内凹
            if ly < -r * 0.48 and abs(lx) < radius * 0.42:
                arch_z = height * 0.62 * math.sqrt(max(0.0, 1.0 - (lx / (radius * 0.42)) ** 2))
                if z < arch_z:
                    ly = -r * 0.10
            row.append(bm.verts.new((lx, ly, z)))
        rv.append(row)
    for ir in range(rings):
        for iseg in range(segs):
            nseg = (iseg + 1) % segs
            f = bm.faces.new((rv[ir][iseg], rv[ir][nseg], rv[ir + 1][nseg], rv[ir + 1][iseg]))
            f.smooth = True
    # 顶口封闭带烟洞凹槽
    top_in = [bm.verts.new((radius * 0.24 * math.cos(2 * math.pi * i / segs), radius * 0.24 * math.sin(2 * math.pi * i / segs), height - 0.16)) for i in range(segs)]
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((rv[rings][i], rv[rings][ni], top_in[ni], top_in[i]))
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (cx, cy, cz - 0.05)
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_earth)
    apply_weathering(o, strength=0.055, subdiv=1, tex_name="Z07_KilnDisp", scale=0.35)
    col.objects.link(o)

    # 窑口跃动火焰 + 柔和暖光
    for fk in range(4):
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=8, radius1=0.18, radius2=0.02, depth=rng.uniform(0.38, 0.65))
        mf = bpy.data.meshes.new(f"{name}_Fl_{fk}")
        bm_f.to_mesh(mf)
        bm_f.free()
        fo = bpy.data.objects.new(f"{name}_Fl_{fk}", mf)
        fo.location = rot_m @ Vector((rng.uniform(-0.22, 0.22), -radius * 0.45, 0.22)) + Vector((cx, cy, cz))
        fo.visible_volume_scatter = False
        fo.data.materials.append(mat_fire)
        col.objects.link(fo)
    light_p = rot_m @ Vector((0, -radius * 1.15, 0.48)) + Vector((cx, cy, cz))
    add_safe_point_light(f"{name}_Glow", light_p, 650.0, (1.0, 0.42, 0.10), 0.36, col)

    # 轻柔窑烟
    for si in range(3):
        t = si / 2.0
        bm_sm = bmesh.new()
        bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
        sc = 0.65 + t * 1.15
        bmesh.ops.scale(bm_sm, vec=(sc, sc * 0.85, sc * 1.25), verts=bm_sm.verts)
        msm = bpy.data.meshes.new(f"{name}_Sm_{si}")
        bm_sm.to_mesh(msm)
        bm_sm.free()
        osm = bpy.data.objects.new(f"{name}_Sm_{si}", msm)
        osm.location = (cx + t * 0.6, cy + t * 0.4, cz + height + 0.55 + t * 2.2)
        osm.visible_shadow = False
        osm.visible_glossy = False
        osm.data.materials.append(mat_smoke)
        col.objects.link(osm)


def build_drying_shelf(name, loc, width, height, yaw_deg, mat_wood, mat_mold, col, rng):
    """晒范四层木架（满排陶范碗与罐坯）"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    hw = width * 0.5
    for sx in (-hw, hw):
        for sy in (-0.28, 0.28):
            add_cyl(f"{name}_P_{sx:+.1f}_{sy:+.1f}", to_w(sx, sy, 0), to_w(sx, sy, height), 0.045, 0.042, mat_wood, col, 7)
    for k in range(4):
        sz = 0.42 + k * ((height - 0.55) / 3.0)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(width + 0.08, 0.58, 0.04), verts=bm.verts)
        m = bpy.data.meshes.new(f"{name}_Sh_{k}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"{name}_Sh_{k}", m)
        o.location = to_w(0, 0, sz)
        o.rotation_euler = (0, 0, ang)
        o.data.materials.append(mat_wood)
        col.objects.link(o)
        # 每层摆 5 只陶范坯
        for j in range(5):
            lx = -hw + 0.25 + (width - 0.50) * j / 4.0
            bm_p = bmesh.new()
            bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=12, radius1=0.11, radius2=0.15, depth=rng.uniform(0.16, 0.24))
            mp = bpy.data.meshes.new(f"{name}_Pot_{k}_{j}")
            bm_p.to_mesh(mp)
            bm_p.free()
            op = bpy.data.objects.new(f"{name}_Pot_{k}_{j}", mp)
            op.location = to_w(lx, rng.uniform(-0.08, 0.08), sz + 0.12)
            op.data.materials.append(mat_mold)
            col.objects.link(op)


def build_battered_terrace_wall(name, p0, p1, z_base, height, thick_bot, thick_top, mat_wall, col):
    v0, v1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    dv = v1 - v0
    L = dv.length
    if L < 0.2:
        return
    mid = (v0 + v1) * 0.5
    ang = math.atan2(dv.y, dv.x)
    hl, tb, tt = L * 0.5, thick_bot * 0.5, thick_top * 0.5
    bm = bmesh.new()
    b = [bm.verts.new((-hl, -tb, 0)), bm.verts.new((hl, -tb, 0)), bm.verts.new((hl, tb, 0)), bm.verts.new((-hl, tb, 0))]
    t = [bm.verts.new((-hl, -tt, height)), bm.verts.new((hl, -tt, height)), bm.verts.new((hl, tt, height)), bm.verts.new((-hl, tt, height))]
    for q in [(b[0], b[1], b[2], b[3]), (t[0], t[3], t[2], t[1]), (b[0], b[1], t[1], t[0]), (b[1], b[2], t[2], t[1]), (b[2], b[3], t[3], t[2]), (b[3], b[0], t[0], t[3])]:
        bm.faces.new(q)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (mid.x, mid.y, z_base)
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_wall)
    apply_weathering(o, strength=0.12, subdiv=1, tex_name="Z07_WallDisp", ttype='VORONOI', scale=0.80)
    col.objects.link(o)


def build_cc0_distant_trees(col, rng):
    folder = os.path.join(CC0_DIR, "island_tree_02")
    if not os.path.isdir(folder):
        return
    gltfs = [f for f in os.listdir(folder) if f.endswith(".gltf") or f.endswith(".glb")]
    if not gltfs:
        return
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(folder, gltfs[0]))
    added = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in added if o.type == 'MESH']
    if not meshes:
        return
    hero = max(meshes, key=lambda o: len(o.data.vertices))
    for o in added:
        if o != hero:
            bpy.data.objects.remove(o, do_unlink=True)
    hero.parent = None
    hero.matrix_world = Matrix.Identity(4)
    hero.location = (0, 0, -200)
    for c in list(hero.users_collection):
        c.objects.unlink(hero)
    col.objects.link(hero)
    for m in hero.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].is_linked:
                    src = n.inputs["Base Color"].links[0].from_socket
                    hsv = m.node_tree.nodes.new("ShaderNodeHueSaturation")
                    hsv.inputs["Saturation"].default_value = 0.42
                    hsv.inputs["Value"].default_value = 0.65
                    m.node_tree.links.new(src, hsv.inputs["Color"])
                    m.node_tree.links.new(hsv.outputs["Color"], n.inputs["Base Color"])
    # 远山树冠点缀在左高台与中后高台之间的城垣缺口外（绝不穿过敞亭屋顶！）
    for idx, (tx, ty, tz, sc) in enumerate([
        (-7.2, 21.5, 4.2, 1.85), (-5.0, 23.0, 4.4, 2.0), (5.5, 25.5, 4.6, 1.9),
    ]):
        o = hero.copy()
        o.name = f"Z07_FarTree_{idx}"
        o.location = (tx, ty, tz)
        o.scale = (sc, sc, sc)
        o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        col.objects.link(o)


# ==============================================================================
# 7. 主组装流程
# ==============================================================================
def build_z07_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261214)

    setup_z07_lighting(scene)

    c_ter = make_col("01_Yard_Terraces")
    c_pol = make_col("02_SettlingPools")
    c_shd = make_col("03_Sheds_Pavilions")
    c_kln = make_col("04_Kilns_Bronze")
    c_mld = make_col("05_HeroMolds_Tables")
    c_nat = make_col("06_Nature")
    c_cam = make_col("07_Camera")

    # 材质
    mat_mud = make_wet_courtyard_mud_mat()
    mat_water = make_silty_clay_water_mat()
    mat_foam = make_waterfall_foam_mat()
    mat_stone = make_mossy_curb_stone_mat()
    mat_earth = make_rammed_earth_mat()
    mat_mold_carved = make_clay_mold_mat("Z07_MoldCarved", val=0.72, carved=True)
    mat_mold_plain = make_clay_mold_mat("Z07_MoldPlain", val=0.64, carved=False)
    mat_wood = make_wood_mat("Z07_RoughTimber", "rough_wood", val=0.40, sat=0.46, tint_rgb=(0.74, 0.64, 0.52))
    mat_plank = make_wood_mat("Z07_WeatheredPlank", "weathered_brown_planks", val=0.46, sat=0.44, tint_rgb=(0.78, 0.68, 0.55), scale=1.15)
    mat_thatch = make_thatch_mat()
    mat_rope = make_wood_mat("Z07_HempRope", "reed_roof_04", val=0.64, sat=0.48, tint_rgb=(0.86, 0.74, 0.54), scale=2.2)
    mat_wicker = make_wood_mat("Z07_Wicker", "reed_roof_04", val=0.52, sat=0.52, tint_rgb=(0.82, 0.66, 0.46), scale=1.8)
    mat_fire = make_fire_mat(strength=11.0)
    mat_smoke = make_soft_smoke_mat("Z07_KilnSmoke", col=(0.74, 0.77, 0.78), density=0.28)
    mat_iron = make_dark_iron_mat()
    mat_bronze = lib.make_bronze_patina_mat() if hasattr(lib, "make_bronze_patina_mat") else mat_iron

    # 1. 湿润大院地面（带自然起伏与雨水洼）
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=64, y_segments=64, size=26.0)
    for v in bm_g.verts:
        v.co.z = 0.04 * math.sin(v.co.x * 0.45) * math.cos(v.co.y * 0.40)
    mg = bpy.data.meshes.new("Z07_YardGround")
    bm_g.to_mesh(mg)
    bm_g.free()
    og = bpy.data.objects.new("Z07_YardGround", mg)
    og.location = (0.0, 4.0, 0.0)
    for p in og.data.polygons:
        p.use_smooth = True
    og.data.materials.append(mat_mud)
    c_ter.objects.link(og)

    # 2. 巍峨错落的周代版筑夯土高台城垣（高度精准匹配高台顶敞亭，完整入画！）
    build_battered_terrace_wall("Terrace_LeftLower", (-10.6, -10.0), (-9.0, 16.5), -0.2, 4.6, 4.6, 3.8, mat_earth, c_ter)
    build_battered_terrace_wall("Terrace_LeftUpper", (-12.2, -3.5), (-10.6, 14.5), 4.2, 2.1, 4.6, 3.8, mat_earth, c_ter)
    build_battered_terrace_wall("Terrace_BackMid", (-10.5, 16.2), (-2.0, 17.8), -0.2, 5.4, 4.8, 3.9, mat_earth, c_ter)
    build_battered_terrace_wall("Terrace_BackHero", (-3.5, 19.6), (14.5, 18.8), -0.2, 6.4, 5.2, 4.2, mat_earth, c_ter)
    build_battered_terrace_wall("Terrace_RightWing", (12.8, -8.0), (13.4, 19.5), -0.2, 5.2, 4.4, 3.6, mat_earth, c_ter)

    # 后院中央通往高台的磨损石阶
    for i in range(11):
        bm_st = bmesh.new()
        bmesh.ops.create_cube(bm_st, size=1.0)
        bmesh.ops.scale(bm_st, vec=(2.4, 0.48, 0.28), verts=bm_st.verts)
        mst = bpy.data.meshes.new(f"BackStep_{i}")
        bm_st.to_mesh(mst)
        bm_st.free()
        ost = bpy.data.objects.new(f"BackStep_{i}", mst)
        ost.location = (-3.6, 11.2 + i * 0.42, 0.14 + i * 0.24)
        ost.data.materials.append(mat_stone)
        apply_weathering(ost, strength=0.025, subdiv=1, tex_name="Z07_StepDisp", scale=0.4)
        c_ter.objects.link(ost)

    # 3. 院心三级苔石淘泥沉淀池 + 跌水瀑布 + 木水槽 + 前景双淘泥筛
    build_settling_pools(c_pol, mat_stone, mat_water, mat_foam, mat_wood, mat_wicker, rng)

    # 4. 四大重型周代茅草制范大棚与两座稳坐高台顶的敞亭
    # (a) 前景右英雄大制范工坊挑檐棚（粗缠绳立柱位于制范长桌后方，绝不遮挡前景桌上的陶范！）
    build_zhou_pavilion_or_shed(
        "Shed_FG_RightHero", (5.55, -2.1, 0.0), width=8.6, depth=4.6, h_front=3.15, h_back=3.85, yaw_deg=88,
        mat_wood=mat_wood, mat_thatch=mat_thatch, mat_stone=mat_stone, mat_rope=mat_rope, col=c_shd, rng=rng,
        gable=False, rope_wrap=True
    )
    # (b) 院左长排晒范制模茅草棚（坡面明显朝向镜头展示金灰枯苇屋顶！）
    build_zhou_pavilion_or_shed(
        "Shed_LeftLong", (-6.2, 4.2, 0.0), width=11.4, depth=3.8, h_front=2.28, h_back=3.68, yaw_deg=-86,
        mat_wood=mat_wood, mat_thatch=mat_thatch, mat_stone=mat_stone, mat_rope=mat_rope, col=c_shd, rng=rng,
        gable=False, rope_wrap=False
    )
    # (c) 院后右烤范双窑大棚（双坡悬山顶，正面面向镜头！）
    build_zhou_pavilion_or_shed(
        "Shed_RearKilns", (4.6, 12.6, 0.0), width=9.6, depth=4.6, h_front=3.05, h_back=3.05, yaw_deg=4,
        mat_wood=mat_wood, mat_thatch=mat_thatch, mat_stone=mat_stone, mat_rope=mat_rope, col=c_shd, rng=rng,
        gable=True, rope_wrap=False
    )
    # (d) 左上高台顶重木茅草敞亭（稳稳坐落在 Z=6.2m 夯土高台顶面，完整展现全貌！）
    build_zhou_pavilion_or_shed(
        "Pavilion_TopLeft", (-11.2, 4.8, 6.20), width=7.2, depth=3.6, h_front=2.35, h_back=2.35, yaw_deg=-76,
        mat_wood=mat_wood, mat_thatch=mat_thatch, mat_stone=mat_stone, mat_rope=mat_rope, col=c_shd, rng=rng,
        gable=True, rope_wrap=False
    )
    # (e) 中后高台顶重木茅草敞亭（Z=6.25m，坐实台顶！）
    build_zhou_pavilion_or_shed(
        "Pavilion_TopCenter", (-1.4, 19.6, 6.25), width=6.4, depth=3.6, h_front=2.35, h_back=2.35, yaw_deg=-6,
        mat_wood=mat_wood, mat_thatch=mat_thatch, mat_stone=mat_stone, mat_rope=mat_rope, col=c_shd, rng=rng,
        gable=True, rope_wrap=False
    )

    # 5. 3 座烤范小土窑 + 左高台凹嵌烤窑火膛 + 青铜鼎 + 炭火盆
    build_squat_mold_kiln("Kiln_FG_Left", (-6.6, -2.0, 0.0), 1.25, 1.42, -52, mat_earth, mat_fire, mat_smoke, c_kln, rng)
    build_squat_mold_kiln("Kiln_Rear_1", (2.8, 13.0, 0.0), 1.42, 1.56, -8, mat_earth, mat_fire, mat_smoke, c_kln, rng)
    build_squat_mold_kiln("Kiln_Rear_2", (7.4, 12.6, 0.0), 1.48, 1.62, -14, mat_earth, mat_fire, mat_smoke, c_kln, rng)

    # 左高台平台上的凹嵌烤范小窑（真实矮圆窑体而非悬空发光球！）
    build_squat_mold_kiln("Kiln_UpperLedge", (-9.4, 4.6, 4.42), 0.95, 1.15, -72, mat_earth, mat_fire, mat_smoke, c_kln, rng)

    # 院中与烤窑旁的绿锈青铜鼎
    for dname, dloc, dsc in [
        ("Z07_Ding_Left", (-5.5, -0.8, 0.0), 0.92),
        ("Z07_Ding_Rear1", (5.1, 10.6, 0.0), 1.15),
        ("Z07_Ding_Rear2", (8.2, 10.2, 0.0), 0.85),
    ]:
        try:
            det.build_bronze_ding(dname, dloc, scale=dsc, mat_bronze=mat_bronze, col=c_kln)
        except Exception:
            pass

    # 中池石沿旁的黑陶炭火盆（盆口塞满棱角黑木炭与低矮微红余火，绝非白色大圆球！）
    bm_br = bmesh.new()
    bmesh.ops.create_cone(bm_br, cap_ends=True, cap_tris=False, segments=18, radius1=0.25, radius2=0.35, depth=0.42)
    mbr = bpy.data.meshes.new("PoolEdgeBrazier")
    bm_br.to_mesh(mbr)
    bm_br.free()
    obr = bpy.data.objects.new("PoolEdgeBrazier", mbr)
    obr.location = (1.35, -1.65, 0.21)
    obr.data.materials.append(mat_iron)
    c_kln.objects.link(obr)
    # 盆内棱角炭块 + 细小火苗
    for ck in range(10):
        a = ck * 0.63
        r_c = rng.uniform(0.05, 0.22)
        bm_c = bmesh.new()
        bmesh.ops.create_icosphere(bm_c, subdivisions=1, radius=rng.uniform(0.05, 0.09))
        mc = bpy.data.meshes.new(f"BrazierCoal_{ck}")
        bm_c.to_mesh(mc)
        bm_c.free()
        oc = bpy.data.objects.new(f"BrazierCoal_{ck}", mc)
        oc.location = (1.35 + math.cos(a) * r_c, -1.65 + math.sin(a) * r_c, 0.43)
        oc.data.materials.append(mat_iron)
        c_kln.objects.link(oc)
    for fk in range(3):
        bm_bf = bmesh.new()
        bmesh.ops.create_cone(bm_bf, cap_ends=True, cap_tris=False, segments=6, radius1=0.07, radius2=0.01, depth=rng.uniform(0.14, 0.22))
        mbf = bpy.data.meshes.new(f"PoolEdgeBrazierFire_{fk}")
        bm_bf.to_mesh(mbf)
        bm_bf.free()
        obf = bpy.data.objects.new(f"PoolEdgeBrazierFire_{fk}", mbf)
        obf.location = (1.35 + rng.uniform(-0.10, 0.10), -1.65 + rng.uniform(-0.10, 0.10), 0.48)
        obf.visible_volume_scatter = False
        obf.data.materials.append(mat_fire)
        c_kln.objects.link(obf)
    add_safe_point_light("PoolEdgeBrazierGlow", (1.35, -1.65, 0.65), 260.0, (1.0, 0.42, 0.10), 0.28, c_kln)

    # 6. 前景右英雄制范长木桌（完全不被木柱遮挡，全景清晰展示分瓣陶范、编钟芯与刻刀！）
    build_plank_workbench("HeroMoldTable_FG", (2.68, -6.25, 0.0), 2.85, 1.32, 0.86, 68, mat_plank, mat_wood, c_mld, rng)
    populate_hero_mold_table((2.68, -6.25, 0.86), 68, mat_mold_carved, mat_mold_plain, mat_wood, mat_iron, c_mld, rng)
    build_wooden_stool("FG_Stool_1", (1.55, -6.85, 0.0), 64, mat_plank, c_mld)
    build_wooden_stool("FG_Stool_2", (3.95, -7.15, 0.0), 70, mat_plank, c_mld)

    # 第二张制范工作台（沿右檐下向院深处延展）
    build_plank_workbench("HeroMoldTable_Mid", (4.55, -2.55, 0.0), 2.65, 1.18, 0.85, 72, mat_plank, mat_wood, c_mld, rng)
    populate_hero_mold_table((4.55, -2.55, 0.85), 72, mat_mold_carved, mat_mold_plain, mat_wood, mat_iron, c_mld, rng)

    # 院左长棚下的晒范木架、工作长桌与盛泥大陶缸
    build_drying_shelf("LeftShelf_1", (-7.1, 1.4, 0.0), 2.6, 2.05, 86, mat_wood, mat_mold_plain, c_mld, rng)
    build_drying_shelf("LeftShelf_2", (-7.0, 4.8, 0.0), 2.6, 2.05, 86, mat_wood, mat_mold_plain, c_mld, rng)
    build_plank_workbench("LeftTable_1", (-5.4, 2.4, 0.0), 2.8, 0.92, 0.82, 86, mat_plank, mat_wood, c_mld, rng)
    build_plank_workbench("LeftTable_2", (-5.2, 6.4, 0.0), 2.6, 0.90, 0.82, 86, mat_plank, mat_wood, c_mld, rng)
    populate_hero_mold_table((-5.4, 2.4, 0.82), 86, mat_mold_plain, mat_mold_plain, mat_wood, mat_iron, c_mld, rng)

    # 散落竹编泥筐与大泥缸
    for idx, (vx, vy, rad, vh, mat_v) in enumerate([
        (-5.2, -0.4, 0.34, 0.56, mat_wicker), (-3.8, -0.8, 0.24, 0.32, mat_mold_plain),
        (-4.5, 9.2, 0.36, 0.72, mat_mold_plain), (-4.0, 8.6, 0.28, 0.52, mat_mold_plain),
        (7.8, 4.2, 0.32, 0.68, mat_bronze),
    ]):
        bm_v = bmesh.new()
        bmesh.ops.create_cone(bm_v, cap_ends=True, cap_tris=False, segments=16, radius1=rad * 0.75, radius2=rad, depth=vh)
        mv = bpy.data.meshes.new(f"YardVat_{idx}")
        bm_v.to_mesh(mv)
        bm_v.free()
        ov = bpy.data.objects.new(f"YardVat_{idx}", mv)
        ov.location = (vx, vy, vh * 0.5)
        ov.data.materials.append(mat_v)
        c_mld.objects.link(ov)

    # 7. 远景夯土城垣缺口后的苍翠树冠剪影
    build_cc0_distant_trees(c_nat, rng)

    # 8. 21mm 英雄广角人眼工坊院落机位（完整收入左下窑筛+三级淘泥池+右下全景制范长桌+两座高台敞亭！）
    cam_d = bpy.data.cameras.new("Z07_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 250.0
    cam_o = bpy.data.objects.new("Z07_HeroCam", cam_d)
    cam_o.location = (1.55, -9.85, 2.38)
    direction = Vector((-1.05, 4.9, 2.18)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z07_选泥淘沙与陶范制模大院.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z07_选泥淘沙与陶范制模大院.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z07 v1 Photoreal Clay Levigation & Mold Yard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z07_scene()
