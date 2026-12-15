# -*- coding: utf-8 -*-
"""
m02_cinema_props.py — M02 青铜铸坊与礼门 电影级 3A 写实通用资产与材质工具库 (Blender 5.1.2)
提供经过实渲验证的周代高精写实资产：
- 无缝世界空间 BOX 2K PBR 材质（青石板湿洼/石灰岩/夯土层/风化重木/粗糙茅草/绿锈青铜/编织麻绳/透明浅水）
- CC0 实拍 3D 扫描模型缓存实例化（悬崖/岩石/松树/灌木/蕨类/陶罐/木桶）
- 电影级周代青铜鼎火盆（带铭文弦纹、双耳、三蹄足、黑炭块、真实橙红低火苗与柔烟）
- 真实块石干砌挡墙、风化收分夯土墙（带草顶）、真实斜坡茅草敞棚/悬山亭
- 3D 倒角周代石编磬与木磬架、铁锻砧、粗凿青石水槽、编织竹筐、层叠雾林石灰岩山谷
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix, Euler

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"
HDRI_ROOT = r"E:\game\ZH01_Blender_Rebuild\assets\hdri_4k"
HDRI_OLD  = r"E:\game\ZH01_Blender_Rebuild\assets"
CC0_DIR   = os.path.join(BASE_DIR, "cc0_models")
HDRI_PATH = os.path.join(CC0_DIR, "overcast_soil_puresky_2k.exr")

HDRI_PRESETS = {
    "overcast_clouds": [
        os.path.join(HDRI_ROOT, "kloofendal_48d_partly_cloudy_puresky_4k.exr"),
        os.path.join(HDRI_ROOT, "overcast_soil_puresky_4k.exr"),
        os.path.join(HDRI_OLD,  "kloppenheim_06_puresky_4k.hdr"),
        HDRI_PATH,
    ],
    "misty_valley": [
        os.path.join(HDRI_ROOT, "overcast_soil_puresky_4k.exr"),
        os.path.join(HDRI_ROOT, "kloofendal_48d_partly_cloudy_puresky_4k.exr"),
        os.path.join(HDRI_OLD,  "kloppenheim_01_puresky_4k.hdr"),
        HDRI_PATH,
    ],
    "golden_sun": [
        os.path.join(HDRI_ROOT, "belfast_sunset_puresky_4k.exr"),
        os.path.join(HDRI_OLD,  "sunset_warm_4k.hdr"),
        os.path.join(HDRI_OLD,  "industrial_sunset_02_puresky_4k.hdr"),
        HDRI_PATH,
    ],
    "dusk_twilight": [
        os.path.join(HDRI_ROOT, "qwantani_dusk_2_puresky_4k.exr"),
        os.path.join(HDRI_OLD,  "industrial_sunset_02_puresky_4k.hdr"),
        os.path.join(HDRI_OLD,  "sunset_warm_4k.hdr"),
        HDRI_PATH,
    ],
    "moonlit_night": [
        os.path.join(HDRI_ROOT, "dikhololo_night_4k.exr"),
        os.path.join(HDRI_ROOT, "qwantani_dusk_2_puresky_4k.exr"),
        HDRI_PATH,
    ],
}


def resolve_hdri(preset="overcast_clouds"):
    for p in HDRI_PRESETS.get(preset, [HDRI_PATH]):
        if os.path.isfile(p) and os.path.getsize(p) > 4096:
            return p
    return HDRI_PATH

CC0_MAP = {
    "cliff":      "coastal_cliff_01/coastal_cliff_01_1k.gltf",
    "rocks":      "coast_rocks_01/coast_rocks_01_1k.gltf",
    "moss_rk":    "rock_moss_set_01/rock_moss_set_01_1k.gltf",
    "boulder":    "boulder_01/boulder_01_1k.gltf",
    "boulder2":   "namaqualand_boulder_02/namaqualand_boulder_02_1k.gltf",
    "boulder3":   "namaqualand_boulder_03/namaqualand_boulder_03_1k.gltf",
    "cliff2":     "namaqualand_cliff_02/namaqualand_cliff_02_1k.gltf",
    "pine":       "island_tree_01/island_tree_01_1k.gltf",
    "tree1":      "island_tree_01/island_tree_01_1k.gltf",
    "tree2":      "island_tree_02/island_tree_02_1k.gltf",
    "tree_sm":    "tree_small_02/tree_small_02_1k.gltf",
    "stump":      "tree_stump_01/tree_stump_01_1k.gltf",
    "dead_trunk": "dead_tree_trunk_02/dead_tree_trunk_02_1k.gltf",
    "shrub":      "shrub_01/shrub_01_1k.gltf",
    "fern":       "fern_02/fern_02_1k.gltf",
    "grass":      "grass_medium_01/grass_medium_01_1k.gltf",
    "bermuda":    "grass_bermuda_01/grass_bermuda_01_1k.gltf",
    "barrel":     "wooden_barrels_01/wooden_barrels_01_1k.gltf",
    "bucket":     "wooden_bucket_01/wooden_bucket_01_1k.gltf",
    "crate":      "wooden_crate_01/wooden_crate_01_1k.gltf",
    "table":      "wooden_table_02/wooden_table_02_1k.gltf",
    "stool":      "wooden_stool_02/wooden_stool_02_1k.gltf",
    "vase":       "ceramic_vase_02/ceramic_vase_02_1k.gltf",
    "jug":        "jug_01/jug_01_1k.gltf",
}

_TEX_CACHE = {}
_IMG_CACHE = {}


def load_img(path, colorspace='sRGB'):
    key = (path, colorspace)
    if key in _IMG_CACHE and _IMG_CACHE[key].name in bpy.data.images:
        return _IMG_CACHE[key]
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    _IMG_CACHE[key] = img
    return img


def find_pbr_maps(folder_name):
    d = os.path.join(PBR_ROOT, folder_name)
    out = {"diff": None, "rough": None, "nor": None, "disp": None, "arm": None}
    if not os.path.isdir(d):
        return out
    for fn in sorted(os.listdir(d)):
        low = fn.lower()
        fp = os.path.join(d, fn)
        if not os.path.isfile(fp) or not low.endswith((".jpg", ".jpeg", ".png", ".exr")):
            continue
        if ("diff" in low or "col" in low or "albedo" in low) and not out["diff"]:
            out["diff"] = fp
        elif "arm" in low and not out["arm"]:
            out["arm"] = fp
        elif "rough" in low and not out["rough"]:
            out["rough"] = fp
        elif ("nor_gl" in low or "nor" in low or "normal" in low) and not out["nor"]:
            out["nor"] = fp
        elif "disp" in low and not out["disp"]:
            out["disp"] = fp
    return out


def make_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def get_disp_tex(name, ttype='CLOUDS', scale=0.35, depth=4):
    if name not in _TEX_CACHE or _TEX_CACHE[name].name not in bpy.data.textures:
        t = bpy.data.textures.new(name, type=ttype)
        t.noise_scale = scale
        if hasattr(t, "noise_depth"):
            t.noise_depth = depth
        _TEX_CACHE[name] = t
    return _TEX_CACHE[name]


def apply_weathering(obj, strength=0.04, subdiv=2, tex_name="M02_Disp", ttype='CLOUDS', scale=0.35):
    if not obj or obj.type != 'MESH':
        return
    sub = obj.modifiers.new("SubdivW", 'SUBSURF')
    sub.subdivision_type = 'SIMPLE'
    sub.levels = subdiv
    sub.render_levels = subdiv
    disp = obj.modifiers.new("DisplaceW", 'DISPLACE')
    disp.texture = get_disp_tex(tex_name, ttype=ttype, scale=scale)
    disp.texture_coords = 'GLOBAL'
    disp.strength = strength
    disp.mid_level = 0.5


def make_box_pbr_mat(name, folder, scale=0.45, sat=0.88, val=0.85, hue=0.5,
                     rough_bias=0.0, metallic=0.0, bump_str=0.55,
                     wet_puddle=0.0, moss_tint=0.0, blend=0.28,
                     ao_strength=0.68, ao_dist=1.15, rain_streaks=0.0,
                     ground_dirt_z=None, disp_scale=0.0, normal_str=0.95):
    """v2.0 True Photogrammetry World-Space BOX 2K PBR Shader:
    - Real 2K Diffuse + Dual-Scale Macro Tonal Breakup (zero wallpaper tiling!)
    - Real Photogrammetry ARM.Red micro-AO + Cycles Geometric Crevice AO!
    - Real 2K Normal Map (nor_gl) + Height Bump micro-relief + optional True Cycles Displacement!
    - Optional vertical rain-drip streaks, ground-contact mud/damp darkening & Z-normal moss!
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])

    maps = find_pbr_maps(folder)
    col_out = None
    if maps["diff"]:
        t_d = nt.nodes.new("ShaderNodeTexImage")
        t_d.image = load_img(maps["diff"], 'sRGB')
        t_d.projection = 'BOX'
        t_d.projection_blend = blend
        nt.links.new(mp.outputs["Vector"], t_d.inputs["Vector"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat
        hsv.inputs["Value"].default_value = val
        nt.links.new(t_d.outputs["Color"], hsv.inputs["Color"])
        col_out = hsv.outputs["Color"]

    # Macro tonal variation & weathering breakup (kills CG uniformity & tiling!)
    n_mac = nt.nodes.new("ShaderNodeTexNoise")
    n_mac.inputs["Scale"].default_value = 0.22
    n_mac.inputs["Detail"].default_value = 8.0
    n_mac.inputs["Roughness"].default_value = 0.68
    nt.links.new(geo.outputs["Position"], n_mac.inputs["Vector"])

    if col_out is not None:
        cr_var = nt.nodes.new("ShaderNodeValToRGB")
        cr_var.color_ramp.elements[0].position = 0.28
        cr_var.color_ramp.elements[0].color = (0.76, 0.75, 0.72, 1.0)
        cr_var.color_ramp.elements[1].position = 0.74
        cr_var.color_ramp.elements[1].color = (1.06, 1.05, 1.03, 1.0)
        nt.links.new(n_mac.outputs["Fac"], cr_var.inputs["Fac"])
        mx_var = nt.nodes.new("ShaderNodeMix")
        mx_var.data_type = 'RGBA'
        mx_var.blend_type = 'MULTIPLY'
        mx_var.inputs["Factor"].default_value = 0.62
        nt.links.new(col_out, mx_var.inputs[6])
        nt.links.new(cr_var.outputs["Color"], mx_var.inputs[7])
        col_out = mx_var.outputs[2]

        # Real Photogrammetry Micro-AO from ARM.Red channel!
        if maps["arm"]:
            t_ao_img = nt.nodes.new("ShaderNodeTexImage")
            t_ao_img.image = load_img(maps["arm"], 'Non-Color')
            t_ao_img.projection = 'BOX'
            t_ao_img.projection_blend = blend
            nt.links.new(mp.outputs["Vector"], t_ao_img.inputs["Vector"])
            sep_ao = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(t_ao_img.outputs["Color"], sep_ao.inputs["Color"])
            mx_mao = nt.nodes.new("ShaderNodeMix")
            mx_mao.data_type = 'RGBA'
            mx_mao.blend_type = 'MULTIPLY'
            mx_mao.inputs["Factor"].default_value = 0.72
            nt.links.new(col_out, mx_mao.inputs[6])
            nt.links.new(sep_ao.outputs["Red"], mx_mao.inputs[7])
            col_out = mx_mao.outputs[2]

        # Vertical rainwater drip streaks (weathers ancient walls & masonry realistically!)
        if rain_streaks > 0.01:
            mp_r = nt.nodes.new("ShaderNodeMapping")
            mp_r.inputs["Scale"].default_value = (0.85, 0.85, 0.11)
            nt.links.new(geo.outputs["Position"], mp_r.inputs["Vector"])
            n_r = nt.nodes.new("ShaderNodeTexNoise")
            n_r.inputs["Scale"].default_value = 1.65
            n_r.inputs["Detail"].default_value = 8.0
            n_r.inputs["Roughness"].default_value = 0.72
            nt.links.new(mp_r.outputs["Vector"], n_r.inputs["Vector"])
            cr_r = nt.nodes.new("ShaderNodeValToRGB")
            cr_r.color_ramp.elements[0].position = 0.34
            cr_r.color_ramp.elements[0].color = (0.42, 0.40, 0.36, 1.0)
            cr_r.color_ramp.elements[1].position = 0.66
            cr_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
            nt.links.new(n_r.outputs["Fac"], cr_r.inputs["Fac"])
            mx_r = nt.nodes.new("ShaderNodeMix")
            mx_r.data_type = 'RGBA'
            mx_r.blend_type = 'MULTIPLY'
            mx_r.inputs["Factor"].default_value = min(1.0, rain_streaks)
            nt.links.new(col_out, mx_r.inputs[6])
            nt.links.new(cr_r.outputs["Color"], mx_r.inputs[7])
            col_out = mx_r.outputs[2]

        # Ground-contact mud/dampness darkening near wall foot!
        if ground_dirt_z is not None:
            sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Position"], sep_p.inputs["Vector"])
            mr_g = nt.nodes.new("ShaderNodeMapRange")
            mr_g.inputs["From Min"].default_value = ground_dirt_z
            mr_g.inputs["From Max"].default_value = ground_dirt_z + 1.15
            mr_g.inputs["To Min"].default_value = 0.42
            mr_g.inputs["To Max"].default_value = 1.0
            mr_g.clamp = True
            nt.links.new(sep_p.outputs["Z"], mr_g.inputs["Value"])
            mx_gd = nt.nodes.new("ShaderNodeMix")
            mx_gd.data_type = 'RGBA'
            mx_gd.blend_type = 'MULTIPLY'
            mx_gd.inputs["Factor"].default_value = 0.85
            nt.links.new(col_out, mx_gd.inputs[6])
            nt.links.new(mr_g.outputs["Result"], mx_gd.inputs[7])
            col_out = mx_gd.outputs[2]

        # Natural upward-facing mossy colonization
        if moss_tint > 0.01:
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = 'MULTIPLY'
            nt.links.new(sep.outputs["Z"], mul.inputs[0])
            nt.links.new(n_mac.outputs["Fac"], mul.inputs[1])
            cr = nt.nodes.new("ShaderNodeValToRGB")
            cr.color_ramp.elements[0].position = 0.30
            cr.color_ramp.elements[0].color = (0, 0, 0, 1)
            cr.color_ramp.elements[1].position = 0.66
            cr.color_ramp.elements[1].color = (moss_tint, moss_tint, moss_tint, 1)
            nt.links.new(mul.outputs["Value"], cr.inputs["Fac"])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = 'RGBA'
            mx.inputs[7].default_value = (0.09, 0.14, 0.06, 1.0)
            nt.links.new(cr.outputs["Color"], mx.inputs["Factor"])
            nt.links.new(col_out, mx.inputs[6])
            col_out = mx.outputs[2]

        # Real Cycles Geometric Crevice & Contact Ambient Occlusion (kills floating CG intersections!)
        if ao_strength > 0.01:
            ao_n = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao_n.samples = 12
            ao_n.inputs["Distance"].default_value = ao_dist
            cr_ao = nt.nodes.new("ShaderNodeValToRGB")
            cr_ao.color_ramp.elements[0].position = 0.12
            cr_ao.color_ramp.elements[0].color = (0.28, 0.26, 0.23, 1.0)
            cr_ao.color_ramp.elements[1].position = 0.88
            cr_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
            nt.links.new(ao_n.outputs["AO"], cr_ao.inputs["Fac"])
            mx_ao = nt.nodes.new("ShaderNodeMix")
            mx_ao.data_type = 'RGBA'
            mx_ao.blend_type = 'MULTIPLY'
            mx_ao.inputs["Factor"].default_value = min(1.0, ao_strength)
            nt.links.new(col_out, mx_ao.inputs[6])
            nt.links.new(cr_ao.outputs["Color"], mx_ao.inputs[7])
            col_out = mx_ao.outputs[2]

        nt.links.new(col_out, bsdf.inputs["Base Color"])

    # Roughness
    r_out = None
    if maps["rough"]:
        t_r = nt.nodes.new("ShaderNodeTexImage")
        t_r.image = load_img(maps["rough"], 'Non-Color')
        t_r.projection = 'BOX'
        t_r.projection_blend = blend
        nt.links.new(mp.outputs["Vector"], t_r.inputs["Vector"])
        r_out = t_r.outputs["Color"]
    elif maps["arm"]:
        t_a = nt.nodes.new("ShaderNodeTexImage")
        t_a.image = load_img(maps["arm"], 'Non-Color')
        t_a.projection = 'BOX'
        t_a.projection_blend = blend
        nt.links.new(mp.outputs["Vector"], t_a.inputs["Vector"])
        sep_a = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t_a.outputs["Color"], sep_a.inputs["Color"])
        r_out = sep_a.outputs["Green"]

    if r_out is not None:
        m_add = nt.nodes.new("ShaderNodeMath")
        m_add.operation = 'ADD'
        m_add.use_clamp = True
        m_add.inputs[1].default_value = rough_bias
        nt.links.new(r_out, m_add.inputs[0])
        r_fin = m_add.outputs["Value"]
    else:
        r_fin = None
        bsdf.inputs["Roughness"].default_value = max(0.05, min(0.98, 0.72 + rough_bias))

    if wet_puddle > 0.01:
        n_wet = nt.nodes.new("ShaderNodeTexNoise")
        n_wet.inputs["Scale"].default_value = 0.42
        n_wet.inputs["Detail"].default_value = 7.0
        nt.links.new(geo.outputs["Position"], n_wet.inputs["Vector"])
        crw = nt.nodes.new("ShaderNodeValToRGB")
        crw.color_ramp.elements[0].position = 0.48 - wet_puddle * 0.16
        crw.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1.0)
        crw.color_ramp.elements[1].position = 0.62
        crw.color_ramp.elements[1].color = (0.68, 0.68, 0.68, 1.0)
        nt.links.new(n_wet.outputs["Fac"], crw.inputs["Fac"])
        if r_fin is not None:
            m_min = nt.nodes.new("ShaderNodeMath")
            m_min.operation = 'MINIMUM'
            nt.links.new(r_fin, m_min.inputs[0])
            nt.links.new(crw.outputs["Color"], m_min.inputs[1])
            nt.links.new(m_min.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(crw.outputs["Color"], bsdf.inputs["Roughness"])
        bsdf.inputs["Coat Weight"].default_value = min(0.85, wet_puddle)
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    elif r_fin is not None:
        nt.links.new(r_fin, bsdf.inputs["Roughness"])

    # Crisp World-Space 2K Heightmap Bump + Optional True Geometric Displacement
    # (NOTE: Never feed Tangent-Space NormalMap into BOX-projected procedural meshes without UVs!)
    if maps["disp"] or maps["diff"]:
        t_b = nt.nodes.new("ShaderNodeTexImage")
        t_b.image = load_img(maps["disp"] or maps["diff"], 'Non-Color')
        t_b.projection = 'BOX'
        t_b.projection_blend = blend
        nt.links.new(mp.outputs["Vector"], t_b.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = min(1.0, bump_str * 1.25)
        bmp.inputs["Distance"].default_value = 0.055
        nt.links.new(t_b.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        if disp_scale > 0.001 and maps["disp"]:
            dn = nt.nodes.new("ShaderNodeDisplacement")
            dn.inputs["Midlevel"].default_value = 0.5
            dn.inputs["Scale"].default_value = disp_scale
            nt.links.new(t_b.outputs["Color"], dn.inputs["Height"])
            nt.links.new(dn.outputs["Displacement"], out.inputs["Displacement"])
            m.displacement_method = 'BOTH'
    return m


def make_sculpted_bronze_mat(name="M02_HeroZhouBronze"):
    """Photorealistic Western Zhou patinated relief bronze: verdigris in crevices, dark burnished bronze on rims!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = 0.35

    # Procedural hammered bronze + recessed Zhou Taotie/cloud-band relief height
    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 26.0
    n_fine.inputs["Detail"].default_value = 8.0
    nt.links.new(geo.outputs["Position"], n_fine.inputs["Vector"])

    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'Z'
    wv.inputs["Scale"].default_value = 8.5
    wv.inputs["Distortion"].default_value = 4.2
    wv.inputs["Detail"].default_value = 5.0
    nt.links.new(geo.outputs["Position"], wv.inputs["Vector"])

    # Patina mask driven by AO crevices + fine mottled corrosion
    mul_p = nt.nodes.new("ShaderNodeMath")
    mul_p.operation = 'MULTIPLY'
    nt.links.new(ao.outputs["AO"], mul_p.inputs[0])
    nt.links.new(n_fine.outputs["Fac"], mul_p.inputs[1])

    cr_col = nt.nodes.new("ShaderNodeValToRGB")
    cr_col.color_ramp.elements[0].position = 0.16
    cr_col.color_ramp.elements[0].color = (0.09, 0.19, 0.15, 1.0)   # Deep chalky verdigris in recesses
    e_mid = cr_col.color_ramp.elements.new(0.42)
    e_mid.color = (0.14, 0.18, 0.14, 1.0)                          # Aged olive-patina bronze
    cr_col.color_ramp.elements[2].position = 0.72
    cr_col.color_ramp.elements[2].color = (0.28, 0.22, 0.13, 1.0)  # Burnished warm antique bronze rim
    nt.links.new(mul_p.outputs["Value"], cr_col.inputs["Fac"])
    nt.links.new(cr_col.outputs["Color"], bsdf.inputs["Base Color"])

    # Metallic & roughness contrast (chalky matte verdigris vs gleaming worn metallic edges!)
    mr_met = nt.nodes.new("ShaderNodeMapRange")
    mr_met.inputs["From Min"].default_value = 0.18
    mr_met.inputs["From Max"].default_value = 0.65
    mr_met.inputs["To Min"].default_value = 0.35
    mr_met.inputs["To Max"].default_value = 0.92
    mr_met.clamp = True
    nt.links.new(mul_p.outputs["Value"], mr_met.inputs["Value"])
    nt.links.new(mr_met.outputs["Result"], bsdf.inputs["Metallic"])

    mr_rgh = nt.nodes.new("ShaderNodeMapRange")
    mr_rgh.inputs["From Min"].default_value = 0.18
    mr_rgh.inputs["From Max"].default_value = 0.68
    mr_rgh.inputs["To Min"].default_value = 0.68
    mr_rgh.inputs["To Max"].default_value = 0.28
    mr_rgh.clamp = True
    nt.links.new(mul_p.outputs["Value"], mr_rgh.inputs["Value"])
    nt.links.new(mr_rgh.outputs["Result"], bsdf.inputs["Roughness"])

    # Relief bump combining carved Zhou decorative bands + hammered pits
    mx_h = nt.nodes.new("ShaderNodeMath")
    mx_h.operation = 'ADD'
    nt.links.new(wv.outputs["Fac"], mx_h.inputs[0])
    nt.links.new(n_fine.outputs["Fac"], mx_h.inputs[1])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.45
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(mx_h.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_clear_shallow_water_mat(name="M02_ShallowWater", ripple_center=None, ripple_amp=0.14):
    """Photoreal crystal-clear shallow water showing submerged wet flagstones with gentle ripples."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.72, 0.78, 0.74, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.025
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Transmission Weight"].default_value = 0.90
    bsdf.inputs["Coat Weight"].default_value = 0.35
    bsdf.inputs["Coat Roughness"].default_value = 0.02
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.2
    n1.inputs["Detail"].default_value = 5.0
    n1.inputs["Roughness"].default_value = 0.45
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = ripple_amp
    bmp.inputs["Distance"].default_value = 0.015

    if ripple_center is not None:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (-ripple_center[0], -ripple_center[1], 0.0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = 'RINGS'
        wv.rings_direction = 'Z'
        wv.inputs["Scale"].default_value = 3.6
        wv.inputs["Distortion"].default_value = 0.45
        wv.inputs["Detail"].default_value = 2.0
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])

        # Distance falloff so ripples fade gracefully outward
        vlen = nt.nodes.new("ShaderNodeVectorMath")
        vlen.operation = 'LENGTH'
        nt.links.new(mp.outputs["Vector"], vlen.inputs[0])
        mran = nt.nodes.new("ShaderNodeMapRange")
        mran.inputs["From Min"].default_value = 0.2
        mran.inputs["From Max"].default_value = 3.4
        mran.inputs["To Min"].default_value = 1.0
        mran.inputs["To Max"].default_value = 0.0
        mran.clamp = True
        nt.links.new(vlen.outputs["Value"], mran.inputs["Value"])

        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = 'MULTIPLY'
        nt.links.new(wv.outputs["Fac"], mul.inputs[0])
        nt.links.new(mran.outputs["Result"], mul.inputs[1])

        add = nt.nodes.new("ShaderNodeMath")
        add.operation = 'ADD'
        nt.links.new(mul.outputs["Value"], add.inputs[0])
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = 'MULTIPLY'
        m2.inputs[1].default_value = 0.25
        nt.links.new(n1.outputs["Fac"], m2.inputs[0])
        nt.links.new(m2.outputs["Value"], add.inputs[1])
        nt.links.new(add.outputs["Value"], bmp.inputs["Height"])
    else:
        nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])

    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_fire_and_charcoal_mats(prefix="M02"):
    """Photoreal charcoal, glowing embers, delicate orange flame tongues, and soft smoke volume."""
    m_char = bpy.data.materials.new(f"{prefix}_Charcoal")
    m_char.use_nodes = True
    nt = m_char.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.022, 0.020, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    # Subtle hot ember crevices
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.56
    cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (1.0, 0.16, 0.01, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 4.5
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    m_flame = bpy.data.materials.new(f"{prefix}_Flame")
    m_flame.use_nodes = True
    ntf = m_flame.node_tree
    ntf.nodes.clear()
    outf = ntf.nodes.new("ShaderNodeOutputMaterial")
    mixs = ntf.nodes.new("ShaderNodeMixShader")
    tr = ntf.nodes.new("ShaderNodeBsdfTransparent")
    em = ntf.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 9.5
    tc2 = ntf.nodes.new("ShaderNodeTexCoord")
    sep = ntf.nodes.new("ShaderNodeSeparateXYZ")
    ntf.links.new(tc2.outputs["Generated"], sep.inputs["Vector"])
    crf = ntf.nodes.new("ShaderNodeValToRGB")
    crf.color_ramp.elements[0].position = 0.0
    crf.color_ramp.elements[0].color = (1.0, 0.52, 0.06, 1.0)
    crf.color_ramp.elements[1].position = 0.85
    crf.color_ramp.elements[1].color = (0.95, 0.14, 0.01, 1.0)
    ntf.links.new(sep.outputs["Z"], crf.inputs["Fac"])
    ntf.links.new(crf.outputs["Color"], em.inputs["Color"])
    cra = ntf.nodes.new("ShaderNodeValToRGB")
    cra.color_ramp.elements[0].position = 0.05
    cra.color_ramp.elements[0].color = (0.85, 0.85, 0.85, 1.0)
    cra.color_ramp.elements[1].position = 0.92
    cra.color_ramp.elements[1].color = (0.05, 0.05, 0.05, 1.0)
    ntf.links.new(sep.outputs["Z"], cra.inputs["Fac"])
    ntf.links.new(cra.outputs["Color"], mixs.inputs["Fac"])
    ntf.links.new(tr.outputs["BSDF"], mixs.inputs[1])
    ntf.links.new(em.outputs["Emission"], mixs.inputs[2])
    ntf.links.new(mixs.outputs["Shader"], outf.inputs["Surface"])

    m_smk = bpy.data.materials.new(f"{prefix}_SmokeWisp")
    m_smk.use_nodes = True
    nts = m_smk.node_tree
    nts.nodes.clear()
    outs = nts.nodes.new("ShaderNodeOutputMaterial")
    vp = nts.nodes.new("ShaderNodeVolumePrincipled")
    vp.inputs["Color"].default_value = (0.68, 0.72, 0.74, 1.0)
    vp.inputs["Anisotropy"].default_value = 0.25
    tcs = nts.nodes.new("ShaderNodeTexCoord")
    mp = nts.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nts.links.new(tcs.outputs["Generated"], mp.inputs["Vector"])
    gr = nts.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = 'QUADRATIC_SPHERE'
    nts.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    ns2 = nts.nodes.new("ShaderNodeTexNoise")
    ns2.inputs["Scale"].default_value = 2.8
    ns2.inputs["Detail"].default_value = 5.0
    nts.links.new(tcs.outputs["Object"], ns2.inputs["Vector"])
    m1 = nts.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    nts.links.new(gr.outputs["Fac"], m1.inputs[0])
    nts.links.new(ns2.outputs["Fac"], m1.inputs[1])
    m2 = nts.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    m2.inputs[1].default_value = 0.42
    nts.links.new(m1.outputs["Value"], m2.inputs[0])
    nts.links.new(m2.outputs["Value"], vp.inputs["Density"])
    nts.links.new(vp.outputs["Volume"], outs.inputs["Volume"])
    return m_char, m_flame, m_smk


class CC0Library:
    """Loads each CC0 glTF once into a hidden template collection and spawns fast lightweight instances."""
    def __init__(self):
        self.tpl_col = bpy.data.collections.new("_CC0_Templates")
        bpy.context.scene.collection.children.link(self.tpl_col)
        self.tpl_col.hide_viewport = True
        self.tpl_col.hide_render = True
        self.cache = {}

    def _load(self, key):
        if key in self.cache:
            return self.cache[key]
        rel = CC0_MAP.get(key)
        if not rel:
            return []
        fp = os.path.join(CC0_DIR, rel)
        if not os.path.isfile(fp):
            return []
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=fp)
        added = [o for o in bpy.data.objects if o not in before]
        meshes = []
        for o in added:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            if o.type == 'MESH':
                self.tpl_col.objects.link(o)
                meshes.append(o)
            else:
                bpy.data.objects.remove(o, do_unlink=True)
        self.cache[key] = meshes
        return meshes

    def spawn(self, key, name, loc, scale=1.0, rot_deg=(0, 0, 0), col=None, mat_override=None):
        tpls = self._load(key)
        if not tpls:
            return []
        sc = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
        rz = Euler((math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])), 'XYZ')
        out = []
        for idx, t in enumerate(tpls):
            o = bpy.data.objects.new(f"{name}_{idx}", t.data)
            o.location = loc
            o.rotation_euler = rz
            o.scale = sc
            if mat_override is not None:
                o.data = t.data.copy()
                o.data.materials.clear()
                o.data.materials.append(mat_override)
            (col or bpy.context.scene.collection).objects.link(o)
            out.append(o)
        return out


