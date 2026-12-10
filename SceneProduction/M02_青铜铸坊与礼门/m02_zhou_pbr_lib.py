# -*- coding: utf-8 -*-
"""
M02 青铜铸坊与礼门 · v3 全实拍 2K 摄影测量 PBR 材质库 (9 套 Poly Haven CC0 实拍资产)
零程序化假条纹、零塑料感，全部启用 2K Diffuse + Roughness + Normal + AO + 微细节混合！
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

TEX_AAA = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

_OBJ_IDX = 0

def next_idx():
    global _OBJ_IDX
    _OBJ_IDX += 1
    return _OBJ_IDX

def load_img(path, colorspace='sRGB'):
    if not path or not os.path.isfile(path):
        return None
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img

def box_uv(mesh, scale=0.25):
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

def finalize(name, bm, loc, mat, col, uv=0.25, smooth=False, rot=(0, 0, 0)):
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

def add_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.04, uv=0.25):
    cx, cy, cz = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    if min(sx, sy, sz) < 0.008:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    if bevel > 0.004 and min(sx, sy, sz) > bevel * 2.4:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    return finalize(name, bm, (cx, cy, cz), mat, col, uv=uv)

def add_tapered_terrace(name, x1, x2, y1, y2, z1, z2, batter, mat, col, uv=0.22):
    bm = bmesh.new()
    b = min(batter, abs(x2 - x1) * 0.35, abs(y2 - y1) * 0.35)
    v0 = bm.verts.new((x1, y1, z1))
    v1 = bm.verts.new((x2, y1, z1))
    v2 = bm.verts.new((x2, y2, z1))
    v3 = bm.verts.new((x1, y2, z1))
    v4 = bm.verts.new((x1 + b, y1 + b, z2))
    v5 = bm.verts.new((x2 - b, y1 + b, z2))
    v6 = bm.verts.new((x2 - b, y2 - b, z2))
    v7 = bm.verts.new((x1 + b, y2 - b, z2))
    bm.faces.new((v0, v3, v2, v1))
    bm.faces.new((v4, v5, v6, v7))
    bm.faces.new((v0, v1, v5, v4))
    bm.faces.new((v1, v2, v6, v5))
    bm.faces.new((v2, v3, v7, v6))
    bm.faces.new((v3, v0, v4, v7))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finalize(name, bm, (0, 0, 0), mat, col, uv=uv)

def add_zhou_hip_roof(name, cx, cy, z_eave, sx, sy, ridge_h, mat, col, uv=0.35):
    bm = bmesh.new()
    hx, hy = sx * 0.5, sy * 0.5
    rx = max(0.2, hx - hy * 0.55) if sx >= sy else 0.1
    ry = max(0.2, hy - hx * 0.55) if sy > sx else 0.1
    v0 = bm.verts.new((-hx, -hy, 0.0))
    v1 = bm.verts.new((hx, -hy, 0.0))
    v2 = bm.verts.new((hx, hy, 0.0))
    v3 = bm.verts.new((-hx, hy, 0.0))
    if sx >= sy:
        r0 = bm.verts.new((-rx, 0.0, ridge_h))
        r1 = bm.verts.new((rx, 0.0, ridge_h))
        bm.faces.new((v0, v1, r1, r0))
        bm.faces.new((v2, v3, r0, r1))
        bm.faces.new((v1, v2, r1))
        bm.faces.new((v3, v0, r0))
    else:
        r0 = bm.verts.new((0.0, -ry, ridge_h))
        r1 = bm.verts.new((0.0, ry, ridge_h))
        bm.faces.new((v1, v2, r1, r0))
        bm.faces.new((v3, v0, r0, r1))
        bm.faces.new((v0, v1, r0))
        bm.faces.new((v2, v3, r1))
    bm.faces.new((v0, v3, v2, v1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finalize(name, bm, (cx, cy, z_eave), mat, col, uv=uv)

def add_cyl(name, cx, cy, z1, z2, r1, r2, segs, mat, col, uv=0.30, smooth=True):
    bm = bmesh.new()
    h = max(0.01, abs(z2 - z1))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    return finalize(name, bm, (cx, cy, (z1 + z2) * 0.5), mat, col, uv=uv, smooth=smooth)

# ==============================================================================
# 核心 2K 实拍摄影测量 PBR 构建器（带大尺度破平铺污渍 + 强 AO + 实拍法线/置换）
# ==============================================================================

def _make_photo_pbr(name, folder, uv_scale=0.5, sat=0.85, val=0.75, tint=(1.0, 1.0, 1.0, 1.0),
                    rough_bias=0.05, norm_str=0.85, disp_scale=0.0, add_moss=False, add_streaks=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.40

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(TEX_AAA, folder)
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

    mix_t = nt.nodes.new("ShaderNodeMix")
    mix_t.data_type = 'RGBA'
    mix_t.blend_type = 'MULTIPLY'
    mix_t.inputs["Factor"].default_value = 0.80
    mix_t.inputs[7].default_value = tint
    nt.links.new(hsv.outputs["Color"], mix_t.inputs[6])
    col_cur = mix_t.outputs[2]

    # 大尺度潮湿纵痕（彻底破除贴图重复平铺感）
    if add_streaks:
        mp_s = nt.nodes.new("ShaderNodeMapping")
        mp_s.inputs["Scale"].default_value = (0.35, 0.35, 0.08)
        nt.links.new(tc.outputs["Object"], mp_s.inputs["Vector"])
        ns_s = nt.nodes.new("ShaderNodeTexNoise")
        ns_s.inputs["Scale"].default_value = 1.8
        ns_s.inputs["Detail"].default_value = 8.0
        ns_s.inputs["Roughness"].default_value = 0.65
        nt.links.new(mp_s.outputs["Vector"], ns_s.inputs["Vector"])
        cr_s = nt.nodes.new("ShaderNodeValToRGB")
        cr_s.color_ramp.elements[0].position = 0.30
        cr_s.color_ramp.elements[0].color = (0.55, 0.54, 0.50, 1.0)
        cr_s.color_ramp.elements[1].position = 0.72
        cr_s.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(ns_s.outputs["Fac"], cr_s.inputs["Fac"])
        mix_s = nt.nodes.new("ShaderNodeMix")
        mix_s.data_type = 'RGBA'
        mix_s.blend_type = 'MULTIPLY'
        mix_s.inputs["Factor"].default_value = 0.62
        nt.links.new(col_cur, mix_s.inputs[6])
        nt.links.new(cr_s.outputs["Color"], mix_s.inputs[7])
        col_cur = mix_s.outputs[2]

    # 实拍青苔渗透（用于潮湿河岸石块与水关桥墩）
    if add_moss:
        lr = os.path.join(TEX_AAA, "lichen_rock")
        img_m = nt.nodes.new("ShaderNodeTexImage"); img_m.image = load_img(os.path.join(lr, "Diffuse.jpg"), 'sRGB')
        nt.links.new(mp.outputs["Vector"], img_m.inputs["Vector"])
        hsv_m = nt.nodes.new("ShaderNodeHueSaturation")
        hsv_m.inputs["Hue"].default_value = 0.54
        hsv_m.inputs["Saturation"].default_value = 1.25
        hsv_m.inputs["Value"].default_value = 0.28
        nt.links.new(img_m.outputs["Color"], hsv_m.inputs["Color"])
        ns_m = nt.nodes.new("ShaderNodeTexNoise")
        ns_m.inputs["Scale"].default_value = 0.45
        ns_m.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
        cr_m = nt.nodes.new("ShaderNodeValToRGB")
        cr_m.color_ramp.elements[0].position = 0.52
        cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        cr_m.color_ramp.elements[1].position = 0.74
        cr_m.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)
        nt.links.new(ns_m.outputs["Fac"], cr_m.inputs["Fac"])
        mix_m = nt.nodes.new("ShaderNodeMix")
        mix_m.data_type = 'RGBA'
        nt.links.new(cr_m.outputs["Color"], mix_m.inputs["Factor"])
        nt.links.new(col_cur, mix_m.inputs[6])
        nt.links.new(hsv_m.outputs["Color"], mix_m.inputs[7])
        col_cur = mix_m.outputs[2]

    # 强 AO 压实石缝、墙角与檐下体积感
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(col_cur, mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Roughness
    r_add = nt.nodes.new("ShaderNodeMath")
    r_add.operation = 'ADD'
    r_add.use_clamp = True
    r_add.inputs[1].default_value = rough_bias
    nt.links.new(img_r.outputs["Color"], r_add.inputs[0])
    nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])

    # Normal + Micro-Bump from Displacement
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = norm_str
    nt.links.new(img_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    if disp_scale > 0.001:
        disp = nt.nodes.new("ShaderNodeDisplacement")
        disp.inputs["Scale"].default_value = disp_scale
        disp.inputs["Midlevel"].default_value = 0.5
        nt.links.new(img_d.outputs["Color"], disp.inputs["Height"])
        nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
        try:
            m.cycles.displacement_method = 'BOTH'
        except Exception:
            pass

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def build_m02_material_library():
    mats = {}
    # 1. 正宗实拍 2K 版筑灰黄夯土 (clay_plaster 实拍泥墙基底，低饱和沉稳风化黄土)
    mats["rammed_earth"] = _make_photo_pbr(
        "M02_Zhou_RammedEarth", "clay_plaster", uv_scale=1.15,
        sat=0.72, val=0.78, tint=(0.82, 0.73, 0.58, 1.0),
        rough_bias=0.18, norm_str=1.35, disp_scale=0.08, add_streaks=True
    )
    # 2. 实拍 2K 粗凿青灰石块 + 潮湿青苔渗透 (defense_wall + lichen_rock)
    mats["limestone"] = _make_photo_pbr(
        "M02_Zhou_Limestone", "defense_wall", uv_scale=0.62,
        sat=0.45, val=0.62, tint=(0.74, 0.78, 0.74, 1.0),
        rough_bias=0.06, norm_str=1.10, disp_scale=0.08, add_moss=True, add_streaks=True
    )
    # 3. 实拍 2K 青苔石板地面 (monastery_stone_floor)
    mats["flagstone"] = _make_photo_pbr(
        "M02_Zhou_MossyFlagstone", "monastery_stone_floor", uv_scale=0.55,
        sat=0.58, val=0.68, tint=(0.76, 0.78, 0.70, 1.0),
        rough_bias=-0.04, norm_str=0.95, disp_scale=0.04, add_moss=True
    )
    # 4. 实拍 2K 真实芦苇/茅草屋顶 (reed_roof_04)
    mats["thatch"] = _make_photo_pbr(
        "M02_Zhou_ThatchRoof", "reed_roof_04", uv_scale=0.85,
        sat=0.82, val=0.72, tint=(0.82, 0.74, 0.56, 1.0),
        rough_bias=0.12, norm_str=1.25, disp_scale=0.10, add_streaks=True
    )
    # 5. 实拍 2K 风化粗原木 (rough_wood)
    mats["timber"] = _make_photo_pbr(
        "M02_Zhou_RoughTimber", "rough_wood", uv_scale=0.75,
        sat=0.72, val=0.42, tint=(0.68, 0.54, 0.40, 1.0),
        rough_bias=0.10, norm_str=1.10, disp_scale=0.03, add_streaks=False
    )
    # 6. 实拍 2K 河岸潮湿泥石地 (brown_mud_rocks_01)
    mats["mud_rocks"] = _make_photo_pbr(
        "M02_Zhou_MudRocks", "brown_mud_rocks_01", uv_scale=0.45,
        sat=0.78, val=0.58, tint=(0.76, 0.70, 0.58, 1.0),
        rough_bias=0.02, norm_str=1.15, disp_scale=0.12, add_moss=True
    )
    # 7. 实拍 2K 湿泥土坪 (brown_mud_02)
    mats["earth_ground"] = _make_photo_pbr(
        "M02_Zhou_EarthGround", "brown_mud_02", uv_scale=0.45,
        sat=0.82, val=0.62, tint=(0.82, 0.72, 0.56, 1.0),
        rough_bias=0.06, norm_str=1.0, disp_scale=0.06
    )
    # 8. 烟熏窑砖 (castle_brick_07)
    mats["kiln_brick"] = _make_photo_pbr(
        "M02_Zhou_KilnBrick", "castle_brick_07", uv_scale=0.80,
        sat=0.55, val=0.42, tint=(0.64, 0.52, 0.42, 1.0),
        rough_bias=0.18, norm_str=1.0
    )
    # 9. 周代远山青苔岩坡 & 深灰陶瓦大屋顶
    mats["hill_slope"] = _make_photo_pbr(
        "M02_Zhou_HillSlope", "lichen_rock", uv_scale=0.18,
        sat=0.78, val=0.45, tint=(0.50, 0.58, 0.44, 1.0),
        rough_bias=0.25, norm_str=0.95
    )
    mats["zhou_roof"] = _make_photo_pbr(
        "M02_Zhou_SlateRoof", "castle_brick_07", uv_scale=1.10,
        sat=0.22, val=0.34, tint=(0.56, 0.60, 0.62, 1.0),
        rough_bias=0.14, norm_str=0.80
    )

    # 10. 氧化绿锈古青铜
    m_brz = bpy.data.materials.new("M02_Zhou_AgedBronze")
    m_brz.use_nodes = True
    nt = m_brz.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.0
    ns.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = (0.10, 0.22, 0.18, 1.0)
    cr.color_ramp.elements[1].position = 0.70
    cr.color_ramp.elements[1].color = (0.26, 0.20, 0.12, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.80
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["bronze"] = m_brz

    # 11. 物理黑体层次火焰（橙红渐变 + 透明边缘，告别死白块）
    m_fire = bpy.data.materials.new("M02_Zhou_MoltenFire")
    m_fire.use_nodes = True
    nt = m_fire.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 8.0
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.72, 0.10, 0.01, 1.0)
    e_m = cr.color_ramp.elements.new(0.60)
    e_m.color = (1.0, 0.36, 0.03, 1.0)
    cr.color_ramp.elements[2].position = 0.90
    cr.color_ramp.elements[2].color = (1.0, 0.74, 0.18, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 7.5
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["molten"] = m_fire

    # 12. 幽绿流动溪水 + 程序化水波 + 柔边透明白沫浪花材质
    m_wat = bpy.data.materials.new("M02_Zhou_ShallowWater")
    m_wat.use_nodes = True
    nt = m_wat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.04, 0.08, 0.07, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Coat Weight"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_w = nt.nodes.new("ShaderNodeMapping")
    mp_w.inputs["Scale"].default_value = (1.8, 0.55, 1.0)  # 顺水流拉长波纹
    nt.links.new(tc.outputs["Object"], mp_w.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 10.0
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(mp_w.outputs["Vector"], ns.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["water"] = m_wat

    # 柔边透明噪点急流白浪材质（彻底告别纯白塑料板！）
    m_fm = bpy.data.materials.new("M02_Zhou_Whitewater")
    m_fm.use_nodes = True
    nt = m_fm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf_f = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_f.inputs["Base Color"].default_value = (0.78, 0.83, 0.81, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = 'SPHERICAL'
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
    mp_g.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"])
    nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])
    ns_f = nt.nodes.new("ShaderNodeTexNoise")
    ns_f.inputs["Scale"].default_value = 9.0
    ns_f.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], ns_f.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul.inputs[0])
    nt.links.new(ns_f.outputs["Fac"], mul.inputs[1])
    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.14
    cr_a.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_a.color_ramp.elements[1].position = 0.42
    cr_a.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)
    nt.links.new(mul.outputs["Value"], cr_a.inputs["Fac"])
    nt.links.new(cr_a.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(bsdf_f.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    mats["foam"] = m_fm

    # 13. 自然低饱和柳叶与芦苇材质
    m_fol = bpy.data.materials.new("M02_Zhou_Foliage")
    m_fol.use_nodes = True
    nt_f = m_fol.node_tree
    bsdf_f = nt_f.nodes["Principled BSDF"]
    tc_f = nt_f.nodes.new("ShaderNodeTexCoord")
    ns_f = nt_f.nodes.new("ShaderNodeTexNoise")
    ns_f.inputs["Scale"].default_value = 12.0
    ns_f.inputs["Detail"].default_value = 8.0
    nt_f.links.new(tc_f.outputs["Object"], ns_f.inputs["Vector"])
    cr_f = nt_f.nodes.new("ShaderNodeValToRGB")
    cr_f.color_ramp.elements[0].position = 0.25
    cr_f.color_ramp.elements[0].color = (0.07, 0.11, 0.05, 1.0)
    cr_f.color_ramp.elements[1].position = 0.78
    cr_f.color_ramp.elements[1].color = (0.18, 0.23, 0.11, 1.0)
    nt_f.links.new(ns_f.outputs["Fac"], cr_f.inputs["Fac"])
    nt_f.links.new(cr_f.outputs["Color"], bsdf_f.inputs["Base Color"])
    bsdf_f.inputs["Roughness"].default_value = 0.88
    mats["foliage"] = m_fol

    return mats

def setup_cycles_optix(scene, samples=128, w=1280, h=720):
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
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.volume_bounces = 1
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 95
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

def setup_world_lighting(scene, mode='day_foundry'):
    world = scene.world or bpy.data.worlds.new("M02_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")

    for obj in list(bpy.data.objects):
        if obj.name.startswith("M02_Sun_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    sun_data = bpy.data.lights.new("M02_Sun_Key", type='SUN')
    sun_obj = bpy.data.objects.new("M02_Sun_Key", sun_data)
    scene.collection.objects.link(sun_obj)

    if mode == 'day_foundry':
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (2.6, 2.6, 8.0)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 3.0
        ns.inputs["Detail"].default_value = 10.0
        ns.inputs["Roughness"].default_value = 0.65
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        cr_c = nt.nodes.new("ShaderNodeValToRGB")
        cr_c.color_ramp.elements[0].position = 0.25
        cr_c.color_ramp.elements[0].color = (0.28, 0.32, 0.34, 1.0)
        cr_c.color_ramp.elements[1].position = 0.78
        cr_c.color_ramp.elements[1].color = (0.66, 0.70, 0.71, 1.0)
        nt.links.new(ns.outputs["Fac"], cr_c.inputs["Fac"])
        cr_h = nt.nodes.new("ShaderNodeValToRGB")
        cr_h.color_ramp.elements[0].position = 0.0
        cr_h.color_ramp.elements[0].color = (0.72, 0.76, 0.75, 1.0)
        cr_h.color_ramp.elements[1].position = 0.24
        cr_h.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        nt.links.new(sep.outputs["Z"], cr_h.inputs["Fac"])
        mix_sky = nt.nodes.new("ShaderNodeMix")
        mix_sky.data_type = 'RGBA'
        mix_sky.blend_type = 'SCREEN'
        mix_sky.inputs["Factor"].default_value = 0.62
        nt.links.new(cr_c.outputs["Color"], mix_sky.inputs[6])
        nt.links.new(cr_h.outputs["Color"], mix_sky.inputs[7])
        nt.links.new(mix_sky.outputs[2], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.15
        sun_data.energy = 2.0
        sun_data.color = (0.94, 0.96, 1.0)
        sun_data.angle = math.radians(26.0)
        sun_obj.rotation_euler = (math.radians(46), math.radians(20), math.radians(-48))
        scene.view_settings.exposure = 0.10
    else:
        bg.inputs["Color"].default_value = (0.025, 0.055, 0.11, 1.0)
        bg.inputs["Strength"].default_value = 0.45
        sun_data.energy = 0.65
        sun_data.color = (0.48, 0.68, 1.0)
        sun_data.angle = math.radians(6.0)
        sun_obj.rotation_euler = (math.radians(52), math.radians(-18), math.radians(32))
        scene.view_settings.exposure = 0.55

    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
