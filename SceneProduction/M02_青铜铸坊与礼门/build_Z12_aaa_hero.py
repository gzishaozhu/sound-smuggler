# -*- coding: utf-8 -*-
"""
Z12 淬火引水池与冷雾石槽场 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代大型青铜礼器“龙门吊架入池淬火 + 沸腾冷雾蒸汽”电影级名场面：
1. 【22mm 湿润青石院坪低机位构图】：
   - 中央下沉 1.1m 青石淬火大池（暗青绿反光水波 + 厚木包边池沿）；
   - 左侧两道粗凿青石引水明槽（从高台叠水而下，倾泻白沫水瀑注入淬火池！）；
   - 跨池高耸重木龙门滑轮吊架（粗立柱缠麻绳 + 厚横梁 + 双木滑轮组 + 粗麻吊绳），悬吊一只通红发烫、刚入冷水的巨型青铜大鼎（鼎腹炙红微光 + 池面炸起滚滚乳白炽热蒸汽冷雾！）；
2. 【工匠协作 + 湿润石板长铁钳 + 冷却编钟 + U 形茅草环廊】：
   - 右沿 2 名力夫合力拉绳与挥舞超长铁钳扶稳大鼎，远沿 2 名匠人持长杆控位；
   - 右前景湿滑青石板上摆放刚淬火出池的一对青绿编钟（坐落湿枕木上）+ 3 把长柄锻造铁钳 + 木水桶；
   - 三面 U 形环绕的周代茅草敞廊，廊下 3 座红火退火土窑、铁炭盆与袅袅窑烟！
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


def make_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


_TEX_CACHE = {}
def get_disp_tex(name, ttype='CLOUDS', scale=0.35, depth=4):
    if name not in _TEX_CACHE:
        t = bpy.data.textures.new(name, type=ttype)
        t.noise_scale = scale
        if hasattr(t, "noise_depth"):
            t.noise_depth = depth
        _TEX_CACHE[name] = t
    return _TEX_CACHE[name]


def apply_weathering(obj, strength=0.04, subdiv=2, tex_name="Z12_Disp", ttype='CLOUDS', scale=0.32):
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
# 1. 阴冷湿润淬火场光照 + 冷暖雾气合成
# ==============================================================================
def setup_z12_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z12_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.42

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(125.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.16
        hsv.inputs["Value"].default_value = 0.94
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.30
        tint.inputs[7].default_value = (0.68, 0.74, 0.75, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.68, 0.74, 0.75, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z12_ColdSkySun", type='SUN')
    sd.energy = 1.38
    sd.angle = math.radians(28.0)
    sd.color = (0.90, 0.94, 0.96)
    so = bpy.data.objects.new("Z12_ColdSkySun", sd)
    so.rotation_euler = (math.radians(46.0), math.radians(18.0), math.radians(-32.0))
    scene.collection.objects.link(so)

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
    scene.cycles.volume_step_rate = 0.85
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

    ng = bpy.data.node_groups.new("M02_Z12_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    scene.compositing_node_group = ng
    cnt, cl = ng.nodes, ng.links
    rl = cnt.new("CompositorNodeRLayers")
    out_n = cnt.new("NodeGroupOutput")

    m_mul = cnt.new("ShaderNodeMath")
    m_mul.operation = 'MULTIPLY'
    m_mul.inputs[1].default_value = 0.34
    cl.new(rl.outputs["Mist"], m_mul.inputs[0])
    m_mix = cnt.new("ShaderNodeMix")
    m_mix.data_type = 'RGBA'
    m_mix.inputs[7].default_value = (0.72, 0.76, 0.78, 1.0)
    cl.new(m_mul.outputs["Value"], m_mix.inputs["Factor"])
    cl.new(rl.outputs["Image"], m_mix.inputs[6])

    final_out = m_mix.outputs[2]
    try:
        gl = cnt.new("CompositorNodeGlare")
        if "Type" in gl.inputs: gl.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in gl.inputs: gl.inputs["Threshold"].default_value = 1.35
        if "Strength" in gl.inputs: gl.inputs["Strength"].default_value = 0.30
        if "Size" in gl.inputs: gl.inputs["Size"].default_value = 0.70
        cl.new(m_mix.outputs[2], gl.inputs["Image"])
        final_out = gl.outputs["Image"]
    except Exception:
        pass
    cl.new(final_out, out_n.inputs["Image"])


# ==============================================================================
# 2. 湿滑青石板、深青淬火池水、赤红炽热青铜鼎与浓郁白色冷雾材质
# ==============================================================================
def make_wet_flagstone_mat():
    """湿滑反光青石板大坪（monastery_stone_floor + 强水膜镜面反光！）"""
    m = bpy.data.materials.new("Z12_WetFlagstone")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.62
    bsdf.inputs["Coat Weight"].default_value = 0.55
    bsdf.inputs["Coat Roughness"].default_value = 0.08
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_f = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "monastery_stone_floor", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.42
    hsv.inputs["Value"].default_value = 0.46
    nt.links.new(a_f.outputs["Color"], hsv.inputs["Color"])

    ns_p = nt.nodes.new("ShaderNodeTexNoise")
    ns_p.inputs["Scale"].default_value = 0.65
    ns_p.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns_p.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.35
    cr_r.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)
    cr_r.color_ramp.elements[1].position = 0.62
    cr_r.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.1
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(hsv.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_f.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = 0.025
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_quench_water_mat():
    """深冷青灰色波纹淬火池水（高镜面反射 + 沸腾涟漪法线！）"""
    m = bpy.data.materials.new("Z12_QuenchWater")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.048, 0.068, 0.066, 1.0)
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.07
    bsdf.inputs["Coat Weight"].default_value = 0.80
    bsdf.inputs["Coat Roughness"].default_value = 0.03

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.5
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_foam_cascade_mat():
    m = bpy.data.materials.new("Z12_WhiteCascade")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.68, 0.74, 0.74, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Specular IOR Level"].default_value = 0.62
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.40
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_redhot_bronze_mat():
    """入水瞬间深焦暗青铜大鼎（主体深焦铜色金属光泽，仅局部炉红余温微亮，绝不惨白过曝！）"""
    m = bpy.data.materials.new("Z12_RedHotBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.068, 0.042, 0.034, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.82
    bsdf.inputs["Roughness"].default_value = 0.42

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.50
    cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr.color_ramp.elements[1].position = 0.82
    cr.color_ramp.elements[1].color = (0.95, 0.16, 0.01, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.4
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_white_steam_vol_mat(name="Z12_QuenchSteam", density=0.68):
    """翻腾乳白炽热淬火冷雾（柔边球体渐隐 + 柔和涡旋云朵噪点，绝无颗粒噪点！）"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.86, 0.89, 0.91, 1.0)
    pv.inputs["Anisotropy"].default_value = 0.45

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
    ns.inputs["Scale"].default_value = 0.58
    ns.inputs["Detail"].default_value = 3.5
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.26
    cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr.color_ramp.elements[1].position = 0.70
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


