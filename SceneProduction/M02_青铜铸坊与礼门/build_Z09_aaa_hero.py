# -*- coding: utf-8 -*-
"""
Z09 百步熔铜连炉大棚 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代铸坊工业奇观“百步六连炉巨型重木熔铜大棚”：
1. 【23mm 3/4 宏大斜透视巨构构图】：
   - 坐落于高 1.25m 苔石砌筑长台之上的七开间（46m 长）重木悬山顶巨型茅草大棚（粗壮柱网、斜撑雀替、双层梁架、长坡芦苇茅草顶）；
   - 棚内一字排开 6 座高大锥形周代竖式熔铜连炉（圆石基座 + 铁箍泥坯锥形炉身 + 穿顶高烟囱 + 围绕炉腰的木加料栈台与木梯 + 炽热拱形熔铜炉膛 + 滚滚冲天浓烟）；
   - 炉前炽热熔铜大坩埚、铁足炭火盆、叠摞陶坩埚、木水桶与多名操作长铁钎的铸铜工匠；
2. 【前景低地浇铸场与双木吊架】：
   - 前景左：两座重木悬臂吊架（吊起通红发亮的熔铜大坩埚，倾倒璀璨熔铜流注入下沉陶范！）+ 5 名执长铁钳工匠 + 绿锈青铜鼎；
   - 前景中下：下沉方形土范坑（内立大型陶范）、青石冷却水槽、长柄铁铲、黑炭堆、码放整齐的金属铜锭与赤铜矿石堆；
   - 背景：侵蚀黄土高崖护壁、远左茅草工舍与苍茫雾山！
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


def apply_weathering(obj, strength=0.05, subdiv=2, tex_name="Z09_Disp", ttype='CLOUDS', scale=0.35):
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
# 1. 阴云重工业熔铸氛围光照 + Mist & Fog Glow
# ==============================================================================
def setup_z09_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z09_World")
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
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(150.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.16
        hsv.inputs["Value"].default_value = 0.90
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.34
        tint.inputs[7].default_value = (0.68, 0.72, 0.72, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.68, 0.72, 0.72, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z09_OvercastSun", type='SUN')
    sd.energy = 1.40
    sd.angle = math.radians(26.0)
    sd.color = (0.94, 0.93, 0.89)
    so = bpy.data.objects.new("Z09_OvercastSun", sd)
    so.rotation_euler = (math.radians(46.0), math.radians(-16.0), math.radians(28.0))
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
    scene.cycles.volume_step_rate = 0.90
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

    vl = scene.view_layers[0]
    vl.use_pass_mist = True
    scene.world.mist_settings.use_mist = True
    scene.world.mist_settings.start = 26.0
    scene.world.mist_settings.depth = 88.0
    scene.world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z09_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    scene.compositing_node_group = ng
    cnt, cl = ng.nodes, ng.links
    rl = cnt.new("CompositorNodeRLayers")
    out_n = cnt.new("NodeGroupOutput")

    m_mul = cnt.new("ShaderNodeMath")
    m_mul.operation = 'MULTIPLY'
    m_mul.inputs[1].default_value = 0.42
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
        if "Threshold" in gl.inputs: gl.inputs["Threshold"].default_value = 1.35
        if "Strength" in gl.inputs: gl.inputs["Strength"].default_value = 0.32
        if "Size" in gl.inputs: gl.inputs["Size"].default_value = 0.72
        cl.new(m_mix.outputs[2], gl.inputs["Image"])
        final_out = gl.outputs["Image"]
    except Exception:
        pass
    cl.new(final_out, out_n.inputs["Image"])


# ==============================================================================
# 2. 世界空间 BOX 2K PBR 材质
# ==============================================================================
def make_foundry_ground_mat():
    m = bpy.data.materials.new("Z09_FoundryYard")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.36
    bsdf.inputs["Roughness"].default_value = 0.86
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Scale"].default_value = (0.38, 0.38, 0.38)
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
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
    hsv.inputs["Saturation"].default_value = 0.48
    hsv.inputs["Value"].default_value = 0.56
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
    tint.inputs[7].default_value = (0.78, 0.67, 0.52, 1.0)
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
    bp.inputs["Strength"].default_value = 0.72
    bp.inputs["Distance"].default_value = 0.04
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_furnace_clay_mat():
    """高温炙烤龟裂泥坯熔铜竖炉（sandstone_cracks + clay_plaster + 烟囱顶部烟熏黑渐变！）"""
    m = bpy.data.materials.new("Z09_FurnaceClay")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bsdf.inputs["Roughness"].default_value = 0.94
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "clay_plaster", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "sandstone_cracks", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.52
    nt.links.new(a_c.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_s.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.46
    hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.82
    tint.inputs[7].default_value = (0.78, 0.65, 0.48, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    sep_o = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep_o.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.68
    mr.inputs["From Max"].default_value = 0.96
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 0.72
    nt.links.new(sep_o.outputs["Z"], mr.inputs["Value"])
    mix_soot = nt.nodes.new("ShaderNodeMix")
    mix_soot.data_type = 'RGBA'
    mix_soot.inputs[7].default_value = (0.045, 0.042, 0.038, 1.0)
    nt.links.new(mr.outputs["Result"], mix_soot.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_soot.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_soot.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.15
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_stone_mat():
    m = bpy.data.materials.new("Z09_MossyStone")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28
    bsdf.inputs["Roughness"].default_value = 0.86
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
    hsv.inputs["Saturation"].default_value = 0.44
    hsv.inputs["Value"].default_value = 0.56
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])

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
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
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
    mp.inputs["Scale"].default_value = (0.72, 0.72, 0.72)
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


def make_thatch_mat():
    m = bpy.data.materials.new("Z09_HallThatch")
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
    ns_w.inputs["Scale"].default_value = 0.65
    nt.links.new(geom.outputs["Position"], ns_w.inputs["Vector"])
    mix_uv = nt.nodes.new("ShaderNodeMix")
    mix_uv.data_type = 'VECTOR'
    mix_uv.inputs["Factor"].default_value = 0.06
    nt.links.new(tc.outputs["UV"], mix_uv.inputs[4])
    nt.links.new(ns_w.outputs["Color"], mix_uv.inputs[5])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(90.0))
    mp.inputs["Scale"].default_value = (6.5, 2.8, 1.0)
    nt.links.new(mix_uv.outputs[1], mp.inputs["Vector"])
    a_r = nt.nodes.new("ShaderNodeTexImage")
    a_r.image = lib.load_img(os.path.join(lib.TEX_AAA, "reed_roof_04", "Diffuse.jpg"), 'sRGB')
    nt.links.new(mp.outputs["Vector"], a_r.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.44
    hsv.inputs["Value"].default_value = 1.05
    nt.links.new(a_r.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.58
    tint.inputs[7].default_value = (0.94, 0.85, 0.68, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.9
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.60
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_r.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.45
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_molten_bronze_mat(name="Z09_MoltenBronze", strength=24.0):
    """璀璨高温白炽橙金熔铜液与炉膛烈焰"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.92, 0.24, 0.02, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (1.0, 0.68, 0.16, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_chimney_smoke_mat(name="Z09_DarkSmoke", col=(0.24, 0.25, 0.26), density=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*col, 1.0)
    pv.inputs["Anisotropy"].default_value = 0.38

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
    ns.inputs["Scale"].default_value = 0.42
    ns.inputs["Detail"].default_value = 4.0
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


