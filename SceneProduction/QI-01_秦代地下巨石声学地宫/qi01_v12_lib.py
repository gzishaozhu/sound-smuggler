# -*- coding: utf-8 -*-
"""
QI-01 v12.2 AAA Movie-Grade Modular Material & Asset Library
- Deep cold charcoal-slate Qin basalt with AO crevices & real 3D mesh displacement
- Wet mossy dark flagstone shader with clearcoat water puddle reflections
- Physically accurate Blackbody fiery orange-gold flame shader (zero white clipping!)
- True edgeless 3D volumetric rising smoke clouds
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

TEX_V05 = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_写实标杆切片_v05_20261203\textures"
TEX_FLR = r"E:\game\ZH01_Blender_Rebuild\assets\stone_floor"
TEX_REL = r"E:\game\ZH01_Blender_Rebuild\assets\carved_cloud_height_v001.png"
TEX_V23 = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_秦代地下巨石声学地宫_v12_精雕逐厅版\textures_v23"
TEX_AAA = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

_IDX = 0

def next_idx():
    global _IDX
    _IDX += 1
    return _IDX

def load_img(path, colorspace='sRGB'):
    if not path or not os.path.isfile(path):
        return None
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img

def box_uv(mesh, scale=0.28):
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

def cyl_uv(mesh, u_scale=2.5, v_scale=0.22):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for lp in f.loops:
            v = lp.vert.co
            ang = (math.atan2(v.y, v.x) + math.pi) / math.tau
            lp[uv].uv = (ang * u_scale, v.z * v_scale)
    bm.to_mesh(mesh)
    bm.free()

def finalize(name, bm, loc, mat, col, uv=0.28, smooth=False, rot=(0, 0, 0), use_cyl_uv=False, u_scale=2.5):
    i = next_idx()
    mesh = bpy.data.meshes.new(f"{name}_{i}")
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    if use_cyl_uv:
        cyl_uv(mesh, u_scale=u_scale, v_scale=uv)
    else:
        box_uv(mesh, uv)
    obj = bpy.data.objects.new(f"{name}_{i}", mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

def add_hollow_scroll_to_bm(bm, mat_xform, r_out=0.088, length=0.78, segs=12):
    """Build a TRUE hollow double-walled rolled bamboo scroll tube (open dark center + concentric inner roll ring!)."""
    hz = length * 0.5
    for r_o, r_i in ((r_out, r_out * 0.72), (r_out * 0.56, r_out * 0.34)):
        v_fo = [bm.verts.new(mat_xform @ Vector((math.cos(j * math.tau / segs) * r_o, math.sin(j * math.tau / segs) * r_o, hz))) for j in range(segs)]
        v_fi = [bm.verts.new(mat_xform @ Vector((math.cos(j * math.tau / segs) * r_i, math.sin(j * math.tau / segs) * r_i, hz))) for j in range(segs)]
        v_bo = [bm.verts.new(mat_xform @ Vector((math.cos(j * math.tau / segs) * r_o, math.sin(j * math.tau / segs) * r_o, -hz))) for j in range(segs)]
        v_bi = [bm.verts.new(mat_xform @ Vector((math.cos(j * math.tau / segs) * r_i, math.sin(j * math.tau / segs) * r_i, -hz))) for j in range(segs)]
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((v_fo[j], v_fo[jn], v_bo[jn], v_bo[j]))  # outer wall
            bm.faces.new((v_fi[jn], v_fi[j], v_bi[j], v_bi[jn]))  # inner dark hollow wall
            bm.faces.new((v_fo[j], v_fi[j], v_fi[jn], v_fo[jn]))  # front scroll ring face
            bm.faces.new((v_bo[jn], v_bi[jn], v_bi[j], v_bo[j]))  # back scroll ring face

def add_bevel_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.03, uv=0.28):
    cx, cy, cz = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    if min(sx, sy, sz) < 0.008:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    if bevel > 0.002 and min(sx, sy, sz) > bevel * 2.5:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    return finalize(name, bm, (cx, cy, cz), mat, col, uv=uv)

# ==============================================================================
# 1. FILM-GRADE PBR SHADERS (v23.2 CINEMA PHOTOREALISM STANDARD:
#    FINE WEATHERED QIN ASHLAR, MONOCHROME CARVED QIN RELIEFS,
#    LUSH WET MOSSY FLAGSTONES, AGED OLIVE-GOLD CAST BRONZE)
# ==============================================================================

def make_v23_qin_ashlar(name, uv_scale=0.68, value=0.88, bump_str=0.76):
    """v24.0 TRUE AAA PHOTOGRAMMETRY QIN ASHLAR: real 2K defense_wall PBR + real lichen_rock damp moss + vertical water-leakage streaks + strong AO."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.50
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    sc = uv_scale * 0.72
    mp.inputs["Scale"].default_value = (sc, sc, sc)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # 1) REAL 2K PHOTOGRAMMETRY DEFENSE WALL STONE (ZERO drawn cartoon lines!)
    dw_dir = os.path.join(TEX_AAA, "defense_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = load_img(os.path.join(dw_dir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = load_img(os.path.join(dw_dir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = load_img(os.path.join(dw_dir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = load_img(os.path.join(dw_dir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Grade real stone into deep cold subterranean Qin blue-slate basalt
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.34
    hsv.inputs["Value"].default_value = 0.48 * value
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.78
    tint.inputs[7].default_value = (0.56, 0.78, 0.88, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 2) MACRO VERTICAL WATER-LEAKAGE & DAMP RUNOFF STREAKS (breaks tiling & adds ancient cave realism)
    mp_str = nt.nodes.new("ShaderNodeMapping")
    mp_str.inputs["Scale"].default_value = (0.38, 0.38, 0.08)
    nt.links.new(tc.outputs["Object"], mp_str.inputs["Vector"])
    ns_str = nt.nodes.new("ShaderNodeTexNoise")
    ns_str.inputs["Scale"].default_value = 1.4
    ns_str.inputs["Detail"].default_value = 8.0
    ns_str.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp_str.outputs["Vector"], ns_str.inputs["Vector"])
    cr_str = nt.nodes.new("ShaderNodeValToRGB")
    cr_str.color_ramp.elements[0].position = 0.38
    cr_str.color_ramp.elements[0].color = (0.48, 0.54, 0.56, 1.0)
    cr_str.color_ramp.elements[1].position = 0.72
    cr_str.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_str.outputs["Fac"], cr_str.inputs["Fac"])

    mix_str = nt.nodes.new("ShaderNodeMix")
    mix_str.data_type = 'RGBA'
    mix_str.blend_type = 'MULTIPLY'
    mix_str.inputs["Factor"].default_value = 0.72
    nt.links.new(tint.outputs[2], mix_str.inputs[6])
    nt.links.new(cr_str.outputs["Color"], mix_str.inputs[7])

    # 3) REAL 2K PHOTOGRAMMETRY LICHEN/MOSS LAYER (creeping organically across damp patches!)
    lr_dir = os.path.join(TEX_AAA, "lichen_rock")
    img_ma = nt.nodes.new("ShaderNodeTexImage"); img_ma.image = load_img(os.path.join(lr_dir, "Diffuse.jpg"), 'sRGB')
    nt.links.new(mp.outputs["Vector"], img_ma.inputs["Vector"])
    hsv_m = nt.nodes.new("ShaderNodeHueSaturation")
    hsv_m.inputs["Hue"].default_value = 0.54
    hsv_m.inputs["Saturation"].default_value = 1.35
    hsv_m.inputs["Value"].default_value = 0.24
    nt.links.new(img_ma.outputs["Color"], hsv_m.inputs["Color"])

    ns_m = nt.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 0.28
    ns_m.inputs["Detail"].default_value = 8.0
    ns_m.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.54
    cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_m.color_ramp.elements[1].position = 0.74
    cr_m.color_ramp.elements[1].color = (0.68, 0.68, 0.68, 1.0)
    nt.links.new(ns_m.outputs["Fac"], cr_m.inputs["Fac"])

    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = 'RGBA'
    nt.links.new(cr_m.outputs["Color"], mix_moss.inputs["Factor"])
    nt.links.new(mix_str.outputs[2], mix_moss.inputs[6])
    nt.links.new(hsv_m.outputs["Color"], mix_moss.inputs[7])

    # 4) STRONG AMBIENT OCCLUSION IN CORNERS & JOINTS
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_moss.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Real photographic roughness + velvety moss roughness (0.94)
    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.36
    rm_r.inputs["To Max"].default_value = 0.88
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = 'FLOAT'
    mix_r.inputs["B"].default_value = 0.94
    nt.links.new(cr_m.outputs["Color"], mix_r.inputs["Factor"])
    nt.links.new(rm_r.outputs["Result"], mix_r.inputs["A"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    # Real 2K Normal Map + Displacement micro-bump
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.05
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str * 0.55
    bp.inputs["Distance"].default_value = 0.04
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_v23_carved_qin_relief(name, uv_scale=0.60, bump_str=1.0):
    """v24.0 TRUE AAA ERODED PHOTOGRAMMETRY STONE CARVING: real 2K lichen_rock stone base + weathered chiseled Qin relief bump & subtle organic crevice AO (ZERO graphic decal lines!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.52
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Real 2K photogrammetry stone rock grain base (lichen_rock)
    mp_rock = nt.nodes.new("ShaderNodeMapping")
    mp_rock.inputs["Scale"].default_value = (uv_scale * 0.65, uv_scale * 0.65, uv_scale * 0.65)
    nt.links.new(tc.outputs["UV"], mp_rock.inputs["Vector"])
    lr_dir = os.path.join(TEX_AAA, "lichen_rock")
    img_ra = nt.nodes.new("ShaderNodeTexImage"); img_ra.image = load_img(os.path.join(lr_dir, "Diffuse.jpg"), 'sRGB')
    img_rr = nt.nodes.new("ShaderNodeTexImage"); img_rr.image = load_img(os.path.join(lr_dir, "Rough.jpg"), 'Non-Color')
    img_rn = nt.nodes.new("ShaderNodeTexImage"); img_rn.image = load_img(os.path.join(lr_dir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_ra, img_rr, img_rn):
        nt.links.new(mp_rock.outputs["Vector"], im.inputs["Vector"])

    # Grade base rock into cold weathered Qin blue-slate matching walls
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.30
    hsv.inputs["Value"].default_value = 0.46
    nt.links.new(img_ra.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
    tint.inputs[7].default_value = (0.56, 0.78, 0.88, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Subtle weathered Qin relief heightmap (eroded naturally by 2,200 years, never graphic black-and-white lines!)
    mp_rel = nt.nodes.new("ShaderNodeMapping")
    mp_rel.inputs["Scale"].default_value = (uv_scale * 0.95, uv_scale * 0.95, uv_scale * 0.95)
    nt.links.new(tc.outputs["UV"], mp_rel.inputs["Vector"])
    img_rel = nt.nodes.new("ShaderNodeTexImage")
    img_rel.image = load_img(os.path.join(TEX_V23, "qin_relief_height.png"), 'Non-Color')
    nt.links.new(mp_rel.outputs["Vector"], img_rel.inputs["Vector"])

    # Subtle crevice grime darkening (0.48 in grooves vs 1.0 on worn stone)
    cr_grime = nt.nodes.new("ShaderNodeValToRGB")
    cr_grime.color_ramp.elements[0].position = 0.25
    cr_grime.color_ramp.elements[0].color = (0.45, 0.50, 0.48, 1.0)
    cr_grime.color_ramp.elements[1].position = 0.75
    cr_grime.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_rel.outputs["Color"], cr_grime.inputs["Fac"])

    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = 'RGBA'
    mix_g.blend_type = 'MULTIPLY'
    mix_g.inputs["Factor"].default_value = 0.78
    nt.links.new(tint.outputs[2], mix_g.inputs[6])
    nt.links.new(cr_grime.outputs["Color"], mix_g.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_g.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.34
    rm_r.inputs["To Max"].default_value = 0.86
    nt.links.new(img_rr.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    # Combine REAL rock normal map + chiseled relief 3D bump!
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.95
    nt.links.new(img_rn.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str * 0.72
    bp.inputs["Distance"].default_value = 0.032
    nt.links.new(img_rel.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_v23_lush_moss_flagstone(name="V23_LushMossWetFlagstone"):
    """v24.0 TRUE AAA PHOTOGRAMMETRY MONASTERY FLAGSTONES + REAL LICHEN MOSS + MIRROR-WET PUDDLES!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # 1) REAL 2K PHOTOGRAMMETRY MONASTERY STONE FLOOR
    mf_dir = os.path.join(TEX_AAA, "monastery_stone_floor")
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = load_img(os.path.join(mf_dir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = load_img(os.path.join(mf_dir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = load_img(os.path.join(mf_dir, "nor_gl.jpg"), 'Non-Color')
    img_disp = nt.nodes.new("ShaderNodeTexImage"); img_disp.image = load_img(os.path.join(mf_dir, "Displacement.jpg"), 'Non-Color')
    for im in (img_d, img_r, img_n, img_disp):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.28
    hsv.inputs["Value"].default_value = 0.28
    nt.links.new(img_d.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.65
    tint.inputs[7].default_value = (0.62, 0.80, 0.88, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # 2) REAL 2K PHOTOGRAMMETRY LICHEN/MOSS CARPETS
    lr_dir = os.path.join(TEX_AAA, "lichen_rock")
    img_ma = nt.nodes.new("ShaderNodeTexImage"); img_ma.image = load_img(os.path.join(lr_dir, "Diffuse.jpg"), 'sRGB')
    nt.links.new(mp.outputs["Vector"], img_ma.inputs["Vector"])
    hsv_m = nt.nodes.new("ShaderNodeHueSaturation")
    hsv_m.inputs["Hue"].default_value = 0.54
    hsv_m.inputs["Saturation"].default_value = 1.55
    hsv_m.inputs["Value"].default_value = 0.34
    nt.links.new(img_ma.outputs["Color"], hsv_m.inputs["Color"])

    ns_moss = nt.nodes.new("ShaderNodeTexNoise")
    ns_moss.inputs["Scale"].default_value = 0.36
    ns_moss.inputs["Detail"].default_value = 8.0
    ns_moss.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], ns_moss.inputs["Vector"])
    cr_moss = nt.nodes.new("ShaderNodeValToRGB")
    cr_moss.color_ramp.elements[0].position = 0.48
    cr_moss.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_moss.color_ramp.elements[1].position = 0.68
    cr_moss.color_ramp.elements[1].color = (0.82, 0.82, 0.82, 1.0)
    nt.links.new(ns_moss.outputs["Fac"], cr_moss.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = 'RGBA'
    nt.links.new(cr_moss.outputs["Color"], mix_col.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_col.inputs[6])
    nt.links.new(hsv_m.outputs["Color"], mix_col.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.2
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(mix_col.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # 3) MIRROR-WET WATER PUDDLES ON BARE STONE (suppressed on velvety matte moss!)
    ns_pud = nt.nodes.new("ShaderNodeTexNoise")
    ns_pud.inputs["Scale"].default_value = 0.22
    ns_pud.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns_pud.inputs["Vector"])
    cr_cw = nt.nodes.new("ShaderNodeValToRGB")
    cr_cw.color_ramp.elements[0].position = 0.36
    cr_cw.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)
    cr_cw.color_ramp.elements[1].position = 0.58
    cr_cw.color_ramp.elements[1].color = (0.92, 0.92, 0.92, 1.0)
    cr_cr = nt.nodes.new("ShaderNodeValToRGB")
    cr_cr.color_ramp.elements[0].position = 0.36
    cr_cr.color_ramp.elements[0].color = (0.45, 0.45, 0.45, 1.0)
    cr_cr.color_ramp.elements[1].position = 0.58
    cr_cr.color_ramp.elements[1].color = (0.03, 0.03, 0.03, 1.0)
    nt.links.new(ns_pud.outputs["Fac"], cr_cw.inputs["Fac"])
    nt.links.new(ns_pud.outputs["Fac"], cr_cr.inputs["Fac"])

    inv_m = nt.nodes.new("ShaderNodeMath"); inv_m.operation = 'SUBTRACT'; inv_m.inputs[0].default_value = 1.0
    mul_cw = nt.nodes.new("ShaderNodeMath"); mul_cw.operation = 'MULTIPLY'
    nt.links.new(cr_moss.outputs["Color"], inv_m.inputs[1])
    nt.links.new(cr_cw.outputs["Color"], mul_cw.inputs[0])
    nt.links.new(inv_m.outputs["Value"], mul_cw.inputs[1])
    nt.links.new(mul_cw.outputs["Value"], bsdf.inputs["Coat Weight"])
    nt.links.new(cr_cr.outputs["Color"], bsdf.inputs["Coat Roughness"])

    # Real floor roughness blended with velvety moss (0.95)
    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.30
    rm_r.inputs["To Max"].default_value = 0.78
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = 'FLOAT'
    mix_r.inputs["B"].default_value = 0.95
    nt.links.new(cr_moss.outputs["Color"], mix_r.inputs["Factor"])
    nt.links.new(rm_r.outputs["Result"], mix_r.inputs["A"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.05
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.48
    bp.inputs["Distance"].default_value = 0.035
    nt.links.new(img_disp.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_v23_patina_carved_bronze(name, tex_name="qin_relief_height.png", uv_scale=1.0,
                                  col_groove=(0.022, 0.032, 0.016, 1.0),
                                  col_ridge=(0.18, 0.155, 0.064, 1.0), bump_str=0.82):
    """Museum-grade cast Qin bronze: aged dark olive-verdigris in grooves + burnished antique gold on raised relief ridges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = load_img(os.path.join(TEX_V23, tex_name), 'Non-Color')
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = col_groove
    cr.color_ramp.elements[1].position = 0.75
    cr.color_ramp.elements[1].color = col_ridge
    nt.links.new(img.outputs["Color"], cr.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.75
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.76
    nt.links.new(cr.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rcr = nt.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.25
    rcr.color_ramp.elements[0].color = (0.72, 0.72, 0.72, 1.0)
    rcr.color_ramp.elements[1].position = 0.78
    rcr.color_ramp.elements[1].color = (0.20, 0.20, 0.20, 1.0)
    nt.links.new(img.outputs["Color"], rcr.inputs["Fac"])
    nt.links.new(rcr.outputs["Color"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.04
    nt.links.new(img.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def create_v12_materials():
    mats = {}

    def make_stone(name, base_col, diff_p, rough_p, norm_p, bump_p=None,
                   uv_scale=1.0, bump_str=0.60, ao_dist=2.0, ao_dark=0.14,
                   rough_lo=0.45, rough_hi=0.88, wet_moss=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = load_img(diff_p, 'sRGB')
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])

        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.14
        hsv.inputs["Value"].default_value = 0.42
        nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])

        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.inputs["Factor"].default_value = 0.88
        tint.inputs[7].default_value = (*base_col, 1.0)
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        col_sock = tint.outputs[2]

        if wet_moss:
            # Dark mossy green patina in damp floor crevices
            n_moss = nt.nodes.new("ShaderNodeTexNoise")
            n_moss.inputs["Scale"].default_value = 0.55
            n_moss.inputs["Detail"].default_value = 8.0
            nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
            m_ramp = nt.nodes.new("ShaderNodeValToRGB")
            m_ramp.color_ramp.elements[0].position = 0.50
            m_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
            m_ramp.color_ramp.elements[1].position = 0.70
            m_ramp.color_ramp.elements[1].color = (0.62, 0.62, 0.62, 1.0)
            nt.links.new(n_moss.outputs["Fac"], m_ramp.inputs["Fac"])
            m_mix = nt.nodes.new("ShaderNodeMix")
            m_mix.data_type = 'RGBA'
            m_mix.blend_type = 'MIX'
            m_mix.inputs[7].default_value = (0.025, 0.068, 0.022, 1.0)
            nt.links.new(m_ramp.outputs["Color"], m_mix.inputs["Factor"])
            nt.links.new(col_sock, m_mix.inputs[6])
            col_sock = m_mix.outputs[2]

        # Strong Ambient Occlusion crevice darkening
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = ao_dist
        ao_r = nt.nodes.new("ShaderNodeValToRGB")
        ao_r.color_ramp.elements[0].position = 0.16
        ao_r.color_ramp.elements[0].color = (ao_dark, ao_dark, ao_dark, 1.0)
        ao_r.color_ramp.elements[1].position = 0.88
        ao_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(ao.outputs["AO"], ao_r.inputs["Fac"])
        ao_m = nt.nodes.new("ShaderNodeMix")
        ao_m.data_type = 'RGBA'
        ao_m.blend_type = 'MULTIPLY'
        ao_m.inputs["Factor"].default_value = 0.95
        nt.links.new(col_sock, ao_m.inputs[6])
        nt.links.new(ao_r.outputs["Color"], ao_m.inputs[7])
        nt.links.new(ao_m.outputs[2], bsdf.inputs["Base Color"])

        if wet_moss:
            # Anti-glare natural damp mossy stone (soft broken reflections, ZERO harsh white mirror squares!)
            n_wet = nt.nodes.new("ShaderNodeTexNoise")
            n_wet.inputs["Scale"].default_value = 0.55
            n_wet.inputs["Detail"].default_value = 8.0
            n_wet.inputs["Roughness"].default_value = 0.68
            nt.links.new(tc.outputs["Object"], n_wet.inputs["Vector"])
            w_r = nt.nodes.new("ShaderNodeValToRGB")
            w_r.color_ramp.elements[0].position = 0.36
            w_r.color_ramp.elements[0].color = (0.24, 0.24, 0.24, 1.0)
            w_r.color_ramp.elements[1].position = 0.65
            w_r.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1.0)
            nt.links.new(n_wet.outputs["Fac"], w_r.inputs["Fac"])
            nt.links.new(w_r.outputs["Color"], bsdf.inputs["Roughness"])
            bsdf.inputs["Coat Weight"].default_value = 0.18
            bsdf.inputs["Coat Roughness"].default_value = 0.26
        else:
            rt = nt.nodes.new("ShaderNodeTexImage")
            rt.image = load_img(rough_p, 'Non-Color')
            nt.links.new(mp.outputs["Vector"], rt.inputs["Vector"])
            rm = nt.nodes.new("ShaderNodeMapRange")
            rm.inputs[3].default_value = rough_lo
            rm.inputs[4].default_value = rough_hi
            nt.links.new(rt.outputs["Color"], rm.inputs["Value"])
            nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

        ntx = nt.nodes.new("ShaderNodeTexImage")
        ntx.image = load_img(norm_p, 'Non-Color')
        nt.links.new(mp.outputs["Vector"], ntx.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = 0.92
        nt.links.new(ntx.outputs["Color"], nmap.inputs["Color"])
        norm_sock = nmap.outputs["Normal"]

        if bump_p and os.path.isfile(bump_p):
            btx = nt.nodes.new("ShaderNodeTexImage")
            btx.image = load_img(bump_p, 'Non-Color')
            nt.links.new(mp.outputs["Vector"], btx.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.09
            nt.links.new(btx.outputs["Color"], bmp.inputs["Height"])
            nt.links.new(norm_sock, bmp.inputs["Normal"])
            norm_sock = bmp.outputs["Normal"]
        nt.links.new(norm_sock, bsdf.inputs["Normal"])
        return m

    mats["floor"] = make_v23_lush_moss_flagstone("V23_WetMossFlagstone")
    mats["mortar"] = make_stone(
        "V12_DarkMossMortar", (0.018, 0.052, 0.014),
        os.path.join(TEX_FLR, "diff.jpg"), os.path.join(TEX_FLR, "rough.jpg"),
        os.path.join(TEX_FLR, "nor_gl.jpg"),
        uv_scale=1.5, bump_str=0.4, ao_dist=1.0, ao_dark=0.12, rough_lo=0.80, rough_hi=0.96
    )
    mats["granite"] = make_v23_qin_ashlar("V23_ColdQinGranite", uv_scale=0.68, value=0.88, bump_str=0.76)
    mats["ceiling"] = make_v23_qin_ashlar("V23_DarkCeilingStone", uv_scale=0.66, value=0.68, bump_str=0.74)
    mats["relief"] = make_v23_carved_qin_relief("V23_CarvedCloudRelief", uv_scale=0.60, bump_str=1.0)
    mats["col_carved"] = make_v23_carved_qin_relief("V23_CarvedCloudColumn", uv_scale=0.56, bump_str=1.0)

    # BILLOWING 3D HETEROGENEOUS VOLUMETRIC MIST CLOUD SHADER (for sunlit cyan mist banks!)
    mmist = bpy.data.materials.new("V12_BillowingMist")
    mmist.use_nodes = True
    nt = mmist.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pvol = nt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.58, 0.86, 0.98, 1.0)
    pvol.inputs["Anisotropy"].default_value = 0.62
    nt.links.new(pvol.outputs["Volume"], out.inputs["Volume"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'SPHERICAL'
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"])
    nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.66
    nt.links.new(tc.outputs["Generated"], ns.inputs["Vector"])

    nr = nt.nodes.new("ShaderNodeValToRGB")
    nr.color_ramp.elements[0].position = 0.36
    nr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    nr.color_ramp.elements[1].position = 0.78
    nr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], nr.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], m1.inputs[0])
    nt.links.new(nr.outputs["Color"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    m2.inputs[1].default_value = 0.048
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], pvol.inputs["Density"])
    mats["mist_cloud"] = mmist

    def make_bronze(name, col, metallic=0.88, rough=0.34, bump_str=0.45):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Metallic"].default_value = metallic
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.2, 1.2, 1.2)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = load_img(os.path.join(TEX_V05, "rusty_metal_02", "Diffuse.jpg"), 'sRGB')
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.blend_type = 'MIX'
        mix.inputs["Factor"].default_value = 0.74
        mix.inputs[7].default_value = (*col, 1.0)
        nt.links.new(tex.outputs["Color"], mix.inputs[6])

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 1.2
        ao_m = nt.nodes.new("ShaderNodeMix")
        ao_m.data_type = 'RGBA'
        ao_m.blend_type = 'MULTIPLY'
        ao_m.inputs["Factor"].default_value = 0.88
        nt.links.new(mix.outputs[2], ao_m.inputs[6])
        nt.links.new(ao.outputs["Color"], ao_m.inputs[7])
        nt.links.new(ao_m.outputs[2], bsdf.inputs["Base Color"])

        rt = nt.nodes.new("ShaderNodeTexImage")
        rt.image = load_img(os.path.join(TEX_V05, "rusty_metal_02", "Rough.jpg"), 'Non-Color')
        nt.links.new(mp.outputs["Vector"], rt.inputs["Vector"])
        rm = nt.nodes.new("ShaderNodeMapRange")
        rm.inputs[3].default_value = max(0.18, rough - 0.14)
        rm.inputs[4].default_value = min(0.72, rough + 0.18)
        nt.links.new(rt.outputs["Color"], rm.inputs["Value"])
        nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

        btx = nt.nodes.new("ShaderNodeTexImage")
        btx.image = load_img(TEX_REL, 'Non-Color')
        nt.links.new(mp.outputs["Vector"], btx.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.05
        nt.links.new(btx.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    mats["bronze_verd"] = make_bronze("V12_BronzeVerdigris", (0.032, 0.095, 0.072), 0.94, 0.34, 0.95)
    mats["bronze_dark"] = make_bronze("V12_BronzeDark", (0.055, 0.036, 0.020), 0.94, 0.32, 0.65)
    mats["bronze_gold"] = make_bronze("V12_BronzeGold", (0.34, 0.22, 0.08), 0.95, 0.28, 0.75)

    # Aged 2,200-year-old Qin lacquered bamboo slips (with procedural grain + AO crevices!)
    mb = bpy.data.materials.new("V12_Bamboo")
    mb.use_nodes = True
    nt = mb.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf_b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_b.inputs["Roughness"].default_value = 0.56
    nt.links.new(bsdf_b.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (18.0, 2.5, 2.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nb = nt.nodes.new("ShaderNodeTexNoise")
    nb.inputs["Scale"].default_value = 3.5
    nb.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], nb.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.14, 0.095, 0.045, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (0.34, 0.24, 0.11, 1.0)
    nt.links.new(nb.outputs["Fac"], cr.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.18
    am = nt.nodes.new("ShaderNodeMix")
    am.data_type = 'RGBA'
    am.blend_type = 'MULTIPLY'
    am.inputs["Factor"].default_value = 0.85
    nt.links.new(cr.outputs["Color"], am.inputs[6])
    nt.links.new(ao.outputs["Color"], am.inputs[7])
    nt.links.new(am.outputs[2], bsdf_b.inputs["Base Color"])
    mats["bamboo"] = mb

    # Matte dark weathered antique bamboo for shelf scroll rolls (ZERO shiny orange-ball specular!)
    mb_sh = bpy.data.materials.new("V12_ShelfBambooMatte")
    mb_sh.use_nodes = True
    nt = mb_sh.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf_s = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_s.inputs["Roughness"].default_value = 0.88
    bsdf_s.inputs["Specular IOR Level"].default_value = 0.12
    nt.links.new(bsdf_s.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.025, 0.018, 0.009, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (0.078, 0.052, 0.024, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.32
    am = nt.nodes.new("ShaderNodeMix")
    am.data_type = 'RGBA'
    am.blend_type = 'MULTIPLY'
    am.inputs["Factor"].default_value = 0.94
    nt.links.new(cr.outputs["Color"], am.inputs[6])
    nt.links.new(ao.outputs["Color"], am.inputs[7])
    nt.links.new(am.outputs[2], bsdf_s.inputs["Base Color"])
    mats["bamboo_shelf"] = mb_sh

    # Glowing cyan skylight glass
    ms = bpy.data.materials.new("V12_Skylight")
    ms.use_nodes = True
    nt = ms.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.58, 0.88, 1.0, 1.0)
    em.inputs["Strength"].default_value = 14.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["skylight"] = ms

    # TRUE INCANDESCENT BLACKBODY FIRE SHADER (bright hot golden core + deep orange-red outer tips!)
    mf = bpy.data.materials.new("V12_RealisticFire")
    mf.use_nodes = True
    nt = mf.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 18.0
    nt.links.new(trans.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.2
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.70
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])

    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = 'SUBTRACT'
    nt.links.new(noise.outputs["Fac"], sub.inputs[0])
    mul_z = nt.nodes.new("ShaderNodeMath")
    mul_z.operation = 'MULTIPLY'
    mul_z.inputs[1].default_value = 0.84
    nt.links.new(sep.outputs["Z"], mul_z.inputs[0])
    nt.links.new(mul_z.outputs["Value"], sub.inputs[1])

    alpha_r = nt.nodes.new("ShaderNodeValToRGB")
    alpha_r.color_ramp.elements[0].position = 0.16
    alpha_r.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    alpha_r.color_ramp.elements[1].position = 0.34
    alpha_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(sub.outputs["Value"], alpha_r.inputs["Fac"])
    nt.links.new(alpha_r.outputs["Color"], mix_s.inputs["Fac"])

    col_r = nt.nodes.new("ShaderNodeValToRGB")
    col_r.color_ramp.elements[0].position = 0.16
    col_r.color_ramp.elements[0].color = (0.95, 0.08, 0.00, 1.0)
    e1 = col_r.color_ramp.elements.new(0.32)
    e1.color = (1.0, 0.36, 0.01, 1.0)
    col_r.color_ramp.elements[2].position = 0.54
    col_r.color_ramp.elements[2].color = (1.0, 0.86, 0.28, 1.0)
    nt.links.new(sub.outputs["Value"], col_r.inputs["Fac"])
    nt.links.new(col_r.outputs["Color"], em.inputs["Color"])
    mats["fire"] = mf

    # DELICATE WISPY 3D VOLUMETRIC SMOKE (starts ABOVE flame, never muddies the fire!)
    msm = bpy.data.materials.new("V12_SmokePlume")
    msm.use_nodes = True
    nt = msm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pvol = nt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.36, 0.40, 0.44, 1.0)
    pvol.inputs["Anisotropy"].default_value = 0.42
    nt.links.new(pvol.outputs["Volume"], out.inputs["Volume"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'SPHERICAL'
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"])
    nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.6
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Generated"], ns.inputs["Vector"])

    n_ramp = nt.nodes.new("ShaderNodeValToRGB")
    n_ramp.color_ramp.elements[0].position = 0.48
    n_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    n_ramp.color_ramp.elements[1].position = 0.80
    n_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], n_ramp.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], m1.inputs[0])
    nt.links.new(n_ramp.outputs["Color"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    m2.inputs[1].default_value = 0.72
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], pvol.inputs["Density"])
    mats["smoke"] = msm

    me = bpy.data.materials.new("V12_Embers")
    me.use_nodes = True
    nt = me.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.16, 0.005, 1.0)
    em.inputs["Strength"].default_value = 4.5
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["embers"] = me

    return mats

# ==============================================================================
# 2. SCULPTED HERO PROPS (TRUE 3D DISPLACED CLOUD COLUMNS, REAL BEVELED FLAGSTONES,
#    DARK BRONZE DING BRAZIER WITH FIERY ORANGE FLAME & VOLUMETRIC SMOKE)
# ==============================================================================

_CLOUD_TEX = None
def get_cloud_disp_tex():
    global _CLOUD_TEX
    if _CLOUD_TEX is None:
        t = bpy.data.textures.new("QinCloudDispTex", type='IMAGE')
        t.image = load_img(TEX_REL, 'Non-Color')
        _CLOUD_TEX = t
    return _CLOUD_TEX

def add_round_qin_column(x, y, z0, z1, radius, mats, col, high_detail_disp=False):
    """Monumental cylindrical Qin stone column with TRUE 3D displaced cloud relief on foreground heroes."""
    add_bevel_box("Col_Plinth1", x - radius * 1.48, x + radius * 1.48, y - radius * 1.48, y + radius * 1.48, z0, z0 + 0.36, mats["relief"], col, 0.04)
    add_bevel_box("Col_Plinth2", x - radius * 1.28, x + radius * 1.28, y - radius * 1.28, y + radius * 1.28, z0 + 0.36, z0 + 0.68, mats["relief"], col, 0.04)
    bm_b = bmesh.new()
    bmesh.ops.create_cone(bm_b, cap_ends=True, segments=32, radius1=radius * 1.18, radius2=radius * 1.04, depth=0.35)
    finalize("Col_BaseRing", bm_b, (x, y, z0 + 0.85), mats["relief"], col, smooth=True)

    shaft_h = (z1 - 1.15) - (z0 + 1.0)
    if high_detail_disp:
        # Subdivided high-res cylinder with REAL 3D Displace modifier from Qin cloud heightmap!
        segs = 64
        rings = 48
        bm_s = bmesh.new()
        ring_v = []
        for ri in range(rings + 1):
            t = ri / rings
            r = radius * (1.0 - 0.06 * t)
            zz = (t - 0.5) * shaft_h
            ring_v.append([bm_s.verts.new((math.cos(j * math.tau / segs) * r, math.sin(j * math.tau / segs) * r, zz)) for j in range(segs)])
        for ri in range(rings):
            for j in range(segs):
                jn = (j + 1) % segs
                bm_s.faces.new((ring_v[ri][j], ring_v[ri][jn], ring_v[ri + 1][jn], ring_v[ri + 1][j]))
        bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
        obj = finalize("Col_Shaft3D", bm_s, (x, y, z0 + 1.0 + shaft_h * 0.5), mats["col_carved"], col, uv=0.22, smooth=True, use_cyl_uv=True, u_scale=2.5)
        mod = obj.modifiers.new("CloudDisp", type='DISPLACE')
        mod.texture = get_cloud_disp_tex()
        mod.texture_coords = 'UV'
        mod.strength = 0.085
        mod.mid_level = 0.5
    else:
        bm_s = bmesh.new()
        bmesh.ops.create_cone(bm_s, cap_ends=True, segments=32, radius1=radius, radius2=radius * 0.94, depth=shaft_h)
        finalize("Col_Shaft", bm_s, (x, y, z0 + 1.0 + shaft_h * 0.5), mats["col_carved"], col, uv=0.22, smooth=True, use_cyl_uv=True, u_scale=2.5)

    for frac in (0.28, 0.68):
        bz = z0 + 1.0 + shaft_h * frac
        bm_r = bmesh.new()
        bmesh.ops.create_cone(bm_r, cap_ends=True, segments=32, radius1=radius * 1.05, radius2=radius * 1.05, depth=0.20)
        finalize("Col_Band", bm_r, (x, y, bz), mats["relief"], col, smooth=True)
    bm_n = bmesh.new()
    bmesh.ops.create_cone(bm_n, cap_ends=True, segments=32, radius1=radius * 0.96, radius2=radius * 1.18, depth=0.36)
    finalize("Col_Neck", bm_n, (x, y, z1 - 0.98), mats["relief"], col, smooth=True)
    add_bevel_box("Col_Cap1", x - radius * 1.26, x + radius * 1.26, y - radius * 1.26, y + radius * 1.26, z1 - 0.80, z1 - 0.42, mats["relief"], col, 0.04)
    add_bevel_box("Col_Cap2", x - radius * 1.52, x + radius * 1.52, y - radius * 1.52, y + radius * 1.52, z1 - 0.42, z1, mats["relief"], col, 0.05)

def add_3d_flagstone_paving(x1, x2, y1, y2, z_top, mats, col, tile_w=1.15, tile_h=0.95):
    """Real individual 3D beveled stone flagstones with slight uneven settle & dark mossy mortar bed underneath!"""
    add_bevel_box("Floor_MortarBed", x1, x2, y1, y2, z_top - 0.25, z_top - 0.025, mats["mortar"], col, 0.0)
    rng = random.Random(42)
    bm = bmesh.new()
    y = y1
    row = 0
    while y < y2:
        th = min(tile_h * rng.uniform(0.82, 1.18), y2 - y)
        x = x1 + (0.45 * tile_w if row % 2 == 1 else 0.0)
        if row % 2 == 1 and x1 < x:
            # Fill row-start half stone
            tw0 = x - x1 - 0.035
            if tw0 > 0.15:
                dz = rng.uniform(-0.010, 0.012)
                m = Matrix.Translation((x1 + tw0 * 0.5, y + th * 0.5, z_top - 0.03 + dz)) @ Matrix.Diagonal((tw0, th - 0.035, 0.06, 1.0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=m)
        while x < x2:
            tw = min(tile_w * rng.uniform(0.78, 1.24), x2 - x)
            if tw > 0.15 and th > 0.15:
                dz = rng.uniform(-0.012, 0.014)
                rx = rng.uniform(-0.010, 0.010)
                ry = rng.uniform(-0.010, 0.010)
                m = (Matrix.Translation((x + tw * 0.5, y + th * 0.5, z_top - 0.03 + dz))
                     @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y')
                     @ Matrix.Diagonal((tw - 0.036, th - 0.036, 0.06, 1.0)))
                bmesh.ops.create_cube(bm, size=1.0, matrix=m)
            x += tw
        y += th
        row += 1
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.014, segments=1, affect='EDGES', clamp_overlap=True)
    finalize("Floor_3DFlagstones", bm, (0, 0, 0), mats["floor"], col, uv=0.26)

def add_hero_brazier(x, y, z, mats, col, light_col, scale=1.0, energy=950.0):
    """Dark weathered bronze Qin Ding tripod cauldron with vivid fiery orange-gold flame & volumetric smoke."""
    for i in range(3):
        a = i * math.tau / 3.0 + 0.3
        lx, ly = x + math.cos(a) * 0.34 * scale, y + math.sin(a) * 0.34 * scale
        bm_l = bmesh.new()
        bmesh.ops.create_cone(bm_l, cap_ends=True, segments=10, radius1=0.048 * scale, radius2=0.075 * scale, depth=0.78 * scale)
        finalize("Brazier_Leg", bm_l, (lx, ly, z + 0.39 * scale), mats["bronze_dark"], col, smooth=True)
    bm = bmesh.new()
    segs = 22
    prof = [(0.0, 0.28), (0.18, 0.42), (0.45, 0.50), (0.78, 0.54), (0.92, 0.62), (1.0, 0.58)]
    rings = []
    for t, rr in prof:
        rings.append([bm.verts.new((math.cos(j * math.tau / segs) * rr * scale,
                                    math.sin(j * math.tau / segs) * rr * scale,
                                    t * 0.54 * scale)) for j in range(segs)])
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize("Brazier_Cauldron", bm, (x, y, z + 0.66 * scale), mats["bronze_dark"], col, smooth=True)
    for side in (-1, 1):
        add_bevel_box("Brazier_Ear", x + side * 0.56 * scale - 0.05 * scale, x + side * 0.56 * scale + 0.05 * scale,
                      y - 0.14 * scale, y + 0.14 * scale, z + 1.08 * scale, z + 1.38 * scale, mats["bronze_dark"], col, 0.015)
    bm_e = bmesh.new()
    bmesh.ops.create_uvsphere(bm_e, u_segments=12, v_segments=8, radius=0.42 * scale)
    for v in bm_e.verts:
        v.co.z *= 0.28
    finalize("Brazier_Embers", bm_e, (x, y, z + 1.15 * scale), mats["embers"], col, smooth=True)

    # 10 sharp curling fiery orange-gold flame ribbons (ZERO white washout!)
    rng = random.Random(int((x * 13 + y * 37) * 100))
    for fi in range(10):
        ang = fi * math.tau / 10.0 + rng.uniform(-0.2, 0.2)
        dist = rng.uniform(0.0, 0.20) * scale
        fh = rng.uniform(0.58, 1.18) * scale
        fw = rng.uniform(0.20, 0.34) * scale
        bm_f = bmesh.new()
        bmesh.ops.create_grid(bm_f, x_segments=4, y_segments=7, size=0.5)
        for v in bm_f.verts:
            tz = (v.co.y + 0.5)
            v.co.x *= fw * (1.0 - 0.85 * tz)
            v.co.z = tz * fh
            v.co.y = math.sin(tz * math.pi * 1.4) * 0.09 * scale * rng.uniform(-1, 1)
        finalize("Brazier_FireSheet", bm_f, (x + math.cos(ang) * dist, y + math.sin(ang) * dist, z + 1.14 * scale),
                 mats["fire"], col, smooth=True, rot=(0, 0, ang))

    # Delicate wispy 3D volumetric rising smoke positioned ABOVE the flame tip (never clouds the fire!)
    bm_sm = bmesh.new()
    bmesh.ops.create_cube(bm_sm, size=1.0, matrix=Matrix.Diagonal((1.25 * scale, 1.25 * scale, 3.2 * scale, 1.0)))
    finalize("Brazier_SmokeVol", bm_sm, (x, y, z + 3.15 * scale), mats["smoke"], col)

    # Natural physical warm firelight with inverse-square falloff!
    ld = bpy.data.lights.new(f"BrazierPt_{next_idx()}", type='POINT')
    ld.energy = energy * 1.45
    ld.color = (1.0, 0.38, 0.06)
    ld.shadow_soft_size = 0.22 * scale
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (x, y, z + 1.55 * scale)
    lo.visible_glossy = False
    light_col.objects.link(lo)

def add_oil_lamp(x, y, z, mats, col, light_col):
    bm_b = bmesh.new()
    bmesh.ops.create_cone(bm_b, cap_ends=True, segments=14, radius1=0.11, radius2=0.045, depth=0.08)
    finalize("Lamp_Base", bm_b, (x, y, z + 0.04), mats["bronze_dark"], col, smooth=True)
    bm_s = bmesh.new()
    bmesh.ops.create_cone(bm_s, cap_ends=True, segments=12, radius1=0.028, radius2=0.028, depth=0.13)
    finalize("Lamp_Stem", bm_s, (x, y, z + 0.135), mats["bronze_dark"], col, smooth=True)
    bm_d = bmesh.new()
    bmesh.ops.create_cone(bm_d, cap_ends=True, segments=16, radius1=0.075, radius2=0.16, depth=0.085)
    finalize("Lamp_Dish", bm_d, (x, y, z + 0.23), mats["bronze_gold"], col, smooth=True)
    bm_f = bmesh.new()
    bmesh.ops.create_grid(bm_f, x_segments=2, y_segments=4, size=0.5)
    for v in bm_f.verts:
        tz = v.co.y + 0.5
        v.co.x *= 0.08 * (1.0 - 0.78 * tz)
        v.co.z = tz * 0.20
        v.co.y = 0.0
    finalize("Lamp_Flame", bm_f, (x, y, z + 0.26), mats["fire"], col, smooth=True)
    ld = bpy.data.lights.new(f"LampPt_{next_idx()}", type='POINT')
    ld.energy = 38.0
    ld.color = (1.0, 0.42, 0.08)
    ld.shadow_soft_size = 0.06
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (x, y, z + 0.34)
    lo.visible_glossy = False
    light_col.objects.link(lo)
