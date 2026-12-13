# -*- coding: utf-8 -*-
"""
Z11 铸后破范与粗修锉磨大场 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代大型青铜礼器“破范脱模 + 吊装清芯 + 锉磨打磨”露天石砌大场：
1. 【22.5mm 宽广院落全景构图】：
   - 前景左：成堆砸碎的红褐焦黑陶范残片（曲面孤瓣瓦壳、碎渣丘、装满碎范的竹筐、独轮木推车）与挥锤破范工匠；
   - 前景右：厚重苔石底座上矗立的巨型新铸青铜鼎 + 跪地持砺石细磨鼎足的修整匠师 + 铁锤 + 木推车；
   - 场中两大视觉焦点：横卧枕木架上的巨型带枚青铜编钟（深邃空心钟口+36颗凸枚+立姿锉磨匠）+ 左中石台直立编钟；
   - 中景双座带木绞盘的 A 字重木吊架（悬吊斜放与直立两座大编钟）+ 青铜大鼎 + 暖火铁炭盆；
2. 【中后石砌挡土墙 + 双石阶 + 多级夯土台地与三座茅草大棚】：
   - 厚重干砌苔石挡土墙（高 1.8m）配两座宽青石阶与木梯；
   - 左上大跨度悬山顶茅草工棚 + 中右茅草棚 + 左右两座红火冒烟圆顶退火窑；
   - 背景步步登高的周代夯土梯台、中央石阶与高踞天际线的顶层重木茅草敞亭 + 远林雾岚！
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


def apply_weathering(obj, strength=0.05, subdiv=2, tex_name="Z11_Disp", ttype='CLOUDS', scale=0.35):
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
# 1. 阴云铸坊大场天光 + Mist & Fog Glow
# ==============================================================================
def setup_z11_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z11_World")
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
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(145.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.16
        hsv.inputs["Value"].default_value = 0.92
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.30
        tint.inputs[7].default_value = (0.70, 0.74, 0.74, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.70, 0.74, 0.74, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z11_OvercastSun", type='SUN')
    sd.energy = 1.48
    sd.angle = math.radians(26.0)
    sd.color = (0.95, 0.94, 0.90)
    so = bpy.data.objects.new("Z11_OvercastSun", sd)
    so.rotation_euler = (math.radians(46.0), math.radians(-16.0), math.radians(30.0))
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
    scene.world.mist_settings.start = 24.0
    scene.world.mist_settings.depth = 80.0
    scene.world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z11_Comp", "CompositorNodeTree")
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
    m_mix.inputs[7].default_value = (0.70, 0.74, 0.74, 1.0)
    cl.new(m_mul.outputs["Value"], m_mix.inputs["Factor"])
    cl.new(rl.outputs["Image"], m_mix.inputs[6])

    final_out = m_mix.outputs[2]
    try:
        gl = cnt.new("CompositorNodeGlare")
        if "Type" in gl.inputs: gl.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in gl.inputs: gl.inputs["Threshold"].default_value = 1.40
        if "Strength" in gl.inputs: gl.inputs["Strength"].default_value = 0.28
        if "Size" in gl.inputs: gl.inputs["Size"].default_value = 0.65
        cl.new(m_mix.outputs[2], gl.inputs["Image"])
        final_out = gl.outputs["Image"]
    except Exception:
        pass
    cl.new(final_out, out_n.inputs["Image"])


# ==============================================================================
# 2. 世界空间 BOX 2K PBR 材质
# ==============================================================================
def make_wet_yard_mud_mat():
    m = bpy.data.materials.new("Z11_WetYard")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.48
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.48, 0.48, 0.48)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_02", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_rocks_01", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.50
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
    tint.inputs[7].default_value = (0.78, 0.67, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ns_p = nt.nodes.new("ShaderNodeTexNoise")
    ns_p.inputs["Scale"].default_value = 0.50
    ns_p.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns_p.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.36
    cr_r.color_ramp.elements[0].color = (0.10, 0.10, 0.10, 1.0)
    cr_r.color_ramp.elements[1].position = 0.54
    cr_r.color_ramp.elements[1].color = (0.88, 0.88, 0.88, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.5
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.72
    bp.inputs["Distance"].default_value = 0.04
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_scorched_shard_mat():
    """高温浇铸后砸碎的红褐焦黑陶范残片（外壁红陶 + 局部焦黑烟炱斑块！）"""
    m = bpy.data.materials.new("Z11_ScorchedMoldShard")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.92
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "clay_plaster", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.8
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30
    cr.color_ramp.elements[0].color = (0.08, 0.055, 0.042, 1.0)    # 浇铸内壁焦黑
    cr.color_ramp.elements[1].position = 0.68
    cr.color_ramp.elements[1].color = (0.44, 0.24, 0.145, 1.0)     # 烧结红褐陶壳
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.blend_type = 'MULTIPLY'
    mix0.inputs["Factor"].default_value = 0.55
    nt.links.new(cr.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_c.outputs["Color"], mix0.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = 1.38
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_c.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.15
    bp.inputs["Distance"].default_value = 0.025
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_cast_bronze_mat():
    """刚破范脱模的厚重周代青铜礼器（暗古铜底色 + 青绿氧化斑驳 + 金属光泽！）"""
    m = bpy.data.materials.new("Z11_CastZhouBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.44
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.4, 1.4, 1.4)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_br = os.path.join(lib.TEX_AAA, "green_metal_rust", "Diffuse.jpg")
    a_b = _add_box_tex(nt, d_br, 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.72
    hsv.inputs["Value"].default_value = 0.66
    nt.links.new(a_b.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.65
    tint.inputs[7].default_value = (0.64, 0.78, 0.60, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.55
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_b.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_stone_mat():
    m = bpy.data.materials.new("Z11_CyclopeanStone")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28
    bsdf.inputs["Roughness"].default_value = 0.85
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "mossy_stone_wall", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_l = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "lichen_rock", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.45
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_l.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.42
    hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(hsv.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.15
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_rammed_earth_mat():
    m = bpy.data.materials.new("Z11_RammedEarth")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.93
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 0.35, 0.50)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "sandstone_cracks", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.64
    nt.links.new(a_s.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.82
    tint.inputs[7].default_value = (0.86, 0.72, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_s.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.95
    bp.inputs["Distance"].default_value = 0.06
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wood_mat(name, folder="rough_wood", val=0.38, sat=0.42, tint_rgb=(0.74, 0.64, 0.52)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    bsdf.inputs["Roughness"].default_value = 0.88
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.75, 0.75, 0.75)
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
    ao.inputs["Distance"].default_value = 0.8
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_w.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.95
    bp.inputs["Distance"].default_value = 0.032
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    m = bpy.data.materials.new("Z11_ReedThatch")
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
    mix_uv.inputs["Factor"].default_value = 0.08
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
    hsv.inputs["Saturation"].default_value = 0.44
    hsv.inputs["Value"].default_value = 1.06
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.58
    tint.inputs[7].default_value = (0.94, 0.85, 0.68, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.8
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.58
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_r.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.4
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_fire_mat(strength=14.0):
    m = bpy.data.materials.new("Z11_Fire")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    em.inputs["Color"].default_value = (1.0, 0.44, 0.08, 1.0)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_smoke_mat(col=(0.45, 0.47, 0.48), density=0.55):
    m = bpy.data.materials.new("Z11_Smoke")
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
    ns.inputs["Scale"].default_value = 0.48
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


def make_cloth_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ==============================================================================
# 3. 英雄青铜巨编钟（空心合瓦形+36凸枚+钟钮）、巨青铜鼎、破范弧形残片堆与吊架
# ==============================================================================
def build_hero_bronze_bell(name, loc, scale, rot_euler_deg, mat_bronze, col):
    """高精度空心合瓦形西周大编钟（可见空心钟腔、鼓部凸枚、顶部钟钮！）"""
    s = scale
    bm = bmesh.new()
    segs = 24
    rings = 10
    h = 1.65 * s
    thick = 0.075 * s
    outer, inner = [], []
    for ir in range(rings + 1):
        v = ir / rings
        z = v * h
        rx = (0.64 - 0.20 * v) * s
        ry = rx * 0.74
        ro_r, ri_r = [], []
        for i in range(segs):
            th = 2 * math.pi * i / segs
            ro_r.append(bm.verts.new((rx * math.cos(th), ry * math.sin(th), z)))
            ri_r.append(bm.verts.new(((rx - thick) * math.cos(th), (ry - thick) * math.sin(th), z)))
        outer.append(ro_r)
        inner.append(ri_r)
    for ir in range(rings):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((outer[ir][i], outer[ir][ni], outer[ir + 1][ni], outer[ir + 1][i])).smooth = True
            bm.faces.new((inner[ir][ni], inner[ir][i], inner[ir + 1][i], inner[ir + 1][ni])).smooth = True
    # 封底口厚度与封顶板
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((outer[0][i], inner[0][i], inner[0][ni], outer[0][ni]))
    bm.faces.new(outer[rings])
    bm.faces.new(list(reversed(inner[rings])))

    # 钟身三排凸起“钟枚”乳钉
    for lv in range(3):
        lz = (0.58 + lv * 0.30) * s
        rx = (0.64 - 0.20 * (lz / h)) * s + 0.02 * s
        ry = rx * 0.74
        for k in range(12):
            th = 2 * math.pi * k / 12.0
            ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.048 * s)
            for v in ret["verts"]:
                v.co += Vector((rx * math.cos(th), ry * math.sin(th), lz))
    # 顶部厚重钟钮环
    ret_u = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.14 * s, radius2=0.12 * s, depth=0.34 * s)
    bmesh.ops.translate(bm, vec=(0, 0, h + 0.16 * s), verts=ret_u["verts"])

    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot_euler_deg)
    o.data.materials.append(mat_bronze)
    col.objects.link(o)
    return o


def build_hero_bronze_ding(name, loc, scale, mat_bronze, col):
    cx, cy, cz, s = loc[0], loc[1], loc[2], scale
    bm = bmesh.new()
    segs = 22
    rings = [(0.34 * s, 0.16 * s), (0.46 * s, 0.36 * s), (0.68 * s, 0.42 * s), (0.86 * s, 0.39 * s), (0.94 * s, 0.45 * s)]
    rv = [[bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)] for (z, r) in rings]
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i])).smooth = True
    bm.faces.new(list(reversed(rv[0])))
    m = bpy.data.meshes.new(f"{name}_Body")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Body", m)
    o.location = (cx, cy, cz)
    o.data.materials.append(mat_bronze)
    col.objects.link(o)
    for k in range(3):
        a = k * 2.094 + 0.4
        add_cyl(f"{name}_Leg_{k}", (cx + math.cos(a) * 0.26 * s, cy + math.sin(a) * 0.26 * s, cz + 0.44 * s),
                (cx + math.cos(a) * 0.28 * s, cy + math.sin(a) * 0.28 * s, cz), 0.068 * s, 0.056 * s, mat_bronze, col, 9)
    for side in (-1, 1):
        ex = cx + side * 0.40 * s
        add_cyl(f"{name}_EA_{side}", (ex, cy - 0.07 * s, cz + 0.92 * s), (ex, cy - 0.07 * s, cz + 1.18 * s), 0.032 * s, 0.030 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_EB_{side}", (ex, cy + 0.07 * s, cz + 0.92 * s), (ex, cy + 0.07 * s, cz + 1.18 * s), 0.032 * s, 0.030 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_ET_{side}", (ex, cy - 0.07 * s, cz + 1.18 * s), (ex, cy + 0.07 * s, cz + 1.18 * s), 0.034 * s, 0.034 * s, mat_bronze, col, 6)


def build_broken_mold_shards_pile(name, loc, rx, ry, n_shells, mat_shard, col, rng):
    """破范弧形红褐陶壳大堆（底层红褐碎陶渣土丘 + 42 块自然锯齿风化破裂范壳，绝不悬空！）"""
    cx, cy, cz = loc
    # 底层破碎红陶渣土丘（无缝融入泥地）
    bm_b = bmesh.new()
    bmesh.ops.create_icosphere(bm_b, subdivisions=3, radius=1.0)
    for v in bm_b.verts:
        v.co.x *= rx * 0.96
        v.co.y *= ry * 0.96
        v.co.z = max(0.0, v.co.z) * 0.56
    mb = bpy.data.meshes.new(f"{name}_RubbleBase")
    bm_b.to_mesh(mb)
    bm_b.free()
    ob = bpy.data.objects.new(f"{name}_RubbleBase", mb)
    ob.location = (cx, cy, cz - 0.02)
    ob.data.materials.append(mat_shard)
    apply_weathering(ob, strength=0.075, subdiv=1, tex_name="Z11_RubDisp", scale=0.30)
    col.objects.link(ob)

    bm = bmesh.new()
    for i in range(n_shells):
        a = rng.uniform(0, 6.28)
        rad = rng.random() ** 0.65
        px = math.cos(a) * rx * rad
        py = math.sin(a) * ry * rad
        pz = max(0.04, (1.0 - rad * 0.85) * 0.58) * rng.uniform(0.55, 1.05)
        r_sh = rng.uniform(0.22, 0.42)
        h_sh = rng.uniform(0.20, 0.38)
        thick = rng.uniform(0.055, 0.085)
        arc = rng.uniform(1.2, 2.3)
        rot = Euler((rng.uniform(-0.85, 0.85), rng.uniform(-0.85, 0.85), rng.uniform(0, 6.28)), 'XYZ').to_matrix()
        segs = 7
        vo0, vo1, vi0, vi1 = [], [], [], []
        for k in range(segs + 1):
            th = -arc * 0.5 + arc * k / segs
            c, s_t = math.cos(th), math.sin(th)
            vo0.append(bm.verts.new(rot @ Vector((r_sh * c, r_sh * s_t, 0)) + Vector((px, py, pz))))
            vo1.append(bm.verts.new(rot @ Vector((r_sh * 0.92 * c, r_sh * 0.92 * s_t, h_sh)) + Vector((px, py, pz))))
            vi0.append(bm.verts.new(rot @ Vector(((r_sh - thick) * c, (r_sh - thick) * s_t, 0)) + Vector((px, py, pz))))
            vi1.append(bm.verts.new(rot @ Vector(((r_sh * 0.92 - thick) * c, (r_sh * 0.92 - thick) * s_t, h_sh)) + Vector((px, py, pz))))
        for k in range(segs):
            bm.faces.new((vo0[k], vo0[k + 1], vo1[k + 1], vo1[k]))
            bm.faces.new((vi0[k + 1], vi0[k], vi1[k], vi1[k + 1]))
            bm.faces.new((vo1[k], vo1[k + 1], vi1[k + 1], vi1[k]))
            bm.faces.new((vi0[k], vi0[k + 1], vo0[k + 1], vo0[k]))
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (cx, cy, cz)
    o.data.materials.append(mat_shard)
    apply_weathering(o, strength=0.032, subdiv=1, tex_name="Z11_ShardDisp", scale=0.22)
    col.objects.link(o)


def build_aframe_winch_crane(name, loc, yaw_deg, mat_wood, mat_rope, col):
    """周代重木 A 字斜拉吊架 + 滚筒木绞盘"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    tip = to_w(0.0, 0.95, 4.95)
    add_cyl(f"{name}_LegL", to_w(-1.15, -0.45, 0.0), tip, 0.12, 0.095, mat_wood, col, 8)
    add_cyl(f"{name}_LegR", to_w(1.15,  -0.45, 0.0), tip, 0.12, 0.095, mat_wood, col, 8)
    add_cyl(f"{name}_BackStay", to_w(0.0, -2.15, 0.0), tip, 0.10, 0.09, mat_wood, col, 7)
    add_cyl(f"{name}_Cross", to_w(-0.92, -0.10, 1.35), to_w(0.92, -0.10, 1.35), 0.08, 0.08, mat_wood, col, 7)
    # 绞盘滚筒与吊绳
    add_cyl(f"{name}_WinchDrum", to_w(-0.65, -1.65, 0.85), to_w(0.65, -1.65, 0.85), 0.26, 0.26, mat_wood, col, 12)
    add_cyl(f"{name}_RopeUp", to_w(0.0, -1.65, 1.05), tip, 0.025, 0.025, mat_rope, col, 6)
    add_cyl(f"{name}_RopeDrop", tip, to_w(0.0, 0.95, 2.05), 0.028, 0.028, mat_rope, col, 6)