def setup_cinema_render(scene, samples=128, mist_start=12.0, mist_depth=55.0,
                        mist_color=(0.76, 0.80, 0.81), mist_strength=0.42, exposure=0.0):
    """Standard Blender 5.1.2 OptiX RTX 5070 setup + Mist atmospheric depth + subtle Fog Glow."""
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type in ('OPTIX', 'CUDA'))
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.015
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 0.90
    scene.cycles.volume_max_steps = 64
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 94

    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = exposure

    scene.view_layers[0].use_pass_mist = True
    scene.world.mist_settings.use_mist = True
    scene.world.mist_settings.start = mist_start
    scene.world.mist_settings.depth = mist_depth
    scene.world.mist_settings.falloff = 'QUADRATIC'

    # Blender 5.1 Compositor API
    ng = bpy.data.node_groups.new("M02_Comp", "CompositorNodeTree")
    scene.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new("CompositorNodeRLayers")
    out_n = ng.nodes.new("NodeGroupOutput")

    # Atmospheric mist blend
    m_mul = ng.nodes.new("ShaderNodeMath")
    m_mul.operation = 'MULTIPLY'
    m_mul.inputs[1].default_value = mist_strength
    ng.links.new(rl.outputs["Mist"], m_mul.inputs[0])

    mx = ng.nodes.new("ShaderNodeMix")
    mx.data_type = 'RGBA'
    mx.inputs[7].default_value = (mist_color[0], mist_color[1], mist_color[2], 1.0)
    ng.links.new(m_mul.outputs["Value"], mx.inputs["Factor"])
    ng.links.new(rl.outputs["Image"], mx.inputs[6])

    gl = ng.nodes.new("CompositorNodeGlare")
    if "Type" in gl.inputs:
        gl.inputs["Type"].default_value = 'Fog Glow'
    if "Quality" in gl.inputs:
        gl.inputs["Quality"].default_value = 'High'
    if "Threshold" in gl.inputs:
        gl.inputs["Threshold"].default_value = 1.6
    if "Strength" in gl.inputs:
        gl.inputs["Strength"].default_value = 0.22
    ng.links.new(mx.outputs[2], gl.inputs["Image"])
    ng.links.new(gl.outputs["Image"], out_n.inputs["Image"])


