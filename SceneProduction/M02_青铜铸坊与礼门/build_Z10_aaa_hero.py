# -*- coding: utf-8 -*-
"""
Z10 下沉巨鼎大钟浇铸范坑场 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代铸坊最震撼的工业高潮场景“巨型下沉范坑同时浇铸王鼎与大编钟”：
1. 【22mm 高位俯瞰大跨度木棚与下沉 3.2m 巨型浇铸范坑】：
   - 头顶横跨粗壮周代重木梁架、立柱、斜撑雀替与挑檐茅草顶，自然框取整座铸造大殿；
   - 地面中央深挖 3.2m 方形下沉范坑，坑壁以竖木桩+横木板重型护坡挡土，配斜靠木梯；
   - 坑底矗立两大核心礼器陶范：2.5m 高带枚点凸乳的巨型周王编钟范 + 2.3m 宽粗绳木桩捆扎的巨型王鼎陶范（鼎口盛满白炽熔铜液并升腾热气！）；
   - 一条炽热发亮的橙金铜液导流明渠从后方熔炉石阶倾泻直入编钟浇口，并在坑底分岔为 Y 字形发光铜流沟槽！
2. 【左右双高台重木滑轮悬臂吊架 + 8 名铸造工匠 + 周边礼器库】：
   - 左右坑沿各筑木桩挑台与重木滑轮吊车（配吊绳、配重巨石、悬吊炽热大坩埚与操作工匠）；
   - 两侧苔石高台堆满劈柴、黑炭堆、大陶范罐、炭火盆与一排铸成待修的绿锈青铜鼎；
   - 远景两座红火冒烟熔铜竖炉、夯土院墙、茅草工舍与淡雾林冠！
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


def apply_weathering(obj, strength=0.05, subdiv=2, tex_name="Z10_Disp", ttype='CLOUDS', scale=0.35):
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
# 1. 阴云冷天光 × 坑底炽热橙金熔铜强冷暖对比光照 + Mist & Fog Glow
# ==============================================================================
def setup_z10_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z10_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.32

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(135.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.18
        hsv.inputs["Value"].default_value = 0.90
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.32
        tint.inputs[7].default_value = (0.68, 0.72, 0.72, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.68, 0.72, 0.72, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z10_OvercastSun", type='SUN')
    sd.energy = 1.35
    sd.angle = math.radians(28.0)
    sd.color = (0.94, 0.94, 0.92)
    so = bpy.data.objects.new("Z10_OvercastSun", sd)
    so.rotation_euler = (math.radians(48.0), math.radians(-14.0), math.radians(24.0))
    scene.collection.objects.link(so)

    # 巨棚下天光柔和顶补光（防止棚内深色木构死黑，保留坑底熔铜强烈冷暖对比）
    ad = bpy.data.lights.new("Z10_HallSkyBounce", type='AREA')
    ad.energy = 260.0
    ad.shape = 'RECTANGLE'
    ad.size = 10.0
    ad.size_y = 10.0
    ad.color = (0.80, 0.85, 0.88)
    ao = bpy.data.objects.new("Z10_HallSkyBounce", ad)
    ao.location = (0.0, 1.0, 6.2)
    ao.visible_camera = False
    ao.visible_glossy = False
    ao.visible_volume_scatter = False
    scene.collection.objects.link(ao)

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
    scene.world.mist_settings.start = 20.0
    scene.world.mist_settings.depth = 75.0
    scene.world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z10_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    scene.compositing_node_group = ng
    cnt, cl = ng.nodes, ng.links
    rl = cnt.new("CompositorNodeRLayers")
    out_n = cnt.new("NodeGroupOutput")

    m_mul = cnt.new("ShaderNodeMath")
    m_mul.operation = 'MULTIPLY'
    m_mul.inputs[1].default_value = 0.35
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
        if "Threshold" in gl.inputs: gl.inputs["Threshold"].default_value = 1.25
        if "Strength" in gl.inputs: gl.inputs["Strength"].default_value = 0.38
        if "Size" in gl.inputs: gl.inputs["Size"].default_value = 0.72
        cl.new(m_mix.outputs[2], gl.inputs["Image"])
        final_out = gl.outputs["Image"]
    except Exception:
        pass
    cl.new(final_out, out_n.inputs["Image"])


# ==============================================================================
# 2. 世界空间 BOX 2K PBR 材质
# ==============================================================================
def make_pit_earth_mat():
    m = bpy.data.materials.new("Z10_PitEarth")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.32
    bsdf.inputs["Roughness"].default_value = 0.88
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Scale"].default_value = (0.48, 0.48, 0.48)
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (0.58, 0.58, 0.58)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_02", "Diffuse.jpg"), 'sRGB', mp1.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_rocks_01", "Diffuse.jpg"), 'sRGB', mp2.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.50
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.52
    hsv.inputs["Value"].default_value = 0.56
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.82
    tint.inputs[7].default_value = (0.78, 0.65, 0.48, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.6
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
    bp.inputs["Strength"].default_value = 0.85
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_clay_mold_mat(name="Z10_ClayMold", val=0.64):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.88
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.1, 1.1, 1.1)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "clay_plaster", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "sandstone_cracks", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.42
    nt.links.new(a_c.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_s.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.46
    hsv.inputs["Value"].default_value = val
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
    tint.inputs[7].default_value = (0.84, 0.70, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.65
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
    bp.inputs["Strength"].default_value = 0.75
    bp.inputs["Distance"].default_value = 0.025
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_stone_mat():
    m = bpy.data.materials.new("Z10_MossyStone")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28
    bsdf.inputs["Roughness"].default_value = 0.86
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.68, 0.68, 0.68)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "mossy_stone_wall", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.44
    hsv.inputs["Value"].default_value = 0.56
    nt.links.new(a_m.outputs["Color"], hsv.inputs["Color"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
    nt.links.new(hsv.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_m.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.1
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wood_mat(name, folder="rough_wood", val=0.38, sat=0.40, tint_rgb=(0.74, 0.65, 0.54)):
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
    mp.inputs["Scale"].default_value = (0.76, 0.76, 0.76)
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
    bp.inputs["Strength"].default_value = 1.0
    bp.inputs["Distance"].default_value = 0.032
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_molten_mat(name="Z10_MoltenBronze", strength=14.0):
    """写实高温橙金熔铜液（表面带浮渣暗斑纹与深橙炽光，绝不惨白过曝！）"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.8
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24
    cr.color_ramp.elements[0].color = (0.35, 0.05, 0.005, 1.0)
    e1 = cr.color_ramp.elements.new(0.52)
    e1.color = (0.96, 0.26, 0.015, 1.0)
    cr.color_ramp.elements[2].position = 0.82
    cr.color_ramp.elements[2].color = (1.0, 0.58, 0.08, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_steam_vol_mat(name="Z10_Steam", col=(0.76, 0.78, 0.80), density=0.26):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*col, 1.0)
    pv.inputs["Anisotropy"].default_value = 0.42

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
    ns.inputs["Scale"].default_value = 0.65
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


