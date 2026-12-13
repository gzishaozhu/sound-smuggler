# -*- coding: utf-8 -*-
"""
Z28 北王城内门阙庭与乐库封门 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图庄严肃杀的对称中轴封门阙庭：
- 冷峻阴天漫反射天光，绝对中轴对称构图，凸显“乐库封门、重兵把守”的王城禁地压迫感；
- 湿滑青石板中庭广场（左右对称开凿细长石砌排水浅渠）+ 东西对称抬高台基灰瓦重木回廊（带石阶、夯土廊壁与木栅窗）；
- 正中视觉焦点：夹峙于一对【巨型粗凿花岗岩门柱】之间的【王室乐库巨型重木青铜包边封门】
  （厚重暗木双扉、绿锈青铜四角大合页饰板、横贯粗青铜封门锁闩、双兽面饕餮青铜铺首衔环、阵列青铜门钉！）；
- 封门两侧延展【收分夯土与块石基座城墙】（后方可见夯土女墙垛口），城墙之上高耸五开间重木【茅草悬山城楼】；
- 门前石阶左右对称陈设 2 座袅袅升烟的青铜大鼎与 6 名持长戈肃立的周代甲士！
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


def build_sealed_bronze_gate(name, loc, width, height, mat_wood, mat_bronze, col):
    """Monumental Zhou sealed treasury double timber doors with patinated bronze hinge brackets, locking crossbar, studs & Taotie ring knockers!"""
    lx, ly, lz = loc
    # Heavy recessed timber jambs & lintel header with 4 square bronze bolt bosses
    cp.add_box(f"{name}_FrameTop", (lx, ly, lz + height + 0.25), (width + 1.2, 0.65, 0.50), (0, 0, 0), mat_wood, col, bevel=0.025)
    for sx in (-1, 1):
        cp.add_box(f"{name}_FrameSide_{sx}", (lx + sx * (width * 0.5 + 0.32), ly, lz + height * 0.5), (0.64, 0.62, height), (0, 0, 0), mat_wood, col, bevel=0.02)
    for bx in (-1.45, -0.48, 0.48, 1.45):
        cp.add_box(f"{name}_LintelBoss_{bx:+.2f}", (lx + bx, ly - 0.34, lz + height + 0.25), (0.30, 0.14, 0.30), (0, 0, 0), mat_bronze, col, bevel=0.02)

    # Twin massive dark timber door leaves (left & right with tiny center seam)
    for side in (-1, 1):
        dx = lx + side * (width * 0.25 + 0.02)
        cp.add_box(f"{name}_Leaf_{side}", (dx, ly, lz + height * 0.5), (width * 0.49, 0.26, height - 0.04), (0, 0, 0), mat_wood, col, bevel=0.015)
        # 4 horizontal reinforcing timber rails + bronze rivet studs
        for rz in (0.42, 1.45, 2.48, 3.52):
            if rz < height - 0.2:
                cp.add_box(f"{name}_Rail_{side}_{rz:.1f}", (dx, ly - 0.14, lz + rz), (width * 0.46, 0.09, 0.18), (0, 0, 0), mat_wood, col, bevel=0.01)
                for k in range(5):
                    rx = dx - width * 0.19 + (width * 0.38) * (k / 4.0)
                    cp.add_cyl(f"{name}_Stud_{side}_{rz:.1f}_{k}", (rx, ly - 0.17, lz + rz), (rx, ly - 0.22, lz + rz), 0.032, 0.022, mat_bronze, col, 7)

        # Heavy decorative patinated bronze hinge & corner reinforcement plates (top, bottom, center seam!)
        for bz in (0.35, height - 0.42):
            cp.add_box(f"{name}_Hinge_{side}_{bz:.1f}", (lx + side * (width * 0.36), ly - 0.15, lz + bz), (width * 0.24, 0.08, 0.42), (0, 0, 0), mat_bronze, col, bevel=0.015)
        cp.add_box(f"{name}_SeamStrip_{side}", (lx + side * 0.14, ly - 0.15, lz + height * 0.5), (0.20, 0.08, height - 0.12), (0, 0, 0), mat_bronze, col, bevel=0.01)

        # Sculpted bronze Taotie beast-head knockers & heavy hanging bronze rings (铺首衔环!)
        kx = lx + side * 0.56
        kz = lz + 1.55
        cp.add_box(f"{name}_Taotie_{side}", (kx, ly - 0.19, kz + 0.14), (0.32, 0.14, 0.34), (0, 0, 0), mat_bronze, col, bevel=0.04)
        # Heavy bronze knocker ring (torus built via bmesh)
        bm_r = bmesh.new()
        n_seg, n_rad = 18, 8
        R, r = 0.18, 0.036
        rings = []
        for i in range(n_seg):
            a = 2 * math.pi * i / n_seg
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(n_rad):
                b = 2 * math.pi * j / n_rad
                rr = R + r * math.cos(b)
                ring.append(bm_r.verts.new((rr * ca, r * math.sin(b), rr * sa)))
            rings.append(ring)
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            for j in range(n_rad):
                nj = (j + 1) % n_rad
                bm_r.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
        mr = bpy.data.meshes.new(f"{name}_Ring_{side}")
        bm_r.to_mesh(mr)
        bm_r.free()
        or_ = bpy.data.objects.new(f"{name}_Ring_{side}", mr)
        or_.location = (kx, ly - 0.25, kz - 0.16)
        for p in or_.data.polygons:
            p.use_smooth = True
        or_.data.materials.append(mat_bronze)
        col.objects.link(or_)

    # Massive Horizontal Patinated Bronze Treasury Sealing Bolt Bar (封门青铜大锁闩!)
    cp.add_box(f"{name}_SealBar", (lx, ly - 0.24, lz + 2.12), (2.35, 0.14, 0.14), (0, 0, 0), mat_bronze, col, bevel=0.02)
    for sx in (-0.82, 0.82):
        cp.add_box(f"{name}_SealBracket_{sx:+.2f}", (lx + sx, ly - 0.20, lz + 2.12), (0.20, 0.22, 0.34), (0, 0, 0), mat_bronze, col, bevel=0.015)
    cp.add_box(f"{name}_SealLock", (lx, ly - 0.26, lz + 2.02), (0.22, 0.18, 0.44), (0, 0, 0), mat_bronze, col, bevel=0.02)


def build_monolith_gate_jamb(name, loc, height, mat_stone, col, rng):
    """Colossal tapered rough-hewn monolithic stone gate jamb pillar (2 stacked cyclopean blocks)."""
    lx, ly, lz = loc
    for i, (bh, w, d, zc) in enumerate([
        (height * 0.52, 1.55, 1.45, lz + height * 0.26),
        (height * 0.48, 1.32, 1.28, lz + height * 0.76),
    ]):
        b = cp.add_box(f"{name}_Blk_{i}", (lx, ly, zc), (w, d, bh), (0, 0, rng.uniform(-1.5, 1.5)), mat_stone, col, bevel=0.07)
        cp.apply_weathering(b, strength=0.055, subdiv=1, tex_name=f"{name}_D_{i}", scale=0.40)


def build_zhou_guard(name, loc, rot_z_deg, mat_armor, mat_wood, mat_bronze, col):
    lx, ly, lz = loc
    cp.add_cyl(f"{name}_Legs",  (lx, ly, lz), (lx, ly, lz + 0.84), 0.19, 0.17, mat_armor, col, 8)
    cp.add_cyl(f"{name}_Torso", (lx, ly, lz + 0.80), (lx, ly, lz + 1.50), 0.22, 0.18, mat_armor, col, 8)
    cp.add_cyl(f"{name}_Helm",  (lx, ly, lz + 1.52), (lx, ly, lz + 1.84), 0.11, 0.08, mat_bronze, col, 8)
    sgn = 1 if lx < 0 else -1
    cp.add_cyl(f"{name}_Pole",  (lx + sgn * 0.28, ly - 0.08, lz), (lx + sgn * 0.28, ly - 0.08, lz + 2.55), 0.018, 0.016, mat_wood, col, 6)
    cp.add_box(f"{name}_Ge",    (lx + sgn * 0.28, ly - 0.08, lz + 2.38), (0.34, 0.04, 0.08), (0, 0, rot_z_deg), mat_bronze, col, bevel=0.005)


def build_z28_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2801)

    cp.setup_overcast_hdri_world(scene, strength=1.42, rot_deg=135.0, sun_elev=42.0, sun_azim=140.0, sun_energy=1.35)
    cp.setup_cinema_render(scene, samples=128, mist_start=22.0, mist_depth=90.0,
                           mist_color=(0.79, 0.82, 0.82), mist_strength=0.40, exposure=0.04)

    c_plz = cp.make_col("Z28_SymCourt_Canals")
    c_gat = cp.make_col("Z28_SealedTreasuryGate")
    c_clo = cp.make_col("Z28_SideCloisters")
    c_prp = cp.make_col("Z28_Guards_Dings")
    c_cam = cp.make_col("Z28_Camera")

    # World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z28_WetFlagstone", "monastery_stone_floor", scale=0.45, sat=0.42, val=0.72, rough_bias=-0.12, bump_str=0.48, wet_puddle=0.62, moss_tint=0.20)
    mat_stone  = cp.make_box_pbr_mat("Z28_GateMonolith", "lichen_rock", scale=0.42, sat=0.34, val=0.84, rough_bias=0.04, bump_str=0.58, moss_tint=0.22)
    mat_wall_s = cp.make_box_pbr_mat("Z28_WallBaseStone","mossy_stone_wall", scale=0.44, sat=0.44, val=0.76, rough_bias=0.02, bump_str=0.55, moss_tint=0.26)
    mat_earth  = cp.make_box_pbr_mat("Z28_RampartEarth", "sandstone_cracks", scale=0.30, sat=0.72, val=0.70, rough_bias=0.12, bump_str=0.58)
    mat_wood   = cp.make_box_pbr_mat("Z28_HeavyTimber",  "rough_wood", scale=0.54, sat=0.42, val=0.28, rough_bias=0.06, bump_str=0.48)
    mat_thatch = cp.make_box_pbr_mat("Z28_GateThatch",   "reed_roof_04", scale=0.46, sat=0.58, val=0.72, rough_bias=0.16, bump_str=0.65)
    mat_tile   = cp.make_box_pbr_mat("Z28_CloisterTile", "clay_roof_tiles_02", scale=0.48, sat=0.18, val=0.42, rough_bias=0.04, bump_str=0.45)
    mat_bronze = cp.make_box_pbr_mat("Z28_PatinaBronze", "green_metal_rust", scale=0.78, sat=0.68, val=0.44, metallic=0.78, rough_bias=-0.18, bump_str=0.36)
    mat_armor  = cp.make_box_pbr_mat("Z28_GuardArmor",   "rust_coarse_01", scale=1.20, sat=0.46, val=0.24, rough_bias=0.04, bump_str=0.32)
    mat_water  = cp.make_clear_shallow_water_mat("Z28_DrainWater", ripple_center=None, ripple_amp=0.05)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z28")

    # 1. Symmetrical Wet Flagstone Court + Twin Narrow Sunken Stone Drainage Channels!
    cp.add_box("CourtSubBed", (0.0, 2.0, -0.55), (36.0, 32.0, 0.50), (0, 0, 0), mat_wall_s, c_plz, bevel=0.0)
    cp.add_box("CenterCourtDeck", (0.0, 1.5, -0.15), (9.2, 24.0, 0.30), (0, 0, 0), mat_flag, c_plz, bevel=0.03)
    for side in (-1, 1):
        # Water inside narrow drainage gutter at X = ±5.05
        cp.add_box(f"DrainWater_{side}", (side * 5.05, 1.0, -0.18), (0.95, 22.0, 0.04), (0, 0, 0), mat_water, c_plz, bevel=0.0)
        # Outer stone platform for symmetrical side cloisters
        cp.add_box(f"SideDeck_{side}", (side * 9.8, 1.5, 0.16), (8.6, 22.0, 0.92), (0, 0, 0), mat_flag, c_plz, bevel=0.04)
        cp.build_cyclopean_wall(f"SideCurb_{side}", (side * 5.55, -9.5), (side * 5.55, 11.5), -0.35, 0.98, 0.55, mat_wall_s, c_plz, rng, course_h=0.26, block_w=0.64)
        # Entry stone steps up onto left & right cloister verandas
        for st in range(3):
            cp.add_box(f"CloStep_{side}_{st}", (side * (5.65 + st * 0.36), -1.8, 0.10 + st * 0.18),
                       (0.40, 2.8, 0.20), (0, 0, 0), mat_stone, c_plz, bevel=0.02)

    # 2. Symmetrical Left & Right Grey-Tile Cloister Wings Framing the Court!
    for side, s_name in ((-1, "Left"), (1, "Right")):
        # Heavy timber veranda colonnade + inward-sloping grey-tile roof
        cp.build_zhou_timber_shed(f"Cloister_{s_name}", (side * 8.4, 0.5, 0.62), 18.5, 4.6, 3.15, 4.45,
                                  (90.0 if side < 0 else -90.0), mat_wood, mat_tile, mat_stone, c_clo, n_cols_x=5)
        cp.build_rammed_earth_wall(f"CloWall_{s_name}", (side * 10.2, -8.5), (side * 10.2, 10.5), 0.62, 3.35, 0.68, mat_earth, None, c_clo, rng, thatch_cap=False, erode_top=0.02)

    # 3. HERO CENTERPIECE: Sealed Bronze-Plated Treasury Gate Between Twin Colossal Stone Monolith Jambs!
    gy = 10.8
    # Broad low 5-step stone threshold approaching the sealed gate
    for i in range(5):
        cp.add_box(f"GateStep_{i}", (0.0, 7.6 + i * 0.38, 0.08 + i * 0.15), (7.6, 0.42, 0.18), (0, 0, 0), mat_stone, c_gat, bevel=0.025)
    # Twin colossal tapered cyclopean stone monolith gate jamb pillars (X = ±3.15)
    build_monolith_gate_jamb("GateMonolith_L", (-3.15, gy - 0.15, 0.72), 5.45, mat_stone, c_gat, rng)
    build_monolith_gate_jamb("GateMonolith_R", ( 3.15, gy - 0.15, 0.72), 5.45, mat_stone, c_gat, rng)
    # Solid dark shadow wall behind closed treasury doors so ZERO sky leaks through door seams!
    mat_blk = bpy.data.materials.new("Z28_GateBacking")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1.0)
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96
    cp.add_box("GateBackShadow", (0.0, gy + 0.55, 2.8), (11.5, 0.45, 5.8), (0, 0, 0), mat_blk, c_gat, bevel=0.0)
    # Monumental sealed double doors with bronze hinge plates, locking bolt bar, studs & Taotie ring knockers!
    build_sealed_bronze_gate("Z28_TreasuryDoors", (0.0, gy + 0.10, 0.72), 4.65, 4.65, mat_wood, mat_bronze, c_gat)

    # Flanking battered horizontal-strata rammed-earth fortification walls + stone base + stone coping!
    for side, s_name in ((-1, "L"), (1, "R")):
        x0, x1 = (side * 3.8, side * 14.5) if side > 0 else (side * 14.5, side * 3.8)
        cp.build_cyclopean_wall(f"FortBase_{s_name}", (x0, gy + 0.4), (x1, gy + 0.4), 0.0, 1.75, 1.25, mat_wall_s, c_gat, rng, course_h=0.35, block_w=0.72)
        cp.build_rammed_earth_wall(f"FortEarth_{s_name}", (x0, gy + 0.5), (x1, gy + 0.5), 1.65, 3.85, 1.65, mat_earth, None, c_gat, rng, thatch_cap=False, erode_top=0.03)
        cp.add_box(f"FortCope_{s_name}", (side * 9.1, gy + 0.45, 5.55), (10.8, 1.55, 0.36), (0, 0, 0), mat_stone, c_gat, bevel=0.03)
        # Rear crenellated rammed-earth battlements peeking above the flanking wall!
        for k in range(3):
            cx = side * (6.2 + k * 2.6)
            cp.add_box(f"Crenel_{s_name}_{k}", (cx, gy + 2.4, 6.25), (1.85, 0.75, 1.25), (0, 0, 0), mat_earth, c_gat, bevel=0.04)

    # 4. Solemn 5-Bay Heavy-Timber Thatched Upper Gatehouse Pavilion Crowning the Sealed Treasury!
    top_z = 5.72
    cp.add_box("GatehouseDeck", (0.0, gy + 1.8, top_z), (14.6, 6.4, 0.36), (0, 0, 0), mat_stone, c_gat, bevel=0.04)
    # 6 heavy square columns + interior dark hall wall + sweeping hipped shaggy thatch roof!
    for ix in range(6):
        cx = -6.0 + ix * 2.4
        cp.add_box(f"GH_Col_{ix}", (cx, gy + 0.2, top_z + 1.65), (0.38, 0.38, 3.1), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GH_BeamF", (0.0, gy + 0.2, top_z + 3.05), (13.6, 0.34, 0.36), (0, 0, 0), mat_wood, c_gat, bevel=0.02)
    cp.add_box("GH_CoreWall", (0.0, gy + 2.4, top_z + 1.65), (11.6, 3.2, 3.0), (0, 0, 0), mat_earth, c_gat, bevel=0.02)
    # Sweeping hipped shaggy thatch roof (from Z27 helper inline)
    bm_r = bmesh.new()
    nx, ny = 22, 14
    rw2, rd2, rh, thick = 8.8, 4.6, 2.85, 0.36
    def gz_r(u, v):
        dx = max(0.0, abs(u) - 0.50) / 0.50
        t = max(dx, abs(v))
        return rh * ((1.0 - t) ** 1.15)
    tv, bv = [], []
    for iy in range(ny + 1):
        v = -1.0 + 2.0 * iy / ny
        tr, br = [], []
        for ix in range(nx + 1):
            u = -1.0 + 2.0 * ix / nx
            z0 = gz_r(u, v)
            tr.append(bm_r.verts.new((u * rw2, v * rd2, z0 + thick * 0.6)))
            br.append(bm_r.verts.new((u * rw2, v * rd2, z0 - thick * 0.4)))
        tv.append(tr); bv.append(br)
    for iy in range(ny):
        for ix in range(nx):
            bm_r.faces.new((tv[iy][ix], tv[iy][ix + 1], tv[iy + 1][ix + 1], tv[iy + 1][ix]))
            bm_r.faces.new((bv[iy][ix], bv[iy + 1][ix], bv[iy + 1][ix + 1], bv[iy][ix + 1]))
    for ix in range(nx):
        bm_r.faces.new((bv[0][ix], bv[0][ix + 1], tv[0][ix + 1], tv[0][ix]))
        bm_r.faces.new((tv[ny][ix], tv[ny][ix + 1], bv[ny][ix + 1], bv[ny][ix]))
    for iy in range(ny):
        bm_r.faces.new((tv[iy][0], tv[iy + 1][0], bv[iy + 1][0], bv[iy][0]))
        bm_r.faces.new((bv[iy][nx], bv[iy + 1][nx], tv[iy + 1][nx], tv[iy][nx]))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new("Z28_GatehouseRoof")
    bm_r.to_mesh(mr)
    bm_r.free()
    or_ = bpy.data.objects.new("Z28_GatehouseRoof", mr)
    or_.location = (0.0, gy + 1.6, top_z + 3.25)
    for p in or_.data.polygons:
        p.use_smooth = True
    or_.data.materials.append(mat_thatch)
    cp.apply_weathering(or_, strength=0.065, subdiv=1, tex_name="Z28_ThD", scale=0.30)
    c_gat.objects.link(or_)
    cp.add_box("Z28_RoofRidge", (0.0, gy + 1.6, top_z + 3.25 + rh + 0.30), (rw2 * 1.04, 0.32, 0.30), (0, 0, 0), mat_stone, c_gat, bevel=0.03)

    # 5. Symmetrical Smoking Bronze Ding Cauldrons & 6 Armored Halberd Sentries!
    for side in (-1, 1):
        cp.build_hero_bronze_brazier(f"Z28_Ding_{side}", (side * 4.45, 5.2, 0.0), 1.18, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True)
        build_zhou_guard(f"Z28_GuardNear_{side}", (side * 5.65, 3.8, 0.0), 0.0, mat_armor, mat_wood, mat_bronze, c_prp)
        build_zhou_guard(f"Z28_GuardGate_{side}", (side * 3.85, 8.2, 0.72), 0.0, mat_armor, mat_wood, mat_bronze, c_prp)
        build_zhou_guard(f"Z28_GuardInner_{side}", (side * 2.25, 9.8, 0.72), 0.0, mat_armor, mat_wood, mat_bronze, c_prp)

    # 22.5mm Strict Symmetrical Axial Camera
    cam_d = bpy.data.cameras.new("Z28_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 240.0
    cam_o = bpy.data.objects.new("Z28_HeroCam", cam_d)
    cam_o.location = (0.0, -7.85, 2.35)
    direction = Vector((0.0, 11.2, 4.35)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z28_北王城内门阙庭与乐库封门.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z28_北王城内门阙庭与乐库封门.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z28 v1 Cinema North Inner Gate & Sealed Treasury rendered: {out_jpg}")


if __name__ == "__main__":
    build_z28_scene()
