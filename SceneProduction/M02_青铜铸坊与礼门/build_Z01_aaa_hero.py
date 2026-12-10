# -*- coding: utf-8 -*-
"""
Z01 南郭水关与夯土双阙 · v6 1:1 建筑结构精准复刻 + 17 套全 2K 实拍摄影测量 PBR
专材专用矩阵：
- rock_wall_08         -> 右后方连绵青灰峭壁
- medieval_blocks_05   -> 双阙高石基、三孔水关石拱桥与石护墙
- sandstone_cracks + plastered_wall_02 -> 正宗粗粝剥落淡黄灰版筑夯土双阙与王城城垣
- reed_roof_04         -> 望亭精致攒尖四坡茅草顶与铸坊茅草连棚
- clay_roof_tiles_02   -> 远景王城重檐明堂大殿与 3 座亭式望楼古灰瓦顶
- weathered_brown_planks -> 水闸门、望亭细密木栏杆、左阙桥头门洞
- mossy_cobblestone    -> 右前转角石阶平台与桥面青苔石路
- forest_floor + brown_mud_rocks_01 -> 河岸潮湿泥土荒草坡
- overcast_soil_puresky_2k.exr + Blender 5.1 Mist Pass 零噪点电影深度雾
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

_DISP_TEX = None
def get_weather_tex():
    global _DISP_TEX
    if _DISP_TEX is None:
        t = bpy.data.textures.new("M02_WeatherV6", type='CLOUDS')
        t.noise_scale = 0.68
        t.noise_depth = 5
        _DISP_TEX = t
    return _DISP_TEX

def apply_weathering(obj, strength=0.09, subdiv=3):
    if not obj or obj.type != 'MESH':
        return
    sub = obj.modifiers.new("SubdivW", 'SUBSURF')
    sub.subdivision_type = 'SIMPLE'
    sub.levels = subdiv
    sub.render_levels = subdiv
    disp = obj.modifiers.new("DisplaceW", 'DISPLACE')
    disp.texture = get_weather_tex()
    disp.texture_coords = 'GLOBAL'
    disp.strength = strength
    disp.mid_level = 0.5

def setup_hdri_and_mist(scene):
    world = scene.world or bpy.data.worlds.new("M02_HDRI_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.96

    if os.path.isfile(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(120.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = lib.load_img(HDRI_PATH, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.65
        hsv.inputs["Value"].default_value = 0.95
        nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.48, 0.52, 0.53, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    for obj in list(bpy.data.objects):
        if obj.name.startswith("M02_Sun"):
            bpy.data.objects.remove(obj, do_unlink=True)
    sd = bpy.data.lights.new("M02_Sun_Overcast", type='SUN')
    sd.energy = 0.85
    sd.color = (0.88, 0.93, 0.96)
    sd.angle = math.radians(36.0)
    so = bpy.data.objects.new("M02_Sun_Overcast", sd)
    so.rotation_euler = (math.radians(42), math.radians(16), math.radians(-50))
    scene.collection.objects.link(so)

    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 28.0
    world.mist_settings.depth = 125.0
    world.mist_settings.falloff = 'QUADRATIC'

    ng = bpy.data.node_groups.new("M02_MistCompV6", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    m_mul = ng.nodes.new("ShaderNodeMath"); m_mul.operation = 'MULTIPLY'; m_mul.inputs[1].default_value = 0.62
    ng.links.new(rl.outputs["Mist"], m_mul.inputs[0])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs[7].default_value = (0.58, 0.62, 0.62, 1.0)
    ng.links.new(m_mul.outputs["Value"], mix.inputs["Factor"])
    ng.links.new(rl.outputs["Image"], mix.inputs[6])
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    gout = ng.nodes.new("NodeGroupOutput")
    ng.links.new(mix.outputs[2], gout.inputs["Image"])

def make_v6_rammed_earth():
    """正宗淡黄灰风化剥落版筑夯土：sandstone_cracks + plastered_wall_02 实拍混编 + 水平夹板压层 + 强 AO"""
    m = bpy.data.materials.new("M02_V6_RammedEarth")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")

    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.95, 0.95, 0.95)
    nt.links.new(tc.outputs["UV"], mp1.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], mp2.inputs["Vector"])

    d1 = os.path.join(lib.TEX_AAA, "sandstone_cracks")
    d2 = os.path.join(lib.TEX_AAA, "plastered_wall_02")
    a1 = nt.nodes.new("ShaderNodeTexImage"); a1.image = lib.load_img(os.path.join(d1, "Diffuse.jpg"), 'sRGB')
    n1 = nt.nodes.new("ShaderNodeTexImage"); n1.image = lib.load_img(os.path.join(d1, "nor_gl.jpg"), 'Non-Color')
    r1 = nt.nodes.new("ShaderNodeTexImage"); r1.image = lib.load_img(os.path.join(d1, "Rough.jpg"), 'Non-Color')
    a2 = nt.nodes.new("ShaderNodeTexImage"); a2.image = lib.load_img(os.path.join(d2, "Diffuse.jpg"), 'sRGB')
    n2 = nt.nodes.new("ShaderNodeTexImage"); n2.image = lib.load_img(os.path.join(d2, "nor_gl.jpg"), 'Non-Color')
    for im in (a1, n1, r1): nt.links.new(mp1.outputs["Vector"], im.inputs["Vector"])
    for im in (a2, n2):     nt.links.new(mp2.outputs["Vector"], im.inputs["Vector"])

    mix_a = nt.nodes.new("ShaderNodeMix"); mix_a.data_type = 'RGBA'; mix_a.inputs["Factor"].default_value = 0.48
    nt.links.new(a1.outputs["Color"], mix_a.inputs[6])
    nt.links.new(a2.outputs["Color"], mix_a.inputs[7])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.68
    hsv.inputs["Value"].default_value = 0.78
    nt.links.new(mix_a.outputs[2], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.78
    tint.inputs[7].default_value = (0.88, 0.77, 0.58, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 水平夯层深缝
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = 'BANDS'; wave.bands_direction = 'Z'
    wave.inputs["Scale"].default_value = 1.55; wave.inputs["Distortion"].default_value = 3.8; wave.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    cr_w = nt.nodes.new("ShaderNodeValToRGB")
    cr_w.color_ramp.elements[0].position = 0.10; cr_w.color_ramp.elements[0].color = (0.58, 0.54, 0.48, 1.0)
    cr_w.color_ramp.elements[1].position = 0.36; cr_w.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wave.outputs["Fac"], cr_w.inputs["Fac"])
    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = 'RGBA'; mix_w.blend_type = 'MULTIPLY'; mix_w.inputs["Factor"].default_value = 0.72
    nt.links.new(tint.outputs[2], mix_w.inputs[6]); nt.links.new(cr_w.outputs["Color"], mix_w.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.4
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'; mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_w.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    r_add = nt.nodes.new("ShaderNodeMath"); r_add.operation = 'ADD'; r_add.use_clamp = True; r_add.inputs[1].default_value = 0.24
    nt.links.new(r1.outputs["Color"], r_add.inputs[0]); nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])

    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = 'RGBA'; mix_n.inputs["Factor"].default_value = 0.45
    nt.links.new(n1.outputs["Color"], mix_n.inputs[6]); nt.links.new(n2.outputs["Color"], mix_n.inputs[7])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.65
    nt.links.new(mix_n.outputs[2], nm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.40; bp.inputs["Distance"].default_value = 0.03
    nt.links.new(wave.outputs["Fac"], bp.inputs["Height"]); nt.links.new(nm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_turbulent_creek():
    m = bpy.data.materials.new("M02_V6_CreekWater")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.333; bsdf.inputs["Coat Weight"].default_value = 0.72
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (1.5, 0.32, 1.0)
    nt.links.new(tc.outputs["Object"], mp1.inputs["Vector"])
    ns1 = nt.nodes.new("ShaderNodeTexNoise"); ns1.inputs["Scale"].default_value = 1.8; ns1.inputs["Detail"].default_value = 12.0; ns1.inputs["Roughness"].default_value = 0.70
    nt.links.new(mp1.outputs["Vector"], ns1.inputs["Vector"])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_y = nt.nodes.new("ShaderNodeMath"); add_y.operation = 'ADD'; add_y.inputs[1].default_value = 3.0
    nt.links.new(sep.outputs["Y"], add_y.inputs[0])
    abs_y = nt.nodes.new("ShaderNodeMath"); abs_y.operation = 'ABSOLUTE'; nt.links.new(add_y.outputs["Value"], abs_y.inputs[0])
    map_y = nt.nodes.new("ShaderNodeMapRange"); map_y.clamp = True
    map_y.inputs["From Min"].default_value = 0.0; map_y.inputs["From Max"].default_value = 8.0
    map_y.inputs["To Min"].default_value = 1.0; map_y.inputs["To Max"].default_value = 0.0
    nt.links.new(abs_y.outputs["Value"], map_y.inputs["Value"])

    abs_x = nt.nodes.new("ShaderNodeMath"); abs_x.operation = 'ABSOLUTE'; nt.links.new(sep.outputs["X"], abs_x.inputs[0])
    map_x = nt.nodes.new("ShaderNodeMapRange"); map_x.clamp = True
    map_x.inputs["From Min"].default_value = 8.5; map_x.inputs["From Max"].default_value = 11.2
    map_x.inputs["To Min"].default_value = 1.0; map_x.inputs["To Max"].default_value = 0.0
    nt.links.new(abs_x.outputs["Value"], map_x.inputs["Value"])

    zone = nt.nodes.new("ShaderNodeMath"); zone.operation = 'MULTIPLY'
    nt.links.new(map_y.outputs["Result"], zone.inputs[0]); nt.links.new(map_x.outputs["Result"], zone.inputs[1])
    foam_raw = nt.nodes.new("ShaderNodeMath"); foam_raw.operation = 'MULTIPLY'
    nt.links.new(zone.outputs["Value"], foam_raw.inputs[0]); nt.links.new(ns1.outputs["Fac"], foam_raw.inputs[1])
    cr_fm = nt.nodes.new("ShaderNodeValToRGB")
    cr_fm.color_ramp.elements[0].position = 0.32; cr_fm.color_ramp.elements[0].color = (0,0,0,1)
    cr_fm.color_ramp.elements[1].position = 0.54; cr_fm.color_ramp.elements[1].color = (0.86,0.86,0.86,1)
    nt.links.new(foam_raw.outputs["Value"], cr_fm.inputs["Fac"])

    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (0.045, 0.068, 0.055, 1.0)
    mix_c.inputs[7].default_value = (0.66, 0.70, 0.68, 1.0)
    nt.links.new(cr_fm.outputs["Color"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])

    mix_r = nt.nodes.new("ShaderNodeMapRange"); mix_r.clamp = True
    mix_r.inputs["To Min"].default_value = 0.25; mix_r.inputs["To Max"].default_value = 0.68
    nt.links.new(cr_fm.outputs["Color"], mix_r.inputs["Value"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.09
    nt.links.new(ns1.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def load_gltf_template(asset_name, col_hidden):
    adir = os.path.join(CC0_DIR, asset_name)
    if not os.path.isdir(adir): return [], 1.0
    gltfs = [f for f in os.listdir(adir) if f.lower().endswith('.gltf')]
    if not gltfs: return [], 1.0
    before = set(bpy.data.objects)
    try: bpy.ops.import_scene.gltf(filepath=os.path.join(adir, gltfs[0]))
    except Exception: return [], 1.0
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    bpy.context.view_layer.update()
    max_dim = max([0.01] + [max(o.dimensions.x, o.dimensions.y, o.dimensions.z) for o in meshes])
    for o in new_objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        col_hidden.objects.link(o)
    return meshes, max_dim

def place_cc0(template_pair, name, loc, target_size=1.0, rot_z=0.0, col=None):
    templates, max_dim = template_pair
    if not templates: return None
    s = target_size / max(0.05, max_dim)
    parent = bpy.data.objects.new(name, None)
    parent.location = loc; parent.rotation_euler = (0.0, 0.0, rot_z); parent.scale = (s, s, s)
    col.objects.link(parent)
    for idx, tmpl in enumerate(templates):
        inst = bpy.data.objects.new(f"{name}_m{idx}", tmpl.data)
        inst.matrix_local = tmpl.matrix_world.copy(); inst.parent = parent; col.objects.link(inst)
    return parent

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
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.04, segments=1, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj = lib.finalize(name, bm, (0,0,0), mat, col, uv=0.48)
    apply_weathering(obj, strength=0.05, subdiv=2)
    return obj

def add_cyclopean_base(name, x1, x2, y1, y2, z1, z2, mat, col, seed=1):
    rng = random.Random(seed); bm = bmesh.new()
    dx, dy, dz = abs(x2-x1), abs(y2-y1), abs(z2-z1)
    along_x = dx >= dy; length = dx if along_x else dy; thick = dy if along_x else dx
    rows = max(2, int(round(dz / 0.72))); rh = dz / rows
    for r in range(rows):
        rz1 = z1 + r * rh; rz2 = rz1 + rh * rng.uniform(0.90, 1.05)
        pos = -rng.uniform(0.0, 0.5)
        while pos < length:
            bw = rng.uniform(0.75, 1.55)
            p1, p2 = max(0.0, pos), min(length, pos + bw - 0.03); pos += bw
            if p2 - p1 < 0.25: continue
            jit = rng.uniform(-0.08, 0.13)
            if along_x:
                cx, cy, cz = x1+(p1+p2)*0.5, (y1+y2)*0.5+jit, (rz1+rz2)*0.5
                sx, sy, sz = p2-p1, thick+rng.uniform(-0.05,0.14), rz2-rz1
            else:
                cx, cy, cz = (x1+x2)*0.5+jit, y1+(p1+p2)*0.5, (rz1+rz2)*0.5
                sx, sy, sz = thick+rng.uniform(-0.05,0.14), p2-p1, rz2-rz1
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx,cy,cz)) @ Matrix.Diagonal((sx,sy,sz,1.0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.06, segments=1, affect='EDGES', clamp_overlap=True)
    obj = lib.finalize(name, bm, (0,0,0), mat, col, uv=0.45)
    apply_weathering(obj, strength=0.08, subdiv=2)
    return obj

def add_subtle_ding(name, x, y, z, scale, mats, col, col_l):
    for k in range(3):
        ang = k * math.tau / 3.0
        lib.add_cyl(f"{name}_L{k}", x+math.cos(ang)*0.34*scale, y+math.sin(ang)*0.34*scale, z, z+0.52*scale, 0.075*scale, 0.11*scale, 8, mats["bronze"], col)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.52*scale)
    for v in bm.verts:
        v.co.z *= 0.72
        if v.co.z > 0.28*scale: v.co.z = 0.28*scale
    lib.finalize(f"{name}_B", bm, (x, y, z+0.68*scale), mats["bronze"], col, uv=0.6, smooth=True)
    lib.add_cyl(f"{name}_R", x, y, z+0.90*scale, z+0.99*scale, 0.54*scale, 0.56*scale, 16, mats["bronze"], col)
    for sx in (-0.48*scale, 0.48*scale):
        lib.add_box(f"{name}_E{sx:.1f}", x+sx-0.05*scale, x+sx+0.05*scale, y-0.08*scale, y+0.08*scale, z+0.96*scale, z+1.24*scale, mats["bronze"], col, bevel=0.015)
    lib.add_cyl(f"{name}_Coal", x, y, z+0.92*scale, z+1.03*scale, 0.42*scale, 0.36*scale, 10, mats["dark_void"], col)
    det.add_flame_tongues(f"{name}_Flm", x, y, z+1.0*scale, scale*0.85, mats, col)
    det.add_point_light(f"L_{name}", (x, y, z+1.45*scale), 380*(scale**1.3), (1.0, 0.38, 0.08), 0.28*scale, col_l)

def add_slender_que_tower(name, sx, mats, col, col_l, has_bridge_door=False):
    """1:1 复刻概念图修长挺拔方锥形周代双阙：4.2m高粗石基 + 8.8m修长收分夯土塔 + 精致尖顶四坡攒尖草顶"""
    # 1. 高大粗犷巨石乱砌台基 (宽 6.8m, 高 4.2m)
    add_cyclopean_base(f"{name}_BaseS", sx - 3.5, sx + 3.5, -3.5, -2.5, -1.2, 4.2, mats["stone_blocks"], col, seed=31 if sx<0 else 41)
    add_cyclopean_base(f"{name}_BaseIn", sx - 3.5 if sx>0 else sx + 2.5, sx - 2.5 if sx>0 else sx + 3.5, -3.4, 3.4, -1.2, 4.2, mats["stone_blocks"], col, seed=32 if sx<0 else 42)
    lib.add_box(f"{name}_BaseCore", sx - 3.2, sx + 3.2, -3.2, 3.2, -1.2, 4.1, mats["stone_blocks"], col)

    # 2. 修长收分版筑夯土塔身 (Z: 4.1 -> 12.6m, 底宽 6.2m 收分至顶宽 4.5m -> 极其挺拔！)
    q_earth = lib.add_tapered_terrace(f"{name}_Earth", sx - 3.1, sx + 3.1, -3.1, 3.1, 4.1, 12.6, 0.85, mats["rammed_earth"], col, uv=0.38)
    apply_weathering(q_earth, strength=0.14, subdiv=3)
    # 水平外露木拉结横梁
    for tz in (6.2, 8.6, 10.8):
        shr = (tz - 4.1) / 8.5 * 0.85
        tb = lib.add_box(f"{name}_Tie_{tz:.1f}", sx - 3.1 + shr - 0.08, sx + 3.1 - shr + 0.08, -3.1 + shr - 0.08, 3.1 - shr + 0.08, tz, tz + 0.14, mats["planks"], col, bevel=0.015)
        apply_weathering(tb, strength=0.02, subdiv=1)

    # 左阙内侧通往桥面的高大木框门洞（1:1 概念图细节！）
    if has_bridge_door:
        dx = sx + 2.85
        lib.add_box(f"{name}_DoorVoid", dx - 0.35, dx + 0.35, -0.85, 0.85, 4.8, 7.1, mats["dark_void"], col)
        lib.add_box(f"{name}_DoorLintel", dx - 0.42, dx + 0.42, -1.05, 1.05, 7.05, 7.32, mats["planks"], col)

    # 3. 顶部微挑木托檐 + 细密竖棂周代木栏杆 + 4根细挺立柱 + 精致尖顶四坡攒尖草顶（绝非大伞！）
    lib.add_box(f"{name}_Deck", sx - 2.85, sx + 2.85, -2.85, 2.85, 12.6, 13.05, mats["planks"], col, bevel=0.02)
    for ry in (-2.68, 2.68):
        lib.add_box(f"{name}_RailTopX_{ry:.1f}", sx - 2.72, sx + 2.72, ry - 0.08, ry + 0.08, 13.85, 14.00, mats["planks"], col)
        for rx in range(-5, 6):
            lib.add_box(f"{name}_BalX_{ry:.1f}_{rx}", sx + rx*0.50 - 0.045, sx + rx*0.50 + 0.045, ry - 0.045, ry + 0.045, 13.05, 13.88, mats["planks"], col)
    for rx in (sx - 2.68, sx + 2.68):
        lib.add_box(f"{name}_RailTopY_{rx:.1f}", rx - 0.08, rx + 0.08, -2.72, 2.72, 13.85, 14.00, mats["planks"], col)
        for ry in range(-5, 6):
            lib.add_box(f"{name}_BalY_{rx:.1f}_{ry}", rx - 0.045, rx + 0.045, ry*0.50 - 0.045, ry*0.50 + 0.045, 13.05, 13.88, mats["planks"], col)
    for px in (sx - 2.05, sx + 2.05):
        for py in (-2.05, 2.05):
            lib.add_cyl(f"{name}_Post_{px:.1f}_{py:.1f}", px, py, 13.05, 15.65, 0.16, 0.14, 8, mats["planks"], col)
    for r_i in range(-5, 6):
        lib.add_box(f"{name}_Raf_{r_i}", sx + r_i*0.48 - 0.035, sx + r_i*0.48 + 0.035, -2.95, 2.95, 15.48, 15.62, mats["planks"], col)
    # 精致尖顶四坡攒尖草顶（宽 6.6m, 高 2.55m -> 比例完全对准参考图！）
    roof = lib.add_zhou_hip_roof(f"{name}_Thatch", sx, 0, 15.58, 6.8, 6.8, 2.55, mats["thatch"], col, uv=0.75)
    apply_weathering(roof, strength=0.11, subdiv=3)
    add_subtle_ding(f"{name}_Fire", sx, 0, 13.05, 0.85, mats, col, col_l)

def add_subdivided_river(mat, col):
    bm = bmesh.new(); nx, ny = 72, 72; grid = []
    for iy in range(ny + 1):
        row = []; y = -38.0 + (iy / ny) * 155.0
        for ix in range(nx + 1):
            x = -46.0 + (ix / nx) * 92.0
            surge = (math.sin(x*1.5+y*0.9)*0.07 + math.cos(x*2.4-y*1.6)*0.05) if (-11<x<11 and -12<y<2) else 0.0
            row.append(bm.verts.new((x, y, surge + math.sin(x*0.6+y*0.4)*0.025)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize("Creek_WaterSurface", bm, (0,0,0), mat, col, uv=0.14, smooth=True)

def add_sculpted_valley(mats, col):
    bm = bmesh.new(); nx, ny = 84, 76; grid = []
    for iy in range(ny + 1):
        row = []; y = -42.0 + (iy / ny) * 185.0
        for ix in range(nx + 1):
            x = -115.0 + (ix / nx) * 230.0
            river_cx = math.sin(y*0.028)*4.5 + max(0.0, y-8.0)*0.06
            river_hw = 10.6 + math.sin(y*0.055)*1.4
            d = abs(x - river_cx)
            if d < river_hw:
                z = -1.8 + ((d / river_hw) ** 2.2) * 1.75
            else:
                out = d - river_hw
                z = -0.05 + (1.0 - math.exp(-out / 6.0)) * 2.5
                if x < -6.0 and y > 48.0:
                    z += min(1.0, (-6.0-x)/32.0) * min(1.0, (y-48.0)/30.0) * 19.0
            z += (math.sin(x*0.17)*math.cos(y*0.15)*0.6 + math.sin(x*0.41+y*0.33)*0.22) * (0.3 if d<river_hw else 1.0)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix+1], grid[iy+1][ix+1], grid[iy+1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize("Valley_ForestMud", bm, (0,0,0), mats["forest_mud"], col, uv=0.22, smooth=True)

def build_Z01_v6():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()
    mats = det.add_extra_materials(mats)

    # 17 套全 2K 实拍摄影测量 PBR 专材专用绑定！
    mats["rammed_earth"] = make_v6_rammed_earth()
    mats["water"]        = make_turbulent_creek()
    mats["stone_blocks"] = lib._make_photo_pbr("M02_V6_MedievalBlocks", "medieval_blocks_05", uv_scale=0.68, sat=0.45, val=0.62, tint=(0.76,0.79,0.75,1.0), rough_bias=0.06, norm_str=1.25, add_moss=True)
    mats["cliff_rock"]   = lib._make_photo_pbr("M02_V6_CliffRock", "rock_wall_08", uv_scale=0.35, sat=0.38, val=0.58, tint=(0.72,0.76,0.76,1.0), rough_bias=0.10, norm_str=1.35, add_moss=True)
    mats["cobble"]       = lib._make_photo_pbr("M02_V6_MossyCobble", "mossy_cobblestone", uv_scale=0.62, sat=0.68, val=0.68, tint=(0.78,0.80,0.74,1.0), rough_bias=0.02, norm_str=1.15)
    mats["forest_mud"]   = lib._make_photo_pbr("M02_V6_ForestMud", "forest_floor", uv_scale=0.40, sat=0.72, val=0.55, tint=(0.74,0.70,0.58,1.0), rough_bias=0.14, norm_str=1.15)
    mats["planks"]       = lib._make_photo_pbr("M02_V6_WeatheredPlanks", "weathered_brown_planks", uv_scale=0.85, sat=0.62, val=0.38, tint=(0.68,0.56,0.44,1.0), rough_bias=0.12, norm_str=1.20)
    mats["thatch"]       = lib._make_photo_pbr("M02_V6_ReedRoof", "reed_roof_04", uv_scale=1.15, sat=0.68, val=0.64, tint=(0.82,0.75,0.58,1.0), rough_bias=0.18, norm_str=1.50)
    mats["royal_tiles"]  = lib._make_photo_pbr("M02_V6_ClayRoofTiles", "clay_roof_tiles_02", uv_scale=0.95, sat=0.28, val=0.38, tint=(0.60,0.64,0.66,1.0), rough_bias=0.14, norm_str=1.15)

    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    setup_hdri_and_mist(scene)

    col = make_col("Z01_Architecture")
    col_nat = make_col("Z01_CC0_Nature")
    col_l = make_col("Z01_Lights")
    col_tmpl = make_col("Z01_Templates_Hidden")
    col_tmpl.hide_render = True; col_tmpl.hide_viewport = True

    t_boulder = load_gltf_template("boulder_01", col_tmpl)
    t_rocks   = load_gltf_template("coast_rocks_01", col_tmpl)
    t_grass   = load_gltf_template("grass_medium_01", col_tmpl)
    t_tree    = load_gltf_template("island_tree_01", col_tmpl)

    # 1. 河谷泥草地 + 湍流急水
    add_sculpted_valley(mats, col)
    add_subdivided_river(mats["water"], col)

    # 2. 1:1 高瘦庄重单孔真石拱水关桥 + 左右木闸 + 透空粗石矮护栏（告别锯齿小垛口！）
    for px in (-10.5, -3.5, 3.5, 10.5):
        add_cyclopean_base(f"BridgePier_{px:.1f}", px-1.15, px+1.15, -2.5, 2.5, -1.5, 4.7, mats["stone_blocks"], col, seed=int(abs(px)*19))
    # 高瘦单孔半圆石拱（跨度 4.7m，拱顶高达 4.75m）
    add_true_stone_arch("Center_TallArch", 0.0, 0.0, 1.8, 2.35, 3.20, 5.1, 15, mats["stone_blocks"], col)
    add_cyclopean_base("Spandrel_L", -11.0, -2.0, -2.4, 2.4, 3.8, 4.9, mats["stone_blocks"], col, seed=21)
    add_cyclopean_base("Spandrel_R", 2.0, 11.0, -2.4, 2.4, 3.8, 4.9, mats["stone_blocks"], col, seed=22)
    deck = lib.add_box("Bridge_Deck", -11.8, 11.8, -2.6, 2.6, 4.75, 5.15, mats["cobble"], col, bevel=0.04)
    apply_weathering(deck, strength=0.04, subdiv=2)

    # 左右厚重古木板水闸门
    for gx_c in (-7.0, 7.0):
        lib.add_box(f"GateBeam_{gx_c:.1f}", gx_c-2.5, gx_c+2.5, -0.45, 0.45, 3.9, 4.5, mats["planks"], col)
        for k in range(7):
            bx = gx_c - 2.1 + k * 0.70
            lib.add_box(f"GatePlank_{gx_c:.1f}_{k}", bx-0.14, bx+0.14, -0.22, 0.22, -0.4, 4.1, mats["planks"], col, bevel=0.02)
        for hz in (0.6, 1.7, 2.8, 3.7):
            lib.add_box(f"GateCross_{gx_c:.1f}_{hz:.1f}", gx_c-2.4, gx_c+2.4, -0.30, 0.30, hz-0.12, hz+0.12, mats["planks"], col)

    # 1:1 概念图透空粗石栏杆（石立柱 + 横石栏杆 + 4 尊低调青铜火鼎）
    for sy in (-2.38, 2.38):
        lib.add_box(f"RailBeam_{sy:.1f}", -10.8, 10.8, sy-0.18, sy+0.18, 5.72, 5.96, mats["stone_blocks"], col, bevel=0.03)
        for cx in range(-10, 11, 2):
            lib.add_box(f"RailPost_{sy:.1f}_{cx}", cx-0.24, cx+0.24, sy-0.22, sy+0.22, 5.15, 6.08, mats["stone_blocks"], col, bevel=0.03)
    for dx in (-5.0, -1.8, 1.8, 5.0):
        add_subtle_ding(f"BridgeDing_{dx:.1f}", dx, -2.25, 6.05, 0.60, mats, col, col_l)

    # 3. 1:1 修长挺拔双阙（左阙带通往桥面木框门洞！）
    add_slender_que_tower("Que_Left",  -13.6, mats, col, col_l, has_bridge_door=True)
    add_slender_que_tower("Que_Right",  13.6, mats, col, col_l, has_bridge_door=False)

    # 4. 左右延伸夯土城墙 + 左前岸边石阶与青铜缸 + 右前转角石阶平台与两尊青铜火鼎
    ow_w = lib.add_tapered_terrace("OuterWall_W", -58, -16.8, -2.4, 2.2, 1.4, 6.8, 0.55, mats["rammed_earth"], col, uv=0.35)
    ow_e = lib.add_tapered_terrace("OuterWall_E", 16.8, 58, -2.4, 2.2, 1.4, 6.8, 0.55, mats["rammed_earth"], col, uv=0.35)
    apply_weathering(ow_w, strength=0.14, subdiv=3); apply_weathering(ow_e, strength=0.14, subdiv=3)
    # 左前岸边石阶
    for s in range(5):
        lib.add_box(f"LeftStep_{s}", -24.5, -20.5, -13.0+s*0.6, -12.3+s*0.6, 0.6, 1.0+s*0.25, mats["stone_blocks"], col, bevel=0.03)
    add_subtle_ding("LeftBankDing", -23.0, -9.5, 2.1, 0.80, mats, col, col_l)
    # 右前转角石阶平台（1:1 概念图右前结构）
    add_cyclopean_base("ForePlat_E", 10.2, 23.0, -19.5, -9.2, 0.0, 2.6, mats["stone_blocks"], col, seed=88)
    lib.add_box("ForeDeck_E", 10.5, 22.8, -19.2, -9.4, 2.2, 2.65, mats["cobble"], col)
    # 平台低石矮护墙
    add_cyclopean_base("ForeParapet_E", 10.3, 11.1, -18.5, -10.5, 2.6, 3.35, mats["stone_blocks"], col, seed=89)
    for s in range(6):
        lib.add_box(f"ForeStepE_{s}", 11.8, 15.6, -22.2+s*0.58, -21.5+s*0.58, 0.4, 0.9+s*0.30, mats["stone_blocks"], col, bevel=0.03)
    add_subtle_ding("ForeDing_E1", 11.6, -13.0, 2.65, 0.82, mats, col, col_l)
    add_subtle_ding("ForeDing_E2", 17.5, -17.2, 2.65, 1.05, mats, col, col_l)

    # 5. 左后铸铜作坊院（双尖顶土坯竖炉 + 茅草连棚 + 斜飘自然黑烟）
    for fx, fy in ((-22, 16), (-3, 28)):
        fn = lib.add_cyl(f"BgFurnace_{fx}", fx, fy, 1.4, 8.2, 2.5, 0.95, 14, mats["rammed_earth"], col)
        apply_weathering(fn, strength=0.14, subdiv=2)
        det.add_flame_tongues(f"BgFire_{fx}", fx, fy - 1.9, 1.8, 1.25, mats, col)
        det.add_point_light(f"L_BgFurn_{fx}", (fx, fy - 2.8, 2.6), 3200, (1.0, 0.34, 0.05), 1.2, col_l)
        det.add_smoke_plume(f"Smk_Furn_{fx}", fx, fy, 8.5, 16.0, 1.6, -6.5, mats, col, mat_key="smoke_dark")
        det.add_thatch_shed(f"BgShed_{fx}", fx - 5.2, fy - 1.5, 1.4, 6.4, 4.2, 2.8, mats, col, roof_type='shed')

    # 6. 1:1 彻底重做右后方连绵青灰峭壁 + 阶梯延展带马面墩台的暖黄王城高大城垣 + 3 座望楼 + 重檐明堂大殿与 4 面旗幡！
    # 横跨中右后方 (X: -2 ~ +98) 的嶙峋青灰悬崖 (rock_wall_08 2K PBR + 真实扫描巨岩群)
    cliff_main = lib.add_tapered_terrace("Royal_CliffMain", -2, 98, 48, 108, -1.0, 15.5, 6.5, mats["cliff_rock"], col, uv=0.22)
    apply_weathering(cliff_main, strength=0.65, subdiv=3)
    for rx, ry, rz, sz, ang in (
        (2, 46, 6.0, 14.0, 0.3), (14, 45, 7.2, 16.0, 1.4), (28, 45, 7.8, 17.0, 2.5),
        (44, 46, 7.5, 16.0, 0.8), (60, 46, 7.2, 16.0, 1.9), (78, 47, 7.0, 15.0, 3.0),
        (10, 44, 2.5, 12.0, 3.2), (24, 44, 3.0, 13.0, 4.1), (40, 44, 2.8, 13.0, 1.2)
    ):
        place_cc0(t_rocks, f"CliffRock_{rx}_{rz:.0f}", (rx, ry, rz), target_size=sz, rot_z=ang, col=col_nat)

    # 阶梯延展的暖黄版筑王城高大城垣 + 3 处凸出马面墩台
    rw = lib.add_tapered_terrace("Royal_CitadelWall", 0, 96, 52, 66, 15.0, 24.5, 1.3, mats["rammed_earth"], col, uv=0.26)
    apply_weathering(rw, strength=0.20, subdiv=3)
    for bx in (8, 36, 68):
        bast = lib.add_tapered_terrace(f"Royal_Bastion_{bx}", bx-4.5, bx+4.5, 49.5, 56.0, 14.5, 25.0, 0.9, mats["rammed_earth"], col, uv=0.26)
        apply_weathering(bast, strength=0.15, subdiv=2)
    # 3 座通透立柱亭式望楼（古灰瓦顶 clay_roof_tiles_02！）
    for wx, wy in ((8, 53), (20, 62), (68, 53)):
        for px in (wx - 3.2, wx + 3.2):
            for py in (wy - 3.0, wy + 3.0):
                lib.add_cyl(f"RTowerP_{wx}_{px:.0f}_{py:.0f}", px, py, 24.8, 28.4, 0.30, 0.26, 8, mats["planks"], col)
        lib.add_box(f"RTowerRail_{wx}", wx-3.4, wx+3.4, wy-3.2, wy+3.2, 25.2, 26.0, mats["planks"], col)
        lib.add_zhou_hip_roof(f"RTowerRoof_{wx}", wx, wy, 28.4, 10.6, 10.2, 2.8, mats["royal_tiles"], col, uv=0.55)

    # 巍峨双层重檐王城明堂正殿（稳居右上方三分点，古灰瓦顶 + 通透柱廊 + 4 面仪仗长旗幡）
    lib.add_tapered_terrace("RoyalHall_Base", 22, 66, 68, 90, 24.4, 27.6, 1.2, mats["rammed_earth"], col)
    lib.add_box("RoyalHall_Core", 28, 60, 73, 85, 27.6, 33.8, mats["rammed_earth"], col)
    for px in range(25, 64, 4):
        lib.add_cyl(f"RoyalHall_Col1_{px}", px, 70.5, 27.6, 34.4, 0.40, 0.35, 8, mats["planks"], col)
    lib.add_zhou_hip_roof("RoyalHall_Roof1", 44, 79, 34.2, 46, 26, 4.2, mats["royal_tiles"], col, uv=0.45)
    lib.add_box("RoyalHall_UpperCore", 32, 56, 75, 83, 36.8, 40.0, mats["rammed_earth"], col)
    for px in range(30, 59, 4):
        lib.add_cyl(f"RoyalHall_Col2_{px}", px, 73.2, 36.8, 40.2, 0.32, 0.28, 8, mats["planks"], col)
    lib.add_zhou_hip_roof("RoyalHall_Roof2", 44, 79, 40.0, 35, 20, 4.8, mats["royal_tiles"], col, uv=0.45)
    for fx in (18, 25, 62, 72):
        lib.add_cyl(f"FlagPole_{fx}", fx, 55, 24.5, 34.5, 0.13, 0.08, 6, mats["planks"], col)
        lib.add_box(f"Banner_{fx}", fx, fx + 1.3, 54.9, 55.1, 30.2, 33.6, mats["rammed_earth"], col)

    # 7. 真实 3D 扫描植被与巨岩群（左前垂柳框景 + 右岸茂密绿树 + 远山林线 + 河岸乱石与真实草丛）
    rng = random.Random(999)
    for idx, (loc, sz, rz) in enumerate((
        ((-23.5, -16.0, 1.4), 12.5, 0.4),  # 最左侧前景大树框景
        ((23.5, 2.5, 1.8),    12.0, 2.2),  # 右岸城墙旁大树
        ((6.5, 30.0, 1.0),     9.5, 1.3),  # 中后河岸古树
        ((-32.0, 16.0, 2.0),  11.5, 0.8),
        ((-25.0, 42.0, 4.2),  12.5, 1.9),
        ((-12.0, 50.0, 5.8),  12.0, 2.8),
        ((34.0, 28.0, 2.2),   10.5, 3.5),
    )):
        place_cc0(t_tree, f"RealTree_{idx}", loc, target_size=sz, rot_z=rz, col=col_nat)

    for idx, (tmpl, loc, sz, rz) in enumerate((
        (t_boulder, (-12.5, -10.5, 0.1), 2.4, 0.5),
        (t_boulder, (-15.0, -14.2, 0.3), 3.0, 1.8),
        (t_rocks,   (-10.5, -16.5, -0.1), 2.6, 2.4),
        (t_boulder, (10.5, -11.5, 0.1),  2.2, 3.1),
        (t_rocks,   (12.2, -15.5, 0.2),  2.8, 0.8),
        (t_boulder, (8.5, -18.5, -0.1),  2.0, 4.0),
    )):
        place_cc0(tmpl, f"RealRock_{idx}", loc, target_size=sz, rot_z=rz, col=col_nat)

    for idx in range(36):
        side = -1 if idx < 18 else 1
        gx = side * rng.uniform(8.8, 19.5)
        gy = rng.uniform(-22.5, -7.2)
        gz = 0.05 if abs(gx) < 11.4 else rng.uniform(0.3, 1.4)
        place_cc0(t_grass, f"RealGrass_{idx}", (gx, gy, gz), target_size=rng.uniform(1.1, 1.8), rot_z=rng.uniform(0, math.tau), col=col_nat)

    # 8. 1:1 概念图斜角三分电影机位（左阙稍远、右阙高大挺拔、右后连绵青石高崖与王城重檐明堂大殿尽收眼底！）
    cd = bpy.data.cameras.new("Cam_Z01_V6")
    cd.lens = 25.5
    cd.clip_start = 0.2
    cd.clip_end = 1500.0
    co = bpy.data.objects.new("Cam_Z01_V6", cd)
    co.location = Vector((5.8, -32.5, 8.2))
    co.rotation_euler = (Vector((2.2, 16.0, 10.6)) - co.location).to_track_quat('-Z', 'Y').to_euler()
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
    print(f"[DONE] Z01 v6 1:1 Structure + 17 2K PBR sets rendered: {jpg_path}")

if __name__ == "__main__":
    build_Z01_v6()