def make_metal_mat(name, rgb, rough=0.52, metal=0.68):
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
# 3. 深 3.2m 下沉浇铸范坑地形 + 护坑原木挡墙 + 发光熔铜导流明渠
# ==============================================================================
def pit_z(x, y):
    """平滑开挖中央 9.4m × 10.6m 下沉 3.2m 范坑地形函数"""
    # 坑中心 (0.2, -0.4)，半宽 4.7m，半长 5.3m
    dx = max(0.0, abs(x - 0.2) - 4.35)
    dy = max(0.0, abs(y + 0.4) - 4.95)
    d = math.sqrt(dx * dx + dy * dy)
    # 坑壁过渡带宽 0.95m
    t = max(0.0, min(1.0, d / 0.95))
    t = t * t * (3.0 - 2.0 * t)
    z = -3.20 * (1.0 - t)
    # 轻微自然土坡起伏
    z += 0.06 * math.sin(x * 0.55) * math.cos(y * 0.48)
    # 后院熔炉台地（Y > 9.5m 缓慢抬升至 +1.15m）
    if y > 8.2:
        ty = max(0.0, min(1.0, (y - 8.2) / 3.4))
        z += 1.15 * (ty * ty * (3.0 - 2.0 * ty))
    return z


def build_sunken_pit_and_shoring(col, mat_earth, mat_wood, mat_stone, rng):
    # 1. 高密连续下沉范坑地形（X=-22..22, Y=-14..28）
    nx, ny = 110, 100
    bm = bmesh.new()
    verts = []
    for iy in range(ny + 1):
        y = -14.0 + 42.0 * iy / ny
        row = []
        for ix in range(nx + 1):
            x = -22.0 + 44.0 * ix / nx
            row.append(bm.verts.new((x, y, pit_z(x, y))))
        verts.append(row)
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))
            f.smooth = True
    m = bpy.data.meshes.new("Z10_SunkenPitTerrain")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new("Z10_SunkenPitTerrain", m)
    o.data.materials.append(mat_earth)
    col.objects.link(o)

    # 2. 坑内四壁重型竖木桩与横木护坑板（还原参考图极富张力的土木支护结构！）
    def _shoring_wall(sname, p0, p1, z_bot, z_top):
        v0, v1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
        dv = v1 - v0
        L = dv.length
        n_p = max(4, int(L / 1.35) + 1)
        for k in range(n_p):
            t = k / (n_p - 1)
            p = v0.lerp(v1, t)
            add_cyl(f"{sname}_Post_{k}", (p.x, p.y, z_bot - 0.2), (p.x, p.y, z_top + 0.15), 0.105, 0.095, mat_wood, col, 8)
        for rz in [z_bot + 0.45, z_bot + 1.15, z_bot + 1.85, z_bot + 2.55]:
            add_cyl(f"{sname}_Log_{rz:.1f}", (p0[0], p0[1], rz), (p1[0], p1[1], rz), 0.085, 0.085, mat_wood, col, 7)

    _shoring_wall("PitShore_Left",  (-4.25, -4.8), (-4.25, 4.4), -3.2, -0.3)
    _shoring_wall("PitShore_Back",  (-4.25,  4.4), (4.65,  4.4), -3.2, -0.3)
    _shoring_wall("PitShore_Right", (4.65,  -4.8), (4.65,  4.4), -3.2, -0.3)

    # 3 架斜靠坑壁的下坑粗木梯
    def _ladder(lname, p_bot, p_top, w=0.58):
        v0, v1 = Vector(p_bot), Vector(p_top)
        dv = v1 - v0
        side = Vector((dv.y, -dv.x, 0)).normalized() * (w * 0.5)
        add_cyl(f"{lname}_L", v0 - side, v1 - side, 0.042, 0.038, mat_wood, col, 6)
        add_cyl(f"{lname}_R", v0 + side, v1 + side, 0.042, 0.038, mat_wood, col, 6)
        for i in range(1, 9):
            c = v0.lerp(v1, i / 9.0)
            add_cyl(f"{lname}_Rg_{i}", c - side, c + side, 0.026, 0.026, mat_wood, col, 5)

    _ladder("PitLadder_FL", (-3.7, -3.6, -3.18), (-5.2, -3.2, 0.12))
    _ladder("PitLadder_BL", (-1.8,  3.2, -3.18), (-2.3,  4.9, 0.12))
    _ladder("PitLadder_FR", (3.6,  -3.6, -3.18), (5.2,  -3.0, 0.12))

    # 两侧高起 1.15m 的苔石砌筑工具礼器台（左台 X=-12..-7.5，右台 X=+7.5..+12）+ 后方石阶
    for side, xc in [("L", -9.6), ("R", 10.0)]:
        bm_t = bmesh.new()
        bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=(4.4, 24.0, 1.35), verts=bm_t.verts)
        mt = bpy.data.meshes.new(f"SideStoneLedge_{side}")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new(f"SideStoneLedge_{side}", mt)
        ot.location = (xc, 2.5, 0.55)
        ot.data.materials.append(mat_stone)
        apply_weathering(ot, strength=0.055, subdiv=2, tex_name="Z10_LedgeDisp", scale=0.4)
        col.objects.link(ot)

    # 后方熔炉高台两侧石阶（中间留出炽热熔铜导流明渠！）
    for side, sx in [("L", -0.6), ("R", 3.4)]:
        for i in range(6):
            bm_s = bmesh.new()
            bmesh.ops.create_cube(bm_s, size=1.0)
            bmesh.ops.scale(bm_s, vec=(2.4, 0.52, 0.24), verts=bm_s.verts)
            ms = bpy.data.meshes.new(f"RearStep_{side}_{i}")
            bm_s.to_mesh(ms)
            bm_s.free()
            os_ = bpy.data.objects.new(f"RearStep_{side}_{i}", ms)
            os_.location = (sx, 8.2 + i * 0.50, 0.10 + i * 0.19)
            os_.data.materials.append(mat_stone)
            col.objects.link(os_)


