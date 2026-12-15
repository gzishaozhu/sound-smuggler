# -*- coding: utf-8 -*-
"""
P02 漕溪西岸水滩潜行道 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图烟雨漕溪西岸水滩潜行小道：
- 左侧平静泛涟漪的灰绿漕溪河面：3 艘古朴平底木舟（前景木舟以麻绳系于湿木桩）、小木栈道与岸边茂密芦苇丛；
- 中轴泥泞湿润的水滩潜行土石小道（青苔粗块石驳岸、水洼泥地、石阶与远去巡游劳工剪影）；
- 右侧阶梯状【干砌苔石基座 + 风化收分夯土护坡】；
- 右前景茅草木柱水滩敞棚（棚下青铜鼎冒出缕缕青烟、木案、编织渔筐与陶罐），上方高台再建一座茅草凉亭与夯土民居，
  远景雾霭苍翠林岸！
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


def build_flat_skiff(name, loc, length, rot_z_deg, mat_wood, col):
    """Detailed open flat-bottom wooden river skiff with interior ribs & thwart benches."""
    lx, ly, lz = loc
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    bm = bmesh.new()
    n = 10
    hw = length * 0.21
    hd = 0.44
    rings = []
    for i in range(n + 1):
        t = -1.0 + 2.0 * i / n
        w_f = max(0.18, 1.0 - (t ** 2) * 0.80)
        rocker = 0.22 * (t ** 2)
        x = t * length * 0.5
        rings.append([
            bm.verts.new((x, -hw * w_f, hd + rocker)),
            bm.verts.new((x, -hw * 0.72 * w_f, rocker)),
            bm.verts.new((x,  hw * 0.72 * w_f, rocker)),
            bm.verts.new((x,  hw * w_f, hd + rocker)),
        ])
    for i in range(n):
        for k in range(3):
            bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][k + 1], rings[i][k + 1]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.055)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (0, 0, rz)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_wood)
    col.objects.link(o)
    for tx in (-length * 0.26, 0.0, length * 0.26):
        cp.add_box(f"{name}_Thw_{tx:+.1f}", to_w(tx, 0, 0.34), (0.30, hw * 1.65, 0.05), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)


def build_p02_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10201)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=34.0, sun_azim=-34.0, sun_energy=1.35, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=14.0, mist_depth=68.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.52, exposure=0.04)

    c_riv = cp.make_col("P02_River_Towpath")
    c_str = cp.make_col("P02_Embank_Shelters")
    c_prp = cp.make_col("P02_Boats_Baskets_Ding")
    c_nat = cp.make_col("P02_Reeds_Trees_CC0")
    c_cam = cp.make_col("P02_Camera")

    # World-Space BOX PBR Materials
    mat_mud    = cp.make_box_pbr_mat("P02_TowpathMud",  "stony_dirt_path", scale=0.44, sat=0.72, val=0.48, rough_bias=0.04, bump_str=0.80, wet_puddle=0.28, moss_tint=0.38, ao_strength=0.70)
    mat_stone  = cp.make_box_pbr_mat("P02_BankBoulders","mossy_stone_wall", scale=0.42, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.45, ao_strength=0.72, disp_scale=0.035)
    mat_earth  = cp.make_hero_rammed_earth_mat("P02_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("P02_WeatheredWd", "bark_brown_02", scale=0.56, sat=0.46, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("P02_ShaggyThatch","reed_roof_04", scale=0.54, sat=0.70, val=0.48, rough_bias=0.16, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_rope   = cp.make_box_pbr_mat("P02_HempRope",    "reed_roof_04", scale=1.50, sat=0.72, val=0.86, rough_bias=0.18, bump_str=0.40)
    mat_bronze = cp.make_sculpted_bronze_mat("P02_PatinaBronze")
    mat_jar    = cp.make_box_pbr_mat("P02_Stoneware",   "clay_plaster", scale=0.85, sat=0.65, val=0.28, hue=0.48, rough_bias=-0.20, bump_str=0.28)
    mat_riv_b  = cp.make_box_pbr_mat("P02_RiverBed",    "brown_mud_02", scale=0.26, sat=0.48, val=0.20, rough_bias=0.12, bump_str=0.40)
    mat_water  = cp.make_clear_shallow_water_mat("P02_CanalWater", ripple_center=None, ripple_amp=0.055)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P02")

    cc0 = cp.CC0Library()

    # 1. Left Misty Canal Water + Center Muddy Stone-Curbed Towpath + Right Stepped Rammed-Earth Embankment!
    cp.add_box("RiverBed", (-12.0, 20.0, -1.2), (48.0, 96.0, 0.4), (0, 0, 0), mat_riv_b, c_riv, bevel=0.0)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=48, y_segments=64, size=1.0)
    bmesh.ops.scale(bm_w, vec=(24.0, 48.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("P02_CanalWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("P02_CanalWater", mw)
    ow.location = (-12.0, 20.0, 0.0)
    ow.data.materials.append(mat_water)
    c_riv.objects.link(ow)

    # Towpath terrain & upper terrace ground on right (X > -1.0)
    cp.add_box("TowpathGround", ( 7.5, 18.0, 0.08), (18.5, 86.0, 0.85), (0, 0, 0), mat_mud, c_riv, bevel=0.08)
    cp.add_box("FarLeftBank",   (-22.0, 26.0, 0.35), (14.0, 76.0, 1.30), (0, 0, 0), mat_mud, c_riv, bevel=0.12)
    # Chunky irregular mossy stepping boulders curbing the water edge along the towpath!
    for i in range(24):
        by = -6.5 + i * 1.15
        bx = -1.6 + 0.45 * math.sin(by * 0.25)
        b = cp.add_box(f"EdgeBoulder_{i}", (bx, by, 0.32), (0.85 * rng.uniform(0.8, 1.3), 0.95, 0.72),
                       (0, 0, rng.uniform(-18, 18)), mat_stone, c_riv, bevel=0.08)
        cp.apply_weathering(b, strength=0.055, subdiv=1, tex_name=f"P02_EB_{i}", scale=0.40)

    # Stepped right-side stone base + battered rammed-earth terrace embankment!
    cp.add_box("UpperRightDeck", (9.5, 14.0, 1.35), (12.0, 42.0, 2.70), (0, 0, 0), mat_mud, c_str, bevel=0.06)
    cp.build_cyclopean_wall("EmbankStone_1", (3.6, -2.0), (3.6, 22.0), 0.35, 0.95, 0.85, mat_stone, c_str, rng, course_h=0.28, block_w=0.65)
    cp.build_rammed_earth_wall("EmbankEarth_1", (3.8, -2.0), (3.8, 22.0), 1.25, 1.55, 1.05, mat_earth, None, c_str, rng, thatch_cap=False, erode_top=0.12)

    # 2. Foreground-Right Thatched River Shelter + Upper Terrace Thatched Pavilion & Cottage!
    cp.build_zhou_timber_shed("FG_RiverShelter", (4.2, -1.8, 0.48), 4.6, 3.4, 2.55, 2.15, -82.0,
                              mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=2)
    cp.build_zhou_timber_shed("UpperPavilion",   (5.6, 13.5, 2.70), 5.8, 4.2, 2.65, 2.65, -86.0,
                              mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=3, gable=True, ridge_h=1.35)
    cp.build_zhou_timber_shed("UpperCottage",    (7.6,  1.8, 2.70), 5.6, 4.0, 2.65, 2.65, -82.0,
                              mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=3, gable=True, ridge_h=1.40)
    cp.add_box("UpperCottageWall", (7.6, 1.8, 3.85), (4.6, 3.4, 2.25), (0, 0, -82), mat_earth, c_str, bevel=0.04)

    # 3. Left River Skiffs, Mooring Posts with Sagging Hemp Ropes, Wooden Pier & Fishing Props!
    build_flat_skiff("Skiff_FG",   (-4.4, -3.6, -0.04), 4.4, -32.0, mat_wood, c_prp)
    build_flat_skiff("Skiff_Mid1", (-5.2,  6.2, -0.04), 4.6, -12.0, mat_wood, c_prp)
    build_flat_skiff("Skiff_Mid2", (-5.8,  8.5, -0.04), 4.2, -16.0, mat_wood, c_prp)
    build_flat_skiff("Skiff_Far",  (-6.2, 14.2, -0.04), 3.8, -10.0, mat_wood, c_prp)
    # Mooring posts & catenary hemp rope tying foreground skiff
    cp.add_cyl("MoorPost1", (-2.6, -5.2, -0.5), (-2.6, -5.2, 0.85), 0.085, 0.08, mat_wood, c_prp, 7)
    cp.add_cyl("MoorPost2", (-3.8, -1.6, -0.5), (-3.8, -1.6, 1.05), 0.085, 0.08, mat_wood, c_prp, 7)
    cp.add_cyl("MoorRope1", (-2.6, -5.2, 0.70), (-3.4, -4.4, 0.36), 0.018, 0.018, mat_rope, c_prp, 5)
    cp.add_cyl("MoorRope2", (-3.8, -1.6, 0.85), (-2.2, -1.4, 0.65), 0.018, 0.018, mat_rope, c_prp, 5)
    # Small wooden plank pier mid-left
    cp.add_box("SmallPierDeck", (-2.8, 4.8, 0.55), (2.6, 2.2, 0.14), (0, 0, -4), mat_wood, c_prp, bevel=0.015)
    for sx in (-1.1, 1.1):
        for sy in (-0.9, 0.9):
            cp.add_cyl(f"PierP_{sx:+.1f}_{sy:+.1f}", (-2.8 + sx, 4.8 + sy, -1.0), (-2.8 + sx, 4.8 + sy, 0.85), 0.075, 0.07, mat_wood, c_prp, 6)

    # Foreground Shelter Smoking Bronze Ding, Worktable, Woven Baskets & Stoneware Jars!
    cp.build_hero_bronze_brazier("P02_ShelterDing", (3.65, -2.55, 0.48), 1.02, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)
    cp.add_box("ShelterTable", (5.4, -2.2, 1.24), (1.8, 0.82, 0.09), (0, 0, -82), mat_wood, c_prp, bevel=0.015)
    for i, bl in enumerate([(4.6, -4.2, 0.48), (2.8, -0.4, 0.48), (1.8, 5.2, 0.48)]):
        cp.build_woven_basket(f"P02_Basket_{i}", bl, 0.36, 0.46, mat_thatch, None, c_prp, filled=False)
    for i, jl in enumerate([(4.2, -3.5, 0.48), (4.4, -1.4, 0.48), (1.2, 8.2, 0.48)]):
        cc0.spawn("vase", f"P02_Jar_{i}", jl, scale=1.95, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_jar)

    # 4. Lush Marsh Reeds Along Both Water Banks + Misty Riverside Trees!
    for i in range(65):
        rx = rng.uniform(-6.2, -1.4) if i < 35 else rng.uniform(-16.5, -10.5)
        ry = rng.uniform(-6.8, 36.0)
        cc0.spawn("grass", f"P02_Reed_{i}", (rx, ry, 0.02), scale=rng.uniform(1.4, 2.8), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i, (tk, tl, ts) in enumerate([
        ("tree1", (-16.5,  8.5, 0.6), 1.85), ("tree2", (-14.5, 22.0, 0.6), 1.95),
        ("tree1", (-11.5, 16.0, 0.4), 1.65), ("tree2", ( -7.5, 32.0, 0.4), 2.15),
        ("tree1", (  2.5, 24.5, 1.2), 1.85), ("tree2", (  9.5, 20.5, 2.4), 1.75),
        ("tree1", ( -8.5, 38.0, 0.6), 2.25), ("tree2", (  6.5, 36.0, 1.5), 2.05),
        ("tree1", ( -2.5, 42.0, 0.6), 2.35), ("tree2", (-16.5, 36.0, 0.6), 2.25),
    ]):
        cc0.spawn(tk, f"P02_Tree_{i}", tl, scale=ts, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 22.5mm Intimate Misty Riverside Towpath Camera
    cam_d = bpy.data.cameras.new("P02_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("P02_HeroCam", cam_d)
    cam_o.location = (0.35, -8.85, 2.45)
    direction = Vector((-1.15, 10.5, 1.65)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P02_漕溪西岸水滩潜行道.jpg")
    out_blend = os.path.join(ZONES_DIR, "P02_漕溪西岸水滩潜行道.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P02 v1 Cinema West Bank Stealth Towpath rendered: {out_jpg}")


if __name__ == "__main__":
    build_p02_scene()
