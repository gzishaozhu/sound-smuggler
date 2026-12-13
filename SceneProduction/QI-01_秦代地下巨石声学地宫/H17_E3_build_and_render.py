# -*- coding: utf-8 -*-
"""
QI-01 v40.0 TRUE 1-TO-1 AAA BUILD — H17_E3 铜壁暗窖与齿轮巨闸厅
Exact architectural & hero match to H17_E3_铜壁暗窖与齿轮巨闸厅.jpg:
  - Symmetrical 1-point perspective barrel-vaulted bronze-walled vault hall with 4 icy-cyan haunch skylights (2L + 2R)
  - Left & Right Monumental Riveted Verdigris-Copper Relief Walls (3 bays/side between stone pilasters),
    each carrying embossed antique-gold Qin bas-relief plaques (upper: spoked bronze chariot & steed silhouette relief;
    middle: riveted oxidized copper panel; lower: mythical dragon/qilin bas-relief) with 3D bronze rivet borders!
  - Back monumental riveted copper machinery wall with 5 giant flanged vertical-to-elbow copper pipes,
    recessed 6-gear bronze sluice machinery bay, twin flanking vent shafts & corner cylindrical tanks
  - Center 4-tier stepped dark stone dais (NO furnace!) supporting a Monumental Ornate Antique-Gold Dragon-Scroll
    Bell Frame (with curved upturned dragon finials, carved Qin beam & columns, suspended embossed Qin bronze bell,
    4 vertical 3D iron chains descending from vault crown to the frame crest), flanked by archaic bronze tripod
    vessels (鼎/爵), coiled bamboo scrolls, and scattered stone rubble
  - 4 standing forged-iron fire braziers with rising smoke + carved Qin foreground slab & wet mossy flagstones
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H17_E3_铜壁暗窖与齿轮巨闸厅_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H17_E3_铜壁暗窖与齿轮巨闸厅_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H17_CopperVaultArch")
col_prop = bpy.data.collections.new("02_H17_BellFrameAndGears")
col_lgt  = bpy.data.collections.new("03_H17_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.30, val=0.20,
                  tint_col=(0.34, 0.58, 0.72, 1.0), bump_str=0.68):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, pack)
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.08; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.46; rm.inputs["To Max"].default_value = 0.88
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.0
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_relief_stone(name, relief_png="qin_relief_height.png", uv_scale=0.52, val=0.20):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.30
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_s = nt.nodes.new("ShaderNodeMapping"); mp_s.inputs["Scale"].default_value = (0.45, 0.45, 0.45)
    nt.links.new(tc.outputs["UV"], mp_s.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "defense_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n): nt.links.new(mp_s.outputs["Vector"], im.inputs["Vector"])
    mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
    img_h = nt.nodes.new("ShaderNodeTexImage"); img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", relief_png), 'Non-Color')
    nt.links.new(mp_r.outputs["Vector"], img_h.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.08; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = (0.42, 0.58, 0.68, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.36, 0.42, 0.44, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'RGBA'; mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.90
    nt.links.new(tint.outputs[2], mix_r.inputs[6]); nt.links.new(cr.outputs["Color"], mix_r.inputs[7])
    nt.links.new(mix_r.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.44; rm.inputs["To Max"].default_value = 0.84
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.75
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.55; bp.inputs["Distance"].default_value = 0.048
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.55, val=0.48, sat=0.68,
                  tint_col=(0.28, 0.90, 0.80, 1.0), metal=0.80, rough_min=0.26, rough_max=0.66, bump_str=0.68):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal; bsdf.inputs["Specular IOR Level"].default_value = 0.52
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, pack)
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.82; tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.85
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = rough_min; rm.inputs["To Max"].default_value = rough_max
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.05
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_embossed_gold_bronze(name, relief_png="qin_bell_relief_2k.png", uv_scale=1.0,
                              dark_col=(0.06, 0.045, 0.018, 1.0), bright_col=(0.54, 0.39, 0.12, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.90; bsdf.inputs["Specular IOR Level"].default_value = 0.54
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    img_h = nt.nodes.new("ShaderNodeTexImage"); img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", relief_png), 'Non-Color')
    nt.links.new(mp.outputs["Vector"], img_h.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "metal_plate_02")
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    nt.links.new(mp.outputs["Vector"], img_r.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], img_n.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.16; cr.color_ramp.elements[0].color = dark_col
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = bright_col
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.55
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.78
    nt.links.new(cr.outputs["Color"], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.24; rm.inputs["To Max"].default_value = 0.56
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.45
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.65; bp.inputs["Distance"].default_value = 0.032
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_wet_floor():
    m = bpy.data.materials.new("H17_WetFloor"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.50
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.44, 0.44, 0.44); nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "monastery_stone_floor")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.12; hsv.inputs["Value"].default_value = 0.09
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.42, 0.58, 0.58, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.18; rm.inputs["To Max"].default_value = 0.65
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.90
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.72; bp.inputs["Distance"].default_value = 0.036
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_translucent_flame_mat(name, col_bot, col_top, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5.5; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.05; cr_c.color_ramp.elements[0].color = col_bot
    cr_c.color_ramp.elements[1].position = 0.78; cr_c.color_ramp.elements[1].color = col_top
    nt.links.new(sep.outputs["Z"], cr_c.inputs["Fac"]); nt.links.new(cr_c.outputs["Color"], em.inputs["Color"])
    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.08; cr_a.color_ramp.elements[0].color = (0.95, 0.95, 0.95, 1.0)
    cr_a.color_ramp.elements[1].position = 0.92; cr_a.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Z"], cr_a.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(cr_a.outputs["Color"], mul.inputs[0]); nt.links.new(ns.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1]); nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def make_vol_plume_mat(name, col, density_max=0.28):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = col; vol.inputs["Anisotropy"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord"); grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'QUADRATIC_SPHERE'; mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0); mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"]); nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 2.0; noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul.inputs[0]); nt.links.new(noise.outputs["Fac"], mul.inputs[1])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.16; ramp.inputs["From Max"].default_value = 0.72
    ramp.inputs["To Min"].default_value = 0.0; ramp.inputs["To Max"].default_value = density_max
    nt.links.new(mul.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


# Material Palette
m_arch_stone   = make_2k_stone("H17_ArchStone", "old_stone_wall", uv_scale=0.30, val=0.20, tint_col=(0.34, 0.58, 0.72, 1.0))
m_vault_stone  = make_2k_stone("H17_VaultStone", "old_stone_wall", uv_scale=0.28, val=0.20, tint_col=(0.32, 0.58, 0.74, 1.0))
m_dais_stone   = make_2k_stone("H17_DaisStone", "rock_face_03", uv_scale=0.45, val=0.12, tint_col=(0.38, 0.52, 0.58, 1.0), bump_str=0.92)
m_relief_stone = make_2k_relief_stone("H17_QinReliefStone", "qin_relief_height.png", uv_scale=0.55, val=0.20)
m_floor_wet    = make_2k_wet_floor()

m_copper_wall  = make_2k_metal("H17_CopperWall", "green_metal_rust", uv_scale=0.42, val=0.52, sat=0.72, tint_col=(0.24, 0.90, 0.80, 1.0), metal=0.76)
m_copper_side  = make_2k_metal("H17_SideCopperPlaque", "green_metal_rust", uv_scale=0.55, val=0.44, sat=0.68, tint_col=(0.24, 0.78, 0.62, 1.0), metal=0.76)
m_copper_pipe  = make_2k_metal("H17_CopperPipes", "green_metal_rust", uv_scale=0.55, val=0.56, sat=0.72, tint_col=(0.28, 0.92, 0.82, 1.0), metal=0.80)
m_gear_bronze  = make_2k_metal("H17_GearBronze", "metal_plate_02", uv_scale=0.85, val=0.38, sat=0.48, tint_col=(0.64, 0.72, 0.58, 1.0), metal=0.86)
m_chain_iron   = make_2k_metal("H17_ChainIron", "rust_coarse_01", uv_scale=1.35, val=0.12, sat=0.38, tint_col=(0.46, 0.38, 0.32, 1.0), metal=0.84)
m_wall_gold    = make_embossed_gold_bronze("H17_WallReliefGold", "qin_relief_height.png", uv_scale=0.55,
                                           dark_col=(0.06, 0.08, 0.04, 1.0), bright_col=(0.48, 0.36, 0.12, 1.0))
m_frame_gold   = make_embossed_gold_bronze("H17_BellFrameGold", "qin_chime_beam_relief_2k.png", uv_scale=0.95,
                                           dark_col=(0.05, 0.04, 0.015, 1.0), bright_col=(0.44, 0.32, 0.095, 1.0))
m_hero_bell    = make_embossed_gold_bronze("H17_HeroGoldBell", "qin_bell_relief_2k.png", uv_scale=1.0,
                                           dark_col=(0.045, 0.032, 0.012, 1.0), bright_col=(0.42, 0.30, 0.09, 1.0))
m_scroll       = make_2k_stone("H17_Scroll", "bamboo_wall", uv_scale=1.6, val=0.38, tint_col=(0.82, 0.66, 0.42, 1.0), bump_str=0.45)

m_sub_bed = bpy.data.materials.new("H17_SubBed"); m_sub_bed.use_nodes = True
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.006, 0.014, 0.006, 1.0)

m_sky_em = bpy.data.materials.new("H17_SkyGlow"); m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.64, 0.94, 1.0, 1.0); se.inputs["Strength"].default_value = 28.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

m_fire_core  = make_translucent_flame_mat("H17_FireCore",  (1.0, 0.74, 0.20, 1.0), (1.0, 0.28, 0.02, 1.0), 13.0)
m_fire_outer = make_translucent_flame_mat("H17_FireOuter", (1.0, 0.36, 0.04, 1.0), (0.85, 0.10, 0.01, 1.0), 9.0)
m_smoke      = make_vol_plume_mat("H17_Smoke", (0.62, 0.68, 0.74, 1.0), density_max=0.26)


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def box_uv(mesh, scale=0.38):
    bm = bmesh.new(); bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for l in f.loops:
            co = l.vert.co
            if az >= ax and az >= ay: u, v = co.x * scale, co.y * scale
            elif ax >= ay:            u, v = co.y * scale, co.z * scale
            else:                     u, v = co.x * scale, co.z * scale
            l[uv_layer].uv = (u, v)
    bm.to_mesh(mesh); bm.free()


def finish_bm(bm, name, mat, col, smooth=False, uv_scale=0.38, auto_uv=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    if auto_uv: box_uv(mesh, scale=uv_scale)
    obj = bpy.data.objects.new(name, mesh); obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    col.objects.link(obj)
    return obj


def add_bevel_box(bm, center, size, bevel=0.03):
    sx, sy, sz = size; ret = bmesh.ops.create_cube(bm, size=1.0); verts = ret["verts"]
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=verts); bmesh.ops.translate(bm, vec=center, verts=verts)
    if bevel > 0.002:
        edges = list({e for v in verts for e in v.link_edges})
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
        verts = ret_b["verts"]
    return verts


def add_cyl_between(bm, p0, p1, r0, r1=None, segs=18, cap=True):
    if r1 is None: r1 = r0
    v0 = Vector(p0); v1 = Vector(p1); dv = v1 - v0
    if dv.length < 1e-5: return []
    z_ax = dv.normalized(); ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.92 else Vector((1, 0, 0))
    x_ax = ref.cross(z_ax).normalized(); y_ax = z_ax.cross(x_ax).normalized()
    rA, rB = [], []
    for i in range(segs):
        a = math.tau * i / segs; d = x_ax * math.cos(a) + y_ax * math.sin(a)
        rA.append(bm.verts.new(v0 + d * r0)); rB.append(bm.verts.new(v1 + d * r1))
    for i in range(segs):
        ni = (i + 1) % segs; bm.faces.new((rA[i], rA[ni], rB[ni], rB[i]))
    if cap: bm.faces.new(list(reversed(rA))); bm.faces.new(rB)
    return rA + rB


def add_swept_tube(bm, pts, radii, segs=24):
    n = len(pts); rings = []; prev_x = None
    for idx in range(n):
        p = Vector(pts[idx])
        if idx == 0: t = (Vector(pts[1]) - p).normalized()
        elif idx == n-1: t = (p - Vector(pts[idx-1])).normalized()
        else: t = (Vector(pts[idx+1]) - Vector(pts[idx-1])).normalized()
        if prev_x is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            x_ax = ref.cross(t).normalized()
        else:
            x_ax = prev_x - t * prev_x.dot(t); x_ax = x_ax.normalized() if x_ax.length > 1e-5 else Vector((1, 0, 0))
        y_ax = t.cross(x_ax).normalized(); prev_x = x_ax; r = radii[idx]; ring = []
        for s in range(segs):
            a = math.tau * s / segs
            ring.append(bm.verts.new(p + (x_ax * math.cos(a) + y_ax * math.sin(a)) * r))
        rings.append(ring)
    for i in range(n-1):
        for s in range(segs):
            ns = (s+1)%segs; bm.faces.new((rings[i][s], rings[i][ns], rings[i+1][ns], rings[i+1][s]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])


def add_hollow_chain_link(bm, center, major_r=0.12, minor_r=0.06, wire_r=0.022, rot_z=0.0):
    rot_m = Matrix.Rotation(rot_z, 3, 'Z'); c = Vector(center); rings = []
    for i in range(14):
        u = math.tau * i / 14; cu, su = math.cos(u), math.sin(u)
        lp = Vector((minor_r*cu, 0, major_r*su)); nr = Vector((major_r*cu, 0, minor_r*su)).normalized()
        bn = Vector((0, 1, 0)); ring = []
        for j in range(7):
            v = math.tau * j / 7
            ring.append(bm.verts.new(c + rot_m @ (lp + nr*(wire_r*math.cos(v)) + bn*(wire_r*math.sin(v)))))
        rings.append(ring)
    for i in range(14):
        ni = (i+1)%14
        for j in range(7):
            nj = (j+1)%7; bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))


def add_spoked_3d_gear(bm, center, outer_r, thickness, n_teeth=24, n_spokes=6, rot_deg=0.0):
    cx, cy, cz = center; rot = math.radians(rot_deg); rim_in = outer_r * 0.78; segs = max(n_teeth*2, 36)
    f_out, b_out, f_in, b_in = [], [], [], []
    y0, y1 = cy - thickness*0.5, cy + thickness*0.5
    for i in range(segs):
        a = rot + math.tau * i / segs; ca, sa = math.cos(a), math.sin(a)
        f_out.append(bm.verts.new((cx+outer_r*ca, y0, cz+outer_r*sa))); b_out.append(bm.verts.new((cx+outer_r*ca, y1, cz+outer_r*sa)))
        f_in.append(bm.verts.new((cx+rim_in*ca, y0, cz+rim_in*sa))); b_in.append(bm.verts.new((cx+rim_in*ca, y1, cz+rim_in*sa)))
    for i in range(segs):
        ni = (i+1)%segs
        bm.faces.new((f_in[i], f_out[i], f_out[ni], f_in[ni])); bm.faces.new((b_in[ni], b_out[ni], b_out[i], b_in[i]))
        bm.faces.new((f_out[i], b_out[i], b_out[ni], f_out[ni])); bm.faces.new((f_in[ni], b_in[ni], b_in[i], f_in[i]))
    tooth_h = outer_r * 0.125; tooth_w = math.tau * outer_r / (n_teeth * 2.15)
    for ti in range(n_teeth):
        a = rot + math.tau * ti / n_teeth; ca, sa = math.cos(a), math.sin(a)
        vv = add_bevel_box(bm, (0, 0, 0), (tooth_h, thickness*0.92, tooth_w), bevel=0.012)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-a, 3, 'Y'), verts=vv)
        bmesh.ops.translate(bm, vec=(cx+(outer_r+tooth_h*0.45)*ca, cy, cz+(outer_r+tooth_h*0.45)*sa), verts=vv)
    hub_r = outer_r * 0.24
    add_cyl_between(bm, (cx, cy-thickness*0.72, cz), (cx, cy+thickness*0.72, cz), hub_r, hub_r, 20)
    for si in range(n_spokes):
        a = rot + math.tau * si / n_spokes
        add_cyl_between(bm, (cx+hub_r*0.8*math.cos(a), cy, cz+hub_r*0.8*math.sin(a)),
                        (cx+rim_in*1.02*math.cos(a), cy, cz+rim_in*1.02*math.sin(a)), outer_r*0.055, outer_r*0.048, 8)


# ==============================================================================
# ARCHITECTURAL CONSTANTS
# ==============================================================================
HALL_HALF_W = 8.05
Y_START     = -7.5
Y_BACK      = 20.6
Z_SPRING    = 10.65
VAULT_RX    = 8.05
VAULT_RZ    = 5.65
BAY_SPANS   = [(-2.0, 3.8), (4.8, 10.6), (11.6, 17.4)]
PIER_YS     = [-2.6, 4.3, 11.1, 17.9]


def vault_pt(theta, y, r_off=0.0):
    return Vector(((VAULT_RX+r_off)*math.cos(theta), y, Z_SPRING + (VAULT_RZ+r_off)*math.sin(theta)))


# ==============================================================================
# 1. BARREL VAULT + 4 REAL CUT-OUT ICY-CYAN HAUNCH SKYLIGHTS (2L + 2R)
# ==============================================================================
SKYLIGHTS = [
    ("Fore_L", math.pi * 0.5 + 0.42, math.pi * 0.5 + 0.70,  7.4, 10.2),
    ("Fore_R", math.pi * 0.5 - 0.70, math.pi * 0.5 - 0.42,  7.4, 10.2),
    ("Mid_L",  math.pi * 0.5 + 0.48, math.pi * 0.5 + 0.72, 13.8, 16.4),
    ("Mid_R",  math.pi * 0.5 - 0.72, math.pi * 0.5 - 0.48, 13.8, 16.4),
]

def dedup(vals, eps=0.015):
    s = sorted(vals); out = [s[0]]
    for v in s[1:]:
        if v - out[-1] > eps: out.append(v)
    return out

th_vals = dedup([math.pi*i/44.0 for i in range(45)] + [s[1] for s in SKYLIGHTS] + [s[2] for s in SKYLIGHTS], 0.012)
y_vals  = dedup([Y_START+(Y_BACK-Y_START)*i/32.0 for i in range(33)] + [s[3] for s in SKYLIGHTS] + [s[4] for s in SKYLIGHTS], 0.05)

def in_sky(tm, ym):
    return any(t0 <= tm <= t1 and y0 <= ym <= y1 for _, t0, t1, y0, y1 in SKYLIGHTS)

bm_vault = bmesh.new()
vg_in, vg_out = [], []
for y in y_vals:
    ri, ro = [], []
    for th in th_vals:
        ri.append(bm_vault.verts.new(vault_pt(th, y, 0.0)))
        ro.append(bm_vault.verts.new(vault_pt(th, y, 0.72)))
    vg_in.append(ri); vg_out.append(ro)
for yi in range(len(y_vals)-1):
    ym = 0.5*(y_vals[yi]+y_vals[yi+1])
    for ti in range(len(th_vals)-1):
        tm = 0.5*(th_vals[ti]+th_vals[ti+1])
        if in_sky(tm, ym): continue
        bm_vault.faces.new((vg_in[yi][ti], vg_in[yi+1][ti], vg_in[yi+1][ti+1], vg_in[yi][ti+1]))
        bm_vault.faces.new((vg_out[yi][ti], vg_out[yi][ti+1], vg_out[yi+1][ti+1], vg_out[yi+1][ti]))
add_bevel_box(bm_vault, (0.0, Y_START-0.5, 8.8), (HALL_HALF_W*2.3, 1.0, 18.2), bevel=0.0)
finish_bm(bm_vault, "H17_BarrelVault", m_vault_stone, col_arch, smooth=False, uv_scale=0.30)

bm_sky_fr = bmesh.new(); bm_sky_gl = bmesh.new()
for sname, t0, t1, y0, y1 in SKYLIGHTS:
    r_lip, r_top = -0.10, 0.72
    for th_s, fl in ((t0, False), (t1, True)):
        p00 = bm_sky_fr.verts.new(vault_pt(th_s, y0, r_lip)); p01 = bm_sky_fr.verts.new(vault_pt(th_s, y1, r_lip))
        p11 = bm_sky_fr.verts.new(vault_pt(th_s, y1, r_top)); p10 = bm_sky_fr.verts.new(vault_pt(th_s, y0, r_top))
        bm_sky_fr.faces.new((p00, p01, p11, p10) if not fl else (p10, p11, p01, p00))
    for y_s, fl in ((y0, True), (y1, False)):
        p00 = bm_sky_fr.verts.new(vault_pt(t0, y_s, r_lip)); p01 = bm_sky_fr.verts.new(vault_pt(t1, y_s, r_lip))
        p11 = bm_sky_fr.verts.new(vault_pt(t1, y_s, r_top)); p10 = bm_sky_fr.verts.new(vault_pt(t0, y_s, r_top))
        bm_sky_fr.faces.new((p00, p01, p11, p10) if not fl else (p10, p11, p01, p00))
    v0 = bm_sky_gl.verts.new(vault_pt(t0, y0, r_top-0.04)); v1 = bm_sky_gl.verts.new(vault_pt(t1, y0, r_top-0.04))
    v2 = bm_sky_gl.verts.new(vault_pt(t1, y1, r_top-0.04)); v3 = bm_sky_gl.verts.new(vault_pt(t0, y1, r_top-0.04))
    bm_sky_gl.faces.new((v0, v3, v2, v1))
    l_pos = vault_pt(0.5*(t0+t1), 0.5*(y0+y1), -0.35)
    tgt = Vector((0.0, 0.5*(y0+y1) + 4.5, 3.0))
    ld = bpy.data.lights.new(f"Lgt_H17_Sky_{sname}", type='SPOT')
    ld.color = (0.40, 0.88, 1.0); ld.energy = 38000.0
    ld.spot_size = math.radians(66); ld.spot_blend = 0.68; ld.shadow_soft_size = 0.85
    lo = bpy.data.objects.new(ld.name, ld); lo.location = l_pos
    lo.rotation_euler = (tgt - l_pos).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False; col_lgt.objects.link(lo)

finish_bm(bm_sky_fr, "H17_SkylightCoffers", m_arch_stone, col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_sky_gl, "H17_SkylightGlows",   m_sky_em,     col_lgt,  smooth=False, auto_uv=False)


# ==============================================================================
# 2. SIGNATURE HERO 1 — MONUMENTAL SIDE BRONZE-RELIEF WALLS (铜壁车马龙纹浮雕!)
# ==============================================================================
bm_piers  = bmesh.new()
bm_scop   = bmesh.new()
bm_sframe = bmesh.new()
bm_sgold  = bmesh.new()

# Stone Piers & Transverse Vault Ribs framing the 3 Giant Bronze Relief Wall Bays per Side
for py in PIER_YS:
    for i in range(36):
        ta = math.pi*i/36; tb = math.pi*(i+1)/36
        for rw, rd in ((0.92, 0.22), (0.56, 0.42)):
            pts = [vault_pt(ta, py-rw*0.5, 0.08), vault_pt(ta, py+rw*0.5, 0.08), vault_pt(tb, py+rw*0.5, 0.08), vault_pt(tb, py-rw*0.5, 0.08),
                   vault_pt(ta, py-rw*0.5, -rd),  vault_pt(ta, py+rw*0.5, -rd),  vault_pt(tb, py+rw*0.5, -rd),  vault_pt(tb, py-rw*0.5, -rd)]
            vv = [bm_piers.verts.new(p) for p in pts]
            bm_piers.faces.new((vv[4], vv[7], vv[6], vv[5])); bm_piers.faces.new((vv[0], vv[3], vv[7], vv[4])); bm_piers.faces.new((vv[1], vv[5], vv[6], vv[2]))
    for sx in (-1, 1):
        add_bevel_box(bm_piers, (sx*(HALL_HALF_W-0.36), py, 0.35), (1.05, 1.38, 0.70), bevel=0.035)
        add_bevel_box(bm_piers, (sx*(HALL_HALF_W-0.30), py, 5.45), (0.86, 1.12, 9.80), bevel=0.03)
        add_bevel_box(bm_piers, (sx*(HALL_HALF_W-0.40), py, 10.45), (1.12, 1.44, 0.44), bevel=0.03)

# Side Bronze Walls: 3 monumental bays per side with 3-tier riveted verdigris panels + 3D gold chariot & dragon reliefs!
for sx in (-1, 1):
    # Continuous stone base plinth & upper cornice
    add_bevel_box(bm_piers, (sx*(HALL_HALF_W+0.25), 0.5*(Y_START+Y_BACK), 0.35), (0.95, Y_BACK-Y_START, 0.70), bevel=0.03)
    add_bevel_box(bm_piers, (sx*(HALL_HALF_W-0.16), 0.5*(Y_START+Y_BACK), 10.60), (0.68, Y_BACK-Y_START, 0.42), bevel=0.03)
    # Full riveted verdigris copper wall backing behind all bays
    add_bevel_box(bm_scop,  (sx*(HALL_HALF_W+0.30), 0.5*(Y_START+Y_BACK), 5.55), (0.60, Y_BACK-Y_START, 10.0), bevel=0.0)

    for y0, y1 in BAY_SPANS:
        yc = 0.5 * (y0 + y1)
        bw = (y1 - y0) - 0.20
        xf = sx * (HALL_HALF_W - 0.04)  # Wall face plane facing inward!
        inw = -sx  # Inward normal direction

        # Riveted horizontal divider bands & perimeter gold-bronze frame
        for hz in (0.72, 1.35, 3.85, 6.25, 9.65):
            add_bevel_box(bm_sframe, (xf + inw*0.04, yc, hz), (0.10, bw + 0.12, 0.14), bevel=0.015)
            # Row of 3D rivets along every horizontal seam!
            for ri in range(11):
                ry = (y0 + 0.25) + (y1 - y0 - 0.50) * ri / 10.0
                ret = bmesh.ops.create_icosphere(bm_sframe, subdivisions=1, radius=0.038)
                bmesh.ops.translate(bm_sframe, vec=(xf + inw*0.10, ry, hz), verts=ret["verts"])
        for vy in (y0 + 0.14, y1 - 0.14):
            add_bevel_box(bm_sframe, (xf + inw*0.04, vy, 5.20), (0.10, 0.14, 8.95), bevel=0.015)

        # --- UPPER PANEL (Z = 6.45 .. 9.45): MUSEUM-GRADE EMBOSSED CAST-BRONZE QIN RELIEF PLAQUE + SPOKED CHARIOT WHEEL! ---
        z_ch = 7.95
        # Recessed high-res 2K embossed cast-bronze Qin dragon/chariot frieze plaque framed by riveted moldings!
        add_bevel_box(bm_sgold, (xf + inw*0.04, yc, z_ch), (0.07, bw - 0.55, 2.55), bevel=0.02)
        add_bevel_box(bm_sframe, (xf + inw*0.06, yc, 9.35), (0.10, bw - 0.35, 0.16), bevel=0.015)
        add_bevel_box(bm_sframe, (xf + inw*0.06, yc, 6.55), (0.10, bw - 0.35, 0.16), bevel=0.015)
        # Sculpted flat bas-relief spoked Qin bronze chariot wheel medallion in center-left of plaque!
        wy = yc - 0.65; wz = z_ch - 0.10; wr = 0.78
        for k in range(28):
            a0 = math.tau*k/28; a1 = math.tau*(k+1)/28
            add_cyl_between(bm_sgold, (xf+inw*0.10, wy+wr*math.cos(a0), wz+wr*math.sin(a0)),
                            (xf+inw*0.10, wy+wr*math.cos(a1), wz+wr*math.sin(a1)), 0.055, 0.055, 8)
        add_cyl_between(bm_sgold, (xf+inw*0.04, wy, wz), (xf+inw*0.15, wy, wz), 0.15, 0.13, 14)
        for sp in range(12):
            a = math.tau*sp/12
            add_cyl_between(bm_sgold, (xf+inw*0.09, wy, wz), (xf+inw*0.09, wy+wr*0.94*math.cos(a), wz+wr*0.94*math.sin(a)), 0.024, 0.022, 6)
        # Secondary smaller embossed medallion ring on right of plaque
        wy2 = yc + 1.05; wr2 = 0.52
        for k in range(20):
            a0 = math.tau*k/20; a1 = math.tau*(k+1)/20
            add_cyl_between(bm_sgold, (xf+inw*0.10, wy2+wr2*math.cos(a0), wz+wr2*math.sin(a0)),
                            (xf+inw*0.10, wy2+wr2*math.cos(a1), wz+wr2*math.sin(a1)), 0.045, 0.045, 8)

        # --- LOWER PANEL (Z = 1.50 .. 3.70): MUSEUM-GRADE EMBOSSED CAST-BRONZE QIN TAOTIE/DRAGON BAS-RELIEF PLAQUE! ---
        z_dr = 2.60
        add_bevel_box(bm_sgold, (xf + inw*0.04, yc, z_dr), (0.07, bw - 0.55, 1.95), bevel=0.02)
        add_bevel_box(bm_sframe, (xf + inw*0.06, yc, 3.64), (0.10, bw - 0.35, 0.14), bevel=0.015)
        add_bevel_box(bm_sframe, (xf + inw*0.06, yc, 1.56), (0.10, bw - 0.35, 0.14), bevel=0.015)
        # Raised twin symmetrical bronze boss rings & framed relief border inside lower plaque!
        for sy_b in (-1.05, 0.0, 1.05):
            add_cyl_between(bm_sgold, (xf+inw*0.04, yc+sy_b, z_dr), (xf+inw*0.13, yc+sy_b, z_dr), 0.36 if sy_b == 0 else 0.24, 0.28 if sy_b == 0 else 0.18, 18)

finish_bm(bm_piers,  "H17_StonePiersAndRibs", m_arch_stone,  col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_scop,   "H17_SideCopperWalls",   m_copper_side, col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_sframe, "H17_SideCopperRivets",  m_chain_iron,  col_arch, smooth=False, uv_scale=0.75)
finish_bm(bm_sgold,  "H17_SideGoldReliefs",   m_wall_gold,   col_prop, smooth=True,  uv_scale=0.65)


# ==============================================================================
# 3. BACK RIVETED COPPER WALL + 5 GIANT PIPES + 6 INTERLOCKING 3D BRONZE GEARS!
# ==============================================================================
bm_cwall  = bmesh.new(); bm_cframe = bmesh.new(); bm_pipes = bmesh.new(); bm_gears = bmesh.new()

add_bevel_box(bm_cwall, (0.0, Y_BACK+0.30, 13.6), (16.4, 0.60, 8.0), bevel=0.02)
add_bevel_box(bm_cwall, (0.0, Y_BACK+0.30,  0.35), (16.4, 0.60, 0.70), bevel=0.02)
for sx in (-1, 1):
    add_bevel_box(bm_cwall,  (sx*4.55, Y_BACK+0.30, 5.10), (0.90, 0.60, 9.0), bevel=0.02)
    add_bevel_box(bm_cwall,  (sx*7.10, Y_BACK+0.30, 5.10), (2.20, 0.60, 9.0), bevel=0.02)
    add_bevel_box(bm_cframe, (sx*5.50, Y_BACK+1.05, 5.10), (1.10, 0.30, 9.2), bevel=0.0)
    for vz in (2.8, 5.2, 7.6):
        add_bevel_box(bm_cframe, (sx*5.50, Y_BACK+0.15, vz), (1.05, 0.22, 0.24), bevel=0.02)
add_bevel_box(bm_cframe, (0.0, Y_BACK+2.55, 5.10), (8.8, 0.50, 9.6), bevel=0.0)

# Riveted grid seams on back copper wall
for gz in (1.2, 3.6, 6.0, 8.4, 9.65, 11.4, 13.2, 15.0):
    if gz < 9.6:
        for sx in (-1, 1): add_bevel_box(bm_cframe, (sx*7.05, Y_BACK-0.02, gz), (2.15, 0.08, 0.12), bevel=0.012)
    else:
        add_bevel_box(bm_cframe, (0.0, Y_BACK-0.02, gz), (16.0, 0.08, 0.12), bevel=0.012)
for gx in (-7.2, -6.05, -4.95, -4.10, -2.05, 0.0, 2.05, 4.10, 4.95, 6.05, 7.2):
    zb = 0.6 if abs(gx) >= 4.05 else 9.6
    add_bevel_box(bm_cframe, (gx, Y_BACK-0.02, zb+(16.5-zb)*0.5), (0.12, 0.08, 16.5-zb), bevel=0.012)

# 5 Giant Flanged Vertical-to-Elbow Copper Manifold Pipes!
for idx, px in enumerate((-3.05, -1.52, 0.0, 1.52, 3.05)):
    ez = 11.15 - abs(idx-2)*0.22; pr = 0.52 if idx == 2 else 0.46
    pts = [(px, Y_BACK-1.35, 17.6), (px, Y_BACK-1.35, 15.4), (px, Y_BACK-1.35, 13.2),
           (px, Y_BACK-1.35, ez+0.85), (px, Y_BACK-1.22, ez+0.25), (px, Y_BACK-0.82, ez-0.18),
           (px, Y_BACK-0.15, ez-0.30), (px, Y_BACK+0.45, ez-0.30)]
    add_swept_tube(bm_pipes, pts, [pr]*len(pts), segs=26)
    for fz in (15.5, 13.4, ez+0.85):
        add_cyl_between(bm_cframe, (px, Y_BACK-1.35, fz-0.12), (px, Y_BACK-1.35, fz+0.12), pr*1.22, pr*1.22, 26)

# 6 Giant Interlocking 3D Spoked & Toothed Bronze Sluice Gears!
for gc, gr, gt, ntg, nsg, rdg in (
    (( 0.00, Y_BACK+1.65, 3.80), 2.55, 0.34, 32, 8, 12.0),
    ((-2.55, Y_BACK+1.15, 5.65), 1.48, 0.28, 22, 6, 25.0),
    (( 2.42, Y_BACK+1.25, 7.05), 1.72, 0.30, 26, 6,  8.0),
    ((-1.65, Y_BACK+1.75, 7.85), 1.56, 0.28, 24, 6, 40.0),
    (( 1.95, Y_BACK+1.80, 4.45), 1.25, 0.26, 20, 5, 18.0),
    ((-0.15, Y_BACK+1.95, 7.40), 1.38, 0.26, 22, 6,  0.0),
):
    add_spoked_3d_gear(bm_gears, gc, gr, gt, n_teeth=ntg, n_spokes=nsg, rot_deg=rdg)

# Corner Cylindrical Bronze Sluice Tanks
for sx in (-1, 1):
    add_cyl_between(bm_pipes, (sx*6.85, Y_BACK-0.85, 0.0), (sx*6.85, Y_BACK-0.85, 2.35), 0.56, 0.50, 22)
    add_cyl_between(bm_cframe, (sx*6.85, Y_BACK-0.85, 2.35), (sx*6.85, Y_BACK-0.85, 2.65), 0.48, 0.22, 22)
    add_cyl_between(bm_pipes, (sx*7.45, Y_BACK-1.55, 0.0), (sx*7.45, Y_BACK-1.55, 1.75), 0.42, 0.38, 20)

finish_bm(bm_cwall,  "H17_BackCopperWall",    m_copper_wall, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_cframe, "H17_BackCopperSeams",   m_chain_iron,  col_arch, smooth=False, uv_scale=0.65)
finish_bm(bm_pipes,  "H17_CopperManifoldPipes", m_copper_pipe, col_prop, smooth=True, uv_scale=0.45)
finish_bm(bm_gears,  "H17_Interlocking3DGears", m_gear_bronze, col_prop, smooth=False, uv_scale=0.60)


# ==============================================================================
# 4. SIGNATURE HERO 2 — 4-TIER STONE DAIS + ORNATE GOLD DRAGON-SCROLL BELL FRAME
#    + SUSPENDED QIN BELL + RITUAL BRONZE VESSELS (鼎/爵) + SCROLLS + 4 CHAINS!
# ==============================================================================
DAIS_Y = 10.6
bm_dais    = bmesh.new()
bm_frame   = bmesh.new()
bm_scrolls = bmesh.new()
bm_slab    = bmesh.new()

# 4-Tier Wide Stepped Dark Stone Dais (Z = 0 .. 1.04m, EXACT reference silhouette!)
for ti, (w, d, h) in enumerate(((8.4, 5.8, 0.26), (7.5, 5.0, 0.26), (6.6, 4.2, 0.26), (5.8, 3.4, 0.26))):
    add_bevel_box(bm_dais, (0.0, DAIS_Y, ti*0.26 + 0.13), (w, d, h), bevel=0.035)
Z0 = 1.04

# Foreground Center Carved Qin Relief Stone Floor Slab
add_bevel_box(bm_slab, (0.0, 1.35, 0.06), (5.80, 5.20, 0.12), bevel=0.025)
add_bevel_box(bm_dais, (-3.05, 1.35, 0.08), (0.36, 5.50, 0.16), bevel=0.02)
add_bevel_box(bm_dais, ( 3.05, 1.35, 0.08), (0.36, 5.50, 0.16), bevel=0.02)

# Ornate Gold-Bronze Dragon-Scroll Bell Frame standing atop the Dais (X = -1.65..+1.65, Z = Z0 .. Z0+4.95)
for sx in (-1, 1):
    px = sx * 1.55
    # Heavy sculpted beast-foot bronze pedestal base
    add_bevel_box(bm_frame, (px, DAIS_Y, Z0 + 0.22), (0.92, 0.92, 0.44), bevel=0.04)
    add_bevel_box(bm_frame, (px, DAIS_Y, Z0 + 0.65), (0.68, 0.68, 0.46), bevel=0.035)
    # Tall carved square bronze frame pillar (Z0+0.88 .. Z0+4.25)
    add_bevel_box(bm_frame, (px, DAIS_Y, Z0 + 2.55), (0.42, 0.42, 3.35), bevel=0.03)
    # Ornate upturned dragon-head eaves bracket flaring outward at top corner!
    add_swept_tube(bm_frame, [
        (px, DAIS_Y, Z0 + 4.10), (px + sx*0.38, DAIS_Y, Z0 + 4.22),
        (px + sx*0.72, DAIS_Y, Z0 + 4.48), (px + sx*0.82, DAIS_Y, Z0 + 4.78)
    ], [0.22, 0.20, 0.15, 0.08], segs=12)

# Arched Dragon-Scroll Top Crossbeam Crest bridging the two pillars (peaking at Z0 + 5.05m!)
beam_pts = [
    (-1.75, DAIS_Y, Z0 + 4.18), (-1.15, DAIS_Y, Z0 + 4.38), (-0.55, DAIS_Y, Z0 + 4.68),
    ( 0.00, DAIS_Y, Z0 + 4.92),
    ( 0.55, DAIS_Y, Z0 + 4.68), ( 1.15, DAIS_Y, Z0 + 4.38), ( 1.75, DAIS_Y, Z0 + 4.18),
]
add_swept_tube(bm_frame, beam_pts, [0.22, 0.26, 0.30, 0.36, 0.30, 0.26, 0.22], segs=14)
# Center diamond dragon crest jewel finial
add_bevel_box(bm_frame, (0.0, DAIS_Y, Z0 + 5.18), (0.58, 0.28, 0.52), bevel=0.04)

# Archaic Bronze Ritual Tripod Vessels (青铜鼎/爵) flanking the bell frame on left & right of dais!
for sx in (-1, 1):
    vx = sx * 2.55; vy = DAIS_Y - 0.35
    for k in range(3):
        a = math.radians(30 + 120*k)
        add_cyl_between(bm_frame, (vx+math.cos(a)*0.22, vy+math.sin(a)*0.22, Z0),
                        (vx+math.cos(a)*0.16, vy+math.sin(a)*0.16, Z0+0.68), 0.032, 0.038, 8)
    add_cyl_between(bm_frame, (vx, vy, Z0+0.62), (vx, vy, Z0+1.12), 0.24, 0.36, 18)
    add_cyl_between(bm_frame, (vx, vy, Z0+1.12), (vx, vy, Z0+1.26), 0.38, 0.42, 18)
    # Ritual loop handles on rim
    for hs in (-1, 1):
        add_cyl_between(bm_frame, (vx+hs*0.36, vy, Z0+1.16), (vx+hs*0.42, vy, Z0+1.42), 0.035, 0.032, 8)

# Stacked Rolled Bamboo Scrolls lying on left & right of dais top step!
for p0, p1, r in (
    ((-2.55, DAIS_Y-1.15, Z0+0.08), (-1.45, DAIS_Y-1.10, Z0+0.08), 0.085),
    ((-2.48, DAIS_Y-0.96, Z0+0.08), (-1.40, DAIS_Y-0.92, Z0+0.08), 0.082),
    ((-2.45, DAIS_Y-1.05, Z0+0.21), (-1.42, DAIS_Y-1.01, Z0+0.21), 0.080),
    (( 1.55, DAIS_Y-1.18, Z0+0.08), ( 2.68, DAIS_Y-1.12, Z0+0.08), 0.085),
    (( 1.62, DAIS_Y-0.98, Z0+0.08), ( 2.72, DAIS_Y-0.94, Z0+0.08), 0.082),
    (( 1.60, DAIS_Y-1.08, Z0+0.21), ( 2.65, DAIS_Y-1.03, Z0+0.21), 0.080),
):
    add_cyl_between(bm_scrolls, p0, p1, r, r*0.98, 14)

finish_bm(bm_dais,    "H17_SteppedStoneDais", m_dais_stone,   col_arch, smooth=False, uv_scale=0.45)
finish_bm(bm_slab,    "H17_ForegroundQinSlab", m_relief_stone, col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_frame,   "H17_GoldDragonBellFrame", m_frame_gold, col_prop, smooth=True,  uv_scale=0.75)
finish_bm(bm_scrolls, "H17_DaisScrolls",      m_scroll,       col_prop, smooth=True,  uv_scale=1.1)

# Suspended Embossed Gold Qin Bell Hanging Centered inside the Dragon Frame!
BELL_Z_BOT = Z0 + 0.98
bm_bell = bmesh.new(); uv_bell = bm_bell.loops.layers.uv.verify()
bell_prof = [
    (0.00, 0.96, 0.00), (0.06, 1.00, 0.14), (0.14, 0.90, 0.34), (0.35, 0.80, 0.96),
    (0.62, 0.72, 1.72), (0.82, 0.65, 2.28), (0.90, 0.68, 2.46), (0.96, 0.42, 2.72), (1.00, 0.08, 2.82),
]
N_BS = 48; b_rings = []
for v_uv, rad, zr in bell_prof:
    ring = []
    sw = max(0.0, 1.0 - zr / 0.72) ** 1.5
    for s in range(N_BS + 1):
        u_uv = s / N_BS; a = math.tau * u_uv
        sdz = 0.16 * sw * (0.5 + 0.5 * math.cos(4.0 * a + math.pi))
        ring.append((bm_bell.verts.new((rad*math.cos(a), DAIS_Y + rad*math.sin(a), BELL_Z_BOT + zr + sdz)), u_uv, v_uv))
    b_rings.append(ring)
for i in range(len(b_rings)-1):
    for s in range(N_BS):
        v00,u00,w00 = b_rings[i][s]; v10,u10,w10 = b_rings[i][s+1]
        v11,u11,w11 = b_rings[i+1][s+1]; v01,u01,w01 = b_rings[i+1][s]
        f = bm_bell.faces.new((v00, v10, v11, v01)); f.smooth = True
        for lp, uv_p in zip(f.loops, ((u00,w00),(u10,w10),(u11,w11),(u01,w01))): lp[uv_bell].uv = uv_p
bmesh.ops.remove_doubles(bm_bell, verts=bm_bell.verts, dist=0.002)
finish_bm(bm_bell, "H17_SuspendedQinBell", m_hero_bell, col_prop, smooth=True, auto_uv=False)

# 4 Long 3D Hollow Forged-Iron Chains descending from Vault Crown to Bell Frame Crest + Center Bell Hook!
bm_chains = bmesh.new()
for cx_o, cy_o, z_end in ((-0.52, -0.18, Z0+4.85), (0.52, -0.18, Z0+4.85), (-0.52, 0.18, Z0+4.85), (0.52, 0.18, Z0+4.85)):
    zc = 16.25; idx = 0
    while zc > z_end:
        add_hollow_chain_link(bm_chains, (cx_o, DAIS_Y + cy_o, zc), rot_z=(math.pi*0.5 if idx%2 else 0.0))
        zc -= 0.19; idx += 1
# Short suspension rod linking bell crown to center dragon crest
add_cyl_between(bm_chains, (0.0, DAIS_Y, BELL_Z_BOT + 2.78), (0.0, DAIS_Y, Z0 + 4.82), 0.055, 0.055, 10)
finish_bm(bm_chains, "H17_VaultChains", m_chain_iron, col_prop, smooth=True, uv_scale=1.2)


# ==============================================================================
# 5. FOUR STANDING FORGED-IRON FIRE BRAZIERS + RISING SMOKE + WET FLOOR
# ==============================================================================
bm_braz = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()
for bx, by, sc, en, sd in ((-6.35, 1.25, 1.05, 850.0, 501), (6.35, 1.25, 1.05, 850.0, 502),
                           (-6.55, 14.5, 0.88, 680.0, 503), (6.55, 14.5, 0.88, 680.0, 504)):
    zb = 1.05*sc; br = 0.52*sc
    for k in range(4):
        a = math.radians(45+90*k); ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braz, (bx+ca*br*0.76, by+sa*br*0.76, 0), (bx+ca*br*0.60, by+sa*br*0.60, zb-0.12*sc), 0.032*sc, 0.038*sc, 8)
        add_cyl_between(bm_braz, (bx+ca*br*0.98, by+sa*br*0.98, zb-0.06*sc), (bx+ca*br*1.12, by+sa*br*1.12, zb+0.18*sc), 0.028*sc, 0.020*sc, 8)
    add_cyl_between(bm_braz, (bx, by, zb-0.28*sc), (bx, by, zb), br*0.56, br*0.98, 20)
    rng = random.Random(sd)
    for k in range(5):
        ox, oy = rng.uniform(-0.1,0.1)*sc, rng.uniform(-0.1,0.1)*sc
        add_cyl_between(bm_fl_c, (bx+ox, by+oy, zb+0.04*sc), (bx+ox*0.4, by+oy*0.4, zb+rng.uniform(0.36,0.62)*sc), 0.08*sc, 0.008*sc, 7)
    for k in range(7):
        a = math.tau*k/7; ox, oy = math.cos(a)*0.14*sc, math.sin(a)*0.14*sc
        add_cyl_between(bm_fl_o, (bx+ox, by+oy, zb+0.02*sc), (bx+ox*0.5, by+oy*0.5, zb+rng.uniform(0.45,0.78)*sc), 0.075*sc, 0.008*sc, 7)
    ld = bpy.data.lights.new(f"Lgt_H17_Braz_{sd}", type='POINT')
    ld.color = (1.0, 0.42, 0.08); ld.energy = en; ld.shadow_soft_size = 0.30
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by, zb + 0.65*sc); col_lgt.objects.link(lo)
    bm_sm = bmesh.new(); bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
    sm_m = bpy.data.meshes.new(f"H17_Smoke_{sd}"); bm_sm.to_mesh(sm_m); bm_sm.free()
    sm_o = bpy.data.objects.new(sm_m.name, sm_m); sm_o.location = (bx, by, zb+1.85*sc)
    sm_o.scale = (0.56*sc, 0.56*sc, 1.75*sc); sm_o.data.materials.append(m_smoke); col_prop.objects.link(sm_o)

finish_bm(bm_braz, "H17_Braziers",    m_chain_iron, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_fl_c, "H17_FlamesCore",  m_fire_core,  col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_o, "H17_FlamesOuter", m_fire_outer, col_lgt,  smooth=True,  auto_uv=False)

# Wet 3D Beveled Flagstone Floor
bm_sub = bmesh.new(); add_bevel_box(bm_sub, (0, 7.0, -0.065), (20.0, 32.0, 0.12), bevel=0.0)
finish_bm(bm_sub, "H17_SubFloor", m_sub_bed, col_arch, smooth=False, auto_uv=False)
bm_fl = bmesh.new(); rng_f = random.Random(202617); yc = Y_START-0.5; ri = 0
while yc < Y_BACK + 1.0:
    rh = rng_f.uniform(0.84, 1.24); xc = -HALL_HALF_W-0.8 + (0.45 if ri%2 else 0.0)
    while xc < HALL_HALF_W + 0.8:
        sw = rng_f.uniform(0.95, 1.48); gap = rng_f.uniform(0.015, 0.028)
        cx, cy = xc+sw*0.5, yc+rh*0.5; dz = rng_f.uniform(-0.008, 0.010)
        vv = add_bevel_box(bm_fl, (cx, cy, -0.025+dz), (sw-gap, rh-gap, 0.075), bevel=0.015)
        bmesh.ops.rotate(bm_fl, cent=(cx, cy, 0.0), matrix=Matrix.Rotation(rng_f.uniform(-0.007,0.007), 3, 'X'), verts=vv)
        xc += sw
    yc += rh; ri += 1
finish_bm(bm_fl, "H17_Wet3DFlagstones", m_floor_wet, col_arch, smooth=False, uv_scale=0.38)


# ==============================================================================
# 6. CYAN VOLUMETRIC MIST, HERO LIGHTING & SYMMETRICAL 1-POINT CAMERA
# ==============================================================================
world = bpy.data.worlds.new("H17_World"); scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.008, 0.020, 0.028, 1.0); w_b.inputs["Strength"].default_value = 0.22
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

bm_vol = bmesh.new(); add_bevel_box(bm_vol, (0.0, 12.0, 10.8), (15.6, 17.5, 11.4), bevel=0.0)
vm = bpy.data.meshes.new("H17_MistVol"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm); vo.data.materials.append(make_vol_plume_mat("H17_CyanMist", (0.48, 0.90, 1.0, 1.0), density_max=0.034))
col_lgt.objects.link(vo)

for ly, lz, en in ((2.0, 13.0, 2800.0), (11.0, 13.4, 3600.0), (17.5, 12.2, 4800.0)):
    ld = bpy.data.lights.new(f"Lgt_H17_CyanBounce_{int(ly)}", type='AREA')
    ld.color = (0.40, 0.88, 1.0); ld.energy = en; ld.size = 6.5
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (0.0, ly, lz)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_volume_scatter = False; col_lgt.objects.link(lo)

# Grazing light on Side Bronze Relief Walls so the gold chariots & dragons gleam crisply!
for sx in (-1, 1):
    ld = bpy.data.lights.new(f"Lgt_H17_ReliefWall_{'L' if sx < 0 else 'R'}", type='AREA')
    ld.color = (0.58, 0.90, 0.96); ld.energy = 2400.0; ld.size = 8.0
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (sx * 1.2, 4.5, 7.2)
    lo.rotation_euler = (Vector((sx * 8.0, 5.5, 5.4)) - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_volume_scatter = False; col_lgt.objects.link(lo)

# Dedicated Key on Gold Dragon Bell Frame & Back Copper Wall Gears
ld_bk = bpy.data.lights.new("Lgt_H17_BackWallAndBellKey", type='AREA')
ld_bk.color = (0.48, 0.92, 1.0); ld_bk.energy = 7200.0; ld_bk.size = 9.0
lo_bk = bpy.data.objects.new(ld_bk.name, ld_bk); lo_bk.location = (0.0, 6.8, 9.8)
lo_bk.rotation_euler = (Vector((0.0, 15.5, 4.8)) - lo_bk.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_bk.visible_camera = False; lo_bk.visible_glossy = False; lo_bk.visible_volume_scatter = False; col_lgt.objects.link(lo_bk)

cam_data = bpy.data.cameras.new("H17_MainCam")
cam_data.lens = 17.5; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H17_MainCam", cam_data)
cam_obj.location = (0.0, -5.95, 2.30)
cam_obj.rotation_euler = (Vector((0.0, Y_BACK, 7.45)) - cam_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(cam_obj); scene.camera = cam_obj

scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
for dev in prefs.devices: dev.use = True
scene.cycles.device = 'GPU'; scene.cycles.samples = 128
scene.cycles.use_denoising = True; scene.cycles.denoiser = 'OPTIX'
scene.cycles.max_bounces = 8; scene.cycles.diffuse_bounces = 4; scene.cycles.glossy_bounces = 4
scene.cycles.volume_bounces = 1; scene.cycles.volume_step_rate = 1.2; scene.cycles.volume_max_steps = 96

scene.render.resolution_x = 1280; scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'JPEG'; scene.render.image_settings.quality = 94
scene.render.filepath = OUT_JPG

scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - High Contrast'; scene.view_settings.exposure = 0.16

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"[H17_E3] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H17_E3] Render complete -> {OUT_JPG}", flush=True)