# ==============================================================================
# 4. 坑底两大史诗礼器陶范（巨型周王编钟范 + 巨型王鼎陶范）与发光熔铜导流渠！
# ==============================================================================
def build_hero_pit_molds_and_runners(col, mat_clay, mat_wood, mat_rope, mat_molten, mat_steam, rng):
    z_pit = -3.20

    # 1. 巨型周王编钟陶范（高 2.55m，合瓦形截面 + 36 颗清晰醒目的凸起钟枚 + 顶浇口白炽铜液！）
    bx, by = 0.95, 1.35
    bm_b = bmesh.new()
    bmesh.ops.create_cone(bm_b, cap_ends=True, cap_tris=False, segments=26, radius1=1.05, radius2=0.72, depth=2.55)
    for v in bm_b.verts:
        v.co.y *= 0.80
    mb = bpy.data.meshes.new("HeroGiantBellMold")
    bm_b.to_mesh(mb)
    bm_b.free()
    ob = bpy.data.objects.new("HeroGiantBellMold", mb)
    ob.location = (bx, by, z_pit + 1.25)
    ob.rotation_euler = (0, 0, math.radians(-20))
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat_clay)
    col.objects.link(ob)

    # 编钟表面一排排标志性“钟枚”凸乳 + 水平箍筋
    for lv in range(3):
        lz = z_pit + 0.85 + lv * 0.52
        r_lv = 0.96 - lv * 0.11
        add_cyl(f"BellBand_{lv}", (bx, by, lz - 0.18), (bx, by, lz - 0.11), r_lv, r_lv, mat_rope, col, 20)
        for k in range(10):
            th = math.radians(-160 + k * 24)
            sx = bx + r_lv * math.cos(th)
            sy = by + r_lv * 0.80 * math.sin(th)
            bm_n = bmesh.new()
            bmesh.ops.create_icosphere(bm_n, subdivisions=1, radius=0.075)
            mn = bpy.data.meshes.new(f"BellStud_{lv}_{k}")
            bm_n.to_mesh(mn)
            bm_n.free()
            on = bpy.data.objects.new(f"BellStud_{lv}_{k}", mn)
            on.location = (sx, sy, lz)
            on.data.materials.append(mat_clay)
            col.objects.link(on)

    # 编钟顶浇口白炽熔铜池 + 强暖光 + 蒸腾热雾
    bm_bt = bmesh.new()
    bmesh.ops.create_cone(bm_bt, cap_ends=True, cap_tris=False, segments=18, radius1=0.52, radius2=0.52, depth=0.08)
    mbt = bpy.data.meshes.new("BellTopMolten")
    bm_bt.to_mesh(mbt)
    bm_bt.free()
    obt = bpy.data.objects.new("BellTopMolten", mbt)
    obt.location = (bx, by, z_pit + 2.54)
    obt.visible_volume_scatter = False
    obt.data.materials.append(mat_molten)
    col.objects.link(obt)
    add_safe_point_light("BellMoltenGlow", (bx, by, z_pit + 3.05), 1450.0, (1.0, 0.52, 0.12), 0.45, col)

    # 2. 巨型王鼎陶范（宽 2.35m，三柱足+鼓腹+双巨耳模+四根夹紧竖木桩与粗绳捆箍+满鼎炽热发光熔铜液！）
    dx, dy = 2.05, -1.75
    bm_d = bmesh.new()
    segs = 26
    rings = [
        (0.72, 0.48), (1.05, 1.02), (1.58, 1.18), (2.05, 1.12), (2.25, 1.24),
    ]
    rv = [[bm_d.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)] for (z, r) in rings]
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm_d.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i])).smooth = True
    bm_d.faces.new(list(reversed(rv[0])))
    md = bpy.data.meshes.new("HeroGiantDingMold")
    bm_d.to_mesh(md)
    bm_d.free()
    od = bpy.data.objects.new("HeroGiantDingMold", md)
    od.location = (dx, dy, z_pit)
    od.data.materials.append(mat_clay)
    col.objects.link(od)

    # 王鼎三粗足 + 四根夹紧外范的竖木柱 + 双道粗绳箍 + 双巨耳模
    for k in range(3):
        a = k * 2.094 + 0.4
        add_cyl(f"DingMoldLeg_{k}", (dx + math.cos(a) * 0.72, dy + math.sin(a) * 0.72, z_pit + 0.95),
                (dx + math.cos(a) * 0.78, dy + math.sin(a) * 0.78, z_pit - 0.05), 0.22, 0.18, mat_clay, col, 10)
    for k in range(4):
        a = k * 1.571 + 0.78
        px, py = dx + math.cos(a) * 1.22, dy + math.sin(a) * 1.22
        add_cyl(f"DingClampPost_{k}", (px, py, z_pit - 0.1), (px, py, z_pit + 2.35), 0.075, 0.068, mat_wood, col, 7)
    for hz, hr in [(1.25, 1.20), (1.82, 1.22)]:
        add_cyl(f"DingRopeBand_{hz:.1f}", (dx, dy, z_pit + hz), (dx, dy, z_pit + hz + 0.08), hr, hr, mat_rope, col, 24)
    for sgn in (-1, 1):
        bm_e = bmesh.new()
        bmesh.ops.create_cube(bm_e, size=1.0)
        bmesh.ops.scale(bm_e, vec=(0.24, 0.48, 0.65), verts=bm_e.verts)
        me = bpy.data.meshes.new(f"DingEarMold_{sgn}")
        bm_e.to_mesh(me)
        bm_e.free()
        oe = bpy.data.objects.new(f"DingEarMold_{sgn}", me)
        oe.location = (dx + sgn * 1.08, dy, z_pit + 2.48)
        oe.data.materials.append(mat_clay)
        col.objects.link(oe)

    # 巨鼎口满满一池白炽橙金熔铜液 + 强烈暖光 + 热气蒸腾！
    bm_dm = bmesh.new()
    bmesh.ops.create_cone(bm_dm, cap_ends=True, cap_tris=False, segments=22, radius1=1.05, radius2=1.05, depth=0.08)
    mdm = bpy.data.meshes.new("DingTopMolten")
    bm_dm.to_mesh(mdm)
    bm_dm.free()
    odm = bpy.data.objects.new("DingTopMolten", mdm)
    odm.location = (dx, dy, z_pit + 2.22)
    odm.visible_volume_scatter = False
    odm.data.materials.append(mat_molten)
    col.objects.link(odm)
    add_safe_point_light("DingMoltenGlow", (dx, dy, z_pit + 2.75), 2200.0, (1.0, 0.48, 0.10), 0.65, col)

    # 从钟口与鼎口袅袅升起的炽热蒸汽薄烟
    for tag, (sx, sy, sz) in [("Bell", (bx, by, z_pit + 2.9)), ("Ding", (dx, dy, z_pit + 2.6))]:
        for si in range(3):
            t = si / 2.0
            bm_st = bmesh.new()
            bmesh.ops.create_icosphere(bm_st, subdivisions=3, radius=0.55 + t * 0.72)
            mst = bpy.data.meshes.new(f"{tag}_Steam_{si}")
            bm_st.to_mesh(mst)
            bm_st.free()
            ost = bpy.data.objects.new(f"{tag}_Steam_{si}", mst)
            ost.location = (sx + t * 0.35, sy + t * 0.25, sz + t * 1.85)
            ost.visible_shadow = False
            ost.visible_glossy = False
            ost.data.materials.append(mat_steam)
            col.objects.link(ost)

    # 3. 嵌入式砂土导流明渠（平顶双堤槽 + 凹陷发光橙金铜流，绝非圆水泥管！）
    runner_segs = [
        ((1.85, 13.8, 1.25), (1.65, 8.2, 0.12), 0.34),
        ((1.65, 8.2,  0.12), (1.35, 4.6, 0.06), 0.32),
        ((1.35, 4.6,  0.06), (bx + 0.12, by + 0.28, z_pit + 2.72), 0.26),
        ((-3.4, -0.8, z_pit + 0.04), (-0.8, -1.6, z_pit + 0.04), 0.26),
        ((bx - 0.5, by - 0.7, z_pit + 0.04), (-0.8, -1.6, z_pit + 0.04), 0.26),
        ((-0.8, -1.6, z_pit + 0.04), (-0.2, -4.4, z_pit + 0.04), 0.28),
        ((-0.2, -4.4, z_pit + 0.04), (1.6,  -3.6, z_pit + 0.04), 0.24),
    ]
    for i, (p1, p2, w_ch) in enumerate(runner_segs):
        v1, v2 = Vector(p1), Vector(p2)
        dv = v2 - v1
        L = dv.length
        mid = (v1 + v2) * 0.5
        q = Vector((0, 1, 0)).rotation_difference(dv.normalized())
        # 两侧泥沙槽堤
        for sgn in (-1, 1):
            bm_rw = bmesh.new()
            bmesh.ops.create_cube(bm_rw, size=1.0)
            bmesh.ops.scale(bm_rw, vec=(0.12, L, 0.18), verts=bm_rw.verts)
            mrw = bpy.data.meshes.new(f"RunnerBank_{i}_{sgn}")
            bm_rw.to_mesh(mrw)
            bm_rw.free()
            orw = bpy.data.objects.new(f"RunnerBank_{i}_{sgn}", mrw)
            orw.rotation_mode = 'QUATERNION'
            orw.rotation_quaternion = q
            orw.location = mid + (q @ Vector((sgn * (w_ch * 0.5 + 0.05), 0, 0.02)))
            orw.data.materials.append(mat_clay)
            col.objects.link(orw)
        # 槽底平带炽热橙红熔铜流
        bm_rm = bmesh.new()
        bmesh.ops.create_cube(bm_rm, size=1.0)
        bmesh.ops.scale(bm_rm, vec=(w_ch, L, 0.08), verts=bm_rm.verts)
        mrm = bpy.data.meshes.new(f"RunnerFlow_{i}")
        bm_rm.to_mesh(mrm)
        bm_rm.free()
        orm = bpy.data.objects.new(f"RunnerFlow_{i}", mrm)
        orm.rotation_mode = 'QUATERNION'
        orm.rotation_quaternion = q
        orm.location = mid + (q @ Vector((0, 0, 0.04)))
        orm.visible_volume_scatter = False
        orm.data.materials.append(mat_molten)
        col.objects.link(orm)
    # 悬空斜槽倾入钟口的垂直白炽铜液瀑布
    pour = add_cyl("BellPourDrop", (bx + 0.12, by + 0.28, z_pit + 2.75), (bx + 0.12, by + 0.28, z_pit + 2.48), 0.065, 0.085, mat_molten, col, 8)
    if pour:
        pour.visible_volume_scatter = False
    add_safe_point_light("PitRunnerGlow1", (-1.0, -2.2, z_pit + 0.85), 920.0, (1.0, 0.38, 0.06), 0.55, col)
    add_safe_point_light("PitRunnerGlow2", (1.6,   9.6, 0.95), 620.0, (1.0, 0.40, 0.08), 0.45, col)


