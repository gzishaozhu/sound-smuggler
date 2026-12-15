# -*- coding: utf-8 -*-
"""
Z14 青铜导声槽总控水闸亭 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 云雾山谷 HDRI + 26 套 CC0 实拍模型：
- 彻底剔除塑料小人、平滑绿山包与塑料片水，1:1 复刻概念图气势恢宏的周代三道青铜导声水闸总控亭！
- 视觉核心焦点：
  1) 前景对称奔涌的【三条并行青苔块石泄水导声渠】（左渠、中主渠、右渠），渠内壁全线镶嵌标志性
     【竖肋精雕青铜导声衬板】（铜绿浮雕质感！），渠中白浪翻涌翡翠急流直奔镜头！
  2) 四座厚重【人字重木绞盘卷筒机】与绷紧麻索，连接后方三扇【铆钉青铜重木升降闸门】与龙门闸架；
  3) 横跨三渠的雄伟【五开间重木悬山厚茅草水闸桥亭】（粗大树皮巨柱 + 苔石柱础 + 精巧叠梁桁架 + 蓬松压杆茅草脊！）；
  4) 中闸正后方峡谷倾泻壮阔【白练跌水瀑布】；
  5) 左右对称阶梯青苔挡墙 + 风蚀夯土高台 + 双向石阶，陈设【青铜编钟讯号架】、精雕铜鼎与燃炭暖橙火盆（零噪点）；
  6) 远景连绵雾林青山（实拍森林岩苔材质 + 实拍古树，彻底告别光滑灰山丘！）与真 4K 云雾山谷天空！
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


def make_waterfall_mat(name="Z14_WhitewaterFall"):
    """Churning translucent whitewater rapids & waterfall shader with 3D turbulent noise."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.16
    bs.inputs["IOR"].default_value = 1.333
    bs.inputs["Transmission Weight"].default_value = 0.42

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 0.45, 0.85)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 9.0
    ns.inputs["Roughness"].default_value = 0.68
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.24; rmp.color_ramp.elements[0].color = (0.10, 0.18, 0.16, 1.0)
    e1 = rmp.color_ramp.elements.new(0.48); e1.color = (0.34, 0.44, 0.42, 1.0)
    rmp.color_ramp.elements[2].position = 0.68; rmp.color_ramp.elements[2].color = (0.82, 0.86, 0.85, 1.0)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bs.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.65; bump.inputs["Distance"].default_value = 0.04
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_bronze_acoustic_liner(name, x_wall, y0, y1, z_bot, z_top, inward_sgn, mat_bronze, col):
    """Iconic Zhou ribbed verdigris bronze acoustic channel liner riveted along stone sluice walls!"""
    L = y1 - y0
    ym = (y0 + y1) * 0.5
    zm = (z_bot + z_top) * 0.5
    H = z_top - z_bot
    # Backing bronze acoustic plate + top lip bar
    cp.add_box(f"{name}_Plate", (x_wall, ym, zm), (0.09, L, H), (0, 0, 0), mat_bronze, col, bevel=0.015)
    cp.add_box(f"{name}_TopLip", (x_wall + inward_sgn * 0.06, ym, z_top), (0.22, L + 0.12, 0.14), (0, 0, 0), mat_bronze, col, bevel=0.02)
    # Periodic curved vertical acoustic baffle ribs along the channel wall
    n_ribs = max(4, int(L / 0.58))
    for i in range(n_ribs + 1):
        ry = y0 + (L * i / n_ribs)
        cp.add_box(f"{name}_Rib_{i}", (x_wall + inward_sgn * 0.11, ry, zm), (0.18, 0.11, H - 0.06), (0, 0, 0), mat_bronze, col, bevel=0.02)


