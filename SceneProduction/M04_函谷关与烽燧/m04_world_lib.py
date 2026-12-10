# -*- coding: utf-8 -*-
"""
M04 函谷关与烽燧 (v02 史诗级 460m x 560m x 85m S型蜿蜒崤函深谷母地形与公共库)
- 世界尺度：X ∈ [-230, +230] (460m), Y ∈ [-60, +500] (560m), Z ∈ [-12, +73] (85m 自然高差)
- 外围连绵远山：1200m x 1400m 秦岭崤函群山剪影
- 严格 1.8m 真实人高比例尺 + 纯正秦代法家平顶重台高阙与夯土包石烽燧美学
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

TEX_AAA = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"
OUT_ROOT = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"

_OBJ_IDX = 0


def next_idx():
    global _OBJ_IDX
    _OBJ_IDX += 1
    return _OBJ_IDX


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)
    return path


def load_img(path, colorspace='sRGB'):
    if not path or not os.path.isfile(path):
        return None
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def _smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


# ==============================================================================
# 1. S 型蜿蜒崤函古道中轴函数 & 460m x 560m x 85m 连续峡谷高程场
# ==============================================================================
def canyon_axis_x(y):
    """真实的 S 型蜿蜒深谷中轴线：峰回路转、三道关隘错落转折，绝不一眼望穿。"""
    # 南口偏西 (-24m) -> 中段传声双阙折向东 (+28m) -> 核心大瓮城与主雄关折回西 (-14m) -> 关北微东 (+14m)
    s1 = -24.0 * math.exp(-((y + 20.0) / 85.0) ** 2)
    s2 = 30.0 * math.exp(-((y - 185.0) / 88.0) ** 2)
    s3 = -18.0 * math.exp(-((y - 355.0) / 82.0) ** 2)
    s4 = 16.0 * _smoothstep(415.0, 495.0, y)
    return s1 + s2 + s3 + s4


def canyon_axis_angle(y):
    """返回古道在 Y 处的切线偏角（弧度），用于让建筑与关墙顺谷势自然旋转贴合。"""
    dx = canyon_axis_x(y + 1.0) - canyon_axis_x(y - 1.0)
    return -math.atan2(dx, 2.0)


def canyon_height(x, y):
    """460m x 560m x 85m 刀劈斧削 75°~82° 分层青岩绝壁峡谷 + 深切寒涧河槽高程场 Z(x, y)。"""
    ax = canyon_axis_x(y)
    dx = x - ax
    adx = abs(dx)

    # 谷底半宽：古道段窄险(12m)，传声双阙/大瓮城自然拓宽(24~36m)
    half_floor = 12.5
    half_floor += 14.0 * math.exp(-((y + 18.0) / 40.0) ** 2)    # Z01 秦驿大营
    half_floor += 15.0 * math.exp(-((y - 195.0) / 42.0) ** 2)   # Z05 传声双阙谷坪
    half_floor += 23.0 * math.exp(-((y - 315.0) / 46.0) ** 2)   # Z15 大瓮城校场
    half_floor += 11.0 * math.exp(-((y - 380.0) / 34.0) ** 2)   # Z17 主雄关基座
    half_floor += 28.0 * _smoothstep(438.0, 500.0, y)           # Z25 关外秦川开阔

    # 谷底自然纵坡
    floor_z = 0.0
    floor_z += 9.5 * (1.0 - _smoothstep(-18.0, 42.0, y))
    floor_z += 2.0 * _smoothstep(245.0, 315.0, y)
    floor_z += 8.5 * _smoothstep(405.0, 442.0, y)
    floor_z += 3.5 * _smoothstep(455.0, 500.0, y)

    # 谷底偏西深切寒涧河道沟槽 (-4.5m ~ -6.5m，贯穿南口至中段多孔桥，Z02/Z04/Z08!)
    stream_x = ax - 10.5 - 3.0 * math.sin(y * 0.025)
    stream_d = abs(x - stream_x)
    stream_mask = (1.0 - _smoothstep(3.5, 9.5, stream_d)) * _smoothstep(18.0, 55.0, y) * (1.0 - _smoothstep(245.0, 285.0, y))
    floor_z -= 5.2 * stream_mask

    # 75°~82° 刀劈斧削青岩绝壁：水平仅 28~34m 急剧攀升 44~58m，顶部再展为苍茫山脊！
    if dx < 0:
        cliff_h = 42.0 + 11.0 * _smoothstep(130.0, 390.0, y)
        # 陡峭绝壁主升段 (仅 28m 水平跨度!)
        cliff_t = _smoothstep(half_floor, half_floor + 28.0, adx)
        # 崖顶后方高原山脊起伏
        outer_t = _smoothstep(half_floor + 28.0, 225.0, adx)
        z = floor_z + cliff_t * cliff_h + outer_t * 16.0
    else:
        cliff_h = 46.0 + 14.0 * _smoothstep(150.0, 415.0, y)
        cliff_t = _smoothstep(half_floor, half_floor + 32.0, adx)
        outer_t = _smoothstep(half_floor + 32.0, 225.0, adx)
        z = floor_z + cliff_t * cliff_h + outer_t * 18.0
        # 东北最高主烽燧峰巅 Z23 (+142, +415) 巍峨隆起至 +62m 基座
        z += 11.0 * math.exp(-(((x - 142.0) / 46.0) ** 2 + ((y - 415.0) / 46.0) ** 2))
        # 东崖 Z19 瀑布岩隙凹槽 (X≈82, Y≈305)
        wf_d = math.hypot((x - 76.0) / 14.0, (y - 295.0) / 14.0)
        if wf_d < 1.3:
            z -= 9.5 * (1.0 - _smoothstep(0.3, 1.3, wf_d))

    # 地质分层岩阶 + 嶙峋劈裂岩理（还原概念图垂直裂隙与阶梯青岩！）
    wall_mask = _smoothstep(half_floor + 1.5, half_floor + 12.0, adx)
    strata = 1.65 * math.sin(z * 0.55)
    crags = (
        4.4 * math.sin(x * 0.048 + y * 0.036)
        + 2.6 * math.cos(x * 0.11 - y * 0.082)
        + 1.3 * math.sin(x * 0.24 + y * 0.19)
    )
    z += (strata + crags) * wall_mask

    # 关键关隘与烽台基底精准整平
    flatten = [
        (canyon_axis_x(-18.0), -18.0, 24.0, 20.0, 9.5),       # Z01 秦驿大营
        (canyon_axis_x(195.0), 195.0, 26.0, 24.0, 0.0),       # Z05 传声双阙谷坪
        (canyon_axis_x(315.0), 315.0, 35.0, 28.0, 2.0),       # Z15 大瓮城
        (canyon_axis_x(380.0), 380.0, 28.0, 18.0, 2.0),       # Z17 主更鼓雄关
        (-102.0, 388.0, 15.0, 15.0, 48.0),                    # Z14 西脊副烽
        (-148.0, 352.0, 15.0, 15.0, 44.0),                    # Z13 西巨号台
        (106.0, 385.0, 15.0, 14.0, 52.0),                     # Z22 东柴草台
        (142.0, 415.0, 17.0, 17.0, 62.0),                     # Z23 东巅最高主烽燧
    ]
    for fx, fy, rx, ry, fz in flatten:
        d = math.sqrt(((x - fx) / rx) ** 2 + ((y - fy) / ry) ** 2)
        if d < 1.45:
            w = 1.0 - _smoothstep(0.68, 1.45, d)
            z = z * (1.0 - w) + fz * w
    return z


# ==============================================================================
# 2. 几何与 UV 工具
# ==============================================================================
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
    if mat is not None:
        obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.05, uv=0.20, rot=(0, 0, 0)):
    cx, cy, cz = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    if min(sx, sy, sz) < 0.01:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    if bevel > 0.004 and min(sx, sy, sz) > bevel * 2.5:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    return finalize(name, bm, (cx, cy, cz), mat, col, uv=uv, rot=rot)


# ==============================================================================
# 3. 3A 2K 实拍 PBR 材质库 (含悬崖黑松、秦军黑旗与营帐布料)
# ==============================================================================
def _make_2k_pbr_stone(name, subdir, uv_scale=0.5, tint_rgb=(0.54, 0.72, 0.84), val=0.50, sat=0.32, rough_min=0.38, rough_max=0.88, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.50
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08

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

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.78
    tint.inputs[7].default_value = (tint_rgb[0], tint_rgb[1], tint_rgb[2], 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.045
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30
    cr.color_ramp.elements[0].color = (0.56, 0.62, 0.66, 1.0)
    cr.color_ramp.elements[1].position = 0.76
    cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = 'RGBA'
    mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = 0.68
    nt.links.new(tint.outputs[2], mix_w.inputs[6])
    nt.links.new(cr.outputs["Color"], mix_w.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 3.2
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.75
    nt.links.new(mix_w.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = rough_min
    rm_r.inputs["To Max"].default_value = rough_max
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.0
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.45
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_m04_materials():
    mats = {}
    mats["qin_ashlar"] = _make_2k_pbr_stone(
        "M04_QinAshlar", "defense_wall", uv_scale=0.55,
        tint_rgb=(0.54, 0.72, 0.84), val=0.54, sat=0.28, rough_min=0.40, rough_max=0.86
    )
    mats["qin_brick"] = _make_2k_pbr_stone(
        "M04_QinBrick", "castle_brick_07", uv_scale=0.60,
        tint_rgb=(0.64, 0.68, 0.72), val=0.46, sat=0.26, rough_min=0.48, rough_max=0.90
    )
    mats["wet_flagstone"] = _make_2k_pbr_stone(
        "M04_WetFlagstone", "monastery_stone_floor", uv_scale=0.52,
        tint_rgb=(0.50, 0.68, 0.78), val=0.44, sat=0.30, rough_min=0.14, rough_max=0.68, coat=0.58
    )
    mats["canyon_cliff"] = _make_2k_pbr_stone(
        "M04_CanyonCliff", "lichen_rock", uv_scale=0.14,
        tint_rgb=(0.46, 0.60, 0.66), val=0.36, sat=0.40, rough_min=0.58, rough_max=0.96
    )

    def _simple(name, col, metal=0.0, rough=0.7):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        return m

    mats["bronze_patina"] = _simple("M04_BronzePatina", (0.14, 0.32, 0.26), metal=0.82, rough=0.40)
    mats["bronze_dark"] = _simple("M04_BronzeDark", (0.08, 0.075, 0.068), metal=0.90, rough=0.34)
    mats["heavy_timber"] = _simple("M04_HeavyTimber", (0.10, 0.068, 0.045), metal=0.0, rough=0.82)
    mats["drum_skin"] = _simple("M04_DrumSkin", (0.50, 0.37, 0.21), metal=0.0, rough=0.65)
    mats["shallow_water"] = _simple("M04_ShallowWater", (0.03, 0.09, 0.12), metal=0.0, rough=0.05)
    mats["pine_foliage"] = _simple("M04_PineFoliage", (0.045, 0.088, 0.065), metal=0.0, rough=0.88)
    mats["qin_banner"] = _simple("M04_QinBanner", (0.18, 0.035, 0.030), metal=0.0, rough=0.82)
    mats["qin_tent"] = _simple("M04_QinTent", (0.19, 0.18, 0.16), metal=0.0, rough=0.90)

    mf = bpy.data.materials.new("M04_BeaconFire")
    mf.use_nodes = True
    nt = mf.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.34, 0.03, 1.0)
    em.inputs["Strength"].default_value = 22.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["beacon_fire"] = mf
    return mats


# ==============================================================================
# 4. Cycles OptiX & 冷青暮雨峡谷天光 + 有限高度峡谷雾域
# ==============================================================================
def setup_cycles_optix(scene, width=1280, height=720, samples=128):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type in ('OPTIX', 'CUDA'))
    except Exception:
        pass
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPTIX'
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.volume_bounces = 1
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 94
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.12


def setup_canyon_twilight_world(scene, fog_density=0.00055):
    world = bpy.data.worlds.new("M04_QinTwilightWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.07, 0.17, 0.27, 1.0)
    e1 = cr.color_ramp.elements.new(0.22)
    e1.color = (0.15, 0.31, 0.45, 1.0)
    cr.color_ramp.elements[2].position = 0.72
    cr.color_ramp.elements[2].color = (0.03, 0.08, 0.15, 1.0)
    nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])

    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 2.2
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if fog_density > 0.0:
        bm_fog = bmesh.new()
        bmesh.ops.create_cube(bm_fog, size=1.0, matrix=Matrix.Diagonal((540.0, 640.0, 95.0, 1.0)))
        mfog = bpy.data.materials.new("M04_CanyonMistVolume")
        mfog.use_nodes = True
        fnt = mfog.node_tree
        fnt.nodes.clear()
        fout = fnt.nodes.new("ShaderNodeOutputMaterial")
        pvol = fnt.nodes.new("ShaderNodeVolumeScatter")
        pvol.inputs["Color"].default_value = (0.48, 0.74, 0.92, 1.0)
        pvol.inputs["Density"].default_value = fog_density
        pvol.inputs["Anisotropy"].default_value = 0.58
        fnt.links.new(pvol.outputs["Volume"], fout.inputs["Volume"])
        finalize("M04_CanyonMistDomain", bm_fog, (0.0, 220.0, 36.0), mfog, scene.collection)

    sun_d = bpy.data.lights.new("M04_TwilightKeySun", type='SUN')
    sun_d.energy = 5.4
    sun_d.color = (0.58, 0.82, 1.0)
    sun_d.angle = math.radians(4.0)
    sun_o = bpy.data.objects.new(sun_d.name, sun_d)
    sun_o.rotation_euler = (math.radians(46), math.radians(-24), math.radians(-38))
    scene.collection.objects.link(sun_o)
    return world


# ==============================================================================
# 5. 真实 1.8m 比例尺秦制核心构件（锯齿城垛、真半圆拱券关门、秦松、营帐、旗帜）
# ==============================================================================
def add_merlons_to_bm(bm, p0, p1, z_base, step=2.1, merlon_w=1.1, merlon_h=0.95, thick=0.65):
    """沿墙顶添加真实 1.8m 比例尺锯齿秦制城垛（瞬间打破微缩沙盘感！）。"""
    v0, v1 = Vector((p0[0], p0[1], z_base)), Vector((p1[0], p1[1], z_base))
    seg = v1 - v0
    L = seg.length
    if L < step:
        return
    ang = math.atan2(seg.y, seg.x)
    n = int(L / step)
    for i in range(n):
        t = (i + 0.5) / n
        p = v0.lerp(v1, t)
        m = (Matrix.Translation((p.x, p.y, z_base + merlon_h * 0.5))
             @ Matrix.Rotation(ang, 4, 'Z')
             @ Matrix.Diagonal((merlon_w, thick, merlon_h, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_qin_flat_tower(name, cx, cy, z0, w, d, h, mats, col, rot_z=0.0):
    """纯正秦制平顶夯土包石高阙 + 密集真实比例锯齿城垛（绝无明清翘角飞檐）。"""
    bm = bmesh.new()
    hw0, hd0 = w * 0.5, d * 0.5
    hw1, hd1 = w * 0.44, d * 0.44
    v0 = [bm.verts.new((-hw0, -hd0, 0)), bm.verts.new((hw0, -hd0, 0)), bm.verts.new((hw0, hd0, 0)), bm.verts.new((-hw0, hd0, 0))]
    v1 = [bm.verts.new((-hw1, -hd1, h)), bm.verts.new((hw1, -hd1, h)), bm.verts.new((hw1, hd1, h)), bm.verts.new((-hw1, hd1, h))]
    bm.faces.new(v0[::-1])
    bm.faces.new(v1)
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    # Horizontal stone cornice
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, h + 0.35)) @ Matrix.Diagonal((hw1 * 2 + 0.9, hd1 * 2 + 0.9, 0.7, 1.0)))
    # Low parapet + real crenulated merlons (1.1m wide, 0.95m high)
    pz = h + 0.70
    add_merlons_to_bm(bm, (-hw1, -hd1 + 0.3), (hw1, -hd1 + 0.3), pz)
    add_merlons_to_bm(bm, (-hw1, hd1 - 0.3), (hw1, hd1 - 0.3), pz)
    add_merlons_to_bm(bm, (-hw1 + 0.3, -hd1), (-hw1 + 0.3, hd1), pz)
    add_merlons_to_bm(bm, (hw1 - 0.3, -hd1), (hw1 - 0.3, hd1), pz)
    finalize(name, bm, (cx, cy, z0), mats["qin_ashlar"], col, uv=0.18, rot=(0, 0, rot_z))


def add_semicircular_arch_gatewall(name, cx, cy, z0, total_w, depth, wall_h, arch_w, arch_spring_h, mats, col, rot_z=0.0):
    """真半圆巨石券拱关墙 + 顶层密集锯齿城垛。"""
    bm = bmesh.new()
    hw = total_w * 0.5
    aw = arch_w * 0.5
    hd = depth * 0.5
    # Left & Right solid stone piers
    pw = hw - aw
    if pw > 0.5:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-(aw + pw * 0.5), 0, wall_h * 0.5)) @ Matrix.Diagonal((pw, depth, wall_h, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((aw + pw * 0.5), 0, wall_h * 0.5)) @ Matrix.Diagonal((pw, depth, wall_h, 1.0)))
    # Semicircular spandrel blocks above arch
    segs = 16
    for i in range(segs):
        a0 = math.pi * (i / segs)
        a1 = math.pi * ((i + 1) / segs)
        x0, z_a0 = math.cos(a0) * aw, arch_spring_h + math.sin(a0) * aw
        x1, z_a1 = math.cos(a1) * aw, arch_spring_h + math.sin(a1) * aw
        z_top = wall_h
        vs = [
            bm.verts.new((x0, -hd, z_a0)), bm.verts.new((x1, -hd, z_a1)),
            bm.verts.new((x1, -hd, z_top)), bm.verts.new((x0, -hd, z_top)),
            bm.verts.new((x0, hd, z_a0)), bm.verts.new((x1, hd, z_a1)),
            bm.verts.new((x1, hd, z_top)), bm.verts.new((x0, hd, z_top)),
        ]
        bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
        bm.faces.new((vs[0], vs[4], vs[5], vs[1]))
        bm.faces.new((vs[3], vs[2], vs[6], vs[7]))
    # Top merlons along both faces
    add_merlons_to_bm(bm, (-hw, -hd + 0.35), (hw, -hd + 0.35), wall_h)
    add_merlons_to_bm(bm, (-hw, hd - 0.35), (hw, hd - 0.35), wall_h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize(name, bm, (cx, cy, z0), mats["qin_ashlar"], col, uv=0.18, rot=(0, 0, rot_z))


def add_bronze_mega_horn(name, loc, rot_z, scale, mats, col):
    bm = bmesh.new()
    segs = 22
    prof = [(0.0, 0.22), (0.6, 0.34), (1.3, 0.56), (2.0, 0.92), (2.6, 1.40), (2.9, 1.65)]
    rings = []
    for y_off, r in prof:
        rings.append([
            bm.verts.new((math.cos(j * math.tau / segs) * r * scale,
                          y_off * scale,
                          math.sin(j * math.tau / segs) * r * scale))
            for j in range(segs)
        ])
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize(name, bm, loc, mats["bronze_patina"], col, smooth=True, rot=(0, 0, rot_z))


def add_beacon_fire_node(name, cx, cy, z0, radius, light_energy, mats, col, light_col):
    """按真实 1.8m 人物比例尺制作的青铜鼎 / 狼烟火炉（不再过度放大造成微缩错觉）。"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=radius * 0.72, radius2=radius * 1.05, depth=radius * 1.1)
    finalize(f"{name}_Bowl", bm, (cx, cy, z0 + radius * 0.55), mats["bronze_dark"], col, smooth=True)

    bm_f = bmesh.new()
    bmesh.ops.create_cone(bm_f, cap_ends=True, segments=10, radius1=radius * 0.62, radius2=radius * 0.05, depth=radius * 1.85)
    finalize(f"{name}_Flame", bm_f, (cx, cy, z0 + radius * 1.72), mats["beacon_fire"], col, smooth=True)

    ld = bpy.data.lights.new(f"{name}_Pt_{next_idx()}", type='POINT')
    ld.energy = light_energy
    ld.color = (1.0, 0.36, 0.06)
    ld.shadow_soft_size = radius * 0.6
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (cx, cy, z0 + radius * 2.1)
    light_col.objects.link(lo)
