# -*- coding: utf-8 -*-
"""
Z06 露天铜矿与烧炭黑窑群 · v2 电影级 3A 写实 1:1 重建版
完全按 Z01 v15 / Z05 v2 电影级写实标准全面重做：
1. 【24mm 高位俯瞰三级台地矿场 + 苍茫远山雾岚】：
   - 前景湿润泥泞碎矿坪（水洼反光、孔雀石绿碎矿粉尘带、原木护坡挡土墙、两大辐条木推车、木拖斗、选矿木台）；
   - 中景双巨型青石圆碾盘（绿矿粉床+直立石磙+石水槽）+ 右中木杠杆碎矿架与长青石砸矿砧 + 左右重型挑檐茅草选矿木棚；
   - 中层石木护坡台地之上 6 座重度龟裂熏黑泥坯烧炭圆顶土窑（砖石拱门、跃动柴火余烬、滚滚无噪点有机浓烟、粗树皮劈柴垛、焦黑炭堆、青铜鼎与铁炭盆）；
   - 顶层绵延全画幅（X=-48..+48m 绝不断边）周代夯土女墙大城垣、双扇高大木栅城门、冒烟竖炉与远山林雾！
2. 【零塑料感 / 零悬空 / 零烟雾噪点】：
   - 全材质世界空间 BOX 投影 2K 实拍 PBR + AO 缝隙压暗；
   - 全部局部点光与火焰网格 `visible_volume_scatter = False`，全部烟雾团 `visible_shadow = False, visible_glossy = False`；
   - 15 名关节弯折、麻衣贴合、动作各异的周代采矿/推碾/砸矿/烧炭工匠。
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


def apply_weathering(obj, strength=0.04, subdiv=2, tex_name="Z06_ClayDisp", ttype='CLOUDS', scale=0.25):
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


# ==============================================================================
# 1. 阴云矿山工业氛围光照 + Mist 远景雾气 + Fog Glow 合成
# ==============================================================================
def setup_z06_lighting_and_comp(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z06_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.25

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(155.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.18
        hsv.inputs["Value"].default_value = 0.88
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.35
        tint.inputs[7].default_value = (0.64, 0.68, 0.67, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.64, 0.68, 0.67, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 主阴天斜射漫射日光（雕塑出城墙凹凸与土窑体块）
    sd = bpy.data.lights.new("Z06_OvercastSun", type='SUN')
    sd.energy = 1.45
    sd.angle = math.radians(24.0)
    sd.color = (0.94, 0.93, 0.89)
    so = bpy.data.objects.new("Z06_OvercastSun", sd)
    so.rotation_euler = (math.radians(46.0), math.radians(-18.0), math.radians(32.0))
    scene.collection.objects.link(so)

    # Cycles 渲染设置（零火萤、高速 OptiX 128 samples）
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
    scene.view_settings.exposure = 0.06

    # Blender 5.1 Mist Pass + 苍茫工业薄雾 + 窑火微辉光
    vl = scene.view_layers[0]
    vl.use_pass_mist = True
    scene.world.mist_settings.use_mist = True
    scene.world.mist_settings.start = 24.0
    scene.world.mist_settings.depth = 78.0
    scene.world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z06_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    scene.compositing_node_group = ng
    cnt = ng.nodes
    cl = ng.links
    rl = cnt.new("CompositorNodeRLayers")
    out_n = cnt.new("NodeGroupOutput")

    # 远山与城墙冷灰工业雾气混合
    mist_mul = cnt.new("ShaderNodeMath")
    mist_mul.operation = 'MULTIPLY'
    mist_mul.inputs[1].default_value = 0.42
    cl.new(rl.outputs["Mist"], mist_mul.inputs[0])

    mist_mix = cnt.new("ShaderNodeMix")
    mist_mix.data_type = 'RGBA'
    mist_mix.inputs[7].default_value = (0.64, 0.68, 0.67, 1.0)
    cl.new(mist_mul.outputs["Value"], mist_mix.inputs["Factor"])
    cl.new(rl.outputs["Image"], mist_mix.inputs[6])

    final_out = mist_mix.outputs[2]
    try:
        glare = cnt.new("CompositorNodeGlare")
        if "Type" in glare.inputs: glare.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in glare.inputs: glare.inputs["Threshold"].default_value = 1.40
        if "Strength" in glare.inputs: glare.inputs["Strength"].default_value = 0.28
        if "Size" in glare.inputs: glare.inputs["Size"].default_value = 0.65
        cl.new(mist_mix.outputs[2], glare.inputs["Image"])
        final_out = glare.outputs["Image"]
    except Exception:
        pass
    cl.new(final_out, out_n.inputs["Image"])


# ==============================================================================
# 2. 世界空间 BOX 投影 2K 实拍 PBR 材质库（Z06 专属精调）
# ==============================================================================
def make_wet_quarry_ground_mat():
    """矿场湿润泥地（brown_mud_02 + brown_mud_rocks_01 + 水洼镜面湿带 + 局部孔雀石绿碎矿粉尘染绿！）"""
    m = bpy.data.materials.new("Z06_WetQuarryMud")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.48
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Scale"].default_value = (0.42, 0.42, 0.42)
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(geom.outputs["Position"], mp1.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], mp2.inputs["Vector"])

    d_md = os.path.join(lib.TEX_AAA, "brown_mud_02")
    d_mr = os.path.join(lib.TEX_AAA, "brown_mud_rocks_01")
    a_m = _add_box_tex(nt, os.path.join(d_md, "Diffuse.jpg"), 'sRGB', mp1.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(d_mr, "Diffuse.jpg"), 'sRGB', mp2.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.50
    nt.links.new(a_m.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.50
    hsv.inputs["Value"].default_value = 0.52
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85
    tint.inputs[7].default_value = (0.74, 0.63, 0.48, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 高海拔/中层窑坪处叠加炭灰熏黑（Y > 8.5）
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    mr_soot = nt.nodes.new("ShaderNodeMapRange")
    mr_soot.clamp = True
    mr_soot.inputs["From Min"].default_value = 7.5
    mr_soot.inputs["From Max"].default_value = 14.5
    mr_soot.inputs["To Min"].default_value = 0.0
    mr_soot.inputs["To Max"].default_value = 0.45
    nt.links.new(sep_p.outputs["Y"], mr_soot.inputs["Value"])
    mix_soot = nt.nodes.new("ShaderNodeMix")
    mix_soot.data_type = 'RGBA'
    mix_soot.inputs[7].default_value = (0.045, 0.042, 0.038, 1.0)
    nt.links.new(mr_soot.outputs["Result"], mix_soot.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_soot.inputs[6])

    # 泥泞车辙雨水洼反光（光滑暗区 vs 粗糙干泥）
    mp_p = nt.nodes.new("ShaderNodeMapping")
    mp_p.inputs["Scale"].default_value = (0.35, 0.22, 1.0)
    nt.links.new(geom.outputs["Position"], mp_p.inputs["Vector"])
    ns_p = nt.nodes.new("ShaderNodeTexNoise")
    ns_p.inputs["Scale"].default_value = 0.95
    ns_p.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_p.outputs["Vector"], ns_p.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.36
    cr_r.color_ramp.elements[0].color = (0.14, 0.14, 0.14, 1.0)
    cr_r.color_ramp.elements[1].position = 0.54
    cr_r.color_ramp.elements[1].color = (0.88, 0.88, 0.88, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    cr_d = nt.nodes.new("ShaderNodeValToRGB")
    cr_d.color_ramp.elements[0].position = 0.36
    cr_d.color_ramp.elements[0].color = (0.56, 0.55, 0.52, 1.0)
    cr_d.color_ramp.elements[1].position = 0.54
    cr_d.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_d.inputs["Fac"])
    mix_p = nt.nodes.new("ShaderNodeMix")
    mix_p.data_type = 'RGBA'
    mix_p.blend_type = 'MULTIPLY'
    mix_p.inputs["Factor"].default_value = 0.88
    nt.links.new(mix_soot.outputs[2], mix_p.inputs[6])
    nt.links.new(cr_d.outputs["Color"], mix_p.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_p.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.65
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_loess_cliff_mat():
    """黄土断崖与矿坑土坡（sandstone_cracks + brown_mud_rocks_01 + 崖顶青苔与崖底潮暗）"""
    m = bpy.data.materials.new("Z06_LoessCliff")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bsdf.inputs["Roughness"].default_value = 0.94
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.36, 0.36, 0.48)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    d_mr = os.path.join(lib.TEX_AAA, "brown_mud_rocks_01")
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(d_mr, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.48
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.56
    hsv.inputs["Value"].default_value = 0.56
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85
    tint.inputs[7].default_value = (0.76, 0.60, 0.42, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 坡面法向朝上仅局部斑驳叠加枯黄荒草苔藓（噪点调制，绝不成条状草坪！）
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    mr_up = nt.nodes.new("ShaderNodeMapRange")
    mr_up.clamp = True
    mr_up.inputs["From Min"].default_value = 0.70
    mr_up.inputs["From Max"].default_value = 0.94
    nt.links.new(sep_n.outputs["Z"], mr_up.inputs["Value"])
    ns_m = nt.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 0.55
    ns_m.inputs["Detail"].default_value = 4.0
    nt.links.new(geom.outputs["Position"], ns_m.inputs["Vector"])
    mul_m = nt.nodes.new("ShaderNodeMath")
    mul_m.operation = 'MULTIPLY'
    nt.links.new(mr_up.outputs["Result"], mul_m.inputs[0])
    nt.links.new(ns_m.outputs["Fac"], mul_m.inputs[1])
    mul_m2 = nt.nodes.new("ShaderNodeMath")
    mul_m2.operation = 'MULTIPLY'
    mul_m2.inputs[1].default_value = 0.42
    nt.links.new(mul_m.outputs["Value"], mul_m2.inputs[0])
    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = 'RGBA'
    mix_moss.inputs[7].default_value = (0.16, 0.16, 0.10, 1.0)
    nt.links.new(mul_m2.outputs["Value"], mix_moss.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_moss.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.8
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
    bp.inputs["Strength"].default_value = 1.25
    bp.inputs["Distance"].default_value = 0.08
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_rammed_earth_wall_mat():
    """巍峨周代夯土大城垣（明显水平夯层纹理 + 竖向雨水冲刷沟壑 + AO 压暗）"""
    m = bpy.data.materials.new("Z06_ZhouCityWall")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.93
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.28, 0.28, 0.44)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.40
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_c.outputs["Color"], mix0.inputs[7])

    # 水平版筑夯层
    mp_str = nt.nodes.new("ShaderNodeMapping")
    mp_str.inputs["Scale"].default_value = (0.04, 0.04, 2.4)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise")
    ns_str.inputs["Scale"].default_value = 1.5
    ns_str.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.26
    cr_str.color_ramp.elements[0].color = (0.56, 0.45, 0.32, 1.0)
    cr_str.color_ramp.elements[1].position = 0.74
    cr_str.color_ramp.elements[1].color = (1.02, 0.88, 0.68, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    # 竖向雨水黑渍条纹
    mp_rain = nt.nodes.new("ShaderNodeMapping")
    mp_rain.inputs["Scale"].default_value = (0.65, 0.65, 0.08)
    nt.links.new(geom.outputs["Position"], mp_rain.inputs["Vector"])
    ns_rain = nt.nodes.new("ShaderNodeTexNoise")
    ns_rain.inputs["Scale"].default_value = 1.8
    ns_rain.inputs["Detail"].default_value = 5.0
    nt.links.new(mp_rain.outputs["Vector"], ns_rain.inputs["Vector"])
    cr_rain = nt.nodes.new("ShaderNodeValToRGB")
    cr_rain.color_ramp.elements[0].position = 0.34
    cr_rain.color_ramp.elements[0].color = (0.68, 0.65, 0.60, 1.0)
    cr_rain.color_ramp.elements[1].position = 0.62
    cr_rain.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_rain.outputs["Fac"], cr_rain.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.62
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6])
    nt.links.new(cr_str.outputs["Color"], mix_c.inputs[7])

    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = 'RGBA'
    mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.72
    nt.links.new(mix_c.outputs[2], mix_r.inputs[6])
    nt.links.new(cr_rain.outputs["Color"], mix_r.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.8
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_r.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 0.90
    b1.inputs["Distance"].default_value = 0.08
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = 0.65
    b2.inputs["Distance"].default_value = 0.05
    nt.links.new(ns_str.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_kiln_dome_mat():
    """重度龟裂熏黑烧炭土窑壳（clay_plaster + sandstone_cracks 裂纹 + 窑顶烟孔与窑口炭烟熏黑渐变！）"""
    m = bpy.data.materials.new("Z06_CrackedKilnMud")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.94
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    d_ss = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(d_ss, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.55
    nt.links.new(a_c.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_s.outputs["Color"], mix0.inputs[7])

    # 细微自然泥坯干裂纹（极细发丝裂缝，绝非卡通长颈鹿网格！）
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 3.8
    nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])
    cr_v = nt.nodes.new("ShaderNodeValToRGB")
    cr_v.color_ramp.elements[0].position = 0.004
    cr_v.color_ramp.elements[0].color = (0.48, 0.42, 0.35, 1.0)
    cr_v.color_ramp.elements[1].position = 0.022
    cr_v.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], cr_v.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.46
    hsv.inputs["Value"].default_value = 0.62
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.82
    tint.inputs[7].default_value = (0.76, 0.64, 0.48, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    mix_cr = nt.nodes.new("ShaderNodeMix")
    mix_cr.data_type = 'RGBA'
    mix_cr.blend_type = 'MULTIPLY'
    mix_cr.inputs["Factor"].default_value = 0.42
    nt.links.new(tint.outputs[2], mix_cr.inputs[6])
    nt.links.new(cr_v.outputs["Color"], mix_cr.inputs[7])

    # 局部 Object 坐标系顶部（Z > 1.7m）烟熏焦黑！
    sep_o = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep_o.inputs["Vector"])
    mr_top = nt.nodes.new("ShaderNodeMapRange")
    mr_top.clamp = True
    mr_top.inputs["From Min"].default_value = 0.72
    mr_top.inputs["From Max"].default_value = 0.96
    mr_top.inputs["To Min"].default_value = 0.0
    mr_top.inputs["To Max"].default_value = 0.86
    nt.links.new(sep_o.outputs["Z"], mr_top.inputs["Value"])

    mix_soot = nt.nodes.new("ShaderNodeMix")
    mix_soot.data_type = 'RGBA'
    mix_soot.inputs[7].default_value = (0.032, 0.028, 0.025, 1.0)
    nt.links.new(mr_top.outputs["Result"], mix_soot.inputs["Factor"])
    nt.links.new(mix_cr.outputs[2], mix_soot.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.2
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_soot.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 1.20
    b1.inputs["Distance"].default_value = 0.06
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = 1.35
    b2.inputs["Distance"].default_value = 0.04
    nt.links.new(cr_v.outputs["Color"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_stone_masonry_mat(name="Z06_MossyStone", val=0.58, mossy=0.32):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28
    bsdf.inputs["Roughness"].default_value = 0.88
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_st = os.path.join(lib.TEX_AAA, "mossy_stone_wall")
    d_rk = os.path.join(lib.TEX_AAA, "rock_face_03")
    a_s = _add_box_tex(nt, os.path.join(d_st, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_r = _add_box_tex(nt, os.path.join(d_rk, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 1.0 - mossy
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.42
    hsv.inputs["Value"].default_value = val
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.05
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_malachite_ore_mat(name="Z06_MalachiteOre", bright=1.0):
    """写实原生孔雀石铜矿石（暗青灰围岩 + 饱和孔雀石绿氧化矿脉 + 晶体微闪粗糙度变化，绝非低模薄荷绿塑料！）"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.44
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_rk = os.path.join(lib.TEX_AAA, "rock_face_03")
    a_r = _add_box_tex(nt, os.path.join(d_rk, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    # 孔雀石绿与灰褐围岩交错分布（自然矿石斑块）
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30
    cr.color_ramp.elements[0].color = (0.042, 0.056, 0.048, 1.0)     # 暗青灰基岩
    e1 = cr.color_ramp.elements.new(0.52)
    e1.color = (0.055 * bright, 0.195 * bright, 0.125 * bright, 1.0)  # 深孔雀石翠绿
    cr.color_ramp.elements[2].position = 0.78
    cr.color_ramp.elements[2].color = (0.145 * bright, 0.36 * bright, 0.255 * bright, 1.0)  # 浅粉青氧化铜锈
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = 'RGBA'
    mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.55
    nt.links.new(cr.outputs["Color"], mix_r.inputs[6])
    nt.links.new(a_r.outputs["Color"], mix_r.inputs[7])

    # 提亮回补偿（避免 multiply 后过暗）
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 1.15
    hsv.inputs["Value"].default_value = 1.42
    nt.links.new(mix_r.outputs[2], hsv.inputs["Color"])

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

    # 矿物晶面微闪（Roughness 0.42~0.86）
    mr_r = nt.nodes.new("ShaderNodeMapRange")
    mr_r.inputs["From Min"].default_value = 0.30
    mr_r.inputs["From Max"].default_value = 0.78
    mr_r.inputs["To Min"].default_value = 0.86
    mr_r.inputs["To Max"].default_value = 0.44
    nt.links.new(ns.outputs["Fac"], mr_r.inputs["Value"])
    nt.links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_r.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.35
    bp.inputs["Distance"].default_value = 0.035
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_charcoal_mat():
    """焦黑木炭（深炭黑带木纹裂隙微光泽 + 少许白灰）"""
    m = bpy.data.materials.new("Z06_Charcoal")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.36
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.8, 1.8, 1.8)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_wd = os.path.join(lib.TEX_AAA, "rough_wood")
    a_w = _add_box_tex(nt, os.path.join(d_wd, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.12
    hsv.inputs["Value"].default_value = 0.11
    nt.links.new(a_w.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.62
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_w.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.15
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wood_mat(name="Z06_RoughTimber", folder="rough_wood", val=0.42, sat=0.55, tint_rgb=(0.76, 0.64, 0.50)):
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
    d_w = os.path.join(lib.TEX_AAA, folder)
    a_w = _add_box_tex(nt, os.path.join(d_w, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(a_w.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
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
    """真实芦苇茅草屋顶（reed_roof_04 顺坡纹理 + 无缝世界噪点扰动 + 厚重压暗）"""
    m = bpy.data.materials.new("Z06_ReedThatch")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.94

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

    d_rd = os.path.join(lib.TEX_AAA, "reed_roof_04")
    a_r = nt.nodes.new("ShaderNodeTexImage")
    a_r.image = lib.load_img(os.path.join(d_rd, "Diffuse.jpg"), 'sRGB')
    nt.links.new(mp.outputs["Vector"], a_r.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.46
    hsv.inputs["Value"].default_value = 0.94
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.65
    tint.inputs[7].default_value = (0.94, 0.84, 0.66, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.75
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
    bp.inputs["Strength"].default_value = 1.45
    bp.inputs["Distance"].default_value = 0.048
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wicker_mat():
    m = make_wood_mat("Z06_Wicker", folder="reed_roof_04", val=0.48, sat=0.58, tint_rgb=(0.82, 0.66, 0.44))
    return m


def make_fire_mat(name="Z06_KilnFire", strength=26.0, col_core=(1.0, 0.46, 0.08)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (0.72, 0.14, 0.01, 1.0)
    cr.color_ramp.elements[1].position = 0.76
    cr.color_ramp.elements[1].color = (*col_core, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_smoke_vol_mat(name="Z06_SmokeVol", col=(0.56, 0.58, 0.59), density=0.68):
    """有机柔边无噪点窑烟体积（3D 球形径向柔和衰减 + 多重 FBM 云朵扰动）"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*col, 1.0)
    pv.inputs["Anisotropy"].default_value = 0.42

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # 球形径向梯度确保边缘彻底柔和无硬切边
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'QUADRATIC_SPHERE'
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"])
    nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.42
    ns.inputs["Detail"].default_value = 3.5
    ns.inputs["Roughness"].default_value = 0.55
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


def make_cloth_mat(name, base_rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.94
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.8, 2.8, 2.8)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    d_cl = os.path.join(lib.TEX_AAA, "clay_plaster")
    a_c = _add_box_tex(nt, os.path.join(d_cl, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.45
    mix_c.inputs[6].default_value = (*base_rgb, 1.0)
    nt.links.new(a_c.outputs["Color"], mix_c.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_c.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_distant_hill_mat():
    m = bpy.data.materials.new("Z06_DistantMistyHill")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.17, 0.14, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["Specular IOR Level"].default_value = 0.08
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ==============================================================================
# 3. 三级台地地形函数 & 真实矿场地形网格
# ==============================================================================
def quarry_z(x, y):
    """三层精确台地高度函数（下层碎矿坪 0.0m -> 中层土窑台地 1.65m -> 顶层城垣台地 4.90m -> 远山坡）"""
    # 前景左下略抬高的放矿石台（被原木挡墙围合）
    z = 0.0
    if y < 7.2:
        # 轻微泥地车辙起伏
        z = 0.06 * math.sin(x * 0.45) * math.cos(y * 0.38) + 0.04 * math.sin(x * 1.1 + y * 0.7)
        if x < -5.8 and y < -3.2:
            # 左前矿石台（高出地面 ~0.78m）
            t = max(0.0, min(1.0, (-5.8 - x) / 0.8)) * max(0.0, min(1.0, (-3.2 - y) / 0.8))
            z += 0.78 * t
    elif y < 8.4:
        t = (y - 7.2) / 1.2
        t = t * t * (3.0 - 2.0 * t)
        z = 1.65 * t
    elif y < 15.6:
        z = 1.65 + 0.05 * math.sin(x * 0.35 + y * 0.5)
    elif y < 18.2:
        # 陡峭侵蚀黄土断崖（中层窑坪 -> 顶层台地）
        t = (y - 15.6) / 2.6
        t = t * t * (3.0 - 2.0 * t)
        z = 1.65 + (4.90 - 1.65) * t + 0.18 * math.sin(x * 0.75) * math.sin(t * math.pi)
    elif y < 38.0:
        z = 4.90 + 0.08 * math.sin(x * 0.25)
    else:
        # 城墙背后的远山丘陵（彻底封死天际线，不再露出惨白空背景）
        dy = y - 38.0
        z = 4.90 + dy * 0.38 + 3.2 * math.sin(x * 0.07 + 0.8) + 2.0 * math.cos(x * 0.14)
    return z


def build_terraced_terrain(col, mat_ground, mat_cliff, mat_hill):
    # 主矿场三维台地网格（X=-42..42, Y=-18..40）
    nx, ny = 140, 100
    bm = bmesh.new()
    verts = []
    for iy in range(ny + 1):
        y = -18.0 + (58.0 * iy / ny)
        row = []
        for ix in range(nx + 1):
            x = -42.0 + (84.0 * ix / nx)
            z = quarry_z(x, y)
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    bm.verts.ensure_lookup_table()
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))
            y_mid = -18.0 + 58.0 * (iy + 0.5) / ny
            # 黄土断崖段使用 Cliff 材质（Y=15.0..18.8），其余用湿泥地材质
            f.material_index = 1 if (15.0 <= y_mid <= 18.8) else 0
            f.smooth = True

    mesh = bpy.data.meshes.new("Z06_QuarryTerrain")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Z06_QuarryTerrain", mesh)
    obj.data.materials.append(mat_ground)
    obj.data.materials.append(mat_cliff)
    col.objects.link(obj)

    # 城墙背后绵延雾山（X=-85..85, Y=38..105）
    bm2 = bmesh.new()
    hnx, hny = 56, 26
    hverts = []
    for iy in range(hny + 1):
        y = 38.0 + 67.0 * iy / hny
        row = []
        for ix in range(hnx + 1):
            x = -85.0 + 170.0 * ix / hnx
            dy = y - 38.0
            # 左门洞背后隐约可见茂密苍翠雾山轮廓
            ridge = 4.6 + dy * 0.28 + 4.8 * math.sin(x * 0.055 + 1.2) + 2.6 * math.cos(x * 0.13 + y * 0.05)
            row.append(bm2.verts.new((x, y, ridge)))
        hverts.append(row)
    for iy in range(hny):
        for ix in range(hnx):
            f = bm2.faces.new((hverts[iy][ix], hverts[iy][ix + 1], hverts[iy + 1][ix + 1], hverts[iy + 1][ix]))
            f.smooth = True
    hm = bpy.data.meshes.new("Z06_DistantMistyHills")
    bm2.to_mesh(hm)
    bm2.free()
    ho = bpy.data.objects.new("Z06_DistantMistyHills", hm)
    ho.data.materials.append(mat_hill)
    col.objects.link(ho)


# ==============================================================================
# 4. 原木护坡挡土墙、石阶与干砌石护壁
# ==============================================================================
def add_cylinder_between(name, p1, p2, r1, r2, mat, col, segs=10):
    v1, v2 = Vector(p1), Vector(p2)
    dv = v2 - v1
    L = dv.length
    if L < 1e-4:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (v1 + v2) * 0.5
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_log_cribbing_wall(name, x0, y0, x1, y1, z_base, height, mat_log, mat_stone, col, rng):
    """写实周代原木护坡挡土墙（横向粗原木层叠 + 竖向打入土中的木桩 + 两侧石墩！）"""
    p0 = Vector((x0, y0, z_base))
    p1 = Vector((x1, y1, z_base))
    dv = p1 - p0
    L = dv.length
    if L < 0.3:
        return
    u = dv.normalized()
    # 沿墙法向（面向摄影机一侧）
    n = Vector((u.y, -u.x, 0.0)).normalized()
    if n.y > 0:
        n = -n

    # 堆叠粗横木
    r_log = 0.115
    rows = max(3, int(height / (r_log * 1.82)))
    for i in range(rows):
        zc = z_base + r_log + i * (r_log * 1.78)
        jit = rng.uniform(-0.025, 0.025)
        add_cylinder_between(
            f"{name}_Log_{i}",
            (x0 + n.x * jit, y0 + n.y * jit, zc),
            (x1 - n.x * jit, y1 - n.y * jit, zc + rng.uniform(-0.02, 0.02)),
            r_log * rng.uniform(0.90, 1.12), r_log * rng.uniform(0.88, 1.10),
            mat_log, col, segs=9
        )

    # 竖向挡木桩（沿墙外侧每隔 1.4m 一根）
    n_stakes = max(2, int(L / 1.45) + 1)
    for k in range(n_stakes):
        t = k / max(1, n_stakes - 1)
        px = x0 + dv.x * t + n.x * (r_log + 0.06)
        py = y0 + dv.y * t + n.y * (r_log + 0.06)
        sh = height + rng.uniform(0.18, 0.38)
        add_cylinder_between(
            f"{name}_Stake_{k}",
            (px, py, z_base - 0.15),
            (px + rng.uniform(-0.03, 0.03), py + rng.uniform(-0.03, 0.03), z_base + sh),
            0.095, 0.075, mat_log, col, segs=8
        )


def build_stone_steps(name, cx, y_bot, y_top, z_bot, z_top, width, n_steps, mat_stone, col, rng):
    """风化青石台阶（带微小沉降倾角与高低错落）"""
    for i in range(n_steps):
        t0 = i / n_steps
        t1 = (i + 1) / n_steps
        yc = y_bot + (y_top - y_bot) * (t0 + t1) * 0.5
        zc = z_bot + (z_top - z_bot) * t1
        step_d = abs(y_top - y_bot) / n_steps + 0.06
        step_h = (z_top - z_bot) / n_steps + 0.12
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(width * rng.uniform(0.98, 1.03), step_d, step_h), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"{name}_S{i}")
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(f"{name}_S{i}", mesh)
        o.location = (cx + rng.uniform(-0.03, 0.03), yc, zc - step_h * 0.5)
        o.rotation_euler = (rng.uniform(-0.015, 0.015), rng.uniform(-0.018, 0.018), rng.uniform(-0.012, 0.012))
        o.data.materials.append(mat_stone)
        apply_weathering(o, strength=0.025, subdiv=2, tex_name="Z06_StepDisp", scale=0.4)
        col.objects.link(o)


def build_retaining_walls_and_stairs(col, mat_log, mat_stone, rng):
    # 1. 中层台地挡土墙（Y=7.6m，中间留出两处青石台阶：X=-3.4m 与 X=3.4m）
    # 基础粗石砌墙体（带风化起伏）
    segs = [(-22.0, -4.6), (-2.2, 2.2), (4.7, 22.0)]
    for idx, (xa, xb) in enumerate(segs):
        w = xb - xa
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(w, 0.95, 1.85), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"MidRetainStone_{idx}")
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(f"MidRetainStone_{idx}", mesh)
        o.location = ((xa + xb) * 0.5, 7.65, 0.85)
        o.data.materials.append(mat_stone)
        apply_weathering(o, strength=0.06, subdiv=2, tex_name="Z06_RetainDisp", scale=0.45)
        col.objects.link(o)
        # 在石墙前缘叠加粗原木护坡排桩（与参考图 1:1 一致！）
        build_log_cribbing_wall(f"MidCribbing_{idx}", xa + 0.15, 7.12, xb - 0.15, 7.12, 0.05, 1.50, mat_log, mat_stone, col, rng)

    # 两段通往窑坪的磨损青石阶
    build_stone_steps("MidSteps_L", -3.4, 6.2, 8.2, 0.0, 1.68, 2.25, 7, mat_stone, col, rng)
    build_stone_steps("MidSteps_R", 3.45, 6.2, 8.2, 0.0, 1.68, 2.45, 7, mat_stone, col, rng)

    # 远左上层大石阶（从窑坪通往顶层城墙平台，X=-13.2, Y=14.8..19.0）
    build_stone_steps("FarUpperSteps", -13.2, 14.4, 18.8, 1.65, 4.92, 2.6, 13, mat_stone, col, rng)

    # 2. 前景左下矿石堆石木护坡矮墙（参考图最左下角的标志性细节！）
    build_log_cribbing_wall("FG_LeftCrib_Front", -11.5, -3.15, -5.85, -3.15, 0.0, 0.85, mat_log, mat_stone, col, rng)
    build_log_cribbing_wall("FG_LeftCrib_Side", -5.85, -3.15, -5.85, -9.2, 0.0, 0.85, mat_log, mat_stone, col, rng)
    # 拐角砌大青石护墩
    for k, (sx, sy, sz, sw, sd, sh) in enumerate([
        (-5.85, -3.15, 0.45, 0.82, 0.82, 0.96),
        (-6.65, -3.15, 0.40, 0.78, 0.65, 0.88),
        (-5.85, -3.95, 0.42, 0.65, 0.82, 0.90),
    ]):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sw, sd, sh), verts=bm.verts)
        m = bpy.data.meshes.new(f"FG_CornerStone_{k}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"FG_CornerStone_{k}", m)
        o.location = (sx, sy, sz)
        o.rotation_euler = (0, 0, rng.uniform(-0.08, 0.08))
        o.data.materials.append(mat_stone)
        apply_weathering(o, strength=0.045, subdiv=2, tex_name="Z06_CornerDisp", scale=0.35)
        col.objects.link(o)


# ==============================================================================
# 5. 巍峨绵延周代夯土大城垣 + 巨大双扇木栅城门 + 远左竖炉（全画幅零断边！）
# ==============================================================================
def build_battered_wall_block(name, p0, p1, z_base, height, thick_bot, thick_top, mat_wall, col, merlons=True, rng=None):
    """带收分（battered slope）与真实锯齿女墙的周代版筑夯土城墙段"""
    v0, v1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    dv = v1 - v0
    L = dv.length
    if L < 0.2:
        return
    u = dv.normalized()
    n = Vector((-u.y, u.x, 0))
    mid = (v0 + v1) * 0.5
    ang = math.atan2(dv.y, dv.x)

    bm = bmesh.new()
    hl = L * 0.5
    tb, tt = thick_bot * 0.5, thick_top * 0.5
    # 梯形截面（底部宽、顶部收分窄）
    b0 = bm.verts.new((-hl, -tb, 0))
    b1 = bm.verts.new((hl, -tb, 0))
    b2 = bm.verts.new((hl, tb, 0))
    b3 = bm.verts.new((-hl, tb, 0))
    t0 = bm.verts.new((-hl, -tt, height))
    t1 = bm.verts.new((hl, -tt, height))
    t2 = bm.verts.new((hl, tt, height))
    t3 = bm.verts.new((-hl, tt, height))
    for quad in [(b0, b1, b2, b3), (t0, t3, t2, t1), (b0, b1, t1, t0), (b1, b2, t2, t1), (b2, b3, t3, t2), (b3, b0, t0, t3)]:
        bm.faces.new(quad)
    # 沿长度和高度细分以便风化起伏
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (mid.x, mid.y, z_base)
    obj.rotation_euler = (0, 0, ang)
    obj.data.materials.append(mat_wall)
    apply_weathering(obj, strength=0.14, subdiv=1, tex_name="Z06_WallDisp", ttype='VORONOI', scale=0.85)
    col.objects.link(obj)

    if merlons:
        # 顶缘内缩女墙（不悬空伸出）
        mw, md, mh = 1.15, 0.72, 1.12
        pitch = 2.05
        n_m = max(1, int((L - 1.0) / pitch))
        for i in range(n_m):
            lx = -hl + 0.9 + i * pitch
            if lx > hl - 0.8:
                break
            bm_m = bmesh.new()
            bmesh.ops.create_cube(bm_m, size=1.0)
            bmesh.ops.scale(bm_m, vec=(mw, md, mh * (rng.uniform(0.92, 1.06) if rng else 1.0)), verts=bm_m.verts)
            mm = bpy.data.meshes.new(f"{name}_Merlon_{i}")
            bm_m.to_mesh(mm)
            bm_m.free()
            mo = bpy.data.objects.new(f"{name}_Merlon_{i}", mm)
            # 局部坐标转世界
            loc_local = Vector((lx, -tt + md * 0.52, height + mh * 0.45))
            loc_world = Matrix.Rotation(ang, 4, 'Z') @ loc_local + Vector((mid.x, mid.y, z_base))
            mo.location = loc_world
            mo.rotation_euler = (0, 0, ang)
            mo.data.materials.append(mat_wall)
            apply_weathering(mo, strength=0.05, subdiv=1, tex_name="Z06_MerlonDisp", scale=0.5)
            col.objects.link(mo)


def build_zhou_city_wall_and_gate(col, mat_wall, mat_timber, mat_stone, mat_fire, mat_smoke_dark, rng):
    z_top = 4.75
    # 左侧城墙延伸到画幅极远左端（X=-52..-18.5，Y=34.5）
    build_battered_wall_block("Wall_FarLeft", (-52.0, 34.5), (-18.5, 34.5), z_top, 6.2, 4.4, 3.2, mat_wall, col, True, rng)
    # 城门左侧马面墩台
    build_battered_wall_block("Bastion_GateL", (-20.0, 33.4), (-16.8, 33.4), z_top, 7.2, 4.8, 3.6, mat_wall, col, True, rng)

    # 高大双扇周代重木栅栏城门（X=-16.8..-12.6, Y=34.5）
    for i in range(13):
        gx = -16.5 + i * 0.31
        gh = 5.4 + (0.45 if (i == 0 or i == 12 or i == 6) else rng.uniform(-0.18, 0.22))
        add_cylinder_between(f"GatePost_{i}", (gx, 34.3, z_top), (gx, 34.3, z_top + gh), 0.11, 0.095, mat_timber, col, 8)
    for hz in [z_top + 1.4, z_top + 3.6, z_top + 4.8]:
        add_cylinder_between(f"GateBar_{hz:.1f}", (-16.7, 34.15, hz), (-12.5, 34.15, hz), 0.10, 0.10, mat_timber, col, 8)

    # 城门右侧城墙衔接段（X=-12.6..-3.0, Y=34.5 -> 转折至主高墙）
    build_battered_wall_block("Wall_MidLeft", (-12.6, 34.5), (-2.2, 33.8), z_top, 6.2, 4.4, 3.2, mat_wall, col, True, rng)
    # 城墙下前缘木栅栏（与参考图中远景木寨一致）
    for i in range(28):
        px = -11.8 + i * 0.38
        py = 29.8 + math.sin(i * 0.2) * 0.15
        add_cylinder_between(f"Palisade_{i}", (px, py, z_top), (px, py, z_top + rng.uniform(1.85, 2.35)), 0.075, 0.055, mat_timber, col, 7)

    # 右侧雄伟主城垣（完整露出锯齿女墙天际线，绝不裁顶！）
    build_battered_wall_block("Wall_HeroMain", (-3.2, 27.6), (52.0, 26.8), z_top, 7.2, 5.2, 3.6, mat_wall, col, True, rng)

    # 4 座巨型突出马面墩台（高低错落，顶部锯齿女墙完整入画！）
    bastions = [
        (-2.8, 0.8, 26.2, 8.2, 5.4, 3.9),
        (5.2, 10.0, 25.8, 9.6, 5.8, 4.2),
        (16.2, 21.5, 25.6, 8.8, 5.6, 4.1),
        (28.5, 34.0, 25.4, 9.4, 5.6, 4.1),
    ]
    for idx, (xa, xb, y_b, bh, tb, tt) in enumerate(bastions):
        build_battered_wall_block(f"HeroBastion_{idx}", (xa, y_b), (xb, y_b), z_top, bh, tb, tt, mat_wall, col, True, rng)

    # 上层平台远左锥形竖式熔铜炉（参考图左上冒黑烟的标志性小高炉！）
    fx, fy, fz = -12.6, 23.0, 4.90
    bm_f = bmesh.new()
    bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=18, radius1=1.35, radius2=0.55, depth=3.1)
    mf = bpy.data.meshes.new("UpperShaftFurnace")
    bm_f.to_mesh(mf)
    bm_f.free()
    fo = bpy.data.objects.new("UpperShaftFurnace", mf)
    fo.location = (fx, fy, fz + 1.55)
    fo.data.materials.append(mat_wall)
    apply_weathering(fo, strength=0.07, subdiv=2, tex_name="Z06_ShaftDisp", scale=0.45)
    col.objects.link(fo)
    # 竖炉火口与炉顶火焰 + 滚滚黑烟
    bm_fl = bmesh.new()
    bmesh.ops.create_icosphere(bm_fl, subdivisions=2, radius=0.38)
    mfl = bpy.data.meshes.new("UpperFurnaceFire")
    bm_fl.to_mesh(mfl)
    bm_fl.free()
    flo = bpy.data.objects.new("UpperFurnaceFire", mfl)
    flo.location = (fx, fy - 1.05, fz + 0.55)
    flo.visible_volume_scatter = False
    flo.data.materials.append(mat_fire)
    col.objects.link(flo)
    add_safe_point_light("UpperFurnaceGlow", (fx, fy - 1.5, fz + 0.8), 800, (1.0, 0.45, 0.12), 0.5, col)
    add_smoke_plume("UpperFurnaceSmoke", (fx, fy, fz + 3.4), height=8.5, drift_x=3.2, drift_y=1.2, base_r=0.9, top_r=2.8, mat_vol=mat_smoke_dark, col=col, rng=rng)


# ==============================================================================
# 6. 有机浓烟柱 + 6 座龟裂泥坯烧炭圆顶土窑（含石拱门、柴火、炭灰、劈柴垛）
# ==============================================================================
def add_smoke_plume(name, origin, height, drift_x, drift_y, base_r, top_r, mat_vol, col, rng, lobes=5):
    """多层交错柔边有机体积烟柱（visible_shadow=False & visible_glossy=False 零黑影零火萤）"""
    ox, oy, oz = origin
    for i in range(lobes):
        t = i / max(1, lobes - 1)
        px = ox + drift_x * (t ** 1.25) + rng.uniform(-0.35, 0.35) * t
        py = oy + drift_y * t + rng.uniform(-0.25, 0.25)
        pz = oz + height * (t ** 0.92)
        rx = base_r + (top_r - base_r) * t
        ry = rx * rng.uniform(0.78, 1.05)
        rz = rx * rng.uniform(1.10, 1.45)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        bmesh.ops.scale(bm, vec=(rx, ry, rz), verts=bm.verts)
        m = bpy.data.meshes.new(f"{name}_L{i}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"{name}_L{i}", m)
        o.location = (px, py, pz)
        o.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 6.28))
        o.visible_shadow = False
        o.visible_glossy = False
        o.data.materials.append(mat_vol)
        col.objects.link(o)


def build_beehive_kiln(name, loc, radius, height, yaw_deg, mat_kiln, mat_stone, mat_charcoal, mat_fire, mat_smoke, col, rng, top_flame=False):
    """电影级写实周代龟裂泥坯烧炭圆顶窑（厚壁拱门+内凹炭膛+跃动柴火+熏黑顶口+滚滚浓烟）"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')

    # 1. 高精圆顶窑体（顶部平口作烟囱，前壁挖深凹拱形窑门）
    bm = bmesh.new()
    segs = 32
    rings = 16
    ring_verts = []
    for ir in range(rings + 1):
        v = ir / rings
        # 饱满浑圆的真实泥坯蜂巢圆顶轮廓（绝非尖顶帐篷！）
        z = v * height
        r = radius * (0.24 + 0.76 * math.cos(v * math.pi * 0.48) ** 0.78)
        if v < 0.14:
            r += radius * 0.04 * (1.0 - v / 0.14)
        row = []
        for iseg in range(segs):
            th = 2.0 * math.pi * iseg / segs
            # 朝前方向（local -Y, th ≈ -pi/2）做拱门内凹！
            lx = r * math.cos(th)
            ly = r * math.sin(th)
            # 窑门区域：ly < 0 且 |lx| < radius*0.36 且 z < height*0.56
            if ly < -r * 0.55 and abs(lx) < radius * 0.36:
                arch_z = height * 0.52 * math.sqrt(max(0.0, 1.0 - (lx / (radius * 0.36)) ** 2))
                if z < arch_z:
                    # 往窑腹深处凹陷进去形成真实的黑洞火膛！
                    ly = -r * 0.15
            # 表面自然手工泥坯高低起伏
            jit = 1.0 + 0.035 * math.sin(th * 5.0 + v * 7.0) + 0.025 * math.cos(th * 9.0 - v * 4.0)
            row.append(bm.verts.new((lx * jit, ly * jit, z)))
        ring_verts.append(row)

    for ir in range(rings):
        for iseg in range(segs):
            nseg = (iseg + 1) % segs
            f = bm.faces.new((ring_verts[ir][iseg], ring_verts[ir][nseg], ring_verts[ir + 1][nseg], ring_verts[ir + 1][iseg]))
            f.smooth = True

    # 顶部烟口向内折边形成真实厚窑壁
    top_inner = []
    r_vent = radius * 0.16
    for iseg in range(segs):
        th = 2.0 * math.pi * iseg / segs
        top_inner.append(bm.verts.new((r_vent * math.cos(th), r_vent * math.sin(th), height - 0.25)))
    for iseg in range(segs):
        nseg = (iseg + 1) % segs
        bm.faces.new((ring_verts[rings][iseg], ring_verts[rings][nseg], top_inner[nseg], top_inner[iseg]))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (cx, cy, cz - 0.08)
    obj.rotation_euler = (0, 0, ang)
    obj.data.materials.append(mat_kiln)
    apply_weathering(obj, strength=0.055, subdiv=1, tex_name="Z06_KilnShellDisp", scale=0.35)
    col.objects.link(obj)

    # 2. 厚重砖石拱门券框（11 块石拱块环绕窑口）
    arch_r = radius * 0.38
    arch_h = height * 0.54
    for k in range(11):
        th = math.pi * k / 10.0
        ax = arch_r * math.cos(th)
        az = arch_h * math.sin(th) + 0.06
        ay = -radius * 0.86 * (1.0 - 0.30 * (az / height))
        bm_a = bmesh.new()
        bmesh.ops.create_cube(bm_a, size=1.0)
        bmesh.ops.scale(bm_a, vec=(0.24, 0.36, 0.22), verts=bm_a.verts)
        ma = bpy.data.meshes.new(f"{name}_Arch_{k}")
        bm_a.to_mesh(ma)
        bm_a.free()
        ao = bpy.data.objects.new(f"{name}_Arch_{k}", ma)
        ao.location = rot_m @ Vector((ax, ay, az)) + Vector((cx, cy, cz))
        ao.rotation_euler = (0.0, th - math.pi * 0.5, ang)
        ao.data.materials.append(mat_stone)
        col.objects.link(ao)

    # 3. 窑膛深处焦黑炭床 + 炽热火焰舌头（visible_volume_scatter=False 防火萤）
    for fidx in range(6):
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=8,
                              radius1=rng.uniform(0.14, 0.26), radius2=0.02, depth=rng.uniform(0.45, 0.88))
        mf = bpy.data.meshes.new(f"{name}_Flame_{fidx}")
        bm_f.to_mesh(mf)
        bm_f.free()
        fo = bpy.data.objects.new(f"{name}_Flame_{fidx}", mf)
        fl_loc = Vector((rng.uniform(-0.28, 0.28), -radius * 0.52 + rng.uniform(-0.18, 0.16), 0.28 + rng.uniform(0.0, 0.20)))
        fo.location = rot_m @ fl_loc + Vector((cx, cy, cz))
        fo.rotation_euler = (rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), rng.uniform(0, 6.28))
        fo.visible_volume_scatter = False
        fo.data.materials.append(mat_fire)
        col.objects.link(fo)

    # 窑口伸出的半焦木柴棒
    for sidx in range(5):
        p_in = rot_m @ Vector((rng.uniform(-0.22, 0.22), -radius * 0.55, 0.14)) + Vector((cx, cy, cz))
        p_out = rot_m @ Vector((rng.uniform(-0.42, 0.42), -radius * 1.15, 0.04)) + Vector((cx, cy, cz))
        add_cylinder_between(f"{name}_FireLog_{sidx}", p_in, p_out, 0.055, 0.048, mat_charcoal, col, 7)

    # 窑口暖橙色柔和跳动火光
    light_p = rot_m @ Vector((0.0, -radius * 1.12, 0.52)) + Vector((cx, cy, cz))
    add_safe_point_light(f"{name}_Glow", light_p, 620.0, (1.0, 0.42, 0.10), 0.40, col)

    # 顶部炭窑火焰（自然低矮橘红余火）
    if top_flame:
        bm_tf = bmesh.new()
        bmesh.ops.create_cone(bm_tf, cap_ends=True, cap_tris=False, segments=10, radius1=0.22, radius2=0.04, depth=0.52)
        mtf = bpy.data.meshes.new(f"{name}_TopFlame")
        bm_tf.to_mesh(mtf)
        bm_tf.free()
        tfo = bpy.data.objects.new(f"{name}_TopFlame", mtf)
        tfo.location = (cx, cy, cz + height + 0.14)
        tfo.visible_volume_scatter = False
        tfo.data.materials.append(mat_fire)
        col.objects.link(tfo)
        add_safe_point_light(f"{name}_TopGlow", (cx, cy, cz + height + 0.42), 340.0, (1.0, 0.40, 0.08), 0.35, col)

    # 窑顶柔和滚滚浓烟（3 团交错减少体素噪点、加速 2x）
    add_smoke_plume(
        f"{name}_Smoke", (cx, cy, cz + height + 0.32),
        height=rng.uniform(4.8, 7.2), drift_x=rng.uniform(1.8, 3.2), drift_y=rng.uniform(0.4, 1.1),
        base_r=0.72, top_r=rng.uniform(2.0, 2.7), mat_vol=mat_smoke, col=col, rng=rng, lobes=3
    )


# ==============================================================================
# 7. 重型周代挑檐茅草选矿木棚（带粗木柱、斜撑、梁檩、真实厚芦苇屋顶！）
# ==============================================================================
def build_thatch_shed(name, loc, width, depth, h_front, h_back, yaw_deg, mat_wood, mat_thatch, mat_stone, col, rng, table=True):
    """绝对杜绝纸片顶：完整木构架（柱础、立柱、额枋、斜撑、椽条、厚实蓬松多层茅草挑檐）"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    hw, hd = width * 0.5, depth * 0.5
    # 6 根立柱（前后各 3 根或 2 根）
    xs = [-hw + 0.22, hw - 0.22] if width < 5.0 else [-hw + 0.22, 0.0, hw - 0.22]
    for ix, px in enumerate(xs):
        for iy, (py, ph) in enumerate([(-hd + 0.22, h_front), (hd - 0.22, h_back)]):
            # 柱础青石块
            bm_s = bmesh.new()
            bmesh.ops.create_cone(bm_s, cap_ends=True, cap_tris=False, segments=8, radius1=0.19, radius2=0.19, depth=0.18)
            ms = bpy.data.meshes.new(f"{name}_Base_{ix}_{iy}")
            bm_s.to_mesh(ms)
            bm_s.free()
            so = bpy.data.objects.new(f"{name}_Base_{ix}_{iy}", ms)
            so.location = to_w(px, py, 0.04)
            so.data.materials.append(mat_stone)
            col.objects.link(so)
            # 粗木柱
            add_cylinder_between(f"{name}_Post_{ix}_{iy}", to_w(px, py, 0.0), to_w(px, py, ph), 0.115, 0.10, mat_wood, col, 9)
            # 斜撑雀替
            if ix == 0:
                add_cylinder_between(f"{name}_BraceX_{ix}_{iy}", to_w(px, py, ph - 0.65), to_w(px + 0.65, py, ph - 0.05), 0.065, 0.06, mat_wood, col, 7)
            elif ix == len(xs) - 1:
                add_cylinder_between(f"{name}_BraceX_{ix}_{iy}", to_w(px, py, ph - 0.65), to_w(px - 0.65, py, ph - 0.05), 0.065, 0.06, mat_wood, col, 7)

    # 前后横梁（额枋）与两侧顺坡大梁
    add_cylinder_between(f"{name}_FrontBeam", to_w(-hw - 0.25, -hd + 0.22, h_front), to_w(hw + 0.25, -hd + 0.22, h_front), 0.11, 0.11, mat_wood, col, 9)
    add_cylinder_between(f"{name}_BackBeam", to_w(-hw - 0.25, hd - 0.22, h_back), to_w(hw + 0.25, hd - 0.22, h_back), 0.11, 0.11, mat_wood, col, 9)

    # 顺坡椽条（精确由前檐终点直连后檐终点，绝不向上穿顶！）
    eave_f = -hd - 0.58
    eave_b = hd + 0.52
    slope = (h_back - h_front) / max(0.5, (hd - 0.22) - (-hd + 0.22))
    zf_eave = h_front + slope * (eave_f - (-hd + 0.22))
    zb_eave = h_back + slope * (eave_b - (hd - 0.22))

    n_raf = max(6, int(width / 0.62) + 1)
    for ir in range(n_raf):
        rx = -hw - 0.35 + (width + 0.70) * ir / (n_raf - 1)
        add_cylinder_between(
            f"{name}_Rafter_{ir}",
            to_w(rx, eave_f, zf_eave + 0.04),
            to_w(rx, eave_b, zb_eave + 0.04),
            0.052, 0.052, mat_wood, col, 7
        )

    # 3 根横向压檩木
    for ip, t_p in enumerate([0.15, 0.50, 0.85]):
        py_p = eave_f + (eave_b - eave_f) * t_p
        pz_p = zf_eave + (zb_eave - zf_eave) * t_p + 0.10
        add_cylinder_between(f"{name}_Purlin_{ip}", to_w(-hw - 0.40, py_p, pz_p), to_w(hw + 0.40, py_p, pz_p), 0.055, 0.055, mat_wood, col, 7)

    # 厚实蓬松多层参差茅草大斜顶（带 UV 顺坡 + 檐口高低参差 + 表面压草横杆！）
    bm_t = bmesh.new()
    uv_layer = bm_t.loops.layers.uv.new("UVMap")
    nx_t, ny_t = 24, 14
    thick = 0.24
    top_v, bot_v = [], []
    w_ov = width + 0.96
    for iy in range(ny_t + 1):
        ty = iy / ny_t
        ly = eave_f + (eave_b - eave_f) * ty
        lz_base = zf_eave + (zb_eave - zf_eave) * ty + 0.14
        tr, br = [], []
        for ix in range(nx_t + 1):
            tx = ix / nx_t
            lx = -w_ov * 0.5 + w_ov * tx
            # 檐口参差不齐的天然芦苇毛边
            eave_jit = rng.uniform(-0.10, 0.10) if (iy == 0 or iy == ny_t) else 0.0
            shag = 0.055 * math.sin(tx * 22.0 + ty * 9.0) + rng.uniform(-0.03, 0.03)
            # 屋顶中央略微拱厚
            crown = thick * (0.72 + 0.35 * math.sin(ty * math.pi))
            tr.append(bm_t.verts.new((lx, ly + eave_jit, lz_base + crown + shag)))
            br.append(bm_t.verts.new((lx, ly + eave_jit * 0.5, lz_base)))
        top_v.append(tr)
        bot_v.append(br)

    def _add_uv_quad(v0, v1, v2, v3, u0, u1, w0, w1):
        f = bm_t.faces.new((v0, v1, v2, v3))
        f.smooth = True
        uvs = [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]
        for lp, uv in zip(f.loops, uvs):
            lp[uv_layer].uv = uv

    for iy in range(ny_t):
        for ix in range(nx_t):
            u0, u1 = ix / nx_t, (ix + 1) / nx_t
            w0, w1 = iy / ny_t, (iy + 1) / ny_t
            _add_uv_quad(top_v[iy][ix], top_v[iy][ix + 1], top_v[iy + 1][ix + 1], top_v[iy + 1][ix], u0, u1, w0, w1)
            _add_uv_quad(bot_v[iy][ix], bot_v[iy + 1][ix], bot_v[iy + 1][ix + 1], bot_v[iy][ix + 1], u0, u1, w0, w1)
    # 封闭厚草檐四周边缘
    for ix in range(nx_t):
        _add_uv_quad(bot_v[0][ix], bot_v[0][ix + 1], top_v[0][ix + 1], top_v[0][ix], 0, 1, 0, 0.2)
        _add_uv_quad(bot_v[ny_t][ix + 1], bot_v[ny_t][ix], top_v[ny_t][ix], top_v[ny_t][ix + 1], 0, 1, 0, 0.2)
    for iy in range(ny_t):
        _add_uv_quad(bot_v[iy + 1][0], bot_v[iy][0], top_v[iy][0], top_v[iy + 1][0], 0, 1, 0, 0.2)
        _add_uv_quad(bot_v[iy][nx_t], bot_v[iy + 1][nx_t], top_v[iy + 1][nx_t], top_v[iy][nx_t], 0, 1, 0, 0.2)

    m_th = bpy.data.meshes.new(f"{name}_ThatchRoof")
    bm_t.to_mesh(m_th)
    bm_t.free()
    o_th = bpy.data.objects.new(f"{name}_ThatchRoof", m_th)
    o_th.location = base
    o_th.rotation_euler = (0, 0, ang)
    o_th.data.materials.append(mat_thatch)
    col.objects.link(o_th)

    # 屋顶压风长木杆
    for ip, t_p in enumerate([0.22, 0.78]):
        py_p = eave_f + (eave_b - eave_f) * t_p
        pz_p = zf_eave + (zb_eave - zf_eave) * t_p + 0.42
        add_cylinder_between(f"{name}_WeightPole_{ip}", to_w(-w_ov * 0.48, py_p, pz_p), to_w(w_ov * 0.48, py_p, pz_p), 0.042, 0.038, mat_wood, col, 7)

    # 棚下粗厚选矿长木桌
    if table:
        tw, td, th = width * 0.56, 1.05, 0.84
        bm_tb = bmesh.new()
        bmesh.ops.create_cube(bm_tb, size=1.0)
        bmesh.ops.scale(bm_tb, vec=(tw, td, 0.10), verts=bm_tb.verts)
        mtb = bpy.data.meshes.new(f"{name}_TableTop")
        bm_tb.to_mesh(mtb)
        bm_tb.free()
        otb = bpy.data.objects.new(f"{name}_TableTop", mtb)
        otb.location = to_w(0.0, 0.0, th)
        otb.rotation_euler = (0, 0, ang)
        otb.data.materials.append(mat_wood)
        col.objects.link(otb)
        for lx in (-tw * 0.42, tw * 0.42):
            for ly in (-td * 0.38, td * 0.38):
                add_cylinder_between(f"{name}_TLeg_{lx:.1f}_{ly:.1f}", to_w(lx, ly, 0.0), to_w(lx, ly, th), 0.055, 0.055, mat_wood, col, 7)


# ==============================================================================
# 8. 矿石堆、碎矿粉尘带、双轮辐条木推车、木拖斗、石碾盘、碎矿砧与劈柴垛
# ==============================================================================
def build_ore_or_charcoal_pile(name, loc, rx, ry, height, n_chunks, mat_pile, col, rng, dust_skirt=False):
    """自然棱角多石块矿堆（底层碎石丘 + 大量大小错落棱角原石块，绝非均匀球体）"""
    cx, cy, cz = loc
    # 1. 底层碎矿粉尘/碎渣丘（所有顶点均按 rx/ry 缩放！杜绝绿飞碟 Bug！）
    if rx >= 0.72:
        bm_b = bmesh.new()
        bmesh.ops.create_icosphere(bm_b, subdivisions=3, radius=1.0)
        for v in bm_b.verts:
            ang = math.atan2(v.co.y, v.co.x)
            r_mod = 1.0 + 0.14 * math.sin(ang * 3.0 + cx) + 0.08 * math.cos(ang * 5.0 - cy)
            v.co.x *= rx * r_mod
            v.co.y *= ry * r_mod
            if v.co.z < 0:
                v.co.z *= 0.06
            else:
                v.co.z *= height * 0.78
        mb = bpy.data.meshes.new(f"{name}_Base")
        bm_b.to_mesh(mb)
        bm_b.free()
        ob = bpy.data.objects.new(f"{name}_Base", mb)
        ob.location = (cx, cy, cz - 0.03)
        ob.data.materials.append(mat_pile)
        apply_weathering(ob, strength=0.05, subdiv=1, tex_name="Z06_PileBaseDisp", scale=0.35)
        col.objects.link(ob)

    # 2. 合并大量不规则棱角矿石块为一个高效网格
    bm = bmesh.new()
    for i in range(n_chunks):
        ang = rng.uniform(0, 6.283)
        rad = rng.random() ** 0.65
        px = math.cos(ang) * rx * rad * 0.96
        py = math.sin(ang) * ry * rad * 0.96
        pz = height * max(0.0, (1.0 - rad * 0.92)) * rng.uniform(0.55, 1.05)
        sz = rng.uniform(0.10, 0.28) * (1.25 - 0.5 * rad)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=sz)
        vs = ret["verts"]
        sx, sy, sz_s = rng.uniform(0.7, 1.35), rng.uniform(0.7, 1.35), rng.uniform(0.55, 1.10)
        rot = Euler((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)), 'XYZ').to_matrix()
        for v in vs:
            # 棱角化扭曲
            p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz_s))
            n_j = 1.0 + 0.22 * math.sin(p.x * 18.0 + i) * math.cos(p.y * 16.0)
            v.co = (rot @ (p * n_j)) + Vector((px, py, pz))
    m = bpy.data.meshes.new(f"{name}_Chunks")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Chunks", m)
    o.location = (cx, cy, cz)
    o.data.materials.append(mat_pile)
    col.objects.link(o)

    # 可选：四周洒落的孔雀石碎矿绿尘带（贴合泥地）
    if dust_skirt:
        bm_d = bmesh.new()
        for k in range(36):
            a = rng.uniform(0, 6.28)
            r = rng.uniform(0.85, 1.65)
            dx = math.cos(a) * rx * r
            dy = math.sin(a) * ry * r
            ret = bmesh.ops.create_icosphere(bm_d, subdivisions=1, radius=rng.uniform(0.04, 0.11))
            for v in ret["verts"]:
                v.co.z *= 0.45
                v.co += Vector((dx, dy, 0.02))
        md = bpy.data.meshes.new(f"{name}_Scatter")
        bm_d.to_mesh(md)
        bm_d.free()
        od = bpy.data.objects.new(f"{name}_Scatter", md)
        od.location = (cx, cy, cz)
        od.data.materials.append(mat_pile)
        col.objects.link(od)


def build_spoked_wheel(name, center, normal_axis, radius, mat_wood, col):
    """写实 10 辐周代木轮（外圈木辋 + 中心车毂 + 10 根车辐）"""
    bm = bmesh.new()
    # 车辋（Torus 近似）
    segs = 24
    ring_r = radius
    tube_r = 0.042
    rings = []
    for i in range(segs):
        th = 2.0 * math.pi * i / segs
        c = Vector((ring_r * math.cos(th), 0.0, ring_r * math.sin(th)))
        rad_dir = Vector((math.cos(th), 0.0, math.sin(th)))
        r_v = []
        for j in range(8):
            ph = 2.0 * math.pi * j / 8
            p = c + rad_dir * (tube_r * math.cos(ph)) + Vector((0.0, tube_r * 1.15 * math.sin(ph), 0.0))
            r_v.append(bm.verts.new(p))
        rings.append(r_v)
    for i in range(segs):
        ni = (i + 1) % segs
        for j in range(8):
            nj = (j + 1) % 8
            f = bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
            f.smooth = True

    # 中心车毂
    ret_h = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.095, radius2=0.095, depth=0.22)
    bmesh.ops.rotate(bm, verts=ret_h["verts"], matrix=Matrix.Rotation(math.pi * 0.5, 3, 'X'))

    # 10 根车辐
    for k in range(10):
        th = 2.0 * math.pi * k / 10.0
        ret_s = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.022, radius2=0.018, depth=ring_r * 1.92)
        bmesh.ops.rotate(bm, verts=ret_s["verts"], matrix=Matrix.Rotation(th, 3, 'Y'))

    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = center
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(Vector(normal_axis).normalized())
    o.data.materials.append(mat_wood)
    col.objects.link(o)
    return o


def build_handcart(name, loc, yaw_deg, mat_wood, mat_cargo, col, rng, is_charcoal=False):
    """标志性前景双轮辐条木手推车（车厢栏板+双把扶手+撑脚+满车孔雀石/木炭！）"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    wheel_r = 0.42
    # 左右双辐条木轮（朝局部 Y 轴为轮轴方向，局部 X 轴为车头/推把方向）
    for sy in (-0.54, 0.54):
        w_n = rot_m @ Vector((0, 1, 0))
        build_spoked_wheel(f"{name}_Wheel_{sy:+.1f}", to_w(0.0, sy, wheel_r), w_n, wheel_r, mat_wood, col)
    # 车轴
    add_cylinder_between(f"{name}_Axle", to_w(0.0, -0.62, wheel_r), to_w(0.0, 0.62, wheel_r), 0.045, 0.045, mat_wood, col, 8)

    # 梯形木板车斗 + 两条长推车扶手
    bed_z = wheel_r + 0.14
    bm = bmesh.new()
    # 底板
    ret = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(1.32, 0.88, 0.06), verts=ret["verts"])
    bmesh.ops.translate(bm, vec=(0.0, 0.0, bed_z), verts=ret["verts"])
    # 四面木栏板
    panels = [
        ((0.0, -0.44, bed_z + 0.24), (1.36, 0.05, 0.46)),
        ((0.0, 0.44, bed_z + 0.24), (1.36, 0.05, 0.46)),
        ((-0.66, 0.0, bed_z + 0.24), (0.05, 0.90, 0.46)),
        ((0.66, 0.0, bed_z + 0.24), (0.05, 0.90, 0.46)),
    ]
    for p_loc, p_sc in panels:
        r2 = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=p_sc, verts=r2["verts"])
        bmesh.ops.translate(bm, vec=p_loc, verts=r2["verts"])
    m = bpy.data.meshes.new(f"{name}_Box")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Box", m)
    o.location = base
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_wood)
    col.objects.link(o)

    # 双长推把（向 +X 伸出）+ 前撑脚
    for sy in (-0.36, 0.36):
        add_cylinder_between(f"{name}_Handle_{sy:+.1f}", to_w(-0.62, sy, bed_z - 0.04), to_w(1.55, sy * 1.15, bed_z + 0.12), 0.036, 0.032, mat_wood, col, 7)
        add_cylinder_between(f"{name}_Stand_{sy:+.1f}", to_w(0.55, sy, bed_z - 0.02), to_w(0.65, sy, 0.02), 0.032, 0.028, mat_wood, col, 7)

    # 满载矿石或截断木炭棒！
    if is_charcoal:
        for k in range(28):
            lx = rng.uniform(-0.52, 0.52)
            ly = rng.uniform(-0.34, 0.34)
            lz = bed_z + rng.uniform(0.18, 0.56)
            p1 = to_w(lx - 0.22, ly + rng.uniform(-0.08, 0.08), lz + rng.uniform(-0.04, 0.04))
            p2 = to_w(lx + 0.22, ly + rng.uniform(-0.08, 0.08), lz + rng.uniform(-0.04, 0.04))
            add_cylinder_between(f"{name}_Char_{k}", p1, p2, rng.uniform(0.035, 0.058), rng.uniform(0.032, 0.055), mat_cargo, col, 7)
    else:
        build_ore_or_charcoal_pile(f"{name}_OreLoad", to_w(0.0, 0.0, bed_z + 0.24), 0.56, 0.38, 0.42, 42, mat_cargo, col, rng)


def build_ore_stretcher(name, loc, yaw_deg, mat_wood, mat_ore, col, rng):
    """前景中央带双杠的木拖斗（满载碎孔雀石绿矿）"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    for sy in (-0.34, 0.34):
        add_cylinder_between(f"{name}_Pole_{sy:+.1f}", to_w(-1.15, sy, 0.14), to_w(1.15, sy, 0.14), 0.038, 0.036, mat_wood, col, 7)
    bm = bmesh.new()
    for p_loc, p_sc in [
        ((0, 0, 0.08), (1.35, 0.64, 0.06)),
        ((0, -0.32, 0.22), (1.38, 0.05, 0.26)),
        ((0, 0.32, 0.22), (1.38, 0.05, 0.26)),
        ((-0.68, 0, 0.22), (0.05, 0.68, 0.26)),
        ((0.68, 0, 0.22), (0.05, 0.68, 0.26)),
    ]:
        r = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=p_sc, verts=r["verts"])
        bmesh.ops.translate(bm, vec=p_loc, verts=r["verts"])
    m = bpy.data.meshes.new(f"{name}_Trough")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Trough", m)
    o.location = base
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_wood)
    col.objects.link(o)
    build_ore_or_charcoal_pile(f"{name}_Ore", to_w(0, 0, 0.16), 0.56, 0.26, 0.26, 36, mat_ore, col, rng)


def build_stone_edge_runner_mill(name, loc, roller_yaw, mat_stone, mat_wood, mat_ore, col, rng, with_trough=False):
    """周代大型青石圆碾盘（厚重风化石基座 + 满盘孔雀石碎矿床 + 直立大石磙 + 木拉杆！）"""
    cx, cy, cz = loc
    # 厚重圆形石碾盘（带内凹磨槽）
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=1.42, radius2=1.34, depth=0.72)
    m = bpy.data.meshes.new(f"{name}_Basin")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Basin", m)
    o.location = (cx, cy, cz + 0.32)
    o.data.materials.append(mat_stone)
    apply_weathering(o, strength=0.045, subdiv=1, tex_name="Z06_MillDisp", scale=0.4)
    col.objects.link(o)

    # 碾盘顶部满铺绿矿碎石床
    build_ore_or_charcoal_pile(f"{name}_OreBed", (cx, cy, cz + 0.66), 1.15, 1.15, 0.24, 52, mat_ore, col, rng)

    # 中心木转轴立柱
    add_cylinder_between(f"{name}_Pivot", (cx, cy, cz + 0.62), (cx, cy, cz + 1.55), 0.09, 0.08, mat_wood, col, 9)

    # 直立巨型青石大碾磙（滚轮半径 0.62m，厚 0.44m）
    ang = math.radians(roller_yaw)
    rx = cx + math.cos(ang) * 0.58
    ry = cy + math.sin(ang) * 0.58
    rz = cz + 0.72 + 0.60
    bm_r = bmesh.new()
    bmesh.ops.create_cone(bm_r, cap_ends=True, cap_tris=False, segments=24, radius1=0.62, radius2=0.62, depth=0.46)
    mr = bpy.data.meshes.new(f"{name}_Roller")
    bm_r.to_mesh(mr)
    bm_r.free()
    ro = bpy.data.objects.new(f"{name}_Roller", mr)
    ro.location = (rx, ry, rz)
    ro.rotation_euler = (math.pi * 0.5, 0.0, ang + math.pi * 0.5)
    ro.data.materials.append(mat_stone)
    apply_weathering(ro, strength=0.032, subdiv=1, tex_name="Z06_RollerDisp", scale=0.35)
    col.objects.link(ro)

    # 穿轴木推杆
    p_in = (cx, cy, rz)
    p_out = (cx + math.cos(ang) * 1.95, cy + math.sin(ang) * 1.95, rz - 0.08)
    add_cylinder_between(f"{name}_Beam", p_in, p_out, 0.055, 0.048, mat_wood, col, 8)

    if with_trough:
        # 碾盘前青石矿槽
        bm_t = bmesh.new()
        bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=(1.25, 0.68, 0.46), verts=bm_t.verts)
        mt = bpy.data.meshes.new(f"{name}_StoneTrough")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new(f"{name}_StoneTrough", mt)
        ot.location = (cx + 1.15, cy - 1.35, cz + 0.22)
        ot.rotation_euler = (0, 0, math.radians(-18))
        ot.data.materials.append(mat_stone)
        apply_weathering(ot, strength=0.03, subdiv=2, tex_name="Z06_TroughDisp", scale=0.35)
        col.objects.link(ot)


def build_anvil_and_tilt_hammer(loc, mat_stone, mat_wood, mat_ore, col, rng):
    """右中标志性长条青石砸矿砧 + 木杠杆踏碓架 + 石臼"""
    cx, cy, cz = loc
    # 1. 厚重粗凿长青石砧台（2.4m × 1.0m × 0.78m）
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(2.45, 1.05, 0.78), verts=bm.verts)
    m = bpy.data.meshes.new("StoneAnvilBlock")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new("StoneAnvilBlock", m)
    o.location = (cx, cy, cz + 0.36)
    o.rotation_euler = (0, 0, math.radians(-26))
    o.data.materials.append(mat_stone)
    apply_weathering(o, strength=0.05, subdiv=2, tex_name="Z06_AnvilDisp", scale=0.4)
    col.objects.link(o)

    # 砧面上碎裂的鲜明孔雀石绿矿
    build_ore_or_charcoal_pile("AnvilOre", (cx, cy, cz + 0.74), 0.88, 0.42, 0.22, 44, mat_ore, col, rng)

    # 2. 旁侧圆形石臼 + 木踏碓杠杆支座
    mx, my = cx - 2.35, cy + 1.05
    bm_m = bmesh.new()
    bmesh.ops.create_cone(bm_m, cap_ends=True, cap_tris=False, segments=18, radius1=0.52, radius2=0.56, depth=0.72)
    mm = bpy.data.meshes.new("StoneMortar")
    bm_m.to_mesh(mm)
    bm_m.free()
    mo = bpy.data.objects.new("StoneMortar", mm)
    mo.location = (mx, my, cz + 0.35)
    mo.data.materials.append(mat_stone)
    apply_weathering(mo, strength=0.03, subdiv=1, tex_name="Z06_MortarDisp", scale=0.35)
    col.objects.link(mo)

    # A 字木支架 + 倾斜杠杆长梁 + 捣杵头
    fx, fy = cx - 1.15, cy + 0.45
    add_cylinder_between("TiltA1", (fx - 0.35, fy - 0.32, cz), (fx, fy, cz + 1.25), 0.065, 0.06, mat_wood, col, 7)
    add_cylinder_between("TiltA2", (fx + 0.35, fy + 0.32, cz), (fx, fy, cz + 1.25), 0.065, 0.06, mat_wood, col, 7)
    add_cylinder_between("TiltA3", (fx - 0.42, fy + 0.32, cz), (fx, fy, cz + 1.25), 0.065, 0.06, mat_wood, col, 7)
    add_cylinder_between("TiltBeam", (mx - 0.15, my + 0.05, cz + 1.55), (cx + 0.15, cy - 0.10, cz + 0.78), 0.072, 0.062, mat_wood, col, 8)
    add_cylinder_between("TiltPestle", (mx, my, cz + 1.52), (mx, my, cz + 0.68), 0.068, 0.088, mat_wood, col, 8)


def build_firewood_stack(name, loc, width, height, depth, yaw_deg, mat_log, col, rng):
    """写实不规则粗树皮劈柴垛（绝非整齐黑点格子！木段粗细不一、长短参差、角度微倾）"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))
    rows = max(4, int(height / 0.145))
    cols = max(5, int(width / 0.155))
    for r in range(rows):
        n_c = max(2, cols - (r // 2))
        for c in range(n_c):
            lx = -(n_c - 1) * 0.08 + c * 0.16 + rng.uniform(-0.025, 0.025)
            lz = 0.08 + r * 0.135 + rng.uniform(-0.015, 0.015)
            rad = rng.uniform(0.058, 0.082)
            hd = depth * rng.uniform(0.44, 0.56)
            p1 = rot_m @ Vector((lx, -hd, lz)) + base
            p2 = rot_m @ Vector((lx + rng.uniform(-0.03, 0.03), hd, lz + rng.uniform(-0.02, 0.02))) + base
            add_cylinder_between(f"{name}_L_{r}_{c}", p1, p2, rad, rad * rng.uniform(0.88, 1.08), mat_log, col, 7)


def build_wooden_ladder(name, p_bot, p_top, width, mat_wood, col):
    v0, v1 = Vector(p_bot), Vector(p_top)
    dv = v1 - v0
    side = Vector((dv.y, -dv.x, 0)).normalized() * (width * 0.5)
    add_cylinder_between(f"{name}_RailL", v0 - side, v1 - side, 0.036, 0.032, mat_wood, col, 7)
    add_cylinder_between(f"{name}_RailR", v0 + side, v1 + side, 0.036, 0.032, mat_wood, col, 7)
    n_rungs = max(5, int(dv.length / 0.36))
    for i in range(1, n_rungs):
        t = i / n_rungs
        c = v0.lerp(v1, t)
        add_cylinder_between(f"{name}_Rung_{i}", c - side, c + side, 0.024, 0.024, mat_wood, col, 6)


def build_wicker_basket(name, loc, mat_wicker, mat_fill, col, rng, scale=1.0):
    cx, cy, cz = loc
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.22 * scale, radius2=0.32 * scale, depth=0.44 * scale)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (cx, cy, cz + 0.22 * scale)
    o.data.materials.append(mat_wicker)
    col.objects.link(o)
    if mat_fill is not None:
        build_ore_or_charcoal_pile(f"{name}_Fill", (cx, cy, cz + 0.42 * scale), 0.28 * scale, 0.28 * scale, 0.16 * scale, 16, mat_fill, col, rng)


def build_iron_brazier(name, loc, mat_iron, mat_fire, col):
    cx, cy, cz = loc
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.22, radius2=0.46, depth=0.28)
    m = bpy.data.meshes.new(f"{name}_Bowl")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Bowl", m)
    o.location = (cx, cy, cz + 0.42)
    o.data.materials.append(mat_iron)
    col.objects.link(o)
    for k in range(3):
        a = k * 2.094
        add_cylinder_between(f"{name}_Leg_{k}", (cx + math.cos(a) * 0.24, cy + math.sin(a) * 0.24, cz + 0.36),
                             (cx + math.cos(a) * 0.36, cy + math.sin(a) * 0.36, cz), 0.032, 0.025, mat_iron, col, 6)
    bm_f = bmesh.new()
    bmesh.ops.create_icosphere(bm_f, subdivisions=2, radius=0.26)
    bmesh.ops.scale(bm_f, vec=(1.0, 1.0, 1.35), verts=bm_f.verts)
    mf = bpy.data.meshes.new(f"{name}_Flame")
    bm_f.to_mesh(mf)
    bm_f.free()
    fo = bpy.data.objects.new(f"{name}_Flame", mf)
    fo.location = (cx, cy, cz + 0.64)
    fo.visible_volume_scatter = False
    fo.data.materials.append(mat_fire)
    col.objects.link(fo)
    add_safe_point_light(f"{name}_Glow", (cx, cy, cz + 0.92), 680.0, (1.0, 0.48, 0.12), 0.35, col)


# ==============================================================================
# 9. 关节自然弯折的写实周代工匠（双腿、束带垂褶麻衣、弯肘手臂与工具）
# ==============================================================================
def build_zhou_worker(name, loc, yaw_deg, pose, mats, col, rng):
    """
    pose: 'shovel', 'hammer', 'carry', 'push', 'sort', 'rake'
    所有人物采用校准线性色粗麻衣、宽肩垂褶上衣与真实弯肘姿态，绝非直板棋子人偶！
    """
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    mat_tunic = mats["tunics"][rng.randint(0, len(mats["tunics"]) - 1)]
    mat_pants = mats["pants"]
    mat_skin = mats["skin"]
    mat_cap = mats["cap"]
    mat_wood = mats["wood"]
    mat_iron = mats["iron"]

    lean = 0.24 if pose in ('shovel', 'hammer', 'sort', 'rake') else (0.18 if pose == 'push' else 0.06)

    # 双腿（分跨步站姿，大腿+小腿+草鞋）
    stride = 0.16 if pose in ('shovel', 'push', 'carry') else 0.11
    for side, sx, sy in [("L", -0.12, -stride), ("R", 0.12, stride)]:
        knee = to_w(sx, sy * 0.45 + 0.05, 0.44)
        hip = to_w(sx * 0.85, 0.0, 0.84)
        foot = to_w(sx, sy, 0.02)
        add_cylinder_between(f"{name}_Thigh_{side}", hip, knee, 0.088, 0.072, mat_pants, col, 8)
        add_cylinder_between(f"{name}_Shin_{side}", knee, foot, 0.068, 0.052, mat_pants, col, 8)

    # 垂褶麻布长褂躯干（宽肩微斜 + 腰带收束 + 下摆自然褶皱）
    bm = bmesh.new()
    segs = 14
    rings = [
        (0.62, 0.23, 0.17, -0.02),   # 衣摆
        (0.84, 0.18, 0.14, 0.02),    # 腰带收束
        (1.06, 0.21, 0.16, lean * 0.5),
        (1.28, 0.24, 0.15, lean),    # 宽厚双肩
        (1.37, 0.10, 0.09, lean * 1.15),  # 领口
    ]
    rv = []
    for z, rx, ry, dy in rings:
        row = []
        for i in range(segs):
            th = 2.0 * math.pi * i / segs
            fold = 1.0 + 0.06 * math.sin(th * 5.0)
            row.append(bm.verts.new((rx * math.cos(th) * fold, ry * math.sin(th) * fold + dy, z)))
        rv.append(row)
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i]))
            f.smooth = True
    mt = bpy.data.meshes.new(f"{name}_Tunic")
    bm.to_mesh(mt)
    bm.free()
    ot = bpy.data.objects.new(f"{name}_Tunic", mt)
    ot.location = base
    ot.rotation_euler = (0, 0, ang)
    ot.data.materials.append(mat_tunic)
    col.objects.link(ot)

    # 头部 + 周代布巾包头/髻
    head_c = to_w(0.0, lean * 1.25 + 0.04, 1.49)
    bm_h = bmesh.new()
    bmesh.ops.create_uvsphere(bm_h, u_segments=14, v_segments=10, radius=0.105)
    bmesh.ops.scale(bm_h, vec=(0.92, 1.0, 1.12), verts=bm_h.verts)
    mh = bpy.data.meshes.new(f"{name}_Head")
    bm_h.to_mesh(mh)
    bm_h.free()
    oh = bpy.data.objects.new(f"{name}_Head", mh)
    oh.location = head_c
    for p in oh.data.polygons:
        p.use_smooth = True
    oh.data.materials.append(mat_skin)
    col.objects.link(oh)

    bm_c = bmesh.new()
    bmesh.ops.create_uvsphere(bm_c, u_segments=12, v_segments=8, radius=0.112)
    bmesh.ops.scale(bm_c, vec=(0.98, 1.05, 0.72), verts=bm_c.verts)
    mc = bpy.data.meshes.new(f"{name}_Cap")
    bm_c.to_mesh(mc)
    bm_c.free()
    oc = bpy.data.objects.new(f"{name}_Cap", mc)
    oc.location = to_w(0.0, lean * 1.20 + 0.02, 1.55)
    oc.data.materials.append(mat_cap)
    col.objects.link(oc)

    # 双臂与所持作业工具
    sh_l = to_w(-0.22, lean, 1.25)
    sh_r = to_w(0.22, lean, 1.25)
    if pose == 'shovel':
        el_l, ha_l = to_w(-0.24, 0.44, 0.98), to_w(-0.08, 0.64, 0.80)
        el_r, ha_r = to_w(0.26, 0.36, 1.02), to_w(0.14, 0.56, 0.92)
        add_cylinder_between(f"{name}_ShovelHandle", to_w(0.24, 0.46, 1.15), to_w(-0.34, 0.96, 0.14), 0.022, 0.022, mat_wood, col, 6)
        bm_b = bmesh.new()
        bmesh.ops.create_cube(bm_b, size=1.0)
        bmesh.ops.scale(bm_b, vec=(0.24, 0.30, 0.03), verts=bm_b.verts)
        mb = bpy.data.meshes.new(f"{name}_Blade")
        bm_b.to_mesh(mb)
        bm_b.free()
        ob = bpy.data.objects.new(f"{name}_Blade", mb)
        ob.location = to_w(-0.38, 1.04, 0.08)
        ob.rotation_euler = (0.35, 0.0, ang + 0.4)
        ob.data.materials.append(mat_iron)
        col.objects.link(ob)
    elif pose == 'hammer':
        el_l, ha_l = to_w(-0.24, 0.40, 1.08), to_w(-0.04, 0.62, 1.05)
        el_r, ha_r = to_w(0.24, 0.42, 1.12), to_w(0.06, 0.60, 1.08)
        add_cylinder_between(f"{name}_HamHandle", to_w(-0.05, 0.58, 1.04), to_w(0.04, 0.95, 0.86), 0.022, 0.022, mat_wood, col, 6)
        add_cylinder_between(f"{name}_HamHead", to_w(0.04, 0.96, 0.96), to_w(0.04, 0.96, 0.74), 0.065, 0.065, mat_iron, col, 8)
    elif pose == 'carry':
        el_l, ha_l = to_w(-0.32, 0.08, 1.18), to_w(-0.36, 0.12, 1.32)
        el_r, ha_r = to_w(0.32, 0.08, 1.18), to_w(0.36, 0.12, 1.32)
        # 扁担 + 两侧吊筐
        p_l, p_r = to_w(-0.92, 0.04, 1.34), to_w(0.92, 0.04, 1.34)
        add_cylinder_between(f"{name}_Pole", p_l, p_r, 0.028, 0.026, mat_wood, col, 7)
        for sgn, bx in [("L", -0.82), ("R", 0.82)]:
            add_cylinder_between(f"{name}_Rope_{sgn}", to_w(bx, 0.04, 1.33), to_w(bx, 0.04, 0.72), 0.010, 0.010, mat_wood, col, 5)
            build_wicker_basket(f"{name}_Bask_{sgn}", to_w(bx, 0.04, 0.42), mats["wicker"], mats["ore"], col, rng, scale=0.82)
    elif pose == 'push':
        el_l, ha_l = to_w(-0.24, 0.36, 1.14), to_w(-0.18, 0.68, 1.12)
        el_r, ha_r = to_w(0.24, 0.36, 1.14), to_w(0.18, 0.68, 1.12)
    elif pose == 'rake':
        el_l, ha_l = to_w(-0.24, 0.38, 1.04), to_w(-0.08, 0.62, 0.92)
        el_r, ha_r = to_w(0.24, 0.36, 1.06), to_w(0.12, 0.56, 0.98)
        add_cylinder_between(f"{name}_Rake", to_w(0.22, 0.42, 1.04), to_w(-0.25, 1.35, 0.25), 0.020, 0.020, mat_wood, col, 6)
    else:  # sort
        el_l, ha_l = to_w(-0.24, 0.34, 1.02), to_w(-0.14, 0.56, 0.92)
        el_r, ha_r = to_w(0.24, 0.34, 1.02), to_w(0.14, 0.56, 0.92)

    add_cylinder_between(f"{name}_UA_L", sh_l, el_l, 0.062, 0.052, mat_tunic, col, 7)
    add_cylinder_between(f"{name}_FA_L", el_l, ha_l, 0.046, 0.036, mat_skin, col, 7)
    add_cylinder_between(f"{name}_UA_R", sh_r, el_r, 0.062, 0.052, mat_tunic, col, 7)
    add_cylinder_between(f"{name}_FA_R", el_r, ha_r, 0.046, 0.036, mat_skin, col, 7)


# ==============================================================================
# 10. CC0 实拍自然植被与岩块点缀（严格贴地防悬空）
# ==============================================================================
def load_cc0_asset(folder_name, col, name_prefix, desat=0.45):
    folder = os.path.join(CC0_DIR, folder_name)
    if not os.path.isdir(folder):
        return None
    gltfs = [f for f in os.listdir(folder) if f.endswith(".gltf") or f.endswith(".glb")]
    if not gltfs:
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(folder, gltfs[0]))
    added = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in added if o.type == 'MESH']
    if not meshes:
        return None
    # 选中体积或顶点数最大的主网格（防止多物体包散落漂浮）
    hero = max(meshes, key=lambda o: len(o.data.vertices))
    for o in added:
        if o != hero:
            bpy.data.objects.remove(o, do_unlink=True)
    hero.parent = None
    hero.matrix_world = Matrix.Identity(4)
    hero.name = name_prefix
    for c in list(hero.users_collection):
        c.objects.unlink(hero)
    col.objects.link(hero)
    # 降低植被饱和度融入周代写实冷灰工业矿场
    for m in hero.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    bc = n.inputs["Base Color"]
                    if bc.is_linked:
                        src = bc.links[0].from_socket
                        hsv = m.node_tree.nodes.new("ShaderNodeHueSaturation")
                        hsv.inputs["Saturation"].default_value = desat
                        hsv.inputs["Value"].default_value = 0.62
                        m.node_tree.links.new(src, hsv.inputs["Color"])
                        m.node_tree.links.new(hsv.outputs["Color"], bc)
    return hero


def scatter_grounded_cc0_nature(col, rng):
    grass_src = load_cc0_asset("grass_medium_01", col, "Z06_GrassSrc", desat=0.42)
    rock_src = load_cc0_asset("rock_moss_set_01", col, "Z06_RockSrc", desat=0.40)
    tree_src = load_cc0_asset("island_tree_02", col, "Z06_TreeSrc", desat=0.38)
    for src in (grass_src, rock_src, tree_src):
        if src:
            src.location = (0, 0, -200)

    # 荒草仅点缀在土崖顶、城墙根与角落（绝不贴在垂直墙面）
    if grass_src:
        grass_spots = [
            (-10.5, -2.5), (-9.2, -3.4), (-6.4, -3.5), (10.5, 6.8), (12.8, 6.8),
            (-11.0, 16.5), (-7.2, 17.5), (2.2, 17.8), (8.4, 17.6), (14.2, 17.5),
            (-16.0, 18.5), (-6.0, 24.5), (4.0, 24.0), (14.5, 24.2), (18.0, 16.8),
        ]
        for i, (gx, gy) in enumerate(grass_spots):
            o = grass_src.copy()
            o.name = f"Z06_Grass_{i}"
            o.location = (gx, gy, quarry_z(gx, gy) - 0.08)
            s = rng.uniform(0.9, 1.55)
            o.scale = (s, s, s * rng.uniform(0.85, 1.2))
            o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
            col.objects.link(o)

    # 自然苔石点缀在挡土墙脚与断崖底
    if rock_src:
        rock_spots = [
            (-5.4, -5.2, 0.55), (-4.8, -6.5, 0.48), (-8.8, -4.4, 0.65),
            (6.8, -3.8, 0.45), (0.8, 6.8, 0.55), (-6.2, 6.8, 0.62),
            (11.8, 16.2, 0.95), (-1.8, 16.4, 0.85), (-14.5, 16.2, 0.92),
        ]
        for i, (rx, ry, sc) in enumerate(rock_spots):
            o = rock_src.copy()
            o.name = f"Z06_Rock_{i}"
            o.location = (rx, ry, quarry_z(rx, ry) - 0.14)
            o.scale = (sc, sc * rng.uniform(0.85, 1.15), sc * rng.uniform(0.75, 1.10))
            o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
            col.objects.link(o)

    # 远山城门后方苍翠林冠剪影（深埋树根防悬空）
    if tree_src:
        for i, (tx, ty, sc) in enumerate([
            (-18.5, 42.0, 2.4), (-14.2, 41.5, 2.8), (-10.5, 43.0, 2.6),
            (-6.0, 44.5, 2.9), (-24.0, 41.0, 2.5), (1.0, 45.0, 2.7),
        ]):
            o = tree_src.copy()
            o.name = f"Z06_MistTree_{i}"
            o.location = (tx, ty, quarry_z(tx, ty) - 0.85)
            o.scale = (sc, sc, sc * rng.uniform(0.9, 1.15))
            o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
            col.objects.link(o)


# ==============================================================================
# 11. 主组装流程
# ==============================================================================
def build_z06_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261213)

    setup_z06_lighting_and_comp(scene)

    c_ter = make_col("01_Terrain_Retaining")
    c_wal = make_col("02_CityWall_Gate")
    c_kln = make_col("03_BeehiveKilns_Smoke")
    c_shd = make_col("04_ThatchSheds")
    c_prp = make_col("05_Ore_Mills_Carts")
    c_fig = make_col("06_Workers")
    c_nat = make_col("07_CC0_Nature")
    c_cam = make_col("08_Camera")

    # 材质实例
    mat_ground = make_wet_quarry_ground_mat()
    mat_cliff = make_loess_cliff_mat()
    mat_wall = make_rammed_earth_wall_mat()
    mat_kiln = make_kiln_dome_mat()
    mat_stone = make_stone_masonry_mat("Z06_MossyStone", val=0.56, mossy=0.35)
    mat_stone_dark = make_stone_masonry_mat("Z06_DarkStone", val=0.42, mossy=0.18)
    mat_ore = make_malachite_ore_mat("Z06_MalachiteOre", bright=1.08)
    mat_ore_fine = make_malachite_ore_mat("Z06_MalachiteFine", bright=1.22)
    mat_charcoal = make_charcoal_mat()
    mat_wood = make_wood_mat("Z06_RoughTimber", "rough_wood", val=0.38, sat=0.52, tint_rgb=(0.74, 0.62, 0.48))
    mat_wood_bark = make_wood_mat("Z06_FirewoodBark", "moss_wood", val=0.32, sat=0.45, tint_rgb=(0.68, 0.56, 0.42))
    mat_plank = make_wood_mat("Z06_WeatheredPlank", "weathered_brown_planks", val=0.44, sat=0.50, tint_rgb=(0.78, 0.66, 0.50))
    mat_thatch = make_thatch_mat()
    mat_wicker = make_wicker_mat()
    mat_fire = make_fire_mat("Z06_KilnFire", strength=16.0)
    mat_smoke_white = make_smoke_vol_mat("Z06_SmokeWhite", col=(0.76, 0.78, 0.79), density=0.34)
    mat_smoke_dark = make_smoke_vol_mat("Z06_SmokeDark", col=(0.28, 0.29, 0.30), density=0.44)
    mat_hill = make_distant_hill_mat()
    mat_bronze = lib.make_bronze_patina_mat() if hasattr(lib, "make_bronze_patina_mat") else make_malachite_ore_mat("Z06_Bronze", bright=0.65)
    mat_iron = make_charcoal_mat()

    worker_mats = {
        "tunics": [
            make_cloth_mat("Z06_Hemp1", (0.145, 0.118, 0.082)),
            make_cloth_mat("Z06_Hemp2", (0.112, 0.092, 0.068)),
            make_cloth_mat("Z06_Hemp3", (0.172, 0.140, 0.098)),
            make_cloth_mat("Z06_Hemp4", (0.095, 0.082, 0.065)),
        ],
        "pants": make_cloth_mat("Z06_Pants", (0.068, 0.054, 0.040)),
        "skin": make_cloth_mat("Z06_Skin", (0.21, 0.122, 0.078)),
        "cap": make_cloth_mat("Z06_Cap", (0.048, 0.042, 0.036)),
        "wood": mat_wood,
        "iron": mat_iron,
        "wicker": mat_wicker,
        "ore": mat_ore_fine,
    }

    # 1. 三级台地地形 + 挡土墙 + 青石阶
    build_terraced_terrain(c_ter, mat_ground, mat_cliff, mat_hill)
    build_retaining_walls_and_stairs(c_ter, mat_wood_bark, mat_stone, rng)

    # 2. 顶层周代夯土大城垣（全画幅满铺零断边）+ 木栅城门 + 远左竖炉
    build_zhou_city_wall_and_gate(c_wal, mat_wall, mat_wood, mat_stone, mat_fire, mat_smoke_dark, rng)

    # 3. 6 座龟裂熏黑烧炭圆顶土窑（4 座右中主窑 + 2 座远左副窑）
    kiln_specs = [
        ("Kiln_Main1", (-0.6, 12.6, 1.65), 1.65, 2.65, -8,  mat_smoke_white, False),
        ("Kiln_Main2", (2.6,  12.4, 1.65), 1.80, 2.85, -10, mat_smoke_white, False),
        ("Kiln_Main3", (7.2,  12.0, 1.65), 2.15, 3.35, -14, mat_smoke_dark,  True),
        ("Kiln_Main4", (12.4, 11.4, 1.65), 2.25, 3.45, -22, mat_smoke_white, False),
        ("Kiln_FarL1", (-10.8, 15.2, 1.65), 1.35, 2.15, 8,  mat_smoke_white, False),
        ("Kiln_FarL2", (-8.3,  15.0, 1.65), 1.45, 2.25, 4,  mat_smoke_white, False),
    ]
    for kname, kloc, kr, kh, kyaw, ksmk, ktop in kiln_specs:
        build_beehive_kiln(kname, kloc, kr, kh, kyaw, mat_kiln, mat_stone_dark, mat_charcoal, mat_fire, ksmk, c_kln, rng, top_flame=ktop)

    # 窑区劈柴垛、焦黑木炭堆与靠崖木梯
    build_firewood_stack("KilnWood_Mid", (9.65, 11.4, 1.65), 2.4, 1.55, 1.2, -12, mat_wood_bark, c_kln, rng)
    build_firewood_stack("KilnWood_FrontR", (7.4, 5.4, 0.0), 3.6, 1.05, 1.4, -14, mat_wood_bark, c_prp, rng)
    build_firewood_stack("KilnWood_MidC", (2.6, 9.6, 1.65), 1.8, 0.65, 1.1, 6, mat_wood_bark, c_kln, rng)
    build_firewood_stack("UpperWood_1", (11.5, 22.8, 4.90), 3.4, 1.25, 1.4, 0, mat_wood_bark, c_wal, rng)

    build_ore_or_charcoal_pile("KilnChar_1", (11.6, 8.6, 1.65), 1.35, 0.95, 0.65, 32, mat_charcoal, c_kln, rng)
    build_ore_or_charcoal_pile("KilnChar_2", (1.2, 10.1, 1.65), 1.05, 0.78, 0.48, 24, mat_charcoal, c_kln, rng)
    build_ore_or_charcoal_pile("UpperChar_1", (6.5, 20.6, 4.90), 2.2, 1.4, 1.05, 36, mat_charcoal, c_wal, rng)
    build_ore_or_charcoal_pile("UpperChar_2", (15.5, 20.4, 4.90), 2.0, 1.3, 0.95, 30, mat_charcoal, c_wal, rng)
    build_ore_or_charcoal_pile("UpperOre_1", (10.5, 20.2, 4.90), 1.6, 1.0, 0.72, 26, mat_ore, c_wal, rng)
    # 上层炭堆闷烧暗火点
    add_safe_point_light("UpperSmolderGlow", (5.8, 19.8, 5.8), 650.0, (1.0, 0.42, 0.10), 0.45, c_wal)
    add_smoke_plume("UpperSmolderSmoke", (6.2, 20.4, 5.9), height=5.8, drift_x=2.2, drift_y=0.8, base_r=0.7, top_r=2.0, mat_vol=mat_smoke_white, col=c_wal, rng=rng, lobes=4)

    # 靠崖木梯（中层窑坪爬向上层城垣台地）
    build_wooden_ladder("CliffLadder_1", (4.8, 15.1, 1.65), (5.2, 17.6, 5.15), 0.56, mat_wood, c_kln)
    build_wooden_ladder("CliffLadder_2", (12.8, 19.6, 4.90), (13.2, 21.8, 7.6), 0.62, mat_wood, c_wal)

    # 青铜鼎与铁足炭火盆（参考图窑前正中标志性礼器与火盆！）
    try:
        det.build_bronze_ding("Z06_HeroDing_R", (6.5, 9.2, 1.65), scale=1.15, mat_bronze=mat_bronze, col=c_kln)
        det.build_bronze_ding("Z06_HeroDing_L", (-8.5, 11.4, 1.65), scale=0.95, mat_bronze=mat_bronze, col=c_kln)
    except Exception:
        pass
    build_iron_brazier("KilnBrazier_R", (8.1, 8.7, 1.65), mat_iron, mat_fire, c_kln)
    build_iron_brazier("KilnBrazier_L", (-7.1, 10.6, 1.65), mat_iron, mat_fire, c_kln)

    # 4. 5 座真实重型周代茅草选矿木棚（前后左右高低错落）
    build_thatch_shed("Shed_FG_Left", (-9.6, -1.6, 0.0), 4.6, 3.6, 2.75, 2.15, 22, mat_wood, mat_thatch, mat_stone, c_shd, rng, table=True)
    build_thatch_shed("Shed_FG_Right", (9.8, -4.6, 0.0), 4.8, 3.8, 2.85, 2.18, -24, mat_wood, mat_thatch, mat_stone, c_shd, rng, table=True)
    build_thatch_shed("Shed_Mid_Left", (-5.0, 12.6, 1.65), 5.0, 3.2, 2.55, 2.05, 8, mat_wood, mat_thatch, mat_stone, c_shd, rng, table=True)
    build_thatch_shed("Shed_Far_Left", (-12.4, 9.6, 1.65), 4.2, 3.0, 2.35, 1.85, 12, mat_wood, mat_thatch, mat_stone, c_shd, rng, table=False)
    build_thatch_shed("Shed_Upper_Center", (-1.8, 20.6, 4.90), 5.4, 3.2, 2.50, 2.05, 2, mat_wood, mat_thatch, mat_stone, c_shd, rng, table=False)

    # 5. 前景与中景标志性铜矿石堆、选矿木台、双石碾、砸矿石砧、双轮推车与拖斗
    # 前景左下原木挡墙上的巨型孔雀石铜矿堆
    build_ore_or_charcoal_pile("FG_GiantOrePile", (-8.8, -5.6, 0.72), 2.8, 2.2, 1.25, 85, mat_ore, c_prp, rng, dust_skirt=True)
    # 紧挨着前景左下木台的大堆碎孔雀石（铲矿工正在铲的鲜明绿矿堆！）
    build_ore_or_charcoal_pile("FG_ShovelOreMound", (-4.4, -3.9, 0.0), 2.1, 1.65, 0.72, 78, mat_ore_fine, c_prp, rng, dust_skirt=True)
    # 中央挡土墙下的大堆孔雀石矿
    build_ore_or_charcoal_pile("Mid_CenterOrePile", (0.2, 4.9, 0.0), 2.2, 1.55, 1.15, 76, mat_ore, c_prp, rng, dust_skirt=True)
    # 远左矿堆
    build_ore_or_charcoal_pile("FarL_OrePile", (-10.4, 5.2, 0.0), 1.9, 1.4, 0.95, 48, mat_ore, c_prp, rng)

    # 左前厚重木板选矿台（满台绿矿石）
    bm_st = bmesh.new()
    bmesh.ops.create_cube(bm_st, size=1.0)
    bmesh.ops.scale(bm_st, vec=(2.55, 1.75, 0.14), verts=bm_st.verts)
    mst = bpy.data.meshes.new("FG_SortingPlatform")
    bm_st.to_mesh(mst)
    bm_st.free()
    ost = bpy.data.objects.new("FG_SortingPlatform", mst)
    ost.location = (-6.2, -1.7, 0.62)
    ost.rotation_euler = (0, 0, math.radians(-14))
    ost.data.materials.append(mat_plank)
    col_legs = [(-7.2, -2.2), (-5.2, -2.4), (-7.0, -0.9), (-5.0, -1.1)]
    for idx, (lx, ly) in enumerate(col_legs):
        add_cylinder_between(f"FG_SortLeg_{idx}", (lx, ly, 0.0), (lx, ly, 0.62), 0.085, 0.085, mat_wood, c_prp, 8)
    c_prp.objects.link(ost)
    build_ore_or_charcoal_pile("FG_SortPlatformOre", (-6.2, -1.7, 0.68), 1.15, 0.78, 0.42, 54, mat_ore_fine, c_prp, rng)

    # 双巨型青石圆碾盘（中左一前一后）
    build_stone_edge_runner_mill("StoneMill_Front", (-2.2, 1.2, 0.0), -18, mat_stone, mat_wood, mat_ore_fine, c_prp, rng, with_trough=True)
    build_stone_edge_runner_mill("StoneMill_Back", (-4.8, 3.8, 0.0), 158, mat_stone, mat_wood, mat_ore_fine, c_prp, rng, with_trough=False)

    # 右中长青石砸矿砧 + 木踏碓架 + 石臼
    build_anvil_and_tilt_hammer((3.2, -1.4, 0.0), mat_stone, mat_wood, mat_ore_fine, c_prp, rng)

    # 前景标志性三件运输器：完整入画，绝不裁边！
    build_handcart("FG_OreHandcart", (-2.2, -5.0, 0.0), -22, mat_plank, mat_ore, c_prp, rng, is_charcoal=False)
    build_ore_stretcher("FG_OreStretcher", (1.2, -3.6, 0.0), -28, mat_plank, mat_ore_fine, c_prp, rng)
    build_handcart("FG_CharcoalHandcart", (4.8, -5.0, 0.0), 152, mat_plank, mat_charcoal, c_prp, rng, is_charcoal=True)
    # 远左小木推车
    build_handcart("MidL_SmallCart", (-7.6, 3.2, 0.0), 18, mat_plank, mat_charcoal, c_prp, rng, is_charcoal=True)

    # 散落盛满绿矿石的竹编筐
    for idx, (bx, by, bz) in enumerate([
        (5.6, -6.2, 0.0), (6.5, -6.4, 0.0), (5.5, -2.0, 0.0),
        (-0.2, -1.6, 0.0), (-8.4, -0.4, 0.0), (8.2, -5.2, 0.0),
    ]):
        build_wicker_basket(f"OreBasket_{idx}", (bx, by, bz), mat_wicker, mat_ore_fine, c_prp, rng, scale=rng.uniform(0.88, 1.12))

    # 6. 15 名关节自然的周代矿场与窑区工匠
    workers = [
        ("W_Shovel",    (-3.2, -3.5, 0.0),  128, 'shovel'),
        ("W_CarryL1",   (-8.2, -0.8, 0.0),  -38, 'carry'),
        ("W_CarryL2",   (-5.4,  0.4, 0.0),   42, 'carry'),
        ("W_SortL",     (-9.4, -1.2, 0.0),  -48, 'sort'),
        ("W_SortR",     (8.8,  -5.0, 0.0),  142, 'sort'),
        ("W_MillFront", (-3.9,  1.2, 0.0),  -82, 'push'),
        ("W_MillBack",  (-6.2,  3.8, 0.0),  -68, 'push'),
        ("W_Hammer1",   (2.6,  -0.2, 0.0),  162, 'hammer'),
        ("W_Hammer2",   (4.3,  -1.8, 0.0),   68, 'hammer'),
        ("W_Kiln1",     (0.4,  10.8, 1.65), -18, 'rake'),
        ("W_Kiln2",     (5.2,  10.4, 1.65), -32, 'rake'),
        ("W_Kiln3",     (-6.2, 11.4, 1.65),  24, 'sort'),
        ("W_FarKiln",   (-9.6, 13.6, 1.65), -12, 'rake'),
        ("W_MidL1",     (-7.8,  6.2, 0.0),  -42, 'sort'),
        ("W_Upper1",    (-2.2, 19.6, 4.90), 170, 'sort'),
    ]
    for wname, wloc, wyaw, wpose in workers:
        build_zhou_worker(wname, wloc, wyaw, wpose, worker_mats, c_fig, rng)

    # 7. CC0 自然草丛、苔石与远山林冠（严格贴地）
    scatter_grounded_cc0_nature(c_nat, rng)

    # 8. 22mm 英雄广角高位矿场总览机位（完整收入双前景手推车 + 三级台地 + 锯齿城墙天际线！）
    cam_d = bpy.data.cameras.new("Z06_HeroCam")
    cam_d.lens = 22.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("Z06_HeroCam", cam_d)
    cam_o.location = (-0.5, -16.0, 7.6)
    direction = Vector((0.2, 9.8, 2.05)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    # 打包贴图并保存 .blend + 渲染 1280x720 OptiX
    out_jpg = os.path.join(ZONES_DIR, "Z06_露天铜矿与烧炭黑窑群.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z06_露天铜矿与烧炭黑窑群.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z06 v2 Photoreal Copper Mine & Kilns rendered: {out_jpg}")


if __name__ == "__main__":
    build_z06_scene()
