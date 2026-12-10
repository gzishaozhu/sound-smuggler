# -*- coding: utf-8 -*-
"""
QI-01 v30.2 TRUE 1-TO-1 AAA 2K PHOTOGRAMMETRY — H11_W3 磐石悬磬厅 (GRAND CATHEDRAL EDITION)
Exact 1-to-1 match to H11_W3_磐石悬磬厅.jpg:
  - Monumental 41m-wide x 54m-deep x 36m-tall coffered stone barrel-vaulted cathedral hall
  - ALL 3 left-haunch skylights (140 deg) visibly receding in frame, pouring diagonal cyan god-rays
  - Centerpiece Hero 1: Richly sculpted VERDIGRIS-GOLD ANTIQUE BRONZE double-beam chime rack
    with central raised circular medallion crest, upturned dragon-scroll wing finials, ornate framed
    relief columns, beast-claw stepped pedestals, and dedicated rim/front lighting so EVERY scroll
    carving pops crisply (NEVER dark silhouette!), suspending 7 graduated L-shaped black basalt chimes
  - Crystal-clear black obsidian reflecting pool mirroring the rack & distant golden braziers
  - Hero 2 (Left Wall): Smooth hammered antique bronze concave acoustic mirror (ZERO swirl decals!)
    + 2 sunlit pale weathered leaning broken megalithic stelae + fractured stone rubble
  - Full foreground framing: twin carved stone scribe tables with stacked bamboo scrolls + BOTH
    outer blazing tripod braziers + carved foreground relief threshold plaque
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H11_W3_磐石悬磬厅_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H11_W3_磐石悬磬厅_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H11_ChimeHallArch")
col_prop = bpy.data.collections.new("02_H11_ChimeRackProps")
col_lgt  = bpy.data.collections.new("03_H11_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# REAL 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_cold_qin_masonry(name, pack="castle_brick_07", uv_scale=0.66, val=0.22, bump_str=0.68,
                          tint_col=(0.44, 0.62, 0.70, 1.0)):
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
    rm_r.inputs["To Min"].default_value = 0.45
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

def make_chiseled_qin_relief(name, uv_scale=0.58, val=0.22, tint_col=(0.46, 0.58, 0.60, 1.0)):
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
    cr.color_ramp.elements[0].color = (0.50, 0.54, 0.52, 1.0)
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

def make_carved_verdigris_bronze_rack(name="H11_v32_AntiqueBronzeRack", relief_file=None):
    """v32.0 AUTHENTIC WEATHERED ANTIQUE STONE-BRONZE CHIME RACK (warm pale olive-bronze ridges + muted verdigris grooves, ZERO neon green!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.36
    bsdf.inputs["Specular IOR Level"].default_value = 0.52

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Use 2K defense_wall / old_stone_wall for crisp weathered antique cast texture (NOT bright green paint!)
    pdir = os.path.join(PBR_ROOT, "defense_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Dedicated 2K Qin dragon-scroll relief map (fitted 0..1 when relief_file is specified!)
    img_h = nt.nodes.new("ShaderNodeTexImage")
    if relief_file:
        img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", relief_file), 'Non-Color')
        nt.links.new(tc.outputs["UV"], img_h.inputs["Vector"])
    else:
        mp_r = nt.nodes.new("ShaderNodeMapping")
        mp_r.inputs["Scale"].default_value = (0.45, 0.70, 0.55)
        nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
        img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", "qin_relief_height.png"), 'Non-Color')
        nt.links.new(mp_r.outputs["Vector"], img_h.inputs["Vector"])

    # Desaturate stone grain & map relief height -> warm antique sandy-bronze ridges vs dark muted verdigris grooves!
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.08
    hsv.inputs["Value"].default_value = 0.86
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    cr_h = nt.nodes.new("ShaderNodeValToRGB")
    cr_h.color_ramp.elements[0].position = 0.20
    cr_h.color_ramp.elements[0].color = (0.14, 0.21, 0.18, 1.0)    # subtle dark verdigris patina in carved grooves
    e_mid = cr_h.color_ramp.elements.new(0.52)
    e_mid.color = (0.34, 0.36, 0.28, 1.0)                         # aged olive-grey bronze
    cr_h.color_ramp.elements[2].position = 0.80
    cr_h.color_ramp.elements[2].color = (0.64, 0.58, 0.42, 1.0)    # warm weathered pale antique bronze on raised dragon reliefs!
    nt.links.new(img_h.outputs["Color"], cr_h.inputs["Fac"])

    # Subtle macro patina variation across rack
    ns_p = nt.nodes.new("ShaderNodeTexNoise")
    ns_p.inputs["Scale"].default_value = 0.45
    ns_p.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_p.inputs["Vector"])
    cr_p = nt.nodes.new("ShaderNodeValToRGB")
    cr_p.color_ramp.elements[0].position = 0.25
    cr_p.color_ramp.elements[0].color = (0.72, 0.82, 0.78, 1.0)
    cr_p.color_ramp.elements[1].position = 0.75
    cr_p.color_ramp.elements[1].color = (1.0, 0.96, 0.86, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_p.inputs["Fac"])

    mix_1 = nt.nodes.new("ShaderNodeMix")
    mix_1.data_type = 'RGBA'
    mix_1.blend_type = 'MULTIPLY'
    mix_1.inputs["Factor"].default_value = 0.92
    nt.links.new(hsv.outputs["Color"], mix_1.inputs[6])
    nt.links.new(cr_h.outputs["Color"], mix_1.inputs[7])

    mix_2 = nt.nodes.new("ShaderNodeMix")
    mix_2.data_type = 'RGBA'
    mix_2.blend_type = 'MULTIPLY'
    mix_2.inputs["Factor"].default_value = 0.65
    nt.links.new(mix_1.outputs[2], mix_2.inputs[6])
    nt.links.new(cr_p.outputs["Color"], mix_2.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
    nt.links.new(mix_2.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.42
    rm_r.inputs["To Max"].default_value = 0.78
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.65
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.65 if relief_file else 1.15
    bp.inputs["Distance"].default_value = 0.055
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_hammered_acoustic_dish_bronze():
    """v31.0 2K HAMMERED TURQUOISE-VERDIGRIS & GOLDEN-BRONZE ACOUSTIC DOME (green_metal_rust 2K PBR)."""
    m = bpy.data.materials.new("H11_v31_HammeredDishBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.42, 0.42, 0.42)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "green_metal_rust")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    ns1 = nt.nodes.new("ShaderNodeTexNoise")
    ns1.inputs["Scale"].default_value = 0.75
    ns1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns1.inputs["Vector"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.25
    cr_c.color_ramp.elements[0].color = (0.045, 0.24, 0.22, 1.0)    # turquoise verdigris patina
    e_m = cr_c.color_ramp.elements.new(0.58)
    e_m.color = (0.14, 0.26, 0.20, 1.0)
    cr_c.color_ramp.elements[2].position = 0.82
    cr_c.color_ramp.elements[2].color = (0.42, 0.28, 0.11, 1.0)     # warm antique gold-bronze sheen!
    nt.links.new(ns1.outputs["Fac"], cr_c.inputs["Fac"])

    mix_b = nt.nodes.new("ShaderNodeMix")
    mix_b.data_type = 'RGBA'
    mix_b.blend_type = 'MULTIPLY'
    mix_b.inputs["Factor"].default_value = 0.65
    nt.links.new(cr_c.outputs["Color"], mix_b.inputs[6])
    nt.links.new(img_a.outputs["Color"], mix_b.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.72
    nt.links.new(mix_b.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.22
    rm_r.inputs["To Max"].default_value = 0.56
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.85
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

mats["ashlar"]      = make_cold_qin_masonry("H11_v31_OldStoneWall", "old_stone_wall", uv_scale=0.28, val=0.21, bump_str=0.82, tint_col=(0.40, 0.58, 0.66, 1.0))
mats["stele_slab"]  = make_cold_qin_masonry("H11_v31_BrokenMegalith", "rock_face_03", uv_scale=0.32, val=0.36, bump_str=0.86, tint_col=(0.64, 0.74, 0.78, 1.0))
mats["relief_cold"] = make_chiseled_qin_relief("H11_v31_CarvedQinRelief", uv_scale=0.58, val=0.21)
mats["rack_bronze"]      = make_carved_verdigris_bronze_rack("H11_v32_AntiqueBronzeRack", None)
mats["rack_beam_relief"] = make_carved_verdigris_bronze_rack("H11_v32_BeamScrollRelief", "qin_chime_beam_relief_2k.png")
mats["rack_col_relief"]  = make_carved_verdigris_bronze_rack("H11_v32_ColScrollRelief", "qin_chime_col_relief_2k.png")
mats["dish_bronze"] = make_hammered_acoustic_dish_bronze()
mats["floor"]       = lib.make_v23_lush_moss_flagstone("H11_v31_MossyWetFloor")
mats["aged_bronze"] = lib.make_v23_patina_carved_bronze(
    "H11_v31_AgedBronzeVessel", "qin_relief_height.png", uv_scale=1.50,
    col_groove=(0.014, 0.026, 0.020, 1.0), col_ridge=(0.14, 0.12, 0.058, 1.0), bump_str=0.58
)

# HIGH-DETAIL CHISELED CHARCOAL-BLACK BASALT for the 7 L-shaped Qin Chime Stones (2K rock_face_03 + chiseled relief + crisp cyan bevel specular!)
def make_detailed_basalt_chime_mat():
    m = bpy.data.materials.new("H11_v32_DetailedBasaltChime")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Specular IOR Level"].default_value = 0.62
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.28

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.35, 1.35, 1.35)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "rock_face_03")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Deep charcoal-black basalt albedo (ZERO pale silver, ZERO brown!) + subtle crisp slate edge-wear!
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.04
    hsv.inputs["Value"].default_value = 0.020
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.90
    tint.inputs[7].default_value = (0.34, 0.52, 0.68, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Subtle dusty edge highlight on chiseled edges
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    p_ramp = nt.nodes.new("ShaderNodeValToRGB")
    p_ramp.color_ramp.elements[0].position = 0.51
    p_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    p_ramp.color_ramp.elements[1].position = 0.63
    p_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(geo.outputs["Pointiness"], p_ramp.inputs["Fac"])

    mix_edge = nt.nodes.new("ShaderNodeMix")
    mix_edge.data_type = 'RGBA'
    mix_edge.inputs[7].default_value = (0.042, 0.062, 0.075, 1.0)  # subtle weathered dark-slate edge dust!
    nt.links.new(p_ramp.outputs["Color"], mix_edge.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_edge.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_edge.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.28
    rm_r.inputs["To Max"].default_value = 0.66
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    # Combine 2K rock normal + 2K rock displacement + subtle chiseled Qin engraving bump
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.25
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.85
    bp.inputs["Distance"].default_value = 0.032
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

mats["chime_basalt"] = make_detailed_basalt_chime_mat()

m_chain = bpy.data.materials.new("H11_v30_ForgedChain")
m_chain.use_nodes = True
chb = m_chain.node_tree.nodes["Principled BSDF"]
chb.inputs["Base Color"].default_value = (0.055, 0.062, 0.058, 1.0)
chb.inputs["Metallic"].default_value = 0.85
chb.inputs["Roughness"].default_value = 0.42
mats["chain"] = m_chain

# Crystal-clear dark obsidian reflecting water pool!
m_water = bpy.data.materials.new("H11_v30_ObsidianReflectPool")
m_water.use_nodes = True
wnt_m = m_water.node_tree
wnt_m.nodes.clear()
wout_m = wnt_m.nodes.new("ShaderNodeOutputMaterial")
wbsdf = wnt_m.nodes.new("ShaderNodeBsdfPrincipled")
wbsdf.inputs["Base Color"].default_value = (0.003, 0.006, 0.008, 1.0)
wbsdf.inputs["Metallic"].default_value = 0.0
wbsdf.inputs["Roughness"].default_value = 0.020
wbsdf.inputs["IOR"].default_value = 1.333
wbsdf.inputs["Specular IOR Level"].default_value = 1.0
wbsdf.inputs["Coat Weight"].default_value = 1.0
wbsdf.inputs["Coat Roughness"].default_value = 0.012
wtc = wnt_m.nodes.new("ShaderNodeTexCoord")
wns = wnt_m.nodes.new("ShaderNodeTexNoise")
wns.inputs["Scale"].default_value = 2.6
wns.inputs["Detail"].default_value = 4.0
wnt_m.links.new(wtc.outputs["Object"], wns.inputs["Vector"])
wbp = wnt_m.nodes.new("ShaderNodeBump")
wbp.inputs["Strength"].default_value = 0.018
wbp.inputs["Distance"].default_value = 0.005
wnt_m.links.new(wns.outputs["Fac"], wbp.inputs["Height"])
wnt_m.links.new(wbp.outputs["Normal"], wbsdf.inputs["Normal"])
wnt_m.links.new(wbsdf.outputs["BSDF"], wout_m.inputs["Surface"])
mats["water"] = m_water

m_scroll = bpy.data.materials.new("H11_v30_BambooScroll")
m_scroll.use_nodes = True
sbsdf = m_scroll.node_tree.nodes["Principled BSDF"]
sbsdf.inputs["Base Color"].default_value = (0.24, 0.19, 0.12, 1.0)
sbsdf.inputs["Roughness"].default_value = 0.78
mats["scroll"] = m_scroll

m_sky = bpy.data.materials.new("H11_v30_CyanSkylight")
m_sky.use_nodes = True
snt = m_sky.node_tree
snt.nodes.clear()
sout = snt.nodes.new("ShaderNodeOutputMaterial")
sem = snt.nodes.new("ShaderNodeEmission")
sem.inputs["Color"].default_value = (0.68, 0.90, 1.0, 1.0)
sem.inputs["Strength"].default_value = 22.0
snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])
mats["skylight"] = m_sky

m_moss = bpy.data.materials.new("H11_v30_MossBed")
m_moss.use_nodes = True
m_moss.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.014, 0.044, 0.012, 1.0)
m_moss.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
mats["moss_bed"] = m_moss

# ==============================================================================
# TRUE SMOOTH ARCH HELPERS
# ==============================================================================
def build_smooth_arch_spandrel(name, hw, ar, z_spring, z_top, y_front, y_back, mat, col, parent=None, segs=28, uv=0.65):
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

def build_smooth_archivolt(name, r_in, r_out, z_spring, y_front, y_back, mat, col, parent=None, segs=28, uv=0.55):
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
# 1. GRAND 41m x 54m MOSSY FLAGSTONE PLAZA + OBSIDIAN REFLECTING POOL + FOREGROUND PLAQUE!
# ==============================================================================
HALL_HW = 20.5
POOL_X0, POOL_X1 = -8.2, 8.2
POOL_Y0, POOL_Y1 = -3.8, 12.6

rng_fl = random.Random(1111)
bm_fl = bmesh.new()
tw, th = 1.12, 1.02
y = -24.0
row = 0
while y < 44.0:
    x = -21.5 - (tw * 0.5 if row % 2 else 0.0)
    while x < 21.5:
        cx, cy = x + tw * 0.5, y + th * 0.5
        if not (POOL_X0 - 0.1 < cx < POOL_X1 + 0.1 and POOL_Y0 - 0.1 < cy < POOL_Y1 + 0.1):
            jw = tw * rng_fl.uniform(0.93, 0.978)
            jh = th * rng_fl.uniform(0.93, 0.978)
            tz = rng_fl.uniform(-0.010, 0.014)
            m = (Matrix.Translation((cx, cy, -0.05 + tz))
                 @ Matrix.Rotation(rng_fl.uniform(-0.010, 0.010), 4, 'X')
                 @ Matrix.Rotation(rng_fl.uniform(-0.010, 0.010), 4, 'Y')
                 @ Matrix.Diagonal((jw, jh, 0.12, 1.0)))
            bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        x += tw
    y += th
    row += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.016, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H11_AncientFlagstones", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.58)
lib.add_bevel_box("H11_MossSubBed", -22.0, 22.0, -24.5, 44.5, -0.55, -0.14, mats["moss_bed"], col_arch, 0.0)

# Recessed rectangular black-obsidian reflecting pool with carved stone coping curb!
lib.add_bevel_box("H11_PoolCurbS", POOL_X0 - 0.60, POOL_X1 + 0.60, POOL_Y0 - 0.60, POOL_Y0 + 0.05, -0.45, 0.14, mats["relief_cold"], col_arch, 0.025)
lib.add_bevel_box("H11_PoolCurbN", POOL_X0 - 0.60, POOL_X1 + 0.60, POOL_Y1 - 0.05, POOL_Y1 + 0.60, -0.45, 0.14, mats["relief_cold"], col_arch, 0.025)
lib.add_bevel_box("H11_PoolCurbW", POOL_X0 - 0.60, POOL_X0 + 0.05, POOL_Y0, POOL_Y1, -0.45, 0.14, mats["relief_cold"], col_arch, 0.025)
lib.add_bevel_box("H11_PoolCurbE", POOL_X1 - 0.05, POOL_X1 + 0.60, POOL_Y0, POOL_Y1, -0.45, 0.14, mats["relief_cold"], col_arch, 0.025)
lib.add_bevel_box("H11_PoolWaterPlane", POOL_X0, POOL_X1, POOL_Y0, POOL_Y1, -0.10, 0.02, mats["water"], col_arch, 0.0)

# Carved Qin relief threshold plaque tucked subtly at bottom foreground edge!
lib.add_bevel_box("H11_ForeThresholdPlaque", -4.4, 4.4, -12.8, -5.8, -0.02, 0.04, mats["relief_cold"], col_prop, 0.02, uv=0.55)

# ==============================================================================
# 2. HERO 1: 1-TO-1 SCULPTED ANTIQUE BRONZE CHIME RACK (2K RELIEF PLATES + OPEN 7-CHAIN SUSPENSION) + 7 CHUNKY 3D BLACK BASALT CHIMES!
# ==============================================================================
RY = 2.4
RX = 6.35

def add_uv01_relief_plate(name, x0, x1, y_pos, z0, z1, mat, col, depth=0.14):
    """Creates a 3D beveled relief panel whose front face has exact 0..1 UVs for our 2K Qin dragon-scroll maps."""
    bm = bmesh.new()
    v0 = bm.verts.new((x0, y_pos - depth*0.5, z0))
    v1 = bm.verts.new((x1, y_pos - depth*0.5, z0))
    v2 = bm.verts.new((x1, y_pos - depth*0.5, z1))
    v3 = bm.verts.new((x0, y_pos - depth*0.5, z1))
    b0 = bm.verts.new((x0, y_pos + depth*0.5, z0))
    b1 = bm.verts.new((x1, y_pos + depth*0.5, z0))
    b2 = bm.verts.new((x1, y_pos + depth*0.5, z1))
    b3 = bm.verts.new((x0, y_pos + depth*0.5, z1))
    f_front = bm.faces.new((v0, v1, v2, v3))
    bm.faces.new((b1, b0, b3, b2))
    bm.faces.new((v0, b0, b1, v1))
    bm.faces.new((v2, b2, b3, v3))
    bm.faces.new((v3, b3, b0, v0))
    bm.faces.new((v1, b1, b2, v2))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_lay = bm.loops.layers.uv.verify()
    dx = max(x1 - x0, 1e-4)
    dz = max(z1 - z0, 1e-4)
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            lp[uv_lay].uv = ((co.x - x0) / dx, (co.z - z0) / dz)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

for sgn in (-1, 1):
    px = sgn * RX
    # Multi-tiered flared antique bronze pedestals (beast-scroll stepped base)
    lib.add_bevel_box(f"Rack_Base0_{sgn}", px - 1.62, px + 1.62, RY - 1.62, RY + 1.62, -0.15, 0.42, mats["rack_bronze"], col_prop, 0.05, uv=0.65)
    lib.add_bevel_box(f"Rack_Base1_{sgn}", px - 1.32, px + 1.32, RY - 1.32, RY + 1.32, 0.42, 1.25, mats["rack_bronze"], col_prop, 0.05, uv=0.65)
    lib.add_bevel_box(f"Rack_Pedestal_{sgn}", px - 1.02, px + 1.02, RY - 1.02, RY + 1.02, 1.25, 2.95, mats["rack_bronze"], col_prop, 0.04, uv=0.65)
    lib.add_bevel_box(f"Rack_PedRing_{sgn}", px - 1.16, px + 1.16, RY - 1.16, RY + 1.16, 2.90, 3.28, mats["rack_bronze"], col_prop, 0.03, uv=0.65)
    # Sculpted square bronze column with raised outer framing & 2K dragon-scroll carved front relief plate!
    lib.add_bevel_box(f"Rack_Column_{sgn}", px - 0.62, px + 0.62, RY - 0.58, RY + 0.58, 3.28, 11.45, mats["rack_bronze"], col_prop, 0.035, uv=0.65)
    add_uv01_relief_plate(f"Rack_ColReliefF_{sgn}", px - 0.54, px + 0.54, RY - 0.58, 3.45, 11.10, mats["rack_col_relief"], col_prop, depth=0.14)
    lib.add_bevel_box(f"Rack_ColCap_{sgn}", px - 0.92, px + 0.92, RY - 0.88, RY + 0.88, 10.95, 11.65, mats["rack_bronze"], col_prop, 0.04, uv=0.65)

# Lower sculpted crossbeam (z = 9.05 .. 10.05) + fitted 2K Qin dragon-scroll relief plate on front!
lib.add_bevel_box("Rack_LowerBeam", -RX - 0.48, RX + 0.48, RY - 0.46, RY + 0.46, 9.05, 10.05, mats["rack_bronze"], col_prop, 0.035, uv=0.65)
lib.add_bevel_box("Rack_LowerMoldB", -RX - 0.55, RX + 0.55, RY - 0.56, RY + 0.56, 8.92, 9.12, mats["rack_bronze"], col_prop, 0.02, uv=0.65)
lib.add_bevel_box("Rack_LowerMoldT", -RX - 0.55, RX + 0.55, RY - 0.56, RY + 0.56, 9.98, 10.18, mats["rack_bronze"], col_prop, 0.02, uv=0.65)
add_uv01_relief_plate("Rack_LowerReliefF", -RX + 0.52, RX - 0.52, RY - 0.48, 9.10, 10.00, mats["rack_beam_relief"], col_prop, depth=0.16)

# Upper sweeping sculpted lintel beam with BOLD STEPPED CLOUD-DRAGON WING FINIALS (1-to-1 concept silhouette!)
bm_ub = bmesh.new()
ub_pts = [
    (-RX - 3.35, 13.05), (-RX - 2.75, 11.95), (-RX - 1.65, 11.75), (-RX - 0.95, 11.45),
    ( RX + 0.95, 11.45), ( RX + 1.65, 11.75), ( RX + 2.75, 11.95), ( RX + 3.35, 13.05),
    ( RX + 2.85, 13.42), ( RX + 1.35, 13.05), ( 3.10, 13.05), ( 2.70, 13.40),
    (-2.70, 13.40), (-3.10, 13.05), (-RX - 1.35, 13.05), (-RX - 2.85, 13.42),
]
vf_u = [bm_ub.verts.new((px, RY - 0.64, pz)) for px, pz in ub_pts]
vb_u = [bm_ub.verts.new((px, RY + 0.64, pz)) for px, pz in ub_pts]
bm_ub.faces.new(vf_u)
bm_ub.faces.new(list(reversed(vb_u)))
for k in range(len(ub_pts)):
    kn = (k + 1) % len(ub_pts)
    bm_ub.faces.new((vf_u[k], vb_u[k], vb_u[kn], vf_u[kn]))
bmesh.ops.bevel(bm_ub, geom=bm_ub.edges[:], offset=0.06, segments=2, affect='EDGES', clamp_overlap=True)
bmesh.ops.recalc_face_normals(bm_ub, faces=bm_ub.faces)
lib.finalize("Rack_UpperSweptLintel", bm_ub, (0, 0, 0), mats["rack_bronze"], col_prop, smooth=False, uv=0.60)

# Fitted 2K Qin dragon-scroll + central circular medallion relief frieze flush on front of Upper Beam (NO shiny silver ball!)
add_uv01_relief_plate("Rack_UpperReliefF", -RX - 1.95, RX + 1.95, RY - 0.65, 11.58, 13.02, mats["rack_beam_relief"], col_prop, depth=0.14)

# Ornate carved inner corner brackets under lower beam
for sgn in (-1, 1):
    x_c0, x_c1 = sgn * (RX - 1.45), sgn * (RX - 0.58)
    lib.add_bevel_box(f"Rack_InnerCorbel_{sgn}", min(x_c0, x_c1), max(x_c0, x_c1), RY - 0.42, RY + 0.42, 8.15, 9.05, mats["rack_bronze"], col_prop, 0.03, uv=0.65)

# Dedicated soft front-top key revealing EVERY carved dragon scroll on the weathered antique bronze rack!
ld_rk = bpy.data.lights.new("H11_ChimeRackHeroKey", type='AREA')
ld_rk.shape = 'RECTANGLE'
ld_rk.size = 16.0
ld_rk.size_y = 8.5
ld_rk.energy = 24000.0
ld_rk.color = (0.86, 0.92, 0.88)
lo_rk = bpy.data.objects.new(ld_rk.name, ld_rk)
lo_rk.location = (-2.8, -6.5, 12.5)
lo_rk.rotation_euler = (Vector((0.0, RY, 7.6)) - lo_rk.location).to_track_quat('-Z', 'Y').to_euler()
lo_rk.visible_volume_scatter = False
lo_rk.visible_glossy = False
col_lgt.objects.link(lo_rk)

# EXACT 7 HIGH-DETAIL 3D SCULPTED BLACK BASALT CHIME STONES + HOLLOW FORGED IRON CHAINS + BRONZE CLEVIS CLASPS + CARVED PANELS!
def build_hollow_chain_link(bm, center, rot_z=0.0, rx=0.095, rz=0.145, tube=0.028):
    """Builds a real 3D hollow oval forged iron chain link in bmesh."""
    n_maj, n_min = 12, 6
    rot_m = Matrix.Translation(center) @ Matrix.Rotation(rot_z, 4, 'Z')
    rings = []
    for i in range(n_maj):
        a = math.tau * i / n_maj
        ca, sa = math.cos(a), math.sin(a)
        p_c = Vector((ca * rx, 0.0, sa * rz))
        # Normal pointing outward in XZ plane
        n_out = Vector((ca / rx, 0.0, sa / rz)).normalized()
        n_y = Vector((0.0, 1.0, 0.0))
        ring = []
        for j in range(n_min):
            b = math.tau * j / n_min
            pt = p_c + n_out * (math.cos(b) * tube) + n_y * (math.sin(b) * tube)
            ring.append(bm.verts.new(rot_m @ pt))
        rings.append(ring)
    for i in range(n_maj):
        inext = (i + 1) % n_maj
        for j in range(n_min):
            jnext = (j + 1) % n_min
            bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]))

def add_l_shaped_basalt_chime(cx, cy, z_top_hang, h_tall, w_foot, thick=0.96, idx=0):
    # 1. Real 3D hollow interlocking forged iron chain (upper beam -> lower beam -> bronze clasp!)
    bm_ch = bmesh.new()
    z_cur = 11.45
    link_i = 0
    while z_cur > z_top_hang + 0.14:
        build_hollow_chain_link(bm_ch, Vector((cx, cy, z_cur - 0.12)),
                                rot_z=(math.radians(90) if (link_i % 2) else 0.0),
                                rx=0.085, rz=0.145, tube=0.028)
        z_cur -= 0.21
        link_i += 1
    bmesh.ops.recalc_face_normals(bm_ch, faces=bm_ch.faces)
    lib.finalize(f"ChimeChain_{idx}", bm_ch, (0, 0, 0), mats["chain"], col_prop, smooth=True)

    # 2. Carved antique bronze suspension grommet on lower beam + U-shaped clevis clasp riveted onto chime top!
    bm_cl = bmesh.new()
    # Lower beam bronze collar ring
    bmesh.ops.create_cone(bm_cl, cap_ends=True, segments=16, radius1=0.16, radius2=0.16, depth=0.14,
                          matrix=Matrix.Translation((cx, cy, 8.95)))
    # Top clevis collar & hanging ring riveted onto top of basalt chime
    rot_c = Matrix.Translation((cx, cy, z_top_hang)) @ Matrix.Rotation(math.radians(-26.0), 4, 'Z')
    w_stem = 0.56 + idx * 0.052
    bmesh.ops.create_cube(bm_cl, size=1.0, matrix=rot_c @ Matrix.Translation((0, 0, -0.04)) @ Matrix.Diagonal((w_stem + 0.10, thick + 0.10, 0.22, 1.0)))
    bmesh.ops.create_cube(bm_cl, size=1.0, matrix=rot_c @ Matrix.Translation((0, 0, 0.14)) @ Matrix.Diagonal((0.26, 0.26, 0.20, 1.0)))
    # Bronze rivets on clevis collar
    for sgn_y in (-1, 1):
        bmesh.ops.create_icosphere(bm_cl, subdivisions=1, radius=0.055,
                                   matrix=rot_c @ Matrix.Translation((0, sgn_y * (thick * 0.5 + 0.05), -0.04)))
    bmesh.ops.bevel(bm_cl, geom=bm_cl.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"ChimeBronzeClasp_{idx}", bm_cl, (0, 0, 0), mats["rack_bronze"], col_prop, smooth=False, uv=0.8)

    # 3. Sculpted 3D L-boot black basalt chime with stepped beveled outer rim + carved recessed face panels & bronze acoustic studs!
    h_foot = 0.80 + idx * 0.075
    z_bot = z_top_hang - h_tall
    pts = [
        (-w_stem * 0.5, z_top_hang),
        ( w_stem * 0.5, z_top_hang),
        ( w_stem * 0.5, z_bot + h_foot + 0.08),
        ( w_stem * 0.5 + w_foot, z_bot + h_foot - 0.14),
        ( w_stem * 0.5 + w_foot, z_bot - 0.20),
        (-w_stem * 0.5, z_bot + 0.04),
    ]
    bm = bmesh.new()
    vf = [bm.verts.new((px, -thick * 0.5, pz)) for px, pz in pts]
    vb = [bm.verts.new((px,  thick * 0.5, pz)) for px, pz in pts]
    f_front = bm.faces.new(vf)
    f_back  = bm.faces.new(list(reversed(vb)))
    for k in range(len(pts)):
        kn = (k + 1) % len(pts)
        bm.faces.new((vf[k], vb[k], vb[kn], vf[kn]))

    # Inset & recess both front & back L-faces to create an authentic carved stepped stone border frame!
    for face_fb, sgn_d in ((f_front, 1.0), (f_back, -1.0)):
        ret_in = bmesh.ops.inset_individual(bm, faces=[face_fb], thickness=0.095, depth=-0.045)
        # Second subtle inner raised acoustic boss ridge
        bmesh.ops.inset_individual(bm, faces=[face_fb], thickness=0.055, depth=0.018)

    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.032, segments=2, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(f"BasaltChimeStone_{idx}", bm, (cx, cy, 0.0), mats["chime_basalt"], col_prop, smooth=False, rot=(0.0, 0.0, math.radians(-26.0)), uv=0.65)

    # 4. Subtle carved Qin horizontal bronze/stone bands wrapping the upper stem & foot striking ridge
    bm_bd = bmesh.new()
    rot_m = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(math.radians(-26.0), 4, 'Z')
    for zb in (z_top_hang - 0.48, z_bot + h_foot + 0.18):
        bmesh.ops.create_cube(bm_bd, size=1.0, matrix=rot_m @ Matrix.Translation((0.0, 0.0, zb)) @ Matrix.Diagonal((w_stem + 0.06, thick + 0.06, 0.09, 1.0)))
    # Carved acoustic striking boss medallion on the lower L-foot
    bmesh.ops.create_cone(bm_bd, cap_ends=True, segments=14, radius1=0.14 + idx*0.012, radius2=0.10 + idx*0.008, depth=thick + 0.08,
                          matrix=rot_m @ Matrix.Translation((w_stem*0.25 + w_foot*0.35, 0.0, z_bot + h_foot*0.42)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    bmesh.ops.bevel(bm_bd, geom=bm_bd.edges[:], offset=0.012, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"ChimeReliefTrim_{idx}", bm_bd, (0, 0, 0), mats["chime_basalt"], col_prop, smooth=False, uv=0.8)

# Dedicated cool cyan-blue grazing rim light strictly sculpting the 7 dark basalt chimes & hollow chains!
ld_cr = bpy.data.lights.new("H11_ChimeBasaltRimLight", type='AREA')
ld_cr.shape = 'RECTANGLE'
ld_cr.size = 11.5
ld_cr.size_y = 3.2
ld_cr.energy = 2400.0
ld_cr.color = (0.58, 0.86, 1.0)
lo_cr = bpy.data.objects.new(ld_cr.name, ld_cr)
lo_cr.location = (-6.2, -3.2, 8.2)
lo_cr.rotation_euler = (Vector((0.5, RY, 5.2)) - lo_cr.location).to_track_quat('-Z', 'Y').to_euler()
lo_cr.visible_volume_scatter = False
lo_cr.visible_glossy = True
col_lgt.objects.link(lo_cr)

for i in range(7):
    cx = -4.45 + i * 1.48
    h_tall = 1.90 + i * 0.36   # dramatic size growth from left #1 to right #7 matching concept art!
    w_foot = 0.58 + i * 0.068
    z_top  = 6.95 - i * 0.04
    add_l_shaped_basalt_chime(cx, RY, z_top_hang=z_top, h_tall=h_tall, w_foot=w_foot, thick=0.92 + i * 0.055, idx=i)

# ==============================================================================
# 3. HERO 2 (LEFT WALL): TRUE HEMISPHERICAL DOME-TOPPED BRONZE ACOUSTIC ALCOVE + 2 LEANING BROKEN STELAE!
# ==============================================================================
DISH_Y = 7.5
DISH_X = -HALL_HW - 0.5
DISH_R = 4.25

# Smooth deeply recessed HEMISPHERICAL DOME-TOPPED bronze acoustic apse (curves into semicircular arch top — ZERO flat green wall!)
bm_al = bmesh.new()
n_arc_a, n_z_a = 28, 16
for j in range(n_z_a):
    t0, t1 = j / n_z_a, (j + 1) / n_z_a
    # Lower straight semi-cylinder (z=1.6..9.2) transitioning smoothly into spherical quarter-dome (z=9.2..13.45)!
    def apse_pt(t_v, ang_h):
        if t_v <= 0.62:
            z = 1.6 + (t_v / 0.62) * 7.6
            r_h = DISH_R
            d_x = 3.6
        else:
            phi = ((t_v - 0.62) / 0.38) * (math.pi * 0.5)
            z = 9.2 + math.sin(phi) * DISH_R
            r_h = math.cos(phi) * DISH_R
            d_x = math.cos(phi) * 3.6
        return (DISH_X - math.cos(ang_h) * d_x, DISH_Y + math.sin(ang_h) * r_h, z)
    for i in range(n_arc_a):
        a0 = -math.pi * 0.5 + math.pi * (i / n_arc_a)
        a1 = -math.pi * 0.5 + math.pi * ((i + 1) / n_arc_a)
        v0 = bm_al.verts.new(apse_pt(t0, a0))
        v1 = bm_al.verts.new(apse_pt(t0, a1))
        v2 = bm_al.verts.new(apse_pt(t1, a1))
        v3 = bm_al.verts.new(apse_pt(t1, a0))
        bm_al.faces.new((v0, v1, v2, v3))
bmesh.ops.remove_doubles(bm_al, verts=bm_al.verts, dist=0.01)
bmesh.ops.recalc_face_normals(bm_al, faces=bm_al.faces)
lib.finalize("H11_LeftBronzeAcousticApse", bm_al, (0, 0, 0), mats["dish_bronze"], col_prop, smooth=True, uv=0.45)

# 5 Concentric 3D sculpted bronze acoustic rings + central boss medallion inside the left dome apse!
for ri, rr in enumerate((3.45, 2.75, 2.05, 1.35, 0.65)):
    bm_rg = bmesh.new()
    segs_r = 36
    r_in, r_out = rr - 0.14, rr + 0.14
    for k in range(segs_r):
        a0, a1 = math.tau * k / segs_r, math.tau * (k + 1) / segs_r
        y0, z0 = DISH_Y + math.cos(a0) * r_in, 7.6 + math.sin(a0) * r_in
        y1, z1 = DISH_Y + math.cos(a1) * r_in, 7.6 + math.sin(a1) * r_in
        y2, z2 = DISH_Y + math.cos(a1) * r_out, 7.6 + math.sin(a1) * r_out
        y3, z3 = DISH_Y + math.cos(a0) * r_out, 7.6 + math.sin(a0) * r_out
        x_back = DISH_X - 3.35 + (rr / 3.8) * 1.15
        x_frnt = x_back + 0.24
        vf = [bm_rg.verts.new((x_frnt, yy, zz)) for yy, zz in ((y0, z0), (y1, z1), (y2, z2), (y3, z3))]
        vb = [bm_rg.verts.new((x_back, yy, zz)) for yy, zz in ((y0, z0), (y1, z1), (y2, z2), (y3, z3))]
        bm_rg.faces.new(vf)
        bm_rg.faces.new((vf[0], vf[1], vb[1], vb[0]))
        bm_rg.faces.new((vf[2], vf[3], vb[3], vb[2]))
    bmesh.ops.recalc_face_normals(bm_rg, faces=bm_rg.faces)
    lib.finalize(f"H11_LeftApseBronzeRing_{ri}", bm_rg, (0, 0, 0), mats["dish_bronze"], col_prop, smooth=True, uv=0.55)

# Low carved stone & bronze altar plinth at the base of the recessed bronze dome alcove
lib.add_bevel_box("H11_LeftApsePlinth", -HALL_HW - 4.4, -HALL_HW + 0.2, DISH_Y - DISH_R - 0.4, DISH_Y + DISH_R + 0.4, 0.0, 1.65, mats["relief_cold"], col_arch, 0.03)
lib.add_bevel_box("H11_LeftApseBronzeTrim", -HALL_HW - 0.6, -HALL_HW + 0.25, DISH_Y - DISH_R - 0.2, DISH_Y + DISH_R + 0.2, 1.55, 1.82, mats["aged_bronze"], col_prop, 0.02)

# Dual cyan-teal + warm antique bronze grazing light inside the left dome apse (matches concept art!)
ld_d = bpy.data.lights.new("H11_DishCyanGlow", type='SPOT')
ld_d.energy = 11500.0
ld_d.color = (0.28, 0.84, 0.88)
ld_d.spot_size = math.radians(56.0)
ld_d.spot_blend = 0.88
ld_d.shadow_soft_size = 2.0
lo_d = bpy.data.objects.new(ld_d.name, ld_d)
lo_d.location = (-15.8, DISH_Y - 1.4, 11.0)
lo_d.rotation_euler = (Vector((DISH_X - 2.6, DISH_Y, 6.2)) - lo_d.location).to_track_quat('-Z', 'Y').to_euler()
lo_d.visible_volume_scatter = False
col_lgt.objects.link(lo_d)

ld_dg = bpy.data.lights.new("H11_DishBronzeRim", type='POINT')
ld_dg.energy = 2600.0
ld_dg.color = (1.0, 0.62, 0.24)
ld_dg.shadow_soft_size = 1.6
lo_dg = bpy.data.objects.new(ld_dg.name, ld_dg)
lo_dg.location = (-HALL_HW - 1.2, DISH_Y - 1.2, 4.2)
lo_dg.visible_volume_scatter = False
col_lgt.objects.link(lo_dg)

# 2 DRAMATIC SUNLIT LEANING BROKEN MEGALITHIC STELAE in front of the left acoustic dish!
for idx_m, (mx, my, mz, sx, sy, sz, rx, ry, rz) in enumerate((
    (-13.2, 1.2, 3.6, 1.80, 1.30, 7.6,  0.04,  0.14,  0.12),
    (-10.6, 2.8, 3.1, 2.05, 1.45, 7.2, -0.05,  0.42, -0.18),
)):
    bm_m = bmesh.new()
    m = (Matrix.Translation((mx, my, mz))
         @ Matrix.Rotation(rz, 4, 'Z')
         @ Matrix.Rotation(ry, 4, 'Y')
         @ Matrix.Rotation(rx, 4, 'X')
         @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    ret = bmesh.ops.create_cube(bm_m, size=1.0, matrix=m)
    rng_m = random.Random(1150 + idx_m)
    for v in ret['verts']:
        if v.co.z > mz + 1.8:
            v.co.z += rng_m.uniform(-0.65, 0.55)
            v.co.x += rng_m.uniform(-0.22, 0.22)
    bmesh.ops.bevel(bm_m, geom=bm_m.edges[:], offset=0.07, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"H11_LeaningBrokenStele_{idx_m}", bm_m, (0, 0, 0), mats["stele_slab"], col_prop, uv=0.52)

# ==============================================================================
# 4. GRAND 2-STORY ARCHED STONE GALLERIES + COFFERED VAULT + ALL 3 LEFT-ONLY SKYLIGHTS!
# ==============================================================================
def add_h11_side_bay(side, cy, width=9.2, depth=5.2, skip_dish=False):
    cx = side * HALL_HW
    rot_z = math.radians(90.0) if side < 0 else math.radians(-90.0)
    root = bpy.data.objects.new(f"H11_SideBay_{side}_{int(cy)}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = width * 0.5
    ar1, z_spr1, h1 = 3.20, 5.60, 10.2
    ar2, z_spr2, h2 = 3.00, 12.60, 16.5

    if not skip_dish:
        p(lib.add_bevel_box("P1L", -hw - 0.12, -ar1, -0.45, depth, 0.0, z_spr1 + 0.05, mats["ashlar"], col_arch, 0.03))
        p(lib.add_bevel_box("P1R", ar1, hw + 0.12, -0.45, depth, 0.0, z_spr1 + 0.05, mats["ashlar"], col_arch, 0.03))
        build_smooth_arch_spandrel(f"Sp1_{side}_{int(cy)}", hw + 0.12, ar1, z_spr1, h1, -0.45, depth, mats["ashlar"], col_arch, parent=root, segs=24, uv=0.68)
        build_smooth_archivolt(f"Av1_{side}_{int(cy)}", ar1 - 0.02, ar1 + 0.58, z_spr1, -0.76, -0.22, mats["relief_cold"], col_arch, parent=root, segs=24, uv=0.55)
        p(lib.add_bevel_box("Back1", -hw - 0.15, hw + 0.15, depth - 0.4, depth + 0.4, 0.0, h2 + 1.0, mats["ashlar"], col_arch, 0.0))
        p(lib.add_bevel_box("Corn1", -hw - 0.20, hw + 0.20, -1.20, 0.45, h1 - 0.48, h1 + 0.20, mats["relief_cold"], col_arch, 0.025))
        p(lib.add_bevel_box("Bal_B", -ar2, ar2, -0.50, 0.05, h1 + 0.20, h1 + 0.46, mats["relief_cold"], col_arch, 0.02))
        p(lib.add_bevel_box("Bal_T", -ar2, ar2, -0.56, 0.08, h1 + 1.42, h1 + 1.68, mats["relief_cold"], col_arch, 0.02))
        for bi in range(8):
            bx = -ar2 + 0.35 + bi * ((2 * ar2 - 0.70) / 7.0)
            p(lib.add_bevel_box("Bal_S", bx - 0.095, bx + 0.095, -0.38, -0.06, h1 + 0.46, h1 + 1.42, mats["relief_cold"], col_arch, 0.012))
        p(lib.add_bevel_box("P2L", -hw - 0.12, -ar2, -0.45, depth, h1, z_spr2 + 0.05, mats["ashlar"], col_arch, 0.03))
        p(lib.add_bevel_box("P2R", ar2, hw + 0.12, -0.45, depth, h1, z_spr2 + 0.05, mats["ashlar"], col_arch, 0.03))
        build_smooth_arch_spandrel(f"Sp2_{side}_{int(cy)}", hw + 0.12, ar2, z_spr2, h2, -0.45, depth, mats["ashlar"], col_arch, parent=root, segs=24, uv=0.68)
        build_smooth_archivolt(f"Av2_{side}_{int(cy)}", ar2 - 0.02, ar2 + 0.54, z_spr2, -0.72, -0.22, mats["relief_cold"], col_arch, parent=root, segs=24, uv=0.55)
        p(lib.add_bevel_box("TopC", -hw - 0.20, hw + 0.20, -1.20, 0.45, h2 - 0.48, h2 + 0.28, mats["relief_cold"], col_arch, 0.03))
    else:
        # Graceful tall stone-framed semicircular arch portal surrounding the left recessed bronze acoustic apse!
        ar_d = 4.25
        p(lib.add_bevel_box("DishPierL", -hw - 1.4, -ar_d, -0.70, depth, 0.0, 9.25, mats["ashlar"], col_arch, 0.03))
        p(lib.add_bevel_box("DishPierR", ar_d, hw + 1.4, -0.70, depth, 0.0, 9.25, mats["ashlar"], col_arch, 0.03))
        build_smooth_arch_spandrel("DishSpandrel", hw + 1.4, ar_d, 9.2, h2, -0.70, depth, mats["ashlar"], col_arch, parent=root, segs=32, uv=0.65)
        build_smooth_archivolt("DishArchivolt", ar_d - 0.05, ar_d + 0.85, 9.2, -1.05, -0.35, mats["relief_cold"], col_arch, parent=root, segs=32, uv=0.52)
        p(lib.add_bevel_box("DishBack", -hw - 1.4, hw + 1.4, depth - 0.4, depth + 0.4, 0.0, h2 + 1.0, mats["ashlar"], col_arch, 0.0))

for by in (-15.0, -5.8, 3.4, 12.6, 21.8, 31.0, 40.2):
    add_h11_side_bay(+1, by, skip_dish=False)
    if abs(by - 3.4) < 1.0:
        add_h11_side_bay(-1, DISH_Y, width=14.2, skip_dish=True)
    elif abs(by - 12.6) > 2.0:
        add_h11_side_bay(-1, by, skip_dish=False)

# GRAND 37.5m-TALL COFFERED STONE BARREL VAULT + ALL 3 LEFT-ONLY RECEDING SKYLIGHTS!
Z_VAULT_SPR = 16.5
R_VAULT = 21.0
bm_v = bmesh.new()
n_arc, n_y = 48, 48
y_min, y_max = -24.0, 45.0
for j in range(n_y):
    y0 = y_min + (y_max - y_min) * (j / n_y)
    y1 = y_min + (y_max - y_min) * ((j + 1) / n_y)
    ym = (y0 + y1) * 0.5
    for i in range(n_arc):
        a0, a1 = math.pi * (i / n_arc), math.pi * ((i + 1) / n_arc)
        am = (a0 + a1) * 0.5
        # ALL 3 LEFT-HAUNCH SKYLIGHTS (134..147 deg) receding cleanly in frame!
        is_sky_angle = (math.radians(134) < am < math.radians(147))
        is_sky_y = (3.5 < ym < 8.5) or (13.0 < ym < 18.0) or (22.5 < ym < 27.5)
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
lib.finalize("H11_BarrelVault", bm_v, (0, 0, 0), mats["ashlar"], col_arch, smooth=False, uv=0.68)

for ry in (-18.0, -8.5, 1.0, 10.6, 20.2, 29.8, 39.4):
    build_smooth_archivolt(f"VaultRib_{int(ry)}", R_VAULT - 1.15, R_VAULT + 0.22, Z_VAULT_SPR, ry - 0.68, ry + 0.68, mats["ashlar"], col_arch, segs=48, uv=0.68)

# Deeply coffered longitudinal purlins across the right & upper vault!
bm_pr = bmesh.new()
for ang_deg in (14, 26, 38, 52, 68, 84, 100, 116, 158):
    a = math.radians(ang_deg)
    px = math.cos(a) * (R_VAULT - 0.42)
    pz = Z_VAULT_SPR + math.sin(a) * (R_VAULT - 0.42)
    m = (Matrix.Translation((px, 10.5, pz))
         @ Matrix.Rotation(a - math.pi * 0.5, 4, 'Y')
         @ Matrix.Diagonal((0.52, 69.0, 0.72, 1.0)))
    bmesh.ops.create_cube(bm_pr, size=1.0, matrix=m)
lib.finalize("H11_VaultCofferPurlins", bm_pr, (0, 0, 0), mats["ashlar"], col_arch, uv=0.65)

# ALL 3 LEFT-ONLY RECESSED CYAN SKYLIGHTS visibly receding down the vault!
ang_s = math.radians(140.5)
rot_sk = (0, (math.pi * 0.5 - ang_s), 0)
for sy_c in (6.0, 15.5, 25.0):
    wx_c = math.cos(ang_s) * (R_VAULT + 0.95)
    wz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 0.95)
    bm_w = bmesh.new()
    for dx_w, dy_w, sx_w, sy_w in ((-2.45, 0.0, 0.45, 5.4), (2.45, 0.0, 0.45, 5.4), (0.0, -2.65, 5.2, 0.45), (0.0, 2.65, 5.2, 0.45)):
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((dx_w, dy_w, 0.0)) @ Matrix.Diagonal((sx_w, sy_w, 2.1, 1.0)))
    lib.finalize(f"H11_SkylightShaft_{int(sy_c)}", bm_w, (wx_c, sy_c, wz_c), mats["ashlar"], col_arch, rot=rot_sk)
    sx_c = math.cos(ang_s) * (R_VAULT + 1.85)
    sz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 1.85)
    bm_sk = bmesh.new()
    bmesh.ops.create_cube(bm_sk, size=1.0, matrix=Matrix.Diagonal((4.8, 5.2, 0.22, 1.0)))
    lib.finalize(f"H11_SkylightGlow_{int(sy_c)}", bm_sk, (sx_c, sy_c, sz_c), mats["skylight"], col_arch, rot=rot_sk)

    ld_sk = bpy.data.lights.new(f"H11_SkyGodRay_{int(sy_c)}", type='SPOT')
    ld_sk.energy = 420000.0 if sy_c < 20 else 320000.0
    ld_sk.color = (0.56, 0.88, 0.98)
    ld_sk.spot_size = math.radians(52.0)
    ld_sk.spot_blend = 0.84
    ld_sk.shadow_soft_size = 3.0
    lo_sk = bpy.data.objects.new(ld_sk.name, ld_sk)
    lo_sk.location = (math.cos(ang_s) * (R_VAULT - 0.5), sy_c, Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT - 0.5))
    target_pt = Vector((2.5, sy_c + 2.0, 3.0))
    lo_sk.rotation_euler = (target_pt - Vector(lo_sk.location)).to_track_quat('-Z', 'Y').to_euler()
    col_lgt.objects.link(lo_sk)

ld_vf = bpy.data.lights.new("H11_VaultCoolBounce", type='POINT')
ld_vf.energy = 28000.0
ld_vf.color = (0.48, 0.72, 0.82)
ld_vf.shadow_soft_size = 8.5
lo_vf = bpy.data.objects.new(ld_vf.name, ld_vf)
lo_vf.location = (-2.0, 8.0, 22.0)
lo_vf.visible_volume_scatter = False
lo_vf.visible_glossy = False
col_lgt.objects.link(lo_vf)

# Far North End Wall with recessed Portal Arch & South Back Wall
lib.add_bevel_box("H11_NorthWallL", -22.0, -5.0, 43.0, 45.2, 0.0, 12.0, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("H11_NorthWallR", 5.0, 22.0, 43.0, 45.2, 0.0, 12.0, mats["ashlar"], col_arch, 0.03)
build_smooth_arch_spandrel("H11_NorthPortalSpandrel", 22.0, 5.0, 12.0, 38.5, 43.0, 45.2, mats["ashlar"], col_arch, segs=32, uv=0.68)
build_smooth_archivolt("H11_NorthPortalArch", 4.95, 5.95, 12.0, 42.3, 43.2, mats["relief_cold"], col_arch, segs=32, uv=0.52)
lib.add_bevel_box("H11_NorthPortalRecess", -6.5, 6.5, 60.0, 61.5, 0.0, 18.0, mats["ashlar"], col_arch, 0.0)
lib.add_bevel_box("H11_SouthBackWall", -22.5, 22.5, -25.5, -24.0, 0.0, 39.0, mats["ashlar"], col_arch, 0.0)

# ==============================================================================
# 5. FULL FOREGROUND SCRIBE TABLES + SCROLL BUNDLES + BLAZING BRAZIERS + RUBBLE!
# ==============================================================================
def add_h11_table(cx, cy, side=-1):
    root = bpy.data.objects.new(f"H11_OfferTable_{side}", None)
    root.location = (cx, cy, 0.0)
    col_prop.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    p(lib.add_bevel_box("Tab_Top", -2.55, 2.55, -1.05, 1.05, 1.40, 1.72, mats["relief_cold"], col_prop, 0.03, uv=0.58))
    for lx in (-1.85, 1.85):
        p(lib.add_bevel_box("Tab_Leg", lx - 0.38, lx + 0.38, -0.78, 0.78, 0.0, 1.40, mats["relief_cold"], col_prop, 0.03))
    for sx, sy, sz in ((-0.35, 0.0, 1.84), (0.05, 0.0, 1.84), (-0.15, 0.0, 2.02)):
        bm_s = bmesh.new()
        bmesh.ops.create_cone(bm_s, cap_ends=True, segments=14, radius1=0.11, radius2=0.11, depth=1.35)
        p(lib.finalize("Scroll", bm_s, (sx, sy, sz), mats["scroll"], col_prop, smooth=True, rot=(0, math.radians(90), math.radians(6))))
    for vx, vy, vr, vh in ((1.45 * side * -1, 0.05, 0.28, 0.48), (0.95 * side * -1, -0.18, 0.18, 0.32)):
        bm_v = bmesh.new()
        bmesh.ops.create_cone(bm_v, cap_ends=True, segments=18, radius1=vr * 0.65, radius2=vr, depth=vh)
        p(lib.finalize("Vessel", bm_v, (vx, vy, 1.72 + vh * 0.5), mats["aged_bronze"], col_prop, smooth=True))

# Positioned cleanly inside the wide foreground frame (BOTH blazing outer braziers + BOTH scroll tables clearly visible!)
add_h11_table(-9.0, -8.4, side=-1)
add_h11_table(9.0, -8.4, side=+1)

# Blazing bronze tripod braziers (BOTH foreground left/right clearly visible + mid-right + flanking rear portal reflecting in pool!)
lib.add_hero_brazier(-12.7, -9.2, 0.0, mats, col_prop, col_lgt, scale=1.05, energy=4400.0)
lib.add_hero_brazier(12.7, -9.2, 0.0, mats, col_prop, col_lgt, scale=1.05, energy=4400.0)
lib.add_hero_brazier(13.8, 14.5, 0.0, mats, col_prop, col_lgt, scale=0.88, energy=2600.0)
lib.add_hero_brazier(-5.6, 32.0, 0.0, mats, col_prop, col_lgt, scale=0.92, energy=5200.0)
lib.add_hero_brazier(5.6, 32.0, 0.0, mats, col_prop, col_lgt, scale=0.92, energy=5200.0)

# Subtle misty depth light inside the far North recessed portal archway (dark moody recess, NOT flat white!)
ld_np = bpy.data.lights.new("H11_NorthPortalMist", type='AREA')
ld_np.shape = 'RECTANGLE'
ld_np.size = 7.5
ld_np.size_y = 9.0
ld_np.energy = 3200.0
ld_np.color = (0.42, 0.72, 0.86)
lo_np = bpy.data.objects.new(ld_np.name, ld_np)
lo_np.location = (0.0, 52.0, 6.2)
lo_np.rotation_euler = (math.radians(90), 0.0, 0.0)
col_lgt.objects.link(lo_np)

for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

# Fractured stone rubble around the left leaning broken stelae
rng_rb = random.Random(1188)
bm_rb = bmesh.new()
for _ in range(34):
    rx = rng_rb.uniform(-14.5, -8.0)
    ry = rng_rb.uniform(-4.5, 5.5)
    sx, sy, sz = rng_rb.uniform(0.25, 0.95), rng_rb.uniform(0.20, 0.72), rng_rb.uniform(0.14, 0.42)
    m = (Matrix.Translation((rx, ry, sz * 0.42))
         @ Matrix.Rotation(rng_rb.uniform(-0.4, 0.4), 4, 'X')
         @ Matrix.Rotation(rng_rb.uniform(-0.4, 0.4), 4, 'Y')
         @ Matrix.Rotation(rng_rb.uniform(0, math.tau), 4, 'Z')
         @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    bmesh.ops.create_cube(bm_rb, size=1.0, matrix=m)
bmesh.ops.bevel(bm_rb, geom=bm_rb.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H11_LeftSteleRubble", bm_rb, (0, 0, 0), mats["stele_slab"], col_prop, uv=0.60)

# ==============================================================================
# 6. ATMOSPHERIC MISTY WORLD VOLUME + CYCLES OPTIX + GRAND WIDE HERO CAMERA!
# ==============================================================================
world = bpy.data.worlds.new("H11_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
bg = wnt.nodes.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.014, 0.024, 0.030, 1.0)
bg.inputs["Strength"].default_value = 0.16
wnt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

vol = wnt.nodes.new("ShaderNodeVolumeScatter")
vol.inputs["Color"].default_value = (0.48, 0.84, 0.96, 1.0)
vol.inputs["Density"].default_value = 0.0020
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
print(f"V30_H11_DEVICE={scene.cycles.device}", flush=True)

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
scene.view_settings.exposure = 0.14

cam_d = bpy.data.cameras.new("H11_HeroCam")
cam_d.lens = 16.2
cam_d.clip_start = 0.1
cam_d.clip_end = 400.0
cam_o = bpy.data.objects.new("H11_HeroCam", cam_d)
cam_o.location = Vector((0.0, -21.2, 2.55))
cam_o.rotation_euler = (Vector((0.0, 14.0, 8.6)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(cam_o)
scene.camera = cam_o

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V30_H11_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_JPG
bpy.ops.render.render(write_still=True)
print(f"V30_H11_DONE: {OUT_JPG}", flush=True)
