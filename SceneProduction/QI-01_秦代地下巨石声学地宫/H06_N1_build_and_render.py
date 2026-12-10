# -*- coding: utf-8 -*-
"""
QI-01 v23.0 Cinema Photorealism Benchmark — Scene 06/50: H06_N1_封声青铜巨门前厅
Breaks the "80-point clean CGI ceiling" with true feature-film ancient ruin realism:
1. Custom high-contrast Qin architectural textures (textures_v23/):
   - qin_ashlar_albedo + height: per-block weathered cold blue-slate variation, chipped joints, cracks, damp streaks & mossy seams!
   - qin_relief_height: razor-sharp Qin meander key-fret (回纹) + swirling dragon-cloud scrolls driving Color Crevice Darkening + Roughness + Bump!
   - qin_bronze_gate_height: intricate interlocking Qin acoustic labyrinth & dragon scrolls driving Verdigris-in-Grooves + Burnished Gold-on-Ridges!
2. LUSH, UNMISTAKABLE ANCIENT GREEN MOSS (青苔) growing thickly in all unevenly-settled wet flagstone joints & wall bases!
3. MASSIVE FOREGROUND CARVED RELIEF FRAMING PIERS at extreme left & right edges + true human-scale braziers (1:20 vs colossal 19m bronze gate!)
4. CINEMA CAMERA LOOK: AgX High Contrast, subtle physical lens DoF focused on the bronze gate, 4 diagonal cyan skylight god-rays & wet firelight puddles!
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

V12_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_秦代地下巨石声学地宫_v12_精雕逐厅版"
TEX_V23 = os.path.join(V12_DIR, "textures_v23")
if V12_DIR not in sys.path:
    sys.path.insert(0, V12_DIR)

import qi01_v12_lib as lib

OUT_BLEND = os.path.join(V12_DIR, "H06_N1_封声青铜巨门前厅_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H06_N1_封声青铜巨门前厅_v12.jpg")
os.makedirs(V12_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H06_Architecture")
col_prop = bpy.data.collections.new("02_H06_GateHallProps")
col_lgt = bpy.data.collections.new("03_H06_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# v23 FEATURE-FILM ANCIENT QIN RUIN PBR SHADERS
# ==============================================================================
def make_v23_qin_ashlar(name, uv_scale=0.35, value=0.88, bump_str=0.68):
    """Per-block weathered cold blue-slate Qin cut-stone with chipped joints, cracks, vertical damp streaks & lush base moss!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img_a = nt.nodes.new("ShaderNodeTexImage")
    img_a.image = bpy.data.images.load(os.path.join(TEX_V23, "qin_ashlar_albedo.png"), check_existing=True)
    img_h = nt.nodes.new("ShaderNodeTexImage")
    img_h.image = bpy.data.images.load(os.path.join(TEX_V23, "qin_ashlar_height.png"), check_existing=True)
    img_h.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs["Vector"], img_a.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img_h.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = value
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    # Lush green moss creeping in damp patches & near lower wall bases!
    ns_m = nt.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 0.35
    ns_m.inputs["Detail"].default_value = 7.0
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.52
    cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_m.color_ramp.elements[1].position = 0.76
    cr_m.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = 'RGBA'
    mix_moss.inputs["B"].default_value = (0.035, 0.115, 0.025, 1.0)  # true visible dark emerald moss!
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    nt.links.new(ns_m.outputs["Fac"], cr_m.inputs["Fac"])
    nt.links.new(cr_m.outputs["Color"], mix_moss.inputs["Factor"])
    nt.links.new(hsv.outputs["Color"], mix_moss.inputs["A"])

    # Deep crevice AO darkening
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 1.25
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(mix_moss.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness: wet sheen on stone face (0.38), rough matte in joints/moss (0.88)
    rcr = nt.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.20
    rcr.color_ramp.elements[0].color = (0.90, 0.90, 0.90, 1.0)
    rcr.color_ramp.elements[1].position = 0.78
    rcr.color_ramp.elements[1].color = (0.38, 0.38, 0.38, 1.0)
    nt.links.new(img_h.outputs["Color"], rcr.inputs["Fac"])
    nt.links.new(rcr.outputs["Color"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_v23_carved_qin_relief(name, uv_scale=0.55, bump_str=0.88):
    """HIGH-CONTRAST CARVED QIN MEANDER + DRAGON-CLOUD RELIEF: dark shadowed/mossy grooves + worn gleaming slate ridges!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.52
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img_r = nt.nodes.new("ShaderNodeTexImage")
    img_r.image = bpy.data.images.load(os.path.join(TEX_V23, "qin_relief_height.png"), check_existing=True)
    img_r.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs["Vector"], img_r.inputs["Vector"])

    # KEY SECRET OF READABLE CARVING: monochrome weathered Qin slate (dark crevices + muted slate ridges + strong 3D bump — NEVER white decals!)
    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.28
    cr_c.color_ramp.elements[0].color = (0.012, 0.022, 0.024, 1.0)  # deep shadowed carved groove
    cr_c.color_ramp.elements[1].position = 0.78
    cr_c.color_ramp.elements[1].color = (0.058, 0.082, 0.090, 1.0)  # matching weathered Qin blue-slate ridge
    nt.links.new(img_r.outputs["Color"], cr_c.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.85
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(cr_c.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    rcr = nt.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.25
    rcr.color_ramp.elements[0].color = (0.92, 0.92, 0.92, 1.0)
    rcr.color_ramp.elements[1].position = 0.80
    rcr.color_ramp.elements[1].color = (0.36, 0.36, 0.36, 1.0)
    nt.links.new(img_r.outputs["Color"], rcr.inputs["Fac"])
    nt.links.new(rcr.outputs["Color"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(img_r.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_v23_lush_moss_flagstone():
    """Ancient unevenly-weathered dark wet slate flagstones with LUSH VISIBLE EMERALD-OLIVE MOSS CARPETS & mirror puddles!"""
    m = bpy.data.materials.new("H06_v23_LushMossWetFlagstone")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img_d = nt.nodes.new("ShaderNodeTexImage")
    img_d.image = bpy.data.images.load(os.path.join(lib.TEX_FLR, "diff.jpg"), check_existing=True)
    img_n = nt.nodes.new("ShaderNodeTexImage")
    img_n.image = bpy.data.images.load(os.path.join(lib.TEX_FLR, "nor_gl.jpg"), check_existing=True)
    img_n.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs["Vector"], img_d.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img_n.inputs["Vector"])

    # Dark cold ancient wet slate base
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.25
    hsv.inputs["Value"].default_value = 0.22
    nt.links.new(img_d.outputs["Color"], hsv.inputs["Color"])

    # LUSH VISIBLE MOSS PATCHES (high-contrast emerald-olive green creeping across damp flagstones & joints!)
    ns_moss = nt.nodes.new("ShaderNodeTexNoise")
    ns_moss.inputs["Scale"].default_value = 0.42
    ns_moss.inputs["Detail"].default_value = 8.0
    ns_moss.inputs["Roughness"].default_value = 0.65
    cr_moss = nt.nodes.new("ShaderNodeValToRGB")
    cr_moss.color_ramp.elements[0].position = 0.44
    cr_moss.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_moss.color_ramp.elements[1].position = 0.64
    cr_moss.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)

    # Rich two-tone natural dark-olive/emerald moss color (cinematic damp cave moss, not neon green)
    cr_mcol = nt.nodes.new("ShaderNodeValToRGB")
    cr_mcol.color_ramp.elements[0].position = 0.35
    cr_mcol.color_ramp.elements[0].color = (0.016, 0.048, 0.010, 1.0)
    cr_mcol.color_ramp.elements[1].position = 0.78
    cr_mcol.color_ramp.elements[1].color = (0.052, 0.105, 0.018, 1.0)
    nt.links.new(tc.outputs["Object"], ns_moss.inputs["Vector"])
    nt.links.new(ns_moss.outputs["Fac"], cr_moss.inputs["Fac"])
    nt.links.new(ns_moss.outputs["Fac"], cr_mcol.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = 'RGBA'
    nt.links.new(cr_moss.outputs["Color"], mix_col.inputs["Factor"])
    nt.links.new(hsv.outputs["Color"], mix_col.inputs["A"])
    nt.links.new(cr_mcol.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # Mirror-wet puddles on bare stone vs velvety matte roughness (0.94) on moss!
    ns_pud = nt.nodes.new("ShaderNodeTexNoise")
    ns_pud.inputs["Scale"].default_value = 0.24
    ns_pud.inputs["Detail"].default_value = 5.0
    cr_cw = nt.nodes.new("ShaderNodeValToRGB")
    cr_cw.color_ramp.elements[0].position = 0.36
    cr_cw.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1.0)
    cr_cw.color_ramp.elements[1].position = 0.60
    cr_cw.color_ramp.elements[1].color = (0.92, 0.92, 0.92, 1.0)
    cr_cr = nt.nodes.new("ShaderNodeValToRGB")
    cr_cr.color_ramp.elements[0].position = 0.36
    cr_cr.color_ramp.elements[0].color = (0.48, 0.48, 0.48, 1.0)
    cr_cr.color_ramp.elements[1].position = 0.60
    cr_cr.color_ramp.elements[1].color = (0.035, 0.035, 0.035, 1.0)
    nt.links.new(tc.outputs["Object"], ns_pud.inputs["Vector"])
    nt.links.new(ns_pud.outputs["Fac"], cr_cw.inputs["Fac"])
    nt.links.new(ns_pud.outputs["Fac"], cr_cr.inputs["Fac"])

    # Suppress wet mirror coat wherever thick moss grows!
    inv_m = nt.nodes.new("ShaderNodeMath"); inv_m.operation = 'SUBTRACT'; inv_m.inputs[0].default_value = 1.0
    mul_cw = nt.nodes.new("ShaderNodeMath"); mul_cw.operation = 'MULTIPLY'
    nt.links.new(cr_moss.outputs["Color"], inv_m.inputs[1])
    nt.links.new(cr_cw.outputs["Color"], mul_cw.inputs[0])
    nt.links.new(inv_m.outputs["Value"], mul_cw.inputs[1])
    nt.links.new(mul_cw.outputs["Value"], bsdf.inputs["Coat Weight"])
    nt.links.new(cr_cr.outputs["Color"], bsdf.inputs["Coat Roughness"])

    # Base roughness: matte moss (0.94) vs damp slate (0.42)
    mr_r = nt.nodes.new("ShaderNodeMapRange")
    mr_r.inputs["To Min"].default_value = 0.42
    mr_r.inputs["To Max"].default_value = 0.94
    nt.links.new(cr_moss.outputs["Color"], mr_r.inputs["Value"])
    nt.links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.78
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_v23_patina_carved_bronze(name, tex_name, uv_scale=1.0, col_groove=(0.015, 0.052, 0.038, 1.0), col_ridge=(0.36, 0.27, 0.082, 1.0), bump_str=0.82):
    """MUSEUM-GRADE CAST BRONZE: oxidized verdigris green in recessed grooves + burnished antique gold on raised relief ridges!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.94
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(TEX_V23, tex_name), check_existing=True)
    img.image.colorspace_settings.name = 'Non-Color'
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
    nt.links.new(cr.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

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

mats["ashlar"] = lib.make_v23_qin_ashlar("H06_v24_AAA_QinAshlar", uv_scale=0.78, value=0.92, bump_str=0.80)
mats["relief_cold"] = lib.make_v23_carved_qin_relief("H06_v24_AAA_CarvedQinRelief", uv_scale=0.68, bump_str=1.0)
mats["floor"] = lib.make_v23_lush_moss_flagstone("H06_v24_AAA_MossyFlagstone")
mats["gate_laby"] = make_v23_patina_carved_bronze("H06_v23_GateLabyrinthBronze", "qin_bronze_gate_height.png", uv_scale=0.45, col_groove=(0.022, 0.032, 0.016, 1.0), col_ridge=(0.18, 0.155, 0.064, 1.0), bump_str=0.85)
mats["gate_dragon"] = make_v23_patina_carved_bronze("H06_v23_GateDragonGold", "qin_relief_height.png", uv_scale=0.65, col_groove=(0.026, 0.034, 0.016, 1.0), col_ridge=(0.30, 0.225, 0.072, 1.0), bump_str=0.92)
mats["gate_ridge"] = make_v23_patina_carved_bronze("H06_v23_GateBorderRidge", "qin_relief_height.png", uv_scale=1.2, col_groove=(0.020, 0.026, 0.014, 1.0), col_ridge=(0.15, 0.128, 0.052, 1.0), bump_str=0.45)
mats["bell_frame"] = make_v23_patina_carved_bronze("H06_v23_BellFrameBronze", "qin_relief_height.png", uv_scale=1.4, col_groove=(0.022, 0.032, 0.018, 1.0), col_ridge=(0.13, 0.11, 0.042, 1.0), bump_str=0.45)
mats["bell_gold"] = make_v23_patina_carved_bronze("H06_v23_ImperialBellGold", "qin_relief_height.png", uv_scale=1.2, col_groove=(0.040, 0.042, 0.020, 1.0), col_ridge=(0.32, 0.23, 0.072, 1.0), bump_str=0.40)
mats["drum_dark"] = make_v23_patina_carved_bronze("H06_v23_DarkAcousticDrum", "qin_relief_height.png", uv_scale=1.5, col_groove=(0.010, 0.018, 0.015, 1.0), col_ridge=(0.038, 0.048, 0.038, 1.0), bump_str=0.35)

# Soft icy-cyan skylight emitter (not blown-out pure white!)
m_sky = bpy.data.materials.new("H06_v23_SoftCyanSkylight")
m_sky.use_nodes = True
snt = m_sky.node_tree
snt.nodes.clear()
sout = snt.nodes.new("ShaderNodeOutputMaterial")
sem = snt.nodes.new("ShaderNodeEmission")
sem.inputs["Color"].default_value = (0.48, 0.78, 0.94, 1.0)
sem.inputs["Strength"].default_value = 14.0
snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])
mats["skylight"] = m_sky

# Lush dark-olive moss sub-bed beneath the uneven flagstones
m_moss_bed = bpy.data.materials.new("H06_v23_MossJointBed")
m_moss_bed.use_nodes = True
bsdf_mb = m_moss_bed.node_tree.nodes["Principled BSDF"]
bsdf_mb.inputs["Base Color"].default_value = (0.018, 0.055, 0.012, 1.0)
bsdf_mb.inputs["Roughness"].default_value = 0.94
mats["moss_bed"] = m_moss_bed

# ==============================================================================
# TRUE SMOOTH 180-DEGREE SEMICIRCULAR ARCH BUILDERS
# ==============================================================================
def build_smooth_arch_spandrel(name, hw, ar, z_spring, z_top, y_front, y_back, mat, col, parent=None, segs=28, uv=0.40):
    bm = bmesh.new()
    for i in range(segs):
        a0, a1 = math.pi * i / segs, math.pi * (i + 1) / segs
        x0, z0 = math.cos(a0) * ar, z_spring + math.sin(a0) * ar
        x1, z1 = math.cos(a1) * ar, z_spring + math.sin(a1) * ar
        def outer_pt(ang):
            ca, sa = math.cos(ang), math.sin(ang)
            if abs(ca) < 1e-4:
                return (0.0, z_top)
            tx = (hw / abs(ca))
            tz = ((z_top - z_spring) / max(sa, 1e-4)) if sa > 1e-4 else 1e9
            t = min(tx, tz)
            return (ca * t, z_spring + sa * t)
        ox0, oz0 = outer_pt(a0)
        ox1, oz1 = outer_pt(a1)
        vf0 = bm.verts.new((x0, y_front, z0)); vf1 = bm.verts.new((x1, y_front, z1))
        vf2 = bm.verts.new((ox1, y_front, oz1)); vf3 = bm.verts.new((ox0, y_front, oz0))
        vb0 = bm.verts.new((x0, y_back, z0)); vb1 = bm.verts.new((x1, y_back, z1))
        vb2 = bm.verts.new((ox1, y_back, oz1)); vb3 = bm.verts.new((ox0, y_back, oz0))
        bm.faces.new((vf0, vf1, vf2, vf3))
        bm.faces.new((vb1, vb0, vb3, vb2))
        bm.faces.new((vf0, vb0, vb1, vf1))
        bm.faces.new((vf3, vf2, vb2, vb3))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, smooth=False, uv=uv)
    if parent is not None:
        obj.parent = parent
    return obj

