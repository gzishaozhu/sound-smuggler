# -*- coding: utf-8 -*-
"""
QI-01 v38.0 TRUE 1-TO-1 AAA BUILD — H15_E1 东翼B音道蜂窝消声巨石堂
Exact architectural & prop match to H15_E1_东翼B音道蜂窝消声巨石堂.jpg:
  - Monumental barrel-vaulted Qin anechoic megalith basilica with REAL 3D DOUBLE-STEPPED
    SQUARE ACOUSTIC COFFERS across BOTH side walls, ENTIRE curved barrel vault, and back-wall flanks!
  - Single dramatic rectangular cyan skylight cut cleanly into the rear barrel-vault crown,
    pouring a luminous wispy volumetric cyan-blue god-ray beam onto the altar & fallen column
  - Signature Hero 1: Giant fractured Qin carved relief stone megalith column leaning diagonally
    from upper-left down into center-foreground, surrounded by a mossy shattered rubble impact crater
  - Signature Hero 2: Monumental oxidized verdigris-bronze & antique-gold Qin Acoustic Resonance Altar
    (3-tier stone dais, gold-trimmed console with tuning keys, tall twin bronze organ-pipe pillars,
    arched stele crest with concentric circular acoustic dishes & vertical fluted sound pipes)
  - 5 riveted forged-iron standing fire braziers (2 left + 3 right) with rising wispy smoke plumes,
    wooden barrels at far right, casting warm amber reflections across wet mossy 3D beveled flagstones
    and warm golden bounce into the deep 3D recessed vault coffers!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H15_E1_东翼B音道蜂窝消声巨石堂_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H15_E1_东翼B音道蜂窝消声巨石堂_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H15_CofferedArch")
col_prop = bpy.data.collections.new("02_H15_AltarAndColumn")
col_lgt  = bpy.data.collections.new("03_H15_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS (AAA CALIBRATED)
# ==============================================================================
def make_2k_megalith_stone(name, pack="old_stone_wall", uv_scale=0.34, val=0.22,
                           tint_col=(0.48, 0.62, 0.70, 1.0), bump_str=0.98,
                           moss_strength=0.0, moss_up_only=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28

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
    tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.86
    tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    base_out = tint.outputs[2]
    if moss_strength > 0.01:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
        up_r = nt.nodes.new("ShaderNodeMapRange")
        up_r.inputs["From Min"].default_value = 0.25 if moss_up_only else -0.4
        up_r.inputs["From Max"].default_value = 0.82 if moss_up_only else 0.7
        nt.links.new(sep_n.outputs["Z"], up_r.inputs["Value"])

        nm = nt.nodes.new("ShaderNodeTexNoise")
        nm.inputs["Scale"].default_value = 2.4; nm.inputs["Detail"].default_value = 9.0
        nt.links.new(tc.outputs["Object"], nm.inputs["Vector"])

        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
        nt.links.new(up_r.outputs["Result"], mul.inputs[0])
        nt.links.new(nm.outputs["Fac"], mul.inputs[1])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.28; mr.inputs["From Max"].default_value = 0.60
        mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = moss_strength
        nt.links.new(mul.outputs["Value"], mr.inputs["Value"])

        mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
        mix_m.inputs[7].default_value = (0.022, 0.052, 0.010, 1.0)
        nt.links.new(mr.outputs["Result"], mix_m.inputs["Factor"])
        nt.links.new(base_out, mix_m.inputs[6])
        base_out = mix_m.outputs[2]

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.4
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.90
    nt.links.new(base_out, mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.48; rm.inputs["To Max"].default_value = 0.90
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.62 if bump_str < 0.7 else 1.15
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.045
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_carved_column_stone(name, relief_png="qin_relief_height.png", uv_scale=0.65, val=0.28):
    """Deeply carved Qin stone megalith with lush damp moss clinging to upward-facing & lower broken surfaces."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.30

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_st = nt.nodes.new("ShaderNodeMapping"); mp_st.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["UV"], mp_st.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "defense_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n):
        nt.links.new(mp_st.outputs["Vector"], im.inputs["Vector"])

    mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
    img_h = nt.nodes.new("ShaderNodeTexImage")
    img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", relief_png), 'Non-Color')
    nt.links.new(mp_r.outputs["Vector"], img_h.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.08; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.54, 0.66, 0.70, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.34, 0.40, 0.42, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])

    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'RGBA'; mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.90
    nt.links.new(tint.outputs[2], mix_r.inputs[6]); nt.links.new(cr.outputs["Color"], mix_r.inputs[7])

    # Lush damp moss near lower ground-impact end (world Z < 2.3m & facing up)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep_p.inputs["Vector"])
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])

    z_low = nt.nodes.new("ShaderNodeMapRange")
    z_low.inputs["From Min"].default_value = 0.6; z_low.inputs["From Max"].default_value = 2.6
    z_low.inputs["To Min"].default_value = 1.0; z_low.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_p.outputs["Z"], z_low.inputs["Value"])

    up_m = nt.nodes.new("ShaderNodeMapRange")
    up_m.inputs["From Min"].default_value = 0.05; up_m.inputs["From Max"].default_value = 0.70
    nt.links.new(sep_n.outputs["Z"], up_m.inputs["Value"])

    nm = nt.nodes.new("ShaderNodeTexNoise"); nm.inputs["Scale"].default_value = 1.2; nm.inputs["Detail"].default_value = 7.0
    nt.links.new(geo.outputs["Position"], nm.inputs["Vector"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(z_low.outputs["Result"], m1.inputs[0]); nt.links.new(up_m.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(nm.outputs["Fac"], m2.inputs[1])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.16; mr.inputs["From Max"].default_value = 0.48
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 0.85
    nt.links.new(m2.outputs["Value"], mr.inputs["Value"])

    mix_moss = nt.nodes.new("ShaderNodeMix"); mix_moss.data_type = 'RGBA'
    mix_moss.inputs[7].default_value = (0.048, 0.108, 0.018, 1.0)
    nt.links.new(mr.outputs["Result"], mix_moss.inputs["Factor"]); nt.links.new(mix_r.outputs[2], mix_moss.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.5
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(mix_moss.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.46; rm.inputs["To Max"].default_value = 0.86
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.85
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.75; bp.inputs["Distance"].default_value = 0.055
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.95, val=0.34, sat=0.58,
                  tint_col=(0.40, 0.82, 0.68, 1.0), metal=0.80, rough_min=0.26, rough_max=0.68, bump_str=0.72):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Specular IOR Level"].default_value = 0.50

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, pack)
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.82; tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.70
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = rough_min; rm.inputs["To Max"].default_value = rough_max
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.12
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.028
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_wet_mossy_floor():
    """Dark wet mossy 3D flagstones with fire-reflecting puddles and muted organic moss."""
    m = bpy.data.materials.new("H15_WetMossyFloor")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.56

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.44, 0.44, 0.44)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "monastery_stone_floor")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.14; hsv.inputs["Value"].default_value = 0.082
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.42, 0.56, 0.54, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    mn = nt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 0.30; mn.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], mn.inputs["Vector"])
    inv_d = nt.nodes.new("ShaderNodeMapRange")
    inv_d.inputs["From Min"].default_value = 0.14; inv_d.inputs["From Max"].default_value = 0.58
    inv_d.inputs["To Min"].default_value = 1.0; inv_d.inputs["To Max"].default_value = 0.0
    nt.links.new(img_d.outputs["Color"], inv_d.inputs["Value"])

    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'
    nt.links.new(inv_d.outputs["Result"], mm.inputs[0]); nt.links.new(mn.outputs["Fac"], mm.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.16; mr.inputs["From Max"].default_value = 0.48
    nt.links.new(mm.outputs["Value"], mr.inputs["Value"])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.030, 0.075, 0.015, 1.0)
    nt.links.new(mr.outputs["Result"], mix_m.inputs["Factor"]); nt.links.new(tint.outputs[2], mix_m.inputs[6])

    # Wet puddles reflecting left & right braziers!
    pn = nt.nodes.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.22; pn.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], pn.inputs["Vector"])
    pr = nt.nodes.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 0.44; pr.inputs["From Max"].default_value = 0.62
    nt.links.new(pn.outputs["Fac"], pr.inputs["Value"])

    wdk = nt.nodes.new("ShaderNodeMix"); wdk.data_type = 'RGBA'; wdk.blend_type = 'MULTIPLY'
    wdk.inputs[7].default_value = (0.50, 0.54, 0.56, 1.0)
    nt.links.new(pr.outputs["Result"], wdk.inputs["Factor"]); nt.links.new(mix_m.outputs[2], wdk.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(wdk.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.26; rm.inputs["To Max"].default_value = 0.72
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"])
    mix_wr = nt.nodes.new("ShaderNodeMix"); mix_wr.data_type = 'FLOAT'; mix_wr.inputs["B"].default_value = 0.035
    nt.links.new(pr.outputs["Result"], mix_wr.inputs["Factor"]); nt.links.new(rm.outputs["Result"], mix_wr.inputs["A"])
    nt.links.new(mix_wr.outputs["Result"], bsdf.inputs["Roughness"])

    inv_p = nt.nodes.new("ShaderNodeMath"); inv_p.operation = 'SUBTRACT'; inv_p.inputs[0].default_value = 1.0
    nt.links.new(pr.outputs["Result"], inv_p.inputs[1])
    bp_str = nt.nodes.new("ShaderNodeMath"); bp_str.operation = 'MULTIPLY'; bp_str.inputs[1].default_value = 0.82
    nt.links.new(inv_p.outputs["Value"], bp_str.inputs[0])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.90
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.04
    nt.links.new(bp_str.outputs["Value"], bp.inputs["Strength"])
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_smoke_plume_mat():
    m = bpy.data.materials.new("H15_SmokePlume")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.72, 0.74, 0.76, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.35

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = 'QUADRATIC_SPHERE'
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"])
    nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 2.4; noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul.inputs[0]); nt.links.new(noise.outputs["Fac"], mul.inputs[1])

    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.22; ramp.inputs["From Max"].default_value = 0.72
    ramp.inputs["To Min"].default_value = 0.0; ramp.inputs["To Max"].default_value = 0.26
    nt.links.new(mul.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


# Instantiate Materials (Fine chisel-dressed Qin temple granite for crisp architectural coffer lines!)
m_coffer_stone = make_2k_megalith_stone("H15_CofferStone", "old_stone_wall", uv_scale=0.26, val=0.22,
                                        tint_col=(0.44, 0.62, 0.72, 1.0), bump_str=0.52)
m_rib_stone    = make_2k_megalith_stone("H15_ArchRibStone", "old_stone_wall", uv_scale=0.28, val=0.21,
                                        tint_col=(0.42, 0.60, 0.70, 1.0), bump_str=0.55)
m_back_stone   = make_2k_megalith_stone("H15_BackWallStone", "old_stone_wall", uv_scale=0.28, val=0.25,
                                        tint_col=(0.44, 0.66, 0.78, 1.0), bump_str=0.55)
m_dais_stone   = make_2k_megalith_stone("H15_DaisStone", "old_stone_wall", uv_scale=0.40, val=0.23,
                                        tint_col=(0.48, 0.64, 0.72, 1.0), bump_str=0.60)
m_col_carved   = make_2k_carved_column_stone("H15_FallenColumnCarved", "qin_relief_height.png", uv_scale=0.72, val=0.42)
m_col_plain    = make_2k_megalith_stone("H15_FallenColumnBase", "old_stone_wall", uv_scale=0.38, val=0.36,
                                        tint_col=(0.54, 0.66, 0.70, 1.0), bump_str=0.75, moss_strength=0.62, moss_up_only=True)
m_rubble_moss  = make_2k_megalith_stone("H15_MossyRubble", "rock_face_03", uv_scale=0.68, val=0.14,
                                        tint_col=(0.42, 0.54, 0.58, 1.0), bump_str=1.15, moss_strength=0.52, moss_up_only=True)
m_floor_wet    = make_2k_wet_mossy_floor()

# Metals for the Monumental Bronze Acoustic Altar & Braziers
m_altar_verd   = make_2k_metal("H15_AltarVerdigris", "green_metal_rust", uv_scale=0.95, val=0.56, sat=0.78,
                               tint_col=(0.24, 0.88, 0.70, 1.0), metal=0.76, rough_min=0.24, rough_max=0.58, bump_str=0.72)
m_altar_gold   = make_2k_metal("H15_AltarAntiqueGold", "metal_plate_02", uv_scale=1.25, val=0.70, sat=0.68,
                               tint_col=(0.98, 0.76, 0.34, 1.0), metal=0.88, rough_min=0.18, rough_max=0.44, bump_str=0.54)
m_brazier_iron = make_2k_metal("H15_BrazierIron", "rust_coarse_01", uv_scale=1.2, val=0.16, sat=0.48,
                               tint_col=(0.56, 0.40, 0.28, 1.0), metal=0.82, rough_min=0.38, rough_max=0.78, bump_str=0.85)
m_barrel_wood  = make_2k_megalith_stone("H15_BarrelWood", "weathered_brown_planks", uv_scale=1.4, val=0.14,
                                        tint_col=(0.64, 0.48, 0.32, 1.0), bump_str=0.85)
m_smoke        = make_smoke_plume_mat()

m_sub_bed = bpy.data.materials.new("H15_DarkSubBed")
m_sub_bed.use_nodes = True
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.006, 0.015, 0.004, 1.0)
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94

m_sky_em = bpy.data.materials.new("H15_SkylightGlow")
m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.66, 0.94, 1.0, 1.0); se.inputs["Strength"].default_value = 32.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