def make_metal_mat(name, rgb, rough=0.45, metal=0.88):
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
# 3. 七开间百步巨型重木熔铜大棚 + 苔石高台基座 + 6 座穿顶竖式熔铜连炉！
# ==============================================================================
def build_mega_smelting_hall(col, mat_stone, mat_wood, mat_thatch, mat_furnace, mat_molten, mat_smoke, mat_iron, mat_ground, rng):
    """
    沿 Y 轴延展 46m（Y = -12 .. +34m），X 轴横跨 X = -2.2 .. +9.2m 的宏伟周代百步熔铜大棚：
    - 1.25m 高干砌苔石高台 + 3 座宽石阶（面向左前浇铸场）；
    - 8 排粗壮重木立柱（每排 2 柱，柱高 6.8m，带双层梁架、斜撑雀替、山墙木构架）+ 宽大悬山茅草巨顶；
    - 6 座穿顶高大锥形竖式熔铜炉（每座配拱形红火炉膛、铁箍、炉腰木加料栈台与斜木梯、冲天黑灰浓烟柱）！
    """
    z_plat = 1.25
    y_min, y_max = -12.0, 34.0
    x_front, x_back = -2.2, 9.2
    x_mid = (x_front + x_back) * 0.5

    # 1. 高 1.25m 苔石砌筑熔炉大高台基座 + 台面夯土层
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0)
    bmesh.ops.scale(bm_p, vec=(x_back - x_front + 1.4, y_max - y_min + 1.4, z_plat + 0.15), verts=bm_p.verts)
    bmesh.ops.subdivide_edges(bm_p, edges=bm_p.edges[:], cuts=6, use_grid_fill=True)
    mp = bpy.data.meshes.new("HallStonePlatform")
    bm_p.to_mesh(mp)
    bm_p.free()
    op = bpy.data.objects.new("HallStonePlatform", mp)
    op.location = (x_mid, (y_min + y_max) * 0.5, z_plat * 0.5 - 0.05)
    op.data.materials.append(mat_stone)
    apply_weathering(op, strength=0.06, subdiv=1, tex_name="Z09_PlatDisp", scale=0.45)
    col.objects.link(op)

    # 台面踏实泥沙地板（略高出石台 4cm）
    bm_f = bmesh.new()
    bmesh.ops.create_cube(bm_f, size=1.0)
    bmesh.ops.scale(bm_f, vec=(x_back - x_front + 0.4, y_max - y_min + 0.4, 0.12), verts=bm_f.verts)
    mf = bpy.data.meshes.new("HallDirtFloor")
    bm_f.to_mesh(mf)
    bm_f.free()
    of = bpy.data.objects.new("HallDirtFloor", mf)
    of.location = (x_mid, (y_min + y_max) * 0.5, z_plat - 0.02)
    of.data.materials.append(mat_ground)
    col.objects.link(of)

    # 3 座宽青石登台台阶（正面右前 Y=-12.7 处、左前侧面 Y=-1.5 与 Y=+14.5 处！）
    def _steps_x(sname, x_top, y_c, w_y, dir_x):
        for i in range(5):
            bm_s = bmesh.new()
            bmesh.ops.create_cube(bm_s, size=1.0)
            bmesh.ops.scale(bm_s, vec=(0.48, w_y, 0.28), verts=bm_s.verts)
            ms = bpy.data.meshes.new(f"{sname}_{i}")
            bm_s.to_mesh(ms)
            bm_s.free()
            os_ = bpy.data.objects.new(f"{sname}_{i}", ms)
            os_.location = (x_top + dir_x * (0.25 + i * 0.44), y_c, z_plat - 0.12 - i * 0.24)
            os_.data.materials.append(mat_stone)
            col.objects.link(os_)

    _steps_x("HallSteps_Side1", x_front - 0.65, -2.2, 3.2, -1.0)
    _steps_x("HallSteps_Side2", x_front - 0.65, 13.5, 3.2, -1.0)
    # 东端正面台阶（镜头最右前标志性台阶！）
    for i in range(5):
        bm_s = bmesh.new()
        bmesh.ops.create_cube(bm_s, size=1.0)
        bmesh.ops.scale(bm_s, vec=(3.0, 0.48, 0.28), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"HallSteps_End_{i}")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"HallSteps_End_{i}", ms)
        os_.location = (x_front + 2.4, y_min - 0.85 - i * 0.44, z_plat - 0.12 - i * 0.24)
        os_.data.materials.append(mat_stone)
        col.objects.link(os_)

    # 2. 八排重木巨柱与悬山大木构架（净高 6.6m，山尖高 9.8m！）
    n_bays = 7
    eave_z = z_plat + 6.4
    ridge_z = eave_z + 3.1
    ys = [y_min + 0.8 + (y_max - y_min - 1.6) * i / n_bays for i in range(n_bays + 1)]

    for i, yp in enumerate(ys):
        for side, xp in [("F", x_front + 0.35), ("B", x_back - 0.35)]:
            # 石柱础
            bm_b = bmesh.new()
            bmesh.ops.create_cone(bm_b, cap_ends=True, cap_tris=False, segments=10, radius1=0.42, radius2=0.36, depth=0.34)
            mb = bpy.data.meshes.new(f"HallPBase_{i}_{side}")
            bm_b.to_mesh(mb)
            bm_b.free()
            ob = bpy.data.objects.new(f"HallPBase_{i}_{side}", mb)
            ob.location = (xp, yp, z_plat + 0.12)
            ob.data.materials.append(mat_stone)
            col.objects.link(ob)
            # 巨型原木立柱（直径 ~0.54m！）
            add_cyl(f"HallPost_{i}_{side}", (xp, yp, z_plat + 0.15), (xp, yp, eave_z + 0.15), 0.27, 0.24, mat_wood, col, 10)
            # 沿 Y 双向重木斜撑雀替
            if i < n_bays:
                add_cyl(f"HallBrP_{i}_{side}", (xp, yp, eave_z - 1.65), (xp, yp + 1.55, eave_z - 0.10), 0.125, 0.12, mat_wood, col, 8)
            if i > 0:
                add_cyl(f"HallBrM_{i}_{side}", (xp, yp, eave_z - 1.65), (xp, yp - 1.55, eave_z - 0.10), 0.125, 0.12, mat_wood, col, 8)
        # 横向大梁 + 上层穿斗木构架（参考图山墙面极具视觉张力的重木井字格构！）
        add_cyl(f"HallTieBeam_{i}", (x_front - 0.6, yp, eave_z), (x_back + 0.6, yp, eave_z), 0.22, 0.22, mat_wood, col, 8)
        add_cyl(f"HallUpperBeam_{i}", (x_front + 1.8, yp, eave_z + 1.55), (x_back - 1.8, yp, eave_z + 1.55), 0.16, 0.16, mat_wood, col, 8)
        add_cyl(f"HallKingPost_{i}", (x_mid, yp, eave_z), (x_mid, yp, ridge_z), 0.16, 0.15, mat_wood, col, 8)
        for sx in (x_mid - 2.3, x_mid + 2.3):
            add_cyl(f"HallQueenPost_{i}_{sx:.1f}", (sx, yp, eave_z), (sx, yp, eave_z + 1.65), 0.13, 0.13, mat_wood, col, 7)

    # 纵向贯通大额枋与屋脊大檁
    add_cyl("HallEaveBeam_F", (x_front + 0.35, y_min - 0.6, eave_z), (x_front + 0.35, y_max + 0.6, eave_z), 0.22, 0.22, mat_wood, col, 8)
    add_cyl("HallEaveBeam_B", (x_back - 0.35, y_min - 0.6, eave_z), (x_back - 0.35, y_max + 0.6, eave_z), 0.22, 0.22, mat_wood, col, 8)
    add_cyl("HallRidgePole", (x_mid, y_min - 1.4, ridge_z + 0.12), (x_mid, y_max + 1.4, ridge_z + 0.12), 0.20, 0.20, mat_wood, col, 8)

    # 3. 宽大双坡厚实茅草巨顶（前坡朝向镜头，清晰展示厚重沧桑芦苇屋顶！）
    def _roof_slope(sname, x_lo, z_lo, x_hi, z_hi):
        bm_r = bmesh.new()
        uv_l = bm_r.loops.layers.uv.new("UVMap")
        ny_r, nx_r = 44, 12
        y_a, y_b = y_min - 1.35, y_max + 1.35
        thick = 0.34
        tv, bv = [], []
        for ix in range(nx_r + 1):
            tx = ix / nx_r
            lx = x_lo + (x_hi - x_lo) * tx
            lz = z_lo + (z_hi - z_lo) * tx + 0.16
            tr, br = [], []
            for iy in range(ny_r + 1):
                ty = iy / ny_r
                ly = y_a + (y_b - y_a) * ty
                jit = rng.uniform(-0.10, 0.10) if (ix == 0 or ix == nx_r) else 0.0
                shag = 0.055 * math.sin(ty * 34.0 + tx * 8.0) + rng.uniform(-0.03, 0.03)
                tr.append(bm_r.verts.new((lx + jit, ly, lz + thick + shag)))
                br.append(bm_r.verts.new((lx + jit * 0.4, ly, lz)))
            tv.append(tr)
            bv.append(br)

        def _q(v0, v1, v2, v3, u0, u1, w0, w1):
            f = bm_r.faces.new((v0, v1, v2, v3))
            f.smooth = True
            for lp, uv in zip(f.loops, [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]):
                lp[uv_l].uv = uv

        for ix in range(nx_r):
            for iy in range(ny_r):
                u0, u1 = iy / ny_r, (iy + 1) / ny_r
                w0, w1 = ix / nx_r, (ix + 1) / nx_r
                _q(tv[ix][iy], tv[ix][iy + 1], tv[ix + 1][iy + 1], tv[ix + 1][iy], u0, u1, w0, w1)
                _q(bv[ix][iy], bv[ix + 1][iy], bv[ix + 1][iy + 1], bv[ix][iy + 1], u0, u1, w0, w1)
        for iy in range(ny_r):
            _q(bv[0][iy], bv[0][iy + 1], tv[0][iy + 1], tv[0][iy], 0, 1, 0, 0.2)
            _q(bv[nx_r][iy + 1], bv[nx_r][iy], tv[nx_r][iy], tv[nx_r][iy + 1], 0, 1, 0, 0.2)
        for ix in range(nx_r):
            _q(bv[ix + 1][0], bv[ix][0], tv[ix][0], tv[ix + 1][0], 0, 1, 0, 0.2)
            _q(bv[ix][ny_r], bv[ix + 1][ny_r], tv[ix + 1][ny_r], tv[ix][ny_r], 0, 1, 0, 0.2)
        mr = bpy.data.meshes.new(sname)
        bm_r.to_mesh(mr)
        bm_r.free()
        or_ = bpy.data.objects.new(sname, mr)
        or_.data.materials.append(mat_thatch)
        col.objects.link(or_)

        # 顺坡密排粗椽条
        for ir in range(28):
            ry = y_a + 0.3 + (y_b - y_a - 0.6) * ir / 27.0
            add_cyl(f"{sname}_Raf_{ir}", (x_lo, ry, z_lo + 0.06), (x_hi, ry, z_hi + 0.06), 0.068, 0.068, mat_wood, col, 6)

    _roof_slope("HallRoof_Front", x_front - 1.35, eave_z - 0.55, x_mid + 0.05, ridge_z)
    _roof_slope("HallRoof_Back", x_back + 1.35, eave_z - 0.55, x_mid - 0.05, ridge_z)

    # 4. 6 座穿顶巨型周代竖式熔铜连炉（每座位于一个开间正中！）
    furnace_ys = [-8.2, -1.6, 5.0, 11.6, 18.2, 24.8]
    for idx, fy in enumerate(furnace_ys):
        fx = x_mid + 0.65
        fz = z_plat
        # (a) 炉体：厚重圆柱底座（r=2.1m, h=2.8m）+ 锥形高炉身直穿屋顶至 Z=11.4m！
        bm_fn = bmesh.new()
        segs, rings = 26, 16
        total_h = 10.6
        rv = []
        for ir in range(rings + 1):
            v = ir / rings
            z = v * total_h
            if v < 0.26:
                r = 2.05 - 0.12 * (v / 0.26)
            else:
                tv = (v - 0.26) / 0.74
                r = 1.93 * (1.0 - 0.58 * tv)
            row = []
            for iseg in range(segs):
                th = 2 * math.pi * iseg / segs
                lx, ly = r * math.cos(th), r * math.sin(th)
                # 朝前左（-X 略偏 -Y）开深凹炽热拱形熔铜炉膛！
                if lx < -r * 0.45 and abs(ly) < 0.92:
                    arch_z = 1.95 * math.sqrt(max(0.0, 1.0 - (ly / 0.92) ** 2))
                    if z < arch_z:
                        lx = -r * 0.12
                row.append(bm_fn.verts.new((lx, ly, z)))
            rv.append(row)
        for ir in range(rings):
            for iseg in range(segs):
                nseg = (iseg + 1) % segs
                f = bm_fn.faces.new((rv[ir][iseg], rv[ir][nseg], rv[ir + 1][nseg], rv[ir + 1][iseg]))
                f.smooth = True
        mfn = bpy.data.meshes.new(f"SmeltFurnace_{idx}")
        bm_fn.to_mesh(mfn)
        bm_fn.free()
        ofn = bpy.data.objects.new(f"SmeltFurnace_{idx}", mfn)
        ofn.location = (fx, fy, fz - 0.05)
        ofn.rotation_euler = (0, 0, math.radians(52))
        ofn.data.materials.append(mat_furnace)
        apply_weathering(ofn, strength=0.065, subdiv=1, tex_name="Z09_FnDisp", scale=0.45)
        col.objects.link(ofn)

        # 铁箍加固带（3 道环箍炉身）
        for hz, hr in [(3.1, 1.88), (4.6, 1.56), (6.0, 1.28)]:
            add_cyl(f"FnHoop_{idx}_{hz:.1f}", (fx, fy, fz + hz), (fx, fy, fz + hz + 0.10), hr, hr, mat_iron, col, 20)

        # 围绕炉腰的木加料栈台护栏与斜木梯
        gz = fz + 2.85
        for k in range(4):
            a0 = math.radians(-145 + k * 50)
            a1 = math.radians(-145 + (k + 1) * 50)
            r_g = 2.45
            p0 = (fx + r_g * math.cos(a0), fy + r_g * math.sin(a0), gz)
            p1 = (fx + r_g * math.cos(a1), fy + r_g * math.sin(a1), gz)
            add_cyl(f"FnGal_{idx}_{k}", p0, p1, 0.08, 0.08, mat_wood, col, 7)
            add_cyl(f"FnRail_{idx}_{k}", (p0[0], p0[1], gz + 0.85), (p1[0], p1[1], gz + 0.85), 0.055, 0.055, mat_wood, col, 6)
            add_cyl(f"FnGPost_{idx}_{k}", (p0[0], p0[1], fz), (p0[0], p0[1], gz + 0.92), 0.075, 0.070, mat_wood, col, 7)
        # 靠炉斜木梯（放在炉体右后侧，绝不遮挡正朝镜头的炽热拱形炉口！）
        lx0, ly0 = fx + 1.55, fy - 2.35
        lx1, ly1 = fx + 1.15, fy - 1.65
        add_cyl(f"FnLadL_{idx}", (lx0 - 0.24, ly0, fz), (lx1 - 0.24, ly1, gz + 0.6), 0.04, 0.036, mat_wood, col, 6)
        add_cyl(f"FnLadR_{idx}", (lx0 + 0.24, ly0, fz), (lx1 + 0.24, ly1, gz + 0.6), 0.04, 0.036, mat_wood, col, 6)
        for rg in range(1, 8):
            t = rg / 8.0
            cx_r = lx0 + (lx1 - lx0) * t
            cy_r = ly0 + (ly1 - ly0) * t
            cz_r = fz + (gz + 0.6 - fz) * t
            add_cyl(f"FnRung_{idx}_{rg}", (cx_r - 0.24, cy_r, cz_r), (cx_r + 0.24, cy_r, cz_r), 0.025, 0.025, mat_wood, col, 5)

        # (b) 正朝镜头斜前方的炽热拱形熔铜炉膛烈焰 + 强暖橙火光！
        rot_fn = Matrix.Rotation(math.radians(52), 4, 'Z')
        for fk in range(4):
            bm_fl = bmesh.new()
            bmesh.ops.create_cone(bm_fl, cap_ends=True, cap_tris=False, segments=8, radius1=0.28, radius2=0.04, depth=rng.uniform(0.65, 1.15))
            mfl = bpy.data.meshes.new(f"FnFlame_{idx}_{fk}")
            bm_fl.to_mesh(mfl)
            bm_fl.free()
            ofl = bpy.data.objects.new(f"FnFlame_{idx}_{fk}", mfl)
            ofl.location = rot_fn @ Vector((-1.15, rng.uniform(-0.36, 0.36), 0.55)) + Vector((fx, fy, fz))
            ofl.visible_volume_scatter = False
            ofl.data.materials.append(mat_molten)
            col.objects.link(ofl)
        lp = rot_fn @ Vector((-2.35, 0.0, 1.05)) + Vector((fx, fy, fz))
        add_safe_point_light(f"FnGlow_{idx}", lp, 1550.0, (1.0, 0.42, 0.09), 0.55, col)

        # (c) 穿顶高烟囱冲天翻滚浓烟（清晰浓厚，随风飘向左上方阴云天空！）
        for si in range(5):
            t = si / 4.0
            bm_sm = bmesh.new()
            bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
            sc = 0.95 + t * 2.45
            bmesh.ops.scale(bm_sm, vec=(sc * 0.95, sc * 1.15, sc * 1.25), verts=bm_sm.verts)
            msm = bpy.data.meshes.new(f"FnSmoke_{idx}_{si}")
            bm_sm.to_mesh(msm)
            bm_sm.free()
            osm = bpy.data.objects.new(f"FnSmoke_{idx}_{si}", msm)
            osm.location = (fx - t * 2.2, fy + t * 4.5 + rng.uniform(-0.3, 0.3), fz + total_h + 0.45 + t * 7.8)
            osm.visible_shadow = False
            osm.visible_glossy = False
            osm.data.materials.append(mat_smoke)
            col.objects.link(osm)


