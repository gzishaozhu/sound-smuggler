# -*- coding: utf-8 -*-
"""
P13 浅水庭通听音长亭木栈 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图烟雨静池木栈桥与悬钟听音长亭：
- 前景由右下斜跨翠绿静水池塘的【古朴圆木桩横板木栈桥】（双侧粗木栏杆、略拱桥身、水面倒影与岸边苔岩芦苇）；
- 池畔高筑青苔块石台基与石阶的五开间【灰瓦重木听音长亭】
  （低矮收分夯土半墙、青铜柱头饰板、敞廊悬吊 4 枚绿锈周代青铜甬钟与 3 枚 L 形石编磬！）；
- 右后池岸陡峭青苔石灰岩洞窟石阶与苍翠烟雨松竹山林，左侧瓦顶夯土院墙与古松探枝！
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


def build_wooden_footbridge(name, p_start, p_end, width, mat_wood, col):
    """Rustic slightly-arched Zhou timber plank footbridge on submerged timber piles with sturdy posts & rails."""
    v1, v2 = Vector(p_start), Vector(p_end)
    dv = v2 - v1
    L = dv.length
    yaw = math.degrees(math.atan2(dv.y, dv.x))
    ux, uy = dv.x / L, dv.y / L
    nx, ny = -uy, ux

    def bz(t):
        return v1.z + (v2.z - v1.z) * t + 0.28 * math.sin(math.pi * t)

    # 24 individual weathered wooden deck planks
    n_p = 24
    for i in range(n_p):
        t = (i + 0.5) / n_p
        px, py, pz = v1.x + dv.x * t, v1.y + dv.y * t, bz(t)
        cp.add_box(f"{name}_Plk_{i}", (px, py, pz), (L / n_p * 0.90, width, 0.08), (0, 0, yaw), mat_wood, col, bevel=0.01)

    # 5 pairs of timber bridge piles + handrail posts + double side railings!
    for k in range(5):
        t = k / 4.0
        px, py, pz = v1.x + dv.x * t, v1.y + dv.y * t, bz(t)
        for sgn in (-1, 1):
            ox, oy = nx * sgn * (width * 0.46), ny * sgn * (width * 0.46)
            cp.add_cyl(f"{name}_Pile_{k}_{sgn}", (px + ox, py + oy, -1.2), (px + ox, py + oy, pz + 0.88), 0.088, 0.082, mat_wood, col, 8)
        if k > 0:
            tp = (k - 1) / 4.0
            qx, qy, qz = v1.x + dv.x * tp, v1.y + dv.y * tp, bz(tp)
            for sgn in (-1, 1):
                ox, oy = nx * sgn * (width * 0.46), ny * sgn * (width * 0.46)
                for rz_h in (0.42, 0.78):
                    cp.add_cyl(f"{name}_Rail_{k}_{sgn}_{rz_h:.1f}", (qx + ox, qy + oy, qz + rz_h),
                               (px + ox, py + oy, pz + rz_h), 0.048, 0.048, mat_wood, col, 6)


def build_p13_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11301)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.45, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=78.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.46, exposure=0.04)

    c_pnd = cp.make_col("P13_Pond_Bridge")
    c_pav = cp.make_col("P13_ListeningPavilion")
    c_nat = cp.make_col("P13_Grotto_Pines_CC0")
    c_cam = cp.make_col("P13_Camera")

    # World-Space BOX PBR Materials
    mat_stone  = cp.make_box_pbr_mat("P13_PondStone",    "mossy_stone_wall", scale=0.44, sat=0.46, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.42, ao_strength=0.72, disp_scale=0.035)
    mat_cliff  = cp.make_box_pbr_mat("P13_GrottoRock",   "cliff_side", scale=0.22, sat=0.38, val=0.62, rough_bias=0.05, bump_str=0.88, moss_tint=0.48, ao_strength=0.72, disp_scale=0.055)
    mat_earth  = cp.make_hero_rammed_earth_mat("P13_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_dirt   = cp.make_box_pbr_mat("P13_PondBank",     "stony_dirt_path", scale=0.42, sat=0.58, val=0.48, rough_bias=0.06, bump_str=0.80, moss_tint=0.45, ao_strength=0.70)
    mat_wood   = cp.make_box_pbr_mat("P13_WeatheredWd",  "bark_brown_02", scale=0.56, sat=0.44, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_tile   = cp.make_box_pbr_mat("P13_PavTile",      "clay_roof_tiles_02", scale=0.44, sat=0.18, val=0.44, rough_bias=0.04, bump_str=0.46)
    mat_bronze = cp.make_sculpted_bronze_mat("P13_PatinaBronze")
    mat_qing   = cp.make_box_pbr_mat("P13_LimestoneQ",   "lichen_rock", scale=0.68, sat=0.28, val=0.92, rough_bias=0.0, bump_str=0.35)
    mat_mtn    = cp.make_box_pbr_mat("P13_MistHills",    "mud_forest", scale=0.14, sat=0.55, val=0.44, hue=0.55, rough_bias=0.18, bump_str=0.50, moss_tint=0.76, ao_strength=0.48)
    mat_water  = cp.make_clear_shallow_water_mat("P13_PondWater", ripple_center=None, ripple_amp=0.055)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P13")

    cc0 = cp.CC0Library()

    # 1. Tranquil Mirror Pond + Foreground Bank + Hero Planked Wooden Footbridge!
    cp.add_box("PondBed", (0.0, 8.0, -1.05), (68.0, 60.0, 0.40), (0, 0, 0), mat_dirt, c_pnd, bevel=0.0)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=48, y_segments=44, size=1.0)
    bmesh.ops.scale(bm_w, vec=(32.0, 28.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("P13_PondWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("P13_PondWater", mw)
    ow.location = (0.0, 8.0, 0.0)
    ow.data.materials.append(mat_water)
    c_pnd.objects.link(ow)

    # Foreground right arrival shore & left island shore hosting the Listening Hall
    cp.add_box("FG_ShoreR", ( 3.2, -6.4, 0.12), (9.5, 5.2, 0.95), (0, 0, -16), mat_dirt, c_pnd, bevel=0.12)
    cp.add_box("HallIsland", (-3.8, 7.2, 0.25), (16.5, 11.2, 1.15), (0, 0, -14), mat_stone, c_pav, bevel=0.08)
    # HERO Wooden Plank Footbridge crossing diagonally from foreground-right to left-center shore!
    build_wooden_footbridge("P13_HeroPlankBridge", (2.6, -4.6, 0.56), (-4.6, -0.4, 0.62), 2.35, mat_wood, c_pnd)

    # 2. HERO 5-Bay Open Grey-Tile Zhou Listening Hall with Hanging Bronze Bells & Limestone Qing Chimes!
    hyaw = -14.0
    rz = math.radians(hyaw)
    ca, sa = math.cos(rz), math.sin(rz)
    hx, hy, hz = -1.8, 5.8, 0.85

    def to_h(x, y, z):
        return (hx + x * ca - y * sa, hy + x * sa + y * ca, hz + z)

    cp.add_box("HallBasePlinth", (hx, hy, hz - 0.12), (11.6, 5.8, 0.82), (0, 0, hyaw), mat_stone, c_pav, bevel=0.05)
    # Broad front stone steps descending from Hall deck to lakeside flagstones
    for i in range(4):
        cp.add_box(f"HallStair_{i}", to_h(0.8, -3.2 - i * 0.34, 0.14 - i * 0.18), (3.6, 0.38, 0.20), (0, 0, hyaw), mat_stone, c_pav, bevel=0.02)
    # Low battered rammed-earth parapet walls between timber columns + stone coping caps!
    for seg_x, seg_w in ((-3.4, 3.6), (3.8, 2.4)):
        cp.add_box(f"LowEarthPar_{seg_x:+.1f}", to_h(seg_x, -2.4, 0.68), (seg_w, 0.45, 0.96), (0, 0, hyaw), mat_earth, c_pav, bevel=0.03)
        cp.add_box(f"LowEarthCap_{seg_x:+.1f}", to_h(seg_x, -2.4, 1.18), (seg_w + 0.1, 0.54, 0.14), (0, 0, hyaw), mat_stone, c_pav, bevel=0.02)

    # 5-bay heavy dark timber columns with patinated bronze capital plates + grey-tile gable roof!
    cp.build_zhou_timber_shed("P13_ListeningHall", (hx, hy, hz + 0.25), 11.2, 5.2, 3.35, 3.35, hyaw,
                              mat_wood, mat_tile, mat_stone, c_pav, n_cols_x=6, gable=True, ridge_h=1.95)
    # Hang 4 patinated bronze Yongzhong bells & 3 pale limestone Qing chimes clearly visible under front eaves!
    for k, bx in enumerate((-3.2, -2.4, -1.6, -0.8)):
        cp.build_yongzhong_bell(f"PavBell_{k}", to_h(bx, -2.15, 3.32), 0.58 + k * 0.04, hyaw, mat_bronze, mat_wood, c_pav, hang_h=0.35)
    for k, qx in enumerate((2.6, 3.4, 4.2)):
        cp.build_zhou_qing_stone(f"PavQing_{k}", to_h(qx, -2.15, 2.68), 0.56, hyaw + 18, mat_qing, c_pav, thick=0.08)

    # Left garden tile-capped rammed-earth wall extending behind pavilion
    cp.build_rammed_earth_wall("LeftGardenWall", (-15.0, 5.2), (-7.8, 5.2), 0.4, 2.25, 0.65, mat_earth, None, c_pav, rng, thatch_cap=False, erode_top=0.02)
    cp.add_box("LeftGardenCap", (-11.4, 5.2, 2.75), (7.4, 0.92, 0.24), (0, 0, 0), mat_tile, c_pav, bevel=0.03)

    # 3. Right Lakeside Mossy Limestone Cave Grotto + Framing Pines, Reeds & Misty Forest Hills!
    for i, (k, loc, sc, rot) in enumerate([
        ("moss_rk", ( 9.5, 11.5, 1.8), 2.8, (0, 0, -28)),
        ("moss_rk", (13.2, 10.2, 2.4), 3.0, (0, 0, -45)),
        ("boulder", (-6.2, -1.8, 0.1), 1.3, (0, 0,  25)),
        ("boulder", ( 4.8,  2.8, 0.0), 1.1, (0, 0, -35)),
        ("boulder", ( 5.2, -4.8, 0.1), 1.2, (0, 0,  40)),
        ("tree1",   (-9.5,  1.5, 0.4), 1.95, (0, 0, 32)),
        ("tree2",   ( 1.2, 13.5, 0.8), 1.85, (0, 0, -45)),
        ("tree1",   ( 7.8,  8.2, 0.6), 1.95, (0, 0, 115)),
        ("tree2",   (12.2,  3.5, 0.6), 1.85, (0, 0, -68)),
    ]):
        cc0.spawn(k, f"P13_Nat_{i}", loc, scale=sc, rot_deg=rot, col=c_nat,
                  mat_override=(mat_cliff if k == "moss_rk" else None))
    for i in range(24):
        cc0.spawn(rng.choice(["grass", "fern"]), f"P13_Reed_{i}",
                  (rng.uniform(-7.5, 7.5), rng.uniform(-5.5, 4.5), 0.05),
                  scale=rng.uniform(0.85, 1.55), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    cp.build_layered_mist_mountains(
        "P13_MistHills", (-44.0, 44.0), (18.0, 78.0), -1.0,
        lambda x, y: (y - 18.0) * 0.28 + 3.8 * math.sin(x * 0.12) + 2.4 * math.cos(x * 0.22),
        mat_mtn, cc0, c_nat, rng, n_trees=30, mist_mat=mat_smoke
    )

    # 22.5mm Serene Lakeside Bridge & Pavilion Camera
    cam_d = bpy.data.cameras.new("P13_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("P13_HeroCam", cam_d)
    cam_o.location = (1.85, -8.85, 2.25)
    direction = Vector((-1.25, 5.5, 2.15)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P13_浅水庭通听音长亭木栈.jpg")
    out_blend = os.path.join(ZONES_DIR, "P13_浅水庭通听音长亭木栈.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P13 v1 Cinema Pond Plank Bridge & Listening Pavilion rendered: {out_jpg}")


if __name__ == "__main__":
    build_p13_scene()