def build_smooth_archivolt(name, r_in, r_out, z_spring, y_front, y_back, mat, col, parent=None, segs=28, uv=0.52):
    bm = bmesh.new()
    for i in range(segs):
        a0, a1 = math.pi * i / segs, math.pi * (i + 1) / segs
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        vf0 = bm.verts.new((c0 * r_in, y_front, z_spring + s0 * r_in))
        vf1 = bm.verts.new((c1 * r_in, y_front, z_spring + s1 * r_in))
        vf2 = bm.verts.new((c1 * r_out, y_front, z_spring + s1 * r_out))
        vf3 = bm.verts.new((c0 * r_out, y_front, z_spring + s0 * r_out))
        vb0 = bm.verts.new((c0 * r_in, y_back, z_spring + s0 * r_in))
        vb1 = bm.verts.new((c1 * r_in, y_back, z_spring + s1 * r_in))
        vb2 = bm.verts.new((c1 * r_out, y_back, z_spring + s1 * r_out))
        vb3 = bm.verts.new((c0 * r_out, y_back, z_spring + s0 * r_out))
        bm.faces.new((vf0, vf1, vf2, vf3))
        bm.faces.new((vb1, vb0, vb3, vb2))
        bm.faces.new((vf0, vb0, vb1, vf1))
        bm.faces.new((vf3, vf2, vb2, vb3))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, smooth=False, uv=uv)
    if parent is not None:
        obj.parent = parent
    return obj

