# -*- coding: utf-8 -*-
"""
QI-01 v39.0 TRUE 1-TO-1 AAA BUILD — H16_E2 巨型铸铜炉窟与导声管汇
Exact architectural & hero match to H16_E2_巨型铸铜炉窟与导声管汇.jpg:
  - Symmetrical 1-point perspective two-story arcaded Qin subterranean foundry basilica
  - 4 cut-out rectangular icy-cyan skylights (2 left haunch + 2 right haunch) pouring misty cyan god-rays
  - Back monumental riveted oxidized verdigris-copper machinery wall with:
      * 5 colossal flanged vertical-to-elbow verdigris-copper acoustic manifold pipes descending from vault
      * Recessed central gear bay packed with 6 real 3D spoked & toothed interlocking antique-bronze gears
      * Twin flanking tall slotted vent shafts & corner foundry tanks
  - Colossal suspended antique-gold Qin Great Bell (scalloped arched skirt, custom 2K Qin bell relief wrap,
    3D nipple bosses, dragon-scroll crown loop, 4 real 3D hollow iron suspension chains to vault crown)
  - Glowing molten-bronze circular furnace crucible directly beneath the bell + rising fiery ember/steam plume
    + stepped carved stone casting platform with glowing molten front pouring channel & ingot moulds
  - 4 riveted iron standing fire braziers with rising smoke + carved Qin foreground slab & wet mossy flagstones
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H16_E2_巨型铸铜炉窟与导声管汇_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H16_E2_巨型铸铜炉窟与导声管汇_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H16_FoundryArch")
col_prop = bpy.data.collections.new("02_H16_BellAndMachinery")
col_lgt  = bpy.data.collections.new("03_H16_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.34, val=0.22,
                  tint_col=(0.44, 0.62, 0.72, 1.0), bump_str=0.82):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28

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

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.08; hsv.inputs["Value"].default_value = val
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

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.05
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_relief_stone(name, relief_png="qin_relief_height.png", uv_scale=0.52, val=0.22):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.30

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_s = nt.nodes.new("ShaderNodeMapping"); mp_s.inputs["Scale"].default_value = (0.45, 0.45, 0.45)
    nt.links.new(tc.outputs["UV"], mp_s.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "defense_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n):
        nt.links.new(mp_s.outputs["Vector"], im.inputs["Vector"])

    mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
    img_h = nt.nodes.new("ShaderNodeTexImage")
    img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", relief_png), 'Non-Color')
    nt.links.new(mp_r.outputs["Vector"], img_h.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.08; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = (0.46, 0.60, 0.68, 1.0)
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
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.65, val=0.38, sat=0.65,
                  tint_col=(0.30, 0.82, 0.74, 1.0), metal=0.80, rough_min=0.28, rough_max=0.68, bump_str=0.72):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Specular IOR Level"].default_value = 0.52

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

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.90
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = rough_min; rm.inputs["To Max"].default_value = rough_max
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.05
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_hero_gold_bell_mat():
    """Hero Antique Embossed Gold-Bronze Great Bell using our custom 2K cylindrical qin_bell_relief_2k.png!"""
    m = bpy.data.materials.new("H16_HeroQinGreatBell")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Specular IOR Level"].default_value = 0.56

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Cylindrical UV [0..1] directly maps qin_bell_relief_2k.png!
    img_h = nt.nodes.new("ShaderNodeTexImage")
    img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", "qin_bell_relief_2k.png"), 'Non-Color')
    nt.links.new(tc.outputs["UV"], img_h.inputs["Vector"])

    mp_m = nt.nodes.new("ShaderNodeMapping"); mp_m.inputs["Scale"].default_value = (2.2, 2.2, 2.2)
    nt.links.new(tc.outputs["UV"], mp_m.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "metal_plate_02")
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    nt.links.new(mp_m.outputs["Vector"], img_r.inputs["Vector"])
    nt.links.new(mp_m.outputs["Vector"], img_n.inputs["Vector"])

    # Rich dark antique bronze recesses -> burnished warm royal Qin gold raised reliefs (NO white blowout!)
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.16; cr.color_ramp.elements[0].color = (0.048, 0.032, 0.012, 1.0)
    cr.color_ramp.elements[1].position = 0.74; cr.color_ramp.elements[1].color = (0.38, 0.25, 0.072, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.55
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80
    nt.links.new(cr.outputs["Color"], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.26; rm.inputs["To Max"].default_value = 0.56
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.45
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.65; bp.inputs["Distance"].default_value = 0.032
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_wet_foundry_floor():
    m = bpy.data.materials.new("H16_WetFoundryFloor")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.52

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

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.12; hsv.inputs["Value"].default_value = 0.092
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.44, 0.58, 0.56, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    mn = nt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 0.30; mn.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], mn.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.42; mr.inputs["From Max"].default_value = 0.68
    nt.links.new(mn.outputs["Fac"], mr.inputs["Value"])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.014, 0.032, 0.012, 1.0)
    nt.links.new(mr.outputs["Result"], mix_m.inputs["Factor"]); nt.links.new(tint.outputs[2], mix_m.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(mix_m.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.16; rm.inputs["To Max"].default_value = 0.62
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.90
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.72; bp.inputs["Distance"].default_value = 0.036
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_translucent_flame_mat(name, col_bot, col_top, strength):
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


def make_vol_plume_mat(name, col, em_col=(0, 0, 0, 1), em_str=0.0, density_max=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = col
    vol.inputs["Anisotropy"].default_value = 0.40
    vol.inputs["Emission Color"].default_value = em_col

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = 'QUADRATIC_SPHERE'
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0); mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"]); nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 2.2; noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul.inputs[0]); nt.links.new(noise.outputs["Fac"], mul.inputs[1])

    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.16; ramp.inputs["From Max"].default_value = 0.72
    ramp.inputs["To Min"].default_value = 0.0; ramp.inputs["To Max"].default_value = density_max
    nt.links.new(mul.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])

    if em_str > 0.0:
        er = nt.nodes.new("ShaderNodeMapRange")
        er.inputs["From Min"].default_value = 0.18; er.inputs["From Max"].default_value = 0.70
        er.inputs["To Min"].default_value = 0.0; er.inputs["To Max"].default_value = em_str
        nt.links.new(mul.outputs["Value"], er.inputs["Value"])
        nt.links.new(er.outputs["Result"], vol.inputs["Emission Strength"])

    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


# Instantiate Material Palette (Moody cool cyan-slate stone vs luminous oxidized copper & molten gold!)
m_arch_stone   = make_2k_stone("H16_ArchStone", "old_stone_wall", uv_scale=0.30, val=0.20,
                               tint_col=(0.34, 0.58, 0.72, 1.0), bump_str=0.68)
m_vault_stone  = make_2k_stone("H16_VaultStone", "old_stone_wall", uv_scale=0.28, val=0.20,
                               tint_col=(0.32, 0.58, 0.74, 1.0), bump_str=0.62)
m_dark_recess  = make_2k_stone("H16_DarkArcadeBack", "old_stone_wall", uv_scale=0.34, val=0.045,
                               tint_col=(0.24, 0.40, 0.50, 1.0), bump_str=0.55)
m_relief_stone = make_2k_relief_stone("H16_QinReliefStone", "qin_relief_height.png", uv_scale=0.55, val=0.20)
m_furnace_rim  = make_2k_stone("H16_FurnaceStone", "rock_face_03", uv_scale=0.45, val=0.12,
                               tint_col=(0.38, 0.50, 0.56, 1.0), bump_str=0.95)
m_floor_wet    = make_2k_wet_foundry_floor()

# Copper & Bronze Machinery
m_copper_wall  = make_2k_metal("H16_RivetedCopperWall", "green_metal_rust", uv_scale=0.42, val=0.56, sat=0.72,
                               tint_col=(0.28, 0.94, 0.86, 1.0), metal=0.76, rough_min=0.28, rough_max=0.64, bump_str=0.68)
m_copper_pipe  = make_2k_metal("H16_CopperManifoldPipe", "green_metal_rust", uv_scale=0.55, val=0.58, sat=0.72,
                               tint_col=(0.30, 0.94, 0.84, 1.0), metal=0.78, rough_min=0.22, rough_max=0.58, bump_str=0.65)
m_gear_bronze  = make_2k_metal("H16_GearBronze", "metal_plate_02", uv_scale=0.85, val=0.40, sat=0.52,
                               tint_col=(0.64, 0.72, 0.56, 1.0), metal=0.86, rough_min=0.28, rough_max=0.62, bump_str=0.72)
m_chain_iron   = make_2k_metal("H16_ForgedChainIron", "rust_coarse_01", uv_scale=1.35, val=0.12, sat=0.38,
                               tint_col=(0.46, 0.38, 0.32, 1.0), metal=0.84, rough_min=0.36, rough_max=0.76, bump_str=0.80)
m_hero_bell    = make_hero_gold_bell_mat()
m_bell_gold    = make_2k_metal("H16_BellGoldTrim", "metal_plate_02", uv_scale=1.2, val=0.42, sat=0.66,
                               tint_col=(0.86, 0.58, 0.20, 1.0), metal=0.92, rough_min=0.24, rough_max=0.50, bump_str=0.50)

# Emissives & Volumes
m_sub_bed = bpy.data.materials.new("H16_DarkSubBed")
m_sub_bed.use_nodes = True
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.006, 0.014, 0.006, 1.0)
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94

m_sky_em = bpy.data.materials.new("H16_SkyEmissive")
m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.64, 0.94, 1.0, 1.0); se.inputs["Strength"].default_value = 28.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

# Rich glowing liquid molten bronze (deep fiery orange -> golden-amber core, NO pure white blowout!)
m_molten = bpy.data.materials.new("H16_MoltenBronzePool")
m_molten.use_nodes = True
mnt = m_molten.node_tree; mnt.nodes.clear()
mo = mnt.nodes.new("ShaderNodeOutputMaterial"); me = mnt.nodes.new("ShaderNodeEmission")
me.inputs["Strength"].default_value = 16.0
mtc = mnt.nodes.new("ShaderNodeTexCoord")
mns = mnt.nodes.new("ShaderNodeTexNoise"); mns.inputs["Scale"].default_value = 3.2; mns.inputs["Detail"].default_value = 6.0
mnt.links.new(mtc.outputs["Object"], mns.inputs["Vector"])
mcr = mnt.nodes.new("ShaderNodeValToRGB")
mcr.color_ramp.elements[0].position = 0.22; mcr.color_ramp.elements[0].color = (1.0, 0.20, 0.01, 1.0)
mcr.color_ramp.elements[1].position = 0.74; mcr.color_ramp.elements[1].color = (1.0, 0.72, 0.14, 1.0)
mnt.links.new(mns.outputs["Fac"], mcr.inputs["Fac"])
mnt.links.new(mcr.outputs["Color"], me.inputs["Color"])
mnt.links.new(me.outputs["Emission"], mo.inputs["Surface"])

m_fire_core   = make_translucent_flame_mat("H16_FireCore",  (1.0, 0.72, 0.18, 1.0), (1.0, 0.28, 0.02, 1.0), 12.0)
m_fire_outer  = make_translucent_flame_mat("H16_FireOuter", (1.0, 0.36, 0.04, 1.0), (0.85, 0.10, 0.01, 1.0), 9.0)
m_smoke       = make_vol_plume_mat("H16_SmokePlume", (0.62, 0.68, 0.74, 1.0), density_max=0.26)
m_molten_haze = make_vol_plume_mat("H16_MoltenSteam", (1.0, 0.56, 0.22, 1.0), em_col=(1.0, 0.42, 0.06, 1.0), em_str=0.06, density_max=0.14)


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
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    if auto_uv:
        box_uv(mesh, scale=uv_scale)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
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


def add_cyl_between(bm, p0, p1, r0, r1=None, segs=18, cap=True):
    if r1 is None: r1 = r0
    v0 = Vector(p0); v1 = Vector(p1); dv = v1 - v0
    if dv.length < 1e-5: return []
    z_ax = dv.normalized()
    ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.92 else Vector((1, 0, 0))
    x_ax = ref.cross(z_ax).normalized(); y_ax = z_ax.cross(x_ax).normalized()
    rA, rB = [], []
    for i in range(segs):
        a = math.tau * i / segs
        d = x_ax * math.cos(a) + y_ax * math.sin(a)
        rA.append(bm.verts.new(v0 + d * r0)); rB.append(bm.verts.new(v1 + d * r1))
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((rA[i], rA[ni], rB[ni], rB[i]))
    if cap:
        bm.faces.new(list(reversed(rA))); bm.faces.new(rB)
    return rA + rB


def add_swept_tube(bm, pts, radii, segs=24):
    n = len(pts); rings = []; prev_x = None
    for idx in range(n):
        p = Vector(pts[idx])
        if idx == 0:     t = (Vector(pts[1]) - p).normalized()
        elif idx == n-1: t = (p - Vector(pts[idx - 1])).normalized()
        else:            t = (Vector(pts[idx + 1]) - Vector(pts[idx - 1])).normalized()
        if prev_x is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            x_ax = ref.cross(t).normalized()
        else:
            x_ax = prev_x - t * prev_x.dot(t)
            x_ax = x_ax.normalized() if x_ax.length > 1e-5 else Vector((1, 0, 0))
        y_ax = t.cross(x_ax).normalized(); prev_x = x_ax
        r = radii[idx]; ring = []
        for s in range(segs):
            a = math.tau * s / segs
            ring.append(bm.verts.new(p + (x_ax * math.cos(a) + y_ax * math.sin(a)) * r))
        rings.append(ring)
    for i in range(n - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][ns], rings[i+1][ns], rings[i+1][s]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])


def add_hollow_chain_link(bm, center, major_r=0.11, minor_r=0.055, wire_r=0.020, rot_z=0.0, u_segs=14, v_segs=7):
    rot_m = Matrix.Rotation(rot_z, 3, 'Z'); c = Vector(center); rings = []
    for i in range(u_segs):
        u = math.tau * i / u_segs; cu, su = math.cos(u), math.sin(u)
        lp = Vector((minor_r * cu, 0.0, major_r * su))
        nr = Vector((major_r * cu, 0.0, minor_r * su)).normalized()
        bn = Vector((0.0, 1.0, 0.0)); ring = []
        for j in range(v_segs):
            v = math.tau * j / v_segs
            ring.append(bm.verts.new(c + rot_m @ (lp + nr * (wire_r * math.cos(v)) + bn * (wire_r * math.sin(v)))))
        rings.append(ring)
    for i in range(u_segs):
        ni = (i + 1) % u_segs
        for j in range(v_segs):
            nj = (j + 1) % v_segs
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))


def add_spoked_3d_gear(bm, center, outer_r, thickness, n_teeth=24, n_spokes=6, rot_deg=0.0):
    """True 3D mechanical bronze gear in XZ plane facing -Y with teeth, outer rim, spokes & hub!"""
    cx, cy, cz = center
    rot = math.radians(rot_deg)
    # 1. Outer toothed ring (built from rim cylinder + individual 3D beveled gear teeth!)
    rim_in = outer_r * 0.78
    segs = max(n_teeth * 2, 36)
    f_out, b_out, f_in, b_in = [], [], [], []
    y0, y1 = cy - thickness * 0.5, cy + thickness * 0.5
    for i in range(segs):
        a = rot + math.tau * i / segs
        ca, sa = math.cos(a), math.sin(a)
        f_out.append(bm.verts.new((cx + outer_r * ca, y0, cz + outer_r * sa)))
        b_out.append(bm.verts.new((cx + outer_r * ca, y1, cz + outer_r * sa)))
        f_in.append( bm.verts.new((cx + rim_in * ca,  y0, cz + rim_in * sa)))
        b_in.append( bm.verts.new((cx + rim_in * ca,  y1, cz + rim_in * sa)))
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((f_in[i], f_out[i], f_out[ni], f_in[ni]))
        bm.faces.new((b_in[ni], b_out[ni], b_out[i], b_in[i]))
        bm.faces.new((f_out[i], b_out[i], b_out[ni], f_out[ni]))
        bm.faces.new((f_in[ni], b_in[ni], b_in[i], f_in[i]))

    # 2. Individual 3D gear teeth around perimeter
    tooth_h = outer_r * 0.125
    tooth_w = math.tau * outer_r / (n_teeth * 2.15)
    for ti in range(n_teeth):
        a = rot + math.tau * ti / n_teeth
        ca, sa = math.cos(a), math.sin(a)
        tx = cx + (outer_r + tooth_h * 0.45) * ca
        tz = cz + (outer_r + tooth_h * 0.45) * sa
        vv = add_bevel_box(bm, (0, 0, 0), (tooth_h, thickness * 0.92, tooth_w), bevel=0.012)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-a, 3, 'Y'), verts=vv)
        bmesh.ops.translate(bm, vec=(tx, cy, tz), verts=vv)

    # 3. Heavy Center Axle Hub + Radial Spokes!
    hub_r = outer_r * 0.24
    add_cyl_between(bm, (cx, cy - thickness * 0.72, cz), (cx, cy + thickness * 0.72, cz), hub_r, hub_r, 20)
    add_cyl_between(bm, (cx, cy - thickness * 0.92, cz), (cx, cy + thickness * 0.92, cz), hub_r * 0.52, hub_r * 0.52, 16)
    for si in range(n_spokes):
        a = rot + math.tau * si / n_spokes
        p0 = (cx + hub_r * 0.8 * math.cos(a), cy, cz + hub_r * 0.8 * math.sin(a))
        p1 = (cx + rim_in * 1.02 * math.cos(a), cy, cz + rim_in * 1.02 * math.sin(a))
        add_cyl_between(bm, p0, p1, outer_r * 0.055, outer_r * 0.048, 8)


# ==============================================================================
# ARCHITECTURAL CONSTANTS (EXACT 1-TO-1 FOUNDRY BASILICA PROPORTIONS)
# ==============================================================================
HALL_HALF_W = 8.05
Y_START     = -7.5
Y_BACK      = 20.6
Z_GALLERY   = 5.35     # Upper gallery floor cornice
Z_SPRING    = 10.65    # Semicircular barrel vault spring
VAULT_RX    = 8.05
VAULT_RZ    = 5.65     # Crown Z = 16.30m (EXACT frustum fit for ALL 4 rectangular skylights!)

# 3 Arched Bays per Side (Lower & Upper Gallery!)
ARC_BAYS = [(-2.2, 3.6, 2.35), (4.8, 10.6, 2.35), (11.8, 17.6, 2.35)]
PIER_YS  = [-2.8, 4.2, 11.2, 18.2]


def vault_pt(theta, y, r_off=0.0):
    rx = VAULT_RX + r_off
    rz = VAULT_RZ + r_off
    return Vector((rx * math.cos(theta), y, Z_SPRING + rz * math.sin(theta)))


# ==============================================================================
# 1. BARREL VAULT WITH 4 REAL CUT-OUT RECTANGULAR ICY-CYAN SKYLIGHTS (2L + 2R!)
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

th_vals = dedup([math.pi * i / 44.0 for i in range(45)] + [s[1] for s in SKYLIGHTS] + [s[2] for s in SKYLIGHTS], 0.012)
y_vals  = dedup([Y_START + (Y_BACK - Y_START) * i / 32.0 for i in range(33)] + [s[3] for s in SKYLIGHTS] + [s[4] for s in SKYLIGHTS], 0.05)

def in_sky(tm, ym):
    for _, t0, t1, y0, y1 in SKYLIGHTS:
        if t0 <= tm <= t1 and y0 <= ym <= y1:
            return True
    return False

bm_vault = bmesh.new()
vg_in, vg_out = [], []
for y in y_vals:
    ri, ro = [], []
    for th in th_vals:
        ri.append(bm_vault.verts.new(vault_pt(th, y, 0.0)))
        ro.append(bm_vault.verts.new(vault_pt(th, y, 0.72)))
    vg_in.append(ri); vg_out.append(ro)

for yi in range(len(y_vals) - 1):
    ym = 0.5 * (y_vals[yi] + y_vals[yi + 1])
    for ti in range(len(th_vals) - 1):
        tm = 0.5 * (th_vals[ti] + th_vals[ti + 1])
        if in_sky(tm, ym): continue
        bm_vault.faces.new((vg_in[yi][ti], vg_in[yi+1][ti], vg_in[yi+1][ti+1], vg_in[yi][ti+1]))
        bm_vault.faces.new((vg_out[yi][ti], vg_out[yi][ti+1], vg_out[yi+1][ti+1], vg_out[yi+1][ti]))

# Front lightproof wall behind camera
add_bevel_box(bm_vault, (0.0, Y_START - 0.5, 8.8), (HALL_HALF_W * 2.3, 1.0, 18.2), bevel=0.0)
finish_bm(bm_vault, "H16_BarrelVault", m_vault_stone, col_arch, smooth=False, uv_scale=0.30)

# Skylight shafts, glowing planes & directional cyan god-ray spots!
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
    v0 = bm_sky_gl.verts.new(vault_pt(t0, y0, r_top - 0.04)); v1 = bm_sky_gl.verts.new(vault_pt(t1, y0, r_top - 0.04))
    v2 = bm_sky_gl.verts.new(vault_pt(t1, y1, r_top - 0.04)); v3 = bm_sky_gl.verts.new(vault_pt(t0, y1, r_top - 0.04))
    bm_sky_gl.faces.new((v0, v3, v2, v1))

    # Volumetric cyan god-ray spotlight from each skylight!
    l_pos = vault_pt(0.5 * (t0 + t1), 0.5 * (y0 + y1), -0.35)
    tgt = Vector((0.0, 0.5 * (y0 + y1) + 4.8, 3.2))
    ld = bpy.data.lights.new(f"Lgt_H16_Sky_{sname}", type='SPOT')
    ld.color = (0.40, 0.88, 1.0); ld.energy = 38000.0
    ld.spot_size = math.radians(66); ld.spot_blend = 0.68; ld.shadow_soft_size = 0.85
    lo = bpy.data.objects.new(ld.name, ld); lo.location = l_pos
    lo.rotation_euler = (tgt - l_pos).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False
    col_lgt.objects.link(lo)

finish_bm(bm_sky_fr, "H16_SkylightCoffers", m_arch_stone, col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_sky_gl, "H16_SkylightGlows",   m_sky_em,     col_lgt,  smooth=False, auto_uv=False)


# ==============================================================================
# 2. TWO-STORY STONE ARCADED SIDE GALLERIES + CARVED BALUSTRADES + VAULT RIBS
# ==============================================================================
bm_side   = bmesh.new()
bm_trim   = bmesh.new()
bm_dark   = bmesh.new()
bm_relief = bmesh.new()

# Transverse barrel vault ribs + tall two-tier stepped stone piers
for py in PIER_YS:
    for i in range(36):
        ta = math.pi * i / 36; tb = math.pi * (i + 1) / 36
        for rw, rd in ((0.95, 0.22), (0.58, 0.44)):
            pts = [
                vault_pt(ta, py - rw*0.5, 0.08), vault_pt(ta, py + rw*0.5, 0.08),
                vault_pt(tb, py + rw*0.5, 0.08), vault_pt(tb, py - rw*0.5, 0.08),
                vault_pt(ta, py - rw*0.5, -rd),  vault_pt(ta, py + rw*0.5, -rd),
                vault_pt(tb, py + rw*0.5, -rd),  vault_pt(tb, py - rw*0.5, -rd),
            ]
            vv = [bm_trim.verts.new(p) for p in pts]
            bm_trim.faces.new((vv[4], vv[7], vv[6], vv[5]))
            bm_trim.faces.new((vv[0], vv[3], vv[7], vv[4]))
            bm_trim.faces.new((vv[1], vv[5], vv[6], vv[2]))

    for sx in (-1, 1):
        px = sx * (HALL_HALF_W - 0.35)
        add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.42), py, 0.32), (1.10, 1.56, 0.64), bevel=0.035)
        add_bevel_box(bm_trim, (px, py, 2.75), (0.94, 1.32, 4.30), bevel=0.03)
        add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.44), py, 5.15), (1.16, 1.60, 0.44), bevel=0.03)
        # Upper gallery pier shaft (Z = 5.35 .. 10.65)
        add_bevel_box(bm_trim, (px, py, 8.00), (0.90, 1.24, 5.20), bevel=0.03)
        add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.44), py, 10.52), (1.16, 1.56, 0.38), bevel=0.03)

# Two-story arched bays + gallery walkway cornice + carved balustrades!
for sx in (-1, 1):
    x_in = sx * HALL_HALF_W; x_out = sx * (HALL_HALF_W + 1.10)
    # Continuous horizontal gallery cornice ledge & Qin scroll frieze at Z = 5.05..5.65
    add_bevel_box(bm_trim,   (sx*(HALL_HALF_W-0.18), 0.5*(Y_START+Y_BACK), 5.25), (0.72, Y_BACK-Y_START, 0.48), bevel=0.03)
    add_bevel_box(bm_relief, (sx*(HALL_HALF_W-0.56), 0.5*(Y_START+Y_BACK), 5.25), (0.08, Y_BACK-Y_START, 0.36), bevel=0.015)
    # Upper vault spring cornice at Z = 10.55
    add_bevel_box(bm_trim,   (sx*(HALL_HALF_W-0.18), 0.5*(Y_START+Y_BACK), 10.60), (0.68, Y_BACK-Y_START, 0.40), bevel=0.03)
    # Dark outer gallery backing wall (3.2m behind arcade!)
    add_bevel_box(bm_dark, (sx*(HALL_HALF_W+3.4), 0.5*(Y_START+Y_BACK), 5.4), (0.4, Y_BACK-Y_START+2.0, 11.4), bevel=0.0)
    add_bevel_box(bm_dark, (sx*(HALL_HALF_W+1.8), 0.5*(Y_START+Y_BACK), 5.35), (3.4, Y_BACK-Y_START+1.0, 0.35), bevel=0.0)
    add_bevel_box(bm_dark, (sx*(HALL_HALF_W+1.8), 0.5*(Y_START+Y_BACK), 10.65), (3.4, Y_BACK-Y_START+1.0, 0.35), bevel=0.0)

    # Solid wall dividers between bays
    for ya, yb in ((Y_START, ARC_BAYS[0][0]), (ARC_BAYS[0][1], ARC_BAYS[1][0]), (ARC_BAYS[1][1], ARC_BAYS[2][0]), (ARC_BAYS[2][1], Y_BACK)):
        add_bevel_box(bm_side, (sx*(HALL_HALF_W+0.55), 0.5*(ya+yb), 5.35), (1.10, yb-ya, 10.8), bevel=0.02)

    for y0, y1, ar in ARC_BAYS:
        yc = 0.5 * (y0 + y1)
        jw = 0.5 * (y1 - y0) - ar
        if jw > 0.02:
            for jy in (y0 + jw*0.5, y1 - jw*0.5):
                add_bevel_box(bm_side, (sx*(HALL_HALF_W+0.55), jy, 5.35), (1.10, jw, 10.8), bevel=0.02)

        # Build BOTH Lower Arch (spring Z=2.55 -> top 5.10) AND Upper Gallery Arch (spring Z=7.95 -> top 10.45)!
        for spr_z, top_z in ((2.55, 5.20), (7.95, 10.60)):
            n_a = 16
            for k in range(n_a):
                a0 = math.pi * k / n_a; a1 = math.pi * (k + 1) / n_a
                ya0, za0 = yc + ar * math.cos(a0), spr_z + ar * math.sin(a0)
                ya1, za1 = yc + ar * math.cos(a1), spr_z + ar * math.sin(a1)
                vi0 = bm_side.verts.new((x_in, ya0, za0)); vi1 = bm_side.verts.new((x_in, ya1, za1))
                vt1 = bm_side.verts.new((x_in, ya1, top_z)); vt0 = bm_side.verts.new((x_in, ya0, top_z))
                vo0 = bm_side.verts.new((x_out, ya0, za0)); vo1 = bm_side.verts.new((x_out, ya1, za1))
                vot1 = bm_side.verts.new((x_out, ya1, top_z)); vot0 = bm_side.verts.new((x_out, ya0, top_z))
                if sx > 0:
                    bm_side.faces.new((vi0, vi1, vt1, vt0)); bm_side.faces.new((vo0, vot0, vot1, vo1)); bm_side.faces.new((vi0, vo0, vo1, vi1))
                else:
                    bm_side.faces.new((vi0, vt0, vt1, vi1)); bm_side.faces.new((vo0, vo1, vot1, vot0)); bm_side.faces.new((vi0, vi1, vo1, vo0))
                # Molded stone archivolt trim around each arch!
                add_cyl_between(bm_trim, (sx*(HALL_HALF_W-0.12), ya0, za0), (sx*(HALL_HALF_W-0.12), ya1, za1), 0.16, 0.16, 8)

        # Upper Gallery Stone Balustrade Rail & Square Posts (Z = 5.45 .. 6.55) across each bay!
        bx_r = sx * (HALL_HALF_W - 0.10)
        add_bevel_box(bm_trim, (bx_r, yc, 6.45), (0.30, ar * 2.0 + 0.1, 0.18), bevel=0.025)
        add_bevel_box(bm_trim, (bx_r, yc, 5.56), (0.28, ar * 2.0 + 0.1, 0.16), bevel=0.02)
        for bi in range(6):
            by_p = (yc - ar + 0.35) + (2.0 * ar - 0.70) * bi / 5.0
            add_bevel_box(bm_trim, (bx_r, by_p, 6.00), (0.18, 0.20, 0.80), bevel=0.02)

finish_bm(bm_side,   "H16_ArcadeWalls",       m_arch_stone,   col_arch, smooth=False, uv_scale=0.32)
finish_bm(bm_trim,   "H16_PiersRibsBalustrade", m_arch_stone, col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_dark,   "H16_DarkGalleryRecess", m_dark_recess,  col_arch, smooth=False, uv_scale=0.34)
finish_bm(bm_relief, "H16_GalleryQinFrieze",  m_relief_stone, col_arch, smooth=False, uv_scale=0.55)


# ==============================================================================
# 3. SIGNATURE HERO 1 — BACK RIVETED COPPER WALL + 5 GIANT PIPES + 6 3D GEARS!
# ==============================================================================
bm_cwall  = bmesh.new()
bm_cframe = bmesh.new()
bm_pipes  = bmesh.new()
bm_gears  = bmesh.new()

# Back wall has a central recessed gear pit (X=-4.1..+4.1, Z=0.6..9.6) & twin tall recessed slot vents (X=±5.3)!
# Build riveted copper armor panels surrounding the gear pit & vents
add_bevel_box(bm_cwall, ( 0.0, Y_BACK + 0.30, 13.6), (16.4, 0.60, 8.0), bevel=0.02)  # Upper panel above gear bay (Z=9.6..17.6)
add_bevel_box(bm_cwall, ( 0.0, Y_BACK + 0.30,  0.35), (16.4, 0.60, 0.70), bevel=0.02) # Bottom sill
for sx in (-1, 1):
    # Inner panel between gear pit (4.1) and vertical vent slot (5.0..6.0)
    add_bevel_box(bm_cwall, (sx * 4.55, Y_BACK + 0.30, 5.10), (0.90, 0.60, 9.0), bevel=0.02)
    # Outer panel from vent slot (6.0) to side wall (8.2)
    add_bevel_box(bm_cwall, (sx * 7.10, Y_BACK + 0.30, 5.10), (2.20, 0.60, 9.0), bevel=0.02)
    # Recessed dark vertical slot vent backing + horizontal louvers
    add_bevel_box(bm_cframe, (sx * 5.50, Y_BACK + 1.05, 5.10), (1.10, 0.30, 9.2), bevel=0.0)
    for vz in (2.8, 5.2, 7.6):
        add_bevel_box(bm_cframe, (sx * 5.50, Y_BACK + 0.15, vz), (1.05, 0.22, 0.24), bevel=0.02)

# Recessed dark backing wall inside central gear pit (Y = Y_BACK + 2.4)
add_bevel_box(bm_cframe, (0.0, Y_BACK + 2.55, 5.10), (8.8, 0.50, 9.6), bevel=0.0)

# Raised Riveted Seam Grid Strips + 3D Rivets across the entire Copper Wall!
for gz in (1.2, 3.6, 6.0, 8.4, 9.65, 11.4, 13.2, 15.0):
    if gz < 9.6:
        for sx in (-1, 1):
            add_bevel_box(bm_cframe, (sx * 7.05, Y_BACK - 0.02, gz), (2.15, 0.08, 0.12), bevel=0.012)
    else:
        add_bevel_box(bm_cframe, (0.0, Y_BACK - 0.02, gz), (16.0, 0.08, 0.12), bevel=0.012)
for gx in (-7.2, -6.05, -4.95, -4.10, -2.05, 0.0, 2.05, 4.10, 4.95, 6.05, 7.2):
    z_bot = 0.6 if abs(gx) >= 4.05 else 9.6
    h_st = 16.5 - z_bot
    add_bevel_box(bm_cframe, (gx, Y_BACK - 0.02, z_bot + h_st * 0.5), (0.12, 0.08, h_st), bevel=0.012)
    # 3D rivet studs along vertical seams!
    z_rv = z_bot + 0.45
    while z_rv < 15.2:
        ret = bmesh.ops.create_icosphere(bm_cframe, subdivisions=1, radius=0.042)
        bmesh.ops.translate(bm_cframe, vec=(gx, Y_BACK - 0.08, z_rv), verts=ret["verts"])
        z_rv += 0.68

# --- 5 COLOSSAL FLANGED VERDIGRIS-COPPER ACOUSTIC MANIFOLD PIPES (TOP CENTER!) ---
PIPE_XS = [-3.05, -1.52, 0.0, 1.52, 3.05]
for idx, px in enumerate(PIPE_XS):
    # Outer pipes bend slightly lower/wider like the reference organ-manifold!
    elbow_z = 11.15 - abs(idx - 2) * 0.22
    pipe_r  = 0.52 if idx == 2 else 0.46
    pts = [
        (px, Y_BACK - 1.35, 17.60),
        (px, Y_BACK - 1.35, 15.40),
        (px, Y_BACK - 1.35, 13.20),
        (px, Y_BACK - 1.35, elbow_z + 0.85),
        (px, Y_BACK - 1.22, elbow_z + 0.25),
        (px, Y_BACK - 0.82, elbow_z - 0.18),
        (px, Y_BACK - 0.15, elbow_z - 0.30),
        (px, Y_BACK + 0.45, elbow_z - 0.30),
    ]
    add_swept_tube(bm_pipes, pts, [pipe_r] * len(pts), segs=26)
    # Heavy bolted collar flanges along each giant pipe!
    for fz in (15.5, 13.4, elbow_z + 0.85):
        add_cyl_between(bm_cframe, (px, Y_BACK - 1.35, fz - 0.12), (px, Y_BACK - 1.35, fz + 0.12), pipe_r * 1.22, pipe_r * 1.22, 26)
    # Wall entry flange ring
    add_cyl_between(bm_cframe, (px, Y_BACK - 0.12, elbow_z - 0.30), (px, Y_BACK + 0.10, elbow_z - 0.30), pipe_r * 1.26, pipe_r * 1.26, 24)

# --- 6 MASSIVE INTERLOCKING 3D SPOKED & TOOTHED BRONZE GEARS INSIDE GEAR BAY! ---
GEARS = [
    # (center_xyz, outer_r, thickness, n_teeth, n_spokes, rot_deg)
    (( 0.00, Y_BACK + 1.65, 3.60), 2.55, 0.34, 32, 8, 12.0),  # Giant central lower main gear
    ((-2.55, Y_BACK + 1.15, 5.45), 1.38, 0.28, 22, 6, 25.0),  # Mid-left hero spoked gear (clearly visible left of bell!)
    (( 2.42, Y_BACK + 1.25, 6.85), 1.68, 0.30, 26, 6,  8.0),  # Upper-right hero spoked gear (clearly visible right of bell!)
    ((-1.65, Y_BACK + 1.75, 7.65), 1.52, 0.28, 24, 6, 40.0),  # Upper-left interlocking gear
    (( 1.85, Y_BACK + 1.80, 4.35), 1.22, 0.26, 20, 5, 18.0),  # Lower-right gear
    ((-0.15, Y_BACK + 1.95, 7.20), 1.35, 0.26, 22, 6,  0.0),  # Center-top idler gear behind bell
]
for gc, gr, gt, nt_g, ns_g, rdg in GEARS:
    add_spoked_3d_gear(bm_gears, gc, gr, gt, n_teeth=nt_g, n_spokes=ns_g, rot_deg=rdg)

# Flanking Foundry Cylindrical Crucible Tanks at far-left & far-right corners of copper wall!
for sx in (-1, 1):
    add_cyl_between(bm_pipes, (sx * 6.85, Y_BACK - 0.85, 0.0), (sx * 6.85, Y_BACK - 0.85, 2.35), 0.56, 0.50, 22)
    add_cyl_between(bm_cframe, (sx * 6.85, Y_BACK - 0.85, 2.35), (sx * 6.85, Y_BACK - 0.85, 2.65), 0.48, 0.22, 22)
    add_cyl_between(bm_pipes, (sx * 7.45, Y_BACK - 1.55, 0.0), (sx * 7.45, Y_BACK - 1.55, 1.75), 0.42, 0.38, 20)

finish_bm(bm_cwall,  "H16_RivetedCopperWall", m_copper_wall, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_cframe, "H16_CopperSeamsFlanges", m_chain_iron, col_arch, smooth=False, uv_scale=0.65)
finish_bm(bm_pipes,  "H16_CopperManifoldPipes", m_copper_pipe, col_prop, smooth=True, uv_scale=0.45)
finish_bm(bm_gears,  "H16_Interlocking3DGears", m_gear_bronze, col_prop, smooth=False, uv_scale=0.60)


# ==============================================================================
# 4. SIGNATURE HERO 2 — COLOSSAL SUSPENDED EMBOSSED QIN GREAT BELL + 4 CHAINS!
# ==============================================================================
BELL_X, BELL_Y = 0.0, 11.4
BELL_Z_BOT = 3.15
BELL_H     = 4.85  # Crown loop up to Z ~ 8.7m

# Build Authentic Archaic Qin Scalloped-Skirt Great Bell with Exact Cylindrical 0..1 UVs!
bm_bell = bmesh.new()
uv_bell = bm_bell.loops.layers.uv.verify()

# Bell profile (t in 0..1 from scalloped mouth lip up to domed shoulder crown):
bell_prof = [
    (0.00, 1.66, 0.00),  # Outer scalloped lower flare edge
    (0.05, 1.72, 0.22),  # Thick beveled mouth lip
    (0.11, 1.56, 0.50),  # Inward waist step
    (0.16, 1.48, 0.72),  # Lower ornamental band
    (0.32, 1.38, 1.48),  # Mid belly taper
    (0.55, 1.26, 2.55),  # Upper belly taper
    (0.76, 1.14, 3.55),  # Upper shoulder
    (0.86, 1.18, 3.85),  # Raised shoulder collar molding
    (0.92, 0.96, 4.18),  # Domed crown curve
    (0.97, 0.56, 4.42),  # Crown top
    (1.00, 0.12, 4.50),  # Center finial
]
# Add inner hollow bell cavity rings so the molten orange firelight illuminates the INSIDE of the bell!!
bell_inner = [
    (0.00, 1.52, 0.06),
    (0.12, 1.34, 0.55),
    (0.50, 1.10, 2.40),
    (0.88, 0.82, 3.95),
    (0.96, 0.10, 4.15),
]
full_prof = list(reversed(bell_inner)) + bell_prof

N_BSEG = 56
b_rings = []
for pi, (v_uv, rad, z_rel) in enumerate(full_prof):
    ring = []
    # Scalloped Qin bell mouth wave (strongest at z_rel = 0, fades to 0 by z_rel = 1.1m!)
    scallop_w = max(0.0, 1.0 - z_rel / 1.15) ** 1.6
    for s in range(N_BSEG + 1):
        u_uv = s / N_BSEG
        ang = math.tau * u_uv
        # 4-lobed classical scalloped skirt (higher arch at front -Y and back +Y, hanging lower corners!)
        scallop_dz = 0.28 * scallop_w * (0.5 + 0.5 * math.cos(4.0 * ang + math.pi))
        vx = BELL_X + rad * math.cos(ang)
        vy = BELL_Y + rad * math.sin(ang)
        vz = BELL_Z_BOT + z_rel + scallop_dz
        ring.append((bm_bell.verts.new((vx, vy, vz)), u_uv, v_uv))
    b_rings.append(ring)

for i in range(len(b_rings) - 1):
    for s in range(N_BSEG):
        v00, u00, w00 = b_rings[i][s]
        v10, u10, w10 = b_rings[i][s + 1]
        v11, u11, w11 = b_rings[i + 1][s + 1]
        v01, u01, w01 = b_rings[i + 1][s]
        f = bm_bell.faces.new((v00, v10, v11, v01))
        f.smooth = True
        uvs = [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]
        for loop, uv_p in zip(f.loops, uvs):
            loop[uv_bell].uv = uv_p

bmesh.ops.remove_doubles(bm_bell, verts=bm_bell.verts, dist=0.002)
finish_bm(bm_bell, "H16_HeroQinGreatBell", m_hero_bell, col_prop, smooth=True, auto_uv=False)

# 3D Ornate Gold Bell Trim: Raised Horizontal Chord Bands, 3D Nipple Bosses (乳钉) & Crown Dragon Loop!
bm_btrim = bmesh.new()
for rz, rr in ((0.72, 1.50), (1.72, 1.38), (3.55, 1.17), (3.85, 1.21)):
    for s in range(36):
        a0 = math.tau * s / 36; a1 = math.tau * (s + 1) / 36
        add_cyl_between(bm_btrim, (BELL_X + rr*math.cos(a0), BELL_Y + rr*math.sin(a0), BELL_Z_BOT + rz),
                        (BELL_X + rr*math.cos(a1), BELL_Y + rr*math.sin(a1), BELL_Z_BOT + rz), 0.048, 0.048, 8)
# 3 rows of 3D conical Qin bell nipple bosses (枚) around upper bell register!
for row_z, row_r in ((2.65, 1.26), (3.05, 1.21), (3.42, 1.16)):
    for k in range(18):
        a = math.tau * k / 18.0
        p0 = (BELL_X + row_r * math.cos(a), BELL_Y + row_r * math.sin(a), BELL_Z_BOT + row_z)
        p1 = (BELL_X + (row_r + 0.11) * math.cos(a), BELL_Y + (row_r + 0.11) * math.sin(a), BELL_Z_BOT + row_z)
        add_cyl_between(bm_btrim, p0, p1, 0.055, 0.025, 8)

# Heavy Crown Suspension Dragon-Loop Bridge & 4 Shackle Lugs on top of bell (Z = BELL_Z_BOT + 4.45 .. 5.25)
z_cr = BELL_Z_BOT + 4.45
add_bevel_box(bm_btrim, (BELL_X, BELL_Y, z_cr + 0.35), (1.35, 0.42, 0.65), bevel=0.05)
add_cyl_between(bm_btrim, (BELL_X - 0.55, BELL_Y, z_cr + 0.65), (BELL_X + 0.55, BELL_Y, z_cr + 0.65), 0.18, 0.18, 16)
finish_bm(bm_btrim, "H16_GreatBellGoldTrim", m_bell_gold, col_prop, smooth=True, uv_scale=1.1)

# 4 Heavy Vertical 3D Hollow Forged-Iron Chains suspending the Great Bell from the Vault Crown!
bm_chains = bmesh.new()
for cx_off, cy_off in ((-0.52, -0.22), (0.52, -0.22), (-0.52, 0.22), (0.52, 0.22)):
    z_cur = 17.05
    idx = 0
    while z_cur > z_cr + 0.55:
        add_hollow_chain_link(bm_chains, (BELL_X + cx_off, BELL_Y + cy_off, z_cur),
                              major_r=0.13, minor_r=0.065, wire_r=0.024, rot_z=(math.pi*0.5 if idx % 2 else 0.0))
        z_cur -= 0.195
        idx += 1
finish_bm(bm_chains, "H16_BellSuspensionChains", m_chain_iron, col_prop, smooth=True, uv_scale=1.2)


# ==============================================================================
# 5. SIGNATURE HERO 3 — GLOWING MOLTEN BRONZE CASTING FURNACE, CHANNEL & MOULDS!
# ==============================================================================
bm_furn  = bmesh.new()
bm_molt  = bmesh.new()
bm_slab  = bmesh.new()

# Stepped Square Stone Casting Platform framing the furnace (split down center X=0 by molten pouring trench!)
for sx in (-1, 1):
    # Left & right halves of stepped platform leaving 0.56m wide central pouring trench!
    add_bevel_box(bm_furn, (sx * 3.15, 10.6, 0.12), (5.75, 9.8, 0.24), bevel=0.03)
    add_bevel_box(bm_furn, (sx * 2.85, 11.1, 0.28), (4.85, 8.2, 0.14), bevel=0.025)
    # Stepped rectangular foundry ingot casting moulds flanking the furnace rim!
    add_bevel_box(bm_furn, (sx * 3.45,  8.65, 0.55), (1.75, 1.35, 0.50), bevel=0.035)
    add_bevel_box(bm_furn, (sx * 3.25, 12.95, 0.52), (1.65, 1.30, 0.44), bevel=0.035)

# Heavy Circular Beveled Stone Furnace Crucible Collar around Molten Pool (center = BELL_X, BELL_Y!)
n_fc = 36
r_in, r_out, z_rim = 1.92, 2.75, 0.86
for k in range(n_fc):
    a0 = math.tau * k / n_fc; a1 = math.tau * (k + 1) / n_fc
    p00 = (BELL_X + r_in*math.cos(a0),  BELL_Y + r_in*math.sin(a0),  0.18)
    p10 = (BELL_X + r_out*math.cos(a0), BELL_Y + r_out*math.sin(a0), 0.18)
    p11 = (BELL_X + r_out*0.92*math.cos(a0), BELL_Y + r_out*0.92*math.sin(a0), z_rim)
    p01 = (BELL_X + r_in*math.cos(a0),  BELL_Y + r_in*math.sin(a0),  z_rim)
    q00 = (BELL_X + r_in*math.cos(a1),  BELL_Y + r_in*math.sin(a1),  0.18)
    q10 = (BELL_X + r_out*math.cos(a1), BELL_Y + r_out*math.sin(a1), 0.18)
    q11 = (BELL_X + r_out*0.92*math.cos(a1), BELL_Y + r_out*0.92*math.sin(a1), z_rim)
    q01 = (BELL_X + r_in*math.cos(a1),  BELL_Y + r_in*math.sin(a1),  z_rim)
    vv = [bm_furn.verts.new(p) for p in (p00, p10, p11, p01, q00, q10, q11, q01)]
    bm_furn.faces.new((vv[1], vv[5], vv[6], vv[2]))  # Outer bevel slope
    bm_furn.faces.new((vv[2], vv[6], vv[7], vv[3]))  # Top rim
    bm_furn.faces.new((vv[3], vv[7], vv[4], vv[0]))  # Inner crucible wall

# Blazing Molten Bronze Liquid Surface inside Circular Crucible + Glowing Front Pouring Channel!
add_cyl_between(bm_molt, (BELL_X, BELL_Y, 0.62), (BELL_X, BELL_Y, 0.72), r_in + 0.05, r_in + 0.05, 32)
add_bevel_box(bm_molt, (0.0, 6.85, 0.14), (0.48, 5.4, 0.10), bevel=0.01)

# Foreground Center Carved Qin Dragon-Relief Ceremonial Floor Slab (EXACT reference detail at bottom center!)
add_bevel_box(bm_slab, (0.0, 1.45, 0.06), (5.80, 5.20, 0.12), bevel=0.025)
add_bevel_box(bm_furn, (-3.05, 1.45, 0.08), (0.36, 5.50, 0.16), bevel=0.02)
add_bevel_box(bm_furn, ( 3.05, 1.45, 0.08), (0.36, 5.50, 0.16), bevel=0.02)

finish_bm(bm_furn, "H16_FurnacePlatformAndMoulds", m_furnace_rim,  col_arch, smooth=False, uv_scale=0.45)
finish_bm(bm_slab, "H16_ForegroundCarvedFloorSlab", m_relief_stone, col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_molt, "H16_MoltenBronzeLiquid",       m_molten,       col_lgt,  smooth=True,  auto_uv=False)

# Rising Wispy Orange-Gold Molten Vapor ascending directly from Crucible Surface (NOT a floating ball!)
bm_mh = bmesh.new()
bmesh.ops.create_icosphere(bm_mh, subdivisions=3, radius=1.0)
mh_mesh = bpy.data.meshes.new("H16_MoltenFurnacePlume")
bm_mh.to_mesh(mh_mesh); bm_mh.free()
mh_obj = bpy.data.objects.new(mh_mesh.name, mh_mesh)
mh_obj.location = (BELL_X, BELL_Y, 1.95)
mh_obj.scale = (2.65, 2.65, 2.35)
mh_obj.data.materials.append(m_molten_haze)
col_prop.objects.link(mh_obj)

# Controlled Molten Bronze Upward Furnace Lighting (warm glow on bell underside & lower gears WITHOUT clipping bell white!)
ld_f1 = bpy.data.lights.new("Lgt_H16_MoltenUpGlow", type='AREA')
ld_f1.color = (1.0, 0.38, 0.04); ld_f1.energy = 5600.0; ld_f1.size = 3.2
lo_f1 = bpy.data.objects.new(ld_f1.name, ld_f1); lo_f1.location = (BELL_X, BELL_Y, 1.05)
lo_f1.rotation_euler = (math.radians(180), 0.0, 0.0)
lo_f1.visible_camera = False
col_lgt.objects.link(lo_f1)

ld_f2 = bpy.data.lights.new("Lgt_H16_MoltenOmni", type='POINT')
ld_f2.color = (1.0, 0.36, 0.04); ld_f2.energy = 2600.0; ld_f2.shadow_soft_size = 0.85
lo_f2 = bpy.data.objects.new(ld_f2.name, ld_f2); lo_f2.location = (BELL_X, BELL_Y - 0.6, 2.10)
col_lgt.objects.link(lo_f2)

ld_ch = bpy.data.lights.new("Lgt_H16_ChannelGlow", type='AREA')
ld_ch.color = (1.0, 0.36, 0.04); ld_ch.energy = 420.0; ld_ch.shape = 'RECTANGLE'; ld_ch.size = 0.45; ld_ch.size_y = 4.5
lo_ch = bpy.data.objects.new(ld_ch.name, ld_ch); lo_ch.location = (0.0, 6.8, 0.32)
lo_ch.rotation_euler = (math.radians(180), 0.0, 0.0); lo_ch.visible_camera = False
col_lgt.objects.link(lo_ch)


# ==============================================================================
# 6. FOUR STANDING FORGED-IRON FIRE BRAZIERS WITH RISING SMOKE PLUMES
# ==============================================================================
bm_braz = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()

def add_brazier(x, y, scale=1.0, en=1250.0, seed=400):
    zb = 1.05 * scale; br = 0.52 * scale
    for k in range(4):
        a = math.radians(45 + 90 * k); ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braz, (x+ca*br*0.76, y+sa*br*0.76, 0.0), (x+ca*br*0.60, y+sa*br*0.60, zb-0.12*scale), 0.032*scale, 0.038*scale, 8)
        add_cyl_between(bm_braz, (x+ca*br*0.98, y+sa*br*0.98, zb-0.06*scale), (x+ca*br*1.12, y+sa*br*1.12, zb+0.18*scale), 0.028*scale, 0.020*scale, 8)
    add_cyl_between(bm_braz, (x, y, zb-0.28*scale), (x, y, zb), br*0.56, br*0.98, 20)
    add_cyl_between(bm_braz, (x, y, zb-0.03*scale), (x, y, zb+0.07*scale), br*1.04, br*1.06, 20)
    rng = random.Random(seed)
    for k in range(5):
        ox, oy = rng.uniform(-0.10, 0.10)*scale, rng.uniform(-0.10, 0.10)*scale
        add_cyl_between(bm_fl_c, (x+ox, y+oy, zb+0.04*scale), (x+ox*0.4, y+oy*0.4, zb+rng.uniform(0.36, 0.62)*scale), 0.08*scale, 0.008*scale, 7)
    for k in range(7):
        a = math.tau * k / 7.0; ox, oy = math.cos(a)*0.14*scale, math.sin(a)*0.14*scale
        add_cyl_between(bm_fl_o, (x+ox, y+oy, zb+0.02*scale), (x+ox*0.5, y+oy*0.5, zb+rng.uniform(0.45, 0.78)*scale), 0.075*scale, 0.008*scale, 7)
    ld = bpy.data.lights.new(f"Lgt_H16_Braz_{seed}", type='POINT')
    ld.color = (1.0, 0.42, 0.08); ld.energy = en; ld.shadow_soft_size = 0.30
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y, zb + 0.65 * scale)
    col_lgt.objects.link(lo)
    bm_sm = bmesh.new(); bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
    sm_m = bpy.data.meshes.new(f"H16_Smoke_{seed}"); bm_sm.to_mesh(sm_m); bm_sm.free()
    sm_o = bpy.data.objects.new(sm_m.name, sm_m); sm_o.location = (x, y, zb + 1.85*scale)
    sm_o.scale = (0.58*scale, 0.58*scale, 1.75*scale); sm_o.data.materials.append(m_smoke)
    col_prop.objects.link(sm_o)

for bx, by, bs, ben, bsd in (
    (-6.35,  1.25, 1.04, 880.0, 401),
    ( 6.35,  1.25, 1.04, 880.0, 402),
    (-6.55, 14.50, 0.88, 720.0, 403),
    ( 6.55, 14.50, 0.88, 720.0, 404),
):
    add_brazier(bx, by, bs, ben, bsd)

finish_bm(bm_braz, "H16_StandingBraziers", m_chain_iron, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_fl_c, "H16_FlamesCore",       m_fire_core,  col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_o, "H16_FlamesOuter",      m_fire_outer, col_lgt,  smooth=True,  auto_uv=False)


# ==============================================================================
# 7. WET MOSSY 3D BEVELED FLAGSTONE FLOOR
# ==============================================================================
bm_sub = bmesh.new()
add_bevel_box(bm_sub, (0.0, 7.0, -0.065), (20.0, 32.0, 0.12), bevel=0.0)
finish_bm(bm_sub, "H16_DarkSubFloor", m_sub_bed, col_arch, smooth=False, auto_uv=False)

bm_fl = bmesh.new()
rng_f = random.Random(202616)
y_cur = Y_START - 0.5; ri = 0
while y_cur < Y_BACK + 1.0:
    rh = rng_f.uniform(0.84, 1.24)
    x_cur = -HALL_HALF_W - 0.8 + (0.45 if ri % 2 else 0.0)
    while x_cur < HALL_HALF_W + 0.8:
        sw = rng_f.uniform(0.95, 1.48); gap = rng_f.uniform(0.015, 0.028)
        cx, cy = x_cur + sw*0.5, y_cur + rh*0.5; dz = rng_f.uniform(-0.008, 0.010)
        vv = add_bevel_box(bm_fl, (cx, cy, -0.025 + dz), (sw-gap, rh-gap, 0.075), bevel=0.015)
        bmesh.ops.rotate(bm_fl, cent=(cx, cy, 0.0), matrix=Matrix.Rotation(rng_f.uniform(-0.007, 0.007), 3, 'X'), verts=vv)
        x_cur += sw
    y_cur += rh; ri += 1
finish_bm(bm_fl, "H16_WetFoundry3DFlagstones", m_floor_wet, col_arch, smooth=False, uv_scale=0.38)


# ==============================================================================
# 8. VOLUMETRIC CYAN SKYLIGHT MIST, BELL RIM LIGHT & SYMMETRICAL 1-POINT CAMERA
# ==============================================================================
world = bpy.data.worlds.new("H16_World")
scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.008, 0.020, 0.028, 1.0); w_b.inputs["Strength"].default_value = 0.22
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

# Localized wispy cyan mist under upper skylights & pipes (luminous teal god-rays!)
bm_vol = bmesh.new()
add_bevel_box(bm_vol, (0.0, 12.2, 11.0), (15.6, 17.0, 11.2), bevel=0.0)
vm = bpy.data.meshes.new("H16_MistVolume"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm)
m_mist = make_vol_plume_mat("H16_CyanMist", (0.48, 0.90, 1.0, 1.0), density_max=0.036)
vo.data.materials.append(m_mist); col_lgt.objects.link(vo)

# Crisp cyan ambient skylight bounce illuminating vault, galleries, copper wall & 5 giant pipes!
for ly, lz, en in ((2.0, 13.0, 2600.0), (11.5, 13.4, 3400.0), (17.5, 12.2, 4600.0)):
    ld = bpy.data.lights.new(f"Lgt_H16_CyanBounce_{int(ly)}", type='AREA')
    ld.color = (0.38, 0.88, 1.0); ld.energy = en; ld.size = 6.5
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (0.0, ly, lz)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_volume_scatter = False
    col_lgt.objects.link(lo)

# Subtle sculpted rim lights on Great Bell so 2K Qin reliefs pop in burnished gold (NO overexposure!)
for sx, en_b, col_b in ((-1, 460.0, (0.56, 0.88, 1.0)), (1, 460.0, (0.56, 0.88, 1.0))):
    ld = bpy.data.lights.new(f"Lgt_H16_BellRim_{'L' if sx < 0 else 'R'}", type='AREA')
    ld.color = col_b; ld.energy = en_b; ld.size = 2.8
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (sx * 4.5, 7.2, 7.5)
    lo.rotation_euler = (Vector((BELL_X, BELL_Y, 5.5)) - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False; lo.visible_volume_scatter = False
    col_lgt.objects.link(lo)

# Dedicated Front Key on Back Copper Wall & Gears so the giant spoked bronze gears & riveted copper shine!
ld_bk = bpy.data.lights.new("Lgt_H16_CopperWallKey", type='AREA')
ld_bk.color = (0.42, 0.92, 1.0); ld_bk.energy = 8800.0; ld_bk.size = 10.0
lo_bk = bpy.data.objects.new(ld_bk.name, ld_bk); lo_bk.location = (0.0, 12.5, 12.0)
lo_bk.rotation_euler = (Vector((0.0, Y_BACK, 9.2)) - lo_bk.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_bk.visible_camera = False; lo_bk.visible_glossy = False; lo_bk.visible_volume_scatter = False
col_lgt.objects.link(lo_bk)

# Symmetrical 1-Point Perspective Cinematic Camera
cam_data = bpy.data.cameras.new("H16_MainCam")
cam_data.lens = 17.5
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H16_MainCam", cam_data)
cam_obj.location = (0.0, -5.95, 2.30)
look_dir = (Vector((0.0, Y_BACK, 7.55)) - cam_obj.location).normalized()
cam_obj.rotation_euler = look_dir.to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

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

scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = 0.12

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"[H16_E2] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H16_E2] Render complete -> {OUT_JPG}", flush=True)
