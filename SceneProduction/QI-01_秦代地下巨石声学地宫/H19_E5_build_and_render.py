# -*- coding: utf-8 -*-
"""
QI-01 v42.0 TRUE 1-TO-1 AAA BUILD — H19_E5 东翼铜车车辙甬道
Exact architectural & hero match to H19_E5_东翼铜车车辙甬道.jpg:
  - Symmetrical 1-point perspective monumental barrel-vaulted Qin bronze-chariot stone tunnel
  - 8 REAL cut-out grated icy-cyan haunch skylights (4 receding left + 4 receding right!) pouring luminous
    misty cyan-blue volumetric god-rays symmetrically down the long hall
  - Left & Right arcaded stone walls (4 semicircular stone arches per side) with carved Qin relief pilasters,
    transverse vault ribs & curved flanged oxidized verdigris-copper wall pipes at upper pier level
  - Signature Hero 1: Twin Deep Carved Stone Bronze-Chariot Wheel Rut Tracks running dead-straight from
    foreground all the way into the blazing fiery orange-gold Far Central Arched Furnace Tunnel!
  - Signature Hero 2: 4 Giant Ornate Spoked Antique-Gold Bronze Chariot Wheels leaning against left & right
    piers, paired with heavy carved cylindrical stone roller drums & coiled heaps of 3D iron anchor chains
  - 4 standing forged-iron fire braziers with rising smoke + wet mossy 3D beveled flagstones reflecting
    both the fiery far furnace archway and the twin side braziers!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H19_E5_东翼铜车车辙甬道_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H19_E5_东翼铜车车辙甬道_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H19_TunnelArch")
col_prop = bpy.data.collections.new("02_H19_ChariotWheelsProps")
col_lgt  = bpy.data.collections.new("03_H19_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.32, val=0.22,
                  tint_col=(0.40, 0.62, 0.72, 1.0), bump_str=0.80):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale); nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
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
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.44; rm.inputs["To Max"].default_value = 0.88
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.05
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_relief_stone(name, relief_png="qin_relief_height.png", uv_scale=0.68, val=0.23):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.30
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_s = nt.nodes.new("ShaderNodeMapping"); mp_s.inputs["Scale"].default_value = (0.50, 0.50, 0.50); nt.links.new(tc.outputs["UV"], mp_s.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "defense_wall")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n): nt.links.new(mp_s.outputs["Vector"], im.inputs["Vector"])
    mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale); nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
    img_h = nt.nodes.new("ShaderNodeTexImage"); img_h.image = lib.load_img(os.path.join(SCRIPT_DIR, "textures_v23", relief_png), 'Non-Color')
    nt.links.new(mp_r.outputs["Vector"], img_h.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.08; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = (0.44, 0.62, 0.72, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.36, 0.42, 0.44, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'RGBA'; mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.90; nt.links.new(tint.outputs[2], mix_r.inputs[6]); nt.links.new(cr.outputs["Color"], mix_r.inputs[7])
    nt.links.new(mix_r.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.44; rm.inputs["To Max"].default_value = 0.84
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.78
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.55; bp.inputs["Distance"].default_value = 0.048
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.85, val=0.38, sat=0.58,
                  tint_col=(0.44, 0.76, 0.62, 1.0), metal=0.84, rough_min=0.26, rough_max=0.66, bump_str=0.72):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal; bsdf.inputs["Specular IOR Level"].default_value = 0.52
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale); nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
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
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.75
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


def make_2k_wet_rut_floor():
    m = bpy.data.materials.new("H19_WetRutFloor"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.56
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.44, 0.44, 0.44); nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "monastery_stone_floor")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d): nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.14; hsv.inputs["Value"].default_value = 0.088
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.40, 0.56, 0.54, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    mn = nt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 0.32; mn.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], mn.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.44; mr.inputs["From Max"].default_value = 0.68
    nt.links.new(mn.outputs["Fac"], mr.inputs["Value"])
    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.012, 0.028, 0.010, 1.0)
    nt.links.new(mr.outputs["Result"], mix_m.inputs["Factor"]); nt.links.new(tint.outputs[2], mix_m.inputs[6])
    pn = nt.nodes.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.24; pn.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], pn.inputs["Vector"])
    pr = nt.nodes.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 0.44; pr.inputs["From Max"].default_value = 0.62
    nt.links.new(pn.outputs["Fac"], pr.inputs["Value"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(mix_m.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.20; rm.inputs["To Max"].default_value = 0.66
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"])
    mix_wr = nt.nodes.new("ShaderNodeMix"); mix_wr.data_type = 'FLOAT'; mix_wr.inputs["B"].default_value = 0.035
    nt.links.new(pr.outputs["Result"], mix_wr.inputs["Factor"]); nt.links.new(rm.outputs["Result"], mix_wr.inputs["A"])
    nt.links.new(mix_wr.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.90
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.72; bp.inputs["Distance"].default_value = 0.038
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_translucent_flame_mat(name, col_bot, col_top, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5.5; ns.inputs["Detail"].default_value = 5.0; nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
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
    vol.inputs["Color"].default_value = col; vol.inputs["Anisotropy"].default_value = 0.58
    tc = nt.nodes.new("ShaderNodeTexCoord"); grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'QUADRATIC_SPHERE'; mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0); mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"]); nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.8; noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul.inputs[0]); nt.links.new(noise.outputs["Fac"], mul.inputs[1])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.14; ramp.inputs["From Max"].default_value = 0.72
    ramp.inputs["To Min"].default_value = 0.0; ramp.inputs["To Max"].default_value = density_max
    nt.links.new(mul.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


# Instantiate Material Suite
m_arch_stone   = make_2k_stone("H19_ArchStone", "old_stone_wall", uv_scale=0.32, val=0.22, tint_col=(0.40, 0.64, 0.74, 1.0), bump_str=0.72)
m_vault_stone  = make_2k_stone("H19_VaultStone", "old_stone_wall", uv_scale=0.30, val=0.22, tint_col=(0.38, 0.62, 0.74, 1.0), bump_str=0.68)
m_dark_recess  = make_2k_stone("H19_DarkRecess", "old_stone_wall", uv_scale=0.35, val=0.05, tint_col=(0.24, 0.38, 0.46, 1.0))
m_relief_stone = make_2k_relief_stone("H19_PierRelief", "qin_relief_height.png", uv_scale=0.65, val=0.24)
m_roller_stone = make_2k_stone("H19_StoneRoller", "rock_face_03", uv_scale=0.55, val=0.16, tint_col=(0.44, 0.56, 0.62, 1.0), bump_str=0.95)
m_floor_wet    = make_2k_wet_rut_floor()

m_wheel_gold   = make_2k_metal("H19_ChariotWheelBronze", "metal_plate_02", uv_scale=1.1, val=0.44, sat=0.58, tint_col=(0.82, 0.66, 0.32, 1.0), metal=0.88, rough_min=0.26, rough_max=0.56)
m_copper_pipe  = make_2k_metal("H19_WallCopperPipe", "green_metal_rust", uv_scale=0.72, val=0.38, sat=0.64, tint_col=(0.32, 0.76, 0.60, 1.0), metal=0.80)
m_chain_iron   = make_2k_metal("H19_ChainIron", "rust_coarse_01", uv_scale=1.40, val=0.12, sat=0.38, tint_col=(0.44, 0.36, 0.30, 1.0), metal=0.84)

m_sub_bed = bpy.data.materials.new("H19_SubBed"); m_sub_bed.use_nodes = True
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.006, 0.014, 0.006, 1.0)

m_sky_em = bpy.data.materials.new("H19_SkyGlow"); m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.64, 0.94, 1.0, 1.0); se.inputs["Strength"].default_value = 28.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

m_furn_em = bpy.data.materials.new("H19_FarFurnaceFire"); m_furn_em.use_nodes = True
fnt = m_furn_em.node_tree; fnt.nodes.clear()
fo = fnt.nodes.new("ShaderNodeOutputMaterial"); fe = fnt.nodes.new("ShaderNodeEmission")
fe.inputs["Color"].default_value = (1.0, 0.48, 0.08, 1.0); fe.inputs["Strength"].default_value = 22.0
fnt.links.new(fe.outputs["Emission"], fo.inputs["Surface"])

m_fire_core  = make_translucent_flame_mat("H19_FireCore",  (1.0, 0.76, 0.22, 1.0), (1.0, 0.30, 0.02, 1.0), 14.0)
m_fire_outer = make_translucent_flame_mat("H19_FireOuter", (1.0, 0.38, 0.04, 1.0), (0.85, 0.10, 0.01, 1.0), 10.0)
m_smoke      = make_vol_plume_mat("H19_Smoke", (0.66, 0.72, 0.76, 1.0), density_max=0.28)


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
        a = math.tau*i/segs; d = x_ax*math.cos(a) + y_ax*math.sin(a)
        rA.append(bm.verts.new(v0+d*r0)); rB.append(bm.verts.new(v1+d*r1))
    for i in range(segs):
        ni = (i+1)%segs; bm.faces.new((rA[i], rA[ni], rB[ni], rB[i]))
    if cap: bm.faces.new(list(reversed(rA))); bm.faces.new(rB)
    return rA + rB


def add_swept_tube(bm, pts, radii, segs=22):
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
            ring.append(bm.verts.new(p + (x_ax*math.cos(a) + y_ax*math.sin(a)) * r))
        rings.append(ring)
    for i in range(n-1):
        for s in range(segs):
            ns = (s+1)%segs; bm.faces.new((rings[i][s], rings[i][ns], rings[i+1][ns], rings[i+1][s]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])


# ==============================================================================
# ARCHITECTURAL CONSTANTS (LONG MONUMENTAL CHARIOT TUNNEL!)
# ==============================================================================
HALL_HALF_W = 6.65
Y_START     = -6.5
Y_BACK      = 27.5
Z_SPRING    = 5.65
VAULT_RX    = 6.65
VAULT_RZ    = 4.25  # Crown Z = 9.90m

# 4 Receding Arched Bays per Side
ARC_BAYS = [(-2.0, 3.2, 2.15), (4.6, 9.8, 2.15), (11.2, 16.4, 2.15), (17.8, 23.0, 2.15)]
PIER_YS  = [-2.7, 3.9, 10.5, 17.1, 23.7]


def vault_pt(theta, y, r_off=0.0):
    return Vector(((VAULT_RX+r_off)*math.cos(theta), y, Z_SPRING + (VAULT_RZ+r_off)*math.sin(theta)))


# ==============================================================================
# 1. BARREL VAULT WITH 8 REAL CUT-OUT GRATED ICY-CYAN HAUNCH SKYLIGHTS (4L + 4R!)
# ==============================================================================
SKYLIGHTS = []
for idx, (ya, yb) in enumerate(((4.2, 6.8), (10.8, 13.4), (17.4, 20.0), (22.6, 25.0))):
    SKYLIGHTS.append((f"L_{idx}", math.pi*0.5 + 0.44, math.pi*0.5 + 0.72, ya, yb))
    SKYLIGHTS.append((f"R_{idx}", math.pi*0.5 - 0.72, math.pi*0.5 - 0.44, ya, yb))

def dedup(vals, eps=0.015):
    s = sorted(vals); out = [s[0]]
    for v in s[1:]:
        if v - out[-1] > eps: out.append(v)
    return out

th_vals = dedup([math.pi*i/44.0 for i in range(45)] + [s[1] for s in SKYLIGHTS] + [s[2] for s in SKYLIGHTS], 0.012)
y_vals  = dedup([Y_START+(Y_BACK-Y_START)*i/44.0 for i in range(45)] + [s[3] for s in SKYLIGHTS] + [s[4] for s in SKYLIGHTS], 0.05)

def in_sky(tm, ym):
    return any(t0 <= tm <= t1 and y0 <= ym <= y1 for _, t0, t1, y0, y1 in SKYLIGHTS)

bm_vault = bmesh.new()
vg_in, vg_out = [], []
for y in y_vals:
    ri, ro = [], []
    for th in th_vals:
        ri.append(bm_vault.verts.new(vault_pt(th, y, 0.0)))
        ro.append(bm_vault.verts.new(vault_pt(th, y, 0.65)))
    vg_in.append(ri); vg_out.append(ro)
for yi in range(len(y_vals)-1):
    ym = 0.5*(y_vals[yi]+y_vals[yi+1])
    for ti in range(len(th_vals)-1):
        tm = 0.5*(th_vals[ti]+th_vals[ti+1])
        if in_sky(tm, ym): continue
        bm_vault.faces.new((vg_in[yi][ti], vg_in[yi+1][ti], vg_in[yi+1][ti+1], vg_in[yi][ti+1]))
        bm_vault.faces.new((vg_out[yi][ti], vg_out[yi][ti+1], vg_out[yi+1][ti+1], vg_out[yi+1][ti]))
add_bevel_box(bm_vault, (0.0, Y_START-0.5, 5.2), (HALL_HALF_W*2.3, 1.0, 11.2), bevel=0.0)
finish_bm(bm_vault, "H19_BarrelVault", m_vault_stone, col_arch, smooth=False, uv_scale=0.30)

bm_sky_fr = bmesh.new(); bm_sky_bars = bmesh.new(); bm_sky_gl = bmesh.new()
for sname, t0, t1, y0, y1 in SKYLIGHTS:
    r_lip, r_top = -0.08, 0.46
    for th_s, fl in ((t0, False), (t1, True)):
        p00 = bm_sky_fr.verts.new(vault_pt(th_s, y0, r_lip)); p01 = bm_sky_fr.verts.new(vault_pt(th_s, y1, r_lip))
        p11 = bm_sky_fr.verts.new(vault_pt(th_s, y1, r_top)); p10 = bm_sky_fr.verts.new(vault_pt(th_s, y0, r_top))
        bm_sky_fr.faces.new((p00, p01, p11, p10) if not fl else (p10, p11, p01, p00))
    for y_s, fl in ((y0, True), (y1, False)):
        p00 = bm_sky_fr.verts.new(vault_pt(t0, y_s, r_lip)); p01 = bm_sky_fr.verts.new(vault_pt(t1, y_s, r_lip))
        p11 = bm_sky_fr.verts.new(vault_pt(t1, y_s, r_top)); p10 = bm_sky_fr.verts.new(vault_pt(t0, y_s, r_top))
        bm_sky_fr.faces.new((p00, p01, p11, p10) if not fl else (p10, p11, p01, p00))
    for bi in range(1, 5):
        th_b = t0 + (t1 - t0) * bi / 5.0
        add_cyl_between(bm_sky_bars, vault_pt(th_b, y0, 0.16), vault_pt(th_b, y1, 0.16), 0.045, 0.045, 6)
    v0 = bm_sky_gl.verts.new(vault_pt(t0, y0, r_top-0.03)); v1 = bm_sky_gl.verts.new(vault_pt(t1, y0, r_top-0.03))
    v2 = bm_sky_gl.verts.new(vault_pt(t1, y1, r_top-0.03)); v3 = bm_sky_gl.verts.new(vault_pt(t0, y1, r_top-0.03))
    bm_sky_gl.faces.new((v0, v3, v2, v1))

    l_pos = vault_pt(0.5*(t0+t1), 0.5*(y0+y1), -0.30)
    tgt = Vector((0.0, 0.5*(y0+y1) + 2.5, 1.0))
    ld = bpy.data.lights.new(f"Lgt_H19_Sky_{sname}", type='SPOT')
    ld.color = (0.42, 0.88, 1.0); ld.energy = 11500.0
    ld.spot_size = math.radians(60); ld.spot_blend = 0.65; ld.shadow_soft_size = 0.65
    lo = bpy.data.objects.new(ld.name, ld); lo.location = l_pos
    lo.rotation_euler = (tgt - l_pos).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False; col_lgt.objects.link(lo)

finish_bm(bm_sky_fr,   "H19_SkylightCoffers", m_arch_stone, col_arch, smooth=False, uv_scale=0.40)
finish_bm(bm_sky_bars, "H19_SkylightBars",    m_chain_iron, col_arch, smooth=False, uv_scale=0.80)
finish_bm(bm_sky_gl,   "H19_SkylightGlows",   m_sky_em,     col_lgt,  smooth=False, auto_uv=False)


# ==============================================================================
# 2. SIDE ARCADES, CARVED QIN PILASTERS, WALL PIPES & FAR FIERY ARCHWAY TUNNEL!
# ==============================================================================
bm_side   = bmesh.new(); bm_trim = bmesh.new(); bm_relief = bmesh.new(); bm_dark = bmesh.new()
bm_pipes  = bmesh.new(); bm_flng = bmesh.new()

for py in PIER_YS:
    for i in range(36):
        ta = math.pi*i/36; tb = math.pi*(i+1)/36
        for rw, rd in ((0.78, 0.22), (0.46, 0.40)):
            pts = [vault_pt(ta, py-rw*0.5, 0.08), vault_pt(ta, py+rw*0.5, 0.08), vault_pt(tb, py+rw*0.5, 0.08), vault_pt(tb, py-rw*0.5, 0.08),
                   vault_pt(ta, py-rw*0.5, -rd),  vault_pt(ta, py+rw*0.5, -rd),  vault_pt(tb, py+rw*0.5, -rd),  vault_pt(tb, py-rw*0.5, -rd)]
            vv = [bm_trim.verts.new(p) for p in pts]
            bm_trim.faces.new((vv[4], vv[7], vv[6], vv[5])); bm_trim.faces.new((vv[0], vv[3], vv[7], vv[4])); bm_trim.faces.new((vv[1], vv[5], vv[6], vv[2]))
    for sx in (-1, 1):
        add_bevel_box(bm_trim,   (sx*(HALL_HALF_W-0.42), py, 0.30), (1.10, 1.56, 0.60), bevel=0.035)
        add_bevel_box(bm_trim,   (sx*(HALL_HALF_W-0.34), py, 2.95), (0.90, 1.30, 4.70), bevel=0.03)
        add_bevel_box(bm_relief, (sx*(HALL_HALF_W-0.82), py, 2.95), (0.08, 0.96, 4.10), bevel=0.02)
        add_bevel_box(bm_trim,   (sx*(HALL_HALF_W-0.44), py, 5.45), (1.16, 1.60, 0.42), bevel=0.03)

    # Flanged oxidized copper pipe descending along upper pier & elbowing into wall (EXACT reference detail!)
    if py >= 3.0:
        for sx in (-1, 1):
            px_p = sx * (HALL_HALF_W - 0.85)
            pts = [(px_p, py, 8.2), (px_p, py, 6.2), (px_p, py, 4.75), (sx*(HALL_HALF_W-0.55), py, 4.25), (sx*(HALL_HALF_W+0.2), py, 4.15)]
            add_swept_tube(bm_pipes, pts, [0.30]*len(pts), segs=20)
            for fz in (6.5, 5.1):
                add_cyl_between(bm_flng, (px_p, py, fz-0.08), (px_p, py, fz+0.08), 0.38, 0.38, 20)

# Foreground-right hero hanging vertical-to-elbow copper pipe (upper-right corner 88%-98% X!)
pts_fr = [(HALL_HALF_W-0.95, 0.65, 8.8), (HALL_HALF_W-0.95, 0.65, 5.5), (HALL_HALF_W-0.65, 0.65, 4.75), (HALL_HALF_W+0.25, 0.65, 4.55)]
add_swept_tube(bm_pipes, pts_fr, [0.42]*len(pts_fr), segs=24)
add_cyl_between(bm_flng, (HALL_HALF_W-0.95, 0.65, 6.2), (HALL_HALF_W-0.95, 0.65, 6.38), 0.52, 0.52, 24)

# Side Arched Alcove Walls
for sx in (-1, 1):
    x_in = sx * HALL_HALF_W; x_out = sx * (HALL_HALF_W + 1.15)
    add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.18), 0.5*(Y_START+Y_BACK), 5.60), (0.65, Y_BACK-Y_START, 0.36), bevel=0.03)
    add_bevel_box(bm_dark, (sx*(HALL_HALF_W+3.5), 0.5*(Y_START+Y_BACK), 3.0), (0.4, Y_BACK-Y_START+2.0, 6.6), bevel=0.0)
    add_bevel_box(bm_dark, (sx*(HALL_HALF_W+2.0), 0.5*(Y_START+Y_BACK), 5.8), (3.4, Y_BACK-Y_START+1.0, 0.35), bevel=0.0)
    for ya, yb in ((Y_START, ARC_BAYS[0][0]), (ARC_BAYS[0][1], ARC_BAYS[1][0]), (ARC_BAYS[1][1], ARC_BAYS[2][0]), (ARC_BAYS[2][1], ARC_BAYS[3][0]), (ARC_BAYS[3][1], Y_BACK)):
        add_bevel_box(bm_side, (sx*(HALL_HALF_W+0.58), 0.5*(ya+yb), 2.9), (1.15, yb-ya, 5.8), bevel=0.02)
    for y0, y1, ar in ARC_BAYS:
        yc = 0.5*(y0+y1); spr_z = 2.85; top_z = 5.65
        for k in range(16):
            a0 = math.pi*k/16; a1 = math.pi*(k+1)/16
            ya0, za0 = yc+ar*math.cos(a0), spr_z+ar*math.sin(a0)
            ya1, za1 = yc+ar*math.cos(a1), spr_z+ar*math.sin(a1)
            vi0 = bm_side.verts.new((x_in, ya0, za0)); vi1 = bm_side.verts.new((x_in, ya1, za1))
            vt1 = bm_side.verts.new((x_in, ya1, top_z)); vt0 = bm_side.verts.new((x_in, ya0, top_z))
            vo0 = bm_side.verts.new((x_out, ya0, za0)); vo1 = bm_side.verts.new((x_out, ya1, za1))
            vot1 = bm_side.verts.new((x_out, ya1, top_z)); vot0 = bm_side.verts.new((x_out, ya0, top_z))
            if sx > 0:
                bm_side.faces.new((vi0, vi1, vt1, vt0)); bm_side.faces.new((vo0, vot0, vot1, vo1)); bm_side.faces.new((vi0, vo0, vo1, vi1))
            else:
                bm_side.faces.new((vi0, vt0, vt1, vi1)); bm_side.faces.new((vo0, vo1, vot1, vot0)); bm_side.faces.new((vi0, vi1, vo1, vo0))
            add_cyl_between(bm_trim, (sx*(HALL_HALF_W-0.12), ya0, za0), (sx*(HALL_HALF_W-0.12), ya1, za1), 0.16, 0.16, 8)

# Back Wall with Central Glowing Fiery Furnace Archway Tunnel (X = -2.35 .. +2.35, spring Z=3.8, crown Z=6.15!)
AR_B = 2.35; SZ_B = 3.80
for sx in (-1, 1):
    fw = (HALL_HALF_W + 0.5) - AR_B
    add_bevel_box(bm_side, (sx*(AR_B + fw*0.5), Y_BACK+0.55, 5.2), (fw, 1.1, 10.6), bevel=0.02)
    add_bevel_box(bm_trim, (sx*(AR_B + 0.55), Y_BACK-0.18, 3.25), (1.10, 0.65, 6.5), bevel=0.03)
    add_bevel_box(bm_relief, (sx*(AR_B + 0.55), Y_BACK-0.52, 3.25), (0.82, 0.08, 5.6), bevel=0.02)
    add_bevel_box(bm_trim, (sx*(AR_B + 0.55), Y_BACK-0.25, 6.55), (1.32, 0.80, 0.42), bevel=0.03)
for k in range(22):
    a0 = math.pi*k/22; a1 = math.pi*(k+1)/22
    x0, z0 = AR_B*math.cos(a0), SZ_B+AR_B*math.sin(a0); x1, z1 = AR_B*math.cos(a1), SZ_B+AR_B*math.sin(a1)
    v0 = bm_side.verts.new((x0, Y_BACK, z0)); v1 = bm_side.verts.new((x1, Y_BACK, z1))
    v2 = bm_side.verts.new((x1, Y_BACK, 10.4)); v3 = bm_side.verts.new((x0, Y_BACK, 10.4))
    bm_side.faces.new((v0, v1, v2, v3))
    # Deep glowing stone furnace tunnel barrel extending 7m behind archway!
    t0 = bm_side.verts.new((x0, Y_BACK, z0)); t1 = bm_side.verts.new((x1, Y_BACK, z1))
    t2 = bm_side.verts.new((x1, Y_BACK+7.0, z1)); t3 = bm_side.verts.new((x0, Y_BACK+7.0, z0))
    bm_side.faces.new((t0, t3, t2, t1))
    add_cyl_between(bm_trim, (x0, Y_BACK-0.16, z0), (x1, Y_BACK-0.16, z1), 0.22, 0.22, 8)
for sx in (-1, 1):
    add_bevel_box(bm_side, (sx*(AR_B+0.25), Y_BACK+3.5, 2.0), (0.5, 7.2, 4.2), bevel=0.0)
add_bevel_box(bm_side, (0.0, Y_BACK+7.2, 3.2), (6.0, 0.6, 7.0), bevel=0.0)

# Blazing Fiery Furnace Pit inside the Far Arched Tunnel (REAL 3D fire + rising smoke + strong golden-orange spotlight!)
bm_ffire = bmesh.new()
add_bevel_box(bm_ffire, (0.0, Y_BACK + 3.2, 0.55), (3.6, 2.4, 0.40), bevel=0.05)
rng_ff = random.Random(1999)
for _ in range(12):
    fx = rng_ff.uniform(-1.1, 1.1); fy = Y_BACK + rng_ff.uniform(2.5, 4.2)
    add_cyl_between(bm_ffire, (fx, fy, 0.65), (fx*0.5, fy, rng_ff.uniform(1.8, 3.4)), rng_ff.uniform(0.22, 0.42), 0.04, 8)
finish_bm(bm_ffire, "H19_FarFurnaceFlames", m_fire_core, col_lgt, smooth=True, auto_uv=False)

# Fiery glow & smoke billowing inside far archway (contained so barrel vault stays cool icy-cyan!)
ld_fn = bpy.data.lights.new("Lgt_H19_FarFurnaceGlow", type='POINT')
ld_fn.color = (1.0, 0.42, 0.06); ld_fn.energy = 6800.0; ld_fn.shadow_soft_size = 1.4
lo_fn = bpy.data.objects.new(ld_fn.name, ld_fn); lo_fn.location = (0.0, Y_BACK + 2.4, 2.0)
col_lgt.objects.link(lo_fn)

ld_fsp = bpy.data.lights.new("Lgt_H19_FarFurnaceSpill", type='SPOT')
ld_fsp.color = (1.0, 0.44, 0.08); ld_fsp.energy = 4200.0; ld_fsp.spot_size = math.radians(48); ld_fsp.spot_blend = 0.72
lo_fsp = bpy.data.objects.new(ld_fsp.name, ld_fsp); lo_fsp.location = (0.0, Y_BACK + 1.8, 1.6)
lo_fsp.rotation_euler = (Vector((0.0, 6.0, -0.4)) - lo_fsp.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_fsp.visible_camera = False; col_lgt.objects.link(lo_fsp)

bm_fsm = bmesh.new(); bmesh.ops.create_icosphere(bm_fsm, subdivisions=3, radius=1.0)
fsm_m = bpy.data.meshes.new("H19_FarFurnaceSmoke"); bm_fsm.to_mesh(fsm_m); bm_fsm.free()
fsm_o = bpy.data.objects.new(fsm_m.name, fsm_m); fsm_o.location = (0.0, Y_BACK + 1.5, 3.4)
fsm_o.scale = (2.6, 2.2, 2.8); fsm_o.data.materials.append(m_smoke); col_prop.objects.link(fsm_o)

finish_bm(bm_side,   "H19_ArcadeAndBackWall", m_arch_stone,   col_arch, smooth=False, uv_scale=0.32)
finish_bm(bm_trim,   "H19_PiersAndVaultRibs", m_arch_stone,   col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_relief, "H19_PierQinReliefs",    m_relief_stone, col_arch, smooth=False, uv_scale=0.60)
finish_bm(bm_dark,   "H19_DarkAlcoves",       m_dark_recess,  col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_pipes,  "H19_WallCopperPipes",   m_copper_pipe,  col_prop, smooth=True,  uv_scale=0.60)
finish_bm(bm_flng,   "H19_PipeFlanges",       m_chain_iron,   col_prop, smooth=True,  uv_scale=0.90)


# ==============================================================================
# 3. SIGNATURE HERO 1 — TWIN DEEP CARVED STONE CHARIOT WHEEL RUT TRACKS + FLOOR!
# ==============================================================================
bm_sub = bmesh.new(); add_bevel_box(bm_sub, (0, 11.0, -0.22), (18.0, 42.0, 0.14), bevel=0.0)
finish_bm(bm_sub, "H19_SubFloor", m_sub_bed, col_arch, smooth=False, auto_uv=False)

# Build 3D beveled flagstones across floor with REAL RECESSED DEEP CHISELED CHARIOT WHEEL RUTS at X = ±1.42m!
bm_fl = bmesh.new(); rng_f = random.Random(202619)
RUT_X = 1.42; RUT_HW = 0.32  # Deep carved chariot tracks at X = -1.42 & +1.42m!

# Raised beveled stone curbs & recessed stone trough bottoms forming the iconic twin wheel ruts!
for sx in (-1, 1):
    rx = sx * RUT_X
    # Recessed rut channel trough floor (Z = -0.14m!)
    add_bevel_box(bm_fl, (rx, 11.0, -0.16), (RUT_HW*2.0 + 0.10, 38.0, 0.08), bevel=0.01)
    # Raised worn stone curb shoulders flanking each rut!
    for cs in (-1, 1):
        add_bevel_box(bm_fl, (rx + cs*(RUT_HW + 0.12), 11.0, -0.02), (0.26, 38.0, 0.20), bevel=0.045)

# 3D Beveled Flagstones filling Center Lane (-1.0..+1.0) & Outer Lanes (|X| = 1.85 .. 7.2)!
for lane_x0, lane_x1 in ((-1.02, 1.02), (-7.2, -1.84), (1.84, 7.2)):
    yc = Y_START - 0.5; ri = 0
    while yc < Y_BACK + 4.5:
        rh = rng_f.uniform(0.80, 1.15); xc = lane_x0
        while xc < lane_x1 - 0.1:
            sw = min(rng_f.uniform(0.82, 1.28), lane_x1 - xc)
            gap = rng_f.uniform(0.014, 0.026)
            cx, cy = xc + sw*0.5, yc + rh*0.5; dz = rng_f.uniform(-0.008, 0.010)
            vv = add_bevel_box(bm_fl, (cx, cy, -0.03 + dz), (max(0.15, sw-gap), rh-gap, 0.08), bevel=0.014)
            bmesh.ops.rotate(bm_fl, cent=(cx, cy, 0.0), matrix=Matrix.Rotation(rng_f.uniform(-0.006, 0.006), 3, 'X'), verts=vv)
            xc += sw
        yc += rh; ri += 1

finish_bm(bm_fl, "H19_WetRutted3DFlagstones", m_floor_wet, col_arch, smooth=False, uv_scale=0.38)


# ==============================================================================
# 4. SIGNATURE HERO 2 — 4 GIANT ORNATE BRONZE CHARIOT WHEELS, STONE ROLLERS & CHAINS!
# ==============================================================================
bm_wheels  = bmesh.new()
bm_rollers = bmesh.new()
bm_chains  = bmesh.new()

def add_bronze_chariot_wheel(center_pos, radius=1.22, lean_deg=14.0, yaw_deg=0.0):
    """Monumental ornate Qin bronze chariot wheel with double carved rims, 14 spokes & protruding axle hub!"""
    bm_t = bmesh.new()
    # Build wheel in XZ plane (axle along Y), then rotate & translate into bm_wheels!
    segs = 36
    # Outer beveled tire rim + inner ornamental bronze ring
    for r_ring, tube_r in ((radius, 0.095), (radius - 0.15, 0.055), (radius * 0.42, 0.042)):
        for k in range(segs):
            a0 = math.tau*k/segs; a1 = math.tau*(k+1)/segs
            add_cyl_between(bm_t, (r_ring*math.cos(a0), 0, r_ring*math.sin(a0)),
                            (r_ring*math.cos(a1), 0, r_ring*math.sin(a1)), tube_r, tube_r, 8, cap=False)
    # 14 Tapered Ornate Radial Bronze Spokes!
    for sp in range(14):
        a = math.tau*sp/14
        add_cyl_between(bm_t, (0.20*math.cos(a), 0, 0.20*math.sin(a)),
                        ((radius-0.12)*math.cos(a), 0, (radius-0.12)*math.sin(a)), 0.046, 0.034, 8)
    # Heavy Protruding Bronze Axle Hub (车毂) with bronze linchpin ring!
    add_cyl_between(bm_t, (0, -0.34, 0), (0, 0.34, 0), 0.24, 0.20, 20)
    add_cyl_between(bm_t, (0, -0.44, 0), (0, 0.44, 0), 0.14, 0.14, 16)

    rm = Matrix.Rotation(math.radians(yaw_deg), 3, 'Z') @ Matrix.Rotation(math.radians(lean_deg), 3, 'X')
    bmesh.ops.rotate(bm_t, cent=(0,0,0), matrix=rm, verts=bm_t.verts)
    bmesh.ops.translate(bm_t, vec=center_pos, verts=bm_t.verts)
    # Merge into bm_wheels
    vmap = {v: bm_wheels.verts.new(v.co) for v in bm_t.verts}
    for f in bm_t.faces:
        bm_wheels.faces.new([vmap[v] for v in f.verts])
    bm_t.free()

# 4 Giant Leaning Bronze Chariot Wheels (2 foreground L/R + 2 deeper midground L/R!)
add_bronze_chariot_wheel((-4.85,  4.25, 1.18), radius=1.24, lean_deg=-14.0, yaw_deg= 76.0)
add_bronze_chariot_wheel(( 4.85,  4.25, 1.18), radius=1.24, lean_deg= 14.0, yaw_deg=-76.0)
add_bronze_chariot_wheel((-4.95, 14.20, 1.12), radius=1.18, lean_deg=-15.0, yaw_deg= 80.0)
add_bronze_chariot_wheel(( 4.95, 14.20, 1.12), radius=1.18, lean_deg= 15.0, yaw_deg=-80.0)

# Heavy Carved Cylindrical Stone Roller Drums beside foreground wheels!
for sx in (-1, 1):
    add_cyl_between(bm_rollers, (sx*3.25, 4.95, 0.44), (sx*4.55, 5.25, 0.44), 0.44, 0.44, 24)
    # Scattered dark stone blocks near foreground piers
    add_bevel_box(bm_rollers, (sx*5.45, 0.85, 0.34), (0.85, 0.72, 0.68), bevel=0.04)

# Coiled Heaps of Heavy 3D Iron Anchor Chains lying on floor in front of both foreground wheels!
rng_ch = random.Random(1905)
for sx in (-1, 1):
    cx, cy = sx * 4.25, 2.25
    for layer in range(3):
        for turn in range(18):
            ang = turn * 0.55 + layer * 1.1
            rr = 0.25 + (turn % 9) * 0.11 + rng_ch.uniform(-0.04, 0.04)
            px, py, pz = cx + rr*math.cos(ang), cy + rr*0.72*math.sin(ang), 0.05 + layer*0.075
            # Oval chain link lying flat on floor
            for k in range(8):
                a0 = math.tau*k/8; a1 = math.tau*(k+1)/8
                add_cyl_between(bm_chains, (px+0.11*math.cos(a0), py+0.065*math.sin(a0), pz),
                                (px+0.11*math.cos(a1), py+0.065*math.sin(a1), pz), 0.024, 0.024, 6)

finish_bm(bm_wheels,  "H19_BronzeChariotWheels", m_wheel_gold,   col_prop, smooth=True,  uv_scale=0.90)
finish_bm(bm_rollers, "H19_StoneRollersBlocks",  m_roller_stone, col_prop, smooth=True,  uv_scale=0.55)
finish_bm(bm_chains,  "H19_CoiledIronChains",    m_chain_iron,   col_prop, smooth=True,  uv_scale=1.20)


# ==============================================================================
# 5. FOUR STANDING FIRE BRAZIERS + SMOKE + VOLUMETRIC MIST & CAMERA!
# ==============================================================================
bm_braz = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()
for bx, by, sc, en, sd in ((-4.35, 9.2, 0.92, 950.0, 701), (4.35, 9.2, 0.92, 950.0, 702),
                           (-4.45, 19.5, 0.85, 780.0, 703), (4.45, 19.5, 0.85, 780.0, 704)):
    zb = 0.92*sc; br = 0.44*sc
    for k in range(3):
        a = math.radians(30+120*k); ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braz, (bx+ca*br*0.85, by+sa*br*0.85, 0), (bx+ca*br*0.58, by+sa*br*0.58, zb-0.08*sc), 0.026*sc, 0.032*sc, 8)
    add_cyl_between(bm_braz, (bx, by, zb-0.22*sc), (bx, by, zb), br*0.54, br*0.98, 18)
    rng = random.Random(sd)
    for k in range(5):
        ox, oy = rng.uniform(-0.08,0.08)*sc, rng.uniform(-0.08,0.08)*sc
        add_cyl_between(bm_fl_c, (bx+ox, by+oy, zb+0.04*sc), (bx+ox*0.4, by+oy*0.4, zb+rng.uniform(0.32,0.52)*sc), 0.068*sc, 0.008*sc, 7)
    for k in range(7):
        a = math.tau*k/7; ox, oy = math.cos(a)*0.12*sc, math.sin(a)*0.12*sc
        add_cyl_between(bm_fl_o, (bx+ox, by+oy, zb+0.02*sc), (bx+ox*0.5, by+oy*0.5, zb+rng.uniform(0.40,0.64)*sc), 0.062*sc, 0.008*sc, 7)
    ld = bpy.data.lights.new(f"Lgt_H19_Braz_{sd}", type='POINT')
    ld.color = (1.0, 0.42, 0.08); ld.energy = en; ld.shadow_soft_size = 0.28
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by, zb + 0.55*sc); col_lgt.objects.link(lo)
    bm_sm = bmesh.new(); bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
    sm_m = bpy.data.meshes.new(f"H19_Smoke_{sd}"); bm_sm.to_mesh(sm_m); bm_sm.free()
    sm_o = bpy.data.objects.new(sm_m.name, sm_m); sm_o.location = (bx, by, zb+1.55*sc)
    sm_o.scale = (0.48*sc, 0.48*sc, 1.55*sc); sm_o.data.materials.append(m_smoke); col_prop.objects.link(sm_o)

finish_bm(bm_braz, "H19_Braziers",    m_chain_iron, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_fl_c, "H19_FlamesCore",  m_fire_core,  col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_o, "H19_FlamesOuter", m_fire_outer, col_lgt,  smooth=True,  auto_uv=False)

# World & Localized Upper Skylight Mist!
world = bpy.data.worlds.new("H19_World"); scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.010, 0.022, 0.030, 1.0); w_b.inputs["Strength"].default_value = 0.22
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

bm_vol = bmesh.new(); add_bevel_box(bm_vol, (0.0, 13.5, 6.2), (12.8, 22.0, 7.2), bevel=0.0)
vm = bpy.data.meshes.new("H19_MistVol"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm); vo.data.materials.append(make_vol_plume_mat("H19_CyanMist", (0.50, 0.88, 1.0, 1.0), density_max=0.026))
col_lgt.objects.link(vo)

for ly, en in ((2.5, 2200.0), (12.0, 2600.0), (21.0, 2600.0)):
    ld = bpy.data.lights.new(f"Lgt_H19_CyanFill_{int(ly)}", type='AREA')
    ld.color = (0.40, 0.88, 1.0); ld.energy = en; ld.size = 5.5
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (0.0, ly, 8.2)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_volume_scatter = False; col_lgt.objects.link(lo)

# Soft upward cool-cyan vault fill so barrel vault stays icy-cyan like concept art!
for ly_v in (6.5, 16.5):
    ld_v = bpy.data.lights.new(f"Lgt_H19_VaultUp_{int(ly_v)}", type='AREA')
    ld_v.color = (0.38, 0.86, 1.0); ld_v.energy = 1150.0; ld_v.size = 6.0
    lo_v = bpy.data.objects.new(ld_v.name, ld_v); lo_v.location = (0.0, ly_v, 4.8)
    lo_v.rotation_euler = (math.radians(180), 0.0, 0.0)
    lo_v.visible_camera = False; lo_v.visible_glossy = False; lo_v.visible_volume_scatter = False; col_lgt.objects.link(lo_v)

# Symmetrical 1-Point Low-Angle Chariot Rut Perspective Camera!
cam_data = bpy.data.cameras.new("H19_MainCam")
cam_data.lens = 19.5; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H19_MainCam", cam_data)
cam_obj.location = (0.0, -4.85, 1.75)
cam_obj.rotation_euler = (Vector((0.0, Y_BACK, 3.85)) - cam_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()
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

scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - High Contrast'; scene.view_settings.exposure = 0.24

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"[H19_E5] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H19_E5] Render complete -> {OUT_JPG}", flush=True)
