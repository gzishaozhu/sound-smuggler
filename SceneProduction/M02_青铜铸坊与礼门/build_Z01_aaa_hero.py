# -*- coding: utf-8 -*-
"""
Z01 南郭水关与夯土双阙 · v14 宏大史诗尺度 + 全元素 1:1 完整复刻版
针对「场景偏小 + 缺少元素」的彻底重构：
1. 【史诗级宏大尺度升级】：
   - 水关桥跨度拓宽至 26m（双阙中心距 ±16.2m，全高飙升至 22.2m：5.6m 巨石乱砌外扩高基 + 10.4m 雄伟收分夯土塔 + 6.2m 望亭草顶），
     人物严格锁定 1.68m 真实身高，建筑与人物形成 13:1 震撼史诗尺度比！
   - 彻底打通桥后开阔内河湖湾（Y: +10..+68m）与左后三层递进雾山（Y=62 / 115 / 180m），纵深扩大一倍以上！
   - 远景王城悬崖推远抬高至 Y=72..145m、崖高 24m，顶部绵延 125m 宏伟王城城垣 + 4 座马面墩台 + 4 座古灰瓦望楼（含最右侧边缘第 4 座望楼！）
     + 超宏大重檐明堂大殿 + 6 面飘展周代长旌旗 + 城后第 3 道黑烟！
2. 【补齐全部遗漏元素】：
   - 左前景：层叠苔石崖坎 + 探入画面左缘的苍老垂枝大树框景 + 岸边茂密高芦苇草丛 + 石阶/绿锈青铜大鼎/8杆长戈武器架/木桶/茅草卫棚/2名守卫。
   - 右前景：缩小旧麻布棚并紧贴右外墙边缘（彻底不再遮挡画面！），完整露出通向右下底缘的宽大青苔石阶 + 左侧突出苔石巨岩坎 + 底中芦苇丛 +
     残缺石矮墙 + 2 尊火盆 + 1 尊超大双耳绿锈青铜鼎（带袅袅白烟）+ 持戈大甲士 + 靠墙斜立木杆 + 陶罐/木桶/竹筐/木案与2名工匠。
   - 左中铸铜大院：独立围墙大院 + 双宽腹土坯冶铜竖窑（炽热炉口）+ 3 座茅草铸坊连棚 + 木栅栏 + 院内飘散白色铸铜蒸汽 + 5 名工匠 + 双道长程浓黑翻滚烟柱！
   - 河道与氛围：宽阔翻涌的拱前白浪回水区 + 贴水飘浮的一缕银白柔雾 + 桥后开阔内河湖湾与河岸孤树。
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

BASE_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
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


# ==============================================================================
# 精细风化位移修饰器
# ==============================================================================
_DISP_FINE = None
_DISP_CRAG = None

def get_fine_tex():
    global _DISP_FINE
    if _DISP_FINE is None:
        t = bpy.data.textures.new("M02_FineErodeV14", type='CLOUDS')
        t.noise_scale = 0.42
        t.noise_depth = 5
        _DISP_FINE = t
    return _DISP_FINE

def get_crag_tex():
    global _DISP_CRAG
    if _DISP_CRAG is None:
        t = bpy.data.textures.new("M02_CliffCragV14", type='VORONOI')
        t.noise_scale = 3.2
        _DISP_CRAG = t
    return _DISP_CRAG

def apply_weathering(obj, strength=0.04, subdiv=2, crag=False):
    if not obj or obj.type != 'MESH':
        return
    sub = obj.modifiers.new("SubdivW", 'SUBSURF')
    sub.subdivision_type = 'SIMPLE'
    sub.levels = subdiv
    sub.render_levels = subdiv
    disp = obj.modifiers.new("DisplaceW", 'DISPLACE')
    disp.texture = get_crag_tex() if crag else get_fine_tex()
    disp.texture_coords = 'GLOBAL'
    disp.strength = strength
    disp.mid_level = 0.5


# ==============================================================================
# 电影级阴天通透天光、安全火光、多层次 Mist Pass + Fog Glow 合成器
# ==============================================================================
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
    col.objects.link(lo)
    return lo


def setup_cinema_lighting_and_comp(scene):
    world = scene.world or bpy.data.worlds.new("M02_HDRI_World_V14")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.24

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(242.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = -0.02
        bc.inputs["Contrast"].default_value = 0.18
        nt.links.new(env.outputs["Color"], bc.inputs["Color"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.34
        hsv.inputs["Value"].default_value = 0.88
        nt.links.new(bc.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.18
        tint.inputs[7].default_value = (0.53, 0.58, 0.58, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.53, 0.58, 0.58, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 阴天柔和侧主光
    sd = bpy.data.lights.new("M02_Sun_Overcast_V14", type='SUN')
    sd.energy = 1.38
    sd.color = (0.89, 0.93, 0.95)
    sd.angle = math.radians(32.0)
    so = bpy.data.objects.new("M02_Sun_Overcast_V14", sd)
    so.rotation_euler = (math.radians(48), math.radians(-22), math.radians(30))
    scene.collection.objects.link(so)

    # 水面冷蓝天光漫反射补光（提亮拱底水闸木板与暗石缝）
    ad = bpy.data.lights.new("M02_SkyBounce_Sluice", type='AREA')
    ad.energy = 480.0
    ad.color = (0.76, 0.84, 0.85)
    ad.shape = 'RECTANGLE'
    ad.size = 26.0
    ad.size_y = 5.5
    ao_l = bpy.data.objects.new("M02_SkyBounce_Sluice", ad)
    ao_l.location = (2.0, -13.0, 3.8)
    ao_l.rotation_euler = (math.radians(80), 0.0, math.radians(-12))
    ao_l.visible_camera = False
    ao_l.visible_glossy = False
    scene.collection.objects.link(ao_l)

    # 匹配史诗纵深的 Mist Pass（前中景清澈锐利，内河、王城峭壁与三重远山层层入雾！）
    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 42.0
    world.mist_settings.depth = 195.0
    world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_CinemaCompV14", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")

    m_mul = ng.nodes.new("ShaderNodeMath"); m_mul.operation = 'MULTIPLY'; m_mul.inputs[1].default_value = 0.72
    ng.links.new(rl.outputs["Mist"], m_mul.inputs[0])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs[7].default_value = (0.58, 0.63, 0.62, 1.0)
    ng.links.new(m_mul.outputs["Value"], mix.inputs["Factor"])
    ng.links.new(rl.outputs["Image"], mix.inputs[6])

    final_out = mix.outputs[2]
    try:
        glare = ng.nodes.new("CompositorNodeGlare")
        if "Type" in glare.inputs:
            glare.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in glare.inputs:
            glare.inputs["Threshold"].default_value = 1.65
        if "Strength" in glare.inputs:
            glare.inputs["Strength"].default_value = 0.28
        if "Size" in glare.inputs:
            glare.inputs["Size"].default_value = 0.65
        ng.links.new(mix.outputs[2], glare.inputs["Image"])
        final_out = glare.outputs["Image"]
    except Exception as e:
        print(f"[INFO] Glare skipped: {e}")

    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    gout = ng.nodes.new("NodeGroupOutput")
    ng.links.new(final_out, gout.inputs["Image"])

    scene.view_settings.exposure = 0.04


# ==============================================================================
# v14 顶级实拍 2K PBR 着色器矩阵
# ==============================================================================
def make_v14_rammed_earth():
    m = bpy.data.materials.new("M02_V14_RammedEarth")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    tc = nt.nodes.new("ShaderNodeTexCoord")

    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (0.42, 0.42, 0.42)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.70, 0.70, 0.70)
    mp3 = nt.nodes.new("ShaderNodeMapping"); mp3.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    for mp in (mp1, mp2, mp3): nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    d1 = os.path.join(lib.TEX_AAA, "clay_plaster")
    d2 = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    d3 = os.path.join(lib.TEX_AAA, "plastered_wall_02")
    a1 = nt.nodes.new("ShaderNodeTexImage"); a1.image = lib.load_img(os.path.join(d1, "Diffuse.jpg"), 'sRGB')
    n1 = nt.nodes.new("ShaderNodeTexImage"); n1.image = lib.load_img(os.path.join(d1, "nor_gl.jpg"), 'Non-Color')
    r1 = nt.nodes.new("ShaderNodeTexImage"); r1.image = lib.load_img(os.path.join(d1, "Rough.jpg"), 'Non-Color')
    a2 = nt.nodes.new("ShaderNodeTexImage"); a2.image = lib.load_img(os.path.join(d2, "Diffuse.jpg"), 'sRGB')
    n2 = nt.nodes.new("ShaderNodeTexImage"); n2.image = lib.load_img(os.path.join(d2, "nor_gl.jpg"), 'Non-Color')
    a3 = nt.nodes.new("ShaderNodeTexImage"); a3.image = lib.load_img(os.path.join(d3, "Diffuse.jpg"), 'sRGB')
    for im in (a1, n1, r1): nt.links.new(mp1.outputs["Vector"], im.inputs["Vector"])
    for im in (a2, n2):     nt.links.new(mp2.outputs["Vector"], im.inputs["Vector"])
    nt.links.new(mp3.outputs["Vector"], a3.inputs["Vector"])

    ns_p = nt.nodes.new("ShaderNodeTexNoise"); ns_p.inputs["Scale"].default_value = 0.24; ns_p.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns_p.inputs["Vector"])
    mix12 = nt.nodes.new("ShaderNodeMix"); mix12.data_type = 'RGBA'
    nt.links.new(ns_p.outputs["Fac"], mix12.inputs["Factor"])
    nt.links.new(a1.outputs["Color"], mix12.inputs[6]); nt.links.new(a2.outputs["Color"], mix12.inputs[7])
    mix123 = nt.nodes.new("ShaderNodeMix"); mix123.data_type = 'RGBA'; mix123.inputs["Factor"].default_value = 0.35
    nt.links.new(mix12.outputs[2], mix123.inputs[6]); nt.links.new(a3.outputs["Color"], mix123.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.56
    hsv.inputs["Value"].default_value = 0.84
    nt.links.new(mix123.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.78
    tint.inputs[7].default_value = (0.82, 0.70, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 细平水平版筑夹板压层暗缝
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = 'BANDS'; wave.bands_direction = 'Z'; wave.wave_profile = 'SAW'
    wave.inputs["Scale"].default_value = 0.38; wave.inputs["Distortion"].default_value = 0.38; wave.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    cr_seam = nt.nodes.new("ShaderNodeValToRGB")
    cr_seam.color_ramp.elements[0].position = 0.00; cr_seam.color_ramp.elements[0].color = (0.54, 0.49, 0.42, 1.0)
    cr_seam.color_ramp.elements[1].position = 0.14; cr_seam.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wave.outputs["Fac"], cr_seam.inputs["Fac"])
    mix_s = nt.nodes.new("ShaderNodeMix"); mix_s.data_type = 'RGBA'; mix_s.blend_type = 'MULTIPLY'; mix_s.inputs["Factor"].default_value = 0.62
    nt.links.new(tint.outputs[2], mix_s.inputs[6]); nt.links.new(cr_seam.outputs["Color"], mix_s.inputs[7])

    # 垂直雨水纵痕
    mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (0.48, 0.48, 0.05)
    nt.links.new(tc.outputs["Object"], mp_r.inputs["Vector"])
    ns_r = nt.nodes.new("ShaderNodeTexNoise"); ns_r.inputs["Scale"].default_value = 2.6; ns_r.inputs["Detail"].default_value = 10.0; ns_r.inputs["Roughness"].default_value = 0.76
    nt.links.new(mp_r.outputs["Vector"], ns_r.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.36; cr_r.color_ramp.elements[0].color = (0.44, 0.41, 0.35, 1.0)
    cr_r.color_ramp.elements[1].position = 0.66; cr_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_r.outputs["Fac"], cr_r.inputs["Fac"])
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'RGBA'; mix_r.blend_type = 'MULTIPLY'; mix_r.inputs["Factor"].default_value = 0.76
    nt.links.new(mix_s.outputs[2], mix_r.inputs[6]); nt.links.new(cr_r.outputs["Color"], mix_r.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.8
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_r.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    r_add = nt.nodes.new("ShaderNodeMath"); r_add.operation = 'ADD'; r_add.use_clamp = True; r_add.inputs[1].default_value = 0.30
    nt.links.new(r1.outputs["Color"], r_add.inputs[0]); nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])

    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = 'RGBA'; mix_n.inputs["Factor"].default_value = 0.48
    nt.links.new(n1.outputs["Color"], mix_n.inputs[6]); nt.links.new(n2.outputs["Color"], mix_n.inputs[7])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.25
    nt.links.new(mix_n.outputs[2], nm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(cr_seam.outputs["Color"], bp.inputs["Height"]); nt.links.new(nm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_v14_wet_mossy_stone():
    m = bpy.data.materials.new("M02_V14_WetMossyStone")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.44
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (0.52, 0.52, 0.52)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.44, 0.44, 0.44)
    nt.links.new(tc.outputs["UV"], mp1.inputs["Vector"]); nt.links.new(tc.outputs["UV"], mp2.inputs["Vector"])

    d1 = os.path.join(lib.TEX_AAA, "mossy_stone_wall")
    d2 = os.path.join(lib.TEX_AAA, "medieval_blocks_05")
    a1 = nt.nodes.new("ShaderNodeTexImage"); a1.image = lib.load_img(os.path.join(d1, "Diffuse.jpg"), 'sRGB')
    r1 = nt.nodes.new("ShaderNodeTexImage"); r1.image = lib.load_img(os.path.join(d1, "Rough.jpg"), 'Non-Color')
    n1 = nt.nodes.new("ShaderNodeTexImage"); n1.image = lib.load_img(os.path.join(d1, "nor_gl.jpg"), 'Non-Color')
    a2 = nt.nodes.new("ShaderNodeTexImage"); a2.image = lib.load_img(os.path.join(d2, "Diffuse.jpg"), 'sRGB')
    n2 = nt.nodes.new("ShaderNodeTexImage"); n2.image = lib.load_img(os.path.join(d2, "nor_gl.jpg"), 'Non-Color')
    for im in (a1, r1, n1): nt.links.new(mp1.outputs["Vector"], im.inputs["Vector"])
    for im in (a2, n2):     nt.links.new(mp2.outputs["Vector"], im.inputs["Vector"])

    mix_a = nt.nodes.new("ShaderNodeMix"); mix_a.data_type = 'RGBA'; mix_a.inputs["Factor"].default_value = 0.48
    nt.links.new(a1.outputs["Color"], mix_a.inputs[6]); nt.links.new(a2.outputs["Color"], mix_a.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.48; hsv.inputs["Value"].default_value = 0.62
    nt.links.new(mix_a.outputs[2], hsv.inputs["Color"])

    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    ns_m = nt.nodes.new("ShaderNodeTexNoise"); ns_m.inputs["Scale"].default_value = 1.4; ns_m.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = 'MULTIPLY'
    nt.links.new(sep_n.outputs["Z"], mul_m.inputs[0]); nt.links.new(ns_m.outputs["Fac"], mul_m.inputs[1])
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.22; cr_m.color_ramp.elements[0].color = (0,0,0,1)
    cr_m.color_ramp.elements[1].position = 0.48; cr_m.color_ramp.elements[1].color = (0.90,0.90,0.90,1)
    nt.links.new(mul_m.outputs["Value"], cr_m.inputs["Fac"])
    mix_top = nt.nodes.new("ShaderNodeMix"); mix_top.data_type = 'RGBA'
    mix_top.inputs[7].default_value = (0.12, 0.19, 0.075, 1.0)
    nt.links.new(cr_m.outputs["Color"], mix_top.inputs["Factor"]); nt.links.new(hsv.outputs["Color"], mix_top.inputs[6])

    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    mr_wet = nt.nodes.new("ShaderNodeMapRange"); mr_wet.clamp = True
    mr_wet.inputs["From Min"].default_value = 0.0; mr_wet.inputs["From Max"].default_value = 1.55
    mr_wet.inputs["To Min"].default_value = 0.72; mr_wet.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_p.outputs["Z"], mr_wet.inputs["Value"])
    mix_wet = nt.nodes.new("ShaderNodeMix"); mix_wet.data_type = 'RGBA'; mix_wet.blend_type = 'MULTIPLY'
    mix_wet.inputs[7].default_value = (0.28, 0.36, 0.25, 1.0)
    nt.links.new(mr_wet.outputs["Result"], mix_wet.inputs["Factor"]); nt.links.new(mix_top.outputs[2], mix_wet.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_wet.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    r_wet = nt.nodes.new("ShaderNodeMix"); r_wet.data_type = 'FLOAT'; r_wet.inputs[3].default_value = 0.22
    nt.links.new(mr_wet.outputs["Result"], r_wet.inputs["Factor"]); nt.links.new(r1.outputs["Color"], r_wet.inputs[2])
    nt.links.new(r_wet.outputs[0], bsdf.inputs["Roughness"])

    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = 'RGBA'; mix_n.inputs["Factor"].default_value = 0.48
    nt.links.new(n1.outputs["Color"], mix_n.inputs[6]); nt.links.new(n2.outputs["Color"], mix_n.inputs[7])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.45
    nt.links.new(mix_n.outputs[2], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_v14_photoreal_river():
    m = bpy.data.materials.new("M02_V14_PhotorealRiver")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "FoamWeight"

    water_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    water_bsdf.inputs["Base Color"].default_value = (0.046, 0.066, 0.055, 1.0)
    water_bsdf.inputs["Roughness"].default_value = 0.055
    water_bsdf.inputs["IOR"].default_value = 1.333
    water_bsdf.inputs["Specular IOR Level"].default_value = 0.74
    water_bsdf.inputs["Coat Weight"].default_value = 0.86
    water_bsdf.inputs["Coat Roughness"].default_value = 0.035

    mp_w1 = nt.nodes.new("ShaderNodeMapping")
    mp_w1.inputs["Scale"].default_value = (0.78, 0.38, 1.0)
    mp_w1.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-16.0))
    nt.links.new(geom.outputs["Position"], mp_w1.inputs["Vector"])
    ns_w1 = nt.nodes.new("ShaderNodeTexNoise")
    ns_w1.inputs["Scale"].default_value = 1.25; ns_w1.inputs["Detail"].default_value = 9.0
    ns_w1.inputs["Roughness"].default_value = 0.56; ns_w1.inputs["Distortion"].default_value = 0.85
    nt.links.new(mp_w1.outputs["Vector"], ns_w1.inputs["Vector"])

    ns_w2 = nt.nodes.new("ShaderNodeTexNoise")
    ns_w2.inputs["Scale"].default_value = 4.0; ns_w2.inputs["Detail"].default_value = 7.0
    ns_w2.inputs["Roughness"].default_value = 0.62; ns_w2.inputs["Distortion"].default_value = 0.55
    nt.links.new(geom.outputs["Position"], ns_w2.inputs["Vector"])

    m_w2 = nt.nodes.new("ShaderNodeMath"); m_w2.operation = 'MULTIPLY'; m_w2.inputs[1].default_value = 0.42
    nt.links.new(ns_w2.outputs["Fac"], m_w2.inputs[0])
    add_w = nt.nodes.new("ShaderNodeMath"); add_w.operation = 'ADD'
    nt.links.new(ns_w1.outputs["Fac"], add_w.inputs[0]); nt.links.new(m_w2.outputs["Value"], add_w.inputs[1])

    bp_w = nt.nodes.new("ShaderNodeBump"); bp_w.inputs["Strength"].default_value = 0.26; bp_w.inputs["Distance"].default_value = 0.06
    nt.links.new(add_w.outputs["Value"], bp_w.inputs["Height"])
    nt.links.new(bp_w.outputs["Normal"], water_bsdf.inputs["Normal"])

    # 宽阔旋涡水花白浪（拱前大范围翻涌涡流泡沫 + 丝缕散开！）
    foam_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    foam_bsdf.inputs["Base Color"].default_value = (0.78, 0.83, 0.81, 1.0)
    foam_bsdf.inputs["Roughness"].default_value = 0.28
    foam_bsdf.inputs["Coat Weight"].default_value = 0.48
    nt.links.new(bp_w.outputs["Normal"], foam_bsdf.inputs["Normal"])

    mp_f = nt.nodes.new("ShaderNodeMapping"); mp_f.inputs["Scale"].default_value = (0.85, 0.62, 1.0)
    nt.links.new(geom.outputs["Position"], mp_f.inputs["Vector"])
    ns_swirl = nt.nodes.new("ShaderNodeTexNoise")
    ns_swirl.inputs["Scale"].default_value = 1.25; ns_swirl.inputs["Detail"].default_value = 14.0
    ns_swirl.inputs["Roughness"].default_value = 0.78; ns_swirl.inputs["Distortion"].default_value = 3.8
    nt.links.new(mp_f.outputs["Vector"], ns_swirl.inputs["Vector"])

    ns_fine = nt.nodes.new("ShaderNodeTexNoise")
    ns_fine.inputs["Scale"].default_value = 6.8; ns_fine.inputs["Detail"].default_value = 10.0
    ns_fine.inputs["Roughness"].default_value = 0.82; ns_fine.inputs["Distortion"].default_value = 1.8
    nt.links.new(geom.outputs["Position"], ns_fine.inputs["Vector"])

    sub_sw = nt.nodes.new("ShaderNodeMath"); sub_sw.operation = 'SUBTRACT'; sub_sw.inputs[1].default_value = 0.52
    nt.links.new(ns_swirl.outputs["Fac"], sub_sw.inputs[0])
    abs_sw = nt.nodes.new("ShaderNodeMath"); abs_sw.operation = 'ABSOLUTE'; nt.links.new(sub_sw.outputs["Value"], abs_sw.inputs[0])
    mr_rib = nt.nodes.new("ShaderNodeMapRange"); mr_rib.clamp = True
    mr_rib.inputs["From Min"].default_value = 0.0; mr_rib.inputs["From Max"].default_value = 0.18
    mr_rib.inputs["To Min"].default_value = 1.0; mr_rib.inputs["To Max"].default_value = 0.0
    nt.links.new(abs_sw.outputs["Value"], mr_rib.inputs["Value"])

    mul_fn = nt.nodes.new("ShaderNodeMath"); mul_fn.operation = 'MULTIPLY'
    nt.links.new(mr_rib.outputs["Result"], mul_fn.inputs[0]); nt.links.new(ns_fine.outputs["Fac"], mul_fn.inputs[1])

    pow_w = nt.nodes.new("ShaderNodeMath"); pow_w.operation = 'POWER'; pow_w.inputs[1].default_value = 2.4
    nt.links.new(attr.outputs["Fac"], pow_w.inputs[0])
    mul_core = nt.nodes.new("ShaderNodeMath"); mul_core.operation = 'MULTIPLY'
    nt.links.new(pow_w.outputs["Value"], mul_core.inputs[0]); nt.links.new(ns_fine.outputs["Fac"], mul_core.inputs[1])

    add_core = nt.nodes.new("ShaderNodeMath"); add_core.operation = 'ADD'
    nt.links.new(mul_fn.outputs["Value"], add_core.inputs[0]); nt.links.new(mul_core.outputs["Value"], add_core.inputs[1])

    mul_mask = nt.nodes.new("ShaderNodeMath"); mul_mask.operation = 'MULTIPLY'
    nt.links.new(attr.outputs["Fac"], mul_mask.inputs[0]); nt.links.new(add_core.outputs["Value"], mul_mask.inputs[1])

    cr_foam = nt.nodes.new("ShaderNodeValToRGB")
    cr_foam.color_ramp.elements[0].position = 0.12; cr_foam.color_ramp.elements[0].color = (0,0,0,1)
    cr_foam.color_ramp.elements[1].position = 0.44; cr_foam.color_ramp.elements[1].color = (0.90,0.90,0.90,1)
    nt.links.new(mul_mask.outputs["Value"], cr_foam.inputs["Fac"])

    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr_foam.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(water_bsdf.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(foam_bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def make_v14_waterfall_curtain():
    m = bpy.data.materials.new("M02_V14_SluiceCascade")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.84, 0.82, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6.5, 1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.2; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.32; cr.color_ramp.elements[0].color = (0,0,0,1)
    cr.color_ramp.elements[1].position = 0.70; cr.color_ramp.elements[1].color = (0.76,0.76,0.76,1)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr.outputs["Color"], mix_s.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_s.inputs[1]); nt.links.new(bsdf.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return m


def make_v14_wispy_flame():
    m = bpy.data.materials.new("M02_V14_WispyFlame")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 15.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    m_u = nt.nodes.new("ShaderNodeMath"); m_u.operation = 'MULTIPLY'; m_u.inputs[1].default_value = 2.0
    nt.links.new(sep.outputs["X"], m_u.inputs[0])
    s_u = nt.nodes.new("ShaderNodeMath"); s_u.operation = 'SUBTRACT'; s_u.inputs[1].default_value = 1.0
    nt.links.new(m_u.outputs["Value"], s_u.inputs[0])
    a_u = nt.nodes.new("ShaderNodeMath"); a_u.operation = 'ABSOLUTE'; nt.links.new(s_u.outputs["Value"], a_u.inputs[0])
    inv_u = nt.nodes.new("ShaderNodeMath"); inv_u.operation = 'SUBTRACT'; inv_u.inputs[0].default_value = 1.0
    nt.links.new(a_u.outputs["Value"], inv_u.inputs[1])
    inv_v = nt.nodes.new("ShaderNodeMath"); inv_v.operation = 'SUBTRACT'; inv_v.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Y"], inv_v.inputs[1])

    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 4.5; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Distortion"].default_value = 1.8
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    p1 = nt.nodes.new("ShaderNodeMath"); p1.operation = 'MULTIPLY'
    nt.links.new(inv_u.outputs["Value"], p1.inputs[0]); nt.links.new(inv_v.outputs["Value"], p1.inputs[1])
    p2 = nt.nodes.new("ShaderNodeMath"); p2.operation = 'MULTIPLY'
    nt.links.new(p1.outputs["Value"], p2.inputs[0]); nt.links.new(ns.outputs["Fac"], p2.inputs[1])

    cr_col = nt.nodes.new("ShaderNodeValToRGB")
    cr_col.color_ramp.elements[0].position = 0.08; cr_col.color_ramp.elements[0].color = (0.95, 0.14, 0.01, 1.0)
    e1 = cr_col.color_ramp.elements.new(0.28); e1.color = (1.0, 0.45, 0.04, 1.0)
    cr_col.color_ramp.elements[-1].position = 0.52; cr_col.color_ramp.elements[-1].color = (1.0, 0.88, 0.45, 1.0)
    nt.links.new(p2.outputs["Value"], cr_col.inputs["Fac"])
    nt.links.new(cr_col.outputs["Color"], em.inputs["Color"])

    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.07; cr_a.color_ramp.elements[0].color = (0,0,0,1)
    cr_a.color_ramp.elements[1].position = 0.26; cr_a.color_ramp.elements[1].color = (1,1,1,1)
    nt.links.new(p2.outputs["Value"], cr_a.inputs["Fac"])

    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr_a.outputs["Color"], mix_s.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_s.inputs[1]); nt.links.new(em.outputs["Emission"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return m


def make_v14_vol_smoke(name, col_rgb, dens=1.0, noise_scale=0.18, dark_soot=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*col_rgb, 1.0)
    vol.inputs["Anisotropy"].default_value = -0.22 if dark_soot else 0.16

    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = 'QUADRATIC_SPHERE'
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.68
    ns.inputs["Distortion"].default_value = 1.35
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.36; cr.color_ramp.elements[0].color = (0,0,0,1)
    cr.color_ramp.elements[1].position = 0.66; cr.color_ramp.elements[1].color = (1,1,1,1)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mul1 = nt.nodes.new("ShaderNodeMath"); mul1.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul1.inputs[0]); nt.links.new(cr.outputs["Color"], mul1.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = dens
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(mul2.outputs["Value"], vol.inputs["Density"])

    if dark_soot:
        abs_v = nt.nodes.new("ShaderNodeVolumeAbsorption")
        abs_v.inputs["Color"].default_value = (0.02, 0.024, 0.028, 1.0)
        nt.links.new(mul2.outputs["Value"], abs_v.inputs["Density"])
        add_v = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(vol.outputs["Volume"], add_v.inputs[0])
        nt.links.new(abs_v.outputs["Volume"], add_v.inputs[1])
        nt.links.new(add_v.outputs["Shader"], out.inputs["Volume"])
    else:
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_v14_woodland_terrain():
    m = bpy.data.materials.new("M02_V14_WoodlandTerrain")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.24
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
    nt.links.new(tc.outputs["UV"], mp1.inputs["Vector"])
    d1 = os.path.join(lib.TEX_AAA, "forest_floor")
    a1 = nt.nodes.new("ShaderNodeTexImage"); a1.image = lib.load_img(os.path.join(d1, "Diffuse.jpg"), 'sRGB')
    r1 = nt.nodes.new("ShaderNodeTexImage"); r1.image = lib.load_img(os.path.join(d1, "Rough.jpg"), 'Non-Color')
    n1 = nt.nodes.new("ShaderNodeTexImage"); n1.image = lib.load_img(os.path.join(d1, "nor_gl.jpg"), 'Non-Color')
    for im in (a1, r1, n1): nt.links.new(mp1.outputs["Vector"], im.inputs["Vector"])

    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    mr_hill = nt.nodes.new("ShaderNodeMapRange"); mr_hill.clamp = True
    mr_hill.inputs["From Min"].default_value = 1.6; mr_hill.inputs["From Max"].default_value = 8.5
    mr_hill.inputs["To Min"].default_value = 0.30; mr_hill.inputs["To Max"].default_value = 0.86
    nt.links.new(sep_p.outputs["Z"], mr_hill.inputs["Value"])
    ns_g = nt.nodes.new("ShaderNodeTexNoise"); ns_g.inputs["Scale"].default_value = 0.16; ns_g.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns_g.inputs["Vector"])
    mix_g = nt.nodes.new("ShaderNodeMix"); mix_g.data_type = 'RGBA'
    mix_g.inputs[6].default_value = (0.10, 0.15, 0.075, 1.0)
    mix_g.inputs[7].default_value = (0.06, 0.10, 0.06, 1.0)
    nt.links.new(ns_g.outputs["Fac"], mix_g.inputs["Factor"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.65; hsv.inputs["Value"].default_value = 0.48
    nt.links.new(a1.outputs["Color"], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    nt.links.new(mr_hill.outputs["Result"], mix_c.inputs["Factor"])
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6]); nt.links.new(mix_g.outputs[2], mix_c.inputs[7])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])

    r_add = nt.nodes.new("ShaderNodeMath"); r_add.operation = 'ADD'; r_add.use_clamp = True; r_add.inputs[1].default_value = 0.18
    nt.links.new(r1.outputs["Color"], r_add.inputs[0]); nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.15
    nt.links.new(n1.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_v14_cliff_rock():
    m = bpy.data.materials.new("M02_V14_CliffRock")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.30
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.30, 0.30, 0.30)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    d1 = os.path.join(lib.TEX_AAA, "rock_face_03")
    d2 = os.path.join(lib.TEX_AAA, "rock_wall_08")
    a1 = nt.nodes.new("ShaderNodeTexImage"); a1.image = lib.load_img(os.path.join(d1, "Diffuse.jpg"), 'sRGB')
    r1 = nt.nodes.new("ShaderNodeTexImage"); r1.image = lib.load_img(os.path.join(d1, "Rough.jpg"), 'Non-Color')
    n1 = nt.nodes.new("ShaderNodeTexImage"); n1.image = lib.load_img(os.path.join(d1, "nor_gl.jpg"), 'Non-Color')
    a2 = nt.nodes.new("ShaderNodeTexImage"); a2.image = lib.load_img(os.path.join(d2, "Diffuse.jpg"), 'sRGB')
    n2 = nt.nodes.new("ShaderNodeTexImage"); n2.image = lib.load_img(os.path.join(d2, "nor_gl.jpg"), 'Non-Color')
    for im in (a1, r1, n1, a2, n2): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    mix_a = nt.nodes.new("ShaderNodeMix"); mix_a.data_type = 'RGBA'; mix_a.inputs["Factor"].default_value = 0.45
    nt.links.new(a1.outputs["Color"], mix_a.inputs[6]); nt.links.new(a2.outputs["Color"], mix_a.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.20; hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix_a.outputs[2], hsv.inputs["Color"])

    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    ns_m = nt.nodes.new("ShaderNodeTexNoise"); ns_m.inputs["Scale"].default_value = 0.65; ns_m.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = 'MULTIPLY'
    nt.links.new(sep_n.outputs["Z"], mul_m.inputs[0]); nt.links.new(ns_m.outputs["Fac"], mul_m.inputs[1])
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.36; cr_m.color_ramp.elements[0].color = (0,0,0,1)
    cr_m.color_ramp.elements[1].position = 0.58; cr_m.color_ramp.elements[1].color = (0.72,0.72,0.72,1)
    nt.links.new(mul_m.outputs["Value"], cr_m.inputs["Fac"])
    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.08, 0.13, 0.06, 1.0)
    nt.links.new(cr_m.outputs["Color"], mix_m.inputs["Factor"]); nt.links.new(hsv.outputs["Color"], mix_m.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 5.5
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_m.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    nt.links.new(r1.outputs["Color"], bsdf.inputs["Roughness"])
    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = 'RGBA'; mix_n.inputs["Factor"].default_value = 0.45
    nt.links.new(n1.outputs["Color"], mix_n.inputs[6]); nt.links.new(n2.outputs["Color"], mix_n.inputs[7])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.85
    nt.links.new(mix_n.outputs[2], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_simple_mat(name, rgba, rough=0.82, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgba
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


# ==============================================================================
# CC0 3D 扫描资产加载
# ==============================================================================
def load_gltf_template(asset_name, col_hidden, filter_fn=None, override_mat=None, center_single=False):
    adir = os.path.join(CC0_DIR, asset_name)
    if not os.path.isdir(adir): return [], 1.0
    gltfs = [f for f in os.listdir(adir) if f.lower().endswith('.gltf')]
    if not gltfs: return [], 1.0
    before = set(bpy.data.objects)
    try:
        bpy.ops.import_scene.gltf(filepath=os.path.join(adir, gltfs[0]))
    except Exception as e:
        print(f"[WARN] Failed gltf {asset_name}: {e}")
        return [], 1.0
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    if filter_fn is not None:
        filtered = [o for o in meshes if filter_fn(o)]
        if filtered: meshes = filtered
    bpy.context.view_layer.update()
    if center_single and meshes:
        meshes = meshes[:3]
        for o in meshes:
            o.location = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()
    max_dim = max([0.01] + [max(o.dimensions.x, o.dimensions.y, o.dimensions.z) for o in meshes])
    for o in new_objs:
        if override_mat is not None and o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(override_mat)
        for c in list(o.users_collection): c.objects.unlink(o)
        col_hidden.objects.link(o)
    print(f"[CC0] Loaded {asset_name}: {len(meshes)} meshes, native_max={max_dim:.2f}m")
    return meshes, max_dim


def place_cc0(template_pair, name, loc, target_size=1.0, rot_z=0.0, rot_xy=(0.0, 0.0), scale_xyz=(1.0, 1.0, 1.0), col=None):
    templates, max_dim = template_pair
    if not templates: return None
    s = target_size / max(0.05, max_dim)
    parent = bpy.data.objects.new(name, None)
    parent.location = loc
    parent.rotation_euler = (rot_xy[0], rot_xy[1], rot_z)
    parent.scale = (s * scale_xyz[0], s * scale_xyz[1], s * scale_xyz[2])
    col.objects.link(parent)
    for idx, tmpl in enumerate(templates):
        inst = bpy.data.objects.new(f"{name}_m{idx}", tmpl.data)
        inst.matrix_local = tmpl.matrix_world.copy()
        inst.parent = parent
        col.objects.link(inst)
    return parent


# ==============================================================================
# 宏大尺度河谷地形（打通桥后开阔内河湖湾 + 远景三层递进雾山！）
# ==============================================================================
def river_center_x(y):
    if y < 0.0:
        return y * 0.24
    # 桥后向东略微舒展形成开阔内河湖湾！
    return min(18.0, y * 0.25)

def river_half_width(y):
    if abs(y) < 6.0:
        return 12.8
    if y <= -6.0:
        return 12.8 + min(6.5, (-6.0 - y) * 0.16)
    # 桥后开阔为内河湖湾（Y=10..62 宽达 16~20m，在雾气中波光粼粼！）
    return 12.8 + min(7.5, (y - 6.0) * 0.14)

def valley_z(x, y):
    cx = river_center_x(y)
    hw = river_half_width(y)
    d = abs(x - cx)
    if d < hw:
        z = -2.1 + ((d / hw) ** 2.3) * 2.05
    else:
        out = d - hw
        z = -0.05 + (1.0 - math.exp(-out / 4.2)) * 2.85
        # 左后三重递进远山（第一重起于 Y=52，保留宽阔平展的铸坊大院与开阔河谷！）
        if x < 18.0 and y > 52.0:
            z += min(1.0, (18.0 - x) / 55.0) * min(1.0, (y - 52.0) / 48.0) * 26.0
        # 第二重与第三重远方连绵雾山脊（Y > 98m）
        if y > 96.0 and x < 35.0:
            z += min(1.0, (y - 96.0) / 58.0) * (24.0 + 7.5 * math.sin(x * 0.055) + 4.0 * math.cos(y * 0.04))
    z += (math.sin(x * 0.14) * math.cos(y * 0.12) * 0.45 + math.sin(x * 0.35 + y * 0.28) * 0.16) * (0.20 if d < hw else 1.0)
    return z


def add_sculpted_valley(mats, col):
    bm = bmesh.new(); nx, ny = 108, 104; grid = []
    for iy in range(ny + 1):
        row = []; y = -52.0 + (iy / ny) * 260.0
        for ix in range(nx + 1):
            x = -145.0 + (ix / nx) * 310.0
            row.append(bm.verts.new((x, y, valley_z(x, y))))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize("Valley_EpicTerrain", bm, (0, 0, 0), mats["woodland"], col, uv=0.18, smooth=True)


def add_solid_royal_cliff_massif(mats, col):
    """宏伟连绵青灰峭壁山脉（Y: 64..150m, X: -22..+145m, 崖高 22.5m），稳托 125m 宏大王城城垣！"""
    bm = bmesh.new(); nx, ny = 72, 36; grid = []
    for iy in range(ny + 1):
        v = iy / ny; y = 62.0 + v * 92.0; row = []
        for ix in range(nx + 1):
            u = ix / nx; x = -22.0 + u * 168.0
            ramp_x = max(0.0, min(1.0, (x + 22.0) / 18.0))
            ramp_y = max(0.0, min(1.0, (y - 62.0) / 16.0))
            h = -2.0 + (ramp_x ** 0.65) * (ramp_y ** 0.56) * 24.8
            crag = (math.sin(x * 0.18) * math.cos(y * 0.24) * 2.1 +
                    math.sin(x * 0.52 + y * 0.44) * 0.85 +
                    math.cos(x * 1.1 - y * 0.8) * 0.30)
            flat_mask = 1.0 - max(0.0, min(1.0, (y - 76.0) / 6.0)) * max(0.0, min(1.0, (x + 8.0) / 8.0))
            z = h + crag * (0.20 + 0.80 * flat_mask)
            if y >= 77.0 and x >= -10.0:
                z = max(z, 22.2)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj = lib.finalize("Royal_EpicCliffMassif", bm, (0, 0, 0), mats["cliff_rock"], col, uv=0.14, smooth=False)
    apply_weathering(obj, strength=2.2, subdiv=1, crag=True)
    return obj


def add_photoreal_river_mesh(mats, col):
    """宽阔一体化写实急流溪河 + 拱前宽阔白浪涡流池 + 双侧跌水帘"""
    bm = bmesh.new(); nx, ny = 120, 130; grid = []; weights = []
    for iy in range(ny + 1):
        y = -52.0 + (iy / ny) * 140.0
        row = []; wrow = []
        for ix in range(nx + 1):
            x = -46.0 + (ix / nx) * 98.0
            w_tot = 0.0
            # 三孔宽闸冲出宽阔奔涌白浪（左闸 -8.6 / 中拱 0.0 / 右闸 +8.6）
            for gx0, spread, reach, strength in ((-8.6, 2.5, 6.8, 0.96), (0.0, 4.2, 16.5, 1.12), (8.6, 2.5, 7.2, 0.98)):
                if -reach < y < 1.0:
                    t_y = max(0.0, -y / reach)
                    flow_x = gx0 + river_center_x(min(0.0, y)) * 0.82
                    lat = abs(x - flow_x) / (spread * (0.82 + 0.95 * t_y))
                    w = math.exp(-lat * lat * 1.45) * ((1.0 - t_y) ** 1.12) * strength
                    if y > 0.0:
                        w *= max(0.0, 1.0 - y / 1.0)
                    w_tot = max(w_tot, w)
            w_tot = min(1.0, w_tot)
            surge = w_tot * (0.20 * math.exp(-max(0.0, -y) * 0.30) + 0.055 * math.sin(x * 2.1 + y * 2.8))
            ripple = math.sin(x * 0.95 + y * 0.65) * 0.022 + math.cos(x * 2.0 - y * 1.3) * 0.015
            row.append(bm.verts.new((x, y, surge + ripple)))
            wrow.append(w_tot)
        grid.append(row); weights.append(wrow)

    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new("Creek_PhotorealRiver")
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons: p.use_smooth = True
    ca = mesh.color_attributes.new(name="FoamWeight", type='BYTE_COLOR', domain='POINT')
    idx = 0
    for iy in range(ny + 1):
        for ix in range(nx + 1):
            w = weights[iy][ix]
            ca.data[idx].color = (w, w, w, 1.0)
            idx += 1
    obj = bpy.data.objects.new("Creek_PhotorealRiver", mesh)
    obj.data.materials.append(mats["river"])
    col.objects.link(obj)

    for gx_c in (-8.6, 8.6):
        bm_c = bmesh.new(); uv_l = bm_c.loops.layers.uv.verify()
        v0 = bm_c.verts.new((gx_c - 2.75, -0.4, 0.72)); v1 = bm_c.verts.new((gx_c + 2.75, -0.4, 0.72))
        v2 = bm_c.verts.new((gx_c + 2.90, -1.6, 0.02)); v3 = bm_c.verts.new((gx_c - 2.90, -1.6, 0.02))
        f = bm_c.faces.new((v0, v1, v2, v3))
        for lp, uvp in zip(f.loops, [(0, 1), (1, 1), (1, 0), (0, 0)]): lp[uv_l].uv = uvp
        m_c = bpy.data.meshes.new(f"SluiceCascade_{gx_c:.1f}")
        bm_c.to_mesh(m_c); bm_c.free()
        o_c = bpy.data.objects.new(f"SluiceCascade_{gx_c:.1f}", m_c)
        o_c.data.materials.append(mats["cascade"])
        col.objects.link(o_c)


# ==============================================================================
# 建筑构件与前景微细节生成器
# ==============================================================================
def add_wispy_fire_cluster(name, x, y, z, scale, mats, col):
    bm = bmesh.new(); uv_l = bm.loops.layers.uv.verify()
    for i in range(4):
        ang = i * math.pi / 4.0 + 0.15
        w = 0.34 * scale; h = 0.74 * scale
        dx, dy = math.cos(ang) * w, math.sin(ang) * w
        v0 = bm.verts.new((x - dx, y - dy, z)); v1 = bm.verts.new((x + dx, y + dy, z))
        v2 = bm.verts.new((x + dx * 0.85, y + dy * 0.85, z + h)); v3 = bm.verts.new((x - dx * 0.85, y - dy * 0.85, z + h))
        f = bm.faces.new((v0, v1, v2, v3))
        for lp, uvp in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): lp[uv_l].uv = uvp
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mats["wispy_flame"])
    obj.visible_shadow = False
    col.objects.link(obj)


def add_vol_plume_segment(name, p0, p1, r_base, r_tip, mat, col):
    dvec = p1 - p0
    length = max(0.5, dvec.length)
    mid = (p0 + p1) * 0.5
    rot_q = Vector((0, 0, 1)).rotation_difference(dvec.normalized())
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        t = (v.co.z + 1.0) * 0.5
        rad_scale = r_base + (r_tip - r_base) * t
        v.co.x *= rad_scale; v.co.y *= rad_scale * 0.88
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons: p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = mid; obj.rotation_euler = rot_q.to_euler()
    obj.scale = (1.0, 1.0, length * 0.54)
    obj.visible_glossy = False
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_dramatic_foundry_smoke(name, x, y, z_start, h, r0, drift, mat_core, mat_upper, col):
    p0 = Vector((x, y, z_start))
    p_mid = Vector((x + drift[0] * 0.42, y + drift[1] * 0.42, z_start + h * 0.46))
    p_top = Vector((x + drift[0], y + drift[1], z_start + h))
    add_vol_plume_segment(f"{name}_Core",  p0, p_mid, r0 * 1.45, r0 * 3.4, mat_core, col)
    add_vol_plume_segment(f"{name}_Upper", p_mid - Vector((0, 0, 1.5)), p_top, r0 * 3.1, r0 * 6.4, mat_upper, col)


def add_true_stone_arch(name, cx, cy, z_spring, r_in, r_out, depth, segs, mat, col):
    bm = bmesh.new(); hd = depth * 0.5
    for i in range(segs):
        a0 = math.pi * i / segs + 0.008; a1 = math.pi * (i + 1) / segs - 0.008
        p_in0  = (cx + math.cos(a0)*r_in,  z_spring + math.sin(a0)*r_in)
        p_in1  = (cx + math.cos(a1)*r_in,  z_spring + math.sin(a1)*r_in)
        p_out0 = (cx + math.cos(a0)*r_out, z_spring + math.sin(a0)*r_out)
        p_out1 = (cx + math.cos(a1)*r_out, z_spring + math.sin(a1)*r_out)
        v0=bm.verts.new((p_in0[0],cy-hd,p_in0[1])); v1=bm.verts.new((p_in1[0],cy-hd,p_in1[1]))
        v2=bm.verts.new((p_out1[0],cy-hd,p_out1[1])); v3=bm.verts.new((p_out0[0],cy-hd,p_out0[1]))
        v4=bm.verts.new((p_in0[0],cy+hd,p_in0[1])); v5=bm.verts.new((p_in1[0],cy+hd,p_in1[1]))
        v6=bm.verts.new((p_out1[0],cy+hd,p_out1[1])); v7=bm.verts.new((p_out0[0],cy+hd,p_out0[1]))
        for f in ((v0,v1,v2,v3),(v4,v7,v6,v5),(v0,v4,v5,v1),(v2,v6,v7,v3),(v0,v3,v7,v4),(v1,v5,v6,v2)):
            bm.faces.new(f)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.055, segments=1, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, uv=0.42)
    apply_weathering(obj, strength=0.05, subdiv=2)
    return obj


def add_cyclopean_base(name, x1, x2, y1, y2, z1, z2, mat, col, seed=1, row_h=0.72, batter=0.0):
    rng = random.Random(seed); bm = bmesh.new()
    dx, dy, dz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    along_x = dx >= dy; length = dx if along_x else dy; thick = dy if along_x else dx
    rows = max(2, int(round(dz / row_h))); rh = dz / rows
    for r in range(rows):
        t_h = r / max(1, rows - 1); inset = batter * t_h
        rz1 = z1 + r * rh; rz2 = rz1 + rh * rng.uniform(0.90, 1.06)
        pos = inset - rng.uniform(0.0, 0.45); max_p = length - inset
        while pos < max_p:
            bw = rng.uniform(0.65, 1.68)
            p1, p2 = max(inset, pos), min(max_p, pos + bw - 0.032); pos += bw
            if p2 - p1 < 0.24: continue
            jit = rng.uniform(-0.11, 0.15)
            cur_thick = max(0.38, thick - inset * 1.4) + rng.uniform(-0.06, 0.18)
            if along_x:
                cx, cy, cz = x1 + (p1+p2)*0.5, (y1+y2)*0.5 + jit, (rz1+rz2)*0.5
                sx, sy, sz = p2-p1, cur_thick, rz2-rz1
            else:
                cx, cy, cz = (x1+x2)*0.5 + jit, y1 + (p1+p2)*0.5, (rz1+rz2)*0.5
                sx, sy, sz = cur_thick, p2-p1, rz2-rz1
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.07, segments=1, affect='EDGES', clamp_overlap=True)
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, uv=0.42)
    apply_weathering(obj, strength=0.07, subdiv=2)
    return obj


def add_layered_thatch_pavilion_roof(name, cx, cy, z_eave, width, height, mats, col, seed=1):
    rng = random.Random(seed); tiers = 6
    for i in range(tiers):
        t0 = i / tiers; t1 = (i + 1) / tiers
        w_bot = width * (1.0 - t0 * 0.86) + 0.22; w_top = width * (1.0 - t1 * 0.88)
        zb = z_eave + t0 * height * 0.94 - (0.09 if i > 0 else 0.0); zt = z_eave + t1 * height * 0.96
        hb, ht = w_bot * 0.5, w_top * 0.5
        bm = bmesh.new(); segs = 10; ring_b = []; ring_t = []
        for side in range(4):
            for k in range(segs):
                f = k / segs
                if side == 0:   bx, by, tx, ty = -hb + 2*hb*f, -hb, -ht + 2*ht*f, -ht
                elif side == 1: bx, by, tx, ty = hb, -hb + 2*hb*f, ht, -ht + 2*ht*f
                elif side == 2: bx, by, tx, ty = hb - 2*hb*f, hb, ht - 2*ht*f, ht
                else:           bx, by, tx, ty = -hb, hb - 2*hb*f, -ht, ht - 2*ht*f
                rag_z = rng.uniform(-0.14, 0.06) if i < tiers - 1 else 0.0
                rag_out = rng.uniform(-0.05, 0.09)
                ring_b.append(bm.verts.new((bx * (1.0 + rag_out*0.18), by * (1.0 + rag_out*0.18), zb + rag_z)))
                ring_t.append(bm.verts.new((tx, ty, zt)))
        n = len(ring_b)
        for k in range(n):
            kn = (k + 1) % n
            bm.faces.new((ring_b[k], ring_b[kn], ring_t[kn], ring_t[k]))
        if i == 0: bm.faces.new(list(reversed(ring_b)))
        if i == tiers - 1:
            apex = bm.verts.new((0.0, 0.0, z_eave + height + 0.22))
            for k in range(n): bm.faces.new((ring_t[k], ring_t[(k+1)%n], apex))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        obj = lib.finalize(f"{name}_Tier{i}", bm, (cx, cy, 0.0), mats["thatch"], col, uv=0.80)
        apply_weathering(obj, strength=0.045, subdiv=1)

    lib.add_box(f"{name}_Cap", cx - 0.56, cx + 0.56, cy - 0.56, cy + 0.56, z_eave + height - 0.06, z_eave + height + 0.26, mats["planks"], col, bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p0 = Vector((cx + sx * width * 0.49, cy + sy * width * 0.49, z_eave + 0.05))
            p1 = Vector((cx + sx * 0.28, cy + sy * 0.28, z_eave + height + 0.10))
            dvec = p1 - p0
            bm_r = bmesh.new(); rot_q = Vector((0, 0, 1)).rotation_difference(dvec.normalized())
            bmesh.ops.create_cone(bm_r, cap_ends=True, segments=6, radius1=0.16, radius2=0.11, depth=dvec.length,
                                  matrix=Matrix.Translation((p0 + p1) * 0.5) @ rot_q.to_matrix().to_4x4())
            lib.finalize(f"{name}_Hip_{sx}_{sy}", bm_r, (0, 0, 0), mats["thatch"], col, uv=0.8)


def add_ornate_ding(name, x, y, z, scale, mats, col, col_l, lit=True, with_smoke=True, light_energy=180.0):
    for k in range(3):
        ang = k * math.tau / 3.0 + 0.3
        lib.add_cyl(f"{name}_L{k}", x + math.cos(ang)*0.34*scale, y + math.sin(ang)*0.34*scale,
                    z, z + 0.54*scale, 0.072*scale, 0.118*scale, 10, mats["bronze_patina"], col)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.55*scale)
    for v in bm.verts:
        v.co.z *= 0.72
        if v.co.z > 0.28*scale: v.co.z = 0.28*scale
    lib.finalize(f"{name}_B", bm, (x, y, z + 0.68*scale), mats["bronze_patina"], col, uv=0.6, smooth=True)
    lib.add_cyl(f"{name}_Band", x, y, z + 0.68*scale, z + 0.76*scale, 0.56*scale, 0.56*scale, 20, mats["bronze_patina"], col)
    lib.add_cyl(f"{name}_R", x, y, z + 0.89*scale, z + 0.99*scale, 0.57*scale, 0.60*scale, 20, mats["bronze_patina"], col)
    for sx in (-0.51*scale, 0.51*scale):
        lib.add_box(f"{name}_E{sx:.1f}", x + sx - 0.055*scale, x + sx + 0.055*scale, y - 0.09*scale, y + 0.09*scale,
                    z + 0.96*scale, z + 1.30*scale, mats["bronze_patina"], col, bevel=0.018)
    if lit:
        lib.add_cyl(f"{name}_Coal", x, y, z + 0.92*scale, z + 1.04*scale, 0.45*scale, 0.38*scale, 12, mats["dark_void"], col)
        add_wispy_fire_cluster(f"{name}_Flm", x, y, z + 0.96*scale, scale * 1.05, mats, col)
        add_safe_point_light(f"L_{name}", (x, y, z + 1.48*scale), light_energy * (scale**1.2), (1.0, 0.42, 0.09), 0.25*scale, col_l)
        if with_smoke:
            p0 = Vector((x, y, z + 1.35*scale))
            p1 = Vector((x - 0.55*scale, y + 0.2*scale, z + 4.2*scale))
            add_vol_plume_segment(f"Smk_{name}", p0, p1, 0.38*scale, 1.05*scale, mats["smoke_thin"], col)


def add_zhou_figure(name, x, y, z, rot_z, mats, col, weapon='halberd', scale=0.96):
    """严格 1.68m 真实人类尺度（烘托 22m 巨型夯土双阙的震撼史诗体量感！）"""
    p = bpy.data.objects.new(name, None)
    p.location = (x, y, z); p.rotation_euler = (0.0, 0.0, rot_z)
    col.objects.link(p)
    mat_arm = mats["armor_leather"] if weapon else mats["cloth_worker"]
    def part(fn_obj):
        if fn_obj: fn_obj.parent = p
        return fn_obj
    for sx in (-0.11, 0.11):
        part(lib.add_cyl(f"{name}_L{sx:.2f}", sx*scale, 0, 0.0, 0.78*scale, 0.072*scale, 0.088*scale, 8, mats["cloth_worker"], col))
        part(lib.add_cyl(f"{name}_G{sx:.2f}", sx*scale, 0, 0.05*scale, 0.42*scale, 0.078*scale, 0.082*scale, 8, mat_arm, col))
    part(lib.add_cyl(f"{name}_Sk", 0, 0, 0.40*scale, 0.94*scale, 0.26*scale, 0.20*scale, 10, mat_arm, col))
    part(lib.add_cyl(f"{name}_Belt", 0, 0, 0.88*scale, 0.97*scale, 0.215*scale, 0.215*scale, 10, mats["planks"], col))
    part(lib.add_cyl(f"{name}_Tr", 0, 0, 0.92*scale, 1.39*scale, 0.20*scale, 0.24*scale, 10, mat_arm, col))
    for sx in (-0.24, 0.24):
        part(lib.add_cyl(f"{name}_Sh{sx:.2f}", sx*scale, 0, 1.24*scale, 1.40*scale, 0.11*scale, 0.08*scale, 8, mat_arm, col))
        part(lib.add_cyl(f"{name}_A{sx:.2f}", sx*scale, 0.03*scale, 0.80*scale, 1.32*scale, 0.062*scale, 0.072*scale, 7, mats["cloth_worker"], col))
    bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=10, v_segments=8, radius=0.112*scale)
    part(lib.finalize(f"{name}_Hd", bm_h, (0, 0, 1.50*scale), mats["skin_dark"], col, smooth=True))
    part(lib.add_cyl(f"{name}_Hlm", 0, 0, 1.52*scale, 1.72*scale, 0.132*scale, 0.052*scale, 10, mats["bronze_patina"] if weapon else mats["cloth_worker"], col))
    if weapon == 'halberd':
        part(lib.add_cyl(f"{name}_Shf", 0.28*scale, -0.06*scale, 0.0, 2.65*scale, 0.024*scale, 0.020*scale, 6, mats["planks"], col))
        part(lib.add_box(f"{name}_Bld", 0.26*scale, 0.62*scale, -0.08*scale, -0.04*scale, 2.32*scale, 2.40*scale, mats["bronze_patina"], col, bevel=0.005))
        part(lib.add_cyl(f"{name}_Spk", 0.28*scale, -0.06*scale, 2.62*scale, 2.86*scale, 0.024*scale, 0.004*scale, 5, mats["bronze_patina"], col))
        sw = lib.add_box(f"{name}_Swd", -0.26*scale, -0.18*scale, -0.05*scale, 0.58*scale, 0.56*scale, 0.62*scale, mats["iron_dark"], col, bevel=0.005)
        if sw: sw.rotation_euler = (math.radians(-38), 0, math.radians(15)); part(sw)


def add_monumental_que_tower(name, sx, mats, col, col_l, has_bridge_door=False):
    """史诗级 22.2m 高雄伟周代夯土双阙（5.6m 巨石乱砌外扩台基 + 10.4m 挺拔收分塔身 + 6.2m 木构望亭与6层毛边茅草顶！）"""
    # 1. 巨石乱砌台基（宽 9.0m, Z: -1.8 -> 5.6m）
    add_cyclopean_base(f"{name}_BaseS", sx - 4.55, sx + 4.55, -4.55, -3.0, -1.8, 5.6, mats["stone_blocks"], col, seed=31 if sx < 0 else 41, batter=0.45)
    add_cyclopean_base(f"{name}_BaseIn", sx - 4.55 if sx > 0 else sx + 3.0, sx - 3.0 if sx > 0 else sx + 4.55, -4.45, 4.45, -1.8, 5.6, mats["stone_blocks"], col, seed=32 if sx < 0 else 42, batter=0.45)
    add_cyclopean_base(f"{name}_BaseOut", sx + 3.0 if sx > 0 else sx - 4.55, sx + 4.55 if sx > 0 else sx - 3.0, -4.45, 4.45, -1.8, 5.6, mats["stone_blocks"], col, seed=33 if sx < 0 else 43, batter=0.45)
    lib.add_box(f"{name}_BaseCore", sx - 3.9, sx + 3.9, -3.9, 3.9, -1.8, 5.55, mats["stone_blocks"], col)

    # 2. 雄伟收分版筑夯土塔身 (Z: 5.5 -> 15.8m，底宽 7.4m -> 顶宽 5.5m)
    q_earth = lib.add_tapered_terrace(f"{name}_Earth", sx - 3.7, sx + 3.7, -3.7, 3.7, 5.5, 15.8, 0.95, mats["rammed_earth"], col, uv=0.42)
    apply_weathering(q_earth, strength=0.075, subdiv=3)

    for tz in (8.8, 12.4):
        shr = (tz - 5.5) / 10.3 * 0.95
        hw = 3.7 - shr
        lib.add_box(f"{name}_Tie_{tz:.1f}", sx - hw - 0.03, sx + hw + 0.03, -hw - 0.03, hw + 0.03, tz, tz + 0.10, mats["planks"], col, bevel=0.015)
        for bi in range(-2, 3):
            lib.add_box(f"{name}_PegS_{tz:.1f}_{bi}", sx + bi*1.15 - 0.07, sx + bi*1.15 + 0.07, -hw - 0.14, -hw + 0.04, tz - 0.01, tz + 0.12, mats["planks"], col, bevel=0.01)

    if has_bridge_door:
        dx = sx + 3.55
        lib.add_box(f"{name}_DoorVoid", dx - 0.42, dx + 0.42, -1.05, 1.05, 6.2, 8.95, mats["dark_void"], col)
        lib.add_box(f"{name}_DoorLintel", dx - 0.56, dx + 0.56, -1.35, 1.35, 8.88, 9.24, mats["planks"], col, bevel=0.02)
        for py in (-1.15, 1.15):
            lib.add_box(f"{name}_DoorPost_{py:.1f}", dx - 0.48, dx + 0.48, py - 0.14, py + 0.14, 6.2, 8.95, mats["planks"], col)

    # 3. 宏伟挑檐斗拱望亭 + 密棂护栏 + 6 层毛边茅草攒尖顶 (Z: 15.6 -> 22.8m)
    for c_i in range(-5, 6):
        lib.add_box(f"{name}_CorbX_{c_i}", sx + c_i*0.62 - 0.10, sx + c_i*0.62 + 0.10, -3.65, 3.65, 15.55, 15.88, mats["planks"], col, bevel=0.015)
        lib.add_box(f"{name}_CorbY_{c_i}", sx - 3.65, sx + 3.65, c_i*0.62 - 0.10, c_i*0.62 + 0.10, 15.70, 16.00, mats["planks"], col, bevel=0.015)
    lib.add_box(f"{name}_Deck", sx - 3.55, sx + 3.55, -3.55, 3.55, 15.95, 16.42, mats["planks"], col, bevel=0.02)

    for ry in (-3.38, 3.38):
        lib.add_box(f"{name}_RailTopX_{ry:.1f}", sx - 3.45, sx + 3.45, ry - 0.11, ry + 0.11, 17.42, 17.64, mats["planks"], col)
        lib.add_box(f"{name}_RailMidX_{ry:.1f}", sx - 3.42, sx + 3.42, ry - 0.07, ry + 0.07, 16.70, 16.84, mats["planks"], col)
        for rx in range(-7, 8):
            lib.add_box(f"{name}_BalX_{ry:.1f}_{rx}", sx + rx*0.46 - 0.05, sx + rx*0.46 + 0.05, ry - 0.05, ry + 0.05, 16.42, 17.45, mats["planks"], col)
    for rx in (sx - 3.38, sx + 3.38):
        lib.add_box(f"{name}_RailTopY_{rx:.1f}", rx - 0.11, rx + 0.11, -3.45, 3.45, 17.42, 17.64, mats["planks"], col)
        for ry in range(-7, 8):
            lib.add_box(f"{name}_BalY_{rx:.1f}_{ry}", rx - 0.05, rx + 0.05, ry*0.46 - 0.05, ry*0.46 + 0.05, 16.42, 17.45, mats["planks"], col)

    for px in (sx - 2.48, sx + 2.48):
        for py in (-2.48, 2.48):
            lib.add_cyl(f"{name}_Post_{px:.1f}_{py:.1f}", px, py, 16.42, 19.75, 0.22, 0.19, 8, mats["planks"], col)
    for b_y in (-2.52, 2.52):
        lib.add_box(f"{name}_EaveBeamX_{b_y:.1f}", sx - 2.88, sx + 2.88, b_y - 0.16, b_y + 0.16, 19.22, 19.65, mats["planks"], col)
    for b_x in (sx - 2.52, sx + 2.52):
        lib.add_box(f"{name}_EaveBeamY_{b_x:.1f}", b_x - 0.16, b_x + 0.16, -2.88, 2.88, 19.22, 19.65, mats["planks"], col)
    for r_i in range(-7, 8):
        lib.add_box(f"{name}_Raf_{r_i}", sx + r_i*0.50 - 0.05, sx + r_i*0.50 + 0.05, -4.05, 4.05, 19.55, 19.74, mats["planks"], col)

    add_layered_thatch_pavilion_roof(f"{name}_Roof", sx, 0.0, 19.66, 8.9, 3.15, mats, col, seed=71 if sx < 0 else 83)
    add_ornate_ding(f"{name}_Fire", sx, 0.0, 16.42, 1.15, mats, col, col_l, lit=True, with_smoke=False, light_energy=280.0)


def add_weathered_outer_wall(name, x1, x2, y1, y2, z_bot, z_top, mats, col, seed=1):
    rng = random.Random(seed)
    w_main = lib.add_tapered_terrace(f"{name}_Body", x1, x2, y1, y2, z_bot, z_top, 0.55, mats["rammed_earth"], col, uv=0.42)
    apply_weathering(w_main, strength=0.05, subdiv=2)
    bm_c = bmesh.new()
    steps = max(14, int(abs(x2 - x1) / 1.25)); dx = (x2 - x1) / steps
    for i in range(steps):
        cx1 = x1 + i * dx; cx2 = cx1 + dx + 0.08
        h_top = z_top + 0.35 + 0.42 * math.sin(i * 0.7 + seed) + rng.uniform(-0.20, 0.25)
        bmesh.ops.create_cube(bm_c, size=1.0, matrix=Matrix.Translation(((cx1+cx2)*0.5, y1 + 0.85, (z_top - 0.1 + h_top)*0.5)) @ Matrix.Diagonal((dx + 0.08, 0.78, max(0.28, h_top - z_top + 0.1), 1.0)))
    bmesh.ops.bevel(bm_c, geom=bm_c.edges[:], offset=0.07, segments=1, affect='EDGES', clamp_overlap=True)
    crown = lib.finalize(f"{name}_Crown", bm_c, (0, 0, 0), mats["rammed_earth"], col, uv=0.42)
    apply_weathering(crown, strength=0.065, subdiv=2)
    lib.add_box(f"{name}_CapBeam", x1, x2, y1 + 0.30, y1 + 0.65, z_top - 0.72, z_top - 0.48, mats["planks"], col)
    x = x1 + 0.9; idx = 0
    while x < x2 - 0.9:
        lib.add_box(f"{name}_Putlog_{idx}", x - 0.10, x + 0.10, y1 + 0.04, y1 + 0.58, z_top - 0.78, z_top - 0.48, mats["planks"], col, bevel=0.01)
        x += 1.50; idx += 1


def add_detailed_tiled_roof(name, cx, cy, z_eave, sx, sy, ridge_h, mats, col):
    roof = lib.add_zhou_hip_roof(f"{name}_Main", cx, cy, z_eave, sx, sy, ridge_h, mats["royal_tiles"], col, uv=0.55)
    lib.add_box(f"{name}_EaveFrame", cx - sx*0.47, cx + sx*0.47, cy - sy*0.47, cy + sy*0.47, z_eave - 0.42, z_eave + 0.08, mats["planks"], col)
    hx, hy = sx * 0.5, sy * 0.5; rx = max(0.4, hx - hy * 0.55)
    n_ribs = max(8, int(sx / 1.75))
    for i in range(n_ribs):
        u = -0.92 + 1.84 * (i / max(1, n_ribs - 1))
        px_bot = cx + u * hx; px_top = cx + max(-rx, min(rx, u * hx))
        p0 = Vector((px_bot, cy - hy, z_eave + 0.08)); p1 = Vector((px_top, cy, z_eave + ridge_h + 0.05))
        dvec = p1 - p0
        bm = bmesh.new(); rot_q = Vector((0, 0, 1)).rotation_difference(dvec.normalized())
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((p0+p1)*0.5) @ rot_q.to_matrix().to_4x4() @ Matrix.Diagonal((0.16, 0.18, dvec.length, 1.0)))
        lib.finalize(f"{name}_Rib_{i}", bm, (0, 0, 0), mats["royal_tiles"], col, uv=0.55)
    lib.add_box(f"{name}_Ridge", cx - rx - 0.3, cx + rx + 0.3, cy - 0.32, cy + 0.32, z_eave + ridge_h - 0.12, z_eave + ridge_h + 0.55, mats["royal_tiles"], col, bevel=0.06)
    for ex in (cx - rx - 0.25, cx + rx + 0.25):
        lib.add_box(f"{name}_Finial_{ex:.0f}", ex - 0.30, ex + 0.30, cy - 0.30, cy + 0.30, z_eave + ridge_h + 0.18, z_eave + ridge_h + 1.05, mats["royal_tiles"], col, bevel=0.05)
    return roof


def add_authentic_earthen_kiln(name, fx, fy, gz, h, r_base, mats, col, col_l):
    k1 = lib.add_cyl(f"{name}_Belly", fx, fy, gz - 0.5, gz + h * 0.48, r_base, r_base * 0.78, 18, mats["rammed_earth"], col)
    k2 = lib.add_cyl(f"{name}_Neck",  fx, fy, gz + h * 0.45, gz + h, r_base * 0.78, r_base * 0.34, 18, mats["rammed_earth"], col)
    apply_weathering(k1, strength=0.11, subdiv=2); apply_weathering(k2, strength=0.08, subdiv=2)
    lib.add_cyl(f"{name}_SootRim", fx, fy, gz + h - 0.65, gz + h + 0.12, r_base * 0.42, r_base * 0.35, 14, mats["dark_void"], col)
    lib.add_box(f"{name}_Hearth", fx - 1.05, fx + 1.05, fy - r_base - 0.10, fy - r_base + 0.85, gz, gz + 1.75, mats["dark_void"], col)
    add_wispy_fire_cluster(f"{name}_FireMouth", fx, fy - r_base + 0.22, gz + 0.18, 1.65, mats, col)
    add_wispy_fire_cluster(f"{name}_FireTop",   fx, fy, gz + h - 0.10, 1.15, mats, col)
    add_safe_point_light(f"L_{name}_Mouth", (fx, fy - r_base - 0.75, gz + 1.25), 1800.0, (1.0, 0.36, 0.05), 0.55, col_l)


def add_zhou_banner_pole(name, x, y, z_bot, h, mats, col):
    """细长周代多飘带旌旗（极富史诗边关感！）"""
    lib.add_cyl(f"{name}_Pole", x, y, z_bot, z_bot + h, 0.12, 0.07, 6, mats["planks"], col)
    lib.add_box(f"{name}_Bar",  x - 0.1, x + 1.65, y - 0.08, y + 0.08, z_bot + h - 0.8, z_bot + h - 0.6, mats["planks"], col)
    lib.add_box(f"{name}_Main", x + 0.08, x + 1.50, y - 0.05, y + 0.05, z_bot + h - 4.4, z_bot + h - 0.8, mats["banner_cloth"], col)
    for si in range(3):
        lib.add_box(f"{name}_Tail{si}", x + 0.15 + si*0.44, x + 0.42 + si*0.44, y - 0.05, y + 0.05, z_bot + h - 5.4 - si*0.35, z_bot + h - 4.35, mats["banner_cloth"], col)


# ==============================================================================
# 主场景组装：Z01 v14 史诗宏大尺度 + 全元素 1:1 复刻版
# ==============================================================================
def build_Z01_v14():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()
    mats = det.add_extra_materials(mats)

    mats["rammed_earth"]  = make_v14_rammed_earth()
    mats["stone_blocks"]  = make_v14_wet_mossy_stone()
    mats["woodland"]      = make_v14_woodland_terrain()
    mats["cliff_rock"]    = make_v14_cliff_rock()
    mats["river"]         = make_v14_photoreal_river()
    mats["cascade"]       = make_v14_waterfall_curtain()
    mats["wispy_flame"]   = make_v14_wispy_flame()
    mats["cobble"]        = lib._make_photo_pbr("M02_V14_MossyCobble", "mossy_cobblestone", uv_scale=0.62, sat=0.66, val=0.62, tint=(0.76,0.78,0.70,1.0), rough_bias=0.04, norm_str=1.25)
    mats["planks"]        = lib._make_photo_pbr("M02_V14_WeatheredPlanks", "weathered_brown_planks", uv_scale=0.80, sat=0.46, val=0.48, tint=(0.72,0.62,0.50,1.0), rough_bias=0.14, norm_str=1.25)
    mats["thatch"]        = lib._make_photo_pbr("M02_V14_ReedRoof", "reed_roof_04", uv_scale=1.15, sat=0.58, val=0.68, tint=(0.84,0.75,0.56,1.0), rough_bias=0.22, norm_str=1.60)
    mats["royal_tiles"]   = lib._make_photo_pbr("M02_V14_ClayRoofTiles", "clay_roof_tiles_02", uv_scale=0.85, sat=0.22, val=0.34, tint=(0.60,0.66,0.68,1.0), rough_bias=0.14, norm_str=1.25)
    mats["bronze_patina"] = lib._make_photo_pbr("M02_V14_BronzePatina", "green_metal_rust", uv_scale=1.1, sat=0.74, val=0.42, tint=(0.48,0.74,0.60,1.0), rough_bias=0.05, norm_str=1.15)
    mats["iron_dark"]     = lib._make_photo_pbr("M02_V14_DarkIron", "rust_coarse_01", uv_scale=1.2, sat=0.30, val=0.26, tint=(0.48,0.45,0.42,1.0), rough_bias=0.08, norm_str=1.10)
    mats["earthen_jar"]   = lib._make_photo_pbr("M02_V14_EarthenJar", "brown_mud_02", uv_scale=1.5, sat=0.52, val=0.40, tint=(0.70,0.55,0.40,1.0), rough_bias=0.15, norm_str=0.85)
    mats["cloth_awning"]  = lib._make_photo_pbr("M02_V14_ClothAwning", "clay_plaster", uv_scale=1.4, sat=0.40, val=0.46, tint=(0.74,0.66,0.52,1.0), rough_bias=0.25, norm_str=0.65)
    mats["banner_cloth"]  = lib._make_photo_pbr("M02_V14_BannerCloth", "clay_plaster", uv_scale=1.2, sat=0.50, val=0.42, tint=(0.72,0.60,0.44,1.0), rough_bias=0.25, norm_str=0.55)
    mats["armor_leather"] = lib._make_photo_pbr("M02_V14_ArmorLeather", "brown_mud_02", uv_scale=2.2, sat=0.52, val=0.32, tint=(0.64,0.48,0.34,1.0), rough_bias=0.06, norm_str=0.95)
    mats["cloth_worker"]  = lib._make_photo_pbr("M02_V14_ClothWorker", "clay_plaster", uv_scale=2.4, sat=0.42, val=0.36, tint=(0.68,0.58,0.46,1.0), rough_bias=0.22, norm_str=0.70)
    mats["wicker"]        = lib._make_photo_pbr("M02_V14_Wicker", "reed_roof_04", uv_scale=2.2, sat=0.55, val=0.45, tint=(0.76,0.62,0.40,1.0), rough_bias=0.25, norm_str=1.2)
    mats["skin_dark"]     = make_simple_mat("M02_V14_SkinDark", (0.38, 0.27, 0.21, 1.0), rough=0.78)

    # 浓郁长程翻滚炭黑铸铜烟 + 铸坊白蒸汽 + 河面轻雾
    mats["smoke_core"]    = make_v14_vol_smoke("M02_V14_SmokeCore",    (0.010, 0.012, 0.014), dens=1.45, noise_scale=0.17, dark_soot=True)
    mats["smoke_upper"]   = make_v14_vol_smoke("M02_V14_SmokeUpper",   (0.020, 0.023, 0.026), dens=0.82, noise_scale=0.11, dark_soot=True)
    mats["smoke_distant"] = make_v14_vol_smoke("M02_V14_SmokeDistant", (0.032, 0.036, 0.040), dens=0.58, noise_scale=0.10, dark_soot=True)
    mats["smoke_thin"]    = make_v14_vol_smoke("M02_V14_SmokeThin",    (0.64,  0.68, 0.67),   dens=0.20, noise_scale=0.55)
    mats["yard_steam"]    = make_v14_vol_smoke("M02_V14_YardSteam",    (0.76,  0.80, 0.79),   dens=0.14, noise_scale=0.26)
    mats["river_mist"]    = make_v14_vol_smoke("M02_V14_RiverMist",    (0.75,  0.80, 0.79),   dens=0.055, noise_scale=0.16)

    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    scene.cycles.transparent_max_bounces = 10
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 2.2
    scene.cycles.volume_max_steps = 64
    setup_cinema_lighting_and_comp(scene)

    col      = make_col("Z01_Architecture")
    col_nat  = make_col("Z01_CC0_Nature")
    col_prp  = make_col("Z01_StoryProps")
    col_l    = make_col("Z01_Lights")
    col_tmpl = make_col("Z01_Templates_Hidden")
    col_tmpl.hide_render = True; col_tmpl.hide_viewport = True

    t_cliff   = load_gltf_template("coastal_cliff_01", col_tmpl)
    t_rocks   = load_gltf_template("coast_rocks_01", col_tmpl)
    t_mrock   = load_gltf_template("rock_moss_set_01", col_tmpl, center_single=True)
    t_boulder = load_gltf_template("boulder_01", col_tmpl)
    t_grass   = load_gltf_template("grass_medium_01", col_tmpl, center_single=True)
    t_fern    = load_gltf_template("fern_02", col_tmpl, center_single=True)
    t_shrub   = load_gltf_template("shrub_01", col_tmpl)
    t_tree1   = load_gltf_template("island_tree_01", col_tmpl)
    t_tree2   = load_gltf_template("island_tree_02", col_tmpl)
    t_tree_s  = load_gltf_template("tree_small_02", col_tmpl)
    t_barrel  = load_gltf_template("wooden_barrels_01", col_tmpl, filter_fn=lambda o: o.dimensions.z > 0.35)
    t_vase    = load_gltf_template("ceramic_vase_02", col_tmpl, override_mat=mats["earthen_jar"])

    # 1. 宏大河谷 + 24m 实心青灰峭壁山脉 + 宽阔急流溪河 + 前景轻柔河雾 + 桥后湖湾轻雾
    add_sculpted_valley(mats, col)
    add_solid_royal_cliff_massif(mats, col)
    add_photoreal_river_mesh(mats, col)
    for mx, my, mz, mr in ((-7.5, -21.0, 0.85, 6.2), (-2.0, -16.0, 0.75, 4.8), (11.0, 42.0, 2.2, 11.5), (28.0, 56.0, 4.5, 13.0)):
        bm_m = bmesh.new(); bmesh.ops.create_icosphere(bm_m, subdivisions=2, radius=mr)
        for v in bm_m.verts: v.co.z *= 0.30
        mo = lib.finalize(f"RiverMist_{mx:.0f}_{my:.0f}", bm_m, (mx, my, mz), mats["river_mist"], col, smooth=True)
        mo.visible_glossy = False

    # 2. 宏伟 26m 宽三孔巨石拱水关桥（桥面高 6.3m！气势磅礴！）
    for px in (-12.6, -4.4, 4.4, 12.6):
        add_cyclopean_base(f"BridgePier_{px:.1f}", px - 1.48, px + 1.48, -3.2, 3.2, -2.0, 6.0, mats["stone_blocks"], col, seed=int(abs(px)*19), batter=0.22)
        add_cyclopean_base(f"BridgeFoot_{px:.1f}", px - 1.78, px + 1.78, -3.6, 3.6, -2.0, 1.1, mats["stone_blocks"], col, seed=int(abs(px)*29), row_h=0.58)

    add_true_stone_arch("Center_TallArch", 0.0, 0.0, 2.15, 2.95, 4.05, 6.2, 17, mats["stone_blocks"], col)
    add_cyclopean_base("Spandrel_L", -13.5, -2.5, -2.95, 2.95, 4.8, 6.1, mats["stone_blocks"], col, seed=21, row_h=0.58)
    add_cyclopean_base("Spandrel_R", 2.5, 13.5, -2.95, 2.95, 4.8, 6.1, mats["stone_blocks"], col, seed=22, row_h=0.58)
    deck = lib.add_box("Bridge_Deck", -14.8, 14.8, -3.22, 3.22, 6.02, 6.45, mats["cobble"], col, bevel=0.05)
    apply_weathering(deck, strength=0.035, subdiv=2)

    for gx_c in (-8.6, 8.6):
        lib.add_box(f"GateLintel_{gx_c:.1f}", gx_c - 3.0, gx_c + 3.0, -0.62, 0.62, 4.75, 5.50, mats["planks"], col, bevel=0.03)
        for k in range(9):
            bx = gx_c - 2.48 + k * 0.62
            lib.add_box(f"GatePlank_{gx_c:.1f}_{k}", bx - 0.16, bx + 0.16, -0.26, 0.26, 0.62, 5.00, mats["planks"], col, bevel=0.02)
            lib.add_cyl(f"GateSpike_{gx_c:.1f}_{k}", bx, 0.0, 0.10, 0.68, 0.03, 0.13, 5, mats["iron_dark"], col)
        for hz in (1.05, 2.35, 3.65, 4.65):
            lib.add_box(f"GateCross_{gx_c:.1f}_{hz:.1f}", gx_c - 2.9, gx_c + 2.9, -0.38, 0.38, hz - 0.16, hz + 0.16, mats["planks"], col, bevel=0.02)
            lib.add_box(f"GateIron_{gx_c:.1f}_{hz:.1f}", gx_c - 2.92, gx_c + 2.92, -0.42, -0.35, hz - 0.06, hz + 0.06, mats["iron_dark"], col)

    for sy in (-2.98, 2.98):
        lib.add_box(f"RailTop_{sy:.1f}", -12.4, 12.4, sy - 0.22, sy + 0.22, 7.22, 7.52, mats["stone_blocks"], col, bevel=0.03)
        lib.add_box(f"{sy:.1f}_RailMid", -12.4, 12.4, sy - 0.14, sy + 0.14, 6.72, 6.92, mats["stone_blocks"], col, bevel=0.02)
        for cx in range(-12, 13, 2):
            lib.add_box(f"RailPost_{sy:.1f}_{cx}", cx - 0.28, cx + 0.28, sy - 0.28, sy + 0.28, 6.42, 7.66, mats["stone_blocks"], col, bevel=0.03)
    for dx in (-7.2, -2.4, 2.4, 7.2):
        add_ornate_ding(f"BridgeDing_{dx:.1f}", dx, -2.90, 7.55, 0.85, mats, col, col_l, lit=True, with_smoke=True, light_energy=185.0)
    # 1.68m 巡逻桥卫（衬托 22m 巨塔的宏伟尺度！）
    add_zhou_figure("Guard_Bridge", -10.5, -0.8, 6.45, -0.3, mats, col_prp, weapon='halberd', scale=0.92)

    # 3. 宏伟 22.2m 周代夯土双阙（中心距 ±16.2m！）
    add_monumental_que_tower("Que_Left",  -16.2, mats, col, col_l, has_bridge_door=True)
    add_monumental_que_tower("Que_Right",  16.2, mats, col, col_l, has_bridge_door=False)

    # 4. 左右雄伟延伸外城墙（厚重石基 + 7.4m 夯土高墙 + 右墙军旗与双甲士 + 斜靠墙长木杆！）
    add_cyclopean_base("OuterWallBase_W", -72.0, -20.2, -2.6, 2.6, 0.5, 3.0, mats["stone_blocks"], col, seed=53, row_h=0.62)
    add_cyclopean_base("OuterWallBase_E",  20.2,  72.0, -2.6, 2.6, 0.5, 3.0, mats["stone_blocks"], col, seed=54, row_h=0.62)
    add_weathered_outer_wall("OuterWall_W", -72.0, -20.2, -2.3, 2.3, 2.8, 7.3, mats, col, seed=51)
    add_weathered_outer_wall("OuterWall_E",  20.2,  72.0, -2.3, 2.3, 2.8, 7.3, mats, col, seed=52)
    add_zhou_banner_pole("EastWall_Banner", 23.0, -0.6, 7.3, 6.8, mats, col_prp)
    add_zhou_figure("Guard_EastWall1", 25.0, -0.4, 6.90, -0.5, mats, col_prp, weapon='halberd', scale=0.94)
    add_zhou_figure("Guard_EastWall2", 27.6, -0.3, 6.90, -0.7, mats, col_prp, weapon=None, scale=0.94)
    # 靠在右外墙的几根长木杆（1:1 参考图细节！）
    for li, lx in enumerate((21.6, 22.1, 22.5)):
        pole = lib.add_cyl(f"LeaningPole_{li}", lx, -3.1, 2.7, 7.1 + li*0.3, 0.055, 0.04, 6, mats["planks"], col_prp)
        if pole: pole.rotation_euler = (math.radians(-14 - li*2), math.radians(4*li), 0.0)

    # 5. 左前景河岸与层叠苔石崖坎（完整补齐参考图左侧全套细节：石阶、绿锈大鼎、8杆长戈架、木桶、茅草卫棚、2守卫、探入画面的巨大左框大树！）
    add_cyclopean_base("LeftBank_Wall", -35.0, -20.2, -13.2, -11.8, 0.4, 2.9, mats["stone_blocks"], col, seed=61, row_h=0.50)
    for s in range(7):
        lib.add_box(f"LeftStep_{s}", -32.2, -27.2, -16.8 + s*0.60, -16.1 + s*0.60, 0.4, 1.0 + s*0.28, mats["stone_blocks"], col, bevel=0.03)
    add_ornate_ding("LeftBank_Cauldron", -34.2, -12.6, 2.82, 1.18, mats, col_prp, col_l, lit=False)
    add_ornate_ding("LeftBank_Brazier",  -25.2, -10.8, 2.85, 0.80, mats, col_prp, col_l, lit=True, with_smoke=True, light_energy=175.0)
    lib.add_box("WeaponRack_Bar", -27.6, -24.0, -7.8, -7.55, 1.55, 1.70, mats["planks"], col_prp)
    for wi in range(8):
        lib.add_cyl(f"RackSpear_{wi}", -27.4 + wi*0.46, -7.65, 2.75, 5.95, 0.025, 0.018, 5, mats["planks"], col_prp)
    det.add_thatch_shed("LeftBank_Awning", -36.5, -7.0, 2.75, 6.2, 4.4, 2.8, mats, col_prp, roof_type='shed')
    add_zhou_figure("Guard_Left1", -29.2, -10.4, 2.85, 0.35, mats, col_prp, weapon='halberd', scale=0.95)
    add_zhou_figure("Guard_Left2", -26.8, -10.0, 2.85, 0.15, mats, col_prp, weapon='halberd', scale=0.95)
    place_cc0(t_barrel, "LeftBarrel_1", (-28.2, -11.2, 2.85), target_size=1.08, rot_z=0.5, col=col_prp)
    place_cc0(t_barrel, "LeftBarrel_2", (-27.3, -11.8, 2.85), target_size=0.96, rot_z=1.7, col=col_prp)

    # 6. 右前景大平台（精准收进右下黄金视区：通向底缘的宽大青苔石阶 + 残缺石矮墙 + 2 火盆 + 超大绿锈青铜鼎 + 持戈大甲士 + 紧贴右墙的小帆布棚与2工匠！）
    add_cyclopean_base("ForePlat_E", 13.0, 35.0, -21.8, -6.5, -0.5, 3.05, mats["stone_blocks"], col, seed=88, row_h=0.58)
    deck_e = lib.add_box("ForeDeck_E", 13.4, 34.8, -21.6, -6.8, 2.70, 3.10, mats["cobble"], col, bevel=0.04)
    apply_weathering(deck_e, strength=0.035, subdiv=2)
    # 沿河转角残缺石矮墙（清晰留出右下角宽阔青苔石阶入口！）
    add_cyclopean_base("ForeParapet_E", 13.0, 14.3, -21.5, -10.5, 3.05, 4.15, mats["stone_blocks"], col, seed=89, row_h=0.44)
    add_cyclopean_base("ForeParapet_S", 13.0, 17.0, -22.0, -20.8, 3.05, 4.10, mats["stone_blocks"], col, seed=90, row_h=0.44)
    # 100% 入镜的宽阔青苔石阶（自右下底缘拾级而上！）
    for s in range(8):
        lib.add_box(f"ForeStepE_{s}", 17.2, 23.0, -26.8 + s*0.64, -26.05 + s*0.64, 0.2, 0.85 + s*0.31, mats["stone_blocks"], col, bevel=0.035)
    # 2 尊三足火盆 + 1 尊右下超大双耳绿锈青铜大鼎（全部稳稳位于右下画面内，零裁切！）
    add_ornate_ding("ForeDing_Corner",  14.6, -18.5, 4.15, 0.88, mats, col_prp, col_l, lit=True, with_smoke=True, light_energy=185.0)
    add_ornate_ding("ForeDing_Back",    18.6, -12.6, 3.10, 0.78, mats, col_prp, col_l, lit=True, with_smoke=True, light_energy=160.0)
    add_ornate_ding("ForeDing_HeroBig", 22.8, -18.8, 3.10, 1.48, mats, col_prp, col_l, lit=True, with_smoke=True, light_energy=210.0)
    # 持戈大甲士（立于转角火盆与青苔石阶之间，英姿飒爽！）
    add_zhou_figure("Guard_ForeHero",   16.8, -17.6, 3.10, -0.45, mats, col_prp, weapon='halberd', scale=1.02)

    # 紧靠右后墙根的小巧旧麻布市场棚（彻底腾出右下院落视野！）+ 木案 + 2 名工匠 + 竹筐/木桶/陶罐
    for px in (27.8, 33.0):
        for py in (-11.2, -6.4):
            lib.add_cyl(f"AwningPost_{px:.0f}_{py:.0f}", px, py, 3.10, 5.65 if py > -8.5 else 5.05, 0.08, 0.07, 6, mats["planks"], col_prp)
    bm_aw = bmesh.new()
    aw_v = [bm_aw.verts.new((27.5, -11.5, 5.02)), bm_aw.verts.new((33.3, -11.5, 5.08)),
            bm_aw.verts.new((33.3, -6.2,  5.72)), bm_aw.verts.new((27.5, -6.2,  5.66))]
    bm_aw.faces.new(aw_v)
    bmesh.ops.subdivide_edges(bm_aw, edges=bm_aw.edges[:], cuts=6, use_grid_fill=True)
    for v in bm_aw.verts:
        u = (v.co.x - 27.5) / 5.8; w = (v.co.y + 11.5) / 5.3
        v.co.z -= math.sin(u * math.pi) * math.sin(w * math.pi) * 0.34 + math.sin(u * 14.0) * 0.04
    lib.finalize("Right_ClothAwning", bm_aw, (0, 0, 0), mats["cloth_awning"], col_prp, uv=0.6, smooth=True)
    lib.add_box("Right_WorkTable", 27.4, 31.2, -9.8, -8.5, 3.10, 3.92, mats["planks"], col_prp, bevel=0.02)
    add_zhou_figure("Artisan_R1", 25.8, -11.4, 3.10, 0.9, mats, col_prp, weapon=None, scale=0.96)
    add_zhou_figure("Artisan_R2", 27.6, -11.2, 3.10, -0.8, mats, col_prp, weapon=None, scale=0.96)
    place_cc0(t_barrel, "RightBarrel_1", (23.0, -9.8, 3.10), target_size=1.08, rot_z=0.3, col=col_prp)
    place_cc0(t_vase,   "RightJar_1",    (24.2, -9.4, 3.10), target_size=0.88, rot_z=1.1, col=col_prp)
    lib.add_cyl("Right_WickerBasket", 25.0, -19.4, 3.10, 4.05, 0.45, 0.54, 14, mats["wicker"], col_prp)
    place_cc0(t_vase,   "RightJar_2",    (24.8, -17.6, 3.10), target_size=0.78, rot_z=2.2, col=col_prp)

    # 7. 左中宽阔青铜铸坊大院（围墙 + 双宽腹土坯竖窑 + 3 座茅草铸坊连棚 + 院内白色铸蒸汽 + 5 名工匠 + 双道长程浓黑翻滚烟柱！）
    # 铸坊后围墙（增强建筑院落层次！）
    add_weathered_outer_wall("FoundryYard_BackWall", -56.0, -2.0, 32.0, 34.5, 2.2, 6.2, mats, col, seed=59)
    for idx, (fx, fy, fh, fr) in enumerate(((-38.0, 12.0, 8.8, 2.95), (-6.8, 27.5, 7.6, 2.65))):
        gz = max(2.6, valley_z(fx, fy))
        add_authentic_earthen_kiln(f"FoundryKiln_{idx}", fx, fy, gz, fh, fr, mats, col, col_l)
        # 长程浓郁翻滚炭黑铸铜烟柱（扶摇直上 28m 斜飘左上方阴云天空！）
        add_dramatic_foundry_smoke(f"FoundrySmoke_{idx}", fx, fy, gz + fh - 0.1, h=28.5, r0=1.75, drift=(-21.0, 5.5), mat_core=mats["smoke_core"], mat_upper=mats["smoke_upper"], col=col)
        # 院内地面飘散的白色淬火铸铜蒸汽！
        add_vol_plume_segment(f"YardSteam_{idx}", Vector((fx + 4.5, fy - 1.5, gz + 1.2)), Vector((fx + 1.5, fy + 2.5, gz + 6.5)), 2.8, 5.2, mats["yard_steam"], col)
        det.add_thatch_shed(f"FoundryShed_{idx}", fx - 8.2, fy - 1.5, gz - 0.2, 9.5, 5.6, 3.4, mats, col, roof_type='shed')
        add_zhou_figure(f"FoundryWorker_{idx}a", fx + 3.4, fy - 2.4, gz, 0.6, mats, col_prp, weapon=None, scale=0.92)
        add_zhou_figure(f"FoundryWorker_{idx}b", fx + 5.2, fy - 1.8, gz, -0.5, mats, col_prp, weapon=None, scale=0.92)
    det.add_thatch_shed("FoundryShed_Mid", -22.5, 21.5, max(2.4, valley_z(-22.5, 21.5)) - 0.2, 10.2, 5.4, 3.3, mats, col, roof_type='shed')
    for fi in range(26):
        px = -28.0 + fi * 0.92; py = 20.5 + math.sin(fi * 0.35) * 1.8
        lib.add_cyl(f"YardFence_{fi}", px, py, valley_z(px, py) - 0.2, valley_z(px, py) + 1.45, 0.07, 0.055, 5, mats["planks"], col_prp)

    # 8. 右后方宏大 24m 青灰峭壁 + 112m 绵延王城夯土城垣 + 4 座古灰瓦望楼（含最右缘第 4 座！）+ 超宏伟重檐明堂大殿 + 6 面飘展长旌旗 + 第 3 道黑烟！
    # （精准推远至 Y=86 并微左移 cx_s=-22，让整座明堂大殿与第 4 座右角望楼、顶部阴云天空全部舒展入镜！）
    cx_s = -22.0
    cy_base = 86.0
    cz_wall = 22.8
    cliff_base = t_cliff if t_cliff[0] else t_rocks
    for idx, (cx, cy, cz, sz, rz, sxyz) in enumerate((
        (0,   76,  8.5, 34.0, 0.2, (1.3, 0.9, 1.35)),
        (22,  75,  9.5, 38.0, 1.1, (1.3, 0.9, 1.35)),
        (46,  75, 10.2, 39.0, 2.3, (1.3, 0.9, 1.35)),
        (70,  76,  9.8, 38.0, 0.6, (1.3, 0.9, 1.35)),
        (94,  77,  9.5, 37.0, 1.8, (1.3, 0.9, 1.30)),
        (114, 78,  9.2, 36.0, 2.9, (1.3, 0.9, 1.30)),
        (30,  80, 15.5, 28.0, 3.1, (1.3, 0.8, 1.15)),
        (56,  80, 16.0, 30.0, 1.4, (1.3, 0.8, 1.15)),
        (82,  81, 15.8, 30.0, 2.2, (1.3, 0.8, 1.15)),
    )):
        place_cc0(cliff_base if idx % 2 == 0 else t_rocks, f"RoyalCliffScan_{idx}", (cx + cx_s, cy, cz), target_size=sz, rot_z=rz, scale_xyz=sxyz, col=col_nat)

    lib.add_tapered_terrace("Royal_StoneSkirt", -2 + cx_s, 118 + cx_s, cy_base - 1.5, cy_base + 12.5, 17.5, cz_wall + 0.6, 0.8, mats["stone_blocks"], col, uv=0.28)
    rw = lib.add_tapered_terrace("Royal_CitadelWall", 0 + cx_s, 118 + cx_s, cy_base, cy_base + 12.0, cz_wall, cz_wall + 8.6, 1.1, mats["rammed_earth"], col, uv=0.28)
    apply_weathering(rw, strength=0.07, subdiv=2)
    for mx in range(1, 116, 3):
        lib.add_box(f"RoyalMerlon_{mx}", mx + cx_s - 0.85, mx + cx_s + 0.85, cy_base + 1.0, cy_base + 2.1, cz_wall + 8.5, cz_wall + 9.75, mats["rammed_earth"], col, bevel=0.05, uv=0.28)
    for bx in (10, 42, 74, 102):
        bast = lib.add_tapered_terrace(f"Royal_Bastion_{bx}", bx + cx_s - 4.4, bx + cx_s + 4.4, cy_base - 2.6, cy_base + 3.6, cz_wall - 2.2, cz_wall + 9.0, 0.70, mats["rammed_earth"], col, uv=0.28)
        apply_weathering(bast, strength=0.06, subdiv=2)

    # 3 座望楼 + 中央宏大明堂（最右缘 bx=102 第 4 座望楼完美入镜！）
    for wx, wy, wz in ((10, cy_base + 0.8, cz_wall + 9.0), (24, cy_base + 12.0, cz_wall + 9.2), (102, cy_base + 0.8, cz_wall + 9.0)):
        wx_s = wx + cx_s
        lib.add_box(f"RTowerDeck_{wx}", wx_s - 4.4, wx_s + 4.4, wy - 3.8, wy + 3.8, wz, wz + 0.70, mats["planks"], col)
        lib.add_box(f"RTowerRail_{wx}", wx_s - 4.3, wx_s + 4.3, wy - 3.7, wy + 3.7, wz + 0.70, wz + 1.65, mats["planks"], col)
        for px in (wx_s - 3.5, wx_s, wx_s + 3.5):
            for py in (wy - 3.1, wy + 3.1):
                lib.add_cyl(f"RTowerP_{wx}_{px:.0f}_{py:.0f}", px, py, wz + 0.65, wz + 4.9, 0.30, 0.25, 8, mats["planks"], col)
        add_detailed_tiled_roof(f"RTowerRoof_{wx}", wx_s, wy, wz + 4.75, 12.8, 11.6, 3.2, mats, col)

    # 巍峨双层重檐王城明堂正殿（完整舒展于右上天空，顶部留足阴云呼吸感！）
    mh_z = cz_wall + 8.6
    mh_y = cy_base + 22.0
    lib.add_tapered_terrace("RoyalHall_Plinth", 34 + cx_s, 82 + cx_s, mh_y - 12, mh_y + 14, mh_z, mh_z + 3.6, 1.4, mats["rammed_earth"], col, uv=0.28)
    lib.add_box("RoyalHall_Core1", 39 + cx_s, 77 + cx_s, mh_y - 7, mh_y + 9, mh_z + 3.6, mh_z + 10.4, mats["dark_void"], col)
    for px in range(37, 80, 4):
        lib.add_cyl(f"RH_Col1_{px}", px + cx_s, mh_y - 9.2, mh_z + 3.6, mh_z + 10.8, 0.42, 0.34, 8, mats["planks"], col)
    lib.add_box("RH_Architrave1", 36.5 + cx_s, 79.5 + cx_s, mh_y - 9.8, mh_y - 8.2, mh_z + 9.6, mh_z + 10.8, mats["planks"], col)
    add_detailed_tiled_roof("RoyalHall_Roof1", 58 + cx_s, mh_y + 1, mh_z + 10.7, 52.0, 28.0, 4.5, mats, col)
    lib.add_box("RoyalHall_Core2", 44 + cx_s, 72 + cx_s, mh_y - 5, mh_y + 7, mh_z + 14.2, mh_z + 18.0, mats["dark_void"], col)
    for px in range(42, 75, 4):
        lib.add_cyl(f"RH_Col2_{px}", px + cx_s, mh_y - 6.0, mh_z + 14.2, mh_z + 18.2, 0.32, 0.26, 8, mats["planks"], col)
    add_detailed_tiled_roof("RoyalHall_Roof2", 58 + cx_s, mh_y + 1, mh_z + 18.1, 40.0, 21.5, 5.4, mats, col)

    for fx, fy in ((22, cy_base + 2), (29, cy_base + 3), (84, cy_base + 3), (90, cy_base + 2), (96, cy_base + 2)):
        add_zhou_banner_pole(f"CitadelBanner_{fx}", fx + cx_s, fy, cz_wall + 8.6, 13.0, mats, col)
    add_dramatic_foundry_smoke("Citadel_BgSmoke", 22.0 + cx_s, cy_base + 18.0, cz_wall + 9.5, h=22.0, r0=2.2, drift=(-18.0, 4.0), mat_core=mats["smoke_distant"], mat_upper=mats["smoke_distant"], col=col)

    # 9. 100% 真实 3D 扫描植被与苔石岩坎（左前景垂枝框景大树 + 桥后湖湾孤树 + 右外墙繁茂大树 + 三重远山浓密雾林！）
    rng = random.Random(2035)
    tree_pool = [t for t in (t_tree1, t_tree2, t_tree_s) if t[0]]
    if tree_pool:
        hero_trees = [
            # 1:1 参考图最左侧探入画面的巨大苍老框景大树！
            (t_tree2, (-35.5, -21.5, max(1.6, valley_z(-35.5, -21.5)) - 0.6), 19.5, 0.5),
            (t_tree1, (-42.0, -14.0, max(2.0, valley_z(-42.0, -14.0)) - 0.6), 17.5, 2.2),
            # 桥后开阔内河湖湾对岸标志性孤树（衬托开阔湖湾与高崖纵深！）
            (t_tree2, (9.5,   44.0,  max(0.4, valley_z(9.5,   44.0))  - 0.4), 13.5, 1.3),
            # 右外墙后繁茂垂枝大树群
            (t_tree1, (32.0,   6.0,  max(1.8, valley_z(32.0,   6.0))  - 0.6), 17.0, 2.8),
            (t_tree2, (38.0,  18.0,  max(2.0, valley_z(38.0,  18.0))  - 0.6), 16.0, 0.9),
            (t_tree1, (44.0,  34.0,  max(2.0, valley_z(44.0,  34.0))  - 0.6), 15.5, 1.9),
        ]
        for idx, (tmpl, loc, sz, rz) in enumerate(hero_trees):
            place_cc0(tmpl if tmpl[0] else tree_pool[0], f"HeroCC0Tree_{idx}", loc, target_size=sz, rot_z=rz, col=col_nat)

        # 三重远山连绵森林线（彻底覆盖左后所有山脊线，消除任何裸露绿坡！）
        forest_pts = [
            (-54, -4, 17.5), (-56, 16, 18.5), (-50, 34, 18.0), (-40, 44, 17.0), (-28, 48, 16.5),
            (-16, 52, 16.0), (-6, 56, 15.5),  (-62, 42, 22.0), (-52, 54, 22.0), (-42, 58, 21.0),
            (-32, 62, 20.5), (-22, 66, 20.0), (-12, 68, 19.5), (-2, 70, 19.0),  (-74, 52, 26.0),
            (-64, 66, 26.0), (-50, 74, 25.5), (-36, 78, 25.0), (-22, 82, 24.5), (-8, 86, 24.0),
            (-82, 72, 30.0), (-68, 86, 30.0), (-52, 94, 29.0), (-34, 98, 28.5), (-16, 102, 28.0),
            (0,  106, 27.0), (-76, 105, 34.0),(-56, 114, 34.0),(-34, 118, 33.0),(-14, 122, 32.0),
            (-66, 28, 22.0), (-72, 38, 24.0), (-82, 46, 26.0), (-88, 58, 28.0), (-94, 70, 30.0),
            (-78, 24, 22.0), (-86, 34, 25.0), (-60, 12, 19.5), (-70, 16, 21.0),
            (32, 46, 14.5),  (42, 52, 15.5),  (22, 56, 13.5),
        ]
        for idx, (tx, ty, sz) in enumerate(forest_pts):
            tz = valley_z(tx, ty) - 0.8
            place_cc0(tree_pool[idx % len(tree_pool)], f"ForestTree_{idx}", (tx, ty, tz), target_size=sz, rot_z=rng.uniform(0, math.tau), col=col_nat)

    # 贴合 24m 悬崖面的岩缝灌木群
    shrub_pool = [t for t in (t_shrub, t_fern) if t[0]]
    if shrub_pool:
        for idx in range(36):
            sx = rng.uniform(-16.0, 115.0)
            sy = rng.uniform(65.0, 76.0)
            ramp_x = max(0.0, min(1.0, (sx + 22.0) / 18.0))
            ramp_y = max(0.0, min(1.0, (sy - 62.0) / 16.0))
            sz = -2.0 + (ramp_x ** 0.65) * (ramp_y ** 0.56) * 24.8 - 0.45
            place_cc0(shrub_pool[idx % len(shrub_pool)], f"CliffShrub_{idx}", (sx, sy, sz), target_size=rng.uniform(4.2, 7.6), rot_z=rng.uniform(0, math.tau), col=col_nat)

    # 前景左右岸突出层叠苔石崖坎（1:1 参考图左下角与右下角台阶旁标志性苔石岩堆！）
    rock_pool = [t for t in (t_mrock, t_boulder, t_rocks) if t[0]]
    if rock_pool:
        for idx, (rx, ry, sz) in enumerate((
            # 左前层叠巨岩崖坎
            (-26.5, -24.5, 6.2), (-23.0, -21.0, 5.4), (-29.5, -21.5, 5.8), (-20.0, -16.5, 4.2),
            (-16.5, -11.5, 3.2), (-24.5, -28.0, 5.2),
            # 右前石阶左侧突出苔石巨岩坎（紧贴底缘水面！）
            (11.8, -24.8, 5.6), (13.8, -28.2, 6.4), (10.5, -20.5, 3.8), (11.2, -15.5, 3.0), (13.5, -11.8, 2.6),
        )):
            rz = max(-0.2, valley_z(rx, ry) - 0.35)
            place_cc0(rock_pool[idx % len(rock_pool)], f"ForeRock_{idx}", (rx, ry, rz), target_size=sz, rot_z=rng.uniform(0, math.tau), col=col_nat)

    # 河岸高密度草丛与蕨类（严格离河岸 > 1.6m & gz > 0.32m，河面中央 100% 干净！）
    fol_pool = [t for t in (t_grass, t_fern) if t[0]]
    if fol_pool:
        placed = 0
        for _ in range(360):
            if placed >= 110: break
            side = -1 if placed < 66 else 1
            gy = rng.uniform(-38.0, -6.0)
            cx_r = river_center_x(gy); hw_r = river_half_width(gy)
            gx = (cx_r - hw_r - rng.uniform(1.6, 15.0)) if side < 0 else (cx_r + hw_r + rng.uniform(1.6, 8.0))
            gz = valley_z(gx, gy)
            if gz < 0.32: continue
            place_cc0(fol_pool[placed % len(fol_pool)], f"BankGrass_{placed}", (gx, gy, gz - 0.05), target_size=rng.uniform(1.3, 2.6), rot_z=rng.uniform(0, math.tau), col=col_nat)
            placed += 1

    # 岸线成排高茂芦苇草丛（参考图底左、底中、底右水岸标志性长芦苇！）
    reed_pts = []
    for side in (-1, 1):
        for gy in (-35.0, -31.0, -27.0, -23.0, -19.0, -15.0):
            cx_r = river_center_x(gy); hw_r = river_half_width(gy)
            rx = cx_r + side * (hw_r + 1.15)
            rz = max(0.14, valley_z(rx, gy) - 0.06)
            reed_pts.append((rx, gy, rz, 30, 1.65))
    det.add_reed_clumps("River_Reeds", reed_pts, mats, col_nat, seed=77)

    # 10. 【1:1 原画终极史诗东南 30° 高位大纵深广角机位（上下左右四边黄金比例零裁切！）】
    cd = bpy.data.cameras.new("Cam_Z01_V15")
    cd.lens = 21.8
    cd.clip_start = 0.2
    cd.clip_end = 2000.0
    co = bpy.data.objects.new("Cam_Z01_V15", cd)
    co.location = Vector((26.8, -46.5, 17.6))
    co.rotation_euler = (Vector((-1.5, 12.0, 11.2)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(co)
    scene.camera = co

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(ZONES_DIR, "Z01_南郭水关与夯土双阙.blend")
    jpg_path   = os.path.join(ZONES_DIR, "Z01_南郭水关与夯土双阙.jpg")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z01 v14 Monumental Epic Scale + Full Details rendered: {jpg_path}")


if __name__ == "__main__":
    build_Z01_v14()