# ==============================================================================
# 4. 前景双木吊架浇铸熔铜、下沉范坑、金属铜锭与工匠群像
# ==============================================================================
def build_molten_crucible_crane(name, loc, yaw_deg, mat_wood, mat_iron, mat_molten, mat_clay, col):
    """前景左极具张力的周代重木悬臂吊架：吊起炽热发光熔铜大坩埚，正向地面陶范倾倒通红铜液！"""
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    # 重木底座与 A 字支柱 + 悬挑大吊臂
    add_cyl(f"{name}_BaseL", to_w(-1.1, -0.75, 0.12), to_w(1.1, -0.75, 0.12), 0.11, 0.11, mat_wood, col, 7)
    add_cyl(f"{name}_BaseR", to_w(-1.1, 0.75, 0.12), to_w(1.1, 0.75, 0.12), 0.11, 0.11, mat_wood, col, 7)
    add_cyl(f"{name}_Post", to_w(-0.65, 0.0, 0.12), to_w(-0.65, 0.0, 4.15), 0.16, 0.14, mat_wood, col, 9)
    add_cyl(f"{name}_StrutL", to_w(-0.65, -0.72, 0.12), to_w(-0.65, 0.0, 2.85), 0.10, 0.09, mat_wood, col, 7)
    add_cyl(f"{name}_StrutR", to_w(-0.65, 0.72, 0.12), to_w(-0.65, 0.0, 2.85), 0.10, 0.09, mat_wood, col, 7)
    add_cyl(f"{name}_Boom", to_w(-1.05, 0.0, 3.65), to_w(2.15, 0.0, 4.65), 0.13, 0.11, mat_wood, col, 8)
    add_cyl(f"{name}_Knee", to_w(-0.65, 0.0, 2.65), to_w(0.85, 0.0, 4.25), 0.09, 0.085, mat_wood, col, 7)

    # 铁链吊挂黑铁/陶土外壳大坩埚（仅壶口液态熔铜与倾泻铜水柱白炽发光，绝不变成发光白砖！）
    hx, hy, hz = 1.75, 0.0, 2.25
    add_cyl(f"{name}_Chain", to_w(hx, hy, 4.52), to_w(hx, hy, hz + 0.45), 0.025, 0.025, mat_iron, col, 6)
    bm_c = bmesh.new()
    bmesh.ops.create_cone(bm_c, cap_ends=True, cap_tris=False, segments=18, radius1=0.32, radius2=0.44, depth=0.68)
    mc = bpy.data.meshes.new(f"{name}_Crucible")
    bm_c.to_mesh(mc)
    bm_c.free()
    oc = bpy.data.objects.new(f"{name}_Crucible", mc)
    oc.location = to_w(hx, hy, hz)
    oc.rotation_euler = (0, math.radians(22), ang)
    oc.data.materials.append(mat_iron)
    col.objects.link(oc)
    # 坩埚口内炽热熔铜液面
    bm_ct = bmesh.new()
    bmesh.ops.create_cone(bm_ct, cap_ends=True, cap_tris=False, segments=16, radius1=0.38, radius2=0.38, depth=0.06)
    mct = bpy.data.meshes.new(f"{name}_CrucTop")
    bm_ct.to_mesh(mct)
    bm_ct.free()
    oct_ = bpy.data.objects.new(f"{name}_CrucTop", mct)
    oct_.location = to_w(hx + 0.10, hy, hz + 0.30)
    oct_.rotation_euler = (0, math.radians(22), ang)
    oct_.visible_volume_scatter = False
    oct_.data.materials.append(mat_molten)
    col.objects.link(oct_)

    # 倾泻而下的白炽液态铜水柱 + 地面发红受液大陶范池！
    ps = add_cyl(f"{name}_PourStream", to_w(hx + 0.34, hy, hz + 0.14), to_w(hx + 0.42, hy, 0.68), 0.042, 0.065, mat_molten, col, 8)
    if ps:
        ps.visible_volume_scatter = False
    bm_m = bmesh.new()
    bmesh.ops.create_cone(bm_m, cap_ends=True, cap_tris=False, segments=18, radius1=0.58, radius2=0.68, depth=0.72)
    mm = bpy.data.meshes.new(f"{name}_CatchMold")
    bm_m.to_mesh(mm)
    bm_m.free()
    om = bpy.data.objects.new(f"{name}_CatchMold", mm)
    om.location = to_w(hx + 0.42, hy, 0.36)
    om.data.materials.append(mat_clay)
    col.objects.link(om)

    bm_pl = bmesh.new()
    bmesh.ops.create_cone(bm_pl, cap_ends=True, cap_tris=False, segments=16, radius1=0.52, radius2=0.52, depth=0.06)
    mpl = bpy.data.meshes.new(f"{name}_MoltenPool")
    bm_pl.to_mesh(mpl)
    bm_pl.free()
    opl = bpy.data.objects.new(f"{name}_MoltenPool", mpl)
    opl.location = to_w(hx + 0.42, hy, 0.72)
    opl.visible_volume_scatter = False
    opl.data.materials.append(mat_molten)
    col.objects.link(opl)

    add_safe_point_light(f"{name}_MoltenGlow", to_w(hx + 0.35, hy, 1.45), 1450.0, (1.0, 0.48, 0.10), 0.48, col)