# ==============================================================================
# 1. COLOSSAL 38m x 64m ANCIENT MOSSY FLAGSTONE PLAZA (~36 TILES ACROSS x 64 ROWS DEEP!)
# ==============================================================================
HALL_HW = 19.0
rng_fl = random.Random(623)
bm_fl = bmesh.new()
tw, th = 1.12, 1.02
y = -24.5
row = 0
while y < 41.5:
    x = -20.5 - (tw * 0.5 if row % 2 else 0.0)
    while x < 20.5:
        cx, cy = x + tw * 0.5, y + th * 0.5
        jw = tw * rng_fl.uniform(0.93, 0.975)
        jh = th * rng_fl.uniform(0.93, 0.975)
        tz = rng_fl.uniform(-0.010, 0.014)
        rx = rng_fl.uniform(-0.012, 0.012)
        ry = rng_fl.uniform(-0.012, 0.012)
        rz = rng_fl.uniform(-0.014, 0.014)
        m = (Matrix.Translation((cx, cy, -0.05 + tz))
             @ Matrix.Rotation(rx, 4, 'X')
             @ Matrix.Rotation(ry, 4, 'Y')
             @ Matrix.Rotation(rz, 4, 'Z')
             @ Matrix.Diagonal((jw, jh, 0.12, 1.0)))
        bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        x += tw
    y += th
    row += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.018, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H06_AncientFlagstones", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.62)
