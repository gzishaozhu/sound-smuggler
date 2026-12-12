# -*- coding: utf-8 -*-
"""
QI-01 v37.0 TRUE 1-TO-1 AAA BUILD — H14_W6 西翼隔音听声石牢
Exact architectural & prop match to H14_W6_西翼隔音听声石牢.jpg:
  - Symmetrical 1-point perspective subterranean barrel-vaulted stone interrogation & listening prison hall
  - 5 REAL cut-out grated cyan skylights in the barrel vault (1 large center crown + 2 fore haunch + 2 mid haunch)
    with crisp 3D grate bars, deep beveled stone coffers, and volumetric cyan god-rays
  - Left & Right walls: 3 semicircular stone-arched prison cells per side with dark recessed interiors,
    heavy rusted forged-iron barred gates (vertical bars + crossbars + riveted lockplate + iron pull ring),
    stepped Qin scroll-relief stone piers, transverse vault rib arches, and lush damp wall moss
  - Signature Hero 1: Giant flanged oxidized verdigris-bronze acoustic listening pipes & dramatic curved
    flared trumpet horns projecting out from both upper walls above the cell arches
  - Signature Hero 2: 6 hanging hollow 3D forged-iron chains descending from the vault ending in open
    C-shaped hinged iron shackle cuffs
  - Signature Hero 3: Central carved Qin relief stone interrogation desk with twin glowing bronze oil lamps,
    stacked interrogation scrolls & glowing embers, carved high-back stone judge's chair behind it,
    warm amber-lit semicircular recessed domed stone apse with twin pedestal braziers & hanging wall shackles
  - Flanking left & right tripod fire braziers with soft rising smoke wisps casting long golden reflections
    across wet dark mossy 3D beveled flagstones, puddles, scattered dark stone rubble, and dropped scrolls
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H14_W6_西翼隔音听声石牢_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H14_W6_西翼隔音听声石牢_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H14_PrisonArch")
col_prop = bpy.data.collections.new("02_H14_PrisonProps")
col_lgt  = bpy.data.collections.new("03_H14_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS (AAA CALIBRATED)
# ==============================================================================
def make_2k_mossy_prison_stone(name, pack="old_stone_wall", uv_scale=0.38, val=0.22,
                               tint_col=(0.46, 0.62, 0.68, 1.0), moss_strength=0.68,
                               moss_z_min=2.0, moss_z_max=7.2, bump_str=0.95):
    """Damp subterranean Qin stone masonry with organic world-space dark-olive moss creeping on spandrels & piers."""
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
    hsv.inputs["Saturation"].default_value = 0.12
    hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.84
    tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Organic damp wall moss mask (Object space noise * height band * crevice displacement)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Soft vertical band peaking on upper cell spandrels
    z_low = nt.nodes.new("ShaderNodeMapRange")
    z_low.inputs["From Min"].default_value = moss_z_min - 1.2
    z_low.inputs["From Max"].default_value = moss_z_min + 1.5
    nt.links.new(sep.outputs["Z"], z_low.inputs["Value"])

    z_hi = nt.nodes.new("ShaderNodeMapRange")
    z_hi.inputs["From Min"].default_value = moss_z_max - 1.4
    z_hi.inputs["From Max"].default_value = moss_z_max + 1.4
    z_hi.inputs["To Min"].default_value = 1.0; z_hi.inputs["To Max"].default_value = 0.25
    nt.links.new(sep.outputs["Z"], z_hi.inputs["Value"])

    z_band = nt.nodes.new("ShaderNodeMath"); z_band.operation = 'MULTIPLY'
    nt.links.new(z_low.outputs["Result"], z_band.inputs[0])
    nt.links.new(z_hi.outputs["Result"], z_band.inputs[1])

    noise_m = nt.nodes.new("ShaderNodeTexNoise")
    noise_m.inputs["Scale"].default_value = 0.34
    noise_m.inputs["Detail"].default_value = 9.0
    noise_m.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise_m.inputs["Vector"])

    noise_fine = nt.nodes.new("ShaderNodeTexNoise")
    noise_fine.inputs["Scale"].default_value = 2.6
    noise_fine.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise_fine.inputs["Vector"])

    nm_mul = nt.nodes.new("ShaderNodeMath"); nm_mul.operation = 'MULTIPLY'
    nt.links.new(noise_m.outputs["Fac"], nm_mul.inputs[0])
    nt.links.new(z_band.outputs["Value"], nm_mul.inputs[1])

    nm_ramp = nt.nodes.new("ShaderNodeMapRange")
    nm_ramp.inputs["From Min"].default_value = 0.24
    nm_ramp.inputs["From Max"].default_value = 0.56
    nm_ramp.inputs["To Min"].default_value = 0.0
    nm_ramp.inputs["To Max"].default_value = moss_strength
    nt.links.new(nm_mul.outputs["Value"], nm_ramp.inputs["Value"])

    # Two-tone natural muted subterranean olive-moss color modulated by fine noise
    moss_col = nt.nodes.new("ShaderNodeMix"); moss_col.data_type = 'RGBA'
    moss_col.inputs[6].default_value = (0.022, 0.056, 0.012, 1.0)
    moss_col.inputs[7].default_value = (0.052, 0.098, 0.020, 1.0)
    nt.links.new(noise_fine.outputs["Fac"], moss_col.inputs["Factor"])

    mix_moss = nt.nodes.new("ShaderNodeMix"); mix_moss.data_type = 'RGBA'
    nt.links.new(nm_ramp.outputs["Result"], mix_moss.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_moss.inputs[6])
    nt.links.new(moss_col.outputs[2], mix_moss.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(mix_moss.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.44; rm.inputs["To Max"].default_value = 0.88
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"])

    # Moss is rougher/velvety
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'FLOAT'
    mix_r.inputs["B"].default_value = 0.92
    nt.links.new(nm_ramp.outputs["Result"], mix_r.inputs["Factor"])
    nt.links.new(rm.outputs["Result"], mix_r.inputs["A"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.22
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.06
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_carved_relief_stone(name, relief_png="qin_relief_height.png", uv_scale=0.72, val=0.20,
                                tint_col=(0.48, 0.62, 0.68, 1.0)):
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
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.36, 0.42, 0.44, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])

    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'RGBA'; mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.90
    nt.links.new(tint.outputs[2], mix_r.inputs[6]); nt.links.new(cr.outputs["Color"], mix_r.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(mix_r.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.48; rm.inputs["To Max"].default_value = 0.86
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.82
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.55; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_weathered_metal(name, pack="green_metal_rust", uv_scale=0.95, val=0.28, sat=0.45,
                            tint_col=(0.54, 0.72, 0.62, 1.0), metal=0.78, rough_min=0.32, rough_max=0.76, bump_str=0.72):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Specular IOR Level"].default_value = 0.48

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
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.65
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = rough_min; rm.inputs["To Max"].default_value = rough_max
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.15
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_wet_mossy_prison_floor():
    """Dark weathered charcoal-slate flagstones with muted damp moss & mirror-like wet puddles reflecting fire braziers."""
    m = bpy.data.materials.new("H14_WetMossyFloor")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.55

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.48, 0.48, 0.48)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "monastery_stone_floor")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.14; hsv.inputs["Value"].default_value = 0.072
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = (0.36, 0.56, 0.54, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Organic muted dark-olive moss patches across damp hollows
    mn = nt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 0.34; mn.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], mn.inputs["Vector"])
    inv_d = nt.nodes.new("ShaderNodeMapRange")
    inv_d.inputs["From Min"].default_value = 0.12; inv_d.inputs["From Max"].default_value = 0.60
    inv_d.inputs["To Min"].default_value = 1.0; inv_d.inputs["To Max"].default_value = 0.0
    nt.links.new(img_d.outputs["Color"], inv_d.inputs["Value"])

    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'
    nt.links.new(inv_d.outputs["Result"], mm.inputs[0]); nt.links.new(mn.outputs["Fac"], mm.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.14; mr.inputs["From Max"].default_value = 0.46
    nt.links.new(mm.outputs["Value"], mr.inputs["Value"])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.032, 0.082, 0.016, 1.0)
    nt.links.new(mr.outputs["Result"], mix_m.inputs["Factor"]); nt.links.new(tint.outputs[2], mix_m.inputs[6])

    # Large wet puddle mask (creates mirror-like fire & skylight reflection pools!)
    pn = nt.nodes.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.22; pn.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], pn.inputs["Vector"])
    pr = nt.nodes.new("ShaderNodeMapRange")
    pr.inputs["From Min"].default_value = 0.44; pr.inputs["From Max"].default_value = 0.62
    pr.inputs["To Min"].default_value = 0.0; pr.inputs["To Max"].default_value = 1.0
    nt.links.new(pn.outputs["Fac"], pr.inputs["Value"])

    # Darken wet puddle areas slightly
    wet_darken = nt.nodes.new("ShaderNodeMix"); wet_darken.data_type = 'RGBA'; wet_darken.blend_type = 'MULTIPLY'
    wet_darken.inputs[7].default_value = (0.48, 0.52, 0.55, 1.0)
    nt.links.new(pr.outputs["Result"], wet_darken.inputs["Factor"])
    nt.links.new(mix_m.outputs[2], wet_darken.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(wet_darken.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Roughness: damp stone (0.28..0.68) blended to glassy water puddles (0.035)
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.24; rm.inputs["To Max"].default_value = 0.68
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"])

    mix_wr = nt.nodes.new("ShaderNodeMix"); mix_wr.data_type = 'FLOAT'
    mix_wr.inputs["B"].default_value = 0.032
    nt.links.new(pr.outputs["Result"], mix_wr.inputs["Factor"])
    nt.links.new(rm.outputs["Result"], mix_wr.inputs["A"])
    nt.links.new(mix_wr.outputs["Result"], bsdf.inputs["Roughness"])

    # Flatten normal slightly inside water puddles for crisp fire streaks!
    inv_p = nt.nodes.new("ShaderNodeMath"); inv_p.operation = 'SUBTRACT'
    inv_p.inputs[0].default_value = 1.0
    nt.links.new(pr.outputs["Result"], inv_p.inputs[1])

    bp_str = nt.nodes.new("ShaderNodeMath"); bp_str.operation = 'MULTIPLY'
    bp_str.inputs[1].default_value = 0.82
    nt.links.new(inv_p.outputs["Value"], bp_str.inputs[0])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.88
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.038
    nt.links.new(bp_str.outputs["Value"], bp.inputs["Strength"])
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_scroll_mat():
    m = bpy.data.materials.new("H14_ParchmentScroll")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bsdf.inputs["Roughness"].default_value = 0.78

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "bamboo_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    nt.links.new(mp.outputs["Vector"], img_a.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img_n.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.58; hsv.inputs["Value"].default_value = 0.54
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.65; tint.inputs[7].default_value = (0.85, 0.68, 0.44, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    nt.links.new(tint.outputs[2], bsdf.inputs["Base Color"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.48
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_smoke_plume_mat():
    """Soft volumetric rising brazier smoke wispy shader."""
    m = bpy.data.materials.new("H14_SmokePlume")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.68, 0.72, 0.75, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.35

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = 'QUADRATIC_SPHERE'
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"])
    nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6; noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul.inputs[0])
    nt.links.new(noise.outputs["Fac"], mul.inputs[1])

    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.14; ramp.inputs["From Max"].default_value = 0.65
    ramp.inputs["To Min"].default_value = 0.0; ramp.inputs["To Max"].default_value = 0.55
    nt.links.new(mul.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


# Instantiate Material Suite
m_wall_stone  = make_2k_mossy_prison_stone("H14_WallStone", "old_stone_wall", uv_scale=0.36, val=0.28,
                                           tint_col=(0.44, 0.68, 0.78, 1.0), moss_strength=0.64, moss_z_min=2.0, moss_z_max=6.2)
m_vault_stone = make_2k_mossy_prison_stone("H14_VaultStone", "old_stone_wall", uv_scale=0.34, val=0.27,
                                           tint_col=(0.38, 0.64, 0.78, 1.0), moss_strength=0.14, moss_z_min=4.5, moss_z_max=6.8)
m_apse_stone  = make_2k_mossy_prison_stone("H14_ApseStone", "castle_brick_07", uv_scale=0.45, val=0.26,
                                           tint_col=(0.64, 0.62, 0.58, 1.0), moss_strength=0.10, moss_z_min=0.5, moss_z_max=3.0)
m_pier_stone  = make_2k_mossy_prison_stone("H14_PierStone", "defense_wall", uv_scale=0.42, val=0.27,
                                           tint_col=(0.44, 0.66, 0.76, 1.0), moss_strength=0.38, moss_z_min=2.2, moss_z_max=6.0)
m_relief_stone = make_2k_carved_relief_stone("H14_QinReliefStone", "qin_relief_height.png", uv_scale=0.72, val=0.24)
m_desk_stone   = make_2k_carved_relief_stone("H14_DeskReliefStone", "qin_relief_height.png", uv_scale=0.82, val=0.20,
                                             tint_col=(0.48, 0.60, 0.64, 1.0))
m_floor_wet   = make_2k_wet_mossy_prison_floor()
m_rubble      = make_2k_mossy_prison_stone("H14_DarkRubble", "rock_face_03", uv_scale=0.85, val=0.065,
                                           tint_col=(0.38, 0.48, 0.52, 1.0), moss_strength=0.08, moss_z_min=-1.0, moss_z_max=1.5)
m_dark_cell   = make_2k_mossy_prison_stone("H14_DarkCellInterior", "old_stone_wall", uv_scale=0.40, val=0.055,
                                           tint_col=(0.30, 0.44, 0.50, 1.0), moss_strength=0.10)

# Metals
m_rusted_iron = make_2k_weathered_metal("H14_RustedPrisonIron", "rust_coarse_01", uv_scale=1.15, val=0.28, sat=0.52,
                                        tint_col=(0.68, 0.48, 0.32, 1.0), metal=0.74, rough_min=0.36, rough_max=0.76, bump_str=0.88)
m_chain_iron  = make_2k_weathered_metal("H14_ForgedChainIron", "rust_coarse_01", uv_scale=1.40, val=0.15, sat=0.42,
                                        tint_col=(0.50, 0.40, 0.32, 1.0), metal=0.82, rough_min=0.35, rough_max=0.74, bump_str=0.80)
m_pipe_bronze = make_2k_weathered_metal("H14_VerdigrisAcousticPipe", "green_metal_rust", uv_scale=0.85, val=0.38, sat=0.54,
                                        tint_col=(0.44, 0.82, 0.68, 1.0), metal=0.74, rough_min=0.26, rough_max=0.66, bump_str=0.72)
m_pipe_flange = make_2k_weathered_metal("H14_PipeBronzeFlange", "metal_plate_02", uv_scale=1.10, val=0.32, sat=0.48,
                                        tint_col=(0.58, 0.72, 0.56, 1.0), metal=0.82, rough_min=0.24, rough_max=0.58, bump_str=0.68)
m_oil_lamp    = make_2k_weathered_metal("H14_OilLampBronze", "metal_plate_02", uv_scale=1.4, val=0.36, sat=0.62,
                                        tint_col=(0.84, 0.64, 0.34, 1.0), metal=0.88, rough_min=0.22, rough_max=0.52, bump_str=0.45)

# Props & Emissives
m_scroll      = make_scroll_mat()
m_smoke       = make_smoke_plume_mat()

m_sub_bed = bpy.data.materials.new("H14_DarkMossSubBed")
m_sub_bed.use_nodes = True
sb_bsdf = m_sub_bed.node_tree.nodes["Principled BSDF"]
sb_bsdf.inputs["Base Color"].default_value = (0.006, 0.015, 0.004, 1.0)
sb_bsdf.inputs["Roughness"].default_value = 0.94

m_barrel_clay = make_2k_mossy_prison_stone("H14_TerracottaBarrel", "clay_plaster", uv_scale=1.2, val=0.14,
                                           tint_col=(0.62, 0.44, 0.28, 1.0), moss_strength=0.05)

m_sky_emissive = bpy.data.materials.new("H14_CyanSkylightEmissive")
m_sky_emissive.use_nodes = True
sk_nt = m_sky_emissive.node_tree; sk_nt.nodes.clear()
sk_out = sk_nt.nodes.new("ShaderNodeOutputMaterial")
sk_em = sk_nt.nodes.new("ShaderNodeEmission")
sk_em.inputs["Color"].default_value = (0.64, 0.94, 1.0, 1.0)
sk_em.inputs["Strength"].default_value = 26.0
sk_nt.links.new(sk_em.outputs["Emission"], sk_out.inputs["Surface"])

m_fire_core = bpy.data.materials.new("H14_FireCore")
m_fire_core.use_nodes = True
fc_nt = m_fire_core.node_tree; fc_nt.nodes.clear()
fc_out = fc_nt.nodes.new("ShaderNodeOutputMaterial")
fc_em = fc_nt.nodes.new("ShaderNodeEmission")
fc_em.inputs["Color"].default_value = (1.0, 0.72, 0.22, 1.0)
fc_em.inputs["Strength"].default_value = 22.0
fc_nt.links.new(fc_em.outputs["Emission"], fc_out.inputs["Surface"])

m_fire_outer = bpy.data.materials.new("H14_FireOuter")
m_fire_outer.use_nodes = True
fo_nt = m_fire_outer.node_tree; fo_nt.nodes.clear()
fo_out = fo_nt.nodes.new("ShaderNodeOutputMaterial")
fo_em = fo_nt.nodes.new("ShaderNodeEmission")
fo_em.inputs["Color"].default_value = (1.0, 0.28, 0.03, 1.0)
fo_em.inputs["Strength"].default_value = 14.0
fo_nt.links.new(fo_em.outputs["Emission"], fo_out.inputs["Surface"])

m_ember = bpy.data.materials.new("H14_HotEmbers")
m_ember.use_nodes = True
em_nt = m_ember.node_tree; em_nt.nodes.clear()
em_out = em_nt.nodes.new("ShaderNodeOutputMaterial")
em_bsdf = em_nt.nodes.new("ShaderNodeBsdfPrincipled")
em_bsdf.inputs["Base Color"].default_value = (0.04, 0.02, 0.015, 1.0)
em_bsdf.inputs["Roughness"].default_value = 0.85
em_bsdf.inputs["Emission Color"].default_value = (1.0, 0.28, 0.02, 1.0)
em_bsdf.inputs["Emission Strength"].default_value = 11.0
em_nt.links.new(em_bsdf.outputs["BSDF"], em_out.inputs["Surface"])


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def box_uv(mesh, scale=0.45):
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


def finish_bm(bm, name, mat, col, smooth=False, uv_scale=0.45, auto_uv=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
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


def add_cylinder_between(bm, p0, p1, r0, r1=None, segs=12):
    if r1 is None:
        r1 = r0
    v0 = Vector(p0); v1 = Vector(p1)
    dv = v1 - v0
    length = dv.length
    if length < 1e-5:
        return []
    z_axis = dv.normalized()
    up = Vector((0, 0, 1)) if abs(z_axis.z) < 0.92 else Vector((1, 0, 0))
    x_axis = up.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()

    ring0, ring1 = [], []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        d = x_axis * ca + y_axis * sa
        ring0.append(bm.verts.new(v0 + d * r0))
        ring1.append(bm.verts.new(v1 + d * r1))
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((ring0[i], ring0[ni], ring1[ni], ring1[i]))
    bm.faces.new(list(reversed(ring0)))
    bm.faces.new(ring1)
    return ring0 + ring1


def add_swept_tube(bm, pts, radii, segs=24, cap_start=True, cap_end=False):
    """Build a smooth swept variable-radius hollow/solid pipe along a 3D polyline."""
    n = len(pts)
    rings = []
    prev_x = None
    for idx in range(n):
        p = Vector(pts[idx])
        if idx == 0:
            t = (Vector(pts[1]) - p).normalized()
        elif idx == n - 1:
            t = (p - Vector(pts[idx - 1])).normalized()
        else:
            t = (Vector(pts[idx + 1]) - Vector(pts[idx - 1])).normalized()

        if prev_x is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            x_ax = ref.cross(t).normalized()
        else:
            x_ax = (prev_x - t * prev_x.dot(t))
            if x_ax.length < 1e-5:
                ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
                x_ax = ref.cross(t).normalized()
            else:
                x_ax.normalize()
        y_ax = t.cross(x_ax).normalized()
        prev_x = x_ax

        r = radii[idx]
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            v = bm.verts.new(p + (x_ax * math.cos(ang) + y_ax * math.sin(ang)) * r)
            ring.append(v)
        rings.append(ring)

    for i in range(n - 1):
        rA, rB = rings[i], rings[i + 1]
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((rA[s], rA[ns], rB[ns], rB[s]))

    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end:
        bm.faces.new(rings[-1])
    return rings


def add_hollow_chain_link(bm, center, major_r=0.115, minor_r=0.056, wire_r=0.019, rot_z=0.0,
                          u_segs=16, v_segs=8):
    """True 3D hollow oval forged iron chain link."""
    rot_m = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector(center)
    rings = []
    for i in range(u_segs):
        u = 2.0 * math.pi * i / u_segs
        cu, su = math.cos(u), math.sin(u)
        # Oval in XZ plane: X = minor_r*cos, Z = major_r*sin
        local_p = Vector((minor_r * cu, 0.0, major_r * su))
        tangent = Vector((-minor_r * su, 0.0, major_r * cu)).normalized()
        normal = Vector((major_r * cu, 0.0, minor_r * su)).normalized()
        binorm = Vector((0.0, 1.0, 0.0))

        ring = []
        for j in range(v_segs):
            v = 2.0 * math.pi * j / v_segs
            off = normal * (wire_r * math.cos(v)) + binorm * (wire_r * math.sin(v))
            world_p = c + rot_m @ (local_p + off)
            ring.append(bm.verts.new(world_p))
        rings.append(ring)

    for i in range(u_segs):
        ni = (i + 1) % u_segs
        for j in range(v_segs):
            nj = (j + 1) % v_segs
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))


def add_open_shackle(bm, top_pos, radius=0.22, thickness=0.036, width=0.055, rot_z=0.0):
    """Heavy forged iron open C-shaped prisoner wrist/ankle shackle cuff with lug eyes at bottom gap."""
    c = Vector(top_pos) + Vector((0.0, 0.0, -radius - 0.05))
    rot_m = Matrix.Rotation(rot_z, 3, 'Z')
    # Top suspension ring lug
    add_hollow_chain_link(bm, Vector(top_pos) + Vector((0, 0, -0.02)), major_r=0.065, minor_r=0.052, wire_r=0.018, rot_z=rot_z + math.pi * 0.5)

    # C-shaped cuff band from angle -142 deg to +142 deg (0 deg = top +Z, open at bottom!)
    segs = 20
    ang_start = -math.radians(142)
    ang_end   =  math.radians(142)
    rings = []
    for i in range(segs + 1):
        t = i / segs
        ang = ang_start + (ang_end - ang_start) * t
        sa, ca = math.sin(ang), math.cos(ang)
        # In XZ plane: top is (0, 0, +R)
        r_in = radius - thickness * 0.5
        r_out = radius + thickness * 0.5
        hw = width * 0.5
        pts = [
            Vector((r_in * sa, -hw, r_in * ca)),
            Vector((r_out * sa, -hw, r_out * ca)),
            Vector((r_out * sa,  hw, r_out * ca)),
            Vector((r_in * sa,  hw, r_in * ca)),
        ]
        rings.append([bm.verts.new(c + rot_m @ p) for p in pts])

    for i in range(segs):
        rA, rB = rings[i], rings[i + 1]
        for k in range(4):
            nk = (k + 1) % 4
            bm.faces.new((rA[k], rA[nk], rB[nk], rB[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])

    # Flared locking lug ears at both open tips
    for sign_ang in (ang_start, ang_end):
        sa, ca = math.sin(sign_ang), math.cos(sign_ang)
        ear_dir = Vector((sa, 0.0, ca))
        ear_p = c + rot_m @ (ear_dir * (radius + 0.03) + Vector((0, 0, -0.045)))
        add_bevel_box(bm, ear_p, (0.07, 0.075, 0.065), bevel=0.008)


# ==============================================================================
# ARCHITECTURAL CONSTANTS (EXACT 1-TO-1 HALL PROPORTIONS)
# ==============================================================================
HALL_HALF_W = 6.75     # Side cell wall plane X = ±6.75m
Y_START     = -6.8     # Behind camera (camera at Y = -5.65)
Y_BACK      = 18.2     # Back wall plane
Z_SPRING    = 5.20     # Barrel vault springing cornice
VAULT_RX    = 6.75
VAULT_RZ    = 3.68     # Crown at Z = 5.20 + 3.68 = 8.88m (EXACT frustum fit for all 5 skylights!)

# 3 Prison Cell Bays along Y on Left & Right Walls:
CELL_BAYS = [
    (-1.4,  3.0, 2.00),  # (y0, y1, arch_r)
    ( 4.6,  9.0, 1.90),
    (10.6, 15.0, 1.85),
]
PIER_YS = [-2.2, 3.8, 9.8, 15.8]  # Stepped carved stone piers & transverse vault ribs


def vault_point(theta, y, r_offset=0.0):
    """theta in [0, pi]: 0 = right wall (+X), pi/2 = crown (+Z), pi = left wall (-X)."""
    rx = VAULT_RX + r_offset
    rz = VAULT_RZ + r_offset
    return Vector((rx * math.cos(theta), y, Z_SPRING + rz * math.sin(theta)))


# ==============================================================================
# 1. BARREL VAULT WITH 5 REAL CUT-OUT GRATED CYAN SKYLIGHTS
# ==============================================================================
# Geometrically verified inside Y=-5.65, 19mm camera frustum (ALL 5 100% VISIBLE!):
SKYLIGHTS = [
    # 1. Center Crown Large Skylight (top center 44%-56% X, 7 crisp bars -> 8 bright vertical cyan slots!)
    ("Crown_Center",   math.pi * 0.5 - 0.25,  math.pi * 0.5 + 0.25,   5.2,  8.2, 7, "longitudinal"),
    # 2. Foreground Left Haunch Skylight (upper left 27%-34% X)
    ("Haunch_Fore_L",  math.pi * 0.5 + 0.45,  math.pi * 0.5 + 0.72,   3.9,  6.5, 5, "longitudinal"),
    # 3. Foreground Right Haunch Skylight (upper right 66%-73% X)
    ("Haunch_Fore_R",  math.pi * 0.5 - 0.72,  math.pi * 0.5 - 0.45,   3.9,  6.5, 5, "longitudinal"),
    # 4. Midground Left Haunch Skylight (deeper left 33%-38% X)
    ("Haunch_Mid_L",   math.pi * 0.5 + 0.48,  math.pi * 0.5 + 0.72,  10.2, 12.6, 5, "longitudinal"),
    # 5. Midground Right Haunch Skylight (deeper right 62%-67% X)
    ("Haunch_Mid_R",   math.pi * 0.5 - 0.72,  math.pi * 0.5 - 0.48,  10.2, 12.6, 5, "longitudinal"),
]

# Build high-resolution gridded barrel vault & omit faces inside the 5 skylight cutouts!
bm_vault = bmesh.new()
# Build theta breaks & Y breaks aligning exactly with all 5 skylights!
theta_vals = sorted(set(
    [i * math.pi / 48.0 for i in range(49)] +
    [s[1] for s in SKYLIGHTS] + [s[2] for s in SKYLIGHTS]
))
y_vals = sorted(set(
    [Y_START + (Y_BACK - Y_START) * i / 36.0 for i in range(37)] +
    [s[3] for s in SKYLIGHTS] + [s[4] for s in SKYLIGHTS]
))

# Filter near-duplicate grid lines
def dedup_sorted(vals, eps=0.012):
    out = [vals[0]]
    for v in vals[1:]:
        if v - out[-1] > eps:
            out.append(v)
    return out

theta_vals = dedup_sorted(theta_vals, 0.01)
y_vals     = dedup_sorted(y_vals, 0.05)

def in_skylight(th_mid, y_mid):
    for _, t0, t1, y0, y1, _, _ in SKYLIGHTS:
        if t0 <= th_mid <= t1 and y0 <= y_mid <= y1:
            return True
    return False

vgrid_in = []
vgrid_out = []
for yi, y in enumerate(y_vals):
    row_in, row_out = [], []
    for ti, th in enumerate(theta_vals):
        row_in.append(bm_vault.verts.new(vault_point(th, y, 0.0)))
        row_out.append(bm_vault.verts.new(vault_point(th, y, 0.65)))
    vgrid_in.append(row_in)
    vgrid_out.append(row_out)

for yi in range(len(y_vals) - 1):
    ym = 0.5 * (y_vals[yi] + y_vals[yi + 1])
    for ti in range(len(theta_vals) - 1):
        tm = 0.5 * (theta_vals[ti] + theta_vals[ti + 1])
        if in_skylight(tm, ym):
            continue
        # Inner vault face (pointing inward toward hall)
        bm_vault.faces.new((vgrid_in[yi][ti], vgrid_in[yi + 1][ti], vgrid_in[yi + 1][ti + 1], vgrid_in[yi][ti + 1]))
        # Outer backing face (lightproof shell)
        bm_vault.faces.new((vgrid_out[yi][ti], vgrid_out[yi][ti + 1], vgrid_out[yi + 1][ti + 1], vgrid_out[yi + 1][ti]))

finish_bm(bm_vault, "H14_BarrelVault_Shell", m_vault_stone, col_arch, smooth=False, uv_scale=0.35)

# Build the 5 Deep Coffered Skylight Shafts + Crisp 3D Grate Bars + Cyan Sky Panels + God-Ray Lights
bm_sky_frames = bmesh.new()
bm_sky_bars   = bmesh.new()
bm_sky_glow   = bmesh.new()

for sname, t0, t1, y0, y1, n_bars, _ in SKYLIGHTS:
    # 4 shallow beveled shaft walls (0.44m deep so 100% of skylight face glows icy cyan behind the bars!)
    n_t = 6
    n_y = 4
    r_lip = -0.08
    r_top = 0.44
    # Side walls along theta = t0 and theta = t1
    for th_side, flip in ((t0, False), (t1, True)):
        for k in range(n_y):
            ya = y0 + (y1 - y0) * k / n_y
            yb = y0 + (y1 - y0) * (k + 1) / n_y
            p00 = bm_sky_frames.verts.new(vault_point(th_side, ya, r_lip))
            p01 = bm_sky_frames.verts.new(vault_point(th_side, yb, r_lip))
            p11 = bm_sky_frames.verts.new(vault_point(th_side, yb, r_top))
            p10 = bm_sky_frames.verts.new(vault_point(th_side, ya, r_top))
            bm_sky_frames.faces.new((p00, p01, p11, p10) if not flip else (p10, p11, p01, p00))
    # End walls along y = y0 and y = y1
    for y_side, flip in ((y0, True), (y1, False)):
        for k in range(n_t):
            ta = t0 + (t1 - t0) * k / n_t
            tb = t0 + (t1 - t0) * (k + 1) / n_t
            p00 = bm_sky_frames.verts.new(vault_point(ta, y_side, r_lip))
            p01 = bm_sky_frames.verts.new(vault_point(tb, y_side, r_lip))
            p11 = bm_sky_frames.verts.new(vault_point(tb, y_side, r_top))
            p10 = bm_sky_frames.verts.new(vault_point(ta, y_side, r_top))
            bm_sky_frames.faces.new((p00, p01, p11, p10) if not flip else (p10, p11, p01, p00))

    # Molded frame trim lip protruding slightly into vault
    for k in range(n_t):
        ta = t0 + (t1 - t0) * k / n_t
        tb = t0 + (t1 - t0) * (k + 1) / n_t
        add_cylinder_between(bm_sky_frames, vault_point(ta, y0, -0.06), vault_point(tb, y0, -0.06), 0.085, 0.085, 8)
        add_cylinder_between(bm_sky_frames, vault_point(ta, y1, -0.06), vault_point(tb, y1, -0.06), 0.085, 0.085, 8)
    add_cylinder_between(bm_sky_frames, vault_point(t0, y0, -0.06), vault_point(t0, y1, -0.06), 0.085, 0.085, 8)
    add_cylinder_between(bm_sky_frames, vault_point(t1, y0, -0.06), vault_point(t1, y1, -0.06), 0.085, 0.085, 8)

    # Crisp 3D parallel grate bars recessed at r_offset = +0.16 (running cleanly along Y!)
    for bi in range(1, n_bars + 1):
        th_b = t0 + (t1 - t0) * bi / (n_bars + 1)
        p_a = vault_point(th_b, y0 - 0.04, 0.16)
        p_b = vault_point(th_b, y1 + 0.04, 0.16)
        add_cylinder_between(bm_sky_bars, p_a, p_b, 0.056, 0.056, 8)

    # Emissive bright cyan sky plane capping top of shaft at r_offset = +1.02
    for k in range(n_t):
        ta = t0 + (t1 - t0) * k / n_t
        tb = t0 + (t1 - t0) * (k + 1) / n_t
        v0 = bm_sky_glow.verts.new(vault_point(ta, y0, r_top - 0.03))
        v1 = bm_sky_glow.verts.new(vault_point(tb, y0, r_top - 0.03))
        v2 = bm_sky_glow.verts.new(vault_point(tb, y1, r_top - 0.03))
        v3 = bm_sky_glow.verts.new(vault_point(ta, y1, r_top - 0.03))
        bm_sky_glow.faces.new((v0, v3, v2, v1))

    # Directional Cyan God-Ray Spot light cleanly INSIDE the hall just beneath the grates
    th_mid = 0.5 * (t0 + t1)
    y_mid  = 0.5 * (y0 + y1)
    l_pos = vault_point(th_mid, y_mid, -0.35)
    target_pt = Vector((0.0, y_mid + 2.2, 1.4))
    if "Crown" in sname:
        target_pt = Vector((0.0, y_mid + 4.2, 1.8))

    ldata = bpy.data.lights.new(f"Lgt_Sky_{sname}", type='SPOT')
    ldata.color = (0.44, 0.88, 1.0)
    ldata.energy = 12500.0 if "Crown" in sname else 7800.0
    ldata.spot_size = math.radians(78 if "Crown" in sname else 68)
    ldata.spot_blend = 0.65
    ldata.shadow_soft_size = 0.65
    lobj = bpy.data.objects.new(f"Lgt_Sky_{sname}", ldata)
    lobj.location = l_pos
    direction = (target_pt - l_pos).normalized()
    lobj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    lobj.visible_camera = False
    col_lgt.objects.link(lobj)

finish_bm(bm_sky_frames, "H14_SkylightCoffers", m_pier_stone, col_arch, smooth=False, uv_scale=0.45)
finish_bm(bm_sky_bars,   "H14_SkylightGrateBars", m_rusted_iron, col_arch, smooth=False, uv_scale=0.8)
finish_bm(bm_sky_glow,   "H14_SkylightGlowPlanes", m_sky_emissive, col_lgt, smooth=False, auto_uv=False)


# ==============================================================================
# 2. TRANSVERSE VAULT RIB ARCHES + SIDE WALL CORNICES + STEPPED CARVED PIERS
# ==============================================================================
bm_ribs  = bmesh.new()
bm_piers = bmesh.new()
bm_pier_relief = bmesh.new()

# Longitudinal spring cornice ledges along both walls (Z = 5.05 .. 5.42)
for sx in (-1, 1):
    x_c = sx * (HALL_HALF_W - 0.14)
    add_bevel_box(bm_ribs, (x_c, 0.5 * (Y_START + Y_BACK), 5.18), (0.42, Y_BACK - Y_START, 0.30), bevel=0.04)
    add_bevel_box(bm_ribs, (sx * (HALL_HALF_W - 0.24), 0.5 * (Y_START + Y_BACK), 5.38), (0.56, Y_BACK - Y_START, 0.16), bevel=0.03)

# Transverse barrel vault ribs + stepped carved stone piers at PIER_YS
for py in PIER_YS:
    # Stepped arch rib across barrel vault
    n_seg = 36
    for i in range(n_seg):
        ta = math.pi * i / n_seg
        tb = math.pi * (i + 1) / n_seg
        # Outer wider band + inner deeper rib band
        for rib_w, rib_d in ((0.72, 0.22), (0.44, 0.38)):
            p00 = vault_point(ta, py - rib_w * 0.5, 0.05)
            p01 = vault_point(ta, py + rib_w * 0.5, 0.05)
            p10 = vault_point(tb, py - rib_w * 0.5, 0.05)
            p11 = vault_point(tb, py + rib_w * 0.5, 0.05)
            q00 = vault_point(ta, py - rib_w * 0.5, -rib_d)
            q01 = vault_point(ta, py + rib_w * 0.5, -rib_d)
            q10 = vault_point(tb, py - rib_w * 0.5, -rib_d)
            q11 = vault_point(tb, py + rib_w * 0.5, -rib_d)
            verts = [bm_ribs.verts.new(p) for p in (p00, p01, p11, p10, q00, q01, q11, q10)]
            # Bottom/inner face + front/back faces
            bm_ribs.faces.new((verts[4], verts[7], verts[6], verts[5]))
            bm_ribs.faces.new((verts[0], verts[3], verts[7], verts[4]))
            bm_ribs.faces.new((verts[1], verts[5], verts[6], verts[2]))

    # Left & Right Stepped Carved Stone Piers under each rib
    for sx in (-1, 1):
        px = sx * (HALL_HALF_W - 0.36)
        # Base plinth
        add_bevel_box(bm_piers, (sx * (HALL_HALF_W - 0.42), py, 0.22), (1.08, 1.56, 0.44), bevel=0.04)
        # Lower pedestal body (Z = 0.44 .. 2.38)
        add_bevel_box(bm_piers, (sx * (HALL_HALF_W - 0.38), py, 1.41), (0.94, 1.38, 1.94), bevel=0.035)
        # Carved Qin relief inset panel facing inward into hall!
        rx_in = sx * (HALL_HALF_W - 0.86)
        add_bevel_box(bm_pier_relief, (rx_in, py, 1.41), (0.09, 1.04, 1.56), bevel=0.02)
        # Front/back relief panels on pier pedestal
        add_bevel_box(bm_pier_relief, (sx * (HALL_HALF_W - 0.42), py - 0.70, 1.41), (0.68, 0.08, 1.56), bevel=0.02)
        add_bevel_box(bm_pier_relief, (sx * (HALL_HALF_W - 0.42), py + 0.70, 1.41), (0.68, 0.08, 1.56), bevel=0.02)

        # Mid-pier stepped cornice molding (Z = 2.38 .. 2.74)
        add_bevel_box(bm_piers, (sx * (HALL_HALF_W - 0.44), py, 2.48), (1.10, 1.58, 0.20), bevel=0.03)
        add_bevel_box(bm_piers, (sx * (HALL_HALF_W - 0.40), py, 2.66), (0.98, 1.44, 0.16), bevel=0.025)

        # Upper pilaster shaft (Z = 2.74 .. 5.28)
        add_bevel_box(bm_piers, (px, py, 4.01), (0.80, 1.16, 2.54), bevel=0.03)
        # Capital corbel beneath vault rib
        add_bevel_box(bm_piers, (sx * (HALL_HALF_W - 0.42), py, 5.26), (0.98, 1.38, 0.28), bevel=0.035)

finish_bm(bm_ribs,        "H14_VaultRibs_Cornices", m_pier_stone, col_arch, smooth=False, uv_scale=0.40)
finish_bm(bm_piers,       "H14_SteppedStonePiers",  m_pier_stone, col_arch, smooth=False, uv_scale=0.42)
finish_bm(bm_pier_relief, "H14_PierQinReliefs",     m_relief_stone, col_arch, smooth=False, uv_scale=0.58)


# ==============================================================================
# 3. LEFT & RIGHT WALLS WITH 3 ARCHED BARRED IRON-GATE PRISON CELLS PER SIDE
# ==============================================================================
bm_side_walls = bmesh.new()
bm_arch_trim  = bmesh.new()
bm_cell_dark  = bmesh.new()
bm_iron_gates = bmesh.new()

ARCH_SPRING_Z = 3.05
WALL_THICK    = 1.15
CELL_DEPTH    = 3.40

for sx in (-1, 1):
    x_in  = sx * HALL_HALF_W
    x_out = sx * (HALL_HALF_W + WALL_THICK)

    # Solid wall segments before first cell, between cells, and after last cell
    solid_spans = [
        (Y_START, CELL_BAYS[0][0]),
        (CELL_BAYS[0][1], CELL_BAYS[1][0]),
        (CELL_BAYS[1][1], CELL_BAYS[2][0]),
        (CELL_BAYS[2][1], Y_BACK),
    ]
    for ya, yb in solid_spans:
        add_bevel_box(bm_side_walls, (sx * (HALL_HALF_W + WALL_THICK * 0.5), 0.5 * (ya + yb), 2.8),
                      (WALL_THICK, yb - ya, 5.75), bevel=0.025)

    # Arched prison cell openings + spandrels + dark recessed cell rooms + forged iron barred gates
    for ci, (y0, y1, arch_r) in enumerate(CELL_BAYS):
        yc = 0.5 * (y0 + y1)
        half_span = 0.5 * (y1 - y0)  # ~2.2m
        # Side jamb strips inside bay if half_span > arch_r
        if half_span > arch_r + 0.02:
            jw = half_span - arch_r
            add_bevel_box(bm_side_walls, (sx * (HALL_HALF_W + WALL_THICK * 0.5), y0 + jw * 0.5, 2.8),
                          (WALL_THICK, jw, 5.75), bevel=0.02)
            add_bevel_box(bm_side_walls, (sx * (HALL_HALF_W + WALL_THICK * 0.5), y1 - jw * 0.5, 2.8),
                          (WALL_THICK, jw, 5.75), bevel=0.02)

        # Curved spandrel wall above semicircular arch (Z = ARCH_SPRING_Z .. 5.65)
        n_arc = 18
        for k in range(n_arc):
            a0 = math.pi * k / n_arc
            a1 = math.pi * (k + 1) / n_arc
            ya0 = yc + arch_r * math.cos(a0); za0 = ARCH_SPRING_Z + arch_r * math.sin(a0)
            ya1 = yc + arch_r * math.cos(a1); za1 = ARCH_SPRING_Z + arch_r * math.sin(a1)
            z_top = 5.68
            # Inner face, outer face, soffit (underside of arch!)
            v_i0 = bm_side_walls.verts.new((x_in, ya0, za0))
            v_i1 = bm_side_walls.verts.new((x_in, ya1, za1))
            v_t1 = bm_side_walls.verts.new((x_in, ya1, z_top))
            v_t0 = bm_side_walls.verts.new((x_in, ya0, z_top))

            v_o0 = bm_side_walls.verts.new((x_out, ya0, za0))
            v_o1 = bm_side_walls.verts.new((x_out, ya1, za1))
            v_ot1 = bm_side_walls.verts.new((x_out, ya1, z_top))
            v_ot0 = bm_side_walls.verts.new((x_out, ya0, z_top))

            if sx > 0:
                bm_side_walls.faces.new((v_i0, v_i1, v_t1, v_t0))
                bm_side_walls.faces.new((v_o0, v_ot0, v_ot1, v_o1))
                bm_side_walls.faces.new((v_i0, v_o0, v_o1, v_i1))
            else:
                bm_side_walls.faces.new((v_i0, v_t0, v_t1, v_i1))
                bm_side_walls.faces.new((v_o0, v_o1, v_ot1, v_ot0))
                bm_side_walls.faces.new((v_i0, v_i1, v_o1, v_o0))

            # Molded stone archivolt ring protruding inward around arch!
            r_out = arch_r + 0.34
            xa_in = sx * (HALL_HALF_W - 0.16)
            xa_bk = sx * (HALL_HALF_W + 0.10)
            p_in0  = Vector((xa_in, yc + arch_r * math.cos(a0), ARCH_SPRING_Z + arch_r * math.sin(a0)))
            p_in1  = Vector((xa_in, yc + arch_r * math.cos(a1), ARCH_SPRING_Z + arch_r * math.sin(a1)))
            p_out0 = Vector((xa_in, yc + r_out * math.cos(a0),  ARCH_SPRING_Z + r_out * math.sin(a0)))
            p_out1 = Vector((xa_in, yc + r_out * math.cos(a1),  ARCH_SPRING_Z + r_out * math.sin(a1)))
            q_in0  = Vector((xa_bk, p_in0.y, p_in0.z))
            q_in1  = Vector((xa_bk, p_in1.y, p_in1.z))
            q_out0 = Vector((xa_bk, p_out0.y, p_out0.z))
            q_out1 = Vector((xa_bk, p_out1.y, p_out1.z))
            av = [bm_arch_trim.verts.new(p) for p in (p_in0, p_in1, p_out1, p_out0, q_in0, q_in1, q_out1, q_out0)]
            bm_arch_trim.faces.new((av[0], av[1], av[2], av[3]))
            bm_arch_trim.faces.new((av[0], av[4], av[5], av[1]))
            bm_arch_trim.faces.new((av[3], av[2], av[6], av[7]))

        # Dark recessed interior cell enclosure behind gate
        cx_mid = sx * (HALL_HALF_W + WALL_THICK + CELL_DEPTH * 0.5)
        add_bevel_box(bm_cell_dark, (sx * (HALL_HALF_W + WALL_THICK + CELL_DEPTH), yc, 2.7), (0.35, 4.8, 5.8), bevel=0.0)
        add_bevel_box(bm_cell_dark, (cx_mid, yc - 2.35, 2.7), (CELL_DEPTH + 0.4, 0.30, 5.8), bevel=0.0)
        add_bevel_box(bm_cell_dark, (cx_mid, yc + 2.35, 2.7), (CELL_DEPTH + 0.4, 0.30, 5.8), bevel=0.0)
        add_bevel_box(bm_cell_dark, (cx_mid, yc, 5.55), (CELL_DEPTH + 0.4, 4.9, 0.30), bevel=0.0)
        add_bevel_box(bm_cell_dark, (cx_mid, yc, -0.10), (CELL_DEPTH + 0.4, 4.9, 0.25), bevel=0.0)

        # ---- HEAVY RUSTED FORGED-IRON BARRED PRISON GATE ----
        gx = sx * (HALL_HALF_W + 0.18)
        # Thick outer iron frame posts
        add_bevel_box(bm_iron_gates, (gx, yc - arch_r + 0.06, ARCH_SPRING_Z * 0.5), (0.11, 0.11, ARCH_SPRING_Z), bevel=0.012)
        add_bevel_box(bm_iron_gates, (gx, yc + arch_r - 0.06, ARCH_SPRING_Z * 0.5), (0.11, 0.11, ARCH_SPRING_Z), bevel=0.012)
        # Double central vertical frame stiles (split double door!)
        add_bevel_box(bm_iron_gates, (gx, yc - 0.055, ARCH_SPRING_Z * 0.5), (0.11, 0.075, ARCH_SPRING_Z), bevel=0.01)
        add_bevel_box(bm_iron_gates, (gx, yc + 0.055, ARCH_SPRING_Z * 0.5), (0.11, 0.075, ARCH_SPRING_Z), bevel=0.01)

        # Curved top iron arch rail
        for k in range(16):
            a0 = math.pi * k / 16
            a1 = math.pi * (k + 1) / 16
            p0 = Vector((gx, yc + (arch_r - 0.04) * math.cos(a0), ARCH_SPRING_Z + (arch_r - 0.04) * math.sin(a0)))
            p1 = Vector((gx, yc + (arch_r - 0.04) * math.cos(a1), ARCH_SPRING_Z + (arch_r - 0.04) * math.sin(a1)))
            add_cylinder_between(bm_iron_gates, p0, p1, 0.048, 0.048, 8)

        # 10 Vertical forged iron bars extending all the way into the semicircular arch lunette!
        n_bars = 10
        for bi in range(1, n_bars):
            dy = -arch_r + 2.0 * arch_r * bi / n_bars
            if abs(dy) < 0.08:
                continue
            by = yc + dy
            z_arc = ARCH_SPRING_Z + math.sqrt(max(0.01, (arch_r - 0.05) ** 2 - dy ** 2))
            add_cylinder_between(bm_iron_gates, (gx, by, 0.04), (gx, by, z_arc), 0.032, 0.032, 8)

        # 5 Heavy horizontal iron crossbars + transom bar at arch spring
        for hz, hh in ((0.14, 0.11), (0.92, 0.085), (1.72, 0.095), (2.48, 0.085), (ARCH_SPRING_Z, 0.13)):
            add_bevel_box(bm_iron_gates, (gx, yc, hz), (0.095, arch_r * 2.0 - 0.06, hh), bevel=0.01)
        # Additional horizontal lunette bar inside arch
        lun_z = ARCH_SPRING_Z + arch_r * 0.52
        lun_w = 2.0 * math.sqrt(max(0.01, (arch_r - 0.05) ** 2 - (arch_r * 0.52) ** 2))
        add_bevel_box(bm_iron_gates, (gx, yc, lun_z), (0.08, lun_w, 0.07), bevel=0.01)

        # Riveted heavy iron lockplate & dangling iron pull ring at mid-height!
        lock_y = yc + 0.34
        lock_z = 1.48
        add_bevel_box(bm_iron_gates, (gx - sx * 0.04, lock_y, lock_z), (0.09, 0.42, 0.44), bevel=0.014)
        # Pull ring hanging from lockplate
        add_hollow_chain_link(bm_iron_gates, (gx - sx * 0.10, lock_y, lock_z - 0.08),
                              major_r=0.105, minor_r=0.095, wire_r=0.020, rot_z=math.pi * 0.5)

finish_bm(bm_side_walls, "H14_SideCellWalls",  m_wall_stone,  col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_arch_trim,  "H14_CellArchivolts", m_pier_stone,  col_arch, smooth=False, uv_scale=0.45)
finish_bm(bm_cell_dark,  "H14_DarkCellRooms",  m_dark_cell,   col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_iron_gates, "H14_PrisonIronGates", m_rusted_iron, col_arch, smooth=True,  uv_scale=0.85)


# ==============================================================================
# 4. BACK WALL + RECESSED HEMISPHERICAL DOMED STONE APSE (EXACT REFERENCE MATCH!)
# ==============================================================================
APSE_R        = 2.85   # Apse opening width = 5.7m
APSE_SPRING_Z = 3.85   # Dome springs at Z = 3.85m, crown at Z = 6.70m

bm_back = bmesh.new()
bm_apse = bmesh.new()
bm_apse_trim = bmesh.new()

# Left & right flanks of back wall (X = -7.0 .. -APSE_R and +APSE_R .. +7.0, Z = 0 .. 10.6)
flank_w = (HALL_HALF_W + 0.4) - APSE_R
for sx in (-1, 1):
    add_bevel_box(bm_back, (sx * (APSE_R + flank_w * 0.5), Y_BACK + 0.55, 5.2), (flank_w, 1.1, 10.6), bevel=0.025)

# Spandrel wall directly above the semicircular apse arch (X = -APSE_R .. +APSE_R, Z = arch .. 10.5)
n_ap = 24
for k in range(n_ap):
    a0 = math.pi * k / n_ap
    a1 = math.pi * (k + 1) / n_ap
    x0 = APSE_R * math.cos(a0); z0 = APSE_SPRING_Z + APSE_R * math.sin(a0)
    x1 = APSE_R * math.cos(a1); z1 = APSE_SPRING_Z + APSE_R * math.sin(a1)
    z_top = 10.55
    v0 = bm_back.verts.new((x0, Y_BACK, z0))
    v1 = bm_back.verts.new((x1, Y_BACK, z1))
    v2 = bm_back.verts.new((x1, Y_BACK, z_top))
    v3 = bm_back.verts.new((x0, Y_BACK, z_top))
    bm_back.faces.new((v0, v1, v2, v3))

    # Stepped carved stone archivolt framing the apse opening (double concentric moldings!)
    for r_in_m, r_out_m, y_off in ((APSE_R - 0.05, APSE_R + 0.28, -0.18), (APSE_R + 0.24, APSE_R + 0.56, -0.30)):
        pa0 = Vector((r_in_m * math.cos(a0),  Y_BACK + y_off, APSE_SPRING_Z + r_in_m * math.sin(a0)))
        pa1 = Vector((r_in_m * math.cos(a1),  Y_BACK + y_off, APSE_SPRING_Z + r_in_m * math.sin(a1)))
        pb0 = Vector((r_out_m * math.cos(a0), Y_BACK + y_off, APSE_SPRING_Z + r_out_m * math.sin(a0)))
        pb1 = Vector((r_out_m * math.cos(a1), Y_BACK + y_off, APSE_SPRING_Z + r_out_m * math.sin(a1)))
        qa0 = Vector((pa0.x, Y_BACK + 0.12, pa0.z))
        qa1 = Vector((pa1.x, Y_BACK + 0.12, pa1.z))
        qb0 = Vector((pb0.x, Y_BACK + 0.12, pb0.z))
        qb1 = Vector((pb1.x, Y_BACK + 0.12, pb1.z))
        tv = [bm_apse_trim.verts.new(p) for p in (pa0, pa1, pb1, pb0, qa0, qa1, qb1, qb0)]
        bm_apse_trim.faces.new((tv[0], tv[1], tv[2], tv[3]))
        bm_apse_trim.faces.new((tv[0], tv[4], tv[5], tv[1]))
        bm_apse_trim.faces.new((tv[3], tv[2], tv[6], tv[7]))

# Flanking classical stepped pilasters + impost cornice on left & right of apse opening
for sx in (-1, 1):
    px = sx * (APSE_R + 0.34)
    add_bevel_box(bm_apse_trim, (px, Y_BACK - 0.16, 1.92), (0.68, 0.54, 3.84), bevel=0.03)
    add_bevel_box(bm_apse_trim, (px, Y_BACK - 0.24, 3.86), (0.88, 0.72, 0.28), bevel=0.03)
    add_bevel_box(bm_apse_trim, (px, Y_BACK - 0.24, 0.24), (0.86, 0.68, 0.48), bevel=0.03)

# Recessed Semicircular Cylindrical Drum (Z = 0 .. APSE_SPRING_Z) + Hemispherical Stone Dome (Z = APSE_SPRING_Z .. +APSE_R)
n_az = 28
n_el = 14
# Cylindrical drum
drum_rings = []
for zi in range(8):
    z = APSE_SPRING_Z * zi / 7.0
    ring = []
    for ai in range(n_az + 1):
        ang = math.pi * ai / n_az  # 0 = +X, pi/2 = +Y (deep back), pi = -X
        ring.append(bm_apse.verts.new((APSE_R * math.cos(ang), Y_BACK + APSE_R * math.sin(ang), z)))
    drum_rings.append(ring)
for zi in range(7):
    for ai in range(n_az):
        bm_apse.faces.new((drum_rings[zi][ai], drum_rings[zi][ai + 1], drum_rings[zi + 1][ai + 1], drum_rings[zi + 1][ai]))

# Hemispherical dome courses above cylinder
dome_rings = [drum_rings[-1]]
for ei in range(1, n_el + 1):
    phi = (math.pi * 0.5) * ei / n_el
    r_h = APSE_R * math.cos(phi)
    z_h = APSE_SPRING_Z + APSE_R * math.sin(phi)
    ring = []
    for ai in range(n_az + 1):
        ang = math.pi * ai / n_az
        ring.append(bm_apse.verts.new((r_h * math.cos(ang), Y_BACK + r_h * math.sin(ang), z_h)))
    dome_rings.append(ring)
for ei in range(n_el):
    for ai in range(n_az):
        bm_apse.faces.new((dome_rings[ei][ai], dome_rings[ei][ai + 1], dome_rings[ei + 1][ai + 1], dome_rings[ei + 1][ai]))

# Inner horizontal cornice ring inside apse at Z = APSE_SPRING_Z
for ai in range(n_az):
    a0 = math.pi * ai / n_az; a1 = math.pi * (ai + 1) / n_az
    p0 = Vector(((APSE_R - 0.12) * math.cos(a0), Y_BACK + (APSE_R - 0.12) * math.sin(a0), APSE_SPRING_Z))
    p1 = Vector(((APSE_R - 0.12) * math.cos(a1), Y_BACK + (APSE_R - 0.12) * math.sin(a1), APSE_SPRING_Z))
    add_cylinder_between(bm_apse_trim, p0, p1, 0.13, 0.13, 8)

# Front closure wall behind camera (Y = Y_START) so no light leaks from behind!
add_bevel_box(bm_back, (0.0, Y_START - 0.4, 5.2), (HALL_HALF_W * 2.2, 0.8, 11.2), bevel=0.0)

finish_bm(bm_back,      "H14_BackAndFrontWalls", m_wall_stone, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_apse,      "H14_DomedStoneApse",    m_apse_stone, col_arch, smooth=False, uv_scale=0.45)
finish_bm(bm_apse_trim, "H14_ApseArchivoltTrim", m_pier_stone, col_arch, smooth=False, uv_scale=0.45)


# ==============================================================================
# 5. SIGNATURE HERO 1 — GIANT CURVED VERDIGRIS-BRONZE ACOUSTIC LISTENING PIPES
# ==============================================================================
bm_pipes   = bmesh.new()
bm_flanges = bmesh.new()

def build_acoustic_pipe_with_horn(pts, base_r=0.34, horn_r=0.72, flange_indices=None, has_horn=True, segs=26):
    """Build a thick flanged acoustic bronze listening pipe terminating in a hollow flared trumpet horn."""
    n = len(pts)
    radii = [base_r] * n
    if has_horn:
        # Flare smoothly over last 4 control points into dramatic trumpet bell!
        radii[-4] = base_r * 1.06
        radii[-3] = base_r * 1.24
        radii[-2] = base_r * 1.62
        radii[-1] = horn_r

    # Outer pipe surface (open at horn end)
    outer_rings = add_swept_tube(bm_pipes, pts, radii, segs=segs, cap_start=True, cap_end=False)

    # Thick horn lip + deep dark hollow inner acoustic throat (so horn looks 3D hollow, NOT solid!)
    if has_horn:
        p_end = Vector(pts[-1])
        t_end = (p_end - Vector(pts[-2])).normalized()
        p_throat = Vector(pts[-3])
        # Rim collar ring at horn mouth
        add_cylinder_between(bm_flanges, p_end - t_end * 0.08, p_end + t_end * 0.04, horn_r * 1.04, horn_r * 1.05, segs)
        # Inner hollow cone going back into pipe throat
        inner_pts = [
            p_end + t_end * 0.03,
            p_end - t_end * 0.05,
            Vector(pts[-2]),
            p_throat,
        ]
        inner_r = [horn_r * 0.94, horn_r * 0.88, base_r * 1.38, base_r * 0.72]
        # Reverse order so normals face inward into horn cavity
        add_swept_tube(bm_pipes, list(reversed(inner_pts)), list(reversed(inner_r)), segs=segs, cap_start=True, cap_end=False)

    # Bolted bronze collar flanges along pipe
    if flange_indices:
        for fi in flange_indices:
            if 0 < fi < n - 1:
                pf = Vector(pts[fi])
                tf = (Vector(pts[fi + 1]) - Vector(pts[fi - 1])).normalized()
                rf = radii[fi] * 1.20
                add_cylinder_between(bm_flanges, pf - tf * 0.07, pf + tf * 0.07, rf, rf, segs)
                # Decorative double ridge rings
                add_cylinder_between(bm_flanges, pf - tf * 0.13, pf - tf * 0.09, rf * 0.94, rf * 0.94, segs)
                add_cylinder_between(bm_flanges, pf + tf * 0.09, pf + tf * 0.13, rf * 0.94, rf * 0.94, segs)

# --- LEFT WALL ACOUSTIC PIPES (EXACT REFERENCE SILHOUETTE!) ---
# 1. Left Hero Long Upper Listening Pipe: exits wall at Pier 1 (Y=3.8, Z=5.3), runs back along Bay 1/2
#    and sweeps UP & INWARD into a large flared listening trumpet aimed toward the center skylights!
left_hero_pts = [
    (-6.85,  4.05, 5.38),
    (-6.10,  4.05, 5.35),
    (-5.60,  4.30, 5.25),
    (-5.48,  5.50, 5.02),
    (-5.45,  7.20, 4.74),
    (-5.42,  9.00, 4.46),
    (-5.38, 10.60, 4.24),
    (-5.25, 11.45, 4.18),
    (-4.92, 11.82, 4.30),
    (-4.52, 11.98, 4.56),
    (-4.08, 12.05, 4.94),
]
build_acoustic_pipe_with_horn(left_hero_pts, base_r=0.33, horn_r=0.68, flange_indices=[2, 4, 6, 8], has_horn=True)

# 2. Left Foreground Small S-Curved Listening Nozzle below Pier 1 (very prominent in reference!)
left_fore_nozzle = [
    (-6.85, 3.65, 4.18),
    (-6.05, 3.75, 4.04),
    (-5.55, 3.92, 4.02),
    (-5.25, 4.02, 4.22),
    (-4.92, 4.15, 4.18),
    (-4.65, 4.22, 4.05),
]
build_acoustic_pipe_with_horn(left_fore_nozzle, base_r=0.18, horn_r=0.28, flange_indices=[2], has_horn=True, segs=18)

# 3. Left Lower Parallel Flanged Pipe running underneath the hero pipe toward far back
left_lower_pts = [
    (-6.85,  8.80, 3.72),
    (-5.95,  9.20, 3.68),
    (-5.65, 10.60, 3.55),
    (-5.60, 12.60, 3.38),
    (-5.58, 14.80, 3.22),
    (-5.95, 16.00, 3.15),
    (-6.85, 16.40, 3.12),
]
build_acoustic_pipe_with_horn(left_lower_pts, base_r=0.25, horn_r=0.25, flange_indices=[2, 4], has_horn=False, segs=20)

# --- RIGHT WALL ACOUSTIC PIPES (EXACT REFERENCE SILHOUETTE!) ---
# 1. Right FOREGROUND SWEEPING TRUMPET HORN (sleeker sculptural curve matching reference, clear of hanging chain!)
right_fore_hero = [
    (6.85, 4.55, 5.38),
    (6.15, 4.50, 5.34),
    (5.76, 4.42, 5.10),
    (5.58, 4.30, 4.66),
    (5.36, 4.20, 4.42),
    (4.98, 4.18, 4.42),
    (4.62, 4.18, 4.64),
    (4.30, 4.18, 4.98),
    (3.98, 4.18, 5.38),
]
build_acoustic_pipe_with_horn(right_fore_hero, base_r=0.30, horn_r=0.62, flange_indices=[2, 4, 6], has_horn=True, segs=28)

# 2. Right Foreground Lower Short Nozzle (right beneath hero sweep!)
right_fore_low = [
    (6.85, 4.55, 4.15),
    (6.15, 4.48, 3.95),
    (5.65, 4.38, 3.78),
    (5.22, 4.28, 3.65),
    (4.85, 4.22, 3.55),
]
build_acoustic_pipe_with_horn(right_fore_low, base_r=0.17, horn_r=0.30, flange_indices=[2], has_horn=True, segs=18)

# 3. Right Midground Upper Listening Pipe with Far Upward Flared Horn
right_mid_upper = [
    (6.85,  8.80, 4.62),
    (5.95,  9.10, 4.54),
    (5.55, 10.60, 4.32),
    (5.45, 12.20, 4.08),
    (5.15, 13.10, 4.02),
    (4.72, 13.40, 4.20),
    (4.25, 13.55, 4.58),
]
build_acoustic_pipe_with_horn(right_mid_upper, base_r=0.28, horn_r=0.58, flange_indices=[2, 4], has_horn=True, segs=24)

# 4. Right Midground Lower Parallel Flanged Pipe
right_mid_lower = [
    (6.85,  9.20, 3.68),
    (6.00,  9.60, 3.62),
    (5.65, 11.40, 3.44),
    (5.60, 13.60, 3.26),
    (5.75, 15.60, 3.12),
    (6.85, 16.20, 3.08),
]
build_acoustic_pipe_with_horn(right_mid_lower, base_r=0.26, horn_r=0.26, flange_indices=[2, 4], has_horn=False, segs=20)

# Wall mounting collar rosettes where pipes pierce stone walls
for wx, wy, wz, wr in (
    (-6.72, 4.05, 5.38, 0.50), (-6.72, 3.65, 4.18, 0.30), (-6.72, 8.80, 3.72, 0.38),
    ( 6.72, 4.45, 5.42, 0.52), ( 6.72, 4.55, 4.15, 0.30), ( 6.72, 8.80, 4.62, 0.44), ( 6.72, 9.20, 3.68, 0.40)
):
    sx = -1 if wx < 0 else 1
    add_cylinder_between(bm_flanges, (wx, wy, wz), (wx - sx * 0.18, wy, wz), wr, wr * 0.92, 18)

finish_bm(bm_pipes,   "H14_VerdigrisAcousticPipes", m_pipe_bronze, col_prop, smooth=True, uv_scale=0.60)
finish_bm(bm_flanges, "H14_PipeBronzeFlanges",      m_pipe_flange, col_prop, smooth=True, uv_scale=0.80)


# ==============================================================================
# 6. SIGNATURE HERO 2 — 6 HANGING HOLLOW 3D FORGED IRON CHAINS & OPEN SHACKLES
#    + WALL SHACKLES INSIDE THE WARM APSE & BACK CORNERS!
# ==============================================================================
bm_chains = bmesh.new()

def build_hanging_chain_with_shackle(x, y, z_top, z_bot, link_major=0.115, link_minor=0.056,
                                     wire_r=0.020, shackle_r=0.22, shackle_rot=0.2):
    step = link_major * 1.50
    z = z_top
    idx = 0
    while z > z_bot + 0.08:
        add_hollow_chain_link(bm_chains, (x, y, z), major_r=link_major, minor_r=link_minor,
                              wire_r=wire_r, rot_z=(math.pi * 0.5 if idx % 2 else 0.0) + shackle_rot)
        z -= step
        idx += 1
    add_open_shackle(bm_chains, (x, y, z_bot), radius=shackle_r, thickness=wire_r * 1.9,
                     width=wire_r * 2.9, rot_z=shackle_rot)

# Exact 6 hanging ceiling chains from reference image (anchored neatly into Z_crown=8.88 vault!)
HANGING_CHAINS = [
    # Fore left outer & inner (clearly framing foreground Cell 1 & Pier 1!)
    (-4.55, -0.85, 8.20, 3.25, 0.120, 0.060, 0.021, 0.24,  0.35),
    (-3.65,  0.65, 8.60, 4.05, 0.108, 0.054, 0.019, 0.22, -0.25),
    # Mid left high (slender)
    (-2.65,  8.15, 8.75, 5.25, 0.085, 0.042, 0.015, 0.16,  0.15),
    # Mid right high (slender)
    ( 2.65,  8.15, 8.75, 5.25, 0.085, 0.042, 0.015, 0.16, -0.15),
    # Fore right inner & outer
    ( 3.65,  0.65, 8.60, 4.05, 0.108, 0.054, 0.019, 0.22,  0.25),
    ( 4.55, -0.85, 8.20, 3.25, 0.120, 0.060, 0.021, 0.24, -0.35),
]
for cx, cy, zt, zb, lm, lmi, wr, sr, rot in HANGING_CHAINS:
    build_hanging_chain_with_shackle(cx, cy, zt, zb, lm, lmi, wr, sr, rot)

# Apse interior wall-mounted chains & shackles (silhouetted against warm golden apse wall!)
APSE_WALL_CHAINS = [
    (-1.92, 19.95, 2.85, 1.55, 0.14),
    (-1.42, 20.38, 2.92, 1.78, 0.12),
    ( 1.42, 20.38, 2.92, 1.78, 0.12),
    ( 1.92, 19.95, 2.85, 1.55, 0.14),
]
for ax, ay, zt, zb, sr in APSE_WALL_CHAINS:
    # Horizontal iron wall anchor bar & ring
    add_bevel_box(bm_chains, (ax, ay + 0.04, zt + 0.08), (0.14, 0.12, 0.14), bevel=0.015)
    build_hanging_chain_with_shackle(ax, ay - 0.06, zt, zb, 0.072, 0.036, 0.013, sr, 0.1)

# Back-wall corner chains flanking the apse (seen in reference!)
for sx in (-1, 1):
    add_bevel_box(bm_chains, (sx * 4.35, Y_BACK - 0.04, 3.35), (0.16, 0.14, 0.16), bevel=0.015)
    build_hanging_chain_with_shackle(sx * 4.35, Y_BACK - 0.14, 3.25, 1.65, 0.082, 0.040, 0.015, 0.16, sx * 0.2)

finish_bm(bm_chains, "H14_HangingChainsAndShackles", m_chain_iron, col_prop, smooth=True, uv_scale=1.2)


# ==============================================================================
# 7. SIGNATURE HERO 3 — CENTRAL CARVED STONE INTERROGATION DESK & JUDGE'S CHAIR
# ==============================================================================
DESK_Y = 10.65
bm_desk       = bmesh.new()
bm_desk_carve = bmesh.new()

# Heavy stepped plinth base (left & right pedestals leaving recessed dark knee well!)
add_bevel_box(bm_desk, (-1.68, DESK_Y, 0.11), (1.76, 1.62, 0.22), bevel=0.025)
add_bevel_box(bm_desk, ( 1.68, DESK_Y, 0.11), (1.76, 1.62, 0.22), bevel=0.025)
# Recessed dark back modesty slab inside knee well
add_bevel_box(bm_desk, ( 0.00, DESK_Y + 0.56, 0.62), (1.78, 0.36, 1.08), bevel=0.02)

# Left & Right massive carved rectangular stone desk pedestals (Z = 0.22 .. 1.12)
for sx in (-1, 1):
    px = sx * 1.68
    add_bevel_box(bm_desk, (px, DESK_Y, 0.67), (1.58, 1.44, 0.90), bevel=0.03)
    # Recessed Qin dragon-scroll carved relief panel on front face!
    add_bevel_box(bm_desk_carve, (px, DESK_Y - 0.72, 0.67), (1.28, 0.08, 0.68), bevel=0.018)
    # Side carved relief panels
    add_bevel_box(bm_desk_carve, (px + sx * 0.79, DESK_Y, 0.67), (0.08, 1.12, 0.68), bevel=0.018)
    # Framed molding border around front relief
    add_bevel_box(bm_desk, (px, DESK_Y - 0.74, 1.04), (1.48, 0.08, 0.09), bevel=0.015)
    add_bevel_box(bm_desk, (px, DESK_Y - 0.74, 0.30), (1.48, 0.08, 0.09), bevel=0.015)

# Heavy overhanging stepped stone tabletop slab (width 5.36m, depth 1.82m, top Z = 1.32m)
add_bevel_box(bm_desk, (0.0, DESK_Y, 1.14), (5.08, 1.64, 0.10), bevel=0.02)
add_bevel_box(bm_desk, (0.0, DESK_Y, 1.25), (5.36, 1.82, 0.15), bevel=0.03)

# --- CARVED HIGH-BACK STONE JUDGE'S CHAIR BEHIND DESK (Y = 12.85) ---
CHAIR_Y = 12.95
# Seat base & stepped pedestal
add_bevel_box(bm_desk, (0.0, CHAIR_Y, 0.38), (1.36, 1.12, 0.76), bevel=0.03)
add_bevel_box(bm_desk, (0.0, CHAIR_Y - 0.05, 0.79), (1.46, 1.18, 0.12), bevel=0.025)
# Tall carved arched stone backrest (clearly visible above tabletop!)
add_bevel_box(bm_desk, (0.0, CHAIR_Y + 0.44, 1.56), (1.32, 0.24, 1.48), bevel=0.035)
add_bevel_box(bm_desk_carve, (0.0, CHAIR_Y + 0.31, 1.62), (0.98, 0.08, 1.12), bevel=0.018)
# Stepped crown pediment & twin finial posts on chair back
add_bevel_box(bm_desk, (0.0, CHAIR_Y + 0.44, 2.34), (1.16, 0.28, 0.16), bevel=0.03)
for sx in (-1, 1):
    add_bevel_box(bm_desk, (sx * 0.68, CHAIR_Y + 0.44, 2.28), (0.20, 0.26, 0.32), bevel=0.025)
    # Stone armrests
    add_bevel_box(bm_desk, (sx * 0.64, CHAIR_Y, 1.18), (0.20, 1.04, 0.56), bevel=0.025)

finish_bm(bm_desk,       "H14_InterrogationDeskAndChair", m_pier_stone,  col_prop, smooth=False, uv_scale=0.52)
finish_bm(bm_desk_carve, "H14_DeskAndChairQinReliefs",    m_desk_stone,  col_prop, smooth=False, uv_scale=0.65)


# ==============================================================================
# 8. DESK PROPS: TWIN BRONZE OIL LAMPS, STACKED SCROLLS, EMBERS + FLOOR SCROLLS
# ==============================================================================
bm_lamps   = bmesh.new()
bm_scrolls = bmesh.new()
bm_embers  = bmesh.new()
bm_flames_core  = bmesh.new()
bm_flames_outer = bmesh.new()

def add_sculpted_flame(x, y, z, scale=1.0, seed=0):
    rng = random.Random(seed)
    # Inner hot bright yellow-white tongues
    for k in range(4):
        ox = rng.uniform(-0.07, 0.07) * scale
        oy = rng.uniform(-0.07, 0.07) * scale
        h  = rng.uniform(0.24, 0.42) * scale
        r0 = rng.uniform(0.055, 0.085) * scale
        add_cylinder_between(bm_flames_core, (x + ox, y + oy, z),
                             (x + ox * 0.4 + rng.uniform(-0.04, 0.04) * scale, y + oy * 0.4, z + h),
                             r0, r0 * 0.08, 8)
    # Outer vibrant orange licks
    for k in range(6):
        ang = 2.0 * math.pi * k / 6.0 + rng.uniform(-0.2, 0.2)
        ox = math.cos(ang) * 0.11 * scale
        oy = math.sin(ang) * 0.11 * scale
        h  = rng.uniform(0.32, 0.54) * scale
        r0 = rng.uniform(0.05, 0.075) * scale
        add_cylinder_between(bm_flames_outer, (x + ox, y + oy, z - 0.02 * scale),
                             (x + ox * 0.55 + rng.uniform(-0.06, 0.06) * scale, y + oy * 0.55, z + h),
                             r0, 0.008 * scale, 7)

# Twin antique bronze chalice oil lamps on left & right corners of interrogation desk
for sx in (-1, 1):
    lx = sx * 2.15
    ly = DESK_Y - 0.15
    lz = 1.325
    # Footed bronze chalice pedestal + flared oil dish
    add_cylinder_between(bm_lamps, (lx, ly, lz),        (lx, ly, lz + 0.04), 0.14, 0.10, 16)
    add_cylinder_between(bm_lamps, (lx, ly, lz + 0.04), (lx, ly, lz + 0.24), 0.045, 0.038, 14)
    add_cylinder_between(bm_lamps, (lx, ly, lz + 0.24), (lx, ly, lz + 0.34), 0.09, 0.20, 18)
    add_cylinder_between(bm_lamps, (lx, ly, lz + 0.34), (lx, ly, lz + 0.37), 0.21, 0.21, 18)
    # Oil lamp flame
    add_sculpted_flame(lx, ly, lz + 0.35, scale=0.62, seed=10 + sx)
    # Warm desk oil-lamp point light
    ld = bpy.data.lights.new(f"Lgt_DeskLamp_{'L' if sx < 0 else 'R'}", type='POINT')
    ld.color = (1.0, 0.56, 0.16)
    ld.energy = 85.0
    ld.shadow_soft_size = 0.16
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (lx, ly, lz + 0.56)
    col_lgt.objects.link(lo)

# Small glowing ember/sealing-wax brazier mound on left side of desk (seen in reference!)
rng_e = random.Random(42)
for k in range(18):
    ex = -1.52 + rng_e.uniform(-0.20, 0.20)
    ey = DESK_Y - 0.32 + rng_e.uniform(-0.14, 0.14)
    ez = 1.35 + rng_e.uniform(0.0, 0.12)
    r  = rng_e.uniform(0.032, 0.065)
    ret = bmesh.ops.create_icosphere(bm_embers, subdivisions=1, radius=r)
    bmesh.ops.translate(bm_embers, vec=(ex, ey, ez), verts=ret["verts"])

# Rolled bamboo/parchment interrogation scrolls helper
def add_rolled_scroll(p0, p1, radius=0.055):
    add_cylinder_between(bm_scrolls, p0, p1, radius, radius * 0.98, 12)
    # Dark ribbon/tie band in center
    mid = (Vector(p0) + Vector(p1)) * 0.5
    dv = (Vector(p1) - Vector(p0)).normalized()
    add_cylinder_between(bm_lamps, mid - dv * 0.025, mid + dv * 0.025, radius * 1.06, radius * 1.06, 12)

# Stacked scrolls on desk left (near embers) & desk right (prominent stack!)
DESK_SCROLLS = [
    # Left stack
    ((-1.32, DESK_Y - 0.18, 1.38), (-0.78, DESK_Y - 0.22, 1.38), 0.056),
    ((-1.28, DESK_Y - 0.04, 1.38), (-0.74, DESK_Y - 0.08, 1.38), 0.054),
    ((-1.24, DESK_Y - 0.11, 1.47), (-0.76, DESK_Y - 0.15, 1.47), 0.052),
    # Right stack (prominent 5-scroll pile matching reference!)
    (( 1.05, DESK_Y - 0.32, 1.38), ( 1.85, DESK_Y - 0.30, 1.38), 0.062),
    (( 1.08, DESK_Y - 0.18, 1.38), ( 1.88, DESK_Y - 0.16, 1.38), 0.060),
    (( 1.12, DESK_Y - 0.04, 1.38), ( 1.86, DESK_Y - 0.02, 1.38), 0.058),
    (( 1.10, DESK_Y - 0.24, 1.49), ( 1.84, DESK_Y - 0.22, 1.49), 0.058),
    (( 1.16, DESK_Y - 0.10, 1.49), ( 1.82, DESK_Y - 0.08, 1.49), 0.056),
    # Loose angled scroll near center-right
    (( 0.58, DESK_Y - 0.34, 1.37), ( 0.96, DESK_Y - 0.14, 1.37), 0.048),
]
for p0, p1, r in DESK_SCROLLS:
    add_rolled_scroll(p0, p1, r)

# Dropped scrolls scattered on the wet flagstones in front of desk (EXACT reference detail!)
FLOOR_SCROLLS = [
    (( 1.25, 8.75, 0.075), ( 2.08, 8.58, 0.075), 0.068),
    (( 1.42, 8.42, 0.072), ( 2.24, 8.26, 0.072), 0.066),
    (( 1.35, 8.58, 0.175), ( 2.10, 8.44, 0.175), 0.064),
    (( 2.28, 9.25, 0.068), ( 2.95, 9.02, 0.068), 0.062),
    ((-1.68, 8.85, 0.068), (-1.22, 8.38, 0.068), 0.064),
]
for p0, p1, r in FLOOR_SCROLLS:
    add_rolled_scroll(p0, p1, r)

finish_bm(bm_lamps,   "H14_DeskBronzeOilLamps", m_oil_lamp, col_prop, smooth=True, uv_scale=1.2)
finish_bm(bm_scrolls, "H14_InterrogationScrolls", m_scroll, col_prop, smooth=True, uv_scale=1.1)


# ==============================================================================
# 9. FLANKING FLOOR TRIPOD FIRE BRAZIERS + APSE PEDESTAL BRAZIERS + RISING SMOKE
# ==============================================================================
bm_braziers = bmesh.new()

def build_tripod_brazier(x, y, z_bowl=0.88, bowl_r=0.42, fire_scale=1.15, light_energy=540.0, add_smoke=True, seed=100):
    # 3 slender forged iron legs splaying outward + ring brace
    for k in range(3):
        ang = math.radians(30 + 120 * k)
        ca, sa = math.cos(ang), math.sin(ang)
        p_foot = (x + ca * bowl_r * 0.92, y + sa * bowl_r * 0.92, 0.0)
        p_top  = (x + ca * bowl_r * 0.56, y + sa * bowl_r * 0.56, z_bowl - 0.04)
        add_cylinder_between(bm_braziers, p_foot, p_top, 0.028, 0.032, 8)
    # Mid ring brace connecting legs
    for k in range(12):
        a0 = 2 * math.pi * k / 12; a1 = 2 * math.pi * (k + 1) / 12
        rb = bowl_r * 0.72
        add_cylinder_between(bm_braziers, (x + rb * math.cos(a0), y + rb * math.sin(a0), z_bowl * 0.44),
                             (x + rb * math.cos(a1), y + rb * math.sin(a1), z_bowl * 0.44), 0.018, 0.018, 6)
    # Flared riveted iron fire bowl
    add_cylinder_between(bm_braziers, (x, y, z_bowl - 0.14), (x, y, z_bowl), bowl_r * 0.48, bowl_r * 0.96, 18)
    add_cylinder_between(bm_braziers, (x, y, z_bowl),        (x, y, z_bowl + 0.07), bowl_r * 1.02, bowl_r * 1.06, 18)

    # Glowing hot charcoal embers inside bowl
    rng = random.Random(seed)
    for k in range(16):
        ang = rng.uniform(0, 2 * math.pi)
        rr  = rng.uniform(0.0, bowl_r * 0.78)
        ez  = z_bowl + 0.02 + rng.uniform(0.0, 0.08)
        ret = bmesh.ops.create_icosphere(bm_embers, subdivisions=1, radius=rng.uniform(0.045, 0.085))
        bmesh.ops.translate(bm_embers, vec=(x + rr * math.cos(ang), y + rr * math.sin(ang), ez), verts=ret["verts"])

    # Sculpted glowing flames
    add_sculpted_flame(x, y, z_bowl + 0.06, scale=fire_scale, seed=seed)

    # Primary fire light
    ld = bpy.data.lights.new(f"Lgt_Brazier_{seed}", type='POINT')
    ld.color = (1.0, 0.42, 0.09)
    ld.energy = light_energy
    ld.shadow_soft_size = 0.28
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (x, y, z_bowl + 0.52)
    col_lgt.objects.link(lo)

    # Rising wispy volumetric smoke plume above the flanking braziers (matches reference!)
    if add_smoke:
        bm_sm = bmesh.new()
        bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
        sm_mesh = bpy.data.meshes.new(f"H14_SmokePlume_{seed}")
        bm_sm.to_mesh(sm_mesh); bm_sm.free()
        sm_obj = bpy.data.objects.new(sm_mesh.name, sm_mesh)
        sm_obj.location = (x, y, z_bowl + 1.55)
        sm_obj.scale = (0.58, 0.58, 1.45)
        sm_obj.data.materials.append(m_smoke)
        col_prop.objects.link(sm_obj)

# Left & Right Floor Tripod Fire Braziers (EXACT placement matching long puddle reflections!)
build_tripod_brazier(-4.10, 12.60, z_bowl=0.86, bowl_r=0.40, fire_scale=1.22, light_energy=680.0, add_smoke=True, seed=201)
build_tripod_brazier( 4.10, 12.60, z_bowl=0.86, bowl_r=0.40, fire_scale=1.22, light_energy=680.0, add_smoke=True, seed=202)

# Twin Apse Interior Pedestal Fire Braziers flanking the stone chair & bathing the domed apse in warm amber glow!
for sx, sd in ((-1, 203), (1, 204)):
    bx = sx * 1.18
    by = 17.65
    # Heavy stone/iron pedestal column
    add_cylinder_between(bm_braziers, (bx, by, 0.0), (bx, by, 1.42), 0.26, 0.20, 12)
    add_cylinder_between(bm_braziers, (bx, by, 1.42), (bx, by, 1.62), 0.22, 0.42, 16)
    add_sculpted_flame(bx, by, 1.60, scale=0.82, seed=sd)
    ld = bpy.data.lights.new(f"Lgt_ApseFire_{sd}", type='POINT')
    ld.color = (1.0, 0.48, 0.11)
    ld.energy = 620.0
    ld.shadow_soft_size = 0.35
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (bx, by + 0.45, 2.25)
    col_lgt.objects.link(lo)

# Extra warm apse dome uplight (soft bounce from the twin apse braziers onto the curved dome masonry)
ld_ap = bpy.data.lights.new("Lgt_ApseDomeWarmBounce", type='AREA')
ld_ap.color = (1.0, 0.52, 0.14)
ld_ap.energy = 380.0
ld_ap.size = 2.6
lo_ap = bpy.data.objects.new(ld_ap.name, ld_ap)
lo_ap.location = (0.0, 19.2, 1.6)
lo_ap.rotation_euler = (math.radians(155), 0.0, 0.0)
col_lgt.objects.link(lo_ap)

# Matte wooden/terracotta prison buckets & barrels tucked near right far brazier (seen in reference!)
bm_barrels = bmesh.new()
for bx, by, br, bh in ((3.25, 14.55, 0.30, 0.72), (3.65, 15.10, 0.26, 0.62), (-3.55, 15.30, 0.28, 0.68)):
    add_cylinder_between(bm_barrels, (bx, by, 0.0), (bx, by, bh * 0.5), br * 0.88, br, 16)
    add_cylinder_between(bm_barrels, (bx, by, bh * 0.5), (bx, by, bh), br, br * 0.88, 16)
    add_cylinder_between(bm_braziers, (bx, by, bh * 0.22), (bx, by, bh * 0.27), br * 0.99, br * 0.99, 16)
    add_cylinder_between(bm_braziers, (bx, by, bh * 0.74), (bx, by, bh * 0.79), br * 0.99, br * 0.99, 16)

finish_bm(bm_braziers,     "H14_FireBraziers",  m_rusted_iron, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_barrels,      "H14_PrisonBarrels", m_barrel_clay, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_embers,       "H14_HotEmbers",     m_ember,       col_prop, smooth=False, auto_uv=False)
finish_bm(bm_flames_core,  "H14_FlamesCore",    m_fire_core,   col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_flames_outer, "H14_FlamesOuter",   m_fire_outer,  col_lgt,  smooth=True,  auto_uv=False)


# ==============================================================================
# 10. WET 3D BEVELED MOSSY FLAGSTONE FLOOR + SCATTERED DARK STONE RUBBLE
# ==============================================================================
# Dark sub-bed underneath beveled stones (very dark — NO bright neon grid lines!)
bm_sub = bmesh.new()
add_bevel_box(bm_sub, (0.0, 7.5, -0.065), (16.5, 30.0, 0.12), bevel=0.0)
finish_bm(bm_sub, "H14_DarkSubFloor", m_sub_bed, col_arch, smooth=False, auto_uv=False)

# True 3D beveled uneven stone flagstones across the entire hall & apse
bm_fl = bmesh.new()
rng_f = random.Random(202614)
y_cur = Y_START - 0.5
row_idx = 0
while y_cur < Y_BACK + APSE_R + 0.5:
    row_h = rng_f.uniform(0.72, 1.06)
    x_cur = -HALL_HALF_W - 0.6 + (0.42 if row_idx % 2 else 0.0)
    while x_cur < HALL_HALF_W + 0.6:
        slab_w = rng_f.uniform(0.82, 1.32)
        gap = rng_f.uniform(0.014, 0.028)
        cx = x_cur + slab_w * 0.5
        cy = y_cur + row_h * 0.5
        dz = rng_f.uniform(-0.009, 0.011)
        verts = add_bevel_box(bm_fl, (cx, cy, -0.025 + dz), (slab_w - gap, row_h - gap, 0.075), bevel=0.014)
        # Subtle micro-tilt on each flagstone for rich wet specular breakup
        rx = rng_f.uniform(-0.008, 0.008)
        ry = rng_f.uniform(-0.008, 0.008)
        bmesh.ops.rotate(bm_fl, cent=(cx, cy, 0.0), matrix=Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(ry, 3, 'Y'), verts=verts)
        x_cur += slab_w
    y_cur += row_h
    row_idx += 1

finish_bm(bm_fl, "H14_WetMossy3DFlagstones", m_floor_wet, col_arch, smooth=False, uv_scale=0.38)

# Scattered irregular jagged broken stone shards along cell edges & foreground corners (NOT rectangular bricks!)
bm_rub = bmesh.new()
rng_r = random.Random(14088)
rubble_zones = [
    # Foreground left & right edge rubble clusters
    (-6.3, -2.2, -3.4,  2.8, 52),
    ( 2.2,  6.3, -3.4,  2.8, 52),
    # Midground left & right cell-edge rubble
    (-6.3, -3.4,  2.8, 11.8, 36),
    ( 3.4,  6.3,  2.8, 11.8, 36),
    # Near desk & far corners light rubble
    (-5.5, -2.8, 12.2, 16.5, 16),
    ( 2.8,  5.5, 12.2, 16.5, 16),
]
for x0, x1, y0, y1, count in rubble_zones:
    for _ in range(count):
        rx = rng_r.uniform(x0, x1)
        ry = rng_r.uniform(y0, y1)
        rad = rng_r.uniform(0.08, 0.26)
        ret = bmesh.ops.create_icosphere(bm_rub, subdivisions=1, radius=rad)
        verts = ret["verts"]
        # Flatten & fracture irregularly like shattered quarry slate slabs!
        sx = rng_r.uniform(0.7, 1.8)
        sy = rng_r.uniform(0.6, 1.5)
        sz = rng_r.uniform(0.22, 0.58)
        for v in verts:
            v.co.x *= sx * rng_r.uniform(0.75, 1.25)
            v.co.y *= sy * rng_r.uniform(0.75, 1.25)
            v.co.z *= sz * rng_r.uniform(0.75, 1.25)
        rm = (Matrix.Rotation(rng_r.uniform(0, 6.28), 3, 'Z')
              @ Matrix.Rotation(rng_r.uniform(-0.32, 0.32), 3, 'X')
              @ Matrix.Rotation(rng_r.uniform(-0.32, 0.32), 3, 'Y'))
        bmesh.ops.rotate(bm_rub, cent=(0, 0, 0), matrix=rm, verts=verts)
        bmesh.ops.translate(bm_rub, vec=(rx, ry, rad * sz * 0.55), verts=verts)

finish_bm(bm_rub, "H14_ScatteredDarkRubble", m_rubble, col_prop, smooth=False, uv_scale=0.85)


# ==============================================================================
# 11. ATMOSPHERIC SUBTERRANEAN VOLUMETRIC MIST + BALANCED FILL LIGHTING
# ==============================================================================
world = bpy.data.worlds.new("H14_PrisonWorld")
scene.world = world
world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_out = wnt.nodes.new("ShaderNodeOutputWorld")
w_bg  = wnt.nodes.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.010, 0.022, 0.030, 1.0)
w_bg.inputs["Strength"].default_value = 0.22
wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Localized wispy volumetric mist under upper skylights (dramatic cyan god-rays + razor crisp back wall!)
bm_vol = bmesh.new()
add_bevel_box(bm_vol, (0.0, 8.0, 5.8), (13.4, 15.8, 6.2), bevel=0.0)
vol_mesh = bpy.data.meshes.new("H14_VolumetricMistDomain")
bm_vol.to_mesh(vol_mesh); bm_vol.free()
vol_obj = bpy.data.objects.new("H14_VolumetricMistDomain", vol_mesh)

m_mist = bpy.data.materials.new("H14_HallMistVolume")
m_mist.use_nodes = True
mnt = m_mist.node_tree; mnt.nodes.clear()
m_out = mnt.nodes.new("ShaderNodeOutputMaterial")
m_vol = mnt.nodes.new("ShaderNodeVolumeScatter")
m_vol.inputs["Color"].default_value = (0.54, 0.88, 1.0, 1.0)
m_vol.inputs["Anisotropy"].default_value = 0.62

mtc = mnt.nodes.new("ShaderNodeTexCoord")
mgrad = mnt.nodes.new("ShaderNodeTexGradient"); mgrad.gradient_type = 'QUADRATIC_SPHERE'
m_mg = mnt.nodes.new("ShaderNodeMapping")
m_mg.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
m_mg.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
mnt.links.new(mtc.outputs["Generated"], m_mg.inputs["Vector"])
mnt.links.new(m_mg.outputs["Vector"], mgrad.inputs["Vector"])

mn = mnt.nodes.new("ShaderNodeTexNoise")
mn.inputs["Scale"].default_value = 0.24; mn.inputs["Detail"].default_value = 6.0; mn.inputs["Roughness"].default_value = 0.62
mnt.links.new(mtc.outputs["Object"], mn.inputs["Vector"])

mn_r = mnt.nodes.new("ShaderNodeMapRange")
mn_r.inputs["From Min"].default_value = 0.24; mn_r.inputs["From Max"].default_value = 0.78
mn_r.inputs["To Min"].default_value = 0.0045; mn_r.inputs["To Max"].default_value = 0.028
mnt.links.new(mn.outputs["Fac"], mn_r.inputs["Value"])

mmul = mnt.nodes.new("ShaderNodeMath"); mmul.operation = 'MULTIPLY'
mnt.links.new(mgrad.outputs["Fac"], mmul.inputs[0])
mnt.links.new(mn_r.outputs["Result"], mmul.inputs[1])
mnt.links.new(mmul.outputs["Value"], m_vol.inputs["Density"])
mnt.links.new(m_vol.outputs["Volume"], m_out.inputs["Volume"])

vol_obj.data.materials.append(m_mist)
col_lgt.objects.link(vol_obj)

# Crisp cyan skylight ambient bounce (invisible to camera & volume!) illuminating vault, side cells, pipes & back wall
for ly, lz, en in ((0.4, 7.2, 1150.0), (7.5, 7.6, 1350.0), (14.2, 7.2, 950.0)):
    ld = bpy.data.lights.new(f"Lgt_CyanBounce_{int(ly)}", type='AREA')
    ld.color = (0.44, 0.86, 1.0)
    ld.energy = en
    ld.size = 5.2
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (0.0, ly, lz)
    lo.rotation_euler = (0.0, 0.0, 0.0)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_volume_scatter = False
    col_lgt.objects.link(lo)

# Dedicated grazing cool cyan fill on foreground & mid prison cell gates so rusted bars, lockplates & rings read crisply!
for sx in (-1, 1):
    for cy_f, en_f in ((0.8, 920.0), (6.8, 620.0)):
        ld = bpy.data.lights.new(f"Lgt_CellFill_{'L' if sx < 0 else 'R'}_{int(cy_f)}", type='AREA')
        ld.color = (0.48, 0.86, 1.0)
        ld.energy = en_f
        ld.size = 3.2
        lo = bpy.data.objects.new(ld.name, ld)
        lo.location = (sx * 2.2, cy_f - 0.8, 4.2)
        look = (Vector((sx * 6.9, cy_f, 1.85)) - lo.location).normalized()
        lo.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_volume_scatter = False
        col_lgt.objects.link(lo)

# Soft upward cool-cyan vault fill so barrel vault haunches stay cold damp slate-blue (not warm brown!)
for ly_v in (3.5, 11.0):
    ld_v = bpy.data.lights.new(f"Lgt_VaultCoolUp_{int(ly_v)}", type='AREA')
    ld_v.color = (0.38, 0.84, 1.0)
    ld_v.energy = 640.0
    ld_v.size = 5.5
    lo_v = bpy.data.objects.new(ld_v.name, ld_v)
    lo_v.location = (0.0, ly_v, 4.4)
    lo_v.rotation_euler = (math.radians(180), 0.0, 0.0)
    lo_v.visible_camera = False
    lo_v.visible_glossy = False
    lo_v.visible_volume_scatter = False
    col_lgt.objects.link(lo_v)


# ==============================================================================
# 12. CINEMATIC 1-POINT SYMMETRICAL CAMERA & CYCLES OPTIX RENDER
# ==============================================================================
cam_data = bpy.data.cameras.new("H14_MainCam")
cam_data.lens = 19.0
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.1
cam_data.clip_end = 120.0
cam_obj = bpy.data.objects.new("H14_MainCam", cam_data)
cam_obj.location = (0.0, -5.65, 1.98)
look_dir = (Vector((0.0, 18.2, 4.18)) - cam_obj.location).normalized()
cam_obj.rotation_euler = look_dir.to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Cycles GPU OptiX + AgX High Contrast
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
scene.view_settings.exposure = 0.42

# Pack textures & save blend before rendering
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"[H14_W6] Saved {OUT_BLEND}, starting OptiX render -> {OUT_JPG}")
bpy.ops.render.render(write_still=True)
print(f"[H14_W6] Render complete -> {OUT_JPG}")
