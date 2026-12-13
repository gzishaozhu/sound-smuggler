# -*- coding: utf-8 -*-
"""
QI-01 v41.0 TRUE 1-TO-1 AAA BUILD — H18_E4 24米深东配重石闸升降井
Exact architectural & hero match to H18_E4_24米深东配重石闸升降井.jpg:
  - Monumental 24m-deep square vertical Qin stone counterweight shaft with central deep abyss pit
  - Multi-tier symmetrical stone staircases, carved Qin balustrades & semicircular arched gallery portals
    wrapping around all 4 walls (foreground descending flights + mid landings + lower/upper side arches
    + dramatic symmetrical far-back V-staircase climbing to high central portal!)
  - 4 colossal flanged oxidized verdigris-copper vertical conduit columns flanking foreground left & right
  - Signature Hero: Twin Massive Carved Qin-Relief Stone Counterweight Monolith Blocks wrapped in heavy
    riveted antique-bronze iron straps, suspended over the abyss by 4 real 3D hollow iron chains looping
    up through Twin Giant Spoked Antique-Gold Bronze Pulley Sheave Wheels & Clevis Housings!
  - Blazing icy-cyan overhead vertical shaft daylight & volumetric mist contrasting against 8 warm fire
    braziers with rising wispy smoke & scattered dark stone rubble on the landings!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H18_E4_24米深东配重石闸升降井_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H18_E4_24米深东配重石闸升降井_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H18_ShaftAndStairs")
col_prop = bpy.data.collections.new("02_H18_CounterweightsPulleys")
col_lgt  = bpy.data.collections.new("03_H18_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.30, val=0.22,
                  tint_col=(0.36, 0.60, 0.72, 1.0), bump_str=0.78):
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
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 2.2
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


def make_2k_relief_stone(name, relief_png="qin_relief_height.png", uv_scale=0.62, val=0.25):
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
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = (0.46, 0.62, 0.70, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.34, 0.40, 0.44, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(img_h.outputs["Color"], cr.inputs["Fac"])
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = 'RGBA'; mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.90; nt.links.new(tint.outputs[2], mix_r.inputs[6]); nt.links.new(cr.outputs["Color"], mix_r.inputs[7])
    nt.links.new(mix_r.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.44; rm.inputs["To Max"].default_value = 0.84
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.78
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.65; bp.inputs["Distance"].default_value = 0.048
    nt.links.new(img_h.outputs["Color"], bp.inputs["Height"]); nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.65, val=0.42, sat=0.65,
                  tint_col=(0.24, 0.82, 0.72, 1.0), metal=0.84, rough_min=0.26, rough_max=0.64, bump_str=0.68):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal; bsdf.inputs["Specular IOR Level"].default_value = 0.54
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


# Instantiate Material Palette
m_shaft_stone  = make_2k_stone("H18_ShaftStone", "old_stone_wall", uv_scale=0.28, val=0.22, tint_col=(0.36, 0.62, 0.74, 1.0), bump_str=0.72)
m_stair_stone  = make_2k_stone("H18_StairStone", "monastery_stone_floor", uv_scale=0.38, val=0.18, tint_col=(0.38, 0.58, 0.66, 1.0), bump_str=0.82)
m_dark_portal  = make_2k_stone("H18_DarkPortal", "old_stone_wall", uv_scale=0.34, val=0.04, tint_col=(0.24, 0.38, 0.46, 1.0), bump_str=0.50)
m_cw_relief    = make_2k_relief_stone("H18_CounterweightRelief", "qin_relief_height.png", uv_scale=0.72, val=0.28)
m_rubble       = make_2k_stone("H18_DarkRubble", "rock_face_03", uv_scale=0.75, val=0.08, tint_col=(0.36, 0.48, 0.52, 1.0), bump_str=1.05)

m_copper_col   = make_2k_metal("H18_VerdigrisCopperCol", "green_metal_rust", uv_scale=0.55, val=0.44, sat=0.72, tint_col=(0.22, 0.84, 0.70, 1.0), metal=0.80)
m_pulley_gold  = make_2k_metal("H18_PulleyGoldBronze", "metal_plate_02", uv_scale=1.15, val=0.56, sat=0.62, tint_col=(0.90, 0.70, 0.28, 1.0), metal=0.90, rough_min=0.22, rough_max=0.48)
m_strap_bronze = make_2k_metal("H18_StrapAntiqueBronze", "metal_plate_02", uv_scale=1.25, val=0.38, sat=0.56, tint_col=(0.76, 0.50, 0.20, 1.0), metal=0.86, rough_min=0.28, rough_max=0.58)
m_chain_iron   = make_2k_metal("H18_ForgedChainIron", "rust_coarse_01", uv_scale=1.40, val=0.14, sat=0.36, tint_col=(0.46, 0.40, 0.34, 1.0), metal=0.84)

m_fire_core    = make_translucent_flame_mat("H18_FireCore",  (1.0, 0.76, 0.22, 1.0), (1.0, 0.30, 0.02, 1.0), 14.0)
m_fire_outer   = make_translucent_flame_mat("H18_FireOuter", (1.0, 0.38, 0.04, 1.0), (0.85, 0.10, 0.01, 1.0), 10.0)
m_smoke        = make_vol_plume_mat("H18_Smoke", (0.66, 0.72, 0.76, 1.0), density_max=0.26)


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def box_uv(mesh, scale=0.35):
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


def finish_bm(bm, name, mat, col, smooth=False, uv_scale=0.35, auto_uv=True):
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


def add_hollow_chain_link(bm, center, major_r=0.12, minor_r=0.06, wire_r=0.022, rot_z=0.0):
    rot_m = Matrix.Rotation(rot_z, 3, 'Z'); c = Vector(center); rings = []
    for i in range(14):
        u = math.tau*i/14; cu, su = math.cos(u), math.sin(u)
        lp = Vector((minor_r*cu, 0, major_r*su)); nr = Vector((major_r*cu, 0, minor_r*su)).normalized()
        bn = Vector((0, 1, 0)); ring = []
        for j in range(7):
            v = math.tau*j/7
            ring.append(bm.verts.new(c + rot_m @ (lp + nr*(wire_r*math.cos(v)) + bn*(wire_r*math.sin(v)))))
        rings.append(ring)
    for i in range(14):
        ni = (i+1)%14
        for j in range(7):
            nj = (j+1)%7; bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))


def add_stair_flight(bm_st, bm_bal, p_start, p_end, width, n_steps=12, bal_side=0, solid_base=True):
    """Build a crisp 3D stepped stone staircase flight from p_start (bottom/top) to p_end with optional carved stone parapet."""
    v0 = Vector(p_start); v1 = Vector(p_end)
    dv = v1 - v0; horiz = Vector((dv.x, dv.y, 0.0))
    hl = horiz.length
    if hl < 1e-4: return
    fwd = horiz.normalized()
    right = Vector((fwd.y, -fwd.x, 0.0))  # Right normal in XY
    step_d = hl / n_steps
    step_h = dv.z / n_steps
    ang_z = math.atan2(fwd.y, fwd.x)

    for i in range(n_steps):
        t = (i + 0.5) / n_steps
        cx = v0.x + dv.x * t
        cy = v0.y + dv.y * t
        z_top = v0.z + step_h * (i + 1) if step_h > 0 else v0.z + step_h * i
        z_bot = min(v0.z, v1.z) - 0.65 if solid_base else z_top - 0.55
        h_box = max(0.25, z_top - z_bot)
        vv = add_bevel_box(bm_st, (0, 0, 0), (step_d + 0.06, width, h_box), bevel=0.018)
        bmesh.ops.rotate(bm_st, cent=(0, 0, 0), matrix=Matrix.Rotation(ang_z, 3, 'Z'), verts=vv)
        bmesh.ops.translate(bm_st, vec=(cx, cy, z_bot + h_box * 0.5), verts=vv)

    # Sloped carved stone parapet wall along requested side (+1 = right, -1 = left)
    if bal_side != 0:
        off = right * (bal_side * (width * 0.5 - 0.16))
        pA = v0 + off + Vector((0, 0, 0.52))
        pB = v1 + off + Vector((0, 0, 0.52))
        # Continuous sloped handrail + parapet body
        add_cyl_between(bm_bal, pA + Vector((0, 0, 0.55)), pB + Vector((0, 0, 0.55)), 0.18, 0.18, 8)
        for bi in range(n_steps):
            t = (bi + 0.5) / n_steps
            bp = v0.lerp(v1, t) + off
            vv = add_bevel_box(bm_bal, (0, 0, 0), (step_d + 0.08, 0.28, 1.05), bevel=0.02)
            bmesh.ops.rotate(bm_bal, cent=(0, 0, 0), matrix=Matrix.Rotation(ang_z, 3, 'Z'), verts=vv)
            bmesh.ops.translate(bm_bal, vec=(bp.x, bp.y, bp.z + 0.45), verts=vv)


def add_arched_portal_frame(bm_w, bm_d, center_xy, z_floor, facing_axis, w_open=3.2, h_spring=2.8, depth=2.4):
    """Add a classical recessed stone semicircular arched portal framed by pilasters & cornice."""
    cx, cy = center_xy; r = w_open * 0.5
    # facing_axis: 'Y-' (on back wall facing camera), 'X+' (on left wall facing +X), 'X-' (on right wall facing -X)
    def to_world(u, d, z):
        if facing_axis == 'Y-': return Vector((cx + u, cy + d, z_floor + z))
        elif facing_axis == 'X+': return Vector((cx - d, cy + u, z_floor + z))
        else: return Vector((cx + d, cy - u, z_floor + z))

    # Flanking pilasters + entablature lintel
    for su in (-1, 1):
        p_pil = to_world(su * (r + 0.48), -0.18, (h_spring + r + 0.55) * 0.5)
        sz_pil = (0.96, 0.55, h_spring + r + 0.55) if facing_axis == 'Y-' else (0.55, 0.96, h_spring + r + 0.55)
        add_bevel_box(bm_w, p_pil, sz_pil, bevel=0.03)
    p_top = to_world(0.0, -0.24, h_spring + r + 0.72)
    sz_top = (w_open + 2.3, 0.72, 0.48) if facing_axis == 'Y-' else (0.72, w_open + 2.3, 0.48)
    add_bevel_box(bm_w, p_top, sz_top, bevel=0.035)

    # Molded semicircular archivolt ring
    for k in range(18):
        a0 = math.pi*k/18; a1 = math.pi*(k+1)/18
        add_cyl_between(bm_w, to_world(r*math.cos(a0), -0.16, h_spring+r*math.sin(a0)),
                        to_world(r*math.cos(a1), -0.16, h_spring+r*math.sin(a1)), 0.22, 0.22, 8)
    # Dark shadowed recessed doorway backing plane (so portal reads as deep tunnel into mountain!)
    p_bk = to_world(0.0, 0.22, (h_spring + r) * 0.5)
    sz_bk = (w_open + 0.2, 0.35, h_spring + r + 0.1) if facing_axis == 'Y-' else (0.35, w_open + 0.2, h_spring + r + 0.1)
    add_bevel_box(bm_d, p_bk, sz_bk, bevel=0.0)


# ==============================================================================
# 1. DEEP VERTICAL 24M STONE SHAFT ENCLOSURE + ABYSS PIT + MULTI-LEVEL STAIRS!
# ==============================================================================
SHAFT_W = 9.4   # Interior shaft walls at X = ±9.4m
Y_FRONT = -7.5
Y_BACK  = 14.5

bm_walls = bmesh.new()
bm_dark  = bmesh.new()
bm_stair = bmesh.new()
bm_bal   = bmesh.new()

# Outer 4 colossal shaft masonry walls rising from Z = -12m (deep abyss!) up to Z = +24m!
add_bevel_box(bm_walls, ( 0.0, Y_BACK + 0.65, 6.0), (SHAFT_W*2.2, 1.3, 36.0), bevel=0.0)   # Back wall
add_bevel_box(bm_walls, ( 0.0, Y_FRONT - 0.65, 6.0), (SHAFT_W*2.2, 1.3, 36.0), bevel=0.0)  # Front closure behind cam
for sx in (-1, 1):
    add_bevel_box(bm_walls, (sx*(SHAFT_W + 0.65), 0.5*(Y_FRONT+Y_BACK), 6.0), (1.3, Y_BACK-Y_FRONT+2.0, 36.0), bevel=0.0)
    # Vertical architectural wall pilasters dividing shaft bays!
    for py in (-1.5, 4.5, 10.5):
        add_bevel_box(bm_walls, (sx*(SHAFT_W - 0.35), py, 6.0), (0.95, 1.45, 34.0), bevel=0.04)
# Back wall flanking pilasters
for px in (-4.8, 4.8):
    add_bevel_box(bm_walls, (px, Y_BACK - 0.35, 6.0), (1.45, 0.95, 34.0), bevel=0.04)

# Deep Central Abyss Pit Walls (X = -4.2..+4.2, Y = -2.2..+8.2, dropping down to Z = -12m!)
# Lower abyss pit dark floor & lower sub-shaft archways visible down in the pit!
add_bevel_box(bm_dark, (0.0, 3.0, -10.5), (14.0, 16.0, 0.8), bevel=0.0)
# Lower pit walkway shelf at Z = -2.8m around the central abyss opening
for sx in (-1, 1):
    add_bevel_box(bm_stair, (sx * 6.4, 4.5, -3.1), (5.8, 12.0, 0.65), bevel=0.03)
add_bevel_box(bm_stair, (0.0, 10.5, -3.1), (18.8, 7.6, 0.65), bevel=0.03)
# Pit drop edge parapets & lower arched portal down in abyss!
add_arched_portal_frame(bm_walls, bm_dark, (3.2, 6.8), -7.2, 'Y-', w_open=2.6, h_spring=2.2)

# --- FOREGROUND LEFT & RIGHT DESCENDING GRAND STAIRCASES (0-32% X & 68-100% X!) ---
for sx in (-1, 1):
    # Foreground outer landing terrace (Z = +1.35m) at Y = -3.8..+0.8, |X| = 4.6..9.4
    add_bevel_box(bm_stair, (sx * 7.0, -1.5, 0.65), (5.0, 5.2, 1.40), bevel=0.035)
    # 1) Foreground wide staircase descending INWARD toward camera/pit front (from X=±7.5 down toward center-front!)
    add_stair_flight(bm_stair, bm_bal, (sx*8.8, -3.5, 1.35), (sx*3.6, -3.5, -0.45), width=3.8, n_steps=11, bal_side=-sx)
    # 2) Side wide staircase climbing BACK along side wall from fore landing (Y=+0.8, Z=1.35) up to mid landing (Y=+6.8, Z=3.85)!
    add_stair_flight(bm_stair, bm_bal, (sx*7.4, 0.6, 1.35), (sx*7.4, 6.2, 3.85), width=3.4, n_steps=12, bal_side=sx)
    # 3) Mid-Level Landing Terrace (Z = +3.85m) at Y = 6.2..11.2, |X| = 4.4..9.4 + Carved Balustrade overlooking Abyss!
    add_bevel_box(bm_stair, (sx * 6.8, 8.8, 3.45), (5.2, 5.6, 0.85), bevel=0.035)
    add_bevel_box(bm_bal,   (sx * 4.35, 8.8, 4.35), (0.34, 5.2, 0.96), bevel=0.025)
    # 4) Lower Side Gallery Arch Portal tucked beneath mid landing (Z = -2.8m) & Upper Side Arch Portal at mid landing (Z = +3.85m)!
    add_arched_portal_frame(bm_walls, bm_dark, (sx*5.4, 9.6), -2.8, 'Y-', w_open=2.6, h_spring=2.4)
    add_arched_portal_frame(bm_walls, bm_dark, (sx*5.8, 13.8), 3.85, 'Y-', w_open=3.0, h_spring=2.6)
    # 5) Symmetrical Dramatic Far Back-Wall V-Staircase climbing INWARD from mid landings (X=±5.0, Z=3.85) up to high center terrace (X=0, Z=6.85)!
    add_stair_flight(bm_stair, bm_bal, (sx*5.0, 11.4, 3.85), (sx*0.4, 11.4, 6.85), width=2.4, n_steps=12, bal_side=sx)

# High Center Back-Wall Terrace (Z = +6.85m, solid masonry base closing center seam!) + High Central Arched Portal!
add_bevel_box(bm_stair, (0.0, 12.6, 3.25), (4.6, 3.6, 7.25), bevel=0.03)
add_bevel_box(bm_bal,   (0.0, 10.9, 7.35), (4.2, 0.34, 0.96), bevel=0.025)
add_arched_portal_frame(bm_walls, bm_dark, (0.0, Y_BACK - 0.1), 6.85, 'Y-', w_open=2.8, h_spring=2.6)

# Lower Diagonal Pit Staircase visible down inside the abyss left (exact reference detail!)
add_stair_flight(bm_stair, bm_bal, (-3.6, 3.2, -2.8), (-0.4, 6.4, -0.4), width=2.2, n_steps=10, bal_side=-1)
# Deep pit inner rim balustrade ledge
add_bevel_box(bm_stair, (0.0, 4.6, -2.95), (9.8, 0.85, 0.45), bevel=0.025)

finish_bm(bm_walls, "H18_ShaftWallsAndPortals", m_shaft_stone, col_arch, smooth=False, uv_scale=0.28)
finish_bm(bm_dark,  "H18_AbyssAndDarkPortals",  m_dark_portal, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_stair, "H18_MultiLevelStairs",     m_stair_stone, col_arch, smooth=False, uv_scale=0.36)
finish_bm(bm_bal,   "H18_StairBalustrades",     m_shaft_stone, col_arch, smooth=False, uv_scale=0.40)


# ==============================================================================
# 2. FOUR COLOSSAL VERTICAL FLANGED VERDIGRIS-COPPER CONDUIT COLUMNS (FORE L/R!)
# ==============================================================================
bm_pipes  = bmesh.new()
bm_flange = bmesh.new()
for sx in (-1, 1):
    for py, pr in ((-1.8, 0.56), (1.4, 0.44)):
        px = sx * (SHAFT_W - 0.72)
        add_cyl_between(bm_pipes, (px, py, 0.8), (px, py, 20.0), pr, pr, 26)
        for fz in (3.2, 6.8, 10.4, 14.0):
            add_cyl_between(bm_flange, (px, py, fz-0.12), (px, py, fz+0.12), pr*1.20, pr*1.20, 26)

finish_bm(bm_pipes,  "H18_CopperConduitCols", m_copper_col,   col_prop, smooth=True, uv_scale=0.42)
finish_bm(bm_flange, "H18_PipeFlangeRings",   m_strap_bronze, col_prop, smooth=True, uv_scale=0.80)


# ==============================================================================
# 3. SIGNATURE HERO — TWIN CARVED STONE COUNTERWEIGHTS + GIANT BRONZE PULLEYS!
# ==============================================================================
bm_cw_stone = bmesh.new()
bm_cw_strap = bmesh.new()
bm_pulleys  = bmesh.new()
bm_chains   = bmesh.new()

def build_counterweight_and_pulley(cx, cy, z_block, z_pulley, rot_z=0.0):
    """Massive Qin relief stone counterweight block wrapped in riveted bronze straps + giant spoked pulley wheel!"""
    W, D, H = 2.05, 2.05, 2.85
    rot_m = Matrix.Rotation(rot_z, 3, 'Z')
    c_blk = Vector((cx, cy, z_block))

    # 1. Massive beveled carved Qin relief stone monolith block!
    vv = add_bevel_box(bm_cw_stone, (0, 0, 0), (W, D, H), bevel=0.10)
    bmesh.ops.rotate(bm_cw_stone, cent=(0, 0, 0), matrix=rot_m, verts=vv)
    bmesh.ops.translate(bm_cw_stone, vec=c_blk, verts=vv)

    # 2. Heavy Riveted Antique-Bronze Cross-Straps wrapping around ALL 6 faces of stone block!
    # Vertical cross bands (along X & Y) + horizontal upper/lower girth bands!
    strap_specs = [
        ((0, 0, 0), (W + 0.14, 0.34, H + 0.14)),
        ((0, 0, 0), (0.34, D + 0.14, H + 0.14)),
        ((0, 0,  H*0.28), (W + 0.16, D + 0.16, 0.30)),
        ((0, 0, -H*0.28), (W + 0.16, D + 0.16, 0.30)),
    ]
    for loc_s, dim_s in strap_specs:
        vs = add_bevel_box(bm_cw_strap, loc_s, dim_s, bevel=0.025)
        bmesh.ops.rotate(bm_cw_strap, cent=(0, 0, 0), matrix=rot_m, verts=vs)
        bmesh.ops.translate(bm_cw_strap, vec=c_blk, verts=vs)

    # 3D Bronze Rivets studding the straps!
    for sz_r in (-H*0.28, H*0.28):
        for sx_r in (-0.82, -0.48, 0.48, 0.82):
            for sy_s in (-1, 1):
                p_rv = c_blk + rot_m @ Vector((sx_r, sy_s*(D*0.5 + 0.09), sz_r))
                ret = bmesh.ops.create_icosphere(bm_cw_strap, subdivisions=1, radius=0.048)
                bmesh.ops.translate(bm_cw_strap, vec=p_rv, verts=ret["verts"])
                p_rv2 = c_blk + rot_m @ Vector((sy_s*(W*0.5 + 0.09), sx_r, sz_r))
                ret2 = bmesh.ops.create_icosphere(bm_cw_strap, subdivisions=1, radius=0.048)
                bmesh.ops.translate(bm_cw_strap, vec=p_rv2, verts=ret2["verts"])

    # Heavy Bronze Top Lifting Clevis Shackles on top of counterweight block!
    lug_off = 0.72
    for su in (-1, 1):
        lp = c_blk + rot_m @ Vector((su * lug_off, 0.0, H*0.5 + 0.22))
        add_bevel_box(bm_cw_strap, lp, (0.28, 0.36, 0.42), bevel=0.03)

    # 3. GIANT SPOKED ANTIQUE-GOLD BRONZE PULLEY WHEEL & CLEVIS HOUSING ABOVE BLOCK!
    c_pul = Vector((cx, cy, z_pulley))
    PR = 0.96  # Big bold dramatic pulley wheel radius!
    # Outer grooved pulley rim (smooth continuous swept rings without segment caps!)
    segs = 36
    for off_y, tr_r, pr_r in ((-0.16, 0.11, PR), (0.16, 0.11, PR), (0.0, 0.14, PR - 0.14)):
        for k in range(segs):
            a0 = math.tau*k/segs; a1 = math.tau*(k+1)/segs
            p0 = c_pul + rot_m @ Vector((pr_r*math.cos(a0), off_y, pr_r*math.sin(a0)))
            p1 = c_pul + rot_m @ Vector((pr_r*math.cos(a1), off_y, pr_r*math.sin(a1)))
            add_cyl_between(bm_pulleys, p0, p1, tr_r, tr_r, 8, cap=False)
    # Center axle hub + 6 radial pulley spokes!
    add_cyl_between(bm_pulleys, c_pul + rot_m @ Vector((0, -0.44, 0)), c_pul + rot_m @ Vector((0, 0.44, 0)), 0.26, 0.26, 18)
    for sp in range(6):
        a = math.tau*sp/6
        add_cyl_between(bm_pulleys, c_pul, c_pul + rot_m @ Vector((PR*0.92*math.cos(a), 0, PR*0.92*math.sin(a))), 0.085, 0.075, 8)

    # Heavy Ornate Bronze Pulley Clevis Yoke / Strap Housing rising from axle to upper suspension chain!
    for oy in (-0.36, 0.36):
        vy = add_bevel_box(bm_pulleys, (0, oy, 0.85), (0.68, 0.16, 1.95), bevel=0.03)
        bmesh.ops.rotate(bm_pulleys, cent=(0, 0, 0), matrix=rot_m, verts=vy)
        bmesh.ops.translate(bm_pulleys, vec=c_pul, verts=vy)
    vt = add_bevel_box(bm_pulleys, (0, 0, 1.88), (0.76, 0.88, 0.34), bevel=0.035)
    bmesh.ops.rotate(bm_pulleys, cent=(0, 0, 0), matrix=rot_m, verts=vt)
    bmesh.ops.translate(bm_pulleys, vec=c_pul, verts=vt)

    # 4. Real 3D Hollow Forged-Iron Chains connecting Block -> Pulley Rim -> Upper Shaft Ceiling!
    for su in (-1, 1):
        p_bot = c_blk + rot_m @ Vector((su * lug_off, 0.0, H*0.5 + 0.35))
        p_top = c_pul + rot_m @ Vector((su * (PR - 0.05), 0.0, 0.0))
        n_links = int((p_top.z - p_bot.z) / 0.19)
        for li in range(n_links):
            pt = p_bot.lerp(p_top, li / max(1, n_links))
            add_hollow_chain_link(bm_chains, pt, rot_z=rot_z + (math.pi*0.5 if li%2 else 0.0))
    # Upper suspension chain from pulley housing top up into bright skylight mist (Z = z_pulley+2.1 .. 21.0)!
    zc = z_pulley + 2.15; idx = 0
    while zc < 20.5:
        add_hollow_chain_link(bm_chains, (cx, cy, zc), major_r=0.14, minor_r=0.072, wire_r=0.026, rot_z=rot_z + (math.pi*0.5 if idx%2 else 0.0))
        zc += 0.21; idx += 1

# Twin Staggered Monumental Counterweights & Giant Pulleys (cleanly framed in vertical center!)
build_counterweight_and_pulley(-1.48, 4.65, z_block=2.45, z_pulley=9.15, rot_z=math.radians(24))
build_counterweight_and_pulley( 1.05, 2.55, z_block=2.15, z_pulley=8.85, rot_z=math.radians(-22))

finish_bm(bm_cw_stone, "H18_CounterweightCarvedBlocks", m_cw_relief,    col_prop, smooth=False, uv_scale=0.58)
finish_bm(bm_cw_strap, "H18_CounterweightBronzeStraps", m_strap_bronze, col_prop, smooth=False, uv_scale=0.95)
finish_bm(bm_pulleys,  "H18_GiantGoldPulleys",          m_pulley_gold,  col_prop, smooth=True,  uv_scale=0.85)
finish_bm(bm_chains,   "H18_CounterweightChains",       m_chain_iron,   col_prop, smooth=True,  uv_scale=1.2)


# ==============================================================================
# 4. EIGHT STANDING FIRE BRAZIERS + SMOKE + SCATTERED LANDING RUBBLE
# ==============================================================================
bm_braz = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()
BRAZIERS = [
    (-7.8,  0.4, 1.35, 0.85,  850.0, 601),  # Fore-far-left by copper pipes
    (-4.5, -1.6, 1.35, 0.96, 1150.0, 602),  # Fore-inner-left on pit rim
    ( 4.5, -1.6, 1.35, 0.96, 1150.0, 603),  # Fore-inner-right on pit rim
    ( 7.6, -2.5, 1.35, 1.08, 1350.0, 604),  # Hero bottom-right foreground!
    ( 7.8,  0.6, 1.35, 0.85,  850.0, 605),  # Far-right by copper pipes
    ( 4.6,  8.8, 3.85, 0.82,  720.0, 606),  # Mid-right landing
    ( 6.8, 10.6, 3.85, 0.82,  720.0, 607),  # Mid-right portal flank
    (-1.4, 11.8, 6.85, 0.76,  650.0, 608),  # High center-left portal flank
    ( 1.4, 11.8, 6.85, 0.76,  650.0, 609),  # High center-right portal flank
]
for bx, by, bz, sc, en, sd in BRAZIERS:
    zb = bz + 0.96*sc; br = 0.46*sc
    for k in range(4):
        a = math.radians(45+90*k); ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braz, (bx+ca*br*0.76, by+sa*br*0.76, bz), (bx+ca*br*0.60, by+sa*br*0.60, zb-0.10*sc), 0.028*sc, 0.034*sc, 8)
    add_cyl_between(bm_braz, (bx, by, zb-0.26*sc), (bx, by, zb), br*0.56, br*0.98, 18)
    rng = random.Random(sd)
    for k in range(5):
        ox, oy = rng.uniform(-0.09,0.09)*sc, rng.uniform(-0.09,0.09)*sc
        add_cyl_between(bm_fl_c, (bx+ox, by+oy, zb+0.04*sc), (bx+ox*0.4, by+oy*0.4, zb+rng.uniform(0.32,0.56)*sc), 0.07*sc, 0.008*sc, 7)
    for k in range(7):
        a = math.tau*k/7; ox, oy = math.cos(a)*0.12*sc, math.sin(a)*0.12*sc
        add_cyl_between(bm_fl_o, (bx+ox, by+oy, zb+0.02*sc), (bx+ox*0.5, by+oy*0.5, zb+rng.uniform(0.40,0.68)*sc), 0.065*sc, 0.008*sc, 7)
    ld = bpy.data.lights.new(f"Lgt_H18_Fire_{sd}", type='POINT')
    ld.color = (1.0, 0.44, 0.08); ld.energy = en; ld.shadow_soft_size = 0.28
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by, zb + 0.58*sc); col_lgt.objects.link(lo)
    if sc >= 0.90:
        bm_sm = bmesh.new(); bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
        sm_m = bpy.data.meshes.new(f"H18_Smoke_{sd}"); bm_sm.to_mesh(sm_m); bm_sm.free()
        sm_o = bpy.data.objects.new(sm_m.name, sm_m); sm_o.location = (bx, by, zb+1.65*sc)
        sm_o.scale = (0.50*sc, 0.50*sc, 1.55*sc); sm_o.data.materials.append(m_smoke); col_prop.objects.link(sm_o)

finish_bm(bm_braz, "H18_Braziers",    m_chain_iron, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_fl_c, "H18_FlamesCore",  m_fire_core,  col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_o, "H18_FlamesOuter", m_fire_outer, col_lgt,  smooth=True,  auto_uv=False)

# Scattered broken stone rubble on foreground left & right stair landings
bm_rub = bmesh.new(); rng_r = random.Random(1804)
for sx in (-1, 1):
    for _ in range(36):
        rx = sx * rng_r.uniform(5.2, 8.6); ry = rng_r.uniform(-3.0, 0.4)
        rad = rng_r.uniform(0.08, 0.24)
        ret = bmesh.ops.create_icosphere(bm_rub, subdivisions=1, radius=rad); vv = ret["verts"]
        for v in vv: v.co.x *= rng_r.uniform(0.8, 1.6); v.co.y *= rng_r.uniform(0.7, 1.4); v.co.z *= rng_r.uniform(0.25, 0.58)
        bmesh.ops.rotate(bm_rub, cent=(0,0,0), matrix=Matrix.Rotation(rng_r.uniform(0, 6.28), 3, 'Z'), verts=vv)
        bmesh.ops.translate(bm_rub, vec=(rx, ry, 1.40), verts=vv)
finish_bm(bm_rub, "H18_LandingRubble", m_rubble, col_prop, smooth=False, uv_scale=0.85)


# ==============================================================================
# 5. OVERHEAD ICY-CYAN SHAFT DAYLIGHT, VOLUMETRIC MIST & DRAMATIC CAMERA!
# ==============================================================================
world = bpy.data.worlds.new("H18_World"); scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.012, 0.028, 0.038, 1.0); w_b.inputs["Strength"].default_value = 0.26
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

# Blazing Overhead Open-Shaft Cyan Daylight pouring straight down onto the Twin Pulleys & Counterweights!
ld_top = bpy.data.lights.new("Lgt_H18_ShaftSkyKey", type='SPOT')
ld_top.color = (0.48, 0.90, 1.0); ld_top.energy = 110000.0
ld_top.spot_size = math.radians(78); ld_top.spot_blend = 0.68; ld_top.shadow_soft_size = 1.6
lo_top = bpy.data.objects.new(ld_top.name, ld_top); lo_top.location = (0.0, 3.8, 22.0)
lo_top.rotation_euler = (0.0, 0.0, 0.0); lo_top.visible_camera = False
col_lgt.objects.link(lo_top)

# Soft broad ambient cyan sky fill illuminating multi-level stairs, walls, bronze copper columns & pulleys!
for ly, lz, en in ((2.0, 16.5, 4200.0), (9.5, 16.5, 4800.0)):
    ld = bpy.data.lights.new(f"Lgt_H18_SkyFill_{int(ly)}", type='AREA')
    ld.color = (0.44, 0.88, 1.0); ld.energy = en; ld.size = 10.0
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (0.0, ly, lz)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_volume_scatter = False
    col_lgt.objects.link(lo)

# Grazing front-key rim on Twin Counterweight Carved Stone Blocks & Giant Gold Pulleys!
ld_cw = bpy.data.lights.new("Lgt_H18_CounterweightRim", type='AREA')
ld_cw.color = (0.64, 0.92, 1.0); ld_cw.energy = 2600.0; ld_cw.size = 5.0
lo_cw = bpy.data.objects.new(ld_cw.name, ld_cw); lo_cw.location = (-1.5, -3.5, 7.2)
lo_cw.rotation_euler = (Vector((0.0, 3.5, 4.5)) - lo_cw.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_cw.visible_camera = False; lo_cw.visible_glossy = False; lo_cw.visible_volume_scatter = False
col_lgt.objects.link(lo_cw)

# Luminous Upper-Shaft Cyan Volumetric Mist Cloud billowing around the Twin Giant Pulleys!
bm_vol = bmesh.new(); add_bevel_box(bm_vol, (0.0, 4.5, 11.5), (16.5, 16.5, 16.5), bevel=0.0)
vm = bpy.data.meshes.new("H18_ShaftMist"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm)
vo.data.materials.append(make_vol_plume_mat("H18_CyanShaftMist", (0.54, 0.90, 1.0, 1.0), density_max=0.036))
col_lgt.objects.link(vo)

# Dramatic Wide-Angle Shaft Rim Camera framing ALL 4 copper columns, fore stairs, abyss pit, twin blocks & pulleys!
cam_data = bpy.data.cameras.new("H18_MainCam")
cam_data.lens = 15.0; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H18_MainCam", cam_data)
cam_obj.location = (0.0, -7.15, 4.35)
cam_obj.rotation_euler = (Vector((0.0, 6.5, 4.65)) - cam_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()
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

scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - High Contrast'; scene.view_settings.exposure = 0.22

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"[H18_E4] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H18_E4] Render complete -> {OUT_JPG}", flush=True)
