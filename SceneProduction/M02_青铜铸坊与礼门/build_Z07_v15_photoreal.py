# -*- coding: utf-8 -*-
"""
Z07 选泥淘沙与陶范制模大院 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 阴云天穹 + 26 套 CC0 实拍模型：
- 1:1 电影级复刻概念图立体三层选泥淘沙与周代陶范制模工场：
  1. 【院心三级阶梯青石淘泥澄泥池】（mossy_stone_wall 真位移厚石池壁 + 浑黄反光陶泥浆水面 +
     两道木槽跌水泄流与白色涟漪 + 池边筛泥竹筛、木搅泥铲、炭火烘干小铁盆！）；
  2. 【右前景重木陶范制模敞棚与木案】：高大粗树皮原木柱（绳扎抱柱）与厚重茅草顶，
     前景木案上密密麻麻陈设【剖开半壳雕刻云雷纹的周代青铜器陶范（外范/内芯）、陶铃范、刻刀、木凳】！
  3. 【左与后排茅草工棚与双座烘范黏土窑】：左棚多层木架摆满阴干陶范、左前红焰焙泥小炉与绿锈青铜大鼎；
     后棚双座烘范泥窑火光炽热、炭灰黑堆、劈柴与绿锈铜鼎；
  4. 【左上与正后方二层风蚀夯土崇台与两座悬山茅草望亭】：青苔登台石阶直通高台，高台夯土残壁与烟雨树冠层次分明！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


def build_split_clay_mold(name, loc, radius, height, yaw_deg, mat_mold, col, is_half=True):
    """Authentic Zhou terracotta bronze-casting piece-mold (half-shell outer mold or cylindrical bell mold core!)."""
    bm = bmesh.new()
    segs = 14 if is_half else 18
    ang_span = math.pi * 1.05 if is_half else 2.0 * math.pi
    thick = radius * 0.24
    rings_out, rings_in = [], []
    for k in range(5):
        t = k / 4.0
        r_o = radius * (0.76 + 0.28 * math.sin(t * math.pi * 0.85))
        r_i = max(0.02, r_o - thick)
        z = t * height
        ro_row, ri_row = [], []
        n_pts = segs + 1 if is_half else segs
        for i in range(n_pts):
            a = ang_span * (i / segs)
            ro_row.append(bm.verts.new((r_o * math.cos(a), r_o * math.sin(a), z)))
            ri_row.append(bm.verts.new((r_i * math.cos(a), r_i * math.sin(a), z)))
        rings_out.append(ro_row)
        rings_in.append(ri_row)
    n_quads = segs if is_half else segs
    for k in range(4):
        for i in range(n_quads):
            ni = (i + 1) % len(rings_out[k])
            bm.faces.new((rings_out[k][i], rings_out[k][ni], rings_out[k + 1][ni], rings_out[k + 1][i]))
            bm.faces.new((rings_in[k][i], rings_in[k + 1][i], rings_in[k + 1][ni], rings_in[k][ni]))
    # Top & bottom rims
    for i in range(n_quads):
        ni = (i + 1) % len(rings_out[0])
        bm.faces.new((rings_out[-1][i], rings_out[-1][ni], rings_in[-1][ni], rings_in[-1][i]))
        bm.faces.new((rings_in[0][i], rings_in[0][ni], rings_out[0][ni], rings_out[0][i]))
    if is_half:
        # Close cut cross-section walls
        for k in range(4):
            bm.faces.new((rings_in[k][0], rings_out[k][0], rings_out[k + 1][0], rings_in[k + 1][0]))
            bm.faces.new((rings_out[k][-1], rings_in[k][-1], rings_in[k + 1][-1], rings_out[k + 1][-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (math.radians(90) if is_half else 0.0, 0.0, math.radians(yaw_deg))
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat_mold)
    col.objects.link(o)
    return o


def build_z07_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10715)

    # 1. REAL 4K Moody Overcast Sky + Soft Directional Daylight
    cp.setup_overcast_hdri_world(scene, strength=1.18, rot_deg=66.0, sun_elev=38.0, sun_azim=-30.0,
                                 sun_energy=1.55, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.28,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=130.0,
                           mist_color=(0.58, 0.63, 0.62), mist_strength=0.56, exposure=0.04)

    c_ter = cp.make_col("Z07_Court_SettlingPools_Terraces")
    c_shd = cp.make_col("Z07_MoldSheds_Kilns")
    c_prp = cp.make_col("Z07_MoldTable_Sieves_Dings")
    c_nat = cp.make_col("Z07_Trees_Weeds")
    c_cam = cp.make_col("Z07_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS
    mat_mud    = cp.make_box_pbr_mat("Z07_WetClayYard",   "stony_dirt_path", scale=0.44, sat=0.66, val=0.50, rough_bias=-0.06, bump_str=0.72, wet_puddle=0.48, moss_tint=0.26, ao_strength=0.64)
    mat_stone  = cp.make_box_pbr_mat("Z07_PoolCurbStone", "mossy_stone_wall", scale=0.44, sat=0.44, val=0.68, rough_bias=0.02, bump_str=0.78, moss_tint=0.46, ao_strength=0.64, disp_scale=0.028)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z07_TerraceWall", "clay_plaster", "sandstone_cracks", scale=0.30, sat=0.74, val=0.68, ground_z=0.0, disp_scale=0.038)
    mat_kiln   = cp.make_hero_rammed_earth_mat("Z07_BakingKiln", "clay_plaster", "plastered_wall_02", scale=0.75, sat=0.76, val=0.54, ground_z=0.0, disp_scale=0.02)
    mat_bark   = cp.make_box_pbr_mat("Z07_ShedPosts",     "bark_brown_02", scale=0.58, sat=0.46, val=0.30, rough_bias=0.08, bump_str=0.74, ao_strength=0.68)
    mat_wood   = cp.make_box_pbr_mat("Z07_BenchPlanks",   "weathered_planks", scale=0.62, sat=0.46, val=0.36, rough_bias=0.06, bump_str=0.66, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z07_ShaggyThatch",  "reed_roof_04", scale=0.60, sat=0.72, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_mold   = cp.make_box_pbr_mat("Z07_CarvedClayMold","clay_plaster", scale=1.45, sat=0.74, val=0.56, rough_bias=0.10, bump_str=0.62, ao_strength=0.62)
    mat_reed   = cp.make_box_pbr_mat("Z07_SieveBasket",   "bamboo_wall", scale=1.55, sat=0.68, val=0.52, rough_bias=0.10, bump_str=0.68, ao_strength=0.58)
    mat_jar    = cp.make_box_pbr_mat("Z07_DarkPot",       "brown_mud_02", scale=1.25, sat=0.46, val=0.24, rough_bias=-0.12, bump_str=0.28, ao_strength=0.55)
    mat_bronze = cp.make_sculpted_bronze_mat("Z07_SculptedBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z07")

    # Glossy murky ochre-brown liquid clay slip water for the 3 terraced levigation pools!
    mat_slip = bpy.data.materials.new("Z07_MuddyClayWater")
    mat_slip.use_nodes = True
    nts = mat_slip.node_tree; nts.nodes.clear()
    os_ = nts.nodes.new("ShaderNodeOutputMaterial")
    bs_s = nts.nodes.new("ShaderNodeBsdfPrincipled")
    bs_s.inputs["Base Color"].default_value = (0.36, 0.27, 0.16, 1.0)
    bs_s.inputs["Roughness"].default_value = 0.045
    bs_s.inputs["IOR"].default_value = 1.333
    bs_s.inputs["Specular IOR Level"].default_value = 0.72
    bs_s.inputs["Coat Weight"].default_value = 0.65
    bs_s.inputs["Coat Roughness"].default_value = 0.025
    geo_s = nts.nodes.new("ShaderNodeNewGeometry")
    ns_s = nts.nodes.new("ShaderNodeTexNoise"); ns_s.inputs["Scale"].default_value = 3.8; ns_s.inputs["Detail"].default_value = 7.0
    nts.links.new(geo_s.outputs["Position"], ns_s.inputs["Vector"])
    bmp_s = nts.nodes.new("ShaderNodeBump"); bmp_s.inputs["Strength"].default_value = 0.16; bmp_s.inputs["Distance"].default_value = 0.02
    nts.links.new(ns_s.outputs["Fac"], bmp_s.inputs["Height"])
    nts.links.new(bmp_s.outputs["Normal"], bs_s.inputs["Normal"])
    nts.links.new(bs_s.outputs["BSDF"], os_.inputs["Surface"])

    # Natural ochre-cream flowing clay-water cascade shader (ZERO bright white bars!)
    mat_casc = bpy.data.materials.new("Z07_SlipCascade")
    mat_casc.use_nodes = True
    bs_c = mat_casc.node_tree.nodes["Principled BSDF"]
    bs_c.inputs["Base Color"].default_value = (0.48, 0.38, 0.24, 1.0)
    bs_c.inputs["Roughness"].default_value = 0.14

    cc0 = cp.CC0Library()

    # 3. WET MUDDY COURTYARD + HERO 3-TIER STEPPED STONE CLAY-LEVIGATION SETTLING POOLS!
    cp.add_box("YardFloor", (0.0, 12.0, -0.35), (42.0, 44.0, 0.70), (0, 0, 0), mat_mud, c_ter, bevel=0.0)

    # Three stepped stone settling basins descending diagonally from rear-center down to lower-left!
    pools = [
        ("Pool_Top",  ( 0.85,  9.2, 0.0), 4.6, 3.6, 0.88),
        ("Pool_Mid",  (-1.45,  4.8, 0.0), 5.6, 3.8, 0.54),
        ("Pool_Bot",  (-4.65,  0.2, 0.0), 4.2, 3.8, 0.64),
    ]
    for pn, (px, py, pz), pw, pd, ph in pools:
        # 4 rough mossy stone curb walls enclosing the liquid clay basin!
        t_w = 0.52
        for sn, loc, sz in [
            ("N", (px, py + pd * 0.5, ph * 0.5), (pw + t_w, t_w, ph)),
            ("S", (px, py - pd * 0.5, ph * 0.5), (pw + t_w, t_w, ph)),
            ("W", (px - pw * 0.5, py, ph * 0.5), (t_w, pd, ph)),
            ("E", (px + pw * 0.5, py, ph * 0.5), (t_w, pd, ph)),
        ]:
            o_cw = cp.add_box(f"{pn}_Wall_{sn}", loc, sz, (0, 0, 0), mat_stone, c_ter, bevel=0.045)
            cp.apply_weathering(o_cw, strength=0.038, subdiv=1, tex_name=f"{pn}_{sn}", scale=0.45)
        cp.add_box(f"{pn}_Slip", (px, py, ph - 0.14), (pw - 0.2, pd - 0.2, 0.12), (0, 0, 0), mat_slip, c_ter, bevel=0.0)

    # Cascading clay-water chutes & open-top wooden U-channel sluice launders!
    cp.add_box("Cascade_TopMid", ( 0.15, 7.15, 0.54), (0.68, 0.45, 0.40), (24, 0, 0), mat_casc, c_ter, bevel=0.02)
    cp.add_box("Cascade_MidBot", (-2.65, 2.55, 0.34), (0.78, 0.44, 0.30), (22, 0, 0), mat_casc, c_ter, bevel=0.02)
    for ti, (tx, ty, tz, tyaw) in enumerate([(-2.85, 3.45, 0.54, -24), (-0.15, 3.85, 0.54, 16)]):
        cp.add_box(f"SluiceBot_{ti}", (tx, ty, tz), (1.75, 0.48, 0.06), (0, 0, tyaw), mat_wood, c_ter, bevel=0.01)
        rz_s = math.radians(tyaw)
        for sy_s in (-0.21, 0.21):
            cp.add_box(f"SluiceSide_{ti}_{sy_s:+.2f}", (tx - math.sin(rz_s) * sy_s, ty + math.cos(rz_s) * sy_s, tz + 0.11), (1.75, 0.06, 0.20), (0, 0, tyaw), mat_wood, c_ter, bevel=0.01)
        cp.add_box(f"SluiceSlip_{ti}", (tx, ty, tz + 0.09), (1.68, 0.36, 0.06), (0, 0, tyaw), mat_slip, c_ter, bevel=0.0)
    # Round bamboo mud-sieving screens & long wooden clay-mixing paddle resting on foreground left pool curb!
    for si, (sx, sy) in enumerate([(-3.85, -1.55), (-2.85, -1.35)]):
        cp.add_cyl(f"MudSieve_{si}", (sx, sy, 0.64), (sx, sy, 0.78), 0.34, 0.36, mat_reed, c_prp, 16)
    cp.add_cyl("ClayPaddleHdl", (-4.85, 0.85, 0.38), (-5.85, 0.25, 1.45), 0.03, 0.028, mat_wood, c_prp, 6)
    cp.add_box("ClayPaddleBld", (-4.80, 0.88, 0.36), (0.28, 0.36, 0.04), (35, 20, -25), mat_wood, c_prp, bevel=0.01)

    # 4. ENCLOSING TWO-TIER BATTERED RAMMED-EARTH TERRACE WALLS + UPPER WATCH PAVILIONS + STONE STAIRS!
    # Left, Rear & Right enclosing monumental rammed-earth terraces (ALL upper pillars 100% grounded, ZERO sky gap on right!)
    cp.add_box("UpperTerr_L", (-11.5, 10.5, 2.5), (11.5, 24.0, 5.2), (0, 0, 0), mat_earth, c_ter, bevel=0.10)
    cp.build_rammed_earth_wall("RearTerrWall_L", (-9.5, 16.5), (-2.5, 16.5), 0.0, 5.2, 2.4, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.16)
    cp.build_rammed_earth_wall("RearTerrWall_R", ( 0.5, 18.5), (16.5, 18.5), 0.0, 5.0, 2.4, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.16)
    cp.build_rammed_earth_wall("RightEnclWall",  (11.5, -2.0), (11.5, 19.0), 0.0, 4.4, 1.8, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.12)
    # Ascending mossy stone stairs connecting courtyard up to upper terrace between the walls!
    for st in range(11):
        cp.add_box(f"TerrAscStep_{st}", (-1.0, 12.2 + st * 0.42, 0.22 + st * 0.42), (2.8, 0.48, 0.44), (0, 0, 0), mat_stone, c_ter, bevel=0.025)
    # Two upper-terrace open shaggy-thatch watch pavilions FIRMLY SEATED on terrace deck!
    cp.build_zhou_timber_shed("UpperPav_L", (-10.6, 11.8, 5.05), 7.4, 4.6, 2.95, 2.95, -10.0, mat_bark, mat_thatch, mat_stone, c_shd, n_cols_x=4, gable=True, ridge_h=1.55)
    cp.build_zhou_timber_shed("UpperPav_C", (-0.8, 19.5, 4.9), 6.2, 4.2, 2.85, 2.85,   8.0, mat_bark, mat_thatch, mat_stone, c_shd, n_cols_x=3, gable=True, ridge_h=1.45)

    # 5. LOWER COURTYARD SHEDS + 3 GLOWING CLAY-MOLD BAKING KILNS!
    # Left long open-front drying shed with pottery shelves & tables
    cp.build_zhou_timber_shed("LeftMoldShed", (-6.2, 6.2, 0.0), 9.6, 4.4, 2.55, 3.15, 76.0, mat_bark, mat_thatch, mat_stone, c_shd, n_cols_x=5)
    for ti, ty in enumerate((3.5, 6.5, 9.2)):
        cp.add_box(f"LeftBench_{ti}", (-4.8, ty, 0.72), (1.15, 2.25, 0.08), (0, 0, 12), mat_wood, c_prp, bevel=0.015)
        for pi in range(5):
            cc0.spawn("vase", f"LeftPot_{ti}_{pi}", (-4.8 + rng.uniform(-0.25, 0.25), ty - 0.8 + pi * 0.40, 0.76),
                      scale=rng.uniform(0.85, 1.25), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp, mat_override=mat_mold)

    # Rear kiln shelter covering twin blazing mold-baking clay kilns + left foreground small kiln!
    cp.build_zhou_timber_shed("RearKilnShed", (4.6, 13.8, 0.0), 9.8, 5.2, 3.05, 3.55, 0.0, mat_bark, mat_thatch, mat_stone, c_shd, n_cols_x=4)
    for ki, (kx, ky, ksc) in enumerate([(-6.4, 1.5, 0.85), (2.6, 13.8, 1.05), (6.6, 13.6, 1.05)]):
        cp.add_cyl(f"MoldKiln_{ki}", (kx, ky, 0.0), (kx, ky, 1.95 * ksc), 1.35 * ksc, 0.75 * ksc, mat_kiln, c_shd, 16)
        cp.add_box(f"MoldKilnMouth_{ki}", (kx, ky - 1.15 * ksc, 0.55 * ksc), (0.72 * ksc, 0.36 * ksc, 0.78 * ksc), (0, 0, 0), mat_char, c_shd, bevel=0.03)
        cp.add_safe_point_light(f"MoldKilnGlow_{ki}", (kx, ky - 1.65 * ksc, 0.72 * ksc), 520.0 * ksc, (1.0, 0.42, 0.06), 0.45, c_shd)

    # 6. HERO RIGHT FOREGROUND CARVING SHED & WORKBENCH COVERED IN SPLIT CARVED TERRACOTTA PIECE-MOLDS!
    cp.build_zhou_timber_shed("RightCarveShed", (5.4, 2.2, 0.0), 9.2, 5.6, 3.15, 3.65, -90.0, mat_bark, mat_thatch, mat_stone, c_shd, n_cols_x=4)
    # Heavy foreground timber carving workbench prominently positioned in lower-right foreground!
    tx_h, ty_h = 2.65, -0.55
    cp.add_box("HeroMoldTableTop", (tx_h, ty_h, 0.80), (2.45, 1.25, 0.09), (0, 0, 58), mat_wood, c_prp, bevel=0.015)
    for lx in (-0.95, 0.95):
        for ly in (-0.48, 0.48):
            rz_t = math.radians(58)
            cp.add_box(f"HeroTableLeg_{lx:+.1f}_{ly:+.1f}",
                       (tx_h + lx * math.cos(rz_t) - ly * math.sin(rz_t), ty_h + lx * math.sin(rz_t) + ly * math.cos(rz_t), 0.40),
                       (0.11, 0.11, 0.80), (0, 0, 58), mat_bark, c_prp, bevel=0.015)
    # Hero Split Half-Shell Bronze-Casting Piece-Molds & Cylindrical Bell Mold Cores arranged on the table!
    mold_specs = [
        (tx_h - 0.55, ty_h - 0.55, 0.24, 0.30,  22, True),
        (tx_h - 0.15, ty_h - 0.42, 0.22, 0.28, -35, True),
        (tx_h + 0.32, ty_h - 0.18, 0.25, 0.32,  48, True),
        (tx_h - 0.12, ty_h + 0.28, 0.18, 0.44,  10, False),  # Tall bell mold core!
        (tx_h + 0.22, ty_h + 0.48, 0.16, 0.32, -18, False),
        (tx_h + 0.55, ty_h + 0.32, 0.20, 0.22,  65, True),
        (tx_h - 0.42, ty_h + 0.05, 0.19, 0.24, -60, True),
    ]
    for mi, (mx, my, mr, mh, myaw, ih) in enumerate(mold_specs):
        build_split_clay_mold(f"HeroPieceMold_{mi}", (mx, my, 0.85), mr, mh, myaw, mat_mold, c_prp, is_half=ih)
    # Carved wooden stool beside workbench
    cc0.spawn("stool", "CarverStool", (1.25, -1.45, 0.0), scale=2.15, rot_deg=(0, 0, 32), col=c_prp)

    # Center-right charcoal drying brazier + sculpted patinated bronze Dings + baskets & jars!
    cp.build_hero_bronze_brazier("CenterDryPan",  ( 1.25,  4.45, 0.0), 0.65, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    cp.build_hero_bronze_brazier("RearKilnDing",  ( 4.65, 11.45, 0.0), 0.96, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("LeftKilnDing",  (-5.15,  2.85, 0.0), 0.85, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_woven_basket("MoldBasket_1", (-4.65, 3.85, 0.0), 0.34, 0.42, mat_reed, mat_mud, c_prp, filled=False)

    # Trees peeking above the distant terrace walls & subtle weeds along wet pool bases
    for i, (k, loc, sc) in enumerate([("tree1", (-6.5, 22.0, 5.0), 2.3), ("tree2", (4.5, 24.0, 5.0), 2.4)]):
        cc0.spawn(k, f"Z07_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(24):
        cc0.spawn(rng.choice(["grass", "fern"]), f"Z07_Weed_{i}",
                  (rng.uniform(-6.5, 4.5), rng.uniform(-1.5, 11.5), 0.02), scale=rng.uniform(0.55, 0.95), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 7. 23mm Wide Courtyard Mold-Workshop Camera (1:1 framing: left pools, rear kilns/terraces & right hero piece-mold workbench!)
    cam_d = bpy.data.cameras.new("Z07_HeroCam")
    cam_d.lens = 23.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z07_HeroCam", cam_d)
    cam_o.location = (-0.35, -4.85, 2.25)
    direction = Vector((0.05, 9.5, 1.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z07_选泥淘沙与陶范制模大院.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z07_选泥淘沙与陶范制模大院.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z07 v15 True Photogrammetry Cinema Clay Levigation & Piece-Mold Yard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z07_photoreal()