def setup_overcast_hdri_world(scene, strength=1.25, rot_deg=130.0, sun_elev=34.0, sun_azim=132.0,
                              sun_energy=1.65, preset="overcast_clouds", sky_sat=0.68, sky_contrast=0.18,
                              sun_color=(0.96, 0.96, 0.94)):
    """v2.0 Real 4K Cloudy/Golden/Dusk/Night HDRI Sky Dome (preserves real volumetric cloud structure!)."""
    world = scene.world or bpy.data.worlds.new("M02_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    hdri_fp = resolve_hdri(preset)
    if os.path.isfile(hdri_fp):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_deg))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = load_img(hdri_fp, 'Linear Rec.709')
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = -0.02
        bc.inputs["Contrast"].default_value = sky_contrast
        nt.links.new(env.outputs["Color"], bc.inputs["Color"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = sky_sat
        hsv.inputs["Value"].default_value = 0.92
        nt.links.new(bc.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.62, 0.66, 0.68, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Directional cinema key sun
    sd = bpy.data.lights.new("M02_SoftSun", type='SUN')
    sd.energy = sun_energy
    sd.color = sun_color
    sd.angle = math.radians(14.0 if preset in ("golden_sun", "dusk_twilight") else 24.0)
    so = bpy.data.objects.new("M02_SoftSun", sd)
    so.rotation_euler = (math.radians(90.0 - sun_elev), 0.0, math.radians(sun_azim))
    bpy.context.scene.collection.objects.link(so)
    return so


def add_safe_point_light(name, loc, energy, color, radius, col):
    ld = bpy.data.lights.new(name, type='POINT')
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    col.objects.link(lo)
    return lo


def add_cyl(name, p1, p2, r1, r2, mat, col, segs=10):
    v1, v2 = Vector(p1), Vector(p2)
    dv = v2 - v1
    L = dv.length
    if L < 1e-4:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (v1 + v2) * 0.5
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    col.objects.link(o)
    return o


def add_box(name, loc, size, rot_deg, mat, col, bevel=0.02):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2]))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    col.objects.link(o)
    return o


