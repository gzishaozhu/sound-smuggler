# -*- coding: utf-8 -*-
"""
P01 南郭跨溪大石桥 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图烟雨江南/周代南郭三孔巨石拱桥与河畔匠村：
- 俯瞰斜角构图：一座雄浑沧桑的【三孔干砌青石拱桥】（三座拱券、石块桥栏与望柱、古朴石板拱面、桥墩分水尖与河面轻雾）；
- 碧褐静谧漕溪河道：4 艘周代平底木舟与竹篷小船停泊或荡桨于水中、两岸木桩小码头与竹筐木料堆；
- 左前景桥头小茅草棚与石路、右岸连绵 5 座【夯土重木厚茅草周代匠屋】（带檐廊、青铜鼎炊烟、柴堆与石阶）、
  河畔垂柳苍树与薄雾林岸！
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


def build_wooden_sampan(name, loc, length, rot_z_deg, mat_wood, mat_thatch, col, has_canopy=False):
    """Authentic flat-bottom wooden Zhou river skiff / sampan with optional arched reed canopy."""
    lx, ly, lz = loc
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    bm = bmesh.new()
    n = 10
    hw = length * 0.19
    hd = 0.42
    rings = []
    for i in range(n + 1):
        t = -1.0 + 2.0 * i / n  # -1 stern .. +1 bow
        w_f = max(0.12, 1.0 - (t ** 2) * 0.88)
        rocker = 0.24 * (t ** 2)
        x = t * length * 0.5
        # U-shaped cross-section (gunwale L, bilge L, bilge R, gunwale R)
        ring = [
            bm.verts.new((x, -hw * w_f, hd + rocker)),
            bm.verts.new((x, -hw * 0.65 * w_f, rocker)),
            bm.verts.new((x,  hw * 0.65 * w_f, rocker)),
            bm.verts.new((x,  hw * w_f, hd + rocker)),
        ]
        rings.append(ring)
    for i in range(n):
        for k in range(3):
            bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][k + 1], rings[i][k + 1]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.05)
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

    # Interior cross-thwart benches
    for tx in (-length * 0.22, 0.0, length * 0.22):
        cp.add_box(f"{name}_Bench_{tx:+.1f}", to_w(tx, 0, 0.30), (0.28, hw * 1.6, 0.05), (0, 0, rot_z_deg), mat_wood, col, bevel=0.01)

    if has_canopy:
        # Arched bamboo/reed boat canopy (乌篷)
        bm_c = bmesh.new()
        cl = length * 0.36
        for i in range(6):
            x = -cl * 0.5 + cl * (i / 5.0)
            for k in range(9):
                a = math.pi * (k / 8.0)
                bm_c.verts.new((x, -hw * 0.92 * math.cos(a), 0.38 + 0.68 * math.sin(a)))
        bm_c.verts.ensure_lookup_table()
        for i in range(5):
            for k in range(8):
                b0, b1 = i * 9 + k, (i + 1) * 9 + k
                bm_c.faces.new((bm_c.verts[b0], bm_c.verts[b1], bm_c.verts[b1 + 1], bm_c.verts[b0 + 1]))
        bmesh.ops.solidify(bm_c, geom=bm_c.faces[:], thickness=0.06)
        bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
        mc = bpy.data.meshes.new(f"{name}_Canopy")
        bm_c.to_mesh(mc)
        bm_c.free()
        oc = bpy.data.objects.new(f"{name}_Canopy", mc)
        oc.location = loc
        oc.rotation_euler = (0, 0, rz)
        for p in oc.data.polygons:
            p.use_smooth = True
        oc.data.materials.append(mat_thatch)
        col.objects.link(oc)


def build_zhou_cottage(name, loc, w, d, h, rot_z_deg, mat_earth, mat_wood, mat_thatch, mat_stone, col, rng):
    """Rustic Zhou mud-earth & timber-frame thatched riverside cottage with crossed ridge poles."""
    lx, ly, lz = loc
    cp.add_box(f"{name}_Plinth", (lx, ly, lz + 0.18), (w + 0.3, d + 0.3, 0.36), (0, 0, rot_z_deg), mat_stone, col, bevel=0.03)
    cp.add_box(f"{name}_Body",   (lx, ly, lz + 0.32 + h * 0.5), (w, d, h), (0, 0, rot_z_deg), mat_earth, col, bevel=0.04)
    # Recessed dark doorway & timber window on river-facing wall
    mat_blk = bpy.data.materials.get("P01_DarkDoor")
    if mat_blk is None:
        mat_blk = bpy.data.materials.new("P01_DarkDoor")
        mat_blk.use_nodes = True
        mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.015, 0.014, 0.013, 1.0)
    rz_d = math.radians(rot_z_deg)
    cd_, sd_ = math.cos(rz_d), math.sin(rz_d)
    cp.add_box(f"{name}_Door", (lx + 0.3 * cd_ + d * 0.49 * sd_, ly + 0.3 * sd_ - d * 0.49 * cd_, lz + 1.15), (0.95, 0.18, 1.75), (0, 0, rot_z_deg), mat_blk, col, bevel=0.0)
    cp.add_box(f"{name}_Win",  (lx - 1.1 * cd_ + d * 0.49 * sd_, ly - 1.1 * sd_ - d * 0.49 * cd_, lz + 1.45), (0.85, 0.18, 0.72), (0, 0, rot_z_deg), mat_blk, col, bevel=0.0)
    # Corner timber framing posts
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = lx + sx * w * 0.49 * ca - sy * d * 0.49 * sa, ly + sx * w * 0.49 * sa + sy * d * 0.49 * ca
            cp.add_box(f"{name}_Post_{sx}_{sy}", (px, py, lz + 0.32 + h * 0.5), (0.18, 0.18, h), (0, 0, rot_z_deg), mat_wood, col, bevel=0.015)
    # Thick shaggy gable thatch roof
    cp.build_thick_thatch_roof(f"{name}_Roof", (lx, ly, lz + 0.32), w + 0.3, d + 0.3, h - 0.08, h - 0.08,
                               rot_z_deg, mat_thatch, mat_wood, col, gable=True, ridge_h=1.45, eave_overhang=0.58)


def build_3arch_stone_bridge(name, loc, length, width, rot_z_deg, mat_stone, mat_flag, col, rng):
    """Hero 3-arch rustic mossy cyclopean stone humpback bridge spanning the canal!"""
    lx, ly, lz = loc
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    def deck_z(x):
        u = x / (length * 0.5)
        return 0.75 + 2.35 * max(0.0, 1.0 - (u ** 2) * 0.86)

    # 3 Arches: Center main arch (x in [-3.4, 3.4], r=3.1), Left arch ([-8.8, -4.6], r=2.0), Right arch ([4.6, 8.8], r=2.0)
    arches = [(-6.6, 2.05), (0.0, 3.25), (6.6, 2.05)]
    # Cut stone bridge body via dense vertical slices carving out the 3 semicircular arch vaults!
    n_sl = 56
    dx = length / n_sl
    for i in range(n_sl):
        x = -length * 0.5 + (i + 0.5) * dx
        zt = deck_z(x)
        zb = -1.2
        for ax, ar in arches:
            if abs(x - ax) < ar:
                arch_z = 0.05 + math.sqrt(max(0.0, ar * ar - (x - ax) ** 2)) * 0.88
                zb = max(zb, arch_z)
        h_seg = max(0.32, zt - zb)
        cp.add_box(f"{name}_Sl_{i}", to_w(x, 0, zb + h_seg * 0.5), (dx * 1.04, width, h_seg),
                   (0, 0, rot_z_deg), mat_stone, col, bevel=0.025)

    # 2 Cutwater stone bridge piers between the 3 arches
    for px in (-4.0, 4.0):
        cp.add_box(f"{name}_Pier_{px:+.1f}", to_w(px, 0, 0.35), (1.35, width + 0.85, 2.8),
                   (0, 0, rot_z_deg), mat_stone, col, bevel=0.06)

    # Chunky mossy stone flagstone roadway + stone parapet curb & posts along both edges!
    n_pl = 26
    for i in range(n_pl):
        x = -length * 0.48 + (length * 0.96) * (i / (n_pl - 1))
        zt = deck_z(x)
        slope = math.degrees(math.atan2(deck_z(x + 0.2) - deck_z(x - 0.2), 0.4))
        cp.add_box(f"{name}_Road_{i}", to_w(x, 0, zt + 0.06), (length / n_pl * 1.04, width - 0.45, 0.16),
                   (0, -slope, rot_z_deg), mat_flag, col, bevel=0.025)
        for sgn in (-1, 1):
            cp.add_box(f"{name}_Curb_{sgn}_{i}", to_w(x, sgn * (width * 0.44), zt + 0.38),
                       (length / n_pl * 1.02, 0.48, 0.62), (0, -slope, rot_z_deg), mat_stone, col, bevel=0.03)
    # Chunky square stone bridge posts every 2.2m
    for px in [-8.4, -5.8, -3.2, -0.8, 1.6, 4.2, 6.8, 9.2]:
        if abs(px) <= length * 0.49:
            zt = deck_z(px)
            for sgn in (-1, 1):
                cp.add_box(f"{name}_Post_{sgn}_{px:+.1f}", to_w(px, sgn * (width * 0.44), zt + 0.56),
                           (0.56, 0.56, 1.05), (0, 0, rot_z_deg), mat_stone, col, bevel=0.04)


def build_p01_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10101)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.55, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=85.0,
                           mist_color=(0.76, 0.80, 0.79), mist_strength=0.46, exposure=0.04)

    c_riv = cp.make_col("P01_River_Banks")
    c_brg = cp.make_col("P01_ThreeArchBridge")
    c_vil = cp.make_col("P01_RiversideHamlet")
    c_prp = cp.make_col("P01_Boats_Jetties")
    c_nat = cp.make_col("P01_Trees_Reeds_CC0")
    c_cam = cp.make_col("P01_Camera")

    # World-Space BOX PBR Materials
    mat_stone  = cp.make_box_pbr_mat("P01_BridgeStone", "mossy_stone_wall", scale=0.44, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.35, ao_strength=0.72, disp_scale=0.035)
    mat_flag   = cp.make_box_pbr_mat("P01_BridgePave",  "monastery_stone_floor", scale=0.48, sat=0.44, val=0.56, rough_bias=0.0, bump_str=0.76, moss_tint=0.25, ao_strength=0.72, disp_scale=0.022)
    mat_dirt   = cp.make_box_pbr_mat("P01_BankDirt",    "stony_dirt_path", scale=0.36, sat=0.66, val=0.48, rough_bias=0.08, bump_str=0.80, moss_tint=0.35, ao_strength=0.70)
    mat_earth  = cp.make_hero_rammed_earth_mat("P01_CottageEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_wood   = cp.make_box_pbr_mat("P01_WeatheredWd", "bark_brown_02", scale=0.56, sat=0.48, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("P01_VillageThatch","reed_roof_04", scale=0.52, sat=0.72, val=0.48, rough_bias=0.16, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_bronze = cp.make_sculpted_bronze_mat("P01_PatinaBronze")
    mat_riv_b  = cp.make_box_pbr_mat("P01_RiverBed",    "brown_mud_02", scale=0.25, sat=0.55, val=0.22, rough_bias=0.12, bump_str=0.40)
    mat_water  = cp.make_clear_shallow_water_mat("P01_CanalWater", ripple_center=None, ripple_amp=0.065)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P01")

    cc0 = cp.CC0Library()

    # 1. Misty Jade-Brown River Canal + Left & Right Earthen Embankments!
    cp.add_box("RiverBed", (0.0, 12.0, -1.35), (90.0, 120.0, 0.40), (0, 0, 0), mat_riv_b, c_riv, bevel=0.0)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=56, y_segments=64, size=1.0)
    bmesh.ops.scale(bm_w, vec=(42.0, 62.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("P01_RiverWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("P01_RiverWater", mw)
    ow.location = (0.0, 18.0, 0.0)
    ow.data.materials.append(mat_water)
    c_riv.objects.link(ow)

    # Left bank (X < -9.5) and bustling Right village bank (X > +8.8)
    cp.add_box("LeftBank_Ground",  (-24.0, 16.0, 0.35), (30.0, 96.0, 1.45), (0, 0, 0), mat_dirt, c_riv, bevel=0.15)
    cp.add_box("RightBank_Ground", ( 22.0, 16.0, 0.55), (28.0, 96.0, 1.65), (0, 0, 0), mat_dirt, c_riv, bevel=0.15)
    cp.build_cyclopean_wall("RightBank_Embank", (8.2, -14.0), (8.2, 42.0), -0.4, 1.85, 0.85, mat_stone, c_riv, rng, course_h=0.32, block_w=0.68)

    # 2. HERO CENTERPIECE: Monumental 3-Arch Mossy Cyclopean Stone Bridge Spanning the River!
    build_3arch_stone_bridge("P01_HeroStoneBridge", (-0.5, 0.8, 0.0), 19.6, 4.4, 24.0, mat_stone, mat_flag, c_brg, rng)

    # 3. Left Foreground Bridgehead Toll Shelter + Right Bank Bustling Zhou Riverside Artisan Hamlet (6 Cottages!)
    cp.build_zhou_timber_shed("FG_TollShelter", (-9.8, -3.2, 1.05), 3.4, 2.6, 2.35, 2.35, 18.0,
                              mat_wood, mat_thatch, mat_stone, c_vil, n_cols_x=2, gable=True, ridge_h=1.15)
    hamlet_specs = [
        ("Cottage_1", (11.8,  4.2, 1.35), 5.6, 3.8, 2.45, -18.0),
        ("Cottage_2", ( 9.5, 11.8, 1.35), 6.2, 4.0, 2.55, -14.0),
        ("Cottage_3", ( 5.5, 20.5, 1.35), 5.8, 3.8, 2.50, -24.0),
        ("Cottage_4", (15.2, 14.5, 1.35), 5.4, 3.8, 2.45, -12.0),
        ("Cottage_5", (16.5,  2.2, 1.35), 5.8, 4.2, 2.55, -22.0),
        ("Cottage_FarL", (-15.5, 26.0, 1.05), 5.2, 3.6, 2.35, 15.0),
    ]
    for cn, cl, cw, cd, ch, cyaw in hamlet_specs:
        build_zhou_cottage(cn, cl, cw, cd, ch, cyaw, mat_earth, mat_wood, mat_thatch, mat_stone, c_vil, rng)

    # 4. Wooden Plank River Jetties, 5 Wooden Sampan Boats, Woven Baskets & Smoking Bronze Dings!
    for idx, (jx, jy, jw, jd) in enumerate([(7.4, -3.8, 2.8, 3.8), (6.8, 11.2, 3.2, 2.8)]):
        cp.add_box(f"JettyDeck_{idx}", (jx, jy, 0.55), (jw, jd, 0.14), (0, 0, -18), mat_wood, c_prp, bevel=0.015)
        for sx in (-jw * 0.42, jw * 0.42):
            for sy in (-jd * 0.42, jd * 0.42):
                cp.add_cyl(f"JettyPile_{idx}_{sx:+.1f}_{sy:+.1f}", (jx + sx, jy + sy, -1.2), (jx + sx, jy + sy, 1.05), 0.08, 0.075, mat_wood, c_prp, 7)

    build_wooden_sampan("Sampan_FGR",   ( 5.8, -6.2, -0.04), 4.6,  14.0, mat_wood, mat_thatch, c_prp, has_canopy=False)
    build_wooden_sampan("Sampan_Mid1",  (-3.2,  7.2, -0.04), 4.8, -18.0, mat_wood, mat_thatch, c_prp, has_canopy=True)
    build_wooden_sampan("Sampan_Mid2",  (-0.5, 11.2, -0.04), 5.2, -26.0, mat_wood, mat_thatch, c_prp, has_canopy=True)
    build_wooden_sampan("Sampan_FarL",  (-6.2, 16.2, -0.04), 3.8,  55.0, mat_wood, mat_thatch, c_prp, has_canopy=False)

    cp.build_hero_bronze_brazier("P01_Ding_1", (10.5, 1.8, 1.35), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True)
    cp.build_hero_bronze_brazier("P01_Ding_2", ( 9.8, 7.6, 1.35), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True)
    for i, bl in enumerate([(7.8, -2.5, 0.62), (8.4, -2.8, 0.62), (-10.6, -5.2, 1.05)]):
        cp.build_woven_basket(f"P01_Basket_{i}", bl, 0.34, 0.42, mat_thatch, mat_earth, c_prp, filled=False)

    # 5. Lush Riverside Trees, Reeds & Misty Horizon Forest!
    tree_spots = [
        ("tree1", (-12.5,  8.5, 0.8), 1.65), ("tree2", (-14.8, 18.5, 0.8), 1.85),
        ("tree1", (  2.2, 26.5, 1.0), 1.85), ("tree2", ( 11.5, 25.5, 1.2), 1.75),
        ("tree1", ( 19.5, 19.5, 1.2), 1.85), ("tree2", (-10.5, 34.0, 0.8), 2.05),
        ("tree1", (  6.5, 38.0, 1.0), 2.15), ("tree2", (-18.5,  1.5, 0.8), 1.55),
        ("tree1", (-12.0, 28.0, 0.8), 2.10), ("tree2", ( -4.5, 34.0, 0.8), 2.10),
        ("tree1", ( -1.5, 42.0, 0.8), 2.30), ("tree2", (-18.0, 38.0, 0.8), 2.20),
    ]
    for i, (tk, tl, ts) in enumerate(tree_spots):
        cc0.spawn(tk, f"P01_Tree_{i}", tl, scale=ts, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(28):
        rx = rng.uniform(-11.0, -7.2) if i < 16 else rng.uniform(6.8, 9.2)
        ry = rng.uniform(-7.0, 26.0)
        cc0.spawn("grass", f"P01_Reed_{i}", (rx, ry, 0.02), scale=rng.uniform(0.9, 1.6), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 24mm Elevated 3/4 Panoramic Bridge Camera
    cam_d = bpy.data.cameras.new("P01_HeroCam")
    cam_d.lens = 24.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("P01_HeroCam", cam_d)
    cam_o.location = (-8.2, -11.5, 6.25)
    direction = Vector((2.5, 7.5, 1.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P01_南郭跨溪大石桥.jpg")
    out_blend = os.path.join(ZONES_DIR, "P01_南郭跨溪大石桥.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P01 v1 Cinema Three-Arch Stone Bridge rendered: {out_jpg}")


if __name__ == "__main__":
    build_p01_scene()
