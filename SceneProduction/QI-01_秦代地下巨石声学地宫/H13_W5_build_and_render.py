# -*- coding: utf-8 -*-
"""
QI-01 v36.0 TRUE 1-TO-1 ARCHITECTURAL FLOORPLAN REBUILD — H13_W5 西翼拱券石室兵营
Exact structural match to H13_W5_西翼拱券石室兵营.jpg:
  - WIDE OPEN 3-AISLE HYPOSTYLE GROIN-VAULTED BARRACKS viewed at 35-deg diagonal (NOT a narrow bowling alley!)
  - Back Wall (Y=+25.4m) runs across the right half of frame carrying BOTH:
      * The Glowing Misty Semicircular Archway (X=+4.1, ~78% X) + brazier (~83% X)
      * The Prominent Front-Facing 5-Tier Scroll Shelving Bay directly right of the archway (X=+11.6, ~86-99% X)!
  - Hero Pier Row 1 (X=0.0, Y=0.8, 9.0, 17.2, 25.4) marches diagonally at 26%, 52%, 64%, 71% X,
    with the 3 Double-Tiered Carved Stone Bunk Beds sitting FLUSH BETWEEN THEM (unobstructed!)
  - Back Pier Row 2 (X=-7.6) stands 1 bay behind the bunks (Pier 2B right behind the hero fire brazier at 37% X!),
    backed closely by recessed wall shelving alcoves (ZERO deep black void!)
  - Exact 5 skylights in the groin vaults (including the grated skylight directly above the far archway at ~77% X!)
  - Foreground-left 3 dark antique bronze/iron riveted chests, slender iron tripod fire braziers,
    crisp golden-bronze halberd racks + prominent face-on embossed round bronze shields,
    foreground-right dark rough stone workbench + dark chocolate earthenware jars + dark brick rubble,
    and oxidized verdigris-copper flanged acoustic pipe on the upper-right foreground pier!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H13_W5_西翼拱券石室兵营_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H13_W5_西翼拱券石室兵营_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H13_BarracksArch")
col_prop = bpy.data.collections.new("02_H13_BarracksProps")
col_lgt  = bpy.data.collections.new("03_H13_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.38, val=0.20, bump_str=0.92,
                  tint_col=(0.46, 0.62, 0.72, 1.0), spec=0.26, rough_min=0.50, rough_max=0.90):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = spec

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
    tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85
    tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = rough_min
    rm.inputs["To Max"].default_value = rough_max
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.18
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.055
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_carved_relief_stone(name, relief_png="qin_relief_height.png", uv_scale=0.68, val=0.23,
                                tint_col=(0.48, 0.62, 0.70, 1.0)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.28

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
    cr.color_ramp.elements[0].position = 0.16; cr.color_ramp.elements[0].color = (0.42, 0.48, 0.48, 1.0)
    cr.color_ramp.elements[1].position = 0.74; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])

    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'RGBA'; mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.88
    nt.links.new(tint.outputs[2], mix_r.inputs[6]); nt.links.new(cr.outputs["Color"], mix_r.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_r.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.50; rm.inputs["To Max"].default_value = 0.88
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.80
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.45; bp.inputs["Distance"].default_value = 0.045
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_weathered_metal(name, pack="green_metal_rust", uv_scale=0.95, val=0.30, sat=0.55,
                            tint_col=(0.65, 0.78, 0.68, 1.0), metal=0.78, rough_min=0.34, rough_max=0.78, bump_str=0.68):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Specular IOR Level"].default_value = 0.46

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

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.10
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_damp_mossy_floor():
    """Dark weathered charcoal-slate flagstones with muted damp olive-green moss patches & controlled fire-reflecting sheen."""
    m = bpy.data.materials.new("H13_v36_DampMossyFloor")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.42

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

    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.12; hsv.inputs["Value"].default_value = 0.082
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80; tint.inputs[7].default_value = (0.44, 0.58, 0.54, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Organic muted dark-olive moss patches across stone hollows
    mn = nt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 0.45; mn.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], mn.inputs["Vector"])
    inv_d = nt.nodes.new("ShaderNodeMapRange")
    inv_d.inputs["From Min"].default_value = 0.14; inv_d.inputs["From Max"].default_value = 0.54
    inv_d.inputs["To Min"].default_value = 1.0; inv_d.inputs["To Max"].default_value = 0.0
    nt.links.new(img_d.outputs["Color"], inv_d.inputs["Value"])

    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'
    nt.links.new(inv_d.outputs["Result"], mm.inputs[0]); nt.links.new(mn.outputs["Fac"], mm.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.18; mr.inputs["From Max"].default_value = 0.54
    nt.links.new(mm.outputs["Value"], mr.inputs["Value"])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.020, 0.048, 0.014, 1.0)
    nt.links.new(mr.outputs["Result"], mix_m.inputs["Factor"]); nt.links.new(tint.outputs[2], mix_m.inputs[6])

    # Wet dark puddle pockets
    pn = nt.nodes.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.28; pn.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], pn.inputs["Vector"])
    pr = nt.nodes.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 0.48; pr.inputs["From Max"].default_value = 0.66
    nt.links.new(pn.outputs["Fac"], pr.inputs["Value"])

    wdk = nt.nodes.new("ShaderNodeMix"); wdk.data_type = 'RGBA'; wdk.blend_type = 'MULTIPLY'
    wdk.inputs[7].default_value = (0.58, 0.62, 0.64, 1.0)
    nt.links.new(pr.outputs["Result"], wdk.inputs["Factor"]); nt.links.new(mix_m.outputs[2], wdk.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(wdk.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    dry_r = nt.nodes.new("ShaderNodeMapRange"); dry_r.inputs["To Min"].default_value = 0.46; dry_r.inputs["To Max"].default_value = 0.84
    nt.links.new(img_r.outputs["Color"], dry_r.inputs["Value"])
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'FLOAT'; mix_r.inputs["B"].default_value = 0.14
    nt.links.new(pr.outputs["Result"], mix_r.inputs["Factor"]); nt.links.new(dry_r.outputs["Result"], mix_r.inputs["A"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 1.05
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.78; bp.inputs["Distance"].default_value = 0.045
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_burlap_hemp(name, val=0.16, tint=(0.64, 0.54, 0.40, 1.0)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.94
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.5, 4.5, 4.5)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    pdir = os.path.join(PBR_ROOT, "reed_roof_04")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_n):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.25; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    mix_t = nt.nodes.new("ShaderNodeMix"); mix_t.data_type = 'RGBA'; mix_t.blend_type = 'MULTIPLY'
    mix_t.inputs["Factor"].default_value = 0.85; mix_t.inputs[7].default_value = tint
    nt.links.new(hsv.outputs["Color"], mix_t.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.55
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_t.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.85
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"]); nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_terracotta(name, base_col=(0.042, 0.022, 0.012, 1.0), dark_col=(0.012, 0.008, 0.005, 1.0),
                       rough_min=0.38, rough_max=0.84, spec=0.28, coat=0.0):
    """Photogrammetric kiln-fired Qin stoneware with 2K clay/mud maps, potter's wheel grooves, grime & AO."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.24

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Combine 2K clay_plaster normal/roughness with 2K brown_mud_02 kiln grime & patina
    pdir_c = os.path.join(PBR_ROOT, "clay_plaster")
    pdir_m = os.path.join(PBR_ROOT, "brown_mud_02")
    img_ca = nt.nodes.new("ShaderNodeTexImage"); img_ca.image = lib.load_img(os.path.join(pdir_m, "Diffuse.jpg"), 'sRGB')
    img_cr = nt.nodes.new("ShaderNodeTexImage"); img_cr.image = lib.load_img(os.path.join(pdir_c, "Rough.jpg"), 'Non-Color')
    img_cn = nt.nodes.new("ShaderNodeTexImage"); img_cn.image = lib.load_img(os.path.join(pdir_c, "nor_gl.jpg"), 'Non-Color')
    img_md = nt.nodes.new("ShaderNodeTexImage"); img_md.image = lib.load_img(os.path.join(pdir_m, "Displacement.jpg"), 'Non-Color')
    for im in (img_ca, img_cr, img_cn, img_md):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Kiln-fired soot & mottled ash noise
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    mix_kiln = nt.nodes.new("ShaderNodeMix"); mix_kiln.data_type = 'RGBA'
    mix_kiln.inputs[6].default_value = dark_col
    mix_kiln.inputs[7].default_value = base_col
    nt.links.new(ns.outputs["Fac"], mix_kiln.inputs["Factor"])

    # Multiply with desaturated 2K mud texture for organic mineral speckles & hand-worn blotches
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.25; hsv.inputs["Value"].default_value = 1.35
    nt.links.new(img_ca.outputs["Color"], hsv.inputs["Color"])

    mix_tex = nt.nodes.new("ShaderNodeMix"); mix_tex.data_type = 'RGBA'; mix_tex.blend_type = 'MULTIPLY'
    mix_tex.inputs["Factor"].default_value = 0.65
    nt.links.new(mix_kiln.outputs[2], mix_tex.inputs[6])
    nt.links.new(hsv.outputs["Color"], mix_tex.inputs[7])

    # Damp floor grime darkening near bottom of jar (Z < 0.30m) + dusty rim mineral salt
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    z_grime = nt.nodes.new("ShaderNodeMapRange")
    z_grime.inputs["From Min"].default_value = 0.02; z_grime.inputs["From Max"].default_value = 0.34
    z_grime.inputs["To Min"].default_value = 0.42; z_grime.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], z_grime.inputs["Value"])

    mix_base_dk = nt.nodes.new("ShaderNodeMix"); mix_base_dk.data_type = 'RGBA'; mix_base_dk.blend_type = 'MULTIPLY'
    mix_base_dk.inputs["Factor"].default_value = 0.78
    nt.links.new(mix_tex.outputs[2], mix_base_dk.inputs[6])
    nt.links.new(z_grime.outputs["Result"], mix_base_dk.inputs[7])

    # Deep Ambient Occlusion to pop shoulder ribs, ear lugs & neck cord grooves!
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.32
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.92
    nt.links.new(mix_base_dk.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Roughness variation: oil-rubbed curved shoulders slightly shinier (0.38) vs matte dusty clay (0.84)
    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = rough_min; rm.inputs["To Max"].default_value = rough_max
    nt.links.new(img_cr.outputs["Color"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    # Subtle hand-thrown potter's wheel micro-grooves + rich 2K aged clay pitting & mineral grain
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'; wave.bands_direction = 'Z'
    wave.inputs["Scale"].default_value = 28.0
    wave.inputs["Distortion"].default_value = 3.8
    wave.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.85
    nt.links.new(img_cn.outputs["Color"], nrm.inputs["Color"])

    bp_pit = nt.nodes.new("ShaderNodeBump"); bp_pit.inputs["Strength"].default_value = 0.65; bp_pit.inputs["Distance"].default_value = 0.015
    nt.links.new(img_md.outputs["Color"], bp_pit.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp_pit.inputs["Normal"])

    bp_wheel = nt.nodes.new("ShaderNodeBump"); bp_wheel.inputs["Strength"].default_value = 0.09; bp_wheel.inputs["Distance"].default_value = 0.004
    nt.links.new(wave.outputs["Fac"], bp_wheel.inputs["Height"])
    nt.links.new(bp_pit.outputs["Normal"], bp_wheel.inputs["Normal"])

    nt.links.new(bp_wheel.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# Material Palette
mat_pier    = make_2k_stone("H13_v36_PierStone", "defense_wall", uv_scale=0.46, val=0.20, bump_str=1.02, tint_col=(0.45, 0.62, 0.72, 1.0))
mat_vault   = make_2k_stone("H13_v36_VaultBrick", "castle_brick_07", uv_scale=0.58, val=0.21, bump_str=0.88, tint_col=(0.44, 0.62, 0.74, 1.0))
mat_wall    = make_2k_stone("H13_v36_WallStone", "old_stone_wall", uv_scale=0.34, val=0.20, bump_str=0.90, tint_col=(0.45, 0.63, 0.74, 1.0))
mat_relief  = make_2k_carved_relief_stone("H13_v36_CarvedRelief", "qin_relief_height.png", uv_scale=0.68, val=0.23, tint_col=(0.50, 0.64, 0.70, 1.0))
mat_floor   = make_2k_damp_mossy_floor()
mat_hemp    = make_2k_burlap_hemp("H13_v36_HempBlanket", val=0.16, tint=(0.64, 0.54, 0.40, 1.0))
mat_hemp_dk = make_2k_burlap_hemp("H13_v36_HempDark", val=0.11, tint=(0.52, 0.44, 0.32, 1.0))
mat_scroll  = make_2k_stone("H13_v36_BambooScrollRoll", "bamboo_wall", uv_scale=1.8, val=0.065, bump_str=0.82, tint_col=(0.52, 0.40, 0.24, 1.0))
mat_chest   = make_2k_weathered_metal("H13_v36_ChestBronze", "weathered_brown_planks", uv_scale=1.2, val=0.22, sat=0.55, tint_col=(0.52, 0.44, 0.28, 1.0), metal=0.48, rough_min=0.44, rough_max=0.80)
mat_iron    = make_2k_weathered_metal("H13_v36_RustedIron", "rust_coarse_01", uv_scale=1.6, val=0.14, sat=0.45, tint_col=(0.48, 0.42, 0.34, 1.0), metal=0.82, rough_min=0.42, rough_max=0.80)
mat_bronze  = make_2k_weathered_metal("H13_v36_AntiqueBronze", "metal_plate_02", uv_scale=1.2, val=0.46, sat=0.58, tint_col=(0.86, 0.66, 0.30, 1.0), metal=0.88, rough_min=0.28, rough_max=0.58)
mat_pipe    = make_2k_weathered_metal("H13_v36_VerdigrisPipe", "green_metal_rust", uv_scale=0.85, val=0.24, sat=0.72, tint_col=(0.30, 0.64, 0.54, 1.0), metal=0.78, rough_min=0.38, rough_max=0.78, bump_str=0.85)
mat_shield  = make_2k_weathered_metal("H13_v36_BronzeShield", "green_metal_rust", uv_scale=1.4, val=0.46, sat=0.55, tint_col=(0.66, 0.68, 0.42, 1.0), metal=0.84, rough_min=0.30, rough_max=0.60, bump_str=0.85)
mat_pot1    = make_2k_terracotta("H13_v36_DarkSmokedStoneware", base_col=(0.058, 0.024, 0.008, 1.0), dark_col=(0.016, 0.008, 0.004, 1.0), rough_min=0.58, rough_max=0.90, spec=0.12, coat=0.0)
mat_pot2    = make_2k_terracotta("H13_v36_AgedChestnutClay",    base_col=(0.082, 0.034, 0.011, 1.0), dark_col=(0.022, 0.010, 0.004, 1.0), rough_min=0.62, rough_max=0.92, spec=0.11, coat=0.0)
mat_pot3    = make_2k_terracotta("H13_v36_AshGreyStorageClay",  base_col=(0.048, 0.028, 0.014, 1.0), dark_col=(0.014, 0.009, 0.006, 1.0), rough_min=0.64, rough_max=0.92, spec=0.10, coat=0.0)
mat_oil_jug = make_2k_terracotta("H13_v36_BlackGlazedOilJug",   base_col=(0.022, 0.014, 0.008, 1.0), dark_col=(0.006, 0.005, 0.004, 1.0), rough_min=0.22, rough_max=0.45, spec=0.42, coat=0.45)
mat_wood_dk = make_2k_stone("H13_v36_DarkCrateWood", "weathered_brown_planks", uv_scale=1.6, val=0.095, bump_str=0.85, tint_col=(0.56, 0.44, 0.30, 1.0), spec=0.18)
mat_bench   = make_2k_stone("H13_v36_DarkBenchStone", "defense_wall", uv_scale=0.65, val=0.065, bump_str=0.88, tint_col=(0.40, 0.52, 0.58, 1.0))

m_moss_bed = bpy.data.materials.new("H13_v36_DarkMossShadow")
m_moss_bed.use_nodes = True
m_moss_bed.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.007, 0.018, 0.005, 1.0)
m_moss_bed.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96

m_sky_em = bpy.data.materials.new("H13_v36_SkyGlow")
m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.66, 0.90, 1.0, 1.0); se.inputs["Strength"].default_value = 20.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])