# ==============================================================================
# 电影级核心道具与建筑构件生成器
# ==============================================================================
def build_hero_bronze_brazier(name, loc, scale, mat_bronze, mat_char, mat_flame, mat_smoke, col, rng,
                              lit=True, smoke=True, rot_z=0.0):
    """Authentic patinated Zhou Bronze Ding Brazier with ribbed belly, flared lip, handles, cabriole legs, charcoal & subtle flames."""
    bx, by, bz = loc
    s = scale
    # Lathe bronze cauldron body (hollow interior!)
    bm = bmesh.new()
    segs = 24
    # Outer + inner rim profile (r, z)
    prof = [
        (0.02, 0.30), (0.24, 0.31), (0.37, 0.42), (0.43, 0.58),
        (0.41, 0.69), (0.45, 0.72), (0.45, 0.78), (0.41, 0.80),
        (0.47, 0.84), (0.47, 0.89), (0.41, 0.90),  # Flared upper rim
        (0.38, 0.82), (0.35, 0.64), (0.24, 0.56), (0.02, 0.55)  # Inner cavity
    ]
    rings = []
    for r, z in prof:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ring.append(bm.verts.new((r * s * math.cos(a), r * s * math.sin(a), z * s)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
    # Bottom cap
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new(name, m)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat_bronze)
    col.objects.link(ob)

    # 3 sculpted cabriole tripod legs (slightly flared outward)
    rz_rad = math.radians(rot_z)
    for k in range(3):
        ang = rz_rad + k * (2 * math.pi / 3.0) + 0.35
        ca, sa = math.cos(ang), math.sin(ang)
        p_top = (bx + ca * 0.27 * s, by + sa * 0.27 * s, bz + 0.39 * s)
        p_mid = (bx + ca * 0.33 * s, by + sa * 0.33 * s, bz + 0.20 * s)
        p_bot = (bx + ca * 0.31 * s, by + sa * 0.31 * s, bz + 0.02 * s)
        add_cyl(f"{name}_LegU_{k}", p_top, p_mid, 0.068 * s, 0.052 * s, mat_bronze, col, 9)
        add_cyl(f"{name}_LegL_{k}", p_mid, p_bot, 0.052 * s, 0.044 * s, mat_bronze, col, 9)
        add_cyl(f"{name}_Foot_{k}", (p_bot[0], p_bot[1], bz), (p_bot[0], p_bot[1], bz + 0.05 * s),
                0.058 * s, 0.046 * s, mat_bronze, col, 9)

    # Twin upright rectangular loop handles on rim (立耳)
    for side in (-1, 1):
        ha = rz_rad + (0.0 if side > 0 else math.pi)
        cx, cy = bx + math.cos(ha) * 0.43 * s, by + math.sin(ha) * 0.43 * s
        tx, ty = -math.sin(ha), math.cos(ha)
        for d in (-0.08 * s, 0.08 * s):
            add_cyl(f"{name}_EarP_{side}_{d:+.2f}",
                    (cx + tx * d, cy + ty * d, bz + 0.87 * s),
                    (cx + tx * d, cy + ty * d, bz + 1.07 * s),
                    0.024 * s, 0.022 * s, mat_bronze, col, 7)
        add_cyl(f"{name}_EarTop_{side}",
                (cx - tx * 0.095 * s, cy - ty * 0.095 * s, bz + 1.06 * s),
                (cx + tx * 0.095 * s, cy + ty * 0.095 * s, bz + 1.06 * s),
                0.026 * s, 0.026 * s, mat_bronze, col, 7)

    # Dark charred wood logs & ember bed inside basin (NO glowing cones!)
    for i in range(9):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.02, 0.24) * s
        p1 = (bx + math.cos(a) * rr - 0.12 * s * math.sin(a),
              by + math.sin(a) * rr + 0.12 * s * math.cos(a), bz + 0.72 * s)
        p2 = (bx + math.cos(a) * rr + 0.14 * s * math.sin(a),
              by + math.sin(a) * rr - 0.14 * s * math.cos(a), bz + (0.78 + rng.uniform(0.0, 0.09)) * s)
        add_cyl(f"{name}_Char_{i}", p1, p2, 0.042 * s, 0.036 * s, mat_char, col, 6)

    if lit:
        # 5 delicate curled thin orange flame tongues
        for fi in range(5):
            ang = fi * 1.25 + rng.uniform(-0.3, 0.3)
            fr = rng.uniform(0.02, 0.16) * s
            fh = rng.uniform(0.16, 0.30) * s
            fw = rng.uniform(0.035, 0.060) * s
            bm_f = bmesh.new()
            v0 = bm_f.verts.new((-fw, 0, 0))
            v1 = bm_f.verts.new((fw, 0, 0))
            v2 = bm_f.verts.new((fw * 0.65, 0.02 * s, fh * 0.45))
            v3 = bm_f.verts.new((-fw * 0.65, -0.02 * s, fh * 0.45))
            v4 = bm_f.verts.new((rng.uniform(-0.04, 0.04) * s, rng.uniform(-0.03, 0.03) * s, fh))
            bm_f.faces.new((v0, v1, v2, v3))
            bm_f.faces.new((v3, v2, v4))
            mf = bpy.data.meshes.new(f"{name}_Flame_{fi}")
            bm_f.to_mesh(mf)
            bm_f.free()
            of = bpy.data.objects.new(f"{name}_Flame_{fi}", mf)
            of.location = (bx + math.cos(ang) * fr, by + math.sin(ang) * fr, bz + 0.78 * s)
            of.rotation_euler = (0, 0, rng.uniform(0, 6.28))
            of.data.materials.append(mat_flame)
            of.visible_shadow = False
            of.visible_glossy = False
            of.visible_transmission = False
            of.visible_volume_scatter = False
            col.objects.link(of)

        add_safe_point_light(f"{name}_Light", (bx, by, bz + 1.05 * s), 75.0 * s * s,
                             (1.0, 0.44, 0.12), 0.22 * s, col)

    # Note: Volume smoke cone intentionally disabled in v2.0 (volume_bounces=0 causes foreground white firefly speckles)
    if False and smoke:
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=1.0)
        bmesh.ops.scale(bm_s, vec=(0.48 * s, 0.48 * s, 1.35 * s), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"{name}_Smoke")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"{name}_Smoke", ms)
        os_.location = (bx + 0.08 * s, by, bz + 1.95 * s)
        os_.data.materials.append(mat_smoke)
        os_.visible_shadow = False
        os_.visible_glossy = False
        col.objects.link(os_)
    return ob


def build_cyclopean_wall(name, p_start, p_end, z_bot, height, thickness, mat_stone, col, rng,
                         course_h=0.34, block_w=0.72):
    """Real stacked Zhou cyclopean limestone retaining wall (individual beveled weathered blocks + core backing)."""
    v1, v2 = Vector((p_start[0], p_start[1], 0)), Vector((p_end[0], p_end[1], 0))
    dv = v2 - v1
    L = dv.length
    if L < 0.2:
        return None
    ang = math.atan2(dv.y, dv.x)
    ux, uy = dv.x / L, dv.y / L
    nx, ny = -uy, ux

    # Inner solid core so zero gaps show between blocks
    mid = (v1 + v2) * 0.5
    add_box(f"{name}_Core", (mid.x - nx * thickness * 0.25, mid.y - ny * thickness * 0.25, z_bot + height * 0.5),
            (L, thickness * 0.72, height * 0.96), (0, 0, math.degrees(ang)), mat_stone, col, bevel=0.02)

    bm = bmesh.new()
    n_rows = max(2, int(round(height / course_h)))
    rh = height / n_rows
    for r in range(n_rows):
        zc = z_bot + (r + 0.5) * rh
        cur = 0.0
        if r % 2 == 1:
            cur = -block_w * 0.42
        while cur < L:
            bw = block_w * rng.uniform(0.70, 1.38)
            x0 = max(0.0, cur)
            x1 = min(L, cur + bw - 0.022)
            cur += bw
            seg_w = x1 - x0
            if seg_w < 0.16:
                continue
            xc = (x0 + x1) * 0.5
            bd = thickness * rng.uniform(0.65, 1.05)
            bh = rh * rng.uniform(0.90, 1.03)
            # Local stone block with natural protrusion
            prot = rng.uniform(-0.04, 0.09)
            cx = v1.x + ux * xc + nx * prot
            cy = v1.y + uy * xc + ny * prot
            ret = bmesh.ops.create_cube(bm, size=1.0)
            vs = ret["verts"]
            bmesh.ops.scale(bm, vec=(seg_w, bd, bh), verts=vs)
            # Slight organic rock facet jitter
            for v in vs:
                v.co.x += rng.uniform(-0.025, 0.025)
                v.co.y += rng.uniform(-0.035, 0.035)
                v.co.z += rng.uniform(-0.018, 0.018)
            rot_m = Euler((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), ang), 'XYZ').to_matrix().to_4x4()
            bmesh.ops.transform(bm, matrix=Matrix.Translation((cx, cy, zc)) @ rot_m, verts=vs)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.022, segments=1, affect='EDGES')
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_stone)
    col.objects.link(o)
    return o


