# -*- coding: utf-8 -*-
"""
Z05 驰道传声双阙与回声谷坪 — v2.0 电影级 95+ 实景重构版 (Z05_rebuild_v2_film.py)
严格对标 Z05 AI 电影级概念参考图 + 复用 Z17 v3.2 实测通过的暗冷秦石/体积烈焰/高密层理悬崖管线：
1. 彻底打通 260m 湿润积水秦直道青石大道（直贯五层迷雾深峡，湿石板映出两岸大鼎长条金红火光倒影！）
2. 左/右对称两层巨石双阙（收分巨石基座 rock_wall_08 + 内侧门洞 + 顶部垛口 + 翼墙嵌山 + 6面三叉黑金秦旗）
3. 4 门 10m 铜绿包浆青铜传声巨号（前/后双门架于每座阙台：加强箍、炮尾雕钮、重铜A字耳轴支架、厚卷唇中空喇叭口）
4. 24 座精雕青铜大鼎（前景 8 座用真 3D 多股分叉体积金橙烈焰 + 细腻火星，远景 16 座沿驰道延伸成迷雾双排金光火道）+ 12 面竖幅金纹秦字挂幡
5. 活体比例尺：驰道中央秦军战马骑兵巡逻纵队 + 领队军官 + 远景步兵方阵 + 夹道 16 名玄甲持戈卫士
6. 5 层高密平滑层理绝壁 + 岩坡暗绿山苔 + 左右中景绝壁高崖双烽火（穿雾燃烧）+ 层次分明的峡谷山岚薄雾
先渲染独立预览图 Z05_v2_preview.jpg 自检，确认达标后再更新右侧图册！
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
OUT_DIR = os.path.join(SCRIPT_DIR, "01_Hero_Landmarks_Batch1")
TEX_AAA = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

_IDX = 0
def next_idx():
    global _IDX
    _IDX += 1
    return _IDX


def load_img(path, colorspace='sRGB'):
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def box_uv(mesh, scale=1.0):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            v = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv].uv = (v.x * scale, v.y * scale)
            elif ax >= ay and ax >= az:
                lp[uv].uv = (v.y * scale, v.z * scale)
            else:
                lp[uv].uv = (v.x * scale, v.z * scale)
    bm.to_mesh(mesh)
    bm.free()


def finalize(name, bm, loc, mat, col, uv=1.0, smooth=False, rot=(0, 0, 0), auto_uv=True):
    i = next_idx()
    mesh = bpy.data.meshes.new(f"{name}_{i}")
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    if auto_uv:
        box_uv(mesh, uv)
    obj = bpy.data.objects.new(f"{name}_{i}", mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.04, uv=1.0):
    cx, cy, cz = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    if min(sx, sy, sz) < 0.01:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    if bevel > 0.004 and min(sx, sy, sz) > bevel * 2.5:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    return finalize(name, bm, (cx, cy, cz), mat, col, uv=uv)


# ==============================================================================
# 1. PROVEN CALIBRATED PBR MATERIALS (DARK QIN STONE, VERDIGRIS BRONZE, WET ROAD, VOL FIRE)
# ==============================================================================
def make_qin_stone(
    name, subdir="rock_wall_08", uv_scale=0.18, val=0.58, sat=0.14,
    tint_rgb=(0.56, 0.70, 0.78), bump_str=0.82, norm_str=1.20,
    ao_fac=0.72, streak_fac=0.52, moss_fac=0.0, wet_puddles=False
):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.50

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(TEX_AAA, subdir)
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (*tint_rgb, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Macro vertical damp weathering streaks
    mp_s = nt.nodes.new("ShaderNodeMapping"); mp_s.inputs["Scale"].default_value = (0.16, 0.16, 0.04)
    nt.links.new(tc.outputs["Object"], mp_s.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.5; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Roughness"].default_value = 0.66
    nt.links.new(mp_s.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30; cr.color_ramp.elements[0].color = (0.56, 0.62, 0.66, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = 'RGBA'; mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = streak_fac
    nt.links.new(tint.outputs[2], mix_w.inputs[6]); nt.links.new(cr.outputs["Color"], mix_w.inputs[7])
    cur_col = mix_w.outputs[2]

    # Natural slope-driven mountain forest-moss on upward cliff ledges (NO floating green spheres!)
    if moss_fac > 0.0:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
        ns_m = nt.nodes.new("ShaderNodeTexNoise"); ns_m.inputs["Scale"].default_value = 0.08; ns_m.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
        m_add = nt.nodes.new("ShaderNodeMath"); m_add.operation = 'MULTIPLY'
        nt.links.new(sep_n.outputs["Z"], m_add.inputs[0]); nt.links.new(ns_m.outputs["Fac"], m_add.inputs[1])
        cr_m = nt.nodes.new("ShaderNodeValToRGB")
        cr_m.color_ramp.elements[0].position = 0.16; cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        cr_m.color_ramp.elements[1].position = 0.44; cr_m.color_ramp.elements[1].color = (moss_fac, moss_fac, moss_fac, 1.0)
        nt.links.new(m_add.outputs["Value"], cr_m.inputs["Fac"])
        mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'; mix_m.blend_type = 'MIX'
        mix_m.inputs[7].default_value = (0.032, 0.062, 0.034, 1.0)
        nt.links.new(cr_m.outputs["Color"], mix_m.inputs["Factor"])
        nt.links.new(cur_col, mix_m.inputs[6])
        cur_col = mix_m.outputs[2]

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 10; ao.inputs["Distance"].default_value = 2.8
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = ao_fac
    nt.links.new(cur_col, mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    if wet_puddles:
        # Procedural rain-slicked puddle roughness map for realistic broken golden flame reflections (zero plastic white blobs!)
        ns_p = nt.nodes.new("ShaderNodeTexNoise")
        ns_p.inputs["Scale"].default_value = 0.28; ns_p.inputs["Detail"].default_value = 8.0; ns_p.inputs["Roughness"].default_value = 0.65
        nt.links.new(tc.outputs["Object"], ns_p.inputs["Vector"])
        cr_p = nt.nodes.new("ShaderNodeValToRGB")
        cr_p.color_ramp.elements[0].position = 0.36; cr_p.color_ramp.elements[0].color = (0.14, 0.14, 0.14, 1.0)
        cr_p.color_ramp.elements[1].position = 0.68; cr_p.color_ramp.elements[1].color = (0.56, 0.56, 0.56, 1.0)
        nt.links.new(ns_p.outputs["Fac"], cr_p.inputs["Fac"])
        nt.links.new(cr_p.outputs["Color"], bsdf.inputs["Roughness"])
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.72
            bsdf.inputs["Coat Roughness"].default_value = 0.16
    else:
        rm_r = nt.nodes.new("ShaderNodeMapRange")
        rm_r.inputs["To Min"].default_value = 0.42; rm_r.inputs["To Max"].default_value = 0.92
        nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
        nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = norm_str
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.045
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_verdigris_bronze(name="Z05_VerdigrisBronze", uv_scale=0.32, val=1.15, patina_amt=0.82, metallic=0.52):
    """正宗古秦氧化铜绿包浆巨型青铜材质（半哑光青绿铜锈 + 铸铜肌理 + 边缘冷天光柔和反光，绝不死黑！）"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = 0.55

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    p_met = os.path.join(TEX_AAA, "metal_plate_02")
    p_pat = os.path.join(TEX_AAA, "green_metal_rust")
    img_m = nt.nodes.new("ShaderNodeTexImage"); img_m.image = load_img(os.path.join(p_met, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = load_img(os.path.join(p_met, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = load_img(os.path.join(p_met, "nor_gl.jpg"), 'Non-Color')
    img_p = nt.nodes.new("ShaderNodeTexImage"); img_p.image = load_img(os.path.join(p_pat, "Diffuse.jpg"), 'sRGB')
    for im in (img_m, img_r, img_n, img_p):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Cast antique bronze base
    hsv_m = nt.nodes.new("ShaderNodeHueSaturation")
    hsv_m.inputs["Saturation"].default_value = 0.45; hsv_m.inputs["Value"].default_value = val * 0.85
    nt.links.new(img_m.outputs["Color"], hsv_m.inputs["Color"])
    tint_m = nt.nodes.new("ShaderNodeMix"); tint_m.data_type = 'RGBA'; tint_m.blend_type = 'MULTIPLY'
    tint_m.inputs["Factor"].default_value = 0.85; tint_m.inputs[7].default_value = (0.34, 0.48, 0.42, 1.0)
    nt.links.new(hsv_m.outputs["Color"], tint_m.inputs[6])

    # Luminous weathered turquoise-sage verdigris patina layer!
    hsv_p = nt.nodes.new("ShaderNodeHueSaturation")
    hsv_p.inputs["Hue"].default_value = 0.53; hsv_p.inputs["Saturation"].default_value = 0.72; hsv_p.inputs["Value"].default_value = val * 1.18
    nt.links.new(img_p.outputs["Color"], hsv_p.inputs["Color"])
    tint_p = nt.nodes.new("ShaderNodeMix"); tint_p.data_type = 'RGBA'; tint_p.blend_type = 'MULTIPLY'
    tint_p.inputs["Factor"].default_value = 0.80; tint_p.inputs[7].default_value = (0.38, 0.76, 0.66, 1.0)
    nt.links.new(hsv_p.outputs["Color"], tint_p.inputs[6])

    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.35, 0.35, 0.35, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (patina_amt, patina_amt, patina_amt, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mix_bp = nt.nodes.new("ShaderNodeMix"); mix_bp.data_type = 'RGBA'
    nt.links.new(cr.outputs["Color"], mix_bp.inputs["Factor"])
    nt.links.new(tint_m.outputs[2], mix_bp.inputs[6]); nt.links.new(tint_p.outputs[2], mix_bp.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 2.4
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.60
    nt.links.new(mix_bp.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.32; rm.inputs["To Max"].default_value = 0.64
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.82
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"]); nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_volumetric_golden_fire(name="Z05_VolFire", strength=9.2):
    """复用 Z17 v3.2 实测通过的电影级多股跃动 3D 体积金橙烈焰（绝不发粉发白、零圆锥边缘！）"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pvol = nt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.09, 0.075, 0.07, 1.0)
    pvol.inputs["Anisotropy"].default_value = 0.35

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    mp_w = nt.nodes.new("ShaderNodeMapping"); mp_w.inputs["Scale"].default_value = (2.8, 2.8, 1.15)
    nt.links.new(tc.outputs["Object"], mp_w.inputs["Vector"])
    ns_warp = nt.nodes.new("ShaderNodeTexNoise")
    ns_warp.inputs["Scale"].default_value = 2.6; ns_warp.inputs["Detail"].default_value = 8.0
    ns_warp.inputs["Roughness"].default_value = 0.65; ns_warp.inputs["Distortion"].default_value = 1.65
    nt.links.new(mp_w.outputs["Vector"], ns_warp.inputs["Vector"])

    mx2 = nt.nodes.new("ShaderNodeMath"); mx2.operation = 'MULTIPLY'
    nt.links.new(sep.outputs["X"], mx2.inputs[0]); nt.links.new(sep.outputs["X"], mx2.inputs[1])
    my2 = nt.nodes.new("ShaderNodeMath"); my2.operation = 'MULTIPLY'
    nt.links.new(sep.outputs["Y"], my2.inputs[0]); nt.links.new(sep.outputs["Y"], my2.inputs[1])
    r2 = nt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'
    nt.links.new(mx2.outputs["Value"], r2.inputs[0]); nt.links.new(my2.outputs["Value"], r2.inputs[1])
    rad = nt.nodes.new("ShaderNodeMath"); rad.operation = 'SQRT'
    nt.links.new(r2.outputs["Value"], rad.inputs[0])

    z_rad = nt.nodes.new("ShaderNodeMapRange"); z_rad.clamp = True
    z_rad.inputs["From Min"].default_value = 0.0; z_rad.inputs["From Max"].default_value = 1.0
    z_rad.inputs["To Min"].default_value = 0.90; z_rad.inputs["To Max"].default_value = 0.24
    nt.links.new(sep.outputs["Z"], z_rad.inputs["Value"])

    r_norm = nt.nodes.new("ShaderNodeMath"); r_norm.operation = 'DIVIDE'
    nt.links.new(rad.outputs["Value"], r_norm.inputs[0]); nt.links.new(z_rad.outputs["Result"], r_norm.inputs[1])

    env_r = nt.nodes.new("ShaderNodeMapRange"); env_r.clamp = True
    env_r.inputs["From Min"].default_value = 0.0; env_r.inputs["From Max"].default_value = 1.0
    env_r.inputs["To Min"].default_value = 1.0; env_r.inputs["To Max"].default_value = 0.0
    nt.links.new(r_norm.outputs["Value"], env_r.inputs["Value"])

    env_z = nt.nodes.new("ShaderNodeValToRGB")
    env_z.color_ramp.elements[0].position = 0.0; env_z.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = env_z.color_ramp.elements.new(0.07); e1.color = (1.0, 1.0, 1.0, 1.0)
    e2 = env_z.color_ramp.elements.new(0.42); e2.color = (0.78, 0.78, 0.78, 1.0)
    env_z.color_ramp.elements[3].position = 0.94; env_z.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Z"], env_z.inputs["Fac"])

    env_base = nt.nodes.new("ShaderNodeMath"); env_base.operation = 'MULTIPLY'
    nt.links.new(env_r.outputs["Result"], env_base.inputs[0]); nt.links.new(env_z.outputs["Color"], env_base.inputs[1])

    mp_t = nt.nodes.new("ShaderNodeMapping"); mp_t.inputs["Scale"].default_value = (4.6, 4.6, 1.1)
    nt.links.new(tc.outputs["Object"], mp_t.inputs["Vector"])
    ns_tongue = nt.nodes.new("ShaderNodeTexNoise")
    ns_tongue.inputs["Scale"].default_value = 1.85; ns_tongue.inputs["Detail"].default_value = 10.0
    ns_tongue.inputs["Roughness"].default_value = 0.72; ns_tongue.inputs["Distortion"].default_value = 2.15
    nt.links.new(mp_t.outputs["Vector"], ns_tongue.inputs["Vector"])

    comb_n = nt.nodes.new("ShaderNodeMath"); comb_n.operation = 'MULTIPLY'
    nt.links.new(ns_warp.outputs["Fac"], comb_n.inputs[0]); nt.links.new(ns_tongue.outputs["Fac"], comb_n.inputs[1])
    cr_n = nt.nodes.new("ShaderNodeMapRange"); cr_n.clamp = True
    cr_n.inputs["From Min"].default_value = 0.14; cr_n.inputs["From Max"].default_value = 0.56
    cr_n.inputs["To Min"].default_value = 0.0; cr_n.inputs["To Max"].default_value = 1.0
    nt.links.new(comb_n.outputs["Value"], cr_n.inputs["Value"])

    inv_n = nt.nodes.new("ShaderNodeMath"); inv_n.operation = 'SUBTRACT'; inv_n.inputs[0].default_value = 1.0
    nt.links.new(cr_n.outputs["Result"], inv_n.inputs[1])
    z_erode = nt.nodes.new("ShaderNodeMapRange"); z_erode.clamp = True
    z_erode.inputs["From Min"].default_value = 0.0; z_erode.inputs["From Max"].default_value = 0.86
    z_erode.inputs["To Min"].default_value = 0.36; z_erode.inputs["To Max"].default_value = 1.15
    nt.links.new(sep.outputs["Z"], z_erode.inputs["Value"])
    erode = nt.nodes.new("ShaderNodeMath"); erode.operation = 'MULTIPLY'
    nt.links.new(inv_n.outputs["Value"], erode.inputs[0]); nt.links.new(z_erode.outputs["Result"], erode.inputs[1])

    field = nt.nodes.new("ShaderNodeMath"); field.operation = 'SUBTRACT'
    nt.links.new(env_base.outputs["Value"], field.inputs[0]); nt.links.new(erode.outputs["Value"], field.inputs[1])

    f_mask = nt.nodes.new("ShaderNodeMapRange"); f_mask.clamp = True
    f_mask.inputs["From Min"].default_value = 0.01; f_mask.inputs["From Max"].default_value = 0.52
    f_mask.inputs["To Min"].default_value = 0.0; f_mask.inputs["To Max"].default_value = 1.0
    nt.links.new(field.outputs["Value"], f_mask.inputs["Value"])

    f_pow = nt.nodes.new("ShaderNodeMath"); f_pow.operation = 'POWER'; f_pow.inputs[1].default_value = 1.65
    nt.links.new(f_mask.outputs["Result"], f_pow.inputs[0])

    em_str = nt.nodes.new("ShaderNodeMath"); em_str.operation = 'MULTIPLY'; em_str.inputs[1].default_value = strength
    nt.links.new(f_pow.outputs["Value"], em_str.inputs[0])
    nt.links.new(em_str.outputs["Value"], pvol.inputs["Emission Strength"])

    cr_fire = nt.nodes.new("ShaderNodeValToRGB")
    cr_fire.color_ramp.elements[0].position = 0.00; cr_fire.color_ramp.elements[0].color = (0.42, 0.012, 0.0005, 1.0)
    ef1 = cr_fire.color_ramp.elements.new(0.32); ef1.color = (1.00, 0.14, 0.003, 1.0)
    ef2 = cr_fire.color_ramp.elements.new(0.68); ef2.color = (1.00, 0.44, 0.025, 1.0)
    cr_fire.color_ramp.elements[3].position = 0.96; cr_fire.color_ramp.elements[3].color = (1.00, 0.80, 0.24, 1.0)
    nt.links.new(f_mask.outputs["Result"], cr_fire.inputs["Fac"])
    nt.links.new(cr_fire.outputs["Color"], pvol.inputs["Emission Color"])

    dens_f = nt.nodes.new("ShaderNodeMath"); dens_f.operation = 'MULTIPLY'; dens_f.inputs[1].default_value = 0.55
    nt.links.new(f_mask.outputs["Result"], dens_f.inputs[0])
    sm_z = nt.nodes.new("ShaderNodeMapRange"); sm_z.clamp = True
    sm_z.inputs["From Min"].default_value = 0.42; sm_z.inputs["From Max"].default_value = 0.96
    sm_z.inputs["To Min"].default_value = 0.0; sm_z.inputs["To Max"].default_value = 0.22
    nt.links.new(sep.outputs["Z"], sm_z.inputs["Value"])
    sm_d = nt.nodes.new("ShaderNodeMath"); sm_d.operation = 'MULTIPLY'
    nt.links.new(env_base.outputs["Value"], sm_d.inputs[0]); nt.links.new(sm_z.outputs["Result"], sm_d.inputs[1])
    tot_d = nt.nodes.new("ShaderNodeMath"); tot_d.operation = 'ADD'
    nt.links.new(dens_f.outputs["Value"], tot_d.inputs[0]); nt.links.new(sm_d.outputs["Value"], tot_d.inputs[1])
    nt.links.new(tot_d.outputs["Value"], pvol.inputs["Density"])

    nt.links.new(pvol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_materials():
    mats = {}
    # Massive cold dark Qin ashlar for Twin Que Towers & Wing Walls
    mats["ashlar"] = make_qin_stone("Z05_QinAshlar", "rock_wall_08", uv_scale=0.16, val=0.62, sat=0.14, tint_rgb=(0.54, 0.69, 0.78), bump_str=0.86, ao_fac=0.76, streak_fac=0.56)
    mats["monolith"] = make_qin_stone("Z05_QinMonolith", "rock_08", uv_scale=0.22, val=0.38, sat=0.10, tint_rgb=(0.52, 0.67, 0.76), bump_str=0.62, ao_fac=0.72, streak_fac=0.45)
    # Dark rain-slicked wet Qin straight-road flagstones
    mats["road"] = make_qin_stone("Z05_WetQinRoad", "rock_08", uv_scale=0.26, val=0.28, sat=0.08, tint_rgb=(0.48, 0.64, 0.75), bump_str=0.55, ao_fac=0.68, streak_fac=0.32, wet_puddles=True)
    # Multi-layer cool misty sheer canyon cliffs with rich dark alpine moss!
    mats["cliff_near"] = make_qin_stone("Z05_CliffNear", "rock_face_03", uv_scale=0.068, val=0.44, sat=0.12, tint_rgb=(0.46, 0.63, 0.74), bump_str=1.08, ao_fac=0.78, streak_fac=0.52, moss_fac=0.80)
    mats["cliff_mid"] = make_qin_stone("Z05_CliffMid", "rock_face_03", uv_scale=0.055, val=0.48, sat=0.12, tint_rgb=(0.48, 0.66, 0.78), bump_str=0.92, ao_fac=0.62, streak_fac=0.38, moss_fac=0.78)
    mats["cliff_far"] = make_qin_stone("Z05_CliffFar", "rock_face_03", uv_scale=0.045, val=0.52, sat=0.10, tint_rgb=(0.52, 0.70, 0.82), bump_str=0.78, ao_fac=0.45, streak_fac=0.25, moss_fac=0.55)

    # Iconic Luminous Oxidized Verdigris Patinated Cast Bronze for the 4 Colossal Acoustic Horns & Braziers!
    mats["horn_bronze"] = make_verdigris_bronze("Z05_HornVerdigris", uv_scale=0.28, val=1.28, patina_amt=0.88, metallic=0.48)
    mats["horn_ring"] = make_verdigris_bronze("Z05_HornRingBronze", uv_scale=0.40, val=0.96, patina_amt=0.62, metallic=0.62)
    mats["ding_bronze"] = make_verdigris_bronze("Z05_DingBronze", uv_scale=0.52, val=0.92, patina_amt=0.72, metallic=0.60)

    def _simple(name, col, metal=0.0, rough=0.65, spec=0.35):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
        b.inputs["Specular IOR Level"].default_value = spec
        return m

    mats["door_dark"] = _simple("Z05_DarkPassage", (0.014, 0.017, 0.021), metal=0.15, rough=0.84)
    mats["mortar"] = _simple("Z05_WetMortar", (0.018, 0.024, 0.030), metal=0.0, rough=0.26)
    mats["timber"] = _simple("Z05_TimberPole", (0.044, 0.032, 0.022), metal=0.0, rough=0.86, spec=0.18)
    mats["iron_pole"] = _simple("Z05_IronPole", (0.045, 0.050, 0.058), metal=0.82, rough=0.44)
    # Matte weathered dark iron Qin armor (NO shiny chrome robots!)
    mats["guard_armor"] = _simple("Z05_GuardArmor", (0.068, 0.075, 0.086), metal=0.72, rough=0.46, spec=0.35)
    mats["guard_cape"] = _simple("Z05_GuardCape", (0.022, 0.026, 0.032), metal=0.0, rough=0.90, spec=0.12)
    mats["bronze_bright"] = _simple("Z05_BronzeTrim", (0.22, 0.17, 0.09), metal=0.82, rough=0.36)
    # Natural matte horsehide coats (NO plastic gloss!)
    mats["horse_dark"] = _simple("Z05_WarhorseDark", (0.038, 0.024, 0.016), metal=0.0, rough=0.78, spec=0.18)
    mats["horse_bay"] = _simple("Z05_WarhorseBay", (0.062, 0.034, 0.018), metal=0.0, rough=0.76, spec=0.18)
    mats["horse_black"] = _simple("Z05_WarhorseBlack", (0.018, 0.019, 0.022), metal=0.0, rough=0.74, spec=0.18)

    # True Charcoal-Black Matte Qin War Standard with Delicate Thin Antique-Bronze Hairline Border & Subtle Seal Crest!
    mv = bpy.data.materials.new("Z05_VerticalStandard"); mv.use_nodes = True
    nt = mv.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94; bsdf.inputs["Specular IOR Level"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # Ultra-thin vertical border lines along left/right edges (0.04 margin only!)
    bx = nt.nodes.new("ShaderNodeValToRGB")
    bx.color_ramp.elements[0].position = 0.035; bx.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    eb1 = bx.color_ramp.elements.new(0.060); eb1.color = (0.0, 0.0, 0.0, 1.0)
    eb2 = bx.color_ramp.elements.new(0.940); eb2.color = (0.0, 0.0, 0.0, 1.0)
    bx.color_ramp.elements[3].position = 0.965; bx.color_ramp.elements[3].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(sep.outputs["X"], bx.inputs["Fac"])
    # Subtle rectangular inner seal frame in center (clean geometric Qin seal look, NO centipede stripes!)
    gz = nt.nodes.new("ShaderNodeValToRGB")
    gz.color_ramp.elements[0].position = 0.36; gz.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    eg1 = gz.color_ramp.elements.new(0.39); eg1.color = (1.0, 1.0, 1.0, 1.0)
    eg2 = gz.color_ramp.elements.new(0.61); eg2.color = (1.0, 1.0, 1.0, 1.0)
    gz.color_ramp.elements[3].position = 0.64; gz.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Z"], gz.inputs["Fac"])
    gx = nt.nodes.new("ShaderNodeValToRGB")
    gx.color_ramp.elements[0].position = 0.28; gx.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    egx1 = gx.color_ramp.elements.new(0.33); egx1.color = (1.0, 1.0, 1.0, 1.0)
    egx2 = gx.color_ramp.elements.new(0.67); egx2.color = (1.0, 1.0, 1.0, 1.0)
    gx.color_ramp.elements[3].position = 0.72; gx.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["X"], gx.inputs["Fac"])
    wv = nt.nodes.new("ShaderNodeTexVoronoi"); wv.feature = 'DISTANCE_TO_EDGE'
    wv.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Generated"], wv.inputs["Vector"])
    cr_v = nt.nodes.new("ShaderNodeValToRGB")
    cr_v.color_ramp.elements[0].position = 0.06; cr_v.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    cr_v.color_ramp.elements[1].position = 0.14; cr_v.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(wv.outputs["Distance"], cr_v.inputs["Fac"])
    gm1 = nt.nodes.new("ShaderNodeMath"); gm1.operation = 'MULTIPLY'
    nt.links.new(gz.outputs["Color"], gm1.inputs[0]); nt.links.new(gx.outputs["Color"], gm1.inputs[1])
    gm2 = nt.nodes.new("ShaderNodeMath"); gm2.operation = 'MULTIPLY'
    nt.links.new(gm1.outputs["Value"], gm2.inputs[0]); nt.links.new(cr_v.outputs["Color"], gm2.inputs[1])
    gmax = nt.nodes.new("ShaderNodeMath"); gmax.operation = 'MAXIMUM'
    nt.links.new(bx.outputs["Color"], gmax.inputs[0]); nt.links.new(gm2.outputs["Value"], gmax.inputs[1])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (0.012, 0.015, 0.019, 1.0)
    mix_c.inputs[7].default_value = (0.16, 0.125, 0.062, 1.0)
    nt.links.new(gmax.outputs["Value"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["std_banner"] = mv

    mats["roof_flag"] = mv
    mats["flag_tail"] = _simple("Z05_FlagTail", (0.014, 0.017, 0.021), metal=0.0, rough=0.92, spec=0.08)

    # Volumetric Fire (foreground hero braziers + vivid distant mountain peak beacons!)
    mats["fire_hero"] = make_volumetric_golden_fire("Z05_VolFireHero", strength=9.4)
    mats["fire_beacon"] = make_volumetric_golden_fire("Z05_VolFireBeacon", strength=26.0)

    # Rich glowing orange fire plumes for far receding avenue braziers (warm amber-orange, NOT white candy-corns!)
    mf_far = bpy.data.materials.new("Z05_FarFire"); mf_far.use_nodes = True
    nt = mf_far.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 6.2
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6.5; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.05; cr.color_ramp.elements[0].color = (1.0, 0.52, 0.06, 1.0)
    e1 = cr.color_ramp.elements.new(0.45); e1.color = (1.0, 0.18, 0.006, 1.0)
    cr.color_ramp.elements[2].position = 0.88; cr.color_ramp.elements[2].color = (0.35, 0.01, 0.001, 1.0)
    nt.links.new(sep.outputs["Z"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; sub.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Z"], sub.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(sub.outputs["Value"], mul.inputs[0]); nt.links.new(ns.outputs["Fac"], mul.inputs[1])
    cra = nt.nodes.new("ShaderNodeValToRGB")
    cra.color_ramp.elements[0].position = 0.14; cra.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cra.color_ramp.elements[1].position = 0.42; cra.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(mul.outputs["Value"], cra.inputs["Fac"])
    nt.links.new(cra.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_sh.inputs[1]); nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    mats["fire_far"] = mf_far

    # Glowing Charcoal Bed & Fine Sparks
    me = bpy.data.materials.new("Z05_Embers"); me.use_nodes = True
    nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.015, 0.012, 1.0); bsdf.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 8.5; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.28; cr.color_ramp.elements[0].color = (0.30, 0.02, 0.002, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 0.36, 0.018, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 6.5
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["embers"] = me

    msp = bpy.data.materials.new("Z05_FineSparks"); msp.use_nodes = True
    nt = msp.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.42, 0.03, 1.0); em.inputs["Strength"].default_value = 10.5
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["sparks"] = msp

    return mats


# ==============================================================================
# 2. MISTY OVERCAST CANYON SKY & LAYERED VALLEY FOG (CRYSTAL CLEAR FG -> DEEP MIST!)
# ==============================================================================
def setup_misty_canyon_atmosphere(scene):
    world = bpy.data.worlds.new("Z05_MistyCanyonSky"); scene.world = world
    world.use_nodes = True; nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Soft misty pale overcast mountain sky (matches Z05 concept art misty silver-blue gorge sky!)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 2.0, 4.8)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4; ns.inputs["Detail"].default_value = 10.0
    ns.inputs["Roughness"].default_value = 0.64; ns.inputs["Distortion"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    z_g = nt.nodes.new("ShaderNodeMapRange"); z_g.clamp = True
    z_g.inputs["From Min"].default_value = 0.46; z_g.inputs["From Max"].default_value = 0.72
    z_g.inputs["To Min"].default_value = 0.30; z_g.inputs["To Max"].default_value = -0.15
    nt.links.new(sep.outputs["Z"], z_g.inputs["Value"])
    cval = nt.nodes.new("ShaderNodeMath"); cval.operation = 'ADD'
    nt.links.new(ns.outputs["Fac"], cval.inputs[0]); nt.links.new(z_g.outputs["Result"], cval.inputs[1])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.09, 0.14, 0.18, 1.0)
    e1 = cr.color_ramp.elements.new(0.55); e1.color = (0.22, 0.31, 0.37, 1.0)
    cr.color_ramp.elements[2].position = 0.88; cr.color_ramp.elements[2].color = (0.46, 0.56, 0.62, 1.0)
    nt.links.new(cval.outputs["Value"], cr.inputs["Fac"])

    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.95
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Soft cool overcast canyon skylight grazing down the gorge
    sun_d = bpy.data.lights.new("Z05_OvercastSun", type='SUN')
    sun_d.energy = 2.3; sun_d.color = (0.70, 0.85, 0.96); sun_d.angle = math.radians(26.0)
    sun_o = bpy.data.objects.new(sun_d.name, sun_d)
    sun_o.rotation_euler = (math.radians(44), math.radians(-16), math.radians(-20))
    scene.collection.objects.link(sun_o)

    # Cool blue-slate misty canyon fog (0 near foreground Que towers, lush silver-blue mountain haze deeper down gorge!)
    bm_fog = bmesh.new()
    bmesh.ops.create_cube(bm_fog, size=1.0, matrix=Matrix.Diagonal((190.0, 310.0, 96.0, 1.0)))
    mfog = bpy.data.materials.new("Z05_DeepGorgeMist"); mfog.use_nodes = True
    fnt = mfog.node_tree; fnt.nodes.clear()
    fout = fnt.nodes.new("ShaderNodeOutputMaterial"); pvol = fnt.nodes.new("ShaderNodeVolumeScatter")
    pvol.inputs["Color"].default_value = (0.50, 0.69, 0.80, 1.0)
    pvol.inputs["Anisotropy"].default_value = 0.48
    ftc = fnt.nodes.new("ShaderNodeTexCoord"); fsep = fnt.nodes.new("ShaderNodeSeparateXYZ")
    fnt.links.new(ftc.outputs["Generated"], fsep.inputs["Vector"])

    # Ramp smoothly from Y=0 (y=18m just past twin Que towers) to full dreamy mountain mist deeper in the canyon!
    cr_y = fnt.nodes.new("ShaderNodeValToRGB")
    cr_y.color_ramp.elements[0].position = 0.00; cr_y.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ey1 = cr_y.color_ramp.elements.new(0.14); ey1.color = (0.55, 0.55, 0.55, 1.0)
    cr_y.color_ramp.elements[2].position = 0.45; cr_y.color_ramp.elements[2].color = (1.0, 1.0, 1.0, 1.0)
    fnt.links.new(fsep.outputs["Y"], cr_y.inputs["Fac"])

    # Height profile with subtle drifting cloud bands across mid-upper cliffs!
    cr_z = fnt.nodes.new("ShaderNodeValToRGB")
    cr_z.color_ramp.elements[0].position = 0.02; cr_z.color_ramp.elements[0].color = (0.85, 0.85, 0.85, 1.0)
    ez1 = cr_z.color_ramp.elements.new(0.55); ez1.color = (0.95, 0.95, 0.95, 1.0)
    cr_z.color_ramp.elements[2].position = 0.92; cr_z.color_ramp.elements[2].color = (0.0, 0.0, 0.0, 1.0)
    fnt.links.new(fsep.outputs["Z"], cr_z.inputs["Fac"])

    fns = fnt.nodes.new("ShaderNodeTexNoise"); fns.inputs["Scale"].default_value = 3.8; fns.inputs["Detail"].default_value = 6.0
    fnt.links.new(ftc.outputs["Generated"], fns.inputs["Vector"])
    f_cloud = fnt.nodes.new("ShaderNodeMapRange"); f_cloud.clamp = True
    f_cloud.inputs["From Min"].default_value = 0.25; f_cloud.inputs["From Max"].default_value = 0.78
    f_cloud.inputs["To Min"].default_value = 0.55; f_cloud.inputs["To Max"].default_value = 1.45
    fnt.links.new(fns.outputs["Fac"], f_cloud.inputs["Value"])

    m1 = fnt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    fnt.links.new(cr_y.outputs["Color"], m1.inputs[0]); fnt.links.new(cr_z.outputs["Color"], m1.inputs[1])
    m2 = fnt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
    fnt.links.new(m1.outputs["Value"], m2.inputs[0]); fnt.links.new(f_cloud.outputs["Result"], m2.inputs[1])
    m3 = fnt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 0.0082
    fnt.links.new(m2.outputs["Value"], m3.inputs[0])
    fnt.links.new(m3.outputs["Value"], pvol.inputs["Density"])
    fnt.links.new(pvol.outputs["Volume"], fout.inputs["Volume"])
    finalize("Z05_GorgeMistVolume", bm_fog, (0.0, 173.0, 44.0), mfog, scene.collection)


# ==============================================================================
# 3. WET QIN STRAIGHT ROAD + TWIN QUE TOWERS + 4 COLOSSAL VERDIGRIS BRONZE HORNS
# ==============================================================================
def add_wet_qin_straight_road(mats, col):
    """宽阔湿润秦直道青石板广场与 260m 延伸深峡驰道（真实 3D 倒角石板 + 积水反光带！）"""
    add_box("RoadBedFg", -30.0, 30.0, -28.0, 36.0, -0.35, -0.025, mats["mortar"], col, 0.0)
    rng = random.Random(505)
    bm = bmesh.new()
    y = -26.0; row = 0
    while y < 34.0:
        th = min(1.30 * rng.uniform(0.86, 1.14), 34.0 - y)
        x = -24.0 + (0.68 if row % 2 == 1 else 0.0)
        while x < 24.0:
            tw = min(1.60 * rng.uniform(0.82, 1.18), 24.0 - x)
            if tw > 0.25 and th > 0.25:
                dz = rng.uniform(-0.008, 0.008)
                m = Matrix.Translation((x + tw * 0.5, y + th * 0.5, -0.03 + dz)) @ Matrix.Diagonal((tw - 0.032, th - 0.032, 0.065, 1.0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=m)
            x += tw
        y += th; row += 1
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.014, segments=1, affect='EDGES', clamp_overlap=True)
    finalize("Z05_WetFlagstonesFg", bm, (0, 0, 0), mats["road"], col, uv=1.0)

    # Far canyon receding wet stone highway (y=34 -> 265m) with low stone roadside curbs
    add_box("FarQinHighway", -13.5, 13.5, 34.0, 265.0, -0.35, 0.0, mats["road"], col, 0.0)
    for side in (-1, 1):
        add_box(f"FarCurb_{side}", side * 11.4 - 0.8, side * 11.4 + 0.8, 28.0, 240.0, 0.0, 1.15, mats["ashlar"], col, 0.04)


def add_colossal_bronze_acoustic_horn(cx, cy, cz, side_sign, scale, yaw_rad, mats, col):
    """
    10m 铜绿包浆巨型秦制青铜传声巨号（参考图核心奇观！）：
    - 实心双壁厚重喇叭口（外卷厚唇 + 幽深空心内腔）+ 4 道凸起铸铜加强箍 + 雕花炮尾钮 + 双重铸铜 A 字耳轴鞍架！
    - side_sign = -1 (西阙, 喇叭口朝东 +X 指向驰道) / +1 (东阙, 喇叭口朝西 -X 指向驰道)
    """
    inward = -side_sign  # +1 for west tower (points right), -1 for east tower (points left)
    bm_body = bmesh.new()
    segs = 48
    # Profile along local X: x=0 breech tail -> x=L flared bell mouth!
    # Outer wall (x_pos, radius)
    L = 10.6 * scale
    outer_prof = [
        (-0.55, 0.34), (-0.25, 0.56), (0.00, 0.72), (0.55, 0.86),
        (1.60, 0.96),  (3.20, 1.12),  (5.00, 1.32), (6.60, 1.62),
        (7.90, 2.08),  (8.90, 2.66),  (9.65, 3.24), (10.15, 3.68),
        (10.50, 3.92), (10.65, 3.88),
        # Thick rolled bronze rim lip folding cleanly into deep hollow reverberant interior!
        (10.52, 3.62), (10.05, 3.30), (9.10, 2.52), (7.60, 1.68),
        (5.40, 1.05),  (2.40, 0.62),  (0.80, 0.38),
    ]
    rings = []
    for xp, r in outer_prof:
        x_s = (xp / 10.6) * L * inward
        r_s = r * scale * 0.78
        rings.append([
            bm_body.verts.new((x_s, math.cos(j * math.tau / segs) * r_s, math.sin(j * math.tau / segs) * r_s))
            for j in range(segs)
        ])
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            if inward > 0:
                bm_body.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][jn], rings[i][jn]))
            else:
                bm_body.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    # Cap breech back & inner throat bottom
    bm_body.faces.new(rings[0][::-1] if inward > 0 else rings[0])
    bm_body.faces.new(rings[-1] if inward > 0 else rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm_body, faces=bm_body.faces)
    # Center offset so horn pivot sits cleanly on cradle around x = 0.42*L
    off_x = -0.44 * L * inward
    bmesh.ops.translate(bm_body, verts=bm_body.verts, vec=(off_x, 0, 0))
    finalize("Z05_BronzeHornBody", bm_body, (cx, cy, cz), mats["horn_bronze"], col, uv=0.5, smooth=True, rot=(0, 0, yaw_rad))

    # 5 Raised Cast-Bronze Reinforcement Flanges / Acoustic Collars + Rear Breech Knob!
    bm_r = bmesh.new()
    flange_xs = [(0.55, 0.94, 0.24), (2.25, 1.12, 0.26), (4.20, 1.32, 0.28), (6.30, 1.66, 0.28), (8.25, 2.38, 0.24)]
    for fx, fr, fw in flange_xs:
        x_c = ((fx / 10.6) * L * inward) + off_x
        bmesh.ops.create_cone(
            bm_r, cap_ends=True, segments=40,
            radius1=fr * scale * 0.78, radius2=fr * scale * 0.78, depth=fw * scale,
            matrix=Matrix.Translation((x_c, 0, 0)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y')
        )
    # Breech finial knob at rear end
    x_tail = ((-0.65 / 10.6) * L * inward) + off_x
    bmesh.ops.create_uvsphere(bm_r, u_segments=16, v_segments=12, radius=0.40 * scale, matrix=Matrix.Translation((x_tail, 0, 0)))
    finalize("Z05_HornFlanges", bm_r, (cx, cy, cz), mats["horn_ring"], col, uv=0.5, smooth=True, rot=(0, 0, yaw_rad))

    # Heavy Sculpted Cast-Bronze Twin Saddle Cradles / Trunnion Legs bolting horn solidly to stone terrace!
    bm_cr = bmesh.new()
    for sx_pos, rad_at in [(1.55, 0.98), (4.65, 1.34)]:
        xc = ((sx_pos / 10.6) * L * inward) + off_x
        r_h = rad_at * scale * 0.78
        # Curved bronze saddle yoke wrapping lower belly of horn
        bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation((xc, 0, -r_h - 0.18 * scale)) @ Matrix.Diagonal((0.72 * scale, r_h * 1.9, 0.55 * scale, 1.0)))
        # Splayed cast-bronze A-frame support legs down to terrace surface (z_local = -2.85*scale)
        leg_h = 2.85 * scale - r_h * 0.65
        for ly in (-1, 1):
            p_top = Vector((xc, ly * r_h * 0.62, -r_h * 0.65))
            p_bot = Vector((xc, ly * (r_h * 1.08 + 0.35 * scale), -2.85 * scale))
            seg = p_bot - p_top; mid = (p_top + p_bot) * 0.5
            q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.55 * scale, 0.44 * scale, seg.length, 1.0)))
        # Heavy bronze base plate
        bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation((xc, 0, -2.80 * scale)) @ Matrix.Diagonal((1.05 * scale, r_h * 2.5 + 0.8 * scale, 0.28 * scale, 1.0)))
    bmesh.ops.bevel(bm_cr, geom=bm_cr.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    finalize("Z05_HornCradle", bm_cr, (cx, cy, cz), mats["horn_ring"], col, uv=0.5, rot=(0, 0, yaw_rad))


def add_corbelled_parapet_ring(name, x1, x2, y1, y2, z_base, mats, col, merlon_step=2.05):
    """四面出檐石托 + 秦制厚重方形垛口"""
    bm = bmesh.new()
    # Cornice overhanging slab
    cx, cy = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    sx, sy = abs(x2 - x1), abs(y2 - y1)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, z_base + 0.24)) @ Matrix.Diagonal((sx + 0.7, sy + 0.7, 0.48, 1.0)))
    # Corbel dentils around front & inner faces
    x = x1 + 0.6
    while x < x2 - 0.5:
        for yf in (y1 - 0.25, y2 + 0.25):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, yf, z_base - 0.28)) @ Matrix.Diagonal((0.46, 0.46, 0.50, 1.0)))
        x += 1.25
    y = y1 + 0.6
    while y < y2 - 0.5:
        for xf in (x1 - 0.25, x2 + 0.25):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xf, y, z_base - 0.28)) @ Matrix.Diagonal((0.46, 0.46, 0.50, 1.0)))
        y += 1.25
    # Low parapet base & merlons along front, back, left, right
    t_w = 0.72
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y1 + t_w * 0.5, z_base + 0.78)) @ Matrix.Diagonal((sx, t_w, 0.60, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y2 - t_w * 0.5, z_base + 0.78)) @ Matrix.Diagonal((sx, t_w, 0.60, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x1 + t_w * 0.5, cy, z_base + 0.78)) @ Matrix.Diagonal((t_w, sy, 0.60, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x2 - t_w * 0.5, cy, z_base + 0.78)) @ Matrix.Diagonal((t_w, sy, 0.60, 1.0)))
    xm = x1 + 0.75
    while xm < x2 - 0.6:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xm, y1 + t_w * 0.5, z_base + 1.44)) @ Matrix.Diagonal((1.12, t_w, 0.76, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xm, y2 - t_w * 0.5, z_base + 1.44)) @ Matrix.Diagonal((1.12, t_w, 0.76, 1.0)))
        xm += merlon_step
    ym = y1 + 0.75
    while ym < y2 - 0.6:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x1 + t_w * 0.5, ym, z_base + 1.44)) @ Matrix.Diagonal((t_w, 1.12, 0.76, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x2 - t_w * 0.5, ym, z_base + 1.44)) @ Matrix.Diagonal((t_w, 1.12, 0.76, 1.0)))
        ym += merlon_step
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    finalize(name, bm, (0, 0, 0), mats["monolith"], col, uv=1.0)


def add_twin_que_tower(side, mats, col):
    """
    对称秦制两层巨石传声大阙 (side = -1 西阙 / +1 东阙) + 翼墙嵌山 + 前后两门 10m 铜绿巨号 + 3 面阙顶秦军战旗！
    """
    cx = side * 17.5
    cy = 15.5
    # 1. Monumental battered lower Que fortress base (z = 0..10.2m)
    bm = bmesh.new()
    hw0, hd0 = 6.8, 8.2
    hw1, hd1 = 6.1, 7.5
    v0 = [bm.verts.new((cx - hw0, cy - hd0, 0.0)), bm.verts.new((cx + hw0, cy - hd0, 0.0)),
          bm.verts.new((cx + hw0, cy + hd0, 0.0)), bm.verts.new((cx - hw0, cy + hd0, 0.0))]
    v1 = [bm.verts.new((cx - hw1, cy - hd1, 10.2)), bm.verts.new((cx + hw1, cy - hd1, 10.2)),
          bm.verts.new((cx + hw1, cy + hd1, 10.2)), bm.verts.new((cx - hw1, cy + hd1, 10.2))]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for i in range(4):
        ni = (i + 1) % 4; bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.08, segments=2, affect='EDGES', clamp_overlap=True)
    finalize(f"Z05_QueBase_{side}", bm, (0, 0, 0), mats["ashlar"], col, uv=1.0)

    # Molded base plinth + mid stone string-course + corbelled battlement cornice at z=10.2m
    add_box(f"QuePlinth_{side}", cx - hw0 - 0.35, cx + hw0 + 0.35, cy - hd0 - 0.35, cy + hd0 + 0.35, 0.0, 0.72, mats["monolith"], col, 0.04)
    add_corbelled_parapet_ring(f"QueLowerPar_{side}", cx - hw1, cx + hw1, cy - hd1, cy + hd1, 10.2, mats, col, merlon_step=2.1)

    # Recessed avenue-facing rectangular stone doorway + carved stone tablet above!
    in_x = cx - side * (hw0 - 0.15)
    add_box(f"QueDoorFrame_{side}", in_x - 0.65, in_x + 0.65, cy - 2.35, cy + 2.35, 0.0, 5.4, mats["monolith"], col, 0.04)
    add_box(f"QueDoorHole_{side}", in_x - 0.72, in_x + 0.72, cy - 1.55, cy + 1.55, 0.0, 4.4, mats["door_dark"], col, 0.02)
    add_box(f"QuePlaque_{side}", in_x - 0.45, in_x + 0.45, cy - 1.9, cy + 1.9, 6.2, 8.6, mats["monolith"], col, 0.04)

    # 2. Outer stone wing curtain wall anchoring Que tower seamlessly into canyon cliffs!
    wx0, wx1 = sorted([cx + side * 6.0, side * 46.0])
    add_box(f"WingWall_{side}", wx0, wx1, cy - 4.8, cy + 4.8, 0.0, 8.6, mats["ashlar"], col, 0.05)
    add_corbelled_parapet_ring(f"WingPar_{side}", wx0, wx1, cy - 4.8, cy + 4.8, 8.6, mats, col, merlon_step=2.2)

    # 3. Upper Recessed Watchtower Tier (z = 10.2..17.6m) behind the giant acoustic horns!
    ux_c = cx + side * 0.45
    add_box(f"QueUpper_{side}", ux_c - 4.5, ux_c + 4.5, cy - 5.2, cy + 5.2, 10.2, 17.6, mats["ashlar"], col, 0.06)
    add_corbelled_parapet_ring(f"QueUpperPar_{side}", ux_c - 4.5, ux_c + 4.5, cy - 5.2, cy + 5.2, 17.6, mats, col, merlon_step=2.0)

    # 4. TWIN COLOSSAL PATINATED BRONZE ACOUSTIC HORNS per Que Tower (4 Total!)
    # Front Hero Horn: angled subtly (~10 deg toward camera) & shifted outward so full 10m ribbed verdigris barrel + twin cradle legs + wide hollow bell all shine heroically!
    add_colossal_bronze_acoustic_horn(
        cx + side * 0.55, cy - 5.4, 13.55, side_sign=side, scale=1.06,
        yaw_rad=side * math.radians(10.0), mats=mats, col=col
    )
    # Rear Second Giant Horn projecting dramatically over the canyon gap!
    add_colossal_bronze_acoustic_horn(
        cx - side * 3.0, cy + 3.8, 11.75, side_sign=side, scale=0.86,
        yaw_rad=side * math.radians(6.0), mats=mats, col=col
    )

    # 5. 3 Fluttering Rooftop Qin Banners per Que tower (6 total, framed cleanly inside top viewport!)
    flag_pts = [
        (ux_c - side * 3.0, cy - 4.0, 18.6, 5.4),
        (ux_c + side * 2.5, cy - 2.4, 18.6, 4.9),
        (ux_c - side * 0.8, cy + 3.4, 18.6, 4.6),
    ]
    for fx, fy, fz, fh in flag_pts:
        add_rooftop_qin_flag(fx, fy, fz, fh, mats, col, dir_sign=-side * -1.0)


def add_rooftop_qin_flag(x, y, z, height, mats, col, dir_sign=1.0):
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.055, radius2=0.028, depth=height)
    finalize("Z05_RoofPole", bm_p, (x, y, z + height * 0.5), mats["iron_pole"], col, smooth=True)
    anchor = Vector((x, y, z + height - 0.85))
    bm_m = bmesh.new()
    bmesh.ops.create_grid(bm_m, x_segments=10, y_segments=6, size=1.0)
    for v in bm_m.verts:
        u = v.co.x + 0.5; vv = v.co.y
        v.co.x = dir_sign * (u * 1.45)
        v.co.z = vv * 1.25 - 0.16 * u * u
        v.co.y = math.sin(u * 5.2 + vv) * 0.16 * u
    finalize("Z05_RoofFlagBody", bm_m, anchor, mats["roof_flag"], col, smooth=True, auto_uv=False)
    for si, z_off in enumerate((-0.42, 0.0, 0.42)):
        bm_s = bmesh.new()
        bmesh.ops.create_grid(bm_s, x_segments=10, y_segments=2, size=1.0)
        for v in bm_s.verts:
            u = v.co.x + 0.5; vv = v.co.y
            v.co.x = dir_sign * (1.38 + u * (1.75 + 0.30 * (si % 2)))
            v.co.z = z_off - 0.16 + vv * (0.18 - 0.15 * u) - 0.28 * u * u + math.sin(u * 6.4 + si * 1.7) * 0.14 * u
            v.co.y = math.sin(u * 6.8 + si * 2.0) * 0.22 * u
        finalize(f"Z05_RoofTail_{si}", bm_s, anchor, mats["flag_tail"], col, smooth=True, auto_uv=False)


def add_vertical_qin_standard(x, y, z, mats, col, height=4.4):
    """修长玄黑细金边竖幅秦字挂幡（参考图同款精致比例，绝非宽大米色门帘！）"""
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.042, radius2=0.026, depth=height)
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.028, radius2=0.028, depth=0.92,
                          matrix=Matrix.Translation((0, 0, height * 0.5 - 0.28)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    finalize("Z05_StdPole", bm_p, (x, y, z + height * 0.5), mats["iron_pole"], col, smooth=True)
    add_box("StdBase", x - 0.22, x + 0.22, y - 0.22, y + 0.22, z, z + 0.28, mats["monolith"], col, 0.02)
    bm_b = bmesh.new()
    bmesh.ops.create_grid(bm_b, x_segments=6, y_segments=10, size=1.0)
    for v in bm_b.verts:
        u = v.co.x; t = 0.5 - v.co.y
        v.co.x = u * 0.72
        v.co.z = -t * 2.25
        v.co.y = math.sin(t * 4.5 + u * 2.0) * 0.06 * t
    finalize("Z05_StdCloth", bm_b, (x, y - 0.05, z + height - 0.30), mats["std_banner"], col, smooth=True, auto_uv=False)


# ==============================================================================
# 4. BRONZE DING BRAZIERS (HERO VOLUMETRIC FIRE + RECEDING AVENUE LINE)
# ==============================================================================
def add_bronze_ding_brazier(x, y, z, mats, col, lcol, scale=1.0, energy=2800.0, volumetric=True):
    # Stepped carved stone square base pad
    add_box("DingBase", x - 0.95 * scale, x + 0.95 * scale, y - 0.95 * scale, y + 0.95 * scale, z, z + 0.28 * scale, mats["monolith"], col, 0.03)
    zb = z + 0.28 * scale

    bm = bmesh.new()
    for i in range(3):
        a = i * math.tau / 3.0 + 0.50
        ca, sa = math.cos(a), math.sin(a)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.14 * scale, radius2=0.09 * scale, depth=0.34 * scale,
                              matrix=Matrix.Translation((ca * 0.56 * scale, sa * 0.56 * scale, 0.17 * scale)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.095 * scale, radius2=0.18 * scale, depth=0.52 * scale,
                              matrix=Matrix.Translation((ca * 0.50 * scale, sa * 0.50 * scale, 0.54 * scale)))
    segs = 24 if volumetric else 14
    prof = [(0.0, 0.45), (0.20, 0.72), (0.50, 0.88), (0.64, 0.94), (0.76, 0.88), (0.90, 0.96), (1.0, 0.88)]
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * scale, math.sin(j * math.tau / segs) * r * scale, (0.60 + t * 0.76) * scale)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    for side in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((side * 0.94 * scale, 0, 1.50 * scale)) @ Matrix.Diagonal((0.12 * scale, 0.28 * scale, 0.36 * scale, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize("Z05_BronzeDing", bm, (x, y, zb), mats["ding_bronze"], col, uv=0.5, smooth=True)

    bm_e = bmesh.new()
    bmesh.ops.create_uvsphere(bm_e, u_segments=12, v_segments=7, radius=0.76 * scale)
    for v in bm_e.verts:
        v.co.z *= 0.22
    finalize("Z05_Embers", bm_e, (x, y, zb + 1.30 * scale), mats["embers"], col, smooth=True)

    rng = random.Random(int((x * 47 + y * 73 + z * 19) * 10))
    if volumetric:
        bm_vf = bmesh.new()
        bmesh.ops.create_cube(bm_vf, size=2.0)
        for v in bm_vf.verts:
            v.co.z = (v.co.z + 1.0) * 0.5  # Exact Z in [0, 1]!
        i = next_idx()
        mesh_vf = bpy.data.meshes.new(f"Z05_VolFire_{i}")
        bm_vf.to_mesh(mesh_vf); bm_vf.free()
        obj_vf = bpy.data.objects.new(f"Z05_VolFire_{i}", mesh_vf)
        obj_vf.location = (x, y, zb + 1.22 * scale)
        obj_vf.scale = (0.98 * scale, 0.98 * scale, 2.55 * scale)
        obj_vf.rotation_euler = (0.0, 0.0, rng.uniform(0.0, math.tau))
        obj_vf.data.materials.append(mats["fire_hero"])
        col.objects.link(obj_vf)

        bm_sp = bmesh.new()
        for _ in range(22):
            sr = rng.uniform(0.008, 0.015) * scale
            ang = rng.uniform(0.0, math.tau)
            rs = rng.uniform(0.05, 0.72) * scale
            sz = rng.uniform(1.60, 3.85) * scale
            bmesh.ops.create_uvsphere(bm_sp, u_segments=5, v_segments=4, radius=sr,
                                      matrix=Matrix.Translation((math.cos(ang) * rs, math.sin(ang) * rs, sz)) @ Matrix.Diagonal((0.8, 0.8, 1.8, 1.0)))
        finalize("Z05_FineSparks", bm_sp, (x, y, zb), mats["sparks"], col, auto_uv=False)
    else:
        # Lightweight sculptural glowing flame cluster for far receding avenue braziers!
        bm_ff = bmesh.new()
        for fi in range(6):
            ang = fi * math.tau / 6.0 + rng.uniform(-0.3, 0.3)
            r_o = rng.uniform(0.0, 0.28) * scale
            h_f = rng.uniform(0.85, 1.45) * scale
            bmesh.ops.create_cone(bm_ff, cap_ends=True, segments=7, radius1=0.28 * scale, radius2=0.02 * scale, depth=h_f,
                                  matrix=Matrix.Translation((math.cos(ang) * r_o, math.sin(ang) * r_o, 1.25 * scale + h_f * 0.45)))
        finalize("Z05_FarFlame", bm_ff, (x, y, zb), mats["fire_far"], col, smooth=True, auto_uv=False)

    # Disable point-light glossy blob so wet flagstones reflect ONLY the genuine organic volumetric golden flames!
    ld = bpy.data.lights.new(f"Z05_FirePt_{next_idx()}", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.36, 0.045); ld.shadow_soft_size = 0.55 * scale
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y, zb + 2.05 * scale); lo.visible_glossy = False
    lcol.objects.link(lo)


# ==============================================================================
# 5. HUMAN & CAVALRY SCALE ANCHORS (QIN WARHORSES + ARMORED OFFICERS + HALBERDIERS)
# ==============================================================================
def add_qin_armored_guard(x, y, z, mats, col, rot_z=0.0, with_halberd=True, stride=False):
    bm_a = bmesh.new()
    for sx, dy in [(-0.14, 0.14 if stride else 0.0), (0.14, -0.14 if stride else 0.0)]:
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.08, radius2=0.10, depth=0.82,
                              matrix=Matrix.Translation((sx, dy, 0.41)))
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=10, radius1=0.30, radius2=0.22, depth=0.46,
                          matrix=Matrix.Translation((0, 0, 0.88)))
    bmesh.ops.create_cube(bm_a, size=1.0, matrix=Matrix.Translation((0, 0, 1.26)) @ Matrix.Diagonal((0.46, 0.27, 0.50, 1.0)))
    for sx in (-0.28, 0.28):
        bmesh.ops.create_uvsphere(bm_a, u_segments=8, v_segments=6, radius=0.12, matrix=Matrix.Translation((sx, 0, 1.44)))
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.055, radius2=0.065, depth=0.58,
                              matrix=Matrix.Translation((sx, -0.02, 1.18)))
    bmesh.ops.create_uvsphere(bm_a, u_segments=10, v_segments=7, radius=0.125, matrix=Matrix.Translation((0, 0, 1.68)))
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=10, radius1=0.15, radius2=0.045, depth=0.15,
                          matrix=Matrix.Translation((0, 0, 1.79)))
    finalize("Z05_QinGuard", bm_a, (x, y, z), mats["guard_armor"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    if with_halberd:
        bm_w = bmesh.new()
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=6, radius1=0.024, radius2=0.020, depth=3.15,
                              matrix=Matrix.Translation((0.34, -0.06, 1.58)))
        finalize("Z05_HalberdShaft", bm_w, (x, y, z), mats["timber"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
        bm_bl = bmesh.new()
        bmesh.ops.create_cube(bm_bl, size=1.0, matrix=Matrix.Translation((0.24, -0.06, 2.86)) @ Matrix.Diagonal((0.30, 0.03, 0.08, 1.0)))
        bmesh.ops.create_cone(bm_bl, cap_ends=True, segments=6, radius1=0.04, radius2=0.005, depth=0.34,
                              matrix=Matrix.Translation((0.34, -0.06, 3.26)))
        finalize("Z05_HalberdBlade", bm_bl, (x, y, z), mats["bronze_bright"], col, rot=(0, 0, rot_z), auto_uv=False)


def add_qin_cavalryman(x, y, z, mats, col, horse_mat_key="horse_dark", with_lance=False, rot_z=0.0):
    """雕塑级秦军重甲骑兵与战马（面向镜头沿湿润秦直道稳步巡逻！）"""
    bm_h = bmesh.new()
    # Athletic sculpted horse barrel & broad muscular chest (aligned along Y axis, head pointing -Y toward camera!)
    bmesh.ops.create_uvsphere(bm_h, u_segments=14, v_segments=10, radius=0.46,
                              matrix=Matrix.Translation((0.0, 0.0, 1.14)) @ Matrix.Diagonal((0.92, 2.10, 0.94, 1.0)))
    bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=8, radius=0.38,
                              matrix=Matrix.Translation((0.0, -0.58, 1.18)) @ Matrix.Diagonal((1.05, 0.95, 1.05, 1.0)))
    # Muscular arched neck & sculpted horse head facing -Y
    bmesh.ops.create_cone(bm_h, cap_ends=True, segments=10, radius1=0.28, radius2=0.16, depth=0.86,
                          matrix=Matrix.Translation((0.0, -0.82, 1.54)) @ Matrix.Rotation(math.radians(-30), 4, 'X'))
    bmesh.ops.create_cone(bm_h, cap_ends=True, segments=10, radius1=0.16, radius2=0.09, depth=0.56,
                          matrix=Matrix.Translation((0.0, -1.14, 1.74)) @ Matrix.Rotation(math.radians(-116), 4, 'X'))
    # Tapered athletic horse legs with dark fetlocks/hooves
    legs = [(-0.20, -0.58, 0.14), (0.20, -0.48, -0.10), (-0.21, 0.54, -0.12), (0.21, 0.64, 0.10)]
    for lx, ly, tilt in legs:
        bmesh.ops.create_cone(bm_h, cap_ends=True, segments=8, radius1=0.042, radius2=0.118, depth=0.96,
                              matrix=Matrix.Translation((lx, ly, 0.48)) @ Matrix.Rotation(tilt, 4, 'X'))
    bmesh.ops.create_cone(bm_h, cap_ends=True, segments=7, radius1=0.04, radius2=0.08, depth=0.72,
                          matrix=Matrix.Translation((0.0, 0.94, 0.92)) @ Matrix.Rotation(math.radians(16), 4, 'X'))
    finalize("Z05_Warhorse", bm_h, (x, y, z), mats[horse_mat_key], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    # Armored Qin Cavalry Rider seated naturally in saddle
    bm_r = bmesh.new()
    bmesh.ops.create_cone(bm_r, cap_ends=True, segments=10, radius1=0.36, radius2=0.24, depth=0.45,
                          matrix=Matrix.Translation((0.0, 0.04, 1.58)))
    bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((0.0, 0.03, 1.92)) @ Matrix.Diagonal((0.48, 0.28, 0.50, 1.0)))
    for sx in (-0.30, 0.30):
        bmesh.ops.create_uvsphere(bm_r, u_segments=8, v_segments=6, radius=0.12, matrix=Matrix.Translation((sx, 0.03, 2.10)))
        bmesh.ops.create_cone(bm_r, cap_ends=True, segments=7, radius1=0.06, radius2=0.075, depth=0.62,
                              matrix=Matrix.Translation((sx * 1.12, -0.05, 1.24)) @ Matrix.Rotation(math.radians(14), 4, 'X'))
    bmesh.ops.create_uvsphere(bm_r, u_segments=10, v_segments=7, radius=0.125, matrix=Matrix.Translation((0.0, 0.01, 2.32)))
    bmesh.ops.create_cone(bm_r, cap_ends=True, segments=10, radius1=0.15, radius2=0.045, depth=0.16,
                          matrix=Matrix.Translation((0.0, 0.01, 2.44)))
    finalize("Z05_CavalryRider", bm_r, (x, y, z), mats["guard_armor"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    bm_c = bmesh.new()
    bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.44, radius2=0.22, depth=0.82,
                          matrix=Matrix.Translation((0.0, 0.22, 1.72)) @ Matrix.Rotation(math.radians(24), 4, 'X'))
    finalize("Z05_RiderCloak", bm_c, (x, y, z), mats["guard_cape"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    if with_lance:
        bm_l = bmesh.new()
        bmesh.ops.create_cone(bm_l, cap_ends=True, segments=6, radius1=0.028, radius2=0.020, depth=4.4,
                              matrix=Matrix.Translation((0.36, -0.10, 2.85)))
        finalize("Z05_CavalryLance", bm_l, (x, y, z), mats["iron_pole"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
        bm_p = bmesh.new()
        bmesh.ops.create_cone(bm_p, cap_ends=True, segments=5, radius1=0.28, radius2=0.02, depth=1.35,
                              matrix=Matrix.Translation((0.42, 0.35, 4.35)) @ Matrix.Rotation(math.radians(78), 4, 'X'))
        finalize("Z05_LancePennant", bm_p, (x, y, z), mats["flag_tail"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)


# ==============================================================================
# 6. 5-LAYER SHEER STRATIFIED CANYON CLIFFS + 2 GLOWING HIGH-CLIFF BEACONS!
# ==============================================================================
def add_stratified_canyon_cliff(name, x_base, y1, y2, z1, z2, facing_sign, mat, col, seed=17, ny=120, nz=84, slope_out=7.5, pinch_in=0.0):
    bm = bmesh.new()
    grid = []
    for iz in range(nz + 1):
        tz = iz / nz
        z = z1 + (z2 - z1) * tz
        row = []
        for iy in range(ny + 1):
            ty = iy / ny
            y = y1 + (y2 - y1) * ty
            # Progressive narrowing deeper into the canyon + sheer geological strata & vertical rock ribs!
            x_pinch = facing_sign * (ty * pinch_in)
            v_col = 2.8 * (1.0 - abs(math.sin(y * 0.13 + seed * 1.15 + 0.16 * math.sin(z * 0.07))))
            v_frac = 1.55 * math.cos(y * 0.34 + seed * 0.72)
            strata = 1.25 * math.sin(z * 0.32 + 0.5 * math.sin(y * 0.09 + seed)) + 0.48 * math.sin(z * 0.85 + y * 0.05)
            crag = 0.65 * math.sin(y * 0.88 + z * 0.68 + seed) * math.cos(y * 0.48 - z * 0.38)
            x = x_base + x_pinch - facing_sign * (tz * slope_out) + facing_sign * (v_col + v_frac + strata + crag)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(nz):
        for iy in range(ny):
            if facing_sign > 0:
                bm.faces.new((grid[iz][iy], grid[iz][iy + 1], grid[iz + 1][iy + 1], grid[iz + 1][iy]))
            else:
                bm.faces.new((grid[iz][iy], grid[iz + 1][iy], grid[iz + 1][iy + 1], grid[iz][iy + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize(name, bm, (0, 0, 0), mat, col, uv=1.0, smooth=True)


def add_distant_cliff_beacon(x, y, z, mats, col, lcol):
    """参考图左右中景绝壁崖峰肩部的两座穿雾燃烧石砌烽燧台（自带下托山岩底座稳稳扎根悬崖，绝不浮空，绝不把山谷染黄！）"""
    # Rugged craggy stone cliff pinnacle anchoring beacon tower seamlessly into the mountain flank!
    bm_rk = bmesh.new()
    bmesh.ops.create_cone(bm_rk, cap_ends=True, segments=12, radius1=9.5, radius2=4.2, depth=26.0,
                          matrix=Matrix.Translation((x, y, z - 12.8)))
    finalize("BeaconCliffPeak", bm_rk, (0, 0, 0), mats["cliff_mid"], col, uv=0.25, smooth=True)
    # Stone beacon tower embedded firmly on the rocky summit
    add_box("BeaconStone", x - 2.4, x + 2.4, y - 2.4, y + 2.4, z - 1.5, z + 1.8, mats["ashlar"], col, 0.08)
    add_box("BeaconRim", x - 2.7, x + 2.7, y - 2.7, y + 2.7, z + 1.8, z + 2.4, mats["monolith"], col, 0.06)
    # Vivid towering volumetric beacon fire leaping unmistakably into the mountain mist!
    bm_vf = bmesh.new()
    bmesh.ops.create_cube(bm_vf, size=2.0)
    for v in bm_vf.verts:
        v.co.z = (v.co.z + 1.0) * 0.5
    i = next_idx()
    mesh_vf = bpy.data.meshes.new(f"Z05_BeaconFire_{i}")
    bm_vf.to_mesh(mesh_vf); bm_vf.free()
    obj_vf = bpy.data.objects.new(f"Z05_BeaconFire_{i}", mesh_vf)
    obj_vf.location = (x, y, z + 2.2)
    obj_vf.scale = (2.8, 2.8, 10.5)
    obj_vf.data.materials.append(mats["fire_beacon"])
    col.objects.link(obj_vf)

    # Tight localized warm glow ONLY illuminating the beacon stones & cliff crest
    ld = bpy.data.lights.new(f"Z05_BeaconLt_{next_idx()}", type='POINT')
    ld.energy = 11000.0; ld.color = (1.0, 0.34, 0.032); ld.shadow_soft_size = 2.0
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y - 1.2, z + 5.2); lo.visible_glossy = False
    lcol.objects.link(lo)


def add_distant_mist_mountain_ridge(name, cx, cy, width, height, mats, col, seed=701):
    """自然缓坡远山剪影（消除针状怪石感，呈现水墨层叠远山谷口！）"""
    bm = bmesh.new()
    nx, nz = 44, 24
    grid = []
    for iz in range(nz + 1):
        tz = iz / nz
        row = []
        for ix in range(nx + 1):
            tx = (ix / nx) - 0.5
            x = cx + tx * width
            # Natural rounded-peak mountain ridge profile tapering softly down at both shoulders
            ridge = math.cos(tx * math.pi) ** 1.35
            crag = 0.09 * math.sin(tx * 14.0 + seed) + 0.05 * math.cos(tx * 27.0 + seed * 1.7)
            z_top = max(4.0, height * (ridge + crag))
            z = tz * z_top
            y = cy + abs(tx) * 18.0 + 3.5 * math.sin(tx * 10.0 + tz * 4.0 + seed)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(nz):
        for ix in range(nx):
            bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize(name, bm, (0, 0, 0), mats["cliff_far"], col, uv=0.15, smooth=True)


# ==============================================================================
# 7. MAIN ASSEMBLY & CYCLES OPTIX RENDER
# ==============================================================================
def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'GPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
        for d in prefs.devices: d.use = (d.type in ('OPTIX', 'CUDA'))
    except Exception:
        pass
    scene.cycles.samples = 160; scene.cycles.use_denoising = True
    try: scene.cycles.denoiser = 'OPTIX'
    except Exception: pass
    scene.cycles.max_bounces = 8; scene.cycles.diffuse_bounces = 4; scene.cycles.glossy_bounces = 4
    scene.cycles.volume_bounces = 2; scene.cycles.volume_step_rate = 0.50; scene.cycles.volume_max_steps = 256
    scene.cycles.sample_clamp_direct = 10.0; scene.cycles.sample_clamp_indirect = 4.5
    scene.render.resolution_x = 1280; scene.render.resolution_y = 720; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'; scene.render.image_settings.quality = 95
    scene.view_settings.view_transform = 'AgX'
    try: scene.view_settings.look = 'AgX - High Contrast'
    except Exception: pass
    scene.view_settings.exposure = 0.28

    setup_misty_canyon_atmosphere(scene)
    mats = make_materials()
    col = bpy.data.collections.new("Z05v2_Arch"); lcol = bpy.data.collections.new("Z05v2_Lights")
    scene.collection.children.link(col); scene.collection.children.link(lcol)

    # 1. Rain-slicked wet Qin Straight Road & plaza (stretching 265m straight into the misty canyon!)
    add_wet_qin_straight_road(mats, col)

    # 2. Symmetric Monumental Twin Stone Que Towers + 4 Colossal Patinated Bronze Acoustic Horns + 6 Rooftop Flags!
    add_twin_que_tower(-1, mats, col)
    add_twin_que_tower(1, mats, col)

    # 3. 24 Bronze Ding Braziers lining BOTH sides of the wet stone road into the misty gorge!
    fg_braziers = [
        (-10.8, -8.5, 1.12, 3400), (10.8, -8.5, 1.12, 3400),
        (-9.6,  -2.8, 1.04, 3000), (9.6,  -2.8, 1.04, 3000),
        (-9.0,   3.0, 0.98, 2800), (9.0,   3.0, 0.98, 2800),
        (-8.8,   9.2, 0.94, 2600), (8.8,   9.2, 0.94, 2600),
    ]
    for bx, by, sc, en in fg_braziers:
        add_bronze_ding_brazier(bx, by, 0.0, mats, col, lcol, scale=sc, energy=en, volumetric=True)

    for idx, by in enumerate([24.0, 32.0, 41.0, 51.0, 62.0, 75.0, 90.0, 108.0]):
        sc = 0.88
        en = 2200.0 if idx < 5 else 1800.0
        for side in (-1, 1):
            add_bronze_ding_brazier(side * 9.2, by, 0.0, mats, col, lcol, scale=sc, energy=en, volumetric=False)

    # 4. 12 Slender Charcoal-Black & Antique-Gold Qin Hanging Standards flanking wing walls & roadside!
    for side in (-1, 1):
        for sx, sy, sh in [
            (side * 15.6, -5.2, 4.5), (side * 13.2, -0.5, 4.4), (side * 11.4, 5.2, 4.3),
            (side * 10.6, 26.0, 4.5), (side * 10.8, 42.0, 4.5), (side * 10.8, 60.0, 4.5),
        ]:
            add_vertical_qin_standard(sx, sy, 0.0, mats, col, height=sh)

    # 5. Center Qin Cavalry Patrol Column + Lead Officer + Flanking Standing Armored Guards!
    add_qin_armored_guard(1.55, -2.6, 0.0, mats, col, rot_z=0.05, with_halberd=False, stride=True)
    add_qin_cavalryman(-0.35, -3.2, 0.0, mats, col, horse_mat_key="horse_bay", with_lance=False, rot_z=0.02)
    add_qin_cavalryman(-2.9,  3.2, 0.0, mats, col, horse_mat_key="horse_dark", with_lance=True, rot_z=-0.04)
    add_qin_cavalryman( 2.6,  3.8, 0.0, mats, col, horse_mat_key="horse_black", with_lance=False, rot_z=0.04)
    add_qin_cavalryman(-1.4,  8.8, 0.0, mats, col, horse_mat_key="horse_black", with_lance=True, rot_z=0.0)
    add_qin_cavalryman( 1.4, 10.2, 0.0, mats, col, horse_mat_key="horse_dark", with_lance=False, rot_z=0.0)
    for ry in [22.0, 30.0, 38.0, 48.0, 58.0, 70.0]:
        add_qin_cavalryman(-1.6, ry, 0.0, mats, col, horse_mat_key="horse_dark", with_lance=(ry in (22.0, 48.0)))
        add_qin_cavalryman( 1.6, ry + 2.5, 0.0, mats, col, horse_mat_key="horse_black", with_lance=False)
    for side in (-1, 1):
        for gx, gy in [
            (side * 12.6, -8.2), (side * 11.4, -2.5), (side * 10.6, 3.2), (side * 10.3, 9.5),
            (side * 10.5, 21.0), (side * 10.5, 29.0), (side * 10.5, 38.0), (side * 10.5, 48.0),
        ]:
            add_qin_armored_guard(gx, gy, 0.0, mats, col, rot_z=-side * 0.25, with_halberd=True)

    # 6. 5-Layer Towering Stratified Canyon Cliffs + Staggered Deep Misty Mountain Peaks + 2 Embedded Cliff Beacons!
    add_stratified_canyon_cliff("Z05_CliffW_L1", -34.0, -24.0, 46.0, -4.0, 84.0, 1.0, mats["cliff_near"], col, seed=511, ny=130, nz=90, slope_out=7.0, pinch_in=3.0)
    add_stratified_canyon_cliff("Z05_CliffE_L1",  34.0, -24.0, 46.0, -4.0, 84.0, -1.0, mats["cliff_near"], col, seed=523, ny=130, nz=90, slope_out=7.0, pinch_in=3.0)
    add_stratified_canyon_cliff("Z05_CliffW_L2", -28.0, 40.0, 132.0, -4.0, 62.0, 1.0, mats["cliff_mid"], col, seed=547, ny=110, nz=76, slope_out=9.5, pinch_in=7.5)
    add_stratified_canyon_cliff("Z05_CliffE_L2",  28.0, 40.0, 132.0, -4.0, 64.0, -1.0, mats["cliff_mid"], col, seed=563, ny=110, nz=76, slope_out=9.5, pinch_in=7.5)
    add_stratified_canyon_cliff("Z05_CliffW_L3", -23.0, 122.0, 225.0, -2.0, 58.0, 1.0, mats["cliff_far"], col, seed=587, ny=70, nz=48, slope_out=11.0, pinch_in=7.0)
    add_stratified_canyon_cliff("Z05_CliffE_L3",  23.0, 122.0, 225.0, -2.0, 58.0, -1.0, mats["cliff_far"], col, seed=601, ny=70, nz=48, slope_out=11.0, pinch_in=7.0)
    # Natural layered overlapping misty mountain shoulders across the distant V-gorge (Chinese ink-wash mountain depth!)
    add_distant_mist_mountain_ridge("Z05_MistPeakW", -22.0, 215.0, 62.0, 56.0, mats, col, seed=711)
    add_distant_mist_mountain_ridge("Z05_MistPeakE",  24.0, 245.0, 64.0, 52.0, mats, col, seed=733)
    add_distant_mist_mountain_ridge("Z05_MistPeakFar", -6.0, 295.0, 58.0, 44.0, mats, col, seed=757)

    # 2 Iconic Distant Mountain-Shoulder Fire Beacons seated solidly atop craggy mid-cliff peaks!
    add_distant_cliff_beacon(-26.5, 98.0, 46.0, mats, col, lcol)
    add_distant_cliff_beacon( 26.0, 106.0, 49.0, mats, col, lcol)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_p = os.path.join(OUT_DIR, "Z05_驰道传声双阙与回声谷坪_v02_FilmAAA.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_p)

    # Slightly wider 20.5mm cinema lens so ALL 6 rooftop Qin flags & foreground hero braziers frame cleanly!
    cam_d = bpy.data.cameras.new("Cam_Z05v2")
    cam_d.lens = 20.5; cam_d.clip_start = 0.2; cam_d.clip_end = 1200.0
    cam_o = bpy.data.objects.new("Cam_Z05v2", cam_d)
    cam_o.location = (0.0, -24.5, 2.95)
    cam_o.rotation_euler = (Vector((0.0, 45.0, 11.4)) - Vector(cam_o.location)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    jpg_p = os.path.join(OUT_DIR, "Z05_v2_preview.jpg")
    scene.render.filepath = jpg_p
    bpy.ops.render.render(write_still=True)
    print(f"[Z05 v2.1 FilmAAA] Saved: {blend_p} | Preview: {jpg_p}")


if __name__ == "__main__":
    main()