def make_box_pbr_mat(name, folder, val=0.55, sat=0.44, tint_rgb=(0.82, 0.78, 0.72), scale=0.68, rough=0.86, bump=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.24
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a = _add_box_tex(nt, os.path.join(lib.TEX_AAA, folder, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.76
    tint.inputs[7].default_value = (*tint_rgb, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.9
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.038
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    m = bpy.data.materials.new("Z12_Thatch")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.93
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(90.0))
    mp.inputs["Scale"].default_value = (4.0, 2.2, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    a = nt.nodes.new("ShaderNodeTexImage")
    a.image = lib.load_img(os.path.join(lib.TEX_AAA, "reed_roof_04", "Diffuse.jpg"), 'sRGB')
    nt.links.new(mp.outputs["Vector"], a.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.42
    hsv.inputs["Value"].default_value = 1.06
    nt.links.new(a.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.4
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_metal_mat(name, rgb, rough=0.48, metal=0.78):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_fire_mat(strength=16.0):
    m = bpy.data.materials.new("Z12_Fire")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    em.inputs["Color"].default_value = (1.0, 0.42, 0.07, 1.0)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_cloth_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ==============================================================================
# 3. 核心建模组件：淬火大池、引水石槽、龙门滑轮吊架、炙红青铜大鼎、冷却编钟与 U 形敞廊
# ==============================================================================
def build_quenching_pool_and_aqueducts(col, mat_flag, mat_stone, mat_wood, mat_water, mat_foam, rng):
    """中央下沉青石淬火大池（X=-3.2..+2.8, Y=-2.8..+3.2）+ 四周湿青石板地坪 + 左侧双引水石槽瀑布！"""
    # 四周湿润青石板坪（精确挖出中央矩形水池口！）
    slabs = [
        ("Yard_South", (0.0, -7.8, -0.15), (26.0, 10.0, 0.30)),
        ("Yard_North", (0.0, 10.2, -0.15), (26.0, 14.0, 0.30)),
        ("Yard_West",  (-8.2, 0.2, -0.15), (10.0, 6.2, 0.30)),
        ("Yard_East",  (8.4,  0.2, -0.15), (11.2, 6.2, 0.30)),
    ]
    for sn, sl, sc in slabs:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
        m = bpy.data.meshes.new(sn)
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(sn, m)
        o.location = sl
        o.data.materials.append(mat_flag)
        col.objects.link(o)

    # 池底与四壁
    bm_b = bmesh.new()
    bmesh.ops.create_cube(bm_b, size=1.0)
    bmesh.ops.scale(bm_b, vec=(6.4, 6.4, 0.3), verts=bm_b.verts)
    mb = bpy.data.meshes.new("PoolBottom")
    bm_b.to_mesh(mb)
    bm_b.free()
    ob = bpy.data.objects.new("PoolBottom", mb)
    ob.location = (-0.2, 0.2, -1.25)
    ob.data.materials.append(mat_stone)
    col.objects.link(ob)

    # 池口厚重原木包边横枋（参考图极具质感的湿木边框！）
    curb_segs = [
        ((-3.3, -2.9, 0.04), (2.9, -2.9, 0.04)),
        ((-3.3,  3.3, 0.04), (2.9,  3.3, 0.04)),
        ((-3.3, -2.9, 0.04), (-3.3, 3.3, 0.04)),
        ((2.9,  -2.9, 0.04), (2.9,  3.3, 0.04)),
    ]
    for i, (p0, p1) in enumerate(curb_segs):
        v0, v1 = Vector(p0), Vector(p1)
        dv = v1 - v0
        bm_c = bmesh.new()
        bmesh.ops.create_cube(bm_c, size=1.0)
        bmesh.ops.scale(bm_c, vec=(dv.length + 0.35, 0.34, 0.22), verts=bm_c.verts)
        mc = bpy.data.meshes.new(f"PoolTimberCurb_{i}")
        bm_c.to_mesh(mc)
        bm_c.free()
        oc = bpy.data.objects.new(f"PoolTimberCurb_{i}", mc)
        oc.location = (v0 + v1) * 0.5
        oc.rotation_euler = (0, 0, math.atan2(dv.y, dv.x))
        oc.data.materials.append(mat_wood)
        col.objects.link(oc)

    # 深青色沸腾水波池面（Z = -0.32m）
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=24, y_segments=24, size=3.1)
    mw = bpy.data.meshes.new("QuenchPoolWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("QuenchPoolWater", mw)
    ow.location = (-0.2, 0.2, -0.32)
    ow.data.materials.append(mat_water)
    col.objects.link(ow)

    # 左侧两道粗凿青石引水槽 + 倾泻白沫水瀑（前景左下与中左！）
    for idx, (ay, az_hi, az_lo) in enumerate([(-2.0, 0.45, 0.06), (1.35, 1.05, 0.38)]):
        # 槽底与双侧厚石槽壁
        for dz, dy, sh, sw in [(0.0, 0.0, 0.18, 0.85), (0.20, -0.36, 0.34, 0.16), (0.20, 0.36, 0.34, 0.16)]:
            bm_a = bmesh.new()
            bmesh.ops.create_cube(bm_a, size=1.0)
            bmesh.ops.scale(bm_a, vec=(3.6, sw, sh), verts=bm_a.verts)
            ma = bpy.data.meshes.new(f"Aqueduct_{idx}_{dy:.2f}")
            bm_a.to_mesh(ma)
            bm_a.free()
            oa = bpy.data.objects.new(f"Aqueduct_{idx}_{dy:.2f}", ma)
            oa.location = (-4.55, ay + dy, (az_hi + az_lo) * 0.5 + dz)
            oa.rotation_euler = (0, math.radians(8.5), 0)
            oa.data.materials.append(mat_stone)
            apply_weathering(oa, strength=0.03, subdiv=1, tex_name="Z12_AqDisp", scale=0.35)
            col.objects.link(oa)
        # 槽内奔流与入池自然起伏白沫水瀑 + 池面激起白色浪花圈！
        bm_f = bmesh.new()
        nx_f, ny_f = 10, 6
        fverts = []
        for k in range(nx_f + 1):
            t = k / nx_f
            fx = -4.8 + t * 2.55 if k < 4 else -2.85 + ((k - 4) / (nx_f - 4)) * 0.72
            fz = (az_hi - (az_hi - az_lo) * (k / 4.0) + 0.14) if k < 4 else (az_lo + 0.14 - (((k - 4) / (nx_f - 4)) ** 1.6) * (az_lo + 0.50))
            row = []
            for j in range(ny_f + 1):
                wy = ay - 0.26 + 0.52 * (j / ny_f)
                jit = 0.025 * math.sin(k * 2.1 + j * 1.9)
                row.append(bm_f.verts.new((fx, wy, fz + jit)))
            fverts.append(row)
        for k in range(nx_f):
            for j in range(ny_f):
                bm_f.faces.new((fverts[k][j], fverts[k][j + 1], fverts[k + 1][j + 1], fverts[k + 1][j])).smooth = True
        mf = bpy.data.meshes.new(f"AqueductWaterfall_{idx}")
        bm_f.to_mesh(mf)
        bm_f.free()
        of = bpy.data.objects.new(f"AqueductWaterfall_{idx}", mf)
        of.data.materials.append(mat_foam)
        col.objects.link(of)
        # 落水激荡白沫水花圈
        bm_sp = bmesh.new()
        bmesh.ops.create_icosphere(bm_sp, subdivisions=2, radius=0.45)
        for v in bm_sp.verts:
            v.co.z = max(0.0, v.co.z) * 0.18
        msp = bpy.data.meshes.new(f"SplashFoam_{idx}")
        bm_sp.to_mesh(msp)
        bm_sp.free()
        osp = bpy.data.objects.new(f"SplashFoam_{idx}", msp)
        osp.location = (-2.15, ay, -0.32)
        osp.data.materials.append(mat_foam)
        col.objects.link(osp)

    # 后侧与左侧略高 0.95m 的苔石护台基座（支撑 U 形环廊）
    for sn, sl, sc in [
        ("RearStoneBench", (0.0, 6.2, 0.45), (20.0, 4.4, 0.96)),
        ("LeftStoneBench", (-6.8, 1.5, 0.45), (3.8, 12.0, 0.96)),
    ]:
        bm_s = bmesh.new()
        bmesh.ops.create_cube(bm_s, size=1.0)
        bmesh.ops.scale(bm_s, vec=sc, verts=bm_s.verts)
        ms = bpy.data.meshes.new(sn)
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(sn, ms)
        os_.location = sl
        os_.data.materials.append(mat_stone)
        apply_weathering(os_, strength=0.045, subdiv=2, tex_name="Z12_BenchDisp", scale=0.4)
        col.objects.link(os_)


def build_gantry_and_redhot_ding(col, mat_wood, mat_rope, mat_iron, mat_redhot, mat_fire, mat_steam, rng):
    """跨池重木龙门滑轮吊架 + 悬吊入水、通红发烫、冷雾沸腾的巨型青铜大鼎！"""
    # 1. 粗壮重木龙门架（左柱 (-2.8, 1.6), 右柱 (4.4, -1.8), 顶横梁高 4.65m！）
    p_l, p_r = Vector((-2.8, 1.6, 0.0)), Vector((4.4, -1.8, 0.0))
    h_top = 4.65
    for tag, p in [("L", p_l), ("R", p_r)]:
        add_cyl(f"GantryPost_{tag}", p - Vector((0, 0, 0.1)), p + Vector((0, 0, h_top + 0.55)), 0.24, 0.21, mat_wood, col, 10)
        # 底部三角木斜撑
        add_cyl(f"GantryStrut1_{tag}", p + Vector((0, -1.15, 0.0)), p + Vector((0, 0, 1.85)), 0.11, 0.10, mat_wood, col, 7)
        add_cyl(f"GantryStrut2_{tag}", p + Vector((0,  1.15, 0.0)), p + Vector((0, 0, 1.85)), 0.11, 0.10, mat_wood, col, 7)
        # 缠柱粗麻绳
        for rk in range(4):
            rz = 2.6 + rk * 0.05
            add_cyl(f"GantryRope_{tag}_{rk}", (p.x, p.y, rz), (p.x, p.y, rz + 0.035), 0.26, 0.26, mat_rope, col, 14)

    beam_l = p_l + Vector((0, 0, h_top))
    beam_r = p_r + Vector((0, 0, h_top))
    dv_b = (beam_r - beam_l).normalized()
    add_cyl("GantryCrossBeam", beam_l - dv_b * 0.75, beam_r + dv_b * 0.75, 0.22, 0.22, mat_wood, col, 10)
    # 梁柱斜撑
    add_cyl("GantryKnee_L", p_l + Vector((0, 0, h_top - 1.35)), beam_l + dv_b * 1.35, 0.12, 0.11, mat_wood, col, 7)
    add_cyl("GantryKnee_R", p_r + Vector((0, 0, h_top - 1.35)), beam_r - dv_b * 1.35, 0.12, 0.11, mat_wood, col, 7)

    # 2. 双滑轮组与粗麻吊绳（中心点 mid = (0.8, -0.1) 正好悬在淬火池中心偏右！）
    mid_top = beam_l.lerp(beam_r, 0.50)
    dx, dy = mid_top.x, mid_top.y
    for pz in (h_top - 0.55, h_top - 1.75):
        bm_p = bmesh.new()
        bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=16, radius1=0.24, radius2=0.24, depth=0.14)
        mp = bpy.data.meshes.new(f"Pulley_{pz:.1f}")
        bm_p.to_mesh(mp)
        bm_p.free()
        op = bpy.data.objects.new(f"Pulley_{pz:.1f}", mp)
        op.location = (dx, dy, pz)
        op.rotation_euler = (math.pi * 0.5, 0, math.radians(-24))
        op.data.materials.append(mat_wood)
        col.objects.link(op)
    add_cyl("HoistRope_Main1", (dx - 0.12, dy, h_top), (dx - 0.12, dy, h_top - 1.85), 0.028, 0.028, mat_rope, col, 6)
    add_cyl("HoistRope_Main2", (dx + 0.12, dy, h_top), (dx + 0.12, dy, h_top - 1.85), 0.028, 0.028, mat_rope, col, 6)
    # 吊绳斜向两侧滑轮拉向工匠手中
    add_cyl("PullRope_R", (dx + 0.18, dy, h_top - 0.45), (3.45, -1.65, 1.35), 0.024, 0.024, mat_rope, col, 6)

    # 3. 刚入冷水、腹内炽红发烫的巨型青铜大鼎（深浸入 Z=-0.32m 沸腾池水中，水花飞溅！）
    dz_d = -0.92
    s = 2.05
    bm_d = bmesh.new()
    segs = 26
    rings = [(0.34 * s, 0.16 * s), (0.46 * s, 0.36 * s), (0.68 * s, 0.42 * s), (0.86 * s, 0.39 * s), (0.94 * s, 0.45 * s)]
    rv = [[bm_d.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)] for (z, r) in rings]
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm_d.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i])).smooth = True
    bm_d.faces.new(list(reversed(rv[0])))
    md = bpy.data.meshes.new("QuenchHeroDing")
    bm_d.to_mesh(md)
    bm_d.free()
    od = bpy.data.objects.new("QuenchHeroDing", md)
    od.location = (dx, dy, dz_d)
    od.data.materials.append(mat_redhot)
    col.objects.link(od)

    # 鼎三足与双立耳（吊绳系于双耳）
    for k in range(3):
        a = k * 2.094 + 0.4
        add_cyl(f"QDingLeg_{k}", (dx + math.cos(a) * 0.52, dy + math.sin(a) * 0.52, dz_d + 0.85),
                (dx + math.cos(a) * 0.56, dy + math.sin(a) * 0.56, dz_d - 0.1), 0.13, 0.11, mat_redhot, col, 8)
    for side in (-1, 1):
        ex = dx + side * 0.82
        add_cyl(f"QDingEarA_{side}", (ex, dy - 0.12, dz_d + 1.85), (ex, dy - 0.12, dz_d + 2.32), 0.06, 0.055, mat_redhot, col, 6)
        add_cyl(f"QDingEarB_{side}", (ex, dy + 0.12, dz_d + 1.85), (ex, dy + 0.12, dz_d + 2.32), 0.06, 0.055, mat_redhot, col, 6)
        add_cyl(f"QDingEarT_{side}", (ex, dy - 0.12, dz_d + 2.32), (ex, dy + 0.12, dz_d + 2.32), 0.06, 0.06, mat_redhot, col, 6)
        # 吊绳下挂至双耳
        add_cyl(f"SlingRope_{side}", (dx, dy, h_top - 1.88), (ex, dy, dz_d + 2.28), 0.028, 0.028, mat_rope, col, 6)

    # 鼎口内赤红余温发光池 + 暖橙水雾底光（照亮周围沸腾蒸汽与水花！）
    bm_g = bmesh.new()
    bmesh.ops.create_cone(bm_g, cap_ends=True, cap_tris=False, segments=18, radius1=0.78, radius2=0.78, depth=0.08)
    mg = bpy.data.meshes.new("QDingInnerGlow")
    bm_g.to_mesh(mg)
    bm_g.free()
    og = bpy.data.objects.new("QDingInnerGlow", mg)
    og.location = (dx, dy, dz_d + 1.78)
    og.visible_volume_scatter = False
    og.data.materials.append(mat_fire)
    col.objects.link(og)
    add_safe_point_light("QDingHeatGlow", (dx, dy, dz_d + 2.15), 1150.0, (1.0, 0.38, 0.07), 0.55, col)

    # 4. 从水面与巨鼎四周滚滚升腾的浓郁乳白淬火冷雾（核心气氛！）
    steam_clouds = [
        (dx, dy, 0.55, 2.2, 2.0, 1.35),
        (dx - 0.55, dy + 0.45, 1.55, 2.0, 1.9, 1.65),
        (dx + 0.65, dy + 0.35, 2.45, 2.3, 2.0, 1.95),
        (dx + 0.25, dy + 0.85, 3.65, 2.6, 2.2, 2.05),
        (dx - 1.45, dy - 0.25, 0.35, 1.7, 1.5, 0.85),
    ]
    for i, (sx, sy, sz, rx, ry, rz) in enumerate(steam_clouds):
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=3, radius=1.0)
        bmesh.ops.scale(bm_s, vec=(rx, ry, rz), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"QuenchSteam_{i}")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"QuenchSteam_{i}", ms)
        os_.location = (sx, sy, sz)
        os_.visible_shadow = False
        os_.visible_glossy = False
        os_.data.materials.append(mat_steam)
        col.objects.link(os_)