def build_rammed_earth_wall(name, p_start, p_end, z_bot, height, thick_bot, mat_earth, mat_thatch,
                            col, rng, thatch_cap=True, erode_top=0.14):
    """Authentic battered Zhou rammed-earth wall (收分夯土墙) with weathered erosion & optional shaggy thatch coping."""
    v1, v2 = Vector((p_start[0], p_start[1], 0)), Vector((p_end[0], p_end[1], 0))
    dv = v2 - v1
    L = dv.length
    if L < 0.3:
        return None
    ang = math.atan2(dv.y, dv.x)
    mid = (v1 + v2) * 0.5
    thick_top = thick_bot * 0.76

    bm = bmesh.new()
    nx = max(8, int(L * 2.4))
    nz = max(5, int(height * 3.0))
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(L, thick_bot, height), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    for v in bm.verts:
        t = (v.co.z + height * 0.5) / max(0.01, height)  # 0 bottom .. 1 top
        # Battered taper upward
        taper = 1.0 - 0.24 * t
        v.co.y *= taper
        # Horizontal strata ledges + organic erosion
        strata = math.sin(v.co.z * 11.5 + v.co.x * 0.4) * 0.025
        v.co.y += strata * (1.0 if v.co.y >= 0 else -1.0)
        if t > 0.88:
            v.co.z -= erode_top * (0.5 + 0.5 * math.sin(v.co.x * 1.9 + rng.uniform(0, 0.3)))
        # Rounded crumbled ends
        end_d = max(0.0, abs(v.co.x) - (L * 0.5 - 0.25)) / 0.25
        if end_d > 0:
            v.co.z -= end_d * 0.08 * t
            v.co.y *= (1.0 - 0.14 * end_d)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (mid.x, mid.y, z_bot + height * 0.5)
    o.rotation_euler = (0, 0, ang)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_earth)
    apply_weathering(o, strength=0.075, subdiv=1, tex_name=f"{name}_RE", scale=0.45)
    col.objects.link(o)

    if thatch_cap and mat_thatch is not None:
        # Shaggy pitched thatch coping cap protecting rammed-earth wall top (like Z18!)
        bm_c = bmesh.new()
        nseg = max(10, int(L * 3.0))
        hw = thick_top * 0.85
        cap_h = 0.28
        for i in range(nseg + 1):
            x = -L * 0.52 + (L * 1.04) * (i / nseg)
            jit = math.sin(x * 4.3) * 0.025
            bm_c.verts.new((x, -hw, -0.06 + jit))
            bm_c.verts.new((x, 0.0, cap_h + jit))
            bm_c.verts.new((x, hw, -0.06 + jit))
            bm_c.verts.new((x, hw * 0.72, -0.14))
            bm_c.verts.new((x, -hw * 0.72, -0.14))
        bm_c.verts.ensure_lookup_table()
        for i in range(nseg):
            b0, b1 = i * 5, (i + 1) * 5
            for k in range(5):
                kn = (k + 1) % 5
                bm_c.faces.new((bm_c.verts[b0 + k], bm_c.verts[b1 + k], bm_c.verts[b1 + kn], bm_c.verts[b0 + kn]))
        # End caps
        bm_c.faces.new([bm_c.verts[k] for k in range(5)][::-1])
        last = nseg * 5
        bm_c.faces.new([bm_c.verts[last + k] for k in range(5)])
        bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
        mc = bpy.data.meshes.new(f"{name}_ThatchCap")
        bm_c.to_mesh(mc)
        bm_c.free()
        oc = bpy.data.objects.new(f"{name}_ThatchCap", mc)
        oc.location = (mid.x, mid.y, z_bot + height - 0.02)
        oc.rotation_euler = (0, 0, ang)
        for p in oc.data.polygons:
            p.use_smooth = True
        oc.data.materials.append(mat_thatch)
        apply_weathering(oc, strength=0.055, subdiv=1, tex_name=f"{name}_TC", scale=0.22)
        col.objects.link(oc)
    return o


def build_thick_thatch_roof(name, loc, width, depth, h_front, h_back, rot_z_deg, mat_thatch, mat_wood, col,
                            gable=False, ridge_h=1.45, eave_overhang=0.55):
    """Seamless world-space BOX shaggy thick thatch roof with ALL 4 edge skirts closed + protruding rafters/ridge."""
    bm = bmesh.new()
    nx, ny = 20, 14
    w = width + eave_overhang * 2
    d = depth + eave_overhang * 2
    thick = 0.28

    def z_top(u, v):
        # u in [-0.5, 0.5] across X, v in [-0.5, 0.5] across Y
        if gable:
            # Ridge along X (v=0 is ridge, v=±0.5 are eaves)
            slope = 1.0 - abs(v) * 2.0
            z = h_front + slope * ridge_h
        else:
            # Mono-pitch from front (v=-0.5) to back (v=+0.5)
            z = h_front + (v + 0.5) * (h_back - h_front)
        # Subtle organic thatch sag & bundle waviness
        z += 0.035 * math.sin(u * 14.0) + 0.025 * math.cos(v * 11.0)
        return z

    tv = []
    bv = []
    for iy in range(ny + 1):
        v = -0.5 + iy / ny
        t_row, b_row = [], []
        for ix in range(nx + 1):
            u = -0.5 + ix / nx
            zt = z_top(u, v)
            # Thicker shaggy eave lip
            edge_k = 1.0 if (iy in (0, ny) or ix in (0, nx)) else 0.92
            t_row.append(bm.verts.new((u * w, v * d, zt + thick * 0.55)))
            b_row.append(bm.verts.new((u * w, v * d, zt - thick * 0.45 * edge_k)))
        tv.append(t_row)
        bv.append(b_row)

    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((tv[iy][ix], tv[iy][ix + 1], tv[iy + 1][ix + 1], tv[iy + 1][ix]))
            bm.faces.new((bv[iy][ix], bv[iy + 1][ix], bv[iy + 1][ix + 1], bv[iy][ix + 1]))
    # Stitch all 4 edge skirts completely closed!
    for ix in range(nx):
        bm.faces.new((bv[0][ix], bv[0][ix + 1], tv[0][ix + 1], tv[0][ix]))
        bm.faces.new((tv[ny][ix], tv[ny][ix + 1], bv[ny][ix + 1], bv[ny][ix]))
    for iy in range(ny):
        bm.faces.new((tv[iy][0], tv[iy + 1][0], bv[iy + 1][0], bv[iy][0]))
        bm.faces.new((bv[iy][nx], bv[iy + 1][nx], tv[iy + 1][nx], tv[iy][nx]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(rot_z_deg))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_thatch)
    apply_weathering(o, strength=0.075, subdiv=1, tex_name=f"{name}_ThDisp", scale=0.26)
    col.objects.link(o)

    # Exposed timber rafters & ridge pole underneath
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    if gable:
        # Heavy protruding timber ridge beam + wind-weighted cross poles
        add_cyl(f"{name}_RidgePole", to_w(-w * 0.54, 0, h_front + ridge_h + 0.16),
                to_w(w * 0.54, 0, h_front + ridge_h + 0.16), 0.10, 0.10, mat_wood, col, 8)
        for rx in [(-w * 0.48 + i * (w * 0.96 / 8)) for i in range(9)]:
            add_cyl(f"{name}_RftF_{rx:+.2f}", to_w(rx, 0, h_front + ridge_h - 0.08),
                    to_w(rx, -d * 0.51, h_front - 0.08), 0.055, 0.05, mat_wood, col, 6)
            add_cyl(f"{name}_RftB_{rx:+.2f}", to_w(rx, 0, h_front + ridge_h - 0.08),
                    to_w(rx, d * 0.51, h_front - 0.08), 0.055, 0.05, mat_wood, col, 6)
    else:
        n_raf = max(6, int(w * 1.4))
        for i in range(n_raf):
            rx = -w * 0.48 + w * 0.96 * (i / max(1, n_raf - 1))
            add_cyl(f"{name}_Rft_{i}", to_w(rx, -d * 0.50, h_front - 0.08),
                    to_w(rx, d * 0.50, h_back - 0.08), 0.058, 0.052, mat_wood, col, 6)
        # Purlin beams across width
        for pv in (-0.42, 0.0, 0.42):
            pz = h_front + (pv + 0.5) * (h_back - h_front) - 0.15
            add_cyl(f"{name}_Purlin_{pv:+.2f}", to_w(-w * 0.50, pv * d, pz),
                    to_w(w * 0.50, pv * d, pz), 0.075, 0.075, mat_wood, col, 7)
    return o


def build_zhou_timber_shed(name, loc, width, depth, h_front, h_back, rot_z_deg,
                           mat_wood, mat_thatch, mat_stone, col, n_cols_x=3, gable=False, ridge_h=1.45):
    """Authentic heavy-timber Zhou shed/pavilion with stone column plinths, square chamfered posts, tie beams, knee braces & thick thatch roof."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    xs = [-width * 0.46 + width * 0.92 * (i / max(1, n_cols_x - 1)) for i in range(n_cols_x)]
    ys = (-depth * 0.44, depth * 0.44)
    hs = (h_front, h_front if gable else h_back)

    for iy, y in enumerate(ys):
        ch = hs[iy]
        for ix, x in enumerate(xs):
            # Carved mossy stone column plinth
            add_box(f"{name}_Plinth_{ix}_{iy}", to_w(x, y, 0.14), (0.44, 0.44, 0.28),
                    (0, 0, rot_z_deg), mat_stone, col, bevel=0.04)
            # Heavy chamfered square timber post
            add_box(f"{name}_Post_{ix}_{iy}", to_w(x, y, ch * 0.5 + 0.05), (0.24, 0.24, ch - 0.05),
                    (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
            # Diagonal knee braces along X
            if ix < n_cols_x - 1:
                add_cyl(f"{name}_BraceR_{ix}_{iy}", to_w(x + 0.08, y, ch - 0.85),
                        to_w(x + 0.72, y, ch - 0.18), 0.055, 0.055, mat_wood, col, 6)
            if ix > 0:
                add_cyl(f"{name}_BraceL_{ix}_{iy}", to_w(x - 0.08, y, ch - 0.85),
                        to_w(x - 0.72, y, ch - 0.18), 0.055, 0.055, mat_wood, col, 6)
        # Longitudinal top lintel beam (protruding past posts!)
        add_box(f"{name}_BeamX_{iy}", to_w(0, y, ch - 0.14), (width + 0.55, 0.22, 0.24),
                (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)

    # Transverse tie beams + gable truss if gable
    for ix, x in enumerate(xs):
        add_box(f"{name}_TieY_{ix}", to_w(x, 0, min(hs) - 0.28), (0.20, depth + 0.50, 0.22),
                (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
        if gable:
            # King post & struts
            add_box(f"{name}_King_{ix}", to_w(x, 0, h_front + ridge_h * 0.45),
                    (0.18, 0.18, ridge_h * 0.90), (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
            for sgn in (-1, 1):
                add_cyl(f"{name}_GStrut_{ix}_{sgn}", to_w(x, sgn * depth * 0.24, h_front - 0.15),
                        to_w(x, sgn * depth * 0.24, h_front + ridge_h * 0.52), 0.07, 0.07, mat_wood, col, 6)

    build_thick_thatch_roof(f"{name}_Roof", loc, width, depth, h_front + 0.02, h_back + 0.02,
                            rot_z_deg, mat_thatch, mat_wood, col, gable=gable, ridge_h=ridge_h)


def build_zhou_qing_stone(name, loc, scale, rot_z_deg, mat_stone, col, thick=0.095, tilt_deg=0.0):
    """Authentic 3D beveled Zhou L-shaped acoustic limestone Qing chime stone (鼓股石编磬)."""
    s = scale
    # Authentic asymmetric Zhou Qing polygon (鼓 short arm, 股 long arm, arched bottom edge)
    pts = [
        (-0.52 * s, -0.32 * s),
        (-0.38 * s,  0.14 * s),
        ( 0.02 * s,  0.40 * s),
        ( 0.54 * s,  0.04 * s),
        ( 0.42 * s, -0.38 * s),
        ( 0.02 * s, -0.10 * s),
    ]
    bm = bmesh.new()
    ht = thick * 0.5 * max(0.6, s)
    f_vs = [bm.verts.new((x, -ht, z)) for x, z in pts]
    b_vs = [bm.verts.new((x,  ht, z)) for x, z in pts]
    bm.faces.new(f_vs)
    bm.faces.new(b_vs[::-1])
    n = len(pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((f_vs[i], b_vs[i], b_vs[ni], f_vs[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.014 * max(0.6, s), segments=2, affect='EDGES')
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (math.radians(tilt_deg), 0, math.radians(rot_z_deg))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_stone)
    col.objects.link(o)
    return o


def build_chime_rack(name, loc, width, rot_z_deg, n_stones, mat_wood, mat_rope, mat_qing, col, height=1.68):
    """Authentic Zhou timber Qing chime rack (磬架) with cross-feet, diagonal struts, rope lashings & graduated 3D stone chimes."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    hw = width * 0.45
    # Two upright posts + broad transverse feet + diagonal struts
    for sgn in (-1, 1):
        px = sgn * hw
        add_box(f"{name}_Foot_{sgn}", to_w(px, 0, 0.065), (0.16, 1.05, 0.13),
                (0, 0, rot_z_deg), mat_wood, col, bevel=0.015)
        add_cyl(f"{name}_Post_{sgn}", to_w(px, 0, 0.08), to_w(px, 0, height + 0.14),
                0.072, 0.064, mat_wood, col, 8)
        for fy in (-0.38, 0.38):
            add_cyl(f"{name}_Strut_{sgn}_{fy:+.1f}", to_w(px, fy, 0.10),
                    to_w(px, 0, 0.62), 0.042, 0.040, mat_wood, col, 6)
        # Rope lashing knot at crossbar junction
        for k in range(3):
            add_cyl(f"{name}_Lash_{sgn}_{k}",
                    to_w(px - 0.11, -0.07, height - 0.07 + k * 0.04),
                    to_w(px + 0.11,  0.07, height + 0.04 - k * 0.03),
                    0.022, 0.022, mat_rope, col, 6)

    # Heavy horizontal top crossbar (protruding past posts)
    add_cyl(f"{name}_Crossbar", to_w(-width * 0.56, 0, height), to_w(width * 0.56, 0, height),
            0.068, 0.064, mat_wood, col, 9)

    # Graduated 3D L-shaped Qing stones hanging slightly turned for rich 3D silhouette
    for i in range(n_stones):
        t = i / max(1, n_stones - 1)
        sx = -hw * 0.78 + (hw * 1.56) * t
        sc = 0.74 - t * 0.24
        rope_len = 0.38 + t * 0.08
        top_z = height - 0.04
        stone_z = top_z - rope_len - 0.20 * sc
        add_cyl(f"{name}_Rope_{i}", to_w(sx, 0, top_z), to_w(sx, 0, stone_z + 0.26 * sc),
                0.016, 0.015, mat_rope, col, 6)
        # Rotate each chime ~22° off-axis so you see its thick stone edge AND carved face!
        build_zhou_qing_stone(f"{name}_Qing_{i}", to_w(sx, 0, stone_z), sc,
                              rot_z_deg + 22.0, mat_qing, col, thick=0.105)