def build_gable_thatch_pavilion(name, loc, width, depth, h_eave, yaw_deg, mat_wood, mat_thatch, mat_stone, col, rng):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    hw, hd = width * 0.5, depth * 0.5
    ridge_z = h_eave + depth * 0.34
    n_c = max(2, int(width / 2.8) + 1)
    xs = [(-hw + 0.25) + (width - 0.50) * i / (n_c - 1) for i in range(n_c)]
    for ix, px in enumerate(xs):
        for py in (-hd + 0.25, hd - 0.25):
            add_cyl(f"{name}_P_{ix}_{py:+.1f}", to_w(px, py, 0), to_w(px, py, h_eave), 0.13, 0.115, mat_wood, col, 8)
            if ix < n_c - 1:
                add_cyl(f"{name}_Br_{ix}_{py:+.1f}", to_w(px, py, h_eave - 0.72), to_w(px + 0.72, py, h_eave - 0.05), 0.065, 0.06, mat_wood, col, 6)
        add_cyl(f"{name}_Tie_{ix}", to_w(px, -hd + 0.25, h_eave), to_w(px, hd - 0.25, h_eave), 0.11, 0.11, mat_wood, col, 7)
        add_cyl(f"{name}_KP_{ix}", to_w(px, 0, h_eave), to_w(px, 0, ridge_z), 0.09, 0.08, mat_wood, col, 7)
    add_cyl(f"{name}_BeamF", to_w(-hw - 0.4, -hd + 0.25, h_eave), to_w(hw + 0.4, -hd + 0.25, h_eave), 0.12, 0.12, mat_wood, col, 8)
    add_cyl(f"{name}_BeamB", to_w(-hw - 0.4, hd - 0.25, h_eave), to_w(hw + 0.4, hd - 0.25, h_eave), 0.12, 0.12, mat_wood, col, 8)
    add_cyl(f"{name}_Ridge", to_w(-hw - 0.5, 0, ridge_z + 0.14), to_w(hw + 0.5, 0, ridge_z + 0.14), 0.10, 0.10, mat_wood, col, 8)

    for sgn, y_lo, y_hi in [("F", -hd - 0.65, 0.02), ("B", hd + 0.65, -0.02)]:
        bm_t = bmesh.new()
        uv_l = bm_t.loops.layers.uv.new("UVMap")
        nx_t, ny_t = 18, 8
        w_ov = width + 1.1
        tv, bv = [], []
        for iy in range(ny_t + 1):
            ty = iy / ny_t
            ly = y_lo + (y_hi - y_lo) * ty
            lz = (h_eave - 0.22) + (ridge_z - (h_eave - 0.22)) * ty + 0.14
            tr, br = [], []
            for ix in range(nx_t + 1):
                tx = ix / nx_t
                lx = -w_ov * 0.5 + w_ov * tx
                tr.append(bm_t.verts.new((lx, ly, lz + 0.24 + rng.uniform(-0.025, 0.025))))
                br.append(bm_t.verts.new((lx, ly, lz)))
            tv.append(tr)
            bv.append(br)
        def _q(v0, v1, v2, v3, u0, u1, w0, w1):
            f = bm_t.faces.new((v0, v1, v2, v3))
            f.smooth = True
            for lp, uv in zip(f.loops, [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]):
                lp[uv_l].uv = uv

        for iy in range(ny_t):
            for ix in range(nx_t):
                u0, u1, w0, w1 = ix / nx_t, (ix + 1) / nx_t, iy / ny_t, (iy + 1) / ny_t
                _q(tv[iy][ix], tv[iy][ix + 1], tv[iy + 1][ix + 1], tv[iy + 1][ix], u0, u1, w0, w1)
                _q(bv[iy][ix], bv[iy + 1][ix], bv[iy + 1][ix + 1], bv[iy][ix + 1], u0, u1, w0, w1)
        # 封闭四周厚草檐边缘，杜绝白缝透光！
        for ix in range(nx_t):
            _q(bv[0][ix], bv[0][ix + 1], tv[0][ix + 1], tv[0][ix], 0, 1, 0, 0.2)
            _q(bv[ny_t][ix + 1], bv[ny_t][ix], tv[ny_t][ix], tv[ny_t][ix + 1], 0, 1, 0, 0.2)
        for iy in range(ny_t):
            _q(bv[iy + 1][0], bv[iy][0], tv[iy][0], tv[iy + 1][0], 0, 1, 0, 0.2)
            _q(bv[iy][nx_t], bv[iy + 1][nx_t], tv[iy + 1][nx_t], tv[iy][nx_t], 0, 1, 0, 0.2)
        mt = bpy.data.meshes.new(f"{name}_Roof_{sgn}")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new(f"{name}_Roof_{sgn}", mt)
        ot.location = base
        ot.rotation_euler = (0, 0, ang)
        ot.data.materials.append(mat_thatch)
        col.objects.link(ot)
        # 屋面压草横杆
        py_p = y_lo + (y_hi - y_lo) * 0.35
        pz_p = (h_eave - 0.22) + (ridge_z - (h_eave - 0.22)) * 0.35 + 0.42
        add_cyl(f"{name}_Pole_{sgn}", to_w(-w_ov * 0.48, py_p, pz_p), to_w(w_ov * 0.48, py_p, pz_p), 0.042, 0.038, mat_wood, col, 7)