def build_u_courtyard_sheds_and_furnaces(col, mat_wood, mat_thatch, mat_earth, mat_fire, mat_steam, rng):
    """三面 U 形环绕淬火池的周代茅草铸坊敞廊 + 廊下 3 座红火退火炉！"""
    def _shed_wing(name, loc, width, depth, yaw_deg, z_base):
        cx, cy, cz = loc[0], loc[1], z_base
        ang = math.radians(yaw_deg)
        rot_m = Matrix.Rotation(ang, 4, 'Z')
        base = Vector((cx, cy, cz))

        def to_w(lx, ly, lz):
            return rot_m @ Vector((lx, ly, lz)) + base

        hw, hd = width * 0.5, depth * 0.5
        h_f, h_b = 2.85, 3.85
        n_c = max(3, int(width / 3.0) + 1)
        xs = [(-hw + 0.25) + (width - 0.50) * i / (n_c - 1) for i in range(n_c)]
        for ix, px in enumerate(xs):
            add_cyl(f"{name}_PF_{ix}", to_w(px, -hd + 0.25, 0), to_w(px, -hd + 0.25, h_f), 0.14, 0.125, mat_wood, col, 8)
            add_cyl(f"{name}_PB_{ix}", to_w(px,  hd - 0.25, 0), to_w(px,  hd - 0.25, h_b), 0.14, 0.125, mat_wood, col, 8)
            add_cyl(f"{name}_Tie_{ix}", to_w(px, -hd + 0.25, h_f), to_w(px, hd - 0.25, h_b), 0.11, 0.11, mat_wood, col, 7)
        add_cyl(f"{name}_BeamF", to_w(-hw - 0.4, -hd + 0.25, h_f), to_w(hw + 0.4, -hd + 0.25, h_f), 0.13, 0.13, mat_wood, col, 8)
        add_cyl(f"{name}_BeamB", to_w(-hw - 0.4,  hd - 0.25, h_b), to_w(hw + 0.4,  hd - 0.25, h_b), 0.13, 0.13, mat_wood, col, 8)
        # 顺坡亮茅草顶（坡面朝向院心镜头！）
        bm_t = bmesh.new()
        uv_l = bm_t.loops.layers.uv.new("UVMap")
        nx_t, ny_t = 22, 8
        w_ov = width + 1.0
        tv, bv = [], []
        for iy in range(ny_t + 1):
            ty = iy / ny_t
            ly = (-hd - 0.65) + (depth + 1.2) * ty
            lz = (h_f - 0.18) + (h_b - h_f + 0.25) * ty + 0.14
            tr, br = [], []
            for ix in range(nx_t + 1):
                tx = ix / nx_t
                lx = -w_ov * 0.5 + w_ov * tx
                tr.append(bm_t.verts.new((lx, ly, lz + 0.24 + rng.uniform(-0.025, 0.025))))
                br.append(bm_t.verts.new((lx, ly, lz)))
            tv.append(tr)
            bv.append(br)
        for iy in range(ny_t):
            for ix in range(nx_t):
                u0, u1, w0, w1 = ix / nx_t, (ix + 1) / nx_t, iy / ny_t, (iy + 1) / ny_t
                f = bm_t.faces.new((tv[iy][ix], tv[iy][ix + 1], tv[iy + 1][ix + 1], tv[iy + 1][ix]))
                f.smooth = True
                for lp, uv in zip(f.loops, [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]):
                    lp[uv_l].uv = uv
                bm_t.faces.new((bv[iy][ix], bv[iy + 1][ix], bv[iy + 1][ix + 1], bv[iy][ix + 1])).smooth = True
        mt = bpy.data.meshes.new(f"{name}_Thatch")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new(f"{name}_Thatch", mt)
        ot.location = base
        ot.rotation_euler = (0, 0, ang)
        ot.data.materials.append(mat_thatch)
        col.objects.link(ot)

        # 廊后夯土护墙
        bm_w = bmesh.new()
        bmesh.ops.create_cube(bm_w, size=1.0)
        bmesh.ops.scale(bm_w, vec=(width + 1.2, 0.9, 3.6), verts=bm_w.verts)
        mw = bpy.data.meshes.new(f"{name}_BackWall")
        bm_w.to_mesh(mw)
        bm_w.free()
        ow = bpy.data.objects.new(f"{name}_BackWall", mw)
        ow.location = to_w(0, hd + 0.25, 1.8)
        ow.rotation_euler = (0, 0, ang)
        ow.data.materials.append(mat_earth)
        col.objects.link(ow)

    # 正确朝向：三面敞廊柱列无缝合围中央水池，彻底消除转角透光白缝！
    _shed_wing("Wing_Back",  (0.5, 9.4, 0.92),  24.5, 4.0, 0,   0.92)
    _shed_wing("Wing_Left",  (-8.4, 1.4, 0.92), 18.5, 3.8, 90,  0.92)
    _shed_wing("Wing_Right", (9.2,  1.4, 0.0),  18.5, 3.8, -90, 0.0)

    # 后廊下 3 座平滑圆顶红火退火窑
    for i, (kx, ky, kz) in enumerate([(-4.6, 8.2, 0.92), (-1.2, 8.4, 0.92), (4.6, 8.4, 0.92)]):
        bm_k = bmesh.new()
        segs_k, rings_k = 22, 10
        rv_k = []
        for ir in range(rings_k + 1):
            v = ir / rings_k
            z = v * 2.15
            r = 1.15 * (0.28 + 0.72 * math.cos(v * math.pi * 0.48) ** 0.8)
            row = []
            for iseg in range(segs_k):
                th = 2 * math.pi * iseg / segs_k
                lx, ly = r * math.cos(th), r * math.sin(th)
                if ly < -r * 0.45 and abs(lx) < 0.48 and z < 0.95:
                    ly = -r * 0.12
                row.append(bm_k.verts.new((lx, ly, z)))
            rv_k.append(row)
        for ir in range(rings_k):
            for iseg in range(segs_k):
                nseg = (iseg + 1) % segs_k
                bm_k.faces.new((rv_k[ir][iseg], rv_k[ir][nseg], rv_k[ir + 1][nseg], rv_k[ir + 1][iseg])).smooth = True
        mk = bpy.data.meshes.new(f"RearKiln_{i}")
        bm_k.to_mesh(mk)
        bm_k.free()
        ok = bpy.data.objects.new(f"RearKiln_{i}", mk)
        ok.location = (kx, ky, kz)
        ok.data.materials.append(mat_earth)
        apply_weathering(ok, strength=0.045, subdiv=1, tex_name="Z12_KDisp", scale=0.35)
        col.objects.link(ok)
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=8, radius1=0.28, radius2=0.04, depth=0.62)
        mf = bpy.data.meshes.new(f"RearKilnFl_{i}")
        bm_f.to_mesh(mf)
        bm_f.free()
        of = bpy.data.objects.new(f"RearKilnFl_{i}", mf)
        of.location = (kx, ky - 0.95, kz + 0.36)
        of.visible_volume_scatter = False
        of.data.materials.append(mat_fire)
        col.objects.link(of)
        add_safe_point_light(f"RearKilnGlow_{i}", (kx, ky - 1.45, kz + 0.65), 620.0, (1.0, 0.44, 0.10), 0.36, col)


