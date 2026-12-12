# -*- coding: utf-8 -*-
"""
Z03 官署验料卡口与简牍棚 · v2 电影级 3A 写实 1:1 精雕升级版
针对 v1 实渲全面诊治并完成 6 项硬核升级：
1. 【22.5mm 宽广电影机位完整收画】：完整收入左前景悬山茅草棚全貌、双铜锭托盘与双轮手推车、
   右前景苔石方座之上的西周饕餮纹青铜大鼎火盆，以及右侧闭合卡口木栅与二号炭鼎（零裁切、零右边界空白！）
2. 【彻底消除“地砖感”——半埋风化古官道青石板】：降低石板埋深至 1.8cm、不规则宽窄错缝紧拼 + 边缘崩缺风化置换 + 微湿反光！
3. 【棚内自然阴天漫射补光】：在棚外右前加入柔和冷白天空反弹光，清晰照亮棚内站姿玄冠验料官、伏案书吏、展卷竹简与巨型青铜衡秤！
4. 【中景牛车 3/4 经典侧视构图】：牛车旋转至 -56° 展示完整 12 辐大木轮、满载铜锭麻袋车厢与健壮弯角黄牛侧面剪影，
   配前后双名赤膊卸货力夫与两名细节横排扎甲（带护颈青铜胄与 2.9m 周代长戈）甲士！
5. 【校准远景马面墩台女墙与远方铸铜熔炉】：女墙严丝合缝收进墩台顶面内侧（告别伸出跳板！），
   远方熔炉移至右远方山口内陷暗炉膛并升起滚滚炭黑铸烟，配合层叠苍茫雾林远山！
6. 【实拍 2K 锈铜锭材质】：融合 rust_coarse_01 与 green_metal_rust 实拍贴图，打造厚重暗红氧化铜与古旧绿锈质感！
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
        t = bpy.data.textures.new("M02_Z03_WallDispV2", type='VORONOI')
        t.noise_scale = 0.72
        _DISP_WALL = t
    return _DISP_WALL


_DISP_CLAY = None
def get_clay_disp():
    global _DISP_CLAY
    if _DISP_CLAY is None:
        t = bpy.data.textures.new("M02_Z03_ClayDispV2", type='CLOUDS')
        t.noise_scale = 0.24
        t.noise_depth = 5
        _DISP_CLAY = t
    return _DISP_CLAY


_DISP_CLOTH = None
def get_cloth_disp():
    global _DISP_CLOTH
    if _DISP_CLOTH is None:
        t = bpy.data.textures.new("M02_Z03_ClothDispV2", type='CLOUDS')
        t.noise_scale = 0.14
        t.noise_depth = 4
        _DISP_CLOTH = t
    return _DISP_CLOTH


def apply_weathering(obj, strength=0.04, subdiv=2, tex=None):
    if not obj or obj.type != 'MESH':
        return
    sub = obj.modifiers.new("SubdivW", 'SUBSURF')
    sub.subdivision_type = 'SIMPLE'
    sub.levels = subdiv
    sub.render_levels = subdiv
    disp = obj.modifiers.new("DisplaceW", 'DISPLACE')
    disp.texture = tex if tex else get_clay_disp()
    disp.texture_coords = 'GLOBAL'
    disp.strength = strength
    disp.mid_level = 0.5


def add_safe_point_light(name, loc, energy, color, radius, col):
    ld = bpy.data.lights.new(name, type='POINT')
    ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_transmission = False
    col.objects.link(lo)
    return lo


def add_safe_area_fill(name, loc, target, energy, color, sx, sy, col):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_transmission = False
    col.objects.link(lo)
    return lo


# ==============================================================================
# 阴天晨雾电影光照 + Blender 5.1 Mist Pass & Fog Glow
# ==============================================================================
def setup_z03_lighting_and_comp(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z03_WorldV2")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.52

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(115.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.22
        hsv.inputs["Value"].default_value = 0.96
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.28
        tint.inputs[7].default_value = (0.72, 0.76, 0.76, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.72, 0.76, 0.76, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z03_OvercastSun", type='SUN')
    sd.energy = 1.18; sd.color = (0.94, 0.96, 0.97); sd.angle = math.radians(52.0)
    so = bpy.data.objects.new("Z03_OvercastSun", sd)
    so.rotation_euler = (math.radians(50), math.radians(20), math.radians(-38))
    scene.collection.objects.link(so)

    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 18.0
    world.mist_settings.depth = 92.0
    world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z03_CompV2", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")

    m_mul = ng.nodes.new("ShaderNodeMath"); m_mul.operation = 'MULTIPLY'; m_mul.inputs[1].default_value = 0.88
    ng.links.new(rl.outputs["Mist"], m_mul.inputs[0])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs[7].default_value = (0.76, 0.79, 0.79, 1.0)
    ng.links.new(m_mul.outputs["Value"], mix.inputs["Factor"])
    ng.links.new(rl.outputs["Image"], mix.inputs[6])

    final_out = mix.outputs[2]
    try:
        glare = ng.nodes.new("CompositorNodeGlare")
        if "Type" in glare.inputs: glare.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in glare.inputs: glare.inputs["Threshold"].default_value = 1.55
        if "Strength" in glare.inputs: glare.inputs["Strength"].default_value = 0.24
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
# 世界坐标 BOX 投影 2K 实拍 PBR 着色器矩阵 v2
# ==============================================================================
def _add_box_tex(nt, img_path, cs, vec_out, blend=0.25):
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = lib.load_img(img_path, cs)
    im.projection = 'BOX'; im.projection_blend = blend
    nt.links.new(vec_out, im.inputs["Vector"])
    return im


def make_road_dirt_shader():
    m = bpy.data.materials.new("Z03_RoadDirtV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.26
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (0.58, 0.58, 0.58)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.48, 0.48, 0.48)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])

    d_mr  = os.path.join(lib.TEX_AAA, "brown_mud_rocks_01")
    d_mud = os.path.join(lib.TEX_AAA, "brown_mud_02")
    a_mr = _add_box_tex(nt, os.path.join(d_mr, "Diffuse.jpg"), 'sRGB', mp1.outputs["Vector"])
    a_md = _add_box_tex(nt, os.path.join(d_mud, "Diffuse.jpg"), 'sRGB', mp2.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix"); mix0.data_type = 'RGBA'; mix0.inputs["Factor"].default_value = 0.48
    nt.links.new(a_mr.outputs["Color"], mix0.inputs[6]); nt.links.new(a_md.outputs["Color"], mix0.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.45; hsv.inputs["Value"].default_value = 0.68
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.76, 0.66, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ns_w = nt.nodes.new("ShaderNodeTexNoise"); ns_w.inputs["Scale"].default_value = 0.55; ns_w.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns_w.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.36; cr_r.color_ramp.elements[0].color = (0.30, 0.30, 0.30, 1.0)
    cr_r.color_ramp.elements[1].position = 0.65; cr_r.color_ramp.elements[1].color = (0.90, 0.90, 0.90, 1.0)
    nt.links.new(ns_w.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.03
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wet_flagstone_shader():
    m = bpy.data.materials.new("Z03_WetFlagstoneV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.68, 0.68, 0.68)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_st = os.path.join(lib.TEX_AAA, "monastery_stone_floor")
    a_s = _add_box_tex(nt, os.path.join(d_st, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.34; hsv.inputs["Value"].default_value = 0.56
    nt.links.new(a_s.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.74, 0.76, 0.70, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 泥垢与青苔边缘杂斑
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.85; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.30; cr_r.color_ramp.elements[0].color = (0.16, 0.16, 0.16, 1.0)
    cr_r.color_ramp.elements[1].position = 0.66; cr_r.color_ramp.elements[1].color = (0.76, 0.76, 0.76, 1.0)
    nt.links.new(ns.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.35
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_s.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.48; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_rammed_earth_wall_mat():
    m = bpy.data.materials.new("Z03_ZhouRammedEarthV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.92
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.36, 0.36, 0.56)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix"); mix0.data_type = 'RGBA'; mix0.inputs["Factor"].default_value = 0.45
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6]); nt.links.new(a_c.outputs["Color"], mix0.inputs[7])

    mp_str = nt.nodes.new("ShaderNodeMapping"); mp_str.inputs["Scale"].default_value = (0.05, 0.05, 2.6)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise"); ns_str.inputs["Scale"].default_value = 1.6; ns_str.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.28; cr_str.color_ramp.elements[0].color = (0.58, 0.48, 0.34, 1.0)
    cr_str.color_ramp.elements[1].position = 0.74; cr_str.color_ramp.elements[1].color = (1.06, 0.92, 0.72, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.50; hsv.inputs["Value"].default_value = 0.62
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'; mix_c.blend_type = 'MULTIPLY'; mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6]); nt.links.new(cr_str.outputs["Color"], mix_c.inputs[7])

    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    mr_up = nt.nodes.new("ShaderNodeMapRange"); mr_up.clamp = True
    mr_up.inputs["From Min"].default_value = 0.58; mr_up.inputs["From Max"].default_value = 0.88
    nt.links.new(sep_n.outputs["Z"], mr_up.inputs["Value"])
    mix_ms = nt.nodes.new("ShaderNodeMix"); mix_ms.data_type = 'RGBA'
    mix_ms.inputs[7].default_value = (0.14, 0.17, 0.08, 1.0)
    nt.links.new(mr_up.outputs["Result"], mix_ms.inputs["Factor"]); nt.links.new(mix_c.outputs[2], mix_ms.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.76
    nt.links.new(mix_ms.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.68; b1.inputs["Distance"].default_value = 0.06
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.52; b2.inputs["Distance"].default_value = 0.04
    nt.links.new(ns_str.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_copper_ingot_mat():
    """实拍 2K 粗铸青铜/红铜锭：rust_coarse_01 + green_metal_rust 厚重暗氧化红铜与尘旧绿锈！"""
    m = bpy.data.materials.new("Z03_CopperIngotV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.55
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.4, 2.4, 2.4)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_rs = os.path.join(lib.TEX_AAA, "rust_coarse_01")
    d_gr = os.path.join(lib.TEX_AAA, "green_metal_rust")
    a_rs = _add_box_tex(nt, os.path.join(d_rs, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_gr = _add_box_tex(nt, os.path.join(d_gr, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv_r = nt.nodes.new("ShaderNodeHueSaturation"); hsv_r.inputs["Saturation"].default_value = 0.78; hsv_r.inputs["Value"].default_value = 0.44
    nt.links.new(a_rs.outputs["Color"], hsv_r.inputs["Color"])
    tint_r = nt.nodes.new("ShaderNodeMix"); tint_r.data_type = 'RGBA'; tint_r.blend_type = 'MULTIPLY'
    tint_r.inputs["Factor"].default_value = 0.80; tint_r.inputs[7].default_value = (0.76, 0.36, 0.22, 1.0)
    nt.links.new(hsv_r.outputs["Color"], tint_r.inputs[6])

    hsv_g = nt.nodes.new("ShaderNodeHueSaturation"); hsv_g.inputs["Saturation"].default_value = 0.62; hsv_g.inputs["Value"].default_value = 0.42
    nt.links.new(a_gr.outputs["Color"], hsv_g.inputs["Color"])

    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 7.5; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr_pat = nt.nodes.new("ShaderNodeValToRGB")
    cr_pat.color_ramp.elements[0].position = 0.46; cr_pat.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr_pat.color_ramp.elements[1].position = 0.68; cr_pat.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1)
    nt.links.new(ns.outputs["Fac"], cr_pat.inputs["Fac"])

    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    nt.links.new(cr_pat.outputs["Color"], mix_c.inputs["Factor"])
    nt.links.new(tint_r.outputs[2], mix_c.inputs[6]); nt.links.new(hsv_g.outputs["Color"], mix_c.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.32
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.62
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_rs.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.48; bp.inputs["Distance"].default_value = 0.012
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    m = bpy.data.materials.new("Z03_ThatchV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")

    ns_uv = nt.nodes.new("ShaderNodeTexNoise"); ns_uv.inputs["Scale"].default_value = 1.1; ns_uv.inputs["Detail"].default_value = 3.0
    nt.links.new(geom.outputs["Position"], ns_uv.inputs["Vector"])
    mix_uv = nt.nodes.new("ShaderNodeMix"); mix_uv.data_type = 'VECTOR'; mix_uv.inputs["Factor"].default_value = 0.08
    nt.links.new(tc.outputs["UV"], mix_uv.inputs[4]); nt.links.new(ns_uv.outputs["Color"], mix_uv.inputs[5])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.pi * 0.5)
    mp.inputs["Scale"].default_value = (1.6, 2.0, 1.0)
    nt.links.new(mix_uv.outputs[1], mp.inputs["Vector"])

    d_rd = os.path.join(lib.TEX_AAA, "reed_roof_04")
    a_r = nt.nodes.new("ShaderNodeTexImage"); a_r.image = lib.load_img(os.path.join(d_rd, "Diffuse.jpg"), 'sRGB')
    n_r = nt.nodes.new("ShaderNodeTexImage"); n_r.image = lib.load_img(os.path.join(d_rd, "nor_gl.jpg"), 'Non-Color')
    r_r = nt.nodes.new("ShaderNodeTexImage"); r_r.image = lib.load_img(os.path.join(d_rd, "Rough.jpg"), 'Non-Color')
    for im in (a_r, n_r, r_r): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.54; hsv.inputs["Value"].default_value = 0.60
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (0.78, 0.66, 0.46, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.55
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.76
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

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

    hsv_t = nt.nodes.new("ShaderNodeHueSaturation"); hsv_t.inputs["Saturation"].default_value = 0.20; hsv_t.inputs["Value"].default_value = 1.25
    nt.links.new(a_tx.outputs["Color"], hsv_t.inputs["Color"])
    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'; mix_m.blend_type = 'MULTIPLY'; mix_m.inputs["Factor"].default_value = 0.65
    nt.links.new(mix_c.outputs[2], mix_m.inputs[6]); nt.links.new(hsv_t.outputs["Color"], mix_m.inputs[7])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_m.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_tx.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_lamellar_armor_mat():
    """西周青铜/革扎甲：横向编缀甲片条纹 + 金属暗哑质感！"""
    m = bpy.data.materials.new("Z03_LamellarArmorV2")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.48
    bsdf.inputs["Roughness"].default_value = 0.56
    tc = nt.nodes.new("ShaderNodeTexCoord")

    w_z = nt.nodes.new("ShaderNodeTexWave"); w_z.wave_type = 'BANDS'; w_z.bands_direction = 'Z'; w_z.inputs["Scale"].default_value = 26.0
    w_x = nt.nodes.new("ShaderNodeTexWave"); w_x.wave_type = 'BANDS'; w_x.bands_direction = 'X'; w_x.inputs["Scale"].default_value = 18.0
    nt.links.new(tc.outputs["Object"], w_z.inputs["Vector"]); nt.links.new(tc.outputs["Object"], w_x.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(w_z.outputs["Fac"], mul.inputs[0]); nt.links.new(w_x.outputs["Fac"], mul.inputs[1])

    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (0.075, 0.058, 0.044, 1.0)
    mix_c.inputs[7].default_value = (0.19, 0.145, 0.105, 1.0)
    nt.links.new(mul.outputs["Value"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.65; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(mul.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wispy_flame():
    m = bpy.data.materials.new("Z03_WispyFlameV2")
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
    cr_a.color_ramp.elements[0].position = 0.14; cr_a.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr_a.color_ramp.elements[1].position = 0.44; cr_a.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(fl.outputs["Value"], cr_a.inputs["Fac"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.15; cr_c.color_ramp.elements[0].color = (0.78, 0.08, 0.005, 1.0)
    e1 = cr_c.color_ramp.elements.new(0.50); e1.color = (1.0, 0.34, 0.02, 1.0)
    cr_c.color_ramp.elements[1].position = 0.88; cr_c.color_ramp.elements[1].color = (1.0, 0.72, 0.18, 1.0)
    nt.links.new(fl.outputs["Value"], cr_c.inputs["Fac"])

    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 15.0
    nt.links.new(cr_c.outputs["Color"], em.inputs["Color"])
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr_a.outputs["Color"], ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1]); nt.links.new(em.outputs["Emission"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m


def make_glowing_embers(strength=8.5, threshold=0.60):
    m = bpy.data.materials.new(f"Z03_EmbersV2_{strength:.0f}")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.032, 0.028, 0.026, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 12.0; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = threshold; cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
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
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.42; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.34; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(gr.outputs["Fac"], m1.inputs[0]); nt.links.new(cr.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = dens
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(m2.outputs["Value"], vol.inputs["Density"])
    if dark_absorb > 0.0:
        ab = nt.nodes.new("ShaderNodeVolumeAbsorption")
        ab.inputs["Color"].default_value = (0.10, 0.10, 0.11, 1.0)
        m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = dark_absorb
        nt.links.new(m1.outputs["Value"], m3.inputs[0]); nt.links.new(m3.outputs["Value"], ab.inputs["Density"])
        add_s = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(vol.outputs["Volume"], add_s.inputs[0]); nt.links.new(ab.outputs["Volume"], add_s.inputs[1])
        nt.links.new(add_s.outputs["Shader"], out.inputs["Volume"])
    else:
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_simple_mat(name, rgba, rough=0.78, spec=0.22, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = spec
    bsdf.inputs["Metallic"].default_value = metal
    return m


# ==============================================================================
# CC0 3D 扫描植被加载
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
                src = inp.links[0].from_socket
                nt.links.remove(inp.links[0])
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
        for o in mesh_objs:
            o.parent = None; o.location = (0.0, 0.0, 0.0)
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
# 官道地形与半埋风化大青石板古道（彻底消除方块地砖感！）
# ==============================================================================
def add_z03_ground_and_road(mats, col):
    rng = random.Random(301)
    bm = bmesh.new(); nx, ny = 58, 76; grid = []
    for iy in range(ny + 1):
        v = iy / ny; y = -14.0 + (v ** 1.32) * 120.0; row = []
        for ix in range(nx + 1):
            u = ix / nx; x = -22.0 + u * 58.0
            z = 0.0
            # 右远方与正远方连绵苍茫山丘（自然围合官道尽头！）
            if y > 36.0:
                t_h = (y - 36.0) / 65.0
                z += t_h * 13.5 * (0.52 + 0.48 * math.sin(x * 0.075 + 0.6))
                if x > 7.5: z += (x - 7.5) * 0.34 * t_h
            z += (math.sin(x * 0.65 + y * 0.45) * 0.020 + math.cos(x * 1.8 - y * 1.3) * 0.012)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lib.finalize("Z03_GroundBase", bm, (0, 0, 0), mats["road_dirt"], col, uv=1.0, smooth=True)

    # 半埋紧拼风化古石板官道（紧贴地面仅高出 1.5~2.8cm + 不规则大小 + 边缘风化置换，绝非悬浮方砖！）
    bm_st = bmesh.new()
    y_cur = -11.5
    while y_cur < 42.0:
        row_l = rng.uniform(0.58, 1.08)
        road_cx = 1.65 + max(0.0, y_cur - 4.0) * 0.075
        road_w  = 4.25
        x_cur = road_cx - road_w * 0.5 + rng.uniform(-0.22, 0.22)
        while x_cur < road_cx + road_w * 0.5:
            sw = rng.uniform(0.42, 1.05)
            sl = row_l * rng.uniform(0.86, 0.98)
            sh = 0.060
            cx = x_cur + sw * 0.5; cy = y_cur + sl * 0.5
            # 半埋于泥土中（中心 Z=-0.010，仅顶面高出地面 1.6~2.6cm！）
            m = (Matrix.Translation((cx, cy, -0.010 + rng.uniform(-0.008, 0.010)))
                 @ Matrix.Rotation(rng.uniform(-0.06, 0.06), 4, 'Z')
                 @ Matrix.Rotation(rng.uniform(-0.014, 0.014), 4, 'X')
                 @ Matrix.Diagonal((sw * 0.97, sl * 0.96, sh, 1.0)))
            bmesh.ops.create_cube(bm_st, size=1.0, matrix=m)
            x_cur += sw + rng.uniform(0.015, 0.045)
        y_cur += row_l + rng.uniform(0.020, 0.055)
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.018, segments=1, affect='EDGES', clamp_overlap=True)
    road_o = lib.finalize("Z03_HeroFlagstoneRoad", bm_st, (0, 0, 0), mats["flagstone"], col, uv=1.0)
    apply_weathering(road_o, strength=0.018, subdiv=1)


# ==============================================================================
# 左后雄浑周代夯土城垣、干砌苔石墙基与三座逐级后退马面墩台（女墙严丝合缝内收！）
# ==============================================================================
def _erode_top(obj, seed=1, amp=0.45):
    if not obj or obj.type != 'MESH': return
    me = obj.data
    z_max = max(v.co.z for v in me.vertices)
    for v in me.vertices:
        if v.co.z > z_max - 0.8:
            v.co.z -= max(0.0, (math.sin(v.co.x*0.9 + v.co.y*0.6 + seed)*0.55 + 0.45) * amp)
    me.update()


def add_left_fortress_and_bastions(mats, col):
    rng = random.Random(309)
    bm_st = bmesh.new()
    for row in range(6):
        yc = -10.0
        while yc < 13.0:
            bl = rng.uniform(0.55, 0.95); bh = rng.uniform(0.22, 0.29)
            bx = -5.20 + max(0.0, yc + 4.0) * 0.08 + rng.uniform(-0.08, 0.06)
            m = Matrix.Translation((bx, yc + bl*0.5, 0.12 + row*0.25)) @ Matrix.Diagonal((0.75, bl*0.93, bh, 1.0))
            bmesh.ops.create_cube(bm_st, size=1.0, matrix=m)
            yc += bl + 0.03
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Left_DryStonePlinth", bm_st, (0, 0, 0), mats["stone_wall"], col, uv=0.8)

    wall_p = bpy.data.objects.new("Zhou_FortressWalls", None)
    wall_p.location = (-5.55, 0.0, 0.0); wall_p.rotation_euler = (0, 0, math.radians(-10.5))
    col.objects.link(wall_p)

    w1 = lib.add_tapered_terrace("FortWall_Near", -6.5, 0.2, -11.0, 14.5, 1.0, 7.6, 1.35, mats["rammed_earth"], col, uv=0.35)
    apply_weathering(w1, strength=0.26, subdiv=2, tex=get_wall_disp()); _erode_top(w1, 1, 0.42); w1.parent = wall_p
    w0 = lib.add_tapered_terrace("FortWall_UpperCorner", -7.5, -1.8, -11.0, 1.5, 6.2, 10.6, 1.0, mats["rammed_earth"], col, uv=0.35)
    apply_weathering(w0, strength=0.28, subdiv=2, tex=get_wall_disp()); _erode_top(w0, 2, 0.55); w0.parent = wall_p

    bm_tp = bmesh.new()
    for i in range(44):
        py = 1.0 + i * 0.28; ph = rng.uniform(1.15, 1.65)
        m = Matrix.Translation((-1.35 + rng.uniform(-0.05, 0.05), py, 7.2 + ph*0.5))
        bmesh.ops.create_cone(bm_tp, cap_ends=True, segments=6, radius1=0.075, radius2=0.045, depth=ph, matrix=m)
    lib.finalize("FortWall_TopPalisade", bm_tp, (0, 0, 0), mats["bark_pole"], col, uv=1.0).parent = wall_p

    w2 = lib.add_tapered_terrace("FortWall_Mid", -5.8, 0.2, 14.0, 58.0, 0.0, 8.2, 1.45, mats["rammed_earth"], col, uv=0.35)
    apply_weathering(w2, strength=0.28, subdiv=2, tex=get_wall_disp()); w2.parent = wall_p

    # 三座雄浑马面墩台（女墙严格内收于收分顶面之内，彻底消除悬空跳板！）
    for idx_b, (by, bw, bd, bh) in enumerate(((18.5, 5.2, 7.2, 10.4), (34.5, 4.8, 6.4, 9.4), (49.5, 4.4, 5.6, 8.2))):
        tap = 1.05
        x0_b, x1_b = -3.2, bw - 1.2
        b = lib.add_tapered_terrace(f"FortBastion_{idx_b}", x0_b, x1_b, by - bd*0.5, by + bd*0.5, 0.0, bh, tap, mats["rammed_earth"], col, uv=0.35)
        apply_weathering(b, strength=0.30, subdiv=2, tex=get_wall_disp()); _erode_top(b, idx_b*4 + 5, 0.30); b.parent = wall_p
        # 顶面右边缘位于 x1_b - tap，女墙安全坐落于 [x1_b - tap - 1.15, x1_b - tap - 0.15]！
        x_m1 = x1_b - tap - 0.12; x_m0 = x_m1 - 1.05
        for mi in range(3):
            my = by - (bd*0.5 - tap - 0.7) + mi * ((bd - 2*tap - 1.4) / 2.0)
            ml = lib.add_tapered_terrace(f"BastMer_{idx_b}_{mi}", x_m0, x_m1, my - 0.65, my + 0.65, bh - 0.35, bh + 0.90, 0.18, mats["rammed_earth"], col, uv=0.35)
            apply_weathering(ml, strength=0.14, subdiv=1); ml.parent = wall_p


# ==============================================================================
# 核心英雄建筑：三开间悬山破茅草简牍验料棚 + 青铜大衡秤 + 简牍长案
# ==============================================================================
def add_inspection_pavilion(name, loc, rot_z, mats, col):
    rng = random.Random(315)
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    def att(o):
        if o: o.parent = p
        return o

    sx, sy = 3.35, 6.10
    hx, hy = sx * 0.5, sy * 0.5
    z_eave = 2.66; z_ridge = 3.82

    y_bays = (-hy, -hy + 2.10, hy - 2.00, hy)
    for bi, yp in enumerate(y_bays):
        for xp in (-hx, hx):
            att(lib.add_cyl(f"{name}_Base_{bi}_{xp:.1f}", xp, yp, -0.04, 0.32, 0.24, 0.19, 8, mats["stone_wall"], col))
            att(lib.add_cyl(f"{name}_Post_{bi}_{xp:.1f}", xp, yp, 0.28, z_eave + 0.08, 0.125, 0.110, 9, mats["timber"], col))
            for sdir in ((-1, 1) if 0 < bi < 3 else ((1,) if bi == 0 else (-1,))):
                p0 = Vector((xp, yp, z_eave - 0.72)); p1 = Vector((xp, yp + sdir * 0.65, z_eave - 0.08))
                dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
                bm_b = bmesh.new()
                bmesh.ops.create_cone(bm_b, cap_ends=True, segments=7, radius1=0.056, radius2=0.050, depth=dv.length,
                                      matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
                att(lib.finalize(f"{name}_BrY_{bi}_{xp:.1f}_{sdir}", bm_b, (0, 0, 0), mats["timber"], col, uv=0.7))
        tb = lib.add_cyl(f"{name}_TieBeam_{bi}", 0, 0, -hx - 0.25, hx + 0.25, 0.105, 0.098, 8, mats["timber"], col)
        if tb: tb.location = (0, yp, z_eave); tb.rotation_euler = (0, math.pi*0.5, 0); att(tb)
        att(lib.add_cyl(f"{name}_KingPost_{bi}", 0.0, yp, z_eave, z_ridge - 0.04, 0.075, 0.068, 8, mats["timber"], col))
        for kpx in (-0.80, 0.80):
            att(lib.add_cyl(f"{name}_SubPost_{bi}_{kpx:.1f}", kpx, yp, z_eave, z_eave + 0.56, 0.056, 0.050, 7, mats["timber"], col))
        for side in (-1, 1):
            p0 = Vector((0.0, yp, z_ridge - 0.04)); p1 = Vector((side * (hx + 0.52), yp, z_eave - 0.34))
            dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            bm_r = bmesh.new()
            bmesh.ops.create_cone(bm_r, cap_ends=True, segments=7, radius1=0.068, radius2=0.058, depth=dv.length,
                                  matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
            att(lib.finalize(f"{name}_Truss_{bi}_{side}", bm_r, (0, 0, 0), mats["timber"], col, uv=0.8))

    for xp, zp, rad in ((-hx, z_eave - 0.05, 0.095), (hx, z_eave - 0.05, 0.095), (0.0, z_ridge, 0.115)):
        pl = lib.add_cyl(f"{name}_Purlin_{xp:.1f}", 0, 0, -hy - 0.65, hy + 0.52, rad, rad*0.92, 8, mats["timber"], col)
        if pl: pl.location = (xp, 0, zp); pl.rotation_euler = (math.pi*0.5, 0, 0); att(pl)

    slope_len = math.hypot(hx + 0.70, z_ridge - (z_eave - 0.42))
    for side in (-1, 1):
        for ti in range(3):
            bm_t = bmesh.new(); nx_t, ny_t = 10, 56; tgrid = []
            s_start = 0.04 + ti * (slope_len * 0.24)
            s_end   = min(slope_len + 0.14, s_start + slope_len * 0.62)
            for ix in range(nx_t + 1):
                fx = ix / nx_t; ss = s_start + fx * (s_end - s_start)
                frac = ss / slope_len
                xx = side * frac * (hx + 0.74)
                zz = z_ridge + 0.06 - frac * (z_ridge - (z_eave - 0.44)) + ti * 0.035
                row = []
                for iy in range(ny_t + 1):
                    fy = iy / ny_t; yy = -hy - 0.66 + fy * (sy + 1.20)
                    droop = (-0.06 + rng.uniform(-0.04, 0.02)) if ix == nx_t else rng.uniform(-0.012, 0.014)
                    x_jit = xx + (side * rng.uniform(-0.04, 0.09) if ix == nx_t else 0.0)
                    row.append(bm_t.verts.new((x_jit, yy, zz + droop)))
                tgrid.append(row)
            uv_l = bm_t.loops.layers.uv.verify()
            for ix in range(nx_t):
                for iy in range(ny_t):
                    f = bm_t.faces.new((tgrid[ix][iy], tgrid[ix][iy+1], tgrid[ix+1][iy+1], tgrid[ix+1][iy]))
                    for lp in f.loops:
                        lp[uv_l].uv = ((lp.vert.co.y + hy + 0.8) * 0.46 + ti*0.37, abs(lp.vert.co.x) * 0.52)
            bmesh.ops.solidify(bm_t, geom=bm_t.faces[:], thickness=0.095)
            bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces[:])
            mesh_t = bpy.data.meshes.new(f"{name}_Thatch_{side}_{ti}")
            bm_t.to_mesh(mesh_t); bm_t.free()
            for poly in mesh_t.polygons: poly.use_smooth = True
            th = bpy.data.objects.new(f"{name}_Thatch_{side}_{ti}", mesh_t)
            th.data.materials.append(mats["thatch"]); col.objects.link(th)
            apply_weathering(th, strength=0.024, subdiv=1); att(th)

        for py_f in (0.18, 0.50, 0.82):
            px_s = side * py_f * (hx + 0.56)
            pz_s = z_ridge + 0.16 - py_f * (z_ridge - (z_eave - 0.36)) + 0.08
            wp = lib.add_cyl(f"{name}_WP_{side}_{py_f:.2f}", 0, 0, -hy - 0.55, hy + 0.42, 0.024, 0.019, 7, mats["bark_pole_light"], col)
            if wp: wp.location = (px_s, 0, pz_s); wp.rotation_euler = (math.pi*0.5, 0, rng.uniform(-0.02, 0.02)); att(wp)
        for ky in range(6):
            yy = -hy - 0.35 + ky * ((sy + 0.45) / 5.0)
            p0 = Vector((side * 0.12, yy, z_ridge + 0.18))
            p1 = Vector((side * (hx + 0.60), yy + rng.uniform(-0.12, 0.12), z_eave - 0.22))
            dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            bm_k = bmesh.new()
            bmesh.ops.create_cone(bm_k, cap_ends=True, segments=6, radius1=0.021, radius2=0.017, depth=dv.length,
                                  matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
            att(lib.finalize(f"{name}_SlopePole_{side}_{ky}", bm_k, (0, 0, 0), mats["bark_pole_light"], col, uv=1.0))

    bm_fr = bmesh.new()
    for fi in range(130):
        side = 1 if fi < 95 else -1
        fy = rng.uniform(-hy - 0.60, hy + 0.42)
        fx = side * (hx + 0.66 + rng.uniform(-0.08, 0.08))
        fz = z_eave - 0.36 + rng.uniform(-0.05, 0.08)
        flen = rng.uniform(0.16, 0.30)
        p0 = Vector((fx, fy, fz))
        p1 = Vector((fx + side * flen * 0.65, fy + rng.uniform(-0.04, 0.04), fz - flen * 0.72))
        dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        bmesh.ops.create_cone(bm_fr, cap_ends=True, segments=4, radius1=0.006, radius2=0.002, depth=dv.length,
                              matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
    att(lib.finalize(f"{name}_EaveFringe", bm_fr, (0, 0, 0), mats["thatch_fringe"], col, uv=1.0))

    # 巨型绿锈青铜大衡秤
    sc_y = -hy + 0.15
    att(lib.add_cyl(f"{name}_ScaleRope", 0.0, sc_y, 2.15, z_eave + 0.05, 0.028, 0.028, 8, mats["rope"], col))
    att(lib.add_box(f"{name}_ScaleFulcrum", -0.06, 0.06, sc_y-0.04, sc_y+0.04, 2.02, 2.28, mats["bronze_patina"], col, bevel=0.01))
    att(lib.add_box(f"{name}_ScaleBeam", -0.94, 0.94, sc_y-0.032, sc_y+0.032, 2.00, 2.09, mats["bronze_patina"], col, bevel=0.012))
    for side_s, pan_z in ((-0.84, 1.18), (0.84, 1.12)):
        for k in range(3):
            ang = k * math.tau / 3.0 + 0.3
            p0 = Vector((side_s, sc_y, 2.02))
            p1 = Vector((side_s + math.cos(ang)*0.30, sc_y + math.sin(ang)*0.30, pan_z + 0.04))
            dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            bm_c = bmesh.new()
            bmesh.ops.create_cone(bm_c, cap_ends=True, segments=5, radius1=0.009, radius2=0.009, depth=dv.length,
                                  matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
            att(lib.finalize(f"{name}_Chain_{side_s:.1f}_{k}", bm_c, (0, 0, 0), mats["iron_dark"], col))
        bm_p = bmesh.new(); bmesh.ops.create_uvsphere(bm_p, u_segments=20, v_segments=8, radius=0.32)
        for v in bm_p.verts:
            v.co.z *= 0.25
            if v.co.z > 0.02: v.co.z = 0.02
        att(lib.finalize(f"{name}_Pan_{side_s:.1f}", bm_p, (side_s, sc_y, pan_z), mats["bronze_patina"], col, smooth=True))
        if side_s < 0:
            for oi in range(5):
                ox = side_s + rng.uniform(-0.14, 0.14); oy = sc_y + rng.uniform(-0.14, 0.14)
                bm_o = bmesh.new()
                bmesh.ops.create_icosphere(bm_o, subdivisions=1, radius=rng.uniform(0.065, 0.105))
                att(lib.finalize(f"{name}_Ore_{oi}", bm_o, (ox, oy, pan_z + 0.06), mats["copper_ingot"], col))
        else:
            att(lib.add_cyl(f"{name}_Wt1", side_s - 0.05, sc_y, pan_z, pan_z + 0.14, 0.13, 0.11, 14, mats["bronze_patina"], col))
            att(lib.add_cyl(f"{name}_Wt2", side_s + 0.11, sc_y - 0.05, pan_z, pan_z + 0.10, 0.08, 0.07, 12, mats["bronze_patina"], col))
            att(lib.add_cyl(f"{name}_Wt3", side_s - 0.05, sc_y, pan_z + 0.14, pan_z + 0.23, 0.08, 0.065, 12, mats["bronze_patina"], col))

    # 棚内中开间简牍验料木长案（展卷竹简、成捆竹简、砚台——居中偏右完全无立柱遮挡！）
    dx, dy = 0.58, 0.15
    att(lib.add_box(f"{name}_DeskTop", dx-0.46, dx+0.46, dy-0.96, dy+0.96, 0.76, 0.83, mats["planks"], col, bevel=0.015))
    for lx in (dx-0.36, dx+0.36):
        for ly in (dy-0.80, dy+0.80):
            att(lib.add_box(f"{name}_DL_{lx:.2f}_{ly:.2f}", lx-0.04, lx+0.04, ly-0.04, ly+0.04, 0.0, 0.77, mats["timber"], col, bevel=0.008))
    for si in range(14):
        att(lib.add_box(f"{name}_Slip_{si}", dx-0.16, dx+0.14, dy-0.25 + si*0.026, dy-0.23 + si*0.026, 0.83, 0.842, mats["bamboo_slip"], col))
    for ri, (rx, ry) in enumerate(((dx-0.05, dy+0.45), (dx+0.12, dy+0.50), (dx+0.04, dy+0.58))):
        sc = lib.add_cyl(f"{name}_Scroll_{ri}", 0, 0, -0.18, 0.18, 0.042, 0.042, 10, mats["bamboo_slip"], col)
        if sc: sc.location = (rx, ry, 0.87 + (ri==2)*0.06); sc.rotation_euler = (0, math.pi*0.5, rng.uniform(-0.1, 0.1)); att(sc)
    att(lib.add_box(f"{name}_Inkstone", dx-0.22, dx-0.04, dy-0.54, dy-0.38, 0.83, 0.865, mats["iron_dark"], col, bevel=0.008))
    return p


# ==============================================================================
# 粗铜锭托盘、双轮木推车、3/4 侧视双轮高辕牛车与健壮黄牛！
# ==============================================================================
def add_copper_ingot_pallet(name, loc, rot_z, layers, mats, col):
    rng = random.Random(hash(name) & 0xFFFF)
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    for sx in (-0.42, 0.0, 0.42):
        lib.add_box(f"{name}_Run_{sx:.2f}", sx-0.045, sx+0.045, -0.52, 0.52, 0.0, 0.085, mats["planks"], col, bevel=0.01).parent = p
    for py in (-0.42, -0.21, 0.0, 0.21, 0.42):
        lib.add_box(f"{name}_Plk_{py:.2f}", -0.56, 0.56, py-0.085, py+0.085, 0.085, 0.125, mats["planks"], col, bevel=0.008).parent = p
    bm = bmesh.new()
    for lz in range(layers):
        n_x = 3 if lz < layers - 1 else 2; n_y = 3 if lz < layers - 1 else 2
        for ix in range(n_x):
            for iy in range(n_y):
                cx = -(n_x - 1) * 0.18 + ix * 0.36 + rng.uniform(-0.015, 0.015)
                cy = -(n_y - 1) * 0.15 + iy * 0.30 + rng.uniform(-0.015, 0.015)
                cz = 0.125 + lz * 0.115
                w0, l0, h0 = 0.31, 0.22, 0.112
                v0 = bm.verts.new((cx-w0*0.5, cy-l0*0.5, cz)); v1 = bm.verts.new((cx+w0*0.5, cy-l0*0.5, cz))
                v2 = bm.verts.new((cx+w0*0.5, cy+l0*0.5, cz)); v3 = bm.verts.new((cx-w0*0.5, cy+l0*0.5, cz))
                v4 = bm.verts.new((cx-w0*0.38, cy-l0*0.38, cz+h0)); v5 = bm.verts.new((cx+w0*0.38, cy-l0*0.38, cz+h0))
                v6 = bm.verts.new((cx+w0*0.38, cy+l0*0.38, cz+h0)); v7 = bm.verts.new((cx-w0*0.38, cy+l0*0.38, cz+h0))
                for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                    bm.faces.new([ [v0,v1,v2,v3,v4,v5,v6,v7][k] for k in f ])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.012, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"{name}_Ingots", bm, (0, 0, 0), mats["copper_ingot"], col, uv=1.5).parent = p
    return p


def _add_spoked_wheel(name, parent, loc, radius, spokes, mat_wood, mat_iron, col):
    wp = bpy.data.objects.new(name, None)
    wp.location = loc; wp.parent = parent; col.objects.link(wp)
    bm = bmesh.new(); segs = 24; r_in = radius - 0.065; hw = 0.036
    ro, ri = [], []
    for s in range(segs):
        a = s * math.tau / segs
        ro.append((bm.verts.new((-hw, math.cos(a)*radius, math.sin(a)*radius)), bm.verts.new((hw, math.cos(a)*radius, math.sin(a)*radius))))
        ri.append((bm.verts.new((-hw, math.cos(a)*r_in, math.sin(a)*r_in)),     bm.verts.new((hw, math.cos(a)*r_in, math.sin(a)*r_in))))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((ro[s][0], ro[sn][0], ro[sn][1], ro[s][1]))
        bm.faces.new((ri[s][1], ri[sn][1], ri[sn][0], ri[s][0]))
        bm.faces.new((ri[s][0], ri[sn][0], ro[sn][0], ro[s][0]))
        bm.faces.new((ro[s][1], ro[sn][1], ri[sn][1], ri[s][1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lib.finalize(f"{name}_Rim", bm, (0, 0, 0), mat_wood, col, uv=1.2).parent = wp
    hub = lib.add_cyl(f"{name}_Hub", 0, 0, -0.09, 0.09, 0.085, 0.085, 10, mat_iron, col)
    if hub: hub.rotation_euler = (0, math.pi*0.5, 0); hub.parent = wp
    for k in range(spokes):
        a = k * math.tau / spokes
        p0 = Vector((0, 0, 0)); p1 = Vector((0, math.cos(a)*r_in, math.sin(a)*r_in))
        dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        bm_s = bmesh.new()
        bmesh.ops.create_cone(bm_s, cap_ends=True, segments=6, radius1=0.020, radius2=0.016, depth=dv.length,
                              matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
        lib.finalize(f"{name}_Sp_{k}", bm_s, (0, 0, 0), mat_wood, col).parent = wp
    return wp


def add_handcart_with_ingots(name, loc, rot_z, mats, col):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    _add_spoked_wheel(f"{name}_WL", p, (-0.54, 0.0, 0.36), 0.36, 8, mats["planks"], mats["iron_dark"], col)
    _add_spoked_wheel(f"{name}_WR", p, ( 0.54, 0.0, 0.36), 0.36, 8, mats["planks"], mats["iron_dark"], col)
    lib.add_box(f"{name}_Bed", -0.46, 0.46, -0.68, 0.68, 0.36, 0.42, mats["planks"], col, bevel=0.01).parent = p
    for sx in (-0.44, 0.44):
        lib.add_box(f"{name}_Side_{sx:.2f}", sx-0.025, sx+0.025, -0.68, 0.68, 0.42, 0.72, mats["planks"], col, bevel=0.008).parent = p
        sh = lib.add_cyl(f"{name}_Shaft_{sx:.2f}", 0, 0, 0.60, 1.55, 0.032, 0.026, 7, mats["timber"], col)
        if sh: sh.location = (sx, 0, 0.36); sh.rotation_euler = (math.pi*0.5 + 0.16, 0, 0); sh.parent = p
    add_copper_ingot_pallet(f"{name}_Load", (0, 0, 0.30), 0.0, 2, mats, col).parent = p
    return p


def add_ox_and_cart(name, loc, rot_z, mats, col):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    _add_spoked_wheel(f"{name}_WL", p, (-0.78, 0.0, 0.58), 0.58, 12, mats["planks"], mats["iron_dark"], col)
    _add_spoked_wheel(f"{name}_WR", p, ( 0.78, 0.0, 0.58), 0.58, 12, mats["planks"], mats["iron_dark"], col)
    lib.add_box(f"{name}_Bed", -0.68, 0.68, -1.15, 1.15, 0.58, 0.66, mats["planks"], col, bevel=0.015).parent = p
    for sx in (-0.66, 0.66):
        lib.add_box(f"{name}_Wall_{sx:.2f}", sx-0.035, sx+0.035, -1.15, 1.15, 0.66, 1.18, mats["planks"], col, bevel=0.01).parent = p
        sh = lib.add_cyl(f"{name}_Shaft_{sx:.2f}", 0, 0, 0.95, 2.95, 0.048, 0.038, 8, mats["timber"], col)
        if sh: sh.location = (sx * 0.76, 0, 0.88); sh.rotation_euler = (math.pi*0.5 - 0.08, 0, 0); sh.parent = p
    lib.add_box(f"{name}_FrontB", -0.68, 0.68, 1.10, 1.16, 0.66, 1.18, mats["planks"], col, bevel=0.01).parent = p

    add_copper_ingot_pallet(f"{name}_Ingots", (0.0, -0.35, 0.55), 0.0, 3, mats, col).parent = p
    for si, (sx, sy, sz, rz) in enumerate(((-0.22, 0.55, 0.88, 0.2), (0.24, 0.52, 0.88, -0.3), (0.0, 0.32, 1.14, 0.5), (-0.18, -0.05, 1.12, -0.2))):
        bm_s = bmesh.new(); bmesh.ops.create_uvsphere(bm_s, u_segments=14, v_segments=10, radius=0.28)
        for v in bm_s.verts: v.co.x *= 1.15; v.co.y *= 1.45; v.co.z *= 0.68
        so = lib.finalize(f"{name}_Sack_{si}", bm_s, (sx, sy, sz), mats["hemp_sack"], col, uv=2.0, smooth=True, rot=(0, 0, rz))
        apply_weathering(so, strength=0.022, subdiv=1, tex=get_cloth_disp()); so.parent = p

    ox = bpy.data.objects.new(f"{name}_Ox", None)
    ox.location = (0.0, 2.35, 0.0); ox.parent = p; col.objects.link(ox)
    bm_b = bmesh.new(); bmesh.ops.create_uvsphere(bm_b, u_segments=18, v_segments=12, radius=0.46)
    for v in bm_b.verts: v.co.y *= 1.72; v.co.x *= 0.80; v.co.z *= 0.94
    lib.finalize(f"{name}_OxBody", bm_b, (0, 0, 1.02), mats["ox_hide"], col, smooth=True).parent = ox
    bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=14, v_segments=10, radius=0.33)
    for v in bm_h.verts: v.co.y *= 1.15; v.co.x *= 0.80
    lib.finalize(f"{name}_OxShoulder", bm_h, (0, 0.54, 1.22), mats["ox_hide"], col, smooth=True).parent = ox
    bm_hd = bmesh.new(); bmesh.ops.create_cone(bm_hd, cap_ends=True, segments=12, radius1=0.14, radius2=0.21, depth=0.48)
    lib.finalize(f"{name}_OxHead", bm_hd, (0, 1.00, 1.04), mats["ox_hide"], col, smooth=True, rot=(math.radians(52), 0, 0)).parent = ox
    for hx in (-1, 1):
        p0 = Vector((hx*0.14, 0.92, 1.24)); p1 = Vector((hx*0.38, 1.02, 1.38))
        dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        bm_hn = bmesh.new()
        bmesh.ops.create_cone(bm_hn, cap_ends=True, segments=8, radius1=0.036, radius2=0.010, depth=dv.length,
                              matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
        lib.finalize(f"{name}_OxHorn_{hx}", bm_hn, (0, 0, 0), mats["bamboo_slip"], col, smooth=True).parent = ox
    for lx in (-0.23, 0.23):
        for ly in (-0.50, 0.50):
            lib.add_cyl(f"{name}_OxLeg_{lx:.2f}_{ly:.2f}", lx, ly, 0.0, 0.84, 0.052, 0.085, 8, mats["ox_hide"], col).parent = ox
    lib.add_box(f"{name}_Yoke", -0.58, 0.58, 0.54, 0.66, 1.20, 1.32, mats["timber"], col, bevel=0.015).parent = ox
    return p


# ==============================================================================
# 西周饕餮纹青铜大鼎火盆
# ==============================================================================
def add_hero_bronze_ding_brazier(name, loc, scale, mats, col, col_l, has_plinth=True):
    rng = random.Random(hash(name) & 0xFFFF)
    p = bpy.data.objects.new(name, None)
    p.location = loc; col.objects.link(p)
    z0 = 0.0
    if has_plinth:
        pl = lib.add_box(f"{name}_Plinth", -0.62*scale, 0.62*scale, -0.62*scale, 0.62*scale, -0.06, 0.32*scale, mats["stone_wall"], col, bevel=0.035)
        apply_weathering(pl, strength=0.025, subdiv=1); pl.parent = p
        z0 = 0.32 * scale
    for k in range(3):
        ang = k * math.tau / 3.0 + 0.5
        lib.add_cyl(f"{name}_Leg{k}", math.cos(ang)*0.30*scale, math.sin(ang)*0.30*scale, z0, z0 + 0.44*scale, 0.062*scale, 0.095*scale, 12, mats["bronze_patina"], col).parent = p
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=0.46*scale)
    for v in bm.verts:
        v.co.z *= 0.72
        if v.co.z > 0.22*scale: v.co.z = 0.22*scale
    lib.finalize(f"{name}_Belly", bm, (0, 0, z0 + 0.56*scale), mats["bronze_patina"], col, uv=1.0, smooth=True).parent = p
    for zb, rb in ((0.52, 0.472), (0.64, 0.478)):
        lib.add_cyl(f"{name}_Band_{zb:.2f}", 0, 0, z0 + zb*scale, z0 + (zb+0.045)*scale, rb*scale, rb*scale, 28, mats["bronze_patina"], col).parent = p
    lib.add_cyl(f"{name}_Rim", 0, 0, z0 + 0.73*scale, z0 + 0.80*scale, 0.47*scale, 0.51*scale, 28, mats["bronze_patina"], col).parent = p
    for sx in (-0.44*scale, 0.44*scale):
        for dy in (-0.055*scale, 0.055*scale):
            lib.add_box(f"{name}_Ep_{sx:.2f}_{dy:.2f}", sx-0.028*scale, sx+0.028*scale, dy-0.022*scale, dy+0.022*scale,
                        z0+0.78*scale, z0+1.04*scale, mats["bronze_patina"], col, bevel=0.008).parent = p
        lib.add_box(f"{name}_Et_{sx:.2f}", sx-0.030*scale, sx+0.030*scale, -0.075*scale, 0.075*scale,
                    z0+0.99*scale, z0+1.06*scale, mats["bronze_patina"], col, bevel=0.010).parent = p
    lib.add_cyl(f"{name}_Bed", 0, 0, z0+0.70*scale, z0+0.78*scale, 0.41*scale, 0.36*scale, 18, mats["embers"], col).parent = p
    bm_c = bmesh.new()
    for _ in range(18):
        ang = rng.uniform(0, math.tau); rr = rng.uniform(0.0, 0.30*scale)
        m = Matrix.Translation((math.cos(ang)*rr, math.sin(ang)*rr, z0 + 0.79*scale + (0.05*scale if rr < 0.14*scale else 0.0))) @ Matrix.Diagonal((0.065*scale, 0.05*scale, 0.04*scale, 1.0))
        bmesh.ops.create_icosphere(bm_c, subdivisions=1, radius=1.0, matrix=m)
    lib.finalize(f"{name}_Coals", bm_c, (0, 0, 0), mats["embers"], col).parent = p

    bm_f = bmesh.new(); uv_l = bm_f.loops.layers.uv.verify()
    for fx, fy, sc_f in ((0.0, 0.0, 1.0), (-0.16*scale, 0.05*scale, 0.68), (0.15*scale, -0.04*scale, 0.72)):
        for i in range(4):
            ang = i * math.pi / 4.0 + 0.2 + fx; w = 0.24 * scale * sc_f; h = 0.50 * scale * sc_f
            dx, dy = math.cos(ang)*w, math.sin(ang)*w
            v0 = bm_f.verts.new((fx-dx, fy-dy, z0+0.78*scale)); v1 = bm_f.verts.new((fx+dx, fy+dy, z0+0.78*scale))
            v2 = bm_f.verts.new((fx+dx*0.72, fy+dy*0.72, z0+0.78*scale+h)); v3 = bm_f.verts.new((fx-dx*0.72, fy-dy*0.72, z0+0.78*scale+h))
            f = bm_f.faces.new((v0, v1, v2, v3))
            for lp, uvp in zip(f.loops, [(0,0),(1,0),(1,1),(0,1)]): lp[uv_l].uv = uvp
    mf = bpy.data.meshes.new(f"{name}_Flame"); bm_f.to_mesh(mf); bm_f.free()
    fo = bpy.data.objects.new(f"{name}_Flame", mf); fo.data.materials.append(mats["wispy_flame"]); fo.visible_shadow = False
    fo.parent = p; col.objects.link(fo)
    add_safe_point_light(f"L_{name}", (loc[0], loc[1], loc[2] + z0 + 1.15*scale), 105.0 * scale, (1.0, 0.38, 0.06), 0.25, col_l)
    return p


# ==============================================================================
# 周代人物 v2（真实横排扎甲纹理 + 褶皱宽袖深衣 + 自然溜肩比例！）
# ==============================================================================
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


def add_zhou_figure(name, loc, rot_z, mats, col, role='guard_halberd'):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)

    if role in ('guard_halberd', 'guard_watch'):
        for sx in (-0.12, 0.12):
            _limb(f"{name}_Leg_{sx:.2f}", p, Vector((sx, 0, 0.04)), Vector((sx, 0, 0.80)), 0.062, 0.080, mats["hemp_dark"], col)
            lib.add_box(f"{name}_Bt_{sx:.2f}", sx-0.048, sx+0.048, -0.14, 0.06, 0.0, 0.068, mats["leather_dark"], col, bevel=0.015).parent = p
        lib.add_cyl(f"{name}_Tasset", 0, 0, 0.56, 0.96, 0.24, 0.19, 16, mats["armor_lamellar"], col).parent = p
        lib.add_cyl(f"{name}_Cuirass", 0, 0, 0.92, 1.44, 0.20, 0.21, 16, mats["armor_lamellar"], col).parent = p
        lib.add_cyl(f"{name}_Belt", 0, 0, 0.92, 1.00, 0.215, 0.215, 16, mats["leather_dark"], col).parent = p
        for sx in (-0.21, 0.21):
            bm_p = bmesh.new(); bmesh.ops.create_uvsphere(bm_p, u_segments=12, v_segments=8, radius=0.095)
            for v in bm_p.verts: v.co.z *= 0.85
            lib.finalize(f"{name}_Pauld_{sx:.2f}", bm_p, (sx, 0, 1.38), mats["armor_lamellar"], col, smooth=True).parent = p
        if role == 'guard_halberd':
            _limb(f"{name}_ArmR", p, Vector(( 0.22, 0, 1.34)), Vector(( 0.28, -0.16, 1.00)), 0.064, 0.050, mats["armor_lamellar"], col)
            _limb(f"{name}_ArmL", p, Vector((-0.22, 0, 1.34)), Vector((-0.20, -0.10, 0.96)), 0.064, 0.050, mats["armor_lamellar"], col)
            lib.add_cyl(f"{name}_GeShaft", 0.30, -0.18, 0.0, 2.82, 0.022, 0.019, 8, mats["timber"], col).parent = p
            lib.add_box(f"{name}_GeBlade", 0.28, 0.54, -0.20, -0.16, 2.48, 2.56, mats["bronze_patina"], col, bevel=0.006).parent = p
            bm_sp = bmesh.new(); bmesh.ops.create_cone(bm_sp, cap_ends=True, segments=6, radius1=0.032, radius2=0.004, depth=0.36)
            lib.finalize(f"{name}_GeTip", bm_sp, (0.30, -0.18, 2.95), mats["bronze_patina"], col).parent = p
        else:
            _limb(f"{name}_ArmR", p, Vector(( 0.22, 0, 1.34)), Vector(( 0.20, -0.14, 0.98)), 0.064, 0.050, mats["armor_lamellar"], col)
            _limb(f"{name}_ArmL", p, Vector((-0.22, 0, 1.34)), Vector((-0.20, -0.14, 0.98)), 0.064, 0.050, mats["armor_lamellar"], col)
        sw = lib.add_cyl(f"{name}_Sword", 0, 0, -0.36, 0.36, 0.022, 0.015, 6, mats["leather_dark"], col)
        if sw: sw.location = (-0.24, 0.04, 0.80); sw.rotation_euler = (math.radians(52), 0, math.radians(-18)); sw.parent = p
        bm_hd = bmesh.new(); bmesh.ops.create_uvsphere(bm_hd, u_segments=14, v_segments=10, radius=0.092)
        lib.finalize(f"{name}_Head", bm_hd, (0, 0, 1.56), mats["skin"], col, smooth=True).parent = p
        bm_hl = bmesh.new(); bmesh.ops.create_uvsphere(bm_hl, u_segments=16, v_segments=10, radius=0.108)
        for v in bm_hl.verts:
            v.co.z *= 1.15
            if v.co.z < -0.01: v.co.z = -0.01
        lib.finalize(f"{name}_Helmet", bm_hl, (0, 0.01, 1.60), mats["armor_lamellar"], col, smooth=True).parent = p
        lib.add_cyl(f"{name}_HelmTip", 0, 0.01, 1.71, 1.78, 0.022, 0.008, 8, mats["armor_lamellar"], col).parent = p

    elif role == 'official_stand':
        rb = lib.add_cyl(f"{name}_Robe", 0, 0, 0.05, 1.42, 0.28, 0.19, 18, mats["hemp_official"], col)
        apply_weathering(rb, strength=0.018, subdiv=1, tex=get_cloth_disp()); rb.parent = p
        lib.add_cyl(f"{name}_Sash", 0, 0, 0.90, 0.97, 0.225, 0.225, 14, mats["hemp_dark"], col).parent = p
        _limb(f"{name}_ArmL", p, Vector((-0.19, -0.02, 1.32)), Vector((-0.14, -0.26, 0.98)), 0.082, 0.066, mats["hemp_official"], col, cloth=True)
        _limb(f"{name}_ArmR", p, Vector(( 0.19, -0.02, 1.32)), Vector(( 0.14, -0.28, 0.96)), 0.082, 0.066, mats["hemp_official"], col, cloth=True)
        bm_hd = bmesh.new(); bmesh.ops.create_uvsphere(bm_hd, u_segments=14, v_segments=10, radius=0.092)
        lib.finalize(f"{name}_Head", bm_hd, (0, -0.05, 1.54), mats["skin"], col, smooth=True).parent = p
        lib.add_cyl(f"{name}_Cap", 0, -0.03, 1.60, 1.80, 0.094, 0.078, 12, mats["hair_dark"], col).parent = p

    elif role == 'scribe_seated':
        rb = lib.add_cyl(f"{name}_Robe", 0, 0, 0.20, 1.06, 0.24, 0.18, 16, mats["hemp_dark"], col)
        apply_weathering(rb, strength=0.015, subdiv=1, tex=get_cloth_disp()); rb.parent = p
        _limb(f"{name}_ArmL", p, Vector((-0.17, -0.04, 1.00)), Vector((-0.12, -0.32, 0.86)), 0.070, 0.050, mats["hemp_dark"], col, cloth=True)
        _limb(f"{name}_ArmR", p, Vector(( 0.17, -0.04, 1.00)), Vector(( 0.10, -0.32, 0.86)), 0.070, 0.050, mats["hemp_dark"], col, cloth=True)
        bm_hd = bmesh.new(); bmesh.ops.create_uvsphere(bm_hd, u_segments=14, v_segments=10, radius=0.090)
        lib.finalize(f"{name}_Head", bm_hd, (0, -0.14, 1.18), mats["skin"], col, smooth=True).parent = p
        lib.add_cyl(f"{name}_Knot", 0, -0.10, 1.24, 1.32, 0.042, 0.028, 8, mats["hair_dark"], col).parent = p

    elif role == 'laborer_push':
        _limb(f"{name}_LegL", p, Vector((-0.13, 0.18, 0.04)), Vector((-0.12, 0.04, 0.72)), 0.055, 0.078, mats["hemp_dark"], col, cloth=True)
        _limb(f"{name}_LegR", p, Vector(( 0.13,-0.16, 0.04)), Vector(( 0.12,-0.02, 0.72)), 0.055, 0.078, mats["hemp_dark"], col, cloth=True)
        rb = lib.add_cyl(f"{name}_Shorts", 0, 0.0, 0.56, 0.88, 0.20, 0.175, 14, mats["hemp_dark"], col)
        apply_weathering(rb, strength=0.014, subdiv=1, tex=get_cloth_disp()); rb.parent = p
        _limb(f"{name}_Torso", p, Vector((0, 0.02, 0.84)), Vector((0, -0.22, 1.32)), 0.165, 0.185, mats["skin"], col)
        _limb(f"{name}_ArmL", p, Vector((-0.17, -0.18, 1.28)), Vector((-0.15, -0.60, 1.02)), 0.055, 0.044, mats["skin"], col)
        _limb(f"{name}_ArmR", p, Vector(( 0.17, -0.18, 1.28)), Vector(( 0.15, -0.60, 1.02)), 0.055, 0.044, mats["skin"], col)
        bm_hd = bmesh.new(); bmesh.ops.create_uvsphere(bm_hd, u_segments=12, v_segments=10, radius=0.090)
        lib.finalize(f"{name}_Head", bm_hd, (0, -0.32, 1.40), mats["skin"], col, smooth=True).parent = p
        lib.add_cyl(f"{name}_Hair", 0, -0.29, 1.42, 1.50, 0.090, 0.062, 10, mats["hair_dark"], col).parent = p
    return p


def add_palisade_segment(name, p0, p1, h_avg, mats, col, seed=1):
    rng = random.Random(seed)
    v0, v1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    d = v1 - v0; length = d.length; n = max(3, int(length / 0.18))
    bm = bmesh.new()
    for i in range(n + 1):
        t = i / n; pt = v0.lerp(v1, t)
        ph = h_avg + rng.uniform(-0.22, 0.25); r = rng.uniform(0.065, 0.088)
        m = Matrix.Translation((pt.x + rng.uniform(-0.02, 0.02), pt.y + rng.uniform(-0.02, 0.02), ph * 0.5))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r, radius2=r*0.62, depth=ph, matrix=m)
    o = lib.finalize(name, bm, (0, 0, 0), mats["bark_pole"], col, uv=1.0)
    ang = math.atan2(d.y, d.x); mid = (v0 + v1) * 0.5
    for hz in (h_avg * 0.38, h_avg * 0.72):
        hb = lib.add_cyl(f"{name}_Bar_{hz:.1f}", 0, 0, -length*0.5, length*0.5, 0.055, 0.052, 7, mats["timber"], col)
        if hb: hb.location = (mid.x, mid.y, hz); hb.rotation_euler = (0, math.pi*0.5, ang)
    return o


def add_canvas_awning(name, loc, rot_z, sx, sy, h, mats, col):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    hx, hy = sx * 0.5, sy * 0.5
    for px in (-hx, hx):
        for py in (-hy, hy):
            lib.add_cyl(f"{name}_P_{px:.1f}_{py:.1f}", px, py, 0.0, h + (0.25 if py > 0 else 0.0), 0.052, 0.044, 7, mats["bark_pole"], col).parent = p
    bm = bmesh.new(); nx_c, ny_c = 12, 10; grid = []
    for iy in range(ny_c + 1):
        fy = iy / ny_c; yy = -hy + fy * sy; row = []
        for ix in range(nx_c + 1):
            fx = ix / nx_c; xx = -hx + fx * sx
            sag = -0.22 * math.sin(fx * math.pi) * math.sin(fy * math.pi)
            zz = h + fy * 0.25 + sag
            row.append(bm.verts.new((xx, yy, zz)))
        grid.append(row)
    for iy in range(ny_c):
        for ix in range(nx_c):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.015)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lib.finalize(f"{name}_Cloth", bm, (0, 0, 0), mats["hemp_sack"], col, uv=1.5, smooth=True).parent = p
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


def add_wicker_basket(name, loc, r_bot, r_top, h, mat, col):
    bm = bmesh.new(); segs = 22; rings = 10; out_r = []
    for ir in range(rings + 1):
        t = ir / rings; ro = r_bot + (r_top - r_bot) * (t ** 0.85) + 0.008 * math.sin(t * math.pi * 12.0)
        out_r.append([bm.verts.new((math.cos(s*math.tau/segs)*ro, math.sin(s*math.tau/segs)*ro, t*h)) for s in range(segs)])
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((out_r[ir][s], out_r[ir][sn], out_r[ir+1][sn], out_r[ir+1][s]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.022)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=2.2, smooth=True)


def add_clay_jar(name, loc, scale, mat, col):
    profile = [(0.15, 0.0), (0.22, 0.10), (0.27, 0.25), (0.26, 0.38), (0.19, 0.48), (0.15, 0.53), (0.18, 0.56)]
    bm = bmesh.new(); segs = 20; rvs = []
    for r, z in profile:
        rvs.append([bm.verts.new((math.cos(s*math.tau/segs)*r*scale, math.sin(s*math.tau/segs)*r*scale, z*scale)) for s in range(segs)])
    for ir in range(len(rvs) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rvs[ir][s], rvs[ir][sn], rvs[ir+1][sn], rvs[ir+1][s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=1.8, smooth=True)


# ==============================================================================
# 主场景组装：Z03 官署验料卡口与简牍棚 v2
# ==============================================================================
def build_Z03_v2():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()
    mats = det.add_extra_materials(mats)

    mats["road_dirt"]       = make_road_dirt_shader()
    mats["flagstone"]       = make_wet_flagstone_shader()
    mats["rammed_earth"]    = make_rammed_earth_wall_mat()
    mats["copper_ingot"]    = make_copper_ingot_mat()
    mats["thatch"]          = make_thatch_mat()
    mats["thatch_fringe"]   = make_simple_mat("Z03_ThatchFringe", (0.20, 0.16, 0.10, 1.0), rough=0.94, spec=0.06)
    mats["wispy_flame"]     = make_wispy_flame()
    mats["embers"]          = make_glowing_embers(9.5, threshold=0.58)
    mats["smoke_white"]     = make_vol_smoke("Z03_SmokeWhite", (0.78, 0.82, 0.84), dens=0.34, dark_absorb=0.0)
    mats["smoke_dark"]      = make_vol_smoke("Z03_SmokeDark",  (0.22, 0.23, 0.24), dens=0.48, dark_absorb=0.72)

    mats["stone_wall"]      = lib._make_photo_pbr("Z03_StoneWall", "mossy_stone_wall", uv_scale=0.85, sat=0.38, val=0.52, tint=(0.72,0.75,0.70,1.0), rough_bias=0.14, norm_str=1.40, add_moss=True)
    mats["timber"]          = lib._make_photo_pbr("Z03_Timber", "moss_wood", uv_scale=1.15, sat=0.36, val=0.36, tint=(0.68,0.60,0.48,1.0), rough_bias=0.20, norm_str=1.40)
    mats["bark_pole"]       = lib._make_photo_pbr("Z03_BarkPole", "moss_wood", uv_scale=1.25, sat=0.34, val=0.40, tint=(0.68,0.60,0.50,1.0), rough_bias=0.20, norm_str=1.35)
    mats["bark_pole_light"] = lib._make_photo_pbr("Z03_BarkPoleLight", "weathered_brown_planks", uv_scale=1.3, sat=0.34, val=0.50, tint=(0.76,0.66,0.52,1.0), rough_bias=0.20, norm_str=1.25)
    mats["planks"]          = lib._make_photo_pbr("Z03_Planks", "weathered_brown_planks", uv_scale=1.15, sat=0.40, val=0.46, tint=(0.74,0.64,0.52,1.0), rough_bias=0.18, norm_str=1.25)
    mats["wicker"]          = lib._make_photo_pbr("Z03_Wicker", "reed_roof_04", uv_scale=3.0, sat=0.58, val=0.52, tint=(0.80,0.64,0.42,1.0), rough_bias=0.20, norm_str=1.40, add_streaks=False)
    mats["bronze_patina"]   = lib._make_photo_pbr("Z03_BronzePatina", "green_metal_rust", uv_scale=1.30, sat=0.72, val=0.58, tint=(0.46,0.80,0.64,1.0), rough_bias=0.06, norm_str=1.25)
    mats["armor_lamellar"]  = make_lamellar_armor_mat()
    mats["iron_dark"]       = lib._make_photo_pbr("Z03_DarkIron", "rust_coarse_01", uv_scale=1.4, sat=0.24, val=0.22, tint=(0.44,0.42,0.40,1.0), rough_bias=0.10, norm_str=1.10)
    mats["pot_dark"]        = lib._make_photo_pbr("Z03_DarkPot", "brown_mud_02", uv_scale=1.8, sat=0.44, val=0.28, tint=(0.60,0.46,0.36,1.0), rough_bias=0.02, norm_str=0.45, add_streaks=False)

    mats["hemp_official"]   = make_woven_hemp_mat("Z03_HempOfficial", (0.19, 0.16, 0.11), (0.11, 0.09, 0.062))
    mats["hemp_dark"]       = make_woven_hemp_mat("Z03_HempDark",     (0.085, 0.072, 0.055), (0.048, 0.040, 0.030))
    mats["hemp_sack"]       = make_woven_hemp_mat("Z03_HempSack",     (0.24, 0.20, 0.145), (0.14, 0.115, 0.082))
    mats["bamboo_slip"]     = make_simple_mat("Z03_BambooSlip", (0.48, 0.36, 0.20, 1.0), rough=0.68)
    mats["leather_dark"]    = make_simple_mat("Z03_LeatherDark", (0.09, 0.065, 0.048, 1.0), rough=0.72)
    mats["ox_hide"]         = make_simple_mat("Z03_OxHide", (0.18, 0.095, 0.048, 1.0), rough=0.80)
    mats["skin"]            = make_simple_mat("Z03_Skin", (0.22, 0.125, 0.080, 1.0), rough=0.74)
    mats["hair_dark"]       = make_simple_mat("Z03_HairDark", (0.03, 0.028, 0.026, 1.0), rough=0.84)

    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    scene.cycles.transparent_max_bounces = 10
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 1.6
    scene.cycles.volume_max_steps = 64
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    setup_z03_lighting_and_comp(scene)

    col      = make_col("Z03_Architecture")
    col_prp  = make_col("Z03_PropsAndFigures")
    col_nat  = make_col("Z03_CC0_Nature")
    col_l    = make_col("Z03_Lights")
    col_tmpl = make_col("Z03_Templates_Hidden")
    col_tmpl.hide_render = True; col_tmpl.hide_viewport = True

    t_grass  = load_gltf_template("grass_medium_01", col_tmpl, center_single=True, foliage_sat=0.48, foliage_tint=(0.80, 0.78, 0.56, 1.0))
    t_shrub  = load_gltf_template("shrub_01", col_tmpl, foliage_sat=0.48, foliage_tint=(0.76, 0.78, 0.62, 1.0))
    t_tree1  = load_gltf_template("island_tree_01", col_tmpl, foliage_sat=0.44, foliage_tint=(0.72, 0.78, 0.66, 1.0))
    t_tree2  = load_gltf_template("island_tree_02", col_tmpl, foliage_sat=0.44, foliage_tint=(0.72, 0.78, 0.66, 1.0))

    # 1. 半埋风化古石板官道 + 左后夯土城垣与三座内收女墙马面墩台
    add_z03_ground_and_road(mats, col)
    add_left_fortress_and_bastions(mats, col)

    # 2. 三开间悬山茅草简牍验料棚 + 柔和天空反弹补光（清晰照亮棚内官员、书吏、竹简与大衡秤！）
    add_inspection_pavilion("Hero_InspectionPavilion", (-2.65, -0.85, 0.0), math.radians(-8.0), mats, col)
    add_safe_area_fill("L_PavilionSkyBounce", (0.4, -3.4, 2.2), (-2.4, -1.0, 1.0), 95.0, (0.86, 0.90, 0.94), 3.6, 2.4, col_l)

    # 3. 左前景双铜锭托盘、双轮推车、陶缸、竹筐与绿锈青铜桶
    add_copper_ingot_pallet("ForeLeft_Ingots1", (-3.15, -6.35, 0.0), math.radians(16.0), 3, mats, col_prp)
    add_copper_ingot_pallet("ForeLeft_Ingots2", (-2.75, -3.95, 0.0), math.radians(-8.0), 3, mats, col_prp)
    add_handcart_with_ingots("ForeLeft_Handcart", (-4.18, -4.95, 0.0), math.radians(-68.0), mats, col_prp)
    add_wicker_basket("Scale_Basket", (-3.55, -3.45, 0.0), 0.22, 0.30, 0.42, mats["wicker"], col_prp)
    add_clay_jar("Pav_FrontJar", (-1.15, -3.55, 0.0), 1.05, mats["pot_dark"], col_prp)
    add_wicker_basket("Pav_FrontBasket", (-0.62, -3.45, 0.0), 0.18, 0.24, 0.34, mats["wicker"], col_prp)
    lib.add_cyl("Pav_BronzeBucket", 0.08, -1.85, 0.0, 0.46, 0.19, 0.22, 16, mats["bronze_patina"], col_prp)

    # 4. 右前景英雄西周饕餮纹青铜大鼎火盆 + 右中二号炭鼎与陶缸
    add_hero_bronze_ding_brazier("Hero_ForeRight_BronzeDing", (2.42, -5.85, 0.0), 0.94, mats, col_prp, col_l, has_plinth=True)
    add_hero_bronze_ding_brazier("MidRight_BronzeDing", (4.15, 2.25, 0.0), 0.74, mats, col_prp, col_l, has_plinth=False)
    add_clay_jar("MidRight_Jar", (4.55, 0.65, 0.0), 1.25, mats["pot_dark"], col_prp)

    # 5. 中景 3/4 侧视双轮高辕木牛车与健壮黄牛 + 棚内完全露出的官员与伏案书吏 + 清晰分离的双扎甲甲士与力夫！
    add_ox_and_cart("Hero_OxCart", (1.42, 2.15, 0.0), math.radians(-46.0), mats, col_prp)
    add_zhou_figure("Official_Standing", (-1.85, -1.35, 0.0), math.radians(-58.0), mats, col_prp, role='official_stand')
    add_zhou_figure("Scribe_Seated",     (-1.58, -0.45, 0.0), math.radians(-85.0), mats, col_prp, role='scribe_seated')
    add_zhou_figure("Guard_LeftWatch",   ( 0.22,  1.35, 0.0), math.radians(-15.0), mats, col_prp, role='guard_watch')
    add_zhou_figure("Guard_RightHalberd",( 3.72,  0.45, 0.0), math.radians(14.0),  mats, col_prp, role='guard_halberd')
    add_zhou_figure("Laborer_PushCart",  ( 0.85,  0.85, 0.0), math.radians(-130.0),mats, col_prp, role='laborer_push')
    add_zhou_figure("Laborer_FarSide",   ( 1.95,  3.55, 0.0), math.radians(-28.0), mats, col_prp, role='laborer_push')
    add_wicker_basket("Guard_Basket",    ( 0.62,  1.52, 0.0), 0.22, 0.28, 0.46, mats["wicker"], col_prp)

    # 6. 左右严密闭合卡口木栅栏（向右延伸封住右景边，零空白泥地！）+ 麻布凉棚 + 右远方青铜熔炉塔与滚滚黑烟！
    add_palisade_segment("Palisade_LeftGate",   (-1.8,  7.8), ( 1.4,  7.5), 2.35, mats, col, seed=11)
    add_palisade_segment("Palisade_RightNear",  ( 5.0, -2.6), ( 4.9,  5.6), 2.55, mats, col, seed=33)
    add_palisade_segment("Palisade_RightExt",   ( 5.0, -2.6), (10.5, -1.8), 2.45, mats, col, seed=44)
    add_palisade_segment("Palisade_RightGate",  ( 4.9,  5.6), ( 9.2, 11.2), 2.55, mats, col, seed=22)
    add_canvas_awning("Awning_LeftMid",  (-0.2, 5.2, 0.0), math.radians(-12.0), 2.6, 2.8, 2.25, mats, col)
    add_canvas_awning("Awning_RightMid", ( 6.5, 2.8, 0.0), math.radians(6.0),   3.6, 5.2, 2.45, mats, col)
    add_canvas_awning("Awning_RightFar", ( 8.5, 11.5, 0.0), math.radians(10.0), 3.4, 4.0, 2.50, mats, col)

    # 右远方山口青铜熔炉塔（内陷暗红炉膛 + 滚滚炭黑铸烟直冲云霄！）
    lib.add_tapered_terrace("Distant_SmelterFurnace", 9.6, 12.0, 33.0, 35.4, 0.0, 5.4, 0.68, mats["rammed_earth"], col, uv=0.5)
    lib.add_box("Distant_FurnaceCore", 10.4, 11.2, 32.85, 33.25, 0.4, 1.6, mats["embers"], col)
    add_vol_smoke_plume("Smoke_WallMid1", Vector((-4.5, 11.0, 6.2)), Vector((-1.5, 14.0, 15.5)), 1.5, 4.2, mats["smoke_white"], col)
    add_vol_smoke_plume("Smoke_WallMid2", Vector((-1.5, 30.0, 7.5)), Vector(( 2.0, 33.0, 18.0)), 1.8, 5.2, mats["smoke_white"], col)
    add_vol_smoke_plume("Smoke_FurnaceDark", Vector((10.8, 34.2, 5.2)), Vector((9.2, 35.5, 21.5)), 1.6, 5.0, mats["smoke_dark"], col)
    add_vol_smoke_plume("Smoke_FurnaceDark2", Vector((9.4, 35.2, 16.0)), Vector((7.5, 37.0, 29.0)), 3.2, 7.5, mats["smoke_dark"], col)

    # 7. 崖沿野草（严贴土崖前唇 z=6.65，绝不悬浮在木栅尖上！）+ 官道野草 + 苍茫远山与右岸林海！
    rng = random.Random(707)
    if t_grass[0]:
        for i in range(36):
            gy = rng.uniform(-7.0, 14.0); gx = -5.45 + max(0.0, gy)*0.18 + rng.uniform(-0.4, 0.25)
            place_cc0(t_grass, f"CliffGrass_{i}", (gx, gy, 6.55 + rng.uniform(-0.15, 0.15)), target_size=rng.uniform(0.65, 1.15), rot_z=rng.uniform(0, math.tau), col=col_nat)
        for i in range(36):
            gx = rng.uniform(-4.5, 4.8); gy = rng.uniform(-9.0, 16.0)
            if 0.0 < gx < 3.6: continue
            place_cc0(t_grass, f"RoadEdgeGrass_{i}", (gx, gy, -0.02), target_size=rng.uniform(0.32, 0.68), rot_z=rng.uniform(0, math.tau), col=col_nat)
    tree_pool = [t for t in (t_tree1, t_tree2, t_shrub) if t[0]]
    if tree_pool:
        for idx, (tx, ty, tz, sz) in enumerate((
            (11.5, 14.0, 0.0, 10.5), (14.5, 20.0, 0.5, 12.5), (18.5, 16.0, 0.2, 12.0),
            (11.5, 24.0, 0.8, 12.0), (15.5, 30.0, 2.0, 14.0), (20.5, 25.0, 1.5, 13.5),
            (10.0, 38.0, 3.2, 14.0), (16.5, 42.0, 5.0, 15.5), (23.0, 36.0, 4.5, 16.0),
            ( 4.5, 46.0, 4.2, 13.5), (12.5, 52.0, 6.5, 16.0), (20.0, 50.0, 8.0, 16.5),
            (-2.0, 54.0, 5.8, 14.5), ( 6.5, 60.0, 7.8, 16.5), (15.5, 64.0, 9.5, 17.5),
            (25.0, 46.0, 7.5, 16.0), ( 1.0, 66.0, 8.8, 16.0), ( 9.0, 70.0, 10.2, 17.0),
        )):
            place_cc0(tree_pool[idx % len(tree_pool)], f"FarHillTree_{idx}", (tx, ty, tz), target_size=sz, rot_z=rng.uniform(0, math.tau), col=col_nat)

    # 8. 【1:1 概念原画 22.5mm 宽广电影官道机位 v2！】
    # 左前全棚/铜锭/手推车 + 右前完整饕餮纹青铜大鼎火盆 + 中景 3/4 牛车/甲士 + 远景三座夯土马面与铸炉黑烟全收！
    cd = bpy.data.cameras.new("Cam_Z03_V2")
    cd.lens = 22.5; cd.clip_start = 0.15; cd.clip_end = 500.0
    co = bpy.data.objects.new("Cam_Z03_V2", cd)
    co.location = Vector((-0.52, -10.55, 2.02))
    co.rotation_euler = (Vector((0.28, 7.2, 2.08)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(co)
    scene.camera = co

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(ZONES_DIR, "Z03_官署验料卡口与简牍棚.blend")
    jpg_path   = os.path.join(ZONES_DIR, "Z03_官署验料卡口与简牍棚.jpg")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z03 v2 Photoreal Checkpoint rendered: {jpg_path}")


if __name__ == "__main__":
    build_Z03_v2()
