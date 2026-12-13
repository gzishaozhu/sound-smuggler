# -*- coding: utf-8 -*-
"""
P08 范坑东出大校场阔门 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图雄浑壮阔的夯土城墙巨石拱门与门外演武校场：
- 视觉核心焦点：横贯画面的高耸【水平夯层收分夯土大城墙】（带干砌块石墙脚、墙面垂直木拉筋与穿墙方木头、
  墙顶木栏杆与小岗亭），正中贯穿一座宏伟厚重的【辐射状巨石拱券阔门】
  （拱脚两侧镶嵌绿锈青铜饕餮回纹门枢护板 + 重木铆钉门扉敞开贴壁！）；
- 门内铸坊前景：左右两座冒出袅袅青烟的黏土熔铜小炉、炭火渣堆、粗木三角吊架、陶范坩埚群、石阶与工匠木棚；
- 透过阳光朗照的巨石拱洞远望门外：开阔黄土演武大校场、一排操练中的周代持戈甲士方阵、旌旗与远景茅草兵营！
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


def build_p08_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10801)

    cp.setup_overcast_hdri_world(scene, strength=1.52, rot_deg=114.0, sun_elev=32.0, sun_azim=122.0, sun_energy=2.25)
    cp.setup_cinema_render(scene, samples=128, mist_start=28.0, mist_depth=125.0,
                           mist_color=(0.82, 0.83, 0.80), mist_strength=0.30, exposure=0.02)

    c_wal = cp.make_col("P08_ArchWall_Portal")
    c_fnd = cp.make_col("P08_ForegroundFoundry")
    c_plz = cp.make_col("P08_DistantParadeGround")
    c_nat = cp.make_col("P08_Trees_Props_CC0")
    c_cam = cp.make_col("P08_Camera")

    # World-Space BOX PBR Materials
    mat_dirt   = cp.make_box_pbr_mat("P08_PlazaDirt",    "brown_mud_rocks_01", scale=0.38, sat=0.64, val=0.72, rough_bias=0.04, bump_str=0.52, wet_puddle=0.22)
    mat_earth  = cp.make_box_pbr_mat("P08_RampartEarth", "sandstone_cracks", scale=0.26, sat=0.76, val=0.72, rough_bias=0.12, bump_str=0.62)
    mat_stone  = cp.make_box_pbr_mat("P08_ArchVoussoir", "lichen_rock", scale=0.40, sat=0.34, val=0.84, rough_bias=0.04, bump_str=0.60, moss_tint=0.28)
    mat_wall_s = cp.make_box_pbr_mat("P08_BaseStone",    "mossy_stone_wall", scale=0.44, sat=0.42, val=0.78, rough_bias=0.02, bump_str=0.58, moss_tint=0.26)
    mat_wood   = cp.make_box_pbr_mat("P08_DarkTimber",   "rough_wood", scale=0.54, sat=0.44, val=0.30, rough_bias=0.06, bump_str=0.48)
    mat_thatch = cp.make_box_pbr_mat("P08_BarracksTh",   "reed_roof_04", scale=0.50, sat=0.68, val=0.78, rough_bias=0.16, bump_str=0.65)
    mat_bronze = cp.make_box_pbr_mat("P08_ReliefBronze", "green_metal_rust", scale=0.74, sat=0.70, val=0.46, metallic=0.76, rough_bias=-0.16, bump_str=0.38)
    mat_clay   = cp.make_box_pbr_mat("P08_ClayCrucible", "clay_plaster", scale=0.85, sat=0.66, val=0.42, hue=0.48, rough_bias=0.10, bump_str=0.38)
    mat_armor  = cp.make_box_pbr_mat("P08_TroopArmor",   "rust_coarse_01", scale=1.20, sat=0.48, val=0.28, rough_bias=0.04, bump_str=0.32)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P08")

    cc0 = cp.CC0Library()

    # 1. Continuous Ground Spanning Foundry Forecourt (Y < 3) Through Wide Archway Out to Bright Parade Ground (Y > 7)!
    cp.add_box("GroundAll", (0.0, 14.0, -0.35), (84.0, 80.0, 0.70), (0, 0, 0), mat_dirt, c_wal, bevel=0.0)

    # 2. HERO CENTERPIECE: Towering Horizontal-Strata Rammed-Earth Wall Pierced by a Monumental Stone-Voussoir Arch Portal!
    wy = 4.6
    arch_r = 3.15
    arch_cz = 2.65
    wall_h = 8.45
    wall_d = 3.85

    # Left & Right wall flanking masses (leaving arch opening X in [-3.15, +3.15] completely clear!)
    cp.build_cyclopean_wall("WallBase_L", (-22.0, wy - 1.8), (-3.2, wy - 1.8), 0.0, 2.15, 1.45, mat_wall_s, c_wal, rng, course_h=0.38, block_w=0.75)
    cp.build_cyclopean_wall("WallBase_R", (  3.2, wy - 1.8), (22.0, wy - 1.8), 0.0, 2.15, 1.45, mat_wall_s, c_wal, rng, course_h=0.38, block_w=0.75)
    cp.build_rammed_earth_wall("WallEarth_L", (-22.0, wy), (-3.3, wy), 0.0, wall_h, wall_d, mat_earth, None, c_wal, rng, thatch_cap=False, erode_top=0.14)
    cp.build_rammed_earth_wall("WallEarth_R", (  3.3, wy), (22.0, wy), 0.0, wall_h, wall_d, mat_earth, None, c_wal, rng, thatch_cap=False, erode_top=0.14)
    # Upper rammed-earth spandrel wall spanning ABOVE the stone arch crown (Z = 5.6..8.45m)!
    for sx in [-2.6, -1.6, -0.6, 0.4, 1.4, 2.4]:
        arch_top_z = arch_cz + math.sqrt(max(0.0, (arch_r + 0.35) ** 2 - sx ** 2))
        h_sp = max(0.8, wall_h - arch_top_z)
        cp.add_box(f"ArchSpandrel_{sx:+.1f}", (sx, wy, arch_top_z + h_sp * 0.5), (1.08, wall_d * 0.88, h_sp), (0, 0, 0), mat_earth, c_wal, bevel=0.05)

    # Radial Cyclopean Stone Voussoir Arch Ring & Tunnel Vault (15 massive wedge stones!)
    n_v = 15
    for i in range(n_v):
        a = math.pi * (i + 0.5) / n_v  # 0 (right) .. pi (left)
        vx = math.cos(a) * (arch_r + 0.42)
        vz = arch_cz + math.sin(a) * (arch_r + 0.42)
        rot_y = math.degrees(a - math.pi * 0.5)
        v_blk = cp.add_box(f"ArchVoussoir_{i}", (vx, wy, vz), (0.82, wall_d + 0.25, 0.92), (0, rot_y, 0), mat_stone, c_wal, bevel=0.05)
        cp.apply_weathering(v_blk, strength=0.038, subdiv=1, tex_name=f"P08_AV_{i}", scale=0.40)

    # Massive vertical stone arch jamb piers + Embossed Patinated Bronze Hinge Relief Plates on both sides!
    for side in (-1, 1):
        cp.add_box(f"ArchJamb_{side}", (side * (arch_r + 0.45), wy, arch_cz * 0.5), (1.15, wall_d + 0.18, arch_cz + 0.2), (0, 0, 0), mat_stone, c_wal, bevel=0.05)
        # Twin ornate bronze relief brackets bolted onto arch piers!
        for bz in (0.95, 1.95):
            cp.add_box(f"ArchBronzePlate_{side}_{bz:.1f}", (side * (arch_r + 0.48), wy - wall_d * 0.5 - 0.12, bz), (1.18, 0.14, 0.42), (0, 0, 0), mat_bronze, c_wal, bevel=0.02)
        # Open timber door leaf folded back inside the stone tunnel vault
        cp.add_box(f"OpenDoorLeaf_{side}", (side * (arch_r - 0.12), wy, 1.65), (0.18, 2.25, 3.15), (0, 0, 0), mat_wood, c_wal, bevel=0.015)

    # Vertical timber wall-tie anchors, protruding beam ends, wall-top railings & small watch-shelters along crest!
    for tx in (-8.5, -5.6, 5.6, 8.8):
        cp.add_box(f"WallTieV_{tx:+.1f}", (tx, wy - wall_d * 0.44, 6.2), (0.28, 0.24, 2.25), (0, 0, 0), mat_wood, c_wal, bevel=0.015)
    for tx in range(-12, 13, 3):
        if abs(tx) < 4:
            continue
        cp.add_box(f"WallBeamEnd_{tx}", (tx, wy - wall_d * 0.48, 6.65), (0.24, 0.55, 0.24), (0, 0, 0), mat_wood, c_wal, bevel=0.015)
    # Wall crest parapet posts & rails + 2 small timber sentry roof hoods!
    for px in range(-12, 13, 2):
        cp.add_cyl(f"CrestPost_{px}", (px, wy - 1.4, wall_h - 0.2), (px, wy - 1.4, wall_h + 1.15), 0.08, 0.075, mat_wood, c_wal, 6)
    cp.add_box("CrestRail", (0.0, wy - 1.4, wall_h + 0.92), (24.0, 0.12, 0.12), (0, 0, 0), mat_wood, c_wal, bevel=0.01)
    for sx in (-8.8, -5.2):
        cp.build_thick_thatch_roof(f"CrestHood_{sx:+.1f}", (sx, wy - 0.6, wall_h + 0.8), 2.4, 1.8, 0.2, 0.2, 0.0, mat_wood, mat_wood, c_wal, gable=True, ridge_h=0.55, eave_overhang=0.2)

    # 3. Foreground Foundry Side Props: Twin Smoking Clay Kilns, Timber Tripod Hoist, Crucibles, Sheds & Stairs!
    for idx, (kx, ky) in enumerate([(-4.6, -0.6), (3.8, -1.2)]):
        cp.add_cyl(f"FG_ClayKiln_{idx}", (kx, ky, 0.0), (kx, ky, 1.45), 0.88, 0.52, mat_clay, c_fnd, 14)
        cp.build_hero_bronze_brazier(f"FG_KilnSmoke_{idx}", (kx, ky, 0.72), 0.55, mat_clay, mat_char, mat_flame, mat_smoke, c_fnd, rng, lit=True, smoke=True)
    # Foreground-left wooden tripod crucible crane & bronze pot
    cp.add_cyl("HoistL", (-6.2, -1.2, 0.0), (-5.4, -0.8, 2.65), 0.07, 0.06, mat_wood, c_fnd, 6)
    cp.add_cyl("HoistR", (-4.8, -1.8, 0.0), (-5.4, -0.8, 2.65), 0.07, 0.06, mat_wood, c_fnd, 6)
    cp.add_cyl("HoistB", (-5.4,  0.2, 0.0), (-5.4, -0.8, 2.65), 0.07, 0.06, mat_wood, c_fnd, 6)
    # Terracotta crucibles & bronze melting vessels scattered on both sides of gate approach!
    for i, (cx, cy, cs) in enumerate([
        (-7.4, -2.2, 1.8), (-6.4, -2.5, 1.6), (-3.4, -0.4, 1.5), (-2.8, -0.2, 1.4),
        ( 4.6, -0.8, 1.7), ( 5.2, -1.4, 1.8), ( 5.4, -2.6, 1.9), ( 2.4, -1.8, 1.5),
    ]):
        cc0.spawn("vase", f"P08_Crucible_{i}", (cx, cy, 0.0), scale=cs, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_clay)
    # Left & Right foreground timber lean-to foundry sheds + side stone steps
    cp.build_zhou_timber_shed("FG_LeftLean",  (-8.6, 1.2, 1.2), 4.2, 3.2, 2.4, 2.0, 0.0, mat_wood, mat_wood, mat_stone, c_fnd, n_cols_x=2)
    cp.build_zhou_timber_shed("FG_RightLean", ( 8.8, 0.6, 1.0), 4.2, 3.0, 2.4, 2.0, 0.0, mat_wood, mat_wood, mat_stone, c_fnd, n_cols_x=2)

    # 4. SUNLIT PARADE PLAZA FRAMED THROUGH THE STONE ARCHWAY: Drilling Zhou Troops, Banners & Distant Barracks!
    # Row of 10 armored Zhou halberd soldiers drilling in formation visible straight through the arch!
    for i in range(9):
        tx = -2.4 + i * 0.65
        ty = 16.5 + (i % 2) * 1.4
        cp.add_cyl(f"TroopBody_{i}", (tx, ty, 0.0), (tx, ty, 1.55), 0.18, 0.15, mat_armor, c_plz, 7)
        cp.add_cyl(f"TroopHead_{i}", (tx, ty, 1.55), (tx, ty, 1.82), 0.10, 0.08, mat_bronze, c_plz, 7)
        cp.add_cyl(f"TroopSpear_{i}",(tx - 0.3, ty, 1.25), (tx + 0.9, ty - 0.4, 1.65), 0.018, 0.015, mat_wood, c_plz, 5)
    # Distant thatched military barracks enclosing the sunlit parade courtyard + tall banners & trees!
    for idx, (bx, by, bw) in enumerate([(-6.5, 28.0, 8.5), (1.8, 29.5, 9.2), (9.8, 28.5, 8.2)]):
        cp.add_box(f"BarBody_{idx}", (bx, by, 1.6), (bw, 4.8, 3.2), (0, 0, 0), mat_earth, c_plz, bevel=0.03)
        cp.build_thick_thatch_roof(f"BarRoof_{idx}", (bx, by, 0.0), bw + 0.4, 5.0, 3.1, 3.1, 0.0, mat_thatch, mat_wood, c_plz, gable=True, ridge_h=1.45)
    for bx in (-1.2, -0.2, 0.8):
        cp.add_cyl(f"ParBannerP_{bx:+.1f}", (bx, 22.0, 0.0), (bx, 22.0, 5.2), 0.04, 0.03, mat_wood, c_plz, 6)
        cp.add_box(f"ParBannerC_{bx:+.1f}", (bx, 21.95, 4.35), (0.68, 0.02, 1.35), (0, 0, 0), mat_clay, c_plz, bevel=0.005)
    cc0.spawn("tree1", "P08_FarTree1", (-4.2, 34.0, 0.0), scale=1.8, rot_deg=(0, 0, 20), col=c_nat)
    cc0.spawn("tree2", "P08_FarTree2", ( 6.5, 35.0, 0.0), scale=1.7, rot_deg=(0, 0, -40), col=c_nat)

    # 22.5mm Dramatic Low-Angle Portal Framing Camera
    cam_d = bpy.data.cameras.new("P08_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("P08_HeroCam", cam_d)
    cam_o.location = (0.25, -7.85, 2.25)
    direction = Vector((-0.15, 6.5, 3.35)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P08_范坑东出大校场阔门.jpg")
    out_blend = os.path.join(ZONES_DIR, "P08_范坑东出大校场阔门.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P08 v1 Cinema Foundry-to-Parade Wide Stone Arch Gate rendered: {out_jpg}")


if __name__ == "__main__":
    build_p08_scene()
