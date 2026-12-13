# -*- coding: utf-8 -*-
"""
M04 函谷关与烽燧 — 电影级 95+ 公共 PBR 材质、大气光照、体积焰/狼烟与写实建筑/人物资产库 (m04_film_aaa_lib.py)
基于已通过验收的 Z17 v3.2 与 Z05 v2.2 实测参数封装，供全 28 座地标专属精雕脚本复用。
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
FILM_OUT_DIR = os.path.join(SCRIPT_DIR, "03_FilmAAA_28_Landmarks")
BATCH1_DIR = os.path.join(SCRIPT_DIR, "01_Hero_Landmarks_Batch1")
TEX_AAA = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"

_IDX = 0
def reset_idx():
    global _IDX
    _IDX = 0

def next_idx():
    global _IDX
    _IDX += 1
    return _IDX


def load_img(path, colorspace='sRGB'):
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def box_uv(mesh, scale=1.0):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            v = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv].uv = (v.x * scale, v.y * scale)
            elif ax >= ay and ax >= az:
                lp[uv].uv = (v.y * scale, v.z * scale)
            else:
                lp[uv].uv = (v.x * scale, v.z * scale)
    bm.to_mesh(mesh)
    bm.free()


def finalize(name, bm, loc, mat, col, uv=1.0, smooth=False, rot=(0, 0, 0), auto_uv=True):
    i = next_idx()
    mesh = bpy.data.meshes.new(f"{name}_{i}")
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    if auto_uv:
        box_uv(mesh, uv)
    obj = bpy.data.objects.new(f"{name}_{i}", mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.04, uv=1.0, rot=(0, 0, 0)):
    cx, cy, cz = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    if min(sx, sy, sz) < 0.008:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    if bevel > 0.004 and min(sx, sy, sz) > bevel * 2.5:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    return finalize(name, bm, (cx, cy, cz), mat, col, uv=uv, rot=rot)


def init_cycles_scene(samples=144, exposure=0.30, res_x=1280, res_y=720):
    reset_idx()
    os.makedirs(FILM_OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type in ('OPTIX', 'CUDA'))
    except Exception:
        pass
    scene.cycles.samples = min(samples, 112)
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPTIX'
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 1
    scene.cycles.volume_step_rate = 1.0
    scene.cycles.volume_max_steps = 128
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 4.5
    try:
        scene.render.use_simplify = True
        scene.cycles.texture_limit_render = '1024'
    except Exception:
        pass
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 95
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = exposure
    col = bpy.data.collections.new("M04_Arch")
    lcol = bpy.data.collections.new("M04_Lights")
    scene.collection.children.link(col)
    scene.collection.children.link(lcol)
    return scene, col, lcol


def set_camera(scene, name, loc, target, lens=22.0, dof_dist=None, fstop=4.0):
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam_d.clip_start = 0.15
    cam_d.clip_end = 1500.0
    if dof_dist is not None:
        cam_d.dof.use_dof = True
        cam_d.dof.focus_distance = dof_dist
        cam_d.dof.aperture_fstop = fstop
    cam_o = bpy.data.objects.new(name, cam_d)
    cam_o.location = loc
    cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    return cam_o


def save_and_render(scene, blend_path, jpg_path, pack=True):
    if pack:
        try:
            bpy.ops.file.pack_all()
        except Exception:
            pass
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[M04 FilmAAA] Saved: {blend_path} | Render: {jpg_path}")


# ==============================================================================
# 1. CALIBRATED 2K PHOTOGRAMMETRY PBR MATERIALS
# ==============================================================================
def make_qin_stone(
    name, subdir="rock_wall_08", uv_scale=0.17, val=0.58, sat=0.14,
    tint_rgb=(0.54, 0.69, 0.78), bump_str=0.82, norm_str=1.18,
    ao_fac=0.74, streak_fac=0.50, moss_fac=0.0, wet_puddles=False,
    coat=0.0, coat_rough=0.14, rough_min=0.40, rough_max=0.90
):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.48

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    pdir = os.path.join(TEX_AAA, subdir)
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    img_d = nt.nodes.new("ShaderNodeTexImage"); img_d.image = load_img(os.path.join(pdir, "Displacement.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n, img_d):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.84; tint.inputs[7].default_value = (*tint_rgb, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])

    mp_s = nt.nodes.new("ShaderNodeMapping"); mp_s.inputs["Scale"].default_value = (0.16, 0.16, 0.04)
    nt.links.new(tc.outputs["Object"], mp_s.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.5; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp_s.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30; cr.color_ramp.elements[0].color = (0.54, 0.60, 0.65, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = 'RGBA'; mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = streak_fac
    nt.links.new(tint.outputs[2], mix_w.inputs[6]); nt.links.new(cr.outputs["Color"], mix_w.inputs[7])
    cur_col = mix_w.outputs[2]

    if moss_fac > 0.0:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
        ns_m = nt.nodes.new("ShaderNodeTexNoise"); ns_m.inputs["Scale"].default_value = 0.10; ns_m.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
        m_add = nt.nodes.new("ShaderNodeMath"); m_add.operation = 'MULTIPLY'
        nt.links.new(sep_n.outputs["Z"], m_add.inputs[0]); nt.links.new(ns_m.outputs["Fac"], m_add.inputs[1])
        cr_m = nt.nodes.new("ShaderNodeValToRGB")
        cr_m.color_ramp.elements[0].position = 0.15; cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        cr_m.color_ramp.elements[1].position = 0.44; cr_m.color_ramp.elements[1].color = (moss_fac, moss_fac, moss_fac, 1.0)
        nt.links.new(m_add.outputs["Value"], cr_m.inputs["Fac"])
        mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = 'RGBA'; mix_m.blend_type = 'MIX'
        mix_m.inputs[7].default_value = (0.032, 0.064, 0.034, 1.0)
        nt.links.new(cr_m.outputs["Color"], mix_m.inputs["Factor"])
        nt.links.new(cur_col, mix_m.inputs[6])
        cur_col = mix_m.outputs[2]

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 10; ao.inputs["Distance"].default_value = 2.8
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = ao_fac
    nt.links.new(cur_col, mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    if wet_puddles:
        ns_p = nt.nodes.new("ShaderNodeTexNoise")
        ns_p.inputs["Scale"].default_value = 0.28; ns_p.inputs["Detail"].default_value = 8.0; ns_p.inputs["Roughness"].default_value = 0.64
        nt.links.new(tc.outputs["Object"], ns_p.inputs["Vector"])
        cr_p = nt.nodes.new("ShaderNodeValToRGB")
        cr_p.color_ramp.elements[0].position = 0.35; cr_p.color_ramp.elements[0].color = (0.12, 0.12, 0.12, 1.0)
        cr_p.color_ramp.elements[1].position = 0.68; cr_p.color_ramp.elements[1].color = (0.56, 0.56, 0.56, 1.0)
        nt.links.new(ns_p.outputs["Fac"], cr_p.inputs["Fac"])
        nt.links.new(cr_p.outputs["Color"], bsdf.inputs["Roughness"])
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.76
            bsdf.inputs["Coat Roughness"].default_value = 0.14
    else:
        rm_r = nt.nodes.new("ShaderNodeMapRange")
        rm_r.inputs["To Min"].default_value = rough_min; rm_r.inputs["To Max"].default_value = rough_max
        nt.links.new(img_r.outputs["Color"], rm_r.inputs["Value"])
        nt.links.new(rm_r.outputs["Result"], bsdf.inputs["Roughness"])
        if coat > 0.0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = coat_rough

    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = norm_str
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.045
    nt.links.new(img_d.outputs["Color"], bp.inputs["Height"])
    nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_pbr_surface(name, subdir, uv_scale=0.45, val=0.42, sat=0.45, tint_rgb=(0.72, 0.62, 0.48), metal=0.0, rmin=0.45, rmax=0.88, norm_str=0.85, ao_fac=0.58):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    pdir = os.path.join(TEX_AAA, subdir)
    img_a = nt.nodes.new("ShaderNodeTexImage"); img_a.image = load_img(os.path.join(pdir, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = load_img(os.path.join(pdir, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = load_img(os.path.join(pdir, "nor_gl.jpg"), 'Non-Color')
    for im in (img_a, img_r, img_n):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
    nt.links.new(img_a.outputs["Color"], hsv.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 0.85; tint.inputs[7].default_value = (*tint_rgb, 1.0)
    nt.links.new(hsv.outputs["Color"], tint.inputs[6])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.6
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = ao_fac
    nt.links.new(tint.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = rmin; rm.inputs["To Max"].default_value = rmax
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = norm_str
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"]); nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_verdigris_bronze(name="M04_VerdigrisBronze", uv_scale=0.30, val=1.18, patina_amt=0.82, metallic=0.52):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic; bsdf.inputs["Specular IOR Level"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    p_met = os.path.join(TEX_AAA, "metal_plate_02")
    p_pat = os.path.join(TEX_AAA, "green_metal_rust")
    img_m = nt.nodes.new("ShaderNodeTexImage"); img_m.image = load_img(os.path.join(p_met, "Diffuse.jpg"), 'sRGB')
    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.image = load_img(os.path.join(p_met, "Rough.jpg"), 'Non-Color')
    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.image = load_img(os.path.join(p_met, "nor_gl.jpg"), 'Non-Color')
    img_p = nt.nodes.new("ShaderNodeTexImage"); img_p.image = load_img(os.path.join(p_pat, "Diffuse.jpg"), 'sRGB')
    for im in (img_m, img_r, img_n, img_p):
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    hsv_m = nt.nodes.new("ShaderNodeHueSaturation"); hsv_m.inputs["Saturation"].default_value = 0.45; hsv_m.inputs["Value"].default_value = val * 0.82
    nt.links.new(img_m.outputs["Color"], hsv_m.inputs["Color"])
    tint_m = nt.nodes.new("ShaderNodeMix"); tint_m.data_type = 'RGBA'; tint_m.blend_type = 'MULTIPLY'
    tint_m.inputs["Factor"].default_value = 0.85; tint_m.inputs[7].default_value = (0.36, 0.46, 0.38, 1.0)
    nt.links.new(hsv_m.outputs["Color"], tint_m.inputs[6])
    hsv_p = nt.nodes.new("ShaderNodeHueSaturation"); hsv_p.inputs["Hue"].default_value = 0.53; hsv_p.inputs["Saturation"].default_value = 0.72; hsv_p.inputs["Value"].default_value = val * 1.15
    nt.links.new(img_p.outputs["Color"], hsv_p.inputs["Color"])
    tint_p = nt.nodes.new("ShaderNodeMix"); tint_p.data_type = 'RGBA'; tint_p.blend_type = 'MULTIPLY'
    tint_p.inputs["Factor"].default_value = 0.80; tint_p.inputs[7].default_value = (0.38, 0.76, 0.66, 1.0)
    nt.links.new(hsv_p.outputs["Color"], tint_p.inputs[6])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.32, 0.32, 0.32, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (patina_amt, patina_amt, patina_amt, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    mix_bp = nt.nodes.new("ShaderNodeMix"); mix_bp.data_type = 'RGBA'
    nt.links.new(cr.outputs["Color"], mix_bp.inputs["Factor"])
    nt.links.new(tint_m.outputs[2], mix_bp.inputs[6]); nt.links.new(tint_p.outputs[2], mix_bp.inputs[7])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 10; ao.inputs["Distance"].default_value = 2.2
    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.62
    nt.links.new(mix_bp.outputs[2], mix_ao.inputs[6]); nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.30; rm.inputs["To Max"].default_value = 0.64
    nt.links.new(img_r.outputs["Color"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value = 0.80
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"]); nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_volumetric_fire(name="M04_VolFire", strength=9.4, smoke_top=0.22):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); pvol = nt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.09, 0.08, 0.075, 1.0); pvol.inputs["Anisotropy"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mp_w = nt.nodes.new("ShaderNodeMapping"); mp_w.inputs["Scale"].default_value = (2.8, 2.8, 1.15)
    nt.links.new(tc.outputs["Object"], mp_w.inputs["Vector"])
    ns_w = nt.nodes.new("ShaderNodeTexNoise"); ns_w.inputs["Scale"].default_value = 2.6; ns_w.inputs["Detail"].default_value = 8.0; ns_w.inputs["Roughness"].default_value = 0.65; ns_w.inputs["Distortion"].default_value = 1.65
    nt.links.new(mp_w.outputs["Vector"], ns_w.inputs["Vector"])
    mx2 = nt.nodes.new("ShaderNodeMath"); mx2.operation = 'MULTIPLY'; nt.links.new(sep.outputs["X"], mx2.inputs[0]); nt.links.new(sep.outputs["X"], mx2.inputs[1])
    my2 = nt.nodes.new("ShaderNodeMath"); my2.operation = 'MULTIPLY'; nt.links.new(sep.outputs["Y"], my2.inputs[0]); nt.links.new(sep.outputs["Y"], my2.inputs[1])
    r2 = nt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; nt.links.new(mx2.outputs["Value"], r2.inputs[0]); nt.links.new(my2.outputs["Value"], r2.inputs[1])
    rad = nt.nodes.new("ShaderNodeMath"); rad.operation = 'SQRT'; nt.links.new(r2.outputs["Value"], rad.inputs[0])
    z_rad = nt.nodes.new("ShaderNodeMapRange"); z_rad.clamp = True
    z_rad.inputs["From Min"].default_value = 0.0; z_rad.inputs["From Max"].default_value = 1.0
    z_rad.inputs["To Min"].default_value = 0.90; z_rad.inputs["To Max"].default_value = 0.24
    nt.links.new(sep.outputs["Z"], z_rad.inputs["Value"])
    r_n = nt.nodes.new("ShaderNodeMath"); r_n.operation = 'DIVIDE'; nt.links.new(rad.outputs["Value"], r_n.inputs[0]); nt.links.new(z_rad.outputs["Result"], r_n.inputs[1])
    env_r = nt.nodes.new("ShaderNodeMapRange"); env_r.clamp = True; env_r.inputs["From Min"].default_value = 0.0; env_r.inputs["From Max"].default_value = 1.0; env_r.inputs["To Min"].default_value = 1.0; env_r.inputs["To Max"].default_value = 0.0
    nt.links.new(r_n.outputs["Value"], env_r.inputs["Value"])
    env_z = nt.nodes.new("ShaderNodeValToRGB")
    env_z.color_ramp.elements[0].position = 0.0; env_z.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = env_z.color_ramp.elements.new(0.07); e1.color = (1.0, 1.0, 1.0, 1.0)
    e2 = env_z.color_ramp.elements.new(0.42); e2.color = (0.78, 0.78, 0.78, 1.0)
    env_z.color_ramp.elements[3].position = 0.94; env_z.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Z"], env_z.inputs["Fac"])
    env_b = nt.nodes.new("ShaderNodeMath"); env_b.operation = 'MULTIPLY'; nt.links.new(env_r.outputs["Result"], env_b.inputs[0]); nt.links.new(env_z.outputs["Color"], env_b.inputs[1])
    mp_t = nt.nodes.new("ShaderNodeMapping"); mp_t.inputs["Scale"].default_value = (4.6, 4.6, 1.1)
    nt.links.new(tc.outputs["Object"], mp_t.inputs["Vector"])
    ns_t = nt.nodes.new("ShaderNodeTexNoise"); ns_t.inputs["Scale"].default_value = 1.85; ns_t.inputs["Detail"].default_value = 10.0; ns_t.inputs["Roughness"].default_value = 0.72; ns_t.inputs["Distortion"].default_value = 2.15
    nt.links.new(mp_t.outputs["Vector"], ns_t.inputs["Vector"])
    cn = nt.nodes.new("ShaderNodeMath"); cn.operation = 'MULTIPLY'; nt.links.new(ns_w.outputs["Fac"], cn.inputs[0]); nt.links.new(ns_t.outputs["Fac"], cn.inputs[1])
    crn = nt.nodes.new("ShaderNodeMapRange"); crn.clamp = True; crn.inputs["From Min"].default_value = 0.14; crn.inputs["From Max"].default_value = 0.56; crn.inputs["To Min"].default_value = 0.0; crn.inputs["To Max"].default_value = 1.0
    nt.links.new(cn.outputs["Value"], crn.inputs["Value"])
    inv_n = nt.nodes.new("ShaderNodeMath"); inv_n.operation = 'SUBTRACT'; inv_n.inputs[0].default_value = 1.0; nt.links.new(crn.outputs["Result"], inv_n.inputs[1])
    ze = nt.nodes.new("ShaderNodeMapRange"); ze.clamp = True; ze.inputs["From Min"].default_value = 0.0; ze.inputs["From Max"].default_value = 0.86; ze.inputs["To Min"].default_value = 0.36; ze.inputs["To Max"].default_value = 1.15
    nt.links.new(sep.outputs["Z"], ze.inputs["Value"])
    er = nt.nodes.new("ShaderNodeMath"); er.operation = 'MULTIPLY'; nt.links.new(inv_n.outputs["Value"], er.inputs[0]); nt.links.new(ze.outputs["Result"], er.inputs[1])
    fld = nt.nodes.new("ShaderNodeMath"); fld.operation = 'SUBTRACT'; nt.links.new(env_b.outputs["Value"], fld.inputs[0]); nt.links.new(er.outputs["Value"], fld.inputs[1])
    fm = nt.nodes.new("ShaderNodeMapRange"); fm.clamp = True; fm.inputs["From Min"].default_value = 0.01; fm.inputs["From Max"].default_value = 0.52; fm.inputs["To Min"].default_value = 0.0; fm.inputs["To Max"].default_value = 1.0
    nt.links.new(fld.outputs["Value"], fm.inputs["Value"])
    fp = nt.nodes.new("ShaderNodeMath"); fp.operation = 'POWER'; fp.inputs[1].default_value = 1.65; nt.links.new(fm.outputs["Result"], fp.inputs[0])
    es = nt.nodes.new("ShaderNodeMath"); es.operation = 'MULTIPLY'; es.inputs[1].default_value = strength; nt.links.new(fp.outputs["Value"], es.inputs[0])
    nt.links.new(es.outputs["Value"], pvol.inputs["Emission Strength"])
    crf = nt.nodes.new("ShaderNodeValToRGB")
    crf.color_ramp.elements[0].position = 0.00; crf.color_ramp.elements[0].color = (0.42, 0.012, 0.0005, 1.0)
    ef1 = crf.color_ramp.elements.new(0.32); ef1.color = (1.00, 0.14, 0.003, 1.0)
    ef2 = crf.color_ramp.elements.new(0.68); ef2.color = (1.00, 0.44, 0.025, 1.0)
    crf.color_ramp.elements[3].position = 0.96; crf.color_ramp.elements[3].color = (1.00, 0.80, 0.24, 1.0)
    nt.links.new(fm.outputs["Result"], crf.inputs["Fac"]); nt.links.new(crf.outputs["Color"], pvol.inputs["Emission Color"])
    df = nt.nodes.new("ShaderNodeMath"); df.operation = 'MULTIPLY'; df.inputs[1].default_value = 0.55; nt.links.new(fm.outputs["Result"], df.inputs[0])
    sz = nt.nodes.new("ShaderNodeMapRange"); sz.clamp = True; sz.inputs["From Min"].default_value = 0.42; sz.inputs["From Max"].default_value = 0.96; sz.inputs["To Min"].default_value = 0.0; sz.inputs["To Max"].default_value = smoke_top
    nt.links.new(sep.outputs["Z"], sz.inputs["Value"])
    sd = nt.nodes.new("ShaderNodeMath"); sd.operation = 'MULTIPLY'; nt.links.new(env_b.outputs["Value"], sd.inputs[0]); nt.links.new(sz.outputs["Result"], sd.inputs[1])
    td = nt.nodes.new("ShaderNodeMath"); td.operation = 'ADD'; nt.links.new(df.outputs["Value"], td.inputs[0]); nt.links.new(sd.outputs["Value"], td.inputs[1])
    nt.links.new(td.outputs["Value"], pvol.inputs["Density"])
    nt.links.new(pvol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_volumetric_smoke_plume(name="M04_WolfSmoke", density=1.35, color=(0.14, 0.16, 0.18)):
    """浓重翻涌的秦代烽燧狼烟黑青烟柱（Object 坐标 X,Y in [-1,1], Z in [0,1]）！"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); pvol = nt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (*color, 1.0); pvol.inputs["Anisotropy"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # Expanding billowing smoke column radius as Z rises
    mx2 = nt.nodes.new("ShaderNodeMath"); mx2.operation = 'MULTIPLY'; nt.links.new(sep.outputs["X"], mx2.inputs[0]); nt.links.new(sep.outputs["X"], mx2.inputs[1])
    my2 = nt.nodes.new("ShaderNodeMath"); my2.operation = 'MULTIPLY'; nt.links.new(sep.outputs["Y"], my2.inputs[0]); nt.links.new(sep.outputs["Y"], my2.inputs[1])
    r2 = nt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; nt.links.new(mx2.outputs["Value"], r2.inputs[0]); nt.links.new(my2.outputs["Value"], r2.inputs[1])
    rad = nt.nodes.new("ShaderNodeMath"); rad.operation = 'SQRT'; nt.links.new(r2.outputs["Value"], rad.inputs[0])
    z_rad = nt.nodes.new("ShaderNodeMapRange"); z_rad.clamp = True; z_rad.inputs["From Min"].default_value = 0.0; z_rad.inputs["From Max"].default_value = 1.0; z_rad.inputs["To Min"].default_value = 0.24; z_rad.inputs["To Max"].default_value = 0.62
    nt.links.new(sep.outputs["Z"], z_rad.inputs["Value"])
    rn = nt.nodes.new("ShaderNodeMath"); rn.operation = 'DIVIDE'; nt.links.new(rad.outputs["Value"], rn.inputs[0]); nt.links.new(z_rad.outputs["Result"], rn.inputs[1])
    er = nt.nodes.new("ShaderNodeMapRange"); er.clamp = True; er.inputs["From Min"].default_value = 0.08; er.inputs["From Max"].default_value = 1.0; er.inputs["To Min"].default_value = 1.0; er.inputs["To Max"].default_value = 0.0
    nt.links.new(rn.outputs["Value"], er.inputs["Value"])
    ez = nt.nodes.new("ShaderNodeValToRGB")
    ez.color_ramp.elements[0].position = 0.0; ez.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = ez.color_ramp.elements.new(0.10); e1.color = (1.0, 1.0, 1.0, 1.0)
    e2 = ez.color_ramp.elements.new(0.68); e2.color = (0.65, 0.65, 0.65, 1.0)
    ez.color_ramp.elements[3].position = 0.96; ez.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Z"], ez.inputs["Fac"])
    eb = nt.nodes.new("ShaderNodeMath"); eb.operation = 'MULTIPLY'; nt.links.new(er.outputs["Result"], eb.inputs[0]); nt.links.new(ez.outputs["Color"], eb.inputs[1])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.8; ns.inputs["Detail"].default_value = 10.0; ns.inputs["Roughness"].default_value = 0.72; ns.inputs["Distortion"].default_value = 1.45
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    crn = nt.nodes.new("ShaderNodeMapRange"); crn.clamp = True; crn.inputs["From Min"].default_value = 0.32; crn.inputs["From Max"].default_value = 0.76; crn.inputs["To Min"].default_value = 0.0; crn.inputs["To Max"].default_value = 1.0
    nt.links.new(ns.outputs["Fac"], crn.inputs["Value"])
    md = nt.nodes.new("ShaderNodeMath"); md.operation = 'MULTIPLY'; nt.links.new(eb.outputs["Value"], md.inputs[0]); nt.links.new(crn.outputs["Result"], md.inputs[1])
    ds = nt.nodes.new("ShaderNodeMath"); ds.operation = 'MULTIPLY'; ds.inputs[1].default_value = density; nt.links.new(md.outputs["Value"], ds.inputs[0])
    nt.links.new(ds.outputs["Value"], pvol.inputs["Density"])
    # Subtle ember underglow ONLY at very base (z < 0.16) so wolf-smoke stays realistic dark charcoal!
    ug = nt.nodes.new("ShaderNodeMapRange"); ug.clamp = True; ug.inputs["From Min"].default_value = 0.0; ug.inputs["From Max"].default_value = 0.16; ug.inputs["To Min"].default_value = 0.22; ug.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], ug.inputs["Value"])
    uge = nt.nodes.new("ShaderNodeMath"); uge.operation = 'MULTIPLY'; nt.links.new(ug.outputs["Result"], uge.inputs[0]); nt.links.new(md.outputs["Value"], uge.inputs[1])
    nt.links.new(uge.outputs["Value"], pvol.inputs["Emission Strength"])
    pvol.inputs["Emission Color"].default_value = (1.0, 0.26, 0.02, 1.0)
    nt.links.new(pvol.outputs["Volume"], out.inputs["Volume"])
    return m


