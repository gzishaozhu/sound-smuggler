"""
H24_L3_八角穹顶高空环廊 — AAA 1-to-1 Production Build & Render (v47.0)
Bespoke geometry:
- Monumental octagonal/circular subterranean acoustic rotunda (R_outer=13.8m, R_void=8.9m, H=24.0m)
- Elevated stone ring gallery at Z=8.4m with carved Qin balustrade, newel posts, wet flagstones & blazing fire braziers
- Lower sanctuary floor at Z=0.0m with stepped circular dais, 3-tier antique-gold Qin Bianzhong chime altar & 4 sanctuary braziers
- 8 monumental carved dome ribs, arched upper gallery alcoves & giant circular bronze-mullioned oculus skylight (Z=23.2m)
- 4 colossal suspended riveted verdigris-copper acoustic listening horn cannons with curved vertical feeder ducts & iron chains
  (1 dramatic hero foreground-right horn + 1 mid-left horn + 2 far horns aimed radially into the glowing cyan light pillar)
- Localized cylindrical volumetric cyan god-ray pillar from oculus to lower altar
"""
import os, math, random, time
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

t0 = time.time()
BASE_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_秦代地下巨石声学地宫_v12_精雕逐厅版"
PBR_DIR  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"
TEX_DIR  = os.path.join(BASE_DIR, "textures_v23")
OUT_BLEND = os.path.join(BASE_DIR, "H24_L3_八角穹顶高空环廊_v12.blend")
OUT_IMG   = os.path.join(BASE_DIR, "H24_L3_八角穹顶高空环廊_v12.jpg")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
prefs.compute_device_type = 'OPTIX'
for d in prefs.devices:
    d.use = (d.type == 'OPTIX')
scene.cycles.device = 'GPU'
scene.cycles.samples = 96
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.015
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.volume_bounces = 2
scene.cycles.transparent_max_bounces = 12
scene.cycles.sample_clamp_direct = 10.0
scene.cycles.sample_clamp_indirect = 5.0
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 94
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = -0.15

# World (dark subtle blue-black subterranean ambient)
world = bpy.data.worlds.new("H24_World")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg  = wn.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.010, 0.020, 0.028, 1.0)
w_bg.inputs["Strength"].default_value = 0.20
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# ────────────────────────────── PBR HELPERS ──────────────────────────────
_img_cache = {}
def load_img(path, colorspace='sRGB'):
    key = (path, colorspace)
    if key in _img_cache:
        return _img_cache[key]
    if not os.path.exists(path):
        return None
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    _img_cache[key] = img
    return img

def find_pbr(pack, channel_keys):
    pdir = os.path.join(PBR_DIR, pack)
    if not os.path.isdir(pdir):
        return None
    for fn in os.listdir(pdir):
        fl = fn.lower()
        if any(k in fl for k in channel_keys) and fl.endswith(('.jpg', '.png', '.exr')):
            return os.path.join(pdir, fn)
    return None

def make_pbr_mat(name, pack, scale=(1.0,1.0,1.0), tint=(1.0,1.0,1.0), tint_fac=0.35,
                 rough_mul=1.0, rough_add=0.0, metallic=0.0, bump_str=0.45,
                 ao_str=0.35, coat=0.0, coat_rough=0.15, relief_tex=None, relief_str=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    diff_p = find_pbr(pack, ['diff', 'color', 'albedo'])
    rough_p = find_pbr(pack, ['rough'])
    norm_p = find_pbr(pack, ['nor_gl', 'nor_dx', 'normal'])
    disp_p = find_pbr(pack, ['disp', 'height', 'bump'])

    if diff_p:
        t_diff = nt.nodes.new("ShaderNodeTexImage")
        t_diff.image = load_img(diff_p, 'sRGB')
        t_diff.projection = 'BOX'
        t_diff.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], t_diff.inputs["Vector"])

        mix_t = nt.nodes.new("ShaderNodeMix")
        mix_t.data_type = 'RGBA'
        mix_t.blend_type = 'MULTIPLY'
        mix_t.inputs["Factor"].default_value = tint_fac
        mix_t.inputs[7].default_value = (tint[0], tint[1], tint[2], 1.0)
        nt.links.new(t_diff.outputs["Color"], mix_t.inputs[6])

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = 0.85
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = 'RGBA'
        mix_ao.blend_type = 'MULTIPLY'
        mix_ao.inputs["Factor"].default_value = ao_str
        nt.links.new(mix_t.outputs[2], mix_ao.inputs[6])
        nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
        nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (tint[0], tint[1], tint[2], 1.0)

    if rough_p:
        t_r = nt.nodes.new("ShaderNodeTexImage")
        t_r.image = load_img(rough_p, 'Non-Color')
        t_r.projection = 'BOX'
        t_r.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], t_r.inputs["Vector"])
        m_mul = nt.nodes.new("ShaderNodeMath")
        m_mul.operation = 'MULTIPLY'
        m_mul.inputs[1].default_value = rough_mul
        nt.links.new(t_r.outputs["Color"], m_mul.inputs[0])
        m_add = nt.nodes.new("ShaderNodeMath")
        m_add.operation = 'ADD'
        m_add.use_clamp = True
        m_add.inputs[1].default_value = rough_add
        nt.links.new(m_mul.outputs[0], m_add.inputs[0])
        nt.links.new(m_add.outputs[0], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = max(0.05, min(1.0, 0.55 * rough_mul + rough_add))

    last_norm = None
    if norm_p:
        t_n = nt.nodes.new("ShaderNodeTexImage")
        t_n.image = load_img(norm_p, 'Non-Color')
        t_n.projection = 'BOX'
        t_n.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], t_n.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = bump_str
        nt.links.new(t_n.outputs["Color"], nmap.inputs["Color"])
        last_norm = nmap.outputs["Normal"]

    if disp_p:
        t_d = nt.nodes.new("ShaderNodeTexImage")
        t_d.image = load_img(disp_p, 'Non-Color')
        t_d.projection = 'BOX'
        t_d.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], t_d.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str * 0.45
        bmp.inputs["Distance"].default_value = 0.04
        nt.links.new(t_d.outputs["Color"], bmp.inputs["Height"])
        if last_norm:
            nt.links.new(last_norm, bmp.inputs["Normal"])
        last_norm = bmp.outputs["Normal"]

    if relief_tex and os.path.exists(relief_tex):
        t_rel = nt.nodes.new("ShaderNodeTexImage")
        t_rel.image = load_img(relief_tex, 'Non-Color')
        t_rel.projection = 'BOX'
        t_rel.projection_blend = 0.15
        mp_r = nt.nodes.new("ShaderNodeMapping")
        mp_r.inputs["Scale"].default_value = (0.45, 0.45, 0.45)
        nt.links.new(tc.outputs["Object"], mp_r.inputs["Vector"])
        nt.links.new(mp_r.outputs["Vector"], t_rel.inputs["Vector"])
        bmp2 = nt.nodes.new("ShaderNodeBump")
        bmp2.inputs["Strength"].default_value = relief_str
        bmp2.inputs["Distance"].default_value = 0.03
        nt.links.new(t_rel.outputs["Color"], bmp2.inputs["Height"])
        if last_norm:
            nt.links.new(last_norm, bmp2.inputs["Normal"])
        last_norm = bmp2.outputs["Normal"]

    if last_norm:
        nt.links.new(last_norm, bsdf.inputs["Normal"])
    return mat

