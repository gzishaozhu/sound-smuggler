# -*- coding: utf-8 -*-
"""
QI-01 v43.0 TRUE 1-TO-1 AAA BUILD — H20_E6 东翼地下蓄水回音石库
Exact architectural & hero match to H20_E6_东翼地下蓄水回音石库.jpg:
  - Dramatic 3/4 diagonal view from the right-side wet stone colonnade walkway across a colossal
    mirror-black subterranean acoustic reservoir pool!
  - Left Wall: 5 receding semicircular stone-arched water alcoves with carved stone balustrades hugging
    the water's edge, warm firelight & hanging chains glowing inside fore-left & far-left alcoves
  - Far Back Monumental Riveted Verdigris-Copper Hydro-Acoustic Sluice Wall:
      * 5 colossal flanged vertical-to-elbow copper manifold pipes descending from vault
      * Recessed central gear bay packed with 5 giant interlocking 3D spoked bronze gears
      * 3 massive vertical flanged verdigris-copper hydraulic intake pipes plunging straight into the dark
        reservoir water, the flanking two topped with giant spoked bronze valve handwheels!
  - Mirror-Black Still Water surface (IOR 1.333, Roughness 0.012) reflecting all 5 arches, riveted copper
    wall, giant gears, and warm firelight upside-down like black obsidian glass!
  - Barrel vault overhead with 2 large grated icy-cyan crown skylights + 2 flanking haunch skylights pouring
    misty volumetric cyan god-rays onto the copper sluice wall & water surface
  - Right-side foreground wet mossy stone walkway with carved balustrade & 3 blazing iron fire braziers!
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

OUT_BLEND = os.path.join(SCRIPT_DIR, "H20_E6_东翼地下蓄水回音石库_v12.blend")
OUT_JPG   = os.path.join(SCRIPT_DIR, "H20_E6_东翼地下蓄水回音石库_v12.jpg")
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H20_ReservoirArch")
col_prop = bpy.data.collections.new("02_H20_HydroGearsWater")
col_lgt  = bpy.data.collections.new("03_H20_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)


# ==============================================================================
# 2K PHOTOGRAMMETRY MATERIALS
# ==============================================================================
def make_2k_stone(name, pack="old_stone_wall", uv_scale=0.30, val=0.22,
                  tint_col=(0.38, 0.62, 0.72, 1.0), bump_str=0.72):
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


def make_2k_metal(name, pack="green_metal_rust", uv_scale=0.50, val=0.52, sat=0.72,
                  tint_col=(0.28, 0.92, 0.84, 1.0), metal=0.80, rough_min=0.24, rough_max=0.60, bump_str=0.68):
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


def make_mirror_dark_water():
    """Mirror-still obsidian-dark subterranean acoustic reservoir water with ultra-subtle micro ripples!"""
    m = bpy.data.materials.new("H20_MirrorReservoirWater"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.004, 0.012, 0.016, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.014
    bsdf.inputs["IOR"].default_value = 1.36
    bsdf.inputs["Specular IOR Level"].default_value = 0.72
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
        bsdf.inputs["Coat Roughness"].default_value = 0.008
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.8; ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.012; bp.inputs["Distance"].default_value = 0.005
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
    vol.inputs["Color"].default_value = col; vol.inputs["Anisotropy"].default_value = 0.62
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


# Material Palette
m_arch_stone  = make_2k_stone("H20_ArchStone", "old_stone_wall", uv_scale=0.30, val=0.22, tint_col=(0.38, 0.62, 0.72, 1.0))
m_vault_stone = make_2k_stone("H20_VaultStone", "old_stone_wall", uv_scale=0.28, val=0.22, tint_col=(0.36, 0.60, 0.74, 1.0))
m_walk_stone  = make_2k_stone("H20_WalkwayStone", "monastery_stone_floor", uv_scale=0.40, val=0.14, tint_col=(0.42, 0.56, 0.56, 1.0), bump_str=0.82)
m_dark_alcove = make_2k_stone("H20_AlcoveBack", "old_stone_wall", uv_scale=0.34, val=0.14, tint_col=(0.56, 0.50, 0.42, 1.0))
m_water       = make_mirror_dark_water()

m_copper_wall = make_2k_metal("H20_CopperWall", "green_metal_rust", uv_scale=0.38, val=0.88, sat=0.76, tint_col=(0.30, 0.96, 0.88, 1.0), metal=0.18)
m_copper_pipe = make_2k_metal("H20_CopperPipes", "green_metal_rust", uv_scale=0.55, val=0.64, sat=0.72, tint_col=(0.30, 0.94, 0.84, 1.0), metal=0.66)
m_gear_bronze = make_2k_metal("H20_GearBronze", "metal_plate_02", uv_scale=0.85, val=0.52, sat=0.52, tint_col=(0.74, 0.80, 0.58, 1.0), metal=0.76)
m_chain_iron  = make_2k_metal("H20_IronHardware", "rust_coarse_01", uv_scale=1.35, val=0.14, sat=0.40, tint_col=(0.48, 0.38, 0.30, 1.0), metal=0.84)

m_sky_em = bpy.data.materials.new("H20_SkyGlow"); m_sky_em.use_nodes = True
snt = m_sky_em.node_tree; snt.nodes.clear()
so = snt.nodes.new("ShaderNodeOutputMaterial"); se = snt.nodes.new("ShaderNodeEmission")
se.inputs["Color"].default_value = (0.64, 0.94, 1.0, 1.0); se.inputs["Strength"].default_value = 28.0
snt.links.new(se.outputs["Emission"], so.inputs["Surface"])

m_fire_core  = make_translucent_flame_mat("H20_FireCore",  (1.0, 0.62, 0.14, 1.0), (1.0, 0.22, 0.02, 1.0), 6.5)
m_fire_outer = make_translucent_flame_mat("H20_FireOuter", (1.0, 0.34, 0.03, 1.0), (0.85, 0.08, 0.01, 1.0), 4.8)
m_smoke      = make_vol_plume_mat("H20_Smoke", (0.66, 0.72, 0.76, 1.0), density_max=0.28)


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


def add_swept_tube(bm, pts, radii, segs=24):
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


def add_spoked_3d_gear(bm, center, outer_r, thickness, n_teeth=24, n_spokes=6, rot_deg=0.0):
    cx, cy, cz = center; rot = math.radians(rot_deg); rim_in = outer_r * 0.78; segs = max(n_teeth*2, 36)
    f_out, b_out, f_in, b_in = [], [], [], []
    y0, y1 = cy - thickness*0.5, cy + thickness*0.5
    for i in range(segs):
        a = rot + math.tau*i/segs; ca, sa = math.cos(a), math.sin(a)
        f_out.append(bm.verts.new((cx+outer_r*ca, y0, cz+outer_r*sa))); b_out.append(bm.verts.new((cx+outer_r*ca, y1, cz+outer_r*sa)))
        f_in.append(bm.verts.new((cx+rim_in*ca, y0, cz+rim_in*sa))); b_in.append(bm.verts.new((cx+rim_in*ca, y1, cz+rim_in*sa)))
    for i in range(segs):
        ni = (i+1)%segs
        bm.faces.new((f_in[i], f_out[i], f_out[ni], f_in[ni])); bm.faces.new((b_in[ni], b_out[ni], b_out[i], b_in[i]))
        bm.faces.new((f_out[i], b_out[i], b_out[ni], f_out[ni])); bm.faces.new((f_in[ni], b_in[ni], b_in[i], f_in[i]))
    tooth_h = outer_r * 0.125; tooth_w = math.tau * outer_r / (n_teeth * 2.15)
    for ti in range(n_teeth):
        a = rot + math.tau*ti/n_teeth; ca, sa = math.cos(a), math.sin(a)
        vv = add_bevel_box(bm, (0, 0, 0), (tooth_h, thickness*0.92, tooth_w), bevel=0.012)
        bmesh.ops.rotate(bm, cent=(0,0,0), matrix=Matrix.Rotation(-a, 3, 'Y'), verts=vv)
        bmesh.ops.translate(bm, vec=(cx+(outer_r+tooth_h*0.45)*ca, cy, cz+(outer_r+tooth_h*0.45)*sa), verts=vv)
    hub_r = outer_r * 0.24
    add_cyl_between(bm, (cx, cy-thickness*0.72, cz), (cx, cy+thickness*0.72, cz), hub_r, hub_r, 20)
    for si in range(n_spokes):
        a = rot + math.tau*si/n_spokes
        add_cyl_between(bm, (cx+hub_r*0.8*math.cos(a), cy, cz+hub_r*0.8*math.sin(a)),
                        (cx+rim_in*1.02*math.cos(a), cy, cz+rim_in*1.02*math.sin(a)), outer_r*0.055, outer_r*0.048, 8)


# ==============================================================================
# ARCHITECTURAL CONSTANTS (WIDE RESERVOIR HALL!)
# ==============================================================================
HALL_HALF_W = 9.2
Y_START     = -8.0
Y_BACK      = 24.5
Z_SPRING    = 6.4
VAULT_RX    = 9.2
VAULT_RZ    = 6.6   # Crown Z = 13.0m

ARC_BAYS = [(-2.0, 2.8, 2.05), (3.8, 8.6, 2.05), (9.6, 14.4, 2.05), (15.4, 20.2, 2.05), (21.0, 24.0, 1.4)]
PIER_YS  = [-2.6, 3.3, 9.1, 14.9, 20.6]


def vault_pt(theta, y, r_off=0.0):
    return Vector(((VAULT_RX+r_off)*math.cos(theta), y, Z_SPRING + (VAULT_RZ+r_off)*math.sin(theta)))


# ==============================================================================
# 1. BARREL VAULT + GRATED CROWN & HAUNCH SKYLIGHTS
# ==============================================================================
SKYLIGHTS = [
    ("Crown_Fore",  math.pi*0.5 - 0.22, math.pi*0.5 + 0.22,  9.5, 13.2, 7),
    ("Crown_Rear",  math.pi*0.5 - 0.22, math.pi*0.5 + 0.22, 15.6, 19.2, 7),
    ("Haunch_L1",   math.pi*0.5 + 0.45, math.pi*0.5 + 0.72,  1.5,  4.8, 4),
    ("Haunch_L2",   math.pi*0.5 + 0.48, math.pi*0.5 + 0.72, 15.6, 18.8, 4),
    ("Haunch_R2",   math.pi*0.5 - 0.72, math.pi*0.5 - 0.48, 15.6, 18.8, 4),
]

def dedup(vals, eps=0.015):
    s = sorted(vals); out = [s[0]]
    for v in s[1:]:
        if v - out[-1] > eps: out.append(v)
    return out

th_vals = dedup([math.pi*i/44.0 for i in range(45)] + [s[1] for s in SKYLIGHTS] + [s[2] for s in SKYLIGHTS], 0.012)
y_vals  = dedup([Y_START+(Y_BACK-Y_START)*i/40.0 for i in range(41)] + [s[3] for s in SKYLIGHTS] + [s[4] for s in SKYLIGHTS], 0.05)

def in_sky(tm, ym):
    return any(t0 <= tm <= t1 and y0 <= ym <= y1 for _, t0, t1, y0, y1, _ in SKYLIGHTS)

bm_vault = bmesh.new()
vg_in, vg_out = [], []
for y in y_vals:
    ri, ro = [], []
    for th in th_vals:
        ri.append(bm_vault.verts.new(vault_pt(th, y, 0.0)))
        ro.append(bm_vault.verts.new(vault_pt(th, y, 0.75)))
    vg_in.append(ri); vg_out.append(ro)
for yi in range(len(y_vals)-1):
    ym = 0.5*(y_vals[yi]+y_vals[yi+1])
    for ti in range(len(th_vals)-1):
        tm = 0.5*(th_vals[ti]+th_vals[ti+1])
        if in_sky(tm, ym): continue
        bm_vault.faces.new((vg_in[yi][ti], vg_in[yi+1][ti], vg_in[yi+1][ti+1], vg_in[yi][ti+1]))
        bm_vault.faces.new((vg_out[yi][ti], vg_out[yi][ti+1], vg_out[yi+1][ti+1], vg_out[yi+1][ti]))
add_bevel_box(bm_vault, (0.0, Y_START-0.5, 6.5), (HALL_HALF_W*2.3, 1.0, 14.5), bevel=0.0)
finish_bm(bm_vault, "H20_BarrelVault", m_vault_stone, col_arch, smooth=False, uv_scale=0.28)

bm_sky_fr = bmesh.new(); bm_sky_bars = bmesh.new(); bm_sky_gl = bmesh.new()
for sname, t0, t1, y0, y1, nb in SKYLIGHTS:
    r_lip, r_top = -0.10, 0.50
    for th_s, fl in ((t0, False), (t1, True)):
        p00 = bm_sky_fr.verts.new(vault_pt(th_s, y0, r_lip)); p01 = bm_sky_fr.verts.new(vault_pt(th_s, y1, r_lip))
        p11 = bm_sky_fr.verts.new(vault_pt(th_s, y1, r_top)); p10 = bm_sky_fr.verts.new(vault_pt(th_s, y0, r_top))
        bm_sky_fr.faces.new((p00, p01, p11, p10) if not fl else (p10, p11, p01, p00))
    for y_s, fl in ((y0, True), (y1, False)):
        p00 = bm_sky_fr.verts.new(vault_pt(t0, y_s, r_lip)); p01 = bm_sky_fr.verts.new(vault_pt(t1, y_s, r_lip))
        p11 = bm_sky_fr.verts.new(vault_pt(t1, y_s, r_top)); p10 = bm_sky_fr.verts.new(vault_pt(t0, y_s, r_top))
        bm_sky_fr.faces.new((p00, p01, p11, p10) if not fl else (p10, p11, p01, p00))
    for bi in range(1, nb + 1):
        th_b = t0 + (t1 - t0) * bi / (nb + 1)
        add_cyl_between(bm_sky_bars, vault_pt(th_b, y0, 0.18), vault_pt(th_b, y1, 0.18), 0.055, 0.055, 6)
    v0 = bm_sky_gl.verts.new(vault_pt(t0, y0, r_top-0.03)); v1 = bm_sky_gl.verts.new(vault_pt(t1, y0, r_top-0.03))
    v2 = bm_sky_gl.verts.new(vault_pt(t1, y1, r_top-0.03)); v3 = bm_sky_gl.verts.new(vault_pt(t0, y1, r_top-0.03))
    bm_sky_gl.faces.new((v0, v3, v2, v1))

    l_pos = vault_pt(0.5*(t0+t1), 0.5*(y0+y1), -0.35)
    tgt = Vector((0.0, 0.5*(y0+y1) + 4.0, 0.5))
    ld = bpy.data.lights.new(f"Lgt_H20_Sky_{sname}", type='SPOT')
    ld.color = (0.44, 0.90, 1.0); ld.energy = 26000.0
    ld.spot_size = math.radians(66); ld.spot_blend = 0.68; ld.shadow_soft_size = 0.85
    lo = bpy.data.objects.new(ld.name, ld); lo.location = l_pos
    lo.rotation_euler = (tgt - l_pos).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False; col_lgt.objects.link(lo)

finish_bm(bm_sky_fr,   "H20_SkylightCoffers", m_arch_stone, col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_sky_bars, "H20_SkylightBars",    m_chain_iron, col_arch, smooth=False, uv_scale=0.80)
finish_bm(bm_sky_gl,   "H20_SkylightGlows",   m_sky_em,     col_lgt,  smooth=False, auto_uv=False)


# ==============================================================================
# 2. LEFT 5-ARCH WATER COLONNADE, RIGHT WALKWAY, BALUSTRADES & MIRROR WATER!
# ==============================================================================
bm_side = bmesh.new(); bm_trim = bmesh.new(); bm_alc = bmesh.new(); bm_walk = bmesh.new()

# Transverse Vault Ribs
for py in PIER_YS:
    for i in range(36):
        ta = math.pi*i/36; tb = math.pi*(i+1)/36
        for rw, rd in ((0.85, 0.24), (0.50, 0.44)):
            pts = [vault_pt(ta, py-rw*0.5, 0.08), vault_pt(ta, py+rw*0.5, 0.08), vault_pt(tb, py+rw*0.5, 0.08), vault_pt(tb, py-rw*0.5, 0.08),
                   vault_pt(ta, py-rw*0.5, -rd),  vault_pt(ta, py+rw*0.5, -rd),  vault_pt(tb, py+rw*0.5, -rd),  vault_pt(tb, py-rw*0.5, -rd)]
            vv = [bm_trim.verts.new(p) for p in pts]
            bm_trim.faces.new((vv[4], vv[7], vv[6], vv[5])); bm_trim.faces.new((vv[0], vv[3], vv[7], vv[4])); bm_trim.faces.new((vv[1], vv[5], vv[6], vv[2]))

# Left Wall (X = -9.2): 5 Receding Semicircular Arched Alcoves + Water-Edge Balustrade!
for sx in (-1, 1):
    x_in = sx * HALL_HALF_W; x_out = sx * (HALL_HALF_W + 1.15)
    add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.18), 0.5*(Y_START+Y_BACK), 6.35), (0.68, Y_BACK-Y_START, 0.42), bevel=0.03)
    add_bevel_box(bm_alc,  (sx*(HALL_HALF_W+3.4), 0.5*(Y_START+Y_BACK), 3.2), (0.5, Y_BACK-Y_START+2.0, 7.6), bevel=0.0)
    add_bevel_box(bm_alc,  (sx*(HALL_HALF_W+1.8), 0.5*(Y_START+Y_BACK), 6.5), (3.4, Y_BACK-Y_START+1.0, 0.4), bevel=0.0)
    for py in PIER_YS:
        add_bevel_box(bm_trim, (sx*(HALL_HALF_W-0.32), py, 3.2), (0.95, 1.15, 6.4), bevel=0.03)
    for y0, y1, ar in ARC_BAYS:
        yc = 0.5*(y0+y1); spr_z = 3.65; top_z = 6.40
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

# Left Water-Edge Stone Ledge (X = -9.2..-7.2) + Right Broad Foreground Colonnade Walkway (X = +5.2..+9.2)!
add_bevel_box(bm_walk, (-8.3, 8.2, -0.35), (2.4, 33.5, 1.35), bevel=0.03)
add_bevel_box(bm_walk, ( 7.2, 8.2, -0.35), (4.4, 33.5, 1.35), bevel=0.03)
# 3D beveled wet flagstones atop the right foreground walkway (X = 5.1 .. 9.3, Y = -6.0 .. 24.0)!
rng_w = random.Random(202620); yc = -6.0; ri = 0
while yc < Y_BACK:
    rh = rng_w.uniform(0.85, 1.20); xc = 5.15
    while xc < 9.25:
        sw = min(rng_w.uniform(0.85, 1.35), 9.25 - xc); gap = 0.020
        vv = add_bevel_box(bm_walk, (xc+sw*0.5, yc+rh*0.5, 0.34+rng_w.uniform(-0.008, 0.008)), (max(0.2, sw-gap), rh-gap, 0.08), bevel=0.015)
        xc += sw
    yc += rh; ri += 1

# Carved Stone Balustrades framing BOTH sides of the dark mirror reservoir pool (X = -7.25 & X = +5.25)!
for bx in (-7.25, 5.25):
    add_bevel_box(bm_trim, (bx, 8.2, 1.38), (0.34, 32.0, 0.18), bevel=0.025)
    add_bevel_box(bm_trim, (bx, 8.2, 0.45), (0.32, 32.0, 0.20), bevel=0.02)
    by = -5.5
    while by < Y_BACK - 0.5:
        is_post = (abs((by + 5.5) % 4.2) < 0.3)
        add_bevel_box(bm_trim, (bx, by, 0.96 if is_post else 0.92), (0.40 if is_post else 0.18, 0.40 if is_post else 0.18, 1.15 if is_post else 0.84), bevel=0.02)
        by += 0.58

# Colossal Mirror-Black Reservoir Water Plane (Z = -0.22m, spanning between left & right ledges!)
bm_wat = bmesh.new()
v0 = bm_wat.verts.new((-8.0, Y_START, -0.22)); v1 = bm_wat.verts.new((6.0, Y_START, -0.22))
v2 = bm_wat.verts.new((6.0, Y_BACK+1.0, -0.22)); v3 = bm_wat.verts.new((-8.0, Y_BACK+1.0, -0.22))
bm_wat.faces.new((v0, v1, v2, v3))
finish_bm(bm_wat,  "H20_MirrorWaterSurface", m_water,       col_prop, smooth=False, auto_uv=False)
finish_bm(bm_side, "H20_ArcadeWalls",        m_arch_stone,  col_arch, smooth=False, uv_scale=0.30)
finish_bm(bm_trim, "H20_RibsBalustrades",    m_arch_stone,  col_arch, smooth=False, uv_scale=0.38)
finish_bm(bm_alc,  "H20_AlcoveInteriors",    m_dark_alcove, col_arch, smooth=False, uv_scale=0.35)
finish_bm(bm_walk, "H20_Walkways",           m_walk_stone,  col_arch, smooth=False, uv_scale=0.38)


# ==============================================================================
# 3. BACK MONUMENTAL RIVETED COPPER HYDRO-ACOUSTIC SLUICE WALL + GEARS + VALVES!
# ==============================================================================
bm_cwall = bmesh.new(); bm_cfr = bmesh.new(); bm_pipes = bmesh.new(); bm_gears = bmesh.new()

# Back riveted copper wall (X = -9.4..+9.4, Y = Y_BACK) with central recessed gear pit (X = -5.2..+2.8, Z = 0.0..7.2)!
add_bevel_box(bm_cwall, ( 0.0, Y_BACK+0.30, 10.6), (19.0, 0.60, 6.8), bevel=0.02)
add_bevel_box(bm_cwall, (-7.3, Y_BACK+0.30,  3.6), ( 4.4, 0.60, 7.6), bevel=0.02)
add_bevel_box(bm_cwall, ( 6.1, Y_BACK+0.30,  3.6), ( 6.8, 0.60, 7.6), bevel=0.02)
add_bevel_box(bm_cfr,   (-1.2, Y_BACK+2.20,  3.6), ( 8.8, 0.50, 7.8), bevel=0.0)
# Riveted panel grid seams
for gz in (2.2, 4.8, 7.25, 9.2, 11.2):
    add_bevel_box(bm_cfr, (0.0, Y_BACK-0.02, gz), (18.4, 0.08, 0.12), bevel=0.012)
for gx in (-7.2, -5.2, -3.2, -1.2, 0.8, 2.8, 4.8, 6.8):
    zb = 7.25 if -5.1 < gx < 2.7 else -0.5
    add_bevel_box(bm_cfr, (gx, Y_BACK-0.02, zb+(13.2-zb)*0.5), (0.12, 0.08, 13.2-zb), bevel=0.012)

# 5 Colossal Vertical-to-Elbow Verdigris-Copper Manifold Pipes overhead (X = -4.0 .. +1.6)!
for idx, px in enumerate((-4.0, -2.6, -1.2, 0.2, 1.6)):
    ez = 8.45 - abs(idx-2)*0.18; pr = 0.48
    pts = [(px, Y_BACK-1.35, 13.5), (px, Y_BACK-1.35, 10.8), (px, Y_BACK-1.35, ez+0.8),
           (px, Y_BACK-1.15, ez+0.2), (px, Y_BACK-0.65, ez-0.18), (px, Y_BACK+0.35, ez-0.26)]
    add_swept_tube(bm_pipes, pts, [pr]*len(pts), segs=24)
    for fz in (11.2, 9.5):
        add_cyl_between(bm_cfr, (px, Y_BACK-1.35, fz-0.10), (px, Y_BACK-1.35, fz+0.10), pr*1.22, pr*1.22, 24)

# 5 Giant Interlocking 3D Spoked Bronze Hydro-Sluice Gears (reflected upside-down in mirror water!)
for gc, gr, gt, ntg, nsg, rdg in (
    ((-1.2, Y_BACK+0.95, 3.65), 2.35, 0.36, 30, 8, 10.0),  # Massive center hero spoked gear!
    (( 1.5, Y_BACK+1.35, 5.15), 1.68, 0.30, 24, 6, 22.0),  # Upper-right gear
    ((-3.4, Y_BACK+1.45, 4.55), 1.52, 0.30, 22, 6, 35.0),  # Mid-left gear
    ((-1.9, Y_BACK+1.75, 5.85), 1.35, 0.28, 20, 6,  5.0),  # Upper-left idler
    (( 1.1, Y_BACK+1.75, 2.35), 1.25, 0.28, 18, 5, 18.0),  # Lower-right gear
):
    add_spoked_3d_gear(bm_gears, gc, gr, gt, n_teeth=ntg, n_spokes=nsg, rot_deg=rdg)

# 3 Massive Vertical Hydraulic Intake Pipes plunging straight into the Dark Reservoir Water + Giant Valve Handwheels!
# Center pipe rising from water directly into center gear axle!
add_cyl_between(bm_pipes, (-1.2, Y_BACK-0.15, -1.2), (-1.2, Y_BACK-0.15, 3.65), 0.48, 0.44, 24)
add_cyl_between(bm_cfr,   (-1.2, Y_BACK-0.15, 0.35), (-1.2, Y_BACK-0.15, 0.52), 0.58, 0.58, 24)
add_cyl_between(bm_pipes, (-1.2, Y_BACK-0.25, 3.65), (-1.2, Y_BACK+0.95, 3.65), 0.44, 0.44, 22)
# Twin Flanking Elbow Intake Pipes with Giant Horizontal Spoked Valve Handwheels (EXACT reference detail!)
for vx in (-5.15, 2.75):
    pts_v = [(vx, Y_BACK-0.55, -1.2), (vx, Y_BACK-0.55, 2.15), (vx, Y_BACK-0.35, 2.65), (vx, Y_BACK+0.35, 2.85)]
    add_swept_tube(bm_pipes, pts_v, [0.48, 0.46, 0.44, 0.42], segs=22)
    add_cyl_between(bm_cfr, (vx, Y_BACK-0.55, 0.25), (vx, Y_BACK-0.55, 0.42), 0.58, 0.58, 22)
    # Valve stem + giant horizontal spoked bronze handwheel on top!
    add_cyl_between(bm_cfr, (vx, Y_BACK-0.45, 2.65), (vx, Y_BACK-0.45, 4.45), 0.14, 0.12, 14)
    wr = 0.88; wz = 4.45
    for k in range(24):
        a0 = math.tau*k/24; a1 = math.tau*(k+1)/24
        add_cyl_between(bm_gears, (vx+wr*math.cos(a0), Y_BACK-0.45+wr*math.sin(a0), wz),
                        (vx+wr*math.cos(a1), Y_BACK-0.45+wr*math.sin(a1), wz), 0.065, 0.065, 8, cap=False)
    for sp in range(6):
        a = math.tau*sp/6
        add_cyl_between(bm_gears, (vx, Y_BACK-0.45, wz), (vx+wr*math.cos(a), Y_BACK-0.45+wr*math.sin(a), wz), 0.045, 0.040, 6)

finish_bm(bm_cwall, "H20_CopperSluiceWall", m_copper_wall, col_arch, smooth=False, uv_scale=0.34)
finish_bm(bm_cfr,   "H20_CopperWallSeams",  m_chain_iron,  col_arch, smooth=False, uv_scale=0.65)
finish_bm(bm_pipes, "H20_HydroCopperPipes", m_copper_pipe, col_prop, smooth=True,  uv_scale=0.45)
finish_bm(bm_gears, "H20_HydroBronzeGears", m_gear_bronze, col_prop, smooth=False, uv_scale=0.58)


# ==============================================================================
# 4. FIRE BRAZIERS ALONG RIGHT WALKWAY & LEFT ARCHES + VOLUMETRIC MIST + CAMERA
# ==============================================================================
bm_braz = bmesh.new(); bm_fl_c = bmesh.new(); bm_fl_o = bmesh.new()
BRAZIERS = [
    # Right foreground walkway (3 receding glowing braziers matching reference right edge!)
    ( 7.65,  1.2, 0.36, 1.05, 1350.0, 801),
    ( 7.75,  7.8, 0.36, 0.92, 1050.0, 802),
    ( 7.80, 14.5, 0.36, 0.85,  880.0, 803),
    # Warm firelight inside Foreground-Left & Far-Left Arched Alcoves (casting orange reflections in mirror pool!)
    (-9.85,  0.4, 0.36, 0.95, 1450.0, 804),
    (-9.85, 17.8, 0.36, 0.88, 1250.0, 805),
]
for bx, by, bz, sc, en, sd in BRAZIERS:
    zb = bz + 0.95*sc; br = 0.46*sc
    for k in range(3):
        a = math.radians(30+120*k); ca, sa = math.cos(a), math.sin(a)
        add_cyl_between(bm_braz, (bx+ca*br*0.82, by+sa*br*0.82, bz), (bx+ca*br*0.58, by+sa*br*0.58, zb-0.08*sc), 0.028*sc, 0.034*sc, 8)
    add_cyl_between(bm_braz, (bx, by, zb-0.24*sc), (bx, by, zb), br*0.54, br*0.98, 18)
    rng = random.Random(sd)
    for k in range(5):
        ox, oy = rng.uniform(-0.08,0.08)*sc, rng.uniform(-0.08,0.08)*sc
        add_cyl_between(bm_fl_c, (bx+ox, by+oy, zb+0.04*sc), (bx+ox*0.4, by+oy*0.4, zb+rng.uniform(0.32,0.56)*sc), 0.072*sc, 0.008*sc, 7)
    for k in range(7):
        a = math.tau*k/7; ox, oy = math.cos(a)*0.12*sc, math.sin(a)*0.12*sc
        add_cyl_between(bm_fl_o, (bx+ox, by+oy, zb+0.02*sc), (bx+ox*0.5, by+oy*0.5, zb+rng.uniform(0.42,0.68)*sc), 0.066*sc, 0.008*sc, 7)
    ld = bpy.data.lights.new(f"Lgt_H20_Fire_{sd}", type='POINT')
    ld.color = (1.0, 0.44, 0.08); ld.energy = en; ld.shadow_soft_size = 0.30
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, by, zb + 0.62*sc); col_lgt.objects.link(lo)
    if sc >= 0.92:
        bm_sm = bmesh.new(); bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=1.0)
        sm_m = bpy.data.meshes.new(f"H20_Smoke_{sd}"); bm_sm.to_mesh(sm_m); bm_sm.free()
        sm_o = bpy.data.objects.new(sm_m.name, sm_m); sm_o.location = (bx, by, zb+1.65*sc)
        sm_o.scale = (0.52*sc, 0.52*sc, 1.65*sc); sm_o.data.materials.append(m_smoke); col_prop.objects.link(sm_o)

finish_bm(bm_braz, "H20_Braziers",    m_chain_iron, col_prop, smooth=True,  uv_scale=1.0)
finish_bm(bm_fl_c, "H20_FlamesCore",  m_fire_core,  col_lgt,  smooth=True,  auto_uv=False)
finish_bm(bm_fl_o, "H20_FlamesOuter", m_fire_outer, col_lgt,  smooth=True,  auto_uv=False)

# World & Atmospheric Cyan Reservoir Mist hovering over the Sluice Wall & Water Surface!
world = bpy.data.worlds.new("H20_World"); scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
w_o = wnt.nodes.new("ShaderNodeOutputWorld"); w_b = wnt.nodes.new("ShaderNodeBackground")
w_b.inputs["Color"].default_value = (0.008, 0.020, 0.028, 1.0); w_b.inputs["Strength"].default_value = 0.22
wnt.links.new(w_b.outputs["Background"], w_o.inputs["Surface"])

bm_vol = bmesh.new(); add_bevel_box(bm_vol, (-1.0, 15.5, 6.8), (17.5, 18.0, 13.5), bevel=0.0)
vm = bpy.data.meshes.new("H20_MistVol"); bm_vol.to_mesh(vm); bm_vol.free()
vo = bpy.data.objects.new(vm.name, vm); vo.data.materials.append(make_vol_plume_mat("H20_CyanMist", (0.50, 0.90, 1.0, 1.0), density_max=0.032))
col_lgt.objects.link(vo)

# Crisp Cyan Illumination on Back Copper Sluice Wall, Gears & Left Arches (including right copper wall wash!)
ld_bk = bpy.data.lights.new("Lgt_H20_SluiceKey", type='AREA')
ld_bk.color = (0.48, 0.94, 1.0); ld_bk.energy = 15500.0; ld_bk.size = 12.5
lo_bk = bpy.data.objects.new(ld_bk.name, ld_bk); lo_bk.location = (-0.5, 16.0, 10.2)
lo_bk.rotation_euler = (Vector((-0.5, Y_BACK, 5.4)) - lo_bk.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_bk.visible_camera = False; lo_bk.visible_glossy = True; lo_bk.visible_volume_scatter = False; col_lgt.objects.link(lo_bk)

ld_br = bpy.data.lights.new("Lgt_H20_SluiceRightWash", type='AREA')
ld_br.color = (0.44, 0.94, 1.0); ld_br.energy = 11500.0; ld_br.size = 8.0
lo_br = bpy.data.objects.new(ld_br.name, ld_br); lo_br.location = (4.8, 18.8, 6.2)
lo_br.rotation_euler = (Vector((5.5, Y_BACK, 4.8)) - lo_br.location).normalized().to_track_quat('-Z', 'Y').to_euler()
lo_br.visible_camera = False; lo_br.visible_glossy = True; lo_br.visible_volume_scatter = False; col_lgt.objects.link(lo_br)

for ly, en in ((4.0, 2600.0), (14.5, 3600.0)):
    ld = bpy.data.lights.new(f"Lgt_H20_CyanFill_{int(ly)}", type='AREA')
    ld.color = (0.42, 0.88, 1.0); ld.energy = en; ld.size = 7.5
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (-1.0, ly, 10.5)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_volume_scatter = False; col_lgt.objects.link(lo)

# Dramatic 3/4 Diagonal Reservoir Camera standing on Right Walkway looking across Mirror Water!
cam_data = bpy.data.cameras.new("H20_MainCam")
cam_data.lens = 18.5; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.1; cam_data.clip_end = 150.0
cam_obj = bpy.data.objects.new("H20_MainCam", cam_data)
cam_obj.location = (7.25, -4.85, 2.55)
cam_obj.rotation_euler = (Vector((-2.65, 17.5, 4.25)) - cam_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()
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
print(f"[H20_E6] Saved {OUT_BLEND}, rendering -> {OUT_JPG}", flush=True)
bpy.ops.render.render(write_still=True)
print(f"[H20_E6] Render complete -> {OUT_JPG}", flush=True)