def build_capstan_winch(name, cx, cy, z_base, target_gate_pt, mat_bark, mat_wood, mat_rope, mat_bronze, col):
    """Heavy Zhou A-frame wooden sluice-gate windlass winch with rope-wrapped drum, cranks & taut hoist rope!"""
    # Heavy timber sleeper base
    for sx in (-0.65, 0.65):
        cp.add_box(f"{name}_Skid_{sx:+.1f}", (cx + sx, cy, z_base + 0.08), (0.18, 1.35, 0.16), (0, 0, 0), mat_bark, col, bevel=0.015)
        # A-frame side legs
        cp.add_cyl(f"{name}_LegF_{sx:+.1f}", (cx + sx, cy - 0.52, z_base + 0.12), (cx + sx, cy, z_base + 1.25), 0.09, 0.08, mat_bark, col, 7)
        cp.add_cyl(f"{name}_LegB_{sx:+.1f}", (cx + sx, cy + 0.52, z_base + 0.12), (cx + sx, cy, z_base + 1.25), 0.09, 0.08, mat_bark, col, 7)
    # Central iron/timber axle + rope-wound drum + spoked handwheel cranks on both ends
    cp.add_cyl(f"{name}_Axle", (cx - 0.88, cy, z_base + 0.92), (cx + 0.88, cy, z_base + 0.92), 0.075, 0.075, mat_bronze, col, 10)
    cp.add_cyl(f"{name}_Drum", (cx - 0.54, cy, z_base + 0.92), (cx + 0.54, cy, z_base + 0.92), 0.30, 0.30, mat_rope, col, 16)
    for sx in (-0.78, 0.78):
        for k in range(4):
            a = k * math.pi * 0.5 + 0.35
            cp.add_cyl(f"{name}_Spoke_{sx:+.1f}_{k}",
                       (cx + sx, cy, z_base + 0.92),
                       (cx + sx, cy + 0.48 * math.cos(a), z_base + 0.92 + 0.48 * math.sin(a)),
                       0.028, 0.025, mat_wood, col, 6)
    # Taut hoist cable running from drum straight up to the sluice gate roller!
    cp.add_cyl(f"{name}_Cable", (cx, cy + 0.12, z_base + 1.18), target_gate_pt, 0.032, 0.032, mat_rope, col, 6)
    # Coiled slack rope beside winch
    for ci in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.34 - ci * 0.055, minor_radius=0.026, major_segments=18, minor_segments=6,
                                         location=(cx + 0.25, cy - 0.82, z_base + 0.03 + ci * 0.022))
        o = bpy.context.active_object; o.name = f"{name}_Coil_{ci}"; o.data.materials.append(mat_rope)
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)


def build_sluice_gate(name, cx, cy, width, z_bot, z_top, mat_bark, mat_bronze, col):
    """Heavy bronze-plated riveted sluice gate sliding between timber guide posts & crosshead beam."""
    # Flanking heavy timber guide posts & bronze-bracketed crosshead beam
    for sgn in (-1, 1):
        px = cx + sgn * (width * 0.5 + 0.18)
        cp.add_box(f"{name}_Guide_{sgn:+d}", (px, cy, (z_bot + z_top) * 0.5 + 0.55), (0.30, 0.34, z_top - z_bot + 1.25), (0, 0, 0), mat_bark, col, bevel=0.02)
        cp.add_box(f"{name}_CapBrz_{sgn:+d}", (px, cy, z_top + 0.85), (0.36, 0.40, 0.28), (0, 0, 0), mat_bronze, col, bevel=0.02)
    cp.add_box(f"{name}_HeadBeam", (cx, cy, z_top + 0.85), (width + 1.05, 0.36, 0.34), (0, 0, 0), mat_bark, col, bevel=0.02)
    # Bronze-plated coffered sluice gate leaf with horizontal & vertical stiffening ribs!
    gh = z_top - z_bot - 0.45
    gz = z_bot + gh * 0.5 + 0.15
    cp.add_box(f"{name}_Leaf", (cx, cy, gz), (width - 0.08, 0.18, gh), (0, 0, 0), mat_bronze, col, bevel=0.02)
    for ri in range(3):
        rz = z_bot + 0.35 + ri * (gh * 0.35)
        cp.add_box(f"{name}_HBar_{ri}", (cx, cy - 0.08, rz), (width - 0.04, 0.12, 0.14), (0, 0, 0), mat_bronze, col, bevel=0.015)
    for ci in (-0.32, 0.0, 0.32):
        cp.add_box(f"{name}_VBar_{ci:+.2f}", (cx + ci * width, cy - 0.08, gz), (0.12, 0.12, gh), (0, 0, 0), mat_bronze, col, bevel=0.015)
    return (cx, cy, z_top + 0.88)