def make_verdigris_copper_mat(name, base_c=(0.14, 0.34, 0.28), patina_c=(0.24, 0.48, 0.42),
                              dark_c=(0.06, 0.12, 0.10), rough_base=0.40):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.72
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.6
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 9.0
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*dark_c, 1.0)
    e1 = ramp.color_ramp.elements.new(0.55)
    e1.color = (*base_c, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*patina_c, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.65
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.45
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs[6])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.2
    rmap.inputs["From Max"].default_value = 0.85
    rmap.inputs["To Min"].default_value = max(0.18, rough_base - 0.14)
    rmap.inputs["To Max"].default_value = min(0.82, rough_base + 0.26)
    nt.links.new(n1.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.26
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(n2.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_antique_gold_mat(name, relief_tex=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.88
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.5
    n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.18, 0.12, 0.04, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.68, 0.48, 0.17, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.2
    rmap.inputs["From Max"].default_value = 0.8
    rmap.inputs["To Min"].default_value = 0.22
    rmap.inputs["To Max"].default_value = 0.48
    nt.links.new(n1.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    if relief_tex and os.path.exists(relief_tex):
        t_r = nt.nodes.new("ShaderNodeTexImage")
        t_r.image = load_img(relief_tex, 'Non-Color')
        t_r.projection = 'BOX'
        nt.links.new(tc.outputs["Object"], t_r.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.45
        bmp.inputs["Distance"].default_value = 0.02
        nt.links.new(t_r.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_translucent_flame_mat(name, color_bot=(1.0, 0.48, 0.08), color_top=(1.0, 0.16, 0.02), strength=8.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])

    cr_col = nt.nodes.new("ShaderNodeValToRGB")
    cr_col.color_ramp.elements[0].position = 0.08
    cr_col.color_ramp.elements[0].color = (1.0, 0.85, 0.42, 1.0)
    e_m = cr_col.color_ramp.elements.new(0.45)
    e_m.color = (*color_bot, 1.0)
    cr_col.color_ramp.elements[1].position = 0.90
    cr_col.color_ramp.elements[1].color = (*color_top, 1.0)
    nt.links.new(sep.outputs["Z"], cr_col.inputs["Fac"])
    nt.links.new(cr_col.outputs["Color"], em.inputs["Color"])

    inv_z = nt.nodes.new("ShaderNodeMapRange")
    inv_z.inputs["From Min"].default_value = 0.0
    inv_z.inputs["From Max"].default_value = 0.95
    inv_z.inputs["To Min"].default_value = 1.0
    inv_z.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], inv_z.inputs["Value"])

    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = 'MULTIPLY'
    nt.links.new(inv_z.outputs["Result"], mul.inputs[0])
    nt.links.new(noise.outputs["Fac"], mul.inputs[1])

    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.14
    cr_a.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_a.color_ramp.elements[1].position = 0.58
    cr_a.color_ramp.elements[1].color = (0.88, 0.88, 0.88, 1.0)
    nt.links.new(mul.outputs[0], cr_a.inputs["Fac"])
    nt.links.new(cr_a.outputs["Color"], mix.inputs["Fac"])
    return mat

def make_ember_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.05, 0.03, 0.02, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.30, 0.04, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_sky_em_mat(name, color=(0.68, 0.90, 1.0), strength=14.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

def make_smoke_vol_mat(name, density=0.14, color=(0.55, 0.60, 0.65)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.45
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'QUADRATIC_SPHERE'
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    nt.links.new(grad.outputs["Fac"], m1.inputs[0])
    nt.links.new(noise.outputs["Fac"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    m2.inputs[1].default_value = density
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(m2.outputs[0], vol.inputs["Density"])
    return mat

# ────────────────────────────── MATERIALS ──────────────────────────────
m_stone_wall = make_pbr_mat("H24_StoneWall", "old_stone_wall", scale=(0.24,0.24,0.24),
                            tint=(0.14, 0.22, 0.26), tint_fac=0.76, rough_mul=0.92, bump_str=0.65)
m_stone_dome = make_pbr_mat("H24_StoneDome", "old_stone_wall", scale=(0.20,0.20,0.20),
                            tint=(0.12, 0.20, 0.26), tint_fac=0.78, rough_mul=0.90, bump_str=0.60)
m_stone_rib  = make_pbr_mat("H24_StoneRib", "old_stone_wall", scale=(0.35,0.35,0.35),
                            tint=(0.15, 0.23, 0.26), tint_fac=0.74, rough_mul=0.86, bump_str=0.60,
                            relief_tex=os.path.join(TEX_DIR, "qin_relief_height.png"), relief_str=0.45)
m_floor_wet  = make_pbr_mat("H24_WetFloor", "monastery_stone_floor", scale=(0.38,0.38,0.38),
                            tint=(0.16, 0.22, 0.24), tint_fac=0.70, rough_mul=0.44, rough_add=-0.04,
                            bump_str=0.55, coat=0.52, coat_rough=0.10)
m_balustrade = make_pbr_mat("H24_Balustrade", "old_stone_wall", scale=(0.55,0.55,0.55),
                            tint=(0.16, 0.22, 0.24), tint_fac=0.72, rough_mul=0.82, bump_str=0.58,
                            relief_tex=os.path.join(TEX_DIR, "qin_relief_height.png"), relief_str=0.48)
m_copper     = make_verdigris_copper_mat("H24_VerdigrisCopper",
                                         base_c=(0.08, 0.24, 0.20),
                                         patina_c=(0.18, 0.40, 0.34),
                                         dark_c=(0.03, 0.08, 0.07), rough_base=0.38)
m_copper_dk  = make_verdigris_copper_mat("H24_HornInterior",
                                         base_c=(0.012, 0.025, 0.022),
                                         patina_c=(0.025, 0.050, 0.045),
                                         dark_c=(0.005, 0.010, 0.009), rough_base=0.78)
m_gold_trim  = make_antique_gold_mat("H24_AntiqueGold",
                                     relief_tex=os.path.join(TEX_DIR, "qin_bell_relief_2k.png"))
m_iron       = make_pbr_mat("H24_DarkIron", "rust_coarse_01", scale=(1.2,1.2,1.2),
                            tint=(0.14, 0.13, 0.12), tint_fac=0.75, rough_mul=0.68, metallic=0.88, bump_str=0.35)
m_flame      = make_translucent_flame_mat("H24_Flame", strength=15.0)
m_ember      = make_ember_mat("H24_Ember")
m_sky_glass  = make_sky_em_mat("H24_OculusSky", color=(0.70, 0.92, 1.0), strength=15.5)
m_smoke      = make_smoke_vol_mat("H24_BrazierSmoke", density=0.14, color=(0.68, 0.62, 0.56))

# ────────────────────────────── BMESH HELPERS ──────────────────────────────
def new_mesh_obj(name, bm, mat):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj

def add_bevel_box(bm, center, size, rot_euler=(0,0,0), bevel=0.02):
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    verts = ret["verts"]
    if bevel > 0:
        edges = list({e for v in verts for e in v.link_edges})
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
        verts = ret_b["verts"]
    return verts

def add_cyl_between(bm, p0, p1, r0, r1=None, segs=16, cap=True):
    if r1 is None:
        r1 = r0
    v0 = Vector(p0)
    v1 = Vector(p1)
    dv = v1 - v0
    L = dv.length
    if L < 1e-5:
        return []
    z_axis = dv.normalized()
    up = Vector((0,0,1)) if abs(z_axis.z) < 0.95 else Vector((1,0,0))
    x_axis = up.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    ring0, ring1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        d = x_axis * ca + y_axis * sa
        ring0.append(bm.verts.new(v0 + d * r0))
        ring1.append(bm.verts.new(v1 + d * r1))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
    if cap:
        bm.faces.new(ring0[::-1])
        bm.faces.new(ring1)
    return ring0 + ring1

def add_ring_annulus(bm, z0, z1, r_in, r_out, segs=48):
    top_in, top_out, bot_in, bot_out = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        top_in.append(bm.verts.new((ca*r_in, sa*r_in, z1)))
        top_out.append(bm.verts.new((ca*r_out, sa*r_out, z1)))
        bot_in.append(bm.verts.new((ca*r_in, sa*r_in, z0)))
        bot_out.append(bm.verts.new((ca*r_out, sa*r_out, z0)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((top_in[i], top_out[i], top_out[j], top_in[j]))
        bm.faces.new((bot_out[i], bot_in[i], bot_in[j], bot_out[j]))
        bm.faces.new((bot_in[i], top_in[i], top_in[j], bot_in[j]))
        bm.faces.new((top_out[i], bot_out[i], bot_out[j], top_out[j]))

def add_chain(bm, p0, p1, link_len=0.14, link_r=0.022):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    L = dv.length
    n = max(3, int(L / (link_len * 0.72)))
    z_ax = dv.normalized()
    up = Vector((0,0,1)) if abs(z_ax.z) < 0.92 else Vector((1,0,0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    for i in range(n):
        t = (i + 0.5) / n
        c = v0.lerp(v1, t)
        side = x_ax if (i % 2 == 0) else y_ax
        hl = link_len * 0.46
        hw = link_len * 0.25
        pts = [
            c - z_ax*hl - side*hw,
            c - z_ax*hl + side*hw,
            c + z_ax*hl + side*hw,
            c + z_ax*hl - side*hw,
        ]
        for k in range(4):
            add_cyl_between(bm, pts[k], pts[(k+1)%4], link_r, link_r, segs=6, cap=False)

# ────────────────────────── 1. LOWER SANCTUARY & ELEVATED RING GALLERY ──────────────────────────
R_VOID  = 8.6
R_OUTER = 14.0
Z_GAL   = 8.4

# Lower circular floor & stepped sanctuary dais (Z=0)
bm_fl = bmesh.new()
# Main lower circular floor disc
segs = 48
c_vert = bm_fl.verts.new((0, 0, 0.0))
outer_ring = [bm_fl.verts.new((math.cos(2*math.pi*i/segs)*(R_OUTER+0.5),
                               math.sin(2*math.pi*i/segs)*(R_OUTER+0.5), 0.0)) for i in range(segs)]
for i in range(segs):
    bm_fl.faces.new((c_vert, outer_ring[i], outer_ring[(i+1)%segs]))

# Concentric lower sanctuary paving slabs & stepped dais
for r_step, z0, z1 in [(6.8, 0.0, 0.22), (5.2, 0.22, 0.48), (3.8, 0.48, 0.78)]:
    add_ring_annulus(bm_fl, z0, z1, 0.05, r_step, segs=32)

# Elevated ring gallery floor at Z=8.4m
add_ring_annulus(bm_fl, Z_GAL - 0.85, Z_GAL, R_VOID, R_OUTER + 0.4, segs=48)
# Individual raised wet flagstones on foreground ring gallery for ultra crisp specular bevels
rng = random.Random(2401)
for ring_i in range(5):
    r0 = R_VOID + 0.25 + ring_i * 0.95
    r1 = r0 + 0.90
    n_slabs = 38 + ring_i * 4
    for s_i in range(n_slabs):
        a0 = 2*math.pi * s_i / n_slabs
        a1 = 2*math.pi * (s_i + 0.94) / n_slabs
        am = 0.5 * (a0 + a1)
        rm = 0.5 * (r0 + r1)
        arc_w = rm * (a1 - a0)
        z_jit = rng.uniform(-0.015, 0.022)
        add_bevel_box(bm_fl, (math.cos(am)*rm, math.sin(am)*rm, Z_GAL + 0.02 + z_jit),
                      (r1 - r0 - 0.04, arc_w, 0.08), rot_euler=(0, 0, am), bevel=0.014)

new_mesh_obj("H24_Floors", bm_fl, m_floor_wet)

# ────────────────────────── 2. CARVED QIN BALUSTRADE ON ELEVATED RING ──────────────────────────
bm_bal = bmesh.new()
# Curb & top handrail around R_VOID + 0.22
add_ring_annulus(bm_bal, Z_GAL, Z_GAL + 0.22, R_VOID + 0.02, R_VOID + 0.48, segs=64)
add_ring_annulus(bm_bal, Z_GAL + 1.02, Z_GAL + 1.18, R_VOID + 0.04, R_VOID + 0.46, segs=64)
# Lower cornice trim under gallery lip
add_ring_annulus(bm_bal, Z_GAL - 0.95, Z_GAL - 0.55, R_VOID - 0.25, R_VOID + 0.35, segs=48)

R_BAL = R_VOID + 0.25
N_POSTS = 24
for i in range(N_POSTS):
    a = 2*math.pi * i / N_POSTS
    px, py = math.cos(a)*R_BAL, math.sin(a)*R_BAL
    # Main carved newel post + lotus cap
    add_bevel_box(bm_bal, (px, py, Z_GAL + 0.66), (0.36, 0.36, 1.18), rot_euler=(0,0,a), bevel=0.022)
    add_bevel_box(bm_bal, (px, py, Z_GAL + 1.32), (0.44, 0.44, 0.14), rot_euler=(0,0,a), bevel=0.02)
    add_bevel_box(bm_bal, (px, py, Z_GAL + 1.44), (0.28, 0.28, 0.12), rot_euler=(0,0,a), bevel=0.02)
    # 3 balusters between posts
    for b in range(1, 4):
        ab = a + (2*math.pi / N_POSTS) * (b / 4.0)
        bx, by = math.cos(ab)*R_BAL, math.sin(ab)*R_BAL
        add_bevel_box(bm_bal, (bx, by, Z_GAL + 0.62), (0.16, 0.16, 0.82), rot_euler=(0,0,ab), bevel=0.015)

new_mesh_obj("H24_Balustrade", bm_bal, m_balustrade)

# ────────────────────────── 3. ROTUNDA WALLS, LOWER ARCADES, OCTAGONAL DOME & OCULUS ──────────────────────────
bm_wall = bmesh.new()
# Lower drum wall (Z=0 to Z=8.4) and upper drum wall (Z=8.4 to Z=16.5)
N_SIDES = 16
for z_bot, z_top, r_w in [(0.0, Z_GAL, R_OUTER), (Z_GAL, 16.8, R_OUTER)]:
    for i in range(N_SIDES):
        a0 = 2*math.pi * i / N_SIDES
        a1 = 2*math.pi * (i + 1) / N_SIDES
        p0 = bm_wall.verts.new((math.cos(a0)*r_w, math.sin(a0)*r_w, z_bot))
        p1 = bm_wall.verts.new((math.cos(a1)*r_w, math.sin(a1)*r_w, z_bot))
        p2 = bm_wall.verts.new((math.cos(a1)*r_w, math.sin(a1)*r_w, z_top))
        p3 = bm_wall.verts.new((math.cos(a0)*r_w, math.sin(a0)*r_w, z_top))
        bm_wall.faces.new((p1, p0, p3, p2))

# Lower drum inner support wall & 8 grand arched openings under gallery
for i in range(8):
    a = 2*math.pi * i / 8.0 + math.pi/8.0
    px, py = math.cos(a)*(R_VOID + 0.65), math.sin(a)*(R_VOID + 0.65)
    # Massive lower sanctuary pier supporting gallery
    add_bevel_box(bm_wall, (px, py, Z_GAL * 0.48), (1.35, 1.55, Z_GAL * 0.96), rot_euler=(0,0,a), bevel=0.04)
    # Pier capital & plinth
    add_bevel_box(bm_wall, (px, py, 0.45), (1.65, 1.85, 0.90), rot_euler=(0,0,a), bevel=0.04)
    add_bevel_box(bm_wall, (px, py, Z_GAL - 0.95), (1.65, 1.95, 0.65), rot_euler=(0,0,a), bevel=0.04)

# Upper arched recessed bays along outer wall (Z=8.4 -> 16.5)
for i in range(8):
    a = 2*math.pi * i / 8.0
    # Pilaster separating bays
    px, py = math.cos(a)*(R_OUTER - 0.55), math.sin(a)*(R_OUTER - 0.55)
    add_bevel_box(bm_wall, (px, py, 12.6), (1.15, 1.35, 8.4), rot_euler=(0,0,a), bevel=0.04)
    add_bevel_box(bm_wall, (px, py, 16.6), (1.45, 1.65, 0.65), rot_euler=(0,0,a), bevel=0.03)
    # Arch lintel & stone tympanum between pilasters
    am = a + math.pi/8.0
    mx, my = math.cos(am)*(R_OUTER - 0.42), math.sin(am)*(R_OUTER - 0.42)
    add_bevel_box(bm_wall, (mx, my, 15.65), (0.85, 4.8, 1.6), rot_euler=(0,0,am), bevel=0.03)

new_mesh_obj("H24_RotundaWalls", bm_wall, m_stone_wall)

# Dome Shell (Z=16.5 to Z=23.2, curving inward from R=14.0 to Oculus R=5.3)
bm_dome = bmesh.new()
DOME_RINGS = 10
DOME_SEGS = 32
R_OCULUS = 5.3
Z_DOME_BOT = 16.5
Z_DOME_TOP = 23.2
rings = []
for ri in range(DOME_RINGS + 1):
    t = ri / DOME_RINGS
    ang = t * (math.pi * 0.48)
    # Smooth elliptical dome profile
    r = R_OCULUS + (R_OUTER - R_OCULUS) * math.cos(ang)
    z = Z_DOME_BOT + (Z_DOME_TOP - Z_DOME_BOT) * math.sin(ang)
    ring = [bm_dome.verts.new((math.cos(2*math.pi*si/DOME_SEGS)*r,
                               math.sin(2*math.pi*si/DOME_SEGS)*r, z)) for si in range(DOME_SEGS)]
    rings.append(ring)
for ri in range(DOME_RINGS):
    for si in range(DOME_SEGS):
        sj = (si + 1) % DOME_SEGS
        bm_dome.faces.new((rings[ri][sj], rings[ri][si], rings[ri+1][si], rings[ri+1][sj]))
# Horizontal coffer ledges inside dome
for t_ledge in [0.22, 0.50, 0.78]:
    ang = t_ledge * (math.pi * 0.48)
    r = R_OCULUS + (R_OUTER - R_OCULUS) * math.cos(ang)
    z = Z_DOME_BOT + (Z_DOME_TOP - Z_DOME_BOT) * math.sin(ang)
    add_ring_annulus(bm_dome, z - 0.25, z + 0.25, r - 0.45, r + 0.15, segs=32)

new_mesh_obj("H24_DomeShell", bm_dome, m_stone_dome)

# 8 Monumental Curved Stone Dome Ribs + Oculus Stone Ring
bm_ribs = bmesh.new()
for i in range(8):
    a = 2*math.pi * i / 8.0
    pts = []
    for ri in range(12):
        t = ri / 11.0
        ang = t * (math.pi * 0.48)
        r = R_OCULUS + (R_OUTER - 0.55 - R_OCULUS) * math.cos(ang)
        z = Z_DOME_BOT + (Z_DOME_TOP - Z_DOME_BOT) * math.sin(ang)
        pts.append(Vector((math.cos(a)*r, math.sin(a)*r, z)))
    for k in range(len(pts)-1):
        mid = 0.5*(pts[k] + pts[k+1])
        dv = pts[k+1] - pts[k]
        pitch = math.atan2(math.hypot(dv.x, dv.y), dv.z)
        add_bevel_box(bm_ribs, mid, (0.95, 0.92, dv.length + 0.18),
                      rot_euler=(0, -pitch, a), bevel=0.04)

# Heavy carved oculus stone ring & skylight drum shaft
add_ring_annulus(bm_ribs, Z_DOME_TOP - 0.45, Z_DOME_TOP + 0.95, R_OCULUS - 0.35, R_OCULUS + 0.85, segs=32)
new_mesh_obj("H24_DomeRibs", bm_ribs, m_stone_rib)

# Giant Oculus Bronze Mullion Grille & Bright Sky Emitter
bm_mull = bmesh.new()
# Concentric bronze rings inside oculus
for r_m in [R_OCULUS - 0.25, R_OCULUS * 0.66, R_OCULUS * 0.34]:
    add_ring_annulus(bm_mull, Z_DOME_TOP + 0.12, Z_DOME_TOP + 0.42, r_m - 0.10, r_m + 0.10, segs=32)
# 16 radial bronze spokes
for i in range(16):
    a = 2*math.pi * i / 16.0
    p0 = (math.cos(a)*0.3, math.sin(a)*0.3, Z_DOME_TOP + 0.26)
    p1 = (math.cos(a)*(R_OCULUS - 0.15), math.sin(a)*(R_OCULUS - 0.15), Z_DOME_TOP + 0.26)
    add_cyl_between(bm_mull, p0, p1, 0.08, 0.08, segs=8, cap=True)
new_mesh_obj("H24_OculusMullions", bm_mull, m_iron)

bm_sky = bmesh.new()
add_ring_annulus(bm_sky, Z_DOME_TOP + 0.55, Z_DOME_TOP + 0.70, 0.01, R_OCULUS + 0.15, segs=32)
new_mesh_obj("H24_OculusSkyDisc", bm_sky, m_sky_glass)

# ────────────────────────── 4. HERO: 4 COLOSSAL SUSPENDED ACOUSTIC HORN CANNONS ──────────────────────────
bm_horns_ext = bmesh.new()
bm_horns_int = bmesh.new()
bm_horns_gold = bmesh.new()
bm_chains = bmesh.new()

def build_acoustic_horn_cannon(angle_deg, r_mouth, z_mouth, scale_h=1.0):
    """
    Build a colossal riveted verdigris-copper acoustic listening horn cannon:
    - Aimed radially inward toward the central oculus light shaft
    - Flared open trumpet mouth with antique-gold rim & dark hollow interior cavity
    - Riveted stepped barrel tapering backward to a curved flanged vertical copper feeder duct rising to the dome
    - Heavy iron suspension chains anchoring the barrel to ceiling ribs
    """
    a = math.radians(angle_deg)
    rad_out = Vector((math.cos(a), math.sin(a), 0.0))
    rad_in  = -rad_out
    tan_v   = Vector((-math.sin(a), math.cos(a), 0.0))
    up_v    = Vector((0.0, 0.0, 1.0))

    # Horn axis tilts slightly downward-inward toward center light pillar
    axis_dir = (rad_in * 0.96 + Vector((0, 0, -0.28))).normalized()
    back_dir = -axis_dir

    mouth_c = rad_out * r_mouth + Vector((0, 0, z_mouth))

    # Profile stations along back_dir (dist from mouth, outer radius, inner radius)
    stations = [
        (0.00 * scale_h, 1.48 * scale_h, 1.32 * scale_h),
        (0.28 * scale_h, 1.24 * scale_h, 1.12 * scale_h),
        (0.75 * scale_h, 0.96 * scale_h, 0.85 * scale_h),
        (1.45 * scale_h, 0.78 * scale_h, 0.68 * scale_h),
        (2.30 * scale_h, 0.68 * scale_h, 0.58 * scale_h),
        (3.25 * scale_h, 0.60 * scale_h, 0.50 * scale_h),
    ]
    SEGS = 28

    # Construct orthogonal frame for horn cross-sections
    h_x = tan_v
    h_y = back_dir.cross(h_x).normalized()

    ext_rings, int_rings = [], []
    for dist, r_o, r_i in stations:
        c = mouth_c + back_dir * dist
        ro_ring, ri_ring = [], []
        for s in range(SEGS):
            th = 2*math.pi * s / SEGS
            d = h_x * math.cos(th) + h_y * math.sin(th)
            ro_ring.append(bm_horns_ext.verts.new(c + d * r_o))
            ri_ring.append(bm_horns_int.verts.new(c + d * r_i))
        ext_rings.append(ro_ring)
        int_rings.append(ri_ring)

    # Outer barrel faces
    for k in range(len(ext_rings) - 1):
        for s in range(SEGS):
            sn = (s + 1) % SEGS
            bm_horns_ext.faces.new((ext_rings[k][s], ext_rings[k][sn], ext_rings[k+1][sn], ext_rings[k+1][s]))
    # Inner dark hollow throat faces
    for k in range(len(int_rings) - 1):
        for s in range(SEGS):
            sn = (s + 1) % SEGS
            bm_horns_int.faces.new((int_rings[k][sn], int_rings[k][s], int_rings[k+1][s], int_rings[k+1][sn]))
    # Back cap inside throat
    bm_horns_int.faces.new(int_rings[-1])

    # Thick antique-gold decorative mouth lip ring (torus-like segmented bevel rim)
    lip_c = mouth_c
    r_lip_o = stations[0][1] + 0.08 * scale_h
    r_lip_i = stations[0][2] - 0.02 * scale_h
    for s in range(SEGS):
        th0 = 2*math.pi * s / SEGS
        th1 = 2*math.pi * (s + 1) / SEGS
        d0 = h_x * math.cos(th0) + h_y * math.sin(th0)
        d1 = h_x * math.cos(th1) + h_y * math.sin(th1)
        p0 = lip_c + d0 * ((r_lip_o + r_lip_i) * 0.5)
        p1 = lip_c + d1 * ((r_lip_o + r_lip_i) * 0.5)
        add_cyl_between(bm_horns_gold, p0, p1, 0.11 * scale_h, 0.11 * scale_h, segs=10, cap=False)

    # Riveted bronze flange collar bands along horn body + 3D bolt rivets!
    for dist_f, r_f in [(0.75 * scale_h, 1.03 * scale_h), (1.85 * scale_h, 0.80 * scale_h), (3.00 * scale_h, 0.68 * scale_h)]:
        cf = mouth_c + back_dir * dist_f
        add_cyl_between(bm_horns_ext, cf - back_dir*(0.08*scale_h), cf + back_dir*(0.08*scale_h), r_f, r_f, segs=SEGS, cap=True)
        # 14 3D rivet studs around each flange
        for rv in range(14):
            th = 2*math.pi * rv / 14.0
            d = h_x * math.cos(th) + h_y * math.sin(th)
            rc = cf + d * (r_f + 0.025*scale_h)
            add_cyl_between(bm_horns_gold, rc - d*0.03, rc + d*0.04, 0.038*scale_h, 0.032*scale_h, segs=6, cap=True)

    # Curved flanged vertical copper feeder duct rising from horn back up into dome ceiling
    p_back = mouth_c + back_dir * (3.15 * scale_h)
    duct_pts = [
        p_back,
        p_back + back_dir * (0.95*scale_h) + Vector((0, 0, 0.45*scale_h)),
        p_back + back_dir * (1.45*scale_h) + Vector((0, 0, 1.55*scale_h)),
        Vector((p_back.x * 1.12, p_back.y * 1.12, 16.5)),
        Vector((p_back.x * 1.06, p_back.y * 1.06, 19.6)),
    ]
    for k in range(len(duct_pts) - 1):
        add_cyl_between(bm_horns_ext, duct_pts[k], duct_pts[k+1], 0.56*scale_h, 0.56*scale_h, segs=18, cap=False)
        # Flange ring at each elbow joint
        dv = (duct_pts[k+1] - duct_pts[k]).normalized()
        add_cyl_between(bm_horns_ext, duct_pts[k] - dv*0.07, duct_pts[k] + dv*0.07, 0.66*scale_h, 0.66*scale_h, segs=18, cap=True)

    # 2 Heavy iron suspension chains from horn collar up to dome ribs
    for side_s in [-1.0, 1.0]:
        p_attach = mouth_c + back_dir * (0.95*scale_h) + h_x * (side_s * 0.92 * scale_h) + up_v * (0.35*scale_h)
        p_ceil   = Vector((p_attach.x * 1.04, p_attach.y * 1.04, 18.8))
        add_chain(bm_chains, p_attach, p_ceil, link_len=0.22, link_r=0.032)

# Position the 4 colossal listening horns to match H24_L3 concept art framing!
# Camera is near angle ~ -104 deg looking toward ~ +76 deg (center-right)
# 1) HERO FOREGROUND-RIGHT HORN (massive dramatic close-up filling right 55%-98% of frame!)
build_acoustic_horn_cannon(angle_deg=-38, r_mouth=6.35, z_mouth=11.4, scale_h=1.28)
# 2) MIDGROUND-LEFT HORN (clearly silhouetted on left-mid arc)
build_acoustic_horn_cannon(angle_deg=142, r_mouth=6.85, z_mouth=12.4, scale_h=1.08)
# 3) FAR-LEFT-CENTER HORN
build_acoustic_horn_cannon(angle_deg=92,  r_mouth=7.05, z_mouth=12.6, scale_h=1.05)
# 4) FAR-RIGHT HORN
build_acoustic_horn_cannon(angle_deg=30,  r_mouth=6.95, z_mouth=12.5, scale_h=1.08)

o_he = new_mesh_obj("H24_HornsExt", bm_horns_ext, m_copper)
o_hi = new_mesh_obj("H24_HornsInt", bm_horns_int, m_copper_dk)
o_hg = new_mesh_obj("H24_HornsGold", bm_horns_gold, m_gold_trim)
o_hc = new_mesh_obj("H24_SuspensionChains", bm_chains, m_iron)
for _o in (o_he, o_hi, o_hg, o_hc):
    for _p in _o.data.polygons:
        _p.use_smooth = True

# ────────────────────────── 5. LOWER SANCTUARY 3-TIER GOLD QIN BIANZHONG ALTAR ──────────────────────────
bm_altar_g = bmesh.new()
bm_altar_i = bmesh.new()
Z_DAIS = 0.78

# 3-Tier Imperial Gold Bell Chime Rack (Bianzhong) centered at (0, 0, Z_DAIS)
# Oriented perpendicular to camera gaze (angled slightly so full majestic width reads cleanly!)
altar_rot = math.radians(-16)
ca_r, sa_r = math.cos(altar_rot), math.sin(altar_rot)
def a_pt(x, y, z):
    return (x*ca_r - y*sa_r, x*sa_r + y*ca_r, Z_DAIS + z)

# Heavy carved dark bronze base pedestals & 4 ornate upright columns
for sx in [-2.6, 2.6]:
    add_bevel_box(bm_altar_i, a_pt(sx, 0.0, 0.45), (0.85, 1.35, 0.90), rot_euler=(0,0,altar_rot), bevel=0.04)
    add_cyl_between(bm_altar_g, a_pt(sx, 0.0, 0.85), a_pt(sx, 0.0, 5.15), 0.16, 0.13, segs=12, cap=True)
    # Dragon-scroll top finial
    add_bevel_box(bm_altar_g, a_pt(sx, 0.0, 5.35), (0.55, 0.55, 0.42), rot_euler=(0,0,altar_rot), bevel=0.04)

# 3 Horizontal carved gold chime beams + suspended embossed Qin Bianzhong bells!
tiers = [
    (4.65, 11, 0.18, 0.52),  # Top tier: 11 smaller bells
    (3.35, 9,  0.24, 0.72),  # Mid tier: 9 medium bells
    (1.95, 7,  0.30, 0.96),  # Bottom tier: 7 grand heavy bells
]
for z_beam, n_bells, r_bell, h_bell in tiers:
    # Horizontal gilded beam with upturned ends
    add_bevel_box(bm_altar_g, a_pt(0.0, 0.0, z_beam), (6.0, 0.24, 0.24), rot_euler=(0,0,altar_rot), bevel=0.025)
    for bi in range(n_bells):
        bx = -2.15 + 4.30 * (bi / max(1, n_bells - 1))
        # Hanging hook
        add_cyl_between(bm_altar_g, a_pt(bx, 0, z_beam - 0.08), a_pt(bx, 0, z_beam - 0.30), 0.028, 0.028, segs=6, cap=True)
        # Flared almond-profile Qin bronze bell
        add_cyl_between(bm_altar_g, a_pt(bx, 0, z_beam - 0.28), a_pt(bx, 0, z_beam - 0.28 - h_bell),
                        r_bell * 0.65, r_bell, segs=12, cap=True)

# Central sanctuary bronze incense tripod cauldron in front of altar
add_cyl_between(bm_altar_g, a_pt(0, -1.85, 0.0), a_pt(0, -1.85, 0.85), 0.42, 0.58, segs=16, cap=True)
add_cyl_between(bm_altar_i, a_pt(0, -1.85, 0.82), a_pt(0, -1.85, 1.05), 0.64, 0.68, segs=16, cap=True)

new_mesh_obj("H24_AltarGold", bm_altar_g, m_gold_trim)
new_mesh_obj("H24_AltarBronze", bm_altar_i, m_iron)

# ────────────────────────── 6. BLAZING IRON TRIPOD BRAZIERS (GALLERY + LOWER SANCTUARY) ──────────────────────────
bm_braz_m = bmesh.new()
bm_braz_e = bmesh.new()
bm_braz_f = bmesh.new()

def add_brazier(loc, scale=1.0, light_power=380.0, add_smoke=True, idx=0):
    x, y, z = loc
    # 3 curved tripod legs
    for li in range(3):
        a = 2*math.pi * li / 3.0 + idx * 0.5
        p_foot = (x + math.cos(a)*0.36*scale, y + math.sin(a)*0.36*scale, z)
        p_top  = (x + math.cos(a)*0.24*scale, y + math.sin(a)*0.24*scale, z + 0.72*scale)
        add_cyl_between(bm_braz_m, p_foot, p_top, 0.032*scale, 0.028*scale, segs=8, cap=True)
    # Cross ring + ornate bowl
    add_cyl_between(bm_braz_m, (x, y, z + 0.64*scale), (x, y, z + 0.88*scale), 0.26*scale, 0.48*scale, segs=16, cap=True)
    add_cyl_between(bm_braz_m, (x, y, z + 0.86*scale), (x, y, z + 0.94*scale), 0.52*scale, 0.50*scale, segs=16, cap=True)
    # Glowing ember mound
    add_cyl_between(bm_braz_e, (x, y, z + 0.86*scale), (x, y, z + 0.99*scale), 0.40*scale, 0.22*scale, segs=12, cap=True)
    # Multi-tongue translucent jagged flames (never solid white cones!)
    rr = random.Random(900 + idx)
    for fi in range(7):
        ang = 2*math.pi * fi / 7.0 + rr.uniform(-0.3, 0.3)
        rad = rr.uniform(0.02, 0.20) * scale
        fh  = rr.uniform(0.45, 0.88) * scale
        fw  = rr.uniform(0.08, 0.16) * scale
        fx, fy = x + math.cos(ang)*rad, y + math.sin(ang)*rad
        lean_x = rr.uniform(-0.08, 0.08) * scale
        lean_y = rr.uniform(-0.08, 0.08) * scale
        add_cyl_between(bm_braz_f, (fx, fy, z + 0.93*scale),
                        (fx + lean_x, fy + lean_y, z + 0.93*scale + fh),
                        fw, 0.012*scale, segs=7, cap=False)
    # Warm flickering fire light
    lt = bpy.data.lights.new(f"FireLt_{idx}", 'POINT')
    lt.energy = light_power
    lt.color = (1.0, 0.48, 0.14)
    lt.shadow_soft_size = 0.32 * scale
    lo = bpy.data.objects.new(f"FireLt_{idx}", lt)
    lo.location = (x, y, z + 1.25*scale)
    bpy.context.collection.objects.link(lo)

    if add_smoke:
        bm_s = bmesh.new()
        bmesh.ops.create_cube(bm_s, size=1.0,
                              matrix=Matrix.Translation((x, y, z + 2.3*scale)) @ Matrix.Diagonal((1.4*scale, 1.4*scale, 2.5*scale, 1.0)))
        new_mesh_obj(f"H24_Smoke_{idx}", bm_s, m_smoke)

# 2 Hero foreground-left elevated gallery braziers + 2 far gallery braziers
gallery_braziers = [
    (-5.1, -8.4, Z_GAL, 1.08, 1200.0, True),   # Foreground-left hero brazier clearly inside frame!
    (-8.8, -5.2, Z_GAL, 0.98,  820.0, True),   # Mid-left gallery brazier
    (-8.2,  6.2, Z_GAL, 0.95,  540.0, False),  # Far-left gallery brazier
    ( 7.6,  6.8, Z_GAL, 0.95,  540.0, False),  # Far-right gallery brazier
]
for bi, (bx, by, bz, bs, bp, sm) in enumerate(gallery_braziers):
    add_brazier((bx, by, bz), scale=bs, light_power=bp, add_smoke=sm, idx=bi)

# 4 Lower sanctuary braziers ringing the gold Bianzhong altar
for si, ang_deg in enumerate([-135, -45, 45, 135]):
    a = math.radians(ang_deg)
    add_brazier((math.cos(a)*5.8, math.sin(a)*5.8, 0.22), scale=1.12, light_power=580.0, add_smoke=False, idx=10+si)

new_mesh_obj("H24_BrazierIron", bm_braz_m, m_iron)
new_mesh_obj("H24_BrazierEmber", bm_braz_e, m_ember)
new_mesh_obj("H24_BrazierFlames", bm_braz_f, m_flame)

# ────────────────────────── 7. LIGHTING & CENTRAL OCULUS GOD-RAY PILLAR ──────────────────────────
# 1) Colossal downward icy-cyan daylight sun/spot pouring straight through oculus onto Bianzhong altar!
spot_d = bpy.data.lights.new("Oculus_MainSpot", 'SPOT')
spot_d.energy = 115000.0
spot_d.color = (0.58, 0.88, 1.0)
spot_d.spot_size = math.radians(46)
spot_d.spot_blend = 0.52
spot_d.shadow_soft_size = 1.6
spot_o = bpy.data.objects.new("Oculus_MainSpot", spot_d)
spot_o.location = (0.0, 0.0, 23.0)
spot_o.rotation_euler = (0.0, 0.0, 0.0)
bpy.context.collection.objects.link(spot_o)

# 2) Subtle icy-cyan oculus sky fill (kept moody so dark subterranean stone contrasts dramatically with cyan light shaft!)
area_d = bpy.data.lights.new("Oculus_AreaSky", 'AREA')
area_d.shape = 'DISK'
area_d.size = 8.0
area_d.energy = 4200.0
area_d.color = (0.42, 0.84, 1.0)
area_o = bpy.data.objects.new("Oculus_AreaSky", area_d)
area_o.location = (0.0, 0.0, 22.4)
area_o.visible_camera = False
area_o.visible_volume_scatter = False
bpy.context.collection.objects.link(area_o)

# 3) Dedicated grazing key light highlighting the Hero Foreground-Right Horn & Mid Horns metallic patina!
horn_k = bpy.data.lights.new("HeroHorn_RimKey", 'AREA')
horn_k.shape = 'RECTANGLE'
horn_k.size = 4.5
horn_k.size_y = 3.5
horn_k.energy = 3200.0
horn_k.color = (0.58, 0.90, 1.0)
horn_ko = bpy.data.objects.new("HeroHorn_RimKey", horn_k)
horn_ko.location = (-1.5, -4.2, 16.2)
direction = Vector((5.2, -4.0, 11.4)) - horn_ko.location
horn_ko.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
horn_ko.visible_camera = False
horn_ko.visible_volume_scatter = False
bpy.context.collection.objects.link(horn_ko)

# 4) Warm golden accent highlighting the 3-tier Bianzhong altar at bottom of shaft
alt_d = bpy.data.lights.new("Altar_GoldWash", 'POINT')
alt_d.energy = 3600.0
alt_d.color = (1.0, 0.78, 0.42)
alt_d.shadow_soft_size = 1.4
alt_o = bpy.data.objects.new("Altar_GoldWash", alt_d)
alt_o.location = (0.0, -2.5, 4.5)
alt_o.visible_volume_scatter = False
bpy.context.collection.objects.link(alt_o)

# 5) Localized Volumetric Cyan God-Ray Pillar (cylinder from oculus down to altar — keeps foreground & far walls razor crisp!)
m_godray = bpy.data.materials.new("H24_OculusGodRayVol")
m_godray.use_nodes = True
nt = m_godray.node_tree
nt.nodes.clear()
v_out = nt.nodes.new("ShaderNodeOutputMaterial")
v_pr  = nt.nodes.new("ShaderNodeVolumePrincipled")
v_pr.inputs["Color"].default_value = (0.64, 0.90, 1.0, 1.0)
v_pr.inputs["Anisotropy"].default_value = 0.62
v_pr.inputs["Emission Color"].default_value = (0.48, 0.82, 0.98, 1.0)
v_pr.inputs["Emission Strength"].default_value = 0.008
nt.links.new(v_pr.outputs["Volume"], v_out.inputs["Volume"])

tc = nt.nodes.new("ShaderNodeTexCoord")
# Radial distance from central shaft axis (Generated 0..1 -> centered -1..1)
mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
mp.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])

# r^2 = x^2 + y^2
mx2 = nt.nodes.new("ShaderNodeMath"); mx2.operation = 'MULTIPLY'
nt.links.new(sep.outputs["X"], mx2.inputs[0]); nt.links.new(sep.outputs["X"], mx2.inputs[1])
my2 = nt.nodes.new("ShaderNodeMath"); my2.operation = 'MULTIPLY'
nt.links.new(sep.outputs["Y"], my2.inputs[0]); nt.links.new(sep.outputs["Y"], my2.inputs[1])
r2  = nt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'
nt.links.new(mx2.outputs[0], r2.inputs[0]); nt.links.new(my2.outputs[0], r2.inputs[1])

rad_fall = nt.nodes.new("ShaderNodeMapRange")
rad_fall.inputs["From Min"].default_value = 0.0
rad_fall.inputs["From Max"].default_value = 0.95
rad_fall.inputs["To Min"].default_value = 1.0
rad_fall.inputs["To Max"].default_value = 0.0
nt.links.new(r2.outputs[0], rad_fall.inputs["Value"])

# Wispy vertical mist streaks
ns = nt.nodes.new("ShaderNodeTexNoise")
ns.inputs["Scale"].default_value = 1.8
ns.inputs["Detail"].default_value = 5.0
mp_n = nt.nodes.new("ShaderNodeMapping")
mp_n.inputs["Scale"].default_value = (1.6, 1.6, 0.35)
nt.links.new(tc.outputs["Object"], mp_n.inputs["Vector"])
nt.links.new(mp_n.outputs["Vector"], ns.inputs["Vector"])

ns_rng = nt.nodes.new("ShaderNodeMapRange")
ns_rng.inputs["From Min"].default_value = 0.30
ns_rng.inputs["From Max"].default_value = 0.78
ns_rng.inputs["To Min"].default_value = 0.45
ns_rng.inputs["To Max"].default_value = 1.0
nt.links.new(ns.outputs["Fac"], ns_rng.inputs["Value"])

d_mul = nt.nodes.new("ShaderNodeMath"); d_mul.operation = 'MULTIPLY'
nt.links.new(rad_fall.outputs["Result"], d_mul.inputs[0])
nt.links.new(ns_rng.outputs["Result"], d_mul.inputs[1])

d_sc = nt.nodes.new("ShaderNodeMath"); d_sc.operation = 'MULTIPLY'
d_sc.inputs[1].default_value = 0.036
nt.links.new(d_mul.outputs[0], d_sc.inputs[0])
nt.links.new(d_sc.outputs[0], v_pr.inputs["Density"])

bm_vol = bmesh.new()
add_cyl_between(bm_vol, (0, 0, 1.0), (0, 0, 23.0), 6.2, 5.2, segs=24, cap=True)
new_mesh_obj("H24_GodRayVolume", bm_vol, m_godray)

# ────────────────────────── 8. CAMERA ──────────────────────────
cam_d = bpy.data.cameras.new("H24_Cam")
cam_d.lens = 14.0
cam_d.sensor_width = 36.0
cam_d.clip_start = 0.1
cam_d.clip_end = 200.0
cam_o = bpy.data.objects.new("H24_Cam", cam_d)
cam_o.location = (-3.4, -11.9, Z_GAL + 2.45)
target = Vector((0.75, 2.2, 9.6))
cam_o.rotation_euler = (target - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
bpy.context.collection.objects.link(cam_o)
scene.camera = cam_o

# Pack & Save & Render
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
scene.render.filepath = OUT_IMG
bpy.ops.render.render(write_still=True)
print(f"[H24_L3] DONE in {time.time()-t0:.1f}s -> {OUT_IMG}")
