# -*- coding: utf-8 -*-
"""
Z04 护坊运铜石埠码头 · v2 电影级 3A 写实 1:1 终极精雕版
针对 v1 实渲逐像素诊治并完成 7 项核心升级，全面对齐 Z01 v15 电影级写实标杆：
1. 【22.0mm 广角黄金全收机位】：100% 完整收入前景主力木货船翘首船身、右下角苔石方座之上的西周青铜燃炭大鼎、
   右侧茅草货棚与守卫，左岸退后巨树露出开阔泥泞碎石滩与水洼反光！
2. 【彻底升级所有人物为雕塑级褶皱麻衣/扎甲人物】：圆润溜肩、竖向垂褶麻袍、腰带、交领、宽松袍袖，
   跳板上双力夫（左戴斗笠）面对面合力传递青铜/青石重料块！
3. 【铁木笼框暖琥珀吊灯 + 实拍编织粗麻绳】：告别发白塑料方块灯与发白圆棒绳！
4. 【真实微浪漕运河水 + 温暖旧木船壳 + 蓬松金黄茅草货棚】：增强双尺度微风水面涟漪、提亮风化木板船壳与茅草棚顶！
5. 【焦黑烟熏炼铜竖炉烈焰浓烟】：深暗耐火石泥炉身 + 炉底/炉口真实跃动火舌 + 滚滚冲天炭灰浓烟！
6. 【右上雄浑阶梯夯土大城垣】：拆分为三段错落收分马面墩台与风化女墙垛口，配台沿野草与木脚手架，磅礴沧桑！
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


_DISP_WALL = None
def get_wall_disp():
    global _DISP_WALL
    if _DISP_WALL is None:
        t = bpy.data.textures.new("M02_Z04_WallDispV2", type='VORONOI')
        t.noise_scale = 0.72
        _DISP_WALL = t
    return _DISP_WALL


_DISP_CLAY = None
def get_clay_disp():
    global _DISP_CLAY
    if _DISP_CLAY is None:
        t = bpy.data.textures.new("M02_Z04_ClayDispV2", type='CLOUDS')
        t.noise_scale = 0.24; t.noise_depth = 5
        _DISP_CLAY = t
    return _DISP_CLAY


_DISP_CLOTH = None
def get_cloth_disp():
    global _DISP_CLOTH
    if _DISP_CLOTH is None:
        t = bpy.data.textures.new("M02_Z04_ClothDispV2", type='CLOUDS')
        t.noise_scale = 0.14; t.noise_depth = 4
        _DISP_CLOTH = t
    return _DISP_CLOTH


def apply_weathering(obj, strength=0.04, subdiv=2, tex=None):
    if not obj or obj.type != 'MESH': return
    sub = obj.modifiers.new("SubdivW", 'SUBSURF')
    sub.subdivision_type = 'SIMPLE'; sub.levels = subdiv; sub.render_levels = subdiv
    disp = obj.modifiers.new("DisplaceW", 'DISPLACE')
    disp.texture = tex if tex else get_clay_disp()
    disp.texture_coords = 'GLOBAL'; disp.strength = strength; disp.mid_level = 0.5


def add_safe_point_light(name, loc, energy, color, radius, col):
    ld = bpy.data.lights.new(name, type='POINT')
    ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_transmission = False
    lo.visible_volume_scatter = False
    col.objects.link(lo)
    return lo


# ==============================================================================
# 阴天水岸晨雾电影光照 + Blender 5.1 Mist Pass & Fog Glow
# ==============================================================================
def setup_z04_lighting_and_comp(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z04_WorldV2")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.52

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(135.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.22; hsv.inputs["Value"].default_value = 0.96
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.28; tint.inputs[7].default_value = (0.72, 0.76, 0.76, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6]); nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.72, 0.76, 0.76, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z04_OvercastSun", type='SUN')
    sd.energy = 1.18; sd.color = (0.94, 0.96, 0.97); sd.angle = math.radians(52.0)
    so = bpy.data.objects.new("Z04_OvercastSun", sd)
    so.rotation_euler = (math.radians(48), math.radians(-18), math.radians(-26))
    scene.collection.objects.link(so)

    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 20.0; world.mist_settings.depth = 92.0; world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z04_CompV2", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")

    m_mul = ng.nodes.new("ShaderNodeMath"); m_mul.operation = 'MULTIPLY'; m_mul.inputs[1].default_value = 0.88
    ng.links.new(rl.outputs["Mist"], m_mul.inputs[0])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs[7].default_value = (0.76, 0.79, 0.79, 1.0)
    ng.links.new(m_mul.outputs["Value"], mix.inputs["Factor"]); ng.links.new(rl.outputs["Image"], mix.inputs[6])

    final_out = mix.outputs[2]
    try:
        glare = ng.nodes.new("CompositorNodeGlare")
        if "Type" in glare.inputs: glare.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in glare.inputs: glare.inputs["Threshold"].default_value = 1.50
        if "Strength" in glare.inputs: glare.inputs["Strength"].default_value = 0.26
        if "Size" in glare.inputs: glare.inputs["Size"].default_value = 0.65
        ng.links.new(mix.outputs[2], glare.inputs["Image"])
        final_out = glare.outputs["Image"]
    except Exception:
        pass

    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    gout = ng.nodes.new("NodeGroupOutput")
    ng.links.new(final_out, gout.inputs["Image"])
    scene.view_settings.exposure = 0.16


# ==============================================================================
# 世界坐标 BOX 投影 2K 实拍 PBR 着色器矩阵 v2
# ==============================================================================
def _add_box_tex(nt, img_path, cs, vec_out, blend=0.25):
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = lib.load_img(img_path, cs)
    im.projection = 'BOX'; im.projection_blend = blend
    nt.links.new(vec_out, im.inputs["Vector"])
    return im


def make_muddy_shore_mat():
    m = bpy.data.materials.new("Z04_MuddyShoreV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Specular IOR Level"].default_value = 0.38
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"]); nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])

    d_md = os.path.join(lib.TEX_AAA, "brown_mud_02"); d_mr = os.path.join(lib.TEX_AAA, "brown_mud_rocks_01")
    a_m = _add_box_tex(nt, os.path.join(d_md, "Diffuse.jpg"), 'sRGB', mp1.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(d_mr, "Diffuse.jpg"), 'sRGB', mp2.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix"); mix0.data_type = 'RGBA'; mix0.inputs["Factor"].default_value = 0.52
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6]); nt.links.new(a_r.outputs["Color"], mix0.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.44; hsv.inputs["Value"].default_value = 0.46
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.72, 0.64, 0.50, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    mr_w = nt.nodes.new("ShaderNodeMapRange"); mr_w.clamp = True
    mr_w.inputs["From Min"].default_value = 0.25; mr_w.inputs["From Max"].default_value = 0.85
    mr_w.inputs["To Min"].default_value = 0.14; mr_w.inputs["To Max"].default_value = 0.86
    nt.links.new(sep_p.outputs["Z"], mr_w.inputs["Value"]); nt.links.new(mr_w.outputs["Result"], bsdf.inputs["Roughness"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.1
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.65; bp.inputs["Distance"].default_value = 0.035
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_canal_water_mat():
    """真实微浪浑浊漕河水：强化风吹细浪凹凸 + 深绿褐浑水基色 + 真实菲涅耳倒影！"""
    m = bpy.data.materials.new("Z04_CanalWaterV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.044, 0.054, 0.038, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.068
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.56
    bsdf.inputs["Coat Weight"].default_value = 0.88
    bsdf.inputs["Coat Roughness"].default_value = 0.035
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (2.0, 0.65, 1.0)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (6.2, 2.4, 1.0)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"]); nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 7.0
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 5.5; n2.inputs["Detail"].default_value = 9.0
    nt.links.new(mp1.outputs["Vector"], n1.inputs["Vector"]); nt.links.new(mp2.outputs["Vector"], n2.inputs["Vector"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.095; b1.inputs["Distance"].default_value = 0.020
    nt.links.new(n1.outputs["Fac"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.048; b2.inputs["Distance"].default_value = 0.010
    nt.links.new(n2.outputs["Fac"], b2.inputs["Height"]); nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wharf_stone_mat():
    m = bpy.data.materials.new("Z04_WharfStoneV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Specular IOR Level"].default_value = 0.34
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.58, 0.58, 0.58)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_ms = os.path.join(lib.TEX_AAA, "mossy_stone_wall")
    a_s = _add_box_tex(nt, os.path.join(d_ms, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.42; hsv.inputs["Value"].default_value = 0.62
    nt.links.new(a_s.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.76, 0.80, 0.72, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    mr_wl = nt.nodes.new("ShaderNodeMapRange"); mr_wl.clamp = True
    mr_wl.inputs["From Min"].default_value = 0.28; mr_wl.inputs["From Max"].default_value = 0.82
    mr_wl.inputs["To Min"].default_value = 0.46; mr_wl.inputs["To Max"].default_value = 1.0
    nt.links.new(sep_p.outputs["Z"], mr_wl.inputs["Value"])
    mix_wl = nt.nodes.new("ShaderNodeMix"); mix_wl.data_type = 'RGBA'; mix_wl.blend_type = 'MULTIPLY'; mix_wl.inputs["Factor"].default_value = 0.85
    nt.links.new(tint.outputs[2], mix_wl.inputs[6]); nt.links.new(mr_wl.outputs["Result"], mix_wl.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.85
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(mix_wl.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    mr_r = nt.nodes.new("ShaderNodeMapRange"); mr_r.clamp = True
    mr_r.inputs["From Min"].default_value = 0.28; mr_r.inputs["From Max"].default_value = 0.82
    mr_r.inputs["To Min"].default_value = 0.24; mr_r.inputs["To Max"].default_value = 0.78
    nt.links.new(sep_p.outputs["Z"], mr_r.inputs["Value"]); nt.links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_s.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.58; bp.inputs["Distance"].default_value = 0.03
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_rammed_earth_wall_mat():
    m = bpy.data.materials.new("Z04_ZhouRammedEarthV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Specular IOR Level"].default_value = 0.14; bsdf.inputs["Roughness"].default_value = 0.92
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.34, 0.34, 0.52)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks"); d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    mix0 = nt.nodes.new("ShaderNodeMix"); mix0.data_type = 'RGBA'; mix0.inputs["Factor"].default_value = 0.45
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6]); nt.links.new(a_c.outputs["Color"], mix0.inputs[7])

    mp_str = nt.nodes.new("ShaderNodeMapping"); mp_str.inputs["Scale"].default_value = (0.05, 0.05, 2.5)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise"); ns_str.inputs["Scale"].default_value = 1.6; ns_str.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.28; cr_str.color_ramp.elements[0].color = (0.58, 0.48, 0.34, 1.0)
    cr_str.color_ramp.elements[1].position = 0.74; cr_str.color_ramp.elements[1].color = (1.06, 0.92, 0.72, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.46; hsv.inputs["Value"].default_value = 0.60
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'; mix_c.blend_type = 'MULTIPLY'; mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6]); nt.links.new(cr_str.outputs["Color"], mix_c.inputs[7])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.4
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.72; b1.inputs["Distance"].default_value = 0.06
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.54; b2.inputs["Distance"].default_value = 0.04
    nt.links.new(ns_str.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"]); nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_copper_ingot_mat():
    m = bpy.data.materials.new("Z04_CopperIngotV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.55; bsdf.inputs["Roughness"].default_value = 0.62
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.4, 2.4, 2.4)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_rs = os.path.join(lib.TEX_AAA, "rust_coarse_01"); d_gr = os.path.join(lib.TEX_AAA, "green_metal_rust")
    a_rs = _add_box_tex(nt, os.path.join(d_rs, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_gr = _add_box_tex(nt, os.path.join(d_gr, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv_r = nt.nodes.new("ShaderNodeHueSaturation"); hsv_r.inputs["Saturation"].default_value = 0.78; hsv_r.inputs["Value"].default_value = 0.48
    nt.links.new(a_rs.outputs["Color"], hsv_r.inputs["Color"])
    tint_r = nt.nodes.new("ShaderNodeMix"); tint_r.data_type = 'RGBA'; tint_r.blend_type = 'MULTIPLY'
    tint_r.inputs["Factor"].default_value = 0.80; tint_r.inputs[7].default_value = (0.78, 0.38, 0.24, 1.0)
    nt.links.new(hsv_r.outputs["Color"], tint_r.inputs[6])
    hsv_g = nt.nodes.new("ShaderNodeHueSaturation"); hsv_g.inputs["Saturation"].default_value = 0.62; hsv_g.inputs["Value"].default_value = 0.46
    nt.links.new(a_gr.outputs["Color"], hsv_g.inputs["Color"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 7.5; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.46; cr.color_ramp.elements[0].color = (0,0,0,1)
    cr.color_ramp.elements[1].position = 0.68; cr.color_ramp.elements[1].color = (0.72,0.72,0.72,1)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    nt.links.new(cr.outputs["Color"], mix_c.inputs["Factor"])
    nt.links.new(tint_r.outputs[2], mix_c.inputs[6]); nt.links.new(hsv_g.outputs["Color"], mix_c.inputs[7])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.32
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_rs.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.48; bp.inputs["Distance"].default_value = 0.012
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    m = bpy.data.materials.new("Z04_ThatchV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Specular IOR Level"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns_uv = nt.nodes.new("ShaderNodeTexNoise"); ns_uv.inputs["Scale"].default_value = 1.1; ns_uv.inputs["Detail"].default_value = 3.0
    nt.links.new(geom.outputs["Position"], ns_uv.inputs["Vector"])
    mix_uv = nt.nodes.new("ShaderNodeMix"); mix_uv.data_type = 'VECTOR'; mix_uv.inputs["Factor"].default_value = 0.08
    nt.links.new(tc.outputs["UV"], mix_uv.inputs[4]); nt.links.new(ns_uv.outputs["Color"], mix_uv.inputs[5])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.pi*0.5); mp.inputs["Scale"].default_value = (1.6, 2.0, 1.0)
    nt.links.new(mix_uv.outputs[1], mp.inputs["Vector"])
    d_rd = os.path.join(lib.TEX_AAA, "reed_roof_04")
    a_r = nt.nodes.new("ShaderNodeTexImage"); a_r.image = lib.load_img(os.path.join(d_rd, "Diffuse.jpg"), 'sRGB')
    n_r = nt.nodes.new("ShaderNodeTexImage"); n_r.image = lib.load_img(os.path.join(d_rd, "nor_gl.jpg"), 'Non-Color')
    r_r = nt.nodes.new("ShaderNodeTexImage"); r_r.image = lib.load_img(os.path.join(d_rd, "Rough.jpg"), 'Non-Color')
    for im in (a_r, n_r, r_r): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.56; hsv.inputs["Value"].default_value = 0.74
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (0.84, 0.72, 0.48, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6]); nt.links.new(tint.outputs[2], bsdf.inputs["Base Color"])
    r_add = nt.nodes.new("ShaderNodeMath"); r_add.operation = 'ADD'; r_add.use_clamp = True; r_add.inputs[1].default_value = 0.28
    nt.links.new(r_r.outputs["Color"], r_add.inputs[0]); nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.65
    nt.links.new(n_r.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_woven_hemp_mat(name, base_rgb, dark_rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94; bsdf.inputs["Specular IOR Level"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.0, 4.0, 4.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_tx = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 7.0; ns.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (base_rgb[0], base_rgb[1], base_rgb[2], 1.0)
    mix_c.inputs[7].default_value = (dark_rgb[0], dark_rgb[1], dark_rgb[2], 1.0)
    nt.links.new(ns.outputs["Fac"], mix_c.inputs["Factor"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_tx.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.46; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_lamellar_armor_mat():
    m = bpy.data.materials.new("Z04_LamellarArmorV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.48; bsdf.inputs["Roughness"].default_value = 0.56
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w_z = nt.nodes.new("ShaderNodeTexWave"); w_z.wave_type = 'BANDS'; w_z.bands_direction = 'Z'; w_z.inputs["Scale"].default_value = 26.0
    w_x = nt.nodes.new("ShaderNodeTexWave"); w_x.wave_type = 'BANDS'; w_x.bands_direction = 'X'; w_x.inputs["Scale"].default_value = 18.0
    nt.links.new(tc.outputs["Object"], w_z.inputs["Vector"]); nt.links.new(tc.outputs["Object"], w_x.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(w_z.outputs["Fac"], mul.inputs[0]); nt.links.new(w_x.outputs["Fac"], mul.inputs[1])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (0.075, 0.058, 0.044, 1.0); mix_c.inputs[7].default_value = (0.19, 0.145, 0.105, 1.0)
    nt.links.new(mul.outputs["Value"], mix_c.inputs["Factor"]); nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.65; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(mul.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wispy_flame(strength=15.5):
    m = bpy.data.materials.new(f"Z04_WispyFlameV2_{strength:.0f}")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], sub.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; nt.links.new(sub.outputs["Value"], ab.inputs[0])
    dx = nt.nodes.new("ShaderNodeMath"); dx.operation = 'MULTIPLY'; dx.inputs[1].default_value = 2.0
    nt.links.new(ab.outputs["Value"], dx.inputs[0])
    invx = nt.nodes.new("ShaderNodeMath"); invx.operation = 'SUBTRACT'; invx.inputs[0].default_value = 1.0; invx.use_clamp = True
    nt.links.new(dx.outputs["Value"], invx.inputs[1])
    invy = nt.nodes.new("ShaderNodeMath"); invy.operation = 'SUBTRACT'; invy.inputs[0].default_value = 1.0; invy.use_clamp = True
    nt.links.new(sep.outputs["Y"], invy.inputs[1])
    base = nt.nodes.new("ShaderNodeMath"); base.operation = 'MULTIPLY'
    nt.links.new(invx.outputs["Value"], base.inputs[0]); nt.links.new(invy.outputs["Value"], base.inputs[1])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6.5; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    fl = nt.nodes.new("ShaderNodeMath"); fl.operation = 'MULTIPLY'
    nt.links.new(base.outputs["Value"], fl.inputs[0]); nt.links.new(ns.outputs["Fac"], fl.inputs[1])
    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.14; cr_a.color_ramp.elements[0].color = (0,0,0,1)
    cr_a.color_ramp.elements[1].position = 0.44; cr_a.color_ramp.elements[1].color = (1,1,1,1)
    nt.links.new(fl.outputs["Value"], cr_a.inputs["Fac"])
    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.15; cr_c.color_ramp.elements[0].color = (0.78, 0.08, 0.005, 1.0)
    e1 = cr_c.color_ramp.elements.new(0.50); e1.color = (1.0, 0.36, 0.02, 1.0)
    cr_c.color_ramp.elements[1].position = 0.88; cr_c.color_ramp.elements[1].color = (1.0, 0.74, 0.20, 1.0)
    nt.links.new(fl.outputs["Value"], cr_c.inputs["Fac"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nt.links.new(cr_c.outputs["Color"], em.inputs["Color"])
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr_a.outputs["Color"], ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1]); nt.links.new(em.outputs["Emission"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m


def make_glowing_embers(strength=9.5, threshold=0.58):
    m = bpy.data.materials.new(f"Z04_EmbersV2_{strength:.0f}")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.032, 0.028, 0.026, 1.0); bsdf.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 12.0; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = threshold; cr.color_ramp.elements[0].color = (0,0,0,1)
    e1 = cr.color_ramp.elements.new(min(0.92, threshold + 0.16)); e1.color = (0.88, 0.14, 0.01, 1.0)
    cr.color_ramp.elements[1].position = min(0.98, threshold + 0.30); cr.color_ramp.elements[1].color = (1.0, 0.46, 0.05, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_vol_smoke(name, col_rgb=(0.76, 0.80, 0.82), dens=0.35, dark_absorb=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (col_rgb[0], col_rgb[1], col_rgb[2], 1.0)
    vol.inputs["Anisotropy"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, -1); mp.inputs["Scale"].default_value = (2, 2, 2)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'QUADRATIC_SPHERE'
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.45; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.34; cr.color_ramp.elements[0].color = (0,0,0,1)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1,1,1,1)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(gr.outputs["Fac"], m1.inputs[0]); nt.links.new(cr.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = dens
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(m2.outputs["Value"], vol.inputs["Density"])
    if dark_absorb > 0.0:
        ab = nt.nodes.new("ShaderNodeVolumeAbsorption")
        ab.inputs["Color"].default_value = (0.09, 0.09, 0.10, 1.0)
        m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = dark_absorb
        nt.links.new(m1.outputs["Value"], m3.inputs[0]); nt.links.new(m3.outputs["Value"], ab.inputs["Density"])
        add_s = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(vol.outputs["Volume"], add_s.inputs[0]); nt.links.new(ab.outputs["Volume"], add_s.inputs[1])
        nt.links.new(add_s.outputs["Shader"], out.inputs["Volume"])
    else:
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_lantern_glow_mat():
    m = bpy.data.materials.new("Z04_LanternGlowV2")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.56, 0.16, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.48, 0.10, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.2
    return m


def make_simple_mat(name, rgba, rough=0.78, spec=0.22):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


# ==============================================================================
# CC0 3D 扫描资产加载
# ==============================================================================
def _desaturate_foliage_materials(objs, sat=0.46, val=0.72, tint=None):
    seen = set()
    for o in objs:
        if not o or not o.data or not hasattr(o.data, "materials"): continue
        for mat in o.data.materials:
            if not mat or mat.name in seen or not mat.use_nodes: continue
            seen.add(mat.name)
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not bsdf: continue
            inp = bsdf.inputs["Base Color"]
            if inp.is_linked:
                src = inp.links[0].from_socket; nt.links.remove(inp.links[0])
                hsv = nt.nodes.new("ShaderNodeHueSaturation")
                hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
                nt.links.new(src, hsv.inputs["Color"])
                if tint:
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                    mx.inputs["Factor"].default_value = 0.45; mx.inputs[7].default_value = tint
                    nt.links.new(hsv.outputs["Color"], mx.inputs[6]); nt.links.new(mx.outputs[2], inp)
                else:
                    nt.links.new(hsv.outputs["Color"], inp)


def load_gltf_template(folder_name, col_hidden, center_single=False, foliage_sat=None, foliage_tint=None):
    folder = os.path.join(CC0_DIR, folder_name)
    if not os.path.isdir(folder): return [], 1.0
    gltfs = [f for f in os.listdir(folder) if f.endswith(".gltf") or f.endswith(".glb")]
    if not gltfs: return [], 1.0
    path = os.path.join(folder, gltfs[0])
    before = set(bpy.data.objects)
    try:
        bpy.ops.import_scene.gltf(filepath=path)
    except Exception:
        return [], 1.0
    new_objs = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in new_objs if o.type == 'MESH']
    if not mesh_objs: return [], 1.0
    if center_single:
        mesh_objs = mesh_objs[:3]
        for o in mesh_objs: o.parent = None; o.location = (0.0, 0.0, 0.0)
    if foliage_sat is not None:
        _desaturate_foliage_materials(mesh_objs, sat=foliage_sat, val=0.72, tint=foliage_tint)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(b) for o in mesh_objs for b in o.bound_box]
    mins = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    maxs = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    native_max = max(0.05, max(maxs.x - mins.x, maxs.y - mins.y, maxs.z - mins.z))
    for o in new_objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        if o in mesh_objs: col_hidden.objects.link(o)
    print(f"[CC0] Loaded {folder_name}: {len(mesh_objs)} meshes, native_max={native_max:.2f}m")
    return mesh_objs, native_max


def place_cc0(template_pair, name, loc, target_size=1.0, rot_z=0.0, scale_xyz=(1.0, 1.0, 1.0), col=None):
    meshes, native_max = template_pair
    if not meshes: return None
    s = target_size / native_max
    parent = bpy.data.objects.new(name, None)
    parent.location = loc; parent.rotation_euler = (0, 0, rot_z)
    parent.scale = (s * scale_xyz[0], s * scale_xyz[1], s * scale_xyz[2])
    col.objects.link(parent)
    for idx, tmpl in enumerate(meshes):
        inst = bpy.data.objects.new(f"{name}_m{idx}", tmpl.data)
        inst.matrix_local = tmpl.matrix_world.copy(); inst.parent = parent
        col.objects.link(inst)
    return parent


# ==============================================================================
# 河床、左岸泥滩、漕运河面与远景跨河木石拱桥
# ==============================================================================
def add_river_and_muddy_shore(mats, col):
    bm = bmesh.new(); nx, ny = 68, 76; grid = []
    for iy in range(ny + 1):
        v = iy / ny; y = -18.0 + (v ** 1.30) * 108.0; row = []
        for ix in range(nx + 1):
            u = ix / nx; x = -22.0 + u * 46.0
            rcx = -2.8 - max(0.0, y - 8.0) * 0.14
            if x < rcx - 2.6:
                d = (rcx - 2.6) - x
                z = 0.28 + min(2.2, d * 0.22) + math.sin(x*1.2 + y*0.9)*0.10 + math.cos(x*2.9 - y*2.1)*0.05
            elif x < rcx + 3.4:
                t = (x - (rcx - 2.6)) / 6.0
                z = 0.28 - math.sin(t * math.pi) * 0.95
            else:
                z = 0.10
            if y > 50.0:
                z += (y - 50.0) * 0.14 * (0.6 + 0.4 * math.sin(x * 0.08))
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lib.finalize("Z04_RiverbedAndMudShore", bm, (0, 0, 0), mats["mud_shore"], col, uv=1.0, smooth=True)

    bm_w = bmesh.new(); wx, wy = 24, 60; wgrid = []
    for iy in range(wy + 1):
        y = -17.0 + (iy / wy) * 98.0; rcx = -2.8 - max(0.0, y - 8.0) * 0.14
        row = [bm_w.verts.new((rcx - 4.2 + (ix/wx)*9.2, y, 0.30 + math.sin(ix*0.8 + y*0.5)*0.004)) for ix in range(wx + 1)]
        wgrid.append(row)
    for iy in range(wy):
        for ix in range(wx):
            bm_w.faces.new((wgrid[iy][ix], wgrid[iy][ix+1], wgrid[iy+1][ix+1], wgrid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces[:])
    lib.finalize("Z04_CanalWater", bm_w, (0, 0, 0), mats["water"], col, uv=0.25, smooth=True)

    by = 48.0; rcx = -2.8 - (by - 8.0) * 0.14
    lib.add_box("FarBridge_Deck", rcx - 6.8, rcx + 6.8, by - 1.2, by + 1.2, 2.35, 2.75, mats["timber"], col, bevel=0.05)
    for px in (rcx - 3.6, rcx + 3.6):
        lib.add_box(f"FarBridge_Pier_{px:.1f}", px - 0.55, px + 0.55, by - 1.1, by + 1.1, 0.0, 2.45, mats["wharf_stone"], col)
        for sdir in (-1, 1):
            p0 = Vector((px, by, 1.3)); p1 = Vector((px + sdir*1.6, by, 2.35))
            dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            bm_b = bmesh.new()
            bmesh.ops.create_cone(bm_b, cap_ends=True, segments=6, radius1=0.14, radius2=0.12, depth=dv.length,
                                  matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
            lib.finalize(f"FarBridge_Br_{px:.1f}_{sdir}", bm_b, (0, 0, 0), mats["timber"], col)


# ==============================================================================
# 三级苔石码头驳岸 + 阶梯马面夯土大城垣 + 烟熏烈焰双炼铜竖炉
# ==============================================================================
def _add_flame_cluster(name, parent, loc, scale, mat, col):
    bm_f = bmesh.new(); uv_l = bm_f.loops.layers.uv.verify()
    for fx, fy, sc_f in ((0.0, 0.0, 1.0), (-0.16*scale, 0.05*scale, 0.70), (0.15*scale, -0.04*scale, 0.74)):
        for i in range(4):
            ang = i * math.pi / 4.0 + 0.2 + fx; w = 0.25*scale*sc_f; h = 0.52*scale*sc_f
            dx, dy = math.cos(ang)*w, math.sin(ang)*w
            v0 = bm_f.verts.new((fx-dx, fy-dy, 0)); v1 = bm_f.verts.new((fx+dx, fy+dy, 0))
            v2 = bm_f.verts.new((fx+dx*0.72, fy+dy*0.72, h)); v3 = bm_f.verts.new((fx-dx*0.72, fy-dy*0.72, h))
            f = bm_f.faces.new((v0, v1, v2, v3))
            for lp, uvp in zip(f.loops, [(0,0),(1,0),(1,1),(0,1)]): lp[uv_l].uv = uvp
    mf = bpy.data.meshes.new(name); bm_f.to_mesh(mf); bm_f.free()
    fo = bpy.data.objects.new(name, mf); fo.location = loc; fo.data.materials.append(mat); fo.visible_shadow = False
    if parent: fo.parent = parent
    col.objects.link(fo)
    return fo


def add_tiered_stone_wharf_and_citadel(mats, col):
    rng = random.Random(401)
    wp = bpy.data.objects.new("Z04_WharfAndCitadel", None)
    wp.location = (0.0, 0.0, 0.0); wp.rotation_euler = (0, 0, math.radians(8.5))
    col.objects.link(wp)
    def att(o):
        if o: o.parent = wp
        return o

    for seg_i, (y0, y1) in enumerate(((-15.0, -4.4), (-1.6, 4.2), (6.6, 46.0))):
        q = lib.add_box(f"Quay_Body_{seg_i}", 0.0, 8.8, y0, y1, -0.4, 1.50, mats["wharf_stone"], col, bevel=0.05)
        apply_weathering(q, strength=0.035, subdiv=1); att(q)
    att(lib.add_box("Quay_BackDeck", 2.0, 8.8, -15.0, 46.0, -0.4, 1.50, mats["wharf_stone"], col, bevel=0.04))

    bm_bl = bmesh.new()
    for seg_y0, seg_y1 in ((-12.5, -4.4), (-1.6, 4.2), (6.6, 26.0)):
        for row in range(4):
            yc = seg_y0
            while yc < seg_y1 - 0.35:
                bl = rng.uniform(0.62, 1.15); bh = 0.35; bw = rng.uniform(0.52, 0.72)
                m = Matrix.Translation((bw*0.42 + rng.uniform(-0.04, 0.04), yc + bl*0.5, 0.22 + row*0.37)) @ Matrix.Diagonal((bw, bl*0.95, bh*0.94, 1.0))
                bmesh.ops.create_cube(bm_bl, size=1.0, matrix=m)
                yc += bl + 0.03
    bmesh.ops.bevel(bm_bl, geom=bm_bl.edges[:], offset=0.028, segments=1, affect='EDGES', clamp_overlap=True)
    qu_o = lib.finalize("Quay_CyclopeanCoping", bm_bl, (0, 0, 0), mats["wharf_stone"], col, uv=0.8)
    apply_weathering(qu_o, strength=0.025, subdiv=1); att(qu_o)

    for st_i, (sy0, sy1) in enumerate(((-4.4, -1.6), (4.2, 6.6))):
        for k in range(6):
            sx0 = k * 0.34; sz = 0.25 + k * 0.21
            att(lib.add_box(f"WaterStep_{st_i}_{k}", sx0, 2.05, sy0, sy1, sz - 0.16, sz + 0.05, mats["wharf_stone"], col, bevel=0.025))

    bm_fl = bmesh.new()
    yc = -11.5
    while yc < 30.0:
        rl = rng.uniform(0.65, 1.05); xc = 0.45
        while xc < 7.8:
            sw = rng.uniform(0.55, 1.05)
            m = Matrix.Translation((xc + sw*0.5, yc + rl*0.5, 1.495 + rng.uniform(-0.008, 0.010))) @ Matrix.Diagonal((sw*0.95, rl*0.94, 0.05, 1.0))
            bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
            xc += sw + 0.03
        yc += rl + 0.03
    bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.016, segments=1, affect='EDGES', clamp_overlap=True)
    att(lib.finalize("Quay_FlagstoneDeck", bm_fl, (0, 0, 0), mats["wharf_stone"], col, uv=0.9))

    for si, (y0, y1) in enumerate(((-15.0, -5.2), (-2.4, 3.2), (6.0, 38.0))):
        w2 = lib.add_box(f"Terrace2_StoneWall_{si}", 8.2, 13.5, y0, y1, 1.4, 4.65, mats["wharf_stone"], col, bevel=0.06)
        apply_weathering(w2, strength=0.05, subdiv=1); att(w2)
    att(lib.add_box("Terrace2_BackFill", 10.6, 22.0, -15.0, 42.0, 1.4, 4.65, mats["wharf_stone"], col))
    for st_i, (sy0, sy1) in enumerate(((-5.2, -2.4), (3.2, 6.0))):
        for k in range(11):
            sx = 6.2 + k * 0.40; sz = 1.52 + (k + 1) * 0.285
            att(lib.add_box(f"GrandStair_{st_i}_{k}", sx, 10.8, sy0, sy1, sz - 0.24, sz, mats["wharf_stone"], col, bevel=0.022))

    bm_pal = bmesh.new()
    for i in range(148):
        py = -12.0 + i * 0.32
        if (-5.0 < py < -2.6) or (3.4 < py < 5.8): continue
        ph = rng.uniform(1.35, 1.85)
        m = Matrix.Translation((8.45 + rng.uniform(-0.04, 0.04), py, 4.60 + ph*0.5))
        bmesh.ops.create_cone(bm_pal, cap_ends=True, segments=6, radius1=0.075, radius2=0.042, depth=ph, matrix=m)
    att(lib.finalize("Terrace2_Palisade", bm_pal, (0, 0, 0), mats["timber"], col, uv=1.0))

    # 三级/四级错落阶梯式周代版筑夯土城垣与突出马面墩台（彻底告别光滑单调斜墙！）
    w3 = lib.add_tapered_terrace("Citadel_WallTier3", 10.8, 26.0, -14.0, 32.0, 4.5, 9.6, 1.7, mats["rammed_earth"], col, uv=0.32)
    apply_weathering(w3, strength=0.32, subdiv=2, tex=get_wall_disp()); att(w3)
    # 3 座错落突出马面与退台
    for bi, (by0, by1, bx0, bh) in enumerate(((-12.5, -5.0, 10.2, 13.8), (-4.0, 3.8, 9.4, 16.4), (6.5, 13.5, 10.8, 12.2))):
        b = lib.add_tapered_terrace(f"Citadel_Bastion_{bi}", bx0, 22.0, by0, by1, 4.5, bh, 2.0, mats["rammed_earth"], col, uv=0.32)
        apply_weathering(b, strength=0.36, subdiv=2, tex=get_wall_disp()); att(b)
        for mi in range(3):
            my = by0 + 2.4 + mi * ((by1 - by0 - 4.8) / 2.0)
            att(lib.add_tapered_terrace(f"CitMer_{bi}_{mi}", bx0+2.1, bx0+3.2, my-0.6, my+0.6, bh-0.4, bh+0.85, 0.18, mats["rammed_earth"], col, uv=0.35))

    # 夯土高台之上隐约可见的周代灰瓦殿脊
    att(lib.add_box("Citadel_TopHallBase", 15.0, 21.0, 12.0, 18.0, 9.5, 11.4, mats["rammed_earth"], col))
    roof_bm = bmesh.new()
    v0 = roof_bm.verts.new((14.4, 11.3, 11.4)); v1 = roof_bm.verts.new((21.6, 11.3, 11.4))
    v2 = roof_bm.verts.new((21.6, 18.7, 11.4)); v3 = roof_bm.verts.new((14.4, 18.7, 11.4))
    v4 = roof_bm.verts.new((17.8, 12.9, 13.0)); v5 = roof_bm.verts.new((17.8, 17.1, 13.0))
    for f in ((0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)): roof_bm.faces.new([[v0,v1,v2,v3,v4,v5][k] for k in f])
    bmesh.ops.recalc_face_normals(roof_bm, faces=roof_bm.faces[:])
    att(lib.finalize("Citadel_TopHallRoof", roof_bm, (0, 0, 0), mats["stone_dark"], col))

    # 焦黑耐火石泥炼铜竖炉（真实火焰舌自炉口与炉底跃出，彻底告别光滑白锥！）
    for fi, (fx, fy, fh, sc) in enumerate(((5.2, 24.5, 4.8, 1.0), (5.8, 30.5, 4.2, 0.86))):
        f_base = lib.add_cyl(f"Smelter_Base_{fi}", fx, fy, 4.5, 4.5 + fh*0.45, 1.55*sc, 1.15*sc, 16, mats["furnace_dark"], col)
        apply_weathering(f_base, strength=0.09, subdiv=1); att(f_base)
        f_neck = lib.add_cyl(f"Smelter_Neck_{fi}", fx, fy, 4.5 + fh*0.42, 4.5 + fh, 1.10*sc, 0.65*sc, 16, mats["furnace_dark"], col)
        apply_weathering(f_neck, strength=0.07, subdiv=1); att(f_neck)
        att(lib.add_box(f"Smelter_Firebox_{fi}", fx - 1.55*sc, fx - 0.85*sc, fy - 0.6*sc, fy + 0.6*sc, 4.6, 5.7, mats["embers"], col))
        _add_flame_cluster(f"Smelter_FlmBot_{fi}", wp, (fx - 1.48*sc, fy, 4.75), 1.75*sc, mats["wispy_flame"], col)
        _add_flame_cluster(f"Smelter_FlmTop_{fi}", wp, (fx, fy, 4.5 + fh - 0.1), 1.45*sc, mats["wispy_flame"], col)

    tx, ty = 3.2, 36.5
    for dx in (-0.8, 0.8):
        for dy in (-0.8, 0.8):
            att(lib.add_cyl(f"WatchTower_P_{dx:.1f}_{dy:.1f}", tx+dx, ty+dy, 4.5, 9.2, 0.10, 0.08, 6, mats["timber"], col))
    att(lib.add_box("WatchTower_Deck", tx-1.1, tx+1.1, ty-1.1, ty+1.1, 7.6, 7.85, mats["planks"], col))
    att(lib.add_box("WatchTower_Roof", tx-1.3, tx+1.3, ty-1.3, ty+1.3, 9.1, 9.35, mats["thatch"], col))
    return wp


# ==============================================================================
# 中景 7.8m 巨型周代桔槔滑轮原木大吊车（配真实编织粗麻绳！）
# ==============================================================================
def add_hero_timber_crane(name, loc, rot_z, mats, col):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    def att(o):
        if o: o.parent = p
        return o
    def beam(bname, p0, p1, r0, r1, mat):
        dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=9, radius1=r0, radius2=r1, depth=dv.length,
                              matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
        return att(lib.finalize(bname, bm, (0, 0, 0), mat, col, uv=1.2))

    att(lib.add_box(f"{name}_BaseX", -1.45, 1.45, -0.22, 0.22, 0.0, 0.24, mats["timber"], col, bevel=0.02))
    att(lib.add_box(f"{name}_BaseY", -0.22, 0.22, -1.45, 1.45, 0.0, 0.24, mats["timber"], col, bevel=0.02))
    for sx, sy in ((-1.15, -0.85), (1.15, -0.85), (-1.15, 0.85), (1.15, 0.85)):
        beam(f"{name}_Strut_{sx:.1f}_{sy:.1f}", Vector((sx, sy, 0.18)), Vector((sx*0.26, sy*0.24, 4.45)), 0.135, 0.105, mats["timber"])
    for sy in (-0.36, 0.36):
        att(lib.add_cyl(f"{name}_Mast_{sy:.2f}", 0.0, sy, 0.15, 6.25, 0.155, 0.135, 10, mats["timber"], col))
    for hz in (2.35, 4.35, 5.75):
        beam(f"{name}_Tie_{hz:.1f}", Vector((-0.25, -0.75, hz)), Vector((0.25, 0.75, hz)), 0.095, 0.090, mats["timber"])
        att(lib.add_cyl(f"{name}_RopeWrap_{hz:.1f}", 0.0, 0.0, hz-0.16, hz+0.16, 0.25, 0.25, 12, mats["rope_dark"], col))

    p_tip = Vector((-3.85, 0.0, 6.95)); p_tail = Vector((2.25, 0.0, 3.85))
    beam(f"{name}_MainBoom", p_tail, p_tip, 0.19, 0.155, mats["timber"])
    beam(f"{name}_BoomBrace", Vector((-0.65, 0.0, 2.25)), Vector((-2.15, 0.0, 6.08)), 0.125, 0.105, mats["timber"])
    beam(f"{name}_TopCable", Vector((0.0, 0.0, 6.15)), p_tip, 0.030, 0.030, mats["rope_dark"])
    beam(f"{name}_BackCable", Vector((0.0, 0.0, 6.15)), p_tail, 0.028, 0.028, mats["rope_dark"])
    cw = lib.add_cyl(f"{name}_Counterweight", 0, 0, -0.68, 0.68, 0.48, 0.48, 16, mats["timber"], col)
    if cw: cw.location = p_tail; cw.rotation_euler = (math.pi*0.5, 0, 0); att(cw)

    wd = lib.add_cyl(f"{name}_WinchDrum", 0, 0, -0.82, 0.82, 0.34, 0.34, 16, mats["rope_dark"], col)
    if wd: wd.location = (0.0, 0.0, 1.35); wd.rotation_euler = (math.pi*0.5, 0, 0); att(wd)
    for k in range(8):
        ang = k * math.tau / 8.0
        beam(f"{name}_WheelSp_{k}", Vector((0.0, -0.92, 1.35)), Vector((math.cos(ang)*0.88, -0.92, 1.35 + math.sin(ang)*0.88)), 0.045, 0.036, mats["timber"])

    att(lib.add_box(f"{name}_PulleyTop", p_tip.x-0.18, p_tip.x+0.18, -0.14, 0.14, p_tip.z-0.65, p_tip.z-0.08, mats["timber"], col, bevel=0.02))
    att(lib.add_box(f"{name}_PulleyBot", p_tip.x-0.16, p_tip.x+0.16, -0.12, 0.12, 2.35, 2.85, mats["timber"], col, bevel=0.02))
    for rx in (-0.11, 0.11):
        att(lib.add_cyl(f"{name}_HoistRope_{rx:.2f}", p_tip.x + rx, 0.0, 2.80, p_tip.z - 0.55, 0.022, 0.022, 7, mats["rope_dark"], col))
    sz_b = 1.05
    stone = lib.add_box(f"{name}_HoistedStone", p_tip.x-0.62, p_tip.x+0.62, -0.52, 0.52, sz_b, sz_b + 0.92, mats["stone_block"], col, bevel=0.04)
    apply_weathering(stone, strength=0.032, subdiv=1); att(stone)
    for sx in (-0.56, 0.56):
        for sy in (-0.48, 0.48):
            beam(f"{name}_Sling_{sx:.1f}_{sy:.1f}", Vector((p_tip.x, 0.0, 2.38)), Vector((p_tip.x+sx, sy, sz_b+0.88)), 0.020, 0.020, mats["rope_dark"])
    return p


# ==============================================================================
# 周代平底木货船
# ==============================================================================
def add_copper_ingot_stack(name, parent, loc, nx, ny, nz, mats, col):
    rng = random.Random(hash(name) & 0xFFFF)
    bm = bmesh.new()
    for iz in range(nz):
        for ix in range(nx):
            for iy in range(ny):
                cx = -(nx - 1)*0.16 + ix*0.32 + rng.uniform(-0.01, 0.01)
                cy = -(ny - 1)*0.12 + iy*0.24 + rng.uniform(-0.01, 0.01)
                cz = iz * 0.112; w0, l0, h0 = 0.28, 0.20, 0.11
                v0 = bm.verts.new((cx-w0*0.5, cy-l0*0.5, cz)); v1 = bm.verts.new((cx+w0*0.5, cy-l0*0.5, cz))
                v2 = bm.verts.new((cx+w0*0.5, cy+l0*0.5, cz)); v3 = bm.verts.new((cx-w0*0.5, cy+l0*0.5, cz))
                v4 = bm.verts.new((cx-w0*0.38, cy-l0*0.38, cz+h0)); v5 = bm.verts.new((cx+w0*0.38, cy-l0*0.38, cz+h0))
                v6 = bm.verts.new((cx+w0*0.38, cy+l0*0.38, cz+h0)); v7 = bm.verts.new((cx-w0*0.38, cy+l0*0.38, cz+h0))
                for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                    bm.faces.new([[v0,v1,v2,v3,v4,v5,v6,v7][k] for k in f])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.010, segments=1, affect='EDGES', clamp_overlap=True)
    o = lib.finalize(name, bm, loc, mats["copper_ingot"], col, uv=1.5)
    if parent: o.parent = parent
    return o


def add_zhou_cargo_barge(name, loc, rot_z, length, width, mats, col, has_mast=False, cargo='hero'):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    hl, hw = length * 0.5, width * 0.5

    bm = bmesh.new(); n_sec = 14; rings_o = []
    for i in range(n_sec + 1):
        t = i / n_sec; yy = -hl + t * length
        env = math.sin(t * math.pi) ** 0.58
        w_cur = max(0.32, hw * (0.35 + 0.65 * env)); w_bot = w_cur * 0.72
        z_bot = -0.18 + (0.48 if (t < 0.14 or t > 0.86) else 0.0) * (1.0 - env)
        z_top = 0.52 + 0.34 * ((abs(t - 0.5) * 2.0) ** 2.2)
        rings_o.append([bm.verts.new(pt) for pt in ((-w_cur, yy, z_top), (-w_bot, yy, z_bot), (w_bot, yy, z_bot), (w_cur, yy, z_top))])
    for i in range(n_sec):
        for k in range(3):
            bm.faces.new((rings_o[i][k], rings_o[i][k+1], rings_o[i+1][k+1], rings_o[i+1][k]))
    bm.faces.new((rings_o[0][0], rings_o[0][3], rings_o[0][2], rings_o[0][1]))
    bm.faces.new((rings_o[-1][0], rings_o[-1][1], rings_o[-1][2], rings_o[-1][3]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.075)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lib.finalize(f"{name}_Hull", bm, (0, 0, 0), mats["boat_wood"], col, uv=0.8).parent = p

    lib.add_box(f"{name}_Deck", -hw*0.76, hw*0.76, -hl*0.82, hl*0.82, 0.18, 0.24, mats["planks"], col, bevel=0.01).parent = p
    for rib_y in (-hl*0.65, -hl*0.32, 0.0, hl*0.32, hl*0.65):
        lib.add_box(f"{name}_Rib_{rib_y:.1f}", -hw*0.86, hw*0.86, rib_y-0.05, rib_y+0.05, 0.44, 0.52, mats["timber"], col).parent = p

    if cargo == 'hero':
        for bx, by in ((-0.34, -1.95), (0.34, -1.92), (-0.32, -1.20), (0.35, -1.22)):
            sb = lib.add_box(f"{name}_St_{bx:.1f}_{by:.1f}", bx-0.30, bx+0.30, by-0.32, by+0.32, 0.24, 0.78, mats["stone_block"], col, bevel=0.03)
            apply_weathering(sb, strength=0.022, subdiv=1); sb.parent = p
        add_copper_ingot_stack(f"{name}_CopperCargo", p, (0.0, 0.25, 0.26), 4, 3, 4, mats, col)
        lib.add_box(f"{name}_Crate1", -0.58, 0.05, 1.35, 2.05, 0.24, 0.88, mats["planks"], col, bevel=0.015).parent = p
        lib.add_box(f"{name}_Crate2",  0.08, 0.62, 1.42, 2.02, 0.24, 0.74, mats["planks"], col, bevel=0.015).parent = p
        # 船首盘绳卷
        lib.add_cyl(f"{name}_BowCoil", 0.0, -2.65, 0.42, 0.56, 0.34, 0.32, 16, mats["rope_dark"], col).parent = p
    else:
        add_copper_ingot_stack(f"{name}_CopperCargo", p, (0.0, -0.45, 0.26), 3, 3, 3, mats, col)
        lib.add_box(f"{name}_St0", -0.45, 0.45, 0.65, 1.45, 0.24, 0.76, mats["stone_block"], col, bevel=0.03).parent = p

    if has_mast:
        lib.add_cyl(f"{name}_Mast", 0.0, 0.35, 0.22, 6.20, 0.075, 0.052, 8, mats["timber"], col).parent = p
        yd = lib.add_cyl(f"{name}_Yard", 0, 0, -2.2, 2.2, 0.045, 0.038, 7, mats["timber"], col)
        if yd: yd.location = (0.0, 0.35, 3.85); yd.rotation_euler = (math.radians(65), 0, 0); yd.parent = p
    return p


# ==============================================================================
# 铁木笼框暖光吊灯柱、金黄茅草货棚、西周青铜大鼎、雕塑级人物与体积烟
# ==============================================================================
def add_lantern_gallows(name, loc, rot_z, mats, col, col_l):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    lib.add_cyl(f"{name}_Post", 0, 0, -0.05, 3.45, 0.135, 0.105, 9, mats["timber"], col).parent = p
    lib.add_cyl(f"{name}_Wrap", 0, 0, 2.88, 3.22, 0.145, 0.145, 10, mats["rope_dark"], col).parent = p
    arm = lib.add_cyl(f"{name}_Arm", 0, 0, -0.45, 1.05, 0.078, 0.068, 8, mats["timber"], col)
    if arm: arm.location = (0, 0, 3.12); arm.rotation_euler = (0, math.pi*0.5, 0); arm.parent = p
    p0 = Vector((0, 0, 2.52)); p1 = Vector((0.55, 0, 3.10))
    dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bm_b = bmesh.new()
    bmesh.ops.create_cone(bm_b, cap_ends=True, segments=6, radius1=0.045, radius2=0.040, depth=dv.length,
                          matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
    lib.finalize(f"{name}_Brace", bm_b, (0, 0, 0), mats["timber"], col).parent = p
    # 铁木四柱笼框暖琥珀吊灯（绝非发白塑料块！）
    lib.add_cyl(f"{name}_Chain", 0.86, 0, 2.65, 3.12, 0.012, 0.012, 6, mats["iron_dark"], col).parent = p
    lib.add_box(f"{name}_LTop", 0.68, 1.04, -0.18, 0.18, 2.58, 2.66, mats["iron_dark"], col, bevel=0.01).parent = p
    lib.add_box(f"{name}_LBot", 0.70, 1.02, -0.16, 0.16, 2.18, 2.24, mats["iron_dark"], col, bevel=0.01).parent = p
    for cx in (0.71, 1.01):
        for cy in (-0.15, 0.15):
            lib.add_box(f"{name}_Bar_{cx:.2f}_{cy:.2f}", cx-0.014, cx+0.014, cy-0.014, cy+0.014, 2.22, 2.60, mats["iron_dark"], col).parent = p
    lib.add_box(f"{name}_LCore", 0.75, 0.97, -0.11, 0.11, 2.24, 2.58, mats["lantern_glow"], col).parent = p
    rot_m = Matrix.Rotation(rot_z, 4, 'Z')
    lw = Vector(loc) + (rot_m @ Vector((0.86, 0.0, 2.42)))
    add_safe_point_light(f"L_{name}", (lw.x, lw.y, lw.z), 36.0, (1.0, 0.54, 0.14), 0.22, col_l)
    return p


def add_wharf_thatch_shed(name, loc, rot_z, sx, sy, mats, col):
    rng = random.Random(hash(name) & 0xFFFF)
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    hx, hy = sx * 0.5, sy * 0.5; zf, zb = 2.34, 2.90
    for px in (-hx+0.2, hx-0.2):
        for py, zh in ((-hy+0.2, zf), (hy-0.2, zb)):
            lib.add_cyl(f"{name}_P_{px:.1f}_{py:.1f}", px, py, -0.05, zh, 0.095, 0.082, 8, mats["timber"], col).parent = p
    for py, zh in ((-hy+0.2, zf), (hy-0.2, zb)):
        hb = lib.add_cyl(f"{name}_B_{py:.1f}", 0, 0, -hx-0.2, hx+0.2, 0.075, 0.070, 7, mats["timber"], col)
        if hb: hb.location = (0, py, zh-0.04); hb.rotation_euler = (0, math.pi*0.5, 0); hb.parent = p
    bm = bmesh.new(); nx_t, ny_t = 36, 8; grid = []
    for iy in range(ny_t + 1):
        fy = iy / ny_t; yy = -hy - 0.42 + fy * (sy + 0.76)
        zz = zf + ((yy + hy) / sy) * (zb - zf) + 0.10
        row = [bm.verts.new((-hx - 0.36 + (ix/nx_t)*(sx + 0.72), yy + (rng.uniform(-0.08, 0.04) if iy==0 else 0), zz + (rng.uniform(-0.05, 0.02) if iy==0 else rng.uniform(-0.01, 0.01)))) for ix in range(nx_t + 1)]
        grid.append(row)
    uv_l = bm.loops.layers.uv.verify()
    for iy in range(ny_t):
        for ix in range(nx_t):
            f = bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
            for lp in f.loops: lp[uv_l].uv = ((lp.vert.co.x + hx + 0.5)*0.48, (lp.vert.co.y + hy + 0.5)*0.52)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.14)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh_t = bpy.data.meshes.new(f"{name}_Roof"); bm.to_mesh(mesh_t); bm.free()
    for poly in mesh_t.polygons: poly.use_smooth = True
    th = bpy.data.objects.new(f"{name}_Roof", mesh_t); th.data.materials.append(mats["thatch"]); th.parent = p; col.objects.link(th)
    apply_weathering(th, strength=0.025, subdiv=1)
    lib.add_box(f"{name}_Table", -0.8, 0.8, -0.45, 0.45, 0.72, 0.79, mats["planks"], col).parent = p
    for cx, cy, ch in ((-1.35, 0.55, 0.58), (1.25, 0.60, 0.65), (1.30, -0.25, 0.48)):
        lib.add_box(f"{name}_Cr_{cx:.1f}_{cy:.1f}", cx-0.34, cx+0.34, cy-0.32, cy+0.32, 0.0, ch, mats["planks"], col, bevel=0.015).parent = p
    return p


def add_hero_bronze_ding(name, loc, scale, mats, col, col_l):
    p = bpy.data.objects.new(name, None); p.location = loc; col.objects.link(p)
    for k in range(5):
        ang = k * math.tau / 5.0
        lib.add_box(f"{name}_St{k}", math.cos(ang)*0.30*scale-0.22*scale, math.cos(ang)*0.30*scale+0.22*scale,
                    math.sin(ang)*0.30*scale-0.22*scale, math.sin(ang)*0.30*scale+0.22*scale, -0.04, 0.24*scale, mats["wharf_stone"], col, bevel=0.03).parent = p
    z0 = 0.22 * scale
    for k in range(3):
        ang = k * math.tau / 3.0 + 0.5
        lib.add_cyl(f"{name}_Leg{k}", math.cos(ang)*0.29*scale, math.sin(ang)*0.29*scale, z0, z0 + 0.42*scale, 0.058*scale, 0.090*scale, 12, mats["bronze_patina"], col).parent = p
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=26, v_segments=14, radius=0.45*scale)
    for v in bm.verts:
        v.co.z *= 0.72
        if v.co.z > 0.22*scale: v.co.z = 0.22*scale
    lib.finalize(f"{name}_Belly", bm, (0, 0, z0 + 0.55*scale), mats["bronze_patina"], col, uv=1.0, smooth=True).parent = p
    lib.add_cyl(f"{name}_Band", 0, 0, z0 + 0.54*scale, z0 + 0.60*scale, 0.465*scale, 0.465*scale, 26, mats["bronze_patina"], col).parent = p
    lib.add_cyl(f"{name}_Rim", 0, 0, z0 + 0.72*scale, z0 + 0.79*scale, 0.46*scale, 0.50*scale, 26, mats["bronze_patina"], col).parent = p
    for sx in (-0.43*scale, 0.43*scale):
        for dy in (-0.05*scale, 0.05*scale):
            lib.add_box(f"{name}_Ep_{sx:.2f}_{dy:.2f}", sx-0.025*scale, sx+0.025*scale, dy-0.020*scale, dy+0.020*scale, z0+0.77*scale, z0+1.02*scale, mats["bronze_patina"], col, bevel=0.008).parent = p
        lib.add_box(f"{name}_Et_{sx:.2f}", sx-0.028*scale, sx+0.028*scale, -0.072*scale, 0.072*scale, z0+0.97*scale, z0+1.04*scale, mats["bronze_patina"], col, bevel=0.009).parent = p
    lib.add_cyl(f"{name}_Bed", 0, 0, z0+0.68*scale, z0+0.77*scale, 0.40*scale, 0.35*scale, 16, mats["embers"], col).parent = p
    _add_flame_cluster(f"{name}_Flame", p, (0, 0, z0 + 0.76*scale), 1.0*scale, mats["wispy_flame"], col)
    add_safe_point_light(f"L_{name}", (loc[0], loc[1], loc[2] + z0 + 1.12*scale), 105.0*scale, (1.0, 0.38, 0.06), 0.25, col_l)
    return p


# 雕塑级褶皱垂坠周代人物（圆润溜肩 + 竖向衣褶 + 腰带交领，告别平滑木偶！）
def _draped_torso(name, parent, p_bot, p_top, rx_b, ry_b, rx_t, ry_t, mat, col, seed=1):
    dv = p_top - p_bot; h = dv.length
    rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bm = bmesh.new(); segs = 24; rings = 14; rvs = []
    for ir in range(rings + 1):
        t = ir / rings
        sh_round = math.sin(min(1.0, (1.0 - t) * 4.2) * math.pi * 0.5) if t > 0.76 else 1.0
        waist = 1.0 - 0.14 * math.sin(t * math.pi)
        rx = (rx_b + (rx_t - rx_b) * t) * waist * (0.42 + 0.58 * sh_round)
        ry = (ry_b + (ry_t - ry_b) * t) * waist * (0.48 + 0.52 * sh_round)
        z = (t - 0.5) * h
        rvs.append([bm.verts.new((math.cos(s*math.tau/segs)*rx*(1+0.06*math.sin(s*7+seed)), math.sin(s*math.tau/segs)*ry*(1+0.05*math.cos(s*11-t*3)), z)) for s in range(segs)])
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rvs[ir][s], rvs[ir][sn], rvs[ir+1][sn], rvs[ir+1][s]))
    vb = bm.verts.new((0, 0, -h*0.5)); vt = bm.verts.new((0, 0, h*0.5))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((vb, rvs[0][sn], rvs[0][s])); bm.faces.new((vt, rvs[-1][s], rvs[-1][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.transform(bm, matrix=Matrix.Translation((p_bot+p_top)*0.5) @ rq.to_matrix().to_4x4(), verts=bm.verts[:])
    o = lib.finalize(name, bm, (0, 0, 0), mat, col, uv=2.2, smooth=True)
    apply_weathering(o, strength=0.015, subdiv=1, tex=get_cloth_disp()); o.parent = parent
    return o


def _limb(name, parent, p0, p1, r0, r1, mat, col, cloth=False):
    dv = p1 - p0; h = max(0.03, dv.length)
    rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r0, radius2=r1, depth=h,
                          matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
    o = lib.finalize(name, bm, (0, 0, 0), mat, col, uv=2.0, smooth=True)
    if cloth: apply_weathering(o, strength=0.010, subdiv=1, tex=get_cloth_disp())
    o.parent = parent
    return o


def add_wharf_figure(name, loc, rot_z, mats, col, role='official'):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    if role == 'official':
        _draped_torso(f"{name}_Robe", p, Vector((0, 0, 0.05)), Vector((0, -0.02, 1.44)), 0.27, 0.22, 0.22, 0.17, mats["hemp_official"], col, seed=hash(name)%9)
        _draped_torso(f"{name}_Sash", p, Vector((0, 0, 0.88)), Vector((0, -0.01, 0.96)), 0.22, 0.18, 0.22, 0.18, mats["hemp_dark"], col, seed=3)
        _limb(f"{name}_ArmL", p, Vector((-0.19, -0.02, 1.32)), Vector((-0.11, -0.26, 1.02)), 0.080, 0.064, mats["hemp_official"], col, cloth=True)
        _limb(f"{name}_ArmR", p, Vector(( 0.19, -0.02, 1.32)), Vector(( 0.11, -0.26, 1.02)), 0.080, 0.064, mats["hemp_official"], col, cloth=True)
        lib.add_box(f"{name}_Tablet", -0.14, 0.14, -0.32, -0.22, 0.96, 1.18, mats["bamboo_slip"], col, bevel=0.005).parent = p
        bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=14, v_segments=10, radius=0.088)
        lib.finalize(f"{name}_Head", bm_h, (0, -0.04, 1.54), mats["skin"], col, smooth=True).parent = p
        lib.add_cyl(f"{name}_Cap", 0, -0.02, 1.60, 1.79, 0.090, 0.074, 12, mats["hair_dark"], col).parent = p
    elif role == 'guard':
        for sx in (-0.11, 0.11):
            _limb(f"{name}_Leg_{sx:.2f}", p, Vector((sx, 0, 0.04)), Vector((sx, 0, 0.80)), 0.058, 0.076, mats["hemp_dark"], col)
        _draped_torso(f"{name}_Tasset", p, Vector((0, 0, 0.56)), Vector((0, 0, 0.96)), 0.23, 0.19, 0.19, 0.16, mats["armor_lamellar"], col, seed=5)
        _draped_torso(f"{name}_Cuirass", p, Vector((0, 0, 0.92)), Vector((0, 0, 1.44)), 0.19, 0.16, 0.22, 0.17, mats["armor_lamellar"], col, seed=2)
        _limb(f"{name}_ArmR", p, Vector(( 0.21, 0, 1.34)), Vector(( 0.26, -0.14, 1.00)), 0.062, 0.048, mats["armor_lamellar"], col)
        _limb(f"{name}_ArmL", p, Vector((-0.21, 0, 1.34)), Vector((-0.20, -0.10, 0.96)), 0.062, 0.048, mats["armor_lamellar"], col)
        lib.add_cyl(f"{name}_GeShaft", 0.28, -0.16, 0.0, 2.78, 0.020, 0.018, 8, mats["timber"], col).parent = p
        lib.add_box(f"{name}_GeBlade", 0.26, 0.50, -0.18, -0.14, 2.45, 2.53, mats["bronze_patina"], col).parent = p
        bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=14, v_segments=10, radius=0.088)
        lib.finalize(f"{name}_Head", bm_h, (0, 0, 1.56), mats["skin"], col, smooth=True).parent = p
        bm_hl = bmesh.new(); bmesh.ops.create_uvsphere(bm_hl, u_segments=14, v_segments=10, radius=0.104)
        for v in bm_hl.verts:
            if v.co.z < -0.01: v.co.z = -0.01
        lib.finalize(f"{name}_Helm", bm_hl, (0, 0.01, 1.60), mats["armor_lamellar"], col, smooth=True).parent = p
    else:
        for sx in (-0.12, 0.12):
            _limb(f"{name}_Leg_{sx:.2f}", p, Vector((sx, 0.04, 0.04)), Vector((sx, -0.02, 0.72)), 0.052, 0.074, mats["hemp_dark"], col, cloth=True)
        _draped_torso(f"{name}_Tunic", p, Vector((0, 0.02, 0.60)), Vector((0, -0.14, 1.34)), 0.21, 0.17, 0.20, 0.16, mats["hemp_worker"], col, seed=hash(name)%7)
        _limb(f"{name}_ArmL", p, Vector((-0.18, -0.10, 1.24)), Vector((-0.14, -0.46, 0.94)), 0.062, 0.044, mats["hemp_worker"], col, cloth=True)
        _limb(f"{name}_ArmR", p, Vector(( 0.18, -0.10, 1.24)), Vector(( 0.14, -0.46, 0.94)), 0.062, 0.044, mats["hemp_worker"], col, cloth=True)
        bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=10, radius=0.086)
        lib.finalize(f"{name}_Head", bm_h, (0, -0.18, 1.44), mats["skin"], col, smooth=True).parent = p
        if role == 'worker_hat':
            bm_c = bmesh.new(); bmesh.ops.create_cone(bm_c, cap_ends=True, segments=16, radius1=0.28, radius2=0.02, depth=0.14)
            lib.finalize(f"{name}_Hat", bm_c, (0, -0.18, 1.55), mats["bamboo_slip"], col, smooth=True).parent = p
        elif role == 'boatman':
            oar = lib.add_cyl(f"{name}_Oar", 0, 0, -2.2, 1.8, 0.026, 0.020, 7, mats["timber"], col)
            if oar: oar.location = (-0.32, -0.35, 0.85); oar.rotation_euler = (math.radians(52), math.radians(24), 0); oar.parent = p
    return p


def add_vol_smoke_plume(name, p0, p1, r_base, r_tip, mat, col):
    dvec = p1 - p0; length = max(0.5, dvec.length); mid = (p0 + p1) * 0.5
    rot_q = Vector((0, 0, 1)).rotation_difference(dvec.normalized())
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        t = (v.co.z + 1.0) * 0.5; rs = r_base + (r_tip - r_base) * t
        v.co.x *= rs; v.co.y *= rs * 0.9
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons: p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh); obj.location = mid; obj.rotation_euler = rot_q.to_euler()
    obj.scale = (1.0, 1.0, length * 0.54)
    obj.visible_glossy = False; obj.visible_shadow = False
    obj.data.materials.append(mat); col.objects.link(obj)


# ==============================================================================
# 主场景组装：Z04 护坊运铜石埠码头 v2
# ==============================================================================
def build_Z04_v2():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()
    mats = det.add_extra_materials(mats)

    mats["mud_shore"]      = make_muddy_shore_mat()
    mats["water"]          = make_canal_water_mat()
    mats["wharf_stone"]    = make_wharf_stone_mat()
    mats["rammed_earth"]   = make_rammed_earth_wall_mat()
    mats["copper_ingot"]   = make_copper_ingot_mat()
    mats["thatch"]         = make_thatch_mat()
    mats["armor_lamellar"] = make_lamellar_armor_mat()
    mats["wispy_flame"]    = make_wispy_flame(16.0)
    mats["embers"]         = make_glowing_embers(10.5, threshold=0.56)
    mats["lantern_glow"]   = make_lantern_glow_mat()
    mats["smoke_white"]    = make_vol_smoke("Z04_SmokeWhiteV2", (0.78, 0.82, 0.84), dens=0.38, dark_absorb=0.0)
    mats["smoke_dark"]     = make_vol_smoke("Z04_SmokeDarkV2",  (0.20, 0.21, 0.23), dens=0.56, dark_absorb=0.82)

    mats["rope_dark"]      = lib._make_photo_pbr("Z04_RopeDark", "reed_roof_04", uv_scale=3.2, sat=0.52, val=0.36, tint=(0.74,0.60,0.40,1.0), rough_bias=0.22, norm_str=1.50, add_streaks=False)
    mats["furnace_dark"]   = lib._make_photo_pbr("Z04_FurnaceDark", "mossy_stone_wall", uv_scale=0.8, sat=0.32, val=0.28, tint=(0.62,0.56,0.48,1.0), rough_bias=0.24, norm_str=1.55)
    mats["stone_block"]    = lib._make_photo_pbr("Z04_StoneBlock", "monastery_stone_floor", uv_scale=0.95, sat=0.22, val=0.64, tint=(0.76,0.78,0.76,1.0), rough_bias=0.14, norm_str=1.35)
    mats["stone_dark"]     = lib._make_photo_pbr("Z04_StoneDark", "mossy_stone_wall", uv_scale=0.8, sat=0.25, val=0.32, tint=(0.64,0.66,0.68,1.0), rough_bias=0.18, norm_str=1.2)
    mats["timber"]         = lib._make_photo_pbr("Z04_Timber", "moss_wood", uv_scale=1.15, sat=0.36, val=0.38, tint=(0.68,0.60,0.48,1.0), rough_bias=0.20, norm_str=1.40)
    mats["boat_wood"]      = lib._make_photo_pbr("Z04_BoatWoodV2", "weathered_brown_planks", uv_scale=1.05, sat=0.44, val=0.52, tint=(0.74,0.62,0.48,1.0), rough_bias=0.12, norm_str=1.35)
    mats["planks"]         = lib._make_photo_pbr("Z04_Planks", "weathered_brown_planks", uv_scale=1.15, sat=0.42, val=0.48, tint=(0.74,0.64,0.52,1.0), rough_bias=0.16, norm_str=1.25)
    mats["bronze_patina"]  = lib._make_photo_pbr("Z04_BronzePatina", "green_metal_rust", uv_scale=1.30, sat=0.72, val=0.58, tint=(0.46,0.80,0.64,1.0), rough_bias=0.06, norm_str=1.25)
    mats["iron_dark"]      = lib._make_photo_pbr("Z04_DarkIron", "rust_coarse_01", uv_scale=1.4, sat=0.24, val=0.22, tint=(0.44,0.42,0.40,1.0), rough_bias=0.10, norm_str=1.10)

    mats["hemp_official"]  = make_woven_hemp_mat("Z04_HempOfficialV2", (0.17, 0.14, 0.095), (0.095, 0.078, 0.052))
    mats["hemp_worker"]    = make_woven_hemp_mat("Z04_HempWorkerV2",   (0.14, 0.115, 0.080), (0.080, 0.064, 0.044))
    mats["hemp_dark"]      = make_woven_hemp_mat("Z04_HempDarkV2",     (0.075, 0.062, 0.046), (0.042, 0.035, 0.025))
    mats["bamboo_slip"]    = make_simple_mat("Z04_Bamboo", (0.48, 0.36, 0.20, 1.0), rough=0.72)
    mats["skin"]           = make_simple_mat("Z04_Skin", (0.22, 0.125, 0.080, 1.0), rough=0.74)
    mats["hair_dark"]      = make_simple_mat("Z04_HairDark", (0.03, 0.028, 0.026, 1.0), rough=0.84)

    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    scene.cycles.transparent_max_bounces = 10
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 1.6
    scene.cycles.volume_max_steps = 64
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    setup_z04_lighting_and_comp(scene)

    col      = make_col("Z04_Architecture")
    col_prp  = make_col("Z04_BoatsCraneAndProps")
    col_nat  = make_col("Z04_CC0_Nature")
    col_l    = make_col("Z04_Lights")
    col_tmpl = make_col("Z04_Templates_Hidden")
    col_tmpl.hide_render = True; col_tmpl.hide_viewport = True

    t_grass  = load_gltf_template("grass_medium_01", col_tmpl, center_single=True, foliage_sat=0.46, foliage_tint=(0.78, 0.78, 0.56, 1.0))
    t_tree1  = load_gltf_template("island_tree_01", col_tmpl, foliage_sat=0.44, foliage_tint=(0.74, 0.80, 0.68, 1.0))
    t_tree2  = load_gltf_template("island_tree_02", col_tmpl, foliage_sat=0.44, foliage_tint=(0.74, 0.80, 0.68, 1.0))
    t_rock   = load_gltf_template("rock_moss_set_01", col_tmpl, center_single=True)

    add_river_and_muddy_shore(mats, col)
    add_tiered_stone_wharf_and_citadel(mats, col)
    add_hero_timber_crane("Hero_TimberCrane", (1.85, 1.45, 1.52), math.radians(-18.0), mats, col_prp)

    add_zhou_cargo_barge("Hero_Barge_01", (-1.55, -4.65, 0.30), math.radians(10.0), 7.4, 1.95, mats, col_prp, cargo='hero')
    add_zhou_cargo_barge("Mid_Barge_02",  (-3.35,  5.25, 0.30), math.radians(12.0), 6.2, 1.75, mats, col_prp, cargo='mid')
    add_zhou_cargo_barge("Far_Barge_03",  (-5.10, 15.80, 0.30), math.radians(14.0), 5.8, 1.65, mats, col_prp, has_mast=True, cargo='mid')

    gp_p = bpy.data.objects.new("Hero_Gangplank", None)
    gp_p.location = (0.25, -3.45, 0.96); gp_p.rotation_euler = (0.0, math.radians(-22.0), math.radians(-16.0)); col_prp.objects.link(gp_p)
    lib.add_box("GP_Board", -1.45, 1.45, -0.34, 0.34, -0.03, 0.03, mats["planks"], col_prp, bevel=0.008).parent = gp_p
    for ci in range(9):
        lib.add_box(f"GP_Cleat_{ci}", -1.25 + ci*0.31, -1.20 + ci*0.31, -0.32, 0.32, 0.03, 0.055, mats["timber"], col_prp).parent = gp_p

    for bi, (bx, by) in enumerate(((2.15, -5.65), (0.35, 0.55), (-0.65, 8.85))):
        lib.add_cyl(f"MooringBollard_{bi}", bx, by, 1.45, 2.15, 0.14, 0.13, 10, mats["timber"], col_prp)
        lib.add_cyl(f"{'MooringRope'}_{bi}", bx, by, 1.62, 1.96, 0.175, 0.175, 12, mats["rope_dark"], col_prp)
    p0 = Vector((-1.15, -7.2, 0.92)); p1 = Vector((2.15, -5.65, 1.78))
    dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bm_rp = bmesh.new()
    bmesh.ops.create_cone(bm_rp, cap_ends=True, segments=6, radius1=0.026, radius2=0.026, depth=dv.length,
                          matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
    lib.finalize("Barge1_MooringCable", bm_rp, (0, 0, 0), mats["rope_dark"], col_prp)

    for li, ly in enumerate((-5.8, 3.8, 10.5, 17.2, 23.8, 30.2)):
        lx = 2.65 - (ly + 5.8) * 0.145
        add_lantern_gallows(f"Wharf_Lantern_{li}", (lx, ly, 1.50), math.radians(188.0), mats, col, col_l)

    add_wharf_thatch_shed("Wharf_Shed_Right", (6.55, -6.2, 1.50), math.radians(98.5), 4.2, 2.8, mats, col)
    add_wharf_thatch_shed("Wharf_Shed_Mid",   (5.15,  0.4, 1.50), math.radians(98.5), 4.6, 2.9, mats, col)
    add_wharf_thatch_shed("Wharf_Shed_Far",   (3.35, 11.2, 1.50), math.radians(98.5), 4.4, 2.8, mats, col)

    # 右前景英雄西周青铜大鼎火盆（精准落于右下黄金构图！）
    add_hero_bronze_ding("ForeRight_BronzeDing", (4.25, -6.35, 1.50), 0.96, mats, col_prp, col_l)
    add_hero_bronze_ding("Mid_BronzeDing",       (0.45,  7.25, 1.50), 0.78, mats, col_prp, col_l)
    lib.add_box("ForeRight_Crate", 5.25, 6.05, -7.55, -6.75, 1.50, 2.08, mats["planks"], col_prp, bevel=0.015)

    # 雕塑级码头人物群像（跳板双力夫面对面合力传递石/铜重块！）
    add_wharf_figure("Boatman_Barge1",   (-2.35, -2.35, 0.56), math.radians(-125.0), mats, col_prp, role='boatman')
    add_wharf_figure("Worker_PlankLow",  (-0.35, -3.55, 0.72), math.radians(-78.0),  mats, col_prp, role='worker_hat')
    add_wharf_figure("Worker_PlankHigh", ( 0.75, -3.35, 1.18), math.radians(102.0),  mats, col_prp, role='worker')
    # 两人合力传递的青石/铜料重板（严密落于双力夫双手之间！）
    lib.add_box("Carried_Slab", 0.02, 0.44, -3.58, -3.28, 1.48, 1.62, mats["copper_ingot"], col_prp, bevel=0.015)
    add_wharf_figure("Official_Left",    ( 3.05, -3.85, 1.50), math.radians(-26.0),  mats, col_prp, role='official')
    add_wharf_figure("Official_Right",   ( 3.85, -3.65, 1.50), math.radians(26.0),   mats, col_prp, role='official')
    add_wharf_figure("Guard_RightShed",  ( 5.05, -2.15, 1.50), math.radians(8.0),    mats, col_prp, role='guard')
    add_wharf_figure("Guard_CraneSide",  ( 0.85,  2.85, 1.50), math.radians(-12.0),  mats, col_prp, role='guard')
    add_wharf_figure("Worker_Barge2_A",  (-3.10,  4.85, 0.56), math.radians(-85.0),  mats, col_prp, role='worker_hat')
    add_wharf_figure("Worker_Barge2_B",  (-3.65,  6.20, 0.56), math.radians(-115.0), mats, col_prp, role='boatman')

    # 远方双炼铜竖炉暗红火光 + 滚滚冲天浓烟！
    add_safe_point_light("L_Smelter1", (2.8, 24.0, 5.5), 220.0, (1.0, 0.34, 0.04), 0.7, col_l)
    add_safe_point_light("L_Smelter2", (3.0, 30.0, 5.2), 180.0, (1.0, 0.34, 0.04), 0.7, col_l)
    add_vol_smoke_plume("Smoke_Smelter1_Low",  Vector((1.5, 25.0, 9.2)),  Vector((2.1, 26.0, 18.0)), 1.2, 3.6, mats["smoke_dark"], col)
    add_vol_smoke_plume("Smoke_Smelter1_High", Vector((2.1, 26.0, 16.0)), Vector((3.8, 27.5, 26.5)), 2.8, 6.2, mats["smoke_white"], col)
    add_vol_smoke_plume("Smoke_Smelter2",      Vector((1.2, 31.0, 8.6)),  Vector((2.4, 32.5, 20.5)), 1.3, 4.2, mats["smoke_dark"], col)
    add_vol_smoke_plume("Smoke_DingRight",     Vector((4.25, -6.35, 3.10)), Vector((4.75, -6.0, 5.8)), 0.28, 0.92, mats["smoke_white"], col)

    # 左岸泥滩零星碎石、野草与远处雾林古树（退后近景巨树，展现开阔泥泞河滩！）
    rng = random.Random(704)
    if t_rock[0]:
        for i, (rx, ry, sz) in enumerate(((-5.8, -7.2, 0.72), (-6.8, -3.8, 0.85), (-7.2, 1.5, 0.95), (-6.2, -10.2, 0.65))):
            place_cc0(t_rock, f"ShoreRock_{i}", (rx, ry, 0.34), target_size=sz, rot_z=rng.uniform(0, math.tau), scale_xyz=(1.2, 1.0, 0.55), col=col_nat)
    if t_grass[0]:
        for i in range(54):
            gy = rng.uniform(-11.0, 36.0); rcx = -2.8 - max(0.0, gy - 8.0) * 0.14
            gx = rcx - 3.6 - rng.uniform(0.0, 5.2)
            place_cc0(t_grass, f"ShoreGrass_{i}", (gx, gy, 0.36 + rng.uniform(0.0, 0.35)), target_size=rng.uniform(0.55, 1.25), rot_z=rng.uniform(0, math.tau), col=col_nat)
    tree_pool = [t for t in (t_tree1, t_tree2) if t[0]]
    if tree_pool:
        for idx, (tx, ty, tz, sz) in enumerate((
            (-14.2, 22.0, 0.9, 13.0), (-15.0, 38.0, 1.1, 14.5), (-10.5, 55.0, 2.2, 14.0),
            ( -2.0, 58.0, 3.0, 13.5), ( 11.5, 16.5, 10.2, 7.8),
        )):
            place_cc0(tree_pool[idx % len(tree_pool)], f"WharfTree_{idx}", (tx, ty, tz), target_size=sz, rot_z=rng.uniform(0, math.tau), col=col_nat)

    # 8. 【1:1 概念原画 22.0mm 广角全收黄金机位 v2！】
    cd = bpy.data.cameras.new("Cam_Z04_V2")
    cd.lens = 22.0; cd.clip_start = 0.15; cd.clip_end = 500.0
    co = bpy.data.objects.new("Cam_Z04_V2", cd)
    co.location = Vector((-4.55, -12.85, 3.85))
    co.rotation_euler = (Vector((2.25, 7.2, 2.65)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(co)
    scene.camera = co

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(ZONES_DIR, "Z04_护坊运铜石埠码头.blend")
    jpg_path   = os.path.join(ZONES_DIR, "Z04_护坊运铜石埠码头.jpg")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z04 v2 Photoreal Stone Wharf rendered: {jpg_path}")


if __name__ == "__main__":
    build_Z04_v2()
