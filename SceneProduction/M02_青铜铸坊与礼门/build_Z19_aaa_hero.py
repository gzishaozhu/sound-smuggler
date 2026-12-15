# -*- coding: utf-8 -*-
"""
Z19 静水听音竹木长亭 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图构图与周代水亭礼乐意境：
- 静谧反光镜面水池（透明浅水+暗沉湿石底+水岸乱石芦苇草丛）+ 左前景粗凿青石梁小桥与下沉石阶；
- 伸入静水的高台石砌长亭（粗重方木柱+青石柱础+青铜柱箍与枋头饰板+密排椽木斗枋顶+斜坡茅草屋檐）；
- 亭内湿润青石地坪铺设 5 张编织听音草席、双层周代青铜编钟/编磬架、木祭案（陈设青铜高尊与双青铜簋）、
  3 座高足青铜鼎与 3 座炭火青铜炉（微火柔烟）；
- 隔池远景：第二座石梁小桥、夯土巨型高台与宽阔大石阶、3 座庄严周代高台重檐礼殿与烟雨苍松远山！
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


def build_bronze_zun(name, loc, scale, mat_bronze, col):
    """Tall flared Zhou bronze Zun wine vessel (青铜尊)."""
    s = scale
    bm = bmesh.new()
    segs = 22
    prof = [
        (0.18, 0.0), (0.17, 0.08), (0.12, 0.24), (0.17, 0.42),
        (0.18, 0.56), (0.13, 0.72), (0.24, 0.94), (0.26, 1.00), (0.22, 1.00), (0.14, 0.78)
    ]
    rings = [[bm.verts.new((r * s * math.cos(2 * math.pi * i / segs),
                            r * s * math.sin(2 * math.pi * i / segs), z * s)) for i in range(segs)]
             for r, z in prof]
    for j in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_bronze)
    col.objects.link(o)
    return o


def build_distant_zhou_hall(name, loc, width, depth, h_base, rot_z_deg, mat_wood, mat_tile, mat_earth, mat_stone, col):
    """Solemn distant Zhou high-terrace hipped timber hall (no bright Ming colors, heavy grey-brown tiles & stone terrace)."""
    lx, ly, lz = loc
    # Stone/earth podium
    cp.add_box(f"{name}_Podium", (lx, ly, lz + h_base * 0.5), (width + 2.4, depth + 2.4, h_base),
               (0, 0, rot_z_deg), mat_stone, col, bevel=0.06)
    # Dark colonnade core + visible front columns
    hz = lz + h_base
    cp.add_box(f"{name}_WallCore", (lx, ly + 0.5, hz + 1.8), (width * 0.86, depth * 0.72, 3.6),
               (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    for ix in range(5):
        ox = -width * 0.44 + width * 0.88 * (ix / 4.0)
        oy = -depth * 0.44
        cp.add_box(f"{name}_Col_{ix}", (lx + ox * ca - oy * sa, ly + ox * sa + oy * ca, hz + 1.8),
                   (0.28, 0.28, 3.6), (0, 0, rot_z_deg), mat_wood, col, bevel=0.02)
    # Double-tier solemn grey-slate hipped roof (classic low-slope Zhou silhouette!)
    for tier, (rw, rd, rh, rz_off) in enumerate([
        (width + 2.2, depth + 2.2, 1.4, hz + 3.55),
        (width * 0.72, depth * 0.65, 1.8, hz + 5.15),
    ]):
        bm = bmesh.new()
        w2, d2 = rw * 0.5, rd * 0.5
        v0 = bm.verts.new((-w2, -d2, 0))
        v1 = bm.verts.new(( w2, -d2, 0))
        v2 = bm.verts.new(( w2,  d2, 0))
        v3 = bm.verts.new((-w2,  d2, 0))
        v4 = bm.verts.new((-w2 * 0.55, 0, rh))
        v5 = bm.verts.new(( w2 * 0.55, 0, rh))
        bm.faces.new((v0, v1, v5, v4))
        bm.faces.new((v2, v3, v4, v5))
        bm.faces.new((v1, v2, v5))
        bm.faces.new((v3, v0, v4))
        bm.faces.new((v3, v2, v1, v0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mr = bpy.data.meshes.new(f"{name}_Roof_{tier}")
        bm.to_mesh(mr)
        bm.free()
        or_ = bpy.data.objects.new(f"{name}_Roof_{tier}", mr)
        or_.location = (lx, ly, rz_off)
        or_.rotation_euler = (0, 0, rz)
        or_.data.materials.append(mat_tile)
        col.objects.link(or_)


def build_z19_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(1901)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=68.0, sun_elev=32.0, sun_azim=-34.0, sun_energy=1.40,
                                 preset="misty_valley", sky_sat=0.34, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=20.0, mist_depth=105.0,
                           mist_color=(0.64, 0.69, 0.68), mist_strength=0.56, exposure=0.04)

    c_ter = cp.make_col("Z19_Pond_Bridges")
    c_pav = cp.make_col("Z19_HeroWaterPavilion")
    c_prp = cp.make_col("Z19_RitualProps")
    c_far = cp.make_col("Z19_DistantPalace")
    c_nat = cp.make_col("Z19_Nature_CC0")
    c_cam = cp.make_col("Z19_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z19_WetFlagstone", "monastery_stone_floor", scale=0.46, sat=0.44, val=0.54, rough_bias=-0.16, bump_str=0.76, wet_puddle=0.56, moss_tint=0.30, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("Z19_CycloStone",   "mossy_stone_wall", scale=0.44, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.40, ao_strength=0.72, disp_scale=0.035)
    mat_pond_b = cp.make_box_pbr_mat("Z19_PondBed",      "mud_forest", scale=0.32, sat=0.45, val=0.18, rough_bias=0.10, bump_str=0.65)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z19_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.32, sat=0.72, val=0.58, ground_z=1.0, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("Z19_DarkTimber",   "bark_brown_02", scale=0.54, sat=0.40, val=0.25, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("Z19_RoofThatch",   "reed_roof_04", scale=0.54, sat=0.66, val=0.48, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_mat    = cp.make_box_pbr_mat("Z19_RushMat",      "reed_roof_04", scale=1.80, sat=0.74, val=0.58, rough_bias=0.16, bump_str=0.72, ao_strength=0.65)
    mat_tile   = cp.make_box_pbr_mat("Z19_SlateTile",    "clay_roof_tiles_02", scale=0.45, sat=0.22, val=0.42, rough_bias=0.05, bump_str=0.72, ao_strength=0.70)
    mat_bronze = cp.make_sculpted_bronze_mat("Z19_PatinaBronze")
    mat_mtn    = cp.make_box_pbr_mat("Z19_MistMountain", "mud_forest", scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.72, ao_strength=0.48)
    mat_water  = cp.make_clear_shallow_water_mat("Z19_MirrorPondWater", ripple_center=None, ripple_amp=0.055)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z19")

    cc0 = cp.CC0Library()

    # 1. Serene Mirror Pond Bed (Z=-0.65m) + Reflective Water Plane (Z=0.0m)
    cp.add_box("PondBed", (0.0, 12.0, -0.85), (90.0, 75.0, 0.40), (0, 0, 0), mat_pond_b, c_ter, bevel=0.0)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=64, y_segments=48, size=1.0)
    bmesh.ops.scale(bm_w, vec=(45.0, 36.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("Z19_PondWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("Z19_PondWater", mw)
    ow.location = (0.0, 14.0, 0.0)
    ow.data.materials.append(mat_water)
    c_ter.objects.link(ow)

    # 2. Hero Water Pavilion Stone Deck (protruding into pond at Z=0.92m) + Foreground Stone Bridge & Steps!
    pav_yaw = -28.0
    rz = math.radians(pav_yaw)
    ca, sa = math.cos(rz), math.sin(rz)
    px0, py0 = 3.2, 2.2

    def to_p(x, y, z):
        return (px0 + x * ca - y * sa, py0 + x * sa + y * ca, z)

    # Raised flagstone platform
    cp.add_box("PavDeck_Base", (px0, py0, 0.42), (11.2, 8.8, 0.96), (0, 0, pav_yaw), mat_flag, c_pav, bevel=0.05)
    # Cyclopean stone curbing along visible front & left pond edges of the pavilion deck
    cp.build_cyclopean_wall("PavCurb_F", to_p(-5.6, -4.4, 0)[:2], to_p(5.6, -4.4, 0)[:2], -0.20, 1.12, 0.62, mat_stone, c_pav, rng, course_h=0.28, block_w=0.72)
    cp.build_cyclopean_wall("PavCurb_L", to_p(-5.6, -4.4, 0)[:2], to_p(-5.6, 4.4, 0)[:2], -0.20, 1.12, 0.62, mat_stone, c_pav, rng, course_h=0.28, block_w=0.72)

    # Foreground-Left rustic stone slab footbridge crossing dark water onto pavilion steps!
    for i in range(4):
        bx = -5.6 + i * 1.42
        by = -4.6 + i * 0.72
        cp.add_box(f"FG_BridgeSlab_{i}", (bx, by, 0.28), (1.48, 1.35, 0.24), (0, 0, 26), mat_stone, c_ter, bevel=0.04)
        if i in (0, 2):
            cp.add_box(f"FG_BridgePier_{i}", (bx, by, -0.22), (0.65, 1.25, 0.85), (0, 0, 26), mat_stone, c_ter, bevel=0.03)
    # Steps leading up from stone bridge onto pavilion deck
    for i in range(3):
        cp.add_box(f"PavEntryStep_{i}", (-0.55 + i * 0.36, -2.0 + i * 0.22, 0.38 + i * 0.18),
                   (0.42, 2.2, 0.20), (0, 0, pav_yaw), mat_stone, c_pav, bevel=0.025)

    # Second distant stone stepping bridge crossing pond to far-left terraced palace stairs!
    for i in range(7):
        cp.add_box(f"FarBridge_{i}", (-4.8 - i * 1.15, 7.2 + i * 0.95, 0.26), (1.18, 1.25, 0.22), (0, 0, -40), mat_stone, c_ter, bevel=0.03)

    # 3. Hero Heavy-Timber Pavilion Columns, Bronze Bracket Plates, Coffered Rafter Ceiling & Thatch Roof!
    col_xs = (-4.6, -1.6, 1.6, 4.6)
    col_ys = (-3.6,  0.0, 3.6)
    col_h = 4.65
    for ix, cx in enumerate(col_xs):
        for iy, cy in enumerate(col_ys):
            if ix in (1, 2) and iy == 1:
                continue  # Open center listening hall!
            # Carved stone plinth
            cp.add_box(f"ColPlinth_{ix}_{iy}", to_p(cx, cy, 1.06), (0.68, 0.68, 0.32), (0, 0, pav_yaw), mat_stone, c_pav, bevel=0.045)
            # Massive square weathered timber column
            cp.add_box(f"ColPost_{ix}_{iy}", to_p(cx, cy, 0.90 + col_h * 0.5), (0.36, 0.36, col_h), (0, 0, pav_yaw), mat_wood, c_pav, bevel=0.025)
            # Patinated bronze ornamental bracket collar plates at column-beam junction (iconically Zhou!)
            cp.add_box(f"ColBronzeCap_{ix}_{iy}", to_p(cx, cy, 0.90 + col_h - 0.32), (0.44, 0.44, 0.38), (0, 0, pav_yaw), mat_bronze, c_pav, bevel=0.02)

    # Longitudinal & transverse heavy timber tie beams + bronze end plates
    for cy in col_ys:
        cp.add_box(f"PavBeamX_{cy:+.1f}", to_p(0, cy, 0.90 + col_h - 0.32), (11.2, 0.30, 0.34), (0, 0, pav_yaw), mat_wood, c_pav, bevel=0.02)
    for cx in col_xs:
        cp.add_box(f"PavBeamY_{cx:+.1f}", to_p(cx, 0, 0.90 + col_h - 0.12), (0.30, 9.0, 0.32), (0, 0, pav_yaw), mat_wood, c_pav, bevel=0.02)

    # Dense exposed ceiling rafters & thick overhanging thatch/timber roof deck
    cp.build_thick_thatch_roof("Z19_PavilionRoof", (px0, py0, 0.92), 11.4, 9.0, col_h + 0.18, col_h + 0.18,
                               pav_yaw, mat_thatch, mat_wood, c_pav, gable=True, ridge_h=2.15, eave_overhang=1.25)

    # 4. Pavilion Interior Storytelling Ritual Props: Rush Mats, 2-Tier Bell/Qing Rack, Bronze Altar Table & Braziers!
    # 5 Woven listening rush mats (草席) neatly aligned on the wet flagstones
    for i, (mx, my) in enumerate([(1.2, -1.6), (3.4, -1.6), (1.2, 0.4), (3.4, 0.4), (2.2, 2.2)]):
        cp.add_box(f"RushMat_{i}", to_p(mx, my, 0.92), (1.85, 1.05, 0.03), (0, 0, pav_yaw), mat_mat, c_prp, bevel=0.008)

    # 2-Tier Hanging Zhou Bronze Bell / Acoustic Plate Rack at rear-right of pavilion
    cp.build_zhou_bell_rack_span(
        "Z19_PavBellRack", to_p(1.4, 2.6, 0)[:2], to_p(4.4, 1.8, 0)[:2], 0.90,
        tiers=[(1.35, 7, 0.42, 0.56), (2.05, 8, 0.30, 0.38)],
        mat_wood=mat_wood, mat_bronze=mat_bronze, mat_stone=mat_stone, col=c_prp
    )

    # Low wooden ritual display bench (center-left) holding Bronze Zun wine vessel + 2 Bronze Gui/Dings
    cp.add_box("RitualBench", to_p(-2.2, -1.4, 1.24), (2.45, 0.95, 0.12), (0, 0, pav_yaw), mat_wood, c_prp, bevel=0.015)
    for lx in (-0.95, 0.95):
        for ly in (-0.34, 0.34):
            cp.add_box(f"RB_Leg_{lx:+.1f}_{ly:+.1f}", to_p(-2.2 + lx, -1.4 + ly, 1.05), (0.10, 0.10, 0.32), (0, 0, pav_yaw), mat_wood, c_prp, bevel=0.01)
    build_bronze_zun("Hero_BronzeZun", to_p(-2.2, -1.4, 1.30), 0.95, mat_bronze, c_prp)
    cp.build_hero_bronze_brazier("Altar_GuiL", to_p(-3.0, -1.4, 1.30), 0.62, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False, rot_z=pav_yaw)
    cp.build_hero_bronze_brazier("Altar_GuiR", to_p(-1.4, -1.4, 1.30), 0.56, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False, rot_z=pav_yaw)

    # Standing tall Bronze Dings & Lit Braziers with soft rising smoke wisps!
    cp.build_hero_bronze_brazier("Z19_Ding_Left",   to_p(-4.6, -1.4, 0.92), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False, rot_z=15)
    cp.build_hero_bronze_brazier("Z19_Ding_MidBack",to_p(-2.2,  2.8, 0.92), 1.08, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False, rot_z=-20)
    cp.build_hero_bronze_brazier("Z19_Brazier_FG",  to_p( 0.8, -2.5, 0.92), 0.95, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True,  rot_z=22)
    cp.build_hero_bronze_brazier("Z19_Brazier_Mid", to_p( 0.2,  1.8, 0.92), 0.78, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True,  rot_z=-12)
    cp.build_hero_bronze_brazier("Z19_Brazier_FarR",to_p( 4.6, -0.6, 0.92), 0.85, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True,  rot_z=30)

    # 5. Distant Across-the-Pond Zhou High-Terrace Citadel (Rammed Earth Terraces + Grand Stairs + 3 Solemn Halls!)
    # Far-left monumental rammed-earth palace terrace + broad stone staircase
    cp.add_box("FarBank_Wall", (-16.0, 26.0, 0.8), (48.0, 14.0, 2.2), (0, 0, 0), mat_stone, c_far, bevel=0.05)
    cp.build_rammed_earth_wall("FarPalace_Terrace", (-32.0, 23.0), (-2.0, 23.0), 1.8, 4.2, 3.2, mat_earth, None, c_far, rng, thatch_cap=False, erode_top=0.10)
    cp.add_box("FarPalace_Deck", (-17.0, 29.0, 3.8), (32.0, 14.0, 4.4), (0, 0, 0), mat_stone, c_far, bevel=0.05)
    # Grand stone staircase climbing visibly up the front face of the rammed earth terrace!
    for i in range(14):
        cp.add_box(f"FarGrandStair_{i}", (-11.5, 16.5 + i * 0.45, 0.5 + i * 0.38), (5.4, 0.56, 0.42), (0, 0, 0), mat_stone, c_far, bevel=0.02)

    # 3 Solemn Distant Zhou Royal Timber Halls across the water!
    build_distant_zhou_hall("DistantHall_Left",   (-14.5, 29.5, 5.8), 11.5, 7.2, 1.2, 12.0, mat_wood, mat_tile, mat_earth, mat_stone, c_far)
    build_distant_zhou_hall("DistantHall_Center", (  1.5, 36.0, 2.2),  9.2, 6.0, 1.0, -5.0, mat_wood, mat_tile, mat_earth, mat_stone, c_far)
    build_distant_zhou_hall("DistantHall_Right",  ( 18.5, 30.5, 2.4), 10.5, 6.8, 1.2, -18.0, mat_wood, mat_tile, mat_earth, mat_stone, c_far)

    # 6. Shoreline Rocks, Reeds, Framing Gnarled Pines & Misty Background Hills!
    for i, (k, loc, sc, rot) in enumerate([
        ("moss_rk", (-9.5, -2.5, -0.3), 1.4, (0, 0,  22)),
        ("boulder", (-6.2, -5.8, -0.2), 1.4, (0, 0,  55)),
        ("moss_rk", (-11.2, 5.5, -0.2), 2.0, (0, 0, -18)),
        ("tree1",   (-12.8, 4.2,  0.2), 1.65, (0, 0, 42)),
        ("tree2",   ( 14.8, 9.2,  0.2), 1.50, (0, 0, -35)),
    ]):
        cc0.spawn(k, f"Z19_Shore_{i}", loc, scale=sc, rot_deg=rot, col=c_nat)

    for i in range(18):
        rx = rng.uniform(-11.5, -3.5)
        ry = rng.uniform(-6.5, 5.5)
        cc0.spawn("grass", f"Z19_Reed_{i}", (rx, ry, -0.05), scale=rng.uniform(0.75, 1.25), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    cp.build_layered_mist_mountains(
        "Z19_FarMistHills", (-58.0, 58.0), (38.0, 102.0), -2.0,
        lambda x, y: (y - 38.0) * 0.28 + 4.5 * math.sin(x * 0.10) + 2.8 * math.cos(x * 0.20 + 0.8),
        mat_mtn, cc0, c_nat, rng, n_trees=36, mist_mat=mat_smoke
    )

    # 21mm Cinema Perspective Camera looking across foreground stone bridge into water pavilion & distant halls
    cam_d = bpy.data.cameras.new("Z19_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 320.0
    cam_o = bpy.data.objects.new("Z19_HeroCam", cam_d)
    cam_o.location = (-1.65, -7.85, 2.35)
    direction = Vector((0.85, 5.5, 2.55)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z19_静水听音竹木长亭.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z19_静水听音竹木长亭.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z19 v1 Cinema Still-Water Listening Pavilion rendered: {out_jpg}")


if __name__ == "__main__":
    build_z19_scene()
