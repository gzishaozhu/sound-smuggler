# -*- coding: utf-8 -*-
"""
Z02 陶埙补器人破窑小院 · v4 电影级 3A 写实 1:1 终极精雕版
针对 v3 实渲逐像素诊治并根除全部 7 项视觉瑕疵：
1. 【彻底修好双匠人写实质感与自然动态】：
   - 修正线性空间粗麻色值（从过亮雪白改为真实沙褐/泥灰粗麻布 + 皱褶凹凸 + 右衽交领细节），将地面白方巾改为揉皱灰麻布帕；
   - 坐姿老匠侧转 3/4 朝左微躬身低头专注修孔、圆润自然溜肩与宽大垂坠麻袍；
   - 蹲姿添柴匠移至窑口左前侧（清晰 3/4 侧面剪影，不再被青铜鼎遮挡），双臂执长铁钳拨火入膛！
2. 【彻底修好窑顶黑圈与泥窑裂纹】：
   - 所有烟雾体积网格关闭 visible_shadow=False，彻底消除草棚顶黑圆影！
   - 窑体改用细微自然裂纹（仅局部细丝裂隙 + 真实 clay_plaster 凹凸 + 柔和烟熏），告别均匀黑网长颈鹿纹！
   - 窑内劈柴改为焦黑炭木配深处暗红炭火，火焰更温润橙红无刺眼白块；炭盆改为立体黑炭块堆配深红缝隙火光！
3. 【彻底升级破茅草窑棚】：
   - 旋转 reed_roof_04 贴图 90° 使真实芦苇秸秆顺坡向下垂挂 + 高频平铺，删除粗大白火柴棍，
     改为高密不规则锯齿垂檐草帘 + 檐底细密暗金垂须 + 旧灰木细压风杆！
4. 【打开天际线构图并消除左河黑三角】：
   - 河面右边界平滑过渡，100% 根除左侧黑边穿帮！
   - 机位微退并微抬俯仰角（24mm），让右上残破周代夯土城垣与女墙完整屹立于苍白阴云天空之下（绝不裁顶！），
     左上雾河垂柳舒展留白，同时前景双竹筐、空陶碗、红陶大盘、泥浆水碗与双排晾埙架 100% 完整入画！
5. 【院底沙土写实柔化 + 周代绿锈青铜鼎镂空双耳 + 后坡黄土断崖草冠】：
   - 院底改为 70% 干砂黄泥 + 30% 碎石土自然柔化混合，提亮温暖尘土感；
   - 提亮青铜鼎绿锈与腹部弦纹并做真镂空立耳；后坡黄土崖顶密植阴天秋草，无缝托举远景城垣！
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


_DISP_CLAY = None
def get_clay_disp():
    global _DISP_CLAY
    if _DISP_CLAY is None:
        t = bpy.data.textures.new("M02_Z02_ClayDispV4", type='CLOUDS')
        t.noise_scale = 0.22
        t.noise_depth = 5
        _DISP_CLAY = t
    return _DISP_CLAY


_DISP_WALL = None
def get_wall_disp():
    global _DISP_WALL
    if _DISP_WALL is None:
        t = bpy.data.textures.new("M02_Z02_WallDispV4", type='VORONOI')
        t.noise_scale = 0.78
        _DISP_WALL = t
    return _DISP_WALL


_DISP_CLOTH = None
def get_cloth_disp():
    global _DISP_CLOTH
    if _DISP_CLOTH is None:
        t = bpy.data.textures.new("M02_Z02_ClothDispV4", type='CLOUDS')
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


# ==============================================================================
# 阴天晨雾电影光照 + Blender 5.1 Mist Pass & Fog Glow
# ==============================================================================
def setup_z02_lighting_and_comp(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z02_WorldV4")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.48

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(145.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.22
        hsv.inputs["Value"].default_value = 0.98
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.30
        tint.inputs[7].default_value = (0.72, 0.76, 0.76, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.72, 0.76, 0.76, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z02_OvercastSun", type='SUN')
    sd.energy = 1.18
    sd.color = (0.94, 0.96, 0.97)
    sd.angle = math.radians(52.0)
    so = bpy.data.objects.new("Z02_OvercastSun", sd)
    so.rotation_euler = (math.radians(48), math.radians(-16), math.radians(-32))
    scene.collection.objects.link(so)

    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 16.0
    world.mist_settings.depth = 72.0
    world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z02_CompV4", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")

    m_mul = ng.nodes.new("ShaderNodeMath"); m_mul.operation = 'MULTIPLY'; m_mul.inputs[1].default_value = 0.85
    ng.links.new(rl.outputs["Mist"], m_mul.inputs[0])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs[7].default_value = (0.76, 0.79, 0.79, 1.0)
    ng.links.new(m_mul.outputs["Value"], mix.inputs["Factor"])
    ng.links.new(rl.outputs["Image"], mix.inputs[6])

    final_out = mix.outputs[2]
    try:
        glare = ng.nodes.new("CompositorNodeGlare")
        if "Type" in glare.inputs: glare.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in glare.inputs: glare.inputs["Threshold"].default_value = 1.60
        if "Strength" in glare.inputs: glare.inputs["Strength"].default_value = 0.22
        if "Size" in glare.inputs: glare.inputs["Size"].default_value = 0.65
        ng.links.new(mix.outputs[2], glare.inputs["Image"])
        final_out = glare.outputs["Image"]
    except Exception:
        pass

    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    gout = ng.nodes.new("NodeGroupOutput")
    ng.links.new(final_out, gout.inputs["Image"])
    scene.view_settings.exposure = 0.12


# ==============================================================================
# 世界坐标三平面 2K 实拍 PBR 着色器矩阵 v4
# ==============================================================================
def _add_box_tex(nt, img_path, cs, vec_out, blend=0.25):
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = lib.load_img(img_path, cs)
    im.projection = 'BOX'
    im.projection_blend = blend
    nt.links.new(vec_out, im.inputs["Vector"])
    return im


def make_pit_earth_shader():
    """院底柔润干燥浅沙黄踩踏尘土（70% clay_plaster + 30% brown_mud_rocks_01）
    + 开挖黄土陡壁（深褐层状黄土）+ 坡顶稀疏枯草土！"""
    m = bpy.data.materials.new("Z02_PitEarthV4")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.16
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp_cl = nt.nodes.new("ShaderNodeMapping"); mp_cl.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    mp_mr = nt.nodes.new("ShaderNodeMapping"); mp_mr.inputs["Scale"].default_value = (0.68, 0.68, 0.68)
    mp_wl = nt.nodes.new("ShaderNodeMapping"); mp_wl.inputs["Scale"].default_value = (0.52, 0.52, 0.90)
    mp_gr = nt.nodes.new("ShaderNodeMapping"); mp_gr.inputs["Scale"].default_value = (0.45, 0.45, 0.45)
    nt.links.new(geom.outputs["Position"], mp_cl.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp_mr.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp_wl.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp_gr.inputs["Vector"])

    d_cl  = os.path.join(lib.TEX_AAA, "clay_plaster")
    d_mr  = os.path.join(lib.TEX_AAA, "brown_mud_rocks_01")
    d_mud = os.path.join(lib.TEX_AAA, "brown_mud_02")
    d_ff  = os.path.join(lib.TEX_AAA, "forest_floor")

    a_cl = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp_cl.outputs["Vector"])
    a_mr = _add_box_tex(nt, os.path.join(d_mr, "Diffuse.jpg"), 'sRGB', mp_mr.outputs["Vector"])
    r_mr = _add_box_tex(nt, os.path.join(d_mr, "Rough.jpg"), 'Non-Color', mp_mr.outputs["Vector"])
    a_wl = _add_box_tex(nt, os.path.join(d_mud, "Diffuse.jpg"), 'sRGB', mp_wl.outputs["Vector"])
    a_gr = _add_box_tex(nt, os.path.join(d_ff, "Diffuse.jpg"), 'sRGB', mp_gr.outputs["Vector"])

    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])

    # 院底：70% 细腻干沙土 + 30% 杂石土（告别噪点过重的粗砂砾地，还原原画温暖干燥沙黄院底！）
    mix_f0 = nt.nodes.new("ShaderNodeMix"); mix_f0.data_type = 'RGBA'; mix_f0.inputs["Factor"].default_value = 0.30
    nt.links.new(a_cl.outputs["Color"], mix_f0.inputs[6]); nt.links.new(a_mr.outputs["Color"], mix_f0.inputs[7])
    hsv_fl = nt.nodes.new("ShaderNodeHueSaturation"); hsv_fl.inputs["Saturation"].default_value = 0.44; hsv_fl.inputs["Value"].default_value = 0.88
    nt.links.new(mix_f0.outputs[2], hsv_fl.inputs["Color"])
    tint_fl = nt.nodes.new("ShaderNodeMix"); tint_fl.data_type = 'RGBA'; tint_fl.blend_type = 'MULTIPLY'
    tint_fl.inputs["Factor"].default_value = 0.80; tint_fl.inputs[7].default_value = (0.84, 0.73, 0.56, 1.0)
    nt.links.new(hsv_fl.outputs["Color"], tint_fl.inputs[6])

    ns_macro = nt.nodes.new("ShaderNodeTexNoise"); ns_macro.inputs["Scale"].default_value = 0.48; ns_macro.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns_macro.inputs["Vector"])
    cr_mac = nt.nodes.new("ShaderNodeValToRGB")
    cr_mac.color_ramp.elements[0].position = 0.25; cr_mac.color_ramp.elements[0].color = (0.76, 0.72, 0.64, 1.0)
    cr_mac.color_ramp.elements[1].position = 0.78; cr_mac.color_ramp.elements[1].color = (1.10, 1.04, 0.94, 1.0)
    nt.links.new(ns_macro.outputs["Fac"], cr_mac.inputs["Fac"])
    var_fl = nt.nodes.new("ShaderNodeMix"); var_fl.data_type = 'RGBA'; var_fl.blend_type = 'MULTIPLY'; var_fl.inputs["Factor"].default_value = 0.65
    nt.links.new(tint_fl.outputs[2], var_fl.inputs[6]); nt.links.new(cr_mac.outputs["Color"], var_fl.inputs[7])

    # 开挖黄土壁（深暖褐粗砺剖面）
    hsv_wl = nt.nodes.new("ShaderNodeHueSaturation"); hsv_wl.inputs["Saturation"].default_value = 0.66; hsv_wl.inputs["Value"].default_value = 0.56
    nt.links.new(a_wl.outputs["Color"], hsv_wl.inputs["Color"])
    tint_wl = nt.nodes.new("ShaderNodeMix"); tint_wl.data_type = 'RGBA'; tint_wl.blend_type = 'MULTIPLY'
    tint_wl.inputs["Factor"].default_value = 0.80; tint_wl.inputs[7].default_value = (0.72, 0.55, 0.36, 1.0)
    nt.links.new(hsv_wl.outputs["Color"], tint_wl.inputs[6])

    mr_wall = nt.nodes.new("ShaderNodeMapRange"); mr_wall.clamp = True
    mr_wall.inputs["From Min"].default_value = 0.56; mr_wall.inputs["From Max"].default_value = 0.88
    mr_wall.inputs["To Min"].default_value = 1.0; mr_wall.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_n.outputs["Z"], mr_wall.inputs["Value"])
    mix_ew = nt.nodes.new("ShaderNodeMix"); mix_ew.data_type = 'RGBA'
    nt.links.new(mr_wall.outputs["Result"], mix_ew.inputs["Factor"])
    nt.links.new(var_fl.outputs[2], mix_ew.inputs[6]); nt.links.new(tint_wl.outputs[2], mix_ew.inputs[7])

    # 坡顶自然枯草橄榄绿褐土
    hsv_gr = nt.nodes.new("ShaderNodeHueSaturation"); hsv_gr.inputs["Saturation"].default_value = 0.55; hsv_gr.inputs["Value"].default_value = 0.60
    nt.links.new(a_gr.outputs["Color"], hsv_gr.inputs["Color"])
    tint_gr = nt.nodes.new("ShaderNodeMix"); tint_gr.data_type = 'RGBA'; tint_gr.blend_type = 'MULTIPLY'
    tint_gr.inputs["Factor"].default_value = 0.68; tint_gr.inputs[7].default_value = (0.56, 0.63, 0.38, 1.0)
    nt.links.new(hsv_gr.outputs["Color"], tint_gr.inputs[6])

    mr_z = nt.nodes.new("ShaderNodeMapRange"); mr_z.clamp = True
    mr_z.inputs["From Min"].default_value = 1.05; mr_z.inputs["From Max"].default_value = 1.95
    nt.links.new(sep_p.outputs["Z"], mr_z.inputs["Value"])
    mr_nz = nt.nodes.new("ShaderNodeMapRange"); mr_nz.clamp = True
    mr_nz.inputs["From Min"].default_value = 0.64; mr_nz.inputs["From Max"].default_value = 0.90
    nt.links.new(sep_n.outputs["Z"], mr_nz.inputs["Value"])
    mul_g1 = nt.nodes.new("ShaderNodeMath"); mul_g1.operation = 'MULTIPLY'
    nt.links.new(mr_z.outputs["Result"], mul_g1.inputs[0]); nt.links.new(mr_nz.outputs["Result"], mul_g1.inputs[1])
    mul_g2 = nt.nodes.new("ShaderNodeMath"); mul_g2.operation = 'MULTIPLY'
    nt.links.new(mul_g1.outputs["Value"], mul_g2.inputs[0]); nt.links.new(ns_macro.outputs["Fac"], mul_g2.inputs[1])
    cr_g = nt.nodes.new("ShaderNodeValToRGB")
    cr_g.color_ramp.elements[0].position = 0.24; cr_g.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr_g.color_ramp.elements[1].position = 0.60; cr_g.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1)
    nt.links.new(mul_g2.outputs["Value"], cr_g.inputs["Fac"])

    mix_gc = nt.nodes.new("ShaderNodeMix"); mix_gc.data_type = 'RGBA'
    nt.links.new(cr_g.outputs["Color"], mix_gc.inputs["Factor"])
    nt.links.new(mix_ew.outputs[2], mix_gc.inputs[6]); nt.links.new(tint_gr.outputs[2], mix_gc.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 10; ao.inputs["Distance"].default_value = 1.35
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.76
    nt.links.new(mix_gc.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    r_add = nt.nodes.new("ShaderNodeMath"); r_add.operation = 'ADD'; r_add.use_clamp = True; r_add.inputs[1].default_value = 0.30
    nt.links.new(r_mr.outputs["Color"], r_add.inputs[0]); nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])

    bw_fl = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix_f0.outputs[2], bw_fl.inputs["Color"])
    bw_wl = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_wl.outputs["Color"], bw_wl.inputs["Color"])
    mix_b = nt.nodes.new("ShaderNodeMix"); mix_b.data_type = 'FLOAT'
    nt.links.new(mr_wall.outputs["Result"], mix_b.inputs["Factor"])
    nt.links.new(bw_fl.outputs["Val"], mix_b.inputs[2]); nt.links.new(bw_wl.outputs["Val"], mix_b.inputs[3])

    ns_grit = nt.nodes.new("ShaderNodeTexNoise"); ns_grit.inputs["Scale"].default_value = 24.0; ns_grit.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], ns_grit.inputs["Vector"])

    bump1 = nt.nodes.new("ShaderNodeBump"); bump1.inputs["Strength"].default_value = 0.42; bump1.inputs["Distance"].default_value = 0.032
    nt.links.new(mix_b.outputs[0], bump1.inputs["Height"])
    bump2 = nt.nodes.new("ShaderNodeBump"); bump2.inputs["Strength"].default_value = 0.24; bump2.inputs["Distance"].default_value = 0.010
    nt.links.new(ns_grit.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump1.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_kiln_cracked_mud():
    """真实粗泥破土窑 v4：自然干泥肌理 + 极细局部发丝裂纹（绝无黑网长颈鹿纹！）+ 炉口烟熏！"""
    m = bpy.data.materials.new("Z02_KilnCrackedMudV4")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    tc = nt.nodes.new("ShaderNodeTexCoord")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.35, 1.35, 1.35)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    r_c = _add_box_tex(nt, os.path.join(d_cl, "Rough.jpg"), 'Non-Color', mp.outputs["Vector"])

    # 混合 65% 泥灰 + 35% 真实风化裂岩贴图（自然随机裂隙，零程序网格感！）
    mix_tx = nt.nodes.new("ShaderNodeMix"); mix_tx.data_type = 'RGBA'; mix_tx.inputs["Factor"].default_value = 0.35
    nt.links.new(a_c.outputs["Color"], mix_tx.inputs[6]); nt.links.new(a_s.outputs["Color"], mix_tx.inputs[7])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.56; hsv.inputs["Value"].default_value = 0.78
    nt.links.new(mix_tx.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (0.78, 0.64, 0.46, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 极细局部热胀干裂发丝纹（仅 0.012 宽且经噪声打断，极其自然写实！）
    ns_d = nt.nodes.new("ShaderNodeTexNoise"); ns_d.inputs["Scale"].default_value = 4.2; ns_d.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ns_d.inputs["Vector"])
    mix_v = nt.nodes.new("ShaderNodeMix"); mix_v.data_type = 'VECTOR'; mix_v.inputs["Factor"].default_value = 0.22
    nt.links.new(tc.outputs["Object"], mix_v.inputs[4]); nt.links.new(ns_d.outputs["Color"], mix_v.inputs[5])
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs["Scale"].default_value = 3.6
    nt.links.new(mix_v.outputs[1], vor.inputs["Vector"])
    cr_cr = nt.nodes.new("ShaderNodeValToRGB")
    cr_cr.color_ramp.elements[0].position = 0.0;   cr_cr.color_ramp.elements[0].color = (0.36, 0.28, 0.21, 1.0)
    cr_cr.color_ramp.elements[1].position = 0.015; cr_cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], cr_cr.inputs["Fac"])

    mix_crack = nt.nodes.new("ShaderNodeMix"); mix_crack.data_type = 'RGBA'; mix_crack.blend_type = 'MULTIPLY'; mix_crack.inputs["Factor"].default_value = 0.55
    nt.links.new(tint.outputs[2], mix_crack.inputs[6]); nt.links.new(cr_cr.outputs["Color"], mix_crack.inputs[7])

    # 温和炉口上方与窑顶烟熏
    sep_o = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep_o.inputs["Vector"])
    mr_top = nt.nodes.new("ShaderNodeMapRange"); mr_top.clamp = True
    mr_top.inputs["From Min"].default_value = 1.48; mr_top.inputs["From Max"].default_value = 1.80
    nt.links.new(sep_o.outputs["Z"], mr_top.inputs["Value"])
    mr_fr = nt.nodes.new("ShaderNodeMapRange"); mr_fr.clamp = True
    mr_fr.inputs["From Min"].default_value = -0.45; mr_fr.inputs["From Max"].default_value = -1.25
    nt.links.new(sep_o.outputs["Y"], mr_fr.inputs["Value"])
    mr_mz = nt.nodes.new("ShaderNodeMapRange"); mr_mz.clamp = True
    mr_mz.inputs["From Min"].default_value = 0.78; mr_mz.inputs["From Max"].default_value = 1.38
    nt.links.new(sep_o.outputs["Z"], mr_mz.inputs["Value"])
    mul_soot = nt.nodes.new("ShaderNodeMath"); mul_soot.operation = 'MULTIPLY'
    nt.links.new(mr_fr.outputs["Result"], mul_soot.inputs[0]); nt.links.new(mr_mz.outputs["Result"], mul_soot.inputs[1])
    max_soot = nt.nodes.new("ShaderNodeMath"); max_soot.operation = 'MAXIMUM'
    nt.links.new(mr_top.outputs["Result"], max_soot.inputs[0]); nt.links.new(mul_soot.outputs["Value"], max_soot.inputs[1])
    soot_f = nt.nodes.new("ShaderNodeMath"); soot_f.operation = 'MULTIPLY'; soot_f.inputs[1].default_value = 0.62
    nt.links.new(max_soot.outputs["Value"], soot_f.inputs[0])

    mix_soot = nt.nodes.new("ShaderNodeMix"); mix_soot.data_type = 'RGBA'
    mix_soot.inputs[7].default_value = (0.06, 0.052, 0.044, 1.0)
    nt.links.new(soot_f.outputs["Value"], mix_soot.inputs["Factor"])
    nt.links.new(mix_crack.outputs[2], mix_soot.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.9
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.72
    nt.links.new(mix_soot.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    r_add = nt.nodes.new("ShaderNodeMath"); r_add.operation = 'ADD'; r_add.use_clamp = True; r_add.inputs[1].default_value = 0.30
    nt.links.new(r_c.outputs["Color"], r_add.inputs[0]); nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])

    bw_c = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mix_tx.outputs[2], bw_c.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.58; b1.inputs["Distance"].default_value = 0.030
    nt.links.new(bw_c.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.38; b2.inputs["Distance"].default_value = 0.015
    nt.links.new(cr_cr.outputs["Color"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    """真正顺坡垂挂的枯黄乱芦苇茅草着色器 v5：UV 旋转 90° + 低频噪声 UV 扭曲彻底消灭纵向拼接缝！"""
    m = bpy.data.materials.new("Z02_OldThatchV5")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    # 轻微 UV 扭曲打散贴图周期性接缝！
    ns_uv = nt.nodes.new("ShaderNodeTexNoise"); ns_uv.inputs["Scale"].default_value = 1.1; ns_uv.inputs["Detail"].default_value = 3.0
    nt.links.new(geom.outputs["Position"], ns_uv.inputs["Vector"])
    mix_uv = nt.nodes.new("ShaderNodeMix"); mix_uv.data_type = 'VECTOR'; mix_uv.inputs["Factor"].default_value = 0.08
    nt.links.new(tc.outputs["UV"], mix_uv.inputs[4]); nt.links.new(ns_uv.outputs["Color"], mix_uv.inputs[5])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.pi * 0.5)
    mp.inputs["Scale"].default_value = (1.5, 1.9, 1.0)
    nt.links.new(mix_uv.outputs[1], mp.inputs["Vector"])

    d_rd = os.path.join(lib.TEX_AAA, "reed_roof_04")
    a_r = nt.nodes.new("ShaderNodeTexImage"); a_r.image = lib.load_img(os.path.join(d_rd, "Diffuse.jpg"), 'sRGB')
    n_r = nt.nodes.new("ShaderNodeTexImage"); n_r.image = lib.load_img(os.path.join(d_rd, "nor_gl.jpg"), 'Non-Color')
    r_r = nt.nodes.new("ShaderNodeTexImage"); r_r.image = lib.load_img(os.path.join(d_rd, "Rough.jpg"), 'Non-Color')
    for im in (a_r, n_r, r_r): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.52; hsv.inputs["Value"].default_value = 0.58
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (0.74, 0.62, 0.43, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 屋面旧草雨水与烟熏深浅斑驳
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.2; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.58, 0.54, 0.46, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1.12, 1.06, 0.94, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    mix_v = nt.nodes.new("ShaderNodeMix"); mix_v.data_type = 'RGBA'; mix_v.blend_type = 'MULTIPLY'; mix_v.inputs["Factor"].default_value = 0.78
    nt.links.new(tint.outputs[2], mix_v.inputs[6]); nt.links.new(cr.outputs["Color"], mix_v.inputs[7])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.55
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(mix_v.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    r_add = nt.nodes.new("ShaderNodeMath"); r_add.operation = 'ADD'; r_add.use_clamp = True; r_add.inputs[1].default_value = 0.28
    nt.links.new(r_r.outputs["Color"], r_add.inputs[0]); nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.65
    nt.links.new(n_r.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_distant_rampart_mat():
    m = bpy.data.materials.new("Z02_ZhouRampartV4")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.93
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.30, 0.30, 0.48)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mp_str = nt.nodes.new("ShaderNodeMapping"); mp_str.inputs["Scale"].default_value = (0.06, 0.06, 2.4)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise"); ns_str.inputs["Scale"].default_value = 1.5; ns_str.inputs["Detail"].default_value = 5.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.30; cr_str.color_ramp.elements[0].color = (0.64, 0.54, 0.40, 1.0)
    cr_str.color_ramp.elements[1].position = 0.74; cr_str.color_ramp.elements[1].color = (1.02, 0.90, 0.72, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.46; hsv.inputs["Value"].default_value = 0.64
    nt.links.new(a_s.outputs["Color"], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'; mix_c.blend_type = 'MULTIPLY'; mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6]); nt.links.new(cr_str.outputs["Color"], mix_c.inputs[7])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.5
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.74
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_s.outputs["Color"], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.65; b1.inputs["Distance"].default_value = 0.08
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.48; b2.inputs["Distance"].default_value = 0.05
    nt.links.new(ns_str.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_calm_misty_river():
    m = bpy.data.materials.new("Z02_CalmMistyRiverV4")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.066, 0.058, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.050
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.56
    bsdf.inputs["Coat Weight"].default_value = 0.85
    bsdf.inputs["Coat Roughness"].default_value = 0.025
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (1.6, 0.55, 1.0)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (4.8, 1.8, 1.0)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.8; n1.inputs["Detail"].default_value = 6.0
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 4.2; n2.inputs["Detail"].default_value = 8.0
    nt.links.new(mp1.outputs["Vector"], n1.inputs["Vector"]); nt.links.new(mp2.outputs["Vector"], n2.inputs["Vector"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.052; b1.inputs["Distance"].default_value = 0.015
    nt.links.new(n1.outputs["Fac"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.026; b2.inputs["Distance"].default_value = 0.008
    nt.links.new(n2.outputs["Fac"], b2.inputs["Height"]); nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wispy_flame():
    m = bpy.data.materials.new("Z02_WispyFlameV4")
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 14.5
    nt.links.new(cr_c.outputs["Color"], em.inputs["Color"])
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr_a.outputs["Color"], ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1]); nt.links.new(em.outputs["Emission"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m


def make_glowing_embers(strength=9.5, threshold=0.56):
    """焦黑炭块为主（仅约 30% 深隙暗红炭火，告别整盘发白光饼！）"""
    m = bpy.data.materials.new(f"Z02_GlowingEmbers_{strength:.0f}_{threshold:.2f}")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.032, 0.028, 0.026, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 12.5; ns.inputs["Detail"].default_value = 8.0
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


def make_feathered_ash_decal():
    m = bpy.data.materials.new("Z02_FeatheredAshDecalV4")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, 0); mp.inputs["Scale"].default_value = (2, 2, 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'QUADRATIC_SPHERE'
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5.5; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(gr.outputs["Fac"], mul.inputs[0]); nt.links.new(ns.outputs["Fac"], mul.inputs[1])
    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.06; cr_a.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr_a.color_ramp.elements[1].position = 0.44; cr_a.color_ramp.elements[1].color = (0.76, 0.76, 0.76, 1)
    nt.links.new(mul.outputs["Value"], cr_a.inputs["Fac"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.25; cr_c.color_ramp.elements[0].color = (0.05, 0.046, 0.042, 1.0)
    cr_c.color_ramp.elements[1].position = 0.72; cr_c.color_ramp.elements[1].color = (0.34, 0.33, 0.31, 1.0)
    nt.links.new(ns.outputs["Fac"], cr_c.inputs["Fac"])

    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.96; bs.inputs["Specular IOR Level"].default_value = 0.04
    nt.links.new(cr_c.outputs["Color"], bs.inputs["Base Color"])
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr_a.outputs["Color"], ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1]); nt.links.new(bs.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m


def make_vol_woodsmoke(name, col_rgb=(0.80, 0.84, 0.88), dens=0.20):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (col_rgb[0], col_rgb[1], col_rgb[2], 1.0)
    vol.inputs["Anisotropy"].default_value = 0.38
    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, -1); mp.inputs["Scale"].default_value = (2, 2, 2)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'QUADRATIC_SPHERE'
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.85; ns.inputs["Detail"].default_value = 4.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.34; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(gr.outputs["Fac"], m1.inputs[0]); nt.links.new(cr.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = dens
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(m2.outputs["Value"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_xun_clay_mat(name, tint_rgb, val=0.72, rough=0.62):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.30
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.5, 4.5, 4.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.30; hsv.inputs["Value"].default_value = val
    nt.links.new(a_c.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.88; tint.inputs[7].default_value = (tint_rgb[0], tint_rgb[1], tint_rgb[2], 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6.0; ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30; cr.color_ramp.elements[0].color = (0.76, 0.72, 0.68, 1.0)
    cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (1.06, 1.02, 0.98, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    mix_v = nt.nodes.new("ShaderNodeMix"); mix_v.data_type = 'RGBA'; mix_v.blend_type = 'MULTIPLY'; mix_v.inputs["Factor"].default_value = 0.65
    nt.links.new(tint.outputs[2], mix_v.inputs[6]); nt.links.new(cr.outputs["Color"], mix_v.inputs[7])
    nt.links.new(mix_v.outputs[2], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_c.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.16; bp.inputs["Distance"].default_value = 0.006
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_woven_hemp_mat(name, base_rgb, dark_rgb):
    """写实尘土旧粗麻织物 v5：真实 2K 粗糙纹理 + 经纬布纹 + 深邃褶皱阴影，彻底告别浅灰泥塑感！"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94
    bsdf.inputs["Specular IOR Level"].default_value = 0.08
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.28
        bsdf.inputs["Sheen Roughness"].default_value = 0.82
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.2, 4.2, 4.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_tx = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    w1 = nt.nodes.new("ShaderNodeTexWave"); w1.wave_type = 'BANDS'; w1.bands_direction = 'X'; w1.inputs["Scale"].default_value = 85.0; w1.inputs["Distortion"].default_value = 2.2
    w2 = nt.nodes.new("ShaderNodeTexWave"); w2.wave_type = 'BANDS'; w2.bands_direction = 'Y'; w2.inputs["Scale"].default_value = 85.0; w2.inputs["Distortion"].default_value = 2.2
    nt.links.new(tc.outputs["Object"], w1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], w2.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeMath"); wv.operation = 'ADD'
    nt.links.new(w1.outputs["Fac"], wv.inputs[0]); nt.links.new(w2.outputs["Fac"], wv.inputs[1])

    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 7.5; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (base_rgb[0], base_rgb[1], base_rgb[2], 1.0)
    mix_c.inputs[7].default_value = (dark_rgb[0], dark_rgb[1], dark_rgb[2], 1.0)
    nt.links.new(ns.outputs["Fac"], mix_c.inputs["Factor"])

    # 叠加 2K 真实材质细微明暗杂斑（让粗麻布有真实的纤维陈旧感！）
    hsv_t = nt.nodes.new("ShaderNodeHueSaturation"); hsv_t.inputs["Saturation"].default_value = 0.20; hsv_t.inputs["Value"].default_value = 1.25
    nt.links.new(a_tx.outputs["Color"], hsv_t.inputs["Color"])
    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'; mix_m.blend_type = 'MULTIPLY'; mix_m.inputs["Factor"].default_value = 0.65
    nt.links.new(mix_c.outputs[2], mix_m.inputs[6]); nt.links.new(hsv_t.outputs["Color"], mix_m.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 10; ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(mix_m.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw_tx = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(a_tx.outputs["Color"], bw_tx.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.34; b1.inputs["Distance"].default_value = 0.005
    nt.links.new(wv.outputs["Value"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.48; b2.inputs["Distance"].default_value = 0.016
    nt.links.new(bw_tx.outputs["Val"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_weathered_skin_mat():
    m = bpy.data.materials.new("Z02_WeatheredSkinV4")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.26, 0.15, 0.095, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.72
    bsdf.inputs["Specular IOR Level"].default_value = 0.24
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.10
        bsdf.inputs["Subsurface Scale"].default_value = 0.010
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 42.0; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.003
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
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
# CC0 3D 扫描模型加载与阴天秋色自然降饱和
# ==============================================================================
def _desaturate_foliage_materials(objs, sat=0.52, val=0.76, tint=None):
    seen = set()
    for o in objs:
        if not o or not o.data or not hasattr(o.data, "materials"):
            continue
        for mat in o.data.materials:
            if not mat or mat.name in seen or not mat.use_nodes:
                continue
            seen.add(mat.name)
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not bsdf:
                continue
            inp = bsdf.inputs["Base Color"]
            if inp.is_linked:
                src = inp.links[0].from_socket
                nt.links.remove(inp.links[0])
                hsv = nt.nodes.new("ShaderNodeHueSaturation")
                hsv.inputs["Saturation"].default_value = sat
                hsv.inputs["Value"].default_value = val
                nt.links.new(src, hsv.inputs["Color"])
                if tint:
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                    mx.inputs["Factor"].default_value = 0.45
                    mx.inputs[7].default_value = tint
                    nt.links.new(hsv.outputs["Color"], mx.inputs[6])
                    nt.links.new(mx.outputs[2], inp)
                else:
                    nt.links.new(hsv.outputs["Color"], inp)
            if "Roughness" in bsdf.inputs and not bsdf.inputs["Roughness"].is_linked:
                bsdf.inputs["Roughness"].default_value = max(0.64, bsdf.inputs["Roughness"].default_value)


def load_gltf_template(folder_name, col_hidden, center_single=False, foliage_sat=None, foliage_tint=None):
    folder = os.path.join(CC0_DIR, folder_name)
    if not os.path.isdir(folder):
        return [], 1.0
    gltfs = [f for f in os.listdir(folder) if f.endswith(".gltf") or f.endswith(".glb")]
    if not gltfs:
        return [], 1.0
    path = os.path.join(folder, gltfs[0])
    before = set(bpy.data.objects)
    try:
        bpy.ops.import_scene.gltf(filepath=path)
    except Exception as e:
        print(f"[WARN] Failed {folder_name}: {e}")
        return [], 1.0
    new_objs = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in new_objs if o.type == 'MESH']
    if not mesh_objs:
        return [], 1.0
    if center_single:
        mesh_objs = mesh_objs[:3]
        for o in mesh_objs:
            o.parent = None
            o.location = (0.0, 0.0, 0.0)
    if foliage_sat is not None:
        _desaturate_foliage_materials(mesh_objs, sat=foliage_sat, val=0.74, tint=foliage_tint)
    bpy.context.view_layer.update()
    pts = []
    for o in mesh_objs:
        for b in o.bound_box:
            pts.append(o.matrix_world @ Vector(b))
    mins = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    maxs = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    native_max = max(0.05, max(maxs.x - mins.x, maxs.y - mins.y, maxs.z - mins.z))
    for o in new_objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        if o in mesh_objs:
            col_hidden.objects.link(o)
    print(f"[CC0] Loaded {folder_name}: {len(mesh_objs)} meshes, native_max={native_max:.2f}m")
    return mesh_objs, native_max


def place_cc0(template_pair, name, loc, target_size=1.0, rot_z=0.0, tilt=(0.0, 0.0), scale_xyz=(1.0, 1.0, 1.0), col=None):
    meshes, native_max = template_pair
    if not meshes:
        return None
    s = target_size / native_max
    parent = bpy.data.objects.new(name, None)
    parent.location = loc
    parent.rotation_euler = (tilt[0], tilt[1], rot_z)
    parent.scale = (s * scale_xyz[0], s * scale_xyz[1], s * scale_xyz[2])
    col.objects.link(parent)
    for idx, tmpl in enumerate(meshes):
        inst = bpy.data.objects.new(f"{name}_m{idx}", tmpl.data)
        inst.matrix_local = tmpl.matrix_world.copy()
        inst.parent = parent
        col.objects.link(inst)
    return parent


# ==============================================================================
# Z02 核心地形 v4：零黑三角平滑河道 + 粗砺阶梯黄土后崖 + 完整远景夯土城垣山脊
# ==============================================================================
def z02_river_cx(y):
    if y < 0.0:
        return -10.5
    return -10.5 + 3.0 * math.sin(min(40.0, y) * 0.065) + y * 0.135


def z02_river_hw(y):
    return max(2.8, 4.9 - max(0.0, y - 4.0) * 0.045)


def z02_terrain_z(x, y):
    rcx = z02_river_cx(y); rhw = z02_river_hw(y)
    d_riv = abs(x - rcx)

    if d_riv < rhw:
        z_base = -0.35 + ((d_riv / rhw) ** 1.8) * 1.15
    else:
        out = d_riv - rhw
        z_base = 0.80 + (1.0 - math.exp(-out / 1.8)) * 0.42
        # 右后陡峭黄土高崖（粗砺有台阶感，右侧较高、左侧顺滑接入河岸小道）
        if y > 2.1:
            cliff_x = max(0.0, min(1.0, (x - (rcx + rhw + 1.3)) / 4.0))
            cliff_y = max(0.0, min(1.0, (y - 2.1) / 2.6))
            sm_x = cliff_x * cliff_x * (3.0 - 2.0 * cliff_x)
            sm_y = cliff_y * cliff_y * (3.0 - 2.0 * cliff_y)
            z_base += 2.35 * sm_x * sm_y
        # 远景草冈缓坡（稳托城垣根基，但高度克制让远景夯土城墙与女墙完整露出于天空之下！）
        if y > 14.0 and x > -1.0:
            rx = max(0.0, min(1.0, (x + 1.0) / 8.0))
            z_base += min(1.35, (y - 14.0) * 0.055) * rx
        if x > 3.2 and y > -2.8:
            rx_w = max(0.0, min(1.0, (x - 3.2) / 1.8))
            z_base = max(z_base, 1.35 + rx_w * 1.45)

    # 向南敞开的下沉土院（左下/右下两角微抬成框景土坎，中央走廊低矮绝不挡景）
    in_x = max(0.0, min(1.0, (abs(x - 0.15) - 2.85) / 0.95))
    in_y_back = max(0.0, min(1.0, (y - 2.60) / 1.05))
    corner_l = max(0.0, min(1.0, (-2.2 - x) / 1.4)) * max(0.0, min(1.0, (-2.6 - y) / 1.4))
    corner_r = max(0.0, min(1.0, (x - 2.7) / 1.4)) * max(0.0, min(1.0, (-2.1 - y) / 1.4))
    pit_edge = max(in_x, in_y_back)
    if y < -3.7 and -2.5 < x < 2.9:
        pit_edge = 0.0
    sm_pit = pit_edge * pit_edge * (3.0 - 2.0 * pit_edge)

    if -4.6 < x < -2.3 and -0.15 < y < 1.25:
        step_t = max(0.0, min(1.0, (-2.3 - x) / 2.2))
        z_step = step_t * 1.18
        z_base = z_base * 0.20 + z_step * 0.80

    z = z_base * sm_pit + (corner_l * 0.48 + corner_r * 0.54) * (1.0 - sm_pit)

    if sm_pit < 0.08:
        z += (math.sin(x * 1.9 + y * 1.3) * 0.014 + math.cos(x * 3.7 - y * 2.9) * 0.009)
    else:
        # 强化后坡黄土断崖的不规则粗砺阶梯地层，彻底消除圆润泥枕头感！
        strata = 0.085 * math.sin(z * 5.2 + x * 0.6) if y > 2.8 else 0.0
        crag = (math.sin(x * 1.8 + y * 1.4) * 0.13 + math.cos(x * 3.9 - y * 3.1) * 0.085 + math.sin(x * 7.8 + y * 6.5) * 0.042)
        z += crag + strata
    return z


def add_z02_terrain(mats, col):
    bm = bmesh.new()
    xs = []
    for i in range(22): xs.append(-30.0 + (i / 22.0) * 21.0)
    for i in range(96): xs.append(-9.0 + (i / 96.0) * 18.0)
    for i in range(25): xs.append(9.0 + (i / 24.0) * 32.0)

    ys = []
    for i in range(16): ys.append(-10.0 + (i / 16.0) * 5.0)
    for i in range(92): ys.append(-5.0 + (i / 92.0) * 16.0)
    for i in range(36): ys.append(11.0 + (i / 35.0) * 52.0)

    grid = []
    for y in ys:
        row = []
        for x in xs:
            row.append(bm.verts.new((x, y, z02_terrain_z(x, y))))
        grid.append(row)
    for iy in range(len(ys) - 1):
        for ix in range(len(xs) - 1):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize("Z02_SunkenPitTerrainV4", bm, (0, 0, 0), mats["pit_earth"], col, uv=1.0, smooth=True)


def add_z02_river_surface(mats, col):
    """平滑连续右边界河面（自然埋入河岸土坡之下，100% 消灭黑三角漏洞且绝不渗入院底！）"""
    bm = bmesh.new(); nx, ny = 36, 76; grid = []
    for iy in range(ny + 1):
        y = -8.0 + (iy / ny) * 74.0
        rcx = z02_river_cx(y); rhw = z02_river_hw(y) + 1.4
        x_l = rcx - rhw
        # 平滑过渡右界：在 y < 5 严守 <= -4.4m（彻底埋在 1.18m 高河岸小道下方，既无黑边又不进坑！）
        t_s = max(0.0, min(1.0, (y - 3.5) / 5.5))
        sm_s = t_s * t_s * (3.0 - 2.0 * t_s)
        x_r_max = -4.35 * (1.0 - sm_s) + (rcx + rhw) * sm_s
        x_r = min(x_r_max, rcx + rhw)
        row = []
        for ix in range(nx + 1):
            x = x_l + (ix / nx) * max(1.0, x_r - x_l)
            row.append(bm.verts.new((x, y, 0.72 + math.sin(x * 1.2 + y * 0.7) * 0.006)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize("Z02_MistyRiverV4", bm, (0, 0, 0), mats["river"], col, uv=0.25, smooth=True)


# ==============================================================================
# 手工作坊器皿
# ==============================================================================
def add_woven_wicker_basket(name, loc, r_bot, r_top, h, mat, col):
    bm = bmesh.new(); segs = 30; rings = 16
    out_r = []; in_r = []
    for ir in range(rings + 1):
        t = ir / rings
        rib = 0.0085 * math.sin(t * math.pi * 16.0)
        ro = r_bot + (r_top - r_bot) * (t ** 0.85) + rib
        ri = max(0.02, ro - 0.026)
        z = t * h
        ov, iv = [], []
        for s in range(segs):
            a = s * math.tau / segs
            wob = 1.0 + 0.016 * math.sin(a * 15.0 + (ir % 2) * math.pi)
            ov.append(bm.verts.new((math.cos(a)*ro*wob, math.sin(a)*ro*wob, z)))
            iv.append(bm.verts.new((math.cos(a)*ri, math.sin(a)*ri, z + (0.03 if ir == 0 else 0.0))))
        out_r.append(ov); in_r.append(iv)
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((out_r[ir][s], out_r[ir][sn], out_r[ir+1][sn], out_r[ir+1][s]))
            bm.faces.new((in_r[ir][sn], in_r[ir][s], in_r[ir+1][s], in_r[ir+1][sn]))
    vb_o = bm.verts.new((0, 0, 0.0)); vb_i = bm.verts.new((0, 0, 0.03))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((out_r[-1][s], out_r[-1][sn], in_r[-1][sn], in_r[-1][s]))
        bm.faces.new((vb_o, out_r[0][sn], out_r[0][s]))
        bm.faces.new((vb_i, in_r[0][s], in_r[0][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=2.4, smooth=True)


def add_turned_clay_bowl(name, loc, r_bot, r_top, h, mat, col):
    bm = bmesh.new(); segs = 30; rings = 12
    out_r = []; in_r = []
    for ir in range(rings + 1):
        t = ir / rings
        ro = r_bot + (r_top - r_bot) * math.sin(t * math.pi * 0.5)
        ri = max(0.015, ro - 0.022)
        z = t * h
        ov, iv = [], []
        for s in range(segs):
            a = s * math.tau / segs
            ov.append(bm.verts.new((math.cos(a)*ro, math.sin(a)*ro, z)))
            iv.append(bm.verts.new((math.cos(a)*ri, math.sin(a)*ri, max(0.022, z))))
        out_r.append(ov); in_r.append(iv)
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((out_r[ir][s], out_r[ir][sn], out_r[ir+1][sn], out_r[ir+1][s]))
            bm.faces.new((in_r[ir][sn], in_r[ir][s], in_r[ir+1][s], in_r[ir+1][sn]))
    vb_o = bm.verts.new((0, 0, 0.0)); vb_i = bm.verts.new((0, 0, 0.022))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((out_r[-1][s], out_r[-1][sn], in_r[-1][sn], in_r[-1][s]))
        bm.faces.new((vb_o, out_r[0][sn], out_r[0][s]))
        bm.faces.new((vb_i, in_r[0][s], in_r[0][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=1.8, smooth=True)


def add_turned_clay_jar(name, loc, scale, mat, col):
    profile = [(0.15, 0.0), (0.21, 0.08), (0.265, 0.22), (0.27, 0.34), (0.215, 0.44), (0.155, 0.50), (0.185, 0.54), (0.155, 0.55), (0.135, 0.46)]
    bm = bmesh.new(); segs = 26; rvs = []
    for r, z in profile:
        rv = []
        for s in range(segs):
            a = s * math.tau / segs
            rv.append(bm.verts.new((math.cos(a)*r*scale, math.sin(a)*r*scale, z*scale)))
        rvs.append(rv)
    for ir in range(len(rvs) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rvs[ir][s], rvs[ir][sn], rvs[ir+1][sn], rvs[ir+1][s]))
    vb = bm.verts.new((0, 0, 0)); vt = bm.verts.new((0, 0, 0.44*scale))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((vb, rvs[0][sn], rvs[0][s])); bm.faces.new((vt, rvs[-1][s], rvs[-1][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=1.8, smooth=True)


def add_rustic_wood_stool(name, loc, rot_z, sx, sy, h, mat, col):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    top = lib.add_box(f"{name}_Top", -sx*0.5, sx*0.5, -sy*0.5, sy*0.5, h - 0.068, h, mat, col, bevel=0.016)
    top.parent = p
    for lx in (-sx*0.36, sx*0.36):
        for ly in (-sy*0.33, sy*0.33):
            lg = lib.add_box(f"{name}_L_{lx:.2f}_{ly:.2f}", lx-0.034, lx+0.034, ly-0.034, ly+0.034, 0.0, h-0.05, mat, col, bevel=0.009)
            if lg: lg.parent = p
    for ly in (-sy*0.33, sy*0.33):
        st = lib.add_box(f"{name}_St_{ly:.2f}", -sx*0.36, sx*0.36, ly-0.022, ly+0.022, h*0.28, h*0.40, mat, col, bevel=0.006)
        if st: st.parent = p
    return p


def add_crumpled_cloth_rag(name, loc, mat, col):
    """自然揉皱落在地上的灰麻擦泥布帕（取代白瓷砖方块！）"""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=10, y_segments=10, size=0.14)
    for v in bm.verts:
        r2 = v.co.x*v.co.x + v.co.y*v.co.y
        v.co.z = 0.014 + 0.012 * math.sin(v.co.x * 24.0 + v.co.y * 16.0) * math.exp(-r2 * 12.0)
        v.co.x *= 1.25
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.008)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(name, bm, loc, mat, col, uv=2.0, smooth=True, rot=(0, 0, 0.42))


# ==============================================================================
# 陶埙、原木晾埙架、挡土墙、破土窑与顺坡芦苇毛边茅草窑棚 v4
# ==============================================================================
def add_aaa_zhou_xun(name, loc, scale, rot_z, mat_body, mats, col, tilt=(0.0, 0.0)):
    bm = bmesh.new(); segs = 18; rings = 11
    h = 0.25 * scale; r_max = 0.102 * scale; ring_vs = []
    for ir in range(1, rings):
        t = ir / rings
        rad = r_max * math.sin(t * math.pi) * (1.20 - 0.42 * t)
        z = t * h; rv = []
        for s in range(segs):
            a = s * math.tau / segs
            rv.append(bm.verts.new((math.cos(a) * rad, math.sin(a) * rad, z)))
        ring_vs.append(rv)
    v_bot = bm.verts.new((0, 0, 0.0)); v_top = bm.verts.new((0, 0, h))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((v_bot, ring_vs[0][sn], ring_vs[0][s]))
        bm.faces.new((ring_vs[-1][s], ring_vs[-1][sn], v_top))
    for ir in range(len(ring_vs) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((ring_vs[ir][s], ring_vs[ir][sn], ring_vs[ir+1][sn], ring_vs[ir+1][s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    parent = lib.finalize(name, bm, loc, mat_body, col, uv=1.6, smooth=True, rot=(tilt[0], tilt[1], rot_z))

    hole_bm = bmesh.new()
    bmesh.ops.create_uvsphere(hole_bm, u_segments=8, v_segments=6, radius=0.018 * scale, matrix=Matrix.Translation((0, 0, h * 0.96)))
    for hx, hz, hr in ((-0.030, 0.62, 0.014), (0.030, 0.62, 0.014), (-0.044, 0.44, 0.015), (0.0, 0.46, 0.016), (0.044, 0.44, 0.015)):
        rad = r_max * math.sin(hz * math.pi) * (1.20 - 0.42 * hz)
        hy = -math.sqrt(max(0.0001, rad*rad - (hx*scale)**2)) * 0.96
        bmesh.ops.create_uvsphere(hole_bm, u_segments=8, v_segments=6, radius=hr * scale, matrix=Matrix.Translation((hx * scale, hy, hz * h)))
    h_obj = lib.finalize(f"{name}_Holes", hole_bm, (0, 0, 0), mats["dark_void"], col, smooth=True)
    h_obj.parent = parent
    return parent


def add_rustic_xun_rack(name, loc, rot_z, length, depth, heights, xun_mats, mats, col, seed=1):
    rng = random.Random(seed)
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    hl, hd = length * 0.5, depth * 0.5; h_top = heights[-1] + 0.20
    def att(o):
        if o: o.parent = p
        return o
    for sx in (-hl, hl):
        for sy in (-hd, hd):
            att(lib.add_cyl(f"{name}_P_{sx:.1f}_{sy:.1f}", sx, sy, -0.05, h_top, 0.040, 0.033, 7, mats["bark_pole"], col))
    for li, zh in enumerate(heights):
        for sy in (-hd, hd):
            b = lib.add_cyl(f"{name}_R_{li}_{sy:.1f}", 0, sy, -hl-0.14, hl+0.14, 0.028, 0.026, 7, mats["bark_pole"], col)
            if b: b.location = (0, sy, zh); b.rotation_euler = (0, math.pi*0.5, 0); att(b)
        for sx in (-hl, hl):
            sb = lib.add_cyl(f"{name}_S_{li}_{sx:.1f}", 0, 0, -hd-0.10, hd+0.10, 0.024, 0.023, 6, mats["bark_pole"], col)
            if sb: sb.location = (sx, 0, zh - 0.02); sb.rotation_euler = (math.pi*0.5, 0, 0); att(sb)
            for sy in (-hd, hd):
                att(lib.add_cyl(f"{name}_Rp_{li}_{sx:.1f}_{sy:.1f}", sx, sy, zh-0.042, zh+0.042, 0.048, 0.048, 8, mats["rope"], col))
        n_sl = max(12, int(length / 0.095))
        for si in range(n_sl):
            sx = -hl + 0.05 + (si / max(1, n_sl - 1)) * (length - 0.10)
            sl = lib.add_cyl(f"{name}_Sl_{li}_{si}", 0, 0, -hd-0.06, hd+0.06, 0.016, 0.014, 6, mats["bark_pole"], col)
            if sl: sl.location = (sx, 0, zh + 0.032); sl.rotation_euler = (math.pi*0.5, 0, rng.uniform(-0.03, 0.03)); att(sl)
        n_rows = 2 if depth > 0.55 else 1
        cols = max(6, int(length / 0.22))
        for ri in range(n_rows):
            ry = (-hd * 0.44 + ri * hd * 0.88) if n_rows == 2 else 0.0
            for ci in range(cols):
                rx = -hl + 0.14 + (ci / max(1, cols - 1)) * (length - 0.28) + rng.uniform(-0.02, 0.02)
                sc = rng.uniform(0.88, 1.18)
                xm = xun_mats[(ci + li*2 + ri) % len(xun_mats)]
                att(add_aaa_zhou_xun(f"{name}_X_{li}_{ri}_{ci}", (rx, ry + rng.uniform(-0.02, 0.02), zh + 0.046),
                                     sc, rng.uniform(-0.28, 0.28), xm, mats, col))
    return p


def add_log_retaining_wall(name, p0, p1, z_bot, z_top, mats, col, seed=1):
    rng = random.Random(seed)
    v0, v1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    d = v1 - v0; length = d.length; ang = math.atan2(d.y, d.x); mid = (v0 + v1) * 0.5
    p = bpy.data.objects.new(name, None)
    p.location = (mid.x, mid.y, z_bot); p.rotation_euler = (0, 0, ang); col.objects.link(p)
    h = z_top - z_bot; n_logs = max(4, int(round(h / 0.175)))
    for i in range(n_logs):
        lz = (i + 0.5) * (h / n_logs); r = rng.uniform(0.078, 0.098)
        lg = lib.add_cyl(f"{name}_Log{i}", 0, 0, -length*0.52, length*0.52, r, r*rng.uniform(0.92, 1.05), 8, mats["bark_pole"], col)
        if lg: lg.location = (rng.uniform(-0.04, 0.04), rng.uniform(-0.015, 0.015), lz); lg.rotation_euler = (0, math.pi*0.5, 0); lg.parent = p
    for si in range(3):
        sx = -length * 0.40 + si * length * 0.40
        st = lib.add_cyl(f"{name}_Stake{si}", sx, -0.12, -0.15, h + 0.22, 0.062, 0.052, 8, mats["bark_pole"], col)
        if st: st.parent = p
    return p


def add_wispy_fire_cluster(name, x, y, z, scale, mats, col):
    bm = bmesh.new(); uv_l = bm.loops.layers.uv.verify()
    for i in range(4):
        ang = i * math.pi / 4.0 + 0.2; w = 0.24 * scale; h = 0.54 * scale
        dx, dy = math.cos(ang) * w, math.sin(ang) * w
        v0 = bm.verts.new((x - dx, y - dy, z)); v1 = bm.verts.new((x + dx, y + dy, z))
        v2 = bm.verts.new((x + dx * 0.80, y + dy * 0.80, z + h)); v3 = bm.verts.new((x - dx * 0.80, y - dy * 0.80, z + h))
        f = bm.faces.new((v0, v1, v2, v3))
        for lp, uvp in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): lp[uv_l].uv = uvp
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh); obj.data.materials.append(mats["wispy_flame"]); obj.visible_shadow = False
    col.objects.link(obj)


def add_vol_smoke_plume(name, p0, p1, r_base, r_tip, mat, col):
    """柔和飘升木烟（关键：visible_shadow=False，彻底消除茅草棚顶黑圆阴影！）"""
    dvec = p1 - p0; length = max(0.3, dvec.length); mid = (p0 + p1) * 0.5
    rot_q = Vector((0, 0, 1)).rotation_difference(dvec.normalized())
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        t = (v.co.z + 1.0) * 0.5; rs = r_base + (r_tip - r_base) * t
        v.co.x *= rs; v.co.y *= rs * 0.9
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons: p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh); obj.location = mid; obj.rotation_euler = rot_q.to_euler()
    obj.scale = (1.0, 1.0, length * 0.54)
    obj.visible_glossy = False
    obj.visible_shadow = False
    obj.data.materials.append(mat)
    col.objects.link(obj)


def add_feathered_ash_patch(name, loc, radius, mat, col):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=radius)
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh); obj.location = (loc[0], loc[1], loc[2] + 0.016)
    obj.data.materials.append(mat); obj.visible_shadow = False
    col.objects.link(obj)


def add_beehive_pottery_kiln(name, cx, cy, rot_z, mats, col, col_l):
    p = bpy.data.objects.new(name, None)
    p.location = (cx, cy, 0.0); p.rotation_euler = (0, 0, rot_z); col.objects.link(p)

    bm = bmesh.new(); segs = 32; rings = 16; r_base = 1.42; h_dome = 1.84; ring_vs = []
    for ir in range(rings + 1):
        t = ir / rings; ang_v = t * (math.pi * 0.46)
        rad = r_base * math.cos(ang_v) + (0.07 if ir == 0 else 0.0); z = h_dome * math.sin(ang_v) - 0.08
        rv = []
        for s in range(segs):
            a = s * math.tau / segs
            wob = 1.0 + 0.036 * math.sin(a * 3.0 + t * 4.5) + 0.020 * math.cos(a * 7.0)
            rv.append(bm.verts.new((math.cos(a) * rad * wob, math.sin(a) * rad * wob, z)))
        ring_vs.append(rv)
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            v0, v1, v2, v3 = ring_vs[ir][s], ring_vs[ir][sn], ring_vs[ir+1][sn], ring_vs[ir+1][s]
            mid = (v0.co + v1.co + v2.co + v3.co) * 0.25
            if mid.y < -0.55 and abs(mid.x) < 0.44 and mid.z < 0.88: continue
            bm.faces.new((v0, v1, v2, v3))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    dome = lib.finalize(f"{name}_Dome", bm, (0, 0, 0), mats["kiln_mud"], col, uv=0.75, smooth=True)
    apply_weathering(dome, strength=0.052, subdiv=1); dome.parent = p

    inner = lib.add_cyl(f"{name}_InnerChamber", 0, 0.14, -0.05, 1.66, 1.08, 0.30, 18, mats["dark_void"], col); inner.parent = p
    vent_rim = lib.add_cyl(f"{name}_TopVentCollar", 0, 0.0, 1.66, 1.77, 0.34, 0.28, 16, mats["kiln_mud"], col); vent_rim.parent = p
    vent = lib.add_cyl(f"{name}_TopVentGlow", 0, 0.0, 1.62, 1.71, 0.22, 0.19, 14, mats["embers_soft"], col); vent.parent = p

    rng = random.Random(77)
    bm_a = bmesh.new()
    for i in range(13):
        a0 = math.pi * i / 13.0 + 0.018; a1 = math.pi * (i + 1) / 13.0 - 0.018
        r_in, r_out = 0.43, 0.59; z_sp = 0.42; y0 = -1.36 + rng.uniform(-0.025, 0.025); y1 = -0.96
        p_i0 = (math.cos(a0)*r_in, z_sp + math.sin(a0)*r_in); p_i1 = (math.cos(a1)*r_in, z_sp + math.sin(a1)*r_in)
        p_o0 = (math.cos(a0)*r_out, z_sp + math.sin(a0)*r_out); p_o1 = (math.cos(a1)*r_out, z_sp + math.sin(a1)*r_out)
        vs = [bm_a.verts.new((p_i0[0],y0,p_i0[1])), bm_a.verts.new((p_i1[0],y0,p_i1[1])), bm_a.verts.new((p_o1[0],y0,p_o1[1])), bm_a.verts.new((p_o0[0],y0,p_o0[1])),
              bm_a.verts.new((p_i0[0],y1,p_i0[1])), bm_a.verts.new((p_i1[0],y1,p_i1[1])), bm_a.verts.new((p_o1[0],y1,p_o1[1])), bm_a.verts.new((p_o0[0],y1,p_o0[1]))]
        for f in ((0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(0,3,7,4),(1,5,6,2)): bm_a.faces.new([vs[k] for k in f])
    for sx in (-0.51, 0.51):
        for r in range(3):
            bmesh.ops.create_cube(bm_a, size=1.0, matrix=Matrix.Translation((sx, -1.16, 0.07 + r*0.135)) @ Matrix.Diagonal((0.18, 0.38, 0.125, 1.0)))
    bmesh.ops.bevel(bm_a, geom=bm_a.edges[:], offset=0.016, segments=1, affect='EDGES', clamp_overlap=True)
    arch = lib.finalize(f"{name}_BrickArch", bm_a, (0, 0, 0), mats["kiln_brick"], col, uv=1.2); arch.parent = p

    bm_e = bmesh.new(); bmesh.ops.create_icosphere(bm_e, subdivisions=3, radius=0.48)
    for v in bm_e.verts: v.co.z = max(0.0, v.co.z * 0.18)
    emb = lib.finalize(f"{name}_EmberBed", bm_e, (0.0, -0.84, 0.01), mats["embers_kiln"], col, smooth=True); emb.parent = p

    # 焦黑劈柴（主体焦黑木质，仅最里端暗红灼烧，告别通体发白发光棒！）
    for li, (lx, ly, lz, rz, rx, m_l) in enumerate((
        (-0.14, -1.24, 0.08,  0.34, 0.08, mats["charcoal_wood"]),
        ( 0.15, -1.18, 0.10, -0.42, 0.10, mats["charcoal_wood"]),
        (-0.02, -1.04, 0.11,  0.14, 0.12, mats["embers_kiln"]),
        ( 0.18, -1.36, 0.05, -0.25, 0.04, mats["charcoal_wood"]),
    )):
        lg = lib.add_cyl(f"{name}_BurnLog{li}", 0, 0, -0.34, 0.34, 0.046, 0.038, 7, m_l, col)
        if lg: lg.location = (lx, ly, lz); lg.rotation_euler = (math.pi*0.5 + rx, 0, rz); lg.parent = p

    rot_m = Matrix.Rotation(rot_z, 4, 'Z')
    ash_w = Vector((cx, cy, 0.0)) + (rot_m @ Vector((0.0, -1.52, 0.0)))
    add_feathered_ash_patch(f"{name}_AshDecal", ash_w, 0.92, mats["ash_decal"], col)
    fire_w = Vector((cx, cy, 0.0)) + (rot_m @ Vector((0.0, -0.88, 0.13)))
    add_wispy_fire_cluster(f"{name}_FireMain", fire_w.x, fire_w.y, fire_w.z, 1.02, mats, col)
    add_wispy_fire_cluster(f"{name}_FireSide", fire_w.x + 0.12, fire_w.y - 0.05, fire_w.z + 0.03, 0.68, mats, col)

    light_w = Vector((cx, cy, 0.0)) + (rot_m @ Vector((0.0, -1.06, 0.42)))
    add_safe_point_light(f"L_{name}_Fire", (light_w.x, light_w.y, light_w.z), 185.0, (1.0, 0.36, 0.05), 0.28, col_l)
    add_safe_point_light(f"L_{name}_Vent", (cx, cy, 1.88), 22.0, (1.0, 0.28, 0.04), 0.16, col_l)
    add_vol_smoke_plume(f"{name}_SmokeLow",  Vector((cx, cy, 1.88)), Vector((cx + 0.10, cy + 0.08, 3.55)), 0.32, 0.68, mats["kiln_smoke"], col)
    add_vol_smoke_plume(f"{name}_SmokeHigh", Vector((cx + 0.10, cy + 0.08, 3.10)), Vector((cx + 0.45, cy + 0.25, 5.75)), 0.56, 1.35, mats["kiln_smoke_thin"], col)
    return p


def add_kiln_thatch_canopy(name, cx, cy, sx, sy, z_front, z_back, rot_z, mats, col):
    """四柱顺坡芦苇毛边茅草窑棚 v4（零白火柴棍！顺坡芦苇真纹理 + 72段不规则毛边草檐 + 细密檐底暗金垂草须！）"""
    rng = random.Random(303)
    p = bpy.data.objects.new(name, None)
    p.location = (cx, cy, 0.0); p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    hx, hy = sx * 0.5, sy * 0.5
    slope_ang = math.atan2(z_back - z_front, sy)
    def att(o):
        if o: o.parent = p
        return o

    for sx_p in (-hx + 0.24, hx - 0.24):
        for sy_p, zh in ((-hy + 0.24, z_front), (hy - 0.24, z_back)):
            att(lib.add_cyl(f"{name}_Base_{sx_p:.1f}_{sy_p:.1f}", sx_p, sy_p, -0.05, 0.18, 0.20, 0.17, 8, mats["stone"], col))
            att(lib.add_cyl(f"{name}_Post_{sx_p:.1f}_{sy_p:.1f}", sx_p, sy_p, 0.15, zh - 0.02, 0.105, 0.090, 9, mats["bark_pole"], col))
            br_dir = -1.0 if sx_p > 0 else 1.0
            p0 = Vector((sx_p, sy_p, zh - 0.70)); p1 = Vector((sx_p + br_dir * 0.64, sy_p, zh - 0.09))
            dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            bm_b = bmesh.new()
            bmesh.ops.create_cone(bm_b, cap_ends=True, segments=7, radius1=0.050, radius2=0.046, depth=dv.length,
                                  matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
            att(lib.finalize(f"{name}_Brace_{sx_p:.1f}_{sy_p:.1f}", bm_b, (0, 0, 0), mats["bark_pole"], col, uv=0.6))

    for sy_b, zh in ((-hy + 0.24, z_front), (hy - 0.24, z_back)):
        hb = lib.add_cyl(f"{name}_Header_{sy_b:.1f}", 0, 0, -hx - 0.32, hx + 0.32, 0.086, 0.080, 8, mats["bark_pole"], col)
        if hb: hb.location = (0, sy_b, zh - 0.05); hb.rotation_euler = (0, math.pi*0.5, 0); att(hb)

    # 13 根顺坡圆木椽（严格位于草顶之下，前檐露头自然整齐）
    for ri in range(13):
        rx = -hx - 0.16 + (ri / 12.0) * (sx + 0.32)
        pf = Vector((rx, -hy - 0.42, z_front - 0.04 + rng.uniform(-0.012, 0.012)))
        pb = Vector((rx,  hy + 0.30, z_back  - 0.02 + rng.uniform(-0.012, 0.012)))
        dv = pb - pf; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        bm_r = bmesh.new()
        bmesh.ops.create_cone(bm_r, cap_ends=True, segments=7, radius1=0.042, radius2=0.036, depth=dv.length,
                              matrix=Matrix.Translation((pf+pb)*0.5) @ rq.to_matrix().to_4x4())
        att(lib.finalize(f"{name}_Raf_{ri}", bm_r, (0, 0, 0), mats["bark_pole"], col, uv=0.8))

    # 4 层顺坡芦苇捆茅草顶（高密 68x8 网格塑造自然细碎参差毛边前檐！）
    for ti in range(4):
        bm_t = bmesh.new(); nx_t, ny_t = 68, 8; tgrid = []
        w_t = sx + 0.86
        y_start = -hy - 0.48 + ti * ((sy + 0.50) / 4.2)
        y_end   = min(hy + 0.44, y_start + (sy + 0.84) / 2.15)
        for iy in range(ny_t + 1):
            fy = iy / ny_t; yy = y_start + fy * (y_end - y_start)
            z_base = z_front + ((yy + hy) / sy) * (z_back - z_front) + 0.075 + ti * 0.036
            row = []
            for ix in range(nx_t + 1):
                fx = ix / nx_t; xx = -w_t * 0.5 + fx * w_t
                droop = (-0.065 + rng.uniform(-0.04, 0.025)) if iy == 0 else rng.uniform(-0.010, 0.014)
                yy_jit = yy + (rng.uniform(-0.11, 0.04) if iy == 0 else 0.0)
                row.append(bm_t.verts.new((xx, yy_jit, z_base + droop)))
            tgrid.append(row)
        uv_l = bm_t.loops.layers.uv.verify()
        u_off = ti * 0.43 + 0.17
        for iy in range(ny_t):
            for ix in range(nx_t):
                f = bm_t.faces.new((tgrid[iy][ix], tgrid[iy][ix+1], tgrid[iy+1][ix+1], tgrid[iy+1][ix]))
                for lp in f.loops:
                    lp[uv_l].uv = ((lp.vert.co.x + w_t*0.5) * 0.42 + u_off, (lp.vert.co.y + hy + 0.6) * 0.46)
        bmesh.ops.solidify(bm_t, geom=bm_t.faces[:], thickness=0.085)
        bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces[:])
        mesh_t = bpy.data.meshes.new(f"{name}_Thatch{ti}")
        bm_t.to_mesh(mesh_t); bm_t.free()
        for poly in mesh_t.polygons: poly.use_smooth = True
        th = bpy.data.objects.new(f"{name}_Thatch{ti}", mesh_t)
        th.data.materials.append(mats["thatch"]); col.objects.link(th)
        apply_weathering(th, strength=0.020, subdiv=1); att(th)

    # 120 根极细暗金前檐垂草须（仅沿前檐垂挂，半径 4mm，彻底告别白火柴棍！）
    bm_fr = bmesh.new()
    for fi in range(120):
        fx = rng.uniform(-hx - 0.38, hx + 0.38)
        fy = -hy - 0.44 + rng.uniform(-0.06, 0.10)
        fz = z_front + ((fy + hy) / sy) * (z_back - z_front) + rng.uniform(0.02, 0.14)
        flen = rng.uniform(0.14, 0.28)
        p0 = Vector((fx, fy, fz))
        p1 = Vector((fx + rng.uniform(-0.04, 0.04), fy - flen * 0.75, fz - flen * 0.55))
        dv = p1 - p0; rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        bmesh.ops.create_cone(bm_fr, cap_ends=True, segments=4, radius1=0.0055, radius2=0.002, depth=dv.length,
                              matrix=Matrix.Translation((p0+p1)*0.5) @ rq.to_matrix().to_4x4())
    att(lib.finalize(f"{name}_EaveFringe", bm_fr, (0, 0, 0), mats["thatch_fringe"], col, uv=1.0))

    # 3 根旧灰褐细竹/木压风杆贴在草面之上
    for pi, py_frac in enumerate((0.14, 0.50, 0.84)):
        yy = -hy - 0.22 + py_frac * (sy + 0.36)
        zz = z_front + ((yy + hy) / sy) * (z_back - z_front) + 0.22 + pi * 0.015
        wp = lib.add_cyl(f"{name}_WindPole_{pi}", 0, 0, -hx - 0.36, hx + 0.36, 0.020, 0.017, 7, mats["bark_pole_light"], col)
        if wp: wp.location = (0, yy, zz); wp.rotation_euler = (0, math.pi*0.5, rng.uniform(-0.02, 0.02)); att(wp)
    return p


# ==============================================================================
# 写实周代双匠人 v4（真实沙褐粗麻褶皱衣料 + 自然微躬侧姿 + 完整 3/4 轮廓！）
# ==============================================================================
def _add_sculpted_head(name, parent, loc, rot_eul, mats, col, style='master'):
    hp = bpy.data.objects.new(f"{name}_HeadPivot", None)
    hp.location = loc; hp.rotation_euler = rot_eul; hp.parent = parent; col.objects.link(hp)

    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=14, radius=0.095)
    for v in bm.verts:
        v.co.z *= 1.18; v.co.x *= 0.86
        if v.co.z < -0.02:
            v.co.x *= 0.78
            if v.co.y < 0: v.co.y *= 1.06
        if v.co.y < -0.05 and 0.01 < v.co.z < 0.045:
            v.co.y -= 0.012
    hd = lib.finalize(f"{name}_Cranium", bm, (0, 0, 0), mats["skin"], col, smooth=True); hd.parent = hp
    bm_n = bmesh.new(); bmesh.ops.create_cone(bm_n, cap_ends=True, segments=8, radius1=0.017, radius2=0.008, depth=0.044)
    no = lib.finalize(f"{name}_Nose", bm_n, (0, -0.092, -0.008), mats["skin"], col, smooth=True, rot=(math.radians(-18), 0, 0)); no.parent = hp
    for sx in (-0.084, 0.084):
        bm_e = bmesh.new(); bmesh.ops.create_uvsphere(bm_e, u_segments=8, v_segments=6, radius=0.019)
        for v in bm_e.verts: v.co.x *= 0.45; v.co.z *= 1.35
        eo = lib.finalize(f"{name}_Ear_{sx:.2f}", bm_e, (sx, 0.005, -0.005), mats["skin"], col, smooth=True); eo.parent = hp

    if style == 'master':
        # 贴合下颌的暗褐络腮短须（绝非挂在下巴上的圆球！）
        bm_b = bmesh.new(); bmesh.ops.create_cone(bm_b, cap_ends=True, segments=12, radius1=0.018, radius2=0.056, depth=0.082)
        for v in bm_b.verts: v.co.y *= 0.58; v.co.x *= 0.92
        bd = lib.finalize(f"{name}_Beard", bm_b, (0, -0.056, -0.088), mats["hair_dark"], col, smooth=True, rot=(math.radians(16), 0, 0)); bd.parent = hp
        bm_w = bmesh.new(); bmesh.ops.create_uvsphere(bm_w, u_segments=20, v_segments=12, radius=0.104)
        for v in bm_w.verts:
            v.co.z *= 0.90; v.co.y *= 1.12
            if v.co.z < 0.012: v.co.z = 0.012 + 0.016 * math.sin(v.co.x * 20.0)
        wr = lib.finalize(f"{name}_Turban", bm_w, (0, 0.010, 0.036), mats["cloth_wrap"], col, smooth=True); wr.parent = hp
        apply_weathering(wr, strength=0.010, subdiv=1, tex=get_cloth_disp())
        tail = lib.add_box(f"{name}_WrapTail", -0.030, 0.030, 0.08, 0.16, -0.05, 0.05, mats["cloth_wrap"], col, bevel=0.012)
        tail.parent = hp
    else:
        bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=16, v_segments=10, radius=0.099)
        for v in bm_h.verts:
            if v.co.z < 0.01: v.co.z = 0.01
            v.co.y *= 1.06
        hr = lib.finalize(f"{name}_Hair", bm_h, (0, 0.008, 0.024), mats["hair_dark"], col, smooth=True); hr.parent = hp
        band = lib.add_cyl(f"{name}_Headband", 0, 0.005, 0.028, 0.060, 0.101, 0.102, 16, mats["cloth_wrap"], col); band.parent = hp
        knot = lib.add_cyl(f"{name}_TopKnot", 0, 0.030, 0.098, 0.160, 0.036, 0.026, 10, mats["hair_dark"], col); knot.parent = hp
    return hp


def _add_draped_robe_torso(name, parent, p_bot, p_top, rx_b, ry_b, rx_t, ry_t, mat, col, seed=1):
    dv = p_top - p_bot; h = dv.length
    rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bm = bmesh.new(); segs = 28; rings = 16; rvs = []
    for ir in range(rings + 1):
        t = ir / rings
        # 自然圆润溜肩（顶部平滑收敛，彻底告别方肩木偶！）
        sh_round = math.sin(min(1.0, (1.0 - t) * 4.5) * math.pi * 0.5) if t > 0.78 else 1.0
        waist_pinch = 1.0 - 0.12 * math.sin(t * math.pi)
        rx = (rx_b + (rx_t - rx_b) * t) * waist_pinch * (0.42 + 0.58 * sh_round)
        ry = (ry_b + (ry_t - ry_b) * t) * waist_pinch * (0.48 + 0.52 * sh_round)
        z = (t - 0.5) * h
        rv = []
        for s in range(segs):
            a = s * math.tau / segs
            fold = 1.0 + 0.072 * math.sin(a * 7.0 + seed) * (1.0 - 0.30 * t) + 0.042 * math.cos(a * 13.0 - t * 3.5)
            rv.append(bm.verts.new((math.cos(a) * rx * fold, math.sin(a) * ry * fold, z)))
        rvs.append(rv)
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rvs[ir][s], rvs[ir][sn], rvs[ir+1][sn], rvs[ir+1][s]))
    vb = bm.verts.new((0, 0, -h*0.5)); vt = bm.verts.new((0, 0, h*0.5))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((vb, rvs[0][sn], rvs[0][s])); bm.faces.new((vt, rvs[-1][s], rvs[-1][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.transform(bm, matrix=Matrix.Translation((p_bot + p_top) * 0.5) @ rq.to_matrix().to_4x4(), verts=bm.verts[:])
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, uv=2.4, smooth=True)
    apply_weathering(obj, strength=0.016, subdiv=1, tex=get_cloth_disp())
    obj.parent = parent
    return obj


def _add_draped_limb(name, parent, p0, p1, r0, r1, mat, col, fold_amp=0.068, cloth=True):
    dv = p1 - p0; h = max(0.03, dv.length)
    rq = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bm = bmesh.new(); segs = 16; rings = 9; rvs = []
    for ir in range(rings + 1):
        t = ir / rings
        # 端点柔和收圆，关节过渡顺滑无硬棱
        cap = 0.86 + 0.14 * math.sin(t * math.pi)
        r = (r0 + (r1 - r0) * t) * cap
        z = (t - 0.5) * h
        rv = []
        for s in range(segs):
            a = s * math.tau / segs
            fold = 1.0 + fold_amp * math.sin(a * 5.0 + t * 7.0)
            rv.append(bm.verts.new((math.cos(a) * r * fold, math.sin(a) * r * fold, z)))
        rvs.append(rv)
    for ir in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rvs[ir][s], rvs[ir][sn], rvs[ir+1][sn], rvs[ir+1][s]))
    vb = bm.verts.new((0, 0, -h*0.5)); vt = bm.verts.new((0, 0, h*0.5))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((vb, rvs[0][sn], rvs[0][s])); bm.faces.new((vt, rvs[-1][s], rvs[-1][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.transform(bm, matrix=Matrix.Translation((p0 + p1) * 0.5) @ rq.to_matrix().to_4x4(), verts=bm.verts[:])
    o = lib.finalize(name, bm, (0, 0, 0), mat, col, uv=2.4, smooth=True)
    if cloth:
        apply_weathering(o, strength=0.012, subdiv=1, tex=get_cloth_disp())
    o.parent = parent
    return o


def add_sculpted_artisan(name, loc, rot_z, mats, col, pose='seated'):
    p = bpy.data.objects.new(name, None)
    p.location = loc; p.rotation_euler = (0, 0, rot_z); col.objects.link(p)
    mat_r = mats["hemp_robe"]; mat_p = mats["hemp_pants"]; mat_trim = mats["hemp_trim"]

    if pose == 'seated':
        # 坐姿自然微张双腿 + 垂坠裤管 + 脚踝草鞋
        for sx in (-0.15, 0.15):
            _add_draped_limb(f"{name}_Th{sx:.2f}", p, Vector((sx*0.85, 0.04, 0.43)), Vector((sx*1.32, -0.35, 0.41)), 0.105, 0.088, mat_p, col)
            _add_draped_limb(f"{name}_Sh{sx:.2f}", p, Vector((sx*1.32, -0.35, 0.42)), Vector((sx*1.16, -0.36, 0.08)), 0.082, 0.056, mat_p, col)
            _add_draped_limb(f"{name}_Ank{sx:.2f}", p, Vector((sx*1.16, -0.36, 0.10)), Vector((sx*1.16, -0.40, 0.03)), 0.038, 0.036, mats["skin"], col, fold_amp=0.0, cloth=False)
            sandal = lib.add_box(f"{name}_Sand{sx:.2f}", sx*1.16-0.046, sx*1.16+0.046, -0.50, -0.34, 0.0, 0.040, mats["wicker"], col, bevel=0.014)
            sandal.parent = p
        # 自然前躬粗麻深衣上身 + 宽大下摆衣裙垂覆膝上（彻底消除两根孤立圆柱腿！）+ 右衽交领！
        _add_draped_robe_torso(f"{name}_RobeBody", p, Vector((0, 0.06, 0.34)), Vector((0, -0.14, 0.94)), 0.25, 0.21, 0.22, 0.17, mat_r, col, seed=3)
        _add_draped_robe_torso(f"{name}_LapSkirt", p, Vector((0, 0.05, 0.44)), Vector((0, -0.34, 0.42)), 0.26, 0.14, 0.24, 0.12, mat_r, col, seed=17)
        _add_draped_limb(f"{name}_LapelL", p, Vector((-0.09, -0.18, 0.89)), Vector((0.05, -0.19, 0.62)), 0.026, 0.024, mat_trim, col, fold_amp=0.02)
        _add_draped_limb(f"{name}_LapelR", p, Vector(( 0.09, -0.18, 0.89)), Vector((-0.03, -0.19, 0.70)), 0.026, 0.023, mat_trim, col, fold_amp=0.02)
        _add_draped_robe_torso(f"{name}_Sash", p, Vector((0, 0.01, 0.54)), Vector((0, -0.04, 0.61)), 0.23, 0.19, 0.225, 0.185, mat_trim, col, seed=9)
        # 自然溜肩弯臂捧埙修孔（柔和宽袖！）
        _add_draped_limb(f"{name}_UAL", p, Vector((-0.19, -0.09, 0.84)), Vector((-0.24, -0.25, 0.65)), 0.090, 0.078, mat_r, col, fold_amp=0.08)
        _add_draped_limb(f"{name}_FAL", p, Vector((-0.24, -0.25, 0.65)), Vector((-0.11, -0.43, 0.64)), 0.074, 0.052, mat_r, col, fold_amp=0.07)
        _add_draped_limb(f"{name}_UAR", p, Vector(( 0.19, -0.09, 0.84)), Vector(( 0.22, -0.25, 0.67)), 0.090, 0.078, mat_r, col, fold_amp=0.08)
        _add_draped_limb(f"{name}_FAR", p, Vector(( 0.22, -0.25, 0.67)), Vector(( 0.09, -0.42, 0.69)), 0.074, 0.052, mat_r, col, fold_amp=0.07)
        for hx, hy, hz in ((-0.09, -0.45, 0.64), (0.07, -0.44, 0.69)):
            bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=10, v_segments=8, radius=0.040)
            for v in bm_h.verts: v.co.y *= 1.25; v.co.z *= 0.82
            ho = lib.finalize(f"{name}_Hand_{hx:.2f}", bm_h, (hx, hy, hz), mats["skin"], col, smooth=True); ho.parent = p
        _add_draped_limb(f"{name}_Neck", p, Vector((0, -0.12, 0.89)), Vector((0, -0.17, 1.00)), 0.056, 0.052, mats["skin"], col, fold_amp=0.0, cloth=False)
        _add_sculpted_head(name, p, (0.0, -0.20, 1.07), (math.radians(-34), 0, math.radians(-10)), mats, col, style='master')
        xo = add_aaa_zhou_xun(f"{name}_HeldXun", (-0.02, -0.47, 0.61), 0.78, 0.2, mats["xun_terra"], mats, col, tilt=(0.28, 0.08)); xo.parent = p
        _add_draped_limb(f"{name}_Awl", p, Vector((0.07, -0.44, 0.70)), Vector((-0.01, -0.47, 0.85)), 0.008, 0.004, mats["bark_pole_light"], col, fold_amp=0.0, cloth=False)
    else:
        # 蹲姿添柴匠人（清晰 3/4 侧面剪影：全蹲、前倾、执长铁火钳拨弄窑火！）
        for sx in (-0.14, 0.14):
            _add_draped_limb(f"{name}_Th{sx:.2f}", p, Vector((sx, 0.10, 0.34)), Vector((sx*1.12, -0.18, 0.42)), 0.096, 0.084, mat_p, col)
            _add_draped_limb(f"{name}_Sh{sx:.2f}", p, Vector((sx*1.12, -0.18, 0.42)), Vector((sx*1.05, 0.04, 0.06)), 0.078, 0.056, mat_p, col)
            sandal = lib.add_box(f"{name}_Ft{sx:.2f}", sx*1.05-0.045, sx*1.05+0.045, -0.06, 0.10, 0.0, 0.040, mats["wicker"], col, bevel=0.014)
            sandal.parent = p
        _add_draped_robe_torso(f"{name}_Robe", p, Vector((0, 0.12, 0.28)), Vector((0, -0.16, 0.82)), 0.23, 0.19, 0.20, 0.16, mat_r, col, seed=7)
        _add_draped_robe_torso(f"{name}_Sash", p, Vector((0, 0.02, 0.48)), Vector((0, -0.04, 0.54)), 0.215, 0.17, 0.21, 0.165, mat_trim, col, seed=11)
        _add_draped_limb(f"{name}_UAL", p, Vector((-0.18, -0.11, 0.74)), Vector((-0.16, -0.32, 0.54)), 0.082, 0.068, mat_r, col, fold_amp=0.075)
        _add_draped_limb(f"{name}_FAL", p, Vector((-0.16, -0.32, 0.54)), Vector((-0.07, -0.50, 0.45)), 0.066, 0.048, mat_r, col, fold_amp=0.065)
        _add_draped_limb(f"{name}_UAR", p, Vector(( 0.18, -0.11, 0.74)), Vector(( 0.16, -0.33, 0.53)), 0.082, 0.068, mat_r, col, fold_amp=0.075)
        _add_draped_limb(f"{name}_FAR", p, Vector(( 0.16, -0.33, 0.53)), Vector(( 0.06, -0.51, 0.44)), 0.066, 0.048, mat_r, col, fold_amp=0.065)
        for hx, hy, hz in ((-0.06, -0.52, 0.44), (0.05, -0.53, 0.43)):
            bm_h = bmesh.new(); bmesh.ops.create_uvsphere(bm_h, u_segments=10, v_segments=8, radius=0.038)
            ho = lib.finalize(f"{name}_Hand_{hx:.2f}", bm_h, (hx, hy, hz), mats["skin"], col, smooth=True); ho.parent = p
        _add_draped_limb(f"{name}_Neck", p, Vector((0, -0.15, 0.79)), Vector((0, -0.21, 0.88)), 0.056, 0.052, mats["skin"], col, fold_amp=0.0, cloth=False)
        _add_sculpted_head(name, p, (0.0, -0.24, 0.95), (math.radians(-24), 0, 0), mats, col, style='tender')
        for ti in (-0.014, 0.014):
            _add_draped_limb(f"{name}_Tong_{ti:.3f}", p, Vector((ti, -0.42, 0.46)), Vector((ti*1.8, -1.35, 0.18)), 0.010, 0.007, mats["iron_dark"], col, fold_amp=0.0, cloth=False)
    return p


def add_bronze_ding_unlit(name, x, y, z, scale, mats, col):
    """周代绿锈三足青铜鼎（腹部弦纹凸环 + 真镂空双立耳！）"""
    for k in range(3):
        ang = k * math.tau / 3.0 + 0.35
        lib.add_cyl(f"{name}_L{k}", x + math.cos(ang)*0.22*scale, y + math.sin(ang)*0.22*scale,
                    z, z + 0.36*scale, 0.048*scale, 0.075*scale, 10, mats["bronze_patina"], col)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=0.35*scale)
    for v in bm.verts:
        v.co.z *= 0.78
        if v.co.z > 0.19*scale: v.co.z = 0.19*scale
    lib.finalize(f"{name}_B", bm, (x, y, z + 0.48*scale), mats["bronze_patina"], col, uv=0.8, smooth=True)
    # 腹部周代弦纹装饰环 + 折沿口
    lib.add_cyl(f"{name}_Band", x, y, z + 0.52*scale, z + 0.56*scale, 0.362*scale, 0.362*scale, 24, mats["bronze_patina"], col)
    lib.add_cyl(f"{name}_R", x, y, z + 0.62*scale, z + 0.68*scale, 0.365*scale, 0.388*scale, 24, mats["bronze_patina"], col)
    # 镂空双立耳（门字形双柱加顶梁！）
    for sx in (-0.33*scale, 0.33*scale):
        for dy in (-0.045*scale, 0.045*scale):
            lib.add_box(f"{name}_Ep_{sx:.2f}_{dy:.2f}", x+sx-0.022*scale, x+sx+0.022*scale, y+dy-0.018*scale, y+dy+0.018*scale,
                        z+0.66*scale, z+0.88*scale, mats["bronze_patina"], col, bevel=0.006)
        lib.add_box(f"{name}_Et_{sx:.2f}", x+sx-0.024*scale, x+sx+0.024*scale, y-0.062*scale, y+0.062*scale,
                    z+0.84*scale, z+0.90*scale, mats["bronze_patina"], col, bevel=0.008)


def add_small_charcoal_brazier(name, x, y, z, mats, col, col_l):
    """三足生铁炭火盆（立体焦黑炭块堆 + 缝隙暗红火光，告别发光白饼！）"""
    rng = random.Random(505)
    for k in range(3):
        ang = k * math.tau / 3.0
        lib.add_cyl(f"{name}_Leg{k}", x+math.cos(ang)*0.20, y+math.sin(ang)*0.20, z, z+0.25, 0.020, 0.026, 6, mats["iron_dark"], col)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=0.30)
    for v in bm.verts:
        v.co.z *= 0.44
        if v.co.z > 0.055: v.co.z = 0.055
    lib.finalize(f"{name}_Pan", bm, (x, y, z + 0.27), mats["iron_dark"], col, smooth=True)
    # 底层暗红炽炭 + 上层 14 块不规则焦黑木炭块
    lib.add_cyl(f"{name}_Bed", x, y, z + 0.24, z + 0.30, 0.24, 0.21, 14, mats["embers_brazier"], col)
    bm_c = bmesh.new()
    for ci in range(14):
        ang = rng.uniform(0, math.tau); rr = rng.uniform(0.0, 0.17)
        cx_c = x + math.cos(ang) * rr; cy_c = y + math.sin(ang) * rr; cz_c = z + 0.30 + (0.04 if rr < 0.08 else 0.01)
        m = Matrix.Translation((cx_c, cy_c, cz_c)) @ Matrix.Rotation(rng.uniform(0, 3.14), 4, 'Z') @ Matrix.Diagonal((rng.uniform(0.035, 0.065), rng.uniform(0.028, 0.048), rng.uniform(0.022, 0.036), 1.0))
        bmesh.ops.create_icosphere(bm_c, subdivisions=1, radius=1.0, matrix=m)
    lib.finalize(f"{name}_CharcoalChunks", bm_c, (0, 0, 0), mats["embers_brazier"], col)
    add_wispy_fire_cluster(f"{name}_Flm", x, y, z + 0.31, 0.32, mats, col)
    add_safe_point_light(f"L_{name}", (x, y, z + 0.56), 34.0, (1.0, 0.36, 0.05), 0.18, col_l)
    add_feathered_ash_patch(f"{name}_Ash", (x, y, z), 0.68, mats["ash_decal"], col)


def _erode_top_ruin(obj, seed=1, amp=0.52):
    if not obj or obj.type != 'MESH': return
    me = obj.data
    z_max = max(v.co.z for v in me.vertices)
    for v in me.vertices:
        if v.co.z > z_max - 0.85:
            dip = (math.sin(v.co.x * 0.85 + seed) * 0.55 + math.cos(v.co.x * 2.1 - seed * 1.7) * 0.45)
            v.co.z -= max(0.0, dip * amp + 0.12)
    me.update()


def add_distant_zhou_rampart(mats, col):
    """右上远景残破周代夯土城垣 v5（风化崩塌起伏顶线 + 左端收于河岸孤树之右，留出苍茫雾天呼吸感！）"""
    p = bpy.data.objects.new("Distant_ZhouRampartV5", None)
    p.location = (13.0, 34.0, 3.3); p.rotation_euler = (0, 0, math.radians(-22.0))
    col.objects.link(p)

    segs = [
        ( -8.5, -2.2, 2.3, 0.45),
        ( -2.5,  4.2, 3.0, 0.50),
        (  3.8, 10.6, 3.6, 0.54),
        ( 10.2, 18.5, 4.2, 0.58),
        ( 17.8, 26.5, 4.7, 0.62),
    ]
    for i, (x0, x1, h, tap) in enumerate(segs):
        w = lib.add_tapered_terrace(f"Rampart_Seg_{i}", x0, x1, -1.8, 1.8, -3.2, h, tap, mats["rammed_earth"], col, uv=0.35)
        apply_weathering(w, strength=0.30, subdiv=2, tex=get_wall_disp())
        _erode_top_ruin(w, seed=i*3 + 1, amp=0.55); w.parent = p
        n_mer = max(2, int((x1 - x0) / 2.4))
        for mi in range(n_mer):
            mx = x0 + 0.5 + mi * ((x1 - x0 - 1.0) / max(1, n_mer))
            if (i + mi) % 2 == 1:
                continue
            ml = lib.add_tapered_terrace(f"Rampart_Mer_{i}_{mi}", mx, mx + 1.25, -1.25, -0.35, h - 0.35, h + 0.55, 0.25, mats["rammed_earth"], col, uv=0.35)
            apply_weathering(ml, strength=0.16, subdiv=1); ml.parent = p

    for idx_b, (bx, bw, bh) in enumerate(((-2.0, 3.8, 3.8), (8.2, 4.6, 4.8), (19.2, 5.2, 5.8))):
        b = lib.add_tapered_terrace(f"Rampart_Bastion_{bx:.0f}", bx - bw*0.5, bx + bw*0.5, -2.9, 2.0, -3.2, bh, 0.72, mats["rammed_earth"], col, uv=0.35)
        apply_weathering(b, strength=0.34, subdiv=2, tex=get_wall_disp())
        _erode_top_ruin(b, seed=idx_b*5 + 9, amp=0.62); b.parent = p


def scatter_courtyard_micro_debris(mats, col):
    rng = random.Random(909)
    bm_peb = bmesh.new()
    bm_shd = bmesh.new()
    for _ in range(90):
        px = rng.uniform(-2.8, 3.0); py = rng.uniform(-3.6, 2.3)
        pz = z02_terrain_z(px, py)
        if pz > 0.35: continue
        r = rng.uniform(0.016, 0.044)
        m = Matrix.Translation((px, py, pz + r * 0.32)) @ Matrix.Diagonal((r * rng.uniform(0.8, 1.4), r * rng.uniform(0.8, 1.3), r * 0.52, 1.0))
        bmesh.ops.create_icosphere(bm_peb, subdivisions=1, radius=1.0, matrix=m)
    for _ in range(32):
        px = rng.uniform(-2.6, 2.8); py = rng.uniform(-3.3, 1.6)
        pz = z02_terrain_z(px, py)
        if pz > 0.25: continue
        s = rng.uniform(0.032, 0.068)
        m = Matrix.Translation((px, py, pz + 0.011)) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z') @ Matrix.Diagonal((s, s * 0.7, 0.011, 1.0))
        bmesh.ops.create_cube(bm_shd, size=1.0, matrix=m)
    lib.finalize("Courtyard_Pebbles", bm_peb, (0, 0, 0), mats["stone"], col, uv=2.0)
    lib.finalize("Courtyard_ClayShards", bm_shd, (0, 0, 0), mats["xun_terra"], col, uv=2.0)


# ==============================================================================
# 主场景组装：Z02 陶埙补器人破窑小院 v4
# ==============================================================================
def build_Z02_v4():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()
    mats = det.add_extra_materials(mats)

    mats["pit_earth"]       = make_pit_earth_shader()
    mats["kiln_mud"]        = make_kiln_cracked_mud()
    mats["thatch"]          = make_thatch_mat()
    mats["thatch_fringe"]   = make_simple_mat("Z02_ThatchFringe", (0.20, 0.16, 0.10, 1.0), rough=0.94, spec=0.06)
    mats["rammed_earth"]    = make_distant_rampart_mat()
    mats["river"]           = make_calm_misty_river()
    mats["wispy_flame"]     = make_wispy_flame()
    mats["embers_kiln"]     = make_glowing_embers(9.5, threshold=0.52)
    mats["embers_brazier"]  = make_glowing_embers(7.5, threshold=0.64)
    mats["embers_soft"]     = make_glowing_embers(4.5, threshold=0.58)
    mats["ash_decal"]       = make_feathered_ash_decal()
    mats["kiln_smoke"]      = make_vol_woodsmoke("Z02_KilnSmokeV5", (0.82, 0.86, 0.90), dens=0.45)
    mats["kiln_smoke_thin"] = make_vol_woodsmoke("Z02_KilnSmokeThinV5", (0.84, 0.88, 0.92), dens=0.28)
    mats["kiln_brick"]      = lib._make_photo_pbr("Z02_KilnBrick", "castle_brick_07", uv_scale=1.45, sat=0.45, val=0.26, tint=(0.56,0.46,0.38,1.0), rough_bias=0.20, norm_str=1.35)
    mats["stone"]           = lib._make_photo_pbr("Z02_MossyStone", "mossy_stone_wall", uv_scale=0.85, sat=0.36, val=0.58, tint=(0.74,0.75,0.72,1.0), rough_bias=0.12, norm_str=1.35, add_moss=False)
    mats["bark_pole"]       = lib._make_photo_pbr("Z02_BarkPole", "moss_wood", uv_scale=1.25, sat=0.36, val=0.40, tint=(0.68,0.60,0.50,1.0), rough_bias=0.20, norm_str=1.40)
    mats["bark_pole_light"] = lib._make_photo_pbr("Z02_BarkPoleLight", "weathered_brown_planks", uv_scale=1.4, sat=0.34, val=0.46, tint=(0.74,0.66,0.54,1.0), rough_bias=0.22, norm_str=1.25)
    mats["charcoal_wood"]   = make_simple_mat("Z02_CharcoalWood", (0.035, 0.032, 0.030, 1.0), rough=0.95, spec=0.05)
    mats["planks"]          = lib._make_photo_pbr("Z02_Planks", "weathered_brown_planks", uv_scale=1.2, sat=0.42, val=0.48, tint=(0.76,0.66,0.54,1.0), rough_bias=0.18, norm_str=1.25)
    mats["wicker"]          = lib._make_photo_pbr("Z02_WickerV4", "reed_roof_04", uv_scale=3.2, sat=0.62, val=0.56, tint=(0.82,0.66,0.44,1.0), rough_bias=0.20, norm_str=1.45, add_streaks=False)
    # 提亮周代青铜绿锈（清晰古朴青绿铜锈，绝不发黑！）
    mats["bronze_patina"]   = lib._make_photo_pbr("Z02_BronzePatinaV4", "green_metal_rust", uv_scale=1.35, sat=0.72, val=0.58, tint=(0.48,0.82,0.66,1.0), rough_bias=0.06, norm_str=1.25)
    mats["iron_dark"]       = lib._make_photo_pbr("Z02_DarkIron", "rust_coarse_01", uv_scale=1.4, sat=0.24, val=0.22, tint=(0.44,0.42,0.40,1.0), rough_bias=0.10, norm_str=1.10)
    mats["pot_dark"]        = lib._make_photo_pbr("Z02_DarkPottery", "brown_mud_02", uv_scale=1.8, sat=0.44, val=0.30, tint=(0.60,0.48,0.38,1.0), rough_bias=0.02, norm_str=0.45, add_streaks=False)
    mats["pot_terra"]       = lib._make_photo_pbr("Z02_TerraDish", "clay_plaster", uv_scale=2.0, sat=0.72, val=0.64, tint=(0.86,0.52,0.34,1.0), rough_bias=0.10, norm_str=0.45, add_streaks=False)

    # 线性空间精准压实的真实周代旧麻布色调（深暖沙褐麻袍 / 暗褐麻裤 / 尘旧米黄头巾与抹布！）
    mats["hemp_robe"]       = make_woven_hemp_mat("Z02_HempRobeV5",  (0.115, 0.088, 0.056), (0.062, 0.048, 0.030))
    mats["hemp_pants"]      = make_woven_hemp_mat("Z02_HempPantsV5", (0.072, 0.056, 0.038), (0.040, 0.032, 0.022))
    mats["hemp_trim"]       = make_woven_hemp_mat("Z02_HempTrimV5",  (0.048, 0.038, 0.026), (0.028, 0.022, 0.015))
    mats["cloth_wrap"]      = make_woven_hemp_mat("Z02_ClothWrapV5", (0.195, 0.168, 0.125), (0.120, 0.100, 0.074))
    mats["rag_dirty"]       = make_woven_hemp_mat("Z02_DirtyRagV5",  (0.145, 0.118, 0.082), (0.085, 0.068, 0.046))
    mats["skin"]            = make_weathered_skin_mat()
    mats["hair_dark"]       = make_simple_mat("Z02_HairDark", (0.032, 0.028, 0.026, 1.0), rough=0.84, spec=0.14)
    mats["hair_gray"]       = make_simple_mat("Z02_HairGray", (0.10, 0.092, 0.085, 1.0), rough=0.88, spec=0.12)
    mats["slip_water"]      = make_simple_mat("Z02_SlipWater", (0.20, 0.14, 0.10, 1.0), rough=0.05, spec=0.55)

    mats["xun_buff"]  = make_xun_clay_mat("Z02_XunBuff",  (0.92, 0.82, 0.66), val=0.86, rough=0.68)
    mats["xun_terra"] = make_xun_clay_mat("Z02_XunTerra", (0.94, 0.56, 0.38), val=0.80, rough=0.60)
    mats["xun_brown"] = make_xun_clay_mat("Z02_XunBrown", (0.68, 0.48, 0.34), val=0.68, rough=0.58)
    mats["xun_gray"]  = make_xun_clay_mat("Z02_XunGray",  (0.42, 0.41, 0.39), val=0.50, rough=0.64)
    xun_mats = [mats["xun_buff"], mats["xun_terra"], mats["xun_brown"], mats["xun_gray"]]

    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    scene.cycles.transparent_max_bounces = 10
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 1.6
    scene.cycles.volume_max_steps = 64
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    setup_z02_lighting_and_comp(scene)

    col      = make_col("Z02_Architecture")
    col_prp  = make_col("Z02_XunAndProps")
    col_nat  = make_col("Z02_CC0_Nature")
    col_l    = make_col("Z02_Lights")
    col_tmpl = make_col("Z02_Templates_Hidden")
    col_tmpl.hide_render = True; col_tmpl.hide_viewport = True

    t_mrock  = load_gltf_template("rock_moss_set_01", col_tmpl, center_single=True)
    t_bould  = load_gltf_template("boulder_01", col_tmpl)
    t_grass  = load_gltf_template("grass_medium_01", col_tmpl, center_single=True, foliage_sat=0.50, foliage_tint=(0.82, 0.78, 0.58, 1.0))
    t_reed   = load_gltf_template("grass_medium_01", col_tmpl, center_single=True, foliage_sat=0.42, foliage_tint=(0.88, 0.78, 0.52, 1.0))
    t_fern   = load_gltf_template("fern_02", col_tmpl, center_single=True, foliage_sat=0.46, foliage_tint=(0.74, 0.76, 0.54, 1.0))
    t_shrub  = load_gltf_template("shrub_01", col_tmpl, foliage_sat=0.50, foliage_tint=(0.78, 0.78, 0.62, 1.0))
    t_tree1  = load_gltf_template("island_tree_01", col_tmpl, foliage_sat=0.46, foliage_tint=(0.76, 0.80, 0.68, 1.0))
    t_tree2  = load_gltf_template("island_tree_02", col_tmpl, foliage_sat=0.46, foliage_tint=(0.76, 0.80, 0.68, 1.0))
    t_tree_s = load_gltf_template("tree_small_02", col_tmpl, foliage_sat=0.46, foliage_tint=(0.78, 0.82, 0.70, 1.0))

    # 1. 高密地形 + 零黑边雾河 + 远景残破夯土城垣 + 地面微碎石陶片
    add_z02_terrain(mats, col)
    add_z02_river_surface(mats, col)
    add_distant_zhou_rampart(mats, col)
    scatter_courtyard_micro_debris(mats, col_prp)

    # 2. 核心建筑：破土窑（rot_z=-28°）+ 顺坡芦苇毛边茅草窑棚
    add_beehive_pottery_kiln("Hero_PotteryKiln", 1.25, 1.38, math.radians(-28.0), mats, col, col_l)
    add_kiln_thatch_canopy("Hero_KilnCanopy", 1.18, 1.50, 4.30, 3.22, 2.24, 2.74, math.radians(-8.0), mats, col)

    # 3. 两位写实周代匠人（蹲姿添柴匠铁钳直探炉膛火心 + 坐姿修孔老匠侧转朝左微躬低头！）
    add_sculpted_artisan("Artisan_FireTender", (-0.36, 0.56, 0.0), math.radians(96.0), mats, col_prp, pose='crouched')
    add_rustic_wood_stool("Craftsman_Stool", (1.68, -0.92, 0.0), math.radians(-62.0), 0.44, 0.34, 0.42, mats["planks"], col_prp)
    add_sculpted_artisan("Artisan_XunMaster", (1.64, -0.92, 0.0), math.radians(-62.0), mats, col_prp, pose='seated')

    add_rustic_wood_stool("Workbench_Stool", (0.76, -1.52, 0.0), math.radians(-28.0), 0.56, 0.38, 0.40, mats["planks"], col_prp)
    lib.add_cyl("Grinding_StoneSlab", 0.78, -1.51, 0.40, 0.49, 0.21, 0.195, 20, mats["stone"], col_prp)
    mal = lib.add_cyl("Wood_ShaperStick", 0, 0, -0.14, 0.14, 0.017, 0.013, 7, mats["planks"], col_prp)
    if mal: mal.location = (0.88, -1.55, 0.51); mal.rotation_euler = (0, math.pi*0.5, 0.65)
    add_crumpled_cloth_rag("Ground_ClothRag", (0.28, -1.94, 0.005), mats["rag_dirty"], col_prp)
    spn = lib.add_cyl("Ground_ClaySpoon", 0, 0, -0.11, 0.11, 0.010, 0.008, 6, mats["pot_dark"], col_prp)
    if spn: spn.location = (0.58, -2.18, 0.016); spn.rotation_euler = (0, math.pi*0.5, 0.35)

    # 4. 左侧双段原木挡土墙 + 左中 5 级手工石阶
    add_log_retaining_wall("RetainWall_LeftFront", (-3.25, -2.45), (-2.95, -0.45), 0.0, 1.18, mats, col, seed=11)
    add_log_retaining_wall("RetainWall_LeftBack",  (-2.25,  1.25), (-1.10,  2.45), 0.0, 1.28, mats, col, seed=22)
    for si in range(5):
        sx = -2.30 - si * 0.36; sy = 0.08 + si * 0.24; sz = 0.08 + si * 0.24
        lib.add_box(f"PitStep_{si}", sx - 0.35, sx + 0.35, sy - 0.36, sy + 0.36, sz - 0.12, sz + 0.04, mats["stone"], col, bevel=0.035)

    # 5. 双排原木麻绳晾埙架（58 枚四色带音孔周代陶埙）
    add_rustic_xun_rack("XunRack_ForeLeft", (-2.08, -1.88, 0.0), math.radians(-38.0), 1.65, 0.68, [0.46, 0.94], xun_mats, mats, col_prp, seed=101)
    add_rustic_xun_rack("XunRack_BackLeft", (-1.52,  1.42, 0.0), math.radians(16.0),  1.52, 0.42, [0.40, 0.82, 1.24], xun_mats, mats, col_prp, seed=202)

    # 6. 院中绿锈青铜三足鼎（左移避开添柴匠！）+ 立体焦炭火盆
    add_bronze_ding_unlit("Center_BronzeDing", -1.04, -0.22, 0.0, 0.96, mats, col_prp)
    add_small_charcoal_brazier("Center_CharcoalBrazier", -0.06, -0.88, 0.0, mats, col_prp, col_l)

    # 7. 全套编织竹筐、宽口陶盆、泥浆水碗与周代鼓腹陶罐（全部 100% 完整收进前景黄金构图内！）
    rng = random.Random(404)
    add_woven_wicker_basket("Left_XunBasket", (-0.88, -1.86, 0.0), 0.24, 0.35, 0.24, mats["wicker"], col_prp)
    for ki in range(10):
        ang = ki * 0.65; r = 0.05 + (ki % 3) * 0.08
        add_aaa_zhou_xun(f"LBaskXun_{ki}", (-0.88 + math.cos(ang)*r, -1.86 + math.sin(ang)*r, 0.13 + (ki//6)*0.07),
                         rng.uniform(0.76, 0.96), rng.uniform(0, math.tau), xun_mats[ki % 4], mats, col_prp, tilt=(rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)))
    add_turned_clay_bowl("Left_DarkBowl", (-0.36, -2.24, 0.0), 0.12, 0.22, 0.13, mats["pot_dark"], col_prp)
    add_turned_clay_jar("Left_RearVat",  (-2.25, -1.12, 0.0), 1.25, mats["pot_dark"], col_prp)
    add_turned_clay_jar("Mid_RearJar1",  (-0.55,  1.45, 0.0), 1.08, mats["pot_dark"], col_prp)
    add_turned_clay_jar("Mid_RearJar2",  (-0.88,  0.65, 0.0), 0.82, mats["pot_dark"], col_prp)
    add_turned_clay_bowl("BackRack_Bowl", (-1.40, 0.72, 0.0), 0.11, 0.20, 0.11, mats["pot_dark"], col_prp)

    add_turned_clay_bowl("Right_XunDish", (1.72, -2.12, 0.0), 0.28, 0.43, 0.14, mats["pot_terra"], col_prp)
    for ki in range(12):
        ang = ki * 0.58; r = 0.05 + (ki % 3) * 0.105
        add_aaa_zhou_xun(f"RDishXun_{ki}", (1.72 + math.cos(ang)*r, -2.12 + math.sin(ang)*r, 0.07 + (ki//7)*0.06),
                         rng.uniform(0.78, 1.02), rng.uniform(0, math.tau), xun_mats[ki % 3], mats, col_prp, tilt=(rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)))
    add_turned_clay_bowl("Right_SlipBowl", (1.02, -2.18, 0.0), 0.12, 0.21, 0.12, mats["pot_dark"], col_prp)
    lib.add_cyl("Right_SlipWater", 1.02, -2.18, 0.05, 0.10, 0.16, 0.17, 16, mats["slip_water"], col_prp)
    add_turned_clay_jar("Right_WaterJar", (2.42, -1.85, 0.0), 1.02, mats["pot_dark"], col_prp)
    add_woven_wicker_basket("Right_TallBasket", (2.82, -1.12, 0.0), 0.22, 0.34, 0.48, mats["wicker"], col_prp)
    for ki in range(9):
        ang = ki * 0.72; r = 0.04 + (ki % 3) * 0.07
        add_aaa_zhou_xun(f"RTallXun_{ki}", (2.82 + math.cos(ang)*r, -1.12 + math.sin(ang)*r, 0.38),
                         rng.uniform(0.74, 0.92), rng.uniform(0, math.tau), xun_mats[ki % 4], mats, col_prp, tilt=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4)))

    # 8. 窑右侧成垛劈柴 + 靠右土壁长木杆 + 河岸小路陶罐与散落陶埙
    for row in range(6):
        n_c = 6 - row // 2
        for ci in range(n_c):
            lx = 2.48 + ci * 0.155 + (row % 2) * 0.07; lz = 0.075 + row * 0.135
            lg = lib.add_cyl(f"FirewoodR_{row}_{ci}", 0, 0, -0.44, 0.44, rng.uniform(0.058, 0.078), rng.uniform(0.054, 0.072), 7, mats["bark_pole"], col_prp)
            if lg: lg.location = (lx, 0.42 + rng.uniform(-0.04, 0.04), lz); lg.rotation_euler = (math.pi*0.5, 0, math.radians(-22) + rng.uniform(-0.06, 0.06))
    for row in range(4):
        for ci in range(5):
            lg = lib.add_cyl(f"FirewoodL_{row}_{ci}", 0, 0, -0.34, 0.34, 0.060, 0.052, 6, mats["bark_pole"], col_prp)
            if lg: lg.location = (0.12 + ci*0.125, 2.02, 0.07 + row*0.115); lg.rotation_euler = (0, math.pi*0.5, math.radians(15))
    for pi in range(6):
        pl = lib.add_cyl(f"LeaningPole_{pi}", 3.18 + pi*0.14, 0.25 - pi*0.24, 0.0, 2.75 + rng.uniform(-0.3, 0.4), 0.046, 0.034, 7, mats["bark_pole"], col_prp)
        if pl: pl.rotation_euler = (math.radians(-12), math.radians(18 + pi*1.5), 0)

    path_z = z02_terrain_z(-3.45, 3.65)
    add_turned_clay_jar("Path_ClayJar", (-3.45, 3.65, path_z - 0.03), 0.90, mats["pot_dark"], col_prp)
    for ui, (ux, uy) in enumerate(((-3.78, 3.15), (-3.50, 2.95), (-3.18, 3.05))):
        add_aaa_zhou_xun(f"PathXun_{ui}", (ux, uy, z02_terrain_z(ux, uy) - 0.01), 0.78, ui*1.2, xun_mats[ui % 4], mats, col_prp, tilt=(0.2, 0.1))

    # 9. 左右下角自然框景扁灰石 + 雾河古树 + 河岸芦苇 + 后坡黄土崖顶枯草冠！
    rock_pool = [t for t in (t_mrock, t_bould) if t[0]]
    if rock_pool:
        for idx, (rx, ry, sz) in enumerate(((-2.75, -3.15, 0.95), (-1.58, -3.55, 0.82), (2.98, -2.35, 1.05))):
            place_cc0(rock_pool[idx % len(rock_pool)], f"PitRimRock_{idx}", (rx, ry, z02_terrain_z(rx, ry) - 0.22),
                      target_size=sz, rot_z=rng.uniform(0, math.tau), scale_xyz=(1.2, 1.0, 0.55), col=col_nat)

    tree_pool = [t for t in (t_tree1, t_tree2, t_tree_s) if t[0]]
    if tree_pool:
        for idx, (tmpl, tx, ty, sz, rz) in enumerate((
            (t_tree2, -16.5,  5.5, 14.5, 0.4),
            (t_tree1, -14.8, 12.5, 13.8, 2.1),
            (t_tree2, -13.0, 21.0, 13.0, 1.1),
            (t_tree2,  -2.4, 24.5, 11.5, 1.8),
            (t_tree1, -18.5, 29.0, 14.5, 2.8),
            (t_tree_s, -7.8, 32.0, 11.0, 0.9),
            (t_tree1, -13.5, 41.0, 14.0, 3.2),
            (t_tree2,  -1.2, 38.0, 11.2, 0.5),
            (t_tree1, -21.5,  8.5, 15.5, 1.5),
        )):
            tz = max(0.35, z02_terrain_z(tx, ty) - 0.45)
            place_cc0(tmpl if tmpl[0] else tree_pool[0], f"RiverTree_{idx}", (tx, ty, tz), target_size=sz, rot_z=rz, col=col_nat)

    if t_reed[0]:
        for gi in range(56):
            gy = rng.uniform(-1.5, 32.0)
            rcx = z02_river_cx(gy); rhw = z02_river_hw(gy)
            side = -1 if (gi % 2 == 0) else 1
            rx = rcx + side * (rhw + rng.uniform(-0.25, 0.95))
            if rx > -4.6 and gy < 6.0: continue
            rz = max(0.60, z02_terrain_z(rx, gy) - 0.06)
            place_cc0(t_reed, f"RiverReed_{gi}", (rx, gy, rz),
                      target_size=rng.uniform(1.05, 1.85), rot_z=rng.uniform(0, math.tau),
                      scale_xyz=(0.72, 0.72, rng.uniform(1.5, 2.4)), col=col_nat)

    # 后坡黄土崖顶密植自然野草冠与低矮灌丛（135 丛连续覆盖崖顶，彻底消灭光滑泥坡感！）
    if t_grass[0]:
        for ci in range(135):
            cx_g = rng.uniform(-3.6, 10.5); cy_g = rng.uniform(3.9, 13.8)
            cz_g = z02_terrain_z(cx_g, cy_g)
            tmpl_g = t_reed if (ci % 4 == 0 and t_reed[0]) else t_grass
            place_cc0(tmpl_g, f"CliffCrownGrass_{ci}", (cx_g, cy_g, cz_g - 0.08),
                      target_size=rng.uniform(0.85, 1.65), rot_z=rng.uniform(0, math.tau),
                      scale_xyz=(1.1, 1.1, rng.uniform(0.9, 1.45)), col=col_nat)
        if t_shrub[0]:
            for si in range(7):
                sx_g = rng.uniform(-2.0, 9.5); sy_g = rng.uniform(8.5, 16.0)
                place_cc0(t_shrub, f"CliffShrub_{si}", (sx_g, sy_g, z02_terrain_z(sx_g, sy_g) - 0.15),
                          target_size=rng.uniform(1.1, 1.7), rot_z=rng.uniform(0, math.tau), col=col_nat)
        placed = 0
        for _ in range(360):
            if placed >= 88: break
            gx = rng.uniform(-14.0, 10.5); gy = rng.uniform(-3.6, 20.0)
            if -3.6 < gx < 3.6 and -6.8 < gy < 3.4: continue
            if abs(gx - z02_river_cx(gy)) < z02_river_hw(gy) + 0.55: continue
            gz = z02_terrain_z(gx, gy)
            if gz < 0.85: continue
            use_fern = (placed % 6 == 0 and t_fern[0] and gy > 3.8)
            place_cc0(t_fern if use_fern else t_grass, f"BankGrass_{placed}", (gx, gy, gz - 0.05),
                      target_size=rng.uniform(0.55, 1.10), rot_z=rng.uniform(0, math.tau), col=col_nat)
            placed += 1

    # 10. 【1:1 概念原画黄金天际线 23.6mm 俯视机位 v5！】
    # 完整收入右上苍白天空下的残破周代夯土城垣与女墙 + 左上蜿蜒雾河古树 + 前景双竹筐/空陶碗/红陶盘/双晾埙架与双匠！
    cd = bpy.data.cameras.new("Cam_Z02_V5")
    cd.lens = 23.6
    cd.clip_start = 0.15
    cd.clip_end = 500.0
    co = bpy.data.objects.new("Cam_Z02_V5", cd)
    co.location = Vector((-2.56, -6.52, 3.30))
    co.rotation_euler = (Vector((0.22, 2.70, 1.12)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(co)
    scene.camera = co

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(ZONES_DIR, "Z02_陶埙补器人破窑小院.blend")
    jpg_path   = os.path.join(ZONES_DIR, "Z02_陶埙补器人破窑小院.jpg")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z02 v5 Photoreal 1:1 Kiln Courtyard rendered: {jpg_path}")


if __name__ == "__main__":
    build_Z02_v4()
