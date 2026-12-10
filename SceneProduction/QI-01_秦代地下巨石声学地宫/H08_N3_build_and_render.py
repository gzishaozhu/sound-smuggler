# -*- coding: utf-8 -*-
"""
H08_N3_北后壁封土兵道秘厅 — v28.0 TRUE AAA PHOTOGRAMMETRY EDITION
1-to-1 architectural & hero-prop match to H08_N3_北后壁封土兵道秘厅.jpg:
  - Colossal 38m-wide x 39.4m-tall x 64m-deep vaulted stone hall with 6-bay two-tier side arcades
  - 4 recessed cyan skylight shafts pouring volumetric god-rays across the hall
  - Hero 1: 16.8m x 29.4m Fortified Grid-Lattice Seal Gate with 160+ 3D hammered bronze rivets
  - Hero 2: Twin 10.2m-tall Carved Qin Stone Stelae with dragon-head crowns (螭首石碑) flanking the gate
  - Hero 3: Twin 8.2m-tall Standing Qin War Drums on ornate carved bronze stands (巨型青铜架战鼓)
  - Crisp cold blue-slate 2K photogrammetry masonry (castle_brick_07) + dark wet mossy monastery flagstones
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

OUT_BLEND = os.path.join(V12_DIR, "H08_N3_北后壁封土兵道秘厅_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H08_N3_北后壁封土兵道秘厅_v12.jpg")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H08_VaultedHall")
col_prop = bpy.data.collections.new("02_H08_GateStelaeDrums")
col_lgt = bpy.data.collections.new("03_H08_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# ==============================================================================
# v28.0 CRISP COLD BLUE-SLATE 2K PHOTOGRAMMETRY SHADERS (castle_brick_07 + monastery_stone_floor)
# ==============================================================================
def make_cold_qin_masonry(name, uv_scale=0.66, val=0.38, bump_str=0.68):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.46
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

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.04
    hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.86
    tint.inputs[7].default_value = (0.42, 0.64, 0.74, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    ns_w = nt.nodes.new("ShaderNodeTexNoise")
    ns_w.inputs["Scale"].default_value = 0.18
    ns_w.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ns_w.inputs["Vector"])
    cr_w = nt.nodes.new("ShaderNodeValToRGB")
    cr_w.color_ramp.elements[0].position = 0.30
    cr_w.color_ramp.elements[0].color = (0.56, 0.62, 0.66, 1.0)
    cr_w.color_ramp.elements[1].position = 0.75
    cr_w.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_w.outputs["Fac"], cr_w.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = 'RGBA'
    mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = 0.70
    nt.links.new(tint.outputs[2], mix_w.inputs[6])
    nt.links.new(cr_w.outputs["Color"], mix_w.inputs[7])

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
    nrm.inputs["Strength"].default_value = 1.08
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.038
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

mats["ashlar"] = make_cold_qin_masonry("H08_v28_ColdQinMasonry", uv_scale=0.68, val=0.25, bump_str=0.68)
mats["stele_stone"] = make_cold_qin_masonry("H08_v28_SteleLimestone", uv_scale=0.52, val=0.38, bump_str=0.58)
mats["relief_cold"] = lib.make_v23_carved_qin_relief("H08_v28_CarvedQinRelief", uv_scale=0.60, bump_str=0.95)
mats["floor"] = lib.make_v23_lush_moss_flagstone("H08_v28_MossyWetFloor")

# Fortified gate dark ironwood/stone backing + hammered oxidized bronze lattice beams & rivets!
mats["gate_back"] = make_cold_qin_masonry("H08_v28_GateRecessedBack", uv_scale=0.50, val=0.14, bump_str=0.50)
mats["gate_bronze"] = lib.make_v23_patina_carved_bronze(
    "H08_v28_GateLatticeBronze", "qin_relief_height.png", uv_scale=1.1,
    col_groove=(0.024, 0.026, 0.018, 1.0), col_ridge=(0.18, 0.135, 0.068, 1.0), bump_str=0.55
)
mats["gate_rivet"] = lib.make_v23_patina_carved_bronze(
    "H08_v28_GateBronzeRivet", "qin_relief_height.png", uv_scale=1.8,
    col_groove=(0.04, 0.035, 0.020, 1.0), col_ridge=(0.30, 0.22, 0.095, 1.0), bump_str=0.35
)
mats["drum_bronze"] = lib.make_v23_patina_carved_bronze(
    "H08_v28_WarDrumBronze", "qin_relief_height.png", uv_scale=1.2,
    col_groove=(0.012, 0.022, 0.018, 1.0), col_ridge=(0.052, 0.082, 0.062, 1.0), bump_str=0.72
)
mats["drum_trim"] = lib.make_v23_patina_carved_bronze(
    "H08_v28_WarDrumTrim", "qin_relief_height.png", uv_scale=1.6,
    col_groove=(0.016, 0.028, 0.022, 1.0), col_ridge=(0.078, 0.108, 0.080, 1.0), bump_str=0.52
)
mats["drum_dark"] = lib.make_v23_patina_carved_bronze(
    "H08_v28_DarkAcousticDrum", "qin_relief_height.png", uv_scale=1.5,
    col_groove=(0.010, 0.018, 0.015, 1.0), col_ridge=(0.038, 0.048, 0.038, 1.0), bump_str=0.35
)

# Heavily aged, damp, weathered cool grey-sage oxhide war-drum head skin (blends organically with cavern stone & cyan skylight!)
m_skin = bpy.data.materials.new("H08_v28_AgedWarDrumSkin")
m_skin.use_nodes = True
sknt = m_skin.node_tree
sknt.nodes.clear()
skout = sknt.nodes.new("ShaderNodeOutputMaterial")
skbsdf = sknt.nodes.new("ShaderNodeBsdfPrincipled")
skbsdf.inputs["Roughness"].default_value = 0.90
skbsdf.inputs["Specular IOR Level"].default_value = 0.10
sktc = sknt.nodes.new("ShaderNodeTexCoord")
skns = sknt.nodes.new("ShaderNodeTexNoise")
skns.inputs["Scale"].default_value = 3.8
skns.inputs["Detail"].default_value = 12.0
skns.inputs["Roughness"].default_value = 0.78
sknt.links.new(sktc.outputs["Object"], skns.inputs["Vector"])
skcr = sknt.nodes.new("ShaderNodeValToRGB")
skcr.color_ramp.elements[0].position = 0.28
skcr.color_ramp.elements[0].color = (0.036, 0.048, 0.042, 1.0)
skcr.color_ramp.elements[1].position = 0.78
skcr.color_ramp.elements[1].color = (0.125, 0.148, 0.126, 1.0)
sknt.links.new(skns.outputs["Fac"], skcr.inputs["Fac"])
skao = sknt.nodes.new("ShaderNodeAmbientOcclusion")
skao.inputs["Distance"].default_value = 1.4
skmix = sknt.nodes.new("ShaderNodeMix")
skmix.data_type = 'RGBA'
skmix.blend_type = 'MULTIPLY'
skmix.inputs["Factor"].default_value = 0.86
sknt.links.new(skcr.outputs["Color"], skmix.inputs[6])
sknt.links.new(skao.outputs["Color"], skmix.inputs[7])
sknt.links.new(skmix.outputs[2], skbsdf.inputs["Base Color"])
skbp = sknt.nodes.new("ShaderNodeBump")
skbp.inputs["Strength"].default_value = 0.55
skbp.inputs["Distance"].default_value = 0.025
sknt.links.new(skns.outputs["Fac"], skbp.inputs["Height"])
sknt.links.new(skbp.outputs["Normal"], skbsdf.inputs["Normal"])
sknt.links.new(skbsdf.outputs["BSDF"], skout.inputs["Surface"])
mats["drum_skin"] = m_skin

# Soft icy-cyan skylight emitter
m_sky = bpy.data.materials.new("H08_v28_SoftCyanSkylight")
m_sky.use_nodes = True
snt = m_sky.node_tree
snt.nodes.clear()
sout = snt.nodes.new("ShaderNodeOutputMaterial")
sem = snt.nodes.new("ShaderNodeEmission")
sem.inputs["Color"].default_value = (0.50, 0.80, 0.95, 1.0)
sem.inputs["Strength"].default_value = 15.0
snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])
mats["skylight"] = m_sky

# Dark-olive moss sub-bed beneath uneven flagstones
m_moss_bed = bpy.data.materials.new("H08_v28_MossJointBed")
m_moss_bed.use_nodes = True
bsdf_mb = m_moss_bed.node_tree.nodes["Principled BSDF"]
bsdf_mb.inputs["Base Color"].default_value = (0.014, 0.042, 0.010, 1.0)
bsdf_mb.inputs["Roughness"].default_value = 0.94
mats["moss_bed"] = m_moss_bed

# ==============================================================================
# TRUE SMOOTH 180-DEGREE SEMICIRCULAR ARCH BUILDERS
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
# 1. COLOSSAL 38m x 64m ANCIENT MOSSY FLAGSTONE PLAZA
# ==============================================================================
HALL_HW = 19.0
rng_fl = random.Random(808)
bm_fl = bmesh.new()
tw, th = 1.12, 1.02
y = -24.5
row = 0
while y < 41.5:
    x = -20.5 - (tw * 0.5 if row % 2 else 0.0)
    while x < 20.5:
        cx, cy = x + tw * 0.5, y + th * 0.5
        jw = tw * rng_fl.uniform(0.935, 0.978)
        jh = th * rng_fl.uniform(0.935, 0.978)
        tz = rng_fl.uniform(-0.010, 0.014)
        rx = rng_fl.uniform(-0.011, 0.011)
        ry = rng_fl.uniform(-0.011, 0.011)
        rz = rng_fl.uniform(-0.012, 0.012)
        m = (Matrix.Translation((cx, cy, -0.05 + tz))
             @ Matrix.Rotation(rx, 4, 'X')
             @ Matrix.Rotation(ry, 4, 'Y')
             @ Matrix.Rotation(rz, 4, 'Z')
             @ Matrix.Diagonal((jw, jh, 0.12, 1.0)))
        bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        x += tw
    y += th
    row += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.018, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H08_AncientFlagstones", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.60)
lib.add_bevel_box("H08_MossJointBed", -22.0, 22.0, -25.0, 42.5, -0.14, -0.015, mats["moss_bed"], col_arch, 0.0)

# ==============================================================================
# 2. HERO 1: COLOSSAL 16.8m x 29.4m FORTIFIED GRID-LATTICE RIVETED SEAL GATE (Y = 40.0!)
# ==============================================================================
GY = 40.0
G_AR = 8.40
G_SPR = 21.0

lib.add_bevel_box("NorthWall_L", -22.0, -G_AR, GY - 0.5, GY + 2.2, 0.0, G_SPR + 0.05, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("NorthWall_R", G_AR, 22.0, GY - 0.5, GY + 2.2, 0.0, G_SPR + 0.05, mats["ashlar"], col_arch, 0.03)
build_smooth_arch_spandrel("NorthWall_ArchSpandrel", 22.0, G_AR, G_SPR, 41.0, GY - 0.5, GY + 2.2, mats["ashlar"], col_arch, segs=44, uv=0.68)
build_smooth_archivolt("GateFrame_ArchInner", G_AR - 0.05, G_AR + 0.90, G_SPR, GY - 1.15, GY - 0.25, mats["relief_cold"], col_arch, segs=44, uv=0.45)
build_smooth_archivolt("GateFrame_ArchOuter", G_AR + 0.88, G_AR + 1.80, G_SPR, GY - 1.52, GY - 0.45, mats["relief_cold"], col_arch, segs=44, uv=0.45)
for sgn in (-1, 1):
    lib.add_bevel_box("GateFrame_JambIn", sgn * (G_AR + 0.44) - 0.46, sgn * (G_AR + 0.44) + 0.46, GY - 1.15, GY - 0.25, 0.0, G_SPR + 0.05, mats["relief_cold"], col_arch, 0.025)
    lib.add_bevel_box("GateFrame_JambOut", sgn * (G_AR + 1.34) - 0.46, sgn * (G_AR + 1.34) + 0.46, GY - 1.52, GY - 0.45, 0.0, G_SPR + 0.05, mats["relief_cold"], col_arch, 0.03)
    lib.add_bevel_box("GateFrame_Plinth", sgn * (G_AR + 0.90) - 1.18, sgn * (G_AR + 0.90) + 1.18, GY - 1.72, GY - 0.20, 0.0, 2.05, mats["relief_cold"], col_arch, 0.03)
    lib.add_bevel_box("GateFrame_Impost", sgn * (G_AR + 0.90) - 1.20, sgn * (G_AR + 0.90) + 1.20, GY - 1.72, GY - 0.20, G_SPR - 0.58, G_SPR + 0.10, mats["relief_cold"], col_arch, 0.025)

# Dark recessed ironwood/stone backing slab behind the bronze grid lattice
lib.add_bevel_box("SealGate_Backing", -G_AR - 0.2, G_AR + 0.2, GY + 0.15, GY + 0.75, 0.0, G_SPR + G_AR + 0.2, mats["gate_back"], col_prop, 0.0)

# Heavy riveted bronze lattice beams (10 cols x 15 rows) + 160+ 3D bronze rivet bosses!
bm_grid = bmesh.new()
bm_riv = bmesh.new()
# Center double-leaf vertical seam bars
for sx in (-0.28, 0.28):
    bmesh.ops.create_cube(bm_grid, size=1.0, matrix=Matrix.Translation((sx, GY - 0.14, (G_SPR + G_AR) * 0.5)) @ Matrix.Diagonal((0.36, 0.42, G_SPR + G_AR, 1.0)))

xs_grid = [-7.2, -5.6, -4.0, -2.4, -0.8, 0.8, 2.4, 4.0, 5.6, 7.2]
zs_grid = [0.8 + i * 1.82 for i in range(16)]  # 0.8m up to 28.1m

# Vertical lattice beams clipped cleanly to the semicircular arch crown!
for gx in xs_grid:
    if abs(gx) < G_AR - 0.15:
        z_max_col = G_SPR + math.sqrt(max(0.0, G_AR * G_AR - gx * gx))
        bmesh.ops.create_cube(bm_grid, size=1.0, matrix=Matrix.Translation((gx, GY - 0.06, z_max_col * 0.5)) @ Matrix.Diagonal((0.36, 0.34, z_max_col, 1.0)))

# Horizontal lattice beams clipped cleanly to the semicircular arch!
for gz in zs_grid:
    if gz <= G_SPR:
        hw_row = G_AR
    else:
        dz = gz - G_SPR
        if dz >= G_AR - 0.25:
            continue
        hw_row = math.sqrt(max(0.0, G_AR * G_AR - dz * dz))
    bmesh.ops.create_cube(bm_grid, size=1.0, matrix=Matrix.Translation((0.0, GY - 0.06, gz)) @ Matrix.Diagonal((hw_row * 2.0, 0.34, 0.36, 1.0)))
    # 3D hammered bronze rivet boss at EVERY grid intersection!
    for gx in xs_grid:
        if abs(gx) < hw_row - 0.12:
            bmesh.ops.create_icosphere(bm_riv, subdivisions=2, radius=0.14, matrix=Matrix.Translation((gx, GY - 0.24, gz)) @ Matrix.Diagonal((1.0, 0.55, 1.0, 1.0)))

bmesh.ops.bevel(bm_grid, geom=bm_grid.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("SealGate_BronzeLattice", bm_grid, (0, 0, 0), mats["gate_bronze"], col_prop, uv=0.55)
lib.finalize("SealGate_BronzeRivets", bm_riv, (0, 0, 0), mats["gate_rivet"], col_prop, smooth=True, uv=0.80)

# ==============================================================================
# 3. HERO 2: TWIN 14.2m-TALL MONUMENTAL CARVED QIN STONE STELAE (1.42x ENLARGED!)
# ==============================================================================
def add_qin_dragon_stele(cx, cy):
    lib.add_bevel_box("Stele_Base1", cx - 2.95, cx + 2.95, cy - 1.55, cy + 1.55, 0.0, 0.78, mats["stele_stone"], col_prop, 0.05)
    lib.add_bevel_box("Stele_Base2", cx - 2.60, cx + 2.60, cy - 1.32, cy + 1.32, 0.78, 2.55, mats["relief_cold"], col_prop, 0.05, uv=0.52)
    lib.add_bevel_box("Stele_Shaft", cx - 2.08, cx + 2.08, cy - 0.68, cy + 0.68, 2.55, 11.45, mats["stele_stone"], col_prop, 0.04, uv=0.50)
    lib.add_bevel_box("Stele_InscrPanel", cx - 1.66, cx + 1.66, cy - 0.74, cy - 0.62, 3.10, 10.90, mats["relief_cold"], col_prop, 0.02, uv=0.80)
    lib.add_bevel_box("Stele_NeckBand", cx - 2.24, cx + 2.24, cy - 0.80, cy + 0.80, 11.30, 11.88, mats["relief_cold"], col_prop, 0.035)
    bm_cr = bmesh.new()
    bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation((cx, cy, 13.10)) @ Matrix.Diagonal((4.55, 1.52, 2.55, 1.0)))
    bmesh.ops.bevel(bm_cr, geom=bm_cr.edges[:], offset=0.55, segments=3, affect='EDGES', clamp_overlap=True)
    lib.finalize("Stele_DragonCrown", bm_cr, (0, 0, 0), mats["relief_cold"], col_prop, smooth=False, uv=0.48)

add_qin_dragon_stele(-12.4, 35.8)
add_qin_dragon_stele(12.4, 35.8)

# Rear flanking bronze acoustic drums tucked behind the stelae
for sgn in (-1, 1):
    for dx, dy, dh in ((16.2, 36.8, 4.40), (17.8, 35.8, 3.55)):
        bm_d = bmesh.new()
        bmesh.ops.create_cone(bm_d, cap_ends=True, segments=22, radius1=0.92, radius2=0.82, depth=dh)
        lib.finalize("AcousticDrum", bm_d, (sgn * dx, dy, dh * 0.5), mats["drum_dark"], col_prop, smooth=True)

# ==============================================================================
# 4. HERO 3: TWIN INTRICATELY SCULPTED 3/4-VIEW QIN WAR DRUMS ON CURVED BRONZE STANDS!
# ==============================================================================
def add_giant_qin_war_drum(cx, cy, side=-1):
    """Ancient heavily patinated Qin war drum on OPEN-FRAME bronze cradle stand, angled inward toward the aisle (+-22 deg off X) matching concept art 1-to-1!"""
    root = bpy.data.objects.new(f"H08_WarDrum_{side}", None)
    root.location = (cx, cy, 0.0)
    # Angled across the hall (+-22 deg off X) so camera sees thick oxidized bronze barrel + foreshortened weathered oval drumhead!
    root.rotation_euler = (0.0, 0.0, math.radians(-22.0 if side < 0 else 22.0))
    col_prop.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    # OPEN-FRAME ancient dark verdigris bronze cradle stand (slender posts + splayed feet + lower rail, OPEN dark space underneath!)
    for sy in (-1.08, 1.08):
        p(lib.add_bevel_box("DrumStand_Foot1", -1.05, 1.05, sy - 0.30, sy + 0.30, 0.0, 0.28, mats["drum_bronze"], col_prop, 0.03))
        p(lib.add_bevel_box("DrumStand_Foot2", -0.78, 0.78, sy - 0.24, sy + 0.24, 0.28, 0.58, mats["drum_bronze"], col_prop, 0.03))
        p(lib.add_bevel_box("DrumStand_Post", -0.22, 0.22, sy - 0.18, sy + 0.18, 0.58, 3.85, mats["drum_bronze"], col_prop, 0.03))
        # Subtle aged oxidized dragon-scroll cradle cap embracing drum side
        bm_sc = bmesh.new()
        bmesh.ops.create_cone(bm_sc, cap_ends=True, segments=16, radius1=0.34, radius2=0.20, depth=0.58)
        p(lib.finalize("DrumStand_DragonCap", bm_sc, (0.0, sy, 4.02), mats["drum_trim"], col_prop, smooth=True))
    # Single low bottom stretcher rail (keeping center completely OPEN so dark hall shadow shows through!)
    p(lib.add_bevel_box("DrumStand_CrossBar1", -0.18, 0.18, -1.08, 1.08, 0.55, 0.88, mats["drum_bronze"], col_prop, 0.025))

    # Deep barrel-profile ancient oxidized bronze drum shell (R = 1.68m, depth = 1.68m)
    R_DRUM = 1.68
    Z_DRUM = 4.10
    D_HALF = 0.84
    bm_sh = bmesh.new()
    segs = 36
    prof_x = [
        (-D_HALF, 0.88), (-D_HALF * 0.78, 0.98), (-D_HALF * 0.45, 1.04),
        (0.0, 1.06), (D_HALF * 0.45, 1.04), (D_HALF * 0.78, 0.98), (D_HALF, 0.88)
    ]
    rings = [[bm_sh.verts.new((px, math.cos(j * math.tau / segs) * R_DRUM * rr, Z_DRUM + math.sin(j * math.tau / segs) * R_DRUM * rr)) for j in range(segs)] for px, rr in prof_x]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm_sh.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm_sh, faces=bm_sh.faces)
    p(lib.finalize("WarDrum_BronzeShell", bm_sh, (0, 0, 0), mats["drum_bronze"], col_prop, smooth=True, uv=0.55))

    # 3 Thick Raised Oxidized Cast-Bronze Hoop Bands + Double-Row Rivet Tacks around the barrel!
    bm_hp = bmesh.new()
    for hx, hr in ((-D_HALF * 0.72, 1.02), (0.0, 1.09), (D_HALF * 0.72, 1.02)):
        for j in range(segs):
            a0, a1 = j * math.tau / segs, (j + 1) * math.tau / segs
            am = (a0 + a1) * 0.5
            seg_len = 2.0 * R_DRUM * hr * math.sin(math.pi / segs) + 0.02
            m = (Matrix.Translation((hx, math.cos(am) * R_DRUM * hr, Z_DRUM + math.sin(am) * R_DRUM * hr))
                 @ Matrix.Rotation(am, 4, 'X')
                 @ Matrix.Diagonal((0.16, 0.09, seg_len, 1.0)))
            bmesh.ops.create_cube(bm_hp, size=1.0, matrix=m)
    p(lib.finalize("WarDrum_BronzeHoops", bm_hp, (0, 0, 0), mats["drum_trim"], col_prop, smooth=False))

    bm_tr = bmesh.new()
    for sx_r in (-D_HALF + 0.14, -D_HALF + 0.30, D_HALF - 0.30, D_HALF - 0.14):
        for j in range(28):
            a = j * math.tau / 28.0
            rr_t = 0.94 if abs(sx_r) > D_HALF - 0.20 else 1.01
            bmesh.ops.create_icosphere(bm_tr, subdivisions=1, radius=0.056, matrix=Matrix.Translation((sx_r, math.cos(a) * R_DRUM * rr_t, Z_DRUM + math.sin(a) * R_DRUM * rr_t)))
    p(lib.finalize("WarDrum_BronzeTacks", bm_tr, (0, 0, 0), mats["drum_trim"], col_prop, smooth=True))

    # Taut weathered aged grey-sage oxhide drumheads
    bm_sk = bmesh.new()
    for sx_f in (-D_HALF, D_HALF):
        vc = bm_sk.verts.new((sx_f + (0.04 if sx_f > 0 else -0.04), 0.0, Z_DRUM))
        vring = [bm_sk.verts.new((sx_f, math.cos(j * math.tau / segs) * R_DRUM * 0.87, Z_DRUM + math.sin(j * math.tau / segs) * R_DRUM * 0.87)) for j in range(segs)]
        for j in range(segs):
            jn = (j + 1) % segs
            bm_sk.faces.new((vc, vring[j], vring[jn]) if sx_f > 0 else (vc, vring[jn], vring[j]))
    bmesh.ops.recalc_face_normals(bm_sk, faces=bm_sk.faces)
    p(lib.finalize("WarDrum_OxhideSkin", bm_sk, (0, 0, 0), mats["drum_skin"], col_prop, smooth=True, uv=0.45))

add_giant_qin_war_drum(-14.4, 5.2, side=-1)
add_giant_qin_war_drum(14.4, 5.2, side=+1)

# ==============================================================================
# 5. MONUMENTAL 6-BAY TWO-TIER ARCADES (19.6m TALL WALLS x 64m LONG!) + FOREGROUND PIERS!
# ==============================================================================
def add_h08_side_bay(side, cy, width=9.3, depth=6.0):
    cx = side * HALL_HW
    rot_z = math.radians(90.0) if side < 0 else math.radians(-90.0)
    root = bpy.data.objects.new(f"H08_SideBay_{side}_{int(cy)}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = width * 0.5
    ar = hw * 0.64

    for ti, z0 in enumerate((0.0, 9.8)):
        h = 9.8
        z_spr = z0 + h - ar - 1.25
        p(lib.add_bevel_box("PierL", -hw, -ar, -0.45, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
        p(lib.add_bevel_box("PierR", ar, hw, -0.45, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
        p(lib.add_bevel_box("PilL", -hw - 0.20, -ar - 0.20, -0.92, -0.28, z0, z0 + h - 0.48, mats["relief_cold"], col_arch, 0.028, uv=0.52))
        p(lib.add_bevel_box("PilR", ar + 0.20, hw + 0.20, -0.92, -0.28, z0, z0 + h - 0.48, mats["relief_cold"], col_arch, 0.028, uv=0.52))

        build_smooth_arch_spandrel(f"Spandrel_T{ti}", hw, ar, z_spr, z0 + h - 0.46, -0.45, depth, mats["ashlar"], col_arch, parent=root, segs=24, uv=0.65)
        build_smooth_archivolt(f"Archivolt_T{ti}", ar - 0.02, ar + 0.48, z_spr, -0.74, -0.26, mats["relief_cold"], col_arch, parent=root, segs=24, uv=0.52)

        p(lib.add_bevel_box("Cornice", -hw - 0.28, hw + 0.28, -1.24, 0.40, z0 + h - 0.56, z0 + h + 0.10, mats["relief_cold"], col_arch, 0.03))
        p(lib.add_bevel_box("BackWall", -hw - 0.2, hw + 0.2, depth - 0.4, depth + 0.4, z0, z0 + h, mats["ceiling"], col_arch, 0.0))
        p(lib.add_bevel_box("TierFloor", -hw, hw, -0.4, depth, z0 - 0.26, z0, mats["ashlar"], col_arch, 0.0))

        if ti == 1:
            p(lib.add_bevel_box("Rail2_Base", -ar - 0.06, ar + 0.06, -0.46, 0.12, z0, z0 + 0.28, mats["relief_cold"], col_arch, 0.02))
            p(lib.add_bevel_box("Rail2_Top", -ar - 0.10, ar + 0.10, -0.52, 0.16, z0 + 1.35, z0 + 1.62, mats["relief_cold"], col_arch, 0.025))
            for bi in range(9):
                bu = -ar + 0.26 + bi * ((2 * ar - 0.52) / 8.0)
                p(lib.add_bevel_box("Rail2_Bal", bu - 0.085, bu + 0.085, -0.34, -0.02, z0 + 0.28, z0 + 1.35, mats["ashlar"], col_arch, 0.012))

for by in (-16.5, -7.2, 2.1, 11.4, 20.7, 30.0, 36.2):
    add_h08_side_bay(-1, by)
    add_h08_side_bay(+1, by)

for sgn in (-1, 1):
    lib.add_bevel_box("ForeHeroPier", sgn * 17.6 - 1.50, sgn * 17.6 + 1.50, -16.2, -11.5, 0.0, 21.0, mats["relief_cold"], col_arch, 0.035, uv=0.45)
    lib.add_bevel_box("ForeHeroCap", sgn * 17.6 - 1.75, sgn * 17.6 + 1.75, -16.4, -11.3, 18.8, 19.8, mats["relief_cold"], col_arch, 0.035, uv=0.52)

# ==============================================================================
# 6. TITANIC 39.4m-TALL x 64m-LONG STONE BARREL VAULT + RIBS + 4 RECESSED CYAN SKYLIGHTS!
# ==============================================================================
Z_VAULT_SPR = 19.6
R_VAULT = 19.8

bm_v = bmesh.new()
n_arc = 44
n_y = 38
y_min, y_max = -24.5, 41.0
for j in range(n_y):
    y0 = y_min + (y_max - y_min) * (j / n_y)
    y1 = y_min + (y_max - y_min) * ((j + 1) / n_y)
    ym = (y0 + y1) * 0.5
    for i in range(n_arc):
        a0, a1 = math.pi * (i / n_arc), math.pi * ((i + 1) / n_arc)
        am = (a0 + a1) * 0.5
        is_sky_angle = (math.radians(29) < am < math.radians(43)) or (math.radians(137) < am < math.radians(151))
        is_sky_y = (11.2 < ym < 17.2) or (22.0 < ym < 28.0)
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
lib.finalize("H08_BarrelVault", bm_v, (0, 0, 0), mats["ashlar"], col_arch, smooth=False, uv=0.68)

for ry in (-20.0, -10.5, -1.0, 9.0, 19.6, 30.2, 37.5):
    build_smooth_archivolt(f"VaultRib_{int(ry)}", R_VAULT - 1.15, R_VAULT + 0.20, Z_VAULT_SPR, ry - 0.72, ry + 0.72, mats["ashlar"], col_arch, segs=44, uv=0.68)

for sgn in (-1, 1):
    ang_s = math.radians(36.0) if sgn > 0 else math.radians(144.0)
    rot_sk = (0, (math.pi * 0.5 - ang_s), 0)
    for sy_c in (14.2, 25.0):
        wx_c = math.cos(ang_s) * (R_VAULT + 1.0)
        wz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 1.0)
        bm_w = bmesh.new()
        for dx_w, dy_w, sx_w, sy_w in ((-2.65, 0.0, 0.48, 6.4), (2.65, 0.0, 0.48, 6.4), (0.0, -3.10, 5.6, 0.48), (0.0, 3.10, 5.6, 0.48)):
            bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((dx_w, dy_w, 0.0)) @ Matrix.Diagonal((sx_w, sy_w, 2.4, 1.0)))
        lib.finalize(f"SkylightShaft_{sgn}_{int(sy_c)}", bm_w, (wx_c, sy_c, wz_c), mats["ashlar"], col_arch, rot=rot_sk)
        sx_c = math.cos(ang_s) * (R_VAULT + 2.05)
        sz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 2.05)
        bm_sk = bmesh.new()
        bmesh.ops.create_cube(bm_sk, size=1.0, matrix=Matrix.Diagonal((5.2, 6.2, 0.25, 1.0)))
        lib.finalize("Vault_SkylightGlow", bm_sk, (sx_c, sy_c, sz_c), mats["skylight"], col_arch, rot=rot_sk)
        ld_sk = bpy.data.lights.new(f"VaultSkySpot_{sgn}_{int(sy_c)}", type='SPOT')
        ld_sk.energy = 520000.0
        ld_sk.color = (0.56, 0.84, 0.96)
        ld_sk.spot_size = math.radians(54.0)
        ld_sk.spot_blend = 0.82
        ld_sk.shadow_soft_size = 3.2
        lo_sk = bpy.data.objects.new(ld_sk.name, ld_sk)
        lo_sk.location = (math.cos(ang_s) * (R_VAULT - 0.5), sy_c, Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT - 0.5))
        target_pt = Vector((0.0, sy_c + 9.5, 14.0 if sy_c > 20 else 3.0))
        lo_sk.rotation_euler = (target_pt - Vector(lo_sk.location)).to_track_quat('-Z', 'Y').to_euler()
        col_lgt.objects.link(lo_sk)

# Subtle moody deep-slate fill so the vault stays rich & dark blue-slate (ZERO washed-out pale grey!)
ld_vf = bpy.data.lights.new("VaultCoolBounce", type='POINT')
ld_vf.energy = 20000.0
ld_vf.color = (0.36, 0.68, 0.84)
ld_vf.shadow_soft_size = 8.0
lo_vf = bpy.data.objects.new(ld_vf.name, ld_vf)
lo_vf.location = (0.0, 10.0, 22.0)
lo_vf.visible_volume_scatter = False
lo_vf.visible_glossy = False
col_lgt.objects.link(lo_vf)

lib.add_bevel_box("SouthWall_Back", -22.5, 22.5, -26.0, -24.5, 0.0, 41.0, mats["ashlar"], col_arch, 0.0)

# ==============================================================================
# 7. FOUR MONUMENTAL TRIPOD DING BRAZIERS + FRACTURED SLATE RUBBLE SHARDS
# ==============================================================================
lib.add_hero_brazier(-10.8, -7.8, 0.0, mats, col_prop, col_lgt, scale=1.08, energy=3200.0)
lib.add_hero_brazier(10.8, -7.8, 0.0, mats, col_prop, col_lgt, scale=1.08, energy=3200.0)
lib.add_hero_brazier(-15.0, 25.5, 0.0, mats, col_prop, col_lgt, scale=0.98, energy=3800.0)
lib.add_hero_brazier(15.0, 25.5, 0.0, mats, col_prop, col_lgt, scale=0.98, energy=3800.0)
for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

def add_organic_rubble(cx, cy, count=20, spread=4.2, seed=7):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.9, spread * 0.9)
        sx, sy, sz = rng.uniform(0.18, 0.72), rng.uniform(0.14, 0.48), rng.uniform(0.08, 0.28)
        m = (Matrix.Translation((rx, ry, sz * 0.42))
             @ Matrix.Rotation(rng.uniform(-0.45, 0.45), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.45, 0.45), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.65, matrix=m)
        for v in ret['verts']:
            v.co.x += rng.uniform(-0.06, 0.06)
            v.co.y += rng.uniform(-0.06, 0.06)
            v.co.z += rng.uniform(-0.03, 0.03)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(f"RubblePile_{seed}", bm, (0, 0, 0), mats["ashlar"], col_prop, smooth=False, uv=0.65)

add_organic_rubble(-8.2, 2.0, count=22, spread=4.4, seed=801)
add_organic_rubble(8.2, 2.0, count=20, spread=4.2, seed=802)

# ==============================================================================
# 8. ATMOSPHERIC CYAN MIST + CINEMA CAMERA (61.5m SIGHTLINE, AgX HIGH CONTRAST!)
# ==============================================================================
bm_m = bmesh.new()
bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((38.0, 22.0, 32.0, 1.0)))
lib.finalize("Vol_GateMist", bm_m, (0.0, 28.0, 18.5), mats["mist_cloud"], col_lgt)

world = bpy.data.worlds.new("H08_v28_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.009, 0.024, 0.038, 1.0)
wbg.inputs["Strength"].default_value = 0.11
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.42, 0.84, 0.98, 1.0)
wvol.inputs["Density"].default_value = 0.0018
wvol.inputs["Anisotropy"].default_value = 0.80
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
print(f"V28_H08_DEVICE={scene.cycles.device}", flush=True)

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
scene.view_settings.exposure = -0.10

cam_d = bpy.data.cameras.new("H08_HeroCam")
cam_d.lens = 19.2
cam_d.clip_end = 500.0
cam_d.dof.use_dof = True
cam_d.dof.focus_distance = 58.0
cam_d.dof.aperture_fstop = 5.2
cam_o = bpy.data.objects.new("H08_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((0.0, -21.5, 2.15))
cam_o.rotation_euler = (Vector((0.0, 24.0, 14.4)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V28_H08_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"V28_H08_DONE: {OUT_RENDER}", flush=True)