# ==============================================================================
# 5. 宏伟跨坑重木大梁构架 + 左右坑沿悬臂木吊台 + 8 名铸造工匠 + 成品青铜鼎
# ==============================================================================
def build_overhead_foundry_structure(col, mat_wood, mat_stone):
    """头顶横跨整个下沉范坑的宏伟周代大跨度重木厂房框架（粗柱+大梁+斜撑+挑檐椽条！）"""
    h_eave = 6.8
    h_ridge = 9.4
    for iy, yp in enumerate([-6.2, 0.4, 7.0, 13.6]):
        for side, xp in [("L", -7.2), ("R", 7.6)]:
            add_cyl(f"HallCol_{iy}_{side}", (xp, yp, -0.2), (xp, yp, h_eave + 0.2), 0.28, 0.25, mat_wood, col, 10)
            if iy < 3:
                add_cyl(f"HallBrY_{iy}_{side}", (xp, yp, h_eave - 1.5), (xp, yp + 1.5, h_eave - 0.08), 0.12, 0.11, mat_wood, col, 7)
            sgn = 1.0 if side == "L" else -1.0
            add_cyl(f"HallBrX_{iy}_{side}", (xp, yp, h_eave - 1.6), (xp + sgn * 1.7, yp, h_eave - 0.08), 0.12, 0.11, mat_wood, col, 7)
        # 横跨 15m 的重型主大梁与双层穿斗构架
        add_cyl(f"HallBeam_{iy}", (-8.2, yp, h_eave), (8.6, yp, h_eave), 0.22, 0.22, mat_wood, col, 8)
        add_cyl(f"HallUpperBeam_{iy}", (-4.8, yp, h_eave + 1.45), (5.2, yp, h_eave + 1.45), 0.16, 0.16, mat_wood, col, 8)
        add_cyl(f"HallKing_{iy}", (0.2, yp, h_eave), (0.2, yp, h_ridge), 0.16, 0.15, mat_wood, col, 7)
        for qx in (-3.6, 4.0):
            add_cyl(f"HallQueen_{iy}_{qx:.1f}", (qx, yp, h_eave), (qx, yp, h_eave + 1.55), 0.13, 0.13, mat_wood, col, 7)

    # 纵向大额枋 + 屋顶顺坡椽条（为画面顶部提供浓厚真实的周代大木屋架剪影！）
    add_cyl("HallLongBeam_L", (-7.2, -9.5, h_eave), (-7.2, 16.5, h_eave), 0.22, 0.22, mat_wood, col, 8)
    add_cyl("HallLongBeam_R", (7.6, -9.5, h_eave), (7.6, 16.5, h_eave), 0.22, 0.22, mat_wood, col, 8)
    add_cyl("HallRidgeBeam", (0.2, -9.5, h_ridge), (0.2, 16.5, h_ridge), 0.20, 0.20, mat_wood, col, 8)
    for ir in range(18):
        ry = -8.5 + 24.0 * ir / 17.0
        add_cyl(f"HallRafL_{ir}", (-8.8, ry, h_eave - 0.5), (0.2, ry, h_ridge), 0.08, 0.08, mat_wood, col, 6)
        add_cyl(f"HallRafR_{ir}", (9.2, ry, h_eave - 0.5), (0.2, ry, h_ridge), 0.08, 0.08, mat_wood, col, 6)
    # 屋顶厚实暗色茅草顶盖（封闭顶棚不漏刺眼白天空！）
    for sgn, x_a, z_a, x_b, z_b in [("L", -9.0, h_eave - 0.4, 0.2, h_ridge + 0.18), ("R", 9.4, h_eave - 0.4, 0.2, h_ridge + 0.18)]:
        bm_rf = bmesh.new()
        v0 = bm_rf.verts.new((x_a, -9.8, z_a))
        v1 = bm_rf.verts.new((x_b, -9.8, z_b))
        v2 = bm_rf.verts.new((x_b, 16.5, z_b))
        v3 = bm_rf.verts.new((x_a, 16.5, z_a))
        bm_rf.faces.new((v0, v1, v2, v3))
        mrf = bpy.data.meshes.new(f"HallRoofDeck_{sgn}")
        bm_rf.to_mesh(mrf)
        bm_rf.free()
        orf = bpy.data.objects.new(f"HallRoofDeck_{sgn}", mrf)
        orf.data.materials.append(mat_wood)
        col.objects.link(orf)


