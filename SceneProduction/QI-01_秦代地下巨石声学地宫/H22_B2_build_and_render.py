# -*- coding: utf-8 -*-
"""
QI-01 v45.0 TRUE 1-TO-1 AAA BUILD — H22_B2 地下泄洪暗渠枢纽厅
Exact architectural & hero match to H22_B2_地下泄洪暗渠枢纽厅.jpg:
  - Monumental symmetrical circular domed subterranean Qin floodgate cistern rotunda
  - Giant circular oculus skylight cut cleanly into the ribbed stone-block dome crown, pouring a colossal
    ethereal vertical column of icy-cyan volumetric mist straight down onto the mirror-black central pool!
  - 5 radial monumental semicircular stone culvert archways around the curved rotunda perimeter:
      * 2 outer arches (±64 deg): heavy rusted iron spiked portcullis floodgates + overhead bronze winch drums
      * 2 mid arches (±32 deg): deep open circular vaulted subterranean flood tunnels receding into darkness
      * 1 center back arch (0 deg): tall barred floodgate shrouded in luminous oculus mist
  - Mirror-black circular flood basin ringed by curved wet mossy 3D stone promenade + 4 protruding carved
    Qin stone sluice piers projecting symmetrically into the water
  - 6 standing iron fire braziers (including hero foreground-right brazier) + scattered mossy stone rubble!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H22_B2_地下泄洪暗渠枢纽厅_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H22_B2_地下泄洪暗渠枢纽厅_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H22_FloodRotunda")
col_prop = bpy.data.collections.new("02_H22_GatesPiersWater")
col_lgt  = bpy.data.collections.new("03_H22_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.30, val=0.22,
                  tint_col=(0.38, 0.62, 0.72, 1.0), bump_str=0.78):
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


def make_2k_metal(name, pack="rust_coarse_01", uv_scale=1.1, val=0.22, sat=0.50,
                  tint_col=(0.62, 0.46, 0.30, 1.0), metal=0.82, rough_min=0.34, rough_max=0.76, bump_str=0.80):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal; bsdf.inputs["Specular IOR Level"].default_value = 0.50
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


def make_mirror_dark_water():
    m = bpy.data.materials.new("H22_MirrorCisternWater"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.0015, 0.005, 0.008, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.022; bsdf.inputs["IOR"].default_value = 1.33
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.14; bsdf.inputs["Coat Roughness"].default_value = 0.015
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 4.0; nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.018; bp.inputs["Distance"].default_value = 0.005
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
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
    vol.inputs["Color"].default_value = col; vol.inputs["Anisotropy"].default_value = 0.65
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
m_dome_stone  = make_2k_stone("H22_DomeStone", "old_stone_wall", uv_scale=0.28, val=0.22, tint_col=(0.38, 0.64, 0.74, 1.0))
m_pier_stone  = make_2k_stone("H22_PierStone", "defense_wall", uv_scale=0.40, val=0.22, tint_col=(0.42, 0.62, 0.70, 1.0))
m_floor_wet   = make_2k_stone("H22_WetWalkway", "monastery_stone_floor", uv_scale=0.38, val=0.14, tint_col=(0.40, 0.56, 0.56, 1.0), bump_str=0.82)
m_tunnel_dark = make_2k_stone("H22_TunnelDark", "old_stone_wall", uv_scale=0.32, val=0.10, tint_col=(0.30, 0.50, 0.60, 1.0))
m_rubble      = make_2k_stone("H22_Rubble", "rock_face_03", uv_scale=0.72, val=0.10, tint_col=(0.38, 0.50, 0.54, 1.0))
m_water       = make_mirror_dark_water()

m_gate_iron   = make_2k_metal("H22_PortcullisIron", "rust_coarse_01", uv_scale=1.2, val=0.22, sat=0.52, tint_col=(0.56, 0.38, 0.24, 1.0))
m_winch_gold  = make_2k_metal("H22_WinchBronze", "metal_plate_02", uv_scale=1.0, val=0.46, sat=0.58, tint_col=(0.82, 0.66, 0.30, 1.0), metal=0.88)

m_sky_em = bpy.data.materials.new("H22_OculusSky"); m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.70, 0.96, 1.0, 1.0); se.inputs["Strength"].default_value = 34.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

m_fire_core  = make_translucent_flame_mat("H22_FireCore",  (1.0, 0.62, 0.14, 1.0), (1.0, 0.22, 0.02, 1.0), 6.5)
m_fire_outer = make_translucent_flame_mat("H22_FireOuter", (1.0, 0.34, 0.03, 1.0), (0.85, 0.08, 0.01, 1.0), 4.8)
m_smoke      = make_vol_plume_mat("H22_Smoke", (0.66, 0.72, 0.76, 1.0), density_max=0.26)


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


# ==============================================================================
# 1. CIRCULAR DOMED FLOODGATE ROTUNDA + GIANT OPEN OCULUS SKYLIGHT!
# ==============================================================================
ROT_R       = 12.2    # Inner rotunda radius
POOL_R      = 7.8     # Mirror-black circular flood basin radius
Z_DOME_SPR  = 6.4     # Dome springing cornice height
DOME_RZ     = 7.2     # Dome crown height = 13.6m
OCULUS_PHI  = math.radians(66)  # Giant open circular oculus skylight at top!

bm_dome  = bmesh.new()
bm_ribs  = bmesh.new()
bm_sky   = bmesh.new()

# Hemispherical Stone Rotunda Dome with Open Circular Oculus Skylight!
N_AZ = 48; N_EL = 14
d_in, d_out = [], []
for ei in range(N_EL + 1):
    phi = OCULUS_PHI * ei / N_EL
    r_i = ROT_R * math.cos(phi); z_i = Z_DOME_SPR + DOME_RZ * math.sin(phi)
    r_o = (ROT_R + 0.85) * math.cos(phi); z_o = Z_DOME_SPR + (DOME_RZ + 0.85) * math.sin(phi)
    ri, ro = [], []
    for ai in range(N_AZ):
        a = math.tau * ai / N_AZ
        ri.append(bm_dome.verts.new((r_i*math.cos(a), r_i*math.sin(a), z_i)))
        ro.append(bm_dome.verts.new((r_o*math.cos(a), r_o*math.sin(a), z_o)))
    d_in.append(ri); d_out.append(ro)
for ei in range(N_EL):
    for ai in range(N_AZ):
        an = (ai + 1) % N_AZ
        bm_dome.faces.new((d_in[ei][ai], d_in[ei][an], d_in[ei+1][an], d_in[ei+1][ai]))
        bm_dome.faces.new((d_out[ei][an], d_out[ei][ai], d_out[ei+1][ai], d_out[ei+1][an]))

# Deep Circular Oculus Skylight Drum Collar + Glowing Icy-Cyan Sky Disc!
OC_R = ROT_R * math.cos(OCULUS_PHI)
OC_Z = Z_DOME_SPR + DOME_RZ * math.sin(OCULUS_PHI)
add_cyl_between(bm_ribs, (0, 0, OC_Z - 0.25), (0, 0, OC_Z + 1.45), OC_R + 0.35, OC_R + 0.35, 40, cap=False)
add_cyl_between(bm_ribs, (0, 0, OC_Z - 0.25), (0, 0, OC_Z + 1.45), OC_R, OC_R, 40, cap=False)
# Molded inner lip ring around oculus
for k in range(40):
    a0 = math.tau*k/40; a1 = math.tau*(k+1)/40
    add_cyl_between(bm_ribs, (OC_R*math.cos(a0), OC_R*math.sin(a0), OC_Z - 0.15),
                    (OC_R*math.cos(a1), OC_R*math.sin(a1), OC_Z - 0.15), 0.24, 0.24, 8, cap=False)
add_cyl_between(bm_sky, (0, 0, OC_Z + 1.35), (0, 0, OC_Z + 1.42), OC_R + 0.1, OC_R + 0.1, 36)

# 8 Radial Stone Dome Ribs descending from Oculus Ring to Dome Spring Cornice!
for ri in range(8):
    a = math.radians(16 + ri * 45)
    for ei in range(N_EL):
        p0 = OCULUS_PHI * ei / N_EL; p1 = OCULUS_PHI * (ei + 1) / N_EL
        v0 = ((ROT_R - 0.22)*math.cos(p0)*math.cos(a), (ROT_R - 0.22)*math.cos(p0)*math.sin(a), Z_DOME_SPR + (DOME_RZ - 0.22)*math.sin(p0))
        v1 = ((ROT_R - 0.22)*math.cos(p1)*math.cos(a), (ROT_R - 0.22)*math.cos(p1)*math.sin(a), Z_DOME_SPR + (DOME_RZ - 0.22)*math.sin(p1))
        add_cyl_between(bm_ribs, v0, v1, 0.28, 0.28, 8, cap=False)

# Continuous Curved Molded Cornice Ring at Z_DOME_SPR
for k in range(48):
    a0 = math.tau*k/48; a1 = math.tau*(k+1)/48
    add_cyl_between(bm_ribs, ((ROT_R-0.2)*math.cos(a0), (ROT_R-0.2)*math.sin(a0), Z_DOME_SPR),
                    ((ROT_R-0.2)*math.cos(a1), (ROT_R-0.2)*math.sin(a1), Z_DOME_SPR), 0.34, 0.34, 8, cap=False)

finish_bm(bm_dome, "H22_RotundaDome", m_dome_stone, col_arch, smooth=False, uv_scale=0.28)
finish_bm(bm_ribs, "H22_DomeRibsOculus", m_pier_stone, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_sky,  "H22_OculusSkyPlane", m_sky_em, col_lgt, smooth=False, auto_uv=False)


# ==============================================================================
# 2. FIVE RADIAL MONUMENTAL CULVERT ARCHES, SPIKED FLOODGATES, WINCHES & TUNNELS!
# ==============================================================================
# Angles measured around +Y (90 deg = straight back center, 90±34 = open circular tunnels, 90±68 = spiked gates!)
bm_wall  = bmesh.new(); bm_tunn = bmesh.new(); bm_gates = bmesh.new(); bm_winch = bmesh.new()

ARCH_SPECS = [
    ( 90.0 - 68.0, "spiked_gate"),  # Fore-Right Spiked Portcullis Floodgate + Bronze Winch!
    ( 90.0 - 34.0, "open_tunnel"),  # Mid-Right Open Circular Vaulted Flood Culvert Tunnel!
    ( 90.0,        "back_gate"),    # Center-Back Tall Barred Floodgate in Oculus Mist!
    ( 90.0 + 34.0, "open_tunnel"),  # Mid-Left Open Circular Vaulted Flood Culvert Tunnel!
    ( 90.0 + 68.0, "spiked_gate"),  # Fore-Left Spiked Portcullis Floodgate + Bronze Winch!
]

# Solid Curved Rear/Front Rotunda Wall Enclosure behind camera & between bays!
for ai in range(48):
    a0 = math.tau*ai/48; a1 = math.tau*(ai+1)/48
    am_deg = math.degrees(0.5*(a0+a1))
    # Skip exact arch openings (within ±12.5 deg of each of the 5 radial culvert centers!)
    is_open = any(abs((am_deg - ad + 180) % 360 - 180) < 12.2 for ad, _ in ARCH_SPECS)
    if is_open:
        # Spandrel band above arch top (Z = 5.4..6.6)
        z0 = 5.45
    else:
        z0 = -0.5
    v0 = bm_wall.verts.new((ROT_R*math.cos(a0), ROT_R*math.sin(a0), z0))
    v1 = bm_wall.verts.new((ROT_R*math.cos(a1), ROT_R*math.sin(a1), z0))
    v2 = bm_wall.verts.new((ROT_R*math.cos(a1), ROT_R*math.sin(a1), Z_DOME_SPR + 0.3))
    v3 = bm_wall.verts.new((ROT_R*math.cos(a0), ROT_R*math.sin(a0), Z_DOME_SPR + 0.3))
    bm_wall.faces.new((v0, v1, v2, v3))

# Build each of the 5 Radial Culvert Archways, Tunnels, Spiked Floodgates & Overhead Bronze Winches!
for adeg, kind in ARCH_SPECS:
    arad = math.radians(adeg)
    rad_dir = Vector((math.cos(arad), math.sin(arad), 0.0))       # Outward from center
    tan_dir = Vector((-math.sin(arad), math.cos(arad), 0.0))      # Tangent along wall
    base_pt = rad_dir * (ROT_R - 0.15)
    AR = 2.45; SZ = 2.95

    # Flanking carved stone piers & molded semicircular archivolt!
    for st in (-1, 1):
        p_pil = base_pt + tan_dir * (st * (AR + 0.45)) + Vector((0, 0, 3.0))
        vv = add_bevel_box(bm_wall, (0,0,0), (1.15, 0.95, 6.2), bevel=0.035)
        bmesh.ops.rotate(bm_wall, cent=(0,0,0), matrix=Matrix.Rotation(arad, 3, 'Z'), verts=vv)
        bmesh.ops.translate(bm_wall, vec=p_pil, verts=vv)
    for k in range(18):
        a0 = math.pi*k/18; a1 = math.pi*(k+1)/18
        p0 = base_pt - rad_dir*0.18 + tan_dir*(AR*math.cos(a0)) + Vector((0, 0, SZ + AR*math.sin(a0)))
        p1 = base_pt - rad_dir*0.18 + tan_dir*(AR*math.cos(a1)) + Vector((0, 0, SZ + AR*math.sin(a1)))
        add_cyl_between(bm_wall, p0, p1, 0.24, 0.24, 8, cap=False)

    # Deep Circular Vaulted Flood Tunnel extending 9m outward behind EVERY arch!
    n_tc = 24
    for ti in range(4):
        d0 = 0.0 + ti * 2.4; d1 = d0 + 2.4
        r0_ring, r1_ring = [], []
        for k in range(n_tc):
            ca = math.tau * k / n_tc
            off = tan_dir * (AR * math.cos(ca)) + Vector((0, 0, 2.45 + AR * math.sin(ca)))
            r0_ring.append(bm_tunn.verts.new(base_pt + rad_dir*d0 + off))
            r1_ring.append(bm_tunn.verts.new(base_pt + rad_dir*d1 + off))
        for k in range(n_tc):
            kn = (k + 1) % n_tc
            bm_tunn.faces.new((r0_ring[k], r0_ring[kn], r1_ring[kn], r1_ring[k]))
    # Cap far end of tunnel dark
    p_cap = base_pt + rad_dir * 9.8 + Vector((0, 0, 2.5))
    vc = add_bevel_box(bm_tunn, (0,0,0), (0.5, 6.2, 6.5), bevel=0.0)
    bmesh.ops.rotate(bm_tunn, cent=(0,0,0), matrix=Matrix.Rotation(arad, 3, 'Z'), verts=vc)
    bmesh.ops.translate(bm_tunn, vec=p_cap, verts=vc)

    # Forged-Iron Spiked Portcullis Floodgate + Giant Overhead Bronze Chain Winch Drum!
    if kind in ("spiked_gate", "back_gate"):
        g_pt = base_pt + rad_dir * 0.45
        z_bot_g = 1.65 if kind == "spiked_gate" else 0.15  # Raised spiked floodgates on flanks!
        # Vertical iron portcullis bars + menacing bottom iron spikes!
        for bi in range(-5, 6):
            du = bi * 0.42
            z_top_g = SZ + math.sqrt(max(0.05, AR*AR - du*du))
            p_b = g_pt + tan_dir * du + Vector((0, 0, z_bot_g))
            p_t = g_pt + tan_dir * du + Vector((0, 0, z_top_g))
            add_cyl_between(bm_gates, p_b, p_t, 0.048, 0.048, 8)
            if kind == "spiked_gate":
                add_cyl_between(bm_gates, p_b, p_b - Vector((0, 0, 0.42)), 0.055, 0.008, 6)
        # Horizontal iron crossbars
        for hz in (z_bot_g + 0.15, z_bot_g + 1.15, z_bot_g + 2.15, z_bot_g + 3.05):
            if hz < SZ + AR - 0.3:
                hw = AR if hz <= SZ else math.sqrt(max(0.1, AR*AR - (hz - SZ)**2))
                add_cyl_between(bm_gates, g_pt - tan_dir*hw + Vector((0,0,hz)), g_pt + tan_dir*hw + Vector((0,0,hz)), 0.068, 0.068, 8)

        # Giant Overhead Antique-Bronze Chain Winch Drum mounted right above the floodgate arch!
        w_pt = base_pt - rad_dir * 0.48 + Vector((0, 0, SZ + AR + 0.55))
        add_cyl_between(bm_winch, w_pt - tan_dir*1.15, w_pt + tan_dir*1.15, 0.36, 0.36, 20)
        for st in (-1.05, 1.05):
            add_cyl_between(bm_winch, w_pt + tan_dir*(st-0.12), w_pt + tan_dir*(st+0.12), 0.58, 0.58, 22)

finish_bm(bm_wall,  "H22_RotundaWallAndArches", m_pier_stone,  col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_tunn,  "H22_RadialFloodTunnels",   m_tunnel_dark, col_arch, smooth=True,  uv_scale=0.32)
finish_bm(bm_gates, "H22_SpikedFloodgates",     m_gate_iron,   col_prop, smooth=True,  uv_scale=1.00)
finish_bm(bm_winch, "H22_BronzeWinchDrums",     m_winch_gold,  col_prop, smooth=True,  uv_scale=0.90)


# ==============================================================================
# 3. CIRCULAR PROMENADE WALKWAY, 4 PROTRUDING SLUICE PIERS & MIRROR WATER!
# ==============================================================================
bm_walk = bmesh.new()
# Circular curved stone promenade ring (R = POOL_R .. ROT_R + 0.6, Z = 0.0)
for ai in range(48):
    a0 = math.tau*ai/48; a1 = math.tau*(ai+1)/48
    p00 = (POOL_R*math.cos(a0), POOL_R*math.sin(a0), 0.0); p10 = ((ROT_R+0.8)*math.cos(a0), (ROT_R+0.8)*math.sin(a0), 0.0)
    p11 = ((ROT_R+0.8)*math.cos(a1), (ROT_R+0.8)*math.sin(a1), 0.0); p01 = (POOL_R*math.cos(a1), POOL_R*math.sin(a1), 0.0)
    v0,v1,v2,v3 = [bm_walk.verts.new(p) for p in (p00, p10, p11, p01)]
    bm_walk.faces.new((v0, v1, v2, v3))
    # Beveled inner stone basin curb lip descending into water!
    q0 = (POOL_R*math.cos(a0), POOL_R*math.sin(a0), -0.95); q1 = (POOL_R*math.cos(a1), POOL_R*math.sin(a1), -0.95)
    bm_walk.faces.new((v0, v3, bm_walk.verts.new(q1), bm_walk.verts.new(q0)))
    add_cyl_between(bm_walk, (POOL_R*math.cos(a0), POOL_R*math.sin(a0), 0.12), (POOL_R*math.cos(a1), POOL_R*math.sin(a1), 0.12), 0.22, 0.22, 6, cap=False)

# 4 Protruding Carved Qin Stone Sluice Piers projecting symmetrically into the Mirror Water Pool!
for px, py in ((-4.65, -3.2), (4.65, -3.2), (-4.65, 4.4), (4.65, 4.4)):
    add_bevel_box(bm_walk, (px, py, -0.05), (4.85, 2.35, 0.85), bevel=0.04)
    add_bevel_box(bm_walk, (px, py,  0.40), (4.55, 2.05, 0.12), bevel=0.025)

# Mirror-Black Still Water Surface (Z = -0.32m)
bm_wat = bmesh.new()
w_ring = [bm_wat.verts.new(((POOL_R + 0.6)*math.cos(math.tau*i/40), (POOL_R + 0.6)*math.sin(math.tau*i/40), -0.32)) for i in range(40)]
bm_wat.faces.new(w_ring)

finish_bm(bm_walk, "H22_PromenadeAndSluicePiers", m_floor_wet, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_wat,  "H22_MirrorFloodWater",        m_water,     col_prop, smooth=False, auto_uv=False)

# Scattered dark wet stone rubble on foreground left & right promenade corners
bm_rub = bmesh.new(); rng_r = random.Random(2202)
for sx in (-1, 1):
    for _ in range(28):
        rx = sx * rng_r.uniform(4.8, 9.8); ry = rng_r.uniform(-10.2, -5.5); rad = rng_r.uniform(0.10, 0.28)
        ret = bmesh.ops.create_icosphere(bm_rub, subdivisions=1, radius=rad); vv = ret["verts"]
        for v in vv: v.co.x *= rng_r.uniform(0.8,1.6); v.co.y *= rng_r.uniform(0.7,1.4); v.co.z *= rng_r.uniform(0.28,0.60)
        bmesh.ops.translate(bm_rub, vec=(rx, ry, 0.10), verts=vv)
finish_bm(bm_rub, "H22_PromenadeRubble", m_rubble, col_prop, smooth=False, uv_scale=0.80)


# ==============================================================================
# 4. SEVEN FIRE BRAZIERS + COLOSSAL OCULUS GOD-RAY MIST & ROTUNDA CAMERA!
# ==============================================================================
bm_braz = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()
BRAZIERS = [
    ( 7.65, -8.85, 1.12, 1650.0, 951),  # Hero bottom-right blazing brazier!
    (-9.20, -2.60, 0.96, 1250.0, 952),  # Fore-left arch pier
    ( 9.20, -2.60, 0.96, 1250.0, 953),  # Fore-right arch pier
    (-7.85,  5.60, 0.88,  950.0, 954),  # Mid-left tunnel pier
    ( 7.85,  5.60, 0.88,  950.0, 955),  # Mid-right tunnel pier
    (-2.85,  9.40, 0.80,  780.0, 956),  # Far center-left
    ( 2.85,  9.40, 0.80,  780.0, 957),  # Far center-right
]
for bx, by, sc, en, sd in BRAZIERS:
    zb = 0.95*sc; br = 0.46*sc
    for k in range(3):
        a = math.radians(30+120*k); ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braz, (bx+ca*br*0.84, by+sa*br*0.84, 0), (bx+ca*br*0.58, by+sa*br*0.58, zb-0.08*sc), 0.026*sc, 0.032*sc, 8)
    add_cyl_between(bm_braz, (bx, by, zb-0.24*sc), (bx, by, zb), br*0.54, br*0.98, 18)
    rng = random.Random(sd)
    for k in range(5):
        ox, oy = rng.uniform(-0.08,0.08)*sc, rng.uniform(-0.08,0.08)*sc
        add_cyl_between(bm_fl_c, (bx+ox, by+oy, zb+0.04*sc), (bx+ox*0.4, by+oy*0.4, zb+rng.uniform(0.32,0.56)*sc), 0.070*sc, 0.008*sc, 7)
    for k in range(7):
        a = math.tau*k/7; ox, oy = math.cos(a)*0.12*sc, math.sin(a)*0.12*sc
        add_cyl_between(bm_fl_o, (bx+ox, by+oy, zb+0.02*sc), (bx+ox*0.5, by+oy*0.5, zb+rng.uniform(0.42,0.68)*sc), 0.065*sc, 0.008*sc, 7)
    ld = bpy.data.lights.new(f"Lgt_H22_Fire_{sd}", type='POINT')
    ld.color = (1.0, 0.44, 0.08); ld.energy = en; ld.shadow_soft_size = 0.28
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by, zb + 0.58*sc); col_lgt.objects.link(lo)
    if sc >= 0.95:
        bm_sm = bmesh.new(); bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
        sm_m = bpy.data.meshes.new(f"H22_Smoke_{sd}"); bm_sm.to_mesh(sm_m); bm_sm.free()
        sm_o = bpy.data.objects.new(sm_m.name, sm_m); sm_o.location = (bx, by, zb+1.65*sc)
        sm_o.scale = (0.50*sc, 0.50*sc, 1.65*sc); sm_o.data.materials.append(m_smoke); col_prop.objects.link(sm_o)

finish_bm(bm_braz, "H22_Braziers",    m_gate_iron,  col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_fl_c, "H22_FlamesCore",  m_fire_core,  col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_o, "H22_FlamesOuter", m_fire_outer, col_lgt,  smooth=True,  auto_uv=False)

world = bpy.data.worlds.new("H22_World"); scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.008, 0.020, 0.028, 1.0); w_b.inputs["Strength"].default_value = 0.22
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

# Colossal Vertical Oculus Daylight God-Ray Beam pouring straight down into the Mirror Pool!
ld_oc = bpy.data.lights.new("Lgt_H22_OculusGodRay", type='SPOT')
ld_oc.color = (0.48, 0.90, 1.0); ld_oc.energy = 115000.0
ld_oc.spot_size = math.radians(52); ld_oc.spot_blend = 0.65; ld_oc.shadow_soft_size = 1.6
lo_oc = bpy.data.objects.new(ld_oc.name, ld_oc); lo_oc.location = (0.0, 0.0, OC_Z + 0.8)
lo_oc.rotation_euler = (0.0, 0.0, 0.0); lo_oc.visible_camera = False; col_lgt.objects.link(lo_oc)

# Soft broad ambient cyan sky fill illuminating rotunda dome ribs, tunnels & spiked floodgates!
ld_af = bpy.data.lights.new("Lgt_H22_RotundaCyanFill", type='AREA')
ld_af.color = (0.42, 0.86, 1.0); ld_af.energy = 4800.0; ld_af.size = 10.0
lo_af = bpy.data.objects.new(ld_af.name, ld_af); lo_af.location = (0.0, 0.0, 11.2)
lo_af.visible_camera = False; lo_af.visible_glossy = False; lo_af.visible_volume_scatter = False; col_lgt.objects.link(lo_af)

# Colossal Vertical Volumetric Mist Column right under the Oculus Skylight!
bm_vol = bmesh.new(); add_bevel_box(bm_vol, (0.0, 0.5, 6.2), (11.5, 11.5, 14.5), bevel=0.0)
vm = bpy.data.meshes.new("H22_OculusMist"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm); vo.data.materials.append(make_vol_plume_mat("H22_CyanMist", (0.54, 0.90, 1.0, 1.0), density_max=0.036))
col_lgt.objects.link(vo)

# Wide Symmetrical Rotunda Camera showing foreground curved stone pool curb, rubble, hero right brazier & oculus shaft!
cam_data = bpy.data.cameras.new("H22_MainCam")
cam_data.lens = 15.2; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H22_MainCam", cam_data)
cam_obj.location = (0.0, -11.95, 2.75)
cam_obj.rotation_euler = (Vector((0.0, 5.5, 4.45)) - cam_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()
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
print(f"[H22_B2] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H22_B2] Render complete -> {OUT_JPG}", flush=True)