def build_z14_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11415)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=44.0, sun_elev=36.0, sun_azim=-30.0,
                                 sun_energy=1.35, preset="misty_valley", sky_sat=0.34, sky_contrast=0.32,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=20.0, mist_depth=115.0,
                           mist_color=(0.64, 0.69, 0.68), mist_strength=0.62, exposure=0.04)

    c_chn = cp.make_col("Z14_TripleSluiceChannels_Water")
    c_brg = cp.make_col("Z14_WatergatePavilion_Gates_Winches")
    c_ter = cp.make_col("Z14_SideTerraces_BellRacks_Braziers")
    c_env = cp.make_col("Z14_Waterfall_MistyMountains")
    c_cam = cp.make_col("Z14_Camera")

    mat_stone  = cp.make_box_pbr_mat("Z14_PierStone",      "mossy_stone_wall", scale=0.42, sat=0.42, val=0.60, rough_bias=-0.02, bump_str=0.86, moss_tint=0.44, ao_strength=0.72, disp_scale=0.036)
    mat_walk   = cp.make_box_pbr_mat("Z14_WetWalkway",     "monastery_stone_floor", scale=0.45, sat=0.40, val=0.54, rough_bias=-0.16, bump_str=0.76, wet_puddle=0.42, moss_tint=0.32, ao_strength=0.70, disp_scale=0.024)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z14_TerraceEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.60, ground_z=2.0, disp_scale=0.038)
    mat_bark   = cp.make_box_pbr_mat("Z14_BridgeTimber",   "bark_brown_02",   scale=0.50, sat=0.40, val=0.25, rough_bias=0.02, bump_str=0.80, ao_strength=0.74)
    mat_wood   = cp.make_box_pbr_mat("Z14_WinchWood",      "weathered_planks", scale=0.58, sat=0.44, val=0.34, rough_bias=0.04, bump_str=0.70, ao_strength=0.68)
    mat_rope   = cp.make_box_pbr_mat("Z14_HempRope",       "reed_roof_04",    scale=1.65, sat=0.68, val=0.46, rough_bias=0.14, bump_str=0.76, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z14_BridgeThatch",   "reed_roof_04",    scale=0.52, sat=0.66, val=0.45, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_cliff  = cp.make_box_pbr_mat("Z14_CanyonCliff",    "cliff_side",      scale=0.18, sat=0.38, val=0.58, rough_bias=0.08, bump_str=0.88, moss_tint=0.48, ao_strength=0.72, disp_scale=0.055)
    mat_mtn    = cp.make_box_pbr_mat("Z14_ForestMtn",      "mud_forest",      scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.70, ao_strength=0.48)
    mat_bronze = cp.make_sculpted_bronze_mat("Z14_AcousticBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z14")
    mat_water  = make_waterfall_mat("Z14_WhitewaterFall")

    cc0 = cp.CC0Library()

    # 1. THREE PARALLEL SURGING WHITEWATER SLUICE CHANNELS + CYCLOPEAN MOSSY STONE PIERS + RIBBED BRONZE ACOUSTIC LINERS!
    # Channels: Center x in [-2.1, 2.1], Left x in [-7.8, -4.4], Right x in [4.4, 7.8]
    # Stone Piers: Inner Left x in [-4.4, -2.1], Inner Right x in [2.1, 4.4], Outer L x < -7.8, Outer R x > 7.8
    # Channel bed & churning displaced whitewater surface from y = -12 to y = 26
    cp.add_box("RiverBed", (0.0, 6.0, -1.55), (26.0, 42.0, 0.50), (0, 0, 0), mat_stone, c_chn, bevel=0.0)
    for ch_i, (cx, cw) in enumerate([(-6.1, 3.6), (0.0, 4.4), (6.1, 3.6)]):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=18, y_subdivisions=48, size=1.0, location=(cx, 4.0, -0.35))
        wo = bpy.context.active_object; wo.name = f"SluiceWater_{ch_i}"
        wo.scale = (cw, 32.0, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        for c in list(wo.users_collection): c.objects.unlink(wo)
        c_chn.objects.link(wo)
        wo.data.materials.append(mat_water)
        cp.apply_weathering(wo, strength=0.16, subdiv=0, tex_name=f"Z14_Wat_{ch_i}", scale=0.42)

    # Inner piers (Left & Right) + Outer quays (Left & Right) built with cyclopean stone masonry & wet flagstone decks!
    for pn, px0, px1 in [("Pier_IL", -4.4, -2.1), ("Pier_IR", 2.1, 4.4), ("Quay_OL", -12.4, -7.8), ("Quay_OR", 7.8, 12.4)]:
        pw = px1 - px0
        pm = (px0 + px1) * 0.5
        cp.add_box(f"{pn}_Core", (pm, 3.5, 0.45), (pw, 24.0, 2.45), (0, 0, 0), mat_stone, c_chn, bevel=0.05)
        cp.add_box(f"{pn}_Walk", (pm, 3.5, 1.68), (pw + 0.10, 24.2, 0.16), (0, 0, 0), mat_walk, c_chn, bevel=0.03)
        # Raised heavy stone buttress pier head near the sluice gates (y = 8.0..12.8)
        cp.add_box(f"{pn}_GateHead", (pm, 10.2, 1.35), (pw + 0.18, 4.6, 3.65), (0, 0, 0), mat_stone, c_chn, bevel=0.06)

    # Iconic Ribbed Bronze Acoustic Channel Liners along ALL 6 inner channel walls!
    liner_specs = [
        ("Liner_CL", -2.12, -5.5, 8.2, -0.45, 1.32,  1.0),
        ("Liner_CR",  2.12, -5.5, 8.2, -0.45, 1.32, -1.0),
        ("Liner_LL", -7.78, -5.5, 8.2, -0.45, 1.32,  1.0),
        ("Liner_LR", -4.42, -5.5, 8.2, -0.45, 1.32, -1.0),
        ("Liner_RL",  4.42, -5.5, 8.2, -0.45, 1.32,  1.0),
        ("Liner_RR",  7.78, -5.5, 8.2, -0.45, 1.32, -1.0),
    ]
    for nm, xw, y0, y1, zb, zt, sgn in liner_specs:
        build_bronze_acoustic_liner(nm, xw, y0, y1, zb, zt, sgn, mat_bronze, c_chn)

    # 2. THREE BRONZE SLUICE GATES, FOUR A-FRAME CAPSTAN WINCHES & MONUMENTAL 5-BAY WATERGATE BRIDGE PAVILION!
    g_l = build_sluice_gate("SluiceGate_L", -6.1, 10.2, 3.3, -0.5, 2.85, mat_bark, mat_bronze, c_brg)
    g_c = build_sluice_gate("SluiceGate_C",  0.0, 10.2, 4.1, -0.5, 2.85, mat_bark, mat_bronze, c_brg)
    g_r = build_sluice_gate("SluiceGate_R",  6.1, 10.2, 3.3, -0.5, 2.85, mat_bark, mat_bronze, c_brg)

    # Four symmetrical timber capstan winches operating the 3 sluice gates!
    build_capstan_winch("Winch_OL", -9.2, 2.6, 1.74, (g_l[0] - 1.4, g_l[1], g_l[2]), mat_bark, mat_wood, mat_rope, mat_bronze, c_brg)
    build_capstan_winch("Winch_IL", -3.25, 3.6, 1.74, (g_c[0] - 1.8, g_c[1], g_c[2]), mat_bark, mat_wood, mat_rope, mat_bronze, c_brg)
    build_capstan_winch("Winch_IR",  3.25, 3.6, 1.74, (g_c[0] + 1.8, g_c[1], g_c[2]), mat_bark, mat_wood, mat_rope, mat_bronze, c_brg)
    build_capstan_winch("Winch_OR",  9.2, 2.6, 1.74, (g_r[0] + 1.4, g_r[1], g_r[2]), mat_bark, mat_wood, mat_rope, mat_bronze, c_brg)

    # Colossal 5-bay open-timber shaggy-thatch Watergate Bridge Pavilion spanning from x=-12.2 to x=+12.2 at y=13.2!
    cp.build_zhou_timber_shed("Z14_WatergateBridgePav", (0.0, 13.6, 3.15), 24.4, 6.2, 5.25, 5.25, 0.0,
                              mat_bark, mat_thatch, mat_stone, c_brg, n_cols_x=6, gable=True, ridge_h=2.55)
    # Bridge timber walkway deck spanning between piers under pavilion
    cp.add_box("BridgeWalkDeck", (0.0, 13.6, 3.05), (24.0, 5.4, 0.34), (0, 0, 0), mat_wood, c_brg, bevel=0.02)

    # 3. SYMMETRICAL TIERED SIDE TERRACES, STONE STAIRS, RAMMED-EARTH EMBANKMENTS, BRONZE BELL RACKS & BRAZIERS!
    for sgn in (-1, 1):
        # Cyclopean stone retaining wall backing outer quay
        cp.build_cyclopean_wall(f"SideRet_{sgn:+d}", (sgn * 11.4, -4.5), (sgn * 11.4, 12.2), 1.5, 2.25, 1.15, mat_stone, c_ter, rng, course_h=0.34, block_w=0.72)
        cp.add_box(f"MidTerrDeck_{sgn:+d}", (sgn * 16.5, 5.0, 2.65), (10.5, 26.0, 2.25), (0, 0, 0), mat_walk, c_ter, bevel=0.04)
        # Eroded ochre rammed-earth embankment behind mid terrace + upper guard terrace
        cp.build_rammed_earth_wall(f"SideEarth1_{sgn:+d}", (sgn * 13.5, -3.5), (sgn * 13.5, 16.5), 3.65, 2.65, 2.2, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.14)
        cp.build_rammed_earth_wall(f"SideEarth2_{sgn:+d}", (sgn * 18.0,  6.0), (sgn * 18.0, 24.0), 5.80, 2.85, 2.6, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.16)
        # Symmetrical stone stairways climbing from bridge terrace up to upper guard ramparts!
        for st in range(8):
            cp.add_box(f"TerrStair_{sgn:+d}_{st}", (sgn * (11.8 + st * 0.48), 11.8 + st * 0.32, 3.65 + st * 0.32), (1.8, 2.8, 0.34), (0, 0, 0), mat_stone, c_ter, bevel=0.025)
        # Bronze Bianzhong Signal Bell Racks on BOTH mid & upper terraces + glowing braziers + buckets!
        cp.build_zhou_bell_rack_span(f"MidBellRack_{sgn:+d}", (sgn * 12.8, 4.2), (sgn * 15.6, 4.2), 3.78, [(1.65, 4, 0.68, 0.86)], mat_bark, mat_bronze, mat_stone, c_ter)
        cp.build_zhou_bell_rack_span(f"TopBellRack_{sgn:+d}", (sgn * 16.2, 13.5), (sgn * 18.6, 13.5), 6.25, [(1.55, 4, 0.62, 0.78)], mat_bark, mat_bronze, mat_stone, c_ter)
        cp.build_hero_bronze_brazier(f"MidBraz_{sgn:+d}", (sgn * 11.8, 6.2, 3.78), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_ter, rng, lit=True, smoke=False)
        cp.build_hero_bronze_brazier(f"TopBraz_{sgn:+d}", (sgn * 15.2, 9.8, 6.25), 0.85, mat_bronze, mat_char, mat_flame, mat_smoke, c_ter, rng, lit=True, smoke=False)
        cc0.spawn("bucket", f"QuayBucket_{sgn:+d}", (sgn * 8.4, 5.2, 1.74), scale=1.45, rot_deg=(0, 0, 25), col=c_ter)

    # 4. DRAMATIC CENTRAL CANYON WATERFALL & MISTY FORESTED GORGE MOUNTAINS!
    # Natural craggy canyon cliff slopes flanking central waterfall behind the bridge (y = 24..38)
    for sgn in (-1, 1):
        o_cf = cp.add_box(f"GorgeCliff_{sgn:+d}", (sgn * 14.5, 31.0, 4.2), (19.0, 18.0, 12.0), (0, sgn * -24, sgn * 14), mat_cliff, c_env, bevel=0.45)
        cp.apply_weathering(o_cf, strength=0.65, subdiv=3, tex_name=f"Z14_GCF_{sgn:+d}", scale=0.28)
    # Multi-tier roaring waterfall cascading down the canyon center right through the center arch of the bridge!
    for wi, (wy, wz, tilt) in enumerate([(26.5, 4.2, 48), (24.2, 2.2, 38), (21.5, 0.75, 24)]):
        wf = cp.add_box(f"CanyonWaterfall_{wi}", (0.0, wy, wz), (5.8, 3.8, 0.35), (tilt, 0, 0), mat_water, c_env, bevel=0.05)
        cp.apply_weathering(wf, strength=0.14, subdiv=2, tex_name=f"Z14_WF_{wi}", scale=0.45)

    # Misty forested mountain backdrop (real mud_forest moss shader + CC0 trees, ZERO smooth grey cones!)
    cp.build_layered_mist_mountains("Z14_GorgeMtns", (-85.0, 85.0), (36.0, 135.0), 0.0,
                                    lambda x, y: (10.0 + 0.24 * abs(x) + 6.5 * math.sin(x * 0.055) + 4.8 * math.cos(y * 0.05)),
                                    mat_mtn, cc0, c_env, rng, n_trees=34)
    for ti, (k, loc, sc) in enumerate([("tree1", (-18.5, 18.5, 6.2), 2.4), ("tree2", (18.5, 18.5, 6.2), 2.4),
                                       ("tree1", (-14.5, 26.0, 8.5), 2.5), ("tree2", (14.5, 26.0, 8.5), 2.5)]):
        cc0.spawn(k, f"GorgeTree_{ti}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_env)

    # 5. HERO CAMERA — Majestic symmetrical wide view looking straight down the 3 ribbed bronze acoustic sluice channels!
    cam_d = bpy.data.cameras.new("Z14_HeroCam")
    cam_d.lens = 23.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 360.0
    cam_o = bpy.data.objects.new("Z14_HeroCam", cam_d)
    cam_o.location = (0.0, -7.8, 5.25)
    direction = Vector((0.0, 13.5, 3.65)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z14_青铜导声槽总控水闸亭.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z14_青铜导声槽总控水闸亭.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z14 v15 True Photogrammetry Cinema Bronze Acoustic Sluice Pavilion rendered: {out_jpg}")


if __name__ == "__main__":
    build_z14_photoreal()