def build_pit_crane_platform(name, loc, dir_x, mat_wood, mat_rope, mat_clay, mat_molten, mat_stone, col):
    """伸向范坑上空的重木桩挑台 + 滑轮悬臂吊车 + 悬吊炽热大坩埚！"""
    cx, cy, cz = loc
    # 挑台重木立柱（直插坑底 Z=-3.2m）+ 平台厚木板
    for sx in (-1.2, 1.2):
        for sy in (-1.1, 1.1):
            add_cyl(f"{name}_Stilt_{sx:+.1f}_{sy:+.1f}", (cx + sx, cy + sy, -3.25), (cx + sx, cy + sy, cz), 0.12, 0.11, mat_wood, col, 8)
    bm_d = bmesh.new()
    bmesh.ops.create_cube(bm_d, size=1.0)
    bmesh.ops.scale(bm_d, vec=(2.9, 2.5, 0.14), verts=bm_d.verts)
    md = bpy.data.meshes.new(f"{name}_Deck")
    bm_d.to_mesh(md)
    bm_d.free()
    od = bpy.data.objects.new(f"{name}_Deck", md)
    od.location = (cx, cy, cz + 0.06)
    od.data.materials.append(mat_wood)
    col.objects.link(od)

    # A 字形重木吊架 + 斜悬臂 + 滑轮绳索 + 吊挂大坩埚
    px = cx - dir_x * 0.45
    add_cyl(f"{name}_JibPost1", (px, cy - 0.55, cz + 0.1), (px, cy - 0.15, cz + 3.65), 0.13, 0.11, mat_wood, col, 8)
    add_cyl(f"{name}_JibPost2", (px, cy + 0.55, cz + 0.1), (px, cy + 0.15, cz + 3.65), 0.13, 0.11, mat_wood, col, 8)
    tip = (cx + dir_x * 1.95, cy, cz + 4.35)
    add_cyl(f"{name}_Boom", (px - dir_x * 0.75, cy, cz + 2.85), tip, 0.12, 0.10, mat_wood, col, 8)
    # 吊绳 + 炽热大坩埚
    cr_loc = (tip[0], tip[1], cz + 1.05)
    add_cyl(f"{name}_Rope1", (tip[0], tip[1] - 0.06, tip[2]), (cr_loc[0], cr_loc[1] - 0.25, cr_loc[2] + 0.35), 0.024, 0.024, mat_rope, col, 6)
    add_cyl(f"{name}_Rope2", (tip[0], tip[1] + 0.06, tip[2]), (cr_loc[0], cr_loc[1] + 0.25, cr_loc[2] + 0.35), 0.024, 0.024, mat_rope, col, 6)
    # 配重巨石
    bm_cw = bmesh.new()
    bmesh.ops.create_cube(bm_cw, size=1.0)
    bmesh.ops.scale(bm_cw, vec=(0.75, 0.65, 0.85), verts=bm_cw.verts)
    mcw = bpy.data.meshes.new(f"{name}_CounterWeight")
    bm_cw.to_mesh(mcw)
    bm_cw.free()
    ocw = bpy.data.objects.new(f"{name}_CounterWeight", mcw)
    ocw.location = (px - dir_x * 0.72, cy, cz + 0.55)
    ocw.data.materials.append(mat_stone)
    apply_weathering(ocw, strength=0.05, subdiv=1, tex_name="Z10_CWDisp", scale=0.3)
    col.objects.link(ocw)

    # 悬吊大陶坩埚（平滑着色 + 内口深橙熔铜）
    bm_cr = bmesh.new()
    bmesh.ops.create_cone(bm_cr, cap_ends=True, cap_tris=False, segments=22, radius1=0.40, radius2=0.55, depth=0.92)
    mcr = bpy.data.meshes.new(f"{name}_Crucible")
    bm_cr.to_mesh(mcr)
    bm_cr.free()
    ocr = bpy.data.objects.new(f"{name}_Crucible", mcr)
    ocr.location = cr_loc
    ocr.rotation_euler = (0.0, dir_x * math.radians(22), 0.0)
    for p in ocr.data.polygons:
        p.use_smooth = True
    ocr.data.materials.append(mat_clay)
    col.objects.link(ocr)
    bm_cm = bmesh.new()
    bmesh.ops.create_cone(bm_cm, cap_ends=True, cap_tris=False, segments=16, radius1=0.46, radius2=0.46, depth=0.06)
    mcm = bpy.data.meshes.new(f"{name}_CrucMolten")
    bm_cm.to_mesh(mcm)
    bm_cm.free()
    ocm = bpy.data.objects.new(f"{name}_CrucMolten", mcm)
    ocm.location = (cr_loc[0] + dir_x * 0.14, cr_loc[1], cr_loc[2] + 0.42)
    ocm.rotation_euler = (0.0, dir_x * math.radians(22), 0.0)
    ocm.visible_volume_scatter = False
    ocm.data.materials.append(mat_molten)
    col.objects.link(ocm)
    add_safe_point_light(f"{name}_Glow", (cr_loc[0] + dir_x * 0.25, cr_loc[1], cr_loc[2] + 0.65), 620.0, (1.0, 0.48, 0.12), 0.35, col)


