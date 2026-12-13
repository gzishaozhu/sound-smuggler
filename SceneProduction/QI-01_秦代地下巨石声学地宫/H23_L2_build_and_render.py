# -*- coding: utf-8 -*-
"""
QI-01 v46.0 TRUE 1-TO-1 AAA BUILD — H23_L2 上层环壁观声眺望台
Exact architectural & hero match to H23_L2_上层环壁观声眺望台.jpg:
  - Dramatic asymmetric perspective down an elevated arched Qin stone acoustic observation gallery
  - Overhead Barrel Vault carrying 3 colossal parallel flanged riveted verdigris-copper acoustic
    conduit pipes suspended by iron chains with a bolted T-manifold junction
  - Far Back Wall: Monumental embossed antique-gold & verdigris-bronze Qin double vault door framed
    by carved Qin stone jambs, lintel cornice & twin standing floor braziers
  - Left Wall: Arched niches with glowing wall-mounted bronze torch bowl sconces casting warm amber
    reflections down the wet dark mossy 3D beveled flagstone gallery floor
  - Right Wall: 4 tall semicircular stone observation arches with carved balustrades opening directly
    out into the colossal icy-cyan misty subterranean atrium — revealing the opposite riveted copper
    machinery wall, giant vertical pipes, skylight shafts, and lower bronze vault doors through blue mist!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H23_L2_上层环壁观声眺望台_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H23_L2_上层环壁观声眺望台_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H23_GalleryArch")
col_prop = bpy.data.collections.new("02_H23_PipesDoorAtrium")
col_lgt  = bpy.data.collections.new("03_H23_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.34, val=0.22,
                  tint_col=(0.40, 0.62, 0.72, 1.0), bump_str=0.78):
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


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.65, val=0.46, sat=0.66,
                  tint_col=(0.30, 0.86, 0.74, 1.0), metal=0.82, rough_min=0.24, rough_max=0.62, bump_str=0.68):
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


def make_2k_wet_mossy_floor():
    m = bpy.data.materials.new("H23_WetGalleryFloor"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.56
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.46, 0.46, 0.46); nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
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
    mn = nt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 0.36; mn.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], mn.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.44; mr.inputs["From Max"].default_value = 0.68
    nt.links.new(mn.outputs["Fac"], mr.inputs["Value"])
    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'
    mix_m.inputs[7].default_value = (0.022, 0.056, 0.012, 1.0)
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


def make_vol_plume_mat(name, col, density_max=0.045):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = col; vol.inputs["Anisotropy"].default_value = 0.65
    tc = nt.nodes.new("ShaderNodeTexCoord"); grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'QUADRATIC_SPHERE'; mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0); mp_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp_g.inputs["Vector"]); nt.links.new(mp_g.outputs["Vector"], grad.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 0.35; noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], mul.inputs[0]); nt.links.new(noise.outputs["Fac"], mul.inputs[1])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.12; ramp.inputs["From Max"].default_value = 0.72
    ramp.inputs["To Min"].default_value = 0.0; ramp.inputs["To Max"].default_value = density_max
    nt.links.new(mul.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


# Materials
m_arch_stone  = make_2k_stone("H23_ArchStone", "old_stone_wall", uv_scale=0.34, val=0.22, tint_col=(0.40, 0.62, 0.72, 1.0))
m_vault_stone = make_2k_stone("H23_VaultStone", "old_stone_wall", uv_scale=0.32, val=0.20, tint_col=(0.38, 0.60, 0.72, 1.0))
m_floor_wet   = make_2k_wet_mossy_floor()
m_pipe_verd   = make_2k_metal("H23_CeilingCopperPipes", "green_metal_rust", uv_scale=0.60, val=0.58, sat=0.64, tint_col=(0.44, 0.86, 0.72, 1.0), metal=0.66)
m_door_verd   = make_2k_metal("H23_DoorVerdigris", "green_metal_rust", uv_scale=0.55, val=0.60, sat=0.68, tint_col=(0.30, 0.88, 0.78, 1.0), metal=0.58)
m_door_gold   = make_2k_metal("H23_DoorGoldTrim", "metal_plate_02", uv_scale=1.1, val=0.56, sat=0.62, tint_col=(0.88, 0.70, 0.32, 1.0), metal=0.84)
m_iron        = make_2k_metal("H23_Iron", "rust_coarse_01", uv_scale=1.3, val=0.14, sat=0.40, tint_col=(0.46, 0.38, 0.30, 1.0), metal=0.84)

m_sub_bed = bpy.data.materials.new("H23_SubBed"); m_sub_bed.use_nodes = True
m_sub_bed.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.006, 0.014, 0.006, 1.0)
m_sky_em = bpy.data.materials.new("H23_AtriumSky"); m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.64, 0.94, 1.0, 1.0); se.inputs["Strength"].default_value = 32.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

m_fire_core  = make_translucent_flame_mat("H23_FireCore",  (1.0, 0.62, 0.14, 1.0), (1.0, 0.22, 0.02, 1.0), 6.5)
m_fire_outer = make_translucent_flame_mat("H23_FireOuter", (1.0, 0.34, 0.03, 1.0), (0.85, 0.08, 0.01, 1.0), 4.8)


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


# ==============================================================================
# 1. ELEVATED GALLERY BARREL VAULT, LEFT WALL NICHES, RIGHT VIEWING ARCHES!
# ==============================================================================
GX_L = -3.4   # Left wall of observation gallery
GX_R =  3.2   # Right arched colonnade opening onto colossal misty atrium!
GX_M = 0.5 * (GX_L + GX_R)
GR_X = 0.5 * (GX_R - GX_L)  # 3.3m half-width
Y_S, Y_E = -6.0, 20.5
Z_SPR = 4.65; GR_Z = 2.85   # Vault crown at Z = 7.50m

ARC_BAYS = [(-1.8, 2.6, 1.95), (3.8, 8.2, 1.95), (9.4, 13.8, 1.95), (15.0, 19.2, 1.85)]
PIER_YS  = [-2.4, 3.2, 8.8, 14.4, 19.8]

bm_vault = bmesh.new(); bm_arch = bmesh.new(); bm_trim = bmesh.new()

# Gallery Barrel Vault Shell
N_T = 24; N_Y = 20
vg = []
for iy in range(N_Y + 1):
    y = Y_S + (Y_E - Y_S) * iy / N_Y; row = []
    for it in range(N_T + 1):
        th = math.pi * it / N_T
        row.append(bm_vault.verts.new((GX_M + GR_X*math.cos(th), y, Z_SPR + GR_Z*math.sin(th))))
    vg.append(row)
for iy in range(N_Y):
    for it in range(N_T):
        bm_vault.faces.new((vg[iy][it], vg[iy+1][it], vg[iy+1][it+1], vg[iy][it+1]))
# Front wall behind camera & back wall behind bronze door
add_bevel_box(bm_arch, (GX_M, Y_S - 0.5, 4.0), (8.2, 1.0, 8.8), bevel=0.0)
add_bevel_box(bm_arch, (GX_M, Y_E + 0.5, 4.0), (8.2, 1.0, 8.8), bevel=0.0)
# Left solid backing behind left niches
add_bevel_box(bm_arch, (GX_L - 1.4, 0.5*(Y_S+Y_E), 2.5), (0.6, Y_E-Y_S+1.0, 5.4), bevel=0.0)

# Transverse Vault Ribs & Piers on BOTH Left & Right Sides of Gallery
for py in PIER_YS:
    for it in range(24):
        t0 = math.pi*it/24; t1 = math.pi*(it+1)/24
        p0 = (GX_M+(GR_X-0.16)*math.cos(t0), py, Z_SPR+(GR_Z-0.16)*math.sin(t0))
        p1 = (GX_M+(GR_X-0.16)*math.cos(t1), py, Z_SPR+(GR_Z-0.16)*math.sin(t1))
        add_cyl_between(bm_trim, p0, p1, 0.24, 0.24, 8, cap=False)
    for x_p in (GX_L + 0.25, GX_R - 0.25):
        add_bevel_box(bm_trim, (x_p, py, 2.35), (0.88, 1.05, 4.70), bevel=0.03)
        add_bevel_box(bm_trim, (x_p, py, 4.65), (1.05, 1.25, 0.34), bevel=0.03)

# Left Wall Arched Niches & Right Wall Open Viewing Arches + Carved Stone Balustrades!
for side_x, is_right in ((GX_L, False), (GX_R, True)):
    add_bevel_box(bm_trim, (side_x, 0.5*(Y_S+Y_E), 4.75), (0.75, Y_E-Y_S, 0.35), bevel=0.03)
    for y0, y1, ar in ARC_BAYS:
        yc = 0.5*(y0+y1); spr_z = 2.65
        for k in range(16):
            a0 = math.pi*k/16; a1 = math.pi*(k+1)/16
            ya0, za0 = yc+ar*math.cos(a0), spr_z+ar*math.sin(a0)
            ya1, za1 = yc+ar*math.cos(a1), spr_z+ar*math.sin(a1)
            add_cyl_between(bm_trim, (side_x, ya0, za0), (side_x, ya1, za1), 0.22, 0.22, 8, cap=False)
            # Spandrel above viewing arch
            v0 = bm_arch.verts.new((side_x-0.3, ya0, za0)); v1 = bm_arch.verts.new((side_x-0.3, ya1, za1))
            v2 = bm_arch.verts.new((side_x-0.3, ya1, 4.8)); v3 = bm_arch.verts.new((side_x-0.3, ya0, 4.8))
            bm_arch.faces.new((v0, v1, v2, v3) if is_right else (v0, v3, v2, v1))
            w0 = bm_arch.verts.new((side_x+0.3, ya0, za0)); w1 = bm_arch.verts.new((side_x+0.3, ya1, za1))
            w2 = bm_arch.verts.new((side_x+0.3, ya1, 4.8)); w3 = bm_arch.verts.new((side_x+0.3, ya0, 4.8))
            bm_arch.faces.new((w0, w3, w2, w1) if is_right else (w0, w1, w2, w3))
        # Carved Stone Balustrade spanning every Right Viewing Arch (and foreground-left niche)!
        if is_right or y0 < 0.0:
            add_bevel_box(bm_trim, (side_x, yc, 1.08), (0.36, ar*2.0+0.2, 0.16), bevel=0.025)
            add_bevel_box(bm_trim, (side_x, yc, 0.18), (0.34, ar*2.0+0.2, 0.20), bevel=0.02)
            for bi in range(6):
                by_p = (yc - ar + 0.35) + (2.0*ar - 0.70)*bi/5.0
                add_bevel_box(bm_trim, (side_x, by_p, 0.64), (0.18, 0.18, 0.80), bevel=0.02)

# --- COLOSSAL MISTY CYAN CENTRAL ATRIUM VISIBLE THROUGH ALL 4 RIGHT VIEWING ARCHES! ---
# Huge opposite riveted verdigris-copper machinery wall at X = +13.0, towering vertical pipes & giant lower bronze door!
bm_atr_c = bmesh.new(); bm_atr_g = bmesh.new(); bm_atr_s = bmesh.new(); bm_atr_sky = bmesh.new()
add_bevel_box(bm_atr_c, (13.2, 9.5, 0.5), (0.8, 34.0, 26.0), bevel=0.0)   # Opposite copper wall
# Riveted seam ribs on opposite copper wall
for gz in (-3.0, 0.5, 3.8, 7.2):
    add_bevel_box(bm_atr_g, (12.75, 9.5, gz), (0.14, 30.0, 0.16), bevel=0.01)
for gy in (-2.0, 2.0, 6.0, 10.0, 14.0, 18.0):
    add_bevel_box(bm_atr_g, (12.75, gy, 2.0), (0.14, 0.16, 18.0), bevel=0.01)
add_bevel_box(bm_atr_s, ( 8.5, 22.5, 0.5), (14.0, 0.8, 26.0), bevel=0.0)  # Far atrium stone wall with upper arch
add_bevel_box(bm_atr_s, ( 8.5, 9.5, -10.5), (14.0, 34.0, 0.8), bevel=0.0) # Deep atrium floor 10m below gallery!
# Giant embossed verdigris & gold double bronze doors on the opposite lower atrium wall (seen clearly through fore-right arch!)
add_bevel_box(bm_atr_c, (12.5, 3.2, -1.8), (0.45, 5.4, 6.8), bevel=0.04)
add_bevel_box(bm_atr_g, (12.2, 3.2, -1.8), (0.30, 0.24, 6.8), bevel=0.02)
add_bevel_box(bm_atr_g, (12.2, 3.2, -1.8), (0.30, 5.4, 0.24), bevel=0.02)
add_bevel_box(bm_atr_g, (12.2, 3.2,  1.5), (0.35, 5.8, 0.32), bevel=0.02)
add_cyl_between(bm_atr_g, (12.2, 3.2, -1.8), (11.75, 3.2, -1.8), 0.72, 0.58, 24)  # Giant golden door boss!
# Giant vertical flanged copper pipes descending opposite atrium wall above the lower vault door!
for py_a in (1.2, 2.8, 4.4, 6.0, 7.6):
    add_cyl_between(bm_atr_c, (11.8, py_a, 2.8), (11.8, py_a, 13.5), 0.56, 0.56, 20)
    add_cyl_between(bm_atr_g, (11.8, py_a, 4.6), (11.8, py_a, 4.85), 0.70, 0.70, 20)
# Glowing icy-cyan atrium skylight apertures high above the void (visible through upper arches!)
add_bevel_box(bm_atr_sky, (8.2, 11.5, 11.5), (4.2, 16.0, 0.2), bevel=0.0)

finish_bm(bm_vault,   "H23_GalleryVault",      m_vault_stone, col_arch, smooth=False, uv_scale=0.32)
finish_bm(bm_arch,    "H23_GalleryWalls",      m_arch_stone,  col_arch, smooth=False, uv_scale=0.34)
finish_bm(bm_trim,    "H23_PiersBalustrades",  m_arch_stone,  col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_atr_c,   "H23_AtriumCopperWall",  m_door_verd,   col_prop, smooth=False, uv_scale=0.30)
finish_bm(bm_atr_g,   "H23_AtriumDoorGold",    m_door_gold,   col_prop, smooth=True,  uv_scale=0.60)
finish_bm(bm_atr_s,   "H23_AtriumFarStone",    m_arch_stone,  col_arch, smooth=False, uv_scale=0.28)
finish_bm(bm_atr_sky, "H23_AtriumSkylight",    m_sky_em,      col_lgt,  smooth=False, auto_uv=False)


# ==============================================================================
# 2. THREE COLOSSAL CEILING COPPER PIPES + FAR BRONZE DOUBLE VAULT DOOR!
# ==============================================================================
bm_pipes = bmesh.new(); bm_flng = bmesh.new(); bm_door_v = bmesh.new(); bm_door_g = bmesh.new()

# 3 Parallel Flanged Riveted Copper Conduit Pipes running overhead down the entire gallery ceiling!
for px_p, pz_p, pr_p in ((-1.35, 6.25, 0.42), (-0.15, 6.55, 0.46), (1.35, 5.75, 0.34)):
    add_cyl_between(bm_pipes, (px_p, Y_S, pz_p), (px_p, Y_E, pz_p), pr_p, pr_p, 24)
    y_f = -3.0
    while y_f < Y_E - 1.0:
        add_cyl_between(bm_flng, (px_p, y_f-0.09, pz_p), (px_p, y_f+0.09, pz_p), pr_p*1.18, pr_p*1.18, 24)
        y_f += 3.2
# Bolted cross-manifold pipe connecting left & center pipes at Y = 9.5m!
add_cyl_between(bm_pipes, (-1.35, 9.5, 6.25), (-0.15, 9.5, 6.55), 0.34, 0.34, 18)

# Far Back Monumental Verdigris-Bronze & Gold Double Vault Door (Y = Y_E = 20.5)
add_bevel_box(bm_trim := bmesh.new(), (GX_M, Y_E - 0.18, 4.15), (4.8, 0.55, 0.58), bevel=0.03)
for sx in (-1, 1):
    add_bevel_box(bm_trim, (GX_M + sx*2.15, Y_E - 0.14, 1.95), (0.68, 0.48, 3.90), bevel=0.03)
finish_bm(bm_trim, "H23_DoorStoneFrame", m_arch_stone, col_arch, smooth=False, uv_scale=0.45)

add_bevel_box(bm_door_v, (GX_M, Y_E - 0.02, 1.92), (3.65, 0.24, 3.84), bevel=0.02)
add_bevel_box(bm_door_g, (GX_M, Y_E - 0.15, 1.92), (0.18, 0.10, 3.80), bevel=0.015)
for dz in (0.65, 1.92, 3.20):
    add_bevel_box(bm_door_g, (GX_M, Y_E - 0.15, dz), (3.60, 0.10, 0.16), bevel=0.015)
# Embossed Central Gold Circular Door Lock Boss!
add_cyl_between(bm_door_g, (GX_M, Y_E - 0.12, 1.92), (GX_M, Y_E - 0.34, 1.92), 0.48, 0.38, 24)

finish_bm(bm_pipes,  "H23_CeilingCopperPipes", m_pipe_verd, col_prop, smooth=True,  uv_scale=0.55)
finish_bm(bm_flng,   "H23_PipeFlanges",        m_iron,      col_prop, smooth=True,  uv_scale=0.90)
finish_bm(bm_door_v, "H23_VaultDoorCopper",    m_door_verd, col_prop, smooth=False, uv_scale=0.60)
finish_bm(bm_door_g, "H23_VaultDoorGold",      m_door_gold, col_prop, smooth=True,  uv_scale=0.80)


# ==============================================================================
# 3. WET MOSSY GALLERY FLOOR, WALL TORCH SCONCES, ATRIUM MIST & CAMERA!
# ==============================================================================
bm_sub = bmesh.new(); add_bevel_box(bm_sub, (GX_M, 7.0, -0.10), (7.6, 28.0, 0.22), bevel=0.0)
finish_bm(bm_sub, "H23_SubFloor", m_sub_bed, col_arch, smooth=False, auto_uv=False)

bm_fl = bmesh.new(); rng_f = random.Random(202623); yc = Y_S; ri = 0
while yc < Y_E:
    rh = rng_f.uniform(0.68, 0.98); xc = GX_L + 0.1
    while xc < GX_R - 0.1:
        sw = min(rng_f.uniform(0.72, 1.15), GX_R - 0.1 - xc); gap = 0.018
        vv = add_bevel_box(bm_fl, (xc+sw*0.5, yc+rh*0.5, -0.02+rng_f.uniform(-0.008,0.008)), (max(0.18, sw-gap), rh-gap, 0.075), bevel=0.014)
        xc += sw
    yc += rh; ri += 1
finish_bm(bm_fl, "H23_WetGalleryFlagstones", m_floor_wet, col_arch, smooth=False, uv_scale=0.42)

# Wall-Mounted Torch Sconces & Standing Door Braziers!
bm_sc = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()
SCONCES = [
    (GX_L + 0.52,  1.8, 2.25, 0.72, 320.0, 101),  # Fore-left wall torch bowl!
    (GX_L + 0.52,  7.4, 2.25, 0.68, 280.0, 102),  # Mid-left wall torch bowl!
    (GX_L + 0.52, 13.0, 2.25, 0.64, 260.0, 103),  # Far-left wall torch bowl!
    (GX_R - 0.52,  8.8, 2.25, 0.65, 280.0, 104),  # Right pier sconce!
    (GX_R - 0.52, 14.4, 2.25, 0.62, 240.0, 105),  # Far-right pier sconce!
    (GX_L + 0.75, 19.2, 0.65, 0.80, 420.0, 106),  # Left door floor brazier!
    (GX_R - 0.75, 19.2, 0.65, 0.80, 420.0, 107),  # Right door floor brazier!
]
for sx_p, sy_p, sz_p, sc, en, sd in SCONCES:
    add_cyl_between(bm_sc, (sx_p, sy_p, sz_p - 0.18*sc), (sx_p, sy_p, sz_p), 0.14*sc, 0.36*sc, 16)
    rng = random.Random(sd)
    for k in range(4):
        ox, oy = rng.uniform(-0.06,0.06)*sc, rng.uniform(-0.06,0.06)*sc
        add_cyl_between(bm_fl_c, (sx_p+ox, sy_p+oy, sz_p), (sx_p+ox*0.4, sy_p+oy*0.4, sz_p+rng.uniform(0.28,0.48)*sc), 0.06*sc, 0.008*sc, 7)
    for k in range(5):
        a = math.tau*k/5; ox, oy = math.cos(a)*0.09*sc, math.sin(a)*0.09*sc
        add_cyl_between(bm_fl_o, (sx_p+ox, sy_p+oy, sz_p), (sx_p+ox*0.5, sy_p+oy*0.5, sz_p+rng.uniform(0.36,0.58)*sc), 0.055*sc, 0.008*sc, 7)
    ld = bpy.data.lights.new(f"Lgt_H23_Sconce_{sd}", type='POINT')
    ld.color = (1.0, 0.44, 0.08); ld.energy = en; ld.shadow_soft_size = 0.22
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (sx_p, sy_p, sz_p + 0.42*sc); col_lgt.objects.link(lo)

finish_bm(bm_sc,   "H23_SconcesBraziers", m_iron,       col_prop, smooth=True, uv_scale=1.0)
finish_bm(bm_fl_c, "H23_FlamesCore",      m_fire_core,  col_lgt,  smooth=True, auto_uv=False)
finish_bm(bm_fl_o, "H23_FlamesOuter",     m_fire_outer, col_lgt,  smooth=True, auto_uv=False)

# World & Intense Icy-Cyan Misty Atrium Lighting flooding through Right Arches!
world = bpy.data.worlds.new("H23_World"); scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.010, 0.024, 0.034, 1.0); w_b.inputs["Strength"].default_value = 0.24
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

# Luminous Transparent Cyan Mist Volume filling the Atrium (low density=0.015 so opposite copper machinery & doors read crisply!)
bm_vol = bmesh.new(); add_bevel_box(bm_vol, (8.2, 9.5, 2.5), (10.5, 26.0, 22.0), bevel=0.0)
vm = bpy.data.meshes.new("H23_AtriumMist"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm); vo.data.materials.append(make_vol_plume_mat("H23_CyanAtriumMist", (0.52, 0.90, 1.0, 1.0), density_max=0.016))
col_lgt.objects.link(vo)

# Massive Atrium Skylight Floodlights illuminating opposite copper machinery wall, lower vault doors & misty void!
for ay in (3.5, 12.0):
    ld_a = bpy.data.lights.new(f"Lgt_H23_AtriumSky_{int(ay)}", type='SPOT')
    ld_a.color = (0.46, 0.90, 1.0); ld_a.energy = 68000.0; ld_a.spot_size = math.radians(78); ld_a.spot_blend = 0.72
    lo_a = bpy.data.objects.new(ld_a.name, ld_a); lo_a.location = (7.2, ay, 11.2)
    lo_a.rotation_euler = (Vector((12.2, ay, 0.5)) - lo_a.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo_a.visible_camera = False; col_lgt.objects.link(lo_a)

# Soft cool cyan skylight bounce illuminating the overhead copper pipes & gallery ceiling (visible_glossy=True!)
ld_gf = bpy.data.lights.new("Lgt_H23_GalleryCyanFill", type='AREA')
ld_gf.color = (0.44, 0.88, 1.0); ld_gf.energy = 3800.0; ld_gf.size = 10.0
lo_gf = bpy.data.objects.new(ld_gf.name, ld_gf); lo_gf.location = (2.8, 8.5, 3.2)
lo_gf.rotation_euler = (Vector((-2.5, 9.5, 5.2)) - lo_gf.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_gf.visible_camera = False; lo_gf.visible_glossy = True; lo_gf.visible_volume_scatter = False; col_lgt.objects.link(lo_gf)

# Dramatic Gallery Perspective Camera framing Left Sconces, Back Bronze Door, Overhead Pipes & Right Misty Atrium!
cam_data = bpy.data.cameras.new("H23_MainCam")
cam_data.lens = 16.5; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H23_MainCam", cam_data)
cam_obj.location = (-1.55, -4.85, 2.20)
cam_obj.rotation_euler = (Vector((2.15, 18.5, 2.60)) - cam_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()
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
print(f"[H23_L2] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H23_L2] Render complete -> {OUT_JPG}", flush=True)