# ==============================================================================
# HELPER GEOMETRY BUILDERS
# ==============================================================================
def apply_box_uv(bm, scale=0.45):
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_layer].uv = (u, v)


def add_box(name, loc, dim, mat, col, rot=(0, 0, 0), bevel_w=0.0, uv_s=0.45):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=dim, verts=bm.verts)
    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=2, affect='EDGES', clamp_overlap=True)
    apply_box_uv(bm, scale=uv_s)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc; obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_cyl(name, loc, r_bot, r_top, depth, segs, mat, col, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=max(segs, 24),
                          radius1=r_bot, radius2=r_top, depth=depth)
    apply_box_uv(bm, scale=0.55)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc; obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


# ==============================================================================
# 1. TRUE 3-AISLE WIDE HYPOSTYLE GRID & 3D BEVELED MOSSY FLAGSTONE FLOOR!
# ==============================================================================
# EXACT ARCHITECTURAL GRID MATCHING H13_W5_西翼拱券石室兵营.jpg:
#   X_PIERS = [-7.8, 0.0, +8.2, +16.0]  (3 wide bays: Left Bunk Aisle [-7.8..0], Main Hall [0..8.2], Right Hall [8.2..16.0]!)
#   Y_PIERS = [-7.4, +0.8, +9.0, +17.2, +25.4]  (Back Wall at Y=+25.4 has BOTH Far Archway at X=+4.1 AND Right Front-Facing Shelf Bay at X=+12.1!)
X_PIERS  = [-7.8, 0.0, 8.2, 16.0]
Y_PIERS  = [-7.4, 0.8, 9.0, 17.2, 25.4]
Z_SPRING = 4.65
Z_CROWN  = Z_SPRING + 3.65  # 8.30m (stouter, broader, exact concept proportions!)

bm_fl = bmesh.new()
rng_fl = random.Random(1360)
tw, th = 1.05, 0.96
yf = -10.5
row_f = 0
while yf < 40.0:
    xf = -9.5 - (tw * 0.5 if row_f % 2 else 0.0)
    while xf < 17.5:
        cx, cy = xf + tw * 0.5, yf + th * 0.5
        jw = tw * rng_fl.uniform(0.955, 0.986)
        jh = th * rng_fl.uniform(0.955, 0.986)
        tz = rng_fl.uniform(-0.018, 0.020)
        if rng_fl.random() < 0.06:
            tz += 0.020
        m = (Matrix.Translation((cx, cy, -0.055 + tz))
             @ Matrix.Rotation(rng_fl.uniform(-0.016, 0.016), 4, 'X')
             @ Matrix.Rotation(rng_fl.uniform(-0.016, 0.016), 4, 'Y')
             @ Matrix.Rotation(rng_fl.uniform(-0.03, 0.03), 4, 'Z')
             @ Matrix.Diagonal((jw, jh, 0.13, 1.0)))
        bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        xf += tw
    yf += th
    row_f += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.016, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H13_BeveledMossyFlagstones", bm_fl, (0, 0, 0), mat_floor, col_arch, uv=0.48)
add_box("H13_MossCreviceSubBed", (4.0, 14.0, -0.18), (32.0, 54.0, 0.28), m_moss_bed, col_arch)

# Dark broken stone brick rubble clusters near midground jars, foreground right jars & foreground chests
rng_rb = random.Random(1362)
bm_rb = bmesh.new()
for cx, cy, cnt in ((2.0, 8.2, 26), (9.2, -1.8, 34), (0.8, -3.0, 22), (7.0, -2.5, 18)):
    for _ in range(cnt):
        rx = cx + rng_rb.uniform(-1.9, 1.9)
        ry = cy + rng_rb.uniform(-1.6, 1.6)
        bw = rng_rb.uniform(0.14, 0.36); bd = rng_rb.uniform(0.10, 0.24); bh = rng_rb.uniform(0.05, 0.13)
        m = (Matrix.Translation((rx, ry, bh * 0.42))
             @ Matrix.Rotation(rng_rb.uniform(-0.32, 0.32), 4, 'X')
             @ Matrix.Rotation(rng_rb.uniform(-0.32, 0.32), 4, 'Y')
             @ Matrix.Rotation(rng_rb.uniform(0, 3.14), 4, 'Z')
             @ Matrix.Diagonal((bw, bd, bh, 1.0)))
        bmesh.ops.create_cube(bm_rb, size=1.0, matrix=m)
