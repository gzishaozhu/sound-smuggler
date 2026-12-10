# -*- coding: utf-8 -*-
"""
QI-01 v30.0 TRUE 1-TO-1 AAA 2K PHOTOGRAMMETRY — H13_W5 西翼拱券石室兵营
Exact 1-to-1 match to H13_W5_西翼拱券石室兵营.jpg:
  - Multi-bay subterranean Qin groin-vaulted stone hypostyle barracks (3/4 diagonal view)
  - Massive rusticated square stone piers with carved Qin scroll-band capitals & intersecting
    semicircular stone rib arches + brick groin-vault webs
  - Multiple recessed rectangular vault skylights (with stone grating on far bays) pouring
    cool cyan-blue volumetric god-rays & hazy mist across the arches
  - Double-tiered carved stone bunk beds draped with coarse woven hemp blankets & bedrolls
  - Forged bronze/iron weapon racks holding tall Qin bronze halberds (戟) + embossed round
    verdigris-bronze shields (铜盾)
  - Foreground-left 3 domed-lid iron-banded verdigris-bronze military chests
  - Foreground-right stone workbench with tools, terracotta storage jar clusters (陶瓮),
    scattered broken stone rubble, and thick vertical verdigris copper acoustic pipe
  - Recessed perimeter stone wall shelving bays stacked with rolled mats/scrolls
  - Glowing misty far-right semicircular archway + blazing tripod fire braziers reflecting
    warm gold across wet mossy broken flagstones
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
# 2K PHOTOGRAMMETRY & BESPOKE BARRACKS MATERIALS
# ==============================================================================
def make_cold_qin_masonry(name, pack="defense_wall", uv_scale=0.55, val=0.22, bump_str=0.85,
                          tint_col=(0.48, 0.65, 0.75, 1.0), spec=0.24):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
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
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85
    tint.inputs[7].default_value = tint_col
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.0
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(tint.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.0
    rmap.inputs["From Max"].default_value = 1.0
    rmap.inputs["To Min"].default_value = 0.56
    rmap.inputs["To Max"].default_value = 0.90
    nt.links.new(img_r.outputs["Color"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 1.15
    nt.links.new(img_n.outputs["Color"], nmap.inputs["Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.06
    nt.links.new(img_d.outputs["Color"], bump.inputs["Height"])
    nt.links.new(nmap.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wet_mossy_flagstone(name):
    """Wet uneven dark slate flagstones with dark-green moss in mortar crevices & glossy puddles."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.55

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.45, 0.45, 0.45)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(PBR_ROOT, "monastery_stone_floor")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Dark cold slate base stone
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.12
    hsv.inputs["Value"].default_value = 0.16
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.80
    tint.inputs[7].default_value = (0.50, 0.68, 0.72, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Crevice moss mask (low displacement + patchy world noise)
    moss_noise = nt.nodes.new("ShaderNodeTexNoise")
    moss_noise.inputs["Scale"].default_value = 0.38
    moss_noise.inputs["Detail"].default_value = 8.0
    moss_noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], moss_noise.inputs["Vector"])

    inv_d = nt.nodes.new("ShaderNodeMapRange")
    inv_d.inputs["From Min"].default_value = 0.15
    inv_d.inputs["From Max"].default_value = 0.52
    inv_d.inputs["To Min"].default_value = 1.0
    inv_d.inputs["To Max"].default_value = 0.0
    nt.links.new(img_d.outputs["Color"], inv_d.inputs["Value"])

    moss_mul = nt.nodes.new("ShaderNodeMath"); moss_mul.operation = 'MULTIPLY'
    nt.links.new(inv_d.outputs["Result"], moss_mul.inputs[0])
    nt.links.new(moss_noise.outputs["Fac"], moss_mul.inputs[1])

    moss_ramp = nt.nodes.new("ShaderNodeMapRange")
    moss_ramp.inputs["From Min"].default_value = 0.18
    moss_ramp.inputs["From Max"].default_value = 0.55
    moss_ramp.inputs["To Min"].default_value = 0.0
    moss_ramp.inputs["To Max"].default_value = 0.88
    nt.links.new(moss_mul.outputs["Value"], moss_ramp.inputs["Value"])

    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = 'RGBA'
    mix_moss.inputs[7].default_value = (0.045, 0.095, 0.032, 1.0)  # deep damp moss green
    nt.links.new(moss_ramp.outputs["Result"], mix_moss.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_moss.inputs[6])

    # Wet puddle mask (broad world noise -> glossy dark puddles!)
    puddle_noise = nt.nodes.new("ShaderNodeTexNoise")
    puddle_noise.inputs["Scale"].default_value = 0.22
    puddle_noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], puddle_noise.inputs["Vector"])

    puddle_ramp = nt.nodes.new("ShaderNodeMapRange")
    puddle_ramp.inputs["From Min"].default_value = 0.44
    puddle_ramp.inputs["From Max"].default_value = 0.62
    puddle_ramp.inputs["To Min"].default_value = 0.0
    puddle_ramp.inputs["To Max"].default_value = 1.0
    nt.links.new(puddle_noise.outputs["Fac"], puddle_ramp.inputs["Value"])

    # Darken wet stone slightly
    wet_darken = nt.nodes.new("ShaderNodeMix")
    wet_darken.data_type = 'RGBA'
    wet_darken.blend_type = 'MULTIPLY'
    wet_darken.inputs[7].default_value = (0.55, 0.60, 0.64, 1.0)
    nt.links.new(puddle_ramp.outputs["Result"], wet_darken.inputs["Factor"])
    nt.links.new(mix_moss.outputs[2], wet_darken.inputs[6])
    nt.links.new(wet_darken.outputs[2], bsdf.inputs["Base Color"])

    # Roughness: 0.05 in puddles, 0.48-0.78 on damp stone
    dry_r = nt.nodes.new("ShaderNodeMapRange")
    dry_r.inputs["To Min"].default_value = 0.36
    dry_r.inputs["To Max"].default_value = 0.78
    nt.links.new(img_r.outputs["Color"], dry_r.inputs["Value"])

    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = 'FLOAT'
    mix_r.inputs["B"].default_value = 0.045
    nt.links.new(puddle_ramp.outputs["Result"], mix_r.inputs["Factor"])
    nt.links.new(dry_r.outputs["Result"], mix_r.inputs["A"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    # Flatten normal slightly inside puddles
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 1.0
    nt.links.new(img_n.outputs["Color"], nmap.inputs["Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.72
    bump.inputs["Distance"].default_value = 0.045
    nt.links.new(img_d.outputs["Color"], bump.inputs["Height"])
    nt.links.new(nmap.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_verdigris_bronze(name, base_col=(0.18, 0.14, 0.08, 1.0), patina_col=(0.08, 0.19, 0.15, 1.0),
                          patina_amt=0.45, metal=0.80, rough=0.38):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 4.5
    n1.inputs["Detail"].default_value = 9.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45

    inv_ao = nt.nodes.new("ShaderNodeMath"); inv_ao.operation = 'SUBTRACT'
    inv_ao.inputs[0].default_value = 1.0
    nt.links.new(ao.outputs["AO"], inv_ao.inputs[1])

    pfac = nt.nodes.new("ShaderNodeMath"); pfac.operation = 'ADD'
    nt.links.new(inv_ao.outputs["Value"], pfac.inputs[0])
    mul_n = nt.nodes.new("ShaderNodeMath"); mul_n.operation = 'MULTIPLY'
    mul_n.inputs[1].default_value = patina_amt
    nt.links.new(n1.outputs["Fac"], mul_n.inputs[0])
    nt.links.new(mul_n.outputs["Value"], pfac.inputs[1])

    pramp = nt.nodes.new("ShaderNodeMapRange")
    pramp.inputs["From Min"].default_value = 0.25
    pramp.inputs["From Max"].default_value = 0.80
    pramp.inputs["To Min"].default_value = 0.0
    pramp.inputs["To Max"].default_value = 1.0
    nt.links.new(pfac.outputs["Value"], pramp.inputs["Value"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = base_col
    mix_c.inputs[7].default_value = patina_col
    nt.links.new(pramp.outputs["Result"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough
    rmap.inputs["To Max"].default_value = min(0.82, rough + 0.34)
    nt.links.new(pramp.outputs["Result"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_hemp_fabric(name, col=(0.24, 0.20, 0.14, 1.0)):
    """Coarse rough-woven taupe/beige Qin military hemp blanket."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.35

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 2.8
    n_macro.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_macro.inputs["Vector"])

    n_weave = nt.nodes.new("ShaderNodeTexWave")
    n_weave.wave_type = 'BANDS'
    n_weave.inputs["Scale"].default_value = 42.0
    n_weave.inputs["Distortion"].default_value = 1.8
    nt.links.new(tc.outputs["Object"], n_weave.inputs["Vector"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (col[0]*0.65, col[1]*0.65, col[2]*0.65, 1.0)
    mix_c.inputs[7].default_value = col
    nt.links.new(n_macro.outputs["Fac"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n_weave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_terracotta(name, col=(0.16, 0.085, 0.048, 1.0), rough=0.46):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.38

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6.0
    n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.inputs[6].default_value = (col[0]*0.55, col[1]*0.55, col[2]*0.55, 1.0)
    mix_c.inputs[7].default_value = col
    nt.links.new(n.outputs["Fac"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough - 0.12
    rmap.inputs["To Max"].default_value = rough + 0.18
    nt.links.new(n.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_emissive(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = col
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


mat_pier    = make_cold_qin_masonry("H13_PierStone", "defense_wall", uv_scale=0.52, val=0.17, bump_str=0.98,
                                    tint_col=(0.44, 0.62, 0.74, 1.0), spec=0.28)
mat_vault   = make_cold_qin_masonry("H13_VaultBrick", "castle_brick_07", uv_scale=0.62, val=0.15, bump_str=0.78,
                                    tint_col=(0.38, 0.56, 0.68, 1.0), spec=0.22)
mat_wall    = make_cold_qin_masonry("H13_WallStone", "castle_brick_07", uv_scale=0.54, val=0.15, bump_str=0.82,
                                    tint_col=(0.40, 0.58, 0.70, 1.0), spec=0.22)
mat_bunk    = make_cold_qin_masonry("H13_BunkStone", "defense_wall", uv_scale=0.78, val=0.19, bump_str=0.92,
                                    tint_col=(0.50, 0.62, 0.68, 1.0), spec=0.24)
mat_floor   = make_wet_mossy_flagstone("H13_WetMossyFloor")
mat_bronze  = make_verdigris_bronze("H13_AntiqueBronze", (0.20, 0.13, 0.05, 1.0), (0.05, 0.16, 0.12, 1.0), 0.48, 0.86, 0.34)
mat_pipe    = make_verdigris_bronze("H13_CopperPipe", (0.11, 0.09, 0.05, 1.0), (0.04, 0.20, 0.16, 1.0), 0.78, 0.80, 0.40)
mat_iron    = make_verdigris_bronze("H13_ForgedIron", (0.045, 0.05, 0.055, 1.0), (0.08, 0.05, 0.025, 1.0), 0.35, 0.88, 0.44)
mat_chest_w = make_verdigris_bronze("H13_ChestBronzeWood", (0.11, 0.075, 0.038, 1.0), (0.045, 0.14, 0.11, 1.0), 0.58, 0.54, 0.44)
mat_hemp    = make_hemp_fabric("H13_HempBlanket", (0.20, 0.165, 0.115, 1.0))
mat_hemp_dk = make_hemp_fabric("H13_HempDark", (0.13, 0.105, 0.075, 1.0))
mat_scroll  = make_hemp_fabric("H13_ScrollRoll", (0.16, 0.13, 0.085, 1.0))
mat_pot1    = make_terracotta("H13_TerracottaDark", (0.055, 0.026, 0.013, 1.0), 0.42)
mat_pot2    = make_terracotta("H13_TerracottaWarm", (0.085, 0.040, 0.020, 1.0), 0.48)
mat_sky_em  = make_emissive("H13_SkylightGlow", (0.62, 0.86, 1.0, 1.0), 16.0)
mat_fire_em = make_emissive("H13_FireCore", (1.0, 0.32, 0.02, 1.0), 55.0)
mat_mist_em = make_emissive("H13_MistPortal", (0.42, 0.68, 0.82, 1.0), 0.95)


# ==============================================================================
# HELPER GEOMETRY BUILDERS
# ==============================================================================
def apply_box_uv(bm, scale=0.4):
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


def add_box(name, loc, dim, mat, col, rot=(0, 0, 0), bevel_w=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=dim, verts=bm.verts)
    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=2, affect='EDGES')
    apply_box_uv(bm, scale=0.4)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_cylinder(name, loc, r_bot, r_top, depth, segs, mat, col, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=max(segs, 24),
                          radius1=r_bot, radius2=r_top, depth=depth)
    apply_box_uv(bm, scale=0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


# ==============================================================================
# 1. FLOOR & HALL GRID CONSTANTS
# ==============================================================================
# Grid: X piers at [-16.8, -8.4, 0.0, 8.4], Y piers at [-8.8, 0.0, 8.8, 17.6, 26.4]
BX = 8.4
BY = 8.8
X_PIERS = [-16.8, -8.4, 0.0, 8.4]
Y_PIERS = [-8.8, 0.0, 8.8, 17.6, 26.4]
Z_SPRING = 5.65
ARCH_RX = 4.2   # half of BX
ARCH_RY = 4.4   # half of BY
Z_CROWN = Z_SPRING + 4.05  # ~9.70m

# Main wet mossy floor with subtle unevenness
bm_fl = bmesh.new()
bmesh.ops.create_grid(bm_fl, x_segments=48, y_segments=64, size=1.0)
rng = random.Random(1301)
for v in bm_fl.verts:
    v.co.x = -4.2 + v.co.x * 16.5
    v.co.y = 10.5 + v.co.y * 28.0
    v.co.z = rng.uniform(-0.025, 0.028)
apply_box_uv(bm_fl, scale=0.35)
m_fl = bpy.data.meshes.new("H13_MainFloor")
bm_fl.to_mesh(m_fl); bm_fl.free()
o_fl = bpy.data.objects.new("H13_MainFloor", m_fl)
o_fl.data.materials.append(mat_floor)
col_arch.objects.link(o_fl)

# Extra loose raised flagstones & broken stone slabs on the floor (matches concept foreground!)
def scatter_floor_slabs():
    r = random.Random(1302)
    # Loose flat slabs across the main aisle
    for i in range(65):
        sx = r.uniform(-6.5, 7.6)
        sy = r.uniform(-7.0, 24.5)
        w = r.uniform(0.55, 1.35)
        d = r.uniform(0.45, 1.15)
        h = r.uniform(0.035, 0.075)
        add_box(f"H13_LooseSlab_{i}", (sx, sy, h*0.35), (w, d, h), mat_floor, col_arch,
                rot=(r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.03), r.uniform(-0.12, 0.12)),
                bevel_w=0.015)
    # Rubble brick clusters near midground jars & foreground right jars & foreground left chests
    rubble_centers = [
        (1.6, 7.6, 18), (5.5, -3.5, 22), (-1.2, -3.2, 16), (3.4, -4.5, 12)
    ]
    idx = 0
    for cx, cy, cnt in rubble_centers:
        for _ in range(cnt):
            rx = cx + r.uniform(-1.8, 1.8)
            ry = cy + r.uniform(-1.6, 1.6)
            bw = r.uniform(0.14, 0.34)
            bd = r.uniform(0.10, 0.24)
            bh = r.uniform(0.06, 0.14)
            add_box(f"H13_Rubble_{idx}", (rx, ry, bh*0.45), (bw, bd, bh), mat_pier, col_prop,
                    rot=(r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(0, 3.14)),
                    bevel_w=0.012)
            idx += 1

scatter_floor_slabs()


# ==============================================================================
# 2. MASSIVE RUSTICATED SQUARE PIERS WITH CARVED QIN SCROLL CAPITALS
# ==============================================================================
def build_rusticated_pier(px, py, pid):
    r = random.Random(1310 + pid * 17)
    # Stepped plinth base
    add_box(f"H13_PierBase0_{pid}", (px, py, 0.16), (1.72, 1.72, 0.32), mat_pier, col_arch, bevel_w=0.03)
    add_box(f"H13_PierBase1_{pid}", (px, py, 0.44), (1.48, 1.48, 0.26), mat_pier, col_arch, bevel_w=0.025)

    # 8 stacked rusticated rough-hewn stone block courses (gives authentic jagged silhouette!)
    z_cur = 0.57
    course_h = (4.85 - 0.57) / 8.0
    for c in range(8):
        w = 1.24 + r.uniform(-0.045, 0.055)
        d = 1.24 + r.uniform(-0.045, 0.055)
        ox = r.uniform(-0.025, 0.025)
        oy = r.uniform(-0.025, 0.025)
        add_box(f"H13_PierCourse_{pid}_{c}", (px + ox, py + oy, z_cur + course_h * 0.5),
                (w, d, course_h - 0.018), mat_pier, col_arch, bevel_w=0.032)
        z_cur += course_h

    # Carved Qin scroll-band necking + stepped flared capital
    add_box(f"H13_PierNeck_{pid}", (px, py, 5.02), (1.38, 1.38, 0.28), mat_bunk, col_arch, bevel_w=0.025)
    # Recessed decorative horizontal relief grooves around capital frieze
    add_box(f"H13_PierFrieze_{pid}", (px, py, 5.30), (1.46, 1.46, 0.28), mat_bunk, col_arch, bevel_w=0.02)
    add_box(f"H13_PierAbacus_{pid}", (px, py, 5.56), (1.68, 1.68, 0.24), mat_pier, col_arch, bevel_w=0.025)


pid = 0
for px in X_PIERS:
    for py in Y_PIERS:
        # Skip interior piers on far back archway opening if needed; all grid nodes get piers!
        build_rusticated_pier(px, py, pid)
        pid += 1


# ==============================================================================
# 3. INTERSECTING SEMICIRCULAR STONE RIB ARCHES & GROIN VAULTS WITH SKYLIGHTS
# ==============================================================================
def build_rib_arch(p1, p2, z_spring, height, thickness, depth, name):
    """True 3D voussoir stone rib arch between two piers."""
    bm = bmesh.new()
    v1 = Vector((p1[0], p1[1], z_spring))
    v2 = Vector((p2[0], p2[1], z_spring))
    diff = v2 - v1
    span = diff.length
    fwd = diff.normalized()
    right = Vector((-fwd.y, fwd.x, 0.0))
    mid = (v1 + v2) * 0.5

    segs = 20
    r_in = span * 0.5 - 0.52
    r_out = r_in + thickness
    half_d = depth * 0.5

    rings = []
    for i in range(segs + 1):
        ang = math.pi * (i / segs)  # 0 to pi
        ca = math.cos(ang)
        sa = math.sin(ang)
        # Elliptical height scaling so both X and Y arches meet cleanly at Z_CROWN
        p_in  = mid - fwd * (r_in * ca)  + Vector((0, 0, height * sa))
        p_out = mid - fwd * (r_out * ca) + Vector((0, 0, (height + thickness) * sa))
        # Outer spandrel top flat cap at Z_CROWN + 0.55
        p_top = Vector((p_out.x, p_out.y, z_spring + height + 0.55))
        ring = [
            bm.verts.new(p_in - right * half_d),
            bm.verts.new(p_in + right * half_d),
            bm.verts.new(p_out + right * half_d),
            bm.verts.new(p_out - right * half_d),
        ]
        rings.append(ring)

    for i in range(segs):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])

    # Spandrel triangular fill above arch haunches so there are NO gaps above piers
    for i in range(segs):
        ang0 = math.pi * (i / segs)
        ang1 = math.pi * ((i + 1) / segs)
        p0 = mid - fwd * (r_out * math.cos(ang0)) + Vector((0, 0, (height + thickness * 0.6) * math.sin(ang0)))
        p1_s = mid - fwd * (r_out * math.cos(ang1)) + Vector((0, 0, (height + thickness * 0.6) * math.sin(ang1)))
        t0 = Vector((p0.x, p0.y, z_spring + height + 0.75))
        t1 = Vector((p1_s.x, p1_s.y, z_spring + height + 0.75))
        for side in (-1.0, 1.0):
            v_a = bm.verts.new(p0 + right * (half_d * 0.72 * side))
            v_b = bm.verts.new(p1_s + right * (half_d * 0.72 * side))
            v_c = bm.verts.new(t1 + right * (half_d * 0.72 * side))
            v_d = bm.verts.new(t0 + right * (half_d * 0.72 * side))
            try:
                bm.faces.new((v_a, v_b, v_c, v_d) if side > 0 else (v_d, v_c, v_b, v_a))
            except ValueError:
                pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uv(bm, scale=0.45)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat_pier)
    col_arch.objects.link(obj)
    return obj


# Build all X-direction and Y-direction rib arches
arch_id = 0
for py in Y_PIERS:
    for xi in range(len(X_PIERS) - 1):
        build_rib_arch((X_PIERS[xi], py), (X_PIERS[xi + 1], py),
                       Z_SPRING, 4.05, 0.52, 0.92, f"H13_ArchX_{arch_id}")
        arch_id += 1

for px in X_PIERS:
    for yi in range(len(Y_PIERS) - 1):
        build_rib_arch((px, Y_PIERS[yi]), (px, Y_PIERS[yi + 1]),
                       Z_SPRING, 4.05, 0.52, 0.92, f"H13_ArchY_{arch_id}")
        arch_id += 1


# Groin Vault Bays with Rectangular Skylight Cutouts!
# Skylight bays matching the concept art:
# Right aisle bays (xi=2: X in [0.0, 8.4]): yi=0 (-8.8..0), yi=1 (0..8.8), yi=2 (8.8..17.6), yi=3 (17.6..26.4) -> ALL 4 have skylights!
# Center aisle bays (xi=1: X in [-8.4, 0.0]): yi=2 (8.8..17.6), yi=3 (17.6..26.4) -> 2 skylights!
# Left aisle bay (xi=0: X in [-16.8, -8.4]): yi=1 (0..8.8) -> 1 skylight behind Pier A1!
SKYLIGHT_BAYS = {
    (2, 0): (2.5, 2.2, False),   # top-right foreground skylight
    (2, 1): (2.4, 2.2, False),   # mid-right skylight
    (2, 2): (2.3, 2.1, True),    # far-right skylight with stone grating!
    (2, 3): (2.2, 2.0, True),    # very far right skylight
    (1, 2): (2.3, 2.0, False),   # center-mid skylight
    (1, 3): (2.2, 2.0, False),   # center-far skylight
    (0, 1): (2.2, 2.0, False),   # left-back glowing skylight behind Pier A1
}

def build_groin_vault_bay(x0, x1, y0, y1, xi, yi):
    """True groin-vault stone brick bay with optional rectangular skylight shaft & grating."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    hx = (x1 - x0) * 0.5
    hy = (y1 - y0) * 0.5
    has_sky = (xi, yi) in SKYLIGHT_BAYS
    sky_wx, sky_wy, has_grate = SKYLIGHT_BAYS.get((xi, yi), (0.0, 0.0, False))

    nx, ny = 14, 14
    bm = bmesh.new()
    verts = [[None] * (ny + 1) for _ in range(nx + 1)]
    for ix in range(nx + 1):
        u = -1.0 + 2.0 * (ix / nx)  # -1..1
        for iy in range(ny + 1):
            v = -1.0 + 2.0 * (iy / ny)
            # Groin vault height = Z_SPRING + H * sqrt(1 - min(u^2, v^2))
            m2 = min(u * u, v * v)
            z = Z_SPRING + 4.18 * math.sqrt(max(0.0, 1.0 - m2 * 0.94))
            verts[ix][iy] = bm.verts.new((cx + u * hx, cy + v * hy, z))

    for ix in range(nx):
        for iy in range(ny):
            # Center of quad
            ux = -1.0 + 2.0 * ((ix + 0.5) / nx)
            vy = -1.0 + 2.0 * ((iy + 0.5) / ny)
            if has_sky and abs(ux * hx) < sky_wx * 0.5 and abs(vy * hy) < sky_wy * 0.5:
                continue  # Leave clean rectangular skylight opening!
            bm.faces.new((verts[ix][iy], verts[ix + 1][iy], verts[ix + 1][iy + 1], verts[ix][iy + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Make normals point downward into the room
    for f in bm.faces:
        if f.normal.z > 0:
            f.normal_flip()
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.35)
    apply_box_uv(bm, scale=0.42)
    mesh = bpy.data.meshes.new(f"H13_GroinVault_{xi}_{yi}")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(f"H13_GroinVault_{xi}_{yi}", mesh)
    obj.data.materials.append(mat_vault)
    col_arch.objects.link(obj)

    if has_sky:
        # Build deep recessed rectangular stone skylight shaft collar
        z_bot = Z_CROWN - 0.15
        shaft_h = 2.6
        t = 0.38
        add_box(f"H13_SkyN_{xi}_{yi}", (cx, cy + sky_wy*0.5 + t*0.5, z_bot + shaft_h*0.5),
                (sky_wx + t*2, t, shaft_h), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_SkyS_{xi}_{yi}", (cx, cy - sky_wy*0.5 - t*0.5, z_bot + shaft_h*0.5),
                (sky_wx + t*2, t, shaft_h), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_SkyE_{xi}_{yi}", (cx + sky_wx*0.5 + t*0.5, cy, z_bot + shaft_h*0.5),
                (t, sky_wy, shaft_h), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_SkyW_{xi}_{yi}", (cx - sky_wx*0.5 - t*0.5, cy, z_bot + shaft_h*0.5),
                (t, sky_wy, shaft_h), mat_pier, col_arch, bevel_w=0.02)

        # Glowing sky cap at top of shaft
        add_box(f"H13_SkyGlow_{xi}_{yi}", (cx, cy, z_bot + shaft_h - 0.05),
                (sky_wx + 0.1, sky_wy + 0.1, 0.12), mat_sky_em, col_lgt)

        # Stone grating bars on far skylights (matches concept art!)
        if has_grate:
            for gi in range(-2, 3):
                gx = cx + gi * (sky_wx / 5.5)
                add_box(f"H13_SkyGrate_{xi}_{yi}_{gi}", (gx, cy, z_bot + 1.05),
                        (0.11, sky_wy + 0.1, 0.22), mat_pier, col_arch)

        # Downward cyan skylight Area Light (crisp volumetric shafts, NO white washout!)
        l_data = bpy.data.lights.new(f"H13_SkyArea_{xi}_{yi}", type='AREA')
        l_data.shape = 'RECTANGLE'
        l_data.size = sky_wx * 0.90
        l_data.size_y = sky_wy * 0.90
        l_data.energy = 3800.0 if xi == 2 else 3000.0
        l_data.color = (0.52, 0.82, 1.0)
        l_data.spread = math.radians(52)
        lo = bpy.data.objects.new(f"H13_SkyArea_{xi}_{yi}", l_data)
        lo.location = (cx, cy, z_bot + 1.4)
        lo.rotation_euler = (math.radians(-6), math.radians(-10), 0.0)
        col_lgt.objects.link(lo)


for xi in range(len(X_PIERS) - 1):
    for yi in range(len(Y_PIERS) - 1):
        build_groin_vault_bay(X_PIERS[xi], X_PIERS[xi + 1], Y_PIERS[yi], Y_PIERS[yi + 1], xi, yi)


# ==============================================================================
# 4. PERIMETER WALLS, RECESSED SHELVING ALCOVES & FAR GLOWING MISTY ARCHWAY
# ==============================================================================
# Solid outer enclosure walls (behind camera, left, right, back)
add_box("H13_WallLeft",  (-17.4, 8.8, 5.5), (0.8, 38.0, 12.0), mat_wall, col_arch)
add_box("H13_WallRight", (9.1,   8.8, 5.5), (0.8, 38.0, 12.0), mat_wall, col_arch)
add_box("H13_WallSouth", (-4.2, -9.4, 5.5), (28.0, 0.8, 12.0), mat_wall, col_arch)

# Back Wall (Y=26.8): solid in left & center bays, OPEN ARCHWAY in right bay (X in [0.0, 8.4])
add_box("H13_WallBackLC", (-8.4, 27.0, 5.5), (18.2, 0.9, 12.0), mat_wall, col_arch)

# Far-Right Archway Frame at (X=4.2, Y=26.4)
# Left & right arch jambs
add_box("H13_FarArchJambL", (1.25, 26.4, 3.0), (1.4, 1.2, 6.0), mat_pier, col_arch, bevel_w=0.03)
add_box("H13_FarArchJambR", (7.15, 26.4, 3.0), (1.4, 1.2, 6.0), mat_pier, col_arch, bevel_w=0.03)
# Archway wall head above arch
add_box("H13_FarArchHead", (4.2, 26.6, 8.8), (8.4, 0.9, 4.4), mat_wall, col_arch)
# Inner semicircular stone archway ring (W=4.5m, spring Z=3.8m, crown Z=6.05m)
build_rib_arch((1.4, 26.35), (7.0, 26.35), 3.65, 2.45, 0.45, 1.15, "H13_FarArchRing")

# Deep misty tunnel beyond the far archway (Y=26.8..38.0)
add_box("H13_TunnelL", (1.4, 32.5, 4.0), (0.6, 12.0, 8.5), mat_wall, col_arch)
add_box("H13_TunnelR", (7.0, 32.5, 4.0), (0.6, 12.0, 8.5), mat_wall, col_arch)
add_box("H13_TunnelTop", (4.2, 32.5, 7.2), (6.4, 12.0, 0.6), mat_vault, col_arch)
add_box("H13_TunnelFloor", (4.2, 32.5, 0.0), (6.4, 12.0, 0.2), mat_floor, col_arch)
# Soft glowing blue-white mist plane at far end of tunnel
add_box("H13_TunnelMistBackdrop", (4.2, 36.8, 3.4), (5.8, 0.15, 7.0), mat_mist_em, col_lgt)

# Volumetric portal backlight streaming out of the far archway
lp_data = bpy.data.lights.new("H13_FarArchMistLight", type='AREA')
lp_data.shape = 'RECTANGLE'
lp_data.size = 4.0
lp_data.size_y = 5.2
lp_data.energy = 5200.0
lp_data.color = (0.56, 0.82, 0.98)
lp_data.spread = math.radians(58)
lp_obj = bpy.data.objects.new("H13_FarArchMistLight", lp_data)
lp_obj.location = (4.2, 30.8, 3.2)
lp_obj.rotation_euler = (math.radians(90), 0.0, 0.0)  # pointing toward -Y!
col_lgt.objects.link(lp_obj)


# Recessed Stone Shelving Alcoves filled with neatly stacked rolled mats/scrolls
def build_wall_shelf_bay(cx, cy, width, facing, bid):
    """Built-in stone shelving unit with 4 shelves stacked with cylindrical bedrolls/scrolls."""
    r = random.Random(1350 + bid * 29)
    # facing: 'W' (on right wall facing -X), 'E' (on left wall facing +X), 'S' (on back wall facing -Y)
    depth = 0.95
    h_tot = 4.65
    z_base = 0.65

    if facing in ('W', 'E'):
        sgn = -1.0 if facing == 'W' else 1.0
        # Outer stone frame posts & lintel
        add_box(f"H13_ShFrameN_{bid}", (cx + sgn*0.15, cy + width*0.5, h_tot*0.5), (depth, 0.34, h_tot), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_ShFrameS_{bid}", (cx + sgn*0.15, cy - width*0.5, h_tot*0.5), (depth, 0.34, h_tot), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_ShTop_{bid}",    (cx + sgn*0.15, cy, h_tot + 0.16), (depth + 0.15, width + 0.5, 0.34), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_ShBase_{bid}",   (cx + sgn*0.15, cy, z_base*0.5), (depth + 0.12, width + 0.3, z_base), mat_pier, col_arch, bevel_w=0.02)
        # 4 shelves + vertical divider + stacked rolls
        for si in range(4):
            sz = z_base + si * 0.96
            add_box(f"H13_Shelf_{bid}_{si}", (cx + sgn*0.1, cy, sz), (depth*0.85, width - 0.2, 0.12), mat_bunk, col_arch)
            # Stack 2 layers of rolled mats/scrolls along shelf
            n_rolls = int(width / 0.42)
            for ri in range(n_rolls):
                ry = cy - width*0.42 + ri * 0.42 + r.uniform(-0.04, 0.04)
                rad = r.uniform(0.11, 0.15)
                add_cylinder(f"H13_Roll_{bid}_{si}_{ri}", (cx + sgn*0.05, ry, sz + 0.06 + rad),
                             rad, rad, 0.72, 10, mat_scroll if (ri % 2 == 0) else mat_hemp_dk, col_prop,
                             rot=(0.0, math.radians(90), r.uniform(-0.05, 0.05)))
                if r.random() < 0.65:
                    add_cylinder(f"H13_RollT_{bid}_{si}_{ri}", (cx + sgn*0.05, ry + 0.14, sz + 0.06 + rad*2.7),
                                 rad*0.92, rad*0.92, 0.68, 10, mat_hemp, col_prop,
                                 rot=(0.0, math.radians(90), r.uniform(-0.05, 0.05)))
    else:  # 'S' (back wall facing -Y)
        add_box(f"H13_ShFrameL_{bid}", (cx - width*0.5, cy - 0.15, h_tot*0.5), (0.34, depth, h_tot), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_ShFrameR_{bid}", (cx + width*0.5, cy - 0.15, h_tot*0.5), (0.34, depth, h_tot), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_ShTop_{bid}",    (cx, cy - 0.15, h_tot + 0.16), (width + 0.5, depth + 0.15, 0.34), mat_pier, col_arch, bevel_w=0.02)
        add_box(f"H13_ShBase_{bid}",   (cx, cy - 0.15, z_base*0.5), (width + 0.3, depth + 0.12, z_base), mat_pier, col_arch, bevel_w=0.02)
        for si in range(4):
            sz = z_base + si * 0.96
            add_box(f"H13_Shelf_{bid}_{si}", (cx, cy - 0.1, sz), (width - 0.2, depth*0.85, 0.12), mat_bunk, col_arch)
            n_rolls = int(width / 0.44)
            for ri in range(n_rolls):
                rx = cx - width*0.42 + ri * 0.44 + r.uniform(-0.04, 0.04)
                rad = r.uniform(0.11, 0.15)
                add_cylinder(f"H13_Roll_{bid}_{si}_{ri}", (rx, cy - 0.05, sz + 0.06 + rad),
                             rad, rad, 0.72, 10, mat_scroll if (ri % 2 == 0) else mat_hemp_dk, col_prop,
                             rot=(math.radians(90), 0.0, r.uniform(-0.05, 0.05)))


# Place wall shelving bays along Right Wall, Back Wall, and Left Wall
sbid = 0
for sy in [4.4, 13.2, 22.0]:
    build_wall_shelf_bay(8.6, sy, 5.2, 'W', sbid); sbid += 1
for sy in [-4.4, 4.4, 13.2, 22.0]:
    build_wall_shelf_bay(-16.9, sy, 5.2, 'E', sbid); sbid += 1
for sx in [-12.6, -4.2]:
    build_wall_shelf_bay(sx, 26.5, 5.2, 'S', sbid); sbid += 1


# ==============================================================================
# 5. HERO DOUBLE-TIERED STONE BUNK BEDS WITH DRAPED COARSE HEMP BLANKETS
# ==============================================================================
def build_stone_bunk_bed(cx, cy, bid, rot_z=0.0):
    """Authentic Qin carved stone double-tiered barracks bunk with organic draped hemp blankets."""
    r = random.Random(1400 + bid * 31)
    # Dimensions: length 3.8m along Y (or X), width 2.1m, total height 2.55m
    L, W = 3.85, 2.05
    z_low = 0.62
    z_hi  = 2.15

    # Parent empty for clean rotation
    piv = bpy.data.objects.new(f"H13_BunkPivot_{bid}", None)
    piv.location = (cx, cy, 0.0)
    piv.rotation_euler = (0.0, 0.0, rot_z)
    col_prop.objects.link(piv)

    def b_box(name, loc, dim, mat, bv=0.02):
        o = add_box(name, loc, dim, mat, col_prop, bevel_w=bv)
        o.parent = piv
        return o

    # Solid stepped stone plinth base under lower bunk
    b_box(f"H13_BunkBase_{bid}", (0, 0, 0.24), (W + 0.14, L + 0.14, 0.48), mat_bunk, 0.025)
    # 6 heavy square corner/mid stone posts rising to upper bunk
    for sx in (-W*0.44, W*0.44):
        for sy in (-L*0.45, 0.0, L*0.45):
            b_box(f"H13_BunkPost_{bid}_{sx:.1f}_{sy:.1f}", (sx, sy, 1.32), (0.28, 0.28, 2.12), mat_pier, 0.02)

    # Lower & Upper Carved Stone Bed Slabs + Framed Relief Rails
    for tier, tz in ((0, z_low), (1, z_hi)):
        b_box(f"H13_BunkSlab_{bid}_{tier}", (0, 0, tz), (W, L, 0.26), mat_bunk, 0.02)
        # Carved Qin relief side molding strips
        b_box(f"H13_BunkTrimE_{bid}_{tier}", ( W*0.51, 0, tz), (0.08, L + 0.08, 0.30), mat_pier, 0.015)
        b_box(f"H13_BunkTrimW_{bid}_{tier}", (-W*0.51, 0, tz), (0.08, L + 0.08, 0.30), mat_pier, 0.015)
        b_box(f"H13_BunkTrimS_{bid}_{tier}", (0, -L*0.51, tz), (W + 0.12, 0.08, 0.30), mat_pier, 0.015)
        b_box(f"H13_BunkTrimN_{bid}_{tier}", (0,  L*0.51, tz), (W + 0.12, 0.08, 0.30), mat_pier, 0.015)

        # Draped coarse hemp blanket mesh (organic wavy sheet hanging over the +X aisle edge!)
        bm = bmesh.new()
        nx_c, ny_c = 14, 18
        verts = [[None] * (ny_c + 1) for _ in range(nx_c + 1)]
        for ix in range(nx_c + 1):
            u = ix / nx_c  # 0..1 across width, extending past +W*0.5 to drape down!
            for iy in range(ny_c + 1):
                v = iy / ny_c
                y_pos = -L*0.44 + v * (L*0.86)
                if u <= 0.72:
                    x_pos = -W*0.44 + (u / 0.72) * (W*0.95)
                    z_pos = tz + 0.15 + 0.055 * math.sin(v * 7.5 + bid) * math.cos(u * 4.0) + r.uniform(0.0, 0.02)
                else:
                    # Organic drape hanging down over the front (+X) stone rail!
                    du = (u - 0.72) / 0.28  # 0..1
                    drape_len = 0.42 + 0.24 * math.sin(v * 5.2 + bid * 1.7)
                    x_pos = W*0.51 + 0.06 * math.sin(du * math.pi) + 0.03 * math.sin(v * 11.0)
                    z_pos = tz + 0.14 - du * drape_len
                verts[ix][iy] = bm.verts.new((x_pos, y_pos, z_pos))
        for ix in range(nx_c):
            for iy in range(ny_c):
                bm.faces.new((verts[ix][iy], verts[ix + 1][iy], verts[ix + 1][iy + 1], verts[ix][iy + 1]))
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.035)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        apply_box_uv(bm, scale=0.8)
        m_bl = bpy.data.meshes.new(f"H13_Blanket_{bid}_{tier}")
        bm.to_mesh(m_bl); bm.free()
        o_bl = bpy.data.objects.new(f"H13_Blanket_{bid}_{tier}", m_bl)
        o_bl.data.materials.append(mat_hemp if (tier == 1) else mat_hemp_dk)
        o_bl.parent = piv
        col_prop.objects.link(o_bl)

        # Rolled hemp pillow / bedroll at head of bunk
        pil = add_cylinder(f"H13_Pillow_{bid}_{tier}", (0.0, -L*0.34, tz + 0.26),
                           0.14, 0.14, W*0.72, 12, mat_scroll, col_prop,
                           rot=(0.0, math.radians(90), r.uniform(-0.08, 0.08)))
        pil.parent = piv


# Place Double-Tiered Stone Bunk Beds matching concept art left bays!
# Foreground-left bunk (left of Pier A1, Y in [-3.5, 0.0], X = -3.4)
build_stone_bunk_bed(-3.3, -1.6, 0, rot_z=0.0)
# Midground hero bunk (between Pier A1 & A2, Y = 4.5, X = -2.4)
build_stone_bunk_bed(-2.3, 4.6, 1, rot_z=0.0)
# Far bunk (between Pier A2 & A3, Y = 13.4, X = -2.3)
build_stone_bunk_bed(-2.3, 13.4, 2, rot_z=0.0)
# Deep back bunk (between Pier A3 & A4, Y = 21.8, X = -2.3)
build_stone_bunk_bed(-2.3, 21.8, 3, rot_z=0.0)
# Outer left-aisle bunks (behind Row B piers)
build_stone_bunk_bed(-11.4, 4.6, 4, rot_z=0.0)
build_stone_bunk_bed(-11.4, 13.4, 5, rot_z=0.0)


# ==============================================================================
# 6. WEAPON RACKS WITH QIN BRONZE HALBERDS (戟) & ROUND EMBOSSED BRONZE SHIELDS
# ==============================================================================
def build_weapon_rack(cx, cy, rid, rot_z=0.0, with_shield=False):
    piv = bpy.data.objects.new(f"H13_RackPivot_{rid}", None)
    piv.location = (cx, cy, 0.0)
    piv.rotation_euler = (0.0, 0.0, rot_z)
    col_prop.objects.link(piv)

    def r_box(name, loc, dim, mat, rot=(0, 0, 0)):
        o = add_box(name, loc, dim, mat, col_prop, rot=rot, bevel_w=0.008)
        o.parent = piv
        return o

    # Forged bronze-iron stand frame (W=1.55m, H=1.85m)
    for sx in (-0.72, 0.72):
        r_box(f"H13_RackFoot_{rid}_{sx:.1f}", (sx, 0, 0.05), (0.10, 0.65, 0.10), mat_iron)
        r_box(f"H13_RackPost_{rid}_{sx:.1f}", (sx, 0, 0.98), (0.07, 0.07, 1.85), mat_bronze)
    r_box(f"H13_RackBarB_{rid}", (0, 0, 0.22), (1.52, 0.06, 0.06), mat_bronze)
    r_box(f"H13_RackBarT_{rid}", (0, 0, 1.72), (1.56, 0.06, 0.07), mat_bronze)

    # 4 tall Qin bronze halberds (戟: long shaft + spear tip + crescent side blade!)
    for hi, hx in enumerate((-0.48, -0.16, 0.16, 0.48)):
        h_len = 2.65 + (hi % 2) * 0.16
        shaft = add_cylinder(f"H13_HalberdShaft_{rid}_{hi}", (hx, 0.0, h_len*0.5),
                             0.022, 0.020, h_len, 8, mat_iron, col_prop)
        shaft.parent = piv
        # Spearhead tip
        tip = add_cylinder(f"H13_HalberdTip_{rid}_{hi}", (hx, 0.0, h_len + 0.18),
                           0.055, 0.006, 0.38, 4, mat_bronze, col_prop)
        tip.parent = piv
        # Curved Qin crescent side blade (戈/月牙刃)
        if hi in (0, 3):
            sgn = -1.0 if hi == 0 else 1.0
            r_box(f"H13_HalberdBlade_{rid}_{hi}", (hx + sgn*0.14, 0.0, h_len - 0.08),
                  (0.28, 0.025, 0.10), mat_bronze, rot=(0, math.radians(sgn*18), 0))
            r_box(f"H13_HalberdHook_{rid}_{hi}", (hx + sgn*0.24, 0.0, h_len - 0.18),
                  (0.06, 0.022, 0.24), mat_bronze, rot=(0, math.radians(-sgn*22), 0))

    # Optional Large Round Embossed Verdigris Bronze Shield (铜盾)
    if with_shield:
        sx, sy, sz = 0.92, 0.12, 0.96
        # Convex shield disc
        sh = add_cylinder(f"H13_ShieldDisc_{rid}", (sx, sy, sz), 0.54, 0.46, 0.09, 28, mat_bronze, col_prop,
                          rot=(math.radians(82), 0.0, math.radians(-16)))
        sh.parent = piv
        # Raised concentric inner ring
        sh_r = add_cylinder(f"H13_ShieldRing_{rid}", (sx + 0.02, sy - 0.05, sz), 0.34, 0.31, 0.05, 24, mat_bronze, col_prop,
                            rot=(math.radians(82), 0.0, math.radians(-16)))
        sh_r.parent = piv
        # Central raised umbo boss
        sh_b = add_cylinder(f"H13_ShieldBoss_{rid}", (sx + 0.03, sy - 0.08, sz), 0.14, 0.06, 0.08, 16, mat_bronze, col_prop,
                            rot=(math.radians(82), 0.0, math.radians(-16)))
        sh_b.parent = piv


# Place 3 Weapon Racks right beside Piers A1, A2, A3 (exact concept positions!)
build_weapon_rack(0.55, -0.85, 0, rot_z=math.radians(24),  with_shield=False)
build_weapon_rack(0.65,  8.15, 1, rot_z=math.radians(18),  with_shield=True)
build_weapon_rack(0.70, 16.95, 2, rot_z=math.radians(18),  with_shield=True)


# ==============================================================================
# 7. FOREGROUND-LEFT 3 DOMED-LID IRON-BANDED VERDIGRIS MILITARY CHESTS
# ==============================================================================
def build_military_chest(cx, cy, cz, cid, rot_z=0.0, scale=1.0):
    piv = bpy.data.objects.new(f"H13_ChestPivot_{cid}", None)
    piv.location = (cx, cy, cz)
    piv.rotation_euler = (0.0, 0.0, rot_z)
    piv.scale = (scale, scale, scale)
    col_prop.objects.link(piv)

    W, D, H = 1.28, 0.72, 0.62
    body = add_box(f"H13_ChestBody_{cid}", (0, 0, H*0.5), (W, D, H), mat_chest_w, col_prop, bevel_w=0.02)
    body.parent = piv
    # Vaulted cylindrical domed lid
    lid = add_cylinder(f"H13_ChestLid_{cid}", (0, 0, H), D*0.5, D*0.5, W, 16, mat_chest_w, col_prop,
                       rot=(0, math.radians(90), 0))
    lid.scale = (1.0, 1.0, 0.65)
    lid.parent = piv
    # 3 heavy forged iron/bronze straps wrapping body & domed lid
    for si, sx in enumerate((-W*0.44, 0.0, W*0.44)):
        sb = add_box(f"H13_ChestStrapB_{cid}_{si}", (sx, 0, H*0.5), (0.08, D + 0.04, H + 0.02), mat_iron, col_prop)
        sb.parent = piv
        sl = add_cylinder(f"H13_ChestStrapL_{cid}_{si}", (sx, 0, H), D*0.52, D*0.52, 0.085, 16, mat_iron, col_prop,
                          rot=(0, math.radians(90), 0))
        sl.scale = (1.0, 1.0, 0.66)
        sl.parent = piv
    # Front bronze lockplate clasp
    clasp = add_box(f"H13_ChestClasp_{cid}", (0, -D*0.52, H*0.82), (0.18, 0.05, 0.22), mat_bronze, col_prop, bevel_w=0.01)
    clasp.parent = piv


# Two stacked chests on far bottom-left + one angled beside them (prominent in bottom-left frame!)
build_military_chest(-1.55, -2.55, 0.0,  0, rot_z=math.radians(32), scale=1.08)
build_military_chest(-1.62, -2.58, 0.88, 1, rot_z=math.radians(28), scale=0.94)
build_military_chest(-0.35, -3.15, 0.0,  2, rot_z=math.radians(18), scale=0.98)


# ==============================================================================
# 8. TERRACOTTA STORAGE JARS (陶瓮), WORKBENCH & VERDIGRIS ACOUSTIC PIPE
# ==============================================================================
def build_terracotta_jar(cx, cy, jid, scale=1.0, mat=None):
    """Lathed Qin wide-bellied terracotta wine/water jar (陶瓮)."""
    bm = bmesh.new()
    # Profile (r, z)
    prof = [
        (0.16, 0.00), (0.24, 0.12), (0.31, 0.32), (0.32, 0.50),
        (0.25, 0.66), (0.17, 0.76), (0.21, 0.84), (0.19, 0.87), (0.15, 0.84)
    ]
    segs = 28
    rings = []
    for r_p, z_p in prof:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new((math.cos(a) * r_p * scale, math.sin(a) * r_p * scale, z_p * scale)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uv(bm, scale=1.2)
    mesh = bpy.data.meshes.new(f"H13_Jar_{jid}")
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(f"H13_Jar_{jid}", mesh)
    obj.location = (cx, cy, 0.0)
    obj.data.materials.append(mat if mat else mat_pot1)
    col_prop.objects.link(obj)
    return obj


# Foreground-right terracotta jar cluster (tucked into bottom-right corner!)
fg_jars = [
    (5.5, -3.9, 1.12, mat_pot1),
    (6.2, -4.3, 0.98, mat_pot2),
    (5.1, -4.6, 0.90, mat_pot2),
    (6.6, -3.5, 1.06, mat_pot1),
    (5.9, -3.1, 0.84, mat_pot1),
    (7.0, -4.2, 0.94, mat_pot2),
]
for i, (jx, jy, js, jm) in enumerate(fg_jars):
    build_terracotta_jar(jx, jy, i, scale=js, mat=jm)

# Midground terracotta jar cluster beside Pier A2 & shield
mid_jars = [
    (1.45, 7.65, 0.92, mat_pot2),
    (2.05, 7.35, 0.78, mat_pot1),
    (1.85, 8.15, 0.84, mat_pot1),
    (2.45, 7.80, 0.68, mat_pot2),
    (1.20, 8.40, 0.72, mat_pot2),
]
for i, (jx, jy, js, jm) in enumerate(mid_jars):
    build_terracotta_jar(jx, jy, 20 + i, scale=js, mat=jm)

# Foreground-right stone workbench + tools (far bottom-right edge!)
add_box("H13_BenchTop",  (7.1, -1.6, 1.08), (1.7, 3.2, 0.22), mat_bunk, col_prop, bevel_w=0.02)
add_box("H13_BenchLeg1", (7.1, -2.8, 0.50), (1.4, 0.35, 1.0), mat_pier, col_prop, bevel_w=0.02)
add_box("H13_BenchLeg2", (7.1, -0.4, 0.50), (1.4, 0.35, 1.0), mat_pier, col_prop, bevel_w=0.02)
# Tools & bronze cylinders resting on workbench
add_cylinder("H13_BenchTool1", (6.7, -1.9, 1.26), 0.08, 0.08, 0.75, 10, mat_iron, col_prop, rot=(0, math.radians(90), 0.3))
add_cylinder("H13_BenchTool2", (6.9, -1.2, 1.32), 0.14, 0.12, 0.32, 12, mat_bronze, col_prop)

# Thick Vertical Verdigris-Patinated Copper Acoustic Pipe on far-right foreground pier!
pipe_x, pipe_y = 7.75, 0.15
add_cylinder("H13_AcousticPipeMain", (pipe_x, pipe_y, 5.2), 0.36, 0.36, 9.6, 20, mat_pipe, col_prop)
for pz in (1.8, 3.8, 5.8, 7.8):
    add_cylinder(f"H13_AcousticPipeCollar_{pz:.1f}", (pipe_x, pipe_y, pz), 0.44, 0.44, 0.18, 20, mat_bronze, col_prop)
# Second vertical acoustic pipe in background-left behind Pier A1
add_cylinder("H13_AcousticPipeBack", (-6.2, 8.2, 5.2), 0.24, 0.24, 9.6, 16, mat_pipe, col_prop)


# ==============================================================================
# 9. BLAZING TRIPOD FIRE BRAZIERS (HERO WARM-VS-COOL CONTRAST!)
# ==============================================================================
def build_tripod_brazier(cx, cy, bid, fire_energy=3200.0):
    # 3 slender curved-style dark bronze legs
    for k in range(3):
        ang = k * (2.0 * math.pi / 3.0) + 0.4
        lx = cx + math.cos(ang) * 0.26
        ly = cy + math.sin(ang) * 0.26
        add_cylinder(f"H13_BrazLeg_{bid}_{k}", (lx, ly, 0.48), 0.035, 0.042, 0.98, 8, mat_iron, col_prop,
                     rot=(math.sin(ang)*0.14, -math.cos(ang)*0.14, 0.0))
    # Ornate bronze fire bowl
    add_cylinder(f"H13_BrazBowl_{bid}", (cx, cy, 0.98), 0.22, 0.44, 0.30, 18, mat_bronze, col_prop)
    add_cylinder(f"H13_BrazRim_{bid}",  (cx, cy, 1.14), 0.48, 0.46, 0.07, 18, mat_bronze, col_prop)
    # Glowing coal bed + sculpted flame tongues
    add_cylinder(f"H13_BrazCoals_{bid}", (cx, cy, 1.13), 0.34, 0.28, 0.09, 14, mat_fire_em, col_prop)
    for fi, (ox, oy, h, r_b) in enumerate([(0, 0, 0.42, 0.16), (0.09, 0.05, 0.30, 0.10), (-0.08, -0.04, 0.28, 0.10)]):
        add_cylinder(f"H13_Flame_{bid}_{fi}", (cx + ox, cy + oy, 1.16 + h*0.45),
                     r_b, 0.01, h, 8, mat_fire_em, col_prop)

    # Warm orange-gold Point Light (casts crisp reflection on wet floor!)
    ld = bpy.data.lights.new(f"H13_BrazLight_{bid}", type='POINT')
    ld.energy = fire_energy
    ld.color = (1.0, 0.36, 0.05)
    ld.shadow_soft_size = 0.24
    lo = bpy.data.objects.new(f"H13_BrazLight_{bid}", ld)
    lo.location = (cx, cy, 1.48)
    col_lgt.objects.link(lo)


# Hero foreground-left brazier beside Pier A1 (~37% X in frame!)
build_tripod_brazier(1.35, 1.35, 0, fire_energy=2400.0)
# Far-right brazier right beside the misty archway (~83% X in frame!)
build_tripod_brazier(6.15, 24.4, 1, fire_energy=1800.0)
# Subtle warm fill brazier deep in left barracks aisle
build_tripod_brazier(-7.0, 1.2, 2, fire_energy=950.0)


# ==============================================================================
# 10. WORLD VOLUMETRIC MIST, BOUNCE FILL & CAMERA (EXACT 3/4 DIAGONAL FRAMING)
# ==============================================================================
world = bpy.data.worlds.new("H13_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg  = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.008, 0.016, 0.024, 1.0)
wbg.inputs["Strength"].default_value = 0.08
wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.45, 0.68, 0.82, 1.0)
wvol.inputs["Density"].default_value = 0.0022
wvol.inputs["Anisotropy"].default_value = 0.66
wnt.links.new(wvol.outputs["Volume"], wout.inputs["Volume"])

# Subtle cool ambient fill in foreground so foreground chests, halberds & piers stay crisp
lf = bpy.data.lights.new("H13_CoolFill", type='AREA')
lf.shape = 'RECTANGLE'
lf.size = 6.0
lf.size_y = 4.0
lf.energy = 320.0
lf.color = (0.48, 0.72, 0.88)
lfo = bpy.data.objects.new("H13_CoolFill", lf)
lfo.location = (5.0, -5.5, 4.8)
lfo.rotation_euler = (math.radians(55), 0.0, math.radians(28))
col_lgt.objects.link(lfo)

# Soft directional grazing fill on left bunk beds & right shelving so every detail reads crisply
lb = bpy.data.lights.new("H13_BunkFill", type='AREA')
lb.shape = 'RECTANGLE'
lb.size = 8.0
lb.size_y = 3.0
lb.energy = 850.0
lb.color = (0.56, 0.78, 0.92)
lbo = bpy.data.objects.new("H13_BunkFill", lb)
lbo.location = (2.8, 5.5, 4.6)
lbo.rotation_euler = (math.radians(52), 0.0, math.radians(78))
col_lgt.objects.link(lbo)

ls = bpy.data.lights.new("H13_ShelfFill", type='AREA')
ls.shape = 'RECTANGLE'
ls.size = 9.0
ls.size_y = 3.0
ls.energy = 680.0
ls.color = (0.54, 0.78, 0.94)
lso = bpy.data.objects.new("H13_ShelfFill", ls)
lso.location = (4.0, 9.5, 4.6)
lso.rotation_euler = (math.radians(58), 0.0, math.radians(-82))
col_lgt.objects.link(lso)

# Camera: Diagonal 3/4 view matching H13_W5_西翼拱券石室兵营.jpg
cam_data = bpy.data.cameras.new("H13_MainCam")
cam_data.lens = 23.0
cam_data.clip_start = 0.1
cam_data.clip_end = 200.0
cam_obj = bpy.data.objects.new("H13_MainCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

cam_pos = Vector((6.25, -8.20, 2.38))
cam_tgt = Vector((-3.75, 16.50, 3.75))
cam_obj.location = cam_pos
cam_obj.rotation_euler = (cam_tgt - cam_pos).to_track_quat('-Z', 'Y').to_euler()

# ==============================================================================
# 11. CYCLES GPU OPTIX RENDER SETTINGS & SAVE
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
scene.render.image_settings.quality = 94

scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = -0.08

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
scene.render.filepath = OUT_JPG
bpy.ops.render.render(write_still=True)
print("DONE H13_W5:", OUT_JPG)
