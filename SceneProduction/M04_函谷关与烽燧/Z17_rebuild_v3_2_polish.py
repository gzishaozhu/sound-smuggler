# -*- coding: utf-8 -*-
"""
Z17 函谷巨石雄关与主更鼓重台 — v3.2 精准增量精修版 (Z17_rebuild_v3_2_polish.py)
严格保留 v3.1 的暗沉暴雨氛围、墙体、构图、天幕、曝光与光影，仅做 3 项定向外科手术级升级：
1. 火焰与火星：用真 3D 体积黑体火焰（坐标精准落于鼎口内部）替代粉红纸片火 + 细腻飞溅火星（保留原火光源能量）。
2. 左右悬崖：消除 60x48 低模锯齿三角面，升级为 150x110 平滑高密层理断崖（rock_face_03）+ 关后二层迷雾山崖纵深。
3. 守卫与大石阶：微提 4 名门前秦甲卫士金属高光轮廓 + 为顶台披风举槌鼓手和上层卫士设置登城踏台露出身影 + 24 级出挑踏步阴影线大石阶。
先输出独立预览图 Z17_v3_2_preview.jpg 核验，绝不盲目覆盖线上图册！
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


def finalize(name, bm, loc, mat, col, uv=0.22, smooth=False, rot=(0, 0, 0), auto_uv=True):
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
# 1. MATERIALS: EXACT v3.1 BASE + VOLUMETRIC BLACKBODY FIRE + REFINED CLIFF & STAIRS
# ==============================================================================
def make_cold_qin_stone(name, subdir="castle_brick_07", uv_scale=0.28, val=0.40, sat=0.04, tint_rgb=(0.48, 0.65, 0.75), bump_str=0.78, coat=0.0, ao_fac=0.90, streak_fac=0.74):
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
    mix_w.inputs["Factor"].default_value = streak_fac
    nt.links.new(tint.outputs[2], mix_w.inputs[6]); nt.links.new(cr.outputs["Color"], mix_w.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 3.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = ao_fac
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


def make_volumetric_golden_fire(name="Z17v32_VolFire", strength=8.5):
    """
    电影级多股跃动 3D 体积火焰（专为 v3.1 exposure=0.45 + AgX High Contrast 精准校准）：
    - 强 3D 向上拉伸双层扭曲湍流噪声，彻底打碎平滑圆锥，雕出 5-7 股参差跃动、中空分叉的真实火舌！
    - 电影级饱和红橙->炽橙->金黄核心色阶 + 适度体积自遮挡（绝不发白成光滑白锥，绝不发粉！）
    """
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

    # Domain-warp Object coords with upward-stretched 3D noise BEFORE computing radial cone so flame tongues twist & fork wildly!
    mp_w = nt.nodes.new("ShaderNodeMapping")
    mp_w.inputs["Scale"].default_value = (2.8, 2.8, 1.15)
    nt.links.new(tc.outputs["Object"], mp_w.inputs["Vector"])
    ns_warp = nt.nodes.new("ShaderNodeTexNoise")
    ns_warp.inputs["Scale"].default_value = 2.6; ns_warp.inputs["Detail"].default_value = 8.0
    ns_warp.inputs["Roughness"].default_value = 0.65; ns_warp.inputs["Distortion"].default_value = 1.65
    nt.links.new(mp_w.outputs["Vector"], ns_warp.inputs["Vector"])

    # Radial distance in XY with strong organic angular lobe distortion
    mx2 = nt.nodes.new("ShaderNodeMath"); mx2.operation = 'MULTIPLY'
    nt.links.new(sep.outputs["X"], mx2.inputs[0]); nt.links.new(sep.outputs["X"], mx2.inputs[1])
    my2 = nt.nodes.new("ShaderNodeMath"); my2.operation = 'MULTIPLY'
    nt.links.new(sep.outputs["Y"], my2.inputs[0]); nt.links.new(sep.outputs["Y"], my2.inputs[1])
    r2 = nt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'
    nt.links.new(mx2.outputs["Value"], r2.inputs[0]); nt.links.new(my2.outputs["Value"], r2.inputs[1])
    rad = nt.nodes.new("ShaderNodeMath"); rad.operation = 'SQRT'
    nt.links.new(r2.outputs["Value"], rad.inputs[0])

    # Loose tapered envelope (wide enough so twisted noise tongues dance inside cleanly without touching cube walls!)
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

    # High-frequency vertically stretched licking tongues (carves deep dark gaps between separate rising fire tongues!)
    mp_t = nt.nodes.new("ShaderNodeMapping")
    mp_t.inputs["Scale"].default_value = (4.6, 4.6, 1.1)
    nt.links.new(tc.outputs["Object"], mp_t.inputs["Vector"])
    ns_tongue = nt.nodes.new("ShaderNodeTexNoise")
    ns_tongue.inputs["Scale"].default_value = 1.85; ns_tongue.inputs["Detail"].default_value = 10.0
    ns_tongue.inputs["Roughness"].default_value = 0.72; ns_tongue.inputs["Distortion"].default_value = 2.15
    nt.links.new(mp_t.outputs["Vector"], ns_tongue.inputs["Vector"])

    # Combine macro billow & high-frequency tongues
    comb_n = nt.nodes.new("ShaderNodeMath"); comb_n.operation = 'MULTIPLY'
    nt.links.new(ns_warp.outputs["Fac"], comb_n.inputs[0]); nt.links.new(ns_tongue.outputs["Fac"], comb_n.inputs[1])
    # Boost contrast of noise so tongues separate cleanly into jagged licks!
    cr_n = nt.nodes.new("ShaderNodeMapRange"); cr_n.clamp = True
    cr_n.inputs["From Min"].default_value = 0.14; cr_n.inputs["From Max"].default_value = 0.56
    cr_n.inputs["To Min"].default_value = 0.0; cr_n.inputs["To Max"].default_value = 1.0
    nt.links.new(comb_n.outputs["Value"], cr_n.inputs["Value"])

    # Heavy erosion: shatter the cone into ragged dancing licks from bottom to top!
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

    # Rich Saturated Cinema Fire ColorRamp (deep crimson wispy tips -> vivid roaring orange -> bright golden heart, NEVER white!)
    cr_fire = nt.nodes.new("ShaderNodeValToRGB")
    cr_fire.color_ramp.elements[0].position = 0.00; cr_fire.color_ramp.elements[0].color = (0.42, 0.012, 0.0005, 1.0)
    ef1 = cr_fire.color_ramp.elements.new(0.32); ef1.color = (1.00, 0.13, 0.003, 1.0)
    ef2 = cr_fire.color_ramp.elements.new(0.68); ef2.color = (1.00, 0.42, 0.022, 1.0)
    cr_fire.color_ramp.elements[3].position = 0.96; cr_fire.color_ramp.elements[3].color = (1.00, 0.78, 0.22, 1.0)
    nt.links.new(f_mask.outputs["Result"], cr_fire.inputs["Fac"])
    nt.links.new(cr_fire.outputs["Color"], pvol.inputs["Emission Color"])

    # Self-occlusion smoke/flame density so inner tongues show crisp 3D depth folds + curling dark smoke above!
    dens_f = nt.nodes.new("ShaderNodeMath"); dens_f.operation = 'MULTIPLY'; dens_f.inputs[1].default_value = 0.55
    nt.links.new(f_mask.outputs["Result"], dens_f.inputs[0])
    sm_z = nt.nodes.new("ShaderNodeMapRange"); sm_z.clamp = True
    sm_z.inputs["From Min"].default_value = 0.45; sm_z.inputs["From Max"].default_value = 0.96
    sm_z.inputs["To Min"].default_value = 0.0; sm_z.inputs["To Max"].default_value = 0.20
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
    # EXACT v3.1 wall & road materials untouched!
    mats["ashlar"] = make_cold_qin_stone("Z17v3_QinAshlar", "castle_brick_07", uv_scale=0.28, val=0.40, sat=0.04, tint_rgb=(0.50, 0.66, 0.76), bump_str=0.80)
    mats["ashlar_trim"] = make_cold_qin_stone("Z17v3_QinTrim", "castle_brick_07", uv_scale=0.24, val=0.46, sat=0.03, tint_rgb=(0.54, 0.70, 0.78), bump_str=0.62)
    mats["floor"] = make_cold_qin_stone("Z17v3_RoadFloor", "monastery_stone_floor", uv_scale=0.38, val=0.36, sat=0.06, tint_rgb=(0.48, 0.64, 0.74), bump_str=0.58, coat=0.52)

    # FIX #2: High-detail fractured granite cliff material (keeping v3.1's exact moody dark cliff palette!)
    mats["cliff"] = make_cold_qin_stone("Z17v32_SheerCliff", "rock_face_03", uv_scale=0.075, val=0.44, sat=0.12, tint_rgb=(0.48, 0.64, 0.74), bump_str=1.10, ao_fac=0.78, streak_fac=0.58)
    mats["cliff_far"] = make_cold_qin_stone("Z17v32_FarCliff", "rock_face_03", uv_scale=0.060, val=0.54, sat=0.10, tint_rgb=(0.54, 0.70, 0.80), bump_str=0.85, ao_fac=0.55, streak_fac=0.38)

    # FIX #3: Clean dressed granite stone tread & stair cheek material so the 24 steps read crisply!
    mats["stair_tread"] = make_cold_qin_stone("Z17v32_StairTread", "rock_08", uv_scale=0.28, val=0.44, sat=0.06, tint_rgb=(0.58, 0.74, 0.84), bump_str=0.52, ao_fac=0.68, streak_fac=0.42)
    mats["stair_riser"] = make_cold_qin_stone("Z17v32_StairRiser", "rock_08", uv_scale=0.28, val=0.24, sat=0.06, tint_rgb=(0.44, 0.58, 0.68), bump_str=0.65, ao_fac=0.85, streak_fac=0.60)

    def _simple(name, col, metal=0.0, rough=0.6):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
        return m

    mats["iron_gate"] = _simple("Z17v3_BlackIron", (0.045, 0.048, 0.052), metal=0.86, rough=0.48)
    mats["bronze"] = _simple("Z17v3_PatinaBronze", (0.11, 0.095, 0.068), metal=0.86, rough=0.36)
    mats["bronze_bright"] = _simple("Z17v32_GuardBronze", (0.28, 0.21, 0.11), metal=0.88, rough=0.28)
    mats["bronze_patina"] = _simple("Z17v3_GreenBronze", (0.11, 0.16, 0.13), metal=0.78, rough=0.46)
    mats["timber"] = _simple("Z17v3_Timber", (0.065, 0.045, 0.032), metal=0.0, rough=0.84)
    mats["lacquer"] = _simple("Z17v3_Lacquer", (0.12, 0.028, 0.018), metal=0.0, rough=0.46)
    # FIX #3: Slightly brighter steel-iron armor & dark cape + crimson plume so guards catch skylight & firelight rims!
    mats["guard_armor"] = _simple("Z17v32_GuardArmor", (0.14, 0.155, 0.175), metal=0.82, rough=0.32)
    mats["guard_cape"] = _simple("Z17v32_GuardCape", (0.045, 0.052, 0.062), metal=0.0, rough=0.88)
    mats["guard_cloth"] = _simple("Z17v32_GuardRed", (0.28, 0.032, 0.022), metal=0.0, rough=0.80)
    mats["mortar"] = _simple("Z17v3_Mortar", (0.022, 0.028, 0.032), metal=0.0, rough=0.45)

    # EXACT v3.1 weathered mottled matte oxhide drum skin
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

    # EXACT v3.1 Qin black-and-crimson banner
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

    # FIX #1: True 3D Volumetric Multi-Tongue Golden-Orange Fire + Glowing Charcoal Bed + Fine Golden Sparks!
    mats["fire_hero"] = make_volumetric_golden_fire("Z17v32_VolFireHero", strength=8.8)
    mats["fire_mid"] = make_volumetric_golden_fire("Z17v32_VolFireMid", strength=8.0)

    me = bpy.data.materials.new("Z17v32_Embers"); me.use_nodes = True
    nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.015, 0.012, 1.0); bsdf.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 8.5; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30; cr.color_ramp.elements[0].color = (0.28, 0.02, 0.002, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 0.32, 0.015, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 5.5
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["embers"] = me

    msp = bpy.data.materials.new("Z17v32_FineSparks"); msp.use_nodes = True
    nt = msp.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.38, 0.025, 1.0); em.inputs["Strength"].default_value = 9.5
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["sparks"] = msp

    return mats


def setup_stormy_sky_and_mist(scene):
    # EXACT v3.1 stormy sky & overcast key sun untouched!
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

    # EXACT v3.1 gentle valley mist + FIX #2 deeper atmospheric mist veil behind the fortress for layered cliffs!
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

    # FIX #2: Soft background valley mist (starts at y=22m behind fortress, smoothly veiling the 2nd cliff layer!)
    bm_bfog = bmesh.new()
    bmesh.ops.create_cube(bm_bfog, size=1.0, matrix=Matrix.Diagonal((160.0, 90.0, 62.0, 1.0)))
    mbfog = bpy.data.materials.new("Z17v32_BackCanyonMist"); mbfog.use_nodes = True
    bnt = mbfog.node_tree; bnt.nodes.clear()
    bout = bnt.nodes.new("ShaderNodeOutputMaterial"); bvol = bnt.nodes.new("ShaderNodeVolumeScatter")
    bvol.inputs["Color"].default_value = (0.60, 0.75, 0.84, 1.0)
    bvol.inputs["Anisotropy"].default_value = 0.48
    btc = bnt.nodes.new("ShaderNodeTexCoord"); bsep = bnt.nodes.new("ShaderNodeSeparateXYZ")
    bnt.links.new(btc.outputs["Generated"], bsep.inputs["Vector"])
    bcz = bnt.nodes.new("ShaderNodeValToRGB")
    bcz.color_ramp.elements[0].position = 0.05; bcz.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    bcz.color_ramp.elements[1].position = 0.82; bcz.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    bnt.links.new(bsep.outputs["Z"], bcz.inputs["Fac"])
    bcy = bnt.nodes.new("ShaderNodeValToRGB")
    bcy.color_ramp.elements[0].position = 0.0; bcy.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    bcy.color_ramp.elements[1].position = 0.35; bcy.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    bnt.links.new(bsep.outputs["Y"], bcy.inputs["Fac"])
    bm1 = bnt.nodes.new("ShaderNodeMath"); bm1.operation = 'MULTIPLY'
    bnt.links.new(bcz.outputs["Color"], bm1.inputs[0]); bnt.links.new(bcy.outputs["Color"], bm1.inputs[1])
    bm2 = bnt.nodes.new("ShaderNodeMath"); bm2.operation = 'MULTIPLY'; bm2.inputs[1].default_value = 0.0095
    bnt.links.new(bm1.outputs["Value"], bm2.inputs[0])
    bnt.links.new(bm2.outputs["Value"], bvol.inputs["Density"])
    bnt.links.new(bvol.outputs["Volume"], bout.inputs["Volume"])
    finalize("Z17v32_BackMistDomain", bm_bfog, (0.0, 66.0, 29.0), mbfog, scene.collection)


# ==============================================================================
# 2. HERO ARCHITECTURAL & HUMAN-SCALE (1.85m QIN GUARDS) BUILDERS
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


def add_qin_armored_guard(x, y, z, mats, col, pose="halberd", rot_z=0.0, mirror_arm=1.0):
    """FIX #3: 清晰轮廓 1.85m 秦军黑甲持戈卫士 & 顶台披风举槌击鼓手（肩甲、头盔缨饰、青铜戈刃与披风清晰可读！）"""
    bm_a = bmesh.new()
    for sx in (-0.15, 0.15):
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=10, radius1=0.085, radius2=0.105, depth=0.84,
                              matrix=Matrix.Translation((sx, 0, 0.42)))
    # Flared lamellar skirt & chest cuirass
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=12, radius1=0.31, radius2=0.23, depth=0.48,
                          matrix=Matrix.Translation((0, 0, 0.90)))
    bmesh.ops.create_cube(bm_a, size=1.0, matrix=Matrix.Translation((0, 0, 1.28)) @ Matrix.Diagonal((0.48, 0.28, 0.52, 1.0)))
    # Shoulder pauldrons
    for sx in (-0.30, 0.30):
        bmesh.ops.create_uvsphere(bm_a, u_segments=10, v_segments=7, radius=0.13, matrix=Matrix.Translation((sx, 0, 1.47)))
    # Head & brimmed Qin helmet
    bmesh.ops.create_uvsphere(bm_a, u_segments=12, v_segments=8, radius=0.13, matrix=Matrix.Translation((0, 0, 1.70)))
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=12, radius1=0.16, radius2=0.045, depth=0.16,
                          matrix=Matrix.Translation((0, 0, 1.82)))
    if pose == "drummer":
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.065, radius2=0.075, depth=0.66,
                              matrix=Matrix.Translation((mirror_arm * 0.38, -0.08, 1.78)) @ Matrix.Rotation(-mirror_arm * 0.48, 4, 'Y'))
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.065, radius2=0.075, depth=0.58,
                              matrix=Matrix.Translation((-mirror_arm * 0.34, -0.05, 1.32)) @ Matrix.Rotation(mirror_arm * 0.34, 4, 'Y'))
    else:
        for sx in (-0.31, 0.31):
            bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.06, radius2=0.07, depth=0.60,
                                  matrix=Matrix.Translation((sx, -0.02, 1.20)))
    finalize("QinGuard_Armor", bm_a, (x, y, z), mats["guard_armor"], col, smooth=True, rot=(0, 0, rot_z))

    # Subtle crimson helmet plume & belt sash accent (helps foreground guards pop cleanly!)
    bm_r = bmesh.new()
    bmesh.ops.create_cone(bm_r, cap_ends=True, segments=8, radius1=0.042, radius2=0.012, depth=0.24,
                          matrix=Matrix.Translation((0, 0.02, 1.98)))
    bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((0, -0.02, 1.05)) @ Matrix.Diagonal((0.50, 0.31, 0.08, 1.0)))
    finalize("QinGuard_Accent", bm_r, (x, y, z), mats["guard_cloth"], col, smooth=True, rot=(0, 0, rot_z))

    # Flowing dramatic cape on the two upper terrace drummers (iconic silhouette against sky!)
    if pose == "drummer":
        bm_c = bmesh.new()
        bmesh.ops.create_grid(bm_c, x_segments=6, y_segments=6, size=1.0)
        for v in bm_c.verts:
            u = v.co.x; t = 0.5 - v.co.y
            v.co.x = u * (0.45 + 0.68 * t) + mirror_arm * (-0.42 * t * t)
            v.co.y = 0.16 + 0.55 * t + math.sin(u * 4.0 + t * 3.0) * 0.08 * t
            v.co.z = 1.50 - 1.28 * t
        finalize("QinDrummer_Cape", bm_c, (x, y, z), mats["guard_cape"], col, smooth=True, rot=(0, 0, rot_z))

    # Weapon: 3.1m Bronze-Bladed Qin Halberd or Raised Drumstick
    bm_w = bmesh.new()
    if pose == "drummer":
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=8, radius1=0.030, radius2=0.036, depth=0.92,
                              matrix=Matrix.Translation((mirror_arm * 0.58, -0.10, 2.26)) @ Matrix.Rotation(-mirror_arm * 0.34, 4, 'Y'))
        finalize("QinGuard_Weapon", bm_w, (x, y, z), mats["bronze_bright"], col, smooth=True, rot=(0, 0, rot_z))
    else:
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=8, radius1=0.025, radius2=0.022, depth=3.10,
                              matrix=Matrix.Translation((0.36, -0.08, 1.55)))
        finalize("QinGuard_Shaft", bm_w, (x, y, z), mats["timber"], col, smooth=True, rot=(0, 0, rot_z))
        bm_bl = bmesh.new()
        bmesh.ops.create_cube(bm_bl, size=1.0, matrix=Matrix.Translation((0.24, -0.08, 2.82)) @ Matrix.Diagonal((0.34, 0.03, 0.09, 1.0)))
        bmesh.ops.create_cone(bm_bl, cap_ends=True, segments=6, radius1=0.045, radius2=0.005, depth=0.38,
                              matrix=Matrix.Translation((0.36, -0.08, 3.24)))
        finalize("QinGuard_Blade", bm_bl, (x, y, z), mats["bronze_bright"], col, rot=(0, 0, rot_z))