def build_hero_bronze_ding(name, loc, scale, mat_bronze, col):
    cx, cy, cz, s = loc[0], loc[1], loc[2], scale
    bm = bmesh.new()
    segs = 20
    rings = [(0.28 * s, 0.14 * s), (0.38 * s, 0.30 * s), (0.58 * s, 0.34 * s), (0.76 * s, 0.36 * s)]
    rv = [[bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)] for (z, r) in rings]
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i])).smooth = True
    m = bpy.data.meshes.new(f"{name}_B")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_B", m)
    o.location = (cx, cy, cz)
    o.data.materials.append(mat_bronze)
    col.objects.link(o)
    for k in range(3):
        a = k * 2.094
        add_cyl(f"{name}_L{k}", (cx + math.cos(a) * 0.21 * s, cy + math.sin(a) * 0.21 * s, cz + 0.36 * s),
                (cx + math.cos(a) * 0.23 * s, cy + math.sin(a) * 0.23 * s, cz), 0.052 * s, 0.042 * s, mat_bronze, col, 8)
    for side in (-1, 1):
        ex = cx + side * 0.32 * s
        add_cyl(f"{name}_EA{side}", (ex, cy - 0.06 * s, cz + 0.74 * s), (ex, cy - 0.06 * s, cz + 0.94 * s), 0.025 * s, 0.024 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_EB{side}", (ex, cy + 0.06 * s, cz + 0.74 * s), (ex, cy + 0.06 * s, cz + 0.94 * s), 0.025 * s, 0.024 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_ET{side}", (ex, cy - 0.06 * s, cz + 0.94 * s), (ex, cy + 0.06 * s, cz + 0.94 * s), 0.026 * s, 0.026 * s, mat_bronze, col, 6)


def build_worker(name, loc, yaw_deg, mats, col, rng):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    mat_t = mats["tunics"][rng.randint(0, len(mats["tunics"]) - 1)]
    for sgn, sx, sy in [("L", -0.12, -0.14), ("R", 0.12, 0.14)]:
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
    add_cyl(f"{name}_AL", to_w(-0.22, 0.18, 1.24), to_w(-0.14, 0.62, 0.96), 0.056, 0.042, mat_t, col, 6)
    add_cyl(f"{name}_AR", to_w(0.22, 0.18, 1.24), to_w(0.14, 0.62, 0.98), 0.056, 0.042, mat_t, col, 6)
    add_cyl(f"{name}_Rod", to_w(0.16, 0.45, 1.02), to_w(-0.16, 1.75, 0.42), 0.018, 0.016, mats["iron"], col, 6)