def build_cooled_bells_and_tongs(col, mat_bronze, mat_iron, mat_wood):
    """前景右下湿枕木上刚淬火冷却的一对青绿编钟 + 3 把长柄锻造铁钳 + 木水桶！"""
    # 湿枕木
    for ly in (-3.25, -2.55):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(1.45, 0.34, 0.24), verts=bm.verts)
        m = bpy.data.meshes.new(f"BellTimber_{ly:.2f}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"BellTimber_{ly:.2f}", m)
        o.location = (4.15, ly, 0.12)
        o.rotation_euler = (0, 0, math.radians(-14))
        o.data.materials.append(mat_wood)
        col.objects.link(o)
    # 一对带清晰钟枚凸乳的青铜编钟（古青铜质感！）
    for idx, (bx, by) in enumerate([(3.85, -3.15), (4.55, -2.65)]):
        bm_b = bmesh.new()
        bmesh.ops.create_cone(bm_b, cap_ends=True, cap_tris=False, segments=20, radius1=0.34, radius2=0.22, depth=0.78)
        for v in bm_b.verts:
            v.co.y *= 0.74
        for lv in range(3):
            lz = -0.14 + lv * 0.16
            rx = 0.30 - lv * 0.03
            ry = rx * 0.74
            for k in range(10):
                th = 2 * math.pi * k / 10.0
                ret = bmesh.ops.create_icosphere(bm_b, subdivisions=1, radius=0.026)
                for v in ret["verts"]:
                    v.co += Vector((rx * math.cos(th), ry * math.sin(th), lz))
        mb = bpy.data.meshes.new(f"CooledBell_{idx}")
        bm_b.to_mesh(mb)
        bm_b.free()
        ob = bpy.data.objects.new(f"CooledBell_{idx}", mb)
        ob.location = (bx, by, 0.24 + 0.39)
        ob.rotation_euler = (0, 0, math.radians(-18))
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.materials.append(mat_bronze)
        col.objects.link(ob)
        add_cyl(f"CooledBellLoop_{idx}", (bx, by, 1.0), (bx, by, 1.18), 0.075, 0.065, mat_bronze, col, 8)

    # 3 把长柄锻造大铁钳横放于前景湿青石板上（极富工业真实细节！）
    for i, (tx, ty, yaw) in enumerate([(1.95, -3.75, -38), (2.75, -2.55, -12), (-4.25, -0.45, 72)]):
        rot = Matrix.Rotation(math.radians(yaw), 4, 'Z')
        base = Vector((tx, ty, 0.04))
        add_cyl(f"TongsA_{i}", base + rot @ Vector((-0.75, -0.06, 0)), base + rot @ Vector((0.85, 0.05, 0)), 0.022, 0.018, mat_iron, col, 6)
        add_cyl(f"TongsB_{i}", base + rot @ Vector((-0.75,  0.06, 0)), base + rot @ Vector((0.85, -0.05, 0)), 0.022, 0.018, mat_iron, col, 6)

    # 湿木水桶
    for i, (kx, ky) in enumerate([(-4.65, -1.65), (4.25, -1.45)]):
        bm_bk = bmesh.new()
        bmesh.ops.create_cone(bm_bk, cap_ends=True, cap_tris=False, segments=16, radius1=0.22, radius2=0.28, depth=0.46)
        mbk = bpy.data.meshes.new(f"WaterBucket_{i}")
        bm_bk.to_mesh(mbk)
        bm_bk.free()
        obk = bpy.data.objects.new(f"WaterBucket_{i}", mbk)
        obk.location = (kx, ky, 0.23)
        obk.data.materials.append(mat_wood)
        col.objects.link(obk)


def build_worker(name, loc, yaw_deg, mats, col, rng, holding_tongs=True):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    mat_t = mats["tunics"][rng.randint(0, len(mats["tunics"]) - 1)]
    for sgn, sx, sy in [("L", -0.13, -0.18), ("R", 0.13, 0.18)]:
        add_cyl(f"{name}_Th_{sgn}", to_w(sx * 0.85, 0, 0.84), to_w(sx, sy * 0.45, 0.44), 0.088, 0.072, mats["pants"], col, 7)
        add_cyl(f"{name}_Sh_{sgn}", to_w(sx, sy * 0.45, 0.44), to_w(sx, sy, 0.02), 0.066, 0.052, mats["pants"], col, 7)
    bm = bmesh.new()
    segs = 12
    rings = [(0.62, 0.22, 0.16, 0.0), (0.85, 0.18, 0.14, 0.04), (1.28, 0.23, 0.15, 0.18), (1.38, 0.10, 0.09, 0.22)]
    rv = [[bm.verts.new((rx * math.cos(2 * math.pi * i / segs), ry * math.sin(2 * math.pi * i / segs) + dy, z)) for i in range(segs)] for (z, rx, ry, dy) in rings]
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i])).smooth = True
    mt = bpy.data.meshes.new(f"{name}_T")
    bm.to_mesh(mt)
    bm.free()
    ot = bpy.data.objects.new(f"{name}_T", mt)
    ot.location = base
    ot.rotation_euler = (0, 0, ang)
    ot.data.materials.append(mat_t)
    col.objects.link(ot)
    bm_h = bmesh.new()
    bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=8, radius=0.105)
    mh = bpy.data.meshes.new(f"{name}_H")
    bm_h.to_mesh(mh)
    bm_h.free()
    oh = bpy.data.objects.new(f"{name}_H", mh)
    oh.location = to_w(0.0, 0.24, 1.50)
    oh.data.materials.append(mats["skin"])
    col.objects.link(oh)
    add_cyl(f"{name}_AL", to_w(-0.22, 0.18, 1.24), to_w(-0.14, 0.65, 1.05), 0.056, 0.042, mat_t, col, 6)
    add_cyl(f"{name}_AR", to_w(0.22, 0.18, 1.24), to_w(0.14, 0.65, 1.05), 0.056, 0.042, mat_t, col, 6)
    if holding_tongs:
        add_cyl(f"{name}_Tong", to_w(0.0, 0.50, 1.05), to_w(0.0, 2.35, 0.85), 0.022, 0.018, mats["iron"], col, 6)


