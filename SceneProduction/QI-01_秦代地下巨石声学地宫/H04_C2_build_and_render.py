# -*- coding: utf-8 -*-
"""
QI-01 v17.0 Scene 04/50: H04_C2_下沉回音天井 (True Smooth Semicircular Arches + Exact Octagonal/Chamfered Atrium & Angled Triumphal Gate!)
Fixes BOTH architectural fidelity points called out by the user:
1. TRUE SMOOTH 180-DEGREE SEMICIRCULAR ARCHES everywhere (West, NW chamfer, North twin bays, East, AND Giant Triumphal Gate):
   - Extruded true curved semicircular stone spandrel walls (ZERO flat-top rectangular holes, ZERO jagged sawtooth cubes!)
   - Continuous smooth molded semicircular archivolts + true semicircular inner barrel vaults!
2. EXACT POSITION & ANGLE OF THE GIANT TRIUMPHAL ARCHWAY ("最大的门"):
   - Placed on the angled North-East chamfered wall at (11.2, 13.6), rotated +36 deg facing inward toward the central echo well!
   - Sits directly between the 2 centered North back arches (X=-2.8, +2.8) and the Right Grand Staircase, looming taller & closer just like H04 reference!
   - Symmetrical North-West angled chamfered 2-tier arcade at (-11.2, 13.6), rotated -36 deg, behind the Left Grand Staircase!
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

OUT_BLEND = os.path.join(V12_DIR, "H04_C2_下沉回音天井_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H04_C2_下沉回音天井_v12.jpg")
os.makedirs(V12_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H04_Architecture")
col_prop = bpy.data.collections.new("02_H04_AtriumProps")
col_lgt = bpy.data.collections.new("03_H04_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# 1) v23.2 Fine-coursed weathered Qin blue-slate ashlar & monochrome carved Qin relief
mats["ashlar"] = lib.make_v23_qin_ashlar("H04_v23_MonumentalColdAshlar", uv_scale=0.78, value=0.88, bump_str=0.76)

# 2) v23.2 Monochrome carved Qin relief stone
mats["relief_cold"] = lib.make_v23_carved_qin_relief("H04_v23_ColdReliefStone", uv_scale=0.62, bump_str=1.0)

# 3) v23.2 Deep wet mossy flagstone plaza (inherited directly from qi01_v12_lib)

# 4) Deep dark-teal abyssal masonry stone for echo well interior + dark water
mats["well_shaft"] = mats["ashlar"].copy()
mats["well_shaft"].name = "H04_v17_DeepWellAbyss"
nt_ws = mats["well_shaft"].node_tree
for node in nt_ws.nodes:
    if node.type == 'HUE_SAT':
        node.inputs["Value"].default_value = 0.14
    elif node.type == 'BSDF_PRINCIPLED':
        node.inputs["Roughness"].default_value = 0.92
        node.inputs["Specular IOR Level"].default_value = 0.04

mat_water = bpy.data.materials.new("H04_v17_WellWater")
mat_water.use_nodes = True
bsdf_w = mat_water.node_tree.nodes["Principled BSDF"]
bsdf_w.inputs["Base Color"].default_value = (0.002, 0.009, 0.016, 1.0)
bsdf_w.inputs["Roughness"].default_value = 0.88
bsdf_w.inputs["IOR"].default_value = 1.02
bsdf_w.inputs["Specular IOR Level"].default_value = 0.0
mats["well_water"] = mat_water

mat_fall = bpy.data.materials.new("H04_v17_CyanWaterfall")
mat_fall.use_nodes = True
nt_f = mat_fall.node_tree
nt_f.nodes.clear()
f_out = nt_f.nodes.new("ShaderNodeOutputMaterial")
f_em = nt_f.nodes.new("ShaderNodeEmission")
f_em.inputs["Color"].default_value = (0.28, 0.86, 1.0, 1.0)
f_em.inputs["Strength"].default_value = 11.5
f_tr = nt_f.nodes.new("ShaderNodeBsdfTransparent")
f_mix = nt_f.nodes.new("ShaderNodeMixShader")
f_tc = nt_f.nodes.new("ShaderNodeTexCoord")
f_ns = nt_f.nodes.new("ShaderNodeTexNoise")
f_ns.inputs["Scale"].default_value = 14.0
f_ns.inputs["Detail"].default_value = 5.0
f_cr = nt_f.nodes.new("ShaderNodeValToRGB")
f_cr.color_ramp.elements[0].position = 0.25
f_cr.color_ramp.elements[0].color = (0.22, 0.22, 0.22, 1.0)
f_cr.color_ramp.elements[1].position = 0.72
f_cr.color_ramp.elements[1].color = (0.92, 0.92, 0.92, 1.0)
nt_f.links.new(f_tc.outputs["Object"], f_ns.inputs["Vector"])
nt_f.links.new(f_ns.outputs["Fac"], f_cr.inputs["Fac"])
nt_f.links.new(f_cr.outputs["Color"], f_mix.inputs["Fac"])
nt_f.links.new(f_tr.outputs["BSDF"], f_mix.inputs[1])
nt_f.links.new(f_em.outputs["Emission"], f_mix.inputs[2])
nt_f.links.new(f_mix.outputs["Shader"], f_out.inputs["Surface"])
mats["waterfall"] = mat_fall

mat_oc_sky = bpy.data.materials.new("H04_v17_OculusSkyDisc")
mat_oc_sky.use_nodes = True
nt_os = mat_oc_sky.node_tree
nt_os.nodes.clear()
os_out = nt_os.nodes.new("ShaderNodeOutputMaterial")
os_em = nt_os.nodes.new("ShaderNodeEmission")
os_em.inputs["Strength"].default_value = 5.2
os_tc = nt_os.nodes.new("ShaderNodeTexCoord")
os_grad = nt_os.nodes.new("ShaderNodeTexGradient")
os_grad.gradient_type = 'SPHERICAL'
os_map = nt_os.nodes.new("ShaderNodeMapping")
os_map.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
os_map.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
os_cr = nt_os.nodes.new("ShaderNodeValToRGB")
os_cr.color_ramp.elements[0].position = 0.0
os_cr.color_ramp.elements[0].color = (0.62, 0.90, 0.98, 1.0)
os_cr.color_ramp.elements[1].position = 0.85
os_cr.color_ramp.elements[1].color = (0.92, 0.98, 1.0, 1.0)
nt_os.links.new(os_tc.outputs["Generated"], os_map.inputs["Vector"])
nt_os.links.new(os_map.outputs["Vector"], os_grad.inputs["Vector"])
nt_os.links.new(os_grad.outputs["Fac"], os_cr.inputs["Fac"])
nt_os.links.new(os_cr.outputs["Color"], os_em.inputs["Color"])
nt_os.links.new(os_em.outputs["Emission"], os_out.inputs["Surface"])
mats["oculus_sky"] = mat_oc_sky

mat_beam = bpy.data.materials.new("H04_v17_OculusGodRay")
mat_beam.use_nodes = True
nt_b = mat_beam.node_tree
nt_b.nodes.clear()
b_out = nt_b.nodes.new("ShaderNodeOutputMaterial")
b_vol = nt_b.nodes.new("ShaderNodeVolumeScatter")
b_vol.inputs["Color"].default_value = (0.48, 0.88, 1.0, 1.0)
b_vol.inputs["Anisotropy"].default_value = 0.80
b_tc = nt_b.nodes.new("ShaderNodeTexCoord")
b_sep = nt_b.nodes.new("ShaderNodeSeparateXYZ")
b_mx = nt_b.nodes.new("ShaderNodeMath"); b_mx.operation = 'SUBTRACT'; b_mx.inputs[1].default_value = 0.5
b_my = nt_b.nodes.new("ShaderNodeMath"); b_my.operation = 'SUBTRACT'; b_my.inputs[1].default_value = 0.5
b_sx = nt_b.nodes.new("ShaderNodeMath"); b_sx.operation = 'MULTIPLY'
b_sy = nt_b.nodes.new("ShaderNodeMath"); b_sy.operation = 'MULTIPLY'
b_add = nt_b.nodes.new("ShaderNodeMath"); b_add.operation = 'ADD'
b_sqrt = nt_b.nodes.new("ShaderNodeMath"); b_sqrt.operation = 'SQRT'
b_cr = nt_b.nodes.new("ShaderNodeValToRGB")
b_cr.color_ramp.elements[0].position = 0.06
b_cr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
b_cr.color_ramp.elements[1].position = 0.48
b_cr.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
b_ns = nt_b.nodes.new("ShaderNodeTexNoise")
b_ns.inputs["Scale"].default_value = 3.4
b_ns.inputs["Detail"].default_value = 5.0
b_mul1 = nt_b.nodes.new("ShaderNodeMath"); b_mul1.operation = 'MULTIPLY'
b_mulz = nt_b.nodes.new("ShaderNodeMath"); b_mulz.operation = 'MULTIPLY'
b_zcr = nt_b.nodes.new("ShaderNodeValToRGB")
b_zcr.color_ramp.elements[0].position = 0.05
b_zcr.color_ramp.elements[0].color = (0.12, 0.12, 0.12, 1.0)
b_zcr.color_ramp.elements[1].position = 0.72
b_zcr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
b_mul2 = nt_b.nodes.new("ShaderNodeMath"); b_mul2.operation = 'MULTIPLY'; b_mul2.inputs[1].default_value = 0.0072
nt_b.links.new(b_tc.outputs["Generated"], b_sep.inputs["Vector"])
nt_b.links.new(b_sep.outputs["Z"], b_zcr.inputs["Fac"])
nt_b.links.new(b_sep.outputs["X"], b_mx.inputs[0]); nt_b.links.new(b_sep.outputs["Y"], b_my.inputs[0])
nt_b.links.new(b_mx.outputs["Value"], b_sx.inputs[0]); nt_b.links.new(b_mx.outputs["Value"], b_sx.inputs[1])
nt_b.links.new(b_my.outputs["Value"], b_sy.inputs[0]); nt_b.links.new(b_my.outputs["Value"], b_sy.inputs[1])
nt_b.links.new(b_sx.outputs["Value"], b_add.inputs[0]); nt_b.links.new(b_sy.outputs["Value"], b_add.inputs[1])
nt_b.links.new(b_add.outputs["Value"], b_sqrt.inputs[0])
nt_b.links.new(b_sqrt.outputs["Value"], b_cr.inputs["Fac"])
nt_b.links.new(b_tc.outputs["Object"], b_ns.inputs["Vector"])
nt_b.links.new(b_cr.outputs["Color"], b_mul1.inputs[0])
nt_b.links.new(b_ns.outputs["Fac"], b_mul1.inputs[1])
nt_b.links.new(b_mul1.outputs["Value"], b_mulz.inputs[0])
nt_b.links.new(b_zcr.outputs["Color"], b_mulz.inputs[1])
nt_b.links.new(b_mulz.outputs["Value"], b_mul2.inputs[0])
nt_b.links.new(b_mul2.outputs["Value"], b_vol.inputs["Density"])
nt_b.links.new(b_vol.outputs["Volume"], b_out.inputs["Volume"])
mats["godray"] = mat_beam

RELIEF_TEX = bpy.data.textures.new("H04_QinReliefTex", type='IMAGE')
if os.path.exists(lib.TEX_REL):
    RELIEF_TEX.image = bpy.data.images.load(lib.TEX_REL, check_existing=True)
    RELIEF_TEX.image.colorspace_settings.name = 'Non-Color'
    RELIEF_TEX.extension = 'REPEAT'

def add_3d_relief_panel(name, x1, x2, y1, y2, z1, z2, mat, col, disp_strength=0.06, subdiv_levels=3, uv=0.52, parent=None):
    obj = lib.add_bevel_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.018, uv=uv)
    if obj is not None:
        if parent is not None:
            obj.parent = parent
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
# TRUE SMOOTH SEMICIRCULAR ARCH WALL + MOLDED ARCHIVOLT BUILDER (ZERO SQUARE CUTOUTS OR SAWTOOTH CUBES!)
# ==============================================================================
def build_smooth_arch_spandrel(name, hw, ar, z_spring, z_top, y_front, y_back, mat, col, parent=None, segs=24, uv=0.45):
    """Builds a solid stone spandrel wall wrapping smoothly around a true 180-deg semicircular arch from z_spring to z_top!"""
    bm = bmesh.new()
    for i in range(segs):
        a0 = math.pi * i / segs
        a1 = math.pi * (i + 1) / segs
        # Inner semicircle points (from +ar at a=0 to -ar at a=pi)
        x0, z0 = math.cos(a0) * ar, z_spring + math.sin(a0) * ar
        x1, z1 = math.cos(a1) * ar, z_spring + math.sin(a1) * ar
        # Outer rectangular boundary points projected cleanly onto top/side edges of the spandrel box!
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
        # Front face (y_front), back face (y_back), inner arch soffit, outer top/sides
        vf0 = bm.verts.new((x0, y_front, z0)); vf1 = bm.verts.new((x1, y_front, z1))
        vf2 = bm.verts.new((ox1, y_front, oz1)); vf3 = bm.verts.new((ox0, y_front, oz0))
        vb0 = bm.verts.new((x0, y_back, z0)); vb1 = bm.verts.new((x1, y_back, z1))
        vb2 = bm.verts.new((ox1, y_back, oz1)); vb3 = bm.verts.new((ox0, y_back, oz0))
        bm.faces.new((vf0, vf1, vf2, vf3))  # front
        bm.faces.new((vb1, vb0, vb3, vb2))  # back
        bm.faces.new((vf0, vb0, vb1, vf1))  # smooth curved arch soffit (barrel vault ceiling!)
        bm.faces.new((vf3, vf2, vb2, vb3))  # top/outer
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, smooth=False, uv=uv)
    if parent is not None:
        obj.parent = parent
    return obj

def build_smooth_archivolt(name, r_in, r_out, z_spring, y_front, y_back, mat, col, parent=None, segs=24, uv=0.55):
    """Builds a continuous smooth beveled semicircular stone archivolt molding ring (券脸线脚) hugging the arch!"""
    bm = bmesh.new()
    for i in range(segs):
        a0 = math.pi * i / segs
        a1 = math.pi * (i + 1) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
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
# 1. VAST 38m x 38m MOSSY FLAGSTONE PLAZA + LARGE OCTAGONAL FRAME AROUND WELL
# ==============================================================================
R_WELL = 4.25
rng_fl = random.Random(406)
bm_fl = bmesh.new()
tw, th = 0.78, 0.70
y = -22.0
row = 0
while y < 20.0:
    x = -20.0 - (tw * 0.5 if row % 2 else 0.0)
    while x < 20.0:
        cx, cy = x + tw * 0.5, y + th * 0.5
        if math.hypot(cx, cy) > R_WELL + 0.18:
            jw = tw * rng_fl.uniform(0.955, 0.985)
            jh = th * rng_fl.uniform(0.955, 0.985)
            tz = rng_fl.uniform(-0.008, 0.014)
            m = Matrix.Translation((cx, cy, -0.05 + tz)) @ Matrix.Diagonal((jw, jh, 0.10, 1.0))
            bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        x += tw
    y += th
    row += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("Atrium_FlagstoneFloor", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.68)

bm_sub = bmesh.new()
segs_s = 48
for i in range(segs_s):
    a0, a1 = math.tau * i / segs_s, math.tau * (i + 1) / segs_s
    r_in, r_out = R_WELL + 0.05, 28.0
    v = [bm_sub.verts.new((math.cos(a0) * r_in, math.sin(a0) * r_in, -0.04)),
         bm_sub.verts.new((math.cos(a1) * r_in, math.sin(a1) * r_in, -0.04)),
         bm_sub.verts.new((math.cos(a1) * r_out, math.sin(a1) * r_out, -0.04)),
         bm_sub.verts.new((math.cos(a0) * r_out, math.sin(a0) * r_out, -0.04))]
    bm_sub.faces.new(v)
lib.finalize("Atrium_SubBed", bm_sub, (0, 0, 0), mats["ceiling"], col_arch)

R_OCT = 11.4
bm_oct = bmesh.new()
for i in range(8):
    a0 = math.tau * (i + 0.5) / 8.0
    a1 = math.tau * (i + 1.5) / 8.0
    p0 = Vector((math.cos(a0) * R_OCT, math.sin(a0) * R_OCT, 0.0))
    p1 = Vector((math.cos(a1) * R_OCT, math.sin(a1) * R_OCT, 0.0))
    mid = (p0 + p1) * 0.5
    length = (p1 - p0).length + 0.25
    ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
    m = Matrix.Translation((mid.x, mid.y, 0.05)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((length, 0.36, 0.11, 1.0))
    bmesh.ops.create_cube(bm_oct, size=1.0, matrix=m)
bmesh.ops.bevel(bm_oct, geom=bm_oct.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("Atrium_OctagonalTrim", bm_oct, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.65)

# ==============================================================================
# 2. SUNKEN CIRCULAR ECHO WELL (R=4.25m) + 8-RING STONE SHAFT + TWIN CYAN WATERFALLS
# ==============================================================================
def add_stone_ring(name, r_in, r_out, z0, z1, mat, segs=48, bevel=0.03, smooth=True):
    bm = bmesh.new()
    for i in range(segs):
        a0, a1 = math.tau * i / segs, math.tau * (i + 1) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        v = [
            bm.verts.new((c0 * r_in, s0 * r_in, z0)), bm.verts.new((c1 * r_in, s1 * r_in, z0)),
            bm.verts.new((c1 * r_out, s1 * r_out, z0)), bm.verts.new((c0 * r_out, s0 * r_out, z0)),
            bm.verts.new((c0 * r_in, s0 * r_in, z1)), bm.verts.new((c1 * r_in, s1 * r_in, z1)),
            bm.verts.new((c1 * r_out, s1 * r_out, z1)), bm.verts.new((c0 * r_out, s0 * r_out, z1)),
        ]
        bm.faces.new((v[4], v[5], v[6], v[7]))
        bm.faces.new((v[0], v[3], v[2], v[1]))
        bm.faces.new((v[0], v[1], v[5], v[4]))
        bm.faces.new((v[2], v[3], v[7], v[6]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    return lib.finalize(name, bm, (0, 0, 0), mat, col_arch, smooth=smooth, uv=0.50)

add_stone_ring("Well_OuterCollar", R_WELL + 0.72, R_WELL + 1.50, 0.0, 0.14, mats["relief_cold"], segs=48, bevel=0.025)
add_stone_ring("Well_CurbBase", R_WELL, R_WELL + 0.78, 0.0, 0.36, mats["ashlar"], segs=48, bevel=0.03)
add_stone_ring("Well_CurbLip", R_WELL - 0.06, R_WELL + 0.85, 0.34, 0.56, mats["relief_cold"], segs=48, bevel=0.045)
for si in range(8):
    sz1 = 0.02 - si * 1.32
    sz0 = sz1 - 1.32
    add_stone_ring(f"Well_DeepShaft_{si}", R_WELL, R_WELL + 0.75, sz0, sz1, mats["well_shaft"], segs=48, bevel=0.015, smooth=False)

bm_pool = bmesh.new()
bmesh.ops.create_cone(bm_pool, cap_ends=True, segments=36, radius1=R_WELL + 0.1, radius2=R_WELL + 0.1, depth=0.1)
lib.finalize("Well_WaterPool", bm_pool, (0, 0, -8.5), mats["well_water"], col_arch, smooth=True)

for side_sgn in (-1, 1):
    bm_wf = bmesh.new()
    bmesh.ops.create_grid(bm_wf, x_segments=4, y_segments=14, size=0.5)
    for v in bm_wf.verts:
        tz = v.co.y + 0.5
        v.co.z = -8.4 + tz * 8.15
        v.co.x = v.co.x * (0.46 + 0.28 * (1.0 - tz))
        v.co.y = -math.sin(tz * math.pi * 0.5) * 0.18
    lib.finalize("Well_Waterfall", bm_wf, (side_sgn * 2.75, 2.95, 0.0), mats["waterfall"], col_prop, smooth=True, rot=(0, 0, side_sgn * math.radians(-22)))

ld_well = bpy.data.lights.new("WellAbyssGlow", type='POINT')
ld_well.energy = 420.0
ld_well.color = (0.14, 0.76, 1.0)
ld_well.shadow_soft_size = 2.0
lo_well = bpy.data.objects.new(ld_well.name, ld_well)
lo_well.location = (0.0, 0.0, -5.5)
lo_well.visible_glossy = False
col_lgt.objects.link(lo_well)

# ==============================================================================
# 3. TRUE SMOOTH SEMICIRCULAR TWO-TIER ARCHED GALLERIES (ANY ANGLE VIA PARENT ROOT!)
# ==============================================================================
def add_smooth_arch_bay(cx, cy, z_base, width, depth, height, rot_z=0.0, with_railing=False):
    """Builds a classical 180-deg semicircular arch bay with solid curved spandrel, molded archivolt, pilasters & open balustrade."""
    root = bpy.data.objects.new(f"ArchBay_{lib.next_idx()}", None)
    root.location = (cx, cy, z_base)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = width * 0.5
    ar = hw * 0.66
    z_spring = height - ar - 0.85

    # Left & right piers + projecting molded pilasters + impost capitals
    p(lib.add_bevel_box("Bay_PierL", -hw, -ar, -0.30, depth, 0.0, z_spring + 0.04, mats["ashlar"], col_arch, 0.025))
    p(lib.add_bevel_box("Bay_PierR", ar, hw, -0.30, depth, 0.0, z_spring + 0.04, mats["ashlar"], col_arch, 0.025))
    p(lib.add_bevel_box("Bay_PilL", -hw - 0.10, -ar - 0.14, -0.56, -0.22, 0.0, height - 0.42, mats["relief_cold"], col_arch, 0.028))
    p(lib.add_bevel_box("Bay_PilR", ar + 0.14, hw + 0.10, -0.56, -0.22, 0.0, height - 0.42, mats["relief_cold"], col_arch, 0.028))
    # Impost moldings right at arch spring line
    p(lib.add_bevel_box("Bay_ImpL", -hw - 0.16, -ar + 0.04, -0.62, 0.40, z_spring - 0.24, z_spring + 0.04, mats["relief_cold"], col_arch, 0.02))
    p(lib.add_bevel_box("Bay_ImpR", ar - 0.04, hw + 0.16, -0.62, 0.40, z_spring - 0.24, z_spring + 0.04, mats["relief_cold"], col_arch, 0.02))

    # TRUE SMOOTH 180-DEG SEMICIRCULAR SPANDREL + CONTINUOUS MOLDED ARCHIVOLT!
    build_smooth_arch_spandrel("Bay_SmoothSpandrel", hw, ar, z_spring, height - 0.40, -0.30, depth, mats["ashlar"], col_arch, parent=root, segs=22, uv=0.45)
    build_smooth_archivolt("Bay_SmoothArchivolt", ar - 0.02, ar + 0.34, z_spring, -0.52, -0.18, mats["relief_cold"], col_arch, parent=root, segs=22, uv=0.55)

    # Molded cornice frieze at top of tier + dark recessed back wall & gallery floor
    p(lib.add_bevel_box("Bay_Cornice", -hw - 0.16, hw + 0.16, -0.76, 0.25, height - 0.42, height + 0.04, mats["relief_cold"], col_arch, 0.03))
    p(lib.add_bevel_box("Bay_Back", -hw - 0.2, hw + 0.2, depth - 0.4, depth + 0.4, 0.0, height, mats["ceiling"], col_arch, 0.0))
    p(lib.add_bevel_box("Bay_Floor", -hw, hw, -0.35, depth, -0.22, 0.0, mats["ashlar"], col_arch, 0.0))

    if with_railing:
        p(lib.add_bevel_box("Rail_Base", -ar - 0.05, ar + 0.05, -0.32, 0.10, 0.0, 0.22, mats["relief_cold"], col_arch, 0.02))
        p(lib.add_bevel_box("Rail_Top", -ar - 0.08, ar + 0.08, -0.38, 0.14, 0.96, 1.18, mats["relief_cold"], col_arch, 0.025))
        n_bal = 9
        for bi in range(n_bal):
            bu = -ar + 0.24 + bi * ((2 * ar - 0.48) / max(1, n_bal - 1))
            p(lib.add_bevel_box("Rail_Bal", bu - 0.065, bu + 0.065, -0.24, -0.02, 0.22, 0.96, mats["ashlar"], col_arch, 0.012))

# A) CENTER NORTH WALL (Y = 18.2): EXACT 2 SYMMETRICAL TWIN SEMICIRCULAR ARCH BAYS (X = -2.7, +2.7)!
for bx in (-2.7, 2.7):
    add_smooth_arch_bay(bx, 18.2, 0.0, 5.4, 4.4, 6.2, rot_z=0.0, with_railing=False)
    add_smooth_arch_bay(bx, 18.2, 6.2, 5.4, 4.4, 6.2, rot_z=0.0, with_railing=True)

# B) NORTH-WEST ANGLED CHAMFERED WALL (2-tier arched bays angled -36 deg facing inward toward well!)
#    Connects smoothly from North-Center (-5.4, 18.2) to West wall (-16.8, 10.0)
for t_ch in (0.28, 0.76):
    p_nw = Vector((-5.4, 18.2, 0.0)).lerp(Vector((-16.8, 10.0, 0.0)), t_ch)
    add_smooth_arch_bay(p_nw.x, p_nw.y, 0.0, 5.6, 4.4, 6.2, rot_z=math.radians(36.0), with_railing=False)
    add_smooth_arch_bay(p_nw.x, p_nw.y, 6.2, 5.6, 4.4, 6.2, rot_z=math.radians(36.0), with_railing=True)

# C) WEST & EAST SIDE GALLERY WALLS (X = ±16.8, local -Y faces INWARD into the atrium!)
for by in (-11.0, -5.0, 1.0, 7.0):
    add_smooth_arch_bay(-16.8, by, 0.0, 6.0, 4.4, 6.2, rot_z=math.radians(90.0), with_railing=False)
    add_smooth_arch_bay(-16.8, by, 6.2, 6.0, 4.4, 6.2, rot_z=math.radians(90.0), with_railing=True)
    add_smooth_arch_bay(16.8, by, 0.0, 6.0, 4.4, 6.2, rot_z=math.radians(-90.0), with_railing=False)
    add_smooth_arch_bay(16.8, by, 6.2, 6.0, 4.4, 6.2, rot_z=math.radians(-90.0), with_railing=True)

# Upper dressed ashlar tympanum drum sealing above the 2nd-tier galleries up to the vaulted dome
lib.add_bevel_box("North_Tympanum", -18.5, 18.5, 18.0, 19.2, 12.4, 19.5, mats["ashlar"], col_arch, 0.02)
lib.add_bevel_box("Wall_SouthBack", -22.0, 22.0, -24.0, -22.8, 0.0, 24.0, mats["ashlar"], col_arch, 0.0)
# Corner backing masonry behind angled chamfer walls so zero black leaks appear!
lib.add_bevel_box("BackSeal_NW", -21.0, -14.0, 11.0, 21.0, 0.0, 18.5, mats["ashlar"], col_arch, 0.0)
lib.add_bevel_box("BackSeal_NE", 14.0, 21.0, 11.0, 21.0, 0.0, 18.5, mats["ashlar"], col_arch, 0.0)

# Subtle distant torch glow tucked inside upper-left angled corner gallery arch (matching H04 reference!)
ld_ul = bpy.data.lights.new("UpperLeftTorch", type='POINT')
ld_ul.energy = 1250.0
ld_ul.color = (1.0, 0.44, 0.10)
ld_ul.shadow_soft_size = 0.4
lo_ul = bpy.data.objects.new(ld_ul.name, ld_ul)
lo_ul.location = (-12.8, 13.8, 8.2)
lo_ul.visible_glossy = False
col_lgt.objects.link(lo_ul)

# ==============================================================================
# 4. GIANT ORNATE QIN TRIUMPHAL ARCHWAY ("最大的门") — EXACT NORTH-EAST ANGLED HERO POSITION!
#    Centered at (10.6, 13.6), rotated -36 deg so it faces DIRECTLY INWARD toward the central echo well & camera!
#    Towers 13.8m high with true smooth semicircular arch, rich 3D carved spandrel reliefs, keystone & dentil entablature!
# ==============================================================================
gate_root = bpy.data.objects.new("H04_TriumphalGate_Root", None)
gate_root.location = (10.6, 13.6, 0.0)
gate_root.rotation_euler = (0.0, 0.0, math.radians(-36.0))
col_arch.objects.link(gate_root)

def pg(o):
    if o is not None:
        o.parent = gate_root
    return o

G_HW = 5.4   # 10.8m wide monumental facade bridging cleanly from North center (+5.4, 18.2) to East wall (+16.8, 10.0)!
G_AR = 2.85  # Grand 5.7m wide smooth semicircular portal opening!
G_SPR = 6.2  # Arch springs at 6.2m (same level as 2nd-tier gallery floor!) -> crown reaches 9.05m!

# Massive double-stepped stone piers flanking the giant semicircular portal
pg(lib.add_bevel_box("Gate_PierL", -G_HW, -G_AR, -0.6, 3.6, 0.0, G_SPR + 0.05, mats["ashlar"], col_arch, 0.035))
pg(lib.add_bevel_box("Gate_PierR", G_AR, G_HW, -0.6, 3.6, 0.0, G_SPR + 0.05, mats["ashlar"], col_arch, 0.035))
pg(lib.add_bevel_box("Gate_PlinthL", -G_HW - 0.25, -G_AR + 0.1, -1.05, 0.2, 0.0, 1.35, mats["relief_cold"], col_arch, 0.035))
pg(lib.add_bevel_box("Gate_PlinthR", G_AR - 0.1, G_HW + 0.25, -1.05, 0.2, 0.0, 1.35, mats["relief_cold"], col_arch, 0.035))
pg(lib.add_bevel_box("Gate_PilOutL", -G_HW - 0.15, -G_AR - 0.55, -0.95, -0.45, 1.35, 11.4, mats["relief_cold"], col_arch, 0.03))
pg(lib.add_bevel_box("Gate_PilOutR", G_AR + 0.55, G_HW + 0.15, -0.95, -0.45, 1.35, 11.4, mats["relief_cold"], col_arch, 0.03))
pg(lib.add_bevel_box("Gate_ImpostL", -G_HW - 0.28, -G_AR + 0.08, -1.12, 0.6, G_SPR - 0.35, G_SPR + 0.08, mats["relief_cold"], col_arch, 0.025))
pg(lib.add_bevel_box("Gate_ImpostR", G_AR - 0.08, G_HW + 0.28, -1.12, 0.6, G_SPR - 0.35, G_SPR + 0.08, mats["relief_cold"], col_arch, 0.025))

# TRUE SMOOTH 180-DEG SEMICIRCULAR SPANDREL + DOUBLE STEPPED MOLDED ARCHIVOLT RINGS!
build_smooth_arch_spandrel("Gate_SmoothSpandrel", G_HW, G_AR, G_SPR, 11.4, -0.60, 3.6, mats["ashlar"], col_arch, parent=gate_root, segs=32, uv=0.45)
build_smooth_archivolt("Gate_ArchivoltInner", G_AR - 0.04, G_AR + 0.50, G_SPR, -0.88, -0.42, mats["relief_cold"], col_arch, parent=gate_root, segs=32, uv=0.55)
build_smooth_archivolt("Gate_ArchivoltOuter", G_AR + 0.48, G_AR + 0.92, G_SPR, -1.04, -0.58, mats["relief_cold"], col_arch, parent=gate_root, segs=32, uv=0.55)

# REAL 3D displaced Qin dragon/cloud reliefs on pilasters, upper spandrel corners & beast keystone!
add_3d_relief_panel("Gate_ReliefPilL", -G_HW + 0.15, -G_AR - 0.72, -1.06, -0.86, 1.5, 11.0, mats["relief_cold"], col_arch, disp_strength=0.075, subdiv_levels=3, uv=0.55, parent=gate_root)
add_3d_relief_panel("Gate_ReliefPilR", G_AR + 0.72, G_HW - 0.15, -1.06, -0.86, 1.5, 11.0, mats["relief_cold"], col_arch, disp_strength=0.075, subdiv_levels=3, uv=0.55, parent=gate_root)
add_3d_relief_panel("Gate_ReliefFrieze", -G_HW + 0.2, G_HW - 0.2, -0.82, -0.58, 9.65, 11.35, mats["relief_cold"], col_arch, disp_strength=0.082, subdiv_levels=3, uv=0.52, parent=gate_root)
add_3d_relief_panel("Gate_Keystone", -0.72, 0.72, -1.28, -0.62, G_SPR + G_AR - 0.15, G_SPR + G_AR + 1.35, mats["relief_cold"], col_arch, disp_strength=0.080, subdiv_levels=3, uv=0.75, parent=gate_root)

# Monumental triple-stepped Qin cornice entablature + dentil blocks + upper attic shrine!
pg(lib.add_bevel_box("Gate_Cornice1", -G_HW - 0.45, G_HW + 0.45, -1.45, 3.6, 11.35, 12.05, mats["relief_cold"], col_arch, 0.035))
pg(lib.add_bevel_box("Gate_Cornice2", -G_HW - 0.75, G_HW + 0.75, -1.78, 3.6, 12.05, 12.75, mats["relief_cold"], col_arch, 0.04))
pg(lib.add_bevel_box("Gate_UpperAttic", -G_HW + 0.4, G_HW - 0.4, -0.65, 3.6, 12.75, 15.8, mats["ashlar"], col_arch, 0.03))
for di in range(19):
    dx = -G_HW + 0.15 + di * ((2 * G_HW - 0.30) / 18.0)
    pg(lib.add_bevel_box("Gate_Dentil", dx - 0.16, dx + 0.16, -1.55, -1.05, 11.02, 11.36, mats["relief_cold"], col_arch, 0.015))

# Deep dark mysterious stone sanctum recess behind the giant archway
pg(lib.add_bevel_box("Gate_BackRecess", -G_HW - 0.5, G_HW + 0.5, 6.2, 7.0, 0.0, 14.0, mats["well_shaft"], col_arch, 0.0))

# ==============================================================================
# 5. SYMMETRICAL 32-STEP GRAND STAIRCASES (CLIMBING CLEANLY BESIDE BOTH FLANKS!)
# ==============================================================================
def add_grand_staircase(side=-1):
    x_outer = side * 16.4
    x_inner = side * 12.8
    x_lo, x_hi = min(x_outer, x_inner), max(x_outer, x_inner)
    y_start, y_end = -6.8, 6.4
    z_top = 6.2
    n_steps = 32
    dy = (y_end - y_start) / n_steps
    dz = z_top / n_steps

    bm_st = bmesh.new()
    for si in range(n_steps):
        sy0 = y_start + si * dy
        sz1 = (si + 1) * dz
        m = Matrix.Translation(((x_lo + x_hi) * 0.5, sy0 + dy * 0.5, sz1 * 0.5)) @ Matrix.Diagonal((abs(x_hi - x_lo), dy + 0.04, sz1, 1.0))
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=m)
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.014, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"Stairs_Steps_{side}", bm_st, (0, 0, 0), mats["ashlar"], col_arch, uv=0.75)

    bx = x_inner - side * 0.25
    slope_len = math.hypot(y_end - y_start, z_top)
    slope_ang = math.atan2(z_top, y_end - y_start)
    mid_y = (y_start + y_end) * 0.5
    mid_z = z_top * 0.5

    bm_sp = bmesh.new()
    v0 = bm_sp.verts.new((bx - 0.24, y_start, 0.0)); v1 = bm_sp.verts.new((bx - 0.24, y_end, 0.0))
    v2 = bm_sp.verts.new((bx - 0.24, y_end, z_top + 0.78)); v3 = bm_sp.verts.new((bx - 0.24, y_start, 0.78))
    v4 = bm_sp.verts.new((bx + 0.24, y_start, 0.0)); v5 = bm_sp.verts.new((bx + 0.24, y_end, 0.0))
    v6 = bm_sp.verts.new((bx + 0.24, y_end, z_top + 0.78)); v7 = bm_sp.verts.new((bx + 0.24, y_start, 0.78))
    for f in ((v0, v1, v2, v3), (v5, v4, v7, v6), (v0, v4, v5, v1), (v3, v2, v6, v7), (v0, v3, v7, v4), (v1, v5, v6, v2)):
        bm_sp.faces.new(f)
    bmesh.ops.recalc_face_normals(bm_sp, faces=bm_sp.faces)
    bmesh.ops.bevel(bm_sp, geom=bm_sp.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"Stairs_Spandrel_{side}", bm_sp, (0, 0, 0), mats["ashlar"], col_arch, uv=0.28)

    bm_hr = bmesh.new()
    bmesh.ops.create_cube(bm_hr, size=1.0, matrix=Matrix.Diagonal((0.64, slope_len + 0.5, 0.28, 1.0)))
    bmesh.ops.bevel(bm_hr, geom=bm_hr.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"Stairs_Handrail_{side}", bm_hr, (bx, mid_y, mid_z + 0.88), mats["relief_cold"], col_arch, rot=(slope_ang, 0, 0), uv=0.75)

    lib.add_bevel_box(f"Stairs_Newel_{side}", bx - 0.42, bx + 0.42, y_start - 0.58, y_start + 0.25, 0.0, 1.42, mats["relief_cold"], col_arch, 0.04)
    # Clean upper landing meeting the angled NW/NE walls seamlessly
    lib.add_bevel_box(f"Stairs_Landing_{side}", x_lo - 0.4, x_hi + 0.4, y_end, 11.2, 0.0, z_top, mats["ashlar"], col_arch, 0.03)

add_grand_staircase(side=-1)
add_grand_staircase(side=+1)

# ==============================================================================
# 6. LOFTY VAULTED CATHEDRAL DOME + GREAT FRAMING ARCH + HIGH CARVED OCULUS (Z=21.2m)
# ==============================================================================
R_OCULUS = 3.95
Z_DOME_BASE = 12.2
Z_OCULUS = 21.2

bm_dome = bmesh.new()
n_az = 40
n_el = 14
r_base = 23.5
for j in range(n_el):
    t0 = j / n_el
    t1 = (j + 1) / n_el
    r0 = r_base * math.cos(t0 * math.pi * 0.44) + R_OCULUS * math.sin(t0 * math.pi * 0.44) * 0.32
    r1 = r_base * math.cos(t1 * math.pi * 0.44) + R_OCULUS * math.sin(t1 * math.pi * 0.44) * 0.32
    if j == n_el - 1:
        r1 = R_OCULUS
    z0 = Z_DOME_BASE + (Z_OCULUS - Z_DOME_BASE) * math.sin(t0 * math.pi * 0.5)
    z1 = Z_DOME_BASE + (Z_OCULUS - Z_DOME_BASE) * math.sin(t1 * math.pi * 0.5)
    for i in range(n_az):
        a0, a1 = math.tau * i / n_az, math.tau * (i + 1) / n_az
        v = [
            bm_dome.verts.new((math.cos(a0) * r0, math.sin(a0) * r0, z0)),
            bm_dome.verts.new((math.cos(a1) * r0, math.sin(a1) * r0, z0)),
            bm_dome.verts.new((math.cos(a1) * r1, math.sin(a1) * r1, z1)),
            bm_dome.verts.new((math.cos(a0) * r1, math.sin(a0) * r1, z1)),
        ]
        bm_dome.faces.new((v[0], v[3], v[2], v[1]))
bmesh.ops.remove_doubles(bm_dome, verts=bm_dome.verts, dist=0.005)
bmesh.ops.recalc_face_normals(bm_dome, faces=bm_dome.faces)
lib.finalize("Atrium_VaultedDome", bm_dome, (0, 0, 0), mats["ashlar"], col_arch, smooth=True, uv=0.45)

add_stone_ring("Oculus_CarvedDrum", R_OCULUS, R_OCULUS + 1.05, Z_OCULUS - 1.15, Z_OCULUS + 1.8, mats["relief_cold"], segs=48, bevel=0.035)
add_stone_ring("Oculus_InnerTrim", R_OCULUS - 0.14, R_OCULUS + 0.05, Z_OCULUS - 1.15, Z_OCULUS - 0.65, mats["relief_cold"], segs=48, bevel=0.025)
bm_sky = bmesh.new()
bmesh.ops.create_cone(bm_sky, cap_ends=True, segments=36, radius1=R_OCULUS + 0.3, radius2=R_OCULUS + 0.3, depth=0.18)
lib.finalize("Oculus_SkyGlow", bm_sky, (0, 0, Z_OCULUS + 1.75), mats["oculus_sky"], col_arch, smooth=True)

for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
    bm_rib = bmesh.new()
    for k in range(18):
        tk = (k + 0.5) / 18.0
        rk = 19.5 * (1.0 - tk) + (R_OCULUS + 0.5) * tk
        zk = Z_DOME_BASE + (Z_OCULUS - Z_DOME_BASE) * math.sin(tk * math.pi * 0.5) - 0.18
        m = Matrix.Rotation(ang + math.pi * 0.25, 4, 'Z') @ Matrix.Translation((rk, 0.0, zk)) @ Matrix.Diagonal((1.25, 0.90, 0.90, 1.0))
        bmesh.ops.create_cube(bm_rib, size=1.0, matrix=m)
    bmesh.ops.bevel(bm_rib, geom=bm_rib.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Dome_ArchRib", bm_rib, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.55)

# ==============================================================================
# 7. FIVE HUMAN-SCALED BRONZE BRAZIERS + FINE RUBBLE CLUSTERS
# ==============================================================================
lib.add_hero_brazier(-8.4, -12.2, 0.0, mats, col_prop, col_lgt, scale=0.68, energy=2400.0)
lib.add_hero_brazier(8.4, -12.2, 0.0, mats, col_prop, col_lgt, scale=0.68, energy=2400.0)
lib.add_hero_brazier(-10.5, 4.8, 0.0, mats, col_prop, col_lgt, scale=0.58, energy=2100.0)
lib.add_hero_brazier(10.6, 5.4, 0.0, mats, col_prop, col_lgt, scale=0.58, energy=2100.0)
lib.add_hero_brazier(4.2, 14.5, 0.0, mats, col_prop, col_lgt, scale=0.56, energy=1950.0)

def add_rubble_pile(cx, cy, count=24, spread=2.0, seed=7):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.7, spread * 0.7)
        sx = rng.uniform(0.18, 0.56)
        sy = rng.uniform(0.14, 0.44)
        sz = rng.uniform(0.08, 0.26)
        m = (Matrix.Translation((rx, ry, sz * 0.45))
             @ Matrix.Rotation(rng.uniform(-0.28, 0.28), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.28, 0.28), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"RubblePile_{seed}", bm, (0, 0, 0), mats["ashlar"], col_prop, uv=0.65)

add_rubble_pile(-9.5, -13.5, count=28, spread=2.4, seed=401)
add_rubble_pile(9.5, -13.5, count=24, spread=2.2, seed=402)
add_rubble_pile(-10.2, -3.0, count=18, spread=1.6, seed=403)
add_rubble_pile(10.6, -2.5, count=18, spread=1.6, seed=404)
add_rubble_pile(-3.8, 10.5, count=20, spread=1.8, seed=405)

# ==============================================================================
# 8. PURE PHYSICAL NATURAL LIGHTING + VERTICAL GOD-RAY + WIDE HERO CAMERA
# ==============================================================================
ld_oc = bpy.data.lights.new("OculusMainSpot", type='SPOT')
ld_oc.energy = 320000.0
ld_oc.color = (0.48, 0.88, 1.0)
ld_oc.spot_size = math.radians(52.0)
ld_oc.spot_blend = 0.72
ld_oc.shadow_soft_size = 3.2
lo_oc = bpy.data.objects.new(ld_oc.name, ld_oc)
lo_oc.location = (0.0, 0.0, Z_OCULUS + 0.8)
lo_oc.rotation_euler = (0.0, 0.0, 0.0)
col_lgt.objects.link(lo_oc)

ld_oc2 = bpy.data.lights.new("OculusWideFill", type='SPOT')
ld_oc2.energy = 285000.0
ld_oc2.color = (0.44, 0.82, 0.98)
ld_oc2.spot_size = math.radians(136.0)
ld_oc2.spot_blend = 0.86
ld_oc2.shadow_soft_size = 4.2
lo_oc2 = bpy.data.objects.new(ld_oc2.name, ld_oc2)
lo_oc2.location = (0.0, 0.0, Z_OCULUS - 0.8)
lo_oc2.rotation_euler = (0.0, 0.0, 0.0)
col_lgt.objects.link(lo_oc2)

ld_bounce = bpy.data.lights.new("PlazaUpBounce", type='POINT')
ld_bounce.energy = 18000.0
ld_bounce.color = (0.42, 0.78, 0.94)
ld_bounce.shadow_soft_size = 3.5
lo_bounce = bpy.data.objects.new(ld_bounce.name, ld_bounce)
lo_bounce.location = (0.0, 2.0, 6.5)
lo_bounce.visible_glossy = False
lo_bounce.visible_volume_scatter = False
col_lgt.objects.link(lo_bounce)

bm_gr = bmesh.new()
bmesh.ops.create_cone(bm_gr, cap_ends=True, segments=24, radius1=6.2, radius2=4.0, depth=23.0)
lib.finalize("Vol_OculusGodRay", bm_gr, (0.0, 0.0, 10.6), mats["godray"], col_lgt, smooth=True)

world = bpy.data.worlds.new("H04_v17_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.014, 0.032, 0.044, 1.0)
wbg.inputs["Strength"].default_value = 0.12
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.45, 0.82, 0.96, 1.0)
wvol.inputs["Density"].default_value = 0.0012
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
print(f"V17_H04_DEVICE={scene.cycles.device}", flush=True)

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

cam_d = bpy.data.cameras.new("H04_HeroCam")
cam_d.lens = 14.2
cam_d.clip_end = 500.0
cam_o = bpy.data.objects.new("H04_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((0.0, -20.4, 3.8))
cam_o.rotation_euler = (Vector((0.0, 2.5, 8.1)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V17_H04_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"V17_H04_DONE: {OUT_RENDER}", flush=True)