def add_battered_buttress_with_quoins(name, x_in, x_out, y_f0, y_f1, y_b, z0, z1, mats, col):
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
    for sx in (-1, 1):
        px = cx + sx * 5.2
        add_box("PortalMain_Base", px - 1.5, px + 1.5, cy - 1.5, cy + 1.5, z0, z0 + 1.6, mats["ashlar_trim"], col, 0.05)
        add_box("PortalMain_Shaft", px - 1.12, px + 1.12, cy - 1.12, cy + 1.12, z0 + 1.6, z0 + 13.6, mats["ashlar"], col, 0.05)
        add_box("PortalMain_Cap", px - 1.75, px + 1.75, cy - 1.65, cy + 1.65, z0 + 12.6, z0 + 14.0, mats["ashlar_trim"], col, 0.05)
        add_box("PortalMain_Finial", px - 0.85, px + 0.85, cy - 0.85, cy + 0.85, z0 + 14.0, z0 + 15.5, mats["ashlar"], col, 0.04)
    add_box("PortalMain_Beam", cx - 8.2, cx + 8.2, cy - 1.25, cy + 1.25, z0 + 12.9, z0 + 14.5, mats["ashlar_trim"], col, 0.06)

    for sx in (-1, 1):
        px = cx + sx * 10.8
        add_box("PortalSide_Base", px - 1.3, px + 1.3, cy - 1.3, cy + 1.3, z0, z0 + 1.3, mats["ashlar_trim"], col, 0.04)
        add_box("PortalSide_Shaft", px - 0.96, px + 0.96, cy - 0.96, cy + 0.96, z0 + 1.3, z0 + 9.6, mats["ashlar"], col, 0.05)
        add_box("PortalSide_Cap", px - 1.5, px + 1.5, cy - 1.35, cy + 1.35, z0 + 8.8, z0 + 10.0, mats["ashlar_trim"], col, 0.04)
        add_box("PortalSide_Finial", px - 0.72, px + 0.72, cy - 0.72, cy + 0.72, z0 + 10.0, z0 + 11.4, mats["ashlar"], col, 0.04)
        bx0, bx1 = sorted([cx + sx * 4.8, cx + sx * 12.4])
        add_box("PortalSide_Beam", bx0, bx1, cy - 1.0, cy + 1.0, z0 + 9.0, z0 + 10.3, mats["ashlar_trim"], col, 0.05)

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