lib.add_bevel_box("H06_MossJointBed", -22.0, 22.0, -25.0, 42.5, -0.14, -0.015, mats["moss_bed"], col_arch, 0.0)

# ==============================================================================
# 2. TITANIC 16.8m x 29.4m SOARING ARCHED ACOUSTIC-SEALING BRONZE GATE (Y = 40.0!)
# ==============================================================================
GY = 40.0
G_AR = 8.40
G_SPR = 21.0

lib.add_bevel_box("NorthWall_L", -22.0, -G_AR, GY - 0.5, GY + 2.2, 0.0, G_SPR + 0.05, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("NorthWall_R", G_AR, 22.0, GY - 0.5, GY + 2.2, 0.0, G_SPR + 0.05, mats["ashlar"], col_arch, 0.03)
build_smooth_arch_spandrel("NorthWall_ArchSpandrel", 22.0, G_AR, G_SPR, 41.0, GY - 0.5, GY + 2.2, mats["ashlar"], col_arch, segs=44, uv=0.68)
build_smooth_archivolt("GateFrame_ArchInner", G_AR - 0.05, G_AR + 0.90, G_SPR, GY - 1.15, GY - 0.25, mats["relief_cold"], col_arch, segs=44, uv=0.45)
build_smooth_archivolt("GateFrame_ArchOuter", G_AR + 0.88, G_AR + 1.80, G_SPR, GY - 1.52, GY - 0.45, mats["relief_cold"], col_arch, segs=44, uv=0.45)
for sgn in (-1, 1):
    lib.add_bevel_box("GateFrame_JambIn", sgn * (G_AR + 0.44) - 0.46, sgn * (G_AR + 0.44) + 0.46, GY - 1.15, GY - 0.25, 0.0, G_SPR + 0.05, mats["relief_cold"], col_arch, 0.025)
    lib.add_bevel_box("GateFrame_JambOut", sgn * (G_AR + 1.34) - 0.46, sgn * (G_AR + 1.34) + 0.46, GY - 1.52, GY - 0.45, 0.0, G_SPR + 0.05, mats["relief_cold"], col_arch, 0.03)
    lib.add_bevel_box("GateFrame_Plinth", sgn * (G_AR + 0.90) - 1.18, sgn * (G_AR + 0.90) + 1.18, GY - 1.72, GY - 0.20, 0.0, 2.05, mats["relief_cold"], col_arch, 0.03)
    lib.add_bevel_box("GateFrame_Impost", sgn * (G_AR + 0.90) - 1.20, sgn * (G_AR + 0.90) + 1.20, GY - 1.72, GY - 0.20, G_SPR - 0.58, G_SPR + 0.10, mats["relief_cold"], col_arch, 0.025)

def build_arched_bronze_door_leaf(side=-1):
    x_seam = side * 0.06
    # 1) Upper arched tympanum with high-contrast gilded Qin dragon-cloud carvings (verdigris grooves + gold ridges!)
    bm_top = bmesh.new()
    segs = 28
    for i in range(segs):
        if side > 0:
            a0, a1 = (math.pi * 0.5) * (i / segs), (math.pi * 0.5) * ((i + 1) / segs)
        else:
            a0, a1 = math.pi * 0.5 + (math.pi * 0.5) * (i / segs), math.pi * 0.5 + (math.pi * 0.5) * ((i + 1) / segs)
        x0, z0 = math.cos(a0) * G_AR, G_SPR + math.sin(a0) * G_AR
        x1, z1 = math.cos(a1) * G_AR, G_SPR + math.sin(a1) * G_AR
        v0 = bm_top.verts.new((x_seam, GY + 0.02, G_SPR))
        v1 = bm_top.verts.new((x0, GY + 0.02, z0))
        v2 = bm_top.verts.new((x1, GY + 0.02, z1))
        bm_top.faces.new((v0, v1, v2) if side > 0 else (v0, v2, v1))
    bmesh.ops.recalc_face_normals(bm_top, faces=bm_top.faces)
    lib.finalize(f"BronzeGate_Tympanum_{side}", bm_top, (0, 0, 0), mats["gate_dragon"], col_prop, smooth=False, uv=0.22)

    # 2) Lower leaf panels: intricate 2K labyrinth center + dragon-cloud upper/lower friezes!
    x_a, x_b = sorted((x_seam, side * G_AR))
    lib.add_bevel_box(f"BronzeGate_Lower_{side}", x_a, x_b, GY - 0.02, GY + 0.18, 0.0, G_SPR, mats["gate_laby"], col_prop, 0.02, uv=0.16)
    # Upper & lower carved dragon-cloud frieze plates scaled for soaring 16.8m x 29.4m gate!
    fx1, fx2 = sorted((side * 0.50, side * (G_AR - 0.42)))
    lib.add_bevel_box(f"Gate_UpperFrieze_{side}", fx1, fx2, GY - 0.14, GY + 0.06, 16.6, 20.4, mats["gate_dragon"], col_prop, 0.015, uv=0.22)
    lib.add_bevel_box(f"Gate_LowerFrieze_{side}", fx1, fx2, GY - 0.14, GY + 0.06, 0.85, 4.10, mats["gate_dragon"], col_prop, 0.015, uv=0.22)

    # 3) Sleek sculpted bronze center seam stile & horizontal panel rails
    lib.add_bevel_box(f"Gate_SeamStile_{side}", min(x_seam, side * 0.46), max(x_seam, side * 0.46), GY - 0.24, GY + 0.06, 0.0, G_SPR + G_AR - 0.08, mats["gate_ridge"], col_prop, 0.015)
    for rz in (0.55, 4.40, 16.30, 20.75):
        lib.add_bevel_box(f"Gate_Bar_{side}_{int(rz)}", min(x_seam, side * (G_AR - 0.04)), max(x_seam, side * (G_AR - 0.04)), GY - 0.24, GY + 0.06, rz - 0.18, rz + 0.18, mats["gate_ridge"], col_prop, 0.015)

    # 4) Sculpted 3D interlocking Qin acoustic-seal bronze meander ridges in center panel!
    laby_rects = [
        (0.62, 7.35, 4.95, 15.65),
        (1.34, 6.62, 5.95, 14.65),
        (2.06, 5.88, 6.95, 13.65),
        (2.78, 5.16, 7.95, 12.65),
    ]
    for li, (xa, xb, za, zb) in enumerate(laby_rects):
        ax1, ax2 = sorted((side * xa, side * xb))
        lib.add_bevel_box(f"Gate_LabyH1_{side}_{li}", ax1, ax2, GY - 0.22, GY + 0.04, zb - 0.13, zb + 0.13, mats["gate_ridge"], col_prop, 0.012)
        lib.add_bevel_box(f"Gate_LabyH2_{side}_{li}", ax1, ax2, GY - 0.22, GY + 0.04, za - 0.13, za + 0.13, mats["gate_ridge"], col_prop, 0.012)
        ox = side * xb
        lib.add_bevel_box(f"Gate_LabyV_{side}_{li}", ox - 0.13, ox + 0.13, GY - 0.22, GY + 0.04, za, zb, mats["gate_ridge"], col_prop, 0.012)
        if li % 2 == 0:
            ix = side * xa
            lib.add_bevel_box(f"Gate_LabyVi_{side}_{li}", ix - 0.12, ix + 0.12, GY - 0.22, GY + 0.04, za + 0.85, zb - 0.85, mats["gate_ridge"], col_prop, 0.012)

    bm_b = bmesh.new()
    bmesh.ops.create_uvsphere(bm_b, u_segments=20, v_segments=12, radius=0.58, matrix=Matrix.Diagonal((1.0, 0.44, 1.0, 1.0)))
    lib.finalize(f"Gate_Boss_{side}", bm_b, (side * 0.78, GY - 0.26, 10.30), mats["gate_dragon"], col_prop, smooth=True)

build_arched_bronze_door_leaf(-1)
build_arched_bronze_door_leaf(+1)

# ==============================================================================
# 3. TWIN MONUMENTAL IMPERIAL BRONZE BELL FRAMES (~1/3 HEIGHT OF 29.4m GATE!)
# ==============================================================================
def add_imperial_bell_frame(cx, cy):
    w_half = 2.45
    h_post = 7.20
    for sgn in (-1, 1):
        px = cx + sgn * w_half
        lib.add_bevel_box("BellFrame_Base1", px - 0.78, px + 0.78, cy - 0.84, cy + 0.84, 0.0, 0.48, mats["bell_frame"], col_prop, 0.035)
        lib.add_bevel_box("BellFrame_Base2", px - 0.52, px + 0.52, cy - 0.62, cy + 0.62, 0.48, 1.25, mats["bell_frame"], col_prop, 0.035)
        bm_p = bmesh.new()
        bmesh.ops.create_cone(bm_p, cap_ends=True, segments=16, radius1=0.25, radius2=0.20, depth=h_post - 1.20)
        lib.finalize("BellFrame_Pillar", bm_p, (px, cy, 1.20 + (h_post - 1.20) * 0.5), mats["bell_frame"], col_prop, smooth=True)
        lib.add_bevel_box("BellFrame_Cap", px - 0.55, px + 0.55, cy - 0.48, cy + 0.48, h_post - 0.16, h_post + 0.36, mats["bell_frame"], col_prop, 0.03)

    bm_arc = bmesh.new()
    segs = 22
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        x0 = cx - w_half - 0.58 + t0 * (2 * w_half + 1.16)
        x1 = cx - w_half - 0.58 + t1 * (2 * w_half + 1.16)
        z0 = h_post + 0.22 + math.sin(t0 * math.pi) * 1.48
        z1 = h_post + 0.22 + math.sin(t1 * math.pi) * 1.48
        xm, zm = (x0 + x1) * 0.5, (z0 + z1) * 0.5
        ang = math.atan2(z1 - z0, x1 - x0)
        seg_l = math.hypot(x1 - x0, z1 - z0) + 0.08
        bmesh.ops.create_cube(bm_arc, size=1.0, matrix=Matrix.Translation((xm, cy, zm)) @ Matrix.Rotation(-ang, 4, 'Y') @ Matrix.Diagonal((seg_l, 0.42, 0.46, 1.0)))
    bmesh.ops.bevel(bm_arc, geom=bm_arc.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("BellFrame_ArchBeam", bm_arc, (0, 0, 0), mats["bell_frame"], col_prop)

    bm_rod = bmesh.new()
    bmesh.ops.create_cone(bm_rod, cap_ends=True, segments=12, radius1=0.075, radius2=0.075, depth=1.80)
    lib.finalize("Bell_Rod", bm_rod, (cx, cy, h_post + 0.72), mats["bell_frame"], col_prop, smooth=True)

    bm_bell = bmesh.new()
    b_segs = 28
    prof = [(0.0, 1.08), (0.08, 0.98), (0.24, 0.80), (0.52, 0.68), (0.78, 0.58), (0.92, 0.46), (1.0, 0.24)]
    bh, br = 2.65, 1.12
    rings = [[bm_bell.verts.new((math.cos(j * math.tau / b_segs) * br * rr, math.sin(j * math.tau / b_segs) * br * rr, t * bh)) for j in range(b_segs)] for t, rr in prof]
    for i in range(len(rings) - 1):
        for j in range(b_segs):
            jn = (j + 1) % b_segs
            bm_bell.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm_bell.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm_bell, faces=bm_bell.faces)
    lib.finalize("ImperialBronzeBell", bm_bell, (cx, cy, 3.65), mats["bell_gold"], col_prop, smooth=True, uv=0.55)

add_imperial_bell_frame(-12.2, 34.4)
add_imperial_bell_frame(12.2, 34.4)

for sgn in (-1, 1):
    for dx, dy, dh in ((15.8, 36.6, 4.10), (17.5, 35.6, 3.25)):
        bm_d = bmesh.new()
        bmesh.ops.create_cone(bm_d, cap_ends=True, segments=22, radius1=0.88, radius2=0.78, depth=dh)
        lib.finalize("AcousticDrum", bm_d, (sgn * dx, dy, dh * 0.5), mats["drum_dark"], col_prop, smooth=True)

# ==============================================================================
# 4. MONUMENTAL 6-BAY TWO-TIER ARCADES (19.6m TALL WALLS x 64m LONG!) + FOREGROUND PIERS!
# ==============================================================================
def add_h06_side_bay(side, cy, width=9.3, depth=6.0):
    cx = side * HALL_HW
    rot_z = math.radians(90.0) if side < 0 else math.radians(-90.0)
    root = bpy.data.objects.new(f"H06_SideBay_{side}_{int(cy)}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = width * 0.5
    ar = hw * 0.64

    for ti, z0 in enumerate((0.0, 9.8)):
        h = 9.8
        z_spr = z0 + h - ar - 1.25
        p(lib.add_bevel_box("PierL", -hw, -ar, -0.45, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
        p(lib.add_bevel_box("PierR", ar, hw, -0.45, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
        p(lib.add_bevel_box("PilL", -hw - 0.20, -ar - 0.20, -0.92, -0.28, z0, z0 + h - 0.48, mats["relief_cold"], col_arch, 0.028, uv=0.52))
        p(lib.add_bevel_box("PilR", ar + 0.20, hw + 0.20, -0.92, -0.28, z0, z0 + h - 0.48, mats["relief_cold"], col_arch, 0.028, uv=0.52))

        build_smooth_arch_spandrel(f"Spandrel_T{ti}", hw, ar, z_spr, z0 + h - 0.46, -0.45, depth, mats["ashlar"], col_arch, parent=root, segs=24, uv=0.65)
        build_smooth_archivolt(f"Archivolt_T{ti}", ar - 0.02, ar + 0.48, z_spr, -0.74, -0.26, mats["relief_cold"], col_arch, parent=root, segs=24, uv=0.52)

        p(lib.add_bevel_box("Cornice", -hw - 0.28, hw + 0.28, -1.24, 0.40, z0 + h - 0.56, z0 + h + 0.10, mats["relief_cold"], col_arch, 0.03))
        p(lib.add_bevel_box("BackWall", -hw - 0.2, hw + 0.2, depth - 0.4, depth + 0.4, z0, z0 + h, mats["ceiling"], col_arch, 0.0))
        p(lib.add_bevel_box("TierFloor", -hw, hw, -0.4, depth, z0 - 0.26, z0, mats["ashlar"], col_arch, 0.0))

        if ti == 1:
            p(lib.add_bevel_box("Rail2_Base", -ar - 0.06, ar + 0.06, -0.46, 0.12, z0, z0 + 0.28, mats["relief_cold"], col_arch, 0.02))
            p(lib.add_bevel_box("Rail2_Top", -ar - 0.10, ar + 0.10, -0.52, 0.16, z0 + 1.35, z0 + 1.62, mats["relief_cold"], col_arch, 0.025))
            for bi in range(9):
                bu = -ar + 0.26 + bi * ((2 * ar - 0.52) / 8.0)
                p(lib.add_bevel_box("Rail2_Bal", bu - 0.085, bu + 0.085, -0.34, -0.02, z0 + 0.28, z0 + 1.35, mats["ashlar"], col_arch, 0.012))

for by in (-16.5, -7.2, 2.1, 11.4, 20.7, 30.0, 36.2):
    add_h06_side_bay(-1, by)
    add_h06_side_bay(+1, by)

# COLOSSAL FOREGROUND CARVED QIN RELIEF FRAMING PIERS at extreme left/right edges!
for sgn in (-1, 1):
    lib.add_bevel_box("ForeHeroPier", sgn * 17.6 - 1.50, sgn * 17.6 + 1.50, -16.2, -11.5, 0.0, 21.0, mats["relief_cold"], col_arch, 0.035, uv=0.45)
    lib.add_bevel_box("ForeHeroCap", sgn * 17.6 - 1.75, sgn * 17.6 + 1.75, -16.4, -11.3, 18.8, 19.8, mats["relief_cold"], col_arch, 0.035, uv=0.52)

# ==============================================================================
# 5. TITANIC 39.4m-TALL x 64m-LONG STONE BARREL VAULT + RIBS + 4 RECESSED CYAN SKYLIGHTS!
# ==============================================================================
Z_VAULT_SPR = 19.6
R_VAULT = 19.8

bm_v = bmesh.new()
n_arc = 44
n_y = 38
y_min, y_max = -24.5, 41.0
for j in range(n_y):
    y0 = y_min + (y_max - y_min) * (j / n_y)
    y1 = y_min + (y_max - y_min) * ((j + 1) / n_y)
    ym = (y0 + y1) * 0.5
    for i in range(n_arc):
        a0, a1 = math.pi * (i / n_arc), math.pi * ((i + 1) / n_arc)
        am = (a0 + a1) * 0.5
        is_sky_angle = (math.radians(52) < am < math.radians(64)) or (math.radians(116) < am < math.radians(128))
        is_sky_y = (11.5 < ym < 17.0) or (25.5 < ym < 31.0)
        if is_sky_angle and is_sky_y:
            continue
        v = [
            bm_v.verts.new((math.cos(a0) * R_VAULT, y0, Z_VAULT_SPR + math.sin(a0) * R_VAULT)),
            bm_v.verts.new((math.cos(a1) * R_VAULT, y0, Z_VAULT_SPR + math.sin(a1) * R_VAULT)),
            bm_v.verts.new((math.cos(a1) * R_VAULT, y1, Z_VAULT_SPR + math.sin(a1) * R_VAULT)),
            bm_v.verts.new((math.cos(a0) * R_VAULT, y1, Z_VAULT_SPR + math.sin(a0) * R_VAULT)),
        ]
        bm_v.faces.new((v[0], v[3], v[2], v[1]))
bmesh.ops.remove_doubles(bm_v, verts=bm_v.verts, dist=0.005)
bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
lib.finalize("H06_BarrelVault", bm_v, (0, 0, 0), mats["ashlar"], col_arch, smooth=False, uv=0.68)

for ry in (-20.0, -10.7, -1.4, 7.9, 17.2, 26.5, 35.8):
    build_smooth_archivolt(f"VaultRib_{int(ry)}", R_VAULT - 1.15, R_VAULT + 0.20, Z_VAULT_SPR, ry - 0.72, ry + 0.72, mats["ashlar"], col_arch, segs=44, uv=0.68)

# 4 RECESSED STONE-SHAFT SKYLIGHTS (2 per side, clearly visible along the 64m cathedral vault!)
for sgn in (-1, 1):
    ang_s = math.radians(58.0) if sgn > 0 else math.radians(122.0)
    rot_sk = (0, (math.pi * 0.5 - ang_s), 0)
    for sy_c in (14.2, 28.2):
        wx_c = math.cos(ang_s) * (R_VAULT + 1.4)
        wz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 1.4)
        bm_w = bmesh.new()
        for dx_w, dy_w, sx_w, sy_w in ((-2.45, 0.0, 0.45, 5.6), (2.45, 0.0, 0.45, 5.6), (0.0, -2.85, 5.2, 0.45), (0.0, 2.85, 5.2, 0.45)):
            bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((dx_w, dy_w, 0.0)) @ Matrix.Diagonal((sx_w, sy_w, 3.2, 1.0)))
        lib.finalize(f"SkylightShaft_{sgn}_{int(sy_c)}", bm_w, (wx_c, sy_c, wz_c), mats["ashlar"], col_arch, rot=rot_sk)
        sx_c = math.cos(ang_s) * (R_VAULT + 2.8)
        sz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 2.8)
        bm_sk = bmesh.new()
        bmesh.ops.create_cube(bm_sk, size=1.0, matrix=Matrix.Diagonal((5.0, 5.6, 0.25, 1.0)))
        lib.finalize("Vault_SkylightGlow", bm_sk, (sx_c, sy_c, sz_c), mats["skylight"], col_arch, rot=rot_sk)
        ld_sk = bpy.data.lights.new(f"VaultSkySpot_{sgn}_{int(sy_c)}", type='SPOT')
        ld_sk.energy = 520000.0
        ld_sk.color = (0.42, 0.84, 1.0)
        ld_sk.spot_size = math.radians(54.0)
        ld_sk.spot_blend = 0.82
        ld_sk.shadow_soft_size = 3.2
        lo_sk = bpy.data.objects.new(ld_sk.name, ld_sk)
        lo_sk.location = (math.cos(ang_s) * (R_VAULT - 0.5), sy_c, Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT - 0.5))
        target_pt = Vector((0.0, sy_c + 10.5, 16.0 if sy_c > 20 else 3.0))
        lo_sk.rotation_euler = (target_pt - Vector(lo_sk.location)).to_track_quat('-Z', 'Y').to_euler()
        col_lgt.objects.link(lo_sk)

# Soft atmospheric cool vault fill so the soaring 39.4m vault & 6-bay arcades read clearly in moody blue-slate!
ld_vf = bpy.data.lights.new("VaultCoolBounce", type='POINT')
ld_vf.energy = 115000.0
ld_vf.color = (0.40, 0.78, 0.96)
ld_vf.shadow_soft_size = 7.0
lo_vf = bpy.data.objects.new(ld_vf.name, ld_vf)
lo_vf.location = (0.0, 8.0, 26.0)
lo_vf.visible_volume_scatter = False
lo_vf.visible_glossy = False
col_lgt.objects.link(lo_vf)

# Subtle warm golden top highlight on the upper bronze dragon reliefs
ld_gd = bpy.data.lights.new("GateCrownGoldKey", type='SPOT')
ld_gd.energy = 48000.0
ld_gd.color = (1.0, 0.82, 0.48)
ld_gd.spot_size = math.radians(52.0)
ld_gd.spot_blend = 0.85
ld_gd.shadow_soft_size = 2.8
lo_gd = bpy.data.objects.new(ld_gd.name, ld_gd)
lo_gd.location = (0.0, 33.0, 29.5)
lo_gd.rotation_euler = (Vector((0.0, 40.0, 23.0)) - Vector(lo_gd.location)).to_track_quat('-Z', 'Y').to_euler()
lo_gd.visible_volume_scatter = False
col_lgt.objects.link(lo_gd)

lib.add_bevel_box("SouthWall_Back", -22.5, 22.5, -26.0, -24.5, 0.0, 41.0, mats["ashlar"], col_arch, 0.0)

# ==============================================================================
# 6. FOUR HUMAN-SCALE TRIPOD BRAZIERS (FULLY VISIBLE IN LOWER CORNERS!) + FRACTURED SLATE SHARDS
# ==============================================================================
lib.add_hero_brazier(-10.8, -7.8, 0.0, mats, col_prop, col_lgt, scale=1.08, energy=3200.0)
lib.add_hero_brazier(10.8, -7.8, 0.0, mats, col_prop, col_lgt, scale=1.08, energy=3200.0)
lib.add_hero_brazier(-15.2, 26.5, 0.0, mats, col_prop, col_lgt, scale=0.98, energy=3800.0)
lib.add_hero_brazier(15.2, 26.5, 0.0, mats, col_prop, col_lgt, scale=0.98, energy=3800.0)
for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

# Jagged fractured cold blue-slate stone shards scattered along left & right mid-foreground
def add_organic_rubble(cx, cy, count=20, spread=4.2, seed=7):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.9, spread * 0.9)
        sx, sy, sz = rng.uniform(0.18, 0.72), rng.uniform(0.14, 0.48), rng.uniform(0.08, 0.28)
        m = (Matrix.Translation((rx, ry, sz * 0.42))
             @ Matrix.Rotation(rng.uniform(-0.45, 0.45), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.45, 0.45), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.65, matrix=m)
        for v in ret['verts']:
            v.co.x += rng.uniform(-0.06, 0.06)
            v.co.y += rng.uniform(-0.06, 0.06)
            v.co.z += rng.uniform(-0.03, 0.03)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(f"RubblePile_{seed}", bm, (0, 0, 0), mats["ashlar"], col_prop, smooth=False, uv=0.65)

add_organic_rubble(-8.6, 2.5, count=22, spread=4.4, seed=601)
add_organic_rubble(8.6, 2.5, count=20, spread=4.2, seed=602)

# ==============================================================================
# 7. ATMOSPHERIC CYAN MIST + LOW-EYE-LEVEL CINEMA CAMERA (61.5m LONG CATHEDRAL SIGHTLINE!)
# ==============================================================================
bm_m = bmesh.new()
bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((38.0, 22.0, 32.0, 1.0)))
lib.finalize("Vol_GateMist", bm_m, (0.0, 28.0, 18.5), mats["mist_cloud"], col_lgt)