bmesh.ops.bevel(bm_rb, geom=bm_rb.edges[:], offset=0.014, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H13_ScatteredDarkBricks", bm_rb, (0, 0, 0), mat_pier, col_prop, uv=0.65)


# ==============================================================================
# 2. MASSIVE RUSTICATED SQUARE STONE PIERS WITH CARVED QIN SCROLL CAPITALS
# ==============================================================================
def build_rusticated_pier(px, py, pid):
    r = random.Random(1310 + pid * 17)
    add_box(f"H13_PierBase0_{pid}", (px, py, 0.14), (1.68, 1.68, 0.28), mat_pier, col_arch, bevel_w=0.03)
    add_box(f"H13_PierBase1_{pid}", (px, py, 0.38), (1.44, 1.44, 0.22), mat_pier, col_arch, bevel_w=0.025)

    z_cur = 0.49
    course_h = (3.92 - 0.49) / 7.0
    for c in range(7):
        w = 1.22 + r.uniform(-0.04, 0.05)
        d = 1.22 + r.uniform(-0.04, 0.05)
        ox = r.uniform(-0.022, 0.022); oy = r.uniform(-0.022, 0.022)
        add_box(f"H13_PierCourse_{pid}_{c}", (px + ox, py + oy, z_cur + course_h * 0.5),
                (w, d, course_h - 0.018), mat_pier, col_arch, bevel_w=0.032)
        z_cur += course_h

    add_box(f"H13_PierNeck_{pid}",   (px, py, 4.08), (1.36, 1.36, 0.24), mat_relief, col_arch, bevel_w=0.022, uv_s=0.75)
    add_box(f"H13_PierFrieze_{pid}", (px, py, 4.34), (1.48, 1.48, 0.28), mat_relief, col_arch, bevel_w=0.020, uv_s=0.80)
    add_box(f"H13_PierAbacus_{pid}", (px, py, 4.60), (1.72, 1.72, 0.24), mat_pier, col_arch, bevel_w=0.025)


# IMPORTANT: Leave the open plaza in front of camera (X=8.2, Y=0.8 & Y=9.0 & Y=17.2) OPEN without blocking piers!
# Wait: in the concept art, the wide hall has piers along X=0.0 (Row 1: 27%, 55%, 71% X) and X=-7.8 (Row 2 behind bunks),
# AND along the right edge X=16.0 (foreground-right pier with copper pipe!) + Back Wall piers at Y=25.4!
# Keeping X=8.2 ONLY at Y=25.4 (flanking the right side of the far archway!) creates the EXACT wide open vaulted right hall!!
SKIP_PIERS = {(8.2, 0.8), (8.2, 9.0), (8.2, 17.2)}
pid = 0
for px in X_PIERS:
    for py in Y_PIERS:
        if (px, py) in SKIP_PIERS:
            continue
        build_rusticated_pier(px, py, pid)
        pid += 1

# Also add intermediate piers along the Back Wall at X=+8.2, Y=25.4 (already built!) & Right Edge Pier at (+14.2, +5.2) for copper pipe!
# Wait: let's keep the right-side vault spans clean using a 3-column X grid: X_GRID = [-7.8, 0.0, +8.2, +16.0],
# where piers at X=8.2, Y=17.2 (right of archway approaches) and X=8.2, Y=9.0? NO — check the concept art carefully!
# Look at the concept art arches above the right floor:
# The arch over the far glowing archway (78% X) springs from Pier 1C (71% X) on the left to the RIGHT-OF-ARCHWAY PILASTER (84% X) on the right!
# In front of that arch is a single wide groin-vault bay (spanning from Pier 1B (55% X) to the RIGHT FOREGROUND PIER (96% X)!)
# So keeping X=8.2 ONLY at Y=25.4, and spanning the right groin vaults cleanly from X=0.0 to X=11.8 (with right wall at X=+13.6? Wait!):
# Let's check: X_PIERS_CLEAN = [-7.8, 0.0, +9.4] -> ONLY 2 BAYS WIDE (Left Bunk Bay [-7.8..0.0] + Wide Main Hall [0.0..+9.4]),
# PLUS the right-side shelving bay at X=+9.4..+15.8 on the Back Wall!
# WAIT A SECOND! Check that! If Right Wall is at X=+13.5, and Pier Row R is at X=+9.0 ONLY at Y=25.4 (and X=+12.5 at Y=0.8 with the copper pipe!):
# Let's place the arches cleanly between ALL active piers so ZERO floating arches exist!

def build_rib_arch(p1, p2, z_spring, height, thickness, depth, name):
    bm = bmesh.new()
    v1 = Vector((p1[0], p1[1], z_spring))
    v2 = Vector((p2[0], p2[1], z_spring))
    diff = v2 - v1
    span = diff.length
    fwd = diff.normalized()
    right = Vector((-fwd.y, fwd.x, 0.0))
    mid = (v1 + v2) * 0.5

    segs = 24
    r_in = span * 0.5 - 0.50
    r_out = r_in + thickness
    half_d = depth * 0.5

    rings = []
    for i in range(segs + 1):
        ang = math.pi * (i / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        p_in  = mid - fwd * (r_in * ca)  + Vector((0, 0, height * sa))
        p_out = mid - fwd * (r_out * ca) + Vector((0, 0, (height + thickness) * sa))
        rings.append([
            bm.verts.new(p_in - right * half_d),
            bm.verts.new(p_in + right * half_d),
            bm.verts.new(p_out + right * half_d),
            bm.verts.new(p_out - right * half_d),
        ])
    for i in range(segs):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])

    for i in range(segs):
        ang0, ang1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
        p0   = mid - fwd * (r_out * math.cos(ang0)) + Vector((0, 0, (height + thickness * 0.6) * math.sin(ang0)))
        p1_s = mid - fwd * (r_out * math.cos(ang1)) + Vector((0, 0, (height + thickness * 0.6) * math.sin(ang1)))
        t0 = Vector((p0.x, p0.y, z_spring + height + 0.75))
        t1 = Vector((p1_s.x, p1_s.y, z_spring + height + 0.75))
        for side in (-1.0, 1.0):
            va = bm.verts.new(p0 + right * (half_d * 0.72 * side))
            vb = bm.verts.new(p1_s + right * (half_d * 0.72 * side))
            vc = bm.verts.new(t1 + right * (half_d * 0.72 * side))
            vd = bm.verts.new(t0 + right * (half_d * 0.72 * side))
            try:
                bm.faces.new((va, vb, vc, vd) if side > 0 else (vd, vc, vb, va))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uv(bm, scale=0.52)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat_relief)
    col_arch.objects.link(obj)
    return obj


# Build clean arches connecting ALL piers:
# Left Bunk Aisle: X in [-7.8, 0.0] (full Y spans)
# Wide Open Right Hall: X in [0.0, 16.0] spanned cleanly by broad monumental arches (and Back Wall Y=25.4 subdivided at X=8.2!)
arch_id = 0
for px in (-7.8, 0.0, 16.0):
    for yi in range(len(Y_PIERS) - 1):
        build_rib_arch((px, Y_PIERS[yi]), (px, Y_PIERS[yi + 1]), Z_SPRING, 3.65, 0.54, 0.96, f"H13_ArchY_{arch_id}")
        arch_id += 1
for py in Y_PIERS:
    # Left bay [-7.8..0.0]
    build_rib_arch((-7.8, py), (0.0, py), Z_SPRING, 3.65, 0.54, 0.96, f"H13_ArchXL_{arch_id}"); arch_id += 1
    # Right wide open hall [0.0..16.0] (back wall Y=25.4 splits into Archway [0..8.2] + Right Shelf Bay [8.2..16.0]!)
    if abs(py - 25.4) < 0.1:
        build_rib_arch((0.0, py), (8.2, py),  Z_SPRING, 3.65, 0.54, 0.96, f"H13_ArchXBA_{arch_id}"); arch_id += 1
        build_rib_arch((8.2, py), (16.0, py), Z_SPRING, 3.65, 0.54, 0.96, f"H13_ArchXBS_{arch_id}"); arch_id += 1
    else:
        build_rib_arch((0.0, py), (16.0, py), Z_SPRING, 4.15, 0.58, 1.05, f"H13_ArchXR_{arch_id}"); arch_id += 1

# Groin Vault Ceiling Bays with EXACT Concept Skylights!
# Left Bunk Aisle bays: xi=0 (X in [-7.8, 0.0]), yi=0..3
# Wide Open Right Hall bays: xi=1 (X in [0.0, 16.0]), yi=0..3
SKYLIGHT_CONFIGS = {
    # (xi, yi): list of (cx_rel, cy_rel, wx, wy, has_grate)
    (1, 0): [(+1.5, +0.0, 2.8, 2.4, False)],                    # top-right foreground skylight!
    (1, 1): [(+2.6, +0.4, 2.8, 2.3, False)],                    # upper-right skylight!
    (1, 2): [(-2.6, +0.2, 2.4, 2.1, False), (+1.8, +0.4, 2.5, 2.1, True)],   # center-mid + grated skylight right above archway!
    (1, 3): [(-2.8, -0.4, 2.3, 2.0, True)],                     # far grated skylight right above archway!
    (0, 1): [(+0.2, +0.2, 2.2, 2.0, False)],                    # left-back misty skylight behind Pier 1A!
    (0, 2): [(+0.2, +0.2, 2.2, 2.0, False)],                    # mid-back skylight behind Pier 1B!
}