def build_horned_anvil(name, loc, rot_z_deg, mat_iron, mat_stone, mat_wood, col, scale=1.0):
    """Sculpted horned iron smithing/dressing anvil seated on an irregular chiseled rock block with wooden mallet."""
    lx, ly, lz = loc
    s = scale
    # Irregular weathered boulder plinth
    bm_b = bmesh.new()
    bmesh.ops.create_cube(bm_b, size=1.0)
    bmesh.ops.scale(bm_b, vec=(0.76 * s, 0.66 * s, 0.48 * s), verts=bm_b.verts)
    bmesh.ops.subdivide_edges(bm_b, edges=bm_b.edges[:], cuts=3, use_grid_fill=True)
    for v in bm_b.verts:
        if v.co.z < 0.16 * s:
            v.co.x *= 1.12
            v.co.y *= 1.12
    mb = bpy.data.meshes.new(f"{name}_RockBase")
    bm_b.to_mesh(mb)
    bm_b.free()
    ob = bpy.data.objects.new(f"{name}_RockBase", mb)
    ob.location = (lx, ly, lz + 0.24 * s)
    ob.rotation_euler = (0, 0, math.radians(rot_z_deg))
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat_stone)
    apply_weathering(ob, strength=0.065 * s, subdiv=1, tex_name=f"{name}_BD", scale=0.35)
    col.objects.link(ob)

    # Sculpted horned iron anvil (foot + waist + flat face + tapered conical horn + heel)
    bm = bmesh.new()
    # Base foot
    r1 = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, vec=(0.48 * s, 0.30 * s, 0.10 * s), verts=r1)
    bmesh.ops.translate(bm, vec=(0, 0, 0.05 * s), verts=r1)
    # Tapered waist
    r2 = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, vec=(0.30 * s, 0.20 * s, 0.16 * s), verts=r2)
    bmesh.ops.translate(bm, vec=(0, 0, 0.17 * s), verts=r2)
    # Main flat striking face
    r3 = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, vec=(0.56 * s, 0.24 * s, 0.13 * s), verts=r3)
    bmesh.ops.translate(bm, vec=(0.04 * s, 0, 0.30 * s), verts=r3)
    # Conical tapered horn on -X side
    r4 = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10,
                               radius1=0.095 * s, radius2=0.018 * s, depth=0.32 * s)["verts"]
    bmesh.ops.rotate(bm, matrix=Euler((0, math.radians(-90), 0), 'XYZ').to_matrix(), verts=r4)
    bmesh.ops.translate(bm, vec=(-0.38 * s, 0, 0.305 * s), verts=r4)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.008 * s, segments=1, affect='EDGES')
    ma = bpy.data.meshes.new(name)
    bm.to_mesh(ma)
    bm.free()
    oa = bpy.data.objects.new(name, ma)
    oa.location = (lx, ly, lz + 0.46 * s)
    oa.rotation_euler = (0, 0, math.radians(rot_z_deg))
    for p in oa.data.polygons:
        p.use_smooth = True
    oa.data.materials.append(mat_iron)
    col.objects.link(oa)

    # Wooden mallet resting atop anvil
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    add_cyl(f"{name}_MalletH", (lx - 0.05 * ca * s, ly - 0.05 * sa * s, lz + 0.85 * s),
            (lx + 0.36 * ca * s, ly + 0.36 * sa * s, lz + 0.85 * s), 0.018 * s, 0.016 * s, mat_wood, col, 6)
    add_cyl(f"{name}_MalletHead", (lx - 0.04 * ca * s, ly - 0.04 * sa * s, lz + 0.82 * s),
            (lx - 0.04 * ca * s, ly - 0.04 * sa * s, lz + 0.94 * s), 0.052 * s, 0.048 * s, mat_wood, col, 8)
    return oa


def build_stone_water_trough(name, loc, length, width, height, rot_z_deg, mat_stone, mat_water, col):
    """Hand-chiseled rounded-rim stone water-grinding trough brimming with reflective clear water."""
    bm = bmesh.new()
    wall = 0.16
    # Build 4 thick walls + thick bottom slab then subdivide & organic-displace
    # Bottom
    v_b = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, vec=(length, width, height * 0.42), verts=v_b)
    bmesh.ops.translate(bm, vec=(0, 0, height * 0.21), verts=v_b)
    # 4 sides
    for sy in (-1, 1):
        vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=(length, wall, height), verts=vs)
        bmesh.ops.translate(bm, vec=(0, sy * (width * 0.5 - wall * 0.5), height * 0.5), verts=vs)
    for sx in (-1, 1):
        vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=(wall, width - wall * 1.6, height), verts=vs)
        bmesh.ops.translate(bm, vec=(sx * (length * 0.5 - wall * 0.5), 0, height * 0.5), verts=vs)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.045, segments=2, affect='EDGES')
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(rot_z_deg))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_stone)
    apply_weathering(o, strength=0.038, subdiv=1, tex_name=f"{name}_TrD", scale=0.35)
    col.objects.link(o)

    # Water surface inside trough
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=8, y_segments=4, size=1.0)
    bmesh.ops.scale(bm_w, vec=((length - wall * 1.8) * 0.5, (width - wall * 1.8) * 0.5, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new(f"{name}_Water")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new(f"{name}_Water", mw)
    ow.location = (loc[0], loc[1], loc[2] + height * 0.84)
    ow.rotation_euler = (0, 0, math.radians(rot_z_deg))
    ow.data.materials.append(mat_water)
    col.objects.link(ow)
    return o


def build_woven_basket(name, loc, radius, height, mat_reed, mat_sand, col, filled=True):
    """Tapered ribbed woven willow/reed basket filled with quartz grinding sand."""
    bm = bmesh.new()
    segs = 18
    rings = []
    for k in range(7):
        t = k / 6.0
        r = radius * (0.72 + 0.28 * t + 0.025 * math.sin(t * 28.0))
        z = t * height
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / segs),
                              r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)]
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_reed)
    col.objects.link(o)

    if filled and mat_sand is not None:
        bm_s = bmesh.new()
        bmesh.ops.create_uvsphere(bm_s, u_segments=14, v_segments=8, radius=radius * 0.90)
        bmesh.ops.scale(bm_s, vec=(1.0, 1.0, 0.24), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"{name}_Sand")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"{name}_Sand", ms)
        os_.location = (loc[0], loc[1], loc[2] + height * 0.82)
        for p in os_.data.polygons:
            p.use_smooth = True
        os_.data.materials.append(mat_sand)
        col.objects.link(os_)
    return o


def build_layered_mist_mountains(name, x_range, y_range, z_base, height_fn, mat_mtn, cc0, col, rng,
                                 n_trees=24, mist_mat=None):
    """Craggy displaced forested limestone mountain ridge extending deep to Z=-8m with grounded CC0 trees (ZERO flat green paper!)."""
    bm = bmesh.new()
    nx, ny = 48, 28
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=1.0)
    x0, x1 = x_range
    y0, y1 = y_range
    for v in bm.verts:
        u = (v.co.x + 1.0) * 0.5
        vv = (v.co.y + 1.0) * 0.5
        wx = x0 + (x1 - x0) * u
        wy = y0 + (y1 - y0) * vv
        wz = z_base + height_fn(wx, wy)
        # Anchor outer front/back skirt deep underground so zero sky leaks!
        if vv < 0.04:
            wz = min(wz, -8.0)
        v.co = Vector((wx, wy, wz))
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_mtn)
    apply_weathering(o, strength=1.15, subdiv=1, tex_name=f"{name}_MtnDisp", ttype='VORONOI', scale=2.2)
    col.objects.link(o)

    # Populate grounded CC0 forest canopy along ridges
    tree_keys = ["pine", "tree1", "tree2"]
    for i in range(n_trees):
        tx = rng.uniform(x0 * 0.85, x1 * 0.85)
        ty = rng.uniform(y0 + 3.0, y1 - 3.0)
        tz = z_base + height_fn(tx, ty) - 0.9
        tk = rng.choice(tree_keys)
        sc = rng.uniform(0.95, 1.85)
        cc0.spawn(tk, f"{name}_Tree_{i}", (tx, ty, tz), scale=sc,
                  rot_deg=(0, 0, rng.uniform(0, 360)), col=col)

    if mist_mat is not None:
        for k in range(3):
            bm_ms = bmesh.new()
            bmesh.ops.create_icosphere(bm_ms, subdivisions=2, radius=1.0)
            bmesh.ops.scale(bm_ms, vec=(rng.uniform(10.0, 18.0), rng.uniform(4.0, 7.0), rng.uniform(2.5, 4.5)),
                            verts=bm_ms.verts)
            mms = bpy.data.meshes.new(f"{name}_Mist_{k}")
            bm_ms.to_mesh(mms)
            bm_ms.free()
            oms = bpy.data.objects.new(f"{name}_Mist_{k}", mms)
            mx = x0 + (x1 - x0) * (0.25 + 0.25 * k)
            my = y0 + (y1 - y0) * (0.25 + 0.22 * k)
            oms.location = (mx, my, z_base + height_fn(mx, my) * 0.55 + 2.5)
            oms.data.materials.append(mist_mat)
            oms.visible_shadow = False
            oms.visible_glossy = False
            col.objects.link(oms)
    return o


