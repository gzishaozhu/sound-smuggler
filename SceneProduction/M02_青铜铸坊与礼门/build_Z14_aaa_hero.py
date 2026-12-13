# -*- coding: utf-8 -*-
"""
Z14 青铜导声槽总控水闸亭 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代声学水利奇观“三道青铜导声槽 + 总控重木水闸亭”：
1. 【22mm 庄严中轴对称水利宏构构图】：
   - 前景四座巨石砌筑分水堤墩，夹峙三条奔腾翻涌白沫的急流明渠；
   - 三条明渠内壁全部镶嵌标志性的【弧面肋筋绿锈青铜导声槽】（每壁十余道厚重铸铜弧形加强肋，泛出湿润古青铜金属光泽！）；
   - 四座石墩前端各置重型【木滚筒卷扬绞盘】，粗麻缆绳斜拉连接至后方三座【青铜铆钉总控水闸门】，配 6 名合力绞闸工匠；
2. 【跨溪五开间重木茅草水闸长亭 + 两岸编钟验声台 + 远山飞瀑雾岚】：
   - 高踞 5.6m 巨木石础之上的 24m 宽大跨度悬山顶重木茅草总控长亭，横贯整座溪谷；
   - 左右对称苔石与夯土阶台之上，各矗立一座【挂钟验声青铜编钟架】、燃火青铜炭盆与登台石阶；
   - 穿亭望去，正中远景一道飞泻白练溪瀑从雾气缭绕的苍翠山谷中奔涌而来！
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


def apply_weathering(obj, strength=0.045, subdiv=2, tex_name="Z14_Disp", ttype='CLOUDS', scale=0.35):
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
# 1. 阴云山谷水雾光照 + Mist 远山薄雾合成
# ==============================================================================
def setup_z14_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z14_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.42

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
        hsv.inputs["Value"].default_value = 0.94
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.inputs["Factor"].default_value = 0.30
        tint.inputs[7].default_value = (0.70, 0.75, 0.76, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        nt.links.new(tint.outputs[2], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.70, 0.75, 0.76, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sd = bpy.data.lights.new("Z14_ValleySun", type='SUN')
    sd.energy = 1.45
    sd.angle = math.radians(26.0)
    sd.color = (0.94, 0.96, 0.96)
    so = bpy.data.objects.new("Z14_ValleySun", sd)
    so.rotation_euler = (math.radians(45.0), math.radians(-14.0), math.radians(22.0))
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
    scene.world.mist_settings.start = 20.0
    scene.world.mist_settings.depth = 75.0
    scene.world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_Z14_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    scene.compositing_node_group = ng
    cnt, cl = ng.nodes, ng.links
    rl = cnt.new("CompositorNodeRLayers")
    out_n = cnt.new("NodeGroupOutput")

    m_mul = cnt.new("ShaderNodeMath")
    m_mul.operation = 'MULTIPLY'
    m_mul.inputs[1].default_value = 0.44
    cl.new(rl.outputs["Mist"], m_mul.inputs[0])
    m_mix = cnt.new("ShaderNodeMix")
    m_mix.data_type = 'RGBA'
    m_mix.inputs[7].default_value = (0.74, 0.78, 0.80, 1.0)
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
# 2. 2K PBR 材质（奔腾白沫急流、绿锈青铜导声槽、苔石、夯土、茅草）
# ==============================================================================
def make_rushing_whitewater_mat():
    """奔腾翻涌白沫溪水（沿 Y 方向拉长的急流泡沫波纹 + 深青水底反射！）"""
    m = bpy.data.materials.new("Z14_RushingWater")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.68
    bsdf.inputs["Coat Weight"].default_value = 0.72
    bsdf.inputs["Coat Roughness"].default_value = 0.06
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    # 沿水流 Y 轴拉长的泡沫条纹
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 0.42, 1.0)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.34
    cr.color_ramp.elements[0].color = (0.045, 0.075, 0.072, 1.0)    # 深青溪流
    e1 = cr.color_ramp.elements.new(0.56)
    e1.color = (0.28, 0.36, 0.36, 1.0)                               # 翻涌浅青浪
    cr.color_ramp.elements[2].position = 0.74
    cr.color_ramp.elements[2].color = (0.78, 0.83, 0.84, 1.0)       # 洁白急流泡沫
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    mr_r = nt.nodes.new("ShaderNodeMapRange")
    mr_r.inputs["From Min"].default_value = 0.34
    mr_r.inputs["From Max"].default_value = 0.74
    mr_r.inputs["To Min"].default_value = 0.06
    mr_r.inputs["To Max"].default_value = 0.34
    nt.links.new(ns.outputs["Fac"], mr_r.inputs["Value"])
    nt.links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.38
    bp.inputs["Distance"].default_value = 0.035
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_acoustic_bronze_mat():
    """湿润古绿锈青铜导声槽与水闸金属（green_metal_rust + 湿润低粗糙度金属光泽！）"""
    m = bpy.data.materials.new("Z14_AcousticBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.74
    bsdf.inputs["Roughness"].default_value = 0.38
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.4, 1.4, 1.4)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "green_metal_rust", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.76
    hsv.inputs["Value"].default_value = 0.62
    nt.links.new(a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.65
    tint.inputs[7].default_value = (0.58, 0.76, 0.60, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.65
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.60
    bp.inputs["Distance"].default_value = 0.018
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_box_mat(name, folder, val=0.55, sat=0.44, tint_rgb=(0.82, 0.78, 0.72), scale=0.65, rough=0.86, bump=1.05):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a = _add_box_tex(nt, os.path.join(lib.TEX_AAA, folder, "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.78
    tint.inputs[7].default_value = (*tint_rgb, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.04
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_thatch_mat():
    """无缝世界空间重木长亭芦苇茅草屋顶（叠加世界尺度风化明暗斑块，彻底消除竖向接缝条纹！）"""
    m = bpy.data.materials.new("Z14_BridgeThatch")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.93
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.48, 0.48, 0.48)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "reed_roof_04", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"], blend=0.35)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.46
    hsv.inputs["Value"].default_value = 0.96
    nt.links.new(a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.65
    tint.inputs[7].default_value = (0.90, 0.80, 0.62, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    nt.links.new(tint.outputs[2], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.45
    bp.inputs["Distance"].default_value = 0.048
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_fire_mat(strength=16.0):
    m = bpy.data.materials.new("Z14_Fire")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    em.inputs["Color"].default_value = (1.0, 0.44, 0.08, 1.0)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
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
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ==============================================================================
# 3. 三道青铜导声槽 + 四石堤墩 + 三青铜水闸 + 四木卷扬绞盘 + 跨渠重木茅草大亭
# ==============================================================================
def build_three_acoustic_channels(col, mat_stone, mat_bronze, mat_water, mat_wood, mat_rope, rng):
    # 1. 奔腾急流水面（X = -10..+10, Y = -10..+24, Z = 0.0m）+ 远景中轴飞瀑！
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=40, y_segments=64, size=1.0)
    for v in bm_w.verts:
        v.co.x *= 11.0
        v.co.y = -10.0 + (v.co.y + 1.0) * 18.0
        v.co.z = 0.08 * math.sin(v.co.x * 2.2 + v.co.y * 1.4)
    mw = bpy.data.meshes.new("Z14_CanalWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("Z14_CanalWater", mw)
    for p in ow.data.polygons:
        p.use_smooth = True
    ow.data.materials.append(mat_water)
    col.objects.link(ow)

    # 远景穿桥中轴大飞瀑（Y = 18..24m, Z = 0.0 -> 3.8m）
    bm_wf = bmesh.new()
    for iy in range(8):
        t = iy / 7.0
        wy = 17.5 + t * 5.2
        wz = (t ** 1.4) * 3.85
        bm_wf.verts.new((-3.2, wy, wz))
        bm_wf.verts.new((3.2,  wy, wz))
    bm_wf.verts.ensure_lookup_table()
    for iy in range(7):
        v = bm_wf.verts
        bm_wf.faces.new((v[iy * 2], v[iy * 2 + 1], v[(iy + 1) * 2 + 1], v[(iy + 1) * 2])).smooth = True
    mwf = bpy.data.meshes.new("FarCenterWaterfall")
    bm_wf.to_mesh(mwf)
    bm_wf.free()
    owf = bpy.data.objects.new("FarCenterWaterfall", mwf)
    owf.data.materials.append(mat_water)
    col.objects.link(owf)

    # 2. 四道巨石砌筑分水堤墩（外左 -7.5, 中左 -2.85, 中右 +2.85, 外右 +7.5）
    pier_specs = [
        ("Pier_OuterL", -8.2, 3.6, -7.5, 11.5, 1.35),
        ("Pier_MidL",   -2.9, 1.75, -7.5, 9.2, 1.35),
        ("Pier_MidR",    2.9, 1.75, -7.5, 9.2, 1.35),
        ("Pier_OuterR",  8.2, 3.6, -7.5, 11.5, 1.35),
    ]
    for pname, px, pw, ya, yb, ph in pier_specs:
        bm_p = bmesh.new()
        bmesh.ops.create_cube(bm_p, size=1.0)
        bmesh.ops.scale(bm_p, vec=(pw, yb - ya, ph + 0.6), verts=bm_p.verts)
        bmesh.ops.subdivide_edges(bm_p, edges=bm_p.edges[:], cuts=4, use_grid_fill=True)
        mp = bpy.data.meshes.new(pname)
        bm_p.to_mesh(mp)
        bm_p.free()
        op = bpy.data.objects.new(pname, mp)
        op.location = (px, (ya + yb) * 0.5, ph * 0.5 - 0.3)
        op.data.materials.append(mat_stone)
        apply_weathering(op, strength=0.055, subdiv=1, tex_name="Z14_PierDisp", scale=0.45)
        col.objects.link(op)

    # 3. 标志性【弧面肋筋青铜导声槽】：紧贴 3 条明渠的 6 面渠壁（Y = -6.2 .. +4.2m）！
    ch_walls = [
        # (name, x_wall, inward_dir)
        ("Baffle_L_Out", -6.32, +1), ("Baffle_L_In",  -3.82, -1),
        ("Baffle_C_L",   -1.98, +1), ("Baffle_C_R",    1.98, -1),
        ("Baffle_R_In",   3.82, +1), ("Baffle_R_Out",  6.32, -1),
    ]
    for bname, bx, dir_x in ch_walls:
        # 弧形青铜背板
        bm_b = bmesh.new()
        segs_z = 8
        ny_b = 14
        verts_b = []
        for iy in range(ny_b + 1):
            vy = -6.2 + 10.4 * (iy / ny_b)
            row = []
            for iz in range(segs_z + 1):
                vz = -0.15 + 1.48 * (iz / segs_z)
                # 下部略微向水心弧形收弯，形成精准导声反射弧面！
                curve = dir_x * (0.28 * ((1.0 - iz / segs_z) ** 1.8))
                row.append(bm_b.verts.new((bx + curve, vy, vz)))
            verts_b.append(row)
        for iy in range(ny_b):
            for iz in range(segs_z):
                bm_b.faces.new((verts_b[iy][iz], verts_b[iy + 1][iz], verts_b[iy + 1][iz + 1], verts_b[iy][iz + 1])).smooth = True
        mb = bpy.data.meshes.new(f"{bname}_Plate")
        bm_b.to_mesh(mb)
        bm_b.free()
        ob = bpy.data.objects.new(f"{bname}_Plate", mb)
        ob.data.materials.append(mat_bronze)
        col.objects.link(ob)
        # 12 道竖向弧形青铜加强肋（极具节奏感与高光层次！）
        for ir in range(12):
            ry = -5.6 + ir * 0.86
            add_cyl(f"{bname}_Rib_{ir}", (bx + dir_x * 0.30, ry, -0.10), (bx + dir_x * 0.04, ry, 1.32), 0.055, 0.048, mat_bronze, col, 7)
        # 顶部青铜压条
        add_cyl(f"{bname}_TopRail", (bx + dir_x * 0.04, -6.2, 1.32), (bx + dir_x * 0.04, 4.2, 1.32), 0.06, 0.06, mat_bronze, col, 7)

    # 4. 三座重型青铜铆钉总控水闸门（位于 Y = +4.8m，架设在 3 条渠道中！）
    for idx, (gx, gw) in enumerate([(-5.08, 2.55), (0.0, 3.85), (5.08, 2.55)]):
        # 水闸青铜闸板 + 井字加强肋 + 顶部重木闸门架
        bm_g = bmesh.new()
        bmesh.ops.create_cube(bm_g, size=1.0)
        bmesh.ops.scale(bm_g, vec=(gw, 0.22, 2.45), verts=bm_g.verts)
        mg = bpy.data.meshes.new(f"SluiceGate_{idx}")
        bm_g.to_mesh(mg)
        bm_g.free()
        og = bpy.data.objects.new(f"SluiceGate_{idx}", mg)
        og.location = (gx, 4.8, 1.05)
        og.data.materials.append(mat_bronze)
        col.objects.link(og)
        # 闸门高架双柱与重木过梁
        add_cyl(f"GatePostL_{idx}", (gx - gw * 0.52, 4.8, 0.0), (gx - gw * 0.52, 4.8, 3.65), 0.14, 0.13, mat_wood, col, 8)
        add_cyl(f"GatePostR_{idx}", (gx + gw * 0.52, 4.8, 0.0), (gx + gw * 0.52, 4.8, 3.65), 0.14, 0.13, mat_wood, col, 8)
        add_cyl(f"GateTopBeam_{idx}", (gx - gw * 0.62, 4.8, 3.45), (gx + gw * 0.62, 4.8, 3.45), 0.15, 0.15, mat_wood, col, 8)

    # 5. 4 座前端木卷扬绞盘 + 粗麻缆绳直连水闸横梁！（对称坐落四座石堤墩上！）
    winches = [
        ("Winch_OuterL", -7.2, -1.2, -5.08),
        ("Winch_MidL",   -2.9, -0.4, -1.35),
        ("Winch_MidR",    2.9, -0.4,  1.35),
        ("Winch_OuterR",  7.2, -1.2,  5.08),
    ]
    for wname, wx, wy, gx_t in winches:
        wz = 1.35
        # A 字木支架
        for sx in (-0.62, 0.62):
            add_cyl(f"{wname}_AL_{sx:+.1f}", (wx + sx, wy - 0.55, wz), (wx + sx, wy, wz + 1.15), 0.08, 0.07, mat_wood, col, 7)
            add_cyl(f"{wname}_AR_{sx:+.1f}", (wx + sx, wy + 0.55, wz), (wx + sx, wy, wz + 1.15), 0.08, 0.07, mat_wood, col, 7)
        # 缠满粗麻绳的卷扬大滚筒 + 摇把
        add_cyl(f"{wname}_Drum", (wx - 0.68, wy, wz + 0.78), (wx + 0.68, wy, wz + 0.78), 0.28, 0.28, mat_rope, col, 14)
        add_cyl(f"{wname}_Crank", (wx - 0.85, wy, wz + 0.78), (wx - 0.85, wy - 0.45, wz + 1.15), 0.04, 0.035, mat_wood, col, 6)
        # 拉向水闸顶梁的粗麻拉缆
        add_cyl(f"{wname}_Cable", (wx, wy, wz + 1.02), (gx_t, 4.7, 3.42), 0.036, 0.036, mat_rope, col, 7)


def build_spanning_bridge_pavilion(col, mat_wood, mat_thatch, mat_stone, mat_bronze, rng):
    """横贯整座溪谷的 5 开间（24m 宽）重木悬山顶茅草水闸总控长亭！"""
    y_c = 7.4
    depth = 4.6
    width = 23.6
    z_base = 1.35
    h_eave = 6.2
    h_ridge = 9.0
    xs = [-11.2, -6.8, -2.9, 2.9, 6.8, 11.2]
    for i, xp in enumerate(xs):
        for py in (y_c - depth * 0.45, y_c + depth * 0.45):
            # 粗壮石柱础 + 巨木柱（底部包青铜箍！）
            add_cyl(f"BridgeCol_{i}_{py:.1f}", (xp, py, z_base), (xp, py, h_eave + 0.2), 0.28, 0.25, mat_wood, col, 10)
            add_cyl(f"BridgeColBand_{i}_{py:.1f}", (xp, py, z_base + 0.65), (xp, py, z_base + 0.82), 0.30, 0.30, mat_bronze, col, 12)
        add_cyl(f"BridgeTie_{i}", (xp, y_c - depth * 0.55, h_eave), (xp, y_c + depth * 0.55, h_eave), 0.22, 0.22, mat_wood, col, 8)
        add_cyl(f"BridgeKing_{i}", (xp, y_c, h_eave), (xp, y_c, h_ridge), 0.16, 0.15, mat_wood, col, 7)

    # 双层贯通大额枋（极具周代重木礼制建筑的宏伟韵律！）
    for ez in (h_eave - 0.65, h_eave):
        add_cyl(f"BridgeBeamF_{ez:.1f}", (-width * 0.52, y_c - depth * 0.45, ez), (width * 0.52, y_c - depth * 0.45, ez), 0.20, 0.20, mat_wood, col, 8)
        add_cyl(f"BridgeBeamB_{ez:.1f}", (-width * 0.52, y_c + depth * 0.45, ez), (width * 0.52, y_c + depth * 0.45, ez), 0.20, 0.20, mat_wood, col, 8)
    add_cyl("BridgeRidge", (-width * 0.54, y_c, h_ridge + 0.15), (width * 0.54, y_c, h_ridge + 0.15), 0.20, 0.20, mat_wood, col, 8)

    # 封闭厚边双坡茅草大屋顶（压草长木杆 + 绝不漏白缝！）
    for sgn, y_lo, y_hi in [("F", y_c - depth * 0.68, y_c + 0.05), ("B", y_c + depth * 0.68, y_c - 0.05)]:
        bm_t = bmesh.new()
        uv_l = bm_t.loops.layers.uv.new("UVMap")
        nx_t, ny_t = 34, 10
        w_ov = width + 2.2
        tv, bv = [], []
        for iy in range(ny_t + 1):
            ty = iy / ny_t
            ly = y_lo + (y_hi - y_lo) * ty
            lz = (h_eave - 0.35) + (h_ridge - (h_eave - 0.35)) * ty + 0.18
            tr, br = [], []
            for ix in range(nx_t + 1):
                tx = ix / nx_t
                lx = -w_ov * 0.5 + w_ov * tx
                tr.append(bm_t.verts.new((lx, ly, lz + 0.34 + rng.uniform(-0.03, 0.03))))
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
        for ix in range(nx_t):
            _q(bv[0][ix], bv[0][ix + 1], tv[0][ix + 1], tv[0][ix], 0, 1, 0, 0.2)
            _q(bv[ny_t][ix + 1], bv[ny_t][ix], tv[ny_t][ix], tv[ny_t][ix + 1], 0, 1, 0, 0.2)
        for iy in range(ny_t):
            _q(bv[iy + 1][0], bv[iy][0], tv[iy][0], tv[iy + 1][0], 0, 1, 0, 0.2)
            _q(bv[iy][nx_t], bv[iy + 1][nx_t], tv[iy + 1][nx_t], tv[iy][nx_t], 0, 1, 0, 0.2)
        mt = bpy.data.meshes.new(f"BridgeRoof_{sgn}")
        bm_t.to_mesh(mt)
        bm_t.free()
        ot = bpy.data.objects.new(f"BridgeRoof_{sgn}", mt)
        ot.data.materials.append(mat_thatch)
        col.objects.link(ot)
        # 压草横杆
        for tp in (0.28, 0.72):
            py_p = y_lo + (y_hi - y_lo) * tp
            pz_p = (h_eave - 0.35) + (h_ridge - (h_eave - 0.35)) * tp + 0.56
            add_cyl(f"BridgePole_{sgn}_{tp:.2f}", (-w_ov * 0.49, py_p, pz_p), (w_ov * 0.49, py_p, pz_p), 0.055, 0.055, mat_wood, col, 7)


def build_banks_bells_and_valley(col, mat_stone, mat_earth, mat_wood, mat_bronze, mat_fire, rng):
    # 左右对称阶梯苔石岸壁 + 上层夯土高台 + 登台石阶 + 验声编钟木架 + 暖火青铜盆！
    for sgn in (-1, 1):
        tag = "L" if sgn < 0 else "R"
        # 下岸石壁（Z=1.35 -> 3.0m）
        bm_b1 = bmesh.new()
        bmesh.ops.create_cube(bm_b1, size=1.0)
        bmesh.ops.scale(bm_b1, vec=(8.0, 26.0, 3.2), verts=bm_b1.verts)
        mb1 = bpy.data.meshes.new(f"BankStone_{tag}")
        bm_b1.to_mesh(mb1)
        bm_b1.free()
        ob1 = bpy.data.objects.new(f"BankStone_{tag}", mb1)
        ob1.location = (sgn * 13.8, 5.0, 1.5)
        ob1.data.materials.append(mat_stone)
        apply_weathering(ob1, strength=0.08, subdiv=2, tex_name="Z14_BkDisp", scale=0.45)
        col.objects.link(ob1)
        # 上层夯土高台（Z=3.0 -> 5.4m）
        bm_b2 = bmesh.new()
        bmesh.ops.create_cube(bm_b2, size=1.0)
        bmesh.ops.scale(bm_b2, vec=(8.0, 24.0, 2.6), verts=bm_b2.verts)
        mb2 = bpy.data.meshes.new(f"BankEarth_{tag}")
        bm_b2.to_mesh(mb2)
        bm_b2.free()
        ob2 = bpy.data.objects.new(f"BankEarth_{tag}", mb2)
        ob2.location = (sgn * 16.5, 6.0, 4.1)
        ob2.data.materials.append(mat_earth)
        apply_weathering(ob2, strength=0.10, subdiv=2, tex_name="Z14_BkEDisp", scale=0.55)
        col.objects.link(ob2)

        # 对称验声青铜编钟架（每岸挂 4 枚编钟！）
        bx, by, bz = sgn * 10.6, 2.6, 3.08
        add_cyl(f"BellFrameL_{tag}", (bx - 1.1, by, bz), (bx - 1.1, by, bz + 1.85), 0.08, 0.075, mat_wood, col, 7)
        add_cyl(f"BellFrameR_{tag}", (bx + 1.1, by, bz), (bx + 1.1, by, bz + 1.85), 0.08, 0.075, mat_wood, col, 7)
        add_cyl(f"BellFrameT_{tag}", (bx - 1.35, by, bz + 1.75), (bx + 1.35, by, bz + 1.75), 0.09, 0.09, mat_wood, col, 7)
        for k in range(4):
            lx = bx - 0.78 + k * 0.52
            bm_bl = bmesh.new()
            bmesh.ops.create_cone(bm_bl, cap_ends=True, cap_tris=False, segments=16, radius1=0.22, radius2=0.15, depth=0.68)
            for v in bm_bl.verts:
                v.co.y *= 0.74
            mbl = bpy.data.meshes.new(f"BankBell_{tag}_{k}")
            bm_bl.to_mesh(mbl)
            bm_bl.free()
            obl = bpy.data.objects.new(f"BankBell_{tag}_{k}", mbl)
            obl.location = (lx, by, bz + 1.05)
            obl.data.materials.append(mat_bronze)
            col.objects.link(obl)

        # 岸台青铜火盆
        fx, fy, fz = sgn * 9.2, 4.2, 3.10
        bm_br = bmesh.new()
        bmesh.ops.create_cone(bm_br, cap_ends=True, cap_tris=False, segments=16, radius1=0.25, radius2=0.42, depth=0.30)
        mbr = bpy.data.meshes.new(f"BankBrazier_{tag}")
        bm_br.to_mesh(mbr)
        bm_br.free()
        obr = bpy.data.objects.new(f"BankBrazier_{tag}", mbr)
        obr.location = (fx, fy, fz + 0.36)
        obr.data.materials.append(mat_bronze)
        col.objects.link(obr)
        bm_fl = bmesh.new()
        bmesh.ops.create_cone(bm_fl, cap_ends=True, cap_tris=False, segments=7, radius1=0.18, radius2=0.02, depth=0.45)
        mfl = bpy.data.meshes.new(f"BankFl_{tag}")
        bm_fl.to_mesh(mfl)
        bm_fl.free()
        ofl = bpy.data.objects.new(f"BankFl_{tag}", mfl)
        ofl.location = (fx, fy, fz + 0.65)
        ofl.visible_volume_scatter = False
        ofl.data.materials.append(mat_fire)
        col.objects.link(ofl)
        add_safe_point_light(f"BankGlow_{tag}", (fx, fy, fz + 0.95), 550.0, (1.0, 0.44, 0.10), 0.35, col)

    # 远山苍翠溪谷山坡（深埋底缘至 Z=-2.5m 彻底消除悬空缝隙！青黛林山材质！）
    mat_mt = bpy.data.materials.new("Z14_MistyMountain")
    mat_mt.use_nodes = True
    nt_m = mat_mt.node_tree
    nt_m.nodes.clear()
    out_m = nt_m.nodes.new("ShaderNodeOutputMaterial")
    bsdf_m = nt_m.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_m.inputs["Base Color"].default_value = (0.09, 0.135, 0.105, 1.0)
    bsdf_m.inputs["Roughness"].default_value = 0.96
    bsdf_m.inputs["Specular IOR Level"].default_value = 0.08
    nt_m.links.new(bsdf_m.outputs["BSDF"], out_m.inputs["Surface"])

    def _valley_z(wx, wy):
        if wy < 16.0:
            return -2.5
        t_y = max(0.0, min(1.0, (wy - 16.0) / 14.0))
        # 中央 V 形河谷（留出瀑布槽），两侧山峦高耸入云雾！
        side_h = max(0.0, abs(wx) - 3.6) * 0.44 * t_y
        back_h = max(0.0, wy - 24.0) * 0.34
        return -1.2 + side_h + back_h + 2.2 * math.sin(wx * 0.11 + 0.5) * t_y

    bm_m = bmesh.new()
    bmesh.ops.create_grid(bm_m, x_segments=48, y_segments=28, size=1.0)
    for v in bm_m.verts:
        wx = v.co.x * 65.0
        wy = 15.0 + (v.co.y + 1.0) * 32.0
        v.co = Vector((wx, wy, _valley_z(wx, wy)))
    mm = bpy.data.meshes.new("FarMountainValley")
    bm_m.to_mesh(mm)
    bm_m.free()
    om = bpy.data.objects.new("FarMountainValley", mm)
    for p in om.data.polygons:
        p.use_smooth = True
    om.data.materials.append(mat_mt)
    col.objects.link(om)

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
                col.objects.link(ht)
                for m in ht.data.materials:
                    if m and m.use_nodes:
                        for n in m.node_tree.nodes:
                            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].is_linked:
                                src = n.inputs["Base Color"].links[0].from_socket
                                hsv = m.node_tree.nodes.new("ShaderNodeHueSaturation")
                                hsv.inputs["Saturation"].default_value = 0.38
                                hsv.inputs["Value"].default_value = 0.52
                                m.node_tree.links.new(src, hsv.inputs["Color"])
                                m.node_tree.links.new(hsv.outputs["Color"], n.inputs["Base Color"])
                for ti, (tx, ty, sc) in enumerate([
                    (-22.0, 26.0, 2.8), (-14.5, 29.0, 2.6), (-7.5, 34.0, 2.6),
                    (7.5,   34.0, 2.6), (14.5,  29.0, 2.6), (22.0, 26.0, 2.8),
                ]):
                    ot = ht.copy()
                    ot.name = f"Z14_ValleyTree_{ti}"
                    ot.location = (tx, ty, _valley_z(tx, ty) - 0.85)
                    ot.scale = (sc, sc, sc)
                    ot.rotation_euler = (0, 0, rng.uniform(0, 6.28))
                    col.objects.link(ot)


def build_operator(name, loc, yaw_deg, mats, col, rng):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    mat_t = mats["tunics"][rng.randint(0, len(mats["tunics"]) - 1)]
    for sgn, sx, sy in [("L", -0.12, -0.14), ("R", 0.12, 0.14)]:
        add_cyl(f"{name}_L_{sgn}", to_w(sx, sy * 0.4, 0.84), to_w(sx, sy, 0.02), 0.082, 0.056, mats["pants"], col, 7)
    bm = bmesh.new()
    segs = 12
    rings = [(0.62, 0.22, 0.16, 0.0), (0.85, 0.18, 0.14, 0.04), (1.28, 0.23, 0.15, 0.16), (1.38, 0.10, 0.09, 0.20)]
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
    oh.location = to_w(0, 0.22, 1.50)
    oh.data.materials.append(mats["skin"])
    col.objects.link(oh)
    add_cyl(f"{name}_AL", to_w(-0.22, 0.16, 1.24), to_w(-0.14, 0.58, 1.02), 0.056, 0.042, mat_t, col, 6)
    add_cyl(f"{name}_AR", to_w(0.22,  0.16, 1.24), to_w(0.14,  0.58, 1.02), 0.056, 0.042, mat_t, col, 6)


# ==============================================================================
# 4. 主组装流程
# ==============================================================================
def build_z14_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261221)

    setup_z14_lighting(scene)

    c_ch = make_col("01_Channels_Baffles_Gates")
    c_br = make_col("02_BridgePavilion")
    c_bk = make_col("03_Banks_Bells_Valley")
    c_fg = make_col("04_Operators")
    c_cm = make_col("05_Camera")

    mat_water = make_rushing_whitewater_mat()
    mat_bronze = make_acoustic_bronze_mat()
    mat_stone = make_box_mat("Z14_MossyStone", "mossy_stone_wall", val=0.56, sat=0.40, tint_rgb=(0.82, 0.84, 0.80), scale=0.65)
    mat_earth = make_box_mat("Z14_RammedEarth", "sandstone_cracks", val=0.62, sat=0.48, tint_rgb=(0.82, 0.68, 0.50), scale=0.40)
    mat_wood = make_box_mat("Z14_Timber", "rough_wood", val=0.35, sat=0.38, tint_rgb=(0.74, 0.65, 0.54), scale=0.72)
    mat_rope = make_box_mat("Z14_Rope", "reed_roof_04", val=0.68, sat=0.44, tint_rgb=(0.88, 0.78, 0.60), scale=1.8)
    mat_thatch = make_thatch_mat()
    mat_fire = make_fire_mat(strength=16.0)

    op_mats = {
        "tunics": [
            make_cloth_mat("Z14_T1", (0.11, 0.09, 0.068)),
            make_cloth_mat("Z14_T2", (0.09, 0.075, 0.058)),
        ],
        "pants": make_cloth_mat("Z14_Pants", (0.055, 0.045, 0.036)),
        "skin": make_cloth_mat("Z14_Skin", (0.19, 0.115, 0.075)),
    }

    build_three_acoustic_channels(c_ch, mat_stone, mat_bronze, mat_water, mat_wood, mat_rope, rng)
    build_spanning_bridge_pavilion(c_br, mat_wood, mat_thatch, mat_stone, mat_bronze, rng)
    build_banks_bells_and_valley(c_bk, mat_stone, mat_earth, mat_wood, mat_bronze, mat_fire, rng)

    ops = [
        ("Op_OuterL", (-8.3, -1.2, 1.35), -85),
        ("Op_MidL",   (-2.9,  0.5, 1.35), 175),
        ("Op_MidR",   (2.9,   0.5, 1.35), 185),
        ("Op_OuterR", (8.3,  -1.2, 1.35),  85),
        ("Op_BellL",  (-9.6,  2.6, 3.08),  85),
        ("Op_GateC",  (-4.2,  5.6, 1.35), 170),
    ]
    for on, ol, oy in ops:
        build_operator(on, ol, oy, op_mats, c_fg, rng)

    # 19.5mm 庄严全景中轴对称机位（完整收入跨溪长亭双山墙+四绞盘+两岸编钟验声台！）
    cam_d = bpy.data.cameras.new("Z14_HeroCam")
    cam_d.lens = 19.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z14_HeroCam", cam_d)
    cam_o.location = (0.0, -12.8, 4.45)
    direction = Vector((0.0, 8.2, 2.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cm.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z14_青铜导声槽总控水闸亭.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z14_青铜导声槽总控水闸亭.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z14 v1 Photoreal Bronze Acoustic Sluice Pavilion rendered: {out_jpg}")


if __name__ == "__main__":
    build_z14_scene()