# ==============================================================================
# 6. 主组装流程
# ==============================================================================
def build_z10_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261217)

    setup_z10_lighting(scene)

    c_pit = make_col("01_SunkenPit_Ledges")
    c_hal = make_col("02_OverheadHall_Cranes")
    c_mld = make_col("03_GiantBell_GiantDing_Runners")
    c_prp = make_col("04_Furnaces_Bronze_Clutter")
    c_fig = make_col("05_Workers")
    c_cam = make_col("06_Camera")

    mat_earth = make_pit_earth_mat()
    mat_clay = make_clay_mold_mat("Z10_ClayMold", val=0.64)
    mat_stone = make_stone_mat()
    mat_wood = make_wood_mat("Z10_Timber", "rough_wood", val=0.36, sat=0.38, tint_rgb=(0.74, 0.64, 0.52))
    mat_rope = make_wood_mat("Z10_Rope", "reed_roof_04", val=0.66, sat=0.46, tint_rgb=(0.88, 0.76, 0.56))
    mat_molten = make_molten_mat("Z10_MoltenBronze", strength=14.0)
    mat_steam = make_steam_vol_mat("Z10_Steam", col=(0.76, 0.78, 0.80), density=0.16)
    mat_bronze = make_metal_mat("Z10_PatinatedBronze", (0.075, 0.145, 0.105), rough=0.54, metal=0.58)
    mat_iron = make_metal_mat("Z10_Iron", (0.052, 0.050, 0.048), rough=0.58, metal=0.80)

    worker_mats = {
        "tunics": [
            make_cloth_mat("Z10_T1", (0.10, 0.08, 0.058)),
            make_cloth_mat("Z10_T2", (0.08, 0.065, 0.048)),
            make_cloth_mat("Z10_T3", (0.125, 0.098, 0.070)),
        ],
        "pants": make_cloth_mat("Z10_Pants", (0.052, 0.042, 0.032)),
        "skin": make_cloth_mat("Z10_Skin", (0.19, 0.112, 0.072)),
        "iron": mat_iron,
    }

    # 1. 下沉 3.2m 范坑 + 木护壁 + 木梯 + 两侧苔石高台 + 后石阶
    build_sunken_pit_and_shoring(c_pit, mat_earth, mat_wood, mat_stone, rng)

    # 2. 宏伟跨坑重木厂房大梁构架 + 左右悬臂木吊台与炽热坩埚
    build_overhead_foundry_structure(c_hal, mat_wood, mat_stone)
    build_pit_crane_platform("CranePlat_Left",  (-4.4, -0.6, 0.05), +1.0, mat_wood, mat_rope, mat_clay, mat_molten, mat_stone, c_hal)
    build_pit_crane_platform("CranePlat_Right", (5.2,  -1.2, 0.05), -1.0, mat_wood, mat_rope, mat_clay, mat_molten, mat_stone, c_hal)

    # 3. 坑底核心奇观：巨型周王编钟范 + 巨型王鼎陶范 + 炽热熔铜导流明渠
    build_hero_pit_molds_and_runners(c_mld, mat_clay, mat_wood, mat_rope, mat_molten, mat_steam, rng)

    # 4. 后方两座冒烟红火熔铜竖炉 + 夯土院墙 + 右侧成排绿锈青铜鼎 + 炭火盆与大陶缸
    for idx, (fx, fy) in enumerate([(1.85, 14.6), (7.6, 14.2)]):
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=20, radius1=1.35, radius2=0.72, depth=2.65)
        mf = bpy.data.meshes.new(f"RearFurnace_{idx}")
        bm_f.to_mesh(mf)
        bm_f.free()
        of = bpy.data.objects.new(f"RearFurnace_{idx}", mf)
        of.location = (fx, fy, 1.15 + 1.25)
        of.data.materials.append(mat_clay)
        apply_weathering(of, strength=0.06, subdiv=1, tex_name="Z10_RFDisp", scale=0.4)
        c_prp.objects.link(of)
        bm_fl = bmesh.new()
        bmesh.ops.create_cone(bm_fl, cap_ends=True, cap_tris=False, segments=8, radius1=0.35, radius2=0.04, depth=0.85)
        mfl = bpy.data.meshes.new(f"RearFnFl_{idx}")
        bm_fl.to_mesh(mfl)
        bm_fl.free()
        ofl = bpy.data.objects.new(f"RearFnFl_{idx}", mfl)
        ofl.location = (fx, fy - 1.15, 1.55)
        ofl.visible_volume_scatter = False
        ofl.data.materials.append(mat_molten)
        c_prp.objects.link(ofl)
        add_safe_point_light(f"RearFnGlow_{idx}", (fx, fy - 1.65, 1.95), 950.0, (1.0, 0.44, 0.10), 0.45, c_prp)
        for si in range(3):
            t = si / 2.0
            bm_sm = bmesh.new()
            bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=0.65 + t * 1.1)
            msm = bpy.data.meshes.new(f"RearFnSm_{idx}_{si}")
            bm_sm.to_mesh(msm)
            bm_sm.free()
            osm = bpy.data.objects.new(f"RearFnSm_{idx}_{si}", msm)
            osm.location = (fx + t * 0.6, fy + t * 0.4, 4.1 + t * 2.8)
            osm.visible_shadow = False
            osm.visible_glossy = False
            osm.data.materials.append(mat_steam)
            c_prp.objects.link(osm)

    # 风化夯土院墙 + 后院两座周代茅草工舍 + 墙外真实 CC0 苍翠林冠！
    for wname, wloc, wsc in [
        ("Wall_Back",  (0.0, 22.5, 2.0), (38.0, 1.8, 3.8)),
        ("Wall_Left",  (-15.5, 4.0, 2.0), (1.8, 36.0, 3.8)),
        ("Wall_Right", (15.5,  4.0, 2.0), (1.8, 36.0, 3.8)),
    ]:
        bm_w = bmesh.new()
        bmesh.ops.create_cube(bm_w, size=1.0)
        bmesh.ops.scale(bm_w, vec=wsc, verts=bm_w.verts)
        bmesh.ops.subdivide_edges(bm_w, edges=bm_w.edges[:], cuts=5, use_grid_fill=True)
        mw = bpy.data.meshes.new(wname)
        bm_w.to_mesh(mw)
        bm_w.free()
        ow = bpy.data.objects.new(wname, mw)
        ow.location = wloc
        ow.data.materials.append(mat_clay)
        apply_weathering(ow, strength=0.14, subdiv=1, tex_name="Z10_WDisp", scale=0.65)
        c_prp.objects.link(ow)

    # 后院左右两座周代茅草作坊小屋
    for hi, (hx, hy) in enumerate([(-6.5, 18.8), (11.5, 18.2)]):
        bm_hb = bmesh.new()
        bmesh.ops.create_cube(bm_hb, size=1.0)
        bmesh.ops.scale(bm_hb, vec=(5.8, 4.2, 2.9), verts=bm_hb.verts)
        mhb = bpy.data.meshes.new(f"RearHut_{hi}")
        bm_hb.to_mesh(mhb)
        bm_hb.free()
        ohb = bpy.data.objects.new(f"RearHut_{hi}", mhb)
        ohb.location = (hx, hy, 2.4)
        ohb.data.materials.append(mat_clay)
        c_prp.objects.link(ohb)
        bm_hr = bmesh.new()
        bmesh.ops.create_cone(bm_hr, cap_ends=True, cap_tris=False, segments=4, radius1=4.4, radius2=0.1, depth=1.9)
        mhr = bpy.data.meshes.new(f"RearHutRoof_{hi}")
        bm_hr.to_mesh(mhr)
        bm_hr.free()
        ohr = bpy.data.objects.new(f"RearHutRoof_{hi}", mhr)
        ohr.location = (hx, hy, 4.7)
        ohr.rotation_euler = (0, 0, math.radians(45))
        ohr.data.materials.append(mat_rope)
        c_prp.objects.link(ohr)

    # 墙外苍翠 CC0 远景林冠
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
                c_prp.objects.link(ht)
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
                for ti, (tx, ty, sc) in enumerate([(-13.5, 25.0, 2.5), (-4.0, 26.5, 2.4), (6.0, 26.5, 2.6), (14.5, 24.0, 2.4)]):
                    ot = ht.copy()
                    ot.name = f"Z10_WallTree_{ti}"
                    ot.location = (tx, ty, 0.2)
                    ot.scale = (sc, sc, sc)
                    ot.rotation_euler = (0, 0, rng.uniform(0, 6.28))
                    c_prp.objects.link(ot)

    # 两侧苔石台与前景堆叠粗劈柴与黑木炭堆
    for k in range(14):
        add_cyl(f"SideFirewood_{k}", (-8.6, -2.5 + (k % 5) * 0.22, 1.32 + (k // 5) * 0.16),
                (-7.4, -2.5 + (k % 5) * 0.22, 1.32 + (k // 5) * 0.16), 0.08, 0.075, mat_wood, c_prp, 7)
    for ci, (cx_c, cy_c) in enumerate([(-6.4, -4.6), (6.0, -5.8)]):
        bm_ch = bmesh.new()
        for k in range(18):
            a = rng.uniform(0, 6.28)
            r = rng.random() ** 0.6 * 0.85
            ret = bmesh.ops.create_icosphere(bm_ch, subdivisions=1, radius=rng.uniform(0.07, 0.15))
            for v in ret["verts"]:
                v.co += Vector((math.cos(a) * r, math.sin(a) * r, max(0.04, (1.0 - r) * 0.35)))
        mch = bpy.data.meshes.new(f"PitCharHeap_{ci}")
        bm_ch.to_mesh(mch)
        bm_ch.free()
        och = bpy.data.objects.new(f"PitCharHeap_{ci}", mch)
        och.location = (cx_c, cy_c, 0.0)
        och.data.materials.append(mat_iron)
        c_prp.objects.link(och)

    # 右前景与右石台上成排铸成的绿锈青铜鼎（参考图右侧极具韵律感的青铜礼器阵列！）
    for i, (dx, dy, dz, sc) in enumerate([
        (6.4, -4.8, 0.0,  1.25),
        (7.4, -1.8, 0.0,  1.15),
        (7.8,  2.2, 0.0,  1.10),
        (8.6,  5.6, 1.22, 1.15),
    ]):
        build_hero_bronze_ding(f"Z10_FinishedDing_{i}", (dx, dy, dz), sc, mat_bronze, c_prp)

    # 左右散置大陶范罐与炽热铁炭盆
    for i, (vx, vy, vz, r, h) in enumerate([
        (-6.2, -3.5, 0.0,  0.42, 0.85), (-5.4, -3.2, 0.0,  0.38, 0.78),
        (-8.2, -1.6, 1.22, 0.48, 0.92), (6.8,  -3.6, 0.0,  0.44, 0.88),
        (7.2,  -4.2, 0.0,  0.40, 0.82),
    ]):
        bm_v = bmesh.new()
        bmesh.ops.create_cone(bm_v, cap_ends=True, cap_tris=False, segments=16, radius1=r * 0.75, radius2=r, depth=h)
        mv = bpy.data.meshes.new(f"FoundryJar_{i}")
        bm_v.to_mesh(mv)
        bm_v.free()
        ov = bpy.data.objects.new(f"FoundryJar_{i}", mv)
        ov.location = (vx, vy, vz + h * 0.5)
        ov.data.materials.append(mat_clay)
        c_prp.objects.link(ov)

    for i, (bx, by, bz) in enumerate([(-5.8, -2.2, 0.0), (5.8, -4.2, 0.0)]):
        bm_br = bmesh.new()
        bmesh.ops.create_cone(bm_br, cap_ends=True, cap_tris=False, segments=14, radius1=0.22, radius2=0.40, depth=0.25)
        mbr = bpy.data.meshes.new(f"YardBrazier_{i}")
        bm_br.to_mesh(mbr)
        bm_br.free()
        obr = bpy.data.objects.new(f"YardBrazier_{i}", mbr)
        obr.location = (bx, by, bz + 0.36)
        obr.data.materials.append(mat_iron)
        c_prp.objects.link(obr)
        bm_fl = bmesh.new()
        bmesh.ops.create_cone(bm_fl, cap_ends=True, cap_tris=False, segments=7, radius1=0.14, radius2=0.02, depth=0.30)
        mfl = bpy.data.meshes.new(f"YardBrFl_{i}")
        bm_fl.to_mesh(mfl)
        bm_fl.free()
        ofl = bpy.data.objects.new(f"YardBrFl_{i}", mfl)
        ofl.location = (bx, by, bz + 0.56)
        ofl.visible_volume_scatter = False
        ofl.data.materials.append(mat_molten)
        c_prp.objects.link(ofl)
        add_safe_point_light(f"YardBrGlow_{i}", (bx, by, bz + 0.75), 320.0, (1.0, 0.45, 0.12), 0.30, c_prp)

    # 5. 8 名协同浇铸工匠（坑底引导铜液 + 左右吊台倾倒坩埚 + 后方明渠撇渣）
    workers = [
        ("PW_Pit1",   (-1.6, -2.0, -3.20), -65),
        ("PW_Pit2",   (0.2,  -4.2, -3.20),  15),
        ("PW_Pit3",   (3.4,  -2.2, -3.20),  82),
        ("PW_Pit4",   (-0.8,  1.2, -3.20), -82),
        ("PW_CraneL", (-4.2, -0.4,  0.12), -78),
        ("PW_CraneR", (4.8,  -1.0,  0.12),  84),
        ("PW_RearL",  (0.4,   7.6,  0.05), -82),
        ("PW_RearR",  (2.8,   7.8,  0.05),  84),
    ]
    for wn, wl, wy in workers:
        build_worker(wn, wl, wy, worker_mats, c_fig, rng)

    # 6. 21mm 高位俯瞰全景机位（1:1 锁定参考图巨棚+下沉坑+巨鼎大钟+发光明渠构图！）
    cam_d = bpy.data.cameras.new("Z10_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("Z10_HeroCam", cam_d)
    cam_o.location = (-0.35, -10.8, 3.65)
    direction = Vector((0.35, 2.2, -0.35)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z10_下沉巨鼎大钟浇铸范坑场.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z10_下沉巨鼎大钟浇铸范坑场.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z10 v1 Photoreal Sunken Giant Bell & Ding Casting Pit rendered: {out_jpg}")


if __name__ == "__main__":
    build_z10_scene()