def build_vault_bay(x0, x1, y0, y1, xi, yi, h_vault=3.75):
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    hx, hy = (x1 - x0) * 0.5, (y1 - y0) * 0.5
    skies = SKYLIGHT_CONFIGS.get((xi, yi), [])

    nx, ny = 20, 16
    bm = bmesh.new()
    verts = [[None] * (ny + 1) for _ in range(nx + 1)]
    for ix in range(nx + 1):
        u = -1.0 + 2.0 * (ix / nx)
        for iy in range(ny + 1):
            v = -1.0 + 2.0 * (iy / ny)
            m2 = min(u * u, v * v)
            z = Z_SPRING + h_vault * math.sqrt(max(0.0, 1.0 - m2 * 0.92))
            verts[ix][iy] = bm.verts.new((cx + u * hx, cy + v * hy, z))

    for ix in range(nx):
        for iy in range(ny):
            qx = cx + (-1.0 + 2.0 * ((ix + 0.5) / nx)) * hx
            qy = cy + (-1.0 + 2.0 * ((iy + 0.5) / ny)) * hy
            skip = False
            for sx_r, sy_r, swx, swy, _ in skies:
                if abs(qx - (cx + sx_r)) < swx * 0.5 and abs(qy - (cy + sy_r)) < swy * 0.5:
                    skip = True; break
            if not skip:
                bm.faces.new((verts[ix][iy], verts[ix + 1][iy], verts[ix + 1][iy + 1], verts[ix][iy + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z > 0:
            f.normal_flip()
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.35)
    apply_box_uv(bm, scale=0.45)
    mesh = bpy.data.meshes.new(f"H13_Vault_{xi}_{yi}")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(f"H13_Vault_{xi}_{yi}", mesh)
    obj.data.materials.append(mat_vault)
    col_arch.objects.link(obj)

    for si, (sx_r, sy_r, swx, swy, has_grate) in enumerate(skies):
        scx, scy = cx + sx_r, cy + sy_r
        # Compute local vault height at skylight center
        u_c, v_c = sx_r / hx, sy_r / hy
        z_bot = Z_SPRING + h_vault * math.sqrt(max(0.08, 1.0 - min(u_c*u_c, v_c*v_c) * 0.92)) - 0.35
        shaft_h = 2.4; t = 0.35
        add_box(f"H13_SkyN_{xi}_{yi}_{si}", (scx, scy + swy*0.5 + t*0.5, z_bot + shaft_h*0.5), (swx + t*2, t, shaft_h), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_SkyS_{xi}_{yi}_{si}", (scx, scy - swy*0.5 - t*0.5, z_bot + shaft_h*0.5), (swx + t*2, t, shaft_h), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_SkyE_{xi}_{yi}_{si}", (scx + swx*0.5 + t*0.5, scy, z_bot + shaft_h*0.5), (t, swy, shaft_h), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_SkyW_{xi}_{yi}_{si}", (scx - swx*0.5 - t*0.5, scy, z_bot + shaft_h*0.5), (t, swy, shaft_h), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_SkyGlow_{xi}_{yi}_{si}", (scx, scy, z_bot + shaft_h - 0.05), (swx + 0.1, swy + 0.1, 0.12), m_sky_em, col_lgt)

        if has_grate:
            for gi in range(-3, 4):
                gx = scx + gi * (swx / 7.2)
                add_box(f"H13_SkyGrate_{xi}_{yi}_{si}_{gi}", (gx, scy, z_bot + 0.85), (0.09, swy + 0.1, 0.22), mat_pier, col_arch)

        l_data = bpy.data.lights.new(f"H13_SkyArea_{xi}_{yi}_{si}", type='AREA')
        l_data.shape = 'RECTANGLE'; l_data.size = swx * 0.90; l_data.size_y = swy * 0.90
        l_data.energy = 4600.0 if xi == 1 else 3000.0
        l_data.color = (0.54, 0.84, 1.0); l_data.spread = math.radians(56)
        lo = bpy.data.objects.new(l_data.name, l_data)
        lo.location = (scx, scy, z_bot + 1.1)
        lo.rotation_euler = (math.radians(-6), math.radians(-8), 0.0)
        col_lgt.objects.link(lo)


for yi in range(len(Y_PIERS) - 1):
    build_vault_bay(-7.8,  0.0, Y_PIERS[yi], Y_PIERS[yi + 1], 0, yi, h_vault=3.75)
    build_vault_bay( 0.0, 16.0, Y_PIERS[yi], Y_PIERS[yi + 1], 1, yi, h_vault=4.25)


# ==============================================================================
# 3. PERIMETER WALLS, BACK-WALL MISTY ARCHWAY + FRONT-FACING RIGHT SHELVING BAY!
# ==============================================================================
add_box("H13_WallLeft",  (-8.4,   9.0, 4.8), (0.8, 36.0, 10.6), mat_wall, col_arch)
add_box("H13_WallRight", (16.6,   9.0, 4.8), (0.8, 36.0, 10.6), mat_wall, col_arch)
add_box("H13_WallSouth", ( 4.0,  -8.0, 4.8), (26.0, 0.8, 10.6), mat_wall, col_arch)

# Back Wall (Y = +25.8): solid behind left bay [-8.4..0.0] AND solid behind right shelf bay [+8.2..+16.6]
add_box("H13_WallBackL", (-4.2, 26.0, 4.8), (9.2, 0.9, 10.6), mat_wall, col_arch)
add_box("H13_WallBackR", (12.4, 26.0, 4.8), (9.0, 0.9, 10.6), mat_wall, col_arch)

# FAR GLOWING MISTY ARCHWAY AT (X = +4.1, Y = +25.4) — ON THE BACK WALL RIGHT NEXT TO THE RIGHT SHELVING BAY!
add_box("H13_FarArchJambL", (1.25, 25.4, 2.8), (1.45, 1.3, 5.6), mat_relief, col_arch, bevel_w=0.03)
add_box("H13_FarArchJambR", (6.95, 25.4, 2.8), (1.45, 1.3, 5.6), mat_relief, col_arch, bevel_w=0.03)
add_box("H13_FarArchHead",  (4.10, 25.6, 7.6), (8.4, 0.9, 4.2),  mat_wall, col_arch)
build_rib_arch((1.35, 25.35), (6.85, 25.35), 3.35, 2.35, 0.48, 1.25, "H13_FarArchRing")

# Real receding stone tunnel behind the far archway (Y = 25.8 .. 44.0) filled with volumetric blue-white mist!
add_box("H13_TunnelL", (1.30, 35.0, 3.8), (0.7, 20.0, 8.2), mat_wall, col_arch)
add_box("H13_TunnelR", (6.90, 35.0, 3.8), (0.7, 20.0, 8.2), mat_wall, col_arch)
add_box("H13_TunnelTop", (4.1, 35.0, 6.8), (6.6, 20.0, 0.7), mat_vault, col_arch)
add_box("H13_TunnelEnd", (4.1, 44.8, 3.8), (6.8, 0.8, 8.2), mat_wall, col_arch)
for ty in (29.5, 34.5, 39.5):
    build_rib_arch((1.45, ty), (6.75, ty), 3.3, 2.2, 0.35, 0.70, f"H13_TunnelRib_{int(ty)}")

lt_d = bpy.data.lights.new("H13_TunnelMistSpot", type='SPOT')
lt_d.energy = 75000.0; lt_d.color = (0.60, 0.88, 1.0); lt_d.spot_size = math.radians(74); lt_d.spot_blend = 0.88; lt_d.shadow_soft_size = 2.4
lt_o = bpy.data.objects.new(lt_d.name, lt_d)
lt_o.location = (4.1, 28.0, 6.0); lt_o.rotation_euler = (math.radians(-12), 0.0, 0.0)
col_lgt.objects.link(lt_o)


# 5-Tier Carved Stone Shelving Bays stacked neatly with rolled bamboo/scroll cylinders!
def build_wall_shelf_bay(cx, cy, width, facing, bid):
    r = random.Random(1350 + bid * 29)
    depth = 0.90; h_tot = 4.55; z_base = 0.55
    if facing == 'E':  # Left Wall (X=-7.9) facing +X toward the bunks & camera!
        add_box(f"H13_ShFrameN_{bid}", (cx + 0.15, cy + width*0.5, h_tot*0.5), (depth, 0.34, h_tot), mat_relief, col_arch, bevel_w=0.02)
        add_box(f"H13_ShFrameS_{bid}", (cx + 0.15, cy - width*0.5, h_tot*0.5), (depth, 0.34, h_tot), mat_relief, col_arch, bevel_w=0.02)
        add_box(f"H13_ShTop_{bid}",    (cx + 0.15, cy, h_tot + 0.16), (depth + 0.16, width + 0.5, 0.34), mat_relief, col_arch, bevel_w=0.02)
        add_box(f"H13_ShBase_{bid}",   (cx + 0.15, cy, z_base*0.5), (depth + 0.12, width + 0.3, z_base), mat_pier, col_arch, bevel_w=0.02)
        for si in range(5):
            sz = z_base + si * 0.78
            add_box(f"H13_Shelf_{bid}_{si}", (cx + 0.10, cy, sz), (depth*0.86, width - 0.18, 0.11), mat_pier, col_arch)
            n_rolls = int(width / 0.34)
            for ri in range(n_rolls):
                ry = cy - width*0.44 + ri * 0.34 + r.uniform(-0.02, 0.02)
                rad = r.uniform(0.095, 0.125)
                add_cyl(f"H13_Roll_{bid}_{si}_{ri}", (cx + 0.08, ry, sz + 0.06 + rad),
                        rad, rad, 0.68, 12, mat_scroll if (ri % 2 == 0) else mat_hemp_dk, col_prop,
                        rot=(0.0, math.radians(90), r.uniform(-0.04, 0.04)))
                if r.random() < 0.72:
                    add_cyl(f"H13_RollT_{bid}_{si}_{ri}", (cx + 0.08, ry + 0.11, sz + 0.06 + rad*2.55),
                            rad*0.88, rad*0.88, 0.65, 12, mat_scroll, col_prop,
                            rot=(0.0, math.radians(90), r.uniform(-0.04, 0.04)))
    else:  # 'S' -> Back Wall (Y=25.4) facing -Y STRAIGHT TOWARD CAMERA!
        add_box(f"H13_ShFrameL_{bid}", (cx - width*0.5, cy - 0.15, h_tot*0.5), (0.36, depth, h_tot), mat_relief, col_arch, bevel_w=0.02)
        add_box(f"H13_ShFrameR_{bid}", (cx + width*0.5, cy - 0.15, h_tot*0.5), (0.36, depth, h_tot), mat_relief, col_arch, bevel_w=0.02)
        add_box(f"H13_ShTop_{bid}",    (cx, cy - 0.15, h_tot + 0.16), (width + 0.5, depth + 0.16, 0.34), mat_relief, col_arch, bevel_w=0.02)
        add_box(f"H13_ShBase_{bid}",   (cx, cy - 0.15, z_base*0.5), (width + 0.3, depth + 0.12, z_base), mat_pier, col_arch, bevel_w=0.02)
        for si in range(5):
            sz = z_base + si * 0.78
            add_box(f"H13_Shelf_{bid}_{si}", (cx, cy - 0.10, sz), (width - 0.18, depth*0.86, 0.11), mat_pier, col_arch)
            n_rolls = int(width / 0.34)
            for ri in range(n_rolls):
                rx = cx - width*0.44 + ri * 0.34 + r.uniform(-0.02, 0.02)
                rad = r.uniform(0.095, 0.125)
                add_cyl(f"H13_Roll_{bid}_{si}_{ri}", (rx, cy - 0.08, sz + 0.06 + rad),
                        rad, rad, 0.68, 12, mat_scroll if (ri % 2 == 0) else mat_hemp_dk, col_prop,
                        rot=(math.radians(90), 0.0, r.uniform(-0.04, 0.04)))
                if r.random() < 0.75:
                    add_cyl(f"H13_RollT_{bid}_{si}_{ri}", (rx + 0.11, cy - 0.08, sz + 0.06 + rad*2.55),
                            rad*0.88, rad*0.88, 0.65, 12, mat_scroll, col_prop,
                            rot=(math.radians(90), 0.0, r.uniform(-0.04, 0.04)))


# Back-left wall shelving bays (ONLY 1 bay behind bunks -> clearly visible in background!)
sbid = 0
for sy in (-3.3, 4.9, 13.1, 21.3):
    build_wall_shelf_bay(-7.9, sy, 5.6, 'E', sbid); sbid += 1
# Back Wall shelving bays: Left of archway (X=-3.9) AND THE ICONIC FRONT-FACING RIGHT SHELVING BAY (X=+11.8)!
build_wall_shelf_bay(-3.9, 25.4, 5.6, 'S', sbid); sbid += 1
build_wall_shelf_bay(12.0, 25.4, 5.8, 'S', sbid); sbid += 1


# ==============================================================================
# 4. HERO DOUBLE-TIERED CARVED STONE BUNK BEDS FLUSH BETWEEN ROW-1 PIERS!
# ==============================================================================
def build_carved_stone_bunk(cx, cy, bid, rot_z=0.0):
    r = random.Random(1400 + bid * 31)
    L, W = 5.10, 2.35
    z_low = 0.64
    z_hi  = 2.18

    piv = bpy.data.objects.new(f"H13_BunkPivot_{bid}", None)
    piv.location = (cx, cy, 0.0); piv.rotation_euler = (0.0, 0.0, rot_z)
    col_prop.objects.link(piv)

    def b_box(name, loc, dim, mat, bv=0.022):
        o = add_box(name, loc, dim, mat, col_prop, bevel_w=bv)
        o.parent = piv
        return o

    # Heavy carved stepped stone plinth base
    b_box(f"H13_BunkBase0_{bid}", (0, 0, 0.14), (W + 0.24, L + 0.24, 0.28), mat_pier, 0.025)
    b_box(f"H13_BunkBase1_{bid}", (0, 0, 0.40), (W + 0.10, L + 0.10, 0.28), mat_relief, 0.022)
    # 6 stout carved square stone posts
    for sx in (-W*0.44, W*0.44):
        for sy in (-L*0.45, 0.0, L*0.45):
            b_box(f"H13_BunkPost_{bid}_{sx:.1f}_{sy:.1f}", (sx, sy, 1.35), (0.30, 0.30, 2.15), mat_pier, 0.022)

    for tier, tz in ((0, z_low), (1, z_hi)):
        b_box(f"H13_BunkSlab_{bid}_{tier}", (0, 0, tz), (W, L, 0.28), mat_pier, 0.02)
        b_box(f"H13_BunkRailE_{bid}_{tier}", ( W*0.52, 0, tz), (0.10, L + 0.10, 0.34), mat_relief, 0.015)
        b_box(f"H13_BunkRailW_{bid}_{tier}", (-W*0.52, 0, tz), (0.10, L + 0.10, 0.34), mat_relief, 0.015)
        b_box(f"H13_BunkRailS_{bid}_{tier}", (0, -L*0.52, tz), (W + 0.14, 0.10, 0.34), mat_relief, 0.015)
        b_box(f"H13_BunkRailN_{bid}_{tier}", (0,  L*0.52, tz), (W + 0.14, 0.10, 0.34), mat_relief, 0.015)

        # Compact realistic woven taupe hemp blanket hugging the stone bed + small soft corner fold
        bm = bmesh.new()
        nx_c, ny_c = 18, 22
        verts = [[None] * (ny_c + 1) for _ in range(nx_c + 1)]
        for ix in range(nx_c + 1):
            u = ix / nx_c
            for iy in range(ny_c + 1):
                v = iy / ny_c
                y_pos = -L*0.42 + v * (L*0.80)
                if u <= 0.84:
                    uu = u / 0.84
                    x_pos = -W*0.42 + uu * (W*0.92)
                    fold = 0.045 * math.sin(v * 7.5 + bid) * math.sin(uu * math.pi) + 0.025 * math.cos(v * 13.0)
                    z_pos = tz + 0.15 + max(0.0, fold)
                else:
                    du = (u - 0.84) / 0.16
                    local_fold = max(0.0, math.sin((v - 0.18) * math.pi * 2.2)) if (0.18 < v < 0.62) else 0.0
                    drape_len = 0.03 + local_fold * 0.28
                    x_pos = W*0.54 + 0.03 * math.sin(du * math.pi)
                    z_pos = tz + 0.14 - du * drape_len
                verts[ix][iy] = bm.verts.new((x_pos, y_pos, z_pos))
        for ix in range(nx_c):
            for iy in range(ny_c):
                f = bm.faces.new((verts[ix][iy], verts[ix + 1][iy], verts[ix + 1][iy + 1], verts[ix][iy + 1]))
                f.smooth = True
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.022)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        apply_box_uv(bm, scale=0.85)
        m_bl = bpy.data.meshes.new(f"H13_Blanket_{bid}_{tier}")
        bm.to_mesh(m_bl); bm.free()
        for p in m_bl.polygons:
            p.use_smooth = True
        o_bl = bpy.data.objects.new(f"H13_Blanket_{bid}_{tier}", m_bl)
        o_bl.data.materials.append(mat_hemp if (tier == 1) else mat_hemp_dk)
        o_bl.parent = piv
        col_prop.objects.link(o_bl)

        pil = add_cyl(f"H13_Pillow_{bid}_{tier}", (-0.15, -L*0.32, tz + 0.27), 0.15, 0.14, W*0.66, 16, mat_hemp_dk, col_prop,
                      rot=(0.0, math.radians(90), r.uniform(-0.10, 0.10)))
        pil.parent = piv


# EXACT CONCEPT PLACEMENT:
# Bunk #1 (Foreground-Left, 0-24% X): sits between left edge and Pier 1A (0.0, 0.8), oriented along X so its long side faces camera!
build_carved_stone_bunk(-3.6, -1.6, 0, rot_z=math.radians(90))
# Bunk #2 (Midground Hero Bunk, 36-52% X): sits FLUSH in open bay between Pier 1A (0.0, 0.8) & Pier 1B (0.0, 9.0)!
build_carved_stone_bunk(-0.4,  4.9, 1, rot_z=0.0)
# Bunk #3 (Far Midground Bunk, 57-69% X): sits FLUSH in open bay between Pier 1B (0.0, 9.0) & Pier 1C (0.0, 17.2)!
build_carved_stone_bunk(-0.4, 13.1, 2, rot_z=0.0)
# Bunk #4 (Deep back bunk, between Pier 1C & 1D)
build_carved_stone_bunk(-0.4, 21.3, 3, rot_z=0.0)


# ==============================================================================
# 5. WEAPON RACKS, HALBERDS (戟), EMBOSSED ROUND BRONZE SHIELDS & RIVETED CHESTS!
# ==============================================================================
def build_weapon_rack(cx, cy, rid, rot_z=0.0, with_shield=False):
    piv = bpy.data.objects.new(f"H13_RackPivot_{rid}", None)
    piv.location = (cx, cy, 0.0); piv.rotation_euler = (0.0, 0.0, rot_z)
    col_prop.objects.link(piv)

    def r_box(name, loc, dim, mat, rot=(0, 0, 0)):
        o = add_box(name, loc, dim, mat, col_prop, rot=rot, bevel_w=0.008)
        o.parent = piv
        return o

    for sx in (-0.75, 0.75):
        r_box(f"H13_RackFoot_{rid}_{sx:.1f}", (sx, 0, 0.05), (0.09, 0.62, 0.10), mat_iron)
        r_box(f"H13_RackPost_{rid}_{sx:.1f}", (sx, 0, 0.96), (0.065, 0.065, 1.88), mat_bronze)
    r_box(f"H13_RackBarB_{rid}", (0, 0, 0.22), (1.58, 0.055, 0.055), mat_bronze)
    r_box(f"H13_RackBarT_{rid}", (0, 0, 1.74), (1.62, 0.06, 0.065), mat_bronze)

    for hi, hx in enumerate((-0.50, -0.17, 0.17, 0.50)):
        h_len = 2.68 + (hi % 2) * 0.18
        shaft = add_cyl(f"H13_HalberdShaft_{rid}_{hi}", (hx, 0.0, h_len*0.5), 0.020, 0.018, h_len, 10, mat_iron, col_prop)
        shaft.parent = piv
        tip = add_cyl(f"H13_HalberdTip_{rid}_{hi}", (hx, 0.0, h_len + 0.20), 0.052, 0.004, 0.44, 6, mat_bronze, col_prop)
        tip.parent = piv
        if hi in (0, 3):
            sgn = -1.0 if hi == 0 else 1.0
            r_box(f"H13_HalberdBlade_{rid}_{hi}", (hx + sgn*0.13, 0.0, h_len - 0.06), (0.26, 0.018, 0.09), mat_bronze, rot=(0, math.radians(sgn*16), 0))
            r_box(f"H13_HalberdCres1_{rid}_{hi}", (hx + sgn*0.24, 0.0, h_len + 0.06), (0.045, 0.016, 0.22), mat_bronze, rot=(0, math.radians(sgn*26), 0))
            r_box(f"H13_HalberdCres2_{rid}_{hi}", (hx + sgn*0.24, 0.0, h_len - 0.16), (0.045, 0.016, 0.22), mat_bronze, rot=(0, math.radians(-sgn*26), 0))

    if with_shield:
        sh_piv = bpy.data.objects.new(f"H13_ShieldPiv_{rid}", None)
        sh_piv.location = (1.05, -0.15, 1.15)
        sh_piv.rotation_euler = (math.radians(85), 0.0, math.radians(-26))
        sh_piv.scale = (1.15, 1.15, 1.15)
        sh_piv.parent = piv
        col_prop.objects.link(sh_piv)
        for name_s, r1, r2, dp, z_o, m_s in (
            ("Disc",  0.60, 0.54, 0.08,  0.00, mat_shield),
            ("Rim",   0.62, 0.60, 0.06, -0.02, mat_bronze),
            ("Ring1", 0.42, 0.39, 0.04, -0.04, mat_bronze),
            ("Ring2", 0.24, 0.21, 0.04, -0.05, mat_bronze),
            ("Boss",  0.15, 0.05, 0.09, -0.07, mat_bronze),
        ):
            add_cyl(f"H13_Sh{name_s}_{rid}", (0, 0, z_o), r1, r2, dp, 32, m_s, col_prop).parent = sh_piv
        bm_rv = bmesh.new()
        for k in range(12):
            a = math.tau * k / 12
            bmesh.ops.create_icosphere(bm_rv, subdivisions=1, radius=0.026,
                                       matrix=Matrix.Translation((math.cos(a)*0.50, math.sin(a)*0.50, -0.045)))
        lib.finalize(f"H13_ShRivets_{rid}", bm_rv, (0, 0, 0), mat_bronze, col_prop, smooth=True).parent = sh_piv


# Weapon racks right in front of Pier 1A, Pier 1B (with prominent embossed bronze shield!), and Pier 1C (with 2nd shield!)
build_weapon_rack(0.92, -0.05, 0, rot_z=math.radians(34), with_shield=False)
build_weapon_rack(0.95,  8.15, 1, rot_z=math.radians(28), with_shield=True)
build_weapon_rack(0.95, 16.45, 2, rot_z=math.radians(28), with_shield=True)


def build_riveted_military_chest(cx, cy, cz, cid, rot_z=0.0, scale=1.0):
    piv = bpy.data.objects.new(f"H13_ChestPivot_{cid}", None)
    piv.location = (cx, cy, cz); piv.rotation_euler = (0.0, 0.0, rot_z); piv.scale = (scale, scale, scale)
    col_prop.objects.link(piv)

    W, D, H = 1.30, 0.74, 0.64
    add_box(f"H13_ChestBody_{cid}", (0, 0, H*0.5), (W, D, H), mat_chest, col_prop, bevel_w=0.022, uv_s=0.85).parent = piv
    lid = add_cyl(f"H13_ChestLid_{cid}", (0, 0, H), D*0.5, D*0.5, W, 24, mat_chest, col_prop, rot=(0, math.radians(90), 0))
    lid.scale = (1.0, 1.0, 0.64); lid.parent = piv
    bm_rv = bmesh.new()
    for si, sx in enumerate((-W*0.44, 0.0, W*0.44)):
        add_box(f"H13_ChestStrapB_{cid}_{si}", (sx, 0, H*0.5), (0.095, D + 0.045, H + 0.02), mat_iron, col_prop, bevel_w=0.008).parent = piv
        sl = add_cyl(f"H13_ChestStrapL_{cid}_{si}", (sx, 0, H), D*0.525, D*0.525, 0.095, 24, mat_iron, col_prop, rot=(0, math.radians(90), 0))
        sl.scale = (1.0, 1.0, 0.65); sl.parent = piv
        for rz in (0.12, 0.32, 0.52):
            bmesh.ops.create_icosphere(bm_rv, subdivisions=1, radius=0.022, matrix=Matrix.Translation((sx, -D*0.53, rz)))
    add_box(f"H13_ChestRimT_{cid}", (0, 0, H - 0.02), (W + 0.04, D + 0.045, 0.07), mat_iron, col_prop, bevel_w=0.008).parent = piv
    add_box(f"H13_ChestClasp_{cid}", (0, -D*0.53, H*0.80), (0.18, 0.06, 0.24), mat_bronze, col_prop, bevel_w=0.012).parent = piv
    lib.finalize(f"H13_ChestRivets_{cid}", bm_rv, (0, 0, 0), mat_bronze, col_prop, smooth=True).parent = piv


# 3 dark riveted military chests cleanly visible inside bottom-left foreground (0-22% X)!
build_riveted_military_chest( 0.05, -3.55, 0.0,  0, rot_z=math.radians(38), scale=0.92)
build_riveted_military_chest(-0.02, -3.60, 0.78, 1, rot_z=math.radians(34), scale=0.82)
build_riveted_military_chest( 1.35, -3.65, 0.0,  2, rot_z=math.radians(20), scale=0.86)


# ==============================================================================
# 6. MUSEUM-GRADE SCULPTED QIN STONEWARE JARS (弦纹双耳陶瓮/油瓶/木箱/工匠台) & PIPE!
# ==============================================================================
def build_detailed_qin_jar(cx, cy, jid, scale=1.0, mat=None, style=0, rot_z=0.0,
                           has_ears=True, has_rope=False, has_lid=False, tilt=(0.0, 0.0)):
    """High-detail Qin Dynasty kiln-fired stoneware jar with foot ring, 弦纹 shoulder ribs,
    rolled rim collar, hollow interior, sculpted 3D twin ear handles, and optional rope/lid."""
    rng = random.Random(7300 + jid * 19)
    piv = bpy.data.objects.new(f"H13_JarPiv_{jid}", None)
    piv.location = (cx, cy, 0.0)
    piv.rotation_euler = (tilt[0], tilt[1], rot_z)
    col_prop.objects.link(piv)

    # 5 distinct historical Qin jar silhouettes with crisp carved shoulder ribs (弦纹) & rolled lip!
    if style == 0:
        # Classic broad-shouldered Qin storage Weng (陶瓮) with double shoulder ribs & rolled collar
        prof = [
            (0.165, 0.000), (0.175, 0.025), (0.168, 0.048),  # Stepped foot ring
            (0.225, 0.130), (0.295, 0.255), (0.348, 0.395),
            (0.362, 0.505), (0.342, 0.600),
            (0.326, 0.635), (0.340, 0.652), (0.312, 0.672),  # Lower shoulder 弦纹 rib
            (0.285, 0.708), (0.298, 0.724), (0.258, 0.746),  # Upper shoulder 弦纹 rib
            (0.205, 0.788), (0.188, 0.828),                  # Concave neck waist
            (0.236, 0.868), (0.244, 0.902), (0.224, 0.922),  # Thick overhanging rolled rim lip
            (0.184, 0.916), (0.168, 0.870), (0.160, 0.750),  # Deep hollow interior throat
        ]
        ear_z_bot, ear_z_top, ear_r_bot, ear_r_top = 0.62, 0.79, 0.325, 0.205
        rope_z, rope_r = 0.812, 0.194
        lid_z, lid_r = 0.918, 0.205
    elif style == 1:
        # Tall narrow-waisted Qin wine amphora (高腹双耳陶壶)
        prof = [
            (0.145, 0.000), (0.158, 0.032), (0.150, 0.060),
            (0.205, 0.180), (0.278, 0.340), (0.318, 0.510),
            (0.305, 0.640), (0.280, 0.705),
            (0.294, 0.722), (0.256, 0.748), (0.268, 0.766),  # Twin carved shoulder ridges
            (0.205, 0.815), (0.164, 0.878), (0.158, 0.945),  # Tall flared neck
            (0.206, 0.985), (0.214, 1.022), (0.192, 1.042),  # Beveled wide mouth collar
            (0.154, 1.032), (0.136, 0.950), (0.132, 0.820),
        ]
        ear_z_bot, ear_z_top, ear_r_bot, ear_r_top = 0.70, 0.92, 0.278, 0.165
        rope_z, rope_r = 0.895, 0.168
        lid_z, lid_r = 1.035, 0.175
    elif style == 2:
        # Squat wide-mouthed barracks ration jar (宽口粗陶罐)
        prof = [
            (0.185, 0.000), (0.196, 0.024), (0.188, 0.046),
            (0.268, 0.140), (0.338, 0.275), (0.358, 0.395),
            (0.342, 0.495), (0.356, 0.514), (0.312, 0.545),  # Prominent belly ridge
            (0.270, 0.585), (0.242, 0.628),
            (0.288, 0.662), (0.296, 0.696), (0.274, 0.716),  # Heavy thick flat-top rim
            (0.228, 0.708), (0.212, 0.655), (0.205, 0.520),
        ]
        ear_z_bot, ear_z_top, ear_r_bot, ear_r_top = 0.46, 0.62, 0.342, 0.248
        rope_z, rope_r = 0.622, 0.248
        lid_z, lid_r = 0.712, 0.258
    elif style == 3:
        # Slender dark-glazed oil bottle / jug (长颈黑釉油瓶)
        prof = [
            (0.100, 0.000), (0.108, 0.020), (0.102, 0.038),
            (0.145, 0.130), (0.168, 0.260), (0.158, 0.370),
            (0.120, 0.440), (0.128, 0.452), (0.088, 0.485),
            (0.068, 0.560), (0.065, 0.655),
            (0.092, 0.688), (0.095, 0.716), (0.080, 0.728),
            (0.056, 0.720), (0.050, 0.620),
        ]
        ear_z_bot, ear_z_top, ear_r_bot, ear_r_top = 0.43, 0.62, 0.122, 0.068
        rope_z, rope_r = 0.615, 0.070
        lid_z, lid_r = 0.725, 0.068
    else:
        # Open stoneware bowl / mortar (粗陶碗钵)
        prof = [
            (0.120, 0.000), (0.132, 0.028), (0.125, 0.048),
            (0.205, 0.110), (0.252, 0.195), (0.265, 0.248),
            (0.278, 0.270), (0.266, 0.288), (0.240, 0.286),
            (0.218, 0.220), (0.165, 0.125), (0.095, 0.065), (0.015, 0.052),
        ]
        ear_z_bot, ear_z_top, ear_r_bot, ear_r_top = 0.16, 0.24, 0.25, 0.26
        rope_z, rope_r = 0.24, 0.265
        lid_z, lid_r = 0.28, 0.24

    bm = bmesh.new()
    segs = 44
    rings = []
    # Subtle organic hand-thrown wobble (slight oval/wave imperfection per jar!)
    wobble_phase = rng.uniform(0.0, math.tau)
    wobble_amp = rng.uniform(0.008, 0.016)
    for ri, (r_p, z_p) in enumerate(prof):
        ring = []
        z_jit = rng.uniform(-0.002, 0.002) if 2 < ri < len(prof) - 4 else 0.0
        for s in range(segs):
            a = math.tau * s / segs
            hand_var = 1.0 + wobble_amp * math.sin(2.0 * a + wobble_phase + ri * 0.18)
            rr = r_p * scale * hand_var
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, (z_p + z_jit) * scale)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
            f.smooth = True
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])

    # Sculpted 3D Twin Ear Handles / Lug Loops (对称双耳) on opposite sides of shoulder!
    if has_ears and style in (0, 1, 2):
        for side in (-1.0, 1.0):
            # Curved arched lug handle bridging shoulder (ear_z_bot) to neck (ear_z_top)
            n_arc = 10
            ear_rings = []
            for k in range(n_arc + 1):
                t = k / n_arc
                # Arch outward smoothly with flat strap cross-section
                r_base = ear_r_bot * (1.0 - t) + ear_r_top * t
                out_bulge = math.sin(t * math.pi) * 0.088
                px = side * (r_base + out_bulge) * scale
                pz = (ear_z_bot + (ear_z_top - ear_z_bot) * t) * scale
                # Tangent along handle in XZ plane
                dr = (ear_r_top - ear_r_bot) + math.cos(t * math.pi) * math.pi * 0.088
                dz = (ear_z_top - ear_z_bot)
                tang = Vector((side * dr, 0.0, dz)).normalized()
                norm = Vector((-tang.z * side, 0.0, tang.x * side)).normalized()
                hw = 0.028 * scale  # Strap width along Y
                ht = 0.018 * scale  # Strap thickness
                ring_h = []
                for hs in range(8):
                    ha = math.tau * hs / 8
                    off = norm * (math.cos(ha) * ht) + Vector((0.0, math.sin(ha) * hw, 0.0))
                    ring_h.append(bm.verts.new(Vector((px, 0.0, pz)) + off))
                ear_rings.append(ring_h)
            for k in range(n_arc):
                for hs in range(8):
                    hsn = (hs + 1) % 8
                    f = bm.faces.new((ear_rings[k][hs], ear_rings[k][hsn], ear_rings[k + 1][hsn], ear_rings[k + 1][hs]))
                    f.smooth = True
            # Clay reinforcement thumb-pad bosses at upper & lower lug attachments
            for ez, er in ((ear_z_bot, ear_r_bot), (ear_z_top, ear_r_top)):
                bmesh.ops.create_icosphere(
                    bm, subdivisions=1, radius=0.032 * scale,
                    matrix=Matrix.Translation((side * er * scale, 0.0, ez * scale)) @ Matrix.Scale(0.65, 4, (1, 0, 0))
                )
    elif has_ears and style == 3:
        # Single curved jug handle on oil bottle
        n_arc = 10
        ear_rings = []
        for k in range(n_arc + 1):
            t = k / n_arc
            r_base = ear_r_bot * (1.0 - t) + ear_r_top * t
            out_bulge = math.sin(t * math.pi) * 0.072
            px = (r_base + out_bulge) * scale
            pz = (ear_z_bot + (ear_z_top - ear_z_bot) * t) * scale
            ring_h = []
            for hs in range(8):
                ha = math.tau * hs / 8
                ring_h.append(bm.verts.new((px + math.cos(ha)*0.013*scale, math.sin(ha)*0.018*scale, pz + math.cos(ha)*0.008*scale)))
            ear_rings.append(ring_h)
        for k in range(n_arc):
            for hs in range(8):
                hsn = (hs + 1) % 8
                f = bm.faces.new((ear_rings[k][hs], ear_rings[k][hsn], ear_rings[k + 1][hsn], ear_rings[k + 1][hs]))
                f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uv(bm, scale=1.35)
    mesh = bpy.data.meshes.new(f"H13_Jar_{jid}")
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(f"H13_Jar_{jid}", mesh)
    obj.data.materials.append(mat if mat else mat_pot1)
    obj.parent = piv
    col_prop.objects.link(obj)

    # Optional multi-turn braided hemp rope collar tightly wrapped around neck waist!
    if has_rope:
        bm_rp = bmesh.new()
        r_segs = 32; t_segs = 8
        for turn in range(3):
            rz = (rope_z + (turn - 1) * 0.020) * scale
            rr = (rope_r + 0.010) * scale
            trings = []
            for s in range(r_segs):
                a = math.tau * s / r_segs
                ca, sa = math.cos(a), math.sin(a)
                c_pt = Vector((ca * rr, sa * rr, rz))
                rad_v = Vector((ca, sa, 0.0))
                up_v = Vector((0.0, 0.0, 1.0))
                tr = []
                for ts in range(t_segs):
                    ta = math.tau * ts / t_segs + a * 6.0
                    tr.append(bm_rp.verts.new(c_pt + (rad_v * math.cos(ta) + up_v * math.sin(ta)) * (0.011 * scale)))
                trings.append(tr)
            for s in range(r_segs):
                sn = (s + 1) % r_segs
                for ts in range(t_segs):
                    tsn = (ts + 1) % t_segs
                    f = bm_rp.faces.new((trings[s][ts], trings[sn][ts], trings[sn][tsn], trings[s][tsn]))
                    f.smooth = True
        bmesh.ops.recalc_face_normals(bm_rp, faces=bm_rp.faces)
        apply_box_uv(bm_rp, scale=3.2)
        m_rp = bpy.data.meshes.new(f"H13_JarRope_{jid}")
        bm_rp.to_mesh(m_rp); bm_rp.free()
        for p in m_rp.polygons:
            p.use_smooth = True
        o_rp = bpy.data.objects.new(f"H13_JarRope_{jid}", m_rp)
        o_rp.data.materials.append(mat_hemp_dk)
        o_rp.parent = piv
        col_prop.objects.link(o_rp)

    # Optional carved terracotta / dark wooden lid & knob sitting atop jar mouth!
    if has_lid:
        lid = add_cyl(f"H13_JarLid_{jid}", (0.0, 0.0, (lid_z + 0.018) * scale),
                      lid_r * 1.06 * scale, lid_r * 0.94 * scale, 0.048 * scale, 28,
                      mat_wood_dk if (jid % 2 == 0) else (mat if mat else mat_pot1), col_prop)
        lid.parent = piv
        knob = add_cyl(f"H13_JarLidKnob_{jid}", (0.0, 0.0, (lid_z + 0.062) * scale),
                       0.036 * scale, 0.046 * scale, 0.048 * scale, 16,
                       mat_wood_dk if (jid % 2 == 0) else (mat if mat else mat_pot1), col_prop)
        knob.parent = piv

    return piv