def add_ornate_beast_ding(x, y, z, mats, col, lcol, scale=1.0, energy=2400.0, hero=False):
    """FIX #1: 保留 v3.1 青铜大鼎造型与火光能量，仅将粉红纸片火升级为自然金橙色 3D 体积黑体焰 + 细腻火星！"""
    bm = bmesh.new()
    for i in range(3):
        a = i * math.tau / 3.0 + 0.45
        ca, sa = math.cos(a), math.sin(a)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.14 * scale, radius2=0.09 * scale, depth=0.35 * scale,
                              matrix=Matrix.Translation((ca * 0.56 * scale, sa * 0.56 * scale, 0.18 * scale)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.095 * scale, radius2=0.18 * scale, depth=0.55 * scale,
                              matrix=Matrix.Translation((ca * 0.50 * scale, sa * 0.50 * scale, 0.56 * scale)))
    segs = 28
    prof = [(0.0, 0.46), (0.20, 0.72), (0.50, 0.86), (0.64, 0.92), (0.76, 0.86), (0.90, 0.94), (1.0, 0.88)]
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * scale, math.sin(j * math.tau / segs) * r * scale, (0.62 + t * 0.78) * scale)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    for side in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((side * 0.92 * scale, 0, 1.54 * scale)) @ Matrix.Diagonal((0.12 * scale, 0.30 * scale, 0.38 * scale, 1.0)))
        for j in range(14):
            a = j * math.tau / 14.0
            bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=5, radius=0.036 * scale,
                                      matrix=Matrix.Translation((side * 0.92 * scale, math.cos(a) * 0.22 * scale, (1.12 + math.sin(a) * 0.22) * scale)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize("Z17v3_OrnateDing", bm, (x, y, z), mats["bronze"], col, smooth=True)

    # Cracked glowing charcoal bed sitting right inside rim
    bm_e = bmesh.new()
    bmesh.ops.create_uvsphere(bm_e, u_segments=14, v_segments=8, radius=0.76 * scale)
    for v in bm_e.verts:
        v.co.z *= 0.22
    finalize("Z17v32_Embers", bm_e, (x, y, z + 1.32 * scale), mats["embers"], col, smooth=True)

    # TRUE 3D VOLUMETRIC GOLDEN-ORANGE FLAME sitting squarely inside cauldron rim (explicit Z in [0.0, 1.0]!)
    rng = random.Random(int((x * 37 + y * 59 + z * 23) * 10))
    bm_vf = bmesh.new()
    bmesh.ops.create_cube(bm_vf, size=2.0)
    for v in bm_vf.verts:
        v.co.z = (v.co.z + 1.0) * 0.5  # Guaranteed exact X,Y in [-1, 1], Z in [0, 1]!
    i = next_idx()
    mesh_vf = bpy.data.meshes.new(f"Z17v32_VolFire_{i}")
    bm_vf.to_mesh(mesh_vf); bm_vf.free()
    obj_vf = bpy.data.objects.new(f"Z17v32_VolFire_{i}", mesh_vf)
    obj_vf.location = (x, y, z + 1.24 * scale)
    fw = (0.98 if hero else 0.92) * scale
    fh = (2.65 if hero else 2.25) * scale
    obj_vf.scale = (fw, fw, fh)
    obj_vf.rotation_euler = (0.0, 0.0, rng.uniform(0.0, math.tau))
    obj_vf.data.materials.append(mats["fire_hero"] if hero else mats["fire_mid"])
    col.objects.link(obj_vf)

    # Delicate tiny rising sparks (NO fat orange polka-dots!)
    bm_sp = bmesh.new()
    n_sp = 28 if hero else 14
    for _ in range(n_sp):
        sr = rng.uniform(0.008, 0.016) * scale
        ang = rng.uniform(0.0, math.tau)
        rad_s = rng.uniform(0.05, 0.78) * scale
        sz = rng.uniform(1.65, 4.15) * scale
        bmesh.ops.create_uvsphere(bm_sp, u_segments=5, v_segments=4, radius=sr,
                                  matrix=Matrix.Translation((math.cos(ang) * rad_s, math.sin(ang) * rad_s, sz)) @ Matrix.Diagonal((0.8, 0.8, 1.85, 1.0)))
    finalize("Z17v32_FineSparks", bm_sp, (x, y, z), mats["sparks"], col, auto_uv=False)

    # Keep EXACT v3.1 point light energy & moody warm fire color!
    ld = bpy.data.lights.new(f"Z17v3_Pt_{next_idx()}", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.34, 0.04); ld.shadow_soft_size = 0.40 * scale
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y, z + 1.95 * scale); lo.visible_glossy = False
    lcol.objects.link(lo)