def build_foundry_worker(name, loc, yaw_deg, mats, col, rng, holding_rod=True):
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
            f = bm.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i]))
            f.smooth = True
    mt = bpy.data.meshes.new(f"{name}_Tunic")
    bm.to_mesh(mt)
    bm.free()
    ot = bpy.data.objects.new(f"{name}_Tunic", mt)
    ot.location = base
    ot.rotation_euler = (0, 0, ang)
    ot.data.materials.append(mat_t)
    col.objects.link(ot)

    bm_h = bmesh.new()
    bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=8, radius=0.105)
    mh = bpy.data.meshes.new(f"{name}_Head")
    bm_h.to_mesh(mh)
    bm_h.free()
    oh = bpy.data.objects.new(f"{name}_Head", mh)
    oh.location = to_w(0.0, 0.24, 1.50)
    oh.data.materials.append(mats["skin"])
    col.objects.link(oh)

    # 双臂与长铁钎
    add_cyl(f"{name}_AL", to_w(-0.22, 0.18, 1.24), to_w(-0.14, 0.62, 0.96), 0.056, 0.042, mat_t, col, 6)
    add_cyl(f"{name}_AR", to_w(0.22, 0.18, 1.24), to_w(0.14, 0.62, 0.98), 0.056, 0.042, mat_t, col, 6)
    if holding_rod:
        add_cyl(f"{name}_Rod", to_w(0.18, 0.45, 1.05), to_w(-0.18, 1.85, 0.62), 0.018, 0.016, mats["iron"], col, 6)