def build_worker(name, loc, yaw_deg, mats, col, rng, kneeling=False):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    mat_t = mats["tunics"][rng.randint(0, len(mats["tunics"]) - 1)]
    dz = -0.34 if kneeling else 0.0
    for sgn, sx, sy in [("L", -0.12, -0.14), ("R", 0.12, 0.14)]:
        add_cyl(f"{name}_Th_{sgn}", to_w(sx * 0.85, 0, 0.84 + dz), to_w(sx, sy * 0.45, 0.44 + dz * 0.6), 0.088, 0.072, mats["pants"], col, 7)
        add_cyl(f"{name}_Sh_{sgn}", to_w(sx, sy * 0.45, 0.44 + dz * 0.6), to_w(sx, sy, 0.02), 0.066, 0.052, mats["pants"], col, 7)
    bm = bmesh.new()
    segs = 12
    rings = [(0.62 + dz, 0.22, 0.16, 0.0), (0.85 + dz, 0.18, 0.14, 0.04), (1.28 + dz, 0.23, 0.15, 0.18), (1.38 + dz, 0.10, 0.09, 0.22)]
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
    oh.location = to_w(0.0, 0.24, 1.50 + dz)
    oh.data.materials.append(mats["skin"])
    col.objects.link(oh)
    add_cyl(f"{name}_AL", to_w(-0.22, 0.18, 1.24 + dz), to_w(-0.12, 0.62, 0.96 + dz), 0.056, 0.042, mat_t, col, 6)
    add_cyl(f"{name}_AR", to_w(0.22, 0.18, 1.24 + dz), to_w(0.14, 0.58, 1.06 + dz), 0.056, 0.042, mat_t, col, 6)


