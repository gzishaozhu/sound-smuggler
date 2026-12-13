# -*- coding: utf-8 -*-
"""
Z08 依崖陶范阴干土窖群 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代黄土岩崖四连拱陶范阴干土窖群：
1. 【22mm 斜透视沿崖宏大构图】：
   - 左侧至中远景：巍峨侵蚀黄土岩石峭壁（崖顶荒草灌木、崖壁熏黑烟孔），沿干砌苔石台阶平台开凿 4 座深邃弧顶陶范阴干土窖；
   - 每座窖门精装重木柱框（缠粗麻绳、斜撑雀替、绿锈青铜铆钉 T 形加固铁片、出挑粗木檩头）；
   - 窖内弧顶黄土壁被矮圆烘范窑的橘红暖火照亮，排列满架密实成排的周代编钟陶范（合瓦形带枚点）与青铜鼎范、陶罐！
2. 【前景湿泥院坪与工坊静物】：
   - 前景左：干砌苔石矮墙与青石登窖台阶、铁足炭盆、竹苇晒席、绿锈青铜鼎；
   - 前景中：粗木制范长桌（摆湿陶泥块与修坯工具）、草席、黄土泥堆；
   - 中右：露天圆顶烘范小窑（跃动橘红柴火与袅袅青烟）、远右茅草敞棚；
   - 前景右下点睛静物：盛满浑浊泥浆的青石槽、近景特写巨型雕纹编钟陶范、石墩青铜鼎、木桌上的青铜鼎与双木槌！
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
def get_disp_tex(name, ttype='CLOUDS', scale=0.35, depth=4):
    if name not in _TEX_CACHE:
        t = bpy.data.textures.new(name, type=ttype)
        t.noise_scale = scale
        if hasattr(t, "noise_depth"):
            t.noise_depth = depth
        _TEX_CACHE[name] = t
    return _TEX_CACHE[name]


def apply_weathering(obj, strength=0.05, subdiv=2, tex_name="Z08_Disp", ttype='CLOUDS', scale=0.32):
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
# 1. 阴云黄土岩崖天光 + Mist & Fog Glow 合成
# ==============================================================================
def setup_z08_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z08_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.35

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(110.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.18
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

    # 阴天漫射日光从右上方轻扫崖壁与窑洞重木门框
    sd = bpy.data.lights.new("Z08_OvercastSun", type='SUN')
    sd.energy = 1.45
    sd.angle = math.radians(28.0)
    sd.color = (0.95, 0.94, 0.90)
    so = bpy.data.objects.new("Z08_OvercastSun", sd)
    so.rotation_euler = (math.radians(44.0), math.radians(-24.0), math.radians(42.0))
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
    scene.world.mist_settings.start = 18.0
    scene.world.mist_settings.depth = 68.0
    scene.world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z08_Comp", "CompositorNodeTree")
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
def make_loess_rock_cliff_mat():
    """巍峨黄土岩石峭壁（rock_wall_08 + sandstone_cracks + 烟熏暗纹与暖黄土层理！）"""
    m = bpy.data.materials.new("Z08_LoessRockCliff")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.18
    bsdf.inputs["Roughness"].default_value = 0.93
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Scale"].default_value = (0.32, 0.32, 0.42)
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (0.26, 0.26, 0.36)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])

    a_s = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "rock_face_03", "Diffuse.jpg"), 'sRGB', mp1.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "rock_wall_08", "Diffuse.jpg"), 'sRGB', mp2.outputs["Vector"])

    # 水平沉积岩层纹理（消除圆斑感，还原真实黄河黄土砂岩峭壁！）
    mp_str = nt.nodes.new("ShaderNodeMapping")
    mp_str.inputs["Scale"].default_value = (0.08, 0.08, 1.65)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise")
    ns_str.inputs["Scale"].default_value = 1.4
    ns_str.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.26
    cr_str.color_ramp.elements[0].color = (0.56, 0.44, 0.30, 1.0)
    cr_str.color_ramp.elements[1].position = 0.76
    cr_str.color_ramp.elements[1].color = (1.06, 0.90, 0.68, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    ns_mix = nt.nodes.new("ShaderNodeTexNoise")
    ns_mix.inputs["Scale"].default_value = 0.35
    ns_mix.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns_mix.inputs["Vector"])
    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    nt.links.new(ns_mix.outputs["Fac"], mix0.inputs["Factor"])
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.68
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    nt.links.new(cr_str.outputs["Color"], tint.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.35
    bp.inputs["Distance"].default_value = 0.085
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wet_yard_mud_mat():
    m = bpy.data.materials.new("Z08_WetMud")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.52
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_02", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_rocks_01", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.45
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.55
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
    tint.inputs[7].default_value = (0.76, 0.64, 0.50, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ns_p = nt.nodes.new("ShaderNodeTexNoise")
    ns_p.inputs["Scale"].default_value = 0.52
    ns_p.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns_p.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.39
    cr_r.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)
    cr_r.color_ramp.elements[1].position = 0.54
    cr_r.color_ramp.elements[1].color = (0.88, 0.88, 0.88, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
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
    bp.inputs["Strength"].default_value = 0.65
    bp.inputs["Distance"].default_value = 0.038
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mossy_stone_mat():
    m = bpy.data.materials.new("Z08_MossyStone")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.30
    bsdf.inputs["Roughness"].default_value = 0.84
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.72, 0.72, 0.72)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "mossy_stone_wall", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_l = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "lichen_rock", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.45
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_l.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.9
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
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


def make_wood_mat(name, folder="rough_wood", val=0.40, sat=0.42, tint_rgb=(0.74, 0.66, 0.56), scale=0.85):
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
    ao.inputs["Distance"].default_value = 0.75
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
    bp.inputs["Strength"].default_value = 1.0
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_clay_mold_mat(name="Z08_ClayMold", val=0.66):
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
    mp.inputs["Scale"].default_value = (1.9, 1.9, 1.9)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "clay_plaster", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.45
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
    ao.inputs["Distance"].default_value = 0.42
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_c.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.52
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_fire_mat(strength=13.0):
    m = bpy.data.materials.new("Z08_KilnFire")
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
    cr.color_ramp.elements[1].color = (1.0, 0.48, 0.09, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_soft_smoke_mat(name="Z08_Smoke", col=(0.74, 0.77, 0.79), density=0.28):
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
    ns.inputs["Scale"].default_value = 0.62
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


def make_slurry_mat():
    m = bpy.data.materials.new("Z08_ClaySlurry")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.24, 0.19, 0.125, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.07
    bsdf.inputs["Specular IOR Level"].default_value = 0.65
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_patinated_bronze_mat():
    m = bpy.data.materials.new("Z08_PatinatedBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.56
    bsdf.inputs["Roughness"].default_value = 0.54
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_br = os.path.join(lib.TEX_AAA, "green_metal_rust", "Diffuse.jpg")
    if os.path.isfile(d_br):
        a_b = _add_box_tex(nt, d_br, 'sRGB', mp.outputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.85
        hsv.inputs["Value"].default_value = 0.55
        nt.links.new(a_b.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.inputs["Factor"].default_value = 0.65
        tint.inputs[7].default_value = (0.48, 0.78, 0.64, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bsdf.inputs["Base Color"])
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(a_b.outputs["Color"], bw.inputs["Color"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.55
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.14, 0.27, 0.20, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_iron_mat():
    m = bpy.data.materials.new("Z08_Iron")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.055, 0.052, 0.048, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.78
    bsdf.inputs["Roughness"].default_value = 0.56
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ==============================================================================
# 3. 依崖四连拱陶范阴干土窖主岩壁 + 弧顶窖室 + 重木门框与青铜铆钉铁片
# ==============================================================================
def build_cliff_with_four_caves(col, mat_cliff, mat_wood, mat_rope, mat_bronze, mat_mold, mat_fire, mat_smoke, mat_iron, rng):
    """
    沿 X = -1.6m（向深处微斜至 X = -0.6m）巍峨绵延的黄土峭壁（Y = -6.0 .. +28.0m, Z = 0.0 .. 11.0m）：
    精准留出 4 座弧顶深凹窑洞（洞口 Y 中心：-0.8, 6.2, 12.6, 18.4），
    每座洞内构建真实弧顶黄土洞膛 + 满排三层编钟/鼎陶范木架 + 洞内烘范暖火小窑 + 重木门框与青铜角铁！
    """
    z_floor = 0.72
    cave_specs = [
        # (name, y_center, width, height, depth)
        ("Cave_1_Hero", -0.8, 4.4, 3.65, 5.2),
        ("Cave_2_Mid",   6.2, 3.6, 3.35, 4.6),
        ("Cave_3_Mid",  12.6, 3.4, 3.20, 4.4),
        ("Cave_4_Far",  18.4, 3.2, 3.05, 4.2),
    ]

    # 1. 崖壁分段实体（向高处自然退台收坡 + 自然起伏崖顶，绝无方盒子拼接线！）
    y_spans = [
        (-9.0, -3.0, 0.0, 10.6),
        (1.4,   4.4, 0.0, 10.1),
        (8.0,  10.9, 0.0,  9.3),
        (14.3, 16.8, 0.0,  8.6),
        (20.0, 29.0, 0.0,  7.8),
    ]
    for idx, (ya, yb, zb, zt) in enumerate(y_spans):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(6.6, yb - ya + 0.35, zt - zb), verts=bm.verts)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            # 高处向 -X 自然斜退收坡，形成写实风化黄土峭壁轮廓
            z_rel = (v.co.z + (zt - zb) * 0.5)
            if v.co.x > 0:
                v.co.x -= max(0.0, z_rel - 4.0) * 0.24
                v.co.x += 0.22 * math.sin(v.co.y * 0.9 + z_rel * 0.7)
            if v.co.z > (zt - zb) * 0.35:
                v.co.z += 0.48 * math.sin(v.co.y * 0.6 + idx * 1.3)
        m = bpy.data.meshes.new(f"CliffPillar_{idx}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"CliffPillar_{idx}", m)
        o.location = (-4.8, (ya + yb) * 0.5, (zb + zt) * 0.5)
        o.data.materials.append(mat_cliff)
        apply_weathering(o, strength=0.34, subdiv=1, tex_name="Z08_CliffBig", ttype='CLOUDS', scale=0.85)
        col.objects.link(o)

    # 4 座窑洞正上方的厚重崖壁冠顶（自然退台起伏）
    for idx, (cname, yc, cw, ch, cd) in enumerate(cave_specs):
        zt = 10.3 - idx * 0.68
        zb = z_floor + ch - 0.20
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(6.8, cw + 0.85, zt - zb), verts=bm.verts)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            z_rel = (v.co.z + (zt - zb) * 0.5) + zb
            if v.co.x > 0:
                v.co.x -= max(0.0, z_rel - 4.0) * 0.24
                v.co.x += 0.20 * math.cos(v.co.y * 0.8 + z_rel * 0.6)
            if v.co.z > (zt - zb) * 0.35:
                v.co.z += 0.42 * math.cos(v.co.y * 0.7 + idx)
        m = bpy.data.meshes.new(f"CliffOverhang_{idx}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"CliffOverhang_{idx}", m)
        o.location = (-4.7, yc, (zb + zt) * 0.5)
        o.data.materials.append(mat_cliff)
        apply_weathering(o, strength=0.32, subdiv=1, tex_name="Z08_CliffOver", ttype='CLOUDS', scale=0.85)
        col.objects.link(o)

    # 远景尽头起伏自然岩坡崖壁（绝非平整矩形墙！）
    bm_end = bmesh.new()
    bmesh.ops.create_cube(bm_end, size=1.0)
    bmesh.ops.scale(bm_end, vec=(28.0, 6.0, 7.2), verts=bm_end.verts)
    bmesh.ops.subdivide_edges(bm_end, edges=bm_end.edges[:], cuts=6, use_grid_fill=True)
    for v in bm_end.verts:
        z_rel = v.co.z + 3.6
        if v.co.y < 0:
            v.co.y += max(0.0, z_rel - 2.5) * 0.35
        if v.co.z > 2.2:
            v.co.z += 0.85 * math.sin(v.co.x * 0.18 + 0.5) + 0.45 * math.cos(v.co.x * 0.42)
    mend = bpy.data.meshes.new("CliffBackWall")
    bm_end.to_mesh(mend)
    bm_end.free()
    oend = bpy.data.objects.new("CliffBackWall", mend)
    oend.location = (4.5, 29.0, 3.3)
    oend.data.materials.append(mat_cliff)
    apply_weathering(oend, strength=0.35, subdiv=1, tex_name="Z08_CliffBack", ttype='CLOUDS', scale=0.95)
    col.objects.link(oend)

    # 2. 逐洞精雕：弧顶黄土洞室 + 重木铆钉门框 + 洞内三排编钟陶范木架 + 洞内烘范小窑暖光！
    for idx, (cname, yc, cw, ch, cd) in enumerate(cave_specs):
        x_front = -1.65
        hw = cw * 0.5

        # (a) 弧顶黄土洞室内壳（半圆柱拱顶 + 竖壁 + 后墙 + 地面，向 -X 纵深 cd 米）
        bm_v = bmesh.new()
        segs = 18
        wall_h = ch * 0.52
        arch_r_y = hw * 0.98
        arch_r_z = ch - wall_h
        prof = []
        # 顺截面从右底 -> 右直壁 -> 弧顶 -> 左直壁 -> 左底
        prof.append((hw, 0.0))
        prof.append((hw, wall_h))
        for k in range(1, segs):
            th = math.pi * k / segs
            prof.append((arch_r_y * math.cos(th), wall_h + arch_r_z * math.sin(th)))
        prof.append((-hw, wall_h))
        prof.append((-hw, 0.0))

        rings_x = [x_front + 0.15 - cd * (j / 6.0) for j in range(7)]
        v_rings = []
        for rx in rings_x:
            row = [bm_v.verts.new((rx, yc + py, z_floor + pz)) for (py, pz) in prof]
            v_rings.append(row)
        for j in range(len(v_rings) - 1):
            for k in range(len(prof) - 1):
                f = bm_v.faces.new((v_rings[j][k], v_rings[j + 1][k], v_rings[j + 1][k + 1], v_rings[j][k + 1]))
                f.smooth = True
        # 封闭洞底后壁与地面
        bm_v.faces.new(list(reversed(v_rings[-1])))
        # 洞内平土底面
        bm_v.faces.new((v_rings[0][0], v_rings[0][-1], v_rings[-1][-1], v_rings[-1][0]))
        mv = bpy.data.meshes.new(f"{cname}_Vault")
        bm_v.to_mesh(mv)
        bm_v.free()
        ov = bpy.data.objects.new(f"{cname}_Vault", mv)
        ov.data.materials.append(mat_cliff)
        apply_weathering(ov, strength=0.07, subdiv=1, tex_name="Z08_VaultDisp", scale=0.45)
        col.objects.link(ov)

        # (b) 重木门框（粗立柱 + 缠麻绳 + 厚横额枋 + 斜撑雀替 + 绿锈青铜铆钉 T 形加固板 + 檐口出挑檩头！）
        x_post = x_front + 0.22
        y_l, y_r = yc - hw + 0.18, yc + hw - 0.18
        z_top = z_floor + ch - 0.12
        for side, yp in [("L", y_l), ("R", y_r)]:
            add_cyl(f"{cname}_Post_{side}", (x_post, yp, z_floor - 0.05), (x_post, yp, z_top + 0.18), 0.16, 0.15, mat_wood, col, 10)
            # 缠柱粗麻绳 4 圈
            for rk in range(4):
                rz = z_floor + ch * 0.68 + rk * 0.045
                add_cyl(f"{cname}_Rope_{side}_{rk}", (x_post, yp, rz), (x_post, yp, rz + 0.032), 0.182, 0.182, mat_rope, col, 14)
            # 绿锈青铜铆钉 T 形角铁加固板（参考图极具辨识度的历史细节！）
            bm_p = bmesh.new()
            r1 = bmesh.ops.create_cube(bm_p, size=1.0)
            bmesh.ops.scale(bm_p, vec=(0.04, 0.56, 0.16), verts=r1["verts"])
            bmesh.ops.translate(bm_p, vec=(0, 0, 0), verts=r1["verts"])
            r2 = bmesh.ops.create_cube(bm_p, size=1.0)
            bmesh.ops.scale(bm_p, vec=(0.04, 0.16, 0.42), verts=r2["verts"])
            bmesh.ops.translate(bm_p, vec=(0, 0, -0.22), verts=r2["verts"])
            mp_b = bpy.data.meshes.new(f"{cname}_BronzeBracket_{side}")
            bm_p.to_mesh(mp_b)
            bm_p.free()
            ob = bpy.data.objects.new(f"{cname}_BronzeBracket_{side}", mp_b)
            ob.location = (x_post + 0.155, yp, z_top)
            ob.data.materials.append(mat_bronze)
            col.objects.link(ob)

        # 厚重门头大横梁 + 斜撑雀替 + 7 根伸出檐口的粗木檩头
        add_cyl(f"{cname}_Lintel", (x_post, y_l - 0.42, z_top), (x_post, y_r + 0.42, z_top), 0.15, 0.15, mat_wood, col, 8)
        add_cyl(f"{cname}_TopBeam", (x_post + 0.18, y_l - 0.48, z_top + 0.34), (x_post + 0.18, y_r + 0.48, z_top + 0.34), 0.12, 0.12, mat_wood, col, 8)
        add_cyl(f"{cname}_BraceL", (x_post, y_l, z_top - 0.85), (x_post, y_l + 0.82, z_top - 0.04), 0.085, 0.08, mat_wood, col, 8)
        add_cyl(f"{cname}_BraceR", (x_post, y_r, z_top - 0.85), (x_post, y_r - 0.82, z_top - 0.04), 0.085, 0.08, mat_wood, col, 8)
        for j in range(6):
            ty = y_l - 0.20 + (y_r - y_l + 0.40) * j / 5.0
            add_cyl(f"{cname}_Stub_{j}", (x_post - 0.55, ty, z_top + 0.22), (x_post + 0.48, ty, z_top + 0.16), 0.085, 0.08, mat_wood, col, 7)

        # (c) 洞内满排三层阴干木架 + 成排周代编钟陶范与鼎罐范！
        n_racks = 3 if idx == 0 else 2
        for r_i in range(n_racks):
            rx = x_front - 1.35 - r_i * 1.15
            ry = yc + hw * 0.26 if idx == 0 else yc + 0.15
            rw = 1.45 if idx == 0 else 1.55
            rh = 2.05
            # 木架立柱与 3 层搁板
            for sx in (-0.30, 0.30):
                for sy in (-rw * 0.48, rw * 0.48):
                    add_cyl(f"{cname}_Rk_{r_i}_P_{sx:+.1f}_{sy:+.1f}", (rx + sx, ry + sy, z_floor), (rx + sx, ry + sy, z_floor + rh), 0.042, 0.04, mat_wood, col, 6)
            for lv in range(3):
                lz = z_floor + 0.28 + lv * 0.68
                bm_sh = bmesh.new()
                bmesh.ops.create_cube(bm_sh, size=1.0)
                bmesh.ops.scale(bm_sh, vec=(0.64, rw, 0.045), verts=bm_sh.verts)
                msh = bpy.data.meshes.new(f"{cname}_Rk_{r_i}_Sh_{lv}")
                bm_sh.to_mesh(msh)
                bm_sh.free()
                osh = bpy.data.objects.new(f"{cname}_Rk_{r_i}_Sh_{lv}", msh)
                osh.location = (rx, ry, lz)
                osh.data.materials.append(mat_wood)
                col.objects.link(osh)
                # 每层摆 4 座合瓦形编钟陶范 / 陶罐
                for m_k in range(4):
                    my = ry - rw * 0.38 + (rw * 0.76) * m_k / 3.0
                    bm_m = bmesh.new()
                    mh_m = rng.uniform(0.32, 0.46)
                    bmesh.ops.create_cone(bm_m, cap_ends=True, cap_tris=False, segments=14, radius1=0.13, radius2=0.095, depth=mh_m)
                    for v in bm_m.verts:
                        v.co.y *= 0.76
                    mm = bpy.data.meshes.new(f"{cname}_Mold_{r_i}_{lv}_{m_k}")
                    bm_m.to_mesh(mm)
                    bm_m.free()
                    om = bpy.data.objects.new(f"{cname}_Mold_{r_i}_{lv}_{m_k}", mm)
                    om.location = (rx + rng.uniform(-0.08, 0.08), my, lz + 0.02 + mh_m * 0.5)
                    for p in om.data.polygons:
                        p.use_smooth = True
                    om.data.materials.append(mat_mold)
                    col.objects.link(om)

        # (d) 洞内暖橙烘范小窑与跃动炉火（1号洞最醒目，照亮整个弧顶黄土壁与满架编钟陶范！）
        kx, ky = x_front - 0.85, yc - hw * 0.52
        bm_k = bmesh.new()
        bmesh.ops.create_cone(bm_k, cap_ends=True, cap_tris=False, segments=16, radius1=0.68, radius2=0.42, depth=1.18)
        mk = bpy.data.meshes.new(f"{cname}_InnerKiln")
        bm_k.to_mesh(mk)
        bm_k.free()
        ok = bpy.data.objects.new(f"{cname}_InnerKiln", mk)
        ok.location = (kx, ky, z_floor + 0.56)
        ok.data.materials.append(mat_cliff)
        apply_weathering(ok, strength=0.04, subdiv=1, tex_name="Z08_IKDisp", scale=0.35)
        col.objects.link(ok)
        # 洞内暖橙火光（照亮弧顶与满架编钟陶范，visible_volume_scatter=False）
        add_safe_point_light(f"{cname}_WarmGlow", (kx + 0.65, ky + 0.55, z_floor + 1.05), 880.0 if idx == 0 else 520.0, (1.0, 0.46, 0.14), 0.48, col)
        # 洞内炉口余火
        bm_fl = bmesh.new()
        bmesh.ops.create_cone(bm_fl, cap_ends=True, cap_tris=False, segments=8, radius1=0.16, radius2=0.02, depth=0.38)
        mfl = bpy.data.meshes.new(f"{cname}_KilnFlame")
        bm_fl.to_mesh(mfl)
        bm_fl.free()
        ofl = bpy.data.objects.new(f"{cname}_KilnFlame", mfl)
        ofl.location = (kx + 0.58, ky + 0.15, z_floor + 0.24)
        ofl.visible_volume_scatter = False
        ofl.data.materials.append(mat_fire)
        col.objects.link(ofl)

        # 崖壁排烟孔飘出的细柔青烟（1-2 号洞间与 3 号洞上方烟孔）
        if idx in (0, 2):
            for si in range(3):
                t = si / 2.0
                bm_sm = bmesh.new()
                bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=0.65 + t * 0.95)
                msm = bpy.data.meshes.new(f"{cname}_CliffSmoke_{si}")
                bm_sm.to_mesh(msm)
                bm_sm.free()
                osm = bpy.data.objects.new(f"{cname}_CliffSmoke_{si}", msm)
                osm.location = (x_front + 0.35 + t * 0.5, yc + hw + 1.2 + t * 0.8, z_top + 1.1 + t * 2.4)
                osm.visible_shadow = False
                osm.visible_glossy = False
                osm.data.materials.append(mat_smoke)
                col.objects.link(osm)


# ==============================================================================
# 4. 干砌苔石台阶平台、露天小窑、工作长桌、石泥槽与特写雕纹编钟陶范
# ==============================================================================
def build_stone_terrace_and_steps(col, mat_stone, rng):
    """沿窑洞前缘修筑的干砌青苔石台阶平台（宽 1.6m，高 0.72m）"""
    # 沿 X = -1.6 .. +0.35 铺石平台块
    for iy in range(32):
        yc = -5.5 + iy * 0.88
        # 留出 1 号洞前（Y=-1.2..+1.0）做三级宽石阶
        if -1.0 <= yc <= 1.1:
            continue
        for k, sz in enumerate([0.22, 0.54]):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(rng.uniform(0.68, 0.85), rng.uniform(0.76, 0.92), 0.34), verts=bm.verts)
            m = bpy.data.meshes.new(f"TerraceStone_{iy}_{k}")
            bm.to_mesh(m)
            bm.free()
            o = bpy.data.objects.new(f"TerraceStone_{iy}_{k}", m)
            o.location = (0.15 + rng.uniform(-0.06, 0.06), yc, sz)
            o.rotation_euler = (0, 0, rng.uniform(-0.04, 0.04))
            o.data.materials.append(mat_stone)
            apply_weathering(o, strength=0.032, subdiv=1, tex_name="Z08_StDisp", scale=0.4)
            col.objects.link(o)

    # 1 号洞前三级宽青石阶（参考图左下极其抢眼的石阶！）
    for s in range(3):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.56, 2.55, 0.25), verts=bm.verts)
        m = bpy.data.meshes.new(f"Cave1Step_{s}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"Cave1Step_{s}", m)
        o.location = (1.15 - s * 0.48, 0.05, 0.12 + s * 0.23)
        o.data.materials.append(mat_stone)
        apply_weathering(o, strength=0.025, subdiv=1, tex_name="Z08_StepDisp", scale=0.4)
        col.objects.link(o)

    # 平台内侧填土底板（X = -4.2 .. +0.15, Z = 0.72）
    bm_pl = bmesh.new()
    bmesh.ops.create_cube(bm_pl, size=1.0)
    bmesh.ops.scale(bm_pl, vec=(4.4, 34.0, 0.74), verts=bm_pl.verts)
    mpl = bpy.data.meshes.new("TerracePad")
    bm_pl.to_mesh(mpl)
    bm_pl.free()
    opl = bpy.data.objects.new("TerracePad", mpl)
    opl.location = (-2.0, 10.0, 0.35)
    opl.data.materials.append(mat_stone)
    col.objects.link(opl)


def build_outdoor_kiln(name, loc, radius, height, yaw_deg, mat_cliff, mat_fire, mat_smoke, mat_wood, col, rng):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    bm = bmesh.new()
    segs, rings = 20, 10
    rv = []
    for ir in range(rings + 1):
        v = ir / rings
        z = v * height
        r = radius * (0.28 + 0.72 * math.cos(v * math.pi * 0.46) ** 0.8)
        row = []
        for iseg in range(segs):
            th = 2 * math.pi * iseg / segs
            lx, ly = r * math.cos(th), r * math.sin(th)
            if ly < -r * 0.45 and abs(lx) < radius * 0.42:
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
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (cx, cy, cz - 0.04)
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_cliff)
    apply_weathering(o, strength=0.045, subdiv=1, tex_name="Z08_OutKilnDisp", scale=0.35)
    col.objects.link(o)

    for fk in range(4):
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=7, radius1=0.14, radius2=0.02, depth=rng.uniform(0.30, 0.52))
        mf = bpy.data.meshes.new(f"{name}_Fl_{fk}")
        bm_f.to_mesh(mf)
        bm_f.free()
        fo = bpy.data.objects.new(f"{name}_Fl_{fk}", mf)
        fo.location = rot_m @ Vector((rng.uniform(-0.18, 0.18), -radius * 0.42, 0.18)) + Vector((cx, cy, cz))
        fo.visible_volume_scatter = False
        fo.data.materials.append(mat_fire)
        col.objects.link(fo)
    add_safe_point_light(f"{name}_Glow", rot_m @ Vector((0, -radius * 1.1, 0.42)) + Vector((cx, cy, cz)), 520.0, (1.0, 0.42, 0.10), 0.32, col)

    for si in range(3):
        t = si / 2.0
        bm_sm = bmesh.new()
        bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=0.45 + t * 0.72)
        msm = bpy.data.meshes.new(f"{name}_Sm_{si}")
        bm_sm.to_mesh(msm)
        bm_sm.free()
        osm = bpy.data.objects.new(f"{name}_Sm_{si}", msm)
        osm.location = (cx + t * 0.25, cy + t * 0.35, cz + height + 0.42 + t * 1.85)
        osm.visible_shadow = False
        osm.visible_glossy = False
        osm.data.materials.append(mat_smoke)
        col.objects.link(osm)


def build_workbench(name, loc, length, width, height, yaw_deg, mat_plank, mat_wood, col):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(length, width, 0.075), verts=bm.verts)
    m = bpy.data.meshes.new(f"{name}_Top")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Top", m)
    o.location = to_w(0, 0, height)
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_plank)
    col.objects.link(o)
    hx, hy = length * 0.42, width * 0.38
    for sx in (-hx, hx):
        for sy in (-hy, hy):
            add_cyl(f"{name}_L_{sx:+.1f}_{sy:+.1f}", to_w(sx, sy, 0), to_w(sx, sy, height), 0.055, 0.052, mat_wood, col, 7)


def build_iron_brazier(name, loc, mat_iron, mat_fire, col, rng):
    cx, cy, cz = loc
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.18, radius2=0.38, depth=0.22)
    m = bpy.data.meshes.new(f"{name}_Bowl")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Bowl", m)
    o.location = (cx, cy, cz + 0.34)
    o.data.materials.append(mat_iron)
    col.objects.link(o)
    for k in range(3):
        a = k * 2.094
        add_cyl(f"{name}_Leg_{k}", (cx + math.cos(a) * 0.20, cy + math.sin(a) * 0.20, cz + 0.28),
                (cx + math.cos(a) * 0.28, cy + math.sin(a) * 0.28, cz), 0.025, 0.020, mat_iron, col, 6)
    for fk in range(3):
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=6, radius1=0.08, radius2=0.015, depth=rng.uniform(0.18, 0.28))
        mf = bpy.data.meshes.new(f"{name}_Fl_{fk}")
        bm_f.to_mesh(mf)
        bm_f.free()
        fo = bpy.data.objects.new(f"{name}_Fl_{fk}", mf)
        fo.location = (cx + rng.uniform(-0.10, 0.10), cy + rng.uniform(-0.10, 0.10), cz + 0.48)
        fo.visible_volume_scatter = False
        fo.data.materials.append(mat_fire)
        col.objects.link(fo)
    add_safe_point_light(f"{name}_Glow", (cx, cy, cz + 0.65), 240.0, (1.0, 0.44, 0.12), 0.25, col)


def build_hero_bronze_ding(name, loc, scale, mat_bronze, col):
    """100% 稳定可控的写实西周三足双耳绿锈青铜鼎（鼓腹+折沿+双立耳+三柱足！）"""
    cx, cy, cz = loc
    s = scale
    # 鼓腹圆鼎身
    bm = bmesh.new()
    segs = 22
    rings = [
        (0.28 * s, 0.14 * s),
        (0.38 * s, 0.30 * s),
        (0.56 * s, 0.34 * s),
        (0.72 * s, 0.32 * s),
        (0.78 * s, 0.36 * s),  # 折沿宽口
    ]
    rv = [[bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)] for (z, r) in rings]
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i]))
            f.smooth = True
    bm.faces.new(list(reversed(rv[0])))
    m = bpy.data.meshes.new(f"{name}_Body")
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new(f"{name}_Body", m)
    ob.location = (cx, cy, cz)
    ob.data.materials.append(mat_bronze)
    col.objects.link(ob)
    # 三根粗壮圆柱鼎足
    for k in range(3):
        a = k * 2.094 + 0.3
        add_cyl(f"{name}_Leg_{k}", (cx + math.cos(a) * 0.21 * s, cy + math.sin(a) * 0.21 * s, cz + 0.36 * s),
                (cx + math.cos(a) * 0.23 * s, cy + math.sin(a) * 0.23 * s, cz), 0.052 * s, 0.042 * s, mat_bronze, col, 8)
    # 鼎口双立耳
    for side in (-1, 1):
        ex = cx + side * 0.32 * s
        add_cyl(f"{name}_EarA_{side}", (ex, cy - 0.06 * s, cz + 0.76 * s), (ex, cy - 0.06 * s, cz + 0.96 * s), 0.025 * s, 0.024 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_EarB_{side}", (ex, cy + 0.06 * s, cz + 0.76 * s), (ex, cy + 0.06 * s, cz + 0.96 * s), 0.025 * s, 0.024 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_EarT_{side}", (ex, cy - 0.06 * s, cz + 0.96 * s), (ex, cy + 0.06 * s, cz + 0.96 * s), 0.026 * s, 0.026 * s, mat_bronze, col, 6)


def scatter_cliff_top_shrubs(col, rng):
    folder = os.path.join(CC0_DIR, "shrub_01")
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
                    hsv.inputs["Saturation"].default_value = 0.40
                    hsv.inputs["Value"].default_value = 0.60
                    m.node_tree.links.new(src, hsv.inputs["Color"])
                    m.node_tree.links.new(hsv.outputs["Color"], n.inputs["Base Color"])
    # 严格深埋崖顶土中，绝不悬空浮在天际线上！
    spots = [
        (-4.0, 4.0, 9.2, 1.35), (-3.8, 8.8, 8.4, 1.45), (-3.6, 13.5, 7.8, 1.50),
        (-3.5, 18.8, 7.2, 1.45), (-3.2, 23.0, 6.8, 1.55), (2.5, 29.2, 5.9, 1.85),
        (7.2, 29.2, 5.9, 1.75),
    ]
    for i, (sx, sy, sz, sc) in enumerate(spots):
        o = hero.copy()
        o.name = f"Z08_CliffShrub_{i}"
        o.location = (sx, sy, sz)
        o.scale = (sc, sc, sc * rng.uniform(0.85, 1.2))
        o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        col.objects.link(o)


# ==============================================================================
# 5. 主组装流程
# ==============================================================================
def build_z08_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261215)

    setup_z08_lighting(scene)

    c_ter = make_col("01_Yard_Terrace")
    c_clf = make_col("02_Cliff_FourCaves")
    c_prp = make_col("03_Kilns_Tables_Bronze")
    c_nat = make_col("04_CliffShrubs")
    c_cam = make_col("05_Camera")

    mat_cliff = make_loess_rock_cliff_mat()
    mat_mud = make_wet_yard_mud_mat()
    mat_stone = make_mossy_stone_mat()
    mat_wood = make_wood_mat("Z08_RoughWood", "rough_wood", val=0.38, sat=0.38, tint_rgb=(0.74, 0.66, 0.56))
    mat_plank = make_wood_mat("Z08_Plank", "weathered_brown_planks", val=0.46, sat=0.42, tint_rgb=(0.80, 0.68, 0.54), scale=1.1)
    mat_rope = make_wood_mat("Z08_Rope", "reed_roof_04", val=0.68, sat=0.45, tint_rgb=(0.88, 0.76, 0.56), scale=2.2)
    mat_mold = make_clay_mold_mat("Z08_ClayMold", val=0.68)
    mat_fire = make_fire_mat(strength=13.0)
    mat_smoke = make_soft_smoke_mat("Z08_Smoke", col=(0.74, 0.77, 0.79), density=0.28)
    mat_slurry = make_slurry_mat()
    mat_iron = make_iron_mat()
    mat_bronze = make_patinated_bronze_mat()

    # 1. 湿泥水洼院坪地面
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=64, y_segments=64, size=28.0)
    for v in bm_g.verts:
        v.co.z = 0.04 * math.sin(v.co.x * 0.5) * math.cos(v.co.y * 0.45)
    mg = bpy.data.meshes.new("Z08_YardGround")
    bm_g.to_mesh(mg)
    bm_g.free()
    og = bpy.data.objects.new("Z08_YardGround", mg)
    og.location = (6.0, 10.0, 0.0)
    for p in og.data.polygons:
        p.use_smooth = True
    og.data.materials.append(mat_mud)
    c_ter.objects.link(og)

    # 2. 干砌苔石台阶平台 + 依崖四连拱陶范阴干土窖群
    build_stone_terrace_and_steps(c_ter, mat_stone, rng)
    build_cliff_with_four_caves(c_clf, mat_cliff, mat_wood, mat_rope, mat_bronze, mat_mold, mat_fire, mat_smoke, mat_iron, rng)

    # 3. 院中与前景工作长桌、竹苇晒席、露天烘范窑、铁足炭盆、青铜鼎与前景石泥槽+巨型编钟范
    # 中景前工作桌 + 苇席 + 湿泥堆
    build_workbench("YardBench_Center", (2.65, 2.25, 0.0), 2.15, 0.88, 0.76, 86, mat_plank, mat_wood, c_prp)
    # 桌面湿陶泥堆 + 小陶碗 + 桌旁散落泥土堆 + 桌下竹编筐
    for k in range(5):
        bm_cl = bmesh.new()
        bmesh.ops.create_icosphere(bm_cl, subdivisions=2, radius=rng.uniform(0.08, 0.16))
        bmesh.ops.scale(bm_cl, vec=(1.3, 0.9, 0.65), verts=bm_cl.verts)
        mcl = bpy.data.meshes.new(f"BenchClayLump_{k}")
        bm_cl.to_mesh(mcl)
        bm_cl.free()
        ocl = bpy.data.objects.new(f"BenchClayLump_{k}", mcl)
        ocl.location = (2.55 + rng.uniform(-0.18, 0.18), 1.65 + rng.uniform(-0.35, 0.45), 0.84)
        ocl.data.materials.append(mat_mold)
        c_prp.objects.link(ocl)
    # 地面泥堆（桌左脚旁）
    bm_mp = bmesh.new()
    bmesh.ops.create_icosphere(bm_mp, subdivisions=3, radius=0.52)
    for v in bm_mp.verts:
        v.co.z = max(0.0, v.co.z) * 0.55
    mmp = bpy.data.meshes.new("YardClayMound")
    bm_mp.to_mesh(mmp)
    bm_mp.free()
    omp = bpy.data.objects.new("YardClayMound", mmp)
    omp.location = (2.05, 0.72, 0.02)
    omp.data.materials.append(mat_cliff)
    apply_weathering(omp, strength=0.08, subdiv=1, tex_name="Z08_ClayMDisp", scale=0.25)
    c_prp.objects.link(omp)

    # 桌前草席（铺贴泥地）
    bm_mt = bmesh.new()
    bmesh.ops.create_cube(bm_mt, size=1.0)
    bmesh.ops.scale(bm_mt, vec=(1.25, 1.75, 0.025), verts=bm_mt.verts)
    mmt = bpy.data.meshes.new("ReedFloorMat")
    bm_mt.to_mesh(mmt)
    bm_mt.free()
    omt = bpy.data.objects.new("ReedFloorMat", mmt)
    omt.location = (3.85, 2.15, 0.03)
    omt.rotation_euler = (0, 0, math.radians(-8))
    omt.data.materials.append(mat_rope)
    c_prp.objects.link(omt)

    # 1-2 号洞间靠崖真实细竹竿编晒架（一根根竹杆+横档，绝非木板！）+ 铁足炭盆
    build_iron_brazier("TerraceBrazier_1", (0.25, 2.05, 0.72), mat_iron, mat_fire, c_prp, rng)
    build_iron_brazier("TerraceBrazier_2", (0.15, 15.2, 0.72), mat_iron, mat_fire, c_prp, rng)
    for ri in range(12):
        ry = 2.35 + ri * 0.085
        add_cyl(f"ReedRackPole_{ri}", (-0.52, ry, 0.72), (-1.18, ry, 2.35), 0.014, 0.013, mat_rope, c_prp, 6)
    for hz, hx in [(1.05, -0.64), (1.65, -0.88), (2.15, -1.08)]:
        add_cyl(f"ReedRackBar_{hz:.1f}", (hx, 2.25, hz), (hx, 3.38, hz), 0.018, 0.018, mat_wood, c_prp, 6)

    # 2-3 号洞间标志性 A 字形晒范木架（参考图中景清晰可见！）
    for sy in (9.0, 10.2):
        add_cyl(f"AFrameL_{sy:.1f}", (-0.55, sy, 0.72), (-0.15, sy, 2.25), 0.036, 0.032, mat_wood, c_prp, 6)
        add_cyl(f"AFrameR_{sy:.1f}", (0.25, sy, 0.72), (-0.15, sy, 2.25), 0.036, 0.032, mat_wood, c_prp, 6)
    for lz in (1.15, 1.65, 2.15):
        add_cyl(f"AFrameBar_{lz:.1f}", (-0.15, 8.85, lz), (-0.15, 10.35, lz), 0.028, 0.028, mat_wood, c_prp, 6)

    # 两座露天圆顶烘范小窑（中右 Y=9.4 与 远右 Y=18.2）
    build_outdoor_kiln("OutdoorKiln_Mid", (3.65, 9.6, 0.0), 0.92, 1.25, -48, mat_cliff, mat_fire, mat_smoke, mat_wood, c_prp, rng)
    build_outdoor_kiln("OutdoorKiln_Far", (4.85, 18.6, 0.0), 0.85, 1.15, -35, mat_cliff, mat_fire, mat_smoke, mat_wood, c_prp, rng)

    # 右前景制范木桌（放绿锈青铜鼎 + 双木槌 + 小陶范！）+ 完整带茅草斜顶的右测敞棚！
    build_workbench("FG_RightTable", (6.10, 2.55, 0.0), 2.25, 1.25, 0.82, 82, mat_plank, mat_wood, c_prp)
    # 桌面双木槌与小编钟范
    add_cyl("Mallet1_H", (5.85, 1.95, 0.88), (6.32, 2.12, 0.88), 0.018, 0.016, mat_wood, c_prp, 6)
    add_cyl("Mallet1_Head", (5.75, 2.02, 0.89), (5.92, 1.84, 0.89), 0.055, 0.055, mat_wood, c_prp, 8)
    add_cyl("Mallet2_H", (6.15, 2.22, 0.88), (6.58, 2.42, 0.88), 0.018, 0.016, mat_wood, c_prp, 6)

    # 右侧完整茅草斜顶敞棚（彻底消除光秃球门柱！）
    for px, pz in [(6.8, 2.65), (9.8, 3.35)]:
        for py in (5.6, 9.8):
            add_cyl(f"RightShedP_{px:.1f}_{py:.1f}", (px, py, 0.0), (px, py, pz), 0.11, 0.10, mat_wood, c_prp, 8)
    add_cyl("RightShedBeamF", (6.8, 5.1, 2.65), (6.8, 10.3, 2.65), 0.10, 0.10, mat_wood, c_prp, 8)
    add_cyl("RightShedBeamB", (9.8, 5.1, 3.35), (9.8, 10.3, 3.35), 0.10, 0.10, mat_wood, c_prp, 8)
    for ir in range(8):
        ry = 5.2 + 5.0 * ir / 7.0
        add_cyl(f"RightShedRaf_{ir}", (6.1, ry, 2.52), (10.3, ry, 3.52), 0.05, 0.05, mat_wood, c_prp, 6)
    bm_rs = bmesh.new()
    bmesh.ops.create_cube(bm_rs, size=1.0)
    bmesh.ops.scale(bm_rs, vec=(4.4, 5.6, 0.24), verts=bm_rs.verts)
    mrs = bpy.data.meshes.new("RightShedThatch")
    bm_rs.to_mesh(mrs)
    bm_rs.free()
    ors = bpy.data.objects.new("RightShedThatch", mrs)
    ors.location = (8.2, 7.7, 3.16)
    ors.rotation_euler = (0.0, math.radians(-13.5), 0.0)
    ors.data.materials.append(mat_rope)
    apply_weathering(ors, strength=0.05, subdiv=2, tex_name="Z08_RSDisp", scale=0.35)
    c_prp.objects.link(ors)

    # 4 座 100% 稳定可见的绿锈青铜鼎（平台、前景石墩、右桌、中窑旁！）
    for dname, dloc, dsc in [
        ("Z08_Ding_Terrace", (0.25, 3.45, 0.72), 0.85),
        ("Z08_Ding_FGRight", (5.05, 1.55, 0.28), 0.92),
        ("Z08_Ding_Table",   (6.05, 3.05, 0.86), 0.82),
        ("Z08_Ding_MidKiln", (4.55, 11.2, 0.0),  0.76),
    ]:
        build_hero_bronze_ding(dname, dloc, dsc, mat_bronze, c_prp)
    # 前景右青铜鼎下的方形青石座墩
    bm_pl = bmesh.new()
    bmesh.ops.create_cube(bm_pl, size=1.0)
    bmesh.ops.scale(bm_pl, vec=(0.78, 0.78, 0.30), verts=bm_pl.verts)
    mpl = bpy.data.meshes.new("FG_DingPlinth")
    bm_pl.to_mesh(mpl)
    bm_pl.free()
    opl = bpy.data.objects.new("FG_DingPlinth", mpl)
    opl.location = (5.15, 1.65, 0.14)
    opl.data.materials.append(mat_stone)
    c_prp.objects.link(opl)

    # 前景右下点睛静物：厚重青石泥浆槽 + 巨型合瓦形编钟陶范近景特写！
    tx, ty = 5.15, -0.35
    for p_loc, p_sc in [
        ((0, 0, 0.10), (1.10, 0.92, 0.18)),
        ((-0.48, 0, 0.28), (0.16, 0.92, 0.38)),
        ((0.48, 0, 0.28), (0.16, 0.92, 0.38)),
        ((0, -0.40, 0.28), (1.10, 0.16, 0.38)),
        ((0, 0.40, 0.28), (1.10, 0.16, 0.38)),
    ]:
        bm_t = bmesh.new()
        bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=p_sc, verts=bm_t.verts)
        mt = bpy.data.meshes.new("FG_SlurryTroughPart")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new("FG_SlurryTroughPart", mt)
        ot.location = (tx + p_loc[0], ty + p_loc[1], p_loc[2])
        ot.data.materials.append(mat_stone)
        apply_weathering(ot, strength=0.025, subdiv=1, tex_name="Z08_TroughDisp", scale=0.35)
        c_prp.objects.link(ot)
    bm_sl = bmesh.new()
    bmesh.ops.create_grid(bm_sl, x_segments=4, y_segments=4, size=0.40)
    msl = bpy.data.meshes.new("FG_SlurryWater")
    bm_sl.to_mesh(msl)
    bm_sl.free()
    osl = bpy.data.objects.new("FG_SlurryWater", msl)
    osl.location = (tx, ty, 0.36)
    osl.data.materials.append(mat_slurry)
    c_prp.objects.link(osl)

    # 巨型编钟陶范近景特写（就在石泥槽右侧！）
    bm_hb = bmesh.new()
    bmesh.ops.create_cone(bm_hb, cap_ends=True, cap_tris=False, segments=22, radius1=0.34, radius2=0.26, depth=0.78)
    for v in bm_hb.verts:
        v.co.y *= 0.72
    mhb = bpy.data.meshes.new("FG_HeroBellMold")
    bm_hb.to_mesh(mhb)
    bm_hb.free()
    ohb = bpy.data.objects.new("FG_HeroBellMold", mhb)
    ohb.location = (6.15, -0.55, 0.38)
    ohb.rotation_euler = (0, 0, math.radians(-28))
    for p in ohb.data.polygons:
        p.use_smooth = True
    ohb.data.materials.append(mat_mold)
    c_prp.objects.link(ohb)

    # 4. 崖顶自然荒草灌木
    scatter_cliff_top_shrubs(c_nat, rng)

    # 5. 20.5mm 宽广斜透视沿崖机位（完整纳入 1 号大洞双木柱+四连拱洞+石泥槽+青铜鼎+巨型编钟范！）
    cam_d = bpy.data.cameras.new("Z08_HeroCam")
    cam_d.lens = 20.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 220.0
    cam_o = bpy.data.objects.new("Z08_HeroCam", cam_d)
    cam_o.location = (6.35, -5.55, 2.38)
    direction = Vector((0.35, 5.85, 2.35)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z08_依崖陶范阴干土窖群.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z08_依崖陶范阴干土窖群.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z08 v1 Photoreal Cliffside Mold Drying Caves rendered: {out_jpg}")


if __name__ == "__main__":
    build_z08_scene()
