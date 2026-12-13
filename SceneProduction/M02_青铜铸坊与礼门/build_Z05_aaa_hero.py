# -*- coding: utf-8 -*-
"""
Z05 工匠夯土宿棚与炊烟小巷 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标杆，1:1 复刻周代工匠夯土宿棚与雨后炊烟小巷全貌：
1. 【25.5mm 纵深微雨泥泞小巷机位】：雨后反光水洼泥土巷道蜿蜒深入雾中夯土草房聚落，
   两侧粗砺夯土泥墙草房林立，左上巍峨风化周代夯土大城垣高耸入云并架设原木脚手架、长梯与崖顶木栅！
2. 【左前景陶艺工匠生活带】：靠墙双层木架 + 前景两张原木晾陶长凳满载轮制陶罐、陶碗与周代陶埙、
   大陶缸、凿石水槽、捆扎柴草束；中左挑檐茅草灶棚内红火土灶与淡青炊烟袅袅升腾，配守灶匠人！
3. 【右前景暖火门洞与三足炭盆】：苔石门阶之上的铁足炽炭火盆 + 粗砺泥墙木梁大门洞直透室内暖红灶火与立姿匠人，
   门外码放齐整劈柴垛、竖格木窗、绿锈周代青铜三足鼎、编织竹筐与中右泥轮制陶匠！
4. 【中巷动态叙事】：肩挑双竹筐扁担力夫迎面行于湿泥巷道，远处雾中两位归巷工匠剪影与层叠茅草屋脊！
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
        t = bpy.data.textures.new("M02_Z05_WallDisp", type='VORONOI')
        t.noise_scale = 0.68
        _DISP_WALL = t
    return _DISP_WALL


_DISP_CLAY = None
def get_clay_disp():
    global _DISP_CLAY
    if _DISP_CLAY is None:
        t = bpy.data.textures.new("M02_Z05_ClayDisp", type='CLOUDS')
        t.noise_scale = 0.22; t.noise_depth = 5
        _DISP_CLAY = t
    return _DISP_CLAY


_DISP_CLOTH = None
def get_cloth_disp():
    global _DISP_CLOTH
    if _DISP_CLOTH is None:
        t = bpy.data.textures.new("M02_Z05_ClothDisp", type='CLOUDS')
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
    lo.visible_camera = False; lo.visible_glossy = False
    lo.visible_transmission = False; lo.visible_volume_scatter = False
    col.objects.link(lo)
    return lo


# ==============================================================================
# 阴天微雨小巷电影光照 + Blender 5.1 Mist Pass & Fog Glow
# ==============================================================================
def setup_z05_lighting_and_comp(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z05_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.52

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(125.0))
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

    sd = bpy.data.lights.new("Z05_OvercastSun", type='SUN')
    sd.energy = 1.15; sd.color = (0.94, 0.96, 0.97); sd.angle = math.radians(52.0)
    so = bpy.data.objects.new("Z05_OvercastSun", sd)
    so.rotation_euler = (math.radians(48), math.radians(14), math.radians(-22))
    scene.collection.objects.link(so)

    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 15.0; world.mist_settings.depth = 68.0; world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z05_Comp", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")

    m_mul = ng.nodes.new("ShaderNodeMath"); m_mul.operation = 'MULTIPLY'; m_mul.inputs[1].default_value = 0.88
    ng.links.new(rl.outputs["Mist"], m_mul.inputs[0])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs[7].default_value = (0.75, 0.78, 0.79, 1.0)
    ng.links.new(m_mul.outputs["Value"], mix.inputs["Factor"]); ng.links.new(rl.outputs["Image"], mix.inputs[6])

    final_out = mix.outputs[2]
    try:
        glare = ng.nodes.new("CompositorNodeGlare")
        if "Type" in glare.inputs: glare.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in glare.inputs: glare.inputs["Threshold"].default_value = 1.50
        if "Strength" in glare.inputs: glare.inputs["Strength"].default_value = 0.28
        if "Size" in glare.inputs: glare.inputs["Size"].default_value = 0.65
        ng.links.new(mix.outputs[2], glare.inputs["Image"])
        final_out = glare.outputs["Image"]
    except Exception:
        pass

    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    gout = ng.nodes.new("NodeGroupOutput")
    ng.links.new(final_out, gout.inputs["Image"])
    scene.view_settings.exposure = 0.14


# ==============================================================================
# 世界坐标 BOX 投影 2K 实拍 PBR 着色器矩阵
# ==============================================================================
def _add_box_tex(nt, img_path, cs, vec_out, blend=0.25):
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = lib.load_img(img_path, cs)
    im.projection = 'BOX'; im.projection_blend = blend
    nt.links.new(vec_out, im.inputs["Vector"])
    return im


def make_wet_alley_mud_mat():
    """雨后反光水洼泥土小巷地面（车辙水洼低粗糙反射阴天天光 + 碎石泥巴强凹凸！）"""
    m = bpy.data.materials.new("Z05_WetAlleyMud")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Specular IOR Level"].default_value = 0.45
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (0.62, 0.62, 0.62)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.52, 0.52, 0.52)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"]); nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])
    d_md = os.path.join(lib.TEX_AAA, "brown_mud_02"); d_mr = os.path.join(lib.TEX_AAA, "brown_mud_rocks_01")
    a_m = _add_box_tex(nt, os.path.join(d_md, "Diffuse.jpg"), 'sRGB', mp1.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(d_mr, "Diffuse.jpg"), 'sRGB', mp2.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix"); mix0.data_type = 'RGBA'; mix0.inputs["Factor"].default_value = 0.48
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6]); nt.links.new(a_r.outputs["Color"], mix0.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.45; hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.76, 0.66, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 沿巷道 Y 方向伸展的雨水洼反光带！
    mp_p = nt.nodes.new("ShaderNodeMapping"); mp_p.inputs["Scale"].default_value = (0.85, 0.28, 1.0)
    nt.links.new(geom.outputs["Position"], mp_p.inputs["Vector"])
    ns_p = nt.nodes.new("ShaderNodeTexNoise"); ns_p.inputs["Scale"].default_value = 0.85; ns_p.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_p.outputs["Vector"], ns_p.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.38; cr_r.color_ramp.elements[0].color = (0.10, 0.10, 0.10, 1.0)
    cr_r.color_ramp.elements[1].position = 0.56; cr_r.color_ramp.elements[1].color = (0.86, 0.86, 0.86, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    # 水洼处微暗
    cr_d = nt.nodes.new("ShaderNodeValToRGB")
    cr_d.color_ramp.elements[0].position = 0.38; cr_d.color_ramp.elements[0].color = (0.62, 0.62, 0.60, 1.0)
    cr_d.color_ramp.elements[1].position = 0.56; cr_d.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_d.inputs["Fac"])
    mix_p = nt.nodes.new("ShaderNodeMix"); mix_p.data_type = 'RGBA'; mix_p.blend_type = 'MULTIPLY'; mix_p.inputs["Factor"].default_value = 0.85
    nt.links.new(tint.outputs[2], mix_p.inputs[6]); nt.links.new(cr_d.outputs["Color"], mix_p.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(mix_p.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.028
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_cob_hut_wall_mat():
    """手工粗泥抹面夯土草房墙壁（clay_plaster + sandstone_cracks 剥落坑洼 + 墙脚潮湿泥渍！）"""
    m = bpy.data.materials.new("Z05_CobHutWall")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Specular IOR Level"].default_value = 0.14; bsdf.inputs["Roughness"].default_value = 0.93
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.58, 0.58, 0.58)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster"); d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix"); mix0.data_type = 'RGBA'; mix0.inputs["Factor"].default_value = 0.36
    nt.links.new(a_c.outputs["Color"], mix0.inputs[6]); nt.links.new(a_s.outputs["Color"], mix0.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.54; hsv.inputs["Value"].default_value = 0.64
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (0.78, 0.64, 0.44, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 墙根潮湿压暗（Z < 0.75m）
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    mr_b = nt.nodes.new("ShaderNodeMapRange"); mr_b.clamp = True
    mr_b.inputs["From Min"].default_value = 0.0; mr_b.inputs["From Max"].default_value = 0.85
    mr_b.inputs["To Min"].default_value = 0.58; mr_b.inputs["To Max"].default_value = 1.0
    nt.links.new(sep_p.outputs["Z"], mr_b.inputs["Value"])
    mix_b = nt.nodes.new("ShaderNodeMix"); mix_b.data_type = 'RGBA'; mix_b.blend_type = 'MULTIPLY'; mix_b.inputs["Factor"].default_value = 0.85
    nt.links.new(tint.outputs[2], mix_b.inputs[6]); nt.links.new(mr_b.outputs["Result"], mix_b.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(mix_b.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.15; bp.inputs["Distance"].default_value = 0.055
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_rammed_earth_wall_mat():
    m = bpy.data.materials.new("Z05_ZhouRammedEarth")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Specular IOR Level"].default_value = 0.14; bsdf.inputs["Roughness"].default_value = 0.92
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.52)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mp_str = nt.nodes.new("ShaderNodeMapping"); mp_str.inputs["Scale"].default_value = (0.05, 0.05, 2.6)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise"); ns_str.inputs["Scale"].default_value = 1.6; ns_str.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.28; cr_str.color_ramp.elements[0].color = (0.58, 0.48, 0.34, 1.0)
    cr_str.color_ramp.elements[1].position = 0.74; cr_str.color_ramp.elements[1].color = (1.06, 0.92, 0.72, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.48; hsv.inputs["Value"].default_value = 0.62
    nt.links.new(a_s.outputs["Color"], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'; mix_c.blend_type = 'MULTIPLY'; mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6]); nt.links.new(cr_str.outputs["Color"], mix_c.inputs[7])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_s.outputs["Color"], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.72; b1.inputs["Distance"].default_value = 0.06
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.54; b2.inputs["Distance"].default_value = 0.04
    nt.links.new(ns_str.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"]); nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    m = bpy.data.materials.new("Z05_Thatch")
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
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.54; hsv.inputs["Value"].default_value = 0.66
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (0.80, 0.68, 0.46, 1.0)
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
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.44; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wispy_flame(strength=15.0):
    m = bpy.data.materials.new(f"Z05_WispyFlame_{strength:.0f}")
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
    m = bpy.data.materials.new(f"Z05_Embers_{strength:.0f}")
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


def make_vol_smoke(name, col_rgb=(0.76, 0.82, 0.86), dens=0.32):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (col_rgb[0], col_rgb[1], col_rgb[2], 1.0); vol.inputs["Anisotropy"].default_value = 0.40
    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, -1); mp.inputs["Scale"].default_value = (2, 2, 2)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'QUADRATIC_SPHERE'
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.72; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.34; cr.color_ramp.elements[0].color = (0,0,0,1)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1,1,1,1)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(gr.outputs["Fac"], m1.inputs[0]); nt.links.new(cr.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = dens
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(m2.outputs["Value"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_pottery_mat(name, tint_rgb, val=0.60, rough=0.58):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Specular IOR Level"].default_value = 0.30
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.2, 4.2, 4.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.35; hsv.inputs["Value"].default_value = val
    nt.links.new(a_c.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (tint_rgb[0], tint_rgb[1], tint_rgb[2], 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6]); nt.links.new(tint.outputs[2], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_c.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.16; bp.inputs["Distance"].default_value = 0.006
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_simple_mat(name, rgba, rough=0.78, spec=0.22):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba; bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


# ==============================================================================
# CC0 植被加载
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
                hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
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
    try: bpy.ops.import_scene.gltf(filepath=path)
    except Exception: return [], 1.0
    new_objs = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in new_objs if o.type == 'MESH']
    if not mesh_objs: return [], 1.0
    if center_single:
        mesh_objs = mesh_objs[:3]
        for o in mesh_objs: o.parent = None; o.location = (0, 0, 0)
    if foliage_sat is not None: _desaturate_foliage_materials(mesh_objs, sat=foliage_sat, val=0.72, tint=foliage_tint)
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
# 核心建筑模块：周代夯土泥墙草房（带真门洞、木格窗、蓬松悬山茅草顶与压草木杆石块！）
# ==============================================================================
def add_flame_cluster(name, parent, loc, scale, mat, col):
    bm_f = bmesh.new(); uv_l = bm_f.loops.layers.uv.verify()
    for fx, fy, sc_f in ((0.0, 0.0, 1.0), (-0.15*scale, 0.04*scale, 0.72), (0.14*scale, -0.04*scale, 0.74)):
        for i in range(4):
            ang = i * math.pi / 4.0 + 0.2 + fx; w = 0.24*scale*sc_f; h = 0.50*scale*sc_f
            dx, dy = math.cos(ang)*w, math.sin(ang)*w
            v0 = bm_f.verts.new((fx-dx, fy-dy, 0)); v1 = bm_f.verts.new((fx+dx, fy+dy, 0))
            v2 = bm_f.verts.new((fx+dx*0.72, fy+dy*0.72, h)); v3 = bm_f.verts.new((fx-dx*0.72, fy-dy*0.72, h))
            f = bm_f.faces.new((v0, v1, v2, v3))
            for lp, uvp in zip(f.loops, [(0,0),(1,0),(1,1),(0,1)]): lp[uv_l].uv = uvp
    mf = bpy.data.meshes.new(name); bm_f.to_mesh(mf); bm_f.free()
    fo = bpy.data.objects.new(name, mf); fo.location = loc; fo.data.materials.append(mat)
    fo.visible_shadow = False; fo.visible_volume_scatter = False
    if parent: fo.parent = parent
    col.objects.link(fo)
    return fo


def add_cob_thatch_hut(name, loc, rot_z, sx, sy, h_wall, h_ridge, mats, col, col_l=None,
                       door_side='right', has_interior_hearth=False):
    """周代工匠夯土泥墙草房（真开洞门框、木格竖条窗、双坡毛边茅草顶、压风细杆与压檐河石！）"""
    rng = random.Random(hash(name) & 0xFFFF)
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    hx, hy = sx * 0.5, sy * 0.5; thk = 0.34
    def att(o):
        if o: o.parent = p
        return o

    # 四壁（在朝向小巷的一侧开设真实门洞与木格窗！）
    face_x = hx if door_side == 'right' else -hx
    back_x = -face_x
    # 后墙与两端山墙
    wb = lib.add_box(f"{name}_WBack", min(back_x, back_x - (thk if back_x > 0 else -thk)), max(back_x, back_x - (thk if back_x > 0 else -thk)),
                     -hy, hy, -0.05, h_wall, mats["cob_wall"], col, bevel=0.04)
    apply_weathering(wb, strength=0.032, subdiv=1); att(wb)
    for sy_g in (-hy, hy):
        y0 = sy_g if sy_g < 0 else sy_g - thk; y1 = y0 + thk
        wg = lib.add_box(f"{name}_WGab_{sy_g:.1f}", -hx, hx, y0, y1, -0.05, h_wall, mats["cob_wall"], col, bevel=0.04)
        apply_weathering(wg, strength=0.032, subdiv=1); att(wg)
        # 山墙三角尖
        bm_g = bmesh.new()
        v0 = bm_g.verts.new((-hx, y0, h_wall-0.05)); v1 = bm_g.verts.new((hx, y0, h_wall-0.05)); v2 = bm_g.verts.new((0, y0, h_ridge))
        v3 = bm_g.verts.new((-hx, y1, h_wall-0.05)); v4 = bm_g.verts.new((hx, y1, h_wall-0.05)); v5 = bm_g.verts.new((0, y1, h_ridge))
        for f in ((0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)): bm_g.faces.new([[v0,v1,v2,v3,v4,v5][k] for k in f])
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces[:])
        att(lib.finalize(f"{name}_GableTri_{sy_g:.1f}", bm_g, (0, 0, 0), mats["cob_wall"], col, uv=0.6))

    # 临巷正墙（带真开洞大门 Y ∈ [-0.6, +0.6] 与竖格木窗 Y ∈ [-2.1, -1.35]）
    fx0 = face_x - thk if face_x > 0 else face_x; fx1 = fx0 + thk
    for sname, wy0, wy1, wz0, wz1 in (
        ("WF_A", -hy, -2.1, -0.05, h_wall),
        ("WF_WinBot", -2.1, -1.30, -0.05, 1.08),
        ("WF_WinTop", -2.1, -1.30, 1.92, h_wall),
        ("WF_Mid", -1.30, -0.58, -0.05, h_wall),
        ("WF_DoorTop", -0.58, 0.58, 2.08, h_wall),
        ("WF_B", 0.58, hy, -0.05, h_wall),
    ):
        if wy1 <= wy0: continue
        seg = lib.add_box(f"{name}_{sname}", fx0, fx1, wy0, wy1, wz0, wz1, mats["cob_wall"], col, bevel=0.03)
        apply_weathering(seg, strength=0.025, subdiv=1); att(seg)

    # 门框粗木过梁与立梃 + 窗棂木格
    att(lib.add_box(f"{name}_Lintel", fx0-0.05, fx1+0.05, -0.82, 0.82, 2.04, 2.20, mats["timber"], col, bevel=0.015))
    for dy in (-0.56, 0.56):
        att(lib.add_box(f"{name}_Jamb_{dy:.2f}", fx0-0.02, fx1+0.02, dy-0.05, dy+0.05, 0.0, 2.08, mats["timber"], col, bevel=0.01))
    att(lib.add_box(f"{name}_WinSill", fx0-0.04, fx1+0.04, -2.16, -1.24, 1.04, 1.12, mats["timber"], col))
    att(lib.add_box(f"{name}_WinHead", fx0-0.04, fx1+0.04, -2.16, -1.24, 1.88, 1.96, mats["timber"], col))
    for bi in range(5):
        by_b = -2.02 + bi * 0.16
        att(lib.add_cyl(f"{name}_Bar_{bi}", (fx0+fx1)*0.5, by_b, 1.10, 1.90, 0.022, 0.022, 6, mats["timber"], col))

    # 室内暗底与可选右前暖火内灶！（1:1 复刻右前门洞内暖橙火灶与匠人！）
    att(lib.add_box(f"{name}_IntFloor", -hx+0.1, hx-0.1, -hy+0.1, hy-0.1, -0.02, 0.06, mats["dark_void"], col))
    if has_interior_hearth:
        # 室内拱形暖火土灶（严密对准大门洞视线，让暖橙火光与匠人轮廓直透小巷！）
        hx_in = -0.15 if door_side == 'left' else 0.15
        att(lib.add_box(f"{name}_HearthBase", hx_in-0.65, hx_in+0.65, -0.65, 0.65, 0.0, 0.78, mats["cob_wall"], col, bevel=0.04))
        att(lib.add_cyl(f"{name}_HearthHood", hx_in, 0.0, 0.78, 1.75, 0.62, 0.30, 14, mats["cob_wall"], col))
        em_o = lib.add_box(f"{name}_HearthEmber", hx_in-0.45, hx_in+0.45, -0.36, 0.36, 0.76, 0.94, mats["embers"], col)
        em_o.visible_volume_scatter = False; att(em_o)
        add_flame_cluster(f"{name}_IntFlame", p, (hx_in - (0.25 if door_side=='left' else -0.25), -0.05, 0.88), 1.15, mats["wispy_flame"], col)
        if col_l:
            rot_m = Matrix.Rotation(rot_z, 4, 'Z')
            lw = Vector(loc) + (rot_m @ Vector((hx_in + (-0.65 if door_side == 'left' else 0.65), 0.0, 1.25)))
            add_safe_point_light(f"L_{name}_Hearth", (lw.x, lw.y, lw.z), 220.0, (1.0, 0.38, 0.06), 0.30, col_l)
    else:
        # 半掩旧木板门
        door = lib.add_box(f"{name}_DoorLeaf", -0.03, 0.03, 0.0, 0.96, 0.04, 2.02, mats["planks"], col, bevel=0.01)
        door.location = ((fx0+fx1)*0.5, -0.54, 0.0); door.rotation_euler = (0, 0, math.radians(-55 if door_side == 'right' else 55))
        att(door)

    # 双坡厚重毛边茅草屋顶 + 压风木杆与压草石块！
    slope_len = math.hypot(hx + 0.65, h_ridge - (h_wall - 0.32))
    for side in (-1, 1):
        bm_t = bmesh.new(); nx_t, ny_t = 12, 40; tgrid = []
        for ix in range(nx_t + 1):
            fx = ix / nx_t; xx = side * fx * (hx + 0.72)
            zz = h_ridge + 0.08 - fx * (h_ridge - (h_wall - 0.36))
            row = [bm_t.verts.new((xx + (side*rng.uniform(-0.04, 0.09) if ix==nx_t else 0), -hy - 0.45 + (iy/ny_t)*(sy + 0.90), zz + ((-0.07 + rng.uniform(-0.04, 0.02)) if ix==nx_t else rng.uniform(-0.012, 0.015)))) for iy in range(ny_t + 1)]
            tgrid.append(row)
        uv_l = bm_t.loops.layers.uv.verify()
        for ix in range(nx_t):
            for iy in range(ny_t):
                f = bm_t.faces.new((tgrid[ix][iy], tgrid[ix][iy+1], tgrid[ix+1][iy+1], tgrid[ix+1][iy]))
                for lp in f.loops: lp[uv_l].uv = ((lp.vert.co.y + hy + 0.5)*0.48, abs(lp.vert.co.x)*0.52)
        bmesh.ops.solidify(bm_t, geom=bm_t.faces[:], thickness=0.14)
        bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces[:])
        mt = bpy.data.meshes.new(f"{name}_Roof_{side}"); bm_t.to_mesh(mt); bm_t.free()
        for poly in mt.polygons: poly.use_smooth = True
        tho = bpy.data.objects.new(f"{name}_Roof_{side}", mt); tho.data.materials.append(mats["thatch"]); att(tho); col.objects.link(tho)
        apply_weathering(tho, strength=0.026, subdiv=1)

        # 压草横细杆 + 4 块防风压檐河卵石！
        for py_f in (0.22, 0.55, 0.84):
            px_s = side * py_f * (hx + 0.56); pz_s = h_ridge + 0.22 - py_f * (h_ridge - (h_wall - 0.30))
            wp = lib.add_cyl(f"{name}_WP_{side}_{py_f:.2f}", 0, 0, -hy - 0.35, hy + 0.35, 0.026, 0.020, 7, mats["timber"], col)
            if wp: wp.location = (px_s, 0, pz_s); wp.rotation_euler = (math.pi*0.5, 0, rng.uniform(-0.02, 0.02)); att(wp)
        for si in range(4):
            sy_r = -hy*0.7 + si * (sy*0.48)
            bm_r = bmesh.new(); bmesh.ops.create_icosphere(bm_r, subdivisions=1, radius=0.11)
            for v in bm_r.verts: v.co.z *= 0.55; v.co.x *= 1.2
            att(lib.finalize(f"{name}_RoofStone_{side}_{si}", bm_r, (side*(hx+0.25), sy_r, h_wall - 0.04), mats["stone_curb"], col))
    return p


# ==============================================================================
# 左上雄浑周代夯土大城垣 + 木脚手架长梯与木栅
# ==============================================================================
def add_backdrop_city_wall_and_scaffolding(mats, col):
    rng = random.Random(505)
    p = bpy.data.objects.new("Z05_BackdropCitadel", None)
    p.location = (-7.5, 4.0, 0.0); p.rotation_euler = (0, 0, math.radians(-16.0)); col.objects.link(p)
    def att(o):
        if o: o.parent = p
        return o

    # 分段巍峨风化夯土城墙与突出马面（紧压草房屋脊之后！）
    for i, (y0, y1, h, x1) in enumerate(((-12.0, 2.0, 10.6, 0.6), (1.8, 13.5, 9.6, 0.2), (13.0, 28.0, 8.2, -0.4))):
        w = lib.add_tapered_terrace(f"WallSeg_{i}", -6.5, x1, y0, y1, 2.0, h, 1.4, mats["rammed_earth"], col, uv=0.32)
        apply_weathering(w, strength=0.32, subdiv=2, tex=get_wall_disp()); att(w)
    for bi, (by, bw, bh) in enumerate(((-4.5, 4.8, 11.4), (7.2, 4.4, 10.4))):
        b = lib.add_tapered_terrace(f"WallBast_{bi}", -3.2, 2.0, by-bw*0.5, by+bw*0.5, 2.0, bh, 1.3, mats["rammed_earth"], col, uv=0.32)
        apply_weathering(b, strength=0.35, subdiv=2, tex=get_wall_disp()); att(b)

    # 两座贴墙木脚手架平台 + 斜靠长木梯（1:1 复刻原画中左上标志性施工木架！）
    for si, (sy_c, sz_deck) in enumerate(((1.5, 7.6), (11.8, 6.8))):
        sx_c = 1.4
        for dx in (-1.4, 0.0, 1.4):
            att(lib.add_cyl(f"Scaf_P_{si}_{dx:.1f}", sx_c+0.6, sy_c+dx, 3.5, sz_deck+1.2, 0.075, 0.062, 7, mats["timber"], col))
        att(lib.add_box(f"Scaf_Deck_{si}", sx_c-0.8, sx_c+0.9, sy_c-1.6, sy_c+1.6, sz_deck, sz_deck+0.12, mats["planks"], col))
        # 斜靠长梯（双梯帮 + 9 级横档）
        for ly in (-0.28, 0.28):
            p0 = Vector((sx_c+1.8, sy_c+1.1+ly, 4.2)); p1 = Vector((sx_c+0.6, sy_c+1.1+ly, sz_deck+0.8))
            dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            bm_l = bmesh.new()
            bmesh.ops.create_cone(bm_l, cap_ends=True, segments=6, radius1=0.042, radius2=0.038, depth=dv.length,
                                  matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
            att(lib.finalize(f"Ladder_Rail_{si}_{ly:.2f}", bm_l, (0, 0, 0), mats["timber"], col))
        for ri in range(8):
            t = (ri + 1) / 9.0; lx = (sx_c+1.8)*(1-t) + (sx_c+0.6)*t; lz = 4.2*(1-t) + (sz_deck+0.8)*t
            att(lib.add_box(f"Ladder_Rung_{si}_{ri}", lx-0.025, lx+0.025, sy_c+0.82, sy_c+1.38, lz-0.025, lz+0.025, mats["timber"], col))

    # 城顶木栅防线
    bm_pal = bmesh.new()
    for i in range(60):
        py = 9.0 + i * 0.30; ph = rng.uniform(1.3, 1.8)
        m = Matrix.Translation((-0.6, py, 8.2 + ph*0.5))
        bmesh.ops.create_cone(bm_pal, cap_ends=True, segments=6, radius1=0.072, radius2=0.042, depth=ph, matrix=m)
    att(lib.finalize("Citadel_TopPalisade", bm_pal, (0, 0, 0), mats["timber"], col, uv=1.0))


# ==============================================================================
# 手工陶器、晾陶凳、竹筐、炭盆、青铜鼎与雕塑级小巷工匠群像
# ==============================================================================
def add_clay_jar(name, loc, scale, mat, col):
    profile = [(0.14, 0.0), (0.21, 0.09), (0.26, 0.23), (0.25, 0.36), (0.18, 0.45), (0.15, 0.50), (0.18, 0.53)]
    bm = bmesh.new(); segs = 20; rvs = []
    for r, z in profile:
        rvs.append([bm.verts.new((math.cos(s*math.tau/segs)*r*scale, math.sin(s*math.tau/segs)*r*scale, z*scale)) for s in range(segs)])
    for ir in range(len(rvs) - 1):
        for s in range(segs):
            sn = (s + 1) % segs; bm.faces.new((rvs[ir][s], rvs[ir][sn], rvs[ir+1][sn], rvs[ir+1][s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=1.8, smooth=True)


def add_clay_bowl(name, loc, r_top, h, mat, col):
    bm = bmesh.new(); segs = 20; rings = 8; out_r = []
    for ir in range(rings + 1):
        t = ir / rings; ro = r_top * (0.48 + 0.52 * math.sin(t * math.pi * 0.5))
        out_r.append([bm.verts.new((math.cos(s*math.tau/segs)*ro, math.sin(s*math.tau/segs)*ro, t*h)) for s in range(segs)])
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs; bm.faces.new((out_r[ir][s], out_r[ir][sn], out_r[ir+1][sn], out_r[ir+1][s]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.018)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=1.8, smooth=True)


def add_wicker_basket(name, loc, r_bot, r_top, h, mat, col):
    bm = bmesh.new(); segs = 22; rings = 10; out_r = []
    for ir in range(rings + 1):
        t = ir / rings; ro = r_bot + (r_top - r_bot)*(t**0.85) + 0.008*math.sin(t*math.pi*12.0)
        out_r.append([bm.verts.new((math.cos(s*math.tau/segs)*ro, math.sin(s*math.tau/segs)*ro, t*h)) for s in range(segs)])
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs; bm.faces.new((out_r[ir][s], out_r[ir][sn], out_r[ir+1][sn], out_r[ir+1][s]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.022)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=2.2, smooth=True)


def add_pottery_bench(name, loc, rot_z, length, width, h, pot_mats, mats, col, seed=1):
    rng = random.Random(seed)
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    hl, hw = length*0.5, width*0.5
    # 多条粗糙木板凳面 + 粗木腿
    for pi in range(3):
        py = -hw + (pi + 0.5) * (width / 3.0)
        lib.add_box(f"{name}_Plk{pi}", -hl, hl, py - width*0.15, py + width*0.15, h - 0.05, h, mats["planks"], col, bevel=0.008).parent = p
    for sx in (-hl*0.80, hl*0.80):
        for sy in (-hw*0.72, hw*0.72):
            lib.add_box(f"{name}_Leg_{sx:.2f}_{sy:.2f}", sx-0.035, sx+0.035, sy-0.035, sy+0.035, 0.0, h-0.04, mats["timber"], col).parent = p
    # 凳面摆满各式周代陶罐、陶碗与陶埙！
    cols = max(4, int(length / 0.34))
    for ri, ry in enumerate((-hw*0.42, hw*0.42)):
        for ci in range(cols):
            rx = -hl + 0.22 + ci * ((length - 0.44) / max(1, cols - 1)) + rng.uniform(-0.03, 0.03)
            pm = pot_mats[(ci + ri*2 + seed) % len(pot_mats)]
            if (ci + ri) % 3 == 0:
                add_clay_bowl(f"{name}_B_{ri}_{ci}", (rx, ry, h), rng.uniform(0.11, 0.15), rng.uniform(0.08, 0.12), pm, col).parent = p
            else:
                add_clay_jar(f"{name}_J_{ri}_{ci}", (rx, ry, h), rng.uniform(0.45, 0.68), pm, col).parent = p
    return p


def _draped_torso(name, parent, p_bot, p_top, rx_b, ry_b, rx_t, ry_t, mat, col, seed=1):
    dv = p_top - p_bot; h = dv.length
    rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bm = bmesh.new(); segs = 22; rings = 12; rvs = []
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
            sn = (s + 1) % segs; bm.faces.new((rvs[ir][s], rvs[ir][sn], rvs[ir+1][sn], rvs[ir+1][s]))
    vb = bm.verts.new((0, 0, -h*0.5)); vt = bm.verts.new((0, 0, h*0.5))
    for s in range(segs):
        sn = (s + 1) % segs; bm.faces.new((vb, rvs[0][sn], rvs[0][s])); bm.faces.new((vt, rvs[-1][s], rvs[-1][sn]))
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


def add_alley_artisan(name, loc, rot_z, mats, col, role='carrier'):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    for sx in (-0.11, 0.11):
        _limb(f"{name}_Leg_{sx:.2f}", p, Vector((sx, 0, 0.04)), Vector((sx, 0, 0.78)), 0.054, 0.074, mats["hemp_dark"], col, cloth=True)
    _draped_torso(f"{name}_Robe", p, Vector((0, 0.02, 0.56)), Vector((0, -0.06, 1.38)), 0.23, 0.18, 0.21, 0.16, mats["hemp_robe"], col, seed=hash(name)%9)
    _draped_torso(f"{name}_Sash", p, Vector((0, 0, 0.88)), Vector((0, -0.02, 0.95)), 0.20, 0.16, 0.20, 0.16, mats["hemp_dark"], col, seed=2)
    bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=14, v_segments=10, radius=0.088)
    lib.finalize(f"{name}_Head", bm_h, (0, -0.08, 1.50), mats["skin"], col, smooth=True).parent = p
    lib.add_cyl(f"{name}_Cap", 0, -0.06, 1.54, 1.62, 0.094, 0.088, 12, mats["cloth_wrap"], col).parent = p
    if role == 'carrier':
        # 扁担挑夫：紧贴肩膀自然抬肘扶稳长扁担 + 两侧悬吊双竹筐！
        _limb(f"{name}_ArmL", p, Vector((-0.17, -0.02, 1.30)), Vector((-0.34, -0.06, 1.24)), 0.062, 0.048, mats["hemp_robe"], col, cloth=True)
        _limb(f"{name}_ArmLF",p, Vector((-0.34, -0.06, 1.24)), Vector((-0.30, -0.08, 1.38)), 0.050, 0.040, mats["hemp_robe"], col, cloth=True)
        _limb(f"{name}_ArmR", p, Vector(( 0.17, -0.02, 1.30)), Vector(( 0.34, -0.06, 1.24)), 0.062, 0.048, mats["hemp_robe"], col, cloth=True)
        _limb(f"{name}_ArmRF",p, Vector(( 0.34, -0.06, 1.24)), Vector(( 0.30, -0.08, 1.38)), 0.050, 0.040, mats["hemp_robe"], col, cloth=True)
        pole = lib.add_cyl(f"{name}_Pole", 0, 0, -1.02, 1.02, 0.026, 0.022, 8, mats["timber"], col)
        if pole: pole.location = (0, -0.06, 1.38); pole.rotation_euler = (0, math.pi*0.5, 0); pole.parent = p
        for sx in (-0.86, 0.86):
            lib.add_cyl(f"{name}_Rope_{sx:.1f}", sx, -0.06, 0.65, 1.38, 0.012, 0.012, 6, mats["rope_dark"], col).parent = p
            add_wicker_basket(f"{name}_Bsk_{sx:.1f}", (sx, -0.06, 0.36), 0.16, 0.24, 0.30, mats["wicker"], col).parent = p
    else:
        # 自然前倾守灶/制陶匠人（双臂紧贴躯干向前自然弯曲干活！）
        _limb(f"{name}_ArmL", p, Vector((-0.17, -0.04, 1.28)), Vector((-0.18, -0.22, 1.04)), 0.064, 0.048, mats["hemp_robe"], col, cloth=True)
        _limb(f"{name}_ArmLF",p, Vector((-0.18, -0.22, 1.04)), Vector((-0.10, -0.44, 0.96)), 0.052, 0.040, mats["hemp_robe"], col, cloth=True)
        _limb(f"{name}_ArmR", p, Vector(( 0.17, -0.04, 1.28)), Vector(( 0.18, -0.22, 1.04)), 0.064, 0.048, mats["hemp_robe"], col, cloth=True)
        _limb(f"{name}_ArmRF",p, Vector(( 0.18, -0.22, 1.04)), Vector(( 0.10, -0.44, 0.96)), 0.052, 0.040, mats["hemp_robe"], col, cloth=True)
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
# 主场景组装：Z05 工匠夯土宿棚与炊烟小巷 v1
# ==============================================================================
def build_Z05_v1():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()
    mats = det.add_extra_materials(mats)

    mats["alley_mud"]     = make_wet_alley_mud_mat()
    mats["cob_wall"]      = make_cob_hut_wall_mat()
    mats["rammed_earth"]  = make_rammed_earth_wall_mat()
    mats["thatch"]        = make_thatch_mat()
    mats["wispy_flame"]   = make_wispy_flame(15.0)
    mats["embers"]        = make_glowing_embers(9.5, threshold=0.58)
    mats["smoke_cook"]    = make_vol_smoke("Z05_CookSmoke", (0.78, 0.84, 0.88), dens=0.22)
    mats["smoke_thin"]    = make_vol_smoke("Z05_CookSmokeThin", (0.80, 0.85, 0.88), dens=0.14)

    mats["stone_curb"]    = lib._make_photo_pbr("Z05_StoneCurb", "mossy_stone_wall", uv_scale=0.85, sat=0.38, val=0.54, tint=(0.74,0.78,0.70,1.0), rough_bias=0.14, norm_str=1.35, add_moss=True)
    mats["timber"]        = lib._make_photo_pbr("Z05_Timber", "moss_wood", uv_scale=1.20, sat=0.36, val=0.36, tint=(0.68,0.60,0.48,1.0), rough_bias=0.20, norm_str=1.40)
    mats["planks"]        = lib._make_photo_pbr("Z05_Planks", "weathered_brown_planks", uv_scale=1.15, sat=0.40, val=0.46, tint=(0.74,0.64,0.52,1.0), rough_bias=0.16, norm_str=1.25)
    mats["wicker"]        = lib._make_photo_pbr("Z05_Wicker", "reed_roof_04", uv_scale=3.0, sat=0.58, val=0.50, tint=(0.80,0.64,0.42,1.0), rough_bias=0.20, norm_str=1.40, add_streaks=False)
    mats["rope_dark"]     = lib._make_photo_pbr("Z05_RopeDark", "reed_roof_04", uv_scale=3.2, sat=0.52, val=0.38, tint=(0.74,0.60,0.40,1.0), rough_bias=0.22, norm_str=1.45, add_streaks=False)
    mats["bronze_patina"] = lib._make_photo_pbr("Z05_BronzePatina", "green_metal_rust", uv_scale=1.30, sat=0.72, val=0.56, tint=(0.46,0.80,0.64,1.0), rough_bias=0.06, norm_str=1.25)
    mats["iron_dark"]     = lib._make_photo_pbr("Z05_DarkIron", "rust_coarse_01", uv_scale=1.4, sat=0.24, val=0.22, tint=(0.44,0.42,0.40,1.0), rough_bias=0.10, norm_str=1.10)

    mats["hemp_robe"]     = make_woven_hemp_mat("Z05_HempRobe",  (0.16, 0.13, 0.092), (0.09, 0.072, 0.050))
    mats["hemp_dark"]     = make_woven_hemp_mat("Z05_HempDark",  (0.075, 0.062, 0.046), (0.042, 0.035, 0.025))
    mats["cloth_wrap"]    = make_woven_hemp_mat("Z05_ClothWrap", (0.24, 0.21, 0.16), (0.14, 0.12, 0.09))
    mats["skin"]          = make_simple_mat("Z05_Skin", (0.22, 0.125, 0.080, 1.0), rough=0.74)

    pot_mats = [
        make_pottery_mat("Z05_PotBuff",  (0.86, 0.74, 0.56), val=0.72, rough=0.62),
        make_pottery_mat("Z05_PotTerra", (0.86, 0.52, 0.34), val=0.66, rough=0.58),
        make_pottery_mat("Z05_PotBrown", (0.62, 0.44, 0.32), val=0.54, rough=0.54),
        make_pottery_mat("Z05_PotGray",  (0.46, 0.44, 0.42), val=0.46, rough=0.60),
    ]

    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    scene.cycles.transparent_max_bounces = 10
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 1.6
    scene.cycles.volume_max_steps = 64
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    setup_z05_lighting_and_comp(scene)

    col      = make_col("Z05_Architecture")
    col_prp  = make_col("Z05_PotteryAndFigures")
    col_nat  = make_col("Z05_CC0_Nature")
    col_l    = make_col("Z05_Lights")
    col_tmpl = make_col("Z05_Templates_Hidden")
    col_tmpl.hide_render = True; col_tmpl.hide_viewport = True

    t_grass  = load_gltf_template("grass_medium_01", col_tmpl, center_single=True, foliage_sat=0.48, foliage_tint=(0.76, 0.78, 0.54, 1.0))
    t_tree1  = load_gltf_template("island_tree_01", col_tmpl, foliage_sat=0.44, foliage_tint=(0.72, 0.78, 0.66, 1.0))

    # 1. 微雨泥泞反光水洼小巷地面 + 远景连绵雾山（稳托远树，绝不悬空！）+ 右侧古苔石路缘台阶
    def alley_z(x, y):
        rut = -0.045 * math.exp(-((x + 0.15) / 1.5)**2)
        z = rut + math.sin(x*1.4 + y*0.9)*0.020 + math.cos(x*3.1 - y*2.4)*0.012
        if y > 22.0:
            z += (y - 22.0) * 0.34 * (0.75 + 0.25 * math.sin(x * 0.12))
        return z

    bm = bmesh.new(); nx, ny = 48, 68; grid = []
    for iy in range(ny + 1):
        y = -11.0 + (iy / ny) * 62.0; row = []
        for ix in range(nx + 1):
            x = -14.0 + (ix / nx) * 28.0
            row.append(bm.verts.new((x, y, alley_z(x, y))))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx): bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lib.finalize("Z05_AlleyGround", bm, (0, 0, 0), mats["alley_mud"], col, uv=1.0, smooth=True)

    # 右侧石砌台阶路缘（Y = -6.8..+2.0）
    rng = random.Random(510)
    for ci in range(11):
        cy = -6.8 + ci * 0.84
        st = lib.add_box(f"RightCurb_{ci}", 1.85 + rng.uniform(-0.08, 0.08), 2.95, cy, cy + 0.80, -0.04, 0.24 + rng.uniform(-0.02, 0.02), mats["stone_curb"], col, bevel=0.03)
        apply_weathering(st, strength=0.02, subdiv=1)

    # 2. 左上巍峨周代夯土城垣与木脚手架长梯
    add_backdrop_city_wall_and_scaffolding(mats, col)

    # 3. 舒展夹巷夯土泥墙茅草工匠宿棚（左右各拓宽 0.5m，完整露出城墙脚手架与全巷陶器！）
    add_cob_thatch_hut("Hut_LeftFront", (-4.65, -3.55, 0.0), math.radians(-3.0), 3.6, 5.4, 2.55, 3.85, mats, col, col_l, door_side='right')
    add_cob_thatch_hut("Hut_LeftMid",   (-4.10,  5.65, 0.0), math.radians(-6.0), 3.6, 5.8, 2.50, 3.75, mats, col, col_l, door_side='right')
    add_cob_thatch_hut("Hut_FarEnd",    (-0.75, 16.50, 0.0), math.radians(-20.0),4.4, 5.2, 2.65, 4.05, mats, col, col_l, door_side='right')
    add_cob_thatch_hut("Hut_RightFront",( 4.65, -3.45, 0.0), math.radians(4.0),  3.6, 5.6, 2.75, 4.10, mats, col, col_l, door_side='left', has_interior_hearth=True)
    add_cob_thatch_hut("Hut_RightMid",  ( 4.10,  5.85, 0.0), math.radians(6.0),  3.6, 5.8, 2.55, 3.85, mats, col, col_l, door_side='left')
    add_cob_thatch_hut("Hut_RightFar",  ( 3.15, 14.00, 0.0), math.radians(10.0), 3.4, 5.2, 2.50, 3.75, mats, col, col_l, door_side='left')

    # 左中斜坡茅草灶棚 + 拱形红火土灶 + 柔和淡青炊烟！
    for px, py, zh in ((-2.85, -0.35, 2.65), (-2.85, 2.45, 2.65), (-1.25, -0.35, 2.15), (-1.25, 2.45, 2.15)):
        lib.add_cyl(f"LeftShed_P_{px:.1f}_{py:.1f}", px, py, -0.04, zh, 0.082, 0.072, 8, mats["timber"], col)
    sr = lib.add_box("LeftShed_Roof", -1.05, 1.05, -1.65, 1.65, -0.07, 0.07, mats["thatch"], col, bevel=0.025)
    sr.location = (-2.05, 1.05, 2.42); sr.rotation_euler = (0.0, math.radians(16.0), 0.0)
    apply_weathering(sr, strength=0.022, subdiv=1)

    lib.add_box("LeftHearth_Base", -2.65, -1.65, 0.65, 1.85, 0.0, 0.72, mats["cob_wall"], col, bevel=0.04)
    lib.add_cyl("LeftHearth_Dome", -2.15, 1.25, 0.68, 1.68, 0.56, 0.24, 14, mats["cob_wall"], col)
    em_lh = lib.add_box("LeftHearth_Fire", -1.85, -1.55, 0.98, 1.52, 0.68, 0.98, mats["embers"], col)
    em_lh.visible_volume_scatter = False
    add_flame_cluster("LeftHearth_Flm", None, (-1.65, 1.25, 0.78), 0.80, mats["wispy_flame"], col)
    add_safe_point_light("L_LeftHearth", (-1.35, 1.25, 1.05), 115.0, (1.0, 0.36, 0.05), 0.25, col_l)
    add_vol_smoke_plume("Smoke_LeftHearth1", Vector((-2.15, 1.25, 2.55)), Vector((-1.65, 2.05, 5.20)), 0.38, 1.15, mats["smoke_cook"], col)
    add_vol_smoke_plume("Smoke_LeftHearth2", Vector((-1.65, 2.05, 4.40)), Vector((-0.75, 3.40, 8.20)), 0.85, 2.35, mats["smoke_thin"], col)

    # 4. 前景与小巷高密叙事陶器、木凳、暖木劈柴垛、青铜鼎、陶轮石盘与三足炭盆！
    add_pottery_bench("ForeLeft_Bench1", (-1.85, -5.05, 0.0), math.radians(-62.0), 1.95, 0.64, 0.56, pot_mats, mats, col_prp, seed=11)
    add_pottery_bench("MidLeft_Bench2",  (-1.62, -1.55, 0.0), math.radians(-78.0), 1.72, 0.58, 0.68, pot_mats, mats, col_prp, seed=22)
    add_clay_jar("ForeLeft_BigVat", (-0.95, -5.45, 0.0), 1.15, pot_mats[2], col_prp)
    lib.add_box("MidLeft_StoneTrough", -1.12, -0.45, -2.75, -2.15, 0.0, 0.38, mats["stone_curb"], col_prp, bevel=0.03)
    # 右中制陶石轮盘 + 正在拉坯的陶罐！
    lib.add_cyl("Potter_WheelBase", 1.38, 1.05, 0.0, 0.62, 0.36, 0.34, 18, mats["stone_curb"], col_prp)
    add_clay_jar("Potter_WetPot", (1.38, 1.05, 0.62), 0.68, pot_mats[0], col_prp)

    # 右前路缘绿锈周代青铜三足鼎 + 门口三足生铁炭火盆！
    for k in range(3):
        ang = k * math.tau / 3.0
        lib.add_cyl(f"Ding_L{k}", 1.82 + math.cos(ang)*0.18, -1.65 + math.sin(ang)*0.18, 0.22, 0.54, 0.04, 0.06, 10, mats["bronze_patina"], col_prp)
    bm_d = bmesh.new(); bmesh.ops.create_uvsphere(bm_d, u_segments=20, v_segments=12, radius=0.29)
    for v in bm_d.verts:
        v.co.z *= 0.78
        if v.co.z > 0.16: v.co.z = 0.16
    lib.finalize("Alley_BronzeDing", bm_d, (1.82, -1.65, 0.64), mats["bronze_patina"], col_prp, smooth=True)
    lib.add_cyl("Alley_DingRim", 1.82, -1.65, 0.76, 0.82, 0.30, 0.32, 20, mats["bronze_patina"], col_prp)

    bx, by = 2.08, -5.25
    for k in range(3):
        ang = k * math.tau / 3.0
        lib.add_cyl(f"Braz_L{k}", bx+math.cos(ang)*0.22, by+math.sin(ang)*0.22, 0.0, 0.28, 0.025, 0.032, 6, mats["iron_dark"], col_prp)
    bm_b = bmesh.new(); bmesh.ops.create_uvsphere(bm_b, u_segments=18, v_segments=10, radius=0.34)
    for v in bm_b.verts:
        v.co.z *= 0.48
        if v.co.z > 0.07: v.co.z = 0.07
    lib.finalize("Right_IronBrazier", bm_b, (bx, by, 0.32), mats["iron_dark"], col_prp, smooth=True)
    em_rb = lib.add_cyl("Right_BrazCoal", bx, by, 0.32, 0.42, 0.28, 0.23, 14, mats["embers"], col_prp)
    em_rb.visible_volume_scatter = False
    add_flame_cluster("Right_BrazFlm", None, (bx, by, 0.38), 0.58, mats["wispy_flame"], col_prp)
    add_safe_point_light("L_RightBrazier", (bx, by, 0.72), 68.0, (1.0, 0.38, 0.06), 0.20, col_l)

    add_wicker_basket("Alley_Basket1", (0.95, -2.55, 0.0), 0.20, 0.28, 0.38, mats["wicker"], col_prp)
    add_wicker_basket("Alley_Basket2", (0.78,  0.35, 0.0), 0.22, 0.30, 0.42, mats["wicker"], col_prp)
    for row in range(6):
        for ci in range(7 - row//2):
            lg = lib.add_cyl(f"RightWood_{row}_{ci}", 0, 0, -0.35 + rng.uniform(-0.05, 0.05), 0.35 + rng.uniform(-0.05, 0.05), 0.064, 0.056, 7, mats["planks"], col_prp)
            if lg: lg.location = (2.48, -2.55 + ci*0.16, 0.28 + row*0.13); lg.rotation_euler = (0, math.pi*0.5, rng.uniform(-0.10, 0.10))
    for row in range(5):
        for ci in range(6):
            lg = lib.add_cyl(f"LeftWood_{row}_{ci}", 0, 0, -0.35, 0.35, 0.058, 0.052, 7, mats["planks"], col_prp)
            if lg: lg.location = (-2.48, -1.65 + ci*0.15, 0.08 + row*0.12); lg.rotation_euler = (0, math.pi*0.5, rng.uniform(-0.10, 0.10))

    # 5. 小巷工匠群像（扁担挑夫、左中守灶匠、右前门洞内暖火匠、右中伏案拉坯陶匠、远巷归人！）
    add_alley_artisan("Artisan_Carrier",     ( 0.18,  4.45, 0.0), math.radians(6.0),    mats, col_prp, role='carrier')
    add_alley_artisan("Artisan_LeftHearth",  (-1.35,  1.25, 0.0), math.radians(-85.0),  mats, col_prp, role='work')
    add_alley_artisan("Artisan_RightDoor",   ( 3.55, -3.45, 0.06),math.radians(82.0),   mats, col_prp, role='work')
    add_alley_artisan("Artisan_RightPotter", ( 1.88,  1.25, 0.0), math.radians(-68.0),  mats, col_prp, role='work')
    add_alley_artisan("Artisan_Far1",        ( 0.45, 10.50, 0.0), math.radians(175.0),  mats, col_prp, role='work')
    add_alley_artisan("Artisan_Far2",        ( 0.95, 11.40, 0.0), math.radians(170.0),  mats, col_prp, role='work')

    # 6. 路缘湿草与稳稳扎根远山的苍茫古树（100% 接地零悬空！）
    if t_grass[0]:
        for i in range(36):
            gy = rng.uniform(-6.8, 14.0); gx = (1.68 if i%2==0 else -2.35) + rng.uniform(-0.25, 0.25)
            place_cc0(t_grass, f"AlleyGrass_{i}", (gx, gy, -0.02), target_size=rng.uniform(0.28, 0.55), rot_z=rng.uniform(0, math.tau), col=col_nat)
    if t_tree1[0]:
        for idx, (tx, ty, sz) in enumerate(((-3.5, 32.0, 14.0), (4.5, 36.0, 15.0), (11.5, 31.0, 13.5), (-9.5, 38.0, 15.0))):
            place_cc0(t_tree1, f"FarMistTree_{idx}", (tx, ty, alley_z(tx, ty) - 0.85), target_size=sz, rot_z=rng.uniform(0, math.tau), col=col_nat)

    # 7. 【1:1 概念原画 22.0mm 宽广纵深微雨小巷黄金机位 v2！】
    cd = bpy.data.cameras.new("Cam_Z05_V2")
    cd.lens = 22.0; cd.clip_start = 0.15; cd.clip_end = 500.0
    co = bpy.data.objects.new("Cam_Z05_V2", cd)
    co.location = Vector((-0.08, -8.85, 2.02))
    co.rotation_euler = (Vector((0.05, 7.5, 1.72)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(co)
    scene.camera = co

    try: bpy.ops.file.pack_all()
    except Exception: pass
    blend_path = os.path.join(ZONES_DIR, "Z05_工匠夯土宿棚与炊烟小巷.blend")
    jpg_path   = os.path.join(ZONES_DIR, "Z05_工匠夯土宿棚与炊烟小巷.jpg")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z05 v1 Photoreal Artisan Alley rendered: {jpg_path}")


if __name__ == "__main__":
    build_Z05_v1()
