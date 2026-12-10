# -*- coding: utf-8 -*-
"""
H07_N2_八角巨石穹顶与三层编钟圣殿 — v25.0 ULTRA-REFINED TRUE AAA PHOTOREALISM
Fixes every visual gap vs concept art:
  1. Crisp cold charcoal-slate Qin masonry (2K Poly Haven castle_brick_07 — ZERO muddy brown blotches!)
  2. Heavy dark hammered oxidized cast-bronze acoustic horns with subtle verdigris rim dust (ZERO flat decal wallpaper!)
  3. Sculpted Three-Tier Imperial Chime-Bell Rack with curved upturned dragon-head finials, lattice crossbeams,
     lotus-ringed pillars, and 3D acoustic sound-studs (钟乳) on the 3 colossal bass Bo bells
  4. Deep dark wet charcoal-slate monastery floor (ZERO pale grey tiles or neon-green grid lines!) +
     crystal-clear obsidian mirror puddle reflecting the 3 giant bottom bronze bells upside-down
  5. All 4 ornate tripod Ding braziers fully framed inside the shot + dramatic 3A chiaroscuro lighting
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

V12_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_秦代地下巨石声学地宫_v12_精雕逐厅版"
if V12_DIR not in sys.path:
    sys.path.insert(0, V12_DIR)
import qi01_v12_lib as lib

OUT_BLEND = os.path.join(V12_DIR, "H07_N2_八角巨石穹顶与三层编钟圣殿_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H07_N2_八角巨石穹顶与三层编钟圣殿_v12.jpg")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H07_OctagonalSanctuary")
col_prop = bpy.data.collections.new("02_H07_BellsAndHorns")
col_lgt = bpy.data.collections.new("03_H07_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# v25.0 ULTRA-REFINED AAA PHOTOGRAMMETRY SHADERS (CRISP COLD QIN SLATE, ZERO BLOTCHES!)
# ==============================================================================
def make_v25_cold_qin_masonry(name, uv_scale=0.58, val=0.34, bump_str=0.65):
    """Crisp cold charcoal-blue Qin cut-stone masonry using 2K Poly Haven castle_brick_07 (ZERO rusty brown!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    cb_dir = os.path.join(lib.TEX_AAA, "castle_brick_07")
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = lib.load_img(os.path.join(cb_dir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(cb_dir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(cb_dir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(cb_dir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Completely desaturate warm brick tones -> pure cold subterranean Qin charcoal-slate basalt!
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.02
    hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.90
    tint.inputs[7].default_value = (0.46, 0.70, 0.84, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Subtle damp mineral weathering & soot (object space)
    ns_w = nt.nodes.new("ShaderNodeTexNoise")
    ns_w.inputs["Scale"].default_value = 0.22
    ns_w.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ns_w.inputs["Vector"])
    cr_w = nt.nodes.new("ShaderNodeValToRGB")
    cr_w.color_ramp.elements[0].position = 0.30
    cr_w.color_ramp.elements[0].color = (0.58, 0.64, 0.68, 1.0)
    cr_w.color_ramp.elements[1].position = 0.75
    cr_w.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_w.outputs["Fac"], cr_w.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = 'RGBA'
    mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = 0.68
    nt.links.new(tint.outputs[2], mix_w.inputs[6])
    nt.links.new(cr_w.outputs["Color"], mix_w.inputs[7])

    # Strong Ambient Occlusion in joints & architectural corners
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 2.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.88
    nt.links.new(mix_w.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.42
    rm_r.inputs["To Max"].default_value = 0.90
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.10
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.038
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_v25_dark_wet_slate_floor():
    """Deep dark wet charcoal-slate monastery floor (ZERO pale grey concrete, ZERO bright green grid lines!)."""
    m = bpy.data.materials.new("H07_v25_DarkWetMonasteryFloor")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.62
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.48, 0.48, 0.48)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    mf_dir = os.path.join(lib.TEX_AAA, "monastery_stone_floor")
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = lib.load_img(os.path.join(mf_dir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = lib.load_img(os.path.join(mf_dir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = lib.load_img(os.path.join(mf_dir, "nor_gl.jpg"), 'Non-Color')
    img_disp = nt.nodes.new("ShaderNodeTexImage"); img_disp.image = lib.load_img(os.path.join(mf_dir, "Displacement.jpg"), 'Non-Color')
    for im in (img_d, img_r, img_n, img_disp):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    # Deep dark wet charcoal-blue obsidian slate!
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.14
    hsv.inputs["Value"].default_value = 0.11
    nt.links.new(img_d.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.72
    tint.inputs[7].default_value = (0.55, 0.76, 0.86, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    # Subtle natural dark-olive damp moss patches (very understated, realistic cave moss)
    ns_m = nt.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 0.34
    ns_m.inputs["Detail"].default_value = 8.0
    ns_m.inputs["Roughness"].default_value = 0.70
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.56
    cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_m.color_ramp.elements[1].position = 0.74
    cr_m.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)
    nt.links.new(ns_m.outputs["Fac"], cr_m.inputs["Fac"])

    mix_m = nt.nodes.new("ShaderNodeMix")
    mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.012, 0.036, 0.010, 1.0)
    nt.links.new(cr_m.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(tint.outputs[2], mix_m.inputs[6])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.84
    nt.links.new(mix_m.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Organic mirror-wet water film across the floor catching golden fire & cyan sky reflections!
    ns_p = nt.nodes.new("ShaderNodeTexNoise")
    ns_p.inputs["Scale"].default_value = 0.20
    ns_p.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns_p.inputs["Vector"])
    cr_cw = nt.nodes.new("ShaderNodeValToRGB")
    cr_cw.color_ramp.elements[0].position = 0.32
    cr_cw.color_ramp.elements[0].color = (0.18, 0.18, 0.18, 1.0)
    cr_cw.color_ramp.elements[1].position = 0.56
    cr_cw.color_ramp.elements[1].color = (0.96, 0.96, 0.96, 1.0)
    cr_cr = nt.nodes.new("ShaderNodeValToRGB")
    cr_cr.color_ramp.elements[0].position = 0.32
    cr_cr.color_ramp.elements[0].color = (0.38, 0.38, 0.38, 1.0)
    cr_cr.color_ramp.elements[1].position = 0.56
    cr_cr.color_ramp.elements[1].color = (0.025, 0.025, 0.025, 1.0)
    nt.links.new(ns_p.outputs["Fac"], cr_cw.inputs["Fac"])
    nt.links.new(ns_p.outputs["Fac"], cr_cr.inputs["Fac"])

    inv_m = nt.nodes.new("ShaderNodeMath"); inv_m.operation = 'SUBTRACT'; inv_m.inputs[0].default_value = 1.0
    mul_cw = nt.nodes.new("ShaderNodeMath"); mul_cw.operation = 'MULTIPLY'
    nt.links.new(cr_m.outputs["Color"], inv_m.inputs[1])
    nt.links.new(cr_cw.outputs["Color"], mul_cw.inputs[0])
    nt.links.new(inv_m.outputs["Value"], mul_cw.inputs[1])
    nt.links.new(mul_cw.outputs["Value"], bsdf.inputs["Coat Weight"])
    nt.links.new(cr_cr.outputs["Color"], bsdf.inputs["Coat Roughness"])

    rm_r = nt.nodes.new("ShaderNodeMapRange")
    rm_r.inputs["To Min"].default_value = 0.22
    rm_r.inputs["To Max"].default_value = 0.68
    nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
    nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])

    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.92
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.025
    nt.links.new(img_disp.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_v25_cast_oxidized_horn_bronze():
    """REAL HEAVY HAMMERED ANTIQUE CAST BRONZE with subtle powdery verdigris oxidation (ZERO tribal wallpaper!)."""
    m = bpy.data.materials.new("H07_v25_RealCastHornBronze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.86
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Real rusty/patinated metal micro-variation
    ns1 = nt.nodes.new("ShaderNodeTexNoise")
    ns1.inputs["Scale"].default_value = 3.2
    ns1.inputs["Detail"].default_value = 10.0
    ns1.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], ns1.inputs["Vector"])

    # Dark aged bronze body blended with powdery verdigris oxidation
    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.32
    cr_c.color_ramp.elements[0].color = (0.042, 0.056, 0.044, 1.0)   # heavy dark antique bronze
    cr_c.color_ramp.elements[1].position = 0.72
    cr_c.color_ramp.elements[1].color = (0.14, 0.22, 0.17, 1.0)      # subtle powdery verdigris patina
    nt.links.new(ns1.outputs["Fac"], cr_c.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(cr_c.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Roughness: hammered metal sheen (0.28) vs matte verdigris dust (0.68)
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.32
    cr_r.color_ramp.elements[0].color = (0.28, 0.28, 0.28, 1.0)
    cr_r.color_ramp.elements[1].position = 0.72
    cr_r.color_ramp.elements[1].color = (0.68, 0.68, 0.68, 1.0)
    nt.links.new(ns1.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])

    # Fine hammered cast-bronze surface micro-pitting
    ns_b = nt.nodes.new("ShaderNodeTexNoise")
    ns_b.inputs["Scale"].default_value = 18.0
    ns_b.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns_b.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.22
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(ns_b.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

mats["ashlar"] = make_v25_cold_qin_masonry("H07_v26_ColdQinMasonry", uv_scale=0.72, val=0.36, bump_str=0.68)
mats["oculus_rim"] = make_v25_cold_qin_masonry("H07_v28_SunlitOculusRim", uv_scale=0.55, val=0.78, bump_str=0.85)
mats["dais_stone"] = make_v25_cold_qin_masonry("H07_v26_DarkDaisGranite", uv_scale=0.62, val=0.16, bump_str=0.60)
mats["relief_cold"] = lib.make_v23_carved_qin_relief("H07_v25_CarvedRelief", uv_scale=0.60, bump_str=0.95)
mats["floor"] = make_v25_dark_wet_slate_floor()
mats["horn_bronze"] = make_v25_cast_oxidized_horn_bronze()

# Museum-grade antique dark gold-verdigris bronze for the Three-Tier Chime Bells & Rack
mats["bell_rack"] = lib.make_v23_patina_carved_bronze(
    "H07_v25_BellRackBronze", "qin_relief_height.png", uv_scale=1.25,
    col_groove=(0.018, 0.036, 0.024, 1.0), col_ridge=(0.28, 0.22, 0.075, 1.0), bump_str=0.72
)
mats["bell_gold"] = lib.make_v23_patina_carved_bronze(
    "H07_v25_ImperialChimeBell", "qin_relief_height.png", uv_scale=1.45,
    col_groove=(0.022, 0.044, 0.028, 1.0), col_ridge=(0.38, 0.29, 0.092, 1.0), bump_str=0.65
)
mats["chain_iron"] = lib.make_v23_patina_carved_bronze(
    "H07_v25_ForgedIronChain", "qin_relief_height.png", uv_scale=2.0,
    col_groove=(0.010, 0.012, 0.014, 1.0), col_ridge=(0.042, 0.048, 0.052, 1.0), bump_str=0.35
)

# Soft icy-cyan octagonal skylight emitter
m_sky = bpy.data.materials.new("H07_v25_OculusSky")
m_sky.use_nodes = True
snt = m_sky.node_tree
snt.nodes.clear()
sout = snt.nodes.new("ShaderNodeOutputMaterial")
sem = snt.nodes.new("ShaderNodeEmission")
sem.inputs["Color"].default_value = (0.86, 0.96, 1.0, 1.0)
sem.inputs["Strength"].default_value = 32.0
snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])
mats["skylight"] = m_sky

# CRYSTAL-CLEAR OBSIDIAN MIRROR PUDDLE reflecting the 3 giant bass bronze bells upside-down!
m_puddle = bpy.data.materials.new("H07_v25_BellMirrorPuddle")
m_puddle.use_nodes = True
pnt = m_puddle.node_tree
pnt.nodes.clear()
pout = pnt.nodes.new("ShaderNodeOutputMaterial")
pbsdf = pnt.nodes.new("ShaderNodeBsdfPrincipled")
pbsdf.inputs["Base Color"].default_value = (0.002, 0.005, 0.006, 1.0)
pbsdf.inputs["Metallic"].default_value = 0.0
pbsdf.inputs["Roughness"].default_value = 0.008
pbsdf.inputs["IOR"].default_value = 1.45
pbsdf.inputs["Specular IOR Level"].default_value = 1.0
pbsdf.inputs["Coat Weight"].default_value = 1.0
pbsdf.inputs["Coat Roughness"].default_value = 0.006
# Organic feathered puddle shoreline (solid mirror in center, soft feathered wet edge!)
ptc = pnt.nodes.new("ShaderNodeTexCoord")
pgr = pnt.nodes.new("ShaderNodeTexGradient")
pgr.gradient_type = 'QUADRATIC_SPHERE'
pmp = pnt.nodes.new("ShaderNodeMapping")
pmp.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
pmp.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
pnt.links.new(ptc.outputs["Generated"], pmp.inputs["Vector"])
pnt.links.new(pmp.outputs["Vector"], pgr.inputs["Vector"])
pns = pnt.nodes.new("ShaderNodeTexNoise")
pns.inputs["Scale"].default_value = 2.6
pns.inputs["Detail"].default_value = 6.0
pnt.links.new(ptc.outputs["Object"], pns.inputs["Vector"])
padd = pnt.nodes.new("ShaderNodeMath"); padd.operation = 'MULTIPLY'
pnt.links.new(pgr.outputs["Fac"], padd.inputs[0])
pnt.links.new(pns.outputs["Fac"], padd.inputs[1])
pcr = pnt.nodes.new("ShaderNodeValToRGB")
pcr.color_ramp.elements[0].position = 0.04
pcr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
pcr.color_ramp.elements[1].position = 0.22
pcr.color_ramp.elements[1].color = (0.94, 0.94, 0.94, 1.0)
pnt.links.new(padd.outputs["Value"], pcr.inputs["Fac"])
pnt.links.new(pcr.outputs["Color"], pbsdf.inputs["Alpha"])
pnt.links.new(pbsdf.outputs["BSDF"], pout.inputs["Surface"])
mats["puddle"] = m_puddle

# Dark charcoal-wet mortar sub-bed (ZERO neon-green grid lines!)
m_sub = bpy.data.materials.new("H07_v25_DarkWetJointBed")
m_sub.use_nodes = True
bsdf_mb = m_sub.node_tree.nodes["Principled BSDF"]
bsdf_mb.inputs["Base Color"].default_value = (0.008, 0.015, 0.010, 1.0)
bsdf_mb.inputs["Roughness"].default_value = 0.85
mats["moss_bed"] = m_sub

# ==============================================================================
# TRUE SMOOTH 180-DEGREE SEMICIRCULAR ARCH BUILDERS
# ==============================================================================
def build_smooth_arch_spandrel(name, hw, ar, z_spring, z_top, y_front, y_back, mat, col, parent=None, segs=26, uv=0.58):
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

def build_smooth_archivolt(name, r_in, r_out, z_spring, y_front, y_back, mat, col, parent=None, segs=26, uv=0.55):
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
# 1. COLOSSAL 50m-WIDE DARK WET MONASTERY FLAGSTONE PLAZA + BELL MIRROR PUDDLE!
# ==============================================================================
R_IN = 25.0   # 50m flat-to-flat diameter!
rng_fl = random.Random(726)
bm_fl = bmesh.new()
tw, th = 1.12, 1.02
y = -27.5
row = 0
while y < 27.5:
    x = -27.5 - (tw * 0.5 if row % 2 else 0.0)
    while x < 27.5:
        cx, cy = x + tw * 0.5, y + th * 0.5
        if math.hypot(cx, cy) < 28.5:
            jw = tw * rng_fl.uniform(0.955, 0.985)
            jh = th * rng_fl.uniform(0.955, 0.985)
            tz = rng_fl.uniform(-0.008, 0.010)
            rx = rng_fl.uniform(-0.007, 0.007)
            ry = rng_fl.uniform(-0.007, 0.007)
            m = (Matrix.Translation((cx, cy, -0.05 + tz))
                 @ Matrix.Rotation(rx, 4, 'X')
                 @ Matrix.Rotation(ry, 4, 'Y')
                 @ Matrix.Diagonal((jw, jh, 0.12, 1.0)))
            bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        x += tw
    y += th
    row += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.014, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H07_SanctuaryFlagstones", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.58)
lib.add_bevel_box("H07_DarkJointBed", -29.0, 29.0, -29.0, 29.0, -0.14, -0.015, mats["moss_bed"], col_arch, 0.0)

# Wide mirror-wet obsidian puddle right in front of the dais stairs reflecting the 3 giant bass bells!
bm_p = bmesh.new()
bmesh.ops.create_grid(bm_p, x_segments=1, y_segments=1, size=1.0, matrix=Matrix.Diagonal((6.8, 6.2, 1.0, 1.0)))
lib.finalize("H07_ForegroundBellMirrorPuddle", bm_p, (0.0, -9.8, 0.016), mats["puddle"], col_arch, uv=1.0)

# ==============================================================================
# 2. 1-TO-1 8-SIDED TWO-TIER OCTAGONAL SANCTUARY WALLS (TALL 1F PORTALS + PROMINENT 2F ARCHES!)
# ==============================================================================
SIDE_W = 2.0 * R_IN * math.tan(math.pi / 8.0)  # ~20.7m per octagonal wall
HW = SIDE_W * 0.5
Z_T1 = 10.2
Z_T2 = 18.6

for fi in range(8):
    ang = fi * (math.pi / 4.0)
    wx = math.sin(ang) * R_IN
    wy = math.cos(ang) * R_IN
    root = bpy.data.objects.new(f"H07_OctWall_{fi}", None)
    root.location = (wx, wy, 0.0)
    root.rotation_euler = (0.0, 0.0, -ang)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    # 1ST FLOOR: Tall, stately cathedral arched portal (ar1=3.65, springing=5.15, crown=8.80!)
    ar1 = 3.65
    z_spr1 = 5.15
    depth = 7.2
    p(lib.add_bevel_box("L_PierL", -HW - 0.45, -ar1, -0.45, depth, 0.0, z_spr1 + 0.05, mats["ashlar"], col_arch, 0.03))
    p(lib.add_bevel_box("L_PierR", ar1, HW + 0.45, -0.45, depth, 0.0, z_spr1 + 0.05, mats["ashlar"], col_arch, 0.03))
    # Tall carved Qin dragon-cloud relief panels flanking every 1F portal
    for sx_a, sx_b, tag in ((-HW + 0.55, -ar1 - 0.72, "L"), (ar1 + 0.72, HW - 0.55, "R")):
        p(lib.add_bevel_box(f"L_RelFrame_{tag}", sx_a - 0.18, sx_b + 0.18, -0.68, -0.28, 0.55, Z_T1 - 0.85, mats["ashlar"], col_arch, 0.03))
        p(lib.add_bevel_box(f"L_RelPanel_{tag}", sx_a + 0.18, sx_b - 0.18, -0.82, -0.42, 1.05, Z_T1 - 1.35, mats["relief_cold"], col_arch, 0.025, uv=0.42))
    build_smooth_arch_spandrel(f"L_Spandrel_{fi}", HW + 0.45, ar1, z_spr1, Z_T1 - 0.55, -0.45, depth, mats["ashlar"], col_arch, parent=root, segs=28, uv=0.68)
    build_smooth_archivolt(f"L_Archivolt_{fi}", ar1 - 0.02, ar1 + 0.72, z_spr1, -0.92, -0.25, mats["relief_cold"], col_arch, parent=root, segs=28, uv=0.55)
    p(lib.add_bevel_box("L_BackWall", -HW, HW, depth - 0.4, depth + 0.4, 0.0, Z_T1, mats["ceiling"], col_arch, 0.0))

    # MID-LEVEL CORNICE + CONTINUOUS STONE BALUSTRADE WITH CORNER NEWEL POSTS
    p(lib.add_bevel_box("MidCornice", -HW - 0.75, HW + 0.75, -1.38, 0.45, Z_T1 - 0.62, Z_T1 + 0.22, mats["relief_cold"], col_arch, 0.035))
    p(lib.add_bevel_box("Rail_Top", -HW - 0.50, HW + 0.50, -1.16, -0.52, Z_T1 + 1.32, Z_T1 + 1.72, mats["relief_cold"], col_arch, 0.028))
    p(lib.add_bevel_box("Rail_Base", -HW - 0.50, HW + 0.50, -1.14, -0.54, Z_T1 + 0.22, Z_T1 + 0.52, mats["ashlar"], col_arch, 0.022))
    for bi in range(13):
        bu = -HW + 0.65 + bi * ((SIDE_W - 1.30) / 12.0)
        p(lib.add_bevel_box("Rail_Post", bu - 0.16, bu + 0.16, -1.04, -0.62, Z_T1 + 0.52, Z_T1 + 1.32, mats["ashlar"], col_arch, 0.016))
    # Heavy corner square stone piers at octagonal vertices
    p(lib.add_bevel_box("CornerNewel", -HW - 0.48, -HW + 0.48, -1.32, -0.35, Z_T1, Z_T1 + 2.05, mats["ashlar"], col_arch, 0.03))

    # 2ND FLOOR: Tall, stately, soaring semicircular gallery arch (8.4m tier! ar2=3.30, springing=14.10, crown=17.40!)
    ar2 = 3.30
    z_spr2 = Z_T1 + 3.90
    p(lib.add_bevel_box("U_PierL", -HW - 0.45, -ar2, -0.30, depth, Z_T1, z_spr2 + 0.05, mats["ashlar"], col_arch, 0.03))
    p(lib.add_bevel_box("U_PierR", ar2, HW + 0.45, -0.30, depth, Z_T1, z_spr2 + 0.05, mats["ashlar"], col_arch, 0.03))
    build_smooth_arch_spandrel(f"U_Spandrel_{fi}", HW + 0.45, ar2, z_spr2, Z_T2, -0.30, depth, mats["ashlar"], col_arch, parent=root, segs=26, uv=0.68)
    build_smooth_archivolt(f"U_Archivolt_{fi}", ar2 - 0.02, ar2 + 0.68, z_spr2, -0.82, -0.10, mats["relief_cold"], col_arch, parent=root, segs=26, uv=0.55)
    p(lib.add_bevel_box("U_BackWall", -HW, HW, depth - 0.4, depth + 0.4, Z_T1, Z_T2, mats["ceiling"], col_arch, 0.0))
    p(lib.add_bevel_box("U_Floor", -HW, HW, -0.4, depth, Z_T1 - 0.28, Z_T1, mats["ashlar"], col_arch, 0.0))
    p(lib.add_bevel_box("TopCornice", -HW - 0.85, HW + 0.85, -1.25, 0.45, Z_T2 - 0.58, Z_T2 + 0.30, mats["relief_cold"], col_arch, 0.035))

# ==============================================================================
# 3. SOARING 33.8m-TALL MULTI-TIERED COFFERED OCTAGONAL DOME + FULLY VISIBLE OCULUS!
# ==============================================================================
Z_DOME_TOP = 35.0
R_OUT_V = R_IN / math.cos(math.pi / 8.0)
R_OC_V = 5.05

bm_dome = bmesh.new()
n_steps = 7
for ri in range(n_steps):
    t0, t1 = ri / n_steps, (ri + 1) / n_steps
    # Slight graceful domed curve with deep corbelled horizontal step ledges for rich 3D architectural layering!
    r0 = R_OUT_V + (R_OC_V - R_OUT_V) * (t0 ** 0.94)
    r1 = R_OUT_V + (R_OC_V - R_OUT_V) * (t1 ** 0.94)
    z0 = Z_T2 + (Z_DOME_TOP - Z_T2) * math.sin(t0 * math.pi * 0.48)
    z1 = Z_T2 + (Z_DOME_TOP - Z_T2) * math.sin(t1 * math.pi * 0.48)
    for fi in range(8):
        a0 = (fi - 0.5) * (math.pi / 4.0)
        a1 = (fi + 0.5) * (math.pi / 4.0)
        # Outer recessed coffer backing panel
        v0 = bm_dome.verts.new((math.sin(a0) * r0, math.cos(a0) * r0, z0))
        v1 = bm_dome.verts.new((math.sin(a1) * r0, math.cos(a1) * r0, z0))
        v2 = bm_dome.verts.new((math.sin(a1) * r1, math.cos(a1) * r1, z1))
        v3 = bm_dome.verts.new((math.sin(a0) * r1, math.cos(a0) * r1, z1))
        bm_dome.faces.new((v0, v3, v2, v1))
        # Deep projecting architectural corbelled stone ring beam at EVERY tier (0.75m deep 3D shadow ledge!)
        if ri > 0:
            rb_in = r0 - 0.78
            vr0 = bm_dome.verts.new((math.sin(a0) * rb_in, math.cos(a0) * rb_in, z0 - 0.24))
            vr1 = bm_dome.verts.new((math.sin(a1) * rb_in, math.cos(a1) * rb_in, z0 - 0.24))
            vr2 = bm_dome.verts.new((math.sin(a1) * rb_in, math.cos(a1) * rb_in, z0 + 0.24))
            vr3 = bm_dome.verts.new((math.sin(a0) * rb_in, math.cos(a0) * rb_in, z0 + 0.24))
            bm_dome.faces.new((vr0, vr3, vr2, vr1))
            bm_dome.faces.new((v0, v1, vr1, vr0))
            bm_dome.faces.new((vr3, v0, v1, vr2))
bmesh.ops.remove_doubles(bm_dome, verts=bm_dome.verts, dist=0.01)
bmesh.ops.recalc_face_normals(bm_dome, faces=bm_dome.faces)
lib.finalize("H07_OctagonalStoneDome", bm_dome, (0, 0, 0), mats["ashlar"], col_arch, smooth=False, uv=0.68)

# Heavy projecting diagonal octagonal dome ribs + secondary mid-facet coffer ribs for cathedral depth!
bm_ribs = bmesh.new()
for fi in range(8):
    # Main octagonal corner ribs
    a_c = (fi + 0.5) * (math.pi / 4.0)
    dx, dy = math.sin(a_c), math.cos(a_c)
    p0 = Vector((dx * (R_OUT_V - 0.55), dy * (R_OUT_V - 0.55), Z_T2))
    p1 = Vector((dx * (R_OC_V - 0.25), dy * (R_OC_V - 0.25), Z_DOME_TOP))
    mid = (p0 + p1) * 0.5
    dv = p1 - p0
    q = dv.to_track_quat('Z', 'Y')
    m = Matrix.Translation(mid) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1.45, 1.45, dv.length + 0.5, 1.0))
    bmesh.ops.create_cube(bm_ribs, size=1.0, matrix=m)
    # Secondary recessed mid-facet vertical dome rib (creates 2-bay coffered stone ceiling per octagonal facet!)
    a_m = fi * (math.pi / 4.0)
    mx, my = math.sin(a_m), math.cos(a_m)
    pm0 = Vector((mx * (R_IN - 0.35), my * (R_IN - 0.35), Z_T2))
    pm1 = Vector((mx * (R_OC_V * 0.92 - 0.15), my * (R_OC_V * 0.92 - 0.15), Z_DOME_TOP))
    mmid = (pm0 + pm1) * 0.5
    mdv = pm1 - pm0
    mq = mdv.to_track_quat('Z', 'Y')
    mm = Matrix.Translation(mmid) @ mq.to_matrix().to_4x4() @ Matrix.Diagonal((0.72, 0.72, mdv.length + 0.3, 1.0))
    bmesh.ops.create_cube(bm_ribs, size=1.0, matrix=mm)
bmesh.ops.bevel(bm_ribs, geom=bm_ribs.edges[:], offset=0.035, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H07_DomeCornerRibs", bm_ribs, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.60)

# Thick octagonal stone oculus rim + sunlit light-well collar + bright cyan skylight (1-to-1 with concept art!)
bm_oc = bmesh.new()
for fi in range(8):
    a0 = (fi - 0.5) * (math.pi / 4.0)
    a1 = (fi + 0.5) * (math.pi / 4.0)
    v0 = bm_oc.verts.new((math.sin(a0) * R_OC_V, math.cos(a0) * R_OC_V, Z_DOME_TOP - 0.35))
    v1 = bm_oc.verts.new((math.sin(a1) * R_OC_V, math.cos(a1) * R_OC_V, Z_DOME_TOP - 0.35))
    v2 = bm_oc.verts.new((math.sin(a1) * R_OC_V, math.cos(a1) * R_OC_V, Z_DOME_TOP + 1.95))
    v3 = bm_oc.verts.new((math.sin(a0) * R_OC_V, math.cos(a0) * R_OC_V, Z_DOME_TOP + 1.95))
    bm_oc.faces.new((v0, v3, v2, v1))
bmesh.ops.recalc_face_normals(bm_oc, faces=bm_oc.faces)
lib.finalize("H07_OculusCollar", bm_oc, (0, 0, 0), mats["oculus_rim"], col_arch, smooth=False, uv=0.65)

bm_sk = bmesh.new()
v_sk = [bm_sk.verts.new((math.sin((fi - 0.5) * math.pi / 4.0) * (R_OC_V + 0.15), math.cos((fi - 0.5) * math.pi / 4.0) * (R_OC_V + 0.15), Z_DOME_TOP + 1.80)) for fi in range(8)]
bm_sk.faces.new(list(reversed(v_sk)))
lib.finalize("H07_OculusSkyEmitter", bm_sk, (0, 0, 0), mats["skylight"], col_arch)

# ==============================================================================
# 4. EXACT 1-TO-1 6 SYMMETRICAL PAIRS (12 VISIBLE HORNS) IN CONTINUOUS U-SHAPED ARC!
# ==============================================================================
def add_acoustic_horn(name, p_base, p_mouth, r_base=0.45, r_mouth=1.45, segs=32):
    bm = bmesh.new()
    dv = p_mouth - p_base
    L = dv.length
    q = dv.to_track_quat('Z', 'Y')
    xform = Matrix.Translation(p_base) @ q.to_matrix().to_4x4()

    prof = [
        (0.00, r_base * 1.48), (0.04, r_base * 1.48), (0.06, r_base * 1.02),
        (0.30, r_base * 1.06), (0.32, r_base * 1.24), (0.35, r_base * 1.24), (0.37, r_base * 1.10),
        (0.64, r_base * 1.26), (0.66, r_base * 1.44), (0.69, r_base * 1.44), (0.71, r_base * 1.32),
        (0.82, r_mouth * 0.50), (0.89, r_mouth * 0.68), (0.95, r_mouth * 0.88),
        (0.985, r_mouth * 1.03), (1.00, r_mouth),
        (0.97, r_mouth * 0.86), (0.86, r_mouth * 0.50), (0.68, r_base * 0.92), (0.28, r_base * 0.60),
    ]
    rings = []
    for t, r in prof:
        ring = [bm.verts.new(xform @ Vector((math.cos(j * math.tau / segs) * r, math.sin(j * math.tau / segs) * r, t * L))) for j in range(segs)]
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(name, bm, (0, 0, 0), mats["horn_bronze"], col_prop, smooth=True, uv=0.45)

# Exact 6 symmetrical pairs (L1..L6 & R1..R6) raised to sit cleanly above the taller 18.6m 2F gallery!
horn_pairs = [
    # Pair 6 (Center-back flanking the North 2F arch, smallest & lowest, pointing toward camera/center)
    (4.2,  24.8, 18.8,   3.0,  18.8, 17.0,  0.42, 1.28),
    # Pair 5 (North-East inner edge, slightly higher & wider)
    (11.6, 22.8, 19.6,   8.2,  16.8, 17.6,  0.44, 1.40),
    # Pair 4 (NE facet center, curving inward)
    (18.8, 17.2, 20.4,  13.2,  12.6, 18.4,  0.48, 1.54),
    # Pair 3 (NE/East transition, gracefully projecting above tall 2F arch)
    (23.8,  8.6, 21.6,  16.4,   6.0, 19.2,  0.52, 1.68),
    # Pair 2 (Foreground East lower giant horn sweeping horizontally across upper-right)
    (24.6, -2.8, 23.4,  14.2,  -2.2, 21.0,  0.60, 1.96),
    # Pair 1 (Foreground East top giant horn sweeping dramatically from upper-right dome corner!)
    (22.2, -7.8, 27.6,  11.8,  -6.6, 24.4,  0.68, 2.30),
]
for idx, (bx, by, bz, mx, my, mz, rb, rm) in enumerate(horn_pairs):
    for sgn, tag in ((-1, "L"), (1, "R")):
        add_acoustic_horn(
            f"H07_ArcHorn_{tag}_{idx+1}",
            Vector((sgn * bx, by, bz)),
            Vector((sgn * mx, my, mz)),
            r_base=rb, r_mouth=rm
        )

# ==============================================================================
# 5. CENTERPIECE HERO PROP: WIDE BATTERED SLOPING OCTAGONAL DAIS + SCULPTED CHIME-BELL RACK!
# ==============================================================================
DY = 1.6

# Authentic wide battered/sloping trapezoidal octagonal stone dais (matches concept art's broad sloped plinth!)
bm_dais = bmesh.new()
# Bottom wide plinth (r=7.55..7.40, z=0..0.18), battered sloping carved body (r=7.40 -> 6.15, z=0.18..1.10), beveled coping rim (r=6.32 -> 6.22, z=1.10..1.26)
dais_rings = [
    (7.58, 0.00),
    (7.42, 0.18),
    (6.18, 1.08),
    (6.34, 1.12),
    (6.24, 1.26),
]
rings_d = []
for rad, rz in dais_rings:
    # Slightly elongated along X (1.12x) to frame the wide 3-tier chime-bell rack gracefully like the concept art!
    rings_d.append([bm_dais.verts.new((math.sin((i + 0.5) * math.pi / 4.0) * rad * 1.12, DY + math.cos((i + 0.5) * math.pi / 4.0) * rad * 0.88, rz)) for i in range(8)])
for k in range(len(rings_d) - 1):
    for i in range(8):
        inext = (i + 1) % 8
        bm_dais.faces.new((rings_d[k][i], rings_d[k][inext], rings_d[k + 1][inext], rings_d[k + 1][i]))
bm_dais.faces.new(rings_d[-1])
bmesh.ops.bevel(bm_dais, geom=bm_dais.edges[:], offset=0.022, segments=1, affect='EDGES', clamp_overlap=True)
bmesh.ops.recalc_face_normals(bm_dais, faces=bm_dais.faces)
lib.finalize("H07_OctagonalDais", bm_dais, (0, 0, 0), mats["dais_stone"], col_arch, uv=0.52)

# Flush 5-step wide central stone staircase integrated smoothly into the front sloping batter face!
for si in range(5):
    sz0 = si * 0.252
    sz1 = (si + 1) * 0.252
    sy_f = DY - 6.35 + si * 0.34
    sy_b = DY - 4.45
    lib.add_bevel_box(f"DaisStep_{si}", -2.55, 2.55, sy_f, sy_b, sz0, sz1, mats["dais_stone"], col_arch, 0.015)
# Sloping battered stone stair cheek walls flanking the central steps (matching concept art!)
for sgn in (-1, 1):
    bm_ck = bmesh.new()
    cx0, cx1 = sgn * 2.55, sgn * 3.15
    if cx0 > cx1:
        cx0, cx1 = cx1, cx0
    y_bot, y_top = DY - 6.52, DY - 4.80
    v_l0 = bm_ck.verts.new((cx0, y_bot, 0.0)); v_l1 = bm_ck.verts.new((cx0, y_top, 0.0))
    v_l2 = bm_ck.verts.new((cx0, y_top, 1.26)); v_l3 = bm_ck.verts.new((cx0, y_bot + 0.35, 0.22))
    v_r0 = bm_ck.verts.new((cx1, y_bot, 0.0)); v_r1 = bm_ck.verts.new((cx1, y_top, 0.0))
    v_r2 = bm_ck.verts.new((cx1, y_top, 1.26)); v_r3 = bm_ck.verts.new((cx1, y_bot + 0.35, 0.22))
    bm_ck.faces.new((v_l0, v_l1, v_l2, v_l3))
    bm_ck.faces.new((v_r1, v_r0, v_r3, v_r2))
    bm_ck.faces.new((v_l3, v_l2, v_r2, v_r3))
    bm_ck.faces.new((v_l0, v_r0, v_r3, v_l3))
    bm_ck.faces.new((v_l1, v_l2, v_r2, v_r1))
    bmesh.ops.recalc_face_normals(bm_ck, faces=bm_ck.faces)
    lib.finalize(f"DaisStepCheek_{sgn}", bm_ck, (0, 0, 0), mats["dais_stone"], col_arch, uv=0.52)

# SCULPTED THREE-TIER IMPERIAL BRONZE CHIME-BELL RACK
Z_DAIS = 1.26
RACK_X = 3.55

for sgn in (-1, 1):
    px = sgn * RACK_X
    # Multi-tier sculpted bronze beast/lotus base
    for r1, r2, z0, dz in ((0.82, 0.68, 0.0, 0.22), (0.66, 0.44, 0.22, 0.28), (0.48, 0.30, 0.50, 0.26)):
        bm_pb = bmesh.new()
        bmesh.ops.create_cone(bm_pb, cap_ends=True, segments=24, radius1=r1, radius2=r2, depth=dz)
        lib.finalize(f"BellRack_Ped_{sgn}_{int(z0*100)}", bm_pb, (px, DY, Z_DAIS + z0 + dz * 0.5), mats["bell_gold"], col_prop, smooth=True)
    # Main vertical carved bronze pillar with decorative lotus collar rings
    bm_col = bmesh.new()
    bmesh.ops.create_cone(bm_col, cap_ends=True, segments=18, radius1=0.22, radius2=0.18, depth=6.65)
    lib.finalize(f"BellRack_Pillar_{sgn}", bm_col, (px, DY, Z_DAIS + 0.72 + 3.325), mats["bell_rack"], col_prop, smooth=True)
    for rz in (1.6, 3.8, 6.0):
        bm_rg = bmesh.new()
        bmesh.ops.create_cone(bm_rg, cap_ends=True, segments=20, radius1=0.30, radius2=0.30, depth=0.18)
        lib.finalize(f"BellRack_Ring_{sgn}_{int(rz*10)}", bm_rg, (px, DY, Z_DAIS + rz), mats["bell_gold"], col_prop, smooth=True)
    # Outer anchor iron chain descending from top dragon crossbeam end down to dais
    p_top = Vector((sgn * (RACK_X + 0.95), DY, Z_DAIS + 7.10))
    p_bot = Vector((sgn * (RACK_X + 1.25), DY, Z_DAIS + 0.15))
    bm_ch = bmesh.new()
    n_lk = 26
    for li in range(n_lk):
        tl = (li + 0.5) / n_lk
        lp = p_top.lerp(p_bot, tl)
        rot_l = Matrix.Rotation(math.pi * 0.5 if li % 2 else 0.0, 4, 'Z')
        bmesh.ops.create_cube(bm_ch, size=1.0, matrix=Matrix.Translation(lp) @ rot_l @ Matrix.Diagonal((0.14, 0.05, 0.28, 1.0)))
    lib.finalize(f"BellRack_Chain_{sgn}", bm_ch, (0, 0, 0), mats["chain_iron"], col_prop)

# Three ornate carved bronze crossbeams with sculpted upturned CURVED DRAGON-HEAD finials!
beam_specs = [
    (Z_DAIS + 2.85, 4.10, 0.44),
    (Z_DAIS + 5.05, 4.25, 0.40),
    (Z_DAIS + 7.15, 4.65, 0.46),
]
for bi, (bz, bhw, bh) in enumerate(beam_specs):
    # Main beam + upper & lower molded trim rails (gives rich layered architectural profile!)
    lib.add_bevel_box(f"BellRack_Beam_{bi}", -bhw, bhw, DY - 0.22, DY + 0.22, bz - bh * 0.48, bz + bh * 0.48, mats["bell_rack"], col_prop, 0.022, uv=0.65)
    lib.add_bevel_box(f"BellRack_TrimT_{bi}", -bhw - 0.08, bhw + 0.08, DY - 0.27, DY + 0.27, bz + bh * 0.44, bz + bh * 0.62, mats["bell_gold"], col_prop, 0.015)
    lib.add_bevel_box(f"BellRack_TrimB_{bi}", -bhw - 0.08, bhw + 0.08, DY - 0.27, DY + 0.27, bz - bh * 0.62, bz - bh * 0.44, mats["bell_gold"], col_prop, 0.015)
    # Sculpted curved upturned dragon-head finials on both ends!
    for sgn in (-1, 1):
        bm_dh = bmesh.new()
        # Curved sweeping dragon neck + jaw + upturned snout + twin horns
        pts = [
            (sgn * bhw, bz, 0.24, 0.24),
            (sgn * (bhw + 0.35), bz + 0.14, 0.22, 0.26),
            (sgn * (bhw + 0.68), bz + 0.38, 0.20, 0.30),
            (sgn * (bhw + 0.92), bz + 0.66, 0.16, 0.22),
        ]
        for k in range(len(pts) - 1):
            x0, z0, w0, h0 = pts[k]
            x1, z1, w1, h1 = pts[k + 1]
            xm, zm = (x0 + x1) * 0.5, (z0 + z1) * 0.5
            ang_d = math.atan2(z1 - z0, x1 - x0)
            seg_l = math.hypot(x1 - x0, z1 - z0) + 0.08
            bmesh.ops.create_cube(bm_dh, size=1.0, matrix=Matrix.Translation((xm, DY, zm)) @ Matrix.Rotation(-ang_d, 4, 'Y') @ Matrix.Diagonal((seg_l, w0 * 1.4, h0 * 1.4, 1.0)))
        # Upturned dragon crest horn
        bmesh.ops.create_cube(bm_dh, size=1.0, matrix=Matrix.Translation((sgn * (bhw + 0.55), DY, bz + 0.68)) @ Matrix.Rotation(sgn * -0.45, 4, 'Y') @ Matrix.Diagonal((0.14, 0.16, 0.48, 1.0)))
        bmesh.ops.bevel(bm_dh, geom=bm_dh.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
        lib.finalize(f"BellRack_DragonFinial_{bi}_{sgn}", bm_dh, (0, 0, 0), mats["bell_gold"], col_prop)

def add_qin_chime_bell(name, cx, cy, z_top, bh, br_x, br_y, mat, add_studs=False):
    """Authentic Qin almond-oval flared bronze chime bell with optional 3D acoustic sound-studs (钟乳)!"""
    bm = bmesh.new()
    segs = 28
    prof = [
        (0.00, 1.00), (0.06, 0.96), (0.22, 0.84), (0.50, 0.74),
        (0.76, 0.65), (0.86, 0.56), (0.89, 0.22), (1.00, 0.18),
    ]
    rings = []
    for t, rr in prof:
        z = z_top - (1.0 - t) * bh
        ring = []
        for j in range(segs):
            a = j * math.tau / segs
            z_rim = (0.07 * bh * abs(math.sin(a))) if t < 0.08 else 0.0
            ring.append(bm.verts.new((cx + math.cos(a) * br_x * rr, cy + math.sin(a) * br_y * rr, z + z_rim)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm.faces.new(rings[-1])
    if add_studs:
        # 3D protruding Qin acoustic sound-studs (钟乳) on front face of the 3 giant bass Bo bells!
        for row_t in (0.42, 0.56, 0.70):
            rr_s = 0.78 - (row_t - 0.42) * 0.42
            z_s = z_top - (1.0 - row_t) * bh
            for col_a in (-0.82, -0.52, -0.22, 0.22, 0.52, 0.82):
                a_s = -math.pi * 0.5 + col_a
                sx = cx + math.cos(a_s) * br_x * rr_s
                sy = cy + math.sin(a_s) * br_y * rr_s - 0.03
                bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.042, matrix=Matrix.Translation((sx, sy, z_s)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(name, bm, (0, 0, 0), mat, col_prop, smooth=True, uv=0.75)

# TIER 1 (Bottom): 3 COLOSSAL BASS BO BELLS WITH 3D ACOUSTIC SOUND-STUDS!
for i, bx in enumerate((-1.85, 0.0, 1.85)):
    add_qin_chime_bell(f"ChimeBell_T1_{i}", bx, DY, Z_DAIS + 2.62, bh=1.95, br_x=0.68, br_y=0.46, mat=mats["bell_gold"], add_studs=True)

# TIER 2 (Middle): 9 GRADUATED MEDIUM CHIME BELLS
for i in range(9):
    bx = -2.65 + i * (5.30 / 8.0)
    bh = 1.06 - abs(i - 4) * 0.03
    add_qin_chime_bell(f"ChimeBell_T2_{i}", bx, DY, Z_DAIS + 4.84, bh=bh, br_x=0.25, br_y=0.18, mat=mats["bell_gold"])

# TIER 3 (Top): 11 CRISP TREBLE CHIME BELLS
for i in range(11):
    bx = -2.75 + i * (5.50 / 10.0)
    bh = 0.72 - abs(i - 5) * 0.02
    add_qin_chime_bell(f"ChimeBell_T3_{i}", bx, DY, Z_DAIS + 6.90, bh=bh, br_x=0.17, br_y=0.13, mat=mats["bell_gold"])

# ==============================================================================
# 6. FOUR FULLY-FRAMED HUMAN-SCALE TRIPOD DING BRAZIERS ACROSS THE 50m PLAZA!
# ==============================================================================
lib.add_hero_brazier(-12.4, -12.6, 0.0, mats, col_prop, col_lgt, scale=0.92, energy=2600.0)
lib.add_hero_brazier(12.4, -12.6, 0.0, mats, col_prop, col_lgt, scale=0.92, energy=2600.0)
lib.add_hero_brazier(-13.4, 5.5, 0.0, mats, col_prop, col_lgt, scale=0.78, energy=2200.0)
lib.add_hero_brazier(13.4, 5.5, 0.0, mats, col_prop, col_lgt, scale=0.78, energy=2200.0)
for sgn in (-1, 1):
    lib.add_hero_brazier(sgn * 4.4, DY + 0.4, Z_DAIS, mats, col_prop, col_lgt, scale=0.38, energy=550.0)
for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

# ==============================================================================
# 7. VOLUMETRIC CYAN OCULUS GOD-RAY + DRAMATIC 3A CHIAROSCURO LIGHTING & CAMERA!
# ==============================================================================
ld_oc = bpy.data.lights.new("H07_OculusGodRaySpot", type='SPOT')
ld_oc.energy = 1280000.0
ld_oc.color = (0.48, 0.86, 1.0)
ld_oc.spot_size = math.radians(52.0)
ld_oc.spot_blend = 0.80
ld_oc.shadow_soft_size = 3.2
lo_oc = bpy.data.objects.new(ld_oc.name, ld_oc)
lo_oc.location = (0.0, 0.2, Z_DOME_TOP + 2.2)
lo_oc.rotation_euler = (Vector((0.0, DY, 2.5)) - Vector(lo_oc.location)).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(lo_oc)

# Soft cool bounce for soaring 35.5m dome & 20 cast-bronze horns
ld_dom = bpy.data.lights.new("H07_DomeAmbientFill", type='POINT')
ld_dom.energy = 85000.0
ld_dom.color = (0.44, 0.82, 0.98)
ld_dom.shadow_soft_size = 7.0
lo_dom = bpy.data.objects.new(ld_dom.name, ld_dom)
lo_dom.location = (0.0, -3.5, 22.5)
lo_dom.visible_volume_scatter = False
lo_dom.visible_glossy = False
col_lgt.objects.link(lo_dom)

# Dedicated golden specular key on the 3-tier chime bells
ld_bk = bpy.data.lights.new("H07_BellHeroRimKey", type='SPOT')
ld_bk.energy = 32000.0
ld_bk.color = (1.0, 0.90, 0.72)
ld_bk.spot_size = math.radians(46.0)
ld_bk.spot_blend = 0.80
ld_bk.shadow_soft_size = 1.8
lo_bk = bpy.data.objects.new(ld_bk.name, ld_bk)
lo_bk.location = (0.0, -7.5, 11.5)
lo_bk.rotation_euler = (Vector((0.0, DY, 3.8)) - Vector(lo_bk.location)).to_track_quat('-Z', 'Y').to_euler()
lo_bk.visible_volume_scatter = False
col_lgt.objects.link(lo_bk)

bm_m = bmesh.new()
bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((16.0, 16.0, 32.0, 1.0)))
lib.finalize("Vol_OculusShaftMist", bm_m, (0.0, 1.4, 21.0), mats["mist_cloud"], col_lgt)

world = bpy.data.worlds.new("H07_v25_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.006, 0.018, 0.030, 1.0)
wbg.inputs["Strength"].default_value = 0.07
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.46, 0.86, 0.98, 1.0)
wvol.inputs["Density"].default_value = 0.0022
wvol.inputs["Anisotropy"].default_value = 0.78
wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])
wnt.links.new(wvol.outputs["Volume"], wout.inputs["Volume"])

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
print(f"V25_H07_DEVICE={scene.cycles.device}", flush=True)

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
scene.view_settings.exposure = -0.15

cam_d = bpy.data.cameras.new("H07_HeroCam")
cam_d.lens = 14.6
cam_d.clip_end = 500.0
cam_d.dof.use_dof = True
cam_d.dof.focus_distance = 24.5
cam_d.dof.aperture_fstop = 5.0
cam_o = bpy.data.objects.new("H07_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((0.0, -22.8, 2.05))
cam_o.rotation_euler = (Vector((0.0, 2.5, 13.0)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V25_H07_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"V25_H07_DONE: {OUT_RENDER}", flush=True)
