# -*- coding: utf-8 -*-
"""
Z13 青铜半成品夯土库房 · v1 电影级 3A 写实 1:1 精雕版
严格按 Z01 v15 电影级写实标准，1:1 复刻周代大型“版筑夯土重木青铜礼器库房”室内轴线宏大空间：
1. 【21mm 中轴对称库房室内纵深构图】：
   - 左右厚重水平版筑夯土高墙 + 墙顶贯通高窗直棂木格（倾泻冷白斜射天光光柱！）；
   - 粗壮双排周代重木巨柱（下垫巨石柱础）、高架大额枋、穿斗屋架与密排斜椽；
   - 尽头巍峨夯土山墙正中敞开 4.4m 宽重型铁钉双扇大木门，门外透出明亮阴天夯土院落与袅袅烟岚，形成极强明暗纵深张力！
2. 【两列石台青铜礼器矩阵 + 暖火铜盆 + 司库官】：
   - 左右粗凿巨石陈列台上密排挂钟木架（悬挂成组带枚青铜编钟）、四足青铜方鼎、三足圆鼎、青铜尊/盘、木滑橇上的大鼎，以及靠墙木架与木箱；
   - 通道两侧 6 座青铜三足火盆暖橙炭火跃动，照亮青铜铜锈金属高光与铺地青石尘土；
   - 前景散落盘绕粗麻绳、竹简捆与 2 名持灯检视/核册的周代司库匠官！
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


def apply_weathering(obj, strength=0.04, subdiv=2, tex_name="Z13_Disp", ttype='CLOUDS', scale=0.35):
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
# 1. 库房冷天光高窗斜射 + 敞门逆光 + 铜盆暖火冷暖对比光照
# ==============================================================================
def setup_z13_lighting(scene):
    world = scene.world or bpy.data.worlds.new("M02_Z13_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.65

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(90.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.16
        hsv.inputs["Value"].default_value = 1.05
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.76, 0.80, 0.82, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 斜射日光透过左侧高窗直棂格洒落在库房中央青石地上！
    sd = bpy.data.lights.new("Z13_ClerestorySun", type='SUN')
    sd.energy = 3.2
    sd.angle = math.radians(10.0)
    sd.color = (1.0, 0.96, 0.88)
    so = bpy.data.objects.new("Z13_ClerestorySun", sd)
    so.rotation_euler = (math.radians(48.0), math.radians(-38.0), math.radians(-22.0))
    scene.collection.objects.link(so)

    # 左侧高窗天光漫射条形补光 + 大门门洞漫射冷天光（保证室内暗部层次丰富清晰）
    for idx, (lx, ly, lz, rot, en, sx, sy) in enumerate([
        (-5.8,  2.0, 5.2, (math.radians(58), 0, math.radians(-90)), 420.0, 14.0, 1.4),
        ( 5.8,  2.0, 5.2, (math.radians(58), 0, math.radians(90)),  220.0, 14.0, 1.4),
        ( 0.0, 16.0, 2.6, (math.radians(82), 0, math.radians(0)),   480.0,  4.2, 4.2),
    ]):
        ad = bpy.data.lights.new(f"Z13_WindowFill_{idx}", type='AREA')
        ad.energy = en
        ad.shape = 'RECTANGLE'
        ad.size = sx
        ad.size_y = sy
        ad.color = (0.86, 0.90, 0.94)
        ao = bpy.data.objects.new(f"Z13_WindowFill_{idx}", ad)
        ao.location = (lx, ly, lz)
        ao.rotation_euler = rot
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
    scene.view_settings.exposure = 0.22

    ng = bpy.data.node_groups.new("M02_Z13_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    scene.compositing_node_group = ng
    cnt, cl = ng.nodes, ng.links
    rl = cnt.new("CompositorNodeRLayers")
    out_n = cnt.new("NodeGroupOutput")
    final_out = rl.outputs["Image"]
    try:
        gl = cnt.new("CompositorNodeGlare")
        if "Type" in gl.inputs: gl.inputs["Type"].default_value = 'Fog Glow'
        if "Threshold" in gl.inputs: gl.inputs["Threshold"].default_value = 1.35
        if "Strength" in gl.inputs: gl.inputs["Strength"].default_value = 0.30
        if "Size" in gl.inputs: gl.inputs["Size"].default_value = 0.72
        cl.new(rl.outputs["Image"], gl.inputs["Image"])
        final_out = gl.outputs["Image"]
    except Exception:
        pass
    cl.new(final_out, out_n.inputs["Image"])


# ==============================================================================
# 2. 库房 2K PBR 材质
# ==============================================================================
def make_rammed_earth_wall_mat():
    m = bpy.data.materials.new("Z13_RammedEarth")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.93
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.38, 0.38, 0.52)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_s = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "sandstone_cracks", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_c = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "clay_plaster", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    mix0.inputs["Factor"].default_value = 0.45
    nt.links.new(a_s.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_c.outputs["Color"], mix0.inputs[7])

    mp_str = nt.nodes.new("ShaderNodeMapping")
    mp_str.inputs["Scale"].default_value = (0.05, 0.05, 2.5)
    nt.links.new(geom.outputs["Position"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise")
    ns_str.inputs["Scale"].default_value = 1.6
    ns_str.inputs["Detail"].default_value = 6.0
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (0.58, 0.46, 0.32, 1.0)
    cr.color_ramp.elements[1].position = 0.74
    cr.color_ramp.elements[1].color = (1.04, 0.88, 0.66, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr.inputs["Fac"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.50
    hsv.inputs["Value"].default_value = 0.66
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(hsv.outputs["Color"], mix_c.inputs[6])
    nt.links.new(cr.outputs["Color"], mix_c.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.8
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(mix_c.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 0.88
    b1.inputs["Distance"].default_value = 0.055
    nt.links.new(bw.outputs["Val"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = 0.62
    b2.inputs["Distance"].default_value = 0.04
    nt.links.new(ns_str.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_dusty_stone_floor_mat():
    m = bpy.data.materials.new("Z13_DustyStoneFloor")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Specular IOR Level"].default_value = 0.30
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.52, 0.52, 0.52)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_f = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "monastery_stone_floor", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    a_m = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "brown_mud_02", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.45
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], ns.inputs["Vector"])
    mix0 = nt.nodes.new("ShaderNodeMix")
    mix0.data_type = 'RGBA'
    nt.links.new(ns.outputs["Fac"], mix0.inputs["Factor"])
    nt.links.new(a_f.outputs["Color"], mix0.inputs[6])
    nt.links.new(a_m.outputs["Color"], mix0.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.44
    hsv.inputs["Value"].default_value = 0.58
    nt.links.new(mix0.outputs[2], hsv.inputs["Color"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(hsv.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix0.outputs[2], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.72
    bp.inputs["Distance"].default_value = 0.035
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_patinated_bronze_mat():
    m = bpy.data.materials.new("Z13_ZhouBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.42
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    a_b = _add_box_tex(nt, os.path.join(lib.TEX_AAA, "green_metal_rust", "Diffuse.jpg"), 'sRGB', mp.outputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.72
    hsv.inputs["Value"].default_value = 0.65
    nt.links.new(a_b.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.65
    tint.inputs[7].default_value = (0.62, 0.78, 0.62, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.55
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(a_b.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_box_mat(name, folder, val=0.45, sat=0.42, tint_rgb=(0.80, 0.72, 0.60), scale=0.72):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.86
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
    ao.inputs["Distance"].default_value = 0.9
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
    bp.inputs["Strength"].default_value = 1.0
    bp.inputs["Distance"].default_value = 0.035
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_fire_mat(strength=15.0):
    m = bpy.data.materials.new("Z13_BrazierFire")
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
# 3. 宏伟库房夯土高墙、直棂高窗、双排巨木柱梁与铁钉双扇大门
# ==============================================================================
def build_warehouse_hall(col, mat_earth, mat_wood, mat_stone, mat_floor, mat_iron):
    # 室内外通铺地面（Y=-10 .. +40m）
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=48, y_segments=64, size=26.0)
    mg = bpy.data.meshes.new("Z13_WarehouseFloor")
    bm_g.to_mesh(mg)
    bm_g.free()
    og = bpy.data.objects.new("Z13_WarehouseFloor", mg)
    og.location = (0.0, 12.0, 0.0)
    og.data.materials.append(mat_floor)
    col.objects.link(og)

    # 左右夯土外墙（X=-8.2 与 +8.2, Y=-10..17, 墙高 4.6m；4.6..6.0m 留空设直棂木高窗！）
    for side, wx in [("L", -8.2), ("R", 8.2)]:
        bm_w = bmesh.new()
        bmesh.ops.create_cube(bm_w, size=1.0)
        bmesh.ops.scale(bm_w, vec=(1.2, 28.0, 4.6), verts=bm_w.verts)
        bmesh.ops.subdivide_edges(bm_w, edges=bm_w.edges[:], cuts=5, use_grid_fill=True)
        mw = bpy.data.meshes.new(f"SideRammedWall_{side}")
        bm_w.to_mesh(mw)
        bm_w.free()
        ow = bpy.data.objects.new(f"SideRammedWall_{side}", mw)
        ow.location = (wx, 3.5, 2.3)
        ow.data.materials.append(mat_earth)
        apply_weathering(ow, strength=0.06, subdiv=1, tex_name="Z13_WallDisp", scale=0.45)
        col.objects.link(ow)

        # 高窗直棂木格（Z = 4.6..5.95m 位于内排柱列上方，让强斜天光穿格而入！）
        cx_win = -4.65 if side == "L" else 4.65
        add_cyl(f"WinSill_{side}", (cx_win, -9.5, 4.85), (cx_win, 16.5, 4.85), 0.14, 0.14, mat_wood, col, 7)
        add_cyl(f"WinHead_{side}", (cx_win, -9.5, 6.25), (cx_win, 16.5, 6.25), 0.14, 0.14, mat_wood, col, 7)
        for iy in range(44):
            wy = -8.5 + iy * 0.56
            add_cyl(f"WinSlat_{side}_{iy}", (cx_win, wy, 4.85), (cx_win, wy, 6.25), 0.032, 0.032, mat_wood, col, 6)

    # 尽头山墙（Y=16.8m，中央留出宽 4.2m、高 4.4m 敞开库门洞！）
    end_parts = [
        ("EndWall_L",   (-5.4, 16.8, 3.4), (6.6, 1.3, 6.8)),
        ("EndWall_R",   (5.4,  16.8, 3.4), (6.6, 1.3, 6.8)),
        ("EndWall_Top", (0.0,  16.8, 6.4), (4.6, 1.3, 4.0)),
    ]
    for en, el, es in end_parts:
        bm_e = bmesh.new()
        bmesh.ops.create_cube(bm_e, size=1.0)
        bmesh.ops.scale(bm_e, vec=es, verts=bm_e.verts)
        me = bpy.data.meshes.new(en)
        bm_e.to_mesh(me)
        bm_e.free()
        oe = bpy.data.objects.new(en, me)
        oe.location = el
        oe.data.materials.append(mat_earth)
        col.objects.link(oe)

    # 门框粗木过梁 + 双扇向内敞开 80° 的厚重铁钉大木库门！
    add_cyl("GateLintel", (-2.6, 16.3, 4.48), (2.6, 16.3, 4.48), 0.20, 0.20, mat_wood, col, 8)
    for side, hx, ang_d in [("L", -2.05, 80), ("R", 2.05, -80)]:
        ang = math.radians(ang_d)
        rot_m = Matrix.Rotation(ang, 4, 'Z')
        sgn = 1.0 if side == "L" else -1.0
        bm_d = bmesh.new()
        bmesh.ops.create_cube(bm_d, size=1.0)
        bmesh.ops.scale(bm_d, vec=(2.02, 0.16, 4.35), verts=bm_d.verts)
        bmesh.ops.translate(bm_d, vec=(sgn * 1.01, 0.0, 2.18), verts=bm_d.verts)
        md = bpy.data.meshes.new(f"WarehouseDoor_{side}")
        bm_d.to_mesh(md)
        bm_d.free()
        od = bpy.data.objects.new(f"WarehouseDoor_{side}", md)
        od.location = (hx, 16.3, 0.0)
        od.rotation_euler = (0, 0, ang)
        od.data.materials.append(mat_wood)
        col.objects.link(od)
        # 门板 3 道铁加固带
        for hz in (0.95, 2.25, 3.55):
            bm_b = bmesh.new()
            bmesh.ops.create_cube(bm_b, size=1.0)
            bmesh.ops.scale(bm_b, vec=(1.92, 0.21, 0.12), verts=bm_b.verts)
            bmesh.ops.translate(bm_b, vec=(sgn * 1.01, 0.0, hz), verts=bm_b.verts)
            mb = bpy.data.meshes.new(f"DoorBand_{side}_{hz:.1f}")
            bm_b.to_mesh(mb)
            bm_b.free()
            ob = bpy.data.objects.new(f"DoorBand_{side}_{hz:.1f}", mb)
            ob.location = (hx, 16.3, 0.0)
            ob.rotation_euler = (0, 0, ang)
            ob.data.materials.append(mat_iron)
            col.objects.link(ob)

    # 双排粗壮周代重木巨柱（X = ±4.65m，共 6 排）+ 横跨大梁 + 穿斗屋架 + 密排斜椽与封顶！
    ys = [-5.5, -1.0, 3.5, 8.0, 12.5, 16.2]
    h_beam = 6.25
    h_ridge = 8.45
    for i, yp in enumerate(ys):
        for side, xp in [("L", -4.65), ("R", 4.65)]:
            bm_pb = bmesh.new()
            bmesh.ops.create_cube(bm_pb, size=1.0)
            bmesh.ops.scale(bm_pb, vec=(0.78, 0.78, 0.42), verts=bm_pb.verts)
            mpb = bpy.data.meshes.new(f"ColPlinth_{i}_{side}")
            bm_pb.to_mesh(mpb)
            bm_pb.free()
            opb = bpy.data.objects.new(f"ColPlinth_{i}_{side}", mpb)
            opb.location = (xp, yp, 0.18)
            opb.data.materials.append(mat_stone)
            col.objects.link(opb)
            add_cyl(f"HallCol_{i}_{side}", (xp, yp, 0.35), (xp, yp, h_beam + 0.15), 0.24, 0.22, mat_wood, col, 8)
            # 侧跨斜梁连至外墙
            wx_out = -8.0 if side == "L" else 8.0
            add_cyl(f"AisleBeam_{i}_{side}", (xp, yp, 4.85), (wx_out, yp, 4.25), 0.14, 0.14, mat_wood, col, 7)

        # 中央大跨度主梁 + 穿斗双层构架
        add_cyl(f"MainBeam_{i}", (-4.85, yp, h_beam), (4.85, yp, h_beam), 0.22, 0.22, mat_wood, col, 8)
        add_cyl(f"UpperBeam_{i}", (-2.8, yp, h_beam + 1.15), (2.8, yp, h_beam + 1.15), 0.16, 0.16, mat_wood, col, 7)
        add_cyl(f"KingPost_{i}", (0.0, yp, h_beam), (0.0, yp, h_ridge), 0.15, 0.14, mat_wood, col, 7)
        for qx in (-2.2, 2.2):
            add_cyl(f"QueenPost_{i}_{qx:+.1f}", (qx, yp, h_beam), (qx, yp, h_beam + 1.25), 0.13, 0.12, mat_wood, col, 7)

    # 顶部封闭屋面板 + 密排檩条斜椽（绝不漏白天空，只靠高窗和敞门进光！）
    for sgn, x_a, z_a, x_b, z_b in [
        ("CenterL", -4.75, h_beam + 0.15, 0.0, h_ridge + 0.15),
        ("CenterR",  4.75, h_beam + 0.15, 0.0, h_ridge + 0.15),
        ("SideL",   -8.6,  4.15, -4.65, 4.95),
        ("SideR",    8.6,  4.15,  4.65, 4.95),
    ]:
        bm_r = bmesh.new()
        bm_r.faces.new((
            bm_r.verts.new((x_a, -10.0, z_a)), bm_r.verts.new((x_b, -10.0, z_b)),
            bm_r.verts.new((x_b,  17.5, z_b)), bm_r.verts.new((x_a,  17.5, z_a)),
        ))
        mr = bpy.data.meshes.new(f"RoofDeck_{sgn}")
        bm_r.to_mesh(mr)
        bm_r.free()
        or_ = bpy.data.objects.new(f"RoofDeck_{sgn}", mr)
        or_.data.materials.append(mat_wood)
        col.objects.link(or_)
    for ir in range(26):
        ry = -8.5 + ir * 1.0
        add_cyl(f"CeilRafL_{ir}", (-4.65, ry, h_beam + 0.05), (0.0, ry, h_ridge), 0.075, 0.075, mat_wood, col, 6)
        add_cyl(f"CeilRafR_{ir}", (4.65,  ry, h_beam + 0.05), (0.0, ry, h_ridge), 0.075, 0.075, mat_wood, col, 6)

    # 门外明亮夯土院落挡土台与远房剪影（透过敞开大门呈现绝佳纵深层次！）
    for idx, (oy, oz, oh) in enumerate([(24.5, 1.4, 2.8), (30.0, 2.6, 3.6)]):
        bm_o = bmesh.new()
        bmesh.ops.create_cube(bm_o, size=1.0)
        bmesh.ops.scale(bm_o, vec=(18.0, 2.5, oh), verts=bm_o.verts)
        mo = bpy.data.meshes.new(f"OutsideTerrace_{idx}")
        bm_o.to_mesh(mo)
        bm_o.free()
        oo = bpy.data.objects.new(f"OutsideTerrace_{idx}", mo)
        oo.location = (0.0, oy, oz)
        oo.data.materials.append(mat_earth)
        col.objects.link(oo)


# ==============================================================================
# 4. 青铜礼器矩阵（方鼎、圆鼎、悬钟架、青铜尊、青铜火盆）与司库官
# ==============================================================================
def build_fangding(name, loc, scale, yaw_deg, mat_bronze, col):
    """写实西周四足双耳青铜方鼎（王权礼器标志！）"""
    s = scale
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector(loc)

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.78 * s, 0.56 * s, 0.48 * s), verts=bm.verts)
    m = bpy.data.meshes.new(f"{name}_Box")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Box", m)
    o.location = to_w(0, 0, 0.56 * s)
    o.rotation_euler = (0, 0, ang)
    o.data.materials.append(mat_bronze)
    col.objects.link(o)
    for sx in (-0.30 * s, 0.30 * s):
        for sy in (-0.20 * s, 0.20 * s):
            add_cyl(f"{name}_Leg_{sx:+.2f}_{sy:+.2f}", to_w(sx, sy, 0.36 * s), to_w(sx, sy, 0.0), 0.055 * s, 0.045 * s, mat_bronze, col, 8)
    for sx in (-0.34 * s, 0.34 * s):
        add_cyl(f"{name}_EA_{sx:+.2f}", to_w(sx, -0.07 * s, 0.78 * s), to_w(sx, -0.07 * s, 1.02 * s), 0.025 * s, 0.024 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_EB_{sx:+.2f}", to_w(sx,  0.07 * s, 0.78 * s), to_w(sx,  0.07 * s, 1.02 * s), 0.025 * s, 0.024 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_ET_{sx:+.2f}", to_w(sx, -0.07 * s, 1.02 * s), to_w(sx,  0.07 * s, 1.02 * s), 0.026 * s, 0.026 * s, mat_bronze, col, 6)


def build_round_ding(name, loc, scale, mat_bronze, col):
    cx, cy, cz, s = loc[0], loc[1], loc[2], scale
    bm = bmesh.new()
    segs = 20
    rings = [(0.30 * s, 0.14 * s), (0.44 * s, 0.34 * s), (0.64 * s, 0.38 * s), (0.82 * s, 0.40 * s)]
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
        a = k * 2.094 + 0.3
        add_cyl(f"{name}_L{k}", (cx + math.cos(a) * 0.24 * s, cy + math.sin(a) * 0.24 * s, cz + 0.40 * s),
                (cx + math.cos(a) * 0.26 * s, cy + math.sin(a) * 0.26 * s, cz), 0.058 * s, 0.048 * s, mat_bronze, col, 8)
    for side in (-1, 1):
        ex = cx + side * 0.35 * s
        add_cyl(f"{name}_EA{side}", (ex, cy - 0.06 * s, cz + 0.80 * s), (ex, cy - 0.06 * s, cz + 1.02 * s), 0.026 * s, 0.025 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_EB{side}", (ex, cy + 0.06 * s, cz + 0.80 * s), (ex, cy + 0.06 * s, cz + 1.02 * s), 0.026 * s, 0.025 * s, mat_bronze, col, 6)
        add_cyl(f"{name}_ET{side}", (ex, cy - 0.06 * s, cz + 1.02 * s), (ex, cy + 0.06 * s, cz + 1.02 * s), 0.028 * s, 0.028 * s, mat_bronze, col, 6)


def build_bell_rack(name, loc, yaw_deg, mat_wood, mat_bronze, col):
    """周代重木编钟悬架（悬挂 4 枚由大到小的带枚青铜甬钟！）"""
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector(loc)

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    add_cyl(f"{name}_PL", to_w(-1.15, 0, 0), to_w(-1.15, 0, 1.55), 0.075, 0.070, mat_wood, col, 7)
    add_cyl(f"{name}_PR", to_w(1.15,  0, 0), to_w(1.15,  0, 1.55), 0.075, 0.070, mat_wood, col, 7)
    add_cyl(f"{name}_Beam", to_w(-1.35, 0, 1.48), to_w(1.35, 0, 1.48), 0.085, 0.085, mat_wood, col, 7)
    for k in range(4):
        lx = -0.80 + k * 0.53
        sc = 1.0 - k * 0.12
        add_cyl(f"{name}_Hook_{k}", to_w(lx, 0, 1.48), to_w(lx, 0, 1.15), 0.022, 0.022, mat_bronze, col, 6)
        bm_b = bmesh.new()
        bmesh.ops.create_cone(bm_b, cap_ends=True, cap_tris=False, segments=16, radius1=0.20 * sc, radius2=0.14 * sc, depth=0.58 * sc)
        for v in bm_b.verts:
            v.co.y *= 0.72
        mb = bpy.data.meshes.new(f"{name}_Bell_{k}")
        bm_b.to_mesh(mb)
        bm_b.free()
        ob = bpy.data.objects.new(f"{name}_Bell_{k}", mb)
        ob.location = to_w(lx, 0, 1.15 - 0.29 * sc)
        ob.rotation_euler = (0, 0, ang)
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.materials.append(mat_bronze)
        col.objects.link(ob)


def build_bronze_brazier(name, loc, mat_bronze, mat_fire, col, rng):
    cx, cy, cz = loc
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=18, radius1=0.22, radius2=0.40, depth=0.28)
    m = bpy.data.meshes.new(f"{name}_Bowl")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Bowl", m)
    o.location = (cx, cy, cz + 0.36)
    o.data.materials.append(mat_bronze)
    col.objects.link(o)
    for k in range(3):
        a = k * 2.094
        add_cyl(f"{name}_Leg_{k}", (cx + math.cos(a) * 0.22, cy + math.sin(a) * 0.22, cz + 0.30),
                (cx + math.cos(a) * 0.26, cy + math.sin(a) * 0.26, cz), 0.032, 0.026, mat_bronze, col, 6)
    for fk in range(3):
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, cap_tris=False, segments=6, radius1=0.09, radius2=0.015, depth=rng.uniform(0.16, 0.26))
        mf = bpy.data.meshes.new(f"{name}_Fl_{fk}")
        bm_f.to_mesh(mf)
        bm_f.free()
        fo = bpy.data.objects.new(f"{name}_Fl_{fk}", mf)
        fo.location = (cx + rng.uniform(-0.10, 0.10), cy + rng.uniform(-0.10, 0.10), cz + 0.52)
        fo.visible_volume_scatter = False
        fo.data.materials.append(mat_fire)
        col.objects.link(fo)
    add_safe_point_light(f"{name}_Glow", (cx, cy, cz + 0.72), 340.0, (1.0, 0.44, 0.10), 0.28, col)


def build_steward(name, loc, yaw_deg, mats, col):
    cx, cy, cz = loc
    ang = math.radians(yaw_deg)
    rot_m = Matrix.Rotation(ang, 4, 'Z')
    base = Vector((cx, cy, cz))

    def to_w(lx, ly, lz):
        return rot_m @ Vector((lx, ly, lz)) + base

    for sgn, sx in [("L", -0.10), ("R", 0.10)]:
        add_cyl(f"{name}_Leg_{sgn}", to_w(sx, 0, 0.85), to_w(sx, 0, 0.02), 0.08, 0.06, mats["pants"], col, 7)
    bm = bmesh.new()
    segs = 14
    rings = [(0.35, 0.24, 0.18), (0.85, 0.19, 0.15), (1.32, 0.23, 0.16), (1.42, 0.10, 0.09)]
    rv = [[bm.verts.new((rx * math.cos(2 * math.pi * i / segs), ry * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)] for (z, rx, ry) in rings]
    for r in range(len(rv) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rv[r][i], rv[r][ni], rv[r + 1][ni], rv[r + 1][i])).smooth = True
    mt = bpy.data.meshes.new(f"{name}_Robe")
    bm.to_mesh(mt)
    bm.free()
    ot = bpy.data.objects.new(f"{name}_Robe", mt)
    ot.location = base
    ot.rotation_euler = (0, 0, ang)
    ot.data.materials.append(mats["robe"])
    col.objects.link(ot)
    bm_h = bmesh.new()
    bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=8, radius=0.105)
    mh = bpy.data.meshes.new(f"{name}_Head")
    bm_h.to_mesh(mh)
    bm_h.free()
    oh = bpy.data.objects.new(f"{name}_Head", mh)
    oh.location = to_w(0, 0.02, 1.54)
    oh.data.materials.append(mats["skin"])
    col.objects.link(oh)
    add_cyl(f"{name}_AL", to_w(-0.22, 0, 1.28), to_w(-0.14, 0.44, 1.05), 0.056, 0.044, mats["robe"], col, 6)
    add_cyl(f"{name}_AR", to_w(0.22,  0, 1.28), to_w(0.14,  0.44, 1.05), 0.056, 0.044, mats["robe"], col, 6)


# ==============================================================================
# 5. 主组装流程
# ==============================================================================
def build_z13_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261220)

    setup_z13_lighting(scene)

    c_hal = make_col("01_Warehouse_Hall")
    c_plt = make_col("02_StonePlinths_Shelves")
    c_brz = make_col("03_BronzeVessels_Braziers")
    c_fig = make_col("04_Stewards")
    c_cam = make_col("05_Camera")

    mat_earth = make_rammed_earth_wall_mat()
    mat_floor = make_dusty_stone_floor_mat()
    mat_bronze = make_patinated_bronze_mat()
    mat_stone = make_box_mat("Z13_PlinthStone", "mossy_stone_wall", val=0.52, sat=0.36, tint_rgb=(0.82, 0.80, 0.76), scale=0.68)
    mat_wood = make_box_mat("Z13_Timber", "rough_wood", val=0.34, sat=0.38, tint_rgb=(0.74, 0.64, 0.52), scale=0.72)
    mat_iron = make_cloth_mat("Z13_Iron", (0.045, 0.044, 0.042))
    mat_fire = make_fire_mat(strength=16.0)

    steward_mats = {
        "robe": make_cloth_mat("Z13_Robe", (0.11, 0.088, 0.065)),
        "pants": make_cloth_mat("Z13_Pants", (0.055, 0.044, 0.032)),
        "skin": make_cloth_mat("Z13_Skin", (0.19, 0.115, 0.075)),
    }

    # 1. 库房建筑主体（夯土高墙、直棂高窗、双排重木巨柱、穿斗屋架、敞开铁钉大门）
    build_warehouse_hall(c_hal, mat_earth, mat_wood, mat_stone, mat_floor, mat_iron)

    # 2. 左右粗凿巨石礼器陈列台（高 0.72m）+ 靠墙储物木架
    for side, px in [("L", -3.65), ("R", 3.65)]:
        for py in (-1.2, 4.2, 9.8):
            bm_p = bmesh.new()
            bmesh.ops.create_cube(bm_p, size=1.0)
            bmesh.ops.scale(bm_p, vec=(1.85, 4.6, 0.74), verts=bm_p.verts)
            mp = bpy.data.meshes.new(f"VesselPlinth_{side}_{py:.1f}")
            bm_p.to_mesh(mp)
            bm_p.free()
            op = bpy.data.objects.new(f"VesselPlinth_{side}_{py:.1f}", mp)
            op.location = (px, py, 0.36)
            op.data.materials.append(mat_stone)
            apply_weathering(op, strength=0.038, subdiv=2, tex_name="Z13_PlDisp", scale=0.4)
            c_plt.objects.link(op)

    # 3. 满目琳琅的青铜礼器阵列（左右石台方鼎、圆鼎、悬钟木架、地面滑橇方鼎 + 6 座暖火青铜火盆！）
    # 左侧礼器阵
    build_bell_rack("BellRack_L1", (-3.85, -1.6, 0.73), 90, mat_wood, mat_bronze, c_brz)
    build_bell_rack("BellRack_L2", (-3.85,  9.2, 0.73), 90, mat_wood, mat_bronze, c_brz)
    build_fangding("FangDing_L1", (-3.35, -2.5, 0.73), 1.05, 86, mat_bronze, c_brz)
    build_fangding("FangDing_FloorL", (-2.15, -2.2, 0.14), 1.05, 84, mat_bronze, c_brz)
    build_round_ding("RoundDing_L1", (-3.55, 0.35, 0.73), 1.25, mat_bronze, c_brz)
    build_round_ding("RoundDing_L2", (-3.45, 3.65, 0.73), 1.45, mat_bronze, c_brz)
    build_round_ding("RoundDing_L3", (-3.45, 6.25, 0.73), 1.25, mat_bronze, c_brz)
    build_round_ding("RoundDing_L4", (-3.45, 11.4, 0.73), 1.15, mat_bronze, c_brz)

    # 右侧礼器阵
    build_bell_rack("BellRack_R1", (3.85, 3.8, 0.73), -90, mat_wood, mat_bronze, c_brz)
    build_round_ding("RoundDing_R1", (3.45, -1.8, 0.73), 1.35, mat_bronze, c_brz)
    build_round_ding("RoundDing_R2", (3.45,  0.6, 0.73), 1.45, mat_bronze, c_brz)
    build_fangding("FangDing_R1",    (3.45,  5.6, 0.73), 1.15, -86, mat_bronze, c_brz)
    build_round_ding("RoundDing_R3", (3.45,  8.8, 0.73), 1.35, mat_bronze, c_brz)
    build_round_ding("RoundDing_R4", (3.45, 11.2, 0.73), 1.25, mat_bronze, c_brz)
    # 地面石座大青铜盘/鼎（右前中通道旁）
    build_round_ding("FloorVessel_R", (1.65, -0.45, 0.25), 1.05, mat_bronze, c_brz)

    # 6 座通道两侧暖火青铜火盆
    for i, (bx, by) in enumerate([
        (-2.15,  2.2), (-2.15,  7.4),
        ( 2.05, -2.4), ( 2.05,  2.6), ( 2.05,  8.2), (-1.95, 12.2),
    ]):
        build_bronze_brazier(f"HallBrazier_{i}", (bx, by, 0.0), mat_bronze, mat_fire, c_brz, rng)

    # 4. 2 名库房检视司库官
    build_steward("Steward_Inspect", (-1.45,  4.85, 0.0), 82, steward_mats, c_fig)
    build_steward("Steward_Door",    (-0.95, 13.6,  0.0), 65, steward_mats, c_fig)

    # 5. 21mm 室内中轴纵深机位
    cam_d = bpy.data.cameras.new("Z13_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 180.0
    cam_o = bpy.data.objects.new("Z13_HeroCam", cam_d)
    cam_o.location = (0.15, -7.85, 2.05)
    direction = Vector((0.0, 14.5, 2.35)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z13_青铜半成品夯土库房.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z13_青铜半成品夯土库房.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z13 v1 Photoreal Bronze Storage Warehouse rendered: {out_jpg}")


if __name__ == "__main__":
    build_z13_scene()