world = bpy.data.worlds.new("H06_v23_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.010, 0.026, 0.040, 1.0)
wbg.inputs["Strength"].default_value = 0.12
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.42, 0.84, 0.98, 1.0)
wvol.inputs["Density"].default_value = 0.0019
wvol.inputs["Anisotropy"].default_value = 0.80
wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])
wnt.links.new(wvol.outputs["Volume"], wout.inputs["Volume"])

scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'OPTIX')
    scene.cycles.device = 'GPU'
except Exception:
    scene.cycles.device = 'CPU'
print(f"V23_H06_DEVICE={scene.cycles.device}", flush=True)

scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 3
scene.cycles.transparent_max_bounces = 12
scene.cycles.volume_bounces = 0
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 96
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = -0.10

cam_d = bpy.data.cameras.new("H06_HeroCam")
cam_d.lens = 19.2
cam_d.clip_end = 500.0
cam_d.dof.use_dof = True
cam_d.dof.focus_distance = 60.0
cam_d.dof.aperture_fstop = 5.2
cam_o = bpy.data.objects.new("H06_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((0.0, -21.5, 2.15))
cam_o.rotation_euler = (Vector((0.0, 24.0, 14.6)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V23_H06_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"V23_H06_DONE: {OUT_RENDER}", flush=True)
