# -*- coding: utf-8 -*-
"""
QI-01 v30.0 TRUE 1-TO-1 AAA 2K PHOTOGRAMMETRY — H12_W4 24米深西声学螺旋钟井
Exact 1-to-1 match to H12_W4_24米深西声学螺旋钟井.jpg:
  - Colossal 33m-diameter x 38m-tall 12-sided circular 3-tier arched stone vertical bell shaft
  - Crowned by a jagged rough-hewn natural cavern rock chimney opening to blazing cyan daylight
  - Centerpiece Hero 1: Twin stacked colossal carved antique-bronze bells (upper 7.3m bell + lower
    5.2m bell) with sculpted scalloped lotus rims hanging dead-center on 3 heavy vertical iron chains
  - Centerpiece Hero 2: Symmetrical sweeping double curved stone staircases rising along the shaft
    wall above 5 recessed lower arched crypt niches + tall central misty back portal
  - Multi-tier warm blazing tripod braziers glowing inside 1F/2F/3F stone alcoves contrasting
    dramatically with vertical volumetric cyan skylight god-rays!
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import qi01_v12_lib as lib

OUT_BLEND = os.path.join(SCRIPT_DIR, "H12_W4_24米深西声学螺旋钟井_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H12_W4_24米深西声学螺旋钟井_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H12_BellShaftArch")
col_prop = bpy.data.collections.new("02_H12_TwinBellsProps")
col_lgt  = bpy.data.collections.new("03_H12_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# REAL 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_cold_qin_masonry(name, pack="castle_brick_07", uv_scale=0.66, val=0.22, bump_str=0.68,
                          tint_col=(0.44, 0.62, 0.72, 1.0)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, pack)
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.05
    hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.86
    tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.46
    rm_r.inputs["To Max"].default_value = 0.90
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.02
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.036
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_chiseled_qin_relief(name, uv_scale=0.58, val=0.22, tint_col=(0.46, 0.58, 0.62, 1.0)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["UV"], mp_st.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "defense_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n):
        nt.links.new(mp_st.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.08
    hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.86
    tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    mp_r = nt.nodes.new("ShaderNodeMapping")
    mp_r.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
    img_h = nt.nodes.new("ShaderNodeTexImage")
    img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", "qin_relief_height.png"), 'Non-Color')
    nt.links.new(mp_r.outputs["Vector"], img_h.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.15
    cr.color_ramp.elements[0].color = (0.50, 0.54, 0.54, 1.0)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])

    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = 'RGBA'
    mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.85
    nt.links.new(tint.outputs[2], mix_r.inputs[6])
    nt.links.new(cr.outputs["Color"], mix_r.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.8
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(mix_r.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.52
    rm_r.inputs["To Max"].default_value = 0.90
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.85
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.25
    bp.inputs["Distance"].default_value = 0.045
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_imperial_giant_bell_bronze():
    """Museum-grade sculpted antique olive-gold bronze with deep carved Qin cloud-scrolls for the twin giant bells!"""
    m = bpy.data.materials.new("H12_v30_ImperialBellBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.86
    bsdf.inputs["Specular IOR Level"].default_value = 0.60

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.35, 1.35, 1.35)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img_h = nt.nodes.new("ShaderNodeTexImage")
    img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", "qin_relief_height.png"), 'Non-Color')
    nt.links.new(mp.outputs["Vector"], img_h.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22
    cr.color_ramp.elements[0].color = (0.018, 0.024, 0.012, 1.0)
    em = cr.color_ramp.elements.new(0.54)
    em.color = (0.095, 0.088, 0.042, 1.0)
    cr.color_ramp.elements[2].position = 0.82
    cr.color_ramp.elements[2].color = (0.24, 0.20, 0.082, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.72
    nt.links.new(cr.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.62
    rm_r.inputs["To Max"].default_value = 0.26
    nt.links.new(img_h.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.15
    bp.inputs["Distance"].default_value = 0.030
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

mats["ashlar"]      = make_cold_qin_masonry("H12_v30_ColdQinMasonry", "castle_brick_07", uv_scale=0.66, val=0.17, bump_str=0.68)
mats["rock_chimney"]= make_cold_qin_masonry("H12_v30_JaggedRockChimney", "defense_wall", uv_scale=0.45, val=0.26, bump_str=0.85, tint_col=(0.48, 0.64, 0.72, 1.0))
mats["relief_cold"] = make_chiseled_qin_relief("H12_v30_CarvedQinRelief", uv_scale=0.58, val=0.17)
mats["bell_bronze"] = make_imperial_giant_bell_bronze()
mats["floor"]       = lib.make_v23_lush_moss_flagstone("H12_v30_MossyWetFloor")

m_chain = bpy.data.materials.new("H12_v30_ForgedIronChain")
m_chain.use_nodes = True
chb = m_chain.node_tree.nodes["Principled BSDF"]
chb.inputs["Base Color"].default_value = (0.045, 0.052, 0.055, 1.0)
chb.inputs["Metallic"].default_value = 0.88
chb.inputs["Roughness"].default_value = 0.38
mats["chain"] = m_chain

m_sky = bpy.data.materials.new("H12_v30_ShaftSkyEmitter")
m_sky.use_nodes = True
snt = m_sky.node_tree
snt.nodes.clear()
sout = snt.nodes.new("ShaderNodeOutputMaterial")
sem = snt.nodes.new("ShaderNodeEmission")
sem.inputs["Color"].default_value = (0.76, 0.94, 1.0, 1.0)
sem.inputs["Strength"].default_value = 40.0
snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])
mats["skylight"] = m_sky

# ==============================================================================
# TRUE SMOOTH ARCH HELPERS
# ==============================================================================
def build_smooth_arch_spandrel(name, hw, ar, z_spring, z_top, y_front, y_back, mat, col, parent=None, segs=24, uv=0.65):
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

def build_smooth_archivolt(name, r_in, r_out, z_spring, y_front, y_back, mat, col, parent=None, segs=24, uv=0.55):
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
# 1. CIRCULAR FLAGSTONE FLOOR + CENTRAL OCTAGONAL RESONANCE PIT + FOREGROUND PLAQUE!
# ==============================================================================
R_SHAFT = 16.8
N_FACETS = 12
FACET_W = 2.0 * R_SHAFT * math.tan(math.pi / N_FACETS)  # ~9.0m per facet!

lib.add_bevel_box("H12_FloorSlab", -22.0, 22.0, -22.0, 22.0, -0.45, 0.0, mats["floor"], col_arch, 0.0, uv=0.58)
# Central low octagonal carved resonance pit curb directly underneath the giant suspended bells!
bm_pit = bmesh.new()
for fi in range(8):
    a0, a1 = fi * math.tau / 8, (fi + 1) * math.tau / 8
    r_in, r_out = 2.95, 3.85
    pts = [
        (math.cos(a0) * r_in, math.sin(a0) * r_in),
        (math.cos(a1) * r_in, math.sin(a1) * r_in),
        (math.cos(a1) * r_out, math.sin(a1) * r_out),
        (math.cos(a0) * r_out, math.sin(a0) * r_out),
    ]
    vb = [bm_pit.verts.new((x, y, 0.0)) for x, y in pts]
    vt = [bm_pit.verts.new((x, y, 0.68)) for x, y in pts]
    bm_pit.faces.new(vt)
    for k in range(4):
        kn = (k + 1) % 4
        bm_pit.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
bmesh.ops.bevel(bm_pit, geom=bm_pit.edges[:], offset=0.05, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H12_CentralResonanceCurb", bm_pit, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.60)

# 4 Low flanking acoustic stone plinth blocks + carved foreground relief threshold plaque
for sx in (-5.6, 5.6):
    lib.add_bevel_box(f"H12_PlinthBlock_{int(sx)}", sx - 1.45, sx + 1.45, -3.2, -1.6, 0.0, 0.82, mats["relief_cold"], col_prop, 0.03)
lib.add_bevel_box("H12_ForeReliefPlaque", -4.8, 4.8, -10.2, -4.6, -0.02, 0.06, mats["relief_cold"], col_prop, 0.02, uv=0.45)

# ==============================================================================
# 2. 12-SIDED 3-TIER CIRCULAR VERTICAL BELL SHAFT (25.5m) + JAGGED ROCK CHIMNEY (38m)!
# ==============================================================================
TIERS = [
    (0.0,  9.2, 2.85, 5.20, False),  # 1F: tall ground arches
    (9.2,  8.0, 2.55, 4.10, True),   # 2F: gallery arches + open balustrade
    (17.2, 8.2, 2.45, 4.10, True),   # 3F: high gallery arches + open balustrade
]

for fi in range(N_FACETS):
    ang = fi * math.tau / N_FACETS  # fi=0 is North (+Y), fi=6 is South (-Y)
    fx, fy = math.sin(ang) * R_SHAFT, math.cos(ang) * R_SHAFT
    root = bpy.data.objects.new(f"H12_ShaftFacet_{fi}", None)
    root.location = (fx, fy, 0.0)
    root.rotation_euler = (0.0, 0.0, -ang)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = FACET_W * 0.5 + 0.12
    depth = 4.5
    for ti, (z0, th, ar, z_rel_spr, has_bal) in enumerate(TIERS):
        z_spr = z0 + z_rel_spr
        z_top = z0 + th
        p(lib.add_bevel_box(f"T{ti}_PL", -hw, -ar, -0.35, depth, z0, z_spr + 0.05, mats["ashlar"], col_arch, 0.03))
        p(lib.add_bevel_box(f"T{ti}_PR", ar, hw, -0.35, depth, z0, z_spr + 0.05, mats["ashlar"], col_arch, 0.03))
        build_smooth_arch_spandrel(f"T{ti}_Sp_{fi}", hw, ar, z_spr, z_top, -0.35, depth, mats["ashlar"], col_arch, parent=root, segs=20, uv=0.68)
        build_smooth_archivolt(f"T{ti}_Av_{fi}", ar - 0.02, ar + 0.52, z_spr, -0.68, -0.18, mats["relief_cold"], col_arch, parent=root, segs=20, uv=0.55)
        p(lib.add_bevel_box(f"T{ti}_Back", -hw, hw, depth - 0.4, depth + 0.4, z0, z_top, mats["ashlar"], col_arch, 0.0))
        p(lib.add_bevel_box(f"T{ti}_Floor", -hw, hw, -0.4, depth, z0 - 0.25, z0, mats["ashlar"], col_arch, 0.0))
        p(lib.add_bevel_box(f"T{ti}_Corn", -hw - 0.15, hw + 0.15, -1.05, 0.45, z_top - 0.48, z_top + 0.18, mats["relief_cold"], col_arch, 0.025))
        if has_bal:
            p(lib.add_bevel_box(f"T{ti}_BalB", -ar, ar, -0.92, -0.42, z0 + 0.18, z0 + 0.44, mats["relief_cold"], col_arch, 0.018))
            p(lib.add_bevel_box(f"T{ti}_BalT", -ar, ar, -0.96, -0.38, z0 + 1.32, z0 + 1.56, mats["relief_cold"], col_arch, 0.018))
            for bi in range(6):
                bx = -ar + 0.35 + bi * ((2 * ar - 0.70) / 5.0)
                p(lib.add_bevel_box(f"T{ti}_BalS", bx - 0.09, bx + 0.09, -0.82, -0.52, z0 + 0.44, z0 + 1.32, mats["relief_cold"], col_arch, 0.012))

# Crowning circular stone rim collar (z=25.4..26.6) + JAGGED ROUGH-HEWN NATURAL ROCK CHIMNEY (z=26.6..39.0)!
Z_CHIM_BOT = 25.4
Z_CHIM_TOP = 39.0
rng_ck = random.Random(1212)
bm_ch = bmesh.new()
n_rings_c, n_segs_c = 7, 24
c_rings = []
for ri in range(n_rings_c):
    t = ri / (n_rings_c - 1)
    z = Z_CHIM_BOT + t * (Z_CHIM_TOP - Z_CHIM_BOT)
    base_r = 15.6 - t * 5.2  # tapers inward from 15.6m to jagged 10.4m sky opening!
    ring = []
    for j in range(n_segs_c):
        a = j * math.tau / n_segs_c
        # Rugged natural jagged rock fracture crags!
        r_jit = base_r + (0.0 if ri == 0 else rng_ck.uniform(-1.65, 1.35))
        z_jit = z + (0.0 if ri in (0, n_rings_c - 1) else rng_ck.uniform(-0.65, 0.65))
        ring.append(bm_ch.verts.new((math.sin(a) * r_jit, math.cos(a) * r_jit, z_jit)))
    c_rings.append(ring)
for ri in range(n_rings_c - 1):
    for j in range(n_segs_c):
        jn = (j + 1) % n_segs_c
        bm_ch.faces.new((c_rings[ri][j], c_rings[ri + 1][j], c_rings[ri + 1][jn], c_rings[ri][jn]))
bmesh.ops.recalc_face_normals(bm_ch, faces=bm_ch.faces)
lib.finalize("H12_JaggedRockChimney", bm_ch, (0, 0, 0), mats["rock_chimney"], col_arch, smooth=False, uv=0.55)

# Blazing cyan-white sky emitter disk capping the top of the jagged rock chimney!
bm_sk = bmesh.new()
v_sk = [bm_sk.verts.new((math.sin(j * math.tau / 20) * 14.5, math.cos(j * math.tau / 20) * 14.5, Z_CHIM_TOP - 0.4)) for j in range(20)]
bm_sk.faces.new(list(reversed(v_sk)))
lib.finalize("H12_ShaftSkyEmitter", bm_sk, (0, 0, 0), mats["skylight"], col_arch)

# ==============================================================================
# 3. HERO 2: SYMMETRICAL SWEEPING DOUBLE CURVED GRAND STONE STAIRCASES + 5 CRYPT ARCHES!
# ==============================================================================
# Sweeping curved grand stone staircases hugging the rear inner arc (from +-110 deg up to +-14 deg, z = 0..8.8m!)
R_ST_IN = 11.4
R_ST_OUT = 15.6
N_STEPS = 34
for sgn in (-1, 1):
    bm_st = bmesh.new()
    bm_bal = bmesh.new()
    for si in range(N_STEPS):
        t0, t1 = si / N_STEPS, (si + 1) / N_STEPS
        # Sweeps from front-side (105 deg) gracefully around to back-center (14 deg)
        a0 = sgn * math.radians(105.0 - t0 * 91.0)
        a1 = sgn * math.radians(105.0 - t1 * 91.0)
        z_top = (si + 1) * (8.8 / N_STEPS)
        z_bot = max(0.0, z_top - 1.45)
        # Step wedge
        pts_in = [(math.sin(a0) * R_ST_IN, math.cos(a0) * R_ST_IN), (math.sin(a1) * R_ST_IN, math.cos(a1) * R_ST_IN)]
        pts_out = [(math.sin(a1) * R_ST_OUT, math.cos(a1) * R_ST_OUT), (math.sin(a0) * R_ST_OUT, math.cos(a0) * R_ST_OUT)]
        quad = pts_in + pts_out
        vb = [bm_st.verts.new((x, y, z_bot)) for x, y in quad]
        vt = [bm_st.verts.new((x, y, z_top)) for x, y in quad]
        bm_st.faces.new(vt)
        bm_st.faces.new(list(reversed(vb)))
        for k in range(4):
            kn = (k + 1) % 4
            bm_st.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
        # Carved curved inner stair balustrade coping & wall!
        am = (a0 + a1) * 0.5
        seg_l = R_ST_IN * abs(a1 - a0) + 0.12
        m_b = (Matrix.Translation((math.sin(am) * (R_ST_IN + 0.35), math.cos(am) * (R_ST_IN + 0.35), z_top + 0.65))
               @ Matrix.Rotation(-am, 4, 'Z')
               @ Matrix.Diagonal((seg_l, 0.58, 1.35, 1.0)))
        bmesh.ops.create_cube(bm_bal, size=1.0, matrix=m_b)
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"H12_GrandCurvedStair_{sgn}", bm_st, (0, 0, 0), mats["ashlar"], col_arch, uv=0.60)
    bmesh.ops.bevel(bm_bal, geom=bm_bal.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"H12_CurvedStairBalustrade_{sgn}", bm_bal, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.65)

# Supporting lower arched stone arcade wall directly beneath the curved stairs (5 crisp arched niches + central portal!)
for ang_deg, ar_n, z_spr_n, z_top_n in (
    (0.0,   2.45, 5.2, 9.2),
    (-24.0, 1.65, 4.2, 8.2),
    (24.0,  1.65, 4.2, 8.2),
    (-48.0, 1.50, 3.4, 6.8),
    (48.0,  1.50, 3.4, 6.8),
):
    a = math.radians(ang_deg)
    rx, ry = math.sin(a) * (R_ST_IN + 0.2), math.cos(a) * (R_ST_IN + 0.2)
    rn = bpy.data.objects.new(f"H12_UnderStairArch_{int(ang_deg)}", None)
    rn.location = (rx, ry, 0.0)
    rn.rotation_euler = (0.0, 0.0, -a)
    col_arch.objects.link(rn)
    hw_n = ar_n + 0.85
    for o in (
        lib.add_bevel_box("NPL", -hw_n, -ar_n, -0.35, 2.2, 0.0, z_spr_n + 0.05, mats["ashlar"], col_arch, 0.025),
        lib.add_bevel_box("NPR", ar_n, hw_n, -0.35, 2.2, 0.0, z_spr_n + 0.05, mats["ashlar"], col_arch, 0.025),
    ):
        o.parent = rn
    build_smooth_arch_spandrel(f"NSp_{int(ang_deg)}", hw_n, ar_n, z_spr_n, z_top_n, -0.35, 2.2, mats["ashlar"], col_arch, parent=rn, segs=18, uv=0.65)
    build_smooth_archivolt(f"NAv_{int(ang_deg)}", ar_n - 0.02, ar_n + 0.42, z_spr_n, -0.58, -0.15, mats["relief_cold"], col_arch, parent=rn, segs=18, uv=0.55)

# ==============================================================================
# 4. HERO 1: TWIN COLOSSAL SCULPTED BRONZE BELLS + 3 HEAVY VERTICAL IRON CHAINS!
# ==============================================================================
def add_giant_lotus_rim_bell(name, z_bottom, height, r_top, r_mouth, segs=48):
    """Sculpted imperial Chinese bronze bell with iconic 8-petal wavy scalloped lotus rim & relief waist bands!"""
    bm = bmesh.new()
    # Profile from domed crown down to flared mouth + hollow inner cavity
    prof = [
        (1.00, 0.02), (0.97, r_top * 0.55), (0.91, r_top * 0.90),
        (0.84, r_top * 1.00), (0.76, r_top * 1.03), (0.62, r_top * 1.08),
        (0.42, r_top * 1.18), (0.24, r_mouth * 0.84), (0.12, r_mouth * 0.96),
        (0.03, r_mouth * 1.03), (0.00, r_mouth * 1.00),
        (0.04, r_mouth * 0.86), (0.35, r_top * 0.88), (0.82, r_top * 0.72),
    ]
    rings = []
    for t, rad in prof:
        ring = []
        for j in range(segs):
            a = j * math.tau / segs
            # Classic subtle 8-lobed scalloped wavy lotus-petal rim near bottom mouth!
            lobe = math.cos(a * 8.0)
            scallop_r = 1.0 + (0.032 * lobe if t < 0.22 else 0.0)
            scallop_z = (0.14 * height * 0.16 * lobe) if t < 0.18 else 0.0
            z = z_bottom + t * height + scallop_z
            ring.append(bm.verts.new((math.cos(a) * rad * scallop_r, math.sin(a) * rad * scallop_r, z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(name, bm, (0, 0, 0), mats["bell_bronze"], col_prop, smooth=True, uv=0.55)

    # Raised bronze suspension loop crown at top of bell
    bm_cr = bmesh.new()
    bmesh.ops.create_cone(bm_cr, cap_ends=True, segments=16, radius1=r_top * 0.35, radius2=r_top * 0.24, depth=height * 0.12)
    lib.finalize(f"{name}_Crown", bm_cr, (0.0, 0.0, z_bottom + height + height * 0.05), mats["bell_bronze"], col_prop, smooth=True)

# Upper colossal bell (z = 8.4 .. 14.4m) + Lower secondary bell (z = 2.6 .. 7.2m) dead-center in shaft!
add_giant_lotus_rim_bell("H12_UpperColossalBell", z_bottom=8.4, height=6.0, r_top=1.95, r_mouth=2.95)
add_giant_lotus_rim_bell("H12_LowerSecondaryBell", z_bottom=2.6, height=4.6, r_top=1.18, r_mouth=1.82)

# 3 HEAVY VERTICAL FORGED IRON CHAINS running straight up into the sky chimney (x = -0.95, 0.0, +0.95)!
def add_vertical_chain(cx, cy, z0, z1, name):
    bm = bmesh.new()
    zc = z0
    idx = 0
    while zc < z1:
        rz = math.radians(90) if (idx % 2) else 0.0
        m = (Matrix.Translation((cx, cy, zc + 0.20))
             @ Matrix.Rotation(rz, 4, 'Z')
             @ Matrix.Diagonal((0.34, 0.14, 0.48, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
        zc += 0.36
        idx += 1
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(name, bm, (0, 0, 0), mats["chain"], col_prop)

add_vertical_chain(-0.95, 0.0, 14.0, 42.0, "H12_MainChain_L")
add_vertical_chain( 0.00, 0.0, 14.4, 42.0, "H12_MainChain_C")
add_vertical_chain( 0.95, 0.0, 14.0, 42.0, "H12_MainChain_R")
add_vertical_chain( 0.00, 0.0,  7.2,  9.6, "H12_InterBellChain")

# ==============================================================================
# 5. MULTI-TIER WARM BLAZING TRIPOD BRAZIERS + CYAN SKY GOD-RAY SPOTLIGHTS!
# ==============================================================================
# 1F foreground & rear portal braziers
lib.add_hero_brazier(-12.8, -8.5, 0.0, mats, col_prop, col_lgt, scale=0.95, energy=2600.0)
lib.add_hero_brazier( 12.8, -8.5, 0.0, mats, col_prop, col_lgt, scale=0.95, energy=2600.0)
lib.add_hero_brazier( -3.6, 10.2, 0.0, mats, col_prop, col_lgt, scale=0.72, energy=1800.0)
lib.add_hero_brazier(  3.6, 10.2, 0.0, mats, col_prop, col_lgt, scale=0.72, energy=1800.0)
# 2F & 3F gallery alcove warm glowing braziers (creating exact iconic fire-vs-cyan contrast!)
for z_b, r_b, angs, en in (
    (9.5,  16.2, (-68, 68, -22, 22), 2400.0),
    (17.5, 16.2, (-88, 88),          3200.0),
):
    for ad in angs:
        a = math.radians(ad)
        lib.add_hero_brazier(math.sin(a) * r_b, math.cos(a) * r_b, z_b, mats, col_prop, col_lgt, scale=0.82, energy=en)

for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

# Colossal vertical cyan skylight god-ray pouring straight down the 38m rock chimney (balanced, ZERO overexposure!)
ld_sky = bpy.data.lights.new("H12_ShaftSkyGodRay", type='SPOT')
ld_sky.energy = 460000.0
ld_sky.color = (0.56, 0.86, 1.0)
ld_sky.spot_size = math.radians(52.0)
ld_sky.spot_blend = 0.84
ld_sky.shadow_soft_size = 4.2
lo_sky = bpy.data.objects.new(ld_sky.name, ld_sky)
lo_sky.location = (0.0, 0.5, 37.5)
lo_sky.rotation_euler = (Vector((0.0, 0.0, 0.0)) - lo_sky.location).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(lo_sky)

# Subtle front-rim key lighting the twin sculpted antique bronze bells so every relief scroll gleams without blowing out!
ld_bk = bpy.data.lights.new("H12_TwinBellHeroKey", type='AREA')
ld_bk.shape = 'RECTANGLE'
ld_bk.size = 8.0
ld_bk.size_y = 12.0
ld_bk.energy = 3200.0
ld_bk.color = (0.78, 0.90, 0.85)
lo_bk = bpy.data.objects.new(ld_bk.name, ld_bk)
lo_bk.location = (-2.5, -8.5, 11.5)
lo_bk.rotation_euler = (Vector((0.0, 0.0, 9.5)) - lo_bk.location).to_track_quat('-Z', 'Y').to_euler()
lo_bk.visible_volume_scatter = False
lo_bk.visible_glossy = False
col_lgt.objects.link(lo_bk)

# Subtle cool shaft fill
ld_vf = bpy.data.lights.new("H12_ShaftCoolBounce", type='POINT')
ld_vf.energy = 12000.0
ld_vf.color = (0.48, 0.74, 0.86)
ld_vf.shadow_soft_size = 9.0
lo_vf = bpy.data.objects.new(ld_vf.name, ld_vf)
lo_vf.location = (0.0, -3.0, 16.0)
lo_vf.visible_volume_scatter = False
lo_vf.visible_glossy = False
col_lgt.objects.link(lo_vf)

# Mossy rubble tucked at base of curved stair walls
rng_rb = random.Random(1288)
bm_rb = bmesh.new()
for sgn in (-1, 1):
    for _ in range(14):
        rx = sgn * rng_rb.uniform(6.2, 10.5)
        ry = rng_rb.uniform(1.5, 6.5)
        sx, sy, sz = rng_rb.uniform(0.28, 0.95), rng_rb.uniform(0.22, 0.72), rng_rb.uniform(0.16, 0.45)
        m = (Matrix.Translation((rx, ry, sz * 0.42))
             @ Matrix.Rotation(rng_rb.uniform(-0.4, 0.4), 4, 'X')
             @ Matrix.Rotation(rng_rb.uniform(-0.4, 0.4), 4, 'Y')
             @ Matrix.Rotation(rng_rb.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        bmesh.ops.create_cube(bm_rb, size=1.0, matrix=m)
bmesh.ops.bevel(bm_rb, geom=bm_rb.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H12_StairBaseRubble", bm_rb, (0, 0, 0), mats["ashlar"], col_prop, uv=0.60)

# ==============================================================================
# 6. ATMOSPHERIC MISTY WORLD VOLUME + CYCLES OPTIX + DRAMATIC LOW-ANGLE HERO CAMERA!
# ==============================================================================
world = bpy.data.worlds.new("H12_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
bg = wnt.nodes.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.012, 0.022, 0.028, 1.0)
bg.inputs["Strength"].default_value = 0.15
wnt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

vol = wnt.nodes.new("ShaderNodeVolumeScatter")
vol.inputs["Color"].default_value = (0.50, 0.84, 0.96, 1.0)
vol.inputs["Density"].default_value = 0.0022
vol.inputs["Anisotropy"].default_value = 0.78
wnt.links.new(vol.outputs["Volume"], wout.inputs["Volume"])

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
print(f"V30_H12_DEVICE={scene.cycles.device}", flush=True)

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
scene.view_settings.exposure = -0.15

cam_d = bpy.data.cameras.new("H12_HeroCam")
cam_d.lens = 13.8
cam_d.clip_start = 0.1
cam_d.clip_end = 400.0
cam_o = bpy.data.objects.new("H12_HeroCam", cam_d)
cam_o.location = Vector((0.0, -15.6, 2.35))
cam_o.rotation_euler = (Vector((0.0, 2.0, 9.6)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(cam_o)
scene.camera = cam_o

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V30_H12_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_JPG
bpy.ops.render.render(write_still=True)
print(f"V30_H12_DONE: {OUT_JPG}", flush=True)
