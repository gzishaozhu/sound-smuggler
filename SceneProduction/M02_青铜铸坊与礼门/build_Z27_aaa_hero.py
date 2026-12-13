# -*- coding: utf-8 -*-
"""
Z27 王城合鸣正殿明堂大殿 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图雄浑庄严的西周王城明堂合鸣正殿：
- 苍茫日照微阴天光，斜阳在宽阔青石广场与二级收分夯土崇台上投下锐利庄严的斜影；
- 二级【收分夯土 + 块石压顶】巍峨崇台 + 中央宏阔礼仪大石阶；
- 崇台之上屹立九开间重木【明堂合鸣正殿】：粗壮暗褐方木檐柱、人字叉手梁架斗拱、
  宏伟舒展的【茅草庑殿大顶】（带灰石屋脊与密排露明椽木）；
- 敞开正殿明堂深处呈现王室合鸣大乐队：正中悬吊【巨型青铜镈钟】、左侧三层【青铜编钟架】、右侧三层【石编磬架】！
- 台阶与崇台列置 5 座袅袅青烟的绿锈青铜鼎、8 名周代礼官与持戈甲士，左右衔接灰瓦回廊！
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


def build_mingtang_hipped_roof(name, loc, width, depth, ridge_h, mat_thatch, mat_stone, mat_wood, col):
    """Monumental sweeping archaic Zhou hipped shaggy thatch roof (庑殿茅草大顶) with stone ridge beam & rafters."""
    lx, ly, lz = loc
    bm = bmesh.new()
    nx, ny = 24, 16
    w2, d2 = width * 0.5, depth * 0.5
    thick = 0.42
    # Subtle archaic upward flare only at extreme roof slope (NO Ming upturned flying corners!)
    def roof_z(u, v):
        # u, v in [-1, 1]; hipped roof pyramid with horizontal ridge along X from -0.45..+0.45
        dx = max(0.0, abs(u) - 0.52) / 0.48
        dy = abs(v)
        t = max(dx, dy)  # 0 at ridge .. 1 at eaves
        # Graceful slight concave archaic slope
        z = ridge_h * ((1.0 - t) ** 1.18)
        z += 0.04 * math.sin(u * 18.0)
        return z

    tv, bv = [], []
    for iy in range(ny + 1):
        v = -1.0 + 2.0 * iy / ny
        tr, br = [], []
        for ix in range(nx + 1):
            u = -1.0 + 2.0 * ix / nx
            zt = roof_z(u, v)
            tr.append(bm.verts.new((u * w2, v * d2, zt + thick * 0.6)))
            br.append(bm.verts.new((u * w2, v * d2, zt - thick * 0.4)))
        tv.append(tr)
        bv.append(br)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((tv[iy][ix], tv[iy][ix + 1], tv[iy + 1][ix + 1], tv[iy + 1][ix]))
            bm.faces.new((bv[iy][ix], bv[iy + 1][ix], bv[iy + 1][ix + 1], bv[iy][ix + 1]))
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
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_thatch)
    cp.apply_weathering(o, strength=0.075, subdiv=1, tex_name=f"{name}_ThD", scale=0.35)
    col.objects.link(o)

    # Heavy grey-stone ceremonial main ridge & 4 hip ridges capping the thatch roof!
    cp.add_box(f"{name}_MainRidge", (lx, ly, lz + ridge_h + 0.34), (width * 0.54, 0.38, 0.36), (0, 0, 0), mat_stone, col, bevel=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p1 = (lx + sx * width * 0.26, ly, lz + ridge_h + 0.26)
            p2 = (lx + sx * w2, ly + sy * d2, lz + 0.12)
            cp.add_cyl(f"{name}_Hip_{sx}_{sy}", p1, p2, 0.16, 0.14, mat_stone, col, 8)
    # Dense exposed front eave rafters underneath
    for i in range(34):
        rx = lx - w2 * 0.94 + (width * 0.94) * (i / 33.0)
        cp.add_cyl(f"{name}_Rft_{i}", (rx, ly - d2 * 0.65, lz + 0.65), (rx, ly - d2 * 0.98, lz - 0.22), 0.068, 0.062, mat_wood, col, 6)


def build_zhou_figure(name, loc, is_guard, mat_robe, mat_armor, mat_wood, mat_bronze, col):
    """Solemn Zhou ceremonial official or armored halberd guard standing at attention."""
    lx, ly, lz = loc
    m_body = mat_armor if is_guard else mat_robe
    cp.add_cyl(f"{name}_Lower", (lx, ly, lz), (lx, ly, lz + 0.86), 0.20, 0.17, m_body, col, 9)
    cp.add_cyl(f"{name}_Upper", (lx, ly, lz + 0.82), (lx, ly, lz + 1.50), 0.21, 0.17, m_body, col, 9)
    cp.add_cyl(f"{name}_Head",  (lx, ly, lz + 1.52), (lx, ly, lz + 1.82), 0.105, 0.085, mat_bronze if is_guard else mat_robe, col, 8)
    if is_guard:
        cp.add_cyl(f"{name}_HalbPole", (lx - 0.25, ly - 0.08, lz), (lx - 0.25, ly - 0.08, lz + 2.55), 0.018, 0.016, mat_wood, col, 6)
        cp.add_box(f"{name}_HalbGe",   (lx - 0.25, ly - 0.08, lz + 2.38), (0.32, 0.04, 0.08), (0, 0, 0), mat_bronze, col, bevel=0.005)


def build_z27_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2701)

    # Crisp sunlit afternoon sky casting diagonal architectural shadows across the Mingtang terrace!
    cp.setup_overcast_hdri_world(scene, strength=1.55, rot_deg=110.0, sun_elev=28.0, sun_azim=122.0, sun_energy=2.85)
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=120.0,
                           mist_color=(0.82, 0.84, 0.83), mist_strength=0.32, exposure=0.02)

    c_ter = cp.make_col("Z27_Plaza_DoubleTerrace")
    c_hal = cp.make_col("Z27_MingtangGrandHall")
    c_orc = cp.make_col("Z27_RoyalOrchestra")
    c_prp = cp.make_col("Z27_Dings_Guards")
    c_cam = cp.make_col("Z27_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z27_PlazaStone",   "monastery_stone_floor", scale=0.38, sat=0.42, val=0.76, rough_bias=0.02, bump_str=0.45, moss_tint=0.14)
    mat_stone  = cp.make_box_pbr_mat("Z27_CutStone",     "mossy_stone_wall", scale=0.42, sat=0.40, val=0.84, rough_bias=0.02, bump_str=0.52, moss_tint=0.18)
    mat_earth  = cp.make_box_pbr_mat("Z27_TerraceEarth", "sandstone_cracks", scale=0.28, sat=0.76, val=0.72, rough_bias=0.12, bump_str=0.60)
    mat_wood   = cp.make_box_pbr_mat("Z27_MingtangWood", "rough_wood", scale=0.52, sat=0.42, val=0.30, rough_bias=0.06, bump_str=0.48)
    mat_lacq   = cp.make_box_pbr_mat("Z27_RackWood",     "rough_wood", scale=0.65, sat=0.62, val=0.26, hue=0.47, rough_bias=-0.04, bump_str=0.35)
    mat_thatch = cp.make_box_pbr_mat("Z27_GrandThatch",  "reed_roof_04", scale=0.42, sat=0.62, val=0.78, rough_bias=0.15, bump_str=0.65)
    mat_tile   = cp.make_box_pbr_mat("Z27_CloisterTile", "clay_roof_tiles_02", scale=0.46, sat=0.18, val=0.42, rough_bias=0.04, bump_str=0.45)
    mat_bronze = cp.make_box_pbr_mat("Z27_RoyalBronze",  "green_metal_rust", scale=0.74, sat=0.70, val=0.46, metallic=0.76, rough_bias=-0.16, bump_str=0.36)
    mat_qing   = cp.make_box_pbr_mat("Z27_WhiteQing",    "lichen_rock", scale=0.65, sat=0.22, val=1.05, rough_bias=0.0, bump_str=0.32)
    mat_armor  = cp.make_box_pbr_mat("Z27_GuardArmor",   "rust_coarse_01", scale=1.20, sat=0.48, val=0.26, rough_bias=0.04, bump_str=0.32)
    mat_robe   = cp.make_box_pbr_mat("Z27_OfficialRobe", "clay_plaster", scale=1.20, sat=0.28, val=0.36, rough_bias=0.14, bump_str=0.22)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z27")

    # 1. Vast Sunlit Ceremonial Stone Plaza + Two-Tier Battered Rammed-Earth & Cut-Stone Royal Terrace!
    cp.add_box("CeremonyPlaza", (0.0, 5.0, -0.30), (96.0, 76.0, 0.60), (0, 0, 0), mat_flag, c_ter, bevel=0.0)
    # Tier 1 Rammed Earth Podium (Z=0..2.15m)
    cp.add_box("Tier1_Deck", (0.0, 12.8, 1.05), (34.0, 16.5, 2.10), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("Tier1_EarthF", (-17.2, 4.6), (17.2, 4.6), 0.35, 1.55, 1.10, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.02)
    cp.add_box("Tier1_BaseStone", (0.0, 4.55, 0.22), (34.6, 0.95, 0.44), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    cp.add_box("Tier1_CopeStone", (0.0, 4.55, 2.02), (34.6, 0.98, 0.36), (0, 0, 0), mat_stone, c_ter, bevel=0.03)

    # Tier 2 Upper Hall Podium (Z=2.15..4.10m)
    cp.add_box("Tier2_Deck", (0.0, 14.5, 3.10), (29.5, 13.5, 2.00), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    cp.build_rammed_earth_wall("Tier2_EarthF", (-14.8, 7.8), (14.8, 7.8), 2.10, 1.65, 1.00, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.02)
    cp.add_box("Tier2_CopeStone", (0.0, 7.75, 3.95), (29.8, 0.92, 0.38), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    # Upper stone plinth directly under hall columns (Z=4.1..4.75m)
    cp.add_box("HallSubPlinth", (0.0, 15.2, 4.42), (25.6, 11.2, 0.68), (0, 0, 0), mat_stone, c_ter, bevel=0.04)

    # Grand Wide Ceremonial Central Stone Staircase (Z=0 -> Z=4.75m!)
    for i in range(20):
        t = i / 19.0
        sy = 1.6 + t * 8.2
        sz = 0.14 + t * 4.55
        cp.add_box(f"MingtangStair_{i}", (2.4, sy, sz - 0.14), (7.4, 0.52, 0.28), (0, 0, 0), mat_stone, c_ter, bevel=0.025)
    # Sloped stone stair balustrade cheek walls
    for sgn in (-1, 1):
        cp.add_box(f"StairCheek_{sgn}", (2.4 + sgn * 3.95, 5.7, 2.45), (0.58, 9.6, 0.68), (29.0, 0, 0), mat_stone, c_ter, bevel=0.035)

    # 2. HERO CENTERPIECE: 9-Bay Open-Facade Zhou Mingtang Grand Hall + Colossal Hipped Thatch Roof!
    hz = 4.75
    col_xs = [-11.4 + i * 2.85 for i in range(9)]
    col_ys = (10.4, 14.8, 19.4)
    col_h = 5.45
    for ix, cx in enumerate(col_xs):
        for iy, cy in enumerate(col_ys):
            if iy == 1 and 2 <= ix <= 6:
                continue  # Open grand orchestra sanctuary inside!
            cp.add_box(f"MT_Plinth_{ix}_{iy}", (cx, cy, hz + 0.18), (0.72, 0.72, 0.36), (0, 0, 0), mat_stone, c_hal, bevel=0.04)
            cp.add_box(f"MT_Col_{ix}_{iy}", (cx, cy, hz + 0.30 + col_h * 0.5), (0.44, 0.44, col_h), (0, 0, 0), mat_wood, c_hal, bevel=0.025)
            # Bracket dougong cap block
            cp.add_box(f"MT_Cap_{ix}_{iy}", (cx, cy, hz + col_h + 0.12), (0.86, 0.76, 0.34), (0, 0, 0), mat_wood, c_hal, bevel=0.02)

    # Heavy front & back horizontal tie beams + archaic inverted-V struts (人字叉手!)
    for cy in (10.4, 19.4):
        cp.add_box(f"MT_BeamX1_{cy:.1f}", (0.0, cy, hz + col_h - 0.15), (24.8, 0.36, 0.38), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
        cp.add_box(f"MT_BeamX2_{cy:.1f}", (0.0, cy, hz + col_h - 1.15), (24.4, 0.30, 0.30), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
    for ix in range(8):
        mx = (col_xs[ix] + col_xs[ix + 1]) * 0.5
        cp.add_cyl(f"ForkL_{ix}", (mx - 0.65, 10.4, hz + col_h - 1.05), (mx, 10.4, hz + col_h - 0.20), 0.085, 0.085, mat_wood, c_hal, 6)
        cp.add_cyl(f"ForkR_{ix}", (mx + 0.65, 10.4, hz + col_h - 1.05), (mx, 10.4, hz + col_h - 0.20), 0.085, 0.085, mat_wood, c_hal, 6)

    # Back rammed-earth acoustic sound-board wall inside sanctuary + side walls
    cp.build_rammed_earth_wall("MT_BackWall", (-11.6, 19.2), (11.6, 19.2), hz, col_h, 0.75, mat_earth, None, c_hal, rng, thatch_cap=False, erode_top=0.02)
    cp.build_rammed_earth_wall("MT_SideL", (-11.4, 12.8), (-11.4, 19.2), hz, col_h, 0.65, mat_earth, None, c_hal, rng, thatch_cap=False, erode_top=0.02)
    cp.build_rammed_earth_wall("MT_SideR", ( 11.4, 12.8), ( 11.4, 19.2), hz, col_h, 0.65, mat_earth, None, c_hal, rng, thatch_cap=False, erode_top=0.02)

    # Colossal Sweeping Hipped Shaggy Thatch Mingtang Roof!
    build_mingtang_hipped_roof("Z27_MingtangRoof", (0.0, 14.9, hz + col_h + 0.32), 28.6, 14.6, 4.45,
                               mat_thatch, mat_stone, mat_wood, c_hal)

    # 3. Royal Harmony Orchestra Visible Inside Open Mingtang Sanctuary (Giant Central Bo-Bell + Bianzhong + Bianqing!)
    # Colossal Central Bo-Bell frame & giant bossed bronze bell!
    cp.add_box("BoFrame_L", (-1.1, 14.4, hz + 1.9), (0.24, 0.24, 3.8), (0, 0, 0), mat_lacq, c_orc, bevel=0.02)
    cp.add_box("BoFrame_R", ( 1.1, 14.4, hz + 1.9), (0.24, 0.24, 3.8), (0, 0, 0), mat_lacq, c_orc, bevel=0.02)
    cp.add_box("BoFrame_Top", (0.0, 14.4, hz + 3.65), (2.9, 0.26, 0.28), (0, 0, 0), mat_lacq, c_orc, bevel=0.02)
    cp.build_yongzhong_bell("Hero_GiantBoBell", (0.0, 14.4, hz + 3.55), 2.35, 0.0, mat_bronze, mat_lacq, c_orc, hang_h=0.25)

    # Left Multi-Tier Royal Bronze Bianzhong Bell Racks
    cp.build_zhou_bell_rack_span("MT_Bianzhong_Inner", (-5.2, 14.2), (-1.4, 14.2), hz,
                                 tiers=[(1.35, 6, 0.44, 0.56), (2.25, 7, 0.32, 0.40), (3.00, 8, 0.22, 0.28)],
                                 mat_wood=mat_lacq, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_orc)
    cp.build_zhou_bell_rack_span("MT_Bianzhong_Outer", (-9.4, 13.4), (-5.8, 13.4), hz,
                                 tiers=[(1.30, 5, 0.40, 0.50), (2.15, 6, 0.28, 0.36)],
                                 mat_wood=mat_lacq, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_orc)
    # Right Multi-Tier Pale Limestone Bianqing Chime Racks (bright pale limestone chimes!)
    cp.build_chime_rack("MT_Bianqing_R1", (3.6, 14.2, hz), 3.6, 0.0, 6, mat_lacq, mat_thatch, mat_qing, c_orc, height=2.65)
    cp.build_chime_rack("MT_Bianqing_R2", (3.6, 14.2, hz), 3.6, 0.0, 6, mat_lacq, mat_thatch, mat_qing, c_orc, height=1.62)
    cp.build_chime_rack("MT_Bianqing_R3", (8.2, 13.4, hz), 3.2, 0.0, 5, mat_lacq, mat_thatch, mat_qing, c_orc, height=2.15)

    # Soft interior bounce fill so the orchestra inside the shaded sanctuary reads clearly!
    ld = bpy.data.lights.new("Z27_SanctFill", type='AREA')
    ld.energy = 320.0
    ld.color = (1.0, 0.92, 0.80)
    ld.size = 8.0
    lo = bpy.data.objects.new("Z27_SanctFill", ld)
    lo.location = (0.0, 11.2, hz + 3.2)
    lo.rotation_euler = (math.radians(65), 0, 0)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_volume_scatter = False
    c_orc.objects.link(lo)

    # 4. Ceremonial Smoking Bronze Dings, Standing Zhou Guards & Officials, and Side Cloister Wings!
    for idx, (dl, ds) in enumerate([
        ((-5.2, 6.2, 2.10), 1.25), ((-2.4, 9.2, 4.10), 1.15), (( 7.8, 9.2, 4.10), 1.15),
        ((13.4, 6.2, 2.10), 1.12), (( 3.2, 12.2, 4.75), 0.92),
    ]):
        cp.build_hero_bronze_brazier(f"Z27_SmokeDing_{idx}", dl, ds, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True)

    fig_specs = [
        (( 0.2,  1.2, 0.0),  True),  ((13.8,  1.4, 0.0),  True),
        ((-2.2,  5.6, 2.10), False), ((-0.4,  5.6, 2.10), True),
        (( 8.2,  5.6, 2.10), True),  ((10.2,  5.6, 2.10), False),
        ((-1.4,  8.6, 4.10), True),  (( 6.4,  8.6, 4.10), True),
    ]
    for i, (fl, guard) in enumerate(fig_specs):
        build_zhou_figure(f"Z27_Fig_{i}", fl, guard, mat_robe, mat_armor, mat_wood, mat_bronze, c_prp)

    # Flanking grey-tile perimeter cloister galleries on far left & far right
    cp.build_zhou_timber_shed("SideCloister_L", (-19.5, 16.5, 2.1), 10.0, 5.2, 3.4, 3.4, 0.0, mat_wood, mat_tile, mat_stone, c_hal, n_cols_x=3, gable=True, ridge_h=1.5)
    cp.build_zhou_timber_shed("SideCloister_R", ( 20.5, 16.5, 2.1), 12.0, 5.2, 3.4, 3.4, 0.0, mat_wood, mat_tile, mat_stone, c_hal, n_cols_x=4, gable=True, ridge_h=1.5)

    # 25mm Monumental Slightly-Oblique Plaza Camera (capturing sweeping Mingtang silhouette & grand stairs!)
    cam_d = bpy.data.cameras.new("Z27_HeroCam")
    cam_d.lens = 25.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("Z27_HeroCam", cam_d)
    cam_o.location = (-3.6, -11.5, 2.65)
    direction = Vector((1.2, 14.5, 6.2)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z27_王城合鸣正殿明堂大殿.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z27_王城合鸣正殿明堂大殿.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z27 v1 Cinema Mingtang Grand Ritual Hall rendered: {out_jpg}")


if __name__ == "__main__":
    build_z27_scene()
