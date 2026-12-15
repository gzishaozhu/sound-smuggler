# -*- coding: utf-8 -*-
"""
Z20 太师编钟试音大堂 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图构图与西周王室礼乐大堂气派：
- 高耸收分夯土台基（左侧可见垂落夯土高台与宽阔下沉大石阶，连接四周庄严青灰瓦长廊院落与云雾远山）；
- 宏阔周代重木敞厅（粗壮暗褐方木柱+青石柱础+多排密实露明椽木/梁架斗拱+左上可见茅草屋檐）；
- 厅心湿滑反光青石板大坪：正中矗立气势磅礴的【曲尺 L 形三层曾侯乙式王室青铜编钟架】
  （青铜柱帽/梁端套饰 + 38 枚大小递减带乳钉枚的杏仁剖面周代甬钟与钮钟 + 3 座木质撞钟槌架！）；
- 两侧低矮重木案几托举 4 座礼器青铜巨鼎 + 2 座跃动炭火青铜炉（黑炭、微火与缕缕青烟）！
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


def build_mallet_stand(name, loc, rot_z_deg, mat_wood, col):
    """Low Zhou wooden bell-striking mallet rest stand holding a heavy striking pole (撞钟槌架)."""
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    lx, ly, lz = loc

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    for sgn in (-1, 1):
        px = sgn * 0.52
        cp.add_box(f"{name}_Foot_{sgn}", to_w(px, 0, 0.05), (0.12, 0.54, 0.10), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)
        cp.add_box(f"{name}_Post_{sgn}", to_w(px, 0, 0.34), (0.09, 0.09, 0.58), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)
    cp.add_box(f"{name}_Bar", to_w(0, 0, 0.24), (1.16, 0.08, 0.08), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)
    # Cylindrical bell-striking log mallet resting atop crutches
    cp.add_cyl(f"{name}_Mallet", to_w(-0.78, 0, 0.65), to_w(0.78, 0, 0.65), 0.068, 0.068, mat_wood, col, 10)


def build_cloister_wing(name, p_start, p_end, z_bot, mat_wood, mat_tile, mat_stone, col):
    """Solemn low Zhou grey-tile perimeter courtyard cloister wing."""
    v1, v2 = Vector((p_start[0], p_start[1], 0)), Vector((p_end[0], p_end[1], 0))
    dv = v2 - v1
    L = dv.length
    ang = math.degrees(math.atan2(dv.y, dv.x))
    mid = (v1 + v2) * 0.5
    ux, uy = dv.x / L, dv.y / L
    # Back wall & floor plinth
    cp.add_box(f"{name}_Plinth", (mid.x, mid.y, z_bot + 0.30), (L, 3.8, 0.60), (0, 0, ang), mat_stone, col, bevel=0.03)
    cp.add_box(f"{name}_BackW",  (mid.x - uy * 1.4, mid.y + ux * 1.4, z_bot + 2.0), (L, 0.45, 3.2), (0, 0, ang), mat_wood, col, bevel=0.02)
    # Front colonnade posts
    n_c = max(4, int(L / 3.0))
    for i in range(n_c + 1):
        t = i / n_c
        px = v1.x + dv.x * t + uy * 1.45
        py = v1.y + dv.y * t - ux * 1.45
        cp.add_box(f"{name}_Col_{i}", (px, py, z_bot + 1.95), (0.24, 0.24, 3.1), (0, 0, ang), mat_wood, col, bevel=0.015)
    # Simple pitched grey-tile roof
    bm = bmesh.new()
    w2, d2 = L * 0.52, 2.35
    v0 = bm.verts.new((-w2, -d2, 0))
    v1_ = bm.verts.new((w2, -d2, 0))
    v2_ = bm.verts.new((w2,  d2, 0))
    v3 = bm.verts.new((-w2,  d2, 0))
    v4 = bm.verts.new((-w2, 0.0, 1.35))
    v5 = bm.verts.new(( w2, 0.0, 1.35))
    bm.faces.new((v0, v1_, v5, v4))
    bm.faces.new((v2_, v3, v4, v5))
    bm.faces.new((v3, v2_, v1_, v0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mr = bpy.data.meshes.new(f"{name}_Roof")
    bm.to_mesh(mr)
    bm.free()
    or_ = bpy.data.objects.new(f"{name}_Roof", mr)
    or_.location = (mid.x, mid.y, z_bot + 3.45)
    or_.rotation_euler = (0, 0, math.radians(ang))
    or_.data.materials.append(mat_tile)
    col.objects.link(or_)


def build_z20_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2001)

    cp.setup_overcast_hdri_world(scene, strength=1.28, rot_deg=66.0, sun_elev=32.0, sun_azim=-34.0, sun_energy=1.45,
                                 preset="misty_valley", sky_sat=0.34, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=22.0, mist_depth=96.0,
                           mist_color=(0.64, 0.69, 0.68), mist_strength=0.52, exposure=0.12)

    c_ter = cp.make_col("Z20_HighTerrace_Court")
    c_hal = cp.make_col("Z20_RoyalTimberHall")
    c_bel = cp.make_col("Z20_BianzhongHero")
    c_prp = cp.make_col("Z20_RitualDings")
    c_nat = cp.make_col("Z20_MistMountains_CC0")
    c_cam = cp.make_col("Z20_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z20_WetFlagstone", "monastery_stone_floor", scale=0.46, sat=0.42, val=0.54, rough_bias=-0.18, bump_str=0.76, wet_puddle=0.58, moss_tint=0.22, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("Z20_CutStone",     "mossy_stone_wall", scale=0.46, sat=0.42, val=0.64, rough_bias=0.02, bump_str=0.82, moss_tint=0.28, ao_strength=0.72, disp_scale=0.032)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z20_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.36, sat=0.72, val=0.58, ground_z=-2.4, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("Z20_DarkTimber",   "bark_brown_02", scale=0.52, sat=0.40, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_lacq   = cp.make_box_pbr_mat("Z20_BellRackWood", "weathered_planks", scale=0.65, sat=0.58, val=0.28, hue=0.47, rough_bias=-0.04, bump_str=0.68, ao_strength=0.70)
    mat_thatch = cp.make_box_pbr_mat("Z20_RoofThatch",   "reed_roof_04", scale=0.52, sat=0.66, val=0.48, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_tile   = cp.make_box_pbr_mat("Z20_GreyTile",     "clay_roof_tiles_02", scale=0.48, sat=0.18, val=0.42, rough_bias=0.04, bump_str=0.72, ao_strength=0.70)
    mat_bronze = cp.make_sculpted_bronze_mat("Z20_PatinaBronze")
    mat_mtn    = cp.make_box_pbr_mat("Z20_MistMountain", "mud_forest", scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.72, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z20")

    cc0 = cp.CC0Library()

    # 1. Lower Stone Courtyard Floor (Z = -2.4m) + High Rammed-Earth Podium Terrace (Z = 0.0m)!
    cp.add_box("LowerCourtyard", (0.0, 8.0, -2.60), (76.0, 68.0, 0.40), (0, 0, 0), mat_flag, c_ter, bevel=0.0)
    # High terrace deck (wet dark flagstones at Z=0.0, top of 2.4m battered rammed earth podium!)
    cp.add_box("HallPodium_Deck", (5.2, 5.5, -0.18), (19.6, 22.0, 0.36), (0, 0, 0), mat_flag, c_ter, bevel=0.04)
    # Visible battered rammed-earth terrace retaining wall dropping down on the left (X=-4.6)!
    cp.build_rammed_earth_wall("PodiumEarth_Left", (-4.5, -5.5), (-4.5, 16.5), -2.45, 2.15, 1.45, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.05)
    # Stone coping cap along top edge of podium
    cp.add_box("PodiumCoping_L", (-4.6, 5.5, -0.14), (0.68, 22.2, 0.34), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    cp.add_box("PodiumCoping_F", ( 5.2, -5.5, -0.14), (19.8, 0.68, 0.34), (0, 0, 0), mat_stone, c_ter, bevel=0.03)
    # Foreground-left stone stair landing + far-left stone staircase rising to courtyard gallery!
    for i in range(4):
        cp.add_box(f"FG_EntryStep_{i}", (-2.8 - i * 0.42, -5.8 - i * 0.38, -0.22 - i * 0.22), (3.6, 0.44, 0.24), (0, 0, 18), mat_stone, c_ter, bevel=0.02)
    for i in range(12):
        cp.add_box(f"FarLeftStair_{i}", (-10.2, 12.5 + i * 0.46, -2.28 + i * 0.22), (3.4, 0.50, 0.24), (0, 0, 0), mat_stone, c_ter, bevel=0.02)

    # 2. Grand Open-Sided Zhou Royal Timber Music Hall (Tall Square Columns + Exposed Coffered Rafter Roof!)
    col_xs = (-3.8, 1.4, 6.6, 11.8)
    col_ys = (-3.6, 1.2, 6.0, 10.8, 15.2)
    col_h = 5.65
    for ix, cx in enumerate(col_xs):
        for iy, cy in enumerate(col_ys):
            # Keep center open around monumental L-shaped Bianzhong bell rack!
            if ix in (1, 2) and iy in (1, 2):
                continue
            # Carved chamfered stone column plinth
            cp.add_box(f"HallPlinth_{ix}_{iy}", (cx, cy, 0.22), (0.76, 0.76, 0.44), (0, 0, 0), mat_stone, c_hal, bevel=0.05)
            # Towering dark weathered square timber column
            cp.add_box(f"HallCol_{ix}_{iy}", (cx, cy, col_h * 0.5 + 0.22), (0.42, 0.42, col_h), (0, 0, 0), mat_wood, c_hal, bevel=0.025)
            # Bracket arms (dougong/斗枋) under main eaves
            cp.add_box(f"HallCap_{ix}_{iy}", (cx, cy, col_h - 0.15), (0.72, 0.72, 0.28), (0, 0, 0), mat_wood, c_hal, bevel=0.02)

    # Massive longitudinal & transverse timber tie beams + upper clerestory beam lattice
    for cx in col_xs:
        cp.add_box(f"MainBeamY_{cx:+.1f}", (cx, 5.8, col_h - 0.25), (0.36, 21.0, 0.42), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
        cp.add_box(f"SubBeamY_{cx:+.1f}",  (cx, 5.8, col_h - 1.05), (0.28, 21.0, 0.28), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
    for cy in col_ys:
        cp.add_box(f"MainBeamX_{cy:+.1f}", (4.0, cy, col_h + 0.05), (17.5, 0.34, 0.40), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
        # Diagonal ridge truss struts
        cp.add_cyl(f"TrussL_{cy:+.1f}", (-3.8, cy, col_h + 0.10), (4.0, cy, col_h + 2.85), 0.14, 0.14, mat_wood, c_hal, 7)
        cp.add_cyl(f"TrussR_{cy:+.1f}", (11.8, cy, col_h + 0.10), (4.0, cy, col_h + 2.85), 0.14, 0.14, mat_wood, c_hal, 7)

    # Dense exposed ceiling rafters & solid dark roof sheathing + shaggy thatch eave edge on left!
    cp.build_thick_thatch_roof("Z20_HallGrandRoof", (4.0, 5.8, 0.0), 17.8, 21.4, col_h + 0.22, col_h + 0.22,
                               90.0, mat_thatch, mat_wood, c_hal, gable=True, ridge_h=2.85, eave_overhang=1.85)
    # Close back gable triangle cleanly with heavy dark timber louver pediment so no white triangle leaks
    cp.add_box("BackGableClose", (4.0, 16.4, col_h + 1.35), (16.5, 0.45, 2.85), (0, 0, 0), mat_wood, c_hal, bevel=0.02)
    for ry in [(-4.8 + i * 0.58) for i in range(36)]:
        cp.add_cyl(f"EaveRafter_{ry:+.2f}", (4.0, ry, col_h + 2.82), (-5.8, ry, col_h - 0.12), 0.068, 0.062, mat_wood, c_hal, 6)

    # Soft interior sky-bounce fill light so bronze bells & timber rafters gleam with cinema depth
    ld = bpy.data.lights.new("Z20_CourtBounce", type='AREA')
    ld.energy = 280.0
    ld.color = (0.86, 0.91, 0.95)
    ld.size = 6.5
    lo = bpy.data.objects.new("Z20_CourtBounce", ld)
    lo.location = (-2.2, 2.0, 2.4)
    lo.rotation_euler = (math.radians(72), 0, math.radians(-58))
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_volume_scatter = False
    c_hal.objects.link(lo)

    # 3. HERO CENTERPIECE: Monumental L-Shaped 3-Tier Royal Zhou Bianzhong Bronze Bell Rack (38 Bossed Bells!)
    # Long span (left-back -> center corner -> front-right) forming majestic royal L-shape!
    cp.build_zhou_bell_rack_span(
        "Bianzhong_SpanMain", (1.2, 6.2), (6.4, 3.2), 0.0,
        tiers=[
            (1.62, 7, 0.62, 0.96),   # Lower tier: colossal Yongzhong bass bells!
            (2.68, 9, 0.42, 0.58),   # Middle tier: medium Yongzhong bells
            (3.45, 7, 0.24, 0.32),   # Upper tier: high-pitch Niu-zhong chime bells
        ],
        mat_wood=mat_lacq, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_bel
    )
    cp.build_zhou_bell_rack_span(
        "Bianzhong_SpanSide", (-1.4, 2.8), (1.2, 6.2), 0.0,
        tiers=[
            (1.62, 5, 0.54, 0.72),
            (2.68, 6, 0.36, 0.46),
            (3.45, 5, 0.22, 0.28),
        ],
        mat_wood=mat_lacq, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_bel
    )
    # 3 Wooden Bell-Striking Mallet Stands arrayed neatly in front of the royal Bianzhong!
    build_mallet_stand("MalletStand_1", (0.2, 3.3, 0.0),  28.0, mat_wood, c_bel)
    build_mallet_stand("MalletStand_2", (2.2, 2.8, 0.0), -26.0, mat_wood, c_bel)
    build_mallet_stand("MalletStand_3", (4.2, 1.8, 0.0), -30.0, mat_wood, c_bel)

    # 4. Flanking Monumental Bronze Dings on Low Wooden Stands + Glowing Bronze Braziers!
    for idx, (dx, dy, sc, yaw) in enumerate([
        (-2.55, -0.35, 1.25,  15),
        (-2.55,  5.65, 1.15,  12),
        ( 6.85,  0.45, 1.18, -18),
        ( 6.25, -2.55, 1.38, -28),
    ]):
        cp.add_box(f"DingStand_{idx}", (dx, dy, 0.24), (1.38, 1.38, 0.10), (0, 0, yaw), mat_wood, c_prp, bevel=0.015)
        for lx in (-0.54, 0.54):
            for ly in (-0.54, 0.54):
                cp.add_box(f"DSLeg_{idx}_{lx:+.1f}_{ly:+.1f}", (dx + lx, dy + ly, 0.10), (0.10, 0.10, 0.20), (0, 0, yaw), mat_wood, c_prp, bevel=0.01)
        cp.build_hero_bronze_brazier(f"Z20_RoyalDing_{idx}", (dx, dy, 0.28), sc, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False, rot_z=yaw)

    # 3 Warm Lit Bronze Fire Braziers with real charcoal, delicate flames & drifting smoke wisps!
    cp.build_hero_bronze_brazier("Z20_Brazier_FGL",  (-0.55, -1.65, 0.0), 0.96, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True, rot_z=20)
    cp.build_hero_bronze_brazier("Z20_Brazier_MidR", ( 5.55,  0.95, 0.0), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True, rot_z=-15)
    cp.build_hero_bronze_brazier("Z20_Brazier_FarL", (-2.65,  3.25, 0.0), 0.82, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True, rot_z=10)

    # 5. Perimeter Grey-Tile Courtyard Cloister Galleries & Misty Mountain Backdrop!
    build_cloister_wing("Cloister_Left",  (-22.0, 22.0), (-6.0, 22.0), -2.4, mat_wood, mat_tile, mat_stone, c_ter)
    build_cloister_wing("Cloister_Back",  ( -6.0, 24.5), (26.0, 24.5), -2.4, mat_wood, mat_tile, mat_stone, c_ter)
    build_cloister_wing("Cloister_Right", ( 22.0, 24.0), (24.0, -4.0), -2.4, mat_wood, mat_tile, mat_stone, c_ter)

    cp.build_layered_mist_mountains(
        "Z20_FarMistMountains", (-58.0, 58.0), (28.0, 96.0), -3.5,
        lambda x, y: (y - 28.0) * 0.28 + 4.2 * math.sin(x * 0.11 + 0.5) + 2.5 * math.cos(x * 0.22),
        mat_mtn, cc0, c_nat, rng, n_trees=32, mist_mat=mat_smoke
    )

    # 21mm Grand Oblique Interior Hall Camera
    cam_d = bpy.data.cameras.new("Z20_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 300.0
    cam_o = bpy.data.objects.new("Z20_HeroCam", cam_d)
    cam_o.location = (-2.15, -6.25, 1.95)
    direction = Vector((2.45, 5.2, 2.10)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z20_太师编钟试音大堂.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z20_太师编钟试音大堂.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z20 v1 Cinema Royal Bianzhong Bell Hall rendered: {out_jpg}")


if __name__ == "__main__":
    build_z20_scene()