# ==============================================================================
# 5. 主组装流程
# ==============================================================================
def build_z09_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261216)

    setup_z09_lighting(scene)

    c_ter = make_col("01_Yard_Cliff")
    c_hal = make_col("02_SmeltingHall_Furnaces")
    c_prp = make_col("03_Cranes_Pits_Ingots")
    c_fig = make_col("04_FoundryWorkers")
    c_cam = make_col("05_Camera")

    mat_ground = make_foundry_ground_mat()
    mat_furnace = make_furnace_clay_mat()
    mat_stone = make_stone_mat()
    mat_wood = make_wood_mat("Z09_RoughTimber", "rough_wood", val=0.38, sat=0.40, tint_rgb=(0.74, 0.65, 0.54))
    mat_thatch = make_thatch_mat()
    mat_molten = make_molten_bronze_mat("Z09_Molten", strength=14.0)
    mat_smoke = make_chimney_smoke_mat("Z09_Smoke", col=(0.22, 0.23, 0.24), density=1.18)
    mat_iron = make_metal_mat("Z09_Iron", (0.055, 0.052, 0.048), rough=0.58, metal=0.82)
    mat_copper = make_metal_mat("Z09_CopperIngot", (0.48, 0.21, 0.12), rough=0.40, metal=0.90)
    mat_bronze = make_metal_mat("Z09_PatinatedBronze", (0.075, 0.145, 0.105), rough=0.56, metal=0.55)

    worker_mats = {
        "tunics": [
            make_cloth_mat("Z09_T1", (0.095, 0.076, 0.056)),
            make_cloth_mat("Z09_T2", (0.078, 0.064, 0.048)),
            make_cloth_mat("Z09_T3", (0.118, 0.092, 0.065)),
        ],
        "pants": make_cloth_mat("Z09_Pants", (0.052, 0.042, 0.032)),
        "skin": make_cloth_mat("Z09_Skin", (0.19, 0.112, 0.072)),
        "iron": mat_iron,
    }

    # 1. 宽阔铸坊泥土地坪 + 后背侵蚀黄土高崖护壁 + 远山轮廓
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=72, y_segments=72, size=55.0)
    for v in bm_g.verts:
        v.co.z = 0.05 * math.sin(v.co.x * 0.35) * math.cos(v.co.y * 0.30)
    mg = bpy.data.meshes.new("Z09_YardGround")
    bm_g.to_mesh(mg)
    bm_g.free()
    og = bpy.data.objects.new("Z09_YardGround", mg)
    og.location = (0.0, 12.0, 0.0)
    for p in og.data.polygons:
        p.use_smooth = True
    og.data.materials.append(mat_ground)
    c_ter.objects.link(og)

    # 后背黄土切崖（X = 11.5 .. 22.0m, 沿大棚后侧绵延）
    bm_cl = bmesh.new()
    bmesh.ops.create_cube(bm_cl, size=1.0)
    bmesh.ops.scale(bm_cl, vec=(14.0, 72.0, 6.2), verts=bm_cl.verts)
    bmesh.ops.subdivide_edges(bm_cl, edges=bm_cl.edges[:], cuts=6, use_grid_fill=True)
    mcl = bpy.data.meshes.new("BackLoessCliff")
    bm_cl.to_mesh(mcl)
    bm_cl.free()
    ocl = bpy.data.objects.new("BackLoessCliff", mcl)
    ocl.location = (18.5, 16.0, 2.9)
    ocl.data.materials.append(mat_furnace)
    apply_weathering(ocl, strength=0.35, subdiv=1, tex_name="Z09_CliffDisp", ttype='VORONOI', scale=1.2)
    c_ter.objects.link(ocl)

    # 远左雾中山坡 + 2 座周代茅草工匠作坊小屋 + CC0 真实远林剪影（彻底消除光秃灰沙丘！）
    for h_i, (hx, hy, hw, hd, hh) in enumerate([(-21.0, 26.0, 6.2, 4.4, 2.8), (-13.5, 36.5, 5.8, 4.2, 2.7)]):
        bm_hb = bmesh.new()
        bmesh.ops.create_cube(bm_hb, size=1.0)
        bmesh.ops.scale(bm_hb, vec=(hw, hd, hh), verts=bm_hb.verts)
        mhb = bpy.data.meshes.new(f"FarHutBody_{h_i}")
        bm_hb.to_mesh(mhb)
        bm_hb.free()
        ohb = bpy.data.objects.new(f"FarHutBody_{h_i}", mhb)
        ohb.location = (hx, hy, hh * 0.5)
        ohb.data.materials.append(mat_furnace)
        c_ter.objects.link(ohb)
        bm_hr = bmesh.new()
        bmesh.ops.create_cone(bm_hr, cap_ends=True, cap_tris=False, segments=4, radius1=hw * 0.80, radius2=0.1, depth=2.1)
        mhr = bpy.data.meshes.new(f"FarHutRoof_{h_i}")
        bm_hr.to_mesh(mhr)
        bm_hr.free()
        ohr = bpy.data.objects.new(f"FarHutRoof_{h_i}", mhr)
        ohr.location = (hx, hy, hh + 0.95)
        ohr.rotation_euler = (0, 0, math.radians(45))
        ohr.data.materials.append(mat_thatch)
        c_ter.objects.link(ohr)

    # 导入真实 CC0 远景雾林树木（种在 Y=44..62m 柔化天际线！）
    tree_dir = os.path.join(CC0_DIR, "island_tree_02")
    if os.path.isdir(tree_dir):
        gltfs = [f for f in os.listdir(tree_dir) if f.endswith(".gltf") or f.endswith(".glb")]
        if gltfs:
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=os.path.join(tree_dir, gltfs[0]))
            added = [o for o in bpy.data.objects if o not in before]
            meshes = [o for o in added if o.type == 'MESH']
            if meshes:
                hero_t = max(meshes, key=lambda o: len(o.data.vertices))
                for o in added:
                    if o != hero_t:
                        bpy.data.objects.remove(o, do_unlink=True)
                hero_t.parent = None
                hero_t.matrix_world = Matrix.Identity(4)
                hero_t.location = (0, 0, -200)
                for c in list(hero_t.users_collection):
                    c.objects.unlink(hero_t)
                c_ter.objects.link(hero_t)
                for m in hero_t.data.materials:
                    if m and m.use_nodes:
                        for n in m.node_tree.nodes:
                            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].is_linked:
                                src = n.inputs["Base Color"].links[0].from_socket
                                hsv = m.node_tree.nodes.new("ShaderNodeHueSaturation")
                                hsv.inputs["Saturation"].default_value = 0.35
                                hsv.inputs["Value"].default_value = 0.55
                                m.node_tree.links.new(src, hsv.inputs["Color"])
                                m.node_tree.links.new(hsv.outputs["Color"], n.inputs["Base Color"])
                for ti, (tx, ty, sc) in enumerate([
                    (-26.0, 38.0, 2.4), (-19.0, 44.0, 2.8), (-11.0, 48.0, 2.6),
                    (-3.0,  52.0, 2.9), (-32.0, 32.0, 2.5), (16.0,  46.0, 2.6),
                ]):
                    ot = hero_t.copy()
                    ot.name = f"Z09_MistTree_{ti}"
                    ot.location = (tx, ty, -0.45)
                    ot.scale = (sc, sc, sc * rng.uniform(0.9, 1.15))
                    ot.rotation_euler = (0, 0, rng.uniform(0, 6.28))
                    c_ter.objects.link(ot)

    # 2. 宏伟百步熔铜连炉大棚 + 6 座穿顶竖式熔铜炉
    build_mega_smelting_hall(c_hal, mat_stone, mat_wood, mat_thatch, mat_furnace, mat_molten, mat_smoke, mat_iron, mat_ground, rng)

    # 3. 炉前炽热大坩埚（每座主炉前放一只发光熔铜坩埚！）
    for idx, fy in enumerate([-6.2, -0.2, 6.4, 12.8]):
        bm_cr = bmesh.new()
        bmesh.ops.create_cone(bm_cr, cap_ends=True, cap_tris=False, segments=16, radius1=0.45, radius2=0.62, depth=0.72)
        mcr = bpy.data.meshes.new(f"PlatformCrucible_{idx}")
        bm_cr.to_mesh(mcr)
        bm_cr.free()
        ocr = bpy.data.objects.new(f"PlatformCrucible_{idx}", mcr)
        ocr.location = (0.4, fy, 1.25 + 0.36)
        ocr.data.materials.append(mat_iron)
        c_prp.objects.link(ocr)
        bm_m = bmesh.new()
        bmesh.ops.create_cone(bm_m, cap_ends=True, cap_tris=False, segments=14, radius1=0.54, radius2=0.54, depth=0.05)
        mm = bpy.data.meshes.new(f"PlatMolten_{idx}")
        bm_m.to_mesh(mm)
        bm_m.free()
        om = bpy.data.objects.new(f"PlatMolten_{idx}", mm)
        om.location = (0.4, fy, 1.25 + 0.72)
        om.visible_volume_scatter = False
        om.data.materials.append(mat_molten)
        c_prp.objects.link(om)
        add_safe_point_light(f"PlatCrucGlow_{idx}", (0.4, fy, 2.25), 620.0, (1.0, 0.48, 0.12), 0.36, c_prp)

    # 4. 前景左双木吊架浇铸熔铜作业组（参考图左下最抓眼的动态焦点！）
    build_molten_crucible_crane("Crane_FG_Left", (-11.8, -5.8, 0.0), 18, mat_wood, mat_iron, mat_molten, mat_furnace, c_prp)
    build_molten_crucible_crane("Crane_Mid_Left", (-12.5, 4.8, 0.0), 14, mat_wood, mat_iron, mat_molten, mat_furnace, c_prp)

    # 前景苔石砌筑范坑护边 + 坑内高大陶范 + 炭堆 + 铁足炭火盆 + 青石冷却水槽！
    for idx, (px, py) in enumerate([(-6.4, -7.8), (-4.6, -5.2)]):
        # 坑口四边矮苔石护框（取代平黑板，更有下沉范坑质感！）
        for lx, ly, sx, sy in [(-1.05, 0, 0.22, 1.8), (1.05, 0, 0.22, 1.8), (0, -0.82, 2.2, 0.22), (0, 0.82, 2.2, 0.22)]:
            bm_r = bmesh.new()
            bmesh.ops.create_cube(bm_r, size=1.0)
            bmesh.ops.scale(bm_r, vec=(sx, sy, 0.24), verts=bm_r.verts)
            mr = bpy.data.meshes.new(f"PitRim_{idx}")
            bm_r.to_mesh(mr)
            bm_r.free()
            or_ = bpy.data.objects.new(f"PitRim_{idx}", mr)
            or_.location = (px + lx, py + ly, 0.10)
            or_.data.materials.append(mat_stone)
            c_prp.objects.link(or_)
        # 坑内竖立的大型青铜鼎/钟陶范
        bm_pm = bmesh.new()
        bmesh.ops.create_cone(bm_pm, cap_ends=True, cap_tris=False, segments=18, radius1=0.42, radius2=0.54, depth=1.12)
        mpm = bpy.data.meshes.new(f"PitTallMold_{idx}")
        bm_pm.to_mesh(mpm)
        bm_pm.free()
        opm = bpy.data.objects.new(f"PitTallMold_{idx}", mpm)
        opm.location = (px + 0.35, py, 0.54)
        opm.data.materials.append(mat_furnace)
        c_prp.objects.link(opm)

    # 平台前缘与浇铸场堆叠黑炭堆 + 铁足炭火盆 + 叠摞小坩埚
    for ci, (cx_c, cy_c) in enumerate([(-6.8, -1.8), (-2.2, -11.5)]):
        bm_ch = bmesh.new()
        for k in range(22):
            a = rng.uniform(0, 6.28)
            r = rng.random() ** 0.6 * 0.95
            ret = bmesh.ops.create_icosphere(bm_ch, subdivisions=1, radius=rng.uniform(0.08, 0.18))
            for v in ret["verts"]:
                v.co += Vector((math.cos(a) * r, math.sin(a) * r, max(0.04, (1.0 - r) * 0.42)))
        mch = bpy.data.meshes.new(f"CharcoalHeap_{ci}")
        bm_ch.to_mesh(mch)
        bm_ch.free()
        och = bpy.data.objects.new(f"CharcoalHeap_{ci}", mch)
        och.location = (cx_c, cy_c, 0.0)
        och.data.materials.append(mat_iron)
        c_prp.objects.link(och)

    # 青石冷却水槽（前景右中）
    bm_tr = bmesh.new()
    bmesh.ops.create_cube(bm_tr, size=1.0)
    bmesh.ops.scale(bm_tr, vec=(1.25, 2.25, 0.72), verts=bm_tr.verts)
    mtr = bpy.data.meshes.new("QuenchStoneTrough")
    bm_tr.to_mesh(mtr)
    bm_tr.free()
    otr = bpy.data.objects.new("QuenchStoneTrough", mtr)
    otr.location = (-3.6, -9.8, 0.36)
    otr.data.materials.append(mat_stone)
    apply_weathering(otr, strength=0.03, subdiv=1, tex_name="Z09_TroughDisp", scale=0.35)
    c_prp.objects.link(otr)

    # 码放整齐的红铜锭堆（前景右下）
    for r in range(3):
        for c_i in range(4 - r):
            bm_ig = bmesh.new()
            bmesh.ops.create_cube(bm_ig, size=1.0)
            bmesh.ops.scale(bm_ig, vec=(0.48, 0.20, 0.12), verts=bm_ig.verts)
            mig = bpy.data.meshes.new(f"CopperIngot_{r}_{c_i}")
            bm_ig.to_mesh(mig)
            bm_ig.free()
            oig = bpy.data.objects.new(f"CopperIngot_{r}_{c_i}", mig)
            oig.location = (-3.2 + c_i * 0.24 + r * 0.12, -12.6, 0.08 + r * 0.13)
            oig.rotation_euler = (0, 0, math.radians(14))
            oig.data.materials.append(mat_copper)
            c_prp.objects.link(oig)

    # 绿锈青铜鼎（前景左浇铸场，手写精准三足双耳西周大鼎）
    cx_d, cy_d, cz_d, sd = -9.4, -9.2, 0.0, 1.15
    bm_d = bmesh.new()
    segs_d = 20
    rings_d = [(0.28 * sd, 0.14 * sd), (0.40 * sd, 0.30 * sd), (0.58 * sd, 0.34 * sd), (0.76 * sd, 0.36 * sd)]
    rv_d = [[bm_d.verts.new((r * math.cos(2 * math.pi * i / segs_d), r * math.sin(2 * math.pi * i / segs_d), z)) for i in range(segs_d)] for (z, r) in rings_d]
    for r in range(len(rv_d) - 1):
        for i in range(segs_d):
            ni = (i + 1) % segs_d
            bm_d.faces.new((rv_d[r][i], rv_d[r][ni], rv_d[r + 1][ni], rv_d[r + 1][i])).smooth = True
    md = bpy.data.meshes.new("Z09_FG_DingBody")
    bm_d.to_mesh(md)
    bm_d.free()
    od = bpy.data.objects.new("Z09_FG_DingBody", md)
    od.location = (cx_d, cy_d, cz_d)
    od.data.materials.append(mat_bronze)
    c_prp.objects.link(od)
    for k in range(3):
        a = k * 2.094
        add_cyl(f"Z09_DingLeg_{k}", (cx_d + math.cos(a) * 0.22 * sd, cy_d + math.sin(a) * 0.22 * sd, 0.36 * sd),
                (cx_d + math.cos(a) * 0.24 * sd, cy_d + math.sin(a) * 0.24 * sd, 0.0), 0.055 * sd, 0.045 * sd, mat_bronze, c_prp, 8)

    # 5. 12 名熔铸与浇铸工匠
    workers = [
        ("FW_1", (-10.5, -7.2, 0.0),   42, True),
        ("FW_2", (-8.8,  -5.6, 0.0),  148, True),
        ("FW_3", (-8.4,  -8.4, 0.0),   24, True),
        ("FW_4", (-7.0,  -9.6, 0.0),  -38, False),
        ("FW_5", (-10.8,  3.2, 0.0),   32, True),
        ("FW_6", (2.2,   -7.8, 1.25), -78, True),
        ("FW_7", (1.6,   -3.8, 1.25), -54, True),
        ("FW_8", (0.2,   -1.2, 1.25), -88, True),
        ("FW_9", (1.8,    3.6, 1.25), -68, True),
        ("FW_10", (1.5,   9.8, 1.25), -74, True),
        ("FW_11", (-0.6,  6.8, 1.25), -42, False),
        ("FW_12", (1.2,  16.2, 1.25), -72, True),
    ]
    for wn, wl, wy, hr in workers:
        build_foundry_worker(wn, wl, wy, worker_mats, c_fig, rng, holding_rod=hr)

    # 6. 23.5mm 3/4 宏大工业史诗斜透视机位（六座冒烟连炉大棚铺满画幅主体！）
    cam_d = bpy.data.cameras.new("Z09_HeroCam")
    cam_d.lens = 23.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 350.0
    cam_o = bpy.data.objects.new("Z09_HeroCam", cam_d)
    cam_o.location = (-12.0, -21.8, 5.45)
    direction = Vector((1.6, 6.2, 3.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z09_百步熔铜连炉大棚.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z09_百步熔铜连炉大棚.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z09 v1 Photoreal Bronze Smelting Hall rendered: {out_jpg}")


if __name__ == "__main__":
    build_z09_scene()