def add_three_streamer_qin_banner(x, y, z, height, mats, col, tilt_x=0.16, rot_z=0.35):
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.065, radius2=0.035, depth=height)
    finalize("Z17v3_Pole", bm_p, (x, y, z + height * 0.5), mats["timber"], col, smooth=True, rot=(0, tilt_x, rot_z))

    top_p = Vector((x + math.sin(tilt_x) * (height * 0.42), y, z + height - 0.9))
    bm_m = bmesh.new()
    bmesh.ops.create_grid(bm_m, x_segments=8, y_segments=5, size=1.0)
    for v in bm_m.verts:
        u = v.co.x + 0.5; vv = v.co.y
        v.co.x = u * 1.75; v.co.z = vv * 1.25 - 0.14 * u * u
        v.co.y = math.sin(u * 4.5 + vv) * 0.18 * u
    finalize("Z17v3_FlagBody", bm_m, top_p, mats["banner"], col, smooth=True, rot=(0, 0, rot_z))

    for si, z_off in enumerate((-0.44, 0.0, 0.44)):
        bm_s = bmesh.new()
        bmesh.ops.create_grid(bm_s, x_segments=10, y_segments=2, size=1.0)
        for v in bm_s.verts:
            u = v.co.x + 0.5; vv = v.co.y
            v.co.x = 1.68 + u * (2.3 + 0.35 * (si % 2))
            v.co.z = z_off + vv * (0.24 - 0.18 * u) - 0.35 * u * u + math.sin(u * 6.5 + si * 1.8) * 0.16 * u
            v.co.y = math.sin(u * 7.2 + si * 2.1) * 0.28 * u
        finalize(f"Z17v3_Streamer_{si}", bm_s, top_p, mats["banner"], col, smooth=True, rot=(0, 0, rot_z))