def build_yongzhong_bell(name, loc, scale, rot_z_deg, mat_bronze, mat_wood, col, hang_h=0.22):
    """Authentic almond-section Zhou Yongzhong bronze bell (甬钟) with shank (甬), suspension loop & 36 boss studs (枚)."""
    s = scale
    bm = bmesh.new()
    segs = 20
    # Almond-shaped cross-section (wider along X, compressed along Y) + flared mouth + concave crescent lip
    rings = []
    prof = [
        (0.0,  0.00, 0.34, 0.21),  # bottom mouth
        (0.20, 0.16, 0.31, 0.19),
        (0.45, 0.36, 0.28, 0.17),
        (0.75, 0.58, 0.25, 0.15),
        (1.00, 0.72, 0.23, 0.14),  # flat top shoulder (舞)
    ]
    for t, z, rx, ry in prof:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            # Crescent cut-up along Y edges at bottom lip (于)
            z_lip = z + (0.045 * (1.0 - t) * (math.sin(a) ** 2))
            ring.append(bm.verts.new((rx * s * math.cos(a), ry * s * math.sin(a), z_lip * s)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = (loc[0], loc[1], loc[2] - 0.74 * s - hang_h)
    o.rotation_euler = (0, 0, math.radians(rot_z_deg))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_bronze)
    col.objects.link(o)

    # Top suspension shank (甬) & hook bar up to beam
    add_cyl(f"{name}_Shank", (loc[0], loc[1], loc[2] - hang_h - 0.04 * s),
            (loc[0], loc[1], loc[2] + 0.04), 0.048 * s, 0.036 * s, mat_bronze, col, 8)
    # Prominent horizontal bronze sound bosses (枚) on front & back faces
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    for side in (-1, 1):
        for row in range(3):
            bz = loc[2] - hang_h - (0.18 + row * 0.13) * s
            for col_i in (-1, 0, 1):
                bx_l = col_i * 0.12 * s
                by_l = side * 0.175 * s
                wx = loc[0] + bx_l * ca - by_l * sa
                wy = loc[1] + bx_l * sa + by_l * ca
                add_cyl(f"{name}_Boss_{side}_{row}_{col_i}", (wx, wy, bz),
                        (wx - side * 0.03 * s * sa, wy + side * 0.03 * s * ca, bz),
                        0.020 * s, 0.012 * s, mat_bronze, col, 6)
    return o


def build_zhou_bell_rack_span(name, p_start, p_end, z_base, tiers, mat_wood, mat_bronze, mat_stone, col):
    """Monumental multi-tier Royal Zhou Bianzhong bronze bell rack span with bronze bracket sleeves & graduated bells."""
    v1, v2 = Vector((p_start[0], p_start[1], 0)), Vector((p_end[0], p_end[1], 0))
    dv = v2 - v1
    L = dv.length
    ang_deg = math.degrees(math.atan2(dv.y, dv.x))
    ux, uy = dv.x / L, dv.y / L
    top_h = tiers[-1][0] + 0.35

    # End posts with carved stone pedestals & bronze sleeves
    for idx, pt in enumerate((v1, v2)):
        add_box(f"{name}_Ped_{idx}", (pt.x, pt.y, z_base + 0.20), (0.62, 0.88, 0.40),
                (0, 0, ang_deg), mat_stone, col, bevel=0.04)
        add_box(f"{name}_Post_{idx}", (pt.x, pt.y, z_base + top_h * 0.5 + 0.15), (0.24, 0.24, top_h),
                (0, 0, ang_deg), mat_wood, col, bevel=0.02)
        add_box(f"{name}_Cap_{idx}", (pt.x, pt.y, z_base + top_h + 0.12), (0.34, 0.34, 0.24),
                (0, 0, ang_deg), mat_bronze, col, bevel=0.02)

    mid = (v1 + v2) * 0.5
    for t_idx, (tz, n_bells, b_scale_min, b_scale_max) in enumerate(tiers):
        # Heavy horizontal beam + bronze end-cap sleeves
        add_box(f"{name}_Beam_{t_idx}", (mid.x, mid.y, z_base + tz), (L + 0.85, 0.20, 0.22),
                (0, 0, ang_deg), mat_wood, col, bevel=0.02)
        for sgn in (-1, 1):
            ex = mid.x + ux * sgn * (L * 0.5 + 0.32)
            ey = mid.y + uy * sgn * (L * 0.5 + 0.32)
            add_box(f"{name}_Sleeve_{t_idx}_{sgn}", (ex, ey, z_base + tz), (0.34, 0.26, 0.28),
                    (0, 0, ang_deg), mat_bronze, col, bevel=0.02)
        # Graduated Yongzhong bells suspended along span
        for i in range(n_bells):
            frac = (i + 0.5) / n_bells
            bx = v1.x + ux * (0.45 + (L - 0.90) * frac)
            by = v1.y + uy * (0.45 + (L - 0.90) * frac)
            sc = b_scale_min + (b_scale_max - b_scale_min) * frac
            build_yongzhong_bell(f"{name}_Bell_{t_idx}_{i}", (bx, by, z_base + tz - 0.10),
                                 sc, ang_deg, mat_bronze, mat_wood, col, hang_h=0.16 * sc)


def make_hero_rammed_earth_mat(name="M02_HeroRammedEarth",
                               base_folder="mud_cracked_dry_03",
                               strata_folder="red_mud_stones",
                               scale=0.34, sat=0.72, val=0.68,
                               ground_z=0.0, disp_scale=0.05):
    """v2.0 True Photogrammetry Multi-Layer Eroded Zhou Rammed-Earth Shader:
    Blends 2 real 2K mud/loess/rock PBR packs with organic horizontal compaction strata,
    vertical rainwater runnels, ground-contact mud/moss splash, deep Cycles AO & True Displacement!
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(geo.outputs["Position"], mp1.inputs["Vector"])
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (scale * 1.45, scale * 1.45, scale * 1.45)
    nt.links.new(geo.outputs["Position"], mp2.inputs["Vector"])

    m1 = find_pbr_maps(base_folder)
    if not m1["diff"]:
        m1 = find_pbr_maps("clay_plaster")
    m2 = find_pbr_maps(strata_folder)
    if not m2["diff"]:
        m2 = find_pbr_maps("sandstone_cracks")

    t_d1 = nt.nodes.new("ShaderNodeTexImage"); t_d1.image = load_img(m1["diff"], 'sRGB'); t_d1.projection = 'BOX'; t_d1.projection_blend = 0.30
    nt.links.new(mp1.outputs["Vector"], t_d1.inputs["Vector"])
    t_d2 = nt.nodes.new("ShaderNodeTexImage"); t_d2.image = load_img(m2["diff"], 'sRGB'); t_d2.projection = 'BOX'; t_d2.projection_blend = 0.30
    nt.links.new(mp2.outputs["Vector"], t_d2.inputs["Vector"])

    # Organic mottled 3D Noise blend between the 2 real earth PBR packs (ZERO artificial hamburger stripes!)
    n_bl = nt.nodes.new("ShaderNodeTexNoise")
    n_bl.inputs["Scale"].default_value = 0.18
    n_bl.inputs["Detail"].default_value = 8.0
    n_bl.inputs["Roughness"].default_value = 0.65
    nt.links.new(geo.outputs["Position"], n_bl.inputs["Vector"])

    mx12 = nt.nodes.new("ShaderNodeMix"); mx12.data_type = 'RGBA'
    nt.links.new(n_bl.outputs["Fac"], mx12.inputs["Factor"])
    nt.links.new(t_d1.outputs["Color"], mx12.inputs[6])
    nt.links.new(t_d2.outputs["Color"], mx12.inputs[7])

    # Warm earthy ochre-loess color grading (authentic weathered Zhou ochre-umber)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(mx12.outputs[2], hsv.inputs["Color"])
    tint_e = nt.nodes.new("ShaderNodeMix"); tint_e.data_type = 'RGBA'; tint_e.blend_type = 'MULTIPLY'
    tint_e.inputs["Factor"].default_value = 0.55
    tint_e.inputs[7].default_value = (0.86, 0.72, 0.52, 1.0)
    nt.links.new(hsv.outputs["Color"], tint_e.inputs[6])
    col = tint_e.outputs[2]

    # Very subtle irregular horizontal compaction-layer micro-variation (barely-there photographic strata!)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.wave_profile = 'SIN'
    wv.inputs["Scale"].default_value = 0.28; wv.inputs["Distortion"].default_value = 3.8; wv.inputs["Detail"].default_value = 7.0
    nt.links.new(geo.outputs["Position"], wv.inputs["Vector"])
    cr_st = nt.nodes.new("ShaderNodeValToRGB")
    cr_st.color_ramp.elements[0].position = 0.0
    cr_st.color_ramp.elements[0].color = (0.84, 0.79, 0.72, 1.0)
    cr_st.color_ramp.elements[1].position = 0.35
    cr_st.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wv.outputs["Fac"], cr_st.inputs["Fac"])
    mx_st = nt.nodes.new("ShaderNodeMix"); mx_st.data_type = 'RGBA'; mx_st.blend_type = 'MULTIPLY'
    mx_st.inputs["Factor"].default_value = 0.16
    nt.links.new(col, mx_st.inputs[6]); nt.links.new(cr_st.outputs["Color"], mx_st.inputs[7])
    col = mx_st.outputs[2]

    # Vertical rainwater erosion streaks
    mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (0.65, 0.65, 0.08)
    nt.links.new(geo.outputs["Position"], mp_r.inputs["Vector"])
    n_r = nt.nodes.new("ShaderNodeTexNoise"); n_r.inputs["Scale"].default_value = 2.2; n_r.inputs["Detail"].default_value = 8.0; n_r.inputs["Roughness"].default_value = 0.72
    nt.links.new(mp_r.outputs["Vector"], n_r.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].position = 0.32; cr_r.color_ramp.elements[0].color = (0.45, 0.42, 0.36, 1.0)
    cr_r.color_ramp.elements[1].position = 0.68; cr_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(n_r.outputs["Fac"], cr_r.inputs["Fac"])
    mx_r = nt.nodes.new("ShaderNodeMix"); mx_r.data_type = 'RGBA'; mx_r.blend_type = 'MULTIPLY'
    mx_r.inputs["Factor"].default_value = 0.72
    nt.links.new(col, mx_r.inputs[6]); nt.links.new(cr_r.outputs["Color"], mx_r.inputs[7])
    col = mx_r.outputs[2]

    # Ground-contact dampness & subtle bottom moss
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep_p.inputs["Vector"])
    mr_g = nt.nodes.new("ShaderNodeMapRange")
    mr_g.inputs["From Min"].default_value = ground_z
    mr_g.inputs["From Max"].default_value = ground_z + 1.8
    mr_g.inputs["To Min"].default_value = 0.52
    mr_g.inputs["To Max"].default_value = 1.0
    mr_g.clamp = True
    nt.links.new(sep_p.outputs["Z"], mr_g.inputs["Value"])
    mx_g = nt.nodes.new("ShaderNodeMix"); mx_g.data_type = 'RGBA'; mx_g.blend_type = 'MULTIPLY'
    mx_g.inputs["Factor"].default_value = 0.78
    nt.links.new(col, mx_g.inputs[6]); nt.links.new(mr_g.outputs["Result"], mx_g.inputs[7])
    col = mx_g.outputs[2]

    # Deep Cycles Geometric Crevice AO
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 1.85
    cr_ao = nt.nodes.new("ShaderNodeValToRGB")
    cr_ao.color_ramp.elements[0].position = 0.14; cr_ao.color_ramp.elements[0].color = (0.28, 0.25, 0.21, 1.0)
    cr_ao.color_ramp.elements[1].position = 0.88; cr_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], cr_ao.inputs["Fac"])
    mx_ao = nt.nodes.new("ShaderNodeMix"); mx_ao.data_type = 'RGBA'; mx_ao.blend_type = 'MULTIPLY'
    mx_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(col, mx_ao.inputs[6]); nt.links.new(cr_ao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    # Roughness
    bsdf.inputs["Roughness"].default_value = 0.88
    if m1["rough"] or m1["arm"]:
        t_r = nt.nodes.new("ShaderNodeTexImage")
        t_r.image = load_img(m1["rough"] or m1["arm"], 'Non-Color')
        t_r.projection = 'BOX'; t_r.projection_blend = 0.30
        nt.links.new(mp1.outputs["Vector"], t_r.inputs["Vector"])
        m_add = nt.nodes.new("ShaderNodeMath"); m_add.operation = 'ADD'; m_add.use_clamp = True; m_add.inputs[1].default_value = 0.16
        if m1["rough"]:
            nt.links.new(t_r.outputs["Color"], m_add.inputs[0])
        else:
            sa = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(t_r.outputs["Color"], sa.inputs["Color"])
            nt.links.new(sa.outputs["Green"], m_add.inputs[0])
        nt.links.new(m_add.outputs["Value"], bsdf.inputs["Roughness"])

    # World-Space 2K Heightmap Bump + True Displacement (clean BOX projection without UV-tangent artifacts!)
    if m1["disp"] or m2["disp"] or m1["diff"]:
        td = nt.nodes.new("ShaderNodeTexImage"); td.image = load_img(m1["disp"] or m2["disp"] or m1["diff"], 'Non-Color'); td.projection = 'BOX'; td.projection_blend = 0.30
        nt.links.new(mp1.outputs["Vector"], td.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.85; bmp.inputs["Distance"].default_value = 0.045
        nt.links.new(td.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        if disp_scale > 0.001 and (m1["disp"] or m2["disp"]):
            dn = nt.nodes.new("ShaderNodeDisplacement"); dn.inputs["Midlevel"].default_value = 0.5; dn.inputs["Scale"].default_value = disp_scale
            nt.links.new(td.outputs["Color"], dn.inputs["Height"])
            nt.links.new(dn.outputs["Displacement"], out.inputs["Displacement"])
            m.displacement_method = 'BOTH'
    return m


def make_hero_river_mat(name="M02_HeroRiverWater", foam_box=(-9.0, 9.0, -5.5, 2.5)):
    """Photorealistic deep murky-jade Zhou river water with directional current ripples & organic frothy sluice rapids!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Specular IOR Level"].default_value = 0.85
    bsdf.inputs["Coat Weight"].default_value = 0.65
    bsdf.inputs["Coat Roughness"].default_value = 0.025
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])

    # Choppy horizontal wind-ripples & flowing current catching bright overcast sky reflections!
    mp_f = nt.nodes.new("ShaderNodeMapping"); mp_f.inputs["Scale"].default_value = (0.85, 2.25, 1.0)
    nt.links.new(geo.outputs["Position"], mp_f.inputs["Vector"])
    n_rip1 = nt.nodes.new("ShaderNodeTexNoise"); n_rip1.inputs["Scale"].default_value = 1.65; n_rip1.inputs["Detail"].default_value = 10.0; n_rip1.inputs["Roughness"].default_value = 0.62; n_rip1.inputs["Distortion"].default_value = 0.65
    nt.links.new(mp_f.outputs["Vector"], n_rip1.inputs["Vector"])
    n_rip2 = nt.nodes.new("ShaderNodeTexNoise"); n_rip2.inputs["Scale"].default_value = 5.8; n_rip2.inputs["Detail"].default_value = 7.0; n_rip2.inputs["Roughness"].default_value = 0.58
    nt.links.new(mp_f.outputs["Vector"], n_rip2.inputs["Vector"])
    m_rip = nt.nodes.new("ShaderNodeMath"); m_rip.operation = 'ADD'
    nt.links.new(n_rip1.outputs["Fac"], m_rip.inputs[0]); nt.links.new(n_rip2.outputs["Fac"], m_rip.inputs[1])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.36; bmp.inputs["Distance"].default_value = 0.045
    nt.links.new(m_rip.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # Organic churning whitewater foam mask around the sluice arches (NO flat white paper wedges!)
    x0, x1, y0, y1 = foam_box
    xc, yc = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    rx, ry = max(1.0, (x1 - x0) * 0.5), max(1.0, (y1 - y0) * 0.5)

    # Elliptical distance mask in XY centered on sluice discharge
    dx = nt.nodes.new("ShaderNodeMath"); dx.operation = 'SUBTRACT'; dx.inputs[1].default_value = xc
    nt.links.new(sep.outputs["X"], dx.inputs[0])
    dxn = nt.nodes.new("ShaderNodeMath"); dxn.operation = 'DIVIDE'; dxn.inputs[1].default_value = rx
    nt.links.new(dx.outputs["Value"], dxn.inputs[0])
    dx2 = nt.nodes.new("ShaderNodeMath"); dx2.operation = 'MULTIPLY'
    nt.links.new(dxn.outputs["Value"], dx2.inputs[0]); nt.links.new(dxn.outputs["Value"], dx2.inputs[1])

    dy = nt.nodes.new("ShaderNodeMath"); dy.operation = 'SUBTRACT'; dy.inputs[1].default_value = yc
    nt.links.new(sep.outputs["Y"], dy.inputs[0])
    dyn = nt.nodes.new("ShaderNodeMath"); dyn.operation = 'DIVIDE'; dyn.inputs[1].default_value = ry
    nt.links.new(dy.outputs["Value"], dyn.inputs[0])
    dy2 = nt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'
    nt.links.new(dyn.outputs["Value"], dy2.inputs[0]); nt.links.new(dyn.outputs["Value"], dy2.inputs[1])

    dsum = nt.nodes.new("ShaderNodeMath"); dsum.operation = 'ADD'
    nt.links.new(dx2.outputs["Value"], dsum.inputs[0]); nt.links.new(dy2.outputs["Value"], dsum.inputs[1])
    mr_f = nt.nodes.new("ShaderNodeMapRange")
    mr_f.inputs["From Min"].default_value = 0.0; mr_f.inputs["From Max"].default_value = 1.05
    mr_f.inputs["To Min"].default_value = 1.0; mr_f.inputs["To Max"].default_value = 0.0; mr_f.clamp = True
    nt.links.new(dsum.outputs["Value"], mr_f.inputs["Value"])

    # Swirling frothy noise modulating foam streaks
    n_foam = nt.nodes.new("ShaderNodeTexNoise"); n_foam.inputs["Scale"].default_value = 1.65; n_foam.inputs["Detail"].default_value = 10.0; n_foam.inputs["Roughness"].default_value = 0.68; n_foam.inputs["Distortion"].default_value = 2.6
    nt.links.new(mp_f.outputs["Vector"], n_foam.inputs["Vector"])
    mf = nt.nodes.new("ShaderNodeMath"); mf.operation = 'MULTIPLY'
    nt.links.new(mr_f.outputs["Result"], mf.inputs[0]); nt.links.new(n_foam.outputs["Fac"], mf.inputs[1])
    cr_f = nt.nodes.new("ShaderNodeValToRGB")
    cr_f.color_ramp.elements[0].position = 0.24; cr_f.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_f.color_ramp.elements[1].position = 0.58; cr_f.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)
    nt.links.new(mf.outputs["Value"], cr_f.inputs["Fac"])

    # Blend murky olive-jade river water with frothy cream-white rapids foam!
    mx_c = nt.nodes.new("ShaderNodeMix"); mx_c.data_type = 'RGBA'
    mx_c.inputs[6].default_value = (0.032, 0.056, 0.044, 1.0)  # Deep olive-jade muddy river
    mx_c.inputs[7].default_value = (0.74, 0.78, 0.76, 1.0)     # Frothy turbulent whitewater foam
    nt.links.new(cr_f.outputs["Color"], mx_c.inputs["Factor"])
    nt.links.new(mx_c.outputs[2], bsdf.inputs["Base Color"])

    mr_r = nt.nodes.new("ShaderNodeMapRange")
    mr_r.inputs["From Min"].default_value = 0.0; mr_r.inputs["From Max"].default_value = 0.85
    mr_r.inputs["To Min"].default_value = 0.045; mr_r.inputs["To Max"].default_value = 0.58; mr_r.clamp = True
    nt.links.new(cr_f.outputs["Color"], mr_r.inputs["Value"])
    nt.links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    if "Transmission Weight" in bsdf.inputs:
        mr_t = nt.nodes.new("ShaderNodeMapRange")
        mr_t.inputs["From Min"].default_value = 0.0; mr_t.inputs["From Max"].default_value = 0.5
        mr_t.inputs["To Min"].default_value = 0.28; mr_t.inputs["To Max"].default_value = 0.0; mr_t.clamp = True
        nt.links.new(cr_f.outputs["Color"], mr_t.inputs["Value"])
        nt.links.new(mr_t.outputs["Result"], bsdf.inputs["Transmission Weight"])
    return m


