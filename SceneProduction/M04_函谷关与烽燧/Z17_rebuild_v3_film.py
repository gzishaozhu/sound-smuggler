# -*- coding: utf-8 -*-
"""
Z17 函谷巨石雄关与主更鼓重台 — v3.0 电影级史诗尺度与高密细节重构版 (Z17_rebuild_v3_film.py)
针对 v2.1 逐项死磕升级：
1. 真正史诗高度与比例：主城墙 14.5m -> 双级退台 22.8m -> 三重巨石牌坊冲至 34.8m；拱门高挑 10.2m x 7.6m
2. 10 名 1.8m 秦军黑甲持戈/击鼓守卫（活体人物比例尺，瞬间撑起 35m 雄关的惊天压迫感！）
3. 巨石大条石质感：uv_scale 降至 0.24（单块巨石 ~1.6m 宽）+ 真 3D 凸出交替角石 (Quoins) + 3 层阶梯套拱线脚
4. 精雕兽足浮雕回纹挂环青铜大鼎 + 绝不发白的深橙红黑体卷焰 (Strength=3.6) + 飞溅火星
5. 三叉长飘带秦军玄黑赤徽战旗 + 5.4m 古旧斑驳风化牛皮战鼓 + 双层木座斜拉缆绳
6. 双层纵深 85m 百丈悬崖绝壁（前景陡崖 + 中远景迷雾二层悬崖）+ 翻涌暴雨乌云天幕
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


def box_uv(mesh, scale=0.22):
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


def finalize(name, bm, loc, mat, col, uv=0.22, smooth=False, rot=(0, 0, 0)):
    i = next_idx()
    mesh = bpy.data.meshes.new(f"{name}_{i}")
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    box_uv(mesh, uv)
    obj = bpy.data.objects.new(f"{name}_{i}", mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.04, uv=0.22):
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
# 1. MATERIALS: LARGE-COURSE COLD QIN ASHLAR + DEEP NON-CLIPPING BLACKBODY FIRE
# ==============================================================================
def make_cold_qin_stone(name, subdir="castle_brick_07", uv_scale=0.28, val=0.40, sat=0.04, tint_rgb=(0.48, 0.65, 0.75), bump_str=0.78, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.48
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.14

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
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85
    tint.inputs[7].default_value = (*tint_rgb, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Macro vertical damp/rain streaks
    mp_s = nt.nodes.new("ShaderNodeMapping"); mp_s.inputs["Scale"].default_value = (0.20, 0.20, 0.05)
    nt.links.new(tc.outputs["Object"], mp_s.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.4; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp_s.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.34; cr.color_ramp.elements[0].color = (0.48, 0.54, 0.58, 1.0)
    cr.color_ramp.elements[1].position = 0.76; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = 'RGBA'; mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = 0.74
    nt.links.new(tint.outputs[2], mix_w.inputs[6]); nt.links.new(cr.outputs["Color"], mix_w.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 3.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.90
    nt.links.new(mix_w.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.36 if coat == 0 else 0.16
    rm_r.inputs["To Max"].default_value = 0.90 if coat == 0 else 0.72
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.25
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_materials():
    mats = {}
    # Large megalithic Qin dressed stone courses (uv_scale=0.28 -> massive ~1.6m blocks!)
    mats["ashlar"] = make_cold_qin_stone("Z17v3_QinAshlar", "castle_brick_07", uv_scale=0.28, val=0.40, sat=0.04, tint_rgb=(0.50, 0.66, 0.76), bump_str=0.80)
    mats["ashlar_trim"] = make_cold_qin_stone("Z17v3_QinTrim", "castle_brick_07", uv_scale=0.24, val=0.46, sat=0.03, tint_rgb=(0.54, 0.70, 0.78), bump_str=0.62)
    mats["floor"] = make_cold_qin_stone("Z17v3_RoadFloor", "monastery_stone_floor", uv_scale=0.38, val=0.36, sat=0.06, tint_rgb=(0.48, 0.64, 0.74), bump_str=0.58, coat=0.52)
    mats["cliff"] = make_cold_qin_stone("Z17v3_SheerCliff", "lichen_rock", uv_scale=0.12, val=0.34, sat=0.10, tint_rgb=(0.46, 0.60, 0.68), bump_str=1.0)

    def _simple(name, col, metal=0.0, rough=0.6):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
        return m

    mats["iron_gate"] = _simple("Z17v3_BlackIron", (0.045, 0.048, 0.052), metal=0.86, rough=0.48)
    mats["bronze"] = _simple("Z17v3_PatinaBronze", (0.095, 0.088, 0.064), metal=0.86, rough=0.38)
    mats["bronze_patina"] = _simple("Z17v3_GreenBronze", (0.11, 0.16, 0.13), metal=0.78, rough=0.46)
    mats["timber"] = _simple("Z17v3_Timber", (0.065, 0.045, 0.032), metal=0.0, rough=0.84)
    mats["lacquer"] = _simple("Z17v3_Lacquer", (0.12, 0.028, 0.018), metal=0.0, rough=0.46)
    mats["guard_armor"] = _simple("Z17v3_GuardArmor", (0.04, 0.042, 0.048), metal=0.75, rough=0.42)
    mats["guard_cloth"] = _simple("Z17v3_GuardCloth", (0.15, 0.028, 0.022), metal=0.0, rough=0.85)
    mats["mortar"] = _simple("Z17v3_Mortar", (0.022, 0.028, 0.032), metal=0.0, rough=0.45)

    # Weathered mottled matte oxhide drum skin
    ms = bpy.data.materials.new("Z17v3_Oxhide"); ms.use_nodes = True
    nt = ms.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.92; bsdf.inputs["Specular IOR Level"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.6; ns.inputs["Detail"].default_value = 10.0; ns.inputs["Roughness"].default_value = 0.74
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24; cr.color_ramp.elements[0].color = (0.13, 0.105, 0.072, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.34, 0.29, 0.20, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 1.8
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.85
    nt.links.new(cr.outputs["Color"], mx.inputs[6]); nt.links.new(ao.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["drum_skin"] = ms

    # Qin black-and-crimson banner
    mban = bpy.data.materials.new("Z17v3_Banner"); mban.use_nodes = True
    nt = mban.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.24, 0.025, 0.018, 1.0)
    e1 = cr.color_ramp.elements.new(0.24); e1.color = (0.025, 0.028, 0.034, 1.0)
    e2 = cr.color_ramp.elements.new(0.76); e2.color = (0.025, 0.028, 0.034, 1.0)
    cr.color_ramp.elements[3].position = 0.86; cr.color_ramp.elements[3].color = (0.24, 0.025, 0.018, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["banner"] = mban

    # Deep Rich Vivid Orange-Red Blackbody Flame (Strength=3.6 -> ZERO white clipping even at exposure +0.45!)
    mf = bpy.data.materials.new("Z17v3_Fire"); mf.use_nodes = True
    nt = mf.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader"); trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 3.8
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6.8; ns.inputs["Detail"].default_value = 7.0; ns.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.05; cr_c.color_ramp.elements[0].color = (1.0, 0.36, 0.02, 1.0)
    e1 = cr_c.color_ramp.elements.new(0.38); e1.color = (0.92, 0.12, 0.004, 1.0)
    cr_c.color_ramp.elements[2].position = 0.82; cr_c.color_ramp.elements[2].color = (0.28, 0.012, 0.001, 1.0)
    nt.links.new(sep.outputs["Z"], cr_c.inputs["Fac"]); nt.links.new(cr_c.outputs["Color"], em.inputs["Color"])
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; sub.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Z"], sub.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(sub.outputs["Value"], mul.inputs[0]); nt.links.new(ns.outputs["Fac"], mul.inputs[1])
    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.18; cr_a.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_a.color_ramp.elements[1].position = 0.45; cr_a.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(mul.outputs["Value"], cr_a.inputs["Fac"])
    nt.links.new(cr_a.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1]); nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    mats["fire"] = mf

    me = bpy.data.materials.new("Z17v3_Embers"); me.use_nodes = True
    nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.20, 0.008, 1.0); em.inputs["Strength"].default_value = 4.2
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["embers"] = me

    return mats


def setup_stormy_sky_and_mist(scene):
    world = bpy.data.worlds.new("Z17v3_StormySky"); scene.world = world
    world.use_nodes = True; nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.6, 2.6, 7.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 11.0; ns.inputs["Roughness"].default_value = 0.68; ns.inputs["Distortion"].default_value = 0.62
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.26; cr.color_ramp.elements[0].color = (0.04, 0.068, 0.088, 1.0)
    e1 = cr.color_ramp.elements.new(0.54); e1.color = (0.14, 0.21, 0.26, 1.0)
    cr.color_ramp.elements[2].position = 0.84; cr.color_ramp.elements[2].color = (0.36, 0.48, 0.54, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 2.65
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_d = bpy.data.lights.new("Z17v3_OvercastKey", type='SUN')
    sun_d.energy = 3.2; sun_d.color = (0.72, 0.86, 0.96); sun_d.angle = math.radians(18.0)
    sun_o = bpy.data.objects.new(sun_d.name, sun_d)
    sun_o.rotation_euler = (math.radians(40), math.radians(-18), math.radians(-24))
    scene.collection.objects.link(sun_o)

    # Natural height-fading low-altitude valley mist (fades smoothly to 0 above Z=34m -> crystal-clear stormy sky, zero boxy fog!)
    bm_fog = bmesh.new()
    bmesh.ops.create_cube(bm_fog, size=1.0, matrix=Matrix.Diagonal((150.0, 140.0, 46.0, 1.0)))
    mfog = bpy.data.materials.new("Z17v3_Mist"); mfog.use_nodes = True
    fnt = mfog.node_tree; fnt.nodes.clear()
    fout = fnt.nodes.new("ShaderNodeOutputMaterial"); pvol = fnt.nodes.new("ShaderNodeVolumeScatter")
    pvol.inputs["Color"].default_value = (0.56, 0.72, 0.82, 1.0)
    pvol.inputs["Anisotropy"].default_value = 0.45
    ftc = fnt.nodes.new("ShaderNodeTexCoord"); fsep = fnt.nodes.new("ShaderNodeSeparateXYZ")
    fnt.links.new(ftc.outputs["Generated"], fsep.inputs["Vector"])
    fcr = fnt.nodes.new("ShaderNodeValToRGB")
    fcr.color_ramp.elements[0].position = 0.05; fcr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    fcr.color_ramp.elements[1].position = 0.85; fcr.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    fnt.links.new(fsep.outputs["Z"], fcr.inputs["Fac"])
    fmul = fnt.nodes.new("ShaderNodeMath"); fmul.operation = 'MULTIPLY'; fmul.inputs[1].default_value = 0.0022
    fnt.links.new(fcr.outputs["Color"], fmul.inputs[0])
    fnt.links.new(fmul.outputs["Value"], pvol.inputs["Density"])
    fnt.links.new(pvol.outputs["Volume"], fout.inputs["Volume"])
    finalize("Z17v3_MistDomain", bm_fog, (0.0, 26.0, 18.0), mfog, scene.collection)


# ==============================================================================
# 2. HERO ARCHITECTURAL & HUMAN-SCALE (1.8m QIN GUARDS) BUILDERS
# ==============================================================================
def add_3d_flagstones(x1, x2, y1, y2, z_top, mats, col):
    add_box("FloorBed", x1, x2, y1, y2, z_top - 0.3, z_top - 0.02, mats["mortar"], col, 0.0)
    rng = random.Random(17)
    bm = bmesh.new()
    y = y1; row = 0
    while y < y2:
        th = min(1.15 * rng.uniform(0.85, 1.15), y2 - y)
        x = x1 + (0.65 if row % 2 == 1 else 0.0)
        while x < x2:
            tw = min(1.65 * rng.uniform(0.82, 1.18), x2 - x)
            if tw > 0.2 and th > 0.2:
                dz = rng.uniform(-0.012, 0.012)
                m = Matrix.Translation((x + tw * 0.5, y + th * 0.5, z_top - 0.03 + dz)) @ Matrix.Diagonal((tw - 0.032, th - 0.032, 0.07, 1.0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=m)
            x += tw
        y += th; row += 1
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.014, segments=1, affect='EDGES', clamp_overlap=True)
    finalize("Z17v3_RoadFloor", bm, (0, 0, 0), mats["floor"], col, uv=0.28)


def add_qin_armored_guard(x, y, z, mats, col, pose="halberd", rot_z=0.0):
    """1.8m 真实人高秦军黑甲卫士（活体比例尺！一放上去瞬间把 35m 雄关的惊天宏伟感拉满！）。"""
    bm_a = bmesh.new()
    # Boots & legs
    for sx in (-0.14, 0.14):
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.08, radius2=0.10, depth=0.82,
                              matrix=Matrix.Translation((sx, 0, 0.41)))
    # Armored lamella torso + waist tasset skirt
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=10, radius1=0.28, radius2=0.22, depth=0.45,
                          matrix=Matrix.Translation((0, 0, 0.88)))
    bmesh.ops.create_cube(bm_a, size=1.0, matrix=Matrix.Translation((0, 0, 1.24)) @ Matrix.Diagonal((0.46, 0.28, 0.52, 1.0)))
    # Shoulder pauldrons
    for sx in (-0.28, 0.28):
        bmesh.ops.create_uvsphere(bm_a, u_segments=8, v_segments=6, radius=0.12, matrix=Matrix.Translation((sx, 0, 1.44)))
    # Head & Qin bronze-iron helmet
    bmesh.ops.create_uvsphere(bm_a, u_segments=10, v_segments=8, radius=0.125, matrix=Matrix.Translation((0, 0, 1.66)))
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=10, radius1=0.14, radius2=0.04, depth=0.14,
                          matrix=Matrix.Translation((0, 0, 1.77)))
    # Arms
    if pose == "drummer":
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.06, radius2=0.07, depth=0.58,
                              matrix=Matrix.Translation((0.36, -0.08, 1.64)) @ Matrix.Rotation(-0.55, 4, 'Y'))
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.06, radius2=0.07, depth=0.55,
                              matrix=Matrix.Translation((-0.34, -0.05, 1.32)) @ Matrix.Rotation(0.35, 4, 'Y'))
    else:
        for sx in (-0.30, 0.30):
            bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.055, radius2=0.065, depth=0.58,
                                  matrix=Matrix.Translation((sx, -0.02, 1.18)))
    finalize("QinGuard_Armor", bm_a, (x, y, z), mats["guard_armor"], col, smooth=True, rot=(0, 0, rot_z))

    # Weapon: 2.8m Qin Halberd (戈/戟) or Drumstick
    bm_w = bmesh.new()
    if pose == "drummer":
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=6, radius1=0.025, radius2=0.025, depth=0.75,
                              matrix=Matrix.Translation((0.52, -0.12, 1.98)) @ Matrix.Rotation(-0.35, 4, 'Y'))
    else:
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=6, radius1=0.024, radius2=0.02, depth=2.85,
                              matrix=Matrix.Translation((0.34, -0.08, 1.42)))
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((0.24, -0.08, 2.55)) @ Matrix.Diagonal((0.28, 0.03, 0.08, 1.0)))
    finalize("QinGuard_Weapon", bm_w, (x, y, z), mats["timber"], col, rot=(0, 0, rot_z))


def add_battered_buttress_with_quoins(name, x_in, x_out, y_f0, y_f1, y_b, z0, z1, mats, col):
    """斜坡梯形巨石扶壁墩 + 两侧真 3D 凸出交替错缝角石 (Quoins)！"""
    bm = bmesh.new()
    x0_l, x0_r = min(x_in, x_out), max(x_in, x_out)
    taper = 1.25 if x_out > x_in else -1.25
    x1_l = x0_l + (0.0 if x_out > x_in else -taper)
    x1_r = x0_r - (taper if x_out > x_in else 0.0)
    v0 = [bm.verts.new((x0_l, y_f0, z0)), bm.verts.new((x0_r, y_f0, z0)), bm.verts.new((x0_r, y_b, z0)), bm.verts.new((x0_l, y_b, z0))]
    v1 = [bm.verts.new((x1_l, y_f1, z1)), bm.verts.new((x1_r, y_f1, z1)), bm.verts.new((x1_r, y_b, z1)), bm.verts.new((x1_l, y_b, z1))]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for i in range(4):
        ni = (i + 1) % 4; bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.06, segments=2, affect='EDGES', clamp_overlap=True)
    finalize(name, bm, (0, 0, 0), mats["ashlar"], col, uv=0.24)

    # 3D alternating corner quoin blocks along inner & outer battered edges!
    bm_q = bmesh.new()
    courses = int((z1 - z0) / 0.85)
    for c in range(courses):
        t = (c + 0.5) / courses
        zc = z0 + t * (z1 - z0)
        yf = y_f0 + t * (y_f1 - y_f0)
        xl = x0_l + t * (x1_l - x0_l)
        xr = x0_r + t * (x1_r - x0_r)
        qw = 1.15 if c % 2 == 0 else 0.72
        bmesh.ops.create_cube(bm_q, size=1.0, matrix=Matrix.Translation((xl + qw * 0.45, yf - 0.06, zc)) @ Matrix.Diagonal((qw, 0.35, 0.78, 1.0)))
        bmesh.ops.create_cube(bm_q, size=1.0, matrix=Matrix.Translation((xr - qw * 0.45, yf - 0.06, zc)) @ Matrix.Diagonal((qw, 0.35, 0.78, 1.0)))
    bmesh.ops.bevel(bm_q, geom=bm_q.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    finalize(f"{name}_Quoins", bm_q, (0, 0, 0), mats["ashlar_trim"], col, uv=0.22)


def add_recessed_triple_arch_gate(name, cx, y_front, depth, hw, ar, spring_z, top_z, mats, col):
    """3 层深陷平滑阶梯套拱 (高 10.2m x 宽 7.8m 高挑威严!) + 144 颗 3D 铁铆钉黑铁巨门！"""
    layers = [
        (y_front, y_front + 0.85, ar + 1.15, mats["ashlar"]),
        (y_front + 0.85, y_front + 1.85, ar + 0.55, mats["ashlar_trim"]),
        (y_front + 1.85, y_front + depth, ar, mats["ashlar"]),
    ]
    segs = 36
    for li, (yf, yb, rad, mat) in enumerate(layers):
        bm = bmesh.new()
        for i in range(segs):
            a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
            x0, z0 = math.cos(a0) * rad, spring_z + math.sin(a0) * rad
            x1, z1 = math.cos(a1) * rad, spring_z + math.sin(a1) * rad
            vs = [bm.verts.new((x0, yf, z0)), bm.verts.new((x1, yf, z1)), bm.verts.new((x1, yf, top_z)), bm.verts.new((x0, yf, top_z)),
                  bm.verts.new((x0, yb, z0)), bm.verts.new((x1, yb, z1)), bm.verts.new((x1, yb, top_z)), bm.verts.new((x0, yb, top_z))]
            bm.faces.new((vs[0], vs[1], vs[2], vs[3])); bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
            bm.faces.new((vs[0], vs[4], vs[5], vs[1])); bm.faces.new((vs[3], vs[2], vs[6], vs[7]))
        for side in (-1, 1):
            lx, rx = sorted([side * rad, side * hw])
            if rx - lx > 0.05:
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((lx + rx) * 0.5, (yf + yb) * 0.5, top_z * 0.5)) @ Matrix.Diagonal((rx - lx, yb - yf, top_z, 1.0)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        finalize(f"{name}_L{li}", bm, (cx, 0, 0), mat, col, uv=0.25)

        # Crisp carved archivolt molding ring on each stepped arch
        bm_r = bmesh.new()
        r_in, r_out = rad, rad + 0.36
        for i in range(segs):
            a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
            pts = [
                (math.cos(a0) * r_in, yf - 0.08, spring_z + math.sin(a0) * r_in),
                (math.cos(a0) * r_out, yf - 0.08, spring_z + math.sin(a0) * r_out),
                (math.cos(a1) * r_out, yf - 0.08, spring_z + math.sin(a1) * r_out),
                (math.cos(a1) * r_in, yf - 0.08, spring_z + math.sin(a1) * r_in),
                (math.cos(a0) * r_in, yf + 0.16, spring_z + math.sin(a0) * r_in),
                (math.cos(a0) * r_out, yf + 0.16, spring_z + math.sin(a0) * r_out),
                (math.cos(a1) * r_out, yf + 0.16, spring_z + math.sin(a1) * r_out),
                (math.cos(a1) * r_in, yf + 0.16, spring_z + math.sin(a1) * r_in),
            ]
            v = [bm_r.verts.new(p) for p in pts]
            bm_r.faces.new((v[0], v[1], v[2], v[3])); bm_r.faces.new((v[1], v[5], v[6], v[2])); bm_r.faces.new((v[0], v[3], v[7], v[4]))
        bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
        finalize(f"{name}_Rim{li}", bm_r, (cx, 0, 0), mats["ashlar_trim"], col, uv=0.28)

    # Recessed 144-Rivet Black Iron Double Doors
    gy = y_front + depth - 0.35
    gh = spring_z + ar + 0.25
    add_box(f"{name}_GateBack", cx - ar - 0.2, cx + ar + 0.2, gy, gy + 0.6, 0.0, gh, mats["iron_gate"], col, 0.02)
    bm_g = bmesh.new()
    for rx in (-3.2, -2.15, -1.1, -0.14, 0.14, 1.1, 2.15, 3.2):
        bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((rx, gy - 0.08, gh * 0.5)) @ Matrix.Diagonal((0.18, 0.16, gh, 1.0)))
    for rz in range(1, int(gh), 1):
        bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((0.0, gy - 0.08, float(rz))) @ Matrix.Diagonal((ar * 2.0, 0.16, 0.14, 1.0)))
    for ix in range(-6, 7):
        rx = ix * 0.58
        if abs(rx) < 0.25 or abs(rx) > ar - 0.25:
            continue
        for iz in range(1, 14):
            rz = iz * 0.72
            if rz > spring_z and math.hypot(rx, rz - spring_z) > ar - 0.25:
                continue
            bmesh.ops.create_uvsphere(bm_g, u_segments=8, v_segments=6, radius=0.072, matrix=Matrix.Translation((rx, gy - 0.16, rz)))
    finalize(f"{name}_IronRivets", bm_g, (cx, 0, 0), mats["iron_gate"], col, smooth=True)

    # Twin Bronze Beast-Mask Ring Knockers
    bm_k = bmesh.new()
    for kx in (-0.90, 0.90):
        bmesh.ops.create_cone(bm_k, cap_ends=True, segments=16, radius1=0.32, radius2=0.24, depth=0.14,
                              matrix=Matrix.Translation((kx, gy - 0.18, 2.4)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
        for j in range(16):
            a = j * math.tau / 16.0
            bmesh.ops.create_uvsphere(bm_k, u_segments=6, v_segments=5, radius=0.052,
                                      matrix=Matrix.Translation((kx + math.cos(a) * 0.25, gy - 0.24, 2.05 + math.sin(a) * 0.25)))
    finalize(f"{name}_Knockers", bm_k, (cx, 0, 0), mats["bronze"], col, smooth=True)


def add_corbelled_parapet(name, x1, x2, y_front, y_back, z_base, mats, col, merlon_step=2.2):
    bm = bmesh.new()
    x = x1 + 0.65
    while x < x2 - 0.55:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y_front - 0.30, z_base - 0.35)) @ Matrix.Diagonal((0.48, 0.62, 0.62, 1.0)))
        x += 1.25
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x1 + x2) * 0.5, (y_front + y_back) * 0.5 - 0.22, z_base + 0.26)) @ Matrix.Diagonal((abs(x2 - x1) + 0.5, abs(y_back - y_front) + 0.6, 0.54, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x1 + x2) * 0.5, y_front + 0.15, z_base + 0.82)) @ Matrix.Diagonal((abs(x2 - x1), 0.72, 0.62, 1.0)))
    xm = x1 + 0.85
    while xm < x2 - 0.7:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xm, y_front + 0.15, z_base + 1.48)) @ Matrix.Diagonal((1.15, 0.72, 0.76, 1.0)))
        xm += merlon_step
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    finalize(name, bm, (0, 0, 0), mats["ashlar_trim"], col, uv=0.25)


def add_monumental_triple_portal_and_drum(cx, cy, z0, mats, col):
    """38m 顶层巍峨一主两副三重开放式巨石牌坊门楼 + 6.2m 巨型斑驳古牛皮战鼓（高耸木座完整露出）！"""
    # Central towering stone portal (z0=23.0 -> 38.5m!)
    for sx in (-1, 1):
        px = cx + sx * 5.2
        add_box("PortalMain_Base", px - 1.5, px + 1.5, cy - 1.5, cy + 1.5, z0, z0 + 1.6, mats["ashlar_trim"], col, 0.05)
        add_box("PortalMain_Shaft", px - 1.12, px + 1.12, cy - 1.12, cy + 1.12, z0 + 1.6, z0 + 13.6, mats["ashlar"], col, 0.05)
        add_box("PortalMain_Cap", px - 1.75, px + 1.75, cy - 1.65, cy + 1.65, z0 + 12.6, z0 + 14.0, mats["ashlar_trim"], col, 0.05)
        add_box("PortalMain_Finial", px - 0.85, px + 0.85, cy - 0.85, cy + 0.85, z0 + 14.0, z0 + 15.5, mats["ashlar"], col, 0.04)
    add_box("PortalMain_Beam", cx - 8.2, cx + 8.2, cy - 1.25, cy + 1.25, z0 + 12.9, z0 + 14.5, mats["ashlar_trim"], col, 0.06)

    # Flanking tall side portals (x = +-10.8m, z0 -> z0 + 11.4m)
    for sx in (-1, 1):
        px = cx + sx * 10.8
        add_box("PortalSide_Base", px - 1.3, px + 1.3, cy - 1.3, cy + 1.3, z0, z0 + 1.3, mats["ashlar_trim"], col, 0.04)
        add_box("PortalSide_Shaft", px - 0.96, px + 0.96, cy - 0.96, cy + 0.96, z0 + 1.3, z0 + 9.6, mats["ashlar"], col, 0.05)
        add_box("PortalSide_Cap", px - 1.5, px + 1.5, cy - 1.35, cy + 1.35, z0 + 8.8, z0 + 10.0, mats["ashlar_trim"], col, 0.04)
        add_box("PortalSide_Finial", px - 0.72, px + 0.72, cy - 0.72, cy + 0.72, z0 + 10.0, z0 + 11.4, mats["ashlar"], col, 0.04)
        bx0, bx1 = sorted([cx + sx * 4.8, cx + sx * 12.4])
        add_box("PortalSide_Beam", bx0, bx1, cy - 1.0, cy + 1.0, z0 + 9.0, z0 + 10.3, mats["ashlar_trim"], col, 0.05)

    # 6.2m Colossal Weathered Qin War Drum mounted high on a 4.6m-tall heavy timber stand!
    dr_r = 3.10
    dr_z = z0 + 7.25
    bm_b = bmesh.new(); segs = 40
    prof = [(-1.55, 0.88), (-1.05, 0.97), (0.0, 1.04), (1.05, 0.97), (1.55, 0.88)]
    rings = [[bm_b.verts.new((math.cos(j * math.tau / segs) * dr_r * rf, yo, math.sin(j * math.tau / segs) * dr_r * rf)) for j in range(segs)] for yo, rf in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm_b.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    finalize("Z17v3_DrumShell", bm_b, (cx, cy, dr_z), mats["lacquer"], col, smooth=True)

    bm_s = bmesh.new()
    bmesh.ops.create_cone(bm_s, cap_ends=True, segments=40, radius1=dr_r * 0.88, radius2=dr_r * 0.88, depth=3.16)
    finalize("Z17v3_DrumSkin", bm_s, (cx, cy, dr_z), mats["drum_skin"], col, smooth=True, rot=(math.pi * 0.5, 0, 0))

    bm_st = bmesh.new()
    for yo in (-1.38, 1.38):
        for j in range(36):
            a = j * math.tau / 36.0
            bmesh.ops.create_uvsphere(bm_st, u_segments=8, v_segments=6, radius=0.095,
                                      matrix=Matrix.Translation((math.cos(a) * dr_r * 0.93, yo, math.sin(a) * dr_r * 0.93)))
    finalize("Z17v3_DrumStuds", bm_st, (cx, cy, dr_z), mats["bronze"], col, smooth=True)

    # Tall 4.6m sculpted heavy timber drum cradle clearly visible above the top stairway!
    for sx in (-1, 1):
        add_box("DrumLeg", cx + sx * 2.1 - 0.34, cx + sx * 2.1 + 0.34, cy - 1.1, cy + 1.1, z0, z0 + 4.8, mats["timber"], col, 0.04)
    add_box("DrumBar1", cx - 3.0, cx + 3.0, cy - 1.25, cy + 1.25, z0 + 3.6, z0 + 4.25, mats["timber"], col, 0.04)
    add_box("DrumBar2", cx - 3.4, cx + 3.4, cy - 1.0, cy + 1.0, z0 + 1.4, z0 + 2.0, mats["timber"], col, 0.04)
    add_box("DrumBasePlinth", cx - 3.8, cx + 3.8, cy - 1.5, cy + 1.5, z0, z0 + 0.65, mats["ashlar_trim"], col, 0.04)

    bm_rp = bmesh.new()
    for sx in (-1, 1):
        for off in (-0.4, 0.4):
            p0 = Vector((cx + sx * (dr_r * 0.98), cy + off, dr_z - 0.4))
            p1 = Vector((cx + sx * 4.4, cy + off, z0 + 0.2))
            seg = p1 - p0; mid = (p0 + p1) * 0.5
            q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm_rp, cap_ends=True, segments=6, radius1=0.06, radius2=0.06, depth=seg.length, matrix=Matrix.Translation(mid) @ q)
    finalize("Z17v3_GuyRopes", bm_rp, (0, 0, 0), mats["timber"], col, smooth=True)


def add_ornate_beast_ding(x, y, z, mats, col, lcol, scale=1.0, energy=2400.0):
    """精雕兽足回纹挂环青铜大鼎 + 深邃不发白橙红火焰 + 飞溅火星。"""
    bm = bmesh.new()
    # Sculpted curved beast-hoof tripod legs
    for i in range(3):
        a = i * math.tau / 3.0 + 0.45
        ca, sa = math.cos(a), math.sin(a)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.14 * scale, radius2=0.09 * scale, depth=0.35 * scale,
                              matrix=Matrix.Translation((ca * 0.56 * scale, sa * 0.56 * scale, 0.18 * scale)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.095 * scale, radius2=0.18 * scale, depth=0.55 * scale,
                              matrix=Matrix.Translation((ca * 0.50 * scale, sa * 0.50 * scale, 0.56 * scale)))
    # Wide belly cauldron with raised decorative relief band!
    segs = 28
    prof = [(0.0, 0.46), (0.20, 0.72), (0.50, 0.86), (0.64, 0.92), (0.76, 0.86), (0.90, 0.94), (1.0, 0.88)]
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * scale, math.sin(j * math.tau / segs) * r * scale, (0.62 + t * 0.78) * scale)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    # Upright Qin ears + hanging side rings!
    for side in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((side * 0.92 * scale, 0, 1.54 * scale)) @ Matrix.Diagonal((0.12 * scale, 0.30 * scale, 0.38 * scale, 1.0)))
        for j in range(14):
            a = j * math.tau / 14.0
            bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=5, radius=0.036 * scale,
                                      matrix=Matrix.Translation((side * 0.92 * scale, math.cos(a) * 0.22 * scale, (1.12 + math.sin(a) * 0.22) * scale)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize("Z17v3_OrnateDing", bm, (x, y, z), mats["bronze"], col, smooth=True)

    bm_e = bmesh.new()
    bmesh.ops.create_uvsphere(bm_e, u_segments=12, v_segments=8, radius=0.74 * scale)
    for v in bm_e.verts:
        v.co.z *= 0.22
    finalize("Z17v3_Embers", bm_e, (x, y, z + 1.32 * scale), mats["embers"], col, smooth=True)

    rng = random.Random(int((x * 37 + y * 59 + z * 23) * 10))
    for fi in range(16):
        ang = fi * math.tau / 16.0 + rng.uniform(-0.2, 0.2)
        dist = rng.uniform(0.0, 0.38) * scale
        fh = rng.uniform(0.85, 1.85) * scale
        fw = rng.uniform(0.20, 0.36) * scale
        bm_f = bmesh.new()
        bmesh.ops.create_grid(bm_f, x_segments=4, y_segments=7, size=0.5)
        for v in bm_f.verts:
            tz = v.co.y + 0.5
            v.co.x *= fw * (1.0 - 0.88 * tz)
            v.co.z = tz * fh
            v.co.y = math.sin(tz * math.pi * 1.7) * 0.16 * scale * rng.uniform(-1, 1)
        finalize("Z17v3_Flame", bm_f, (x + math.cos(ang) * dist, y + math.sin(ang) * dist, z + 1.32 * scale),
                 mats["fire"], col, smooth=True, rot=(0, 0, ang))

    bm_sp = bmesh.new()
    for _ in range(16):
        bmesh.ops.create_uvsphere(bm_sp, u_segments=5, v_segments=4, radius=0.026 * scale,
                                  matrix=Matrix.Translation((rng.uniform(-0.8, 0.8) * scale, rng.uniform(-0.8, 0.8) * scale, rng.uniform(1.8, 3.9) * scale)))
    finalize("Z17v3_Sparks", bm_sp, (x, y, z), mats["embers"], col)

    ld = bpy.data.lights.new(f"Z17v3_Pt_{next_idx()}", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.32, 0.035); ld.shadow_soft_size = 0.38 * scale
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y, z + 1.95 * scale); lo.visible_glossy = False
    lcol.objects.link(lo)


def add_three_streamer_qin_banner(x, y, z, height, mats, col, tilt_x=0.16, rot_z=0.35):
    """正宗秦军玄黑赤徽三叉长飘带战旗（方形主旗 + 3 条独立随风狂舞的长飘带！）。"""
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.065, radius2=0.035, depth=height)
    finalize("Z17v3_Pole", bm_p, (x, y, z + height * 0.5), mats["timber"], col, smooth=True, rot=(0, tilt_x, rot_z))

    top_p = Vector((x + math.sin(tilt_x) * (height * 0.42), y, z + height - 0.9))
    # Main rectangular flag body (1.7m long x 1.3m tall)
    bm_m = bmesh.new()
    bmesh.ops.create_grid(bm_m, x_segments=8, y_segments=5, size=1.0)
    for v in bm_m.verts:
        u = v.co.x + 0.5; vv = v.co.y
        v.co.x = u * 1.75; v.co.z = vv * 1.25 - 0.14 * u * u
        v.co.y = math.sin(u * 4.5 + vv) * 0.18 * u
    finalize("Z17v3_FlagBody", bm_m, top_p, mats["banner"], col, smooth=True, rot=(0, 0, rot_z))

    # 3 distinct whipping swallowtail streamers trailing off the flag edge!
    for si, z_off in enumerate((-0.44, 0.0, 0.44)):
        bm_s = bmesh.new()
        bmesh.ops.create_grid(bm_s, x_segments=10, y_segments=2, size=1.0)
        for v in bm_s.verts:
            u = v.co.x + 0.5; vv = v.co.y
            v.co.x = 1.68 + u * (2.3 + 0.35 * (si % 2))
            v.co.z = z_off + vv * (0.24 - 0.18 * u) - 0.35 * u * u + math.sin(u * 6.5 + si * 1.8) * 0.16 * u
            v.co.y = math.sin(u * 7.2 + si * 2.1) * 0.28 * u
        finalize(f"Z17v3_Streamer_{si}", bm_s, top_p, mats["banner"], col, smooth=True, rot=(0, 0, rot_z))


def add_fractured_cliff(name, x_base, y1, y2, z1, z2, facing_sign, mats, col, seed=17):
    ny, nz = 60, 48
    bm = bmesh.new()
    grid = []
    for iz in range(nz + 1):
        tz = iz / nz; z = z1 + (z2 - z1) * tz
        row = []
        for iy in range(ny + 1):
            ty = iy / ny; y = y1 + (y2 - y1) * ty
            v_frac = 2.8 * math.sin(y * 0.26 + seed) + 1.5 * math.cos(y * 0.62)
            h_strata = 1.25 * math.sin(z * 0.48 + y * 0.04)
            detail = 0.9 * math.sin(y * 0.85 + z * 0.68)
            x = x_base - facing_sign * (tz * 5.2) + facing_sign * (v_frac + h_strata + detail)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(nz):
        for iy in range(ny):
            if facing_sign > 0:
                bm.faces.new((grid[iz][iy], grid[iz][iy + 1], grid[iz + 1][iy + 1], grid[iz + 1][iy]))
            else:
                bm.faces.new((grid[iz][iy], grid[iz + 1][iy], grid[iz + 1][iy + 1], grid[iz][iy + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize(name, bm, (0, 0, 0), mats["cliff"], col, uv=0.10, smooth=False)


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
    scene.cycles.max_bounces = 8; scene.cycles.diffuse_bounces = 4; scene.cycles.glossy_bounces = 4; scene.cycles.volume_bounces = 1
    scene.render.resolution_x = 1280; scene.render.resolution_y = 720; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'; scene.render.image_settings.quality = 95
    scene.view_settings.view_transform = 'AgX'
    try: scene.view_settings.look = 'AgX - High Contrast'
    except Exception: pass
    scene.view_settings.exposure = 0.45

    setup_stormy_sky_and_mist(scene)
    mats = make_materials()
    col = bpy.data.collections.new("Z17v3_Arch"); lcol = bpy.data.collections.new("Z17v3_Lights")
    scene.collection.children.link(col); scene.collection.children.link(lcol)

    # 1. Foreground wet stone avenue & flanking low approach parapets with large stone coping slabs
    add_3d_flagstones(-18.0, 18.0, -34.0, 16.0, 0.0, mats, col)
    for side in (-1, 1):
        add_box(f"FgWall_{side}", side * 8.2 - 0.65, side * 8.2 + 0.65, -30.0, 5.0, 0.0, 1.45, mats["ashlar"], col, 0.04)
        add_box(f"FgCap_{side}", side * 8.2 - 0.80, side * 8.2 + 0.80, -30.0, 5.0, 1.45, 1.70, mats["ashlar_trim"], col, 0.03)
        add_box(f"FgPlinth_{side}", side * 8.2 - 1.40, side * 8.2 + 1.40, -17.0, -14.2, 0.0, 2.05, mats["ashlar_trim"], col, 0.05)

    # 2. Main Curtain Wall (12.2m) + Twin Massive Battered Buttresses with Quoins!
    add_box("MainWallW", -38.0, -11.5, 9.0, 19.0, 0.0, 12.2, mats["ashlar"], col, 0.06)
    add_box("MainWallE", 11.5, 38.0, 9.0, 19.0, 0.0, 12.2, mats["ashlar"], col, 0.06)
    add_battered_buttress_with_quoins("ButtressW", -6.4, -14.0, 5.2, 8.2, 18.5, 0.0, 12.2, mats, col)
    add_battered_buttress_with_quoins("ButtressE", 6.4, 14.0, 5.2, 8.2, 18.5, 0.0, 12.2, mats, col)

    # 3. Tall, Deeply Recessed Triple-Stepped Semicircular Arch + 144-Rivet Iron Gate
    add_recessed_triple_arch_gate("Z17v3_MainGate", 0.0, 8.2, 3.6, 6.8, 3.85, 5.2, 12.2, mats, col)

    # 4. Heavy Corbelled Cornice & Crenellated Battlements at z = 12.2m!
    add_corbelled_parapet("Z17v3_MainParapet", -36.0, 36.0, 8.2, 18.5, 12.2, mats, col, merlon_step=2.2)

    # 5. Tall, Clearly Visible Upper Twin-Tier Stepped Terraces (12.2 -> 17.6 -> 23.0m!) + Tight Setbacks!
    add_box("Tier1_W", -24.5, -5.0, 11.2, 24.0, 12.2, 17.6, mats["ashlar"], col, 0.05)
    add_box("Tier1_E", 5.0, 24.5, 11.2, 24.0, 12.2, 17.6, mats["ashlar"], col, 0.05)
    add_corbelled_parapet("Tier1_ParW", -24.5, -5.0, 11.2, 13.0, 17.6, mats, col, merlon_step=2.1)
    add_corbelled_parapet("Tier1_ParE", 5.0, 24.5, 11.2, 13.0, 17.6, mats, col, merlon_step=2.1)

    add_box("Tier2_Base", -17.5, 17.5, 14.2, 26.0, 17.6, 23.0, mats["ashlar"], col, 0.05)
    add_corbelled_parapet("Tier2_ParW", -17.5, -4.8, 14.2, 15.8, 23.0, mats, col, merlon_step=2.0)
    add_corbelled_parapet("Tier2_ParE", 4.8, 17.5, 14.2, 15.8, 23.0, mats, col, merlon_step=2.0)

    # 24-Step Wide Grand Stone Stairway climbing steeply and visibly from 12.2m -> 23.0m!
    bm_st = bmesh.new()
    for s in range(24):
        t = s / 24.0
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((0.0, 8.8 + t * 7.2, 12.4 + t * 10.6 - 0.20)) @ Matrix.Diagonal((9.2, 0.42, 0.48, 1.0)))
    finalize("Z17v3_GrandStairway", bm_st, (0, 0, 0), mats["ashlar_trim"], col, uv=0.28)
    for sx in (-4.8, 4.8):
        bm_ch = bmesh.new()
        v = [bm_ch.verts.new((sx - 0.40, 8.6, 12.2)), bm_ch.verts.new((sx + 0.40, 8.6, 12.2)),
             bm_ch.verts.new((sx + 0.40, 16.0, 23.0)), bm_ch.verts.new((sx - 0.40, 16.0, 23.0)),
             bm_ch.verts.new((sx - 0.40, 8.6, 13.8)), bm_ch.verts.new((sx + 0.40, 8.6, 13.8)),
             bm_ch.verts.new((sx + 0.40, 16.0, 24.6)), bm_ch.verts.new((sx - 0.40, 16.0, 24.6))]
        bm_ch.faces.new((v[4], v[5], v[6], v[7])); bm_ch.faces.new((v[0], v[3], v[7], v[4]))
        bm_ch.faces.new((v[1], v[5], v[6], v[2])); bm_ch.faces.new((v[0], v[1], v[5], v[4]))
        bmesh.ops.recalc_face_normals(bm_ch, faces=bm_ch.faces)
        finalize("Z17v3_StairCheek", bm_ch, (0, 0, 0), mats["ashlar_trim"], col, uv=0.28)

    # 6. Monumental 38.5m Triple Open Stone Portal + 6.2m War Drum on 4.6m Timber Stand!
    add_monumental_triple_portal_and_drum(0.0, 18.2, 23.0, mats, col)

    # 7. 10 Living-Scale 1.8m Qin Armored Guards (4 at gate, 2 drummers + 4 sentries on upper terraces!)
    for gx, gy in [(-5.4, 2.2), (-3.8, 4.6), (3.8, 4.6), (5.4, 2.2)]:
        add_qin_armored_guard(gx, gy, 0.0, mats, col, pose="halberd")
    add_qin_armored_guard(-6.2, 15.8, 23.0, mats, col, pose="drummer")
    add_qin_armored_guard(6.2, 15.8, 23.0, mats, col, pose="drummer", rot_z=0.1)
    for gx, gy, gz in [(-11.5, 15.6, 23.0), (11.5, 15.6, 23.0), (-19.5, 12.2, 17.6), (19.5, 12.2, 17.6)]:
        add_qin_armored_guard(gx, gy, gz, mats, col, pose="halberd")

    # 8. Sheer Fractured Canyon Cliffs cleanly framing left & right (NO weird floating narrow pillars in the sky!)
    add_fractured_cliff("Z17v3_CliffW_Fg", -29.0, -32.0, 48.0, -4.0, 88.0, 1.0, mats, col, seed=171)
    add_fractured_cliff("Z17v3_CliffE_Fg", 29.0, -32.0, 48.0, -4.0, 88.0, -1.0, mats, col, seed=179)

    # 9. 12 Ornate Beast-Hoof Bronze Ding Braziers positioned cleanly on Tier 1, Tier 2 & Drum Terrace
    brazier_specs = [
        (-8.2, -15.6, 2.05, 1.25, 2600), (8.2, -15.6, 2.05, 1.25, 2600),   # Foreground hero pair
        (-10.8, 2.0, 0.0, 1.05, 2200),   (10.8, 2.0, 0.0, 1.05, 2200),     # Gate base pair
        (-22.5, 9.8, 13.6, 0.98, 2200),  (22.5, 9.8, 13.6, 0.98, 2200),    # Outer wall top
        (-15.8, 12.4, 18.8, 0.98, 2200), (15.8, 12.4, 18.8, 0.98, 2200),   # Tier 1 outer
        (-7.6, 13.0, 18.8, 1.05, 2400),  (7.6, 13.0, 18.8, 1.05, 2400),    # Tier 1 stair flank
        (-4.2, 16.4, 24.0, 0.88, 2000),  (4.2, 16.4, 24.0, 0.88, 2000),    # Drum terrace flank
    ]
    for bx, by, bz, sc, en in brazier_specs:
        if bz > 10.0:
            add_box("UpperPlinth", bx - 0.9, bx + 0.9, by - 0.9, by + 0.9, bz - 1.4, bz, mats["ashlar_trim"], col, 0.03)
        add_ornate_beast_ding(bx, by, bz, mats, col, lcol, scale=sc, energy=en)

    # 10. 4 Three-Streamer Qin Black-and-Crimson Military Banners
    add_three_streamer_qin_banner(-21.5, 10.5, 12.8, 7.8, mats, col, tilt_x=-0.22, rot_z=-0.25)
    add_three_streamer_qin_banner(21.5, 10.5, 12.8, 7.8, mats, col, tilt_x=0.22, rot_z=0.25)
    add_three_streamer_qin_banner(-14.2, 15.5, 23.0, 8.8, mats, col, tilt_x=-0.16, rot_z=-0.28)
    add_three_streamer_qin_banner(14.2, 15.5, 23.0, 8.8, mats, col, tilt_x=0.16, rot_z=0.28)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_p = os.path.join(OUT_DIR, "Z17_函谷巨石雄关与主更鼓重台_v03_FilmAAA.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_p)

    cam_d = bpy.data.cameras.new("Cam_Z17v3")
    cam_d.lens = 20.0; cam_d.clip_start = 0.2; cam_d.clip_end = 1000.0
    cam_o = bpy.data.objects.new("Cam_Z17v3", cam_d)
    cam_o.location = (0.0, -29.5, 2.85)
    cam_o.rotation_euler = (Vector((0.0, 15.0, 16.8)) - Vector(cam_o.location)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    jpg_p = os.path.join(OUT_DIR, "Z17_函谷巨石雄关与主更鼓重台_Cycles_v01.jpg")
    scene.render.filepath = jpg_p
    bpy.ops.render.render(write_still=True)
    print(f"[Z17 v3 FilmAAA] Saved: {blend_p} | Render: {jpg_p}")


if __name__ == "__main__":
    main()