def make_translucent_flame_mat(name, col_bot, col_top, strength):
    """Organic flickering translucent orange-gold flame shader (no harsh white clipped cones!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5.5; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.05; cr_c.color_ramp.elements[0].color = col_bot
    cr_c.color_ramp.elements[1].position = 0.78; cr_c.color_ramp.elements[1].color = col_top
    nt.links.new(sep.outputs["Z"], cr_c.inputs["Fac"])
    nt.links.new(cr_c.outputs["Color"], em.inputs["Color"])

    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.08; cr_a.color_ramp.elements[0].color = (0.95, 0.95, 0.95, 1.0)
    cr_a.color_ramp.elements[1].position = 0.92; cr_a.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Z"], cr_a.inputs["Fac"])

    mul_a = nt.nodes.new("ShaderNodeMath"); mul_a.operation = 'MULTIPLY'
    nt.links.new(cr_a.outputs["Color"], mul_a.inputs[0]); nt.links.new(ns.outputs["Fac"], mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m

m_fire_core  = make_translucent_flame_mat("H15_FireCore",  (1.0, 0.78, 0.24, 1.0), (1.0, 0.34, 0.03, 1.0), 15.0)
m_fire_outer = make_translucent_flame_mat("H15_FireOuter", (1.0, 0.42, 0.05, 1.0), (0.85, 0.12, 0.01, 1.0), 11.0)

m_ember = bpy.data.materials.new("H15_HotEmbers")
m_ember.use_nodes = True
em_nt = m_ember.node_tree; em_nt.nodes.clear()
em_o = em_nt.nodes.new("ShaderNodeOutputMaterial"); em_b = em_nt.nodes.new("ShaderNodeBsdfPrincipled")
em_b.inputs["Base Color"].default_value = (0.04, 0.02, 0.015, 1.0)
em_b.inputs["Roughness"].default_value = 0.85
em_b.inputs["Emission Color"].default_value = (1.0, 0.30, 0.02, 1.0)
em_b.inputs["Emission Strength"].default_value = 14.0
em_nt.links.new(em_b.outputs["BSDF"], em_o.inputs["Surface"])


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def box_uv(mesh, scale=0.40):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for l in f.loops:
            co = l.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            l[uv_layer].uv = (u, v)
    bm.to_mesh(mesh)
    bm.free()


def finish_bm(bm, name, mat, col, smooth=False, uv_scale=0.40, auto_uv=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    if auto_uv:
        box_uv(mesh, scale=uv_scale)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    col.objects.link(obj)
    return obj


def add_bevel_box(bm, center, size, bevel=0.03):
    sx, sy, sz = size
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=verts)
    bmesh.ops.translate(bm, vec=center, verts=verts)
    if bevel > 0.002:
        edges = list({e for v in verts for e in v.link_edges})
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
        verts = ret_b["verts"]
    return verts


def add_cyl_between(bm, p0, p1, r0, r1=None, segs=16, cap=True):
    if r1 is None:
        r1 = r0
    v0 = Vector(p0); v1 = Vector(p1)
    dv = v1 - v0
    if dv.length < 1e-5:
        return []
    z_ax = dv.normalized()
    ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.92 else Vector((1, 0, 0))
    x_ax = ref.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    rA, rB = [], []
    for i in range(segs):
        a = math.tau * i / segs
        d = x_ax * math.cos(a) + y_ax * math.sin(a)
        rA.append(bm.verts.new(v0 + d * r0))
        rB.append(bm.verts.new(v1 + d * r1))
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((rA[i], rA[ni], rB[ni], rB[i]))
    if cap:
        bm.faces.new(list(reversed(rA)))
        bm.faces.new(rB)
    return rA + rB


def add_double_stepped_coffer_quad(bm, p00, p10, p11, p01, n_out, depth1=0.22, depth2=0.24, inset1=0.14, inset2=0.28):
    """Build a TRUE 3D DOUBLE-STEPPED RECESSED ACOUSTIC STONE COFFER on any 3D quad (wall OR curved vault!).
    p00, p10, p11, p01 are CCW corners when viewed from inside hall; n_out points OUTWARD (into stone)."""
    def interp(u, v):
        a = p00.lerp(p10, u)
        b = p01.lerp(p11, u)
        return a.lerp(b, v)

    def quad_ring(inset, depth):
        return [
            bm.verts.new(interp(inset,       inset)       + n_out * depth),
            bm.verts.new(interp(1.0 - inset, inset)       + n_out * depth),
            bm.verts.new(interp(1.0 - inset, 1.0 - inset) + n_out * depth),
            bm.verts.new(interp(inset,       1.0 - inset) + n_out * depth),
        ]

    r0 = quad_ring(0.0,    0.0)              # Outer surface frame
    r1 = quad_ring(inset1, 0.0)              # First bevel lip edge
    r2 = quad_ring(inset1 + 0.03, depth1)    # Step 1 recess bottom
    r3 = quad_ring(inset2, depth1)           # Step 2 inner shelf edge
    r4 = quad_ring(inset2 + 0.03, depth1 + depth2)  # Deep inner cavity floor

    for rA, rB in ((r0, r1), (r1, r2), (r2, r3), (r3, r4)):
        for k in range(4):
            nk = (k + 1) % 4
            bm.faces.new((rA[k], rA[nk], rB[nk], rB[k]))
    # Inner acoustic backing face
    bm.faces.new((r4[0], r4[1], r4[2], r4[3]))


# ==============================================================================
# ARCHITECTURAL CONSTANTS (EXACT 1-TO-1 BASILICA PROPORTIONS)
# ==============================================================================
HALL_HALF_W = 8.15     # Interior wall plane X = ±8.15m (width 16.3m!)
Y_START     = -8.2     # Front closure wall behind camera
Y_BACK      = 23.6     # Back triumphal-arch wall
Z_SPRING    = 7.35     # Barrel vault springing cornice
VAULT_R     = 8.15     # Semicircular vault crown at Z = 7.35 + 8.15 = 15.50m

# Transverse arch rib / pilaster positions dividing the hall into 2 grand coffered bays:
# Bay 1 (foreground): Y = -6.0 .. +7.6   (length 13.6m, 8 coffer columns!)
# Mid Pilaster / Rib: Y = +8.35
# Bay 2 (rear altar): Y = +9.1 .. +22.8  (length 13.7m, 8 coffer columns!)
RIB_YS = [-6.6, 8.35, 23.25]


def vault_pt(theta, y, r_off=0.0):
    """theta in [0, pi]: 0 = right wall (+X), pi/2 = crown (+Z), pi = left wall (-X)."""
    r = VAULT_R + r_off
    return Vector((r * math.cos(theta), y, Z_SPRING + r * math.sin(theta)))


# ==============================================================================
# 1. COFFERED SIDE WALLS + COFFERED BARREL VAULT + SINGLE CROWN CYAN SKYLIGHT
# ==============================================================================
bm_coffers = bmesh.new()
bm_ribs    = bmesh.new()
bm_shell   = bmesh.new()

# --- A. SIDE WALLS (4 VERTICAL ROWS OF REAL 3D DOUBLE-STEPPED SQUARE COFFERS!) ---
WALL_BAYS = [(-5.8, 7.55, 8), (9.15, 22.45, 8)]  # (y0, y1, n_cols)
Z_BASE = 0.72
Z_TOP_W = 7.05
N_WALL_ROWS = 4

for sx in (-1, 1):
    x_w = sx * HALL_HALF_W
    n_out = Vector((sx, 0.0, 0.0))
    # Lower dado stone plinth & upper spring cornice along full side wall
    add_bevel_box(bm_ribs, (sx * (HALL_HALF_W + 0.12), 0.5 * (Y_START + Y_BACK), 0.36), (0.68, Y_BACK - Y_START, 0.72), bevel=0.03)
    add_bevel_box(bm_ribs, (sx * (HALL_HALF_W - 0.14), 0.5 * (Y_START + Y_BACK), 7.18), (0.58, Y_BACK - Y_START, 0.32), bevel=0.04)
    add_bevel_box(bm_ribs, (sx * (HALL_HALF_W - 0.24), 0.5 * (Y_START + Y_BACK), 7.42), (0.78, Y_BACK - Y_START, 0.20), bevel=0.03)
    # Solid lightproof outer wall backing behind coffers
    add_bevel_box(bm_shell, (sx * (HALL_HALF_W + 0.85), 0.5 * (Y_START + Y_BACK), 3.9), (0.50, Y_BACK - Y_START + 1.0, 8.2), bevel=0.0)

    for y0, y1, ncols in WALL_BAYS:
        for ic in range(ncols):
            ya = y0 + (y1 - y0) * ic / ncols
            yb = y0 + (y1 - y0) * (ic + 1) / ncols
            for ir in range(N_WALL_ROWS):
                za = Z_BASE + (Z_TOP_W - Z_BASE) * ir / N_WALL_ROWS
                zb = Z_BASE + (Z_TOP_W - Z_BASE) * (ir + 1) / N_WALL_ROWS
                if sx < 0:
                    p00 = Vector((x_w, ya, za)); p10 = Vector((x_w, yb, za))
                    p11 = Vector((x_w, yb, zb)); p01 = Vector((x_w, ya, zb))
                else:
                    p00 = Vector((x_w, yb, za)); p10 = Vector((x_w, ya, za))
                    p11 = Vector((x_w, ya, zb)); p01 = Vector((x_w, yb, zb))
                add_double_stepped_coffer_quad(bm_coffers, p00, p10, p11, p01, n_out,
                                               depth1=0.22, depth2=0.26, inset1=0.14, inset2=0.29)

# --- B. COFFERED CURVED BARREL VAULT + SINGLE RECTANGULAR CROWN CYAN SKYLIGHT ---
# Bay 1 (fore): Y = -6.0..7.55, 8 rows x 13 angular coffers
# Bay 2 (rear): Y = 9.15..22.45, 7 rows x 13 angular coffers — with SINGLE SKYHOLE at crown (ia=6, ir=2..3)!
N_ANG = 13  # Odd number so ia=6 is DEAD CENTER CROWN (theta around pi/2)!
VAULT_BAYS = [
    ("Fore", -5.8,  7.55, 8, None),
    ("Rear",  9.15, 22.45, 7, (6, 3, 4)),  # Cutout deeper at iy=3..4 (Y ~ 14.8..18.6) so full bright rectangle sits cleanly at 9%-18% Y!
]

sky_cut_bounds = None  # Store exact (th0, th1, y0, y1) for skylight shaft & light!

for bname, y0, y1, n_y, sky_cell in VAULT_BAYS:
    for iy in range(n_y):
        ya = y0 + (y1 - y0) * iy / n_y
        yb = y0 + (y1 - y0) * (iy + 1) / n_y
        for ia in range(N_ANG):
            ta = 0.03 + (math.pi - 0.06) * ia / N_ANG
            tb = 0.03 + (math.pi - 0.06) * (ia + 1) / N_ANG
            is_sky = (sky_cell is not None and ia == sky_cell[0] and sky_cell[1] <= iy <= sky_cell[2])
            if is_sky:
                if sky_cut_bounds is None:
                    sky_cut_bounds = [ta, tb, ya, yb]
                else:
                    sky_cut_bounds[0] = min(sky_cut_bounds[0], ta)
                    sky_cut_bounds[1] = max(sky_cut_bounds[1], tb)
                    sky_cut_bounds[2] = min(sky_cut_bounds[2], ya)
                    sky_cut_bounds[3] = max(sky_cut_bounds[3], yb)
                continue

            tm = 0.5 * (ta + tb)
            n_out = Vector((math.cos(tm), 0.0, math.sin(tm))).normalized()
            # In Bay 2 crown band right around skylight (ia in [5,6,7]), keep smooth stone panels framing skylight!
            if sky_cell is not None and ia in (5, 6, 7) and 1 <= iy <= 4:
                # Smooth dressed stone vault panel framing the skylight (matches reference!)
                v0 = bm_ribs.verts.new(vault_pt(ta, ya, 0.0))
                v1 = bm_ribs.verts.new(vault_pt(tb, ya, 0.0))
                v2 = bm_ribs.verts.new(vault_pt(tb, yb, 0.0))
                v3 = bm_ribs.verts.new(vault_pt(ta, yb, 0.0))
                bm_ribs.faces.new((v0, v3, v2, v1))
            else:
                p00 = vault_pt(ta, ya, 0.0)
                p10 = vault_pt(ta, yb, 0.0)
                p11 = vault_pt(tb, yb, 0.0)
                p01 = vault_pt(tb, ya, 0.0)
                add_double_stepped_coffer_quad(bm_coffers, p00, p10, p11, p01, n_out,
                                               depth1=0.22, depth2=0.26, inset1=0.14, inset2=0.29)

            # Outer lightproof backing shell behind vault coffers
            o0 = bm_shell.verts.new(vault_pt(ta, ya, 0.85))
            o1 = bm_shell.verts.new(vault_pt(tb, ya, 0.85))
            o2 = bm_shell.verts.new(vault_pt(tb, yb, 0.85))
            o3 = bm_shell.verts.new(vault_pt(ta, yb, 0.85))
            bm_shell.faces.new((o0, o1, o2, o3))

# --- C. SINGLE DRAMATIC RECTANGULAR CROWN SKYLIGHT SHAFT & GOD-RAY BEAM ---
bm_sky_glow = bmesh.new()
st0, st1, sy0, sy1 = sky_cut_bounds
# Narrow slightly along theta/Y for crisp deep rectangular shaft matching reference!
st_pad = 0.015; sy_pad = 0.25
st0 += st_pad; st1 -= st_pad; sy0 += sy_pad; sy1 -= sy_pad
r_lip = -0.08
r_top = 0.85  # Crisp stone light shaft so glowing icy-cyan aperture fills 100% of skylight!

# Fill collar margin around narrowed skylight opening
for ta_c, tb_c, ya_c, yb_c in (
    (sky_cut_bounds[0], st0, sky_cut_bounds[2], sky_cut_bounds[3]),
    (st1, sky_cut_bounds[1], sky_cut_bounds[2], sky_cut_bounds[3]),
    (st0, st1, sky_cut_bounds[2], sy0),
    (st0, st1, sy1, sky_cut_bounds[3]),
):
    v0 = bm_ribs.verts.new(vault_pt(ta_c, ya_c, 0.0))
    v1 = bm_ribs.verts.new(vault_pt(tb_c, ya_c, 0.0))
    v2 = bm_ribs.verts.new(vault_pt(tb_c, yb_c, 0.0))
    v3 = bm_ribs.verts.new(vault_pt(ta_c, yb_c, 0.0))
    bm_ribs.faces.new((v0, v3, v2, v1))

# 4 vertical stone shaft walls ascending into sky
for th_s, flip in ((st0, False), (st1, True)):
    p00 = bm_ribs.verts.new(vault_pt(th_s, sy0, r_lip))
    p01 = bm_ribs.verts.new(vault_pt(th_s, sy1, r_lip))
    p11 = bm_ribs.verts.new(vault_pt(th_s, sy1, r_top))
    p10 = bm_ribs.verts.new(vault_pt(th_s, sy0, r_top))
    bm_ribs.faces.new((p00, p01, p11, p10) if not flip else (p10, p11, p01, p00))
for y_s, flip in ((sy0, True), (sy1, False)):
    p00 = bm_ribs.verts.new(vault_pt(st0, y_s, r_lip))
    p01 = bm_ribs.verts.new(vault_pt(st1, y_s, r_lip))
    p11 = bm_ribs.verts.new(vault_pt(st1, y_s, r_top))
    p10 = bm_ribs.verts.new(vault_pt(st0, y_s, r_top))
    bm_ribs.faces.new((p00, p01, p11, p10) if not flip else (p10, p11, p01, p00))

# Glowing icy-cyan sky aperture plane capping top of shaft
sv0 = bm_sky_glow.verts.new(vault_pt(st0, sy0, r_top - 0.04))
sv1 = bm_sky_glow.verts.new(vault_pt(st1, sy0, r_top - 0.04))
sv2 = bm_sky_glow.verts.new(vault_pt(st1, sy1, r_top - 0.04))
sv3 = bm_sky_glow.verts.new(vault_pt(st0, sy1, r_top - 0.04))
bm_sky_glow.faces.new((sv0, sv3, sv2, sv1))

# --- D. TRANSVERSE MASSIVE VAULT RIBS & STEPPED WALL PILASTERS ---
for ry in RIB_YS:
    # Massive stepped transverse barrel-vault arch rib
    n_seg = 42
    for i in range(n_seg):
        ta = math.pi * i / n_seg
        tb = math.pi * (i + 1) / n_seg
        for rib_w, rib_d in ((1.65, 0.24), (1.08, 0.50)):
            p00 = vault_pt(ta, ry - rib_w * 0.5, 0.12)
            p01 = vault_pt(ta, ry + rib_w * 0.5, 0.12)
            p10 = vault_pt(tb, ry - rib_w * 0.5, 0.12)
            p11 = vault_pt(tb, ry + rib_w * 0.5, 0.12)
            q00 = vault_pt(ta, ry - rib_w * 0.5, -rib_d)
            q01 = vault_pt(ta, ry + rib_w * 0.5, -rib_d)
            q10 = vault_pt(tb, ry - rib_w * 0.5, -rib_d)
            q11 = vault_pt(tb, ry + rib_w * 0.5, -rib_d)
            vv = [bm_ribs.verts.new(p) for p in (p00, p01, p11, p10, q00, q01, q11, q10)]
            bm_ribs.faces.new((vv[4], vv[7], vv[6], vv[5]))
            bm_ribs.faces.new((vv[0], vv[3], vv[7], vv[4]))
            bm_ribs.faces.new((vv[1], vv[5], vv[6], vv[2]))

    # Left & right monumental pilasters supporting transverse vault rib
    for sx in (-1, 1):
        px = sx * (HALL_HALF_W - 0.35)
        add_bevel_box(bm_ribs, (sx * (HALL_HALF_W - 0.42), ry, 0.38), (1.16, 1.78, 0.76), bevel=0.04)
        add_bevel_box(bm_ribs, (px, ry, 3.88), (0.96, 1.48, 6.24), bevel=0.04)
        add_bevel_box(bm_ribs, (sx * (HALL_HALF_W - 0.46), ry, 7.12), (1.22, 1.82, 0.44), bevel=0.04)

# Front closure wall behind camera (lightproof)
add_bevel_box(bm_shell, (0.0, Y_START - 0.4, 7.8), (HALL_HALF_W * 2.4, 0.8, 16.5), bevel=0.0)

finish_bm(bm_coffers,  "H15_AcousticCofferedShell", m_coffer_stone, col_arch, smooth=False, uv_scale=0.36)
finish_bm(bm_ribs,     "H15_VaultRibsAndPilasters", m_rib_stone,    col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_shell,    "H15_OuterLightproofShell",  m_rib_stone,    col_arch, smooth=False, uv_scale=0.30)
finish_bm(bm_sky_glow, "H15_SkylightAperturePlane", m_sky_em,       col_lgt,  smooth=False, auto_uv=False)


# ==============================================================================
# 2. BACK WALL: TRIPARTITE TRIUMPHAL ARCH ARCADE + COFFERED FLANK BAYS
# ==============================================================================
bm_back      = bmesh.new()
bm_back_trim = bmesh.new()

ARCH_C_R = 2.95   # Center arch opening width = 5.9m
ARCH_C_Z = 6.20   # Springing height of center arch -> crown at Z = 9.15m

# Main back wall backing behind central arch niche (recessed 1.8m to Y = Y_BACK + 1.8)
add_bevel_box(bm_back, (0.0, Y_BACK + 2.0, 5.2), (7.6, 0.6, 10.6), bevel=0.0)
for sx in (-1, 1):
    # Inner recess side jamb walls of central niche
    add_bevel_box(bm_back, (sx * (ARCH_C_R + 0.15), Y_BACK + 0.9, 3.1), (0.35, 1.9, 6.4), bevel=0.02)

# Curved barrel soffit inside central arch recess + spandrel above arch up to vault!
n_arc = 26
for k in range(n_arc):
    a0 = math.pi * k / n_arc; a1 = math.pi * (k + 1) / n_arc
    x0 = ARCH_C_R * math.cos(a0); z0 = ARCH_C_Z + ARCH_C_R * math.sin(a0)
    x1 = ARCH_C_R * math.cos(a1); z1 = ARCH_C_Z + ARCH_C_R * math.sin(a1)
    # Semicircular barrel vault soffit inside niche
    v0 = bm_back.verts.new((x0, Y_BACK, z0));       v1 = bm_back.verts.new((x1, Y_BACK, z1))
    v2 = bm_back.verts.new((x1, Y_BACK + 1.85, z1)); v3 = bm_back.verts.new((x0, Y_BACK + 1.85, z0))
    bm_back.faces.new((v0, v1, v2, v3))
    # Spandrel above center arch up to barrel vault crown
    z_top = 15.8
    s0 = bm_back.verts.new((x0, Y_BACK, z0)); s1 = bm_back.verts.new((x1, Y_BACK, z1))
    s2 = bm_back.verts.new((x1, Y_BACK, z_top)); s3 = bm_back.verts.new((x0, Y_BACK, z_top))
    bm_back.faces.new((s0, s3, s2, s1))

    # Molded stepped stone archivolt around center arch
    for r_in_m, r_out_m, y_off in ((ARCH_C_R - 0.04, ARCH_C_R + 0.30, -0.22), (ARCH_C_R + 0.28, ARCH_C_R + 0.56, -0.34)):
        pa0 = Vector((r_in_m * math.cos(a0),  Y_BACK + y_off, ARCH_C_Z + r_in_m * math.sin(a0)))
        pa1 = Vector((r_in_m * math.cos(a1),  Y_BACK + y_off, ARCH_C_Z + r_in_m * math.sin(a1)))
        pb0 = Vector((r_out_m * math.cos(a0), Y_BACK + y_off, ARCH_C_Z + r_out_m * math.sin(a0)))
        pb1 = Vector((r_out_m * math.cos(a1), Y_BACK + y_off, ARCH_C_Z + r_out_m * math.sin(a1)))
        qa0 = Vector((pa0.x, Y_BACK + 0.12, pa0.z)); qa1 = Vector((pa1.x, Y_BACK + 0.12, pa1.z))
        qb0 = Vector((pb0.x, Y_BACK + 0.12, pb0.z)); qb1 = Vector((pb1.x, Y_BACK + 0.12, pb1.z))
        tv = [bm_back_trim.verts.new(p) for p in (pa0, pa1, pb1, pb0, qa0, qa1, qb1, qb0)]
        bm_back_trim.faces.new((tv[0], tv[1], tv[2], tv[3]))
        bm_back_trim.faces.new((tv[0], tv[4], tv[5], tv[1]))
        bm_back_trim.faces.new((tv[3], tv[2], tv[6], tv[7]))

# Flanking Pilasters + Left & Right Blind Arched Coffer Bays!
for sx in (-1, 1):
    # Inner pilaster framing central arch
    px_in = sx * (ARCH_C_R + 0.36)
    add_bevel_box(bm_back_trim, (px_in, Y_BACK - 0.16, 3.1), (0.74, 0.56, 6.2), bevel=0.03)
    add_bevel_box(bm_back_trim, (px_in, Y_BACK - 0.24, 6.22), (0.98, 0.72, 0.30), bevel=0.03)
    add_bevel_box(bm_back_trim, (px_in, Y_BACK - 0.24, 0.32), (0.92, 0.68, 0.64), bevel=0.03)

    # Seamless solid stone masonry spandrel behind pilaster & flank bay (ZERO dark vertical gap!)
    x_sp_in = sx * (ARCH_C_R - 0.05)
    x_sp_out = sx * (HALL_HALF_W + 0.3)
    add_bevel_box(bm_back, (0.5 * (x_sp_in + x_sp_out), Y_BACK + 0.08, 11.1), (abs(x_sp_out - x_sp_in), 0.32, 9.8), bevel=0.0)

    # Solid flank wall behind lower flank coffers
    x_f0 = sx * (ARCH_C_R + 0.72)
    x_f1 = sx * (HALL_HALF_W + 0.2)
    xf_min, xf_max = min(x_f0, x_f1), max(x_f0, x_f1)
    add_bevel_box(bm_back, (0.5 * (xf_min + xf_max), Y_BACK + 0.55, 7.9), (xf_max - xf_min, 1.0, 16.0), bevel=0.0)

    # 3x4 Real 3D Double-Stepped Coffers on Back Wall Flank Bays (Z = 0.72 .. 6.10)!
    n_fc, n_fr = 3, 4
    for ic in range(n_fc):
        xa = xf_min + (xf_max - xf_min) * ic / n_fc
        xb = xf_min + (xf_max - xf_min) * (ic + 1) / n_fc
        for ir in range(n_fr):
            za = 0.72 + (6.05 - 0.72) * ir / n_fr
            zb = 0.72 + (6.05 - 0.72) * (ir + 1) / n_fr
            p00 = Vector((xa, Y_BACK, za)); p10 = Vector((xb, Y_BACK, za))
            p11 = Vector((xb, Y_BACK, zb)); p01 = Vector((xa, Y_BACK, zb))
            add_double_stepped_coffer_quad(bm_back, p00, p10, p11, p01, Vector((0, 1, 0)),
                                           depth1=0.20, depth2=0.22, inset1=0.14, inset2=0.28)

    # Blind semicircular stone archivolt crowning each flank bay (matching reference!)
    fc_x = 0.5 * (xf_min + xf_max)
    fr_r = 0.48 * (xf_max - xf_min)
    for k in range(18):
        a0 = math.pi * k / 18; a1 = math.pi * (k + 1) / 18
        p0 = Vector((fc_x + fr_r * math.cos(a0), Y_BACK - 0.16, 6.20 + fr_r * math.sin(a0)))
        p1 = Vector((fc_x + fr_r * math.cos(a1), Y_BACK - 0.16, 6.20 + fr_r * math.sin(a1)))
        add_cyl_between(bm_back_trim, p0, p1, 0.18, 0.18, 8)
    # Horizontal impost molding separating blind arch from flank coffers
    add_bevel_box(bm_back_trim, (fc_x, Y_BACK - 0.12, 6.18), (xf_max - xf_min, 0.38, 0.24), bevel=0.025)

finish_bm(bm_back,      "H15_BackTriumphalWall", m_back_stone, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_back_trim, "H15_BackArchivolts",    m_rib_stone,  col_arch, smooth=False, uv_scale=0.40)


# ==============================================================================
# 3. SIGNATURE HERO 1 — GIANT FALLEN CARVED QIN MEGALITH COLUMN & MOSSY CRATER!
# ==============================================================================
# Leaning diagonally from upper-left (-5.10, 5.05, 5.55) smashing down-right onto wet floor (-0.72, 5.25, 0.56)
# cleanly LEFT of the Bronze Acoustic Altar so the Altar is 100% UNOBSTRUCTED!
COL_TOP = Vector((-5.10, 5.05, 5.55))
COL_BOT = Vector((-0.72, 5.25, 0.56))
col_axis = (COL_TOP - COL_BOT)
COL_LEN = col_axis.length
col_dir = col_axis.normalized()

# Build column cleanly in local Z (0 = broken lower base -> COL_LEN = square capital top), then transform!
col_piv = bpy.data.objects.new("H15_FallenColumnPivot", None)
col_piv.location = COL_BOT
col_piv.rotation_euler = col_dir.to_track_quat('Z', 'Y').to_euler()
col_piv.parent = None
col_prop.objects.link(col_piv)

bm_col_plain = bmesh.new()
bm_col_carve = bmesh.new()

# 1) Jagged Fractured Broken Bottom Pedestal End (Z = -0.35 .. 0.65)
rng_c = random.Random(1501)
ret_f = bmesh.ops.create_cube(bm_col_plain, size=1.0)
f_verts = ret_f["verts"]
bmesh.ops.scale(bm_col_plain, vec=(1.95, 1.95, 0.92), verts=f_verts)
for v in f_verts:
    if v.co.z < 0.0:
        v.co.z += rng_c.uniform(-0.35, 0.18)
        v.co.x *= rng_c.uniform(0.85, 1.08)
        v.co.y *= rng_c.uniform(0.85, 1.08)
bmesh.ops.translate(bm_col_plain, vec=(0, 0, 0.22), verts=f_verts)

# 2) Lower Square Carved Relief Pedestal Block (Z = 0.62 .. 1.95)
add_bevel_box(bm_col_plain, (0, 0, 1.28), (1.88, 1.88, 1.28), bevel=0.05)
# 4 deeply carved recessed Qin relief panels on all 4 faces of lower square base!
for ang_deg in (0, 90, 180, 270):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    if abs(ca) > 0.5:
        add_bevel_box(bm_col_carve, (ca * 0.94, 0, 1.28), (0.10, 1.48, 0.98), bevel=0.025)
    else:
        add_bevel_box(bm_col_carve, (0, sa * 0.94, 1.28), (1.48, 0.10, 0.98), bevel=0.025)

# Stepped transitional cornice rings between square base & cylindrical carved shaft (Z = 1.92 .. 2.38)
add_bevel_box(bm_col_plain, (0, 0, 2.02), (2.06, 2.06, 0.22), bevel=0.035)
add_cyl_between(bm_col_plain, (0, 0, 2.12), (0, 0, 2.36), 0.96, 0.88, 28)
add_cyl_between(bm_col_plain, (0, 0, 2.34), (0, 0, 2.48), 0.94, 0.94, 28)

# 3) Main Monumental Carved Column Shaft (Z = 2.48 .. 5.28, radius ~0.82m) with 12-faceted recessed relief panels & ribs!
add_cyl_between(bm_col_carve, (0, 0, 2.48), (0, 0, 5.26), 0.83, 0.81, 32)
# 8 Bold carved vertical stone ribs framing the Qin relief panels along the shaft (EXACT match to reference!)
for k in range(8):
    a = math.tau * k / 8.0
    p0 = (math.cos(a) * 0.84, math.sin(a) * 0.84, 2.50)
    p1 = (math.cos(a) * 0.82, math.sin(a) * 0.82, 5.24)
    add_cyl_between(bm_col_plain, p0, p1, 0.068, 0.066, 8)
# 3 Horizontal carved collar divider rings splitting shaft reliefs into dramatic Qin registers!
for hz in (3.15, 3.88, 4.60):
    add_cyl_between(bm_col_plain, (0, 0, hz - 0.07), (0, 0, hz + 0.07), 0.90, 0.90, 28)

# 4) Upper Ornamental Capital Drum + Moulded Torus Rings + Massive Square Stepped Abacus Slab (Z = 5.26 .. COL_LEN)
add_cyl_between(bm_col_plain, (0, 0, 5.26), (0, 0, 5.44), 0.95, 0.95, 28)
add_cyl_between(bm_col_carve, (0, 0, 5.44), (0, 0, 6.08), 0.89, 0.92, 28)
add_cyl_between(bm_col_plain, (0, 0, 6.08), (0, 0, 6.32), 0.96, 1.12, 28)
# Heavy square stepped capital abacus slab at upper-left tip!
add_bevel_box(bm_col_plain, (0, 0, 6.46), (2.26, 2.26, 0.28), bevel=0.04)
add_bevel_box(bm_col_plain, (0, 0, 6.72), (2.46, 2.46, 0.30), bevel=0.045)

o_cp = finish_bm(bm_col_plain, "H15_FallenColumn_Structure", m_col_plain,  col_prop, smooth=False, uv_scale=0.45)
o_cc = finish_bm(bm_col_carve, "H15_FallenColumn_QinRelief", m_col_carved, col_prop, smooth=True,  uv_scale=0.68)
o_cp.parent = col_piv
o_cc.parent = col_piv

# --- IMPACT CRATER: MASSIVE SHATTERED MOSSY MEGALITH BLOCKS & RUBBLE DEBRIS ---
bm_crater = bmesh.new()
rng_m = random.Random(1588)
# Large broken carved column chunks clustered right around shifted impact base (-0.72, 5.25)
HERO_BLOCKS = [
    (-2.35, 4.10, 0.34, 0.95, 0.72, 0.62,  0.35,  0.22, -0.18),
    (-3.45, 3.95, 0.26, 0.78, 0.62, 0.46, -0.42,  0.18,  0.25),
    ( 0.85, 4.35, 0.32, 0.88, 0.68, 0.54,  0.65, -0.25,  0.20),
    ( 1.45, 5.30, 0.28, 0.82, 0.58, 0.44, -0.30,  0.20, -0.22),
    (-1.25, 3.70, 0.22, 0.68, 0.52, 0.38,  0.80, -0.15,  0.12),
    ( 0.35, 6.45, 0.35, 0.92, 0.70, 0.58,  1.15,  0.28, -0.15),
    ( 2.35, 4.80, 0.24, 0.74, 0.56, 0.40, -0.75, -0.18,  0.22),
    (-4.05, 4.70, 0.22, 0.64, 0.54, 0.38,  0.50,  0.14,  0.16),
]
for bx, by, bz, sx, sy, sz, rz, rx, ry in HERO_BLOCKS:
    ret = bmesh.ops.create_icosphere(bm_crater, subdivisions=2, radius=0.5)
    vv = ret["verts"]
    for v in vv:
        v.co.x *= sx * rng_m.uniform(0.80, 1.22)
        v.co.y *= sy * rng_m.uniform(0.80, 1.22)
        v.co.z *= sz * rng_m.uniform(0.75, 1.18)
    rm = Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(ry, 3, 'Y')
    bmesh.ops.rotate(bm_crater, cent=(0, 0, 0), matrix=rm, verts=vv)
    bmesh.ops.translate(bm_crater, vec=(bx, by, bz), verts=vv)

# 85 smaller fractured jagged quarry shards fanned across the impact crater!
for _ in range(85):
    ang = rng_m.uniform(0, math.tau)
    dist = rng_m.uniform(0.5, 4.3)
    rx = -0.85 + math.cos(ang) * dist * 1.18
    ry =  4.85 + math.sin(ang) * dist * 0.68
    rad = rng_m.uniform(0.08, 0.26)
    ret = bmesh.ops.create_icosphere(bm_crater, subdivisions=1, radius=rad)
    vv = ret["verts"]
    sx, sy, sz = rng_m.uniform(0.8, 1.8), rng_m.uniform(0.7, 1.5), rng_m.uniform(0.28, 0.72)
    for v in vv:
        v.co.x *= sx * rng_m.uniform(0.75, 1.25)
        v.co.y *= sy * rng_m.uniform(0.75, 1.25)
        v.co.z *= sz * rng_m.uniform(0.75, 1.25)
    rm = Matrix.Rotation(rng_m.uniform(0, math.tau), 3, 'Z') @ Matrix.Rotation(rng_m.uniform(-0.35, 0.35), 3, 'X')
    bmesh.ops.rotate(bm_crater, cent=(0, 0, 0), matrix=rm, verts=vv)
    bmesh.ops.translate(bm_crater, vec=(rx, ry, rad * sz * 0.45), verts=vv)

finish_bm(bm_crater, "H15_ColumnImpactMossyRubble", m_rubble_moss, col_prop, smooth=False, uv_scale=0.72)


# ==============================================================================
# 4. SIGNATURE HERO 2 — MONUMENTAL VERDIGRIS-BRONZE & GOLD QIN ACOUSTIC ALTAR!
# ==============================================================================
ALTAR_Y = 21.85
bm_dais      = bmesh.new()
bm_altar_v   = bmesh.new()
bm_altar_g   = bmesh.new()

# 3-Tier Stepped Monumental Stone Dais (Z = 0 .. 0.72m)
add_bevel_box(bm_dais, (0.0, ALTAR_Y + 0.35, 0.12), (6.80, 4.60, 0.24), bevel=0.03)
add_bevel_box(bm_dais, (0.0, ALTAR_Y + 0.45, 0.36), (6.05, 4.00, 0.24), bevel=0.03)
add_bevel_box(bm_dais, (0.0, ALTAR_Y + 0.55, 0.60), (5.35, 3.40, 0.24), bevel=0.03)

Z0 = 0.72  # Altar base on top of dais!

# A. Lower Ornate Bronze Console Pedestal (width 4.45m, depth 1.80m, Z = 0.72 .. 2.38m)
add_bevel_box(bm_altar_v, (0.0, ALTAR_Y, Z0 + 0.74), (4.20, 1.65, 1.48), bevel=0.04)
# Gold base plinth, overhanging gold cornice lip, and embossed front divider stiles!
add_bevel_box(bm_altar_g, (0.0, ALTAR_Y, Z0 + 0.12), (4.50, 1.92, 0.24), bevel=0.03)
add_bevel_box(bm_altar_g, (0.0, ALTAR_Y, Z0 + 1.54), (4.58, 1.98, 0.18), bevel=0.03)
add_bevel_box(bm_altar_g, (0.0, ALTAR_Y, Z0 + 1.72), (4.35, 1.82, 0.18), bevel=0.025)
for sx in (-1.92, -0.96, 0.0, 0.96, 1.92):
    add_bevel_box(bm_altar_g, (sx, ALTAR_Y - 0.84, Z0 + 0.80), (0.16, 0.12, 1.24), bevel=0.02)
# Recessed verdigris panels + golden geometric inlays on console front
for px in (-1.44, -0.48, 0.48, 1.44):
    add_bevel_box(bm_altar_g, (px, ALTAR_Y - 0.85, Z0 + 0.82), (0.58, 0.06, 0.58), bevel=0.015)
    add_bevel_box(bm_altar_v, (px, ALTAR_Y - 0.88, Z0 + 0.82), (0.40, 0.06, 0.40), bevel=0.012)

# Top Console Deck: 7 Gleaming Gold-Bronze Acoustic Tuning Keys / Resonance Levers (center front!)
for ki in range(-3, 4):
    kx = ki * 0.22
    add_bevel_box(bm_altar_g, (kx, ALTAR_Y - 0.58, Z0 + 1.98), (0.11, 0.14, 0.34), bevel=0.015)
    add_cyl_between(bm_altar_g, (kx, ALTAR_Y - 0.58, Z0 + 2.15), (kx, ALTAR_Y - 0.58, Z0 + 2.26), 0.055, 0.04, 10)

# Twin Heavy Gold Corner Pedestal Turrets supporting outer organ columns (X = ±1.78)
for sx in (-1, 1):
    add_bevel_box(bm_altar_g, (sx * 1.78, ALTAR_Y + 0.35, Z0 + 2.08), (0.68, 0.72, 0.56), bevel=0.03)
    # Tall Verdigris-Bronze Fluted Side Organ Pillars rising to Z = 6.75m!
    add_cyl_between(bm_altar_v, (sx * 1.78, ALTAR_Y + 0.38, Z0 + 2.36), (sx * 1.78, ALTAR_Y + 0.38, Z0 + 5.75), 0.26, 0.24, 24)
    # Decorative gold collar bands & bulbous finial crown atop each side pillar!
    for gz in (2.52, 3.85, 5.15, 5.72):
        add_cyl_between(bm_altar_g, (sx * 1.78, ALTAR_Y + 0.38, Z0 + gz - 0.07), (sx * 1.78, ALTAR_Y + 0.38, Z0 + gz + 0.07), 0.32, 0.32, 24)
    add_cyl_between(bm_altar_g, (sx * 1.78, ALTAR_Y + 0.38, Z0 + 5.78), (sx * 1.78, ALTAR_Y + 0.38, Z0 + 6.18), 0.28, 0.10, 20)

# B. Tall Sculpted Acoustic Resonance Stele Backboard (Z = Z0+1.82 .. Z0+5.95)
ST_Y = ALTAR_Y + 0.42
# Main rectangular bronze stele body
add_bevel_box(bm_altar_v, (0.0, ST_Y, Z0 + 3.48), (3.16, 0.56, 3.36), bevel=0.04)
# Semicircular Arched Top Crest (radius 1.48m centered at Z = Z0 + 4.65 -> peak Z = Z0 + 6.13m!)
CREST_Z = Z0 + 4.62
CREST_R = 1.42
add_cyl_between(bm_altar_v, (0.0, ST_Y - 0.26, CREST_Z), (0.0, ST_Y + 0.26, CREST_Z), CREST_R, CREST_R, 36)
# Golden outer arched rim framing the entire crest!
for k in range(22):
    a0 = math.pi * k / 22; a1 = math.pi * (k + 1) / 22
    p0 = (CREST_R * math.cos(a0), ST_Y - 0.28, CREST_Z + CREST_R * math.sin(a0))
    p1 = (CREST_R * math.cos(a1), ST_Y - 0.28, CREST_Z + CREST_R * math.sin(a1))
    add_cyl_between(bm_altar_g, p0, p1, 0.13, 0.13, 10)

# Central Iconic Concentric Golden-Bronze Acoustic Resonance Dish & Boss (center of stele!)
DISH_Z = Z0 + 4.48
for rad, depth, mat_bm in (
    (0.92, 0.12, bm_altar_g),
    (0.76, 0.18, bm_altar_v),
    (0.56, 0.24, bm_altar_g),
    (0.38, 0.30, bm_altar_v),
    (0.22, 0.38, bm_altar_g),
):
    add_cyl_between(mat_bm, (0.0, ST_Y - 0.28, DISH_Z), (0.0, ST_Y - 0.28 - depth, DISH_Z), rad, rad * 0.94, 32)

# Twin Flanking Circular Resonance Discs on Left & Right of Stele (exact reference motif!)
for sx in (-1, 1):
    dx = sx * 1.12
    dz = Z0 + 3.98
    add_cyl_between(bm_altar_g, (dx, ST_Y - 0.26, dz), (dx, ST_Y - 0.42, dz), 0.42, 0.39, 24)
    add_cyl_between(bm_altar_v, (dx, ST_Y - 0.26, dz), (dx, ST_Y - 0.48, dz), 0.27, 0.24, 20)
    add_cyl_between(bm_altar_g, (dx, ST_Y - 0.26, dz), (dx, ST_Y - 0.54, dz), 0.13, 0.10, 16)
    # Stepped ornamental gold side brackets descending from flanking discs
    add_bevel_box(bm_altar_g, (dx, ST_Y - 0.32, Z0 + 2.85), (0.24, 0.22, 1.65), bevel=0.02)

# Vertical Recessed Bronze Acoustic Organ Sound-Pipes descending down center beneath dish!
for px, pr, pz_top in (
    (-0.46, 0.085, DISH_Z - 0.15),
    (-0.24, 0.095, DISH_Z - 0.25),
    ( 0.00, 0.115, DISH_Z - 0.28),
    ( 0.24, 0.095, DISH_Z - 0.25),
    ( 0.46, 0.085, DISH_Z - 0.15),
):
    add_cyl_between(bm_altar_g, (px, ST_Y - 0.36, Z0 + 1.82), (px, ST_Y - 0.36, pz_top), pr, pr, 16)

finish_bm(bm_dais,    "H15_AltarStoneDais",    m_dais_stone, col_arch, smooth=False, uv_scale=0.45)
finish_bm(bm_altar_v, "H15_AltarVerdigrisBody", m_altar_verd, col_prop, smooth=True,  uv_scale=0.65)
finish_bm(bm_altar_g, "H15_AltarAntiqueGold",   m_altar_gold, col_prop, smooth=True,  uv_scale=0.80)


# ==============================================================================
# 5. FIVE RIVETED FORGED-IRON FIRE BRAZIERS + RISING SMOKE + WOODEN BARRELS
# ==============================================================================
bm_braziers = bmesh.new()
bm_embers   = bmesh.new()
bm_fl_core  = bmesh.new()
bm_fl_outer = bmesh.new()
bm_barrels  = bmesh.new()

def add_sculpted_flame(x, y, z, scale=1.0, seed=0):
    rng = random.Random(seed)
    for k in range(5):
        ox = rng.uniform(-0.10, 0.10) * scale
        oy = rng.uniform(-0.10, 0.10) * scale
        h  = rng.uniform(0.32, 0.56) * scale
        r0 = rng.uniform(0.065, 0.105) * scale
        add_cyl_between(bm_fl_core, (x + ox, y + oy, z),
                        (x + ox * 0.4 + rng.uniform(-0.05, 0.05) * scale, y + oy * 0.4, z + h),
                        r0, r0 * 0.06, 8)
    for k in range(7):
        ang = math.tau * k / 7.0 + rng.uniform(-0.22, 0.22)
        ox = math.cos(ang) * 0.15 * scale
        oy = math.sin(ang) * 0.15 * scale
        h  = rng.uniform(0.42, 0.72) * scale
        r0 = rng.uniform(0.06, 0.095) * scale
        add_cyl_between(bm_fl_outer, (x + ox, y + oy, z - 0.03 * scale),
                        (x + ox * 0.5 + rng.uniform(-0.08, 0.08) * scale, y + oy * 0.5, z + h),
                        r0, 0.008 * scale, 7)

def build_standing_brazier(x, y, scale=1.0, light_energy=1250.0, add_smoke=True, seed=300):
    z_bowl = 1.05 * scale
    bowl_r = 0.54 * scale
    # 4 splayed forged-iron legs + curved corner ear brackets rising above rim!
    for k in range(4):
        a = math.radians(45 + 90 * k)
        ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braziers, (x + ca * bowl_r * 0.78, y + sa * bowl_r * 0.78, 0.0),
                        (x + ca * bowl_r * 0.62, y + sa * bowl_r * 0.62, z_bowl - 0.14 * scale), 0.036 * scale, 0.042 * scale, 8)
        # Rising corner handle horn on bowl rim (exact silhouette of H15 foreground braziers!)
        add_cyl_between(bm_braziers, (x + ca * bowl_r * 0.98, y + sa * bowl_r * 0.98, z_bowl - 0.08 * scale),
                        (x + ca * bowl_r * 1.12, y + sa * bowl_r * 1.12, z_bowl + 0.18 * scale), 0.032 * scale, 0.022 * scale, 8)
    # Cross ring stretcher
    for k in range(16):
        a0 = math.tau * k / 16; a1 = math.tau * (k + 1) / 16
        rb = bowl_r * 0.70
        add_cyl_between(bm_braziers, (x + rb * math.cos(a0), y + rb * math.sin(a0), z_bowl * 0.48),
                        (x + rb * math.cos(a1), y + rb * math.sin(a1), z_bowl * 0.48), 0.022 * scale, 0.022 * scale, 6)
    # Deep flared iron fire basket bowl + thick riveted upper rim collar
    add_cyl_between(bm_braziers, (x, y, z_bowl - 0.30 * scale), (x, y, z_bowl), bowl_r * 0.58, bowl_r * 0.98, 22)
    add_cyl_between(bm_braziers, (x, y, z_bowl - 0.04 * scale), (x, y, z_bowl + 0.08 * scale), bowl_r * 1.04, bowl_r * 1.08, 22)

    # Glowing charcoal ember bed
    rng = random.Random(seed)
    for _ in range(18):
        ang = rng.uniform(0, math.tau); rr = rng.uniform(0, bowl_r * 0.80)
        ret = bmesh.ops.create_icosphere(bm_embers, subdivisions=1, radius=rng.uniform(0.05, 0.095) * scale)
        bmesh.ops.translate(bm_embers, vec=(x + rr * math.cos(ang), y + rr * math.sin(ang), z_bowl + 0.02 * scale), verts=ret["verts"])

    add_sculpted_flame(x, y, z_bowl + 0.06 * scale, scale=scale * 1.18, seed=seed)

    # Primary warm firelight illuminating deep side coffers + wet floor reflections!
    ld = bpy.data.lights.new(f"Lgt_H15_Fire_{seed}", type='POINT')
    ld.color = (1.0, 0.42, 0.08)
    ld.energy = light_energy
    ld.shadow_soft_size = 0.34
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (x, y, z_bowl + 0.65 * scale)
    col_lgt.objects.link(lo)

    # Wispy rising volumetric smoke plume above brazier!
    if add_smoke:
        bm_sm = bmesh.new()
        bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
        sm_mesh = bpy.data.meshes.new(f"H15_Smoke_{seed}")
        bm_sm.to_mesh(sm_mesh); bm_sm.free()
        sm_obj = bpy.data.objects.new(sm_mesh.name, sm_mesh)
        sm_obj.location = (x, y, z_bowl + 1.85 * scale)
        sm_obj.scale = (0.68 * scale, 0.68 * scale, 1.75 * scale)
        sm_obj.data.materials.append(m_smoke)
        col_prop.objects.link(sm_obj)

# Exact 5 Fire Brazier placements cleanly inside frame matching H15_E1_东翼B音道蜂窝消声巨石堂.jpg!
BRAZIERS = [
    (-6.35,  2.15, 0.96, 1550.0, True,  301),  # 1. Foreground Left (14% X)
    (-6.55, 12.20, 0.88, 1050.0, False, 302),  # 2. Midground Left (behind column)
    ( 4.95, 19.60, 0.85,  950.0, False, 303),  # 3. Far Right Back
    ( 6.45, 11.40, 0.96, 1450.0, True,  304),  # 4. Midground Right
    ( 5.85,  1.55, 1.12, 1850.0, True,  305),  # 5. Hero Foreground Right (92% X, full bowl+fire+smoke in frame!)
]
for bx, by, bs, ben, bsm, bsd in BRAZIERS:
    build_standing_brazier(bx, by, scale=bs, light_energy=ben, add_smoke=bsm, seed=bsd)

# Wooden iron-hooped storage barrels tucked near far-right brazier (visible in reference!)
for wx, wy, wr, wh in ((6.65, 17.8, 0.42, 1.05), (6.10, 18.6, 0.36, 0.88)):
    add_cyl_between(bm_barrels, (wx, wy, 0.0), (wx, wy, wh * 0.5), wr * 0.88, wr, 18)
    add_cyl_between(bm_barrels, (wx, wy, wh * 0.5), (wx, wy, wh), wr, wr * 0.88, 18)
    add_cyl_between(bm_braziers, (wx, wy, wh * 0.22), (wx, wy, wh * 0.28), wr * 0.99, wr * 0.99, 18)
    add_cyl_between(bm_braziers, (wx, wy, wh * 0.74), (wx, wy, wh * 0.80), wr * 0.99, wr * 0.99, 18)

finish_bm(bm_braziers, "H15_IronFireBraziers", m_brazier_iron, col_prop, smooth=True,  uv_scale=0.95)
finish_bm(bm_barrels,  "H15_FarRightBarrels",  m_barrel_wood,  col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_embers,   "H15_HotEmbers",        m_ember,        col_prop, smooth=False, auto_uv=False)
finish_bm(bm_fl_core,  "H15_FlamesCore",       m_fire_core,    col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_outer, "H15_FlamesOuter",      m_fire_outer,   col_lgt,  smooth=True,  auto_uv=False)


# ==============================================================================
# 6. WET MOSSY 3D BEVELED FLAGSTONE FLOOR
# ==============================================================================
bm_sub = bmesh.new()
add_bevel_box(bm_sub, (0.0, 8.0, -0.065), (19.0, 35.0, 0.12), bevel=0.0)
finish_bm(bm_sub, "H15_DarkSubFloor", m_sub_bed, col_arch, smooth=False, auto_uv=False)

bm_fl = bmesh.new()
rng_f = random.Random(202615)
y_cur = Y_START - 0.5
row_i = 0
while y_cur < Y_BACK + 2.2:
    row_h = rng_f.uniform(0.84, 1.24)
    x_cur = -HALL_HALF_W - 0.6 + (0.48 if row_i % 2 else 0.0)
    while x_cur < HALL_HALF_W + 0.6:
        slab_w = rng_f.uniform(0.95, 1.52)
        gap = rng_f.uniform(0.016, 0.030)
        cx = x_cur + slab_w * 0.5
        cy = y_cur + row_h * 0.5
        dz = rng_f.uniform(-0.010, 0.012)
        vv = add_bevel_box(bm_fl, (cx, cy, -0.025 + dz), (slab_w - gap, row_h - gap, 0.075), bevel=0.015)
        rx = rng_f.uniform(-0.008, 0.008); ry = rng_f.uniform(-0.008, 0.008)
        bmesh.ops.rotate(bm_fl, cent=(cx, cy, 0.0), matrix=Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(ry, 3, 'Y'), verts=vv)
        x_cur += slab_w
    y_cur += row_h
    row_i += 1

finish_bm(bm_fl, "H15_WetMossy3DFlagstones", m_floor_wet, col_arch, smooth=False, uv_scale=0.36)


# ==============================================================================
# 7. VOLUMETRIC CYAN GOD-RAY SHAFT + WARM UPPER-COFFER BOUNCE LIGHTING!
# ==============================================================================
world = bpy.data.worlds.new("H15_HallWorld")
scene.world = world
world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_out = wnt.nodes.new("ShaderNodeOutputWorld")
w_bg  = wnt.nodes.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.008, 0.018, 0.026, 1.0)
w_bg.inputs["Strength"].default_value = 0.20
wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Primary Dramatic Cyan God-Ray Spotlight pouring straight down from the Single Crown Skylight!
sky_th = 0.5 * (st0 + st1)
sky_y  = 0.5 * (sy0 + sy1)
sky_l_pos = vault_pt(sky_th, sky_y, -0.25)

ld_sky = bpy.data.lights.new("Lgt_H15_CrownGodRay", type='SPOT')
ld_sky.color = (0.46, 0.88, 1.0)
ld_sky.energy = 78000.0
ld_sky.spot_size = math.radians(54)
ld_sky.spot_blend = 0.68
ld_sky.shadow_soft_size = 0.95
lo_sky = bpy.data.objects.new(ld_sky.name, ld_sky)
lo_sky.location = sky_l_pos
sky_dir = (Vector((0.0, 17.5, 1.5)) - sky_l_pos).normalized()
lo_sky.rotation_euler = sky_dir.to_track_quat('-Z', 'Y').to_euler()
lo_sky.visible_camera = False
col_lgt.objects.link(lo_sky)

# Secondary broad cyan ambient skylight bounce illuminating vault arches, fallen column & altar!
for ly, lz, en in ((4.5, 12.2, 2400.0), (15.5, 12.5, 3600.0)):
    ld = bpy.data.lights.new(f"Lgt_H15_CyanAmbient_{int(ly)}", type='AREA')
    ld.color = (0.44, 0.84, 1.0)
    ld.energy = en
    ld.size = 6.5
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (0.0, ly, lz)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_volume_scatter = False
    col_lgt.objects.link(lo)

# Dedicated Altar + Back Triumphal Arch cyan illumination + Altar Hero Specular Key!
ld_alt = bpy.data.lights.new("Lgt_H15_AltarAndArchRim", type='AREA')
ld_alt.color = (0.50, 0.88, 1.0)
ld_alt.energy = 7400.0
ld_alt.size = 7.5
lo_alt = bpy.data.objects.new(ld_alt.name, ld_alt)
lo_alt.location = (0.0, 14.5, 10.5)
lo_alt.rotation_euler = (Vector((0.0, 23.6, 5.0)) - lo_alt.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_alt.visible_camera = False
lo_alt.visible_glossy = False
lo_alt.visible_volume_scatter = False
col_lgt.objects.link(lo_alt)

ld_ak = bpy.data.lights.new("Lgt_H15_AltarBronzeKey", type='AREA')
ld_ak.color = (0.74, 0.96, 0.94)
ld_ak.energy = 2400.0
ld_ak.size = 3.2
lo_ak = bpy.data.objects.new(ld_ak.name, ld_ak)
lo_ak.location = (0.0, 18.2, 6.2)
lo_ak.rotation_euler = (Vector((0.0, ALTAR_Y, 3.6)) - lo_ak.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_ak.visible_camera = False
lo_ak.visible_volume_scatter = False
col_lgt.objects.link(lo_ak)

# Dedicated grazing cool-cyan key onto the Fallen Carved Column so every Qin dragon-relief panel pops!
ld_col = bpy.data.lights.new("Lgt_H15_FallenColKey", type='AREA')
ld_col.color = (0.56, 0.86, 1.0)
ld_col.energy = 2600.0
ld_col.size = 4.2
lo_col = bpy.data.objects.new(ld_col.name, ld_col)
lo_col.location = (1.5, 1.5, 7.6)
lo_col.rotation_euler = (Vector((-2.8, 5.1, 3.0)) - lo_col.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_col.visible_camera = False
lo_col.visible_glossy = False
lo_col.visible_volume_scatter = False
col_lgt.objects.link(lo_col)

# Signature Warm Amber Up-Bounce kissing the Left & Right Upper Coffered Vault (EXACT reference detail!)
for sx in (-1, 1):
    ld_w = bpy.data.lights.new(f"Lgt_H15_WarmCofferBounce_{'L' if sx < 0 else 'R'}", type='AREA')
    ld_w.color = (1.0, 0.50, 0.14)
    ld_w.energy = 1150.0
    ld_w.size = 4.5
    lo_w = bpy.data.objects.new(ld_w.name, ld_w)
    lo_w.location = (sx * 4.8, 3.5, 6.2)
    look_w = (Vector((sx * 7.6, 5.5, 11.4)) - lo_w.location).normalized()
    lo_w.rotation_euler = look_w.to_track_quat('-Z', 'Y').to_euler()
    lo_w.visible_camera = False
    lo_w.visible_glossy = False
    lo_w.visible_volume_scatter = False
    col_lgt.objects.link(lo_w)

# Localized Wispy Volumetric God-Ray Column descending directly under the Crown Skylight!
bm_vol = bmesh.new()
add_bevel_box(bm_vol, (0.0, sky_y + 1.8, 9.2), (10.5, 12.5, 13.8), bevel=0.0)
vol_mesh = bpy.data.meshes.new("H15_SkylightMistVolume")
bm_vol.to_mesh(vol_mesh); bm_vol.free()
vol_obj = bpy.data.objects.new("H15_SkylightMistVolume", vol_mesh)

m_mist = bpy.data.materials.new("H15_GodRayMist")
m_mist.use_nodes = True
mnt = m_mist.node_tree; mnt.nodes.clear()
m_o = mnt.nodes.new("ShaderNodeOutputMaterial")
m_v = mnt.nodes.new("ShaderNodeVolumeScatter")
m_v.inputs["Color"].default_value = (0.56, 0.88, 1.0, 1.0)
m_v.inputs["Anisotropy"].default_value = 0.66

mtc = mnt.nodes.new("ShaderNodeTexCoord")
mgrad = mnt.nodes.new("ShaderNodeTexGradient"); mgrad.gradient_type = 'QUADRATIC_SPHERE'
mmg = mnt.nodes.new("ShaderNodeMapping")
mmg.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
mmg.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
mnt.links.new(mtc.outputs["Generated"], mmg.inputs["Vector"])
mnt.links.new(mmg.outputs["Vector"], mgrad.inputs["Vector"])

mn = mnt.nodes.new("ShaderNodeTexNoise")
mn.inputs["Scale"].default_value = 0.28; mn.inputs["Detail"].default_value = 6.0; mn.inputs["Roughness"].default_value = 0.65
mnt.links.new(mtc.outputs["Object"], mn.inputs["Vector"])

mn_r = mnt.nodes.new("ShaderNodeMapRange")
mn_r.inputs["From Min"].default_value = 0.24; mn_r.inputs["From Max"].default_value = 0.78
mn_r.inputs["To Min"].default_value = 0.005; mn_r.inputs["To Max"].default_value = 0.036
mnt.links.new(mn.outputs["Fac"], mn_r.inputs["Value"])

mmul = mnt.nodes.new("ShaderNodeMath"); mmul.operation = 'MULTIPLY'
mnt.links.new(mgrad.outputs["Fac"], mmul.inputs[0])
mnt.links.new(mn_r.outputs["Result"], mmul.inputs[1])
mnt.links.new(mmul.outputs["Value"], m_v.inputs["Density"])
mnt.links.new(m_v.outputs["Volume"], m_o.inputs["Volume"])

vol_obj.data.materials.append(m_mist)
col_lgt.objects.link(vol_obj)


# ==============================================================================
# 8. CINEMATIC WIDE-ANGLE CAMERA & CYCLES GPU OPTIX RENDER
# ==============================================================================
cam_data = bpy.data.cameras.new("H15_MainCam")
cam_data.lens = 18.5
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.1
cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H15_MainCam", cam_data)
cam_obj.location = (-1.65, -7.20, 2.32)
look_dir = (Vector((1.35, 23.6, 5.72)) - cam_obj.location).normalized()
cam_obj.rotation_euler = look_dir.to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.get_devices()
for dev in prefs.devices:
    dev.use = True
scene.cycles.device = 'GPU'
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPTIX'
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.volume_bounces = 1
scene.cycles.volume_step_rate = 1.2
scene.cycles.volume_max_steps = 96

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 94
scene.render.filepath = OUT_JPG

scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = 0.25

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"[H15_E1] Saved {OUT_BLEND}, starting OptiX render -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H15_E1] Render complete -> {OUT_JPG}", flush=True)