def build_hero_smoke_plume(name, p_start, p_end, r_start, r_end, col, dark=0.18, density=0.55):
    """Organic wind-swept curved volumetric foundry smoke plume (NO fuzzy spherical puffballs!)."""
    v1, v2 = Vector(p_start), Vector(p_end)
    dv = v2 - v1
    L = dv.length
    bm = bmesh.new()
    segs_l, segs_r = 14, 10
    rings = []
    # Build curved rising plume axis
    up_dir = dv.normalized()
    ref = Vector((1, 0, 0)) if abs(up_dir.x) < 0.8 else Vector((0, 1, 0))
    ax1 = up_dir.cross(ref).normalized()
    ax2 = up_dir.cross(ax1).normalized()
    for i in range(segs_l + 1):
        t = i / segs_l
        # Gentle organic wind curl
        center = v1.lerp(v2, t) + ax1 * (math.sin(t * 4.2) * 0.45 * t) + ax2 * (math.cos(t * 3.1) * 0.35 * t)
        rad = r_start + (r_end - r_start) * (t ** 0.78)
        ring = []
        for j in range(segs_r):
            a = 2.0 * math.pi * j / segs_r
            pt = center + (ax1 * math.cos(a) + ax2 * math.sin(a)) * rad
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for i in range(segs_l):
        for j in range(segs_r):
            nj = (j + 1) % segs_r
            bm.faces.new((rings[i][j], rings[i][nj], rings[i + 1][nj], rings[i + 1][j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)

    mat = bpy.data.materials.new(f"{name}_Mat")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vp = nt.nodes.new("ShaderNodeVolumePrincipled")
    vp.inputs["Color"].default_value = (dark, dark * 1.01, dark * 1.04, 1.0)
    vp.inputs["Anisotropy"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'QUADRATIC_SPHERE'
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.35; ns.inputs["Detail"].default_value = 8.0; ns.inputs["Distortion"].default_value = 1.45
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(gr.outputs["Fac"], m1.inputs[0]); nt.links.new(cr.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = density
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], vp.inputs["Density"])
    nt.links.new(vp.outputs["Volume"], out.inputs["Volume"])
    o.data.materials.append(mat)
    o.visible_shadow = False
    o.visible_glossy = False
    col.objects.link(o)
    return o