# ==============================================================================
# 4. 主组装流程
# ==============================================================================
def build_z11_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261218)

    setup_z11_lighting(scene)

    c_ter = make_col("01_Yard_Terraces")
    c_brz = make_col("02_HeroBells_Dings_Shards")
    c_shd = make_col("03_Sheds_Cranes_Kilns")
    c_fig = make_col("04_Artisans")
    c_cam = make_col("05_Camera")

    mat_mud = make_wet_yard_mud_mat()
    mat_shard = make_scorched_shard_mat()
    mat_bronze = make_cast_bronze_mat()
    mat_stone = make_stone_mat()
    mat_earth = make_rammed_earth_mat()
    mat_wood = make_wood_mat("Z11_Timber", "rough_wood", val=0.38, sat=0.40, tint_rgb=(0.74, 0.64, 0.52))
    mat_rope = make_wood_mat("Z11_Rope", "reed_roof_04", val=0.66, sat=0.46, tint_rgb=(0.88, 0.76, 0.56))
    mat_thatch = make_thatch_mat()
    mat_fire = make_fire_mat(strength=14.0)
    mat_smoke = make_smoke_mat(col=(0.45, 0.47, 0.48), density=0.58)

    worker_mats = {
        "tunics": [
            make_cloth_mat("Z11_T1", (0.11, 0.09, 0.065)),
            make_cloth_mat("Z11_T2", (0.09, 0.075, 0.058)),
            make_cloth_mat("Z11_T3", (0.135, 0.11, 0.078)),
        ],
        "pants": make_cloth_mat("Z11_Pants", (0.055, 0.044, 0.032)),
        "skin": make_cloth_mat("Z11_Skin", (0.195, 0.115, 0.074)),
    }

    # 1. 宽阔湿润破范大院地面 + 干砌苔石中层挡土墙 + 双青石阶 + 背景步步登高夯土梯台
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=64, y_segments=64, size=42.0)
    for v in bm_g.verts:
        v.co.z = 0.04 * math.sin(v.co.x * 0.42) * math.cos(v.co.y * 0.38)
    mg = bpy.data.meshes.new("Z11_YardGround")
    bm_g.to_mesh(mg)
    bm_g.free()
    og = bpy.data.objects.new("Z11_YardGround", mg)
    og.location = (0.0, 6.0, 0.0)
    og.data.materials.append(mat_mud)
    c_ter.objects.link(og)

    # 中后苔石挡土墙（高 1.85m，留出两段石阶缺口 X=-3.6 与 X=+4.2）
    for idx, (xa, xb) in enumerate([(-18.0, -5.0), (-2.2, 2.8), (5.6, 18.0)]):
        bm_w = bmesh.new()
        bmesh.ops.create_cube(bm_w, size=1.0)
        bmesh.ops.scale(bm_w, vec=(xb - xa, 1.4, 1.95), verts=bm_w.verts)
        bmesh.ops.subdivide_edges(bm_w, edges=bm_w.edges[:], cuts=4, use_grid_fill=True)
        mw = bpy.data.meshes.new(f"MidStoneWall_{idx}")
        bm_w.to_mesh(mw)
        bm_w.free()
        ow = bpy.data.objects.new(f"MidStoneWall_{idx}", mw)
        ow.location = ((xa + xb) * 0.5, 8.2, 0.92)
        ow.data.materials.append(mat_stone)
        apply_weathering(ow, strength=0.08, subdiv=1, tex_name="Z11_SWDisp", scale=0.45)
        c_ter.objects.link(ow)
    # 中层台地填土平台（Z=1.85m）
    bm_p1 = bmesh.new()
    bmesh.ops.create_cube(bm_p1, size=1.0)
    bmesh.ops.scale(bm_p1, vec=(40.0, 12.0, 1.9), verts=bm_p1.verts)
    mp1 = bpy.data.meshes.new("MidTerracePad")
    bm_p1.to_mesh(mp1)
    bm_p1.free()
    op1 = bpy.data.objects.new("MidTerracePad", mp1)
    op1.location = (0.0, 14.2, 0.90)
    op1.data.materials.append(mat_mud)
    c_ter.objects.link(op1)

    # 两段宽青石阶
    for sx in (-3.6, 4.2):
        for i in range(7):
            bm_s = bmesh.new()
            bmesh.ops.create_cube(bm_s, size=1.0)
            bmesh.ops.scale(bm_s, vec=(2.75, 0.45, 0.28), verts=bm_s.verts)
            ms = bpy.data.meshes.new(f"MidStair_{sx:.1f}_{i}")
            bm_s.to_mesh(ms)
            bm_s.free()
            os_ = bpy.data.objects.new(f"MidStair_{sx:.1f}_{i}", ms)
            os_.location = (sx, 6.4 + i * 0.38, 0.14 + i * 0.26)
            os_.data.materials.append(mat_stone)
            c_ter.objects.link(os_)

    # 背景三级全画幅绵延夯土梯台（宽 68m 绝不断边！）+ 中央登顶石阶 + 远景 CC0 林冠！
    for lv, (yt, zt, h_t) in enumerate([(18.5, 3.0, 2.6), (22.0, 5.2, 2.4)]):
        bm_t = bmesh.new()
        bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=(68.0, 6.0, h_t), verts=bm_t.verts)
        bmesh.ops.subdivide_edges(bm_t, edges=bm_t.edges[:], cuts=6, use_grid_fill=True)
        mt = bpy.data.meshes.new(f"UpperRammedTerrace_{lv}")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new(f"UpperRammedTerrace_{lv}", mt)
        ot.location = (0.0, yt, zt)
        ot.data.materials.append(mat_earth)
        apply_weathering(ot, strength=0.14, subdiv=1, tex_name="Z11_RTDisp", scale=0.6)
        c_ter.objects.link(ot)

    # 中央登顶长青石阶（直通顶层敞亭！）
    for i in range(14):
        bm_us = bmesh.new()
        bmesh.ops.create_cube(bm_us, size=1.0)
        bmesh.ops.scale(bm_us, vec=(2.6, 0.44, 0.34), verts=bm_us.verts)
        mus = bpy.data.meshes.new(f"UpperStair_{i}")
        bm_us.to_mesh(mus)
        bm_us.free()
        ous = bpy.data.objects.new(f"UpperStair_{i}", mus)
        ous.location = (4.2, 15.2 + i * 0.38, 2.0 + i * 0.31)
        ous.data.materials.append(mat_stone)
        c_ter.objects.link(ous)

    # 顶层夯土台后的真实 CC0 远林剪影（柔化整个天际线！）
    tree_dir = os.path.join(CC0_DIR, "island_tree_02")
    if os.path.isdir(tree_dir):
        gltfs = [f for f in os.listdir(tree_dir) if f.endswith(".gltf") or f.endswith(".glb")]
        if gltfs:
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=os.path.join(tree_dir, gltfs[0]))
            added = [o for o in bpy.data.objects if o not in before]
            meshes = [o for o in added if o.type == 'MESH']
            if meshes:
                ht = max(meshes, key=lambda o: len(o.data.vertices))
                for o in added:
                    if o != ht:
                        bpy.data.objects.remove(o, do_unlink=True)
                ht.parent = None
                ht.matrix_world = Matrix.Identity(4)
                ht.location = (0, 0, -200)
                for c in list(ht.users_collection):
                    c.objects.unlink(ht)
                c_ter.objects.link(ht)
                for m in ht.data.materials:
                    if m and m.use_nodes:
                        for n in m.node_tree.nodes:
                            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].is_linked:
                                src = n.inputs["Base Color"].links[0].from_socket
                                hsv = m.node_tree.nodes.new("ShaderNodeHueSaturation")
                                hsv.inputs["Saturation"].default_value = 0.38
                                hsv.inputs["Value"].default_value = 0.56
                                m.node_tree.links.new(src, hsv.inputs["Color"])
                                m.node_tree.links.new(hsv.outputs["Color"], n.inputs["Base Color"])
                for ti, (tx, ty, sc) in enumerate([(-16.0, 26.5, 2.5), (-8.5, 28.0, 2.3), (12.5, 26.5, 2.6), (19.0, 25.5, 2.4)]):
                    ot = ht.copy()
                    ot.name = f"Z11_SkyTree_{ti}"
                    ot.location = (tx, ty, 5.2)
                    ot.scale = (sc, sc, sc)
                    ot.rotation_euler = (0, 0, rng.uniform(0, 6.28))
                    c_ter.objects.link(ot)

    # 2. 前景与场中核心青铜重器 + 破范陶片堆！
    # (a) 前景左下两堆砸碎的红褐焦黑陶范弧形残片！
    build_broken_mold_shards_pile("FG_ShardPile_Main", (-4.6, -4.4, 0.0), 2.35, 1.85, 42, mat_shard, c_brz, rng)
    build_broken_mold_shards_pile("MidL_ShardPile",    (-6.8,  1.2, 0.0), 2.15, 1.55, 34, mat_shard, c_brz, rng)

    # (b) 场中正中央枕木架上横卧的巨型空心青铜大编钟（视觉第一焦点！）
    for lx in (-0.3, 0.85, 1.8):
        add_cyl(f"BellCribLog_{lx:.1f}", (lx, -1.65, 0.14), (lx, 0.45, 0.14), 0.14, 0.13, mat_wood, c_brz, 9)
    build_hero_bronze_bell("HeroBell_Horizontal", (0.15, -0.55, 0.88), 1.38, (0, 86, 22), mat_bronze, c_brz)

    # (c) 前景右厚重苔石底座上的巨型新铸三足青铜鼎（视觉第二焦点！）
    bm_pd = bmesh.new()
    bmesh.ops.create_cube(bm_pd, size=1.0)
    bmesh.ops.scale(bm_pd, vec=(2.45, 1.85, 0.56), verts=bm_pd.verts)
    mpd = bpy.data.meshes.new("FG_DingStonePlinth")
    bm_pd.to_mesh(mpd)
    bm_pd.free()
    opd = bpy.data.objects.new("FG_DingStonePlinth", mpd)
    opd.location = (4.25, -3.55, 0.24)
    opd.rotation_euler = (0, 0, math.radians(-16))
    opd.data.materials.append(mat_stone)
    apply_weathering(opd, strength=0.04, subdiv=2, tex_name="Z11_PlinthDisp", scale=0.35)
    c_brz.objects.link(opd)
    build_hero_bronze_ding("HeroDing_FGRight", (4.25, -3.55, 0.52), 1.85, mat_bronze, c_brz)

    # (d) 左中石台直立编钟 + 远中/右中吊架悬吊的 2 座编钟 + 2 座中后大青铜鼎
    bm_p2 = bmesh.new()
    bmesh.ops.create_cube(bm_p2, size=1.0)
    bmesh.ops.scale(bm_p2, vec=(1.65, 1.45, 0.48), verts=bm_p2.verts)
    mp2 = bpy.data.meshes.new("MidL_BellPlinth")
    bm_p2.to_mesh(mp2)
    bm_p2.free()
    op2 = bpy.data.objects.new("MidL_BellPlinth", mp2)
    op2.location = (-3.65, 0.65, 0.22)
    op2.data.materials.append(mat_stone)
    c_brz.objects.link(op2)
    build_hero_bronze_bell("MidL_BellStanding", (-3.65, 0.65, 0.45), 1.05, (0, 0, -18), mat_bronze, c_brz)
    build_hero_bronze_bell("CraneBell_MidL",    (-0.55, 4.65, 0.82), 1.02, (12, 72, 34), mat_bronze, c_brz)
    build_hero_bronze_bell("CraneBell_MidR",    (5.85,  3.85, 0.78), 1.05, (0, 0, 14), mat_bronze, c_brz)
    build_hero_bronze_ding("MidBack_Ding1",     (1.65,  5.65, 0.0),  1.15, mat_bronze, c_brz)
    build_hero_bronze_ding("MidR_Ding2",        (9.2,   2.2,  0.0),  1.25, mat_bronze, c_brz)

    # 3. 双 A 字重木绞盘吊架 + 上层 3 座周代茅草大棚 + 2 座冒烟圆顶退火窑
    build_aframe_winch_crane("WinchCrane_L", (-1.15, 3.85, 0.0), -24, mat_wood, mat_rope, c_shd)
    build_aframe_winch_crane("WinchCrane_R", (6.55,  3.25, 0.0),  34, mat_wood, mat_rope, c_shd)

    build_gable_thatch_pavilion("UpperShed_Left",   (-6.2, 11.4, 1.85), 9.6, 4.4, 3.25, -10, mat_wood, mat_thatch, mat_stone, c_shd, rng)
    build_gable_thatch_pavilion("UpperShed_MidR",   (3.8,  13.2, 1.85), 6.4, 3.8, 2.75,   4, mat_wood, mat_thatch, mat_stone, c_shd, rng)
    build_gable_thatch_pavilion("UpperShed_Right",  (13.2, 11.4, 1.85), 6.2, 4.0, 3.05,  14, mat_wood, mat_thatch, mat_stone, c_shd, rng)
    build_gable_thatch_pavilion("SkylinePavilion",  (4.4,  20.6, 6.35), 6.2, 3.6, 2.45,   2, mat_wood, mat_thatch, mat_stone, c_shd, rng)

    # 2 座中后圆顶平滑风化红火冒烟退火土窑（绝非棱角锥体！）
    for idx, (kx, ky) in enumerate([(0.65, 13.8), (8.2, 13.2)]):
        bm_k = bmesh.new()
        segs_k, rings_k = 24, 12
        rv_k = []
        for ir in range(rings_k + 1):
            v = ir / rings_k
            z = v * 2.65
            r = 1.38 * (0.30 + 0.70 * math.cos(v * math.pi * 0.48) ** 0.8)
            row = []
            for iseg in range(segs_k):
                th = 2 * math.pi * iseg / segs_k
                lx, ly = r * math.cos(th), r * math.sin(th)
                if ly < -r * 0.45 and abs(lx) < 0.55 and z < 1.15:
                    ly = -r * 0.12
                row.append(bm_k.verts.new((lx, ly, z)))
            rv_k.append(row)
        for ir in range(rings_k):
            for iseg in range(segs_k):
                nseg = (iseg + 1) % segs_k
                bm_k.faces.new((rv_k[ir][iseg], rv_k[ir][nseg], rv_k[ir + 1][nseg], rv_k[ir + 1][iseg])).smooth = True
        mk = bpy.data.meshes.new(f"AnnealKiln_{idx}")
        bm_k.to_mesh(mk)
        bm_k.free()
        ok = bpy.data.objects.new(f"AnnealKiln_{idx}", mk)
        ok.location = (kx, ky, 1.85)
        ok.data.materials.append(mat_earth)
        apply_weathering(ok, strength=0.055, subdiv=1, tex_name="Z11_KDisp", scale=0.4)
        c_shd.objects.link(ok)
        bm_fl = bmesh.new()
        bmesh.ops.create_cone(bm_fl, cap_ends=True, cap_tris=False, segments=8, radius1=0.32, radius2=0.04, depth=0.72)
        mfl = bpy.data.meshes.new(f"AnnealFl_{idx}")
        bm_fl.to_mesh(mfl)
        bm_fl.free()
        ofl = bpy.data.objects.new(f"AnnealFl_{idx}", mfl)
        ofl.location = (kx, ky - 1.15, 1.85 + 0.42)
        ofl.visible_volume_scatter = False
        ofl.data.materials.append(mat_fire)
        c_shd.objects.link(ofl)
        add_safe_point_light(f"AnnealGlow_{idx}", (kx, ky - 1.65, 1.85 + 0.75), 680.0, (1.0, 0.44, 0.10), 0.38, c_shd)
        for si in range(3):
            t = si / 2.0
            bm_sm = bmesh.new()
            bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=0.65 + t * 1.15)
            msm = bpy.data.meshes.new(f"AnnealSm_{idx}_{si}")
            bm_sm.to_mesh(msm)
            bm_sm.free()
            osm = bpy.data.objects.new(f"AnnealSm_{idx}_{si}", msm)
            osm.location = (kx + t * 1.2, ky + t * 0.6, 4.75 + t * 3.8)
            osm.visible_shadow = False
            osm.visible_glossy = False
            osm.data.materials.append(mat_smoke)
            c_shd.objects.link(osm)

    # 4. 6 名破范与锉磨工匠
    workers = [
        ("W_BreakMold",  (-3.8, -3.2, 0.0),  135, False),
        ("W_GrindDing",  (2.45, -3.8, 0.0),  -72, True),
        ("W_FileBell",   (2.35, -0.4, 0.0),   82, False),
        ("W_ChiselBell", (-2.4,  0.5, 0.0),   95, False),
        ("W_HoistR",     (4.8,   3.6, 0.0),  -75, False),
        ("W_MidBack",    (2.4,   4.8, 0.0),  165, True),
    ]
    for wn, wl, wy, kn in workers:
        build_worker(wn, wl, wy, worker_mats, c_fig, rng, kneeling=kn)

    # 5. 22.5mm 英雄广角院落机位
    cam_d = bpy.data.cameras.new("Z11_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("Z11_HeroCam", cam_d)
    cam_o.location = (0.0, -11.4, 3.85)
    direction = Vector((0.1, 6.2, 1.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z11_铸后破范与粗修锉磨大场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z11_铸后破范与粗修锉磨大场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z11 v1 Photoreal Mold-Breaking & Filing Yard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z11_scene()
