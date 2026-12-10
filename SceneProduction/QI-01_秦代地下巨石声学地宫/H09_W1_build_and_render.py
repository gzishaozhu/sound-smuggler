# -*- coding: utf-8 -*-
"""
H09_W1_西翼A音道清音券拱大堂 — v28.0 TRUE AAA PHOTOGRAMMETRY EDITION
1-to-1 architectural & hero-prop match to H09_W1_西翼A音道清音券拱大堂.jpg:
  - Colossal 34m-wide x 34m-tall x 60m-deep stone barrel-vaulted acoustic hall
  - 3 pairs (6 total) of recessed cyan skylight shafts receding down the ribbed barrel vault
  - Lower side walls: Continuous recessed concave half-cylindrical bronze acoustic resonance troughs (A-channel!)
    with rounded frames, carved gilded relief friezes, and blind relieving stone arches above
  - Upper gallery arcades: 5 receding semicircular bays per side with hanging bronze resonator plaques
  - Centerpiece Hero Prop: 14m-tall Monumental Bronze A-Channel Acoustic Console Throne on a 4-step stone dais
    with concentric circular bronze resonator dials, flanking bronze columns, vertical waveguide pipes & 7 tuning keys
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

OUT_BLEND = os.path.join(V12_DIR, "H09_W1_西翼A音道清音券拱大堂_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H09_W1_西翼A音道清音券拱大堂_v12.jpg")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H09_AcousticHall")
col_prop = bpy.data.collections.new("02_H09_AChannelConsole")
col_lgt = bpy.data.collections.new("03_H09_Lighting")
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
    tint.inputs["Factor"].default_value = 0.85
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

mats["ashlar"] = make_cold_qin_masonry("H09_v28_ColdQinMasonry", uv_scale=0.66, val=0.25, bump_str=0.68)
mats["dais_stone"] = make_cold_qin_masonry("H09_v28_DarkDaisStone", uv_scale=0.58, val=0.22, bump_str=0.65)
mats["relief_cold"] = lib.make_v23_carved_qin_relief("H09_v28_CarvedQinRelief", uv_scale=0.60, bump_str=0.95)
mats["floor"] = lib.make_v23_lush_moss_flagstone("H09_v28_MossyWetFloor")

# Patinated verdigris-gold bronze for Central A-Channel Acoustic Console & Recessed Side Troughs!
mats["console_body"] = lib.make_v23_patina_carved_bronze(
    "H09_v28_ConsoleVerdigrisBronze", "qin_relief_height.png", uv_scale=0.95,
    col_groove=(0.014, 0.046, 0.038, 1.0), col_ridge=(0.24, 0.21, 0.080, 1.0), bump_str=0.82
)
mats["console_gold"] = lib.make_v23_patina_carved_bronze(
    "H09_v28_ConsoleBurnishedGold", "qin_relief_height.png", uv_scale=1.25,
    col_groove=(0.028, 0.048, 0.030, 1.0), col_ridge=(0.42, 0.32, 0.105, 1.0), bump_str=0.72
)
mats["trough_bronze"] = lib.make_v23_patina_carved_bronze(
    "H09_v28_AcousticTroughBronze", "qin_relief_height.png", uv_scale=0.65,
    col_groove=(0.016, 0.052, 0.044, 1.0), col_ridge=(0.20, 0.22, 0.11, 1.0), bump_str=0.42
)
mats["plaque_bronze"] = lib.make_v23_patina_carved_bronze(
    "H09_v28_GalleryPlaqueBronze", "qin_relief_height.png", uv_scale=1.1,
    col_groove=(0.018, 0.042, 0.032, 1.0), col_ridge=(0.18, 0.19, 0.085, 1.0), bump_str=0.68
)
mats["barrel_wood"] = make_cold_qin_masonry("H09_v28_DarkOakBarrel", uv_scale=1.2, val=0.14, bump_str=0.45)

# Subtle warm ivory/gold tuning key emitters on the console deck
m_key = bpy.data.materials.new("H09_v28_TuningKeyIvory")
m_key.use_nodes = True
kbsdf = m_key.node_tree.nodes["Principled BSDF"]
kbsdf.inputs["Base Color"].default_value = (0.68, 0.62, 0.42, 1.0)
kbsdf.inputs["Metallic"].default_value = 0.65
kbsdf.inputs["Roughness"].default_value = 0.25
mats["tuning_key"] = m_key

# Soft icy-cyan skylight emitter
m_sky = bpy.data.materials.new("H09_v28_SoftCyanSkylight")
m_sky.use_nodes = True
snt = m_sky.node_tree
snt.nodes.clear()
sout = snt.nodes.new("ShaderNodeOutputMaterial")
sem = snt.nodes.new("ShaderNodeEmission")
sem.inputs["Color"].default_value = (0.50, 0.80, 0.95, 1.0)
sem.inputs["Strength"].default_value = 15.0
snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])
mats["skylight"] = m_sky

m_moss_bed = bpy.data.materials.new("H09_v28_MossJointBed")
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
# 1. COLOSSAL 34m x 60m ANCIENT MOSSY FLAGSTONE PLAZA
# ==============================================================================
HALL_HW = 17.0
rng_fl = random.Random(909)
bm_fl = bmesh.new()
tw, th = 1.10, 1.00
y = -22.5
row = 0
while y < 38.5:
    x = -18.5 - (tw * 0.5 if row % 2 else 0.0)
    while x < 18.5:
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
lib.finalize("H09_AncientFlagstones", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.60)
lib.add_bevel_box("H09_MossJointBed", -20.0, 20.0, -23.0, 39.5, -0.14, -0.015, mats["moss_bed"], col_arch, 0.0)

# ==============================================================================
# 2. COFFERED BACK WALL WITH CENTRAL RECESSED ACOUSTIC ARCH (Y = 36.5m)
# ==============================================================================
BY = 36.5
lib.add_bevel_box("BackWall_Main", -20.0, 20.0, BY, BY + 2.0, 0.0, 36.0, mats["ashlar"], col_arch, 0.0)
# Deep carved square stone coffers flanking the center arch (iconic acoustic diffusion wall in concept art!)
bm_cof = bmesh.new()
for cx_i in range(-7, 8):
    cx = cx_i * 2.35
    for cz_i in range(7):
        cz = 1.4 + cz_i * 2.35
        if abs(cx) < 5.8 and cz < 16.5:
            continue
        # Projecting coffer rib frame around each recessed square
        bmesh.ops.create_cube(bm_cof, size=1.0, matrix=Matrix.Translation((cx, BY - 0.18, cz + 1.05)) @ Matrix.Diagonal((2.35, 0.36, 0.28, 1.0)))
        bmesh.ops.create_cube(bm_cof, size=1.0, matrix=Matrix.Translation((cx, BY - 0.18, cz - 1.05)) @ Matrix.Diagonal((2.35, 0.36, 0.28, 1.0)))
        bmesh.ops.create_cube(bm_cof, size=1.0, matrix=Matrix.Translation((cx - 1.05, BY - 0.18, cz)) @ Matrix.Diagonal((0.28, 0.36, 2.35, 1.0)))
        bmesh.ops.create_cube(bm_cof, size=1.0, matrix=Matrix.Translation((cx + 1.05, BY - 0.18, cz)) @ Matrix.Diagonal((0.28, 0.36, 2.35, 1.0)))
bmesh.ops.bevel(bm_cof, geom=bm_cof.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("BackWall_AcousticCoffers", bm_cof, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.58)

# Central recessed semicircular stone arch behind the bronze console!
build_smooth_archivolt("BackWall_CenterArch", 5.6, 6.65, 10.6, BY - 0.85, BY + 0.10, mats["relief_cold"], col_arch, segs=36, uv=0.55)
for sgn in (-1, 1):
    lib.add_bevel_box(f"BackWall_CenterJamb_{sgn}", sgn * 6.12 - 0.55, sgn * 6.12 + 0.55, BY - 0.85, BY + 0.10, 0.0, 10.65, mats["relief_cold"], col_arch, 0.03)

# ==============================================================================
# 3. HERO 1: MONUMENTAL 14m-TALL BRONZE A-CHANNEL ACOUSTIC CONSOLE THRONE!
# ==============================================================================
CY = 14.5  # Centered boldly in the hall!

# Broad 4-step rectangular stone dais (14.6m wide x 9.2m deep x 1.36m tall)
for si in range(4):
    pad = (3 - si) * 0.65
    z0 = si * 0.34
    z1 = (si + 1) * 0.34
    lib.add_bevel_box(f"ConsoleDais_Step_{si}", -5.2 - pad, 5.2 + pad, CY - 2.6 - pad, CY + 2.6 + pad, z0, z1, mats["dais_stone"], col_arch, 0.022)

Z_D = 1.36

# Heavy Carved Bronze Altar Console Desk (8.4m wide x 3.0m deep x 3.1m tall)
lib.add_bevel_box("Console_DeskBase", -4.35, 4.35, CY - 1.65, CY + 1.65, Z_D, Z_D + 0.38, mats["console_gold"], col_prop, 0.03)
lib.add_bevel_box("Console_DeskBody", -4.15, 4.15, CY - 1.50, CY + 1.50, Z_D + 0.38, Z_D + 2.75, mats["console_body"], col_prop, 0.03, uv=0.55)
lib.add_bevel_box("Console_DeskTop", -4.45, 4.45, CY - 1.75, CY + 1.75, Z_D + 2.75, Z_D + 3.15, mats["console_gold"], col_prop, 0.03)
# Ornate central circular acoustic seal medallion on the front of the desk
bm_dm = bmesh.new()
bmesh.ops.create_cone(bm_dm, cap_ends=True, segments=28, radius1=0.92, radius2=0.84, depth=0.26)
lib.finalize("Console_FrontMedallion", bm_dm, (0.0, CY - 1.58, Z_D + 1.58), mats["console_gold"], col_prop, smooth=True, rot=(math.pi * 0.5, 0, 0))
# Flanking vertical carved bronze desk pilasters
for dx in (-3.85, -2.15, 2.15, 3.85):
    lib.add_bevel_box("Console_DeskPil", dx - 0.24, dx + 0.24, CY - 1.62, CY - 1.38, Z_D + 0.38, Z_D + 2.75, mats["console_gold"], col_prop, 0.02)

# Row of 7 vertical bronze/ivory acoustic tuning keys & control levers on the console deck!
for ki in range(7):
    kx = -1.65 + ki * 0.55
    kh = 0.62 if ki in (1, 3, 5) else 0.46
    lib.add_bevel_box(f"Console_TuningKey_{ki}", kx - 0.10, kx + 0.10, CY - 0.95, CY - 0.65, Z_D + 3.15, Z_D + 3.15 + kh, mats["tuning_key"], col_prop, 0.015)
for sgn in (-1, 1):
    # Raised control box shoulders flanking the tuning keys
    lib.add_bevel_box(f"Console_ShoulderBox_{sgn}", sgn * 3.10 - 0.72, sgn * 3.10 + 0.72, CY - 1.25, CY + 0.85, Z_D + 3.15, Z_D + 4.10, mats["console_body"], col_prop, 0.03)

# Soaring Sculpted Bronze Acoustic Backplate Throne + Twin Flanking Bronze Columns (Z = 4.5..13.9m!)
for sgn in (-1, 1):
    px = sgn * 3.85
    # Tall round carved bronze flanking column with stepped base & flared drum capital
    lib.add_bevel_box(f"ConsoleCol_Base_{sgn}", px - 0.65, px + 0.65, CY - 0.65, CY + 0.65, Z_D + 3.15, Z_D + 4.05, mats["console_gold"], col_prop, 0.03)
    bm_cc = bmesh.new()
    bmesh.ops.create_cone(bm_cc, cap_ends=True, segments=22, radius1=0.40, radius2=0.34, depth=7.6)
    lib.finalize(f"ConsoleCol_Shaft_{sgn}", bm_cc, (px, CY + 0.10, Z_D + 4.05 + 3.8), mats["console_body"], col_prop, smooth=True)
    bm_cap = bmesh.new()
    bmesh.ops.create_cone(bm_cap, cap_ends=True, segments=22, radius1=0.38, radius2=0.62, depth=0.68)
    lib.finalize(f"ConsoleCol_Cap_{sgn}", bm_cap, (px, CY + 0.10, Z_D + 11.95), mats["console_gold"], col_prop, smooth=True)

# Main arched bronze acoustic backplate slab
lib.add_bevel_box("Console_BackRect", -3.45, 3.45, CY + 0.05, CY + 1.15, Z_D + 3.15, Z_D + 9.40, mats["console_body"], col_prop, 0.04, uv=0.45)
# Semicircular arched bronze crest crowning the console!
bm_cr = bmesh.new()
segs_cr = 32
r_cr = 2.65
z_cr = Z_D + 9.30
for i in range(segs_cr):
    a0, a1 = math.pi * i / segs_cr, math.pi * (i + 1) / segs_cr
    c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
    vf0 = bm_cr.verts.new((0.0, CY - 0.05, z_cr))
    vf1 = bm_cr.verts.new((c0 * r_cr, CY - 0.05, z_cr + s0 * r_cr))
    vf2 = bm_cr.verts.new((c1 * r_cr, CY - 0.05, z_cr + s1 * r_cr))
    vb0 = bm_cr.verts.new((0.0, CY + 1.15, z_cr))
    vb1 = bm_cr.verts.new((c0 * r_cr, CY + 1.15, z_cr + s0 * r_cr))
    vb2 = bm_cr.verts.new((c1 * r_cr, CY + 1.15, z_cr + s1 * r_cr))
    bm_cr.faces.new((vf0, vf1, vf2))
    bm_cr.faces.new((vb0, vb2, vb1))
    bm_cr.faces.new((vf1, vb1, vb2, vf2))
bmesh.ops.recalc_face_normals(bm_cr, faces=bm_cr.faces)
lib.finalize("Console_ArchedCrest", bm_cr, (0, 0, 0), mats["console_gold"], col_prop, smooth=False, uv=0.45)

# Concentric 3D Circular Bronze Acoustic Resonator Dial at center (Z = Z_D + 8.85m!)
for r_d, dy_d, mat_d in ((1.75, 0.28, mats["console_gold"]), (1.35, 0.44, mats["console_body"]), (0.88, 0.58, mats["console_gold"]), (0.42, 0.72, mats["console_body"])):
    bm_dl = bmesh.new()
    bmesh.ops.create_cone(bm_dl, cap_ends=True, segments=32, radius1=r_d, radius2=r_d * 0.94, depth=0.22)
    lib.finalize(f"Console_Dial_{int(r_d*100)}", bm_dl, (0.0, CY - dy_d, Z_D + 8.85), mat_d, col_prop, smooth=True, rot=(math.pi * 0.5, 0, 0))
# Twin flanking circular bronze resonator medallions
for sgn in (-1, 1):
    bm_sd = bmesh.new()
    bmesh.ops.create_cone(bm_sd, cap_ends=True, segments=24, radius1=0.76, radius2=0.68, depth=0.34)
    lib.finalize(f"Console_SideDial_{sgn}", bm_sd, (sgn * 2.25, CY - 0.20, Z_D + 8.35), mats["console_gold"], col_prop, smooth=True, rot=(math.pi * 0.5, 0, 0))
# 5 Vertical Bronze Waveguide Pipes descending from the central dial into the tuning key deck!
for pi_x, p_r in ((-0.75, 0.14), (-0.38, 0.16), (0.0, 0.20), (0.38, 0.16), (0.75, 0.14)):
    bm_wp = bmesh.new()
    bmesh.ops.create_cone(bm_wp, cap_ends=True, segments=14, radius1=p_r, radius2=p_r, depth=5.2)
    lib.finalize("Console_WaveguidePipe", bm_wp, (pi_x, CY - 0.18, Z_D + 5.95), mats["console_gold"], col_prop, smooth=True)

# ==============================================================================
# 4. HERO 2: SIDE WALLS WITH CONTINUOUS RECESSED CONCAVE BRONZE ACOUSTIC TROUGHS (A-CHANNEL!)
#    + UPPER-TIER GALLERY ARCADES WITH HANGING BRONZE RESONATOR PLAQUES!
# ==============================================================================
def add_h09_trough_bay(side, y_start, y_end):
    """Build a massive lower-tier stone wall bay with a recessed half-cylindrical concave bronze acoustic trough!"""
    cx = side * HALL_HW
    cy = (y_start + y_end) * 0.5
    length = abs(y_end - y_start)
    hl = length * 0.5
    rot_z = math.radians(90.0) if side < 0 else math.radians(-90.0)
    root = bpy.data.objects.new(f"H09_TroughBay_{side}_{int(cy)}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    # Stone plinth below trough (Z = 0..1.65m) and carved stone wall above trough (Z = 4.95..8.4m)
    p(lib.add_bevel_box("Trough_Plinth", -hl, hl, -0.35, 3.2, 0.0, 1.65, mats["ashlar"], col_arch, 0.03))
    p(lib.add_bevel_box("Trough_UpperWall", -hl, hl, -0.35, 3.2, 4.95, 8.40, mats["ashlar"], col_arch, 0.03))
    # End stone piers framing the trough
    p(lib.add_bevel_box("Trough_EndL", -hl, -hl + 1.25, -0.55, 3.2, 0.0, 8.40, mats["relief_cold"], col_arch, 0.03))
    p(lib.add_bevel_box("Trough_EndR", hl - 1.25, hl, -0.55, 3.2, 0.0, 8.40, mats["relief_cold"], col_arch, 0.03))
    # Gilded carved bronze relief frieze directly above the trough!
    p(lib.add_bevel_box("Trough_GoldFrieze", -hl + 0.85, hl - 0.85, -0.52, -0.18, 5.05, 5.95, mats["console_gold"], col_prop, 0.02, uv=0.55))
    # Blind relieving stone arch molding above the frieze
    build_smooth_archivolt(f"Trough_BlindArch_{side}_{int(cy)}", 3.2, 3.72, 5.2, -0.58, -0.22, mats["relief_cold"], col_arch, parent=root, segs=24, uv=0.55)

    # CONCAVE HALF-CYLINDRICAL BRONZE ACOUSTIC RESONANCE TROUGH (R = 1.62m, Z_center = 3.30m!)
    bm_tr = bmesh.new()
    segs_t = 22
    r_tr = 1.62
    z_tr = 3.30
    u_a, u_b = -hl + 1.15, hl - 1.15
    for i in range(segs_t):
        a0 = -math.pi * 0.5 + math.pi * (i / segs_t)
        a1 = -math.pi * 0.5 + math.pi * ((i + 1) / segs_t)
        # Concave inward (+Y in local bay coords goes into wall!)
        y0, z0 = math.cos(a0) * r_tr, z_tr + math.sin(a0) * r_tr
        y1, z1 = math.cos(a1) * r_tr, z_tr + math.sin(a1) * r_tr
        v0 = bm_tr.verts.new((u_a, y0, z0))
        v1 = bm_tr.verts.new((u_b, y0, z0))
        v2 = bm_tr.verts.new((u_b, y1, z1))
        v3 = bm_tr.verts.new((u_a, y1, z1))
        bm_tr.faces.new((v0, v1, v2, v3))
    # End caps closing the concave bronze trough
    for u_end, flip in ((u_a, False), (u_b, True)):
        vc = bm_tr.verts.new((u_end, 0.0, z_tr))
        vring = [bm_tr.verts.new((u_end, math.cos(-math.pi * 0.5 + math.pi * (i / segs_t)) * r_tr, z_tr + math.sin(-math.pi * 0.5 + math.pi * (i / segs_t)) * r_tr)) for i in range(segs_t + 1)]
        for i in range(segs_t):
            bm_tr.faces.new((vc, vring[i + 1], vring[i]) if flip else (vc, vring[i], vring[i + 1]))
    bmesh.ops.recalc_face_normals(bm_tr, faces=bm_tr.faces)
    p(lib.finalize("AcousticTrough_BronzePipe", bm_tr, (0, 0, 0), mats["trough_bronze"], col_prop, smooth=True, uv=0.45))
    # Thick bronze outer rim framing the trough opening
    p(lib.add_bevel_box("Trough_RimT", u_a - 0.15, u_b + 0.15, -0.48, 0.10, z_tr + r_tr - 0.14, z_tr + r_tr + 0.16, mats["console_gold"], col_prop, 0.02))
    p(lib.add_bevel_box("Trough_RimB", u_a - 0.15, u_b + 0.15, -0.48, 0.10, z_tr - r_tr - 0.16, z_tr - r_tr + 0.14, mats["console_gold"], col_prop, 0.02))

# Two monumental trough bays per side separated by a recessed pier alcove where the midground brazier sits!
for side in (-1, 1):
    add_h09_trough_bay(side, -19.0, 2.0)
    # Recessed pier bay between front and rear trough
    lib.add_bevel_box(f"MidPierWall_{side}", side * HALL_HW - 0.6, side * HALL_HW + 0.6, 2.0, 9.5, 0.0, 8.4, mats["ashlar"], col_arch, 0.03)
    add_h09_trough_bay(side, 9.5, 31.0)
    lib.add_bevel_box(f"RearEndWall_{side}", side * HALL_HW - 0.6, side * HALL_HW + 0.6, 31.0, 37.5, 0.0, 8.4, mats["ashlar"], col_arch, 0.03)

# UPPER-TIER GALLERY ARCADES (Z = 8.4..16.2m) WITH HANGING BRONZE ACOUSTIC RESONATOR PLAQUES!
def add_h09_upper_bay(side, cy, width=10.2, depth=5.8):
    cx = side * HALL_HW
    rot_z = math.radians(90.0) if side < 0 else math.radians(-90.0)
    root = bpy.data.objects.new(f"H09_UpperBay_{side}_{int(cy)}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = width * 0.5
    ar = hw * 0.64
    z0 = 8.4
    h = 7.8
    z_spr = z0 + h - ar - 1.15
    p(lib.add_bevel_box("UPierL", -hw, -ar, -0.45, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
    p(lib.add_bevel_box("UPierR", ar, hw, -0.45, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
    p(lib.add_bevel_box("UPilL", -hw - 0.18, -ar - 0.18, -0.88, -0.28, z0, z0 + h - 0.45, mats["relief_cold"], col_arch, 0.028, uv=0.52))
    p(lib.add_bevel_box("UPilR", ar + 0.18, hw + 0.18, -0.88, -0.28, z0, z0 + h - 0.45, mats["relief_cold"], col_arch, 0.028, uv=0.52))
    build_smooth_arch_spandrel(f"USpandrel_{side}_{int(cy)}", hw, ar, z_spr, z0 + h - 0.42, -0.45, depth, mats["ashlar"], col_arch, parent=root, segs=24, uv=0.65)
    build_smooth_archivolt(f"UArchivolt_{side}_{int(cy)}", ar - 0.02, ar + 0.48, z_spr, -0.74, -0.26, mats["relief_cold"], col_arch, parent=root, segs=24, uv=0.52)
    p(lib.add_bevel_box("UCorniceB", -hw - 0.25, hw + 0.25, -1.18, 0.40, z0 - 0.52, z0 + 0.10, mats["relief_cold"], col_arch, 0.03))
    p(lib.add_bevel_box("UCorniceT", -hw - 0.25, hw + 0.25, -1.18, 0.40, z0 + h - 0.52, z0 + h + 0.10, mats["relief_cold"], col_arch, 0.03))
    p(lib.add_bevel_box("UBackWall", -hw - 0.2, hw + 0.2, depth - 0.4, depth + 0.4, z0, z0 + h, mats["ceiling"], col_arch, 0.0))
    p(lib.add_bevel_box("UFloor", -hw, hw, -0.4, depth, z0 - 0.24, z0, mats["ashlar"], col_arch, 0.0))
    # Stone balustrade
    p(lib.add_bevel_box("URail_Base", -ar - 0.06, ar + 0.06, -0.46, 0.10, z0, z0 + 0.26, mats["relief_cold"], col_arch, 0.02))
    p(lib.add_bevel_box("URail_Top", -ar - 0.10, ar + 0.10, -0.52, 0.14, z0 + 1.25, z0 + 1.50, mats["relief_cold"], col_arch, 0.025))
    for bi in range(9):
        bu = -ar + 0.25 + bi * ((2 * ar - 0.50) / 8.0)
        p(lib.add_bevel_box("URail_Bal", bu - 0.08, bu + 0.08, -0.34, -0.02, z0 + 0.26, z0 + 1.25, mats["ashlar"], col_arch, 0.012))
    # HANGING BRONZE ACOUSTIC RESONATOR PLAQUE suspended inside the center of each upper gallery arch!
    p(lib.add_bevel_box("Gallery_BronzePlaque", -1.15, 1.15, 0.45, 0.65, z0 + 2.35, z0 + 5.10, mats["plaque_bronze"], col_prop, 0.025, uv=0.55))
    for rx in (-0.85, 0.85):
        p(lib.add_bevel_box("Gallery_PlaqueRod", rx - 0.05, rx + 0.05, 0.50, 0.60, z0 + 5.10, z0 + 6.90, mats["console_gold"], col_prop, 0.0))

for by in (-14.0, -3.8, 6.4, 16.6, 26.8, 34.0):
    add_h09_upper_bay(-1, by)
    add_h09_upper_bay(+1, by)

# ==============================================================================
# 5. SOARING 34m STONE BARREL VAULT + RIBS + 3 PAIRS (6 TOTAL!) OF RECESSED CYAN SKYLIGHTS!
# ==============================================================================
Z_VAULT_SPR = 16.2
R_VAULT = 17.8

bm_v = bmesh.new()
n_arc = 44
n_y = 40
y_min, y_max = -22.5, 37.5
for j in range(n_y):
    y0 = y_min + (y_max - y_min) * (j / n_y)
    y1 = y_min + (y_max - y_min) * ((j + 1) / n_y)
    ym = (y0 + y1) * 0.5
    for i in range(n_arc):
        a0, a1 = math.pi * (i / n_arc), math.pi * ((i + 1) / n_arc)
        am = (a0 + a1) * 0.5
        is_sky_angle = (math.radians(30) < am < math.radians(44)) or (math.radians(136) < am < math.radians(150))
        is_sky_y = (9.2 < ym < 13.8) or (18.2 < ym < 22.8) or (26.7 < ym < 31.3)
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
lib.finalize("H09_BarrelVault", bm_v, (0, 0, 0), mats["ashlar"], col_arch, smooth=False, uv=0.68)

for ry in (-19.0, -7.5, 4.5, 16.0, 24.8, 33.6):
    build_smooth_archivolt(f"VaultRib_{int(ry)}", R_VAULT - 1.05, R_VAULT + 0.18, Z_VAULT_SPR, ry - 0.65, ry + 0.65, mats["ashlar"], col_arch, segs=44, uv=0.68)

# 6 RECESSED STONE-SHAFT CYAN SKYLIGHTS (ALL 3 PAIRS wide on vault haunches matching concept art!)
for sgn in (-1, 1):
    ang_s = math.radians(37.0) if sgn > 0 else math.radians(143.0)
    rot_sk = (0, (math.pi * 0.5 - ang_s), 0)
    for sy_c in (11.5, 20.5, 29.0):
        wx_c = math.cos(ang_s) * (R_VAULT + 0.85)
        wz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 0.85)
        bm_w = bmesh.new()
        for dx_w, dy_w, sx_w, sy_w in ((-2.30, 0.0, 0.42, 5.0), (2.30, 0.0, 0.42, 5.0), (0.0, -2.45, 4.9, 0.42), (0.0, 2.45, 4.9, 0.42)):
            bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((dx_w, dy_w, 0.0)) @ Matrix.Diagonal((sx_w, sy_w, 2.0, 1.0)))
        lib.finalize(f"SkylightShaft_{sgn}_{int(sy_c)}", bm_w, (wx_c, sy_c, wz_c), mats["ashlar"], col_arch, rot=rot_sk)
        sx_c = math.cos(ang_s) * (R_VAULT + 1.65)
        sz_c = Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT + 1.65)
        bm_sk = bmesh.new()
        bmesh.ops.create_cube(bm_sk, size=1.0, matrix=Matrix.Diagonal((4.6, 4.9, 0.25, 1.0)))
        lib.finalize("Vault_SkylightGlow", bm_sk, (sx_c, sy_c, sz_c), mats["skylight"], col_arch, rot=rot_sk)
        ld_sk = bpy.data.lights.new(f"VaultSkySpot_{sgn}_{int(sy_c)}", type='SPOT')
        ld_sk.energy = 280000.0
        ld_sk.color = (0.48, 0.84, 0.98)
        ld_sk.spot_size = math.radians(52.0)
        ld_sk.spot_blend = 0.82
        ld_sk.shadow_soft_size = 2.8
        lo_sk = bpy.data.objects.new(ld_sk.name, ld_sk)
        lo_sk.location = (math.cos(ang_s) * (R_VAULT - 0.4), sy_c, Z_VAULT_SPR + math.sin(ang_s) * (R_VAULT - 0.4))
        target_pt = Vector((0.0, sy_c + 4.5, 6.5 if sy_c > 10 else 2.0))
        lo_sk.rotation_euler = (target_pt - Vector(lo_sk.location)).to_track_quat('-Z', 'Y').to_euler()
        col_lgt.objects.link(lo_sk)

# Subtle natural cool bounce so the deep blue-slate stone vault reads richly without washing out!
ld_vf = bpy.data.lights.new("VaultCoolBounce", type='POINT')
ld_vf.energy = 20000.0
ld_vf.color = (0.48, 0.68, 0.78)
ld_vf.shadow_soft_size = 6.5
lo_vf = bpy.data.objects.new(ld_vf.name, ld_vf)
lo_vf.location = (0.0, 6.0, 22.0)
lo_vf.visible_volume_scatter = False
lo_vf.visible_glossy = False
col_lgt.objects.link(lo_vf)

# Subtle warm rim key on the Central Bronze Acoustic Console (preserving dark verdigris relief without overexposure!)
ld_ck = bpy.data.lights.new("ConsoleHeroRimKey", type='SPOT')
ld_ck.energy = 18000.0
ld_ck.color = (1.0, 0.88, 0.65)
ld_ck.spot_size = math.radians(48.0)
ld_ck.spot_blend = 0.82
ld_ck.shadow_soft_size = 2.2
lo_ck = bpy.data.objects.new(ld_ck.name, ld_ck)
lo_ck.location = (0.0, 2.5, 14.5)
lo_ck.rotation_euler = (Vector((0.0, CY, 7.5)) - Vector(lo_ck.location)).to_track_quat('-Z', 'Y').to_euler()
lo_ck.visible_volume_scatter = False
col_lgt.objects.link(lo_ck)

lib.add_bevel_box("SouthWall_Back", -20.0, 20.0, -24.0, -22.5, 0.0, 36.0, mats["ashlar"], col_arch, 0.0)

# ==============================================================================
# 6. FIVE TRIPOD DING BRAZIERS + REAR-RIGHT BARREL CLUSTER + FRACTURED RUBBLE
# ==============================================================================
lib.add_hero_brazier(12.2, -10.5, 0.0, mats, col_prop, col_lgt, scale=0.92, energy=2600.0)
lib.add_hero_brazier(-12.6, 5.5, 0.0, mats, col_prop, col_lgt, scale=0.88, energy=2800.0)
lib.add_hero_brazier(12.6, 5.5, 0.0, mats, col_prop, col_lgt, scale=0.88, energy=2800.0)
lib.add_hero_brazier(-12.2, 26.5, 0.0, mats, col_prop, col_lgt, scale=0.78, energy=2400.0)
lib.add_hero_brazier(12.2, 26.5, 0.0, mats, col_prop, col_lgt, scale=0.78, energy=2400.0)
for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

# Small cluster of wooden/bronze acoustic storage barrels in rear-right corner (matches concept art!)
for bx, by, bh, br in ((13.8, 22.5, 1.65, 0.62), (14.8, 23.8, 1.65, 0.62), (14.2, 23.2, 1.45, 0.56)):
    bm_br = bmesh.new()
    bmesh.ops.create_cone(bm_br, cap_ends=True, segments=18, radius1=br, radius2=br * 0.94, depth=bh)
    lib.finalize("RearAcousticBarrel", bm_br, (bx, by, bh * 0.5 + (1.65 if bh < 1.5 else 0.0)), mats["barrel_wood"], col_prop, smooth=True)

def add_organic_rubble(cx, cy, count=22, spread=4.5, seed=7):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.85, spread * 0.85)
        sx, sy, sz = rng.uniform(0.16, 0.65), rng.uniform(0.12, 0.44), rng.uniform(0.08, 0.24)
        m = (Matrix.Translation((rx, ry, sz * 0.42))
             @ Matrix.Rotation(rng.uniform(-0.45, 0.45), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.45, 0.45), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.65, matrix=m)
        for v in ret['verts']:
            v.co.x += rng.uniform(-0.05, 0.05)
            v.co.y += rng.uniform(-0.05, 0.05)
            v.co.z += rng.uniform(-0.03, 0.03)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(f"RubblePile_{seed}", bm, (0, 0, 0), mats["ashlar"], col_prop, smooth=False, uv=0.65)

add_organic_rubble(-5.2, 3.2, count=24, spread=4.5, seed=901)
add_organic_rubble(5.6, 2.2, count=20, spread=4.2, seed=902)

# ==============================================================================
# 7. ATMOSPHERIC CYAN MIST + CINEMA CAMERA (AgX HIGH CONTRAST!)
# ==============================================================================
bm_m = bmesh.new()
bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((32.0, 26.0, 26.0, 1.0)))
lib.finalize("Vol_AcousticMist", bm_m, (0.0, 18.0, 14.5), mats["mist_cloud"], col_lgt)

world = bpy.data.worlds.new("H09_v28_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.009, 0.024, 0.038, 1.0)
wbg.inputs["Strength"].default_value = 0.11
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.44, 0.85, 0.98, 1.0)
wvol.inputs["Density"].default_value = 0.0019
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
print(f"V28_H09_DEVICE={scene.cycles.device}", flush=True)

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

cam_d = bpy.data.cameras.new("H09_HeroCam")
cam_d.lens = 17.6
cam_d.clip_end = 500.0
cam_d.dof.use_dof = True
cam_d.dof.focus_distance = 34.0
cam_d.dof.aperture_fstop = 5.0
cam_o = bpy.data.objects.new("H09_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((0.0, -19.5, 2.25))
cam_o.rotation_euler = (Vector((0.0, 16.0, 10.6)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V28_H09_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"V28_H09_DONE: {OUT_RENDER}", flush=True)