# ==============================================================================
# 4. 主组装流程
# ==============================================================================
def build_z12_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261219)

    setup_z12_lighting(scene)

    c_pol = make_col("01_QuenchPool_Aqueducts")
    c_gan = make_col("02_Gantry_RedHotDing_Steam")
    c_shd = make_col("03_U_Courtyard_Kilns")
    c_prp = make_col("04_CooledBells_Tongs")
    c_fig = make_col("05_Workers")
    c_cam = make_col("06_Camera")

    mat_flag = make_wet_flagstone_mat()
    mat_water = make_quench_water_mat()
    mat_foam = make_foam_cascade_mat()
    mat_redhot = make_redhot_bronze_mat()
    mat_steam = make_white_steam_vol_mat("Z12_Steam", density=0.42)
    mat_stone = make_box_pbr_mat("Z12_MossyStone", "mossy_stone_wall", val=0.56, sat=0.42, tint_rgb=(0.82, 0.84, 0.80), scale=0.65)
    mat_earth = make_box_pbr_mat("Z12_RammedEarth", "sandstone_cracks", val=0.60, sat=0.46, tint_rgb=(0.82, 0.68, 0.50), scale=0.42)
    mat_wood = make_box_pbr_mat("Z12_Timber", "rough_wood", val=0.36, sat=0.38, tint_rgb=(0.74, 0.65, 0.54), scale=0.75)
    mat_rope = make_box_pbr_mat("Z12_Rope", "reed_roof_04", val=0.68, sat=0.44, tint_rgb=(0.88, 0.78, 0.60), scale=1.8)
    mat_thatch = make_thatch_mat()
    mat_bronze = make_metal_mat("Z12_CooledBronze", (0.065, 0.115, 0.088), rough=0.46, metal=0.72)
    mat_iron = make_metal_mat("Z12_Iron", (0.055, 0.055, 0.058), rough=0.48, metal=0.84)
    mat_fire = make_fire_mat(strength=16.0)

    worker_mats = {
        "tunics": [
            make_cloth_mat("Z12_T1", (0.11, 0.09, 0.068)),
            make_cloth_mat("Z12_T2", (0.09, 0.075, 0.058)),
        ],
        "pants": make_cloth_mat("Z12_Pants", (0.055, 0.045, 0.036)),
        "skin": make_cloth_mat("Z12_Skin", (0.19, 0.115, 0.075)),
        "iron": mat_iron,
    }

    build_quenching_pool_and_aqueducts(c_pol, mat_flag, mat_stone, mat_wood, mat_water, mat_foam, rng)
    build_gantry_and_redhot_ding(c_gan, mat_wood, mat_rope, mat_iron, mat_redhot, mat_fire, mat_steam, rng)
    build_u_courtyard_sheds_and_furnaces(c_shd, mat_wood, mat_thatch, mat_earth, mat_fire, mat_steam, rng)
    build_cooled_bells_and_tongs(c_prp, mat_bronze, mat_iron, mat_wood)

    workers = [
        ("QW_Right1", (3.35, -0.65, 0.0),   82, True),
        ("QW_Right2", (4.15, -0.25, 0.0),   95, False),
        ("QW_Back1",  (-1.65, 3.65, 0.0), -145, True),
        ("QW_Back2",  (-0.55, 3.85, 0.0), -165, True),
    ]
    for wn, wl, wy, ht in workers:
        build_worker(wn, wl, wy, worker_mats, c_fig, rng, holding_tongs=ht)

    cam_d = bpy.data.cameras.new("Z12_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 220.0
    cam_o = bpy.data.objects.new("Z12_HeroCam", cam_d)
    cam_o.location = (-0.65, -7.85, 2.38)
    direction = Vector((0.35, 2.2, 1.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z12_淬火引水池与冷雾石槽场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z12_淬火引水池与冷雾石槽场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z12 v1 Photoreal Quenching Pool & Cold Mist rendered: {out_jpg}")


if __name__ == "__main__":
    build_z12_scene()