def add_pottery_shards(cx, cy, sid, count=7, spread=0.55, mat=None):
    """Curved broken terracotta pottery shards scattered realistically around jar bases."""
    rng = random.Random(9100 + sid * 31)
    bm = bmesh.new()
    for _ in range(count):
        sx = cx + rng.uniform(-spread, spread)
        sy = cy + rng.uniform(-spread, spread)
        rad = rng.uniform(0.14, 0.24)
        a_span = rng.uniform(0.42, 0.85)
        h_span = rng.uniform(0.08, 0.16)
        verts_s = []
        for iz in range(3):
            zv = (iz / 2.0 - 0.5) * h_span
            row = []
            for ia in range(4):
                av = (ia / 3.0 - 0.5) * a_span
                row.append(bm.verts.new((math.cos(av) * rad - rad, math.sin(av) * rad, zv)))
            verts_s.append(row)
        fs = []
        for iz in range(2):
            for ia in range(3):
                fs.append(bm.faces.new((verts_s[iz][ia], verts_s[iz][ia + 1], verts_s[iz + 1][ia + 1], verts_s[iz + 1][ia])))
        ret = bmesh.ops.solidify(bm, geom=fs, thickness=0.014)
        all_v = list({v for f in fs for v in f.verts} | {g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)})
        rm = (Matrix.Rotation(rng.uniform(0, math.tau), 3, 'Z')
              @ Matrix.Rotation(math.radians(rng.uniform(68, 108)), 3, 'Y'))
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=rm, verts=all_v)
        bmesh.ops.translate(bm, vec=(sx, sy, 0.022), verts=all_v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uv(bm, scale=1.8)
    m = bpy.data.meshes.new(f"H13_PotShards_{sid}")
    bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(f"H13_PotShards_{sid}", m)
    o.data.materials.append(mat if mat else mat_pot2)
    col_prop.objects.link(o)
    return o


# Foreground-right museum-grade Qin jar cluster framing bottom-right corner (EXACT reference composition!)
for i, (jx, jy, js, jm, st, rz, ears, rope, lid) in enumerate((
    ( 8.95, -1.75, 1.06, mat_pot1, 0,  0.45, True,  True,  False),  # Hero dark smoked twin-ear Weng
    ( 9.65, -2.05, 0.96, mat_pot2, 2, -0.60, True,  False, False),  # Squat wide-mouthed aged chestnut jar
    ( 8.42, -1.30, 0.88, mat_pot3, 1,  1.10, True,  True,  True ),  # Tall lidded ash-grey storage amphora
    (10.35, -1.55, 1.12, mat_pot1, 0, -1.20, True,  False, False),  # Large dark back-right Weng
    ( 9.55, -0.95, 0.90, mat_pot2, 1,  0.20, True,  True,  False),  # Mid amphora behind front pair
    (10.85, -2.10, 1.02, mat_pot3, 2,  0.85, True,  False, True ),  # Far bottom-right lidded jar
)):
    build_detailed_qin_jar(jx, jy, i, scale=js, mat=jm, style=st, rot_z=rz, has_ears=ears, has_rope=rope, has_lid=lid)

# Foreground-right wooden bottle/tool caddy + dark black-glazed oil bottle + open stoneware bowl (EXACT reference detail!)
caddy_piv = bpy.data.objects.new("H13_FgToolCaddyPiv", None)
caddy_piv.location = (9.32, -2.62, 0.0); caddy_piv.rotation_euler = (0.0, 0.0, math.radians(-24))
col_prop.objects.link(caddy_piv)
for nm, loc, dim in (
    ("Base",  ( 0.00,  0.00, 0.025), (0.58, 0.34, 0.05)),
    ("WallF", ( 0.00, -0.15, 0.16 ), (0.58, 0.035, 0.28)),
    ("WallB", ( 0.00,  0.15, 0.16 ), (0.58, 0.035, 0.28)),
    ("WallL", (-0.27,  0.00, 0.16 ), (0.035, 0.30, 0.28)),
    ("WallR", ( 0.27,  0.00, 0.16 ), (0.035, 0.30, 0.28)),
    ("DivM",  ( 0.04,  0.00, 0.14 ), (0.028, 0.28, 0.24)),
):
    add_box(f"H13_Caddy_{nm}", loc, dim, mat_wood_dk, col_prop, bevel_w=0.006, uv_s=1.8).parent = caddy_piv
# Dark glossy black-glazed Qin oil bottle standing inside wooden caddy!
build_detailed_qin_jar(9.18, -2.56, 50, scale=0.74, mat=mat_oil_jug, style=3, rot_z=0.55, has_ears=True, has_rope=True, has_lid=False)
# Rolled cloth/scroll tucked beside bottle + small ceramic bowl right in front
add_cyl("H13_CaddyClothRoll", (9.46, -2.66, 0.24), 0.068, 0.062, 0.36, 16, mat_hemp_dk, col_prop, rot=(0.14, 0.18, 0.4))
build_detailed_qin_jar(9.62, -2.92, 51, scale=0.68, mat=mat_pot2, style=4, rot_z=0.2, has_ears=False, has_rope=False, has_lid=False)
# Wooden tool shafts leaning beside jars and workbench
add_cyl("H13_LeanStick1", (9.20, -0.78, 0.56), 0.024, 0.020, 1.18, 10, mat_wood_dk, col_prop, rot=(0.18, -0.22, 0.3))
add_cyl("H13_LeanStick2", (9.34, -0.68, 0.52), 0.022, 0.018, 1.06, 10, mat_wood_dk, col_prop, rot=(0.24, -0.14, 0.1))
add_pottery_shards(8.85, -2.25, 0, count=9, spread=0.72, mat=mat_pot2)

# Midground high-detail Qin jar cluster right beside Pier 1B & embossed bronze shield!
for i, (jx, jy, js, jm, st, rz, ears, rope, lid, tlt) in enumerate((
    (1.85, 8.05, 0.94, mat_pot1, 0,  0.30, True,  True,  False, (0.0, 0.0)),
    (2.45, 7.75, 0.80, mat_pot2, 2, -0.80, True,  False, True,  (0.0, 0.0)),
    (2.25, 8.60, 0.86, mat_pot3, 1,  1.20, True,  True,  False, (0.0, 0.0)),
    (2.85, 8.20, 0.72, mat_pot1, 0,  0.50, True,  False, False, (0.0, 0.0)),
    (1.58, 8.85, 0.68, mat_pot2, 4,  0.00, False, False, False, (0.0, 0.0)),
    (2.58, 7.22, 0.66, mat_pot2, 2,  0.90, True,  False, False, (0.72, 0.25)),  # Tilted/fallen jar matching reference!
)):
    build_detailed_qin_jar(jx, jy, 20 + i, scale=js, mat=jm, style=st, rot_z=rz, has_ears=ears, has_rope=rope, has_lid=lid, tilt=tlt)
add_pottery_shards(2.25, 7.55, 1, count=10, spread=0.78, mat=mat_pot1)

# Foreground-right dark rough stone workbench richly dressed with craftsman tools (visibly framing right 84-100% X!)
add_box("H13_BenchTop",  (10.2,  1.2, 1.02), (1.7, 3.2, 0.22), mat_bench, col_prop, bevel_w=0.022)
add_box("H13_BenchLeg1", (10.2,  0.0, 0.48), (1.4, 0.35, 0.96), mat_bench, col_prop, bevel_w=0.02)
add_box("H13_BenchLeg2", (10.2,  2.4, 0.48), (1.4, 0.35, 0.96), mat_bench, col_prop, bevel_w=0.02)
# Forged wooden/iron mallet, bronze chisel, stoneware vessel & iron bar resting on workbench!
add_cyl("H13_BenchMalletHandle", (9.65, 0.82, 1.17), 0.028, 0.025, 0.72, 12, mat_wood_dk, col_prop, rot=(0, math.radians(90), 0.24))
add_cyl("H13_BenchMalletHead",   (9.96, 0.90, 1.21), 0.078, 0.074, 0.24, 16, mat_iron,    col_prop, rot=(math.radians(90), 0, 0.24))
add_cyl("H13_BenchToolBar",      (9.72, 0.35, 1.15), 0.020, 0.016, 0.64, 10, mat_iron,    col_prop, rot=(0, math.radians(90), -0.32))
add_cyl("H13_BenchBronzeCup",    (9.92, 1.58, 1.25), 0.115, 0.095, 0.26, 20, mat_bronze,  col_prop)
add_box("H13_BenchWhetstone",    (9.58, 1.32, 1.17), (0.34, 0.16, 0.09), mat_pier, col_prop, rot=(0, 0, 0.15), bevel_w=0.012)
build_detailed_qin_jar(10.35, 0.12, 55, scale=0.68, mat=mat_oil_jug, style=3, rot_z=-0.5, has_ears=True, has_rope=False, has_lid=False)
bpy.data.objects["H13_JarPiv_55"].location.z = 1.13

# Thick Oxidized Verdigris Copper Acoustic Pipe descending cleanly inside UPPER-RIGHT frame edge!
pipe_x, pipe_y = 10.6, 4.4
add_cyl("H13_AcousticPipeUpper", (pipe_x, pipe_y, 6.2), 0.36, 0.36, 5.8, 28, mat_pipe, col_prop)
for pz in (3.8, 5.4, 7.0):
    add_cyl(f"H13_PipeFlange_{pz:.1f}", (pipe_x, pipe_y, pz), 0.45, 0.45, 0.16, 28, mat_iron, col_prop)
add_cyl("H13_PipeElbow", (pipe_x + 0.48, pipe_y, 3.45), 0.34, 0.34, 1.15, 24, mat_pipe, col_prop, rot=(0, math.radians(52), 0))


# ==============================================================================
# 7. SLENDER FORGED-IRON TRIPOD BRAZIERS WITH REALISTIC FIERY FLAMES
# ==============================================================================
m_flame = bpy.data.materials.new("H13_v36_FireFlame")
m_flame.use_nodes = True
fnt = m_flame.node_tree; fnt.nodes.clear()
fo = fnt.nodes.new("ShaderNodeOutputMaterial")
fm = fnt.nodes.new("ShaderNodeMixShader")
ft = fnt.nodes.new("ShaderNodeBsdfTransparent")
fe = fnt.nodes.new("ShaderNodeEmission")
fe.inputs["Color"].default_value = (1.0, 0.34, 0.03, 1.0); fe.inputs["Strength"].default_value = 34.0
ftc = fnt.nodes.new("ShaderNodeTexCoord"); fsep = fnt.nodes.new("ShaderNodeSeparateXYZ")
fnt.links.new(ftc.outputs["Generated"], fsep.inputs["Vector"])
fcr = fnt.nodes.new("ShaderNodeValToRGB")
fcr.color_ramp.elements[0].position = 0.05; fcr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
fcr.color_ramp.elements[1].position = 0.92; fcr.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
fnt.links.new(fsep.outputs["Z"], fcr.inputs["Fac"])
fnt.links.new(fcr.outputs["Color"], fm.inputs["Fac"])
fnt.links.new(ft.outputs["BSDF"], fm.inputs[1]); fnt.links.new(fe.outputs["Emission"], fm.inputs[2])
fnt.links.new(fm.outputs["Shader"], fo.inputs["Surface"])

def add_slender_iron_brazier(cx, cy, bid, energy=2800.0, scale=1.0):
    for k in range(3):
        a = k * math.tau / 3.0 + 0.35
        lx = cx + math.cos(a) * 0.22 * scale; ly = cy + math.sin(a) * 0.22 * scale
        add_cyl(f"H13_SLeg_{bid}_{k}", (lx, ly, 0.34 * scale), 0.018*scale, 0.022*scale, 0.72*scale, 10, mat_iron, col_prop,
                rot=(math.sin(a)*0.16, -math.cos(a)*0.16, 0.0))
    add_cyl(f"H13_SBowl_{bid}", (cx, cy, 0.70*scale), 0.14*scale, 0.34*scale, 0.24*scale, 24, mat_iron, col_prop)
    add_cyl(f"H13_SRim_{bid}",  (cx, cy, 0.82*scale), 0.37*scale, 0.35*scale, 0.05*scale, 24, mat_bronze, col_prop)
    for fi, (ox, oy, h, rb) in enumerate([(0, 0, 0.50, 0.14), (0.08, 0.05, 0.36, 0.09), (-0.07, -0.05, 0.38, 0.09), (0.04, -0.07, 0.28, 0.07)]):
        add_cyl(f"H13_SFlm_{bid}_{fi}", (cx + ox*scale, cy + oy*scale, (0.82 + h*0.42)*scale),
                rb*scale, 0.005, h*scale, 10, m_flame, col_prop)
    ld = bpy.data.lights.new(f"H13_BrazierLight_{bid}", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.38, 0.05); ld.shadow_soft_size = 0.22
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (cx, cy, 1.18 * scale)
    lo.visible_glossy = True
    col_lgt.objects.link(lo)

# Hero foreground brazier right beside Pier 1A (~37% X)!
add_slender_iron_brazier(1.65, 2.25, 0, energy=3000.0, scale=1.0)
# Far-right brazier right beside the misty archway (~83% X)!
add_slender_iron_brazier(7.25, 23.6, 1, energy=2400.0, scale=0.88)


# ==============================================================================
# 8. VOLUMETRIC MIST, BALANCED LIGHTING & EXACT 35-DEG DIAGONAL CAMERA!
# ==============================================================================
world = bpy.data.worlds.new("H13_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg  = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.010, 0.020, 0.028, 1.0)
wbg.inputs["Strength"].default_value = 0.10
wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.48, 0.74, 0.86, 1.0)
wvol.inputs["Density"].default_value = 0.0022
wvol.inputs["Anisotropy"].default_value = 0.68
wnt.links.new(wvol.outputs["Volume"], wout.inputs["Volume"])

for lname, loc, rot, szx, szy, en, col in (
    ("H13_VaultBounce", (3.5,  8.5, 4.6), (165, 0,   0), 12.0, 14.0, 1650.0, (0.46, 0.72, 0.86)),
    ("H13_BunkFill",    (4.5,  6.5, 4.2), ( 56, 0,  76),  9.5,  3.2, 1450.0, (0.58, 0.78, 0.90)),
    ("H13_RightShelfL", (9.5, 18.5, 4.0), ( 74, 0,  15),  6.5,  3.2, 1250.0, (0.56, 0.80, 0.94)),
    ("H13_ChestRim",    (2.5, -5.5, 2.8), ( 68, 0,  46),  4.2,  2.8, 1450.0, (0.86, 0.76, 0.62)),
    ("H13_ShieldRim",   (4.2,  6.8, 2.6), ( 74, 0,  58),  3.2,  2.2, 1650.0, (0.76, 0.88, 0.74)),
    ("H13_FgJarRim",    (7.8, -2.5, 2.5), ( 54, 0, -48),  2.2,  1.6,   95.0, (0.56, 0.78, 0.88)),
    ("H13_FgJarWarm",   (7.9, -1.6, 1.8), ( 68, 0, -82),  2.0,  1.5,  175.0, (1.00, 0.62, 0.28)),
):
    ld = bpy.data.lights.new(lname, type='AREA')
    ld.shape = 'RECTANGLE'; ld.size = szx; ld.size_y = szy; ld.energy = en; ld.color = col
    lo = bpy.data.objects.new(lname, ld); lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot)
    lo.visible_volume_scatter = False; lo.visible_glossy = False
    col_lgt.objects.link(lo)

# EXACT 35-DEG DIAGONAL CAMERA FRAMING MATCHING H13_W5_西翼拱券石室兵营.jpg!
cam_data = bpy.data.cameras.new("H13_MainCam")
cam_data.lens = 25.0
cam_data.clip_start = 0.1
cam_data.clip_end = 200.0
cam_obj = bpy.data.objects.new("H13_MainCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

cam_pos = Vector((10.4, -7.2, 2.15))
cam_tgt = Vector((-3.2, 13.0, 3.35))
cam_obj.location = cam_pos
cam_obj.rotation_euler = (cam_tgt - cam_pos).to_track_quat('-Z', 'Y').to_euler()

# ==============================================================================
# 9. CYCLES GPU OPTIX RENDER SETTINGS & SAVE
# ==============================================================================
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.get_devices()
for d in prefs.devices:
    d.use = (d.type == 'OPTIX')

scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPTIX'
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.volume_bounces = 0
scene.cycles.sample_clamp_indirect = 8.0

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 95

scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = 0.05

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V36_H13_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)
scene.render.filepath = OUT_JPG
bpy.ops.render.render(write_still=True)
print("V36_H13_DONE:", OUT_JPG, flush=True)
