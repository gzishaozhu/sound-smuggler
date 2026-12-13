# -*- coding: utf-8 -*-
"""
QI-01 v44.0 TRUE 1-TO-1 AAA BUILD — H21_B1 兵道下窃听地窖
Exact architectural & hero match to H21_B1_兵道下窃听地窖.jpg:
  - Symmetrical 1-point perspective subterranean barrel-vaulted eavesdropping crypt under the Grand Causeway
  - 4 receding ornate filigree antique-gold bronze acoustic ceiling grate skylights down the vault crown,
    pouring 4 luminous vertical icy-cyan volumetric light shafts through subterranean mist!
  - Left & Right semicircular arched stone eavesdropping alcoves (3 bays/side) featuring:
      * 6 sculpted curved flanged oxidized verdigris-bronze acoustic listening trumpet horns projecting out
        from the stone alcove walls with deep hollow acoustic throats & embossed bell lips
      * Carved Qin dragon-scroll stone benches hugging the base of every alcove
      * Hanging forged-iron wall chains & rings dangling beside the listening horns
  - Misty far central semicircular stone portal + 4 standing forged-iron fire braziers with rising smoke
    + wet dark mossy 3D beveled flagstones reflecting warm firelight & scattered dark rubble!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H21_B1_兵道下窃听地窖_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H21_B1_兵道下窃听地窖_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H21_CryptArch")
col_prop = bpy.data.collections.new("02_H21_HornsAndBenches")
col_lgt  = bpy.data.collections.new("03_H21_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.34, val=0.22,
                  tint_col=(0.40, 0.62, 0.70, 1.0), bump_str=0.80, moss=0.0):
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
    col_out = tint.outputs[2]
    if moss > 0.01:
        nm = nt.nodes.new("ShaderNodeTexNoise"); nm.inputs["Scale"].default_value = 0.42; nm.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], nm.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.44; mr.inputs["From Max"].default_value = 0.70
        mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = moss
        nt.links.new(nm.outputs["Fac"], mr.inputs["Value"])
        mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = 'RGBA'; mm.inputs[7].default_value = (0.025, 0.068, 0.014, 1.0)
        nt.links.new(mr.outputs["Result"], mm.inputs["Factor"]); nt.links.new(col_out, mm.inputs[6])
        col_out = mm.outputs[2]
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(col_out, mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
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


def make_2k_relief_stone(name, relief_png="qin_relief_height.png", uv_scale=0.72, val=0.23):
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
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = (0.44, 0.60, 0.68, 1.0)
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


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.80, val=0.38, sat=0.58,
                  tint_col=(0.40, 0.78, 0.64, 1.0), metal=0.82, rough_min=0.26, rough_max=0.66, bump_str=0.68):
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


def make_2k_wet_floor():
    m = bpy.data.materials.new("H21_WetCryptFloor"); m.use_nodes = True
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
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.12; hsv.inputs["Value"].default_value = 0.088
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.40, 0.56, 0.58, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    pn = nt.nodes.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.24; pn.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], pn.inputs["Vector"])
    pr = nt.nodes.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 0.44; pr.inputs["From Max"].default_value = 0.62
    nt.links.new(pn.outputs["Fac"], pr.inputs["Value"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.86
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.20; rm.inputs["To Max"].default_value = 0.66
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"])
    mix_wr = nt.nodes.new("ShaderNodeMix"); mix_wr.data_type = 'FLOAT'; mix_wr.inputs["B"].default_value = 0.032
    nt.links.new(pr.outputs["Result"], mix_wr.inputs["Factor"]); nt.links.new(rm.outputs["Result"], mix_wr.inputs["A"])
    nt.links.new(mix_wr.outputs["Result"], bsdf.inputs["Roughness"])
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
    vol.inputs["Color"].default_value = col; vol.inputs["Anisotropy"].default_value = 0.64
    tc = nt.nodes.new("ShaderNodeTexCoord"); grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'QUADRATIC_SPHERE'; mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0); mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"]); nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.6; noise.inputs["Detail"].default_value = 6.0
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


# Materials
m_arch_stone  = make_2k_stone("H21_ArchStone", "old_stone_wall", uv_scale=0.32, val=0.26, tint_col=(0.34, 0.64, 0.76, 1.0), moss=0.48)
m_vault_stone = make_2k_stone("H21_VaultStone", "old_stone_wall", uv_scale=0.30, val=0.28, tint_col=(0.32, 0.64, 0.78, 1.0))
m_bench_carve = make_2k_relief_stone("H21_BenchRelief", "qin_relief_height.png", uv_scale=0.72, val=0.26)
m_floor_wet   = make_2k_wet_floor()

m_horn_verd   = make_2k_metal("H21_ListeningHornBronze", "green_metal_rust", uv_scale=0.75, val=0.52, sat=0.62, tint_col=(0.32, 0.84, 0.68, 1.0), metal=0.62)
m_grate_gold  = make_2k_metal("H21_GrateAntiqueGold", "metal_plate_02", uv_scale=1.1, val=0.52, sat=0.60, tint_col=(0.86, 0.68, 0.30, 1.0), metal=0.80)
m_chain_iron  = make_2k_metal("H21_ChainIron", "rust_coarse_01", uv_scale=1.4, val=0.14, sat=0.38, tint_col=(0.46, 0.38, 0.32, 1.0), metal=0.84)

m_sub_bed = bpy.data.materials.new("H21_SubBed"); m_sub_bed.use_nodes = True
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.006, 0.014, 0.006, 1.0)
m_sky_em = bpy.data.materials.new("H21_SkyGlow"); m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.64, 0.94, 1.0, 1.0); se.inputs["Strength"].default_value = 30.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

m_fire_core  = make_translucent_flame_mat("H21_FireCore",  (1.0, 0.62, 0.14, 1.0), (1.0, 0.22, 0.02, 1.0), 6.5)
m_fire_outer = make_translucent_flame_mat("H21_FireOuter", (1.0, 0.34, 0.03, 1.0), (0.85, 0.08, 0.01, 1.0), 4.8)
m_smoke      = make_vol_plume_mat("H21_Smoke", (0.66, 0.72, 0.76, 1.0), density_max=0.26)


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


def add_swept_tube(bm, pts, radii, segs=24, cap_end=False):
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
            a = math.tau*s/segs
            ring.append(bm.verts.new(p + (x_ax*math.cos(a) + y_ax*math.sin(a)) * r))
        rings.append(ring)
    for i in range(n-1):
        for s in range(segs):
            ns = (s+1)%segs; bm.faces.new((rings[i][s], rings[i][ns], rings[i+1][ns], rings[i+1][s]))
    bm.faces.new(list(reversed(rings[0])))
    if cap_end: bm.faces.new(rings[-1])


# ==============================================================================
# ARCHITECTURAL CONSTANTS
# ==============================================================================
HALL_HALF_W = 5.85
Y_START     = -6.2
Y_BACK      = 24.5
Z_SPRING    = 4.85
VAULT_RX    = 5.85
VAULT_RZ    = 3.75  # Crown Z = 8.60m

ARC_BAYS = [(-1.8, 3.6, 2.20), (5.0, 10.4, 2.20), (11.8, 17.2, 2.20)]
PIER_YS  = [-2.5, 4.3, 11.1, 17.9]


def vault_pt(theta, y, r_off=0.0):
    return Vector(((VAULT_RX+r_off)*math.cos(theta), y, Z_SPRING + (VAULT_RZ+r_off)*math.sin(theta)))


# ==============================================================================
# 1. BARREL VAULT + 4 RECEDING ORNATE FILIGREE GOLD-BRONZE CEILING GRATES!
# ==============================================================================
SKYLIGHTS = [
    ("Grate_0", math.pi*0.5 - 0.34, math.pi*0.5 + 0.34,  2.2,  5.2),
    ("Grate_1", math.pi*0.5 - 0.34, math.pi*0.5 + 0.34,  7.6, 10.6),
    ("Grate_2", math.pi*0.5 - 0.34, math.pi*0.5 + 0.34, 13.0, 16.0),
    ("Grate_3", math.pi*0.5 - 0.34, math.pi*0.5 + 0.34, 18.2, 20.8),
]

def dedup(vals, eps=0.015):
    s = sorted(vals); out = [s[0]]
    for v in s[1:]:
        if v - out[-1] > eps: out.append(v)
    return out

th_vals = dedup([math.pi*i/42.0 for i in range(43)] + [s[1] for s in SKYLIGHTS] + [s[2] for s in SKYLIGHTS], 0.012)
y_vals  = dedup([Y_START+(Y_BACK-Y_START)*i/42.0 for i in range(43)] + [s[3] for s in SKYLIGHTS] + [s[4] for s in SKYLIGHTS], 0.05)

def in_sky(tm, ym):
    return any(t0 <= tm <= t1 and y0 <= ym <= y1 for _, t0, t1, y0, y1 in SKYLIGHTS)

bm_vault = bmesh.new(); vg_in, vg_out = [], []
for y in y_vals:
    ri, ro = [], []
    for th in th_vals:
        ri.append(bm_vault.verts.new(vault_pt(th, y, 0.0))); ro.append(bm_vault.verts.new(vault_pt(th, y, 0.60)))
    vg_in.append(ri); vg_out.append(ro)
for yi in range(len(y_vals)-1):
    ym = 0.5*(y_vals[yi]+y_vals[yi+1])
    for ti in range(len(th_vals)-1):
        tm = 0.5*(th_vals[ti]+th_vals[ti+1])
        if in_sky(tm, ym): continue
        bm_vault.faces.new((vg_in[yi][ti], vg_in[yi+1][ti], vg_in[yi+1][ti+1], vg_in[yi][ti+1]))
        bm_vault.faces.new((vg_out[yi][ti], vg_out[yi][ti+1], vg_out[yi+1][ti+1], vg_out[yi+1][ti]))
add_bevel_box(bm_vault, (0, Y_START-0.5, 4.6), (HALL_HALF_W*2.3, 1.0, 10.0), bevel=0.0)
finish_bm(bm_vault, "H21_BarrelVault", m_vault_stone, col_arch, smooth=False, uv_scale=0.32)

# Ornate Gold-Bronze Filigree Acoustic Ceiling Grates (concentric rings + radial spokes + side gold trim!)
bm_grate = bmesh.new(); bm_sky_gl = bmesh.new()
for sname, t0, t1, y0, y1 in SKYLIGHTS:
    r_top = 0.52; ym = 0.5*(y0+y1); tm = 0.5*(t0+t1)
    # Ornate gold perimeter collar frame + crossbars + circular medallion filigree ring!
    add_cyl_between(bm_grate, vault_pt(t0, y0, -0.05), vault_pt(t0, y1, -0.05), 0.14, 0.14, 8)
    add_cyl_between(bm_grate, vault_pt(t1, y0, -0.05), vault_pt(t1, y1, -0.05), 0.14, 0.14, 8)
    for k in range(8):
        ta = t0+(t1-t0)*k/8; tb = t0+(t1-t0)*(k+1)/8
        add_cyl_between(bm_grate, vault_pt(ta, y0, -0.05), vault_pt(tb, y0, -0.05), 0.14, 0.14, 8)
        add_cyl_between(bm_grate, vault_pt(ta, y1, -0.05), vault_pt(tb, y1, -0.05), 0.14, 0.14, 8)
        add_cyl_between(bm_grate, vault_pt(ta, ym, 0.08),  vault_pt(tb, ym, 0.08),  0.075, 0.075, 6)
    for bi in range(1, 6):
        th_b = t0 + (t1-t0)*bi/6.0
        add_cyl_between(bm_grate, vault_pt(th_b, y0, 0.08), vault_pt(th_b, y1, 0.08), 0.055, 0.055, 6)
    # Central circular bronze filigree ring suspended inside grate!
    c_gr = vault_pt(tm, ym, 0.06)
    for k in range(20):
        a0 = math.tau*k/20; a1 = math.tau*(k+1)/20
        add_cyl_between(bm_grate, (c_gr.x+1.05*math.cos(a0), ym+1.05*math.sin(a0), c_gr.z),
                        (c_gr.x+1.05*math.cos(a1), ym+1.05*math.sin(a1), c_gr.z), 0.07, 0.07, 6, cap=False)
    v0 = bm_sky_gl.verts.new(vault_pt(t0, y0, r_top)); v1 = bm_sky_gl.verts.new(vault_pt(t1, y0, r_top))
    v2 = bm_sky_gl.verts.new(vault_pt(t1, y1, r_top)); v3 = bm_sky_gl.verts.new(vault_pt(t0, y1, r_top))
    bm_sky_gl.faces.new((v0, v3, v2, v1))

    # Vertical Cyan Volumetric God-Ray Spot descending straight down through the bronze ceiling grate!
    l_pos = vault_pt(tm, ym, -0.15)
    ld = bpy.data.lights.new(f"Lgt_H21_GrateRay_{sname}", type='SPOT')
    ld.color = (0.44, 0.90, 1.0); ld.energy = 16500.0
    ld.spot_size = math.radians(48); ld.spot_blend = 0.65; ld.shadow_soft_size = 0.55
    lo = bpy.data.objects.new(ld.name, ld); lo.location = l_pos
    lo.rotation_euler = (0.0, 0.0, 0.0); lo.visible_camera = False; col_lgt.objects.link(lo)

finish_bm(bm_grate,  "H21_FiligreeGoldGrates", m_grate_gold, col_arch, smooth=True,  uv_scale=0.80)
finish_bm(bm_sky_gl, "H21_GrateSkyGlows",      m_sky_em,     col_lgt,  smooth=False, auto_uv=False)


# ==============================================================================
# 2. ARCHED EAVESDROPPING ALCOVES, CARVED STONE BENCHES & 6 LISTENING HORNS!
# ==============================================================================
bm_side   = bmesh.new(); bm_trim = bmesh.new(); bm_bench = bmesh.new()
bm_horns  = bmesh.new(); bm_flng = bmesh.new(); bm_chains = bmesh.new()

for py in PIER_YS:
    for i in range(36):
        ta = math.pi*i/36; tb = math.pi*(i+1)/36
        for rw, rd in ((0.76, 0.22), (0.44, 0.40)):
            pts = [vault_pt(ta, py-rw*0.5, 0.08), vault_pt(ta, py+rw*0.5, 0.08), vault_pt(tb, py+rw*0.5, 0.08), vault_pt(tb, py-rw*0.5, 0.08),
                   vault_pt(ta, py-rw*0.5, -rd),  vault_pt(ta, py+rw*0.5, -rd),  vault_pt(tb, py+rw*0.5, -rd),  vault_pt(tb, py-rw*0.5, -rd)]
            vv = [bm_trim.verts.new(p) for p in pts]
            bm_trim.faces.new((vv[4], vv[7], vv[6], vv[5])); bm_trim.faces.new((vv[0], vv[3], vv[7], vv[4])); bm_trim.faces.new((vv[1], vv[5], vv[6], vv[2]))
    for sx in (-1, 1):
        add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.38), py, 0.25), (1.05, 1.48, 0.50), bevel=0.03)
        add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.32), py, 2.55), (0.86, 1.24, 4.10), bevel=0.03)
        add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.40), py, 4.72), (1.12, 1.54, 0.36), bevel=0.03)

for sx in (-1, 1):
    x_in = sx * HALL_HALF_W; x_out = sx * (HALL_HALF_W + 1.05)
    add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.16), 0.5*(Y_START+Y_BACK), 4.82), (0.60, Y_BACK-Y_START, 0.32), bevel=0.03)
    # Recessed back wall of alcoves (shallow 1.1m eavesdropping niche so horns mount cleanly on the niche stone!)
    add_bevel_box(bm_side, (sx*(HALL_HALF_W+1.25), 0.5*(Y_START+Y_BACK), 2.55), (0.50, Y_BACK-Y_START+1.0, 5.2), bevel=0.0)
    for ya, yb in ((Y_START, ARC_BAYS[0][0]), (ARC_BAYS[0][1], ARC_BAYS[1][0]), (ARC_BAYS[1][1], ARC_BAYS[2][0]), (ARC_BAYS[2][1], Y_BACK)):
        add_bevel_box(bm_side, (sx*(HALL_HALF_W+0.52), 0.5*(ya+yb), 2.50), (1.05, yb-ya, 5.0), bevel=0.02)

    for bi, (y0, y1, ar) in enumerate(ARC_BAYS):
        yc = 0.5*(y0+y1); spr_z = 2.45; top_z = 4.85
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
            add_cyl_between(bm_trim, (sx*(HALL_HALF_W-0.12), ya0, za0), (sx*(HALL_HALF_W-0.12), ya1, za1), 0.15, 0.15, 8)

        # --- CARVED QIN STONE EAVESDROPPING BENCH INSIDE EVERY ALCOVE! ---
        bx_b = sx * (HALL_HALF_W + 0.35)
        add_bevel_box(bm_trim,  (bx_b, yc, 0.52), (0.95, 3.65, 0.14), bevel=0.025)          # Seat slab
        add_bevel_box(bm_trim,  (bx_b, yc-1.45, 0.24), (0.85, 0.32, 0.48), bevel=0.02)      # Left leg
        add_bevel_box(bm_trim,  (bx_b, yc+1.45, 0.24), (0.85, 0.32, 0.48), bevel=0.02)      # Right leg
        add_bevel_box(bm_bench, (sx*(HALL_HALF_W+0.78), yc, 1.05), (0.22, 3.55, 0.96), bevel=0.03)  # Carved backrest!
        for sy_a in (-1.68, 1.68):
            add_bevel_box(bm_trim, (bx_b, yc+sy_a, 0.86), (0.95, 0.24, 0.62), bevel=0.03)   # Curved armrest

        # --- SLEEK S-CURVED VERDIGRIS-BRONZE EAR-TRUMPET LISTENING HORN (EXACT 1-to-1 PROPORTIONS!) ---
        inw = -sx
        hz = 3.15 if bi == 0 else (3.08 if bi == 1 else 2.98)
        h_pts = [
            (sx*(HALL_HALF_W+1.05), yc, hz+0.12),
            (sx*(HALL_HALF_W+0.55), yc, hz+0.02),
            (sx*(HALL_HALF_W+0.12), yc-0.06, hz-0.44),
            (sx*(HALL_HALF_W-0.28), yc-0.14, hz-0.68),
            (sx*(HALL_HALF_W-0.68), yc-0.22, hz-0.58),
            (sx*(HALL_HALF_W-1.02), yc-0.30, hz-0.36),
        ]
        h_rad = [0.22, 0.22, 0.21, 0.22, 0.30, 0.44]
        add_swept_tube(bm_horns, h_pts, h_rad, segs=24, cap_end=False)
        # Flanged open brass lip ring + dark recessed interior throat
        p_end = Vector(h_pts[-1]); t_end = (p_end - Vector(h_pts[-2])).normalized()
        add_cyl_between(bm_flng, p_end - t_end*0.04, p_end + t_end*0.03, 0.46, 0.47, 24, cap=False)
        add_swept_tube(bm_horns, [Vector(h_pts[-3]), Vector(h_pts[-2]), p_end], [0.16, 0.24, 0.39], segs=24, cap_end=False)
        # Wall flange + mid elbow flange collar
        add_cyl_between(bm_flng, h_pts[1], (h_pts[1][0]+inw*0.12, h_pts[1][1], h_pts[1][2]), 0.30, 0.30, 20)
        add_cyl_between(bm_flng, (h_pts[3][0]-inw*0.05, h_pts[3][1], h_pts[3][2]), (h_pts[3][0]+inw*0.05, h_pts[3][1], h_pts[3][2]), 0.26, 0.26, 18)

        # Hanging iron chain & ring dangling beside the listening horn
        cx_c = sx*(HALL_HALF_W + 0.15); cy_c = yc - 1.15
        for zi in range(12):
            add_cyl_between(bm_chains, (cx_c, cy_c, 4.2 - zi*0.18), (cx_c, cy_c, 4.04 - zi*0.18), 0.028, 0.028, 6)
        add_cyl_between(bm_chains, (cx_c, cy_c-0.12, 1.95), (cx_c, cy_c+0.12, 1.95), 0.03, 0.03, 8)

# Far Back Wall with Misty Central Arched Portal
AR_B = 2.65; SZ_B = 3.20
for sx in (-1, 1):
    fw = (HALL_HALF_W + 0.5) - AR_B
    add_bevel_box(bm_side, (sx*(AR_B+fw*0.5), Y_BACK+0.5, 4.4), (fw, 1.0, 9.2), bevel=0.02)
    add_bevel_box(bm_trim, (sx*(AR_B+0.42), Y_BACK-0.15, 1.8), (0.85, 0.55, 3.6), bevel=0.03)
for k in range(20):
    a0 = math.pi*k/20; a1 = math.pi*(k+1)/20
    x0, z0 = AR_B*math.cos(a0), SZ_B+AR_B*math.sin(a0); x1, z1 = AR_B*math.cos(a1), SZ_B+AR_B*math.sin(a1)
    v0 = bm_side.verts.new((x0, Y_BACK, z0)); v1 = bm_side.verts.new((x1, Y_BACK, z1))
    v2 = bm_side.verts.new((x1, Y_BACK, 9.0)); v3 = bm_side.verts.new((x0, Y_BACK, 9.0))
    bm_side.faces.new((v0, v1, v2, v3))
    add_cyl_between(bm_trim, (x0, Y_BACK-0.14, z0), (x1, Y_BACK-0.14, z1), 0.18, 0.18, 8)
add_bevel_box(bm_side, (0, Y_BACK+3.8, 3.5), (7.0, 0.6, 8.0), bevel=0.0)

finish_bm(bm_side,   "H21_CryptAlcovesAndBack", m_arch_stone,  col_arch, smooth=False, uv_scale=0.34)
finish_bm(bm_trim,   "H21_PiersRibsBenches",    m_arch_stone,  col_arch, smooth=False, uv_scale=0.40)
finish_bm(bm_bench,  "H21_BenchQinReliefs",     m_bench_carve, col_prop, smooth=False, uv_scale=0.68)
finish_bm(bm_horns,  "H21_BronzeListeningHorns", m_horn_verd,  col_prop, smooth=True,  uv_scale=0.65)
finish_bm(bm_flng,   "H21_HornGoldRims",        m_grate_gold,  col_prop, smooth=True,  uv_scale=0.90)
finish_bm(bm_chains, "H21_WallChains",          m_chain_iron,  col_prop, smooth=True,  uv_scale=1.20)


# ==============================================================================
# 3. WET FLOOR, 4 BRAZIERS, VOLUMETRIC MIST & SYMMETRICAL CRYPT CAMERA!
# ==============================================================================
bm_sub = bmesh.new(); add_bevel_box(bm_sub, (0, 9.0, -0.065), (16.0, 36.0, 0.12), bevel=0.0)
finish_bm(bm_sub, "H21_SubFloor", m_sub_bed, col_arch, smooth=False, auto_uv=False)

bm_fl = bmesh.new(); rng_f = random.Random(202621); yc = Y_START-0.5; ri = 0
while yc < Y_BACK + 4.0:
    rh = rng_f.uniform(0.76, 1.12); xc = -HALL_HALF_W-0.6 + (0.40 if ri%2 else 0.0)
    while xc < HALL_HALF_W + 0.6:
        sw = rng_f.uniform(0.84, 1.32); gap = rng_f.uniform(0.015, 0.026)
        cx, cy = xc+sw*0.5, yc+rh*0.5; dz = rng_f.uniform(-0.008, 0.010)
        vv = add_bevel_box(bm_fl, (cx, cy, -0.025+dz), (sw-gap, rh-gap, 0.075), bevel=0.014)
        bmesh.ops.rotate(bm_fl, cent=(cx, cy, 0.0), matrix=Matrix.Rotation(rng_f.uniform(-0.007,0.007), 3, 'X'), verts=vv)
        xc += sw
    yc += rh; ri += 1
finish_bm(bm_fl, "H21_Wet3DFlagstones", m_floor_wet, col_arch, smooth=False, uv_scale=0.38)

bm_braz = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()
for bx, by, sc, en, sd in ((-3.85, 8.2, 0.90, 950.0, 901), (3.85, 6.4, 0.96, 1050.0, 902),
                           (-3.85, 17.5, 0.82, 780.0, 903), (3.85, 17.5, 0.82, 780.0, 904)):
    zb = 0.88*sc; br = 0.42*sc
    for k in range(3):
        a = math.radians(30+120*k); ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braz, (bx+ca*br*0.84, by+sa*br*0.84, 0), (bx+ca*br*0.58, by+sa*br*0.58, zb-0.08*sc), 0.026*sc, 0.032*sc, 8)
    add_cyl_between(bm_braz, (bx, by, zb-0.22*sc), (bx, by, zb), br*0.54, br*0.98, 18)
    rng = random.Random(sd)
    for k in range(5):
        ox, oy = rng.uniform(-0.08,0.08)*sc, rng.uniform(-0.08,0.08)*sc
        add_cyl_between(bm_fl_c, (bx+ox, by+oy, zb+0.04*sc), (bx+ox*0.4, by+oy*0.4, zb+rng.uniform(0.32,0.52)*sc), 0.068*sc, 0.008*sc, 7)
    for k in range(7):
        a = math.tau*k/7; ox, oy = math.cos(a)*0.12*sc, math.sin(a)*0.12*sc
        add_cyl_between(bm_fl_o, (bx+ox, by+oy, zb+0.02*sc), (bx+ox*0.5, by+oy*0.5, zb+rng.uniform(0.40,0.64)*sc), 0.062*sc, 0.008*sc, 7)
    ld = bpy.data.lights.new(f"Lgt_H21_Braz_{sd}", type='POINT')
    ld.color = (1.0, 0.42, 0.08); ld.energy = en; ld.shadow_soft_size = 0.28
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by, zb + 0.55*sc); col_lgt.objects.link(lo)
    bm_sm = bmesh.new(); bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
    sm_m = bpy.data.meshes.new(f"H21_Smoke_{sd}"); bm_sm.to_mesh(sm_m); bm_sm.free()
    sm_o = bpy.data.objects.new(sm_m.name, sm_m); sm_o.location = (bx, by, zb+1.55*sc)
    sm_o.scale = (0.48*sc, 0.48*sc, 1.55*sc); sm_o.data.materials.append(m_smoke); col_prop.objects.link(sm_o)

finish_bm(bm_braz, "H21_Braziers",    m_chain_iron, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_fl_c, "H21_FlamesCore",  m_fire_core,  col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_o, "H21_FlamesOuter", m_fire_outer, col_lgt,  smooth=True,  auto_uv=False)

world = bpy.data.worlds.new("H21_World"); scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.008, 0.020, 0.028, 1.0); w_b.inputs["Strength"].default_value = 0.22
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

bm_vol = bmesh.new(); add_bevel_box(bm_vol, (0.0, 11.5, 4.8), (11.5, 22.0, 8.2), bevel=0.0)
vm = bpy.data.meshes.new("H21_MistVol"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm); vo.data.materials.append(make_vol_plume_mat("H21_CyanMist", (0.50, 0.90, 1.0, 1.0), density_max=0.032))
col_lgt.objects.link(vo)

for ly, en in ((1.0, 2600.0), (9.5, 3200.0), (18.5, 3200.0)):
    ld = bpy.data.lights.new(f"Lgt_H21_CyanFill_{int(ly)}", type='AREA')
    ld.color = (0.38, 0.88, 1.0); ld.energy = en; ld.size = 5.5
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (0.0, ly, 7.2)
    lo.visible_camera = False; lo.visible_glossy = True; lo.visible_volume_scatter = False; col_lgt.objects.link(lo)
# Cool cyan upward bounce so overhead vault stonework matches concept art's icy teal tone!
ld_up = bpy.data.lights.new("Lgt_H21_VaultUpCyan", type='AREA')
ld_up.color = (0.32, 0.82, 1.0); ld_up.energy = 2800.0; ld_up.size = 9.0
lo_up = bpy.data.objects.new(ld_up.name, ld_up); lo_up.location = (0.0, 8.0, 1.2)
lo_up.rotation_euler = (math.pi, 0.0, 0.0)
lo_up.visible_camera = False; lo_up.visible_glossy = False; lo_up.visible_volume_scatter = False; col_lgt.objects.link(lo_up)

cam_data = bpy.data.cameras.new("H21_MainCam")
cam_data.lens = 18.5; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H21_MainCam", cam_data)
cam_obj.location = (0.0, -4.65, 1.85)
cam_obj.rotation_euler = (Vector((0.0, Y_BACK, 3.65)) - cam_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()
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
print(f"[H21_B1] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H21_B1] Render complete -> {OUT_JPG}", flush=True)