def make_water_material(name="M04_MountainStream", rapids=0.45):
    """写实深涧寒水材质（支持程序化激流白浪丝带，彻底告别塑料白块！）"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.333
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.95; bsdf.inputs["Coat Roughness"].default_value = 0.04
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.14, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 9.0; ns.inputs["Roughness"].default_value = 0.62; ns.inputs["Distortion"].default_value = 1.15
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    if rapids > 0.0:
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.56; cr.color_ramp.elements[0].color = (0.025, 0.058, 0.068, 1.0)
        e1 = cr.color_ramp.elements.new(0.70); e1.color = (0.14, 0.24, 0.28, 1.0)
        cr.color_ramp.elements[2].position = 0.84; cr.color_ramp.elements[2].color = (0.58 * rapids + 0.12, 0.66 * rapids + 0.14, 0.72 * rapids + 0.16, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        rm = nt.nodes.new("ShaderNodeMapRange"); rm.clamp = True; rm.inputs["From Min"].default_value = 0.55; rm.inputs["From Max"].default_value = 0.82; rm.inputs["To Min"].default_value = 0.04; rm.inputs["To Max"].default_value = 0.45
        nt.links.new(ns.outputs["Fac"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.024, 0.052, 0.064, 1.0); bsdf.inputs["Roughness"].default_value = 0.045
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.28; bp.inputs["Distance"].default_value = 0.035
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_standard_palette():
    mats = {}
    mats["ashlar"] = make_qin_stone("M04_Ashlar", "rock_wall_08", uv_scale=0.16, val=0.60, sat=0.14, tint_rgb=(0.54, 0.69, 0.78), bump_str=0.84, ao_fac=0.74, streak_fac=0.52)
    mats["ashlar_warm"] = make_qin_stone("M04_AshlarWarm", "rock_wall_08", uv_scale=0.18, val=0.66, sat=0.35, tint_rgb=(0.76, 0.68, 0.58), bump_str=0.78, ao_fac=0.70, streak_fac=0.45)
    mats["monolith"] = make_qin_stone("M04_Monolith", "rock_08", uv_scale=0.22, val=0.38, sat=0.10, tint_rgb=(0.52, 0.67, 0.76), bump_str=0.60, ao_fac=0.72, streak_fac=0.44)
    mats["monolith_light"] = make_qin_stone("M04_MonolithLight", "rock_08", uv_scale=0.24, val=0.48, sat=0.10, tint_rgb=(0.58, 0.73, 0.82), bump_str=0.52, ao_fac=0.62, streak_fac=0.36)
    mats["road_wet"] = make_qin_stone("M04_WetRoad", "rock_08", uv_scale=0.26, val=0.28, sat=0.08, tint_rgb=(0.48, 0.64, 0.75), bump_str=0.54, ao_fac=0.68, streak_fac=0.32, wet_puddles=True)
    mats["cobble_wet"] = make_qin_stone("M04_WetCobble", "monastery_stone_floor", uv_scale=0.34, val=0.34, sat=0.10, tint_rgb=(0.48, 0.64, 0.74), bump_str=0.62, ao_fac=0.72, streak_fac=0.38, wet_puddles=True)
    mats["mud_wet"] = make_qin_stone("M04_WetMud", "brown_mud_02", uv_scale=0.24, val=0.32, sat=0.38, tint_rgb=(0.56, 0.50, 0.44), bump_str=0.72, ao_fac=0.70, streak_fac=0.30, wet_puddles=True)
    mats["cliff"] = make_qin_stone("M04_Cliff", "rock_face_03", uv_scale=0.068, val=0.44, sat=0.12, tint_rgb=(0.46, 0.63, 0.74), bump_str=1.08, ao_fac=0.78, streak_fac=0.52, moss_fac=0.72)
    mats["cliff_far"] = make_qin_stone("M04_CliffFar", "rock_face_03", uv_scale=0.048, val=0.52, sat=0.10, tint_rgb=(0.52, 0.70, 0.82), bump_str=0.80, ao_fac=0.46, streak_fac=0.28, moss_fac=0.50)
    mats["cave_rock"] = make_qin_stone("M04_CaveRock", "rock_face_03", uv_scale=0.14, val=0.34, sat=0.12, tint_rgb=(0.46, 0.60, 0.70), bump_str=1.15, ao_fac=0.84, streak_fac=0.58, coat=0.38, coat_rough=0.18)

    mats["verdigris"] = make_verdigris_bronze("M04_Verdigris", uv_scale=0.30, val=1.22, patina_amt=0.84, metallic=0.50)
    mats["bronze"] = make_verdigris_bronze("M04_CastBronze", uv_scale=0.48, val=0.92, patina_amt=0.60, metallic=0.64)
    mats["iron"] = make_pbr_surface("M04_BlackIron", "metal_plate_02", uv_scale=0.38, val=0.34, sat=0.14, tint_rgb=(0.60, 0.68, 0.76), metal=0.86, rmin=0.32, rmax=0.58, norm_str=0.68)
    mats["timber"] = make_pbr_surface("M04_Timber", "rough_wood", uv_scale=0.50, val=0.32, sat=0.48, tint_rgb=(0.56, 0.40, 0.28), metal=0.0, rmin=0.66, rmax=0.94, norm_str=0.88)
    mats["planks"] = make_pbr_surface("M04_Planks", "weathered_brown_planks", uv_scale=0.45, val=0.38, sat=0.42, tint_rgb=(0.60, 0.46, 0.34), metal=0.0, rmin=0.62, rmax=0.90, norm_str=0.82)
    mats["straw"] = make_pbr_surface("M04_StrawBrush", "reed_roof_04", uv_scale=0.55, val=0.46, sat=0.58, tint_rgb=(0.76, 0.62, 0.38), metal=0.0, rmin=0.82, rmax=0.98, norm_str=0.95)
    mats["water"] = make_water_material("M04_Water")

    def _s(name, col, metal=0.0, rough=0.68, spec=0.35):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
        return m

    mats["dark_void"] = _s("M04_DarkVoid", (0.010, 0.012, 0.015), metal=0.05, rough=0.92, spec=0.08)
    mats["mortar"] = _s("M04_Mortar", (0.008, 0.010, 0.012), metal=0.0, rough=0.90, spec=0.08)
    mats["lacquer"] = _s("M04_Lacquer", (0.11, 0.026, 0.016), metal=0.06, rough=0.44)
    mats["bronze_gold"] = _s("M04_BronzeGold", (0.28, 0.21, 0.10), metal=0.84, rough=0.34)
    mats["guard_armor"] = _s("M04_GuardArmor", (0.042, 0.046, 0.052), metal=0.36, rough=0.58, spec=0.35)
    mats["guard_cape"] = _s("M04_GuardCape", (0.020, 0.022, 0.028), metal=0.0, rough=0.94, spec=0.08)
    mats["skin_matte"] = _s("M04_SkinMatte", (0.16, 0.11, 0.082), metal=0.0, rough=0.80, spec=0.14)
    mats["charcoal_wood"] = _s("M04_CharredWood", (0.016, 0.013, 0.011), metal=0.0, rough=0.95, spec=0.08)
    mats["pine_needles"] = _s("M04_PineNeedles", (0.022, 0.044, 0.024), metal=0.0, rough=0.88, spec=0.10)
    mats["crimson"] = _s("M04_Crimson", (0.18, 0.022, 0.015), metal=0.0, rough=0.86, spec=0.12)
    mats["tent_cloth"] = _s("M04_TentCloth", (0.11, 0.10, 0.085), metal=0.0, rough=0.92, spec=0.10)
    mats["tent_dark"] = _s("M04_TentDark", (0.038, 0.042, 0.046), metal=0.0, rough=0.94, spec=0.10)
    mats["rope"] = _s("M04_Rope", (0.11, 0.088, 0.058), metal=0.0, rough=0.94, spec=0.10)
    mats["bamboo"] = _s("M04_BambooScroll", (0.24, 0.19, 0.10), metal=0.0, rough=0.66, spec=0.22)
    mats["horse_dark"] = _s("M04_HorseDark", (0.036, 0.022, 0.015), metal=0.0, rough=0.78, spec=0.16)
    mats["horse_bay"] = _s("M04_HorseBay", (0.058, 0.032, 0.017), metal=0.0, rough=0.76, spec=0.16)
    mats["horse_black"] = _s("M04_HorseBlack", (0.016, 0.017, 0.020), metal=0.0, rough=0.74, spec=0.16)
    mats["molten"] = bpy.data.materials.new("M04_MoltenBronze"); mats["molten"].use_nodes = True
    nt = mats["molten"].node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.34, 0.02, 1.0); em.inputs["Strength"].default_value = 16.0
    nt.links.new(em.outputs["Emission"], o.inputs["Surface"])

    # Weathered oxhide drumhead
    ms = bpy.data.materials.new("M04_Oxhide"); ms.use_nodes = True
    nt = ms.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.90; bsdf.inputs["Specular IOR Level"].default_value = 0.10
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.4; ns.inputs["Detail"].default_value = 10.0; ns.inputs["Roughness"].default_value = 0.74
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24; cr.color_ramp.elements[0].color = (0.14, 0.115, 0.078, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.36, 0.31, 0.22, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["drum_skin"] = ms

    # Real Distressed Qin Xiaozhuan '秦' Textured Banners with Alpha Frayed Swallowtail Cutout!
    def _make_tex_banner(mname, tex_fname):
        mb = bpy.data.materials.new(mname); mb.use_nodes = True
        ntb = mb.node_tree; ntb.nodes.clear()
        ob = ntb.nodes.new("ShaderNodeOutputMaterial")
        bb = ntb.nodes.new("ShaderNodeBsdfPrincipled")
        bb.inputs["Roughness"].default_value = 0.92; bb.inputs["Specular IOR Level"].default_value = 0.08
        t_path = os.path.join(SCRIPT_DIR, "textures_gen", tex_fname)
        if os.path.exists(t_path):
            im = ntb.nodes.new("ShaderNodeTexImage"); im.image = load_img(t_path, 'sRGB')
            im.extension = 'CLIP'
            ntb.links.new(im.outputs["Color"], bb.inputs["Base Color"])
            ntb.links.new(im.outputs["Alpha"], bb.inputs["Alpha"])
        else:
            bb.inputs["Base Color"].default_value = (0.02, 0.022, 0.028, 1.0)
        ntb.links.new(bb.outputs["BSDF"], ob.inputs["Surface"])
        return mb

    mats["banner"] = _make_tex_banner("M04_QinBanner", "qin_banner_horizontal.png")
    mats["gold_banner"] = _make_tex_banner("M04_QinGoldBanner", "qin_banner_vertical.png")

    mats["fire"] = make_volumetric_fire("M04_VolFire", strength=10.5)
    mats["fire_big"] = make_volumetric_fire("M04_VolFireBig", strength=14.5, smoke_top=0.30)
    mats["smoke"] = make_volumetric_smoke_plume("M04_WolfSmoke", density=2.2, color=(0.032, 0.038, 0.046))

    me = bpy.data.materials.new("M04_Embers"); me.use_nodes = True
    nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.010, 0.009, 1.0); bsdf.inputs["Roughness"].default_value = 0.96
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.56; cr.color_ramp.elements[0].color = (0.01, 0.001, 0.0002, 1.0)
    e1 = cr.color_ramp.elements.new(0.72); e1.color = (0.55, 0.04, 0.002, 1.0)
    cr.color_ramp.elements[2].position = 0.88; cr.color_ramp.elements[2].color = (1.0, 0.26, 0.010, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 1.45
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["embers"] = me

    msp = bpy.data.materials.new("M04_Sparks"); msp.use_nodes = True
    nt = msp.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.40, 0.028, 1.0); em.inputs["Strength"].default_value = 11.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mats["sparks"] = msp

    return mats


# ==============================================================================
# 2. PHOTOREALISTIC OVERCAST STORM-CLOUD SKY & ATMOSPHERE PRESETS
# ==============================================================================
def setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(44, -16, -20), sun_energy=2.4, mist_center=(0, 80, 32), mist_size=(220, 220, 84), mist_density=0.0065, mist_y_fade=True):
    world = bpy.data.worlds.new(f"M04_World_{style}"); scene.world = world
    world.use_nodes = True; nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Natural horizon-mist-to-zenith dark storm cloud gradient (ZERO swirling marble distortion!)
    # Project sky vector onto flat planar cloud deck: (x / (abs(z)+0.18), y / (abs(z)+0.18)) approximated cleanly via steep Z scaling!
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 8.5)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4; ns.inputs["Detail"].default_value = 12.0; ns.inputs["Roughness"].default_value = 0.68; ns.inputs["Distortion"].default_value = 0.14
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    if style == "misty":
        cr_c.color_ramp.elements[0].position = 0.30; cr_c.color_ramp.elements[0].color = (0.11, 0.16, 0.21, 1.0)
        e1 = cr_c.color_ramp.elements.new(0.56); e1.color = (0.26, 0.36, 0.43, 1.0)
        cr_c.color_ramp.elements[2].position = 0.84; cr_c.color_ramp.elements[2].color = (0.48, 0.58, 0.65, 1.0)
        horiz_col = (0.44, 0.54, 0.62, 1.0)
        bg_str = 1.90; sun_col = (0.72, 0.86, 0.96); fog_col = (0.50, 0.66, 0.78)
    elif style == "dusk_storm":
        cr_c.color_ramp.elements[0].position = 0.30; cr_c.color_ramp.elements[0].color = (0.032, 0.052, 0.078, 1.0)
        e1 = cr_c.color_ramp.elements.new(0.56); e1.color = (0.10, 0.15, 0.21, 1.0)
        cr_c.color_ramp.elements[2].position = 0.84; cr_c.color_ramp.elements[2].color = (0.28, 0.34, 0.40, 1.0)
        horiz_col = (0.26, 0.35, 0.44, 1.0)
        bg_str = 1.75; sun_col = (0.68, 0.78, 0.92); fog_col = (0.38, 0.52, 0.64)
    else:  # stormy
        cr_c.color_ramp.elements[0].position = 0.30; cr_c.color_ramp.elements[0].color = (0.045, 0.072, 0.098, 1.0)
        e1 = cr_c.color_ramp.elements.new(0.56); e1.color = (0.15, 0.22, 0.28, 1.0)
        cr_c.color_ramp.elements[2].position = 0.84; cr_c.color_ramp.elements[2].color = (0.36, 0.47, 0.54, 1.0)
        horiz_col = (0.36, 0.47, 0.55, 1.0)
        bg_str = 2.15; sun_col = (0.72, 0.86, 0.96); fog_col = (0.52, 0.68, 0.78)
    nt.links.new(ns.outputs["Fac"], cr_c.inputs["Fac"])

    # Soft misty horizon fade (blends seamlessly into pale mountain mist near Z = 0..0.16!)
    mr_h = nt.nodes.new("ShaderNodeMapRange"); mr_h.clamp = True
    mr_h.inputs["From Min"].default_value = 0.0; mr_h.inputs["From Max"].default_value = 0.22
    mr_h.inputs["To Min"].default_value = 0.0; mr_h.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr_h.inputs["Value"])
    mix_hz = nt.nodes.new("ShaderNodeMix"); mix_hz.data_type = 'RGBA'
    mix_hz.inputs[6].default_value = horiz_col
    nt.links.new(mr_h.outputs["Result"], mix_hz.inputs["Factor"])
    nt.links.new(cr_c.outputs["Color"], mix_hz.inputs[7])

    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = bg_str
    nt.links.new(mix_hz.outputs[2], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_d = bpy.data.lights.new("M04_OvercastSun", type='SUN')
    sun_d.energy = sun_energy; sun_d.color = sun_col; sun_d.angle = math.radians(22.0)
    sun_o = bpy.data.objects.new(sun_d.name, sun_d)
    sun_o.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    scene.collection.objects.link(sun_o)

    if mist_density > 0.0:
        bm_fog = bmesh.new()
        bmesh.ops.create_cube(bm_fog, size=1.0, matrix=Matrix.Diagonal((*mist_size, 1.0)))
        mfog = bpy.data.materials.new("M04_ValleyMist"); mfog.use_nodes = True
        fnt = mfog.node_tree; fnt.nodes.clear()
        fout = fnt.nodes.new("ShaderNodeOutputMaterial"); pvol = fnt.nodes.new("ShaderNodeVolumeScatter")
        pvol.inputs["Color"].default_value = (*fog_col, 1.0); pvol.inputs["Anisotropy"].default_value = 0.48
        ftc = fnt.nodes.new("ShaderNodeTexCoord"); fsep = fnt.nodes.new("ShaderNodeSeparateXYZ")
        fnt.links.new(ftc.outputs["Generated"], fsep.inputs["Vector"])
        cr_z = fnt.nodes.new("ShaderNodeValToRGB")
        cr_z.color_ramp.elements[0].position = 0.05; cr_z.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
        cr_z.color_ramp.elements[1].position = 0.86; cr_z.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        fnt.links.new(fsep.outputs["Z"], cr_z.inputs["Fac"])
        cur = cr_z.outputs["Color"]
        if mist_y_fade:
            cr_y = fnt.nodes.new("ShaderNodeValToRGB")
            cr_y.color_ramp.elements[0].position = 0.0; cr_y.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
            cr_y.color_ramp.elements[1].position = 0.35; cr_y.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
            fnt.links.new(fsep.outputs["Y"], cr_y.inputs["Fac"])
            my = fnt.nodes.new("ShaderNodeMath"); my.operation = 'MULTIPLY'
            fnt.links.new(cur, my.inputs[0]); fnt.links.new(cr_y.outputs["Color"], my.inputs[1])
            cur = my.outputs["Value"]
        dm = fnt.nodes.new("ShaderNodeMath"); dm.operation = 'MULTIPLY'; dm.inputs[1].default_value = mist_density
        fnt.links.new(cur, dm.inputs[0]); fnt.links.new(dm.outputs["Value"], pvol.inputs["Density"])
        fnt.links.new(pvol.outputs["Volume"], fout.inputs["Volume"])
        finalize("M04_MistDomain", bm_fog, mist_center, mfog, scene.collection, auto_uv=False)


def setup_interior_atmosphere(scene, bg_col=(0.012, 0.020, 0.028), bg_str=0.35, haze_center=(0, 8, 5), haze_size=(48, 60, 24), haze_density=0.0085):
    world = bpy.data.worlds.new("M04_InteriorWorld"); scene.world = world
    world.use_nodes = True; nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*bg_col, 1.0); bg.inputs["Strength"].default_value = bg_str
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if haze_density > 0.0:
        bm_h = bmesh.new()
        bmesh.ops.create_cube(bm_h, size=1.0, matrix=Matrix.Diagonal((*haze_size, 1.0)))
        mh = bpy.data.materials.new("M04_InteriorHaze"); mh.use_nodes = True
        fnt = mh.node_tree; fnt.nodes.clear()
        fout = fnt.nodes.new("ShaderNodeOutputMaterial"); pvol = fnt.nodes.new("ShaderNodeVolumeScatter")
        pvol.inputs["Color"].default_value = (0.42, 0.56, 0.66, 1.0); pvol.inputs["Density"].default_value = haze_density; pvol.inputs["Anisotropy"].default_value = 0.55
        fnt.links.new(pvol.outputs["Volume"], fout.inputs["Volume"])
        finalize("M04_InteriorHaze", bm_h, haze_center, mh, scene.collection, auto_uv=False)


# ==============================================================================
# 3. REUSABLE HERO PROPS, ARCHITECTURE, CLIFFS & HUMAN/CAVALRY SCALE ANCHORS
# ==============================================================================
def add_flagstones(x1, x2, y1, y2, z_top, mat, mortar_mat, col, tile_w=1.55, tile_h=1.25, seed=17):
    add_box("FlagBed", x1, x2, y1, y2, z_top - 0.35, z_top - 0.025, mortar_mat, col, 0.0)
    rng = random.Random(seed)
    bm = bmesh.new()
    y = y1; row = 0
    while y < y2:
        th = min(tile_h * rng.uniform(0.86, 1.14), y2 - y)
        x = x1 + (tile_w * 0.45 if row % 2 == 1 else 0.0)
        while x < x2:
            tw = min(tile_w * rng.uniform(0.82, 1.18), x2 - x)
            if tw > 0.20 and th > 0.20:
                dz = rng.uniform(-0.008, 0.008)
                m = Matrix.Translation((x + tw * 0.5, y + th * 0.5, z_top - 0.03 + dz)) @ Matrix.Diagonal((tw - 0.03, th - 0.03, 0.065, 1.0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=m)
            x += tw
        y += th; row += 1
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.014, segments=1, affect='EDGES', clamp_overlap=True)
    return finalize("M04_Flagstones", bm, (0, 0, 0), mat, col, uv=1.0)


def add_corbelled_parapet(name, x1, x2, y_front, y_back, z_base, mat, col, merlon_step=2.1):
    bm = bmesh.new()
    x = x1 + 0.6
    while x < x2 - 0.5:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y_front - 0.28, z_base - 0.30)) @ Matrix.Diagonal((0.46, 0.56, 0.56, 1.0)))
        x += 1.25
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x1 + x2) * 0.5, (y_front + y_back) * 0.5 - 0.20, z_base + 0.24)) @ Matrix.Diagonal((abs(x2 - x1) + 0.5, abs(y_back - y_front) + 0.55, 0.50, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x1 + x2) * 0.5, y_front + 0.14, z_base + 0.78)) @ Matrix.Diagonal((abs(x2 - x1), 0.70, 0.58, 1.0)))
    xm = x1 + 0.85
    while xm < x2 - 0.65:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xm, y_front + 0.14, z_base + 1.42)) @ Matrix.Diagonal((1.12, 0.70, 0.76, 1.0)))
        xm += merlon_step
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.028, segments=1, affect='EDGES', clamp_overlap=True)
    return finalize(name, bm, (0, 0, 0), mat, col, uv=1.0)


def add_parapet_ring(name, x1, x2, y1, y2, z_base, mat, col, merlon_step=2.05):
    bm = bmesh.new()
    cx, cy = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    sx, sy = abs(x2 - x1), abs(y2 - y1)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, z_base + 0.24)) @ Matrix.Diagonal((sx + 0.7, sy + 0.7, 0.48, 1.0)))
    t_w = 0.72
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y1 + t_w * 0.5, z_base + 0.78)) @ Matrix.Diagonal((sx, t_w, 0.60, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y2 - t_w * 0.5, z_base + 0.78)) @ Matrix.Diagonal((sx, t_w, 0.60, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x1 + t_w * 0.5, cy, z_base + 0.78)) @ Matrix.Diagonal((t_w, sy, 0.60, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x2 - t_w * 0.5, cy, z_base + 0.78)) @ Matrix.Diagonal((t_w, sy, 0.60, 1.0)))
    xm = x1 + 0.75
    while xm < x2 - 0.6:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xm, y1 + t_w * 0.5, z_base + 1.44)) @ Matrix.Diagonal((1.12, t_w, 0.76, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xm, y2 - t_w * 0.5, z_base + 1.44)) @ Matrix.Diagonal((1.12, t_w, 0.76, 1.0)))
        xm += merlon_step
    ym = y1 + 0.75
    while ym < y2 - 0.6:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x1 + t_w * 0.5, ym, z_base + 1.44)) @ Matrix.Diagonal((t_w, 1.12, 0.76, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x2 - t_w * 0.5, ym, z_base + 1.44)) @ Matrix.Diagonal((t_w, 1.12, 0.76, 1.0)))
        ym += merlon_step
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    return finalize(name, bm, (0, 0, 0), mat, col, uv=1.0)


def add_stone_arch_wall(name, cx, y_front, depth, hw, ar, spring_z, top_z, wall_mat, trim_mat, col, segs=32):
    """带精雕放射状楔形拱券石的秦制半圆巨石券拱墙体"""
    bm = bmesh.new()
    yf, yb = y_front, y_front + depth
    for i in range(segs):
        a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
        x0, z0 = math.cos(a0) * ar, spring_z + math.sin(a0) * ar
        x1, z1 = math.cos(a1) * ar, spring_z + math.sin(a1) * ar
        vs = [bm.verts.new((x0, yf, z0)), bm.verts.new((x1, yf, z1)), bm.verts.new((x1, yf, top_z)), bm.verts.new((x0, yf, top_z)),
              bm.verts.new((x0, yb, z0)), bm.verts.new((x1, yb, z1)), bm.verts.new((x1, yb, top_z)), bm.verts.new((x0, yb, top_z))]
        bm.faces.new((vs[0], vs[1], vs[2], vs[3])); bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
        bm.faces.new((vs[0], vs[4], vs[5], vs[1])); bm.faces.new((vs[3], vs[2], vs[6], vs[7]))
    for side in (-1, 1):
        lx, rx = sorted([side * ar, side * hw])
        if rx - lx > 0.05:
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((lx + rx) * 0.5, (yf + yb) * 0.5, top_z * 0.5)) @ Matrix.Diagonal((rx - lx, depth, top_z, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize(f"{name}_Wall", bm, (cx, 0, 0), wall_mat, col, uv=1.0)

    # 19 Radial beveled voussoir wedge stones!
    bm_v = bmesh.new()
    n_v = 19; gap = 0.015; r_out = ar + 0.72
    for i in range(n_v):
        a0 = math.pi * (i / n_v) + gap; a1 = math.pi * ((i + 1) / n_v) - gap
        ro = r_out + (0.12 if i == n_v // 2 else 0.0)
        pts = [
            (math.cos(a0) * ar, yf - 0.10, spring_z + math.sin(a0) * ar),
            (math.cos(a0) * ro, yf - 0.10, spring_z + math.sin(a0) * ro),
            (math.cos(a1) * ro, yf - 0.10, spring_z + math.sin(a1) * ro),
            (math.cos(a1) * ar, yf - 0.10, spring_z + math.sin(a1) * ar),
            (math.cos(a0) * ar, yf + 0.35, spring_z + math.sin(a0) * ar),
            (math.cos(a0) * ro, yf + 0.35, spring_z + math.sin(a0) * ro),
            (math.cos(a1) * ro, yf + 0.35, spring_z + math.sin(a1) * ro),
            (math.cos(a1) * ar, yf + 0.35, spring_z + math.sin(a1) * ar),
        ]
        v = [bm_v.verts.new(p) for p in pts]
        bm_v.faces.new((v[0], v[1], v[2], v[3])); bm_v.faces.new((v[5], v[4], v[7], v[6]))
        bm_v.faces.new((v[1], v[5], v[6], v[2])); bm_v.faces.new((v[0], v[3], v[7], v[4]))
        bm_v.faces.new((v[0], v[4], v[5], v[1])); bm_v.faces.new((v[3], v[2], v[6], v[7]))
    bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
    bmesh.ops.bevel(bm_v, geom=bm_v.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
    finalize(f"{name}_Voussoirs", bm_v, (cx, 0, 0), trim_mat, col, uv=1.0)


def add_vol_fire_volume(loc, sx, sy, sz, mat, col, rot_z=0.0):
    bm_vf = bmesh.new()
    bmesh.ops.create_cube(bm_vf, size=2.0)
    for v in bm_vf.verts:
        v.co.z = (v.co.z + 1.0) * 0.5  # Guaranteed X,Y in [-1,1], Z in [0,1]
    i = next_idx()
    mesh_vf = bpy.data.meshes.new(f"M04_VolFire_{i}")
    bm_vf.to_mesh(mesh_vf); bm_vf.free()
    obj_vf = bpy.data.objects.new(f"M04_VolFire_{i}", mesh_vf)
    obj_vf.location = loc
    obj_vf.scale = (sx, sy, sz)
    obj_vf.rotation_euler = (0.0, 0.0, rot_z)
    obj_vf.data.materials.append(mat)
    col.objects.link(obj_vf)
    return obj_vf


def add_ding_brazier(x, y, z, mats, col, lcol, scale=1.0, energy=2600.0, sparks=True, fire_key="fire", plinth=True):
    zb = z
    if plinth:
        add_box("DingPad", x - 0.92 * scale, x + 0.92 * scale, y - 0.92 * scale, y + 0.92 * scale, z, z + 0.25 * scale, mats["monolith"], col, 0.025)
        zb = z + 0.25 * scale
    bm = bmesh.new()
    for i in range(3):
        a = i * math.tau / 3.0 + 0.45
        ca, sa = math.cos(a), math.sin(a)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.14 * scale, radius2=0.09 * scale, depth=0.34 * scale,
                              matrix=Matrix.Translation((ca * 0.55 * scale, sa * 0.55 * scale, 0.17 * scale)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.095 * scale, radius2=0.18 * scale, depth=0.52 * scale,
                              matrix=Matrix.Translation((ca * 0.49 * scale, sa * 0.49 * scale, 0.54 * scale)))
    segs = 24
    prof = [(0.0, 0.45), (0.20, 0.72), (0.50, 0.88), (0.64, 0.94), (0.76, 0.88), (0.90, 0.96), (1.0, 0.88)]
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * scale, math.sin(j * math.tau / segs) * r * scale, (0.60 + t * 0.76) * scale)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    for side in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((side * 0.94 * scale, 0, 1.50 * scale)) @ Matrix.Diagonal((0.12 * scale, 0.28 * scale, 0.36 * scale, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finalize("M04_Ding", bm, (x, y, zb), mats["bronze"], col, uv=0.5, smooth=True)

    # Recessed dark cracked charcoal bed + 5 crossed charred firewood logs inside the bronze bowl (NO flat glowing pancake!)
    bm_e = bmesh.new()
    bmesh.ops.create_uvsphere(bm_e, u_segments=12, v_segments=7, radius=0.72 * scale)
    for v in bm_e.verts:
        v.co.z *= 0.16
    finalize("M04_Embers", bm_e, (x, y, zb + 1.24 * scale), mats["embers"], col, smooth=True)

    rng = random.Random(int((x * 47 + y * 73 + z * 19) * 10))
    bm_logs = bmesh.new()
    for li in range(5):
        ang = li * math.tau / 5.0 + rng.uniform(-0.25, 0.25)
        tilt = math.radians(rng.uniform(22, 38))
        bmesh.ops.create_cone(
            bm_logs, cap_ends=True, segments=7, radius1=0.085 * scale, radius2=0.065 * scale, depth=0.92 * scale,
            matrix=Matrix.Translation((math.cos(ang) * 0.22 * scale, math.sin(ang) * 0.22 * scale, 1.38 * scale))
            @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
        )
    finalize("M04_FireLogs", bm_logs, (x, y, zb), mats.get("charcoal_wood", mats["timber"]), col, smooth=True, auto_uv=False)

    add_vol_fire_volume((x, y, zb + 1.26 * scale), 0.92 * scale, 0.92 * scale, 2.45 * scale, mats[fire_key], col, rng.uniform(0, math.tau))

    if sparks:
        bm_sp = bmesh.new()
        for _ in range(18):
            sr = rng.uniform(0.008, 0.015) * scale
            ang = rng.uniform(0, math.tau); rs = rng.uniform(0.05, 0.72) * scale; sz = rng.uniform(1.65, 3.85) * scale
            bmesh.ops.create_uvsphere(bm_sp, u_segments=5, v_segments=4, radius=sr,
                                      matrix=Matrix.Translation((math.cos(ang) * rs, math.sin(ang) * rs, sz)) @ Matrix.Diagonal((0.8, 0.8, 1.8, 1.0)))
        finalize("M04_Sparks", bm_sp, (x, y, zb), mats["sparks"], col, auto_uv=False)

    ld = bpy.data.lights.new(f"M04_FirePt_{next_idx()}", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.36, 0.045); ld.shadow_soft_size = 0.50 * scale
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y, zb + 2.05 * scale); lo.visible_glossy = False
    lcol.objects.link(lo)


def add_wall_torch(x, y, z, mats, col, lcol, energy=750.0, scale=1.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.045 * scale, radius2=0.16 * scale, depth=0.62 * scale, matrix=Matrix.Translation((0, 0, 0.30 * scale)))
    finalize("M04_Torch", bm, (x, y, z), mats["iron"], col, smooth=True)
    # Clearly visible roaring volumetric torch flame leaping above iron basket!
    add_vol_fire_volume((x, y, z + 0.54 * scale), 0.38 * scale, 0.38 * scale, 1.25 * scale, mats["fire_big"], col, (x + y) % 6.28)
    ld = bpy.data.lights.new(f"M04_TorchPt_{next_idx()}", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.38, 0.05); ld.shadow_soft_size = 0.25 * scale
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y, z + 0.96 * scale); lo.visible_glossy = False
    lcol.objects.link(lo)


def add_qin_war_drum(cx, cy, z0, radius, mats, col, rot_z=0.0):
    """秦制重木鞍架古牛皮战鼓（带铜钉与拉索，可任意尺寸复用！）"""
    sc = radius / 2.2
    dr_z = z0 + radius * 1.48
    bm_b = bmesh.new(); segs = 36
    prof = [(-0.52 * radius, 0.87), (-0.34 * radius, 0.97), (0.0, 1.04), (0.34 * radius, 0.97), (0.52 * radius, 0.87)]
    rings = [[bm_b.verts.new((math.cos(j * math.tau / segs) * radius * rf, yo, math.sin(j * math.tau / segs) * radius * rf)) for j in range(segs)] for yo, rf in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm_b.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    finalize("M04_DrumShell", bm_b, (cx, cy, dr_z), mats["lacquer"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    bm_s = bmesh.new()
    bmesh.ops.create_cone(bm_s, cap_ends=True, segments=36, radius1=radius * 0.87, radius2=radius * 0.87, depth=radius * 1.06)
    finalize("M04_DrumSkin", bm_s, (cx, cy, dr_z), mats["drum_skin"], col, smooth=True, rot=(math.pi * 0.5, 0, rot_z), auto_uv=False)

    bm_st = bmesh.new()
    for yo in (-0.46 * radius, 0.46 * radius):
        for j in range(28):
            a = j * math.tau / 28.0
            bmesh.ops.create_uvsphere(bm_st, u_segments=6, v_segments=5, radius=0.032 * radius,
                                      matrix=Matrix.Translation((math.cos(a) * radius * 0.92, yo, math.sin(a) * radius * 0.92)))
    finalize("M04_DrumStuds", bm_st, (cx, cy, dr_z), mats["bronze_gold"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    # Heavy timber cradle stand
    bm_cr = bmesh.new()
    h_leg = radius * 0.95
    for sx in (-1, 1):
        bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation((sx * radius * 0.68, 0, h_leg * 0.5)) @ Matrix.Diagonal((0.22 * sc, 0.95 * sc, h_leg, 1.0)))
    bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation((0, 0, h_leg * 0.78)) @ Matrix.Diagonal((radius * 1.85, 0.78 * sc, 0.25 * sc, 1.0)))
    bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation((0, 0, h_leg * 0.28)) @ Matrix.Diagonal((radius * 2.05, 0.65 * sc, 0.22 * sc, 1.0)))
    bmesh.ops.bevel(bm_cr, geom=bm_cr.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
    finalize("M04_DrumStand", bm_cr, (cx, cy, z0), mats["timber"], col, uv=0.6, rot=(0, 0, rot_z))


def add_bronze_horn(cx, cy, cz, inward_sign, scale, yaw_rad, pitch_rad, mats, col):
    """铜绿包浆青铜传声巨号（带加强箍、空心厚唇喇叭口与重铜支架，可用于 Z05 / Z13 / Z18 等）"""
    bm_body = bmesh.new(); segs = 40; L = 10.2 * scale
    prof = [
        (-0.5, 0.34), (-0.2, 0.56), (0.0, 0.72), (1.6, 0.96), (3.4, 1.15), (5.2, 1.38),
        (7.0, 1.78), (8.4, 2.38), (9.6, 3.25), (10.2, 3.85), (10.35, 3.80),
        (10.2, 3.55), (9.3, 2.65), (7.6, 1.65), (4.8, 0.95), (1.2, 0.42),
    ]
    rings = [[bm_body.verts.new(((xp / 10.2) * L * inward_sign, math.cos(j * math.tau / segs) * r * scale * 0.78, math.sin(j * math.tau / segs) * r * scale * 0.78)) for j in range(segs)] for xp, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            if inward_sign > 0:
                bm_body.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][jn], rings[i][jn]))
            else:
                bm_body.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm_body.faces.new(rings[0][::-1] if inward_sign > 0 else rings[0])
    bm_body.faces.new(rings[-1] if inward_sign > 0 else rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm_body, faces=bm_body.faces)
    off_x = -0.44 * L * inward_sign
    bmesh.ops.translate(bm_body, verts=bm_body.verts, vec=(off_x, 0, 0))
    rot = (0.0, pitch_rad, yaw_rad)
    finalize("M04_HornBody", bm_body, (cx, cy, cz), mats["verdigris"], col, uv=0.5, smooth=True, rot=rot)

    bm_r = bmesh.new()
    for fx, fr, fw in [(0.6, 0.94, 0.24), (2.4, 1.12, 0.26), (4.4, 1.36, 0.28), (6.6, 1.76, 0.28), (8.4, 2.48, 0.24)]:
        xc = ((fx / 10.2) * L * inward_sign) + off_x
        bmesh.ops.create_cone(bm_r, cap_ends=True, segments=32, radius1=fr * scale * 0.78, radius2=fr * scale * 0.78, depth=fw * scale,
                              matrix=Matrix.Translation((xc, 0, 0)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    finalize("M04_HornRings", bm_r, (cx, cy, cz), mats["bronze"], col, uv=0.5, smooth=True, rot=rot)

    bm_cr = bmesh.new()
    for sx_pos, rad_at in [(1.6, 0.98), (4.8, 1.38)]:
        xc = ((sx_pos / 10.2) * L * inward_sign) + off_x
        rh = rad_at * scale * 0.78
        for ly in (-1, 1):
            p0 = Vector((xc, ly * rh * 0.60, -rh * 0.65)); p1 = Vector((xc, ly * (rh * 1.15 + 0.3 * scale), -2.75 * scale))
            seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.52 * scale, 0.42 * scale, seg.length, 1.0)))
        bmesh.ops.create_cube(bm_cr, size=1.0, matrix=Matrix.Translation((xc, 0, -2.72 * scale)) @ Matrix.Diagonal((1.0 * scale, rh * 2.5 + 0.7 * scale, 0.26 * scale, 1.0)))
    finalize("M04_HornCradle", bm_cr, (cx, cy, cz), mats["bronze"], col, uv=0.5, rot=rot)


def add_qin_guard(x, y, z, mats, col, pose="halberd", rot_z=0.0, mirror_arm=1.0):
    """电影级写实秦代甲士/守卒（分层扎甲胸甲与甲裙 + 垂坠玄黑布披风 + 自然发髻/秦盔 + 写实四肢姿态，彻底告别圆球红锥木偶！）"""
    bm_a = bmesh.new()
    bm_c = bmesh.new()
    bm_s = bmesh.new()

    # 1. Realistic booted legs & armored greaves (subtle natural wide stance)
    for sx in (-0.125, 0.125):
        # Boots + shin + thigh
        bmesh.ops.create_cube(bm_c, size=1.0, matrix=Matrix.Translation((sx, -0.04, 0.07)) @ Matrix.Diagonal((0.11, 0.22, 0.14, 1.0)))
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=10, radius1=0.068, radius2=0.088, depth=0.44, matrix=Matrix.Translation((sx, 0.0, 0.34)))
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=10, radius1=0.090, radius2=0.105, depth=0.38, matrix=Matrix.Translation((sx, 0.0, 0.70)))

    # 2. Layered Qin lamellar tasset armor skirt (甲裙 — 3 overlapping flared armor tiers + leather waist belt!)
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=16, radius1=0.28, radius2=0.22, depth=0.30, matrix=Matrix.Translation((0, 0, 0.80)) @ Matrix.Diagonal((1.05, 0.78, 1.0, 1.0)))
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=16, radius1=0.25, radius2=0.20, depth=0.20, matrix=Matrix.Translation((0, 0, 0.96)) @ Matrix.Diagonal((1.04, 0.78, 1.0, 1.0)))
    # Sculpted tapered lamellar chestplate with horizontal armor ribs
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=16, radius1=0.20, radius2=0.24, depth=0.44, matrix=Matrix.Translation((0, 0, 1.26)) @ Matrix.Diagonal((1.08, 0.68, 1.0, 1.0)))
    for rz_rib in (1.10, 1.19, 1.28, 1.37):
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=16, radius1=0.225, radius2=0.235, depth=0.045, matrix=Matrix.Translation((0, 0, rz_rib)) @ Matrix.Diagonal((1.08, 0.70, 1.0, 1.0)))
    # Curved lamellar pauldrons (flat organic shoulder plates — NOT big round balls!)
    for sx in (-1, 1):
        bmesh.ops.create_cube(bm_a, size=1.0, matrix=Matrix.Translation((sx * 0.25, 0.0, 1.43)) @ Matrix.Rotation(sx * -0.35, 4, 'Y') @ Matrix.Diagonal((0.16, 0.24, 0.10, 1.0)))
        bmesh.ops.create_cube(bm_a, size=1.0, matrix=Matrix.Translation((sx * 0.27, 0.0, 1.35)) @ Matrix.Rotation(sx * -0.52, 4, 'Y') @ Matrix.Diagonal((0.13, 0.21, 0.09, 1.0)))

    # 3. Flowing Draped Dark Qin Cloth Cloak/Cape hanging down the back & wrapping over shoulders!
    cape_segs_x, cape_segs_z = 9, 10
    cg = []
    for iz in range(cape_segs_z + 1):
        tz = iz / cape_segs_z
        zc = 1.48 - tz * 1.18
        w_c = 0.24 + tz * 0.16
        row = []
        for ix in range(cape_segs_x + 1):
            tx = (ix / cape_segs_x) * 2.0 - 1.0
            xc = tx * w_c
            fold = 0.028 * math.sin(tx * math.pi * 3.0) * (0.25 + tz)
            yc = 0.14 + tz * 0.09 + (1.0 - tx * tx) * 0.05 + fold
            row.append(bm_c.verts.new((xc, yc, zc)))
        cg.append(row)
    for iz in range(cape_segs_z):
        for ix in range(cape_segs_x):
            bm_c.faces.new((cg[iz][ix], cg[iz][ix + 1], cg[iz + 1][ix + 1], cg[iz + 1][ix]))

    # 4. Realistic Human Neck, Subtle Shaded Head & Authentic Qin Warrior Topknot / Dark Bronze Helm (NO red traffic cone!)
    bmesh.ops.create_cone(bm_s, cap_ends=True, segments=10, radius1=0.062, radius2=0.056, depth=0.14, matrix=Matrix.Translation((0, -0.01, 1.54)))
    bmesh.ops.create_uvsphere(bm_s, u_segments=12, v_segments=10, radius=0.105, matrix=Matrix.Translation((0, -0.015, 1.66)) @ Matrix.Diagonal((0.88, 1.02, 1.14, 1.0)))
    # Authentic dark hair crown + classic slanted Qin warrior topknot bun (or low matte iron helmet dome)
    bmesh.ops.create_uvsphere(bm_a, u_segments=12, v_segments=8, radius=0.112, matrix=Matrix.Translation((0, 0.005, 1.71)) @ Matrix.Diagonal((0.92, 1.04, 0.78, 1.0)))
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=10, radius1=0.048, radius2=0.036, depth=0.095, matrix=Matrix.Translation((0.02, 0.03, 1.81)) @ Matrix.Rotation(0.22, 4, 'Y'))

    # 5. Articulated Arms with Bent Elbows & Hands
    if pose in ("drummer", "signaler"):
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.055, radius2=0.068, depth=0.34,
                              matrix=Matrix.Translation((mirror_arm * 0.31, -0.05, 1.56)) @ Matrix.Rotation(-mirror_arm * 0.55, 4, 'Y'))
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.045, radius2=0.055, depth=0.32,
                              matrix=Matrix.Translation((mirror_arm * 0.44, -0.10, 1.80)) @ Matrix.Rotation(-mirror_arm * 0.38, 4, 'Y'))
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.055, radius2=0.068, depth=0.34,
                              matrix=Matrix.Translation((-mirror_arm * 0.28, -0.03, 1.24)) @ Matrix.Rotation(mirror_arm * 0.30, 4, 'Y'))
    elif pose == "halberd":
        # Right arm bent forward gripping halberd shaft; left arm resting at sword hilt
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.055, radius2=0.066, depth=0.32, matrix=Matrix.Translation((0.28, -0.03, 1.26)) @ Matrix.Rotation(-0.18, 4, 'Y'))
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.046, radius2=0.055, depth=0.28, matrix=Matrix.Translation((0.32, -0.14, 1.14)) @ Matrix.Rotation(0.95, 4, 'X'))
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.055, radius2=0.066, depth=0.32, matrix=Matrix.Translation((-0.27, -0.02, 1.24)) @ Matrix.Rotation(0.16, 4, 'Y'))
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.046, radius2=0.055, depth=0.28, matrix=Matrix.Translation((-0.24, -0.10, 1.02)) @ Matrix.Rotation(0.45, 4, 'X'))
    else:
        for sx in (-1, 1):
            bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.054, radius2=0.065, depth=0.32, matrix=Matrix.Translation((sx * 0.27, -0.02, 1.25)) @ Matrix.Rotation(sx * -0.15, 4, 'Y'))
            bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.045, radius2=0.054, depth=0.28, matrix=Matrix.Translation((sx * 0.24, -0.10, 1.03)) @ Matrix.Rotation(0.48, 4, 'X'))

    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    finalize("M04_GuardArmor", bm_a, (x, y, z), mats["guard_armor"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
    finalize("M04_GuardCape", bm_c, (x, y, z), mats["guard_cape"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
    finalize("M04_GuardHead", bm_s, (x, y, z), mats.get("skin_matte", mats["guard_armor"]), col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    if pose == "halberd":
        bm_w = bmesh.new()
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=6, radius1=0.022, radius2=0.018, depth=2.95, matrix=Matrix.Translation((0.34, -0.22, 1.48)))
        finalize("M04_Shaft", bm_w, (x, y, z), mats["timber"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
        bm_bl = bmesh.new()
        bmesh.ops.create_cube(bm_bl, size=1.0, matrix=Matrix.Translation((0.24, -0.22, 2.70)) @ Matrix.Diagonal((0.28, 0.026, 0.075, 1.0)))
        bmesh.ops.create_cone(bm_bl, cap_ends=True, segments=6, radius1=0.036, radius2=0.004, depth=0.34, matrix=Matrix.Translation((0.34, -0.22, 3.08)))
        finalize("M04_Blade", bm_bl, (x, y, z), mats["bronze_gold"], col, rot=(0, 0, rot_z), auto_uv=False)
    elif pose == "drummer":
        bm_st = bmesh.new()
        bmesh.ops.create_cone(bm_st, cap_ends=True, segments=6, radius1=0.025, radius2=0.030, depth=0.82,
                              matrix=Matrix.Translation((mirror_arm * 0.56, -0.12, 2.15)) @ Matrix.Rotation(-mirror_arm * 0.34, 4, 'Y'))
        finalize("M04_Stick", bm_st, (x, y, z), mats["timber"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
    elif pose == "signaler":
        bm_f = bmesh.new()
        bmesh.ops.create_cone(bm_f, cap_ends=True, segments=6, radius1=0.022, radius2=0.016, depth=2.15,
                              matrix=Matrix.Translation((mirror_arm * 0.62, -0.10, 2.30)) @ Matrix.Rotation(-mirror_arm * 0.52, 4, 'Y'))
        finalize("M04_SigPole", bm_f, (x, y, z), mats["timber"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
        bm_fl = bmesh.new()
        bmesh.ops.create_grid(bm_fl, x_segments=8, y_segments=6, size=1.0)
        uv = bm_fl.loops.layers.uv.verify()
        for f in bm_fl.faces:
            for lp in f.loops:
                u = lp.vert.co.x + 0.5; v = lp.vert.co.y + 0.5
                lp[uv].uv = (u, v)
        for v in bm_fl.verts:
            u = v.co.x + 0.5
            v.co.x = mirror_arm * (0.90 + u * 1.45); v.co.z = 2.75 + v.co.y * 0.82; v.co.y = math.sin(u * 5.0) * 0.14
        finalize("M04_SigFlag", bm_fl, (x, y, z), mats["banner"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)


def add_qin_banner(x, y, z, height, mats, col, dir_sign=1.0, tilt_x=0.10, mat_key="banner"):
    """真实小篆『秦』字纹理 + Alpha 裂尾风动秦军大战旗（单面精绘布褶，彻底告别几何色块补丁！）"""
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.058, radius2=0.028, depth=height)
    # Bronze spear finial tip on flagpole
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=6, radius1=0.055, radius2=0.005, depth=0.42, matrix=Matrix.Translation((0, 0, height * 0.5 + 0.20)))
    finalize("M04_Pole", bm_p, (x, y, z + height * 0.5), mats["timber"], col, smooth=True, rot=(0, tilt_x, 0))
    top_x = x + math.sin(tilt_x) * (height * 0.45); top_z = z + height * math.cos(tilt_x)
    anchor = Vector((top_x, y, top_z - 1.05))
    bm_m = bmesh.new()
    bmesh.ops.create_grid(bm_m, x_segments=16, y_segments=10, size=1.0)
    uv = bm_m.loops.layers.uv.verify()
    for f in bm_m.faces:
        for lp in f.loops:
            u = lp.vert.co.x + 0.5; vv = lp.vert.co.y + 0.5
            lp[uv].uv = (u, vv)
    for v in bm_m.verts:
        u = v.co.x + 0.5; vv = v.co.y
        v.co.x = dir_sign * (u * 3.15)
        v.co.z = vv * 1.68 - 0.24 * u * u + math.sin(u * 5.8 + vv * 2.2) * 0.08 * u
        v.co.y = math.sin(u * 6.2 + vv * 1.6) * 0.22 * u
    # Always use horizontal textured Qin banner with tattered swallowtail alpha!
    finalize("M04_FlagBody", bm_m, anchor, mats["banner"], col, smooth=True, auto_uv=False)


def add_cliff_pine(x, y, z, scale, mats, col, seed=17):
    """写实秦岭绝壁虬曲苍松（弯扭深褐树干 + 分层不规则针叶云片，彻底避免绿球塑料感！）"""
    rng = random.Random(seed)
    bm_t = bmesh.new(); bm_f = bmesh.new()
    # Twisted leaning trunk
    p0 = Vector((0, 0, 0)); p1 = Vector((rng.uniform(-0.3, 0.3) * scale, rng.uniform(-0.3, 0.3) * scale, 1.8 * scale))
    p2 = p1 + Vector((rng.uniform(-0.6, 0.6) * scale, rng.uniform(-0.4, 0.4) * scale, 1.9 * scale))
    for a, b, r1, r2 in [(p0, p1, 0.16 * scale, 0.11 * scale), (p1, p2, 0.11 * scale, 0.06 * scale)]:
        seg = b - a; mid = (a + b) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm_t, cap_ends=True, segments=7, radius1=r1, radius2=r2, depth=seg.length, matrix=Matrix.Translation(mid) @ q)
    # 5 irregular layered flat pine needle canopy pads
    for i in range(5):
        ang = i * 1.35 + rng.uniform(-0.3, 0.3)
        dist = rng.uniform(0.35, 1.15) * scale
        hz = (1.6 + i * 0.52) * scale
        r_pad = rng.uniform(0.65, 1.18) * scale
        cx, cy = p1.x * 0.5 + math.cos(ang) * dist, p1.y * 0.5 + math.sin(ang) * dist
        bmesh.ops.create_icosphere(bm_f, subdivisions=2, radius=r_pad,
                                   matrix=Matrix.Translation((cx, cy, hz)) @ Matrix.Diagonal((1.15, 0.95, 0.30, 1.0)))
    for v in bm_f.verts:
        v.co.x += 0.14 * scale * math.sin(v.co.y * 3.1 + seed)
        v.co.z += 0.08 * scale * math.cos(v.co.x * 4.2 - v.co.y * 2.8)
    finalize("M04_PineTrunk", bm_t, (x, y, z), mats["timber"], col, smooth=True, auto_uv=False)
    finalize("M04_PineCanopy", bm_f, (x, y, z), mats.get("pine_needles", mats["cliff"]), col, smooth=True, auto_uv=False)


def add_stratified_cliff(name, x_base, y1, y2, z1, z2, facing_sign, mat, col, seed=17, ny=110, nz=76, slope_out=6.5, pinch_in=0.0):
    bm = bmesh.new(); grid = []
    for iz in range(nz + 1):
        tz = iz / nz; z = z1 + (z2 - z1) * tz; row = []
        for iy in range(ny + 1):
            ty = iy / ny; y = y1 + (y2 - y1) * ty
            x_p = facing_sign * (ty * pinch_in)
            v_col = 2.6 * (1.0 - abs(math.sin(y * 0.14 + seed * 1.15 + 0.16 * math.sin(z * 0.07))))
            v_f = 1.45 * math.cos(y * 0.36 + seed * 0.72)
            st = 1.15 * math.sin(z * 0.34 + 0.5 * math.sin(y * 0.09 + seed)) + 0.45 * math.sin(z * 0.88 + y * 0.05)
            cr = 0.60 * math.sin(y * 0.90 + z * 0.70 + seed) * math.cos(y * 0.48 - z * 0.38)
            x = x_base + x_p - facing_sign * (tz * slope_out) + facing_sign * (v_col + v_f + st + cr)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(nz):
        for iy in range(ny):
            if facing_sign > 0:
                bm.faces.new((grid[iz][iy], grid[iz][iy + 1], grid[iz + 1][iy + 1], grid[iz + 1][iy]))
            else:
                bm.faces.new((grid[iz][iy], grid[iz + 1][iy], grid[iz + 1][iy + 1], grid[iz][iy + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finalize(name, bm, (0, 0, 0), mat, col, uv=1.0, smooth=True)


def add_mist_mountain(name, cx, cy, width, height, mat, col, seed=701, z_base=0.0):
    """多八度尖峭断层花岗岩群峰（锐利山脊 + 阶梯岩层 + 纵切山沟，彻底告别圆滚滚包子和三角锥！）"""
    bm = bmesh.new(); nx, nz = 72, 36; grid = []
    for iz in range(nz + 1):
        tz = iz / nz; row = []
        for ix in range(nx + 1):
            tx = (ix / nx) - 0.5; x = cx + tx * width
            # Multi-peak serrated Qinling granite skyline envelope (asymmetric, jagged crags!)
            env = max(0.0, math.cos(tx * math.pi)) ** 1.12
            r1 = 0.24 * (1.0 - abs(math.sin(tx * 7.5 + seed * 0.73)))
            r2 = 0.14 * (1.0 - abs(math.sin(tx * 16.5 - seed * 1.18)))
            r3 = 0.07 * math.cos(tx * 34.0 + seed * 2.1)
            z_top = max(5.0, height * env * (0.76 + r1 + r2 + r3))
            # Terraced rocky strata ledges along cliff face!
            strata = 1.4 * math.sin(tz * 18.0 + tx * 8.0 + seed) * (1.0 - tz * 0.4)
            z = z_base + tz * z_top + strata
            chute = 5.5 * (1.0 - abs(math.sin(tx * 11.0 + tz * 2.8 + seed))) + 2.4 * math.cos(tx * 24.0 - tz * 7.0)
            y = cy + abs(tx) * 26.0 + (1.0 - tz) * 14.0 + chute
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(nz):
        for ix in range(nx):
            bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finalize(name, bm, (0, 0, 0), mat, col, uv=0.14, smooth=True)
