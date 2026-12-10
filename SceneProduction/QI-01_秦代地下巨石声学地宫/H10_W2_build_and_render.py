# -*- coding: utf-8 -*-
"""
QI-01 v29.0 TRUE 1-TO-1 AAA PHOTOGRAMMETRY — H10_W2 错层小篆律令碑林迷宫
Complete faithful rebuild matching H10_W2_错层小篆律令碑林迷宫.jpg 1-to-1:
  - Camera positioned left-of-center (-5.8, -18.2, 5.4) looking diagonally right (+3.4, 18.0, 3.8)
  - 2 HUGE visible jagged broken-stone skylights in upper-left ceiling pouring cool cyan-grey daylight
  - Crisp cool mossy grey-slate daylight mood (localized warm brazier accents, ZERO orange washout!)
  - Multi-tier deeply carved concentric stepped stone maze pits + narrow inlaid bronze channels
  - 32 slender chamfered-top dark granite Qin law stelae with unified relief crowns & subtle dark verdigris grooves
  - Massive richly carved Qin relief transverse arch bridges with stepped geometric shoulders
  - Lush mossy wet flagstone foreground terrace with carved scribe tables, scrolls, censers & mossy rubble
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H10_W2_错层小篆律令碑林迷宫_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H10_W2_错层小篆律令碑林迷宫_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H10_SteleMazeHall")
col_prop = bpy.data.collections.new("02_H10_LawStelaeProps")
col_lgt  = bpy.data.collections.new("03_H10_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# REAL 2K PHOTOGRAMMETRY MATERIALS (Cool Mossy Qin Slate Daylight Palette)
# ==============================================================================
def make_2k_qin_stone(name, pack="castle_brick_07", uv_scale=0.65, val=0.28, bump_str=0.70,
                      tint_col=(0.56, 0.68, 0.68, 1.0), moss_amt=0.18):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22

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
    hsv.inputs["Saturation"].default_value = 0.08
    hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.86
    tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Subtle organic damp & moss mottling
    ns_m = nt.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 0.42
    ns_m.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.52
    cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_m.color_ramp.elements[1].position = 0.80
    cr_m.color_ramp.elements[1].color = (moss_amt, moss_amt, moss_amt, 1.0)
    nt.links.new(ns_m.outputs["Fac"], cr_m.inputs["Fac"])

    mix_m = nt.nodes.new("ShaderNodeMix")
    mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.025, 0.058, 0.022, 1.0)
    nt.links.new(cr_m.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_m.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(mix_m.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.42
    rm_r.inputs["To Max"].default_value = 0.90
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.08
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.035
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

# Deep damp weathered mossy Qin granite/slate family (ZERO chalky white brick or white lichen!)
mats["ashlar"]      = make_2k_qin_stone("H10_v29_Ashlar", "castle_brick_07", uv_scale=0.66, val=0.16, bump_str=0.68, tint_col=(0.40, 0.52, 0.52, 1.0), moss_amt=0.18)
mats["step_stone"]  = make_2k_qin_stone("H10_v29_MazeStep", "monastery_stone_floor", uv_scale=0.58, val=0.13, bump_str=0.72, tint_col=(0.38, 0.50, 0.48, 1.0), moss_amt=0.30)
mats["stele_stone"] = make_2k_qin_stone("H10_v29_SteleGranite", "defense_wall", uv_scale=0.52, val=0.14, bump_str=0.56, tint_col=(0.42, 0.50, 0.46, 1.0), moss_amt=0.16)
mats["rubble_moss"] = make_2k_qin_stone("H10_v29_MossyRubble", "defense_wall", uv_scale=0.65, val=0.15, bump_str=0.76, tint_col=(0.34, 0.50, 0.32, 1.0), moss_amt=0.58)
mats["floor"]       = lib.make_v23_lush_moss_flagstone("H10_v29_MossyWetFloor")

# PHOTOREALISTIC CHISELED 2K QIN STONE RELIEF (2K defense_wall granite + subtle chiseled groove shading + 3D bump — ZERO white decals!)
def make_deep_qin_relief_stone(name, uv_scale=0.58):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.24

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
    hsv.inputs["Saturation"].default_value = 0.06
    hsv.inputs["Value"].default_value = 0.16
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.86
    tint.inputs[7].default_value = (0.44, 0.54, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    mp_r = nt.nodes.new("ShaderNodeMapping")
    mp_r.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
    rel_path = os.path.join(SCRIPT_DIR, "textures_v23", "qin_relief_height.png")
    img_h = nt.nodes.new("ShaderNodeTexImage")
    img_h.image = lib.load_img(rel_path, 'Non-Color')
    nt.links.new(mp_r.outputs["Vector"], img_h.inputs["Vector"])

    # Subtle carved cavity darkening (0.58 in deep chiseled grooves -> 1.0 on raised stone — natural monochrome carved granite!)
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.15
    cr.color_ramp.elements[0].color = (0.55, 0.58, 0.56, 1.0)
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
    ao.inputs["Distance"].default_value = 2.0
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
    bp.inputs["Distance"].default_value = 0.048
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

mats["relief_cold"] = make_deep_qin_relief_stone("H10_v29_DeepCarvedQinRelief", uv_scale=0.58)

# Subtle dark ancient oxidized verdigris-patina bronze (blends organically with dark granite!)
mats["verdigris_bronze"] = lib.make_v23_patina_carved_bronze(
    "H10_v29_VerdigrisInlay", "qin_relief_height.png", uv_scale=1.35,
    col_groove=(0.008, 0.022, 0.018, 1.0), col_ridge=(0.036, 0.072, 0.060, 1.0), bump_str=0.65
)
mats["aged_bronze"] = lib.make_v23_patina_carved_bronze(
    "H10_v29_AgedBronzeVessel", "qin_relief_height.png", uv_scale=1.50,
    col_groove=(0.014, 0.026, 0.020, 1.0), col_ridge=(0.11, 0.10, 0.052, 1.0), bump_str=0.58
)

# Weathered parchment/bamboo scrolls on foreground tables
m_scroll = bpy.data.materials.new("H10_v29_BambooScroll")
m_scroll.use_nodes = True
sbsdf = m_scroll.node_tree.nodes["Principled BSDF"]
sbsdf.inputs["Base Color"].default_value = (0.18, 0.16, 0.11, 1.0)
sbsdf.inputs["Roughness"].default_value = 0.82
mats["scroll"] = m_scroll

# Bright cool icy-cyan daylight skylight emitter
m_sky = bpy.data.materials.new("H10_v29_SkylightEmitter")
m_sky.use_nodes = True
snt = m_sky.node_tree
snt.nodes.clear()
sout = snt.nodes.new("ShaderNodeOutputMaterial")
sem = snt.nodes.new("ShaderNodeEmission")
sem.inputs["Color"].default_value = (0.76, 0.94, 1.0, 1.0)
sem.inputs["Strength"].default_value = 42.0
snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])
mats["skylight"] = m_sky

# Mossy sub-bed beneath uneven flagstones
m_moss_bed = bpy.data.materials.new("H10_v29_MossJointBed")
m_moss_bed.use_nodes = True
bsdf_mb = m_moss_bed.node_tree.nodes["Principled BSDF"]
bsdf_mb.inputs["Base Color"].default_value = (0.016, 0.052, 0.014, 1.0)
bsdf_mb.inputs["Roughness"].default_value = 0.94
mats["moss_bed"] = m_moss_bed

# ==============================================================================
# TRUE SMOOTH ARCH HELPERS (Supports both Semicircular & Basket-Handle Qin Arches!)
# ==============================================================================
def build_smooth_arch_spandrel(name, hw, ar, z_spring, z_top, y_front, y_back, mat, col, parent=None, segs=28, uv=0.65, z_squash=1.0):
    bm = bmesh.new()
    for i in range(segs):
        a0, a1 = math.pi * i / segs, math.pi * (i + 1) / segs
        x0, z0 = math.cos(a0) * ar, z_spring + math.sin(a0) * ar * z_squash
        x1, z1 = math.cos(a1) * ar, z_spring + math.sin(a1) * ar * z_squash
        def outer_pt(ang):
            ca, sa = math.cos(ang), math.sin(ang)
            if abs(ca) < 1e-4:
                return (0.0, z_top)
            tx = (hw / abs(ca))
            tz = ((z_top - z_spring) / max(sa * z_squash, 1e-4)) if sa > 1e-4 else 1e9
            t = min(tx, tz)
            return (ca * t, z_spring + sa * z_squash * t)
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

def build_smooth_archivolt(name, r_in, r_out, z_spring, y_front, y_back, mat, col, parent=None, segs=28, uv=0.55, z_squash=1.0):
    bm = bmesh.new()
    for i in range(segs):
        a0, a1 = math.pi * i / segs, math.pi * (i + 1) / segs
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        vf0 = bm.verts.new((c0 * r_in, y_front, z_spring + s0 * r_in * z_squash))
        vf1 = bm.verts.new((c1 * r_in, y_front, z_spring + s1 * r_in * z_squash))
        vf2 = bm.verts.new((c1 * r_out, y_front, z_spring + s1 * r_out * z_squash))
        vf3 = bm.verts.new((c0 * r_out, y_front, z_spring + s0 * r_out * z_squash))
        vb0 = bm.verts.new((c0 * r_in, y_back, z_spring + s0 * r_in * z_squash))
        vb1 = bm.verts.new((c1 * r_in, y_back, z_spring + s1 * r_in * z_squash))
        vb2 = bm.verts.new((c1 * r_out, y_back, z_spring + s1 * r_out * z_squash))
        vb3 = bm.verts.new((c0 * r_out, y_back, z_spring + s0 * r_out * z_squash))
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
# 1. GRAND 36m x 72m MULTI-LEVEL STEPPED SUNKEN MAZE + MOSSY FOREGROUND TERRACE!
# ==============================================================================
HALL_HW = 17.8

lib.add_bevel_box("H10_SunkenPitFloor", -19.5, 19.5, -26.0, 68.0, -2.05, -1.65, mats["floor"], col_arch, 0.0, uv=0.55)
lib.add_bevel_box("H10_MossJointBed", -19.5, 19.5, -26.0, 68.0, -2.10, -1.72, mats["moss_bed"], col_arch, 0.0)

# Lush mossy uneven flagstone foreground terrace (Y = -24.0 .. -8.2, Z = 0.0)
rng_fl = random.Random(1010)
bm_fl = bmesh.new()
tw, th = 1.05, 0.96
y = -24.0
row = 0
while y < -8.0:
    x = -18.5 - (tw * 0.5 if row % 2 else 0.0)
    while x < 18.5:
        cx, cy = x + tw * 0.5, y + th * 0.5
        jw = tw * rng_fl.uniform(0.92, 0.975)
        jh = th * rng_fl.uniform(0.92, 0.975)
        tz = rng_fl.uniform(-0.015, 0.018)
        m = (Matrix.Translation((cx, cy, -0.06 + tz))
             @ Matrix.Rotation(rng_fl.uniform(-0.014, 0.014), 4, 'X')
             @ Matrix.Rotation(rng_fl.uniform(-0.014, 0.014), 4, 'Y')
             @ Matrix.Diagonal((jw, jh, 0.14, 1.0)))
        bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        x += tw
    y += th
    row += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.018, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H10_ForeTerraceFlagstones", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.58)
lib.add_bevel_box("H10_ForeTerraceSub", -19.0, 19.0, -24.5, -8.0, -1.70, -0.08, mats["step_stone"], col_arch, 0.02)

# Stepped outer side walkways flanking the arcades (Z = 0.0, X = +-14.2 .. +-18.5)
for sgn in (-1, 1):
    x0, x1 = (14.2, 19.0) if sgn > 0 else (-19.0, -14.2)
    lib.add_bevel_box(f"H10_SideWalk_{sgn}", x0, x1, -8.8, 66.0, -1.70, 0.0, mats["floor"], col_arch, 0.02, uv=0.58)

# Narrow raised central spine causeway (1.3m wide!) with thin recessed verdigris-bronze acoustic channel!
lib.add_bevel_box("H10_CenterSpine", -0.68, 0.68, -8.2, 64.0, -1.70, -0.28, mats["step_stone"], col_arch, 0.025, uv=0.60)
for chx in (-0.18, 0.18):
    lib.add_bevel_box("H10_BronzeChannelRail", chx - 0.06, chx + 0.06, -8.0, 63.0, -0.30, -0.24, mats["verdigris_bronze"], col_prop, 0.01)

# Deep 5-step concentric terraced stone pits (crisp recessed shadow risers, matching concept art!)
def add_stepped_maze_bay(x0, x1, y0, y1):
    bm_st = bmesh.new()
    for si in range(5):
        z_top = -0.28 - si * 0.28
        z_bot = z_top - 0.30
        ins = si * 0.46
        nx0, nx1 = x0 + ins, x1 - ins
        ny0, ny1 = y0 + ins, y1 - ins
        if nx1 - nx0 < 1.0 or ny1 - ny0 < 1.0:
            break
        w = 0.48
        bars = [
            ((nx0 + nx1) * 0.5, ny0 + w * 0.5, (z_top + z_bot) * 0.5, nx1 - nx0, w, z_top - z_bot),
            ((nx0 + nx1) * 0.5, ny1 - w * 0.5, (z_top + z_bot) * 0.5, nx1 - nx0, w, z_top - z_bot),
            (nx0 + w * 0.5, (ny0 + ny1) * 0.5, (z_top + z_bot) * 0.5, w, ny1 - ny0, z_top - z_bot),
            (nx1 - w * 0.5, (ny0 + ny1) * 0.5, (z_top + z_bot) * 0.5, w, ny1 - ny0, z_top - z_bot),
        ]
        for bx, by, bz, sx, sy, sz in bars:
            bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((bx, by, bz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.018, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("H10_SteppedMazePit", bm_st, (0, 0, 0), mats["step_stone"], col_arch, uv=0.62)

for by0 in (-7.8, 3.6, 15.0, 26.4, 37.8, 49.2):
    by1 = by0 + 10.4
    lib.add_bevel_box("H10_CrossCauseway", -14.4, 14.4, by1 - 0.1, by1 + 0.9, -1.70, -0.28, mats["step_stone"], col_arch, 0.025, uv=0.60)
    lib.add_bevel_box("H10_CrossBronzeRail", -14.0, 14.0, by1 + 0.34, by1 + 0.46, -0.30, -0.24, mats["verdigris_bronze"], col_prop, 0.01)
    add_stepped_maze_bay(-14.2, -0.68, by0, by1)
    add_stepped_maze_bay(0.68, 14.2, by0, by1)

# ==============================================================================
# 2. HERO: 32 SLENDER CHAMFERED-TOP DARK GRANITE QIN LAW STELAE (4 COLS x 8 ROWS!)
# ==============================================================================
def add_qin_law_stele(cx, cy, z_base=-1.25, h_scale=1.0):
    """Slender chamfered-top dark granite Qin stele on 3-tier pedestal with subtle dark verdigris vertical groove."""
    root = bpy.data.objects.new(f"QinStele_{int(cx)}_{int(cy)}", None)
    root.location = (cx, cy, z_base)
    col_prop.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    # 3-tier carved dark granite plinth
    p(lib.add_bevel_box("Stele_Plinth1", -0.96, 0.96, -0.72, 0.72, 0.0, 0.44, mats["step_stone"], col_prop, 0.03, uv=0.55))
    p(lib.add_bevel_box("Stele_Plinth2", -0.82, 0.82, -0.58, 0.58, 0.44, 0.86, mats["relief_cold"], col_prop, 0.03, uv=0.55))
    p(lib.add_bevel_box("Stele_Plinth3", -0.70, 0.70, -0.46, 0.46, 0.86, 1.18, mats["step_stone"], col_prop, 0.025, uv=0.55))

    # Slender chamfered-shoulder granite stele shaft (rounded/beveled top corners matching concept art!)
    H_BODY = 3.85 * h_scale
    bm_st = bmesh.new()
    hw, hd = 0.58, 0.28
    z0, z_sh, z_top = 1.18, 1.18 + H_BODY - 0.32, 1.18 + H_BODY
    # 6-vertex chamfered front/back silhouette
    pts_2d = [(-hw, z0), (hw, z0), (hw, z_sh), (hw - 0.24, z_top), (-hw + 0.24, z_top), (-hw, z_sh)]
    vf = [bm_st.verts.new((px, -hd, pz)) for px, pz in pts_2d]
    vb = [bm_st.verts.new((px,  hd, pz)) for px, pz in pts_2d]
    bm_st.faces.new(vf)
    bm_st.faces.new(list(reversed(vb)))
    for i in range(len(pts_2d)):
        inext = (i + 1) % len(pts_2d)
        bm_st.faces.new((vf[i], vb[i], vb[inext], vf[inext]))
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.04, segments=2, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm_st, faces=bm_st.faces)
    p(lib.finalize("Stele_GraniteBody", bm_st, (0, 0, 0), mats["stele_stone"], col_prop, smooth=False, uv=0.55))

    # Carved Qin cloud-scroll crown relief seamlessly set into upper stele face
    p(lib.add_bevel_box("Stele_CrownRelief", -0.46, 0.46, -0.30, 0.30, z_top - 1.05, z_top - 0.26, mats["relief_cold"], col_prop, 0.015, uv=0.72))
    # Subtle thin recessed dark-verdigris vertical resonance groove down center of tablet
    p(lib.add_bevel_box("Stele_VerdigrisGroove", -0.075, 0.075, -0.305, 0.305, 1.45, z_top - 1.18, mats["verdigris_bronze"], col_prop, 0.01, uv=0.80))

# 4 rhythmic columns x 10 deep (grand monumental stele forest receding into mist!)
stele_xs = [-10.4, -4.4, 3.8, 9.2]
stele_ys = [-4.6, 0.8, 6.6, 12.0, 17.8, 23.2, 29.0, 34.6, 40.4, 46.2]
rng_st = random.Random(1024)
for idx_y, sy in enumerate(stele_ys):
    for idx_x, sx in enumerate(stele_xs):
        z_st = -0.95 if (idx_x in (1, 2) and idx_y % 2 == 0) else -1.25
        add_qin_law_stele(sx, sy, z_base=z_st, h_scale=rng_st.uniform(0.97, 1.04))

# ==============================================================================
# 3. MONUMENTAL 2-STORY SIDE ARCADES + BRONZE ARCHIVOLTS + UPPER BALUSTRADES!
# ==============================================================================
def add_h10_side_bay(side, cy, width=7.4, depth=4.4):
    cx = side * HALL_HW
    rot_z = math.radians(90.0) if side < 0 else math.radians(-90.0)
    root = bpy.data.objects.new(f"H10_SideBay_{side}_{int(cy)}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = width * 0.5
    ar = 2.55
    z_spr = 4.60
    h1 = 8.6

    p(lib.add_bevel_box("PierL", -hw - 0.12, -ar, -0.45, depth, -1.7, z_spr + 0.05, mats["ashlar"], col_arch, 0.03))
    p(lib.add_bevel_box("PierR", ar, hw + 0.12, -0.45, depth, -1.7, z_spr + 0.05, mats["ashlar"], col_arch, 0.03))
    build_smooth_arch_spandrel(f"Spandrel_{side}_{int(cy)}", hw + 0.12, ar, z_spr, h1, -0.45, depth, mats["ashlar"], col_arch, parent=root, segs=24, uv=0.68)
    build_smooth_archivolt(f"Archivolt_{side}_{int(cy)}", ar - 0.02, ar + 0.44, z_spr, -0.68, -0.25, mats["relief_cold"], col_arch, parent=root, segs=24, uv=0.52)
    build_smooth_archivolt(f"ArchBronze_{side}_{int(cy)}", ar + 0.08, ar + 0.24, z_spr, -0.74, -0.62, mats["verdigris_bronze"], col_prop, parent=root, segs=24, uv=0.55)
    p(lib.add_bevel_box("PierBronzeStrip", -hw + 0.15, -hw + 0.52, -0.58, -0.42, 0.4, h1 - 0.8, mats["verdigris_bronze"], col_prop, 0.015))
    p(lib.add_bevel_box("BackWall", -hw - 0.15, hw + 0.15, depth - 0.4, depth + 0.4, -1.7, h1 + 11.0, mats["ashlar"], col_arch, 0.0))
    p(lib.add_bevel_box("AlcoveFloor", -hw, hw, -0.4, depth, -0.25, 0.0, mats["floor"], col_arch, 0.0))

    # Carved Stone Trough Altar inside every 1F side alcove
    p(lib.add_bevel_box("AlcoveTrough_Base", -2.10, 2.10, 0.35, 1.30, 0.0, 0.35, mats["step_stone"], col_prop, 0.02))
    p(lib.add_bevel_box("AlcoveTrough_Body", -2.28, 2.28, 0.25, 1.40, 0.35, 1.38, mats["stele_stone"], col_prop, 0.03, uv=0.55))
    p(lib.add_bevel_box("AlcoveTrough_Rim", -2.40, 2.40, 0.18, 1.48, 1.32, 1.52, mats["relief_cold"], col_prop, 0.025))
    p(lib.add_bevel_box("AlcoveWallStele", -0.80, 0.80, 2.65, 3.05, 0.0, 4.90, mats["stele_stone"], col_prop, 0.03, uv=0.55))

    # Carved Qin Pilaster Capital & Stepped Multi-Tier Corbelled Entablature Beam (with dentil brackets!)
    p(lib.add_bevel_box("PierCapL", -hw - 0.16, -ar + 0.15, -0.78, 0.20, z_spr - 0.55, z_spr + 0.12, mats["relief_cold"], col_arch, 0.025, uv=0.72))
    p(lib.add_bevel_box("PierCapR", ar - 0.15, hw + 0.16, -0.78, 0.20, z_spr - 0.55, z_spr + 0.12, mats["relief_cold"], col_arch, 0.025, uv=0.72))
    # Continuous carved Qin cloud-scroll frieze band above 1F arches + stepped dentil brackets!
    p(lib.add_bevel_box("Entab_Frieze", -hw - 0.12, hw + 0.12, -0.82, 0.45, h1 - 0.85, h1 - 0.10, mats["relief_cold"], col_arch, 0.02, uv=0.68))
    p(lib.add_bevel_box("Cornice1", -hw - 0.20, hw + 0.20, -1.12, 0.45, h1 - 0.10, h1 + 0.28, mats["relief_cold"], col_arch, 0.025, uv=0.65))
    # Projecting stone corbel dentil brackets under the 2F walkway slab!
    for di in range(6):
        dx_d = -hw + 0.62 + di * ((width - 1.24) / 5.0)
        p(lib.add_bevel_box("CorbelDentil", dx_d - 0.16, dx_d + 0.16, -1.32, -0.65, h1 - 0.28, h1 + 0.18, mats["relief_cold"], col_arch, 0.015))
    p(lib.add_bevel_box("Cornice2", -hw - 0.20, hw + 0.20, -1.42, 0.45, h1 + 0.28, h1 + 0.72, mats["relief_cold"], col_arch, 0.03, uv=0.65))
    p(lib.add_bevel_box("MezzFloor", -hw - 0.20, hw + 0.20, -1.30, depth, h1 + 0.72, h1 + 1.00, mats["ashlar"], col_arch, 0.0))

    # 2F OPEN SCULPTED QIN STONE BALUSTRADE (carved curb + open vertical stone balusters + lotus-capped newel posts!)
    zb = h1 + 1.00
    p(lib.add_bevel_box("Bal_Curb", -hw, hw, -1.24, -0.58, zb, zb + 0.34, mats["relief_cold"], col_arch, 0.02, uv=0.75))
    p(lib.add_bevel_box("Bal_MidRail", -hw, hw, -1.12, -0.70, zb + 0.82, zb + 0.96, mats["relief_cold"], col_arch, 0.015))
    p(lib.add_bevel_box("Bal_TopRail", -hw, hw, -1.28, -0.54, zb + 1.46, zb + 1.76, mats["relief_cold"], col_arch, 0.025, uv=0.70))
    # Sculpted newel posts with stepped tiered Qin finial caps!
    for px in (-hw + 0.26, 0.0, hw - 0.26):
        p(lib.add_bevel_box("Bal_Post", px - 0.24, px + 0.24, -1.28, -0.54, zb, zb + 1.92, mats["relief_cold"], col_arch, 0.025, uv=0.72))
        p(lib.add_bevel_box("Bal_PostCap1", px - 0.30, px + 0.30, -1.34, -0.48, zb + 1.92, zb + 2.08, mats["relief_cold"], col_arch, 0.02))
        p(lib.add_bevel_box("Bal_PostCap2", px - 0.20, px + 0.20, -1.24, -0.58, zb + 2.08, zb + 2.24, mats["stele_stone"], col_arch, 0.03))
    # Rhythmic OPEN vertical stone balusters between posts (dark shadow gaps between spindles, matching concept art!)
    for seg_x0, seg_x1 in ((-hw + 0.62, -0.36), (0.36, hw - 0.62)):
        n_bal = 5
        for bi in range(n_bal):
            bx = seg_x0 + (seg_x1 - seg_x0) * (bi + 0.5) / n_bal
            p(lib.add_bevel_box("Bal_Spindle", bx - 0.11, bx + 0.11, -1.08, -0.74, zb + 0.34, zb + 1.46, mats["relief_cold"], col_arch, 0.015, uv=0.80))

for by in (-16.0, -8.6, -1.2, 6.2, 13.6, 21.0, 28.4, 35.8, 43.2, 50.6, 58.0):
    add_h10_side_bay(-1, by)
    add_h10_side_bay(+1, by)

# ==============================================================================
# 4. COLOSSAL CARVED QIN RELIEF TRANSVERSE ARCH BRIDGES + COFFERED ROOF BEAMS + COMPACT JAGGED SKYLIGHTS!
# ==============================================================================
def add_transverse_qin_arch_bridge(cy, z_spring=12.4, ar=10.2, thick=4.2):
    """Monumental carved Qin gateway arch bridge with 3-tier stepped brackets, framed relief lintel & carved soffit!"""
    y0, y1 = cy - thick * 0.5, cy + thick * 0.5
    for sgn in (-1, 1):
        px_out = sgn * 18.8
        px_in  = sgn * (ar + 1.4)
        lib.add_bevel_box("TBridge_Pier", min(px_out, px_in), max(px_out, px_in), y0, y1, 9.5, 24.5, mats["relief_cold"], col_arch, 0.035, uv=0.55)
        # 3 crisp stepped Qin geometric corbel shoulder brackets with protruding relief moldings!
        for k, (dx_in, z_b, z_t) in enumerate(((1.1, 10.6, 12.6), (2.1, 12.6, 14.6), (3.0, 14.6, 16.4))):
            bx0 = sgn * (ar + 1.4 - dx_in)
            bx1 = sgn * (ar + 1.4)
            lib.add_bevel_box(f"TBridge_Step_{k}", min(bx0, bx1), max(bx0, bx1), y0 - 0.36, y1 + 0.36, z_b, z_t, mats["relief_cold"], col_arch, 0.03, uv=0.62)
            # Projecting lip molding at bottom of every stepped bracket
            lib.add_bevel_box(f"TBridge_StepLip_{k}", min(bx0, bx1) - 0.10, max(bx0, bx1) + 0.10, y0 - 0.48, y1 + 0.48, z_b - 0.16, z_b + 0.12, mats["relief_cold"], col_arch, 0.02, uv=0.70)

    # Flattened Qin basket-handle arch completely faced in high-contrast Qin cloud-scroll relief!
    build_smooth_arch_spandrel(f"TBridge_Spandrel_{int(cy)}", 18.8, ar, z_spring, 24.5, y0, y1, mats["relief_cold"], col_arch, segs=32, uv=0.58, z_squash=0.54)
    build_smooth_archivolt(f"TBridge_Archivolt_{int(cy)}", ar - 0.05, ar + 1.15, z_spring, y0 - 0.52, y1 + 0.52, mats["relief_cold"], col_arch, segs=32, uv=0.62, z_squash=0.54)
    # Massive framed horizontal Qin relief crown beam + recessed carved plaques + stepped cornice moldings!
    z_crown = z_spring + ar * 0.54
    lib.add_bevel_box("TBridge_LowerMolding", -19.0, 19.0, y0 - 0.72, y1 + 0.72, z_crown + 0.45, z_crown + 0.88, mats["relief_cold"], col_arch, 0.025, uv=0.68)
    lib.add_bevel_box("TBridge_ReliefLintel", -19.0, 19.0, y0 - 0.58, y1 + 0.58, z_crown + 0.88, z_crown + 3.05, mats["relief_cold"], col_arch, 0.035, uv=0.58)
    lib.add_bevel_box("TBridge_UpperMolding", -19.0, 19.0, y0 - 0.78, y1 + 0.78, z_crown + 3.05, z_crown + 3.55, mats["relief_cold"], col_arch, 0.025, uv=0.68)
    # Framed carved stone relief divider pilasters across the lintel face (matching concept art!)
    for px_f in (-11.5, -5.8, 0.0, 5.8, 11.5):
        lib.add_bevel_box("TBridge_LintelFrame", px_f - 0.32, px_f + 0.32, y0 - 0.72, y0 - 0.42, z_crown + 0.88, z_crown + 3.05, mats["relief_cold"], col_arch, 0.02, uv=0.72)

for ty in (13.0, 31.0, 49.0):
    add_transverse_qin_arch_bridge(ty, z_spring=12.4, ar=10.2, thick=4.2)

# Coffered carved ceiling roof beams spanning across the hall between bridges (adds rich overhead architectural structure!)
for ry_b in (-10.0, 1.0, 22.0, 40.0):
    lib.add_bevel_box("RoofCrossBeam", -19.2, 19.2, ry_b - 0.65, ry_b + 0.65, 19.2, 21.0, mats["relief_cold"], col_arch, 0.03, uv=0.62)

# Right ceiling solid dark stone deck + coffer ribs
lib.add_bevel_box("H10_CeilingRight", -0.5, 20.0, -26.0, 68.0, 20.6, 24.5, mats["ashlar"], col_arch, 0.0)

# Left sloped ceiling with EXACT 3 COMPACT JAGGED BROKEN-STONE SKYLIGHTS (~40% smaller, rugged rocky rims!)
sky_ys = [(-4.2, -1.4), (3.2, 5.8), (18.8, 22.4)]
bm_cl = bmesh.new()
nx_c, ny_c = 20, 72
x_c0, x_c1 = -19.5, 0.0
y_c0, y_c1 = -26.0, 68.0
for j in range(ny_c):
    yy0 = y_c0 + (y_c1 - y_c0) * (j / ny_c)
    yy1 = y_c0 + (y_c1 - y_c0) * ((j + 1) / ny_c)
    ym = (yy0 + yy1) * 0.5
    for i in range(nx_c):
        xx0 = x_c0 + (x_c1 - x_c0) * (i / nx_c)
        xx1 = x_c0 + (x_c1 - x_c0) * ((i + 1) / nx_c)
        xm = (xx0 + xx1) * 0.5
        in_sky = False
        if -15.4 < xm < -11.6:
            for sy0, sy1 in sky_ys:
                if sy0 < ym < sy1:
                    in_sky = True
        if in_sky:
            continue
        z0 = 12.6 + ((xx0 - x_c0) / (x_c1 - x_c0)) * 8.2
        z1 = 12.6 + ((xx1 - x_c0) / (x_c1 - x_c0)) * 8.2
        v0 = bm_cl.verts.new((xx0, yy0, z0))
        v1 = bm_cl.verts.new((xx1, yy0, z1))
        v2 = bm_cl.verts.new((xx1, yy1, z1))
        v3 = bm_cl.verts.new((xx0, yy1, z0))
        bm_cl.faces.new((v0, v1, v2, v3))
bmesh.ops.recalc_face_normals(bm_cl, faces=bm_cl.faces)
lib.finalize("H10_CeilingLeft", bm_cl, (0, 0, 0), mats["ashlar"], col_arch, smooth=False, uv=0.65)

# Tilted JAGGED ROCK-RIM compact skylights + blazing cyan-white daylight emitters + diagonal god-rays!
rng_sk = random.Random(1099)
slope_ang = math.atan2(8.2, 19.5)
for idx_s, (sy0, sy1) in enumerate(sky_ys):
    sy_c = (sy0 + sy1) * 0.5
    sy_len = (sy1 - sy0)
    sx_c = -13.5
    sz_c = 12.6 + ((sx_c - x_c0) / (x_c1 - x_c0)) * 8.2
    rot_s = (0.0, -slope_ang, 0.0)
    bm_jr = bmesh.new()
    # Irregular fractured stone blocks jutting jaggedly around the compact opening (NO clean machine rectangle!)
    for dx_j, dy_j, lx, ly in ((-2.1, 0.0, 0.95, sy_len + 0.9), (2.1, 0.0, 0.95, sy_len + 0.9), (0.0, -sy_len * 0.54, 4.8, 0.95), (0.0, sy_len * 0.54, 4.8, 0.95)):
        m = (Matrix.Translation((dx_j, dy_j, 0.65))
             @ Matrix.Rotation(rng_sk.uniform(-0.18, 0.18), 4, 'Z')
             @ Matrix.Diagonal((lx, ly, 1.55, 1.0)))
        bmesh.ops.create_cube(bm_jr, size=1.0, matrix=m)
    # Extra jagged broken corner stone teeth breaking up the rectangular silhouette!
    for jx, jy in ((-1.6, -sy_len * 0.35), (1.5, sy_len * 0.32), (-1.4, sy_len * 0.40)):
        m = (Matrix.Translation((jx, jy, 0.45))
             @ Matrix.Rotation(rng_sk.uniform(-0.5, 0.5), 4, 'Z')
             @ Matrix.Diagonal((0.85, 0.72, 1.25, 1.0)))
        bmesh.ops.create_cube(bm_jr, size=1.0, matrix=m)
    bmesh.ops.bevel(bm_jr, geom=bm_jr.edges[:], offset=0.14, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"H10_JaggedSkyRim_{idx_s}", bm_jr, (sx_c, sy_c, sz_c), mats["ashlar"], col_arch, rot=rot_s, uv=0.62)

    bm_se = bmesh.new()
    bmesh.ops.create_cube(bm_se, size=1.0, matrix=Matrix.Translation((0.0, 0.0, 1.35)) @ Matrix.Diagonal((4.5, sy_len + 0.4, 0.22, 1.0)))
    lib.finalize(f"H10_SkyEmitter_{idx_s}", bm_se, (sx_c, sy_c, sz_c), mats["skylight"], col_arch, rot=rot_s)

    ld_s = bpy.data.lights.new(f"H10_SkyGodRay_{idx_s}", type='SPOT')
    ld_s.energy = 360000.0 if idx_s < 2 else 280000.0
    ld_s.color = (0.62, 0.88, 0.98)
    ld_s.spot_size = math.radians(66.0)
    ld_s.spot_blend = 0.86
    ld_s.shadow_soft_size = 3.6
    lo_s = bpy.data.objects.new(ld_s.name, ld_s)
    lo_s.location = (sx_c + 0.8, sy_c, sz_c - 0.3)
    target_pt = Vector((4.5, sy_c + 8.5, 0.2))
    lo_s.rotation_euler = (target_pt - Vector(lo_s.location)).to_track_quat('-Z', 'Y').to_euler()
    col_lgt.objects.link(lo_s)

# Soft cool daylight bounce lifting shadow detail on foreground stelae, tables & carved arches
for fx, fy, fz, fe in ((-6.0, -7.0, 10.0, 38000.0), (-3.0, 8.0, 13.5, 40000.0), (-1.5, 26.0, 13.5, 34000.0)):
    ld_vf = bpy.data.lights.new(f"H10_DaylightBounce_{int(fy)}", type='POINT')
    ld_vf.energy = fe
    ld_vf.color = (0.56, 0.80, 0.88)
    ld_vf.shadow_soft_size = 8.0
    lo_vf = bpy.data.objects.new(ld_vf.name, ld_vf)
    lo_vf.location = (fx, fy, fz)
    lo_vf.visible_volume_scatter = False
    lo_vf.visible_glossy = False
    col_lgt.objects.link(lo_vf)

# Far & South walls
lib.add_bevel_box("H10_FarEndWall", -20.0, 20.0, 65.5, 68.0, -2.0, 25.0, mats["ashlar"], col_arch, 0.0)
lib.add_bevel_box("H10_FarPortalFrame", -4.8, 4.8, 64.2, 65.8, -1.5, 13.0, mats["relief_cold"], col_arch, 0.04)
lib.add_bevel_box("H10_SouthBackWall", -20.0, 20.0, -26.5, -25.0, -2.0, 25.0, mats["ashlar"], col_arch, 0.0)

# ==============================================================================
# 5. FOREGROUND SCRIBE STONE TABLES + BAMBOO SCROLLS + BRONZE CENSERS + LOCALIZED BRAZIERS + MOSSY RUBBLE!
# ==============================================================================
def add_scribe_table(cx, cy, rot_deg=0.0, side=-1):
    root = bpy.data.objects.new(f"H10_ScribeTable_{side}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
    col_prop.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    p(lib.add_bevel_box("Table_Top", -1.65, 1.65, -0.78, 0.78, 1.05, 1.26, mats["stele_stone"], col_prop, 0.025, uv=0.58))
    p(lib.add_bevel_box("Table_Apron", -1.45, 1.45, -0.64, 0.64, 0.85, 1.05, mats["relief_cold"], col_prop, 0.02))
    for lx in (-1.28, 1.28):
        p(lib.add_bevel_box("Table_Leg", lx - 0.18, lx + 0.18, -0.62, 0.62, 0.0, 0.90, mats["relief_cold"], col_prop, 0.025))

    for sx, sy, rot_s in ((0.45, -0.10, 12.0), (0.88, 0.05, -6.0), (0.65, 0.28, 4.0)):
        bm_sc = bmesh.new()
        bmesh.ops.create_cone(bm_sc, cap_ends=True, segments=16, radius1=0.10, radius2=0.10, depth=0.92)
        p(lib.finalize("BambooScroll", bm_sc, (sx, sy, 1.36), mats["scroll"], col_prop, smooth=True, rot=(math.radians(90), 0, math.radians(rot_s))))

    for vx, vy, vr, vh in ((-0.75, 0.08, 0.24, 0.34), (-0.25, -0.15, 0.14, 0.28), (-1.15, -0.18, 0.16, 0.12)):
        bm_v = bmesh.new()
        bmesh.ops.create_cone(bm_v, cap_ends=True, segments=18, radius1=vr * 0.72, radius2=vr, depth=vh)
        p(lib.finalize("BronzeVessel", bm_v, (vx, vy, 1.26 + vh * 0.5), mats["aged_bronze"], col_prop, smooth=True))

# Positioned cleanly in the right-to-left diagonal camera's lower-left and lower-right foreground!
add_scribe_table(-5.2, -11.4, rot_deg=-12.0, side=-1)
add_scribe_table(9.2, -11.8, rot_deg=18.0, side=+1)

# Localized warm bronze tripod braziers (left foreground, right foreground, and receding along right arcade!)
lib.add_hero_brazier(-8.2, -9.2, 0.0, mats, col_prop, col_lgt, scale=0.90, energy=1150.0)
lib.add_hero_brazier(13.2, -9.8, 0.0, mats, col_prop, col_lgt, scale=0.95, energy=1350.0)
lib.add_hero_brazier(13.8, 6.0, 0.0, mats, col_prop, col_lgt, scale=0.80, energy=1000.0)
lib.add_hero_brazier(13.8, 19.0, 0.0, mats, col_prop, col_lgt, scale=0.74, energy=850.0)
lib.add_hero_brazier(13.8, 32.0, 0.0, mats, col_prop, col_lgt, scale=0.70, energy=750.0)

for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

# Foreground mossy fallen carved stone blocks & rubble
def add_mossy_rubble(cx, cy, count=18, spread=2.8, seed=101):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.7, spread * 0.7)
        sx, sy, sz = rng.uniform(0.24, 0.85), rng.uniform(0.20, 0.62), rng.uniform(0.16, 0.48)
        m = (Matrix.Translation((rx, ry, sz * 0.42))
             @ Matrix.Rotation(rng.uniform(-0.35, 0.35), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.35, 0.35), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.035, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"H10_MossyRubble_{seed}", bm, (0, 0, 0), mats["rubble_moss"], col_prop, smooth=False, uv=0.65)

add_mossy_rubble(-1.8, -11.4, count=14, spread=2.4, seed=1001)
add_mossy_rubble(5.6, -11.6, count=16, spread=2.4, seed=1002)

# ==============================================================================
# 6. ATMOSPHERIC MISTY WORLD VOLUME + CYCLES OPTIX + EXACT 3/4 DIAGONAL HERO CAMERA!
# ==============================================================================
world = bpy.data.worlds.new("H10_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
bg = wnt.nodes.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.018, 0.032, 0.038, 1.0)
bg.inputs["Strength"].default_value = 0.36
wnt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

vol = wnt.nodes.new("ShaderNodeVolumeScatter")
vol.inputs["Color"].default_value = (0.56, 0.82, 0.90, 1.0)
vol.inputs["Density"].default_value = 0.0024
vol.inputs["Anisotropy"].default_value = 0.76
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
print(f"V29_H10_DEVICE={scene.cycles.device}", flush=True)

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
scene.view_settings.exposure = 0.42

cam_data = bpy.data.cameras.new("H10_HeroCam")
cam_data.lens = 19.5
cam_data.clip_start = 0.1
cam_data.clip_end = 350.0
cam_obj = bpy.data.objects.new("H10_HeroCam", cam_data)
# Exact right-of-center elevated diagonal vantage looking slightly LEFT -> vanishing point at 63% right, FULL left arcade + 3 skylights visible 1-to-1!
cam_obj.location = Vector((5.2, -20.8, 6.4))
cam_target = Vector((-3.0, 22.0, 3.8))
cam_obj.rotation_euler = (cam_target - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(cam_obj)
scene.camera = cam_obj

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V29_H10_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_JPG
bpy.ops.render.render(write_still=True)
print(f"V29_H10_DONE: {OUT_JPG}", flush=True)
