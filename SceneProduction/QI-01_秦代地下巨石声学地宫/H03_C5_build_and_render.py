# -*- coding: utf-8 -*-
"""
QI-01 v12.10 Scene 03/50: H03_C5_东司声署铜器修缮室 (1-to-1 Reference Art AAA Reconstruction)
Matches H03_C5_东司声署铜器修缮室.jpg at full H01/H02 v12.10 movie-grade pure-physical standard:
- 22m x 22m x 12.5m cavernous workshop viewed from exact 45-deg corner diagonal camera
- Centerpiece HERO: Giant J-curved sculpted bronze acoustic horn suspended on 3 heavy forged iron chains
  directly above a glowing sunken circular molten forge pit!
- Left Wall: Dual parallel giant flanged verdigris bronze acoustic pipes + 3-bell repair bench + warm recessed arch
- Right Wall: Glowing cyan misty semicircular stone archway + 5-tier parts shelf + leaning bronze spoked gear + foreground curved bronze elbow pipe
- Ceiling: 5x5 3-tier nested coffered stone ceiling with 3 glowing barred cyan skylight grates!
- Foreground: Twin carved cloud-relief stone workbenches + tripod bronze brazier + wet mossy 3D flagstones + rubble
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

OUT_BLEND = os.path.join(V12_DIR, "H03_C5_东司声署铜器修缮室_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H03_C5_东司声署铜器修缮室_v12.jpg")
os.makedirs(V12_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H03_Architecture")
col_prop = bpy.data.collections.new("02_H03_WorkshopProps")
col_lgt = bpy.data.collections.new("03_H03_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# H03 v23.2 Cinema Photorealism Materials: fine weathered Qin blue-slate ashlar + lush mossy wet flagstones
mats["ashlar"] = lib.make_v23_qin_ashlar("H03_v23_ColdQinAshlar", uv_scale=0.72, value=0.84, bump_str=0.76)

for node in mats["bamboo_shelf"].node_tree.nodes:
    if node.type == 'VALTORGB':
        elems = node.color_ramp.elements
        if len(elems) >= 2:
            elems[0].color = (0.09, 0.058, 0.026, 1.0)
            elems[1].color = (0.26, 0.175, 0.075, 1.0)

# Precision-cast antique Qin verdigris bronze with crisp micro-embossed cloud relief bump (NO lumpy clay displace!)
m_horn = bpy.data.materials.new("H03_v15_CastHornBronze")
m_horn.use_nodes = True
nth = m_horn.node_tree
nth.nodes.clear()
h_out = nth.nodes.new("ShaderNodeOutputMaterial")
h_bsdf = nth.nodes.new("ShaderNodeBsdfPrincipled")
h_bsdf.inputs["Metallic"].default_value = 0.94
h_tc = nth.nodes.new("ShaderNodeTexCoord")
h_map = nth.nodes.new("ShaderNodeMapping")
h_map.inputs["Scale"].default_value = (4.5, 4.5, 4.5)
h_img = nth.nodes.new("ShaderNodeTexImage")
if os.path.exists(lib.TEX_REL):
    h_img.image = bpy.data.images.load(lib.TEX_REL, check_existing=True)
    h_img.image.colorspace_settings.name = 'Non-Color'
h_bump = nth.nodes.new("ShaderNodeBump")
h_bump.inputs["Strength"].default_value = 0.58
h_bump.inputs["Distance"].default_value = 0.025
h_ao = nth.nodes.new("ShaderNodeAmbientOcclusion")
h_ao.inputs["Distance"].default_value = 0.45
h_ns = nth.nodes.new("ShaderNodeTexNoise")
h_ns.inputs["Scale"].default_value = 6.0
h_ns.inputs["Detail"].default_value = 5.0
h_cr = nth.nodes.new("ShaderNodeValToRGB")
h_cr.color_ramp.elements[0].position = 0.25
h_cr.color_ramp.elements[0].color = (0.042, 0.052, 0.042, 1.0)  # deep oxidized bronze
h_cr.color_ramp.elements[1].position = 0.78
h_cr.color_ramp.elements[1].color = (0.14, 0.16, 0.10, 1.0)     # warm antique verdigris-gold sheen
h_mix = nth.nodes.new("ShaderNodeMix")
h_mix.data_type = 'RGBA'
h_mix.blend_type = 'MULTIPLY'
h_mix.inputs["Factor"].default_value = 0.65
h_rcr = nth.nodes.new("ShaderNodeValToRGB")
h_rcr.color_ramp.elements[0].position = 0.2
h_rcr.color_ramp.elements[0].color = (0.24, 0.24, 0.24, 1.0)
h_rcr.color_ramp.elements[1].position = 0.8
h_rcr.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)
nth.links.new(h_tc.outputs["UV"], h_map.inputs["Vector"])
nth.links.new(h_map.outputs["Vector"], h_img.inputs["Vector"])
nth.links.new(h_img.outputs["Color"], h_bump.inputs["Height"])
nth.links.new(h_bump.outputs["Normal"], h_bsdf.inputs["Normal"])
nth.links.new(h_tc.outputs["Object"], h_ns.inputs["Vector"])
nth.links.new(h_ns.outputs["Fac"], h_cr.inputs["Fac"])
nth.links.new(h_ns.outputs["Fac"], h_rcr.inputs["Fac"])
nth.links.new(h_cr.outputs["Color"], h_mix.inputs["A"])
nth.links.new(h_ao.outputs["Color"], h_mix.inputs["B"])
nth.links.new(h_mix.outputs["Result"], h_bsdf.inputs["Base Color"])
nth.links.new(h_rcr.outputs["Color"], h_bsdf.inputs["Roughness"])
nth.links.new(h_bsdf.outputs["BSDF"], h_out.inputs["Surface"])
mats["horn_bronze"] = m_horn

m_gear = bpy.data.materials.new("H03_v15_DarkBronzeGear")
m_gear.use_nodes = True
bsdf_g = m_gear.node_tree.nodes["Principled BSDF"]
bsdf_g.inputs["Base Color"].default_value = (0.048, 0.056, 0.044, 1.0)
bsdf_g.inputs["Metallic"].default_value = 0.88
bsdf_g.inputs["Roughness"].default_value = 0.56
mats["gear_bronze"] = m_gear

m_iron = bpy.data.materials.new("V12_ForgedIron")
m_iron.use_nodes = True
bsdf_i = m_iron.node_tree.nodes["Principled BSDF"]
bsdf_i.inputs["Base Color"].default_value = (0.04, 0.045, 0.05, 1.0)
bsdf_i.inputs["Metallic"].default_value = 0.90
bsdf_i.inputs["Roughness"].default_value = 0.44
mats["iron"] = m_iron

m_molten = bpy.data.materials.new("V12_MoltenForge")
m_molten.use_nodes = True
nt = m_molten.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.34, 0.02, 1.0)
em.inputs["Strength"].default_value = 24.0
nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
mats["molten"] = m_molten

RELIEF_TEX = bpy.data.textures.new("H03_QinReliefTex", type='IMAGE')
if os.path.exists(lib.TEX_REL):
    RELIEF_TEX.image = bpy.data.images.load(lib.TEX_REL, check_existing=True)
    RELIEF_TEX.image.colorspace_settings.name = 'Non-Color'
    RELIEF_TEX.extension = 'REPEAT'

def add_3d_relief_panel(name, x1, x2, y1, y2, z1, z2, mat, col, disp_strength=0.045, subdiv_levels=3, uv=0.65):
    obj = lib.add_bevel_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.016, uv=uv)
    if obj is not None:
        sub = obj.modifiers.new("Subdiv", 'SUBSURF')
        sub.subdivision_type = 'SIMPLE'
        sub.levels = subdiv_levels
        sub.render_levels = subdiv_levels
        disp = obj.modifiers.new("ReliefDisp", 'DISPLACE')
        disp.texture = RELIEF_TEX
        disp.texture_coords = 'UV'
        disp.strength = disp_strength
        disp.mid_level = 0.45
    return obj

# ==============================================================================
# HELPER BUILDERS: FORGED IRON CHAIN, FLANGED BRONZE PIPE, QIN BELL, SPOKED GEAR
# ==============================================================================
def add_chain(x, y, z0, z1):
    stride = 0.32
    count = max(1, int((z1 - z0) / stride))
    bm = bmesh.new()
    for zi in range(count):
        zz = z0 + zi * stride
        if zi % 2 == 0:
            for dx in (-0.07, 0.07):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x + dx, y, zz + 0.18)) @ Matrix.Diagonal((0.045, 0.045, 0.36, 1.0)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, zz + 0.32)) @ Matrix.Diagonal((0.18, 0.045, 0.055, 1.0)))
        else:
            for dy in (-0.07, 0.07):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y + dy, zz + 0.18)) @ Matrix.Diagonal((0.045, 0.045, 0.36, 1.0)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, zz + 0.32)) @ Matrix.Diagonal((0.045, 0.18, 0.055, 1.0)))
    lib.finalize("IronChain", bm, (0, 0, 0), mats["iron"], col_prop)

def add_flanged_pipe(p1, p2, r=0.58):
    v1, v2 = Vector(p1), Vector(p2)
    d = v2 - v1
    length = d.length
    q = d.to_track_quat('Z', 'Y')
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=length)
    o = lib.finalize("BronzePipe", bm, (v1 + v2) * 0.5, mats["bronze_verd"], col_prop, uv=0.35, smooth=True)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = q
    n_fl = max(2, int(length / 3.4))
    for i in range(1, n_fl):
        pos = v1.lerp(v2, i / n_fl)
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, segments=24, radius1=r * 1.18, radius2=r * 1.18, depth=0.22)
        fo = lib.finalize("PipeFlange", bm_f, pos, mats["bronze_gold"], col_prop, uv=0.4, smooth=True)
        fo.rotation_mode = 'QUATERNION'
        fo.rotation_quaternion = q

def add_qin_bell(x, y, z_mouth, r=0.55, h=1.25):
    bm = bmesh.new()
    segs = 20
    prof = [(0.0, 1.04), (0.12, 0.96), (0.36, 0.86), (0.42, 0.90), (0.72, 0.72), (0.94, 0.58), (1.0, 0.40)]
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * rr, math.sin(j * math.tau / segs) * r * rr, t * h)) for j in range(segs)] for t, rr in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("QinBell", bm, (x, y, z_mouth), mats["bronze_verd"], col_prop, uv=0.5, smooth=True)

def add_spoked_gear(loc, r=1.45, teeth=18, rot=(math.radians(90), 0, 0)):
    bm = bmesh.new()
    # Hub
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r * 0.26, radius2=r * 0.26, depth=0.26)
    # Outer rim + teeth + 6 spokes in XY plane (then rotated by rot)
    for i in range(teeth):
        a = i * math.tau / teeth
        rx, ry = math.cos(a) * r * 0.88, math.sin(a) * r * 0.88
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((rx, ry, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((r * 0.22, r * 0.34, 0.20, 1.0)))
        tx, ty = math.cos(a) * (r + 0.12), math.sin(a) * (r + 0.12)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((tx, ty, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.20, 0.18, 0.18, 1.0)))
    for si in range(6):
        sa = si * math.tau / 6.0
        sx, sy = math.cos(sa) * r * 0.45, math.sin(sa) * r * 0.45
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, sy, 0)) @ Matrix.Rotation(sa, 4, 'Z') @ Matrix.Diagonal((r * 0.85, 0.16, 0.16, 1.0)))
    lib.finalize("BronzeGear", bm, loc, mats["gear_bronze"], col_prop, rot=rot)

def add_giant_curved_horn(center, rot_z=math.radians(-42)):
    """HERO CENTERPIECE: Precision-cast J-curved Qin bronze acoustic horn with sharp raised collar bands,
    double-beveled flared bell lip, and crisp micro-embossed cloud-dragon relief (ZERO lumpy clay artifacts!)."""
    bm = bmesh.new()
    steps = 56
    segs = 36
    rings = []
    pts = []
    rads = []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(188.0 + t * 146.0)
        R_curve = 3.15
        px = math.cos(ang) * R_curve
        pz = math.sin(ang) * R_curve + 1.85
        r = 0.24 + 1.24 * (t ** 2.15)
        # Sharp precision-cast raised bronze collar bands (箍环)
        for c in (0.16, 0.36, 0.58, 0.78, 0.92):
            if abs(t - c) < 0.012:
                r *= 1.08
        if t > 0.965:
            r *= 1.11  # Thick precision-flared bell mouth rim!
        pts.append(Vector((px, 0.0, pz)))
        rads.append(r)

    for i in range(steps + 1):
        p = pts[i]
        tang = (pts[min(steps, i + 1)] - pts[max(0, i - 1)]).normalized()
        side = Vector((0.0, 1.0, 0.0))
        norm = tang.cross(side).normalized()
        r = rads[i]
        rings.append([bm.verts.new(p + (side * math.cos(j * math.tau / segs) + norm * math.sin(j * math.tau / segs)) * r) for j in range(segs)])

    for i in range(steps):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))

    # Thick double-beveled hollow bell mouth opening with deep dark acoustic bore!
    t_end = (pts[-1] - pts[-2]).normalized()
    n_end = t_end.cross(Vector((0, 1, 0))).normalized()
    inner_ring = [bm.verts.new(pts[-1] + (Vector((0, 1, 0)) * math.cos(j * math.tau / segs) + n_end * math.sin(j * math.tau / segs)) * (rads[-1] * 0.84)) for j in range(segs)]
    deep_ring = [bm.verts.new(pts[-6] + (Vector((0, 1, 0)) * math.cos(j * math.tau / segs) + n_end * math.sin(j * math.tau / segs)) * (rads[-6] * 0.74)) for j in range(segs)]
    for j in range(segs):
        jn = (j + 1) % segs
        bm.faces.new((rings[-1][j], rings[-1][jn], inner_ring[jn], inner_ring[j]))
        bm.faces.new((inner_ring[j], inner_ring[jn], deep_ring[jn], deep_ring[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("Hero_GiantBronzeHorn", bm, center, mats["horn_bronze"], col_prop, uv=0.75, smooth=True, rot=(0, 0, rot_z))
    mat_w = Matrix.Translation(center) @ Matrix.Rotation(rot_z, 4, 'Z')
    return (mat_w @ pts[8], mat_w @ pts[22], mat_w @ pts[44], mat_w @ pts[50])

# ==============================================================================
# 1. VAST 22m x 22m FLOOR WITH 1.04m x 0.90m 3D WET MOSSY FLAGSTONES & ENCLOSING WALLS
# ==============================================================================
W = 22.0
lib.add_3d_flagstone_paving(-1.5, W + 0.5, -1.5, W + 7.5, 0.0, mats, col_arch, tile_w=1.04, tile_h=0.90)

# Outer backing walls (split Wall_West around Y=9.8..14.0 for a true deep dark recessed archway!)
lib.add_bevel_box("Wall_West_S", -1.4, 0.2, -1.5, 9.8, 0.0, 12.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Wall_West_N", -1.4, 0.2, 14.0, W + 0.6, 0.0, 12.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Wall_West_ArchTop", -1.4, 0.2, 9.8, 14.0, 5.2, 12.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Wall_West_RecessBack", -4.2, -3.4, 9.4, 14.4, 0.0, 6.2, mats["ceiling"], col_arch, 0.02)
lib.add_bevel_box("Wall_North_W", -1.2, 4.4, W - 0.6, W + 0.8, 0.0, 12.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Wall_North_E", 10.2, W + 0.8, W - 0.6, W + 0.8, 0.0, 12.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Wall_East", W - 0.6, W + 1.0, -1.5, W + 0.8, 0.0, 12.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Wall_South", -1.2, W + 1.0, -2.2, -1.2, 0.0, 12.6, mats["ashlar"], col_arch, 0.03)

# ==============================================================================
# 2. LEFT WALL (X=0): DUAL GIANT FLANGED BRONZE PIPES + 3-BELL BENCH + DARK ARCH
# ==============================================================================
# Dual giant horizontal flanged verdigris bronze acoustic pipes bolted along the West wall!
add_flanged_pipe((0.75, 0.5, 5.2), (0.75, 21.2, 5.2), r=0.58)
add_flanged_pipe((0.75, 0.5, 7.1), (0.75, 21.2, 7.1), r=0.58)
# Wall pilasters along West wall
for py in (1.5, 8.6, 15.2, 21.4):
    lib.add_bevel_box("Pilaster_W", -0.2, 0.85, py - 0.65, py + 0.65, 0.0, 10.0, mats["relief"], col_arch, 0.035)
    bm_st = bmesh.new()
    bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Diagonal((3.5, 0.88, 0.82, 1.0)))
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("CorbelStrut_W", bm_st, (1.85, py, 10.85), mats["ashlar"], col_arch, rot=(0, math.radians(-38), 0))

# Far-left foreground bell-repair stone bench + 3 sculpted Qin Yongzhong bells!
lib.add_bevel_box("BellBench_Top", 0.4, 2.2, 2.2, 7.2, 1.05, 1.28, mats["relief"], col_prop, 0.025)
lib.add_bevel_box("BellBench_LegA", 0.5, 2.0, 2.6, 3.2, 0.0, 1.05, mats["ashlar"], col_prop, 0.02)
lib.add_bevel_box("BellBench_LegB", 0.5, 2.0, 6.2, 6.8, 0.0, 1.05, mats["ashlar"], col_prop, 0.02)
lib.add_bevel_box("BellRack_Beam", 0.9, 1.2, 2.4, 7.0, 3.2, 3.45, mats["bronze_dark"], col_prop, 0.02)
for by in (3.2, 4.7, 6.2):
    add_qin_bell(1.15, by, 1.35, r=0.52, h=1.22)
    add_chain(1.15, by, 2.60, 3.25)

# Mid-left true deep recessed semicircular archway with warm distant ember glow inside!
for i in range(12):
    am = math.pi * (i + 0.5) / 12.0
    vy = 11.9 + math.cos(am) * 2.15
    vz = 3.2 + math.sin(am) * 2.15
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.95, 0.62, 0.66, 1.0)))
    lib.finalize("DarkArch_Voussoir", bm, (0.25, vy, vz), mats["relief"], col_arch, rot=(am, 0, 0))
ld_da = bpy.data.lights.new("DarkArchEmber", type='POINT')
ld_da.energy = 650.0
ld_da.color = (1.0, 0.36, 0.05)
ld_da.shadow_soft_size = 0.35
lo_da = bpy.data.objects.new(ld_da.name, ld_da)
lo_da.location = (-2.2, 11.9, 1.8)
lo_da.visible_glossy = False
col_lgt.objects.link(lo_da)
lib.add_hero_brazier(1.35, 9.2, 0.0, mats, col_prop, col_lgt, scale=0.65, energy=1400.0)

# ==============================================================================
# 3. RIGHT WALL (NORTH WALL, Y=22): GLOWING CYAN ARCHWAY + 5-TIER PARTS SHELF + GEAR + ELBOW PIPE
# ==============================================================================
AX = 7.3
AR = 2.65
SPRING_Z = 5.10
for px in (3.7, 10.9, 17.6, 21.4):
    lib.add_bevel_box("Pilaster_N", px - 0.65, px + 0.65, W - 1.0, W + 0.4, 0.0, 10.0, mats["relief"], col_arch, 0.035)
    bm_st = bmesh.new()
    bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Diagonal((0.88, 3.5, 0.82, 1.0)))
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("CorbelStrut_N", bm_st, (px, W - 2.0, 10.85), mats["ashlar"], col_arch, rot=(math.radians(38), 0, 0))

# Glowing semicircular cyan archway on North wall (X = 4.65..9.95, Y = 22)!
for i in range(16):
    am = math.pi * (i + 0.5) / 16.0
    vx = AX + math.cos(am) * (AR + 0.42)
    vz = SPRING_Z + math.sin(am) * (AR + 0.42)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.78, 1.15, 0.82, 1.0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("ArchN_Voussoir", bm, (vx, W - 0.2, vz), mats["relief"], col_arch, rot=(0, -am, 0))
lib.add_bevel_box("ArchN_Spandrel", 3.6, 11.0, W - 0.8, W + 0.4, SPRING_Z + AR + 0.55, 11.4, mats["ashlar"], col_arch, 0.03)
# Vaulted glowing cyan corridor extending North beyond archway (Y = 22..29)
lib.add_bevel_box("CorrN_W", AX - AR - 1.0, AX - AR, W, W + 7.5, 0.0, SPRING_Z + 0.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("CorrN_E", AX + AR, AX + AR + 1.0, W, W + 7.5, 0.0, SPRING_Z + 0.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("CorrN_End", AX - AR - 1.0, AX + AR + 1.0, W + 7.2, W + 8.0, 0.0, 9.0, mats["ashlar"], col_arch, 0.03)
bm_vn = bmesh.new()
for i in range(14):
    a0, a1 = math.pi * i / 14, math.pi * (i + 1) / 14
    p = [Vector((math.cos(a0) * AR, -3.8, math.sin(a0) * AR)), Vector((math.cos(a1) * AR, -3.8, math.sin(a1) * AR)),
         Vector((math.cos(a1) * (AR + 0.8), -3.8, math.sin(a1) * (AR + 0.8))), Vector((math.cos(a0) * (AR + 0.8), -3.8, math.sin(a0) * (AR + 0.8)))]
    v = [bm_vn.verts.new(q) for q in p] + [bm_vn.verts.new(q + Vector((0, 7.6, 0))) for q in p]
    bm_vn.faces.new((v[0], v[1], v[5], v[4]))
bmesh.ops.recalc_face_normals(bm_vn, faces=bm_vn.faces)
lib.finalize("CorrN_Vault", bm_vn, (AX, W + 3.8, SPRING_Z), mats["ashlar"], col_arch, uv=0.28)
lib.add_bevel_box("CorrN_SkyGlow", AX - 1.3, AX + 1.3, W + 2.2, W + 5.2, SPRING_Z + AR + 0.05, SPRING_Z + AR + 0.25, mats["skylight"], col_arch, 0.0)
ld_arch = bpy.data.lights.new("ArchCyanSpot", type='SPOT')
ld_arch.energy = 230000.0
ld_arch.color = (0.48, 0.86, 1.0)
ld_arch.spot_size = math.radians(52.0)
ld_arch.spot_blend = 0.68
ld_arch.shadow_soft_size = 1.6
lo_arch = bpy.data.objects.new(ld_arch.name, ld_arch)
lo_arch.location = (AX, W + 3.8, 7.2)
lo_arch.rotation_euler = (Vector((AX + 0.8, 12.0, 0.5)) - Vector(lo_arch.location)).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(lo_arch)

# Right-hand 5-tier parts/scroll shelf bay (X = 11.5..17.0, Y = 21.8) + leaning spoked bronze gear!
lib.add_bevel_box("ShelfR_Dado", 11.4, 17.0, W - 1.15, W, 0.0, 0.85, mats["relief"], col_arch, 0.03)
lib.add_bevel_box("ShelfR_Crown", 11.3, 17.1, W - 1.25, W, 8.65, 9.15, mats["relief"], col_arch, 0.03)
rng = random.Random(303)
bm_brz = bmesh.new()
bm_bam = bmesh.new()
for ti, tz in enumerate((0.85, 2.38, 3.92, 5.46, 7.00)):
    if ti > 0:
        lib.add_bevel_box("ShelfR_Slab", 11.5, 16.9, W - 1.1, W, tz - 0.16, tz, mats["ashlar"], col_arch, 0.018)
    # Left half: bronze tubes; Right half: staggered bamboo/bronze rolls
    for row in range(3):
        bmesh.ops.create_cone(bm_brz, cap_ends=True, segments=12, radius1=0.11, radius2=0.11, depth=2.1,
                              matrix=Matrix.Translation((12.9, W - 0.55, tz + 0.12 + row * 0.23)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    for row in range(3):
        for ci in range(7 - row):
            m_sc = Matrix.Translation((14.6 + ci * 0.21 + row * 0.10, W - 0.52 + rng.uniform(-0.08, 0.08), tz + 0.10 + row * 0.17)) @ Matrix.Rotation(math.radians(90), 4, 'X')
            lib.add_hollow_scroll_to_bm(bm_bam, m_sc, r_out=0.09 * rng.uniform(0.88, 1.10), length=0.82, segs=12)
lib.finalize("ShelfR_Bronze", bm_brz, (0, 0, 0), mats["bronze_verd"], col_prop, smooth=True)
lib.finalize("ShelfR_Rolls", bm_bam, (0, 0, 0), mats["bamboo_shelf"], col_prop, smooth=True)
add_spoked_gear((17.6, 20.6, 1.55), r=1.45, teeth=18, rot=(math.radians(82), 0, math.radians(-18)))

# Huge curved foreground bronze elbow pipe descending at extreme top-right!
add_flanged_pipe((19.5, 12.8, 12.0), (19.5, 12.8, 6.2), r=0.72)

# ==============================================================================
# 4. 5x5 3-TIER NESTED COFFERED CEILING WITH 3 GLOWING BARRED SKYLIGHT GRATES!
# ==============================================================================
lib.add_bevel_box("Ceil_TopSlab", -1.0, W + 1.2, -1.5, W + 1.2, 12.75, 13.4, mats["ceiling"], col_arch, 0.0)
grid_coords = [0.8, 5.1, 9.4, 13.7, 18.0, 22.0]
for gx in grid_coords:
    lib.add_bevel_box("CofferTier1X", gx - 0.42, gx + 0.42, -0.5, W + 0.8, 11.30, 11.85, mats["ashlar"], col_arch, 0.025)
    lib.add_bevel_box("CofferTier2X", gx - 0.68, gx + 0.68, -0.5, W + 0.8, 11.85, 12.30, mats["relief"], col_arch, 0.02)
    lib.add_bevel_box("CofferTier3X", gx - 0.94, gx + 0.94, -0.5, W + 0.8, 12.30, 12.75, mats["ceiling"], col_arch, 0.02)
for gy in grid_coords:
    lib.add_bevel_box("CofferTier1Y", -0.5, W + 0.8, gy - 0.42, gy + 0.42, 11.30, 11.85, mats["ashlar"], col_arch, 0.025)
    lib.add_bevel_box("CofferTier2Y", -0.5, W + 0.8, gy - 0.68, gy + 0.68, 11.85, 12.30, mats["relief"], col_arch, 0.02)
    lib.add_bevel_box("CofferTier3Y", -0.5, W + 0.8, gy - 0.94, gy + 0.94, 12.30, 12.75, mats["ceiling"], col_arch, 0.02)

# 3 glowing barred cyan skylight grates along the left coffer bay + 1 at top-right (exact H03 signature!)
for sx, sy in ((2.95, 7.25), (2.95, 11.55), (2.95, 15.85), (15.85, 15.85)):
    lib.add_bevel_box("SkyGrateGlow", sx - 1.15, sx + 1.15, sy - 1.15, sy + 1.15, 12.55, 12.72, mats["skylight"], col_arch, 0.0)
    for bi in range(6):
        by = sy - 1.0 + bi * 0.40
        lib.add_bevel_box("SkyGrateBar", sx - 1.15, sx + 1.15, by - 0.05, by + 0.05, 12.38, 12.56, mats["iron"], col_arch, 0.0)
    ld_s = bpy.data.lights.new(f"BarredSkySpot_{int(sx)}_{int(sy)}", type='SPOT')
    ld_s.energy = 125000.0
    ld_s.color = (0.48, 0.86, 1.0)
    ld_s.spot_size = math.radians(54.0)
    ld_s.spot_blend = 0.72
    ld_s.shadow_soft_size = 1.6
    lo_s = bpy.data.objects.new(ld_s.name, ld_s)
    lo_s.location = (sx, sy, 12.1)
    lo_s.rotation_euler = (Vector((sx + 4.5, sy + 2.5, 1.0)) - Vector(lo_s.location)).to_track_quat('-Z', 'Y').to_euler()
    col_lgt.objects.link(lo_s)

# ==============================================================================
# 5. CENTERPIECE HERO: GIANT CURVED BRONZE ACOUSTIC HORN + SUNKEN MOLTEN FORGE PIT!
# ==============================================================================
FX, FY = 8.4, 13.0
# Sunken concentric circular stone forge pit directly beneath the giant horn — deep glowing crucible embers (no giant white flame wall!)
for sr, sh in ((2.45, 0.18), (2.05, 0.42), (1.72, 0.64)):
    bm_c = bmesh.new()
    bmesh.ops.create_cone(bm_c, cap_ends=True, segments=28, radius1=sr, radius2=sr - 0.08, depth=0.24)
    lib.finalize("ForgeCurb", bm_c, (FX, FY, sh - 0.12), mats["relief"], col_prop, smooth=True)
bm_m = bmesh.new()
bmesh.ops.create_cone(bm_m, cap_ends=True, segments=24, radius1=1.35, radius2=1.35, depth=0.14)
lib.finalize("ForgeMoltenPool", bm_m, (FX, FY, 0.52), mats["molten"], col_prop, smooth=True)
# Delicate low fiery flames rising from the sunken molten forge crucible
rng_f = random.Random(77)
for fi in range(8):
    ang = fi * math.tau / 8.0
    dist = rng_f.uniform(0.0, 0.55)
    fh = rng_f.uniform(0.45, 0.88)
    fw = rng_f.uniform(0.24, 0.44)
    bm_f = bmesh.new()
    bmesh.ops.create_grid(bm_f, x_segments=4, y_segments=6, size=0.5)
    for v in bm_f.verts:
        tz = v.co.y + 0.5
        v.co.x *= fw * (1.0 - 0.85 * tz)
        v.co.z = tz * fh
        v.co.y = math.sin(tz * math.pi) * 0.08 * rng_f.uniform(-1, 1)
    lib.finalize("ForgeFlame", bm_f, (FX + math.cos(ang) * dist, FY + math.sin(ang) * dist, 0.58), mats["fire"], col_prop, smooth=True, rot=(0, 0, ang))
# Focused warm fiery orange forge up-light illuminating the dark cast-bronze belly of the giant suspended horn!
ld_fg = bpy.data.lights.new("ForgeUpLight", type='POINT')
ld_fg.energy = 7800.0
ld_fg.color = (1.0, 0.30, 0.02)
ld_fg.shadow_soft_size = 0.65
lo_fg = bpy.data.objects.new(ld_fg.name, ld_fg)
lo_fg.location = (FX, FY, 1.55)
lo_fg.visible_glossy = False
col_lgt.objects.link(lo_fg)

# Giant J-curved bronze acoustic horn suspended right over the forge pit on 3 heavy forged iron chains!
p_mouthpiece, p_mid, p_bell, p_lip = add_giant_curved_horn((FX, FY, 5.45), rot_z=math.radians(28.0))
add_chain(p_mouthpiece.x, p_mouthpiece.y, p_mouthpiece.z + 0.15, 11.4)
add_chain(p_mid.x, p_mid.y, p_mid.z + 0.15, 11.4)
add_chain(p_bell.x, p_bell.y, p_bell.z + 0.25, 11.4)
# Short stabilizer chain dangling down from the wide bell rim (matching H03 reference art!)
add_chain(p_lip.x, p_lip.y, p_lip.z - 2.2, p_lip.z - 0.3)

# Rear leaning dark bronze gear wheel tucked behind the forge pit
add_spoked_gear((5.2, 16.8, 1.25), r=1.18, teeth=18, rot=(math.radians(82), 0, math.radians(32)))

# ==============================================================================
# 6. TWIN FOREGROUND CARVED STONE WORKBENCHES + HERO BRAZIER + RUBBLE
# ==============================================================================
def add_carved_workbench(x, y, rot_z=0.0, with_ingots=False, with_bowl=False):
    root = bpy.data.objects.new(f"Bench_{lib.next_idx()}", None)
    root.location = (x, y, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_prop.objects.link(root)

    def p(o):
        if o:
            o.parent = root
        return o

    p(lib.add_bevel_box("Bench_Top", -2.15, 2.15, -0.85, 0.85, 0.86, 1.06, mats["ashlar"], col_prop, 0.025, uv=0.65))
    p(lib.add_bevel_box("Bench_Apron", -2.02, 2.02, -0.76, 0.76, 0.68, 0.86, mats["relief"], col_prop, 0.02, uv=0.85))
    p(add_3d_relief_panel("Bench_ReliefEndR", 1.72, 1.88, -0.72, 0.72, 0.14, 0.74, mats["relief"], col_prop, disp_strength=0.045, subdiv_levels=3, uv=0.75))
    p(add_3d_relief_panel("Bench_ReliefEndL", -1.88, -1.72, -0.72, 0.72, 0.14, 0.74, mats["relief"], col_prop, disp_strength=0.045, subdiv_levels=3, uv=0.75))
    p(lib.add_bevel_box("Bench_PedL", -1.80, -1.16, -0.74, 0.74, 0.0, 0.70, mats["relief"], col_prop, 0.025, uv=0.78))
    p(lib.add_bevel_box("Bench_PedR", 1.16, 1.80, -0.74, 0.74, 0.0, 0.70, mats["relief"], col_prop, 0.025, uv=0.78))
    p(lib.add_bevel_box("Bench_BaseL", -1.92, -1.06, -0.82, 0.82, 0.0, 0.14, mats["ashlar"], col_prop, 0.02))
    p(lib.add_bevel_box("Bench_BaseR", 1.06, 1.92, -0.82, 0.82, 0.0, 0.14, mats["ashlar"], col_prop, 0.02))
    # Rolled bronze tubes / blueprints on bench
    tube_cx = 0.75 if with_ingots else -0.70
    for bx, by, bz in ((tube_cx - 0.12, -0.10, 1.12), (tube_cx + 0.13, 0.10, 1.12), (tube_cx, 0.0, 1.24)):
        bm_t = bmesh.new()
        bmesh.ops.create_cone(bm_t, cap_ends=True, segments=12, radius1=0.068, radius2=0.068, depth=0.95)
        p(lib.finalize("Bench_Tube", bm_t, (bx, by, bz), mats["bronze_gold"], col_prop, smooth=True, rot=(0, math.radians(90), 0.12)))
    if with_ingots:
        p(lib.add_bevel_box("Bench_Ingot1", -1.45, -0.60, -0.36, 0.36, 1.06, 1.52, mats["bronze_dark"], col_prop, 0.02))
        p(lib.add_bevel_box("Bench_Ingot2", -1.30, -0.75, -0.26, 0.26, 1.52, 1.88, mats["bronze_verd"], col_prop, 0.02))
    if with_bowl:
        mw = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(rot_z, 4, 'Z')
        bw = mw @ Vector((1.25, 0.2, 1.06))
        lib.add_hero_brazier(bw.x, bw.y, bw.z, mats, col_prop, col_lgt, scale=0.38, energy=520.0)

# Left foreground workbench (LONG AXIS ALONG X, rot_z=0 deg -> carved short end faces center/forge, matching H03 reference!)
# Right foreground workbench (LONG AXIS ALONG Y, rot_z=90 deg -> carved short end faces camera/brazier, matching H03 reference!)
add_carved_workbench(8.6, 8.2, rot_z=0.0, with_ingots=True)
add_carved_workbench(13.6, 13.8, rot_z=math.radians(90.0), with_bowl=True)
add_carved_workbench(5.8, 17.8, rot_z=0.0, with_bowl=True)

# Foreground hero tripod bronze Ding brazier standing right between the two foreground workbenches!
lib.add_hero_brazier(11.6, 10.6, 0.0, mats, col_prop, col_lgt, scale=0.72, energy=1850.0)

# Scattered rubble in bottom-left foreground & far-right base of shelf
def add_rubble_pile(cx, cy, count=26, spread=1.6, seed=7):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.7, spread * 0.7)
        sx, sy, sz = rng.uniform(0.18, 0.54), rng.uniform(0.14, 0.42), rng.uniform(0.08, 0.24)
        m = (Matrix.Translation((rx, ry, sz * 0.45))
             @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"RubblePile_{seed}", bm, (0, 0, 0), mats["ashlar"], col_prop, uv=0.45)

add_rubble_pile(6.2, 4.2, count=32, spread=2.2, seed=301)
add_rubble_pile(15.6, 19.6, count=24, spread=1.5, seed=302)

# ==============================================================================
# 7. PURE PHYSICAL NATURAL LIGHTING, BILLOWING ARCHWAY MIST, 45-DEG CAMERA & RENDER
# ==============================================================================
bm_m = bmesh.new()
bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((5.8, 6.6, 7.6, 1.0)))
lib.finalize("Vol_ArchMist", bm_m, (AX, W + 2.6, 4.0), mats["mist_cloud"], col_lgt)

world = bpy.data.worlds.new("H03_v12_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.012, 0.025, 0.036, 1.0)
wbg.inputs["Strength"].default_value = 0.085
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.46, 0.82, 0.96, 1.0)
wvol.inputs["Density"].default_value = 0.0020
wvol.inputs["Anisotropy"].default_value = 0.72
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

scene.cycles.samples = 112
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

# Exact 45-deg grand 16.5mm diagonal camera matching H03 reference art!
cam_d = bpy.data.cameras.new("H03_HeroCam")
cam_d.lens = 16.5
cam_d.clip_end = 500.0
cam_o = bpy.data.objects.new("H03_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((17.8, 3.6, 2.55))
cam_o.rotation_euler = (Vector((3.2, 18.2, 4.45)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"H03_V12_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"H03_V12_RENDERED: {OUT_RENDER}", flush=True)