# ==============================================================================
# FIX #2: HIGH-RES SMOOTH STRATIFIED CLIFFS (150x110) + RECESSED MISTY 2ND LAYER
# ==============================================================================
def add_highres_stratified_cliff(name, x_base, y1, y2, z1, z2, facing_sign, mat, col, seed=17, ny=150, nz=110, taper=5.4):
    bm = bmesh.new()
    grid = []
    for iz in range(nz + 1):
        tz = iz / nz
        z = z1 + (z2 - z1) * tz
        row = []
        for iy in range(ny + 1):
            ty = iy / ny
            y = y1 + (y2 - y1) * ty
            # Stepped horizontal sedimentary ledges + sharp ridged vertical rock columns + fine geological crags
            v_col = 2.6 * (1.0 - abs(math.sin(y * 0.15 + seed * 1.2 + 0.18 * math.sin(z * 0.08))))
            v_frac = 1.45 * math.cos(y * 0.38 + seed * 0.7)
            # Layered horizontal bedding shelves
            strata = 1.15 * math.sin(z * 0.36 + 0.45 * math.sin(y * 0.10 + seed)) + 0.45 * math.sin(z * 0.92 + y * 0.06)
            crag = 0.62 * math.sin(y * 0.95 + z * 0.72 + seed) * math.cos(y * 0.55 - z * 0.42)
            micro = 0.22 * math.sin(y * 2.2 - z * 1.95)
            x = x_base - facing_sign * (tz * taper) + facing_sign * (v_col + v_frac + strata + crag + micro)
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
    scene.cycles.volume_bounces = 2; scene.cycles.volume_step_rate = 0.45; scene.cycles.volume_max_steps = 256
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

    # 1. Foreground wet stone avenue & flanking low approach parapets (EXACT v3.1)
    add_3d_flagstones(-18.0, 18.0, -34.0, 16.0, 0.0, mats, col)
    for side in (-1, 1):
        add_box(f"FgWall_{side}", side * 8.2 - 0.65, side * 8.2 + 0.65, -30.0, 5.0, 0.0, 1.45, mats["ashlar"], col, 0.04)
        add_box(f"FgCap_{side}", side * 8.2 - 0.80, side * 8.2 + 0.80, -30.0, 5.0, 1.45, 1.70, mats["ashlar_trim"], col, 0.03)
        add_box(f"FgPlinth_{side}", side * 8.2 - 1.40, side * 8.2 + 1.40, -17.0, -14.2, 0.0, 2.05, mats["ashlar_trim"], col, 0.05)

    # 2. Main Curtain Wall (12.2m) + Twin Massive Battered Buttresses with Quoins (EXACT v3.1)
    add_box("MainWallW", -38.0, -11.5, 9.0, 19.0, 0.0, 12.2, mats["ashlar"], col, 0.06)
    add_box("MainWallE", 11.5, 38.0, 9.0, 19.0, 0.0, 12.2, mats["ashlar"], col, 0.06)
    add_battered_buttress_with_quoins("ButtressW", -6.4, -14.0, 5.2, 8.2, 18.5, 0.0, 12.2, mats, col)
    add_battered_buttress_with_quoins("ButtressE", 6.4, 14.0, 5.2, 8.2, 18.5, 0.0, 12.2, mats, col)

    # 3. Recessed Triple-Stepped Semicircular Arch + 144-Rivet Iron Gate (EXACT v3.1)
    add_recessed_triple_arch_gate("Z17v3_MainGate", 0.0, 8.2, 3.6, 6.8, 3.85, 5.2, 12.2, mats, col)

    # 4. Heavy Corbelled Cornice & Crenellated Battlements at z = 12.2m (EXACT v3.1)
    add_corbelled_parapet("Z17v3_MainParapet", -36.0, 36.0, 8.2, 18.5, 12.2, mats, col, merlon_step=2.2)

    # 5. Tall Upper Twin-Tier Stepped Terraces (12.2 -> 17.6 -> 23.0m) (EXACT v3.1)
    add_box("Tier1_W", -24.5, -5.0, 11.2, 24.0, 12.2, 17.6, mats["ashlar"], col, 0.05)
    add_box("Tier1_E", 5.0, 24.5, 11.2, 24.0, 12.2, 17.6, mats["ashlar"], col, 0.05)
    add_corbelled_parapet("Tier1_ParW", -24.5, -5.0, 11.2, 13.0, 17.6, mats, col, merlon_step=2.1)
    add_corbelled_parapet("Tier1_ParE", 5.0, 24.5, 11.2, 13.0, 17.6, mats, col, merlon_step=2.1)

    add_box("Tier2_Base", -17.5, 17.5, 14.2, 26.0, 17.6, 23.0, mats["ashlar"], col, 0.05)
    # Open the central top terrace landing (-8.0 .. +8.0) slightly so the 2 cloaked drummers stand UNOBSTRUCTED just like concept art!
    add_corbelled_parapet("Tier2_ParW", -17.5, -8.0, 14.2, 15.8, 23.0, mats, col, merlon_step=2.0)
    add_corbelled_parapet("Tier2_ParE", 8.0, 17.5, 14.2, 15.8, 23.0, mats, col, merlon_step=2.0)

    # FIX #3: 24-Step Crisp Shadowed Grand Stone Stairway (recessed dark risers + overhanging bright granite treads!)
    bm_ris = bmesh.new()
    bm_trd = bmesh.new()
    for s in range(24):
        t = s / 24.0
        sy = 8.8 + t * 7.2
        sz = 12.4 + t * 10.6
        bmesh.ops.create_cube(bm_ris, size=1.0, matrix=Matrix.Translation((0.0, sy + 0.05, sz - 0.25)) @ Matrix.Diagonal((9.1, 0.34, 0.38, 1.0)))
        bmesh.ops.create_cube(bm_trd, size=1.0, matrix=Matrix.Translation((0.0, sy, sz - 0.03)) @ Matrix.Diagonal((9.25, 0.45, 0.095, 1.0)))
    bmesh.ops.bevel(bm_trd, geom=bm_trd.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    finalize("Z17v32_StairRisers", bm_ris, (0, 0, 0), mats["stair_riser"], col, uv=1.0)
    finalize("Z17v32_StairTreads", bm_trd, (0, 0, 0), mats["stair_tread"], col, uv=1.0)

    # Clean crisp granite sloped stair cheek balustrades flanking the 24 steps
    for sx in (-4.8, 4.8):
        bm_ch = bmesh.new()
        v = [bm_ch.verts.new((sx - 0.42, 8.6, 12.2)), bm_ch.verts.new((sx + 0.42, 8.6, 12.2)),
             bm_ch.verts.new((sx + 0.42, 16.0, 23.0)), bm_ch.verts.new((sx - 0.42, 16.0, 23.0)),
             bm_ch.verts.new((sx - 0.42, 8.6, 13.8)), bm_ch.verts.new((sx + 0.42, 8.6, 13.8)),
             bm_ch.verts.new((sx + 0.42, 16.0, 24.6)), bm_ch.verts.new((sx - 0.42, 16.0, 24.6))]
        bm_ch.faces.new((v[4], v[5], v[6], v[7])); bm_ch.faces.new((v[0], v[3], v[7], v[4]))
        bm_ch.faces.new((v[1], v[5], v[6], v[2])); bm_ch.faces.new((v[0], v[1], v[5], v[4]))
        bmesh.ops.recalc_face_normals(bm_ch, faces=bm_ch.faces)
        bmesh.ops.bevel(bm_ch, geom=bm_ch.edges[:], offset=0.035, segments=2, affect='EDGES', clamp_overlap=True)
        finalize("Z17v32_StairCheek", bm_ch, (0, 0, 0), mats["stair_tread"], col, uv=1.0)

    # 6. Monumental 38.5m Triple Open Stone Portal + 6.2m War Drum (EXACT v3.1)
    add_monumental_triple_portal_and_drum(0.0, 18.2, 23.0, mats, col)

    # 7. FIX #3: 12 Clearly Readable 1.85m Qin Armored Guards & Unobstructed Cloaked Hero Drummers!
    for gx, gy in [(-5.4, 2.2), (-3.8, 4.6), (3.8, 4.6), (5.4, 2.2)]:
        add_qin_armored_guard(gx, gy, 0.0, mats, col, pose="halberd")
    # Subtle localized soft rim for gate guards (visible_glossy=False so NO bright oval specular glare on wet flagstones!)
    for glx, gly in [(-4.8, 1.4), (4.8, 1.4)]:
        gl = bpy.data.lights.new(f"Z17v32_GuardRim_{next_idx()}", type='POINT')
        gl.energy = 160.0; gl.color = (1.0, 0.58, 0.26); gl.shadow_soft_size = 1.4
        glo = bpy.data.objects.new(gl.name, gl); glo.location = (glx, gly, 2.4); glo.visible_glossy = False
        lcol.objects.link(glo)

    # 2 Cloaked Hero Drummers standing UNOBSTRUCTED beside the top stairway & drum braziers (full dynamic silhouette against sky!)
    for sx in (-1, 1):
        add_box(f"DrummerDais_{sx}", sx * 6.5 - 1.15, sx * 6.5 + 1.15, 14.4, 16.4, 23.0, 24.15, mats["ashlar_trim"], col, 0.03)
    add_qin_armored_guard(-6.5, 15.0, 24.15, mats, col, pose="drummer", mirror_arm=-1.0)
    add_qin_armored_guard(6.5, 15.0, 24.15, mats, col, pose="drummer", mirror_arm=1.0)

    # 6 Upper Terrace & Outer Battlement Sentries standing clearly on fortification banquettes (upper torsos & halberds silhouette against sky!)
    for gx, gy, gz in [
        (-10.8, 15.0, 25.15), (-12.5, 15.2, 25.15),
        (10.8, 15.0, 25.15),  (12.5, 15.2, 25.15),
        (-19.8, 12.0, 19.35), (19.8, 12.0, 19.35),
    ]:
        add_qin_armored_guard(gx, gy, gz, mats, col, pose="halberd")

    # 8. FIX #2: High-Res Smooth Stratified Cliffs (150x110) + Recessed Misty 2nd Canyon Layer!
    add_highres_stratified_cliff("Z17v32_CliffW_Fg", -29.0, -32.0, 34.0, -4.0, 88.0, 1.0, mats["cliff"], col, seed=171, ny=150, nz=110, taper=5.4)
    add_highres_stratified_cliff("Z17v32_CliffE_Fg", 29.0, -32.0, 34.0, -4.0, 88.0, -1.0, mats["cliff"], col, seed=179, ny=150, nz=110, taper=5.4)
    add_highres_stratified_cliff("Z17v32_CliffW_Back", -24.5, 32.0, 96.0, 8.0, 62.0, 1.0, mats["cliff_far"], col, seed=241, ny=85, nz=56, taper=9.5)
    add_highres_stratified_cliff("Z17v32_CliffE_Back", 24.5, 32.0, 96.0, 8.0, 62.0, -1.0, mats["cliff_far"], col, seed=277, ny=85, nz=56, taper=9.5)

    # 9. FIX #1: 12 Ornate Bronze Ding Braziers with TRUE 3D VOLUMETRIC GOLDEN-ORANGE FIRE & FINE SPARKS!
    brazier_specs = [
        (-8.2, -15.6, 2.05, 1.25, 2600, True),  (8.2, -15.6, 2.05, 1.25, 2600, True),   # Foreground hero pair
        (-10.8, 2.0, 0.0, 1.05, 2200, True),    (10.8, 2.0, 0.0, 1.05, 2200, True),     # Gate base pair
        (-22.5, 9.8, 13.6, 0.98, 2200, False),  (22.5, 9.8, 13.6, 0.98, 2200, False),   # Outer wall top
        (-15.8, 12.4, 18.8, 0.98, 2200, False), (15.8, 12.4, 18.8, 0.98, 2200, False),  # Tier 1 outer
        (-7.6, 13.0, 18.8, 1.05, 2400, False),  (7.6, 13.0, 18.8, 1.05, 2400, False),   # Tier 1 stair flank
        (-4.2, 16.4, 24.0, 0.88, 2000, False),  (4.2, 16.4, 24.0, 0.88, 2000, False),   # Drum terrace flank
    ]
    for bx, by, bz, sc, en, is_hero in brazier_specs:
        if bz > 10.0:
            add_box("UpperPlinth", bx - 0.9, bx + 0.9, by - 0.9, by + 0.9, bz - 1.4, bz, mats["ashlar_trim"], col, 0.03)
        add_ornate_beast_ding(bx, by, bz, mats, col, lcol, scale=sc, energy=en, hero=is_hero)

    # 10. 4 Three-Streamer Qin Military Banners (EXACT v3.1)
    add_three_streamer_qin_banner(-21.5, 10.5, 12.8, 7.8, mats, col, tilt_x=-0.22, rot_z=-0.25)
    add_three_streamer_qin_banner(21.5, 10.5, 12.8, 7.8, mats, col, tilt_x=0.22, rot_z=0.25)
    add_three_streamer_qin_banner(-14.2, 15.5, 23.0, 8.8, mats, col, tilt_x=-0.16, rot_z=-0.28)
    add_three_streamer_qin_banner(14.2, 15.5, 23.0, 8.8, mats, col, tilt_x=0.16, rot_z=0.28)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_p = os.path.join(OUT_DIR, "Z17_函谷巨石雄关与主更鼓重台_v03_2_Polish.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_p)

    # EXACT v3.1 camera untouched!
    cam_d = bpy.data.cameras.new("Cam_Z17v3")
    cam_d.lens = 20.0; cam_d.clip_start = 0.2; cam_d.clip_end = 1000.0
    cam_o = bpy.data.objects.new("Cam_Z17v3", cam_d)
    cam_o.location = (0.0, -29.5, 2.85)
    cam_o.rotation_euler = (Vector((0.0, 15.0, 16.8)) - Vector(cam_o.location)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    # RENDER TO SEPARATE PREVIEW FIRST (never overwrite gallery image blindly!)
    jpg_p = os.path.join(OUT_DIR, "Z17_v3_2_preview.jpg")
    scene.render.filepath = jpg_p
    bpy.ops.render.render(write_still=True)
    print(f"[Z17 v3.2 Polish] Saved: {blend_p} | Preview: {jpg_p}")


if __name__ == "__main__":
    main()
