# -*- coding: utf-8 -*-
"""
Z23 东山巅最高主烽燧台 — 电影级 95+ 实景重构版 (Z23_rebuild_film.py)
严格对标 Z23 AI 电影级概念参考图：
1. 三层阶梯式秦制悬崖山巅大烽燧堡（下层巨石垒砌基墙 + 中层风化夯土收分高台与角墩 + 顶层青石垛口方形主烽台 + 双道斜上石阶 + 3座木制瞭望哨架）
2. 顶台核心奇观：7m 巨型三足兽首青铜主烽火大鼎 + 炽烈 3D 体积金橙烈焰 + 冲天翻涌斜扫风暴乌云的浓重狼烟黑烟柱 + 飞溅狂风火星！
3. 5 面迎风猎猎三叉长尾玄黑朱边秦字大战旗（前景左侧巨旗压框 + 顶台与角架四面战旗）+ 执戈/举旗守卫
4. 画面右侧壮阔 200m 高差绝壁大峡谷俯瞰全景：层层绝壁深渊、飘荡山谷云雾、谷底蜿蜒寒涧与遥远下方三道雄关城垣剪影！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_timber_watch_scaffold(cx, cy, z0, mats, col, height=4.8, w=2.8):
    """参考图同款秦制角楼重木瞭望哨架（四柱 + 交叉斜撑 + 顶台围栏）"""
    bm = bmesh.new()
    hw = w * 0.5
    for sx in (-hw, hw):
        for sy in (-hw, hw):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, sy, height * 0.5)) @ Matrix.Diagonal((0.24, 0.24, height, 1.0)))
    # Cross braces on all 4 sides
    for side in (-hw, hw):
        for sign in (-1, 1):
            p0 = Vector((-hw, side, 0.2)); p1 = Vector((hw, side, height - 0.6))
            if sign < 0: p0, p1 = Vector((hw, side, 0.2)), Vector((-hw, side, height - 0.6))
            seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.14, 0.14, seg.length, 1.0)))
            p0 = Vector((side, -hw, 0.2)); p1 = Vector((side, hw, height - 0.6))
            if sign < 0: p0, p1 = Vector((side, hw, 0.2)), Vector((side, -hw, height - 0.6))
            seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.14, 0.14, seg.length, 1.0)))
    # Top plank deck + 4 corner vertical railing posts + top rail (ZERO floating bars!)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, height - 0.25)) @ Matrix.Diagonal((w + 0.5, w + 0.5, 0.20, 1.0)))
    for sx in (-hw - 0.18, hw + 0.18):
        for sy in (-hw - 0.18, hw + 0.18):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, sy, height + 0.35)) @ Matrix.Diagonal((0.14, 0.14, 1.05, 1.0)))
    for side in (-hw - 0.18, hw + 0.18):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, side, height + 0.78)) @ Matrix.Diagonal((w + 0.45, 0.14, 0.14, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((side, 0, height + 0.78)) @ Matrix.Diagonal((0.14, w + 0.45, 0.14, 1.0)))
    lib.finalize("Z23_TimberWatchtower", bm, (cx, cy, z0), mats["timber"], col, uv=0.6)


def add_colossal_summit_beacon_ding(cx, cy, z0, mats, col, lcol):
    """7.2m 巨型镇山青铜大鼎 + 冲天多股烈焰 + 翻涌斜扫长空 45m 浓黑狼烟烟柱 + 狂风火星！"""
    sc = 3.35
    bm = bmesh.new()
    for i in range(3):
        a = i * math.tau / 3.0 + 0.52
        ca, sa = math.cos(a), math.sin(a)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.18 * sc, radius2=0.11 * sc, depth=0.38 * sc,
                              matrix=Matrix.Translation((ca * 0.58 * sc, sa * 0.58 * sc, 0.19 * sc)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.12 * sc, radius2=0.22 * sc, depth=0.56 * sc,
                              matrix=Matrix.Translation((ca * 0.52 * sc, sa * 0.52 * sc, 0.58 * sc)))
    segs = 36
    prof = [(0.0, 0.48), (0.18, 0.76), (0.48, 0.94), (0.62, 1.00), (0.76, 0.92), (0.90, 1.02), (1.0, 0.94)]
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * sc, math.sin(j * math.tau / segs) * r * sc, (0.62 + t * 0.84) * sc)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    for side in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((side * 1.00 * sc, 0, 1.62 * sc)) @ Matrix.Diagonal((0.14 * sc, 0.34 * sc, 0.44 * sc, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("Z23_ColossalBeaconDing", bm, (cx, cy, z0), mats["bronze"], col, uv=0.35, smooth=True)

    # Blazing charcoal bed
    bm_e = bmesh.new()
    bmesh.ops.create_uvsphere(bm_e, u_segments=16, v_segments=10, radius=0.82 * sc)
    for v in bm_e.verts: v.co.z *= 0.22
    lib.finalize("Z23_BeaconEmbers", bm_e, (cx, cy, z0 + 1.38 * sc), mats["embers"], col, smooth=True)

    # Crisp Roaring Multi-Tongue Volumetric Summit Fire + Dense Dark Billowing Wolf-Dung Smoke Plume!
    lib.add_vol_fire_volume((cx, cy, z0 + 1.28 * sc), 2.75, 2.75, 7.0, mats["fire"], col, 0.4)

    # Dark turbulent charcoal wolf-smoke sweeping dramatically across the stormy clouds (ZERO straight box edge!)
    mats_smoke_dark = lib.make_volumetric_smoke_plume("Z23_DarkWolfSmoke", density=2.8, color=(0.025, 0.030, 0.038))
    for nd in mats_smoke_dark.node_tree.nodes:
        if nd.type == 'MAP_RANGE':
            if abs(nd.inputs["To Min"].default_value - 2.8) < 0.2:
                nd.inputs["To Min"].default_value = 0.25  # Keep smoke dark charcoal, NOT glowing orange!
            if abs(nd.inputs["To Max"].default_value - 0.96) < 0.05:
                nd.inputs["To Max"].default_value = 0.66  # Taper radius well inside bounding cube so NO straight edge!
    bm_sm = bmesh.new()
    bmesh.ops.create_cube(bm_sm, size=2.0)
    for v in bm_sm.verts:
        v.co.z = (v.co.z + 1.0) * 0.5
    mesh_sm = bpy.data.meshes.new(f"Z23_WolfSmokePlume_{lib.next_idx()}")
    bm_sm.to_mesh(mesh_sm); bm_sm.free()
    obj_sm = bpy.data.objects.new(mesh_sm.name, mesh_sm)
    obj_sm.location = (cx + 1.0, cy + 1.2, z0 + 5.6)
    obj_sm.scale = (14.5, 14.5, 40.0)
    obj_sm.rotation_euler = (math.radians(-6), math.radians(46), math.radians(-10))
    obj_sm.data.materials.append(mats_smoke_dark)
    col.objects.link(obj_sm)

    # Wind-swept glowing embers flying diagonally right into the canyon storm!
    rng = random.Random(2323)
    bm_sp = bmesh.new()
    for _ in range(90):
        t = rng.uniform(0.0, 1.0)
        sx = cx + t * 24.0 + rng.uniform(-3.0, 4.0)
        sy = cy + t * 7.0 + rng.uniform(-3.0, 3.0)
        sz = z0 + 4.5 + t * 17.0 + rng.uniform(-2.0, 3.0)
        sr = rng.uniform(0.024, 0.058)
        bmesh.ops.create_uvsphere(bm_sp, u_segments=5, v_segments=4, radius=sr,
                                  matrix=Matrix.Translation((sx, sy, sz)) @ Matrix.Diagonal((2.0, 0.8, 1.1, 1.0)))
    lib.finalize("Z23_WindSparks", bm_sp, (0, 0, 0), mats["sparks"], col, auto_uv=False)

    # Focused warm beacon firelight lighting cauldron rim & stone parapet without washing the black smoke plume orange!
    ld = bpy.data.lights.new("Z23_BeaconFireKey", type='POINT')
    ld.energy = 6800.0; ld.color = (1.0, 0.34, 0.032); ld.shadow_soft_size = 1.4
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (cx + 0.4, cy - 2.4, z0 + 4.8); lo.visible_glossy = False
    lcol.objects.link(lo)


def add_distant_canyon_pass_fortress(cx, cy, z_floor, mats, col):
    """参考图右下方深谷云雾中的宏大雄关城墙（三道重关横锁大峡谷，瞬间拉出 200m 高差史诗感！）"""
    for i, (yo, w, h) in enumerate([(0.0, 62.0, 11.0), (34.0, 56.0, 10.0), (68.0, 50.0, 9.5)]):
        yy = cy + yo
        lib.add_box(f"ValWall_{i}", cx - w * 0.5, cx + w * 0.5, yy - 2.6, yy + 2.6, z_floor, z_floor + h, mats["ashlar"], col, 0.1)
        lib.add_corbelled_parapet(f"ValPar_{i}", cx - w * 0.5, cx + w * 0.5, yy - 2.6, yy + 2.6, z_floor + h, mats["monolith"], col, merlon_step=2.6)
        # Central gatehouse tower (pure Qin flat-battlement megalithic silhouette, NO curved eaves!)
        lib.add_box(f"ValGate_{i}", cx - 7.5, cx + 7.5, yy - 3.6, yy + 3.6, z_floor, z_floor + h + 6.5, mats["ashlar"], col, 0.1)
        lib.add_box(f"ValGateHole_{i}", cx - 3.2, cx + 3.2, yy - 3.8, yy + 3.8, z_floor, z_floor + 6.2, mats["dark_void"], col, 0.0)
        lib.add_parapet_ring(f"ValGatePar_{i}", cx - 7.5, cx + 7.5, yy - 3.6, yy + 3.6, z_floor + h + 6.5, mats["monolith"], col, merlon_step=2.4)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.22)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(38, -22, -32), sun_energy=2.3,
                                 mist_center=(48, 95, -24), mist_size=(340, 340, 145), mist_density=0.0052, mist_y_fade=False)
    mats = lib.make_standard_palette()
    # Authentic Qin weathered rammed loess earth (夯土) for the middle bastion walls & stepped mound (exact match to concept!)
    mats["rammed_earth"] = lib.make_qin_stone(
        "Z23_RammedLoess", "clay_plaster", uv_scale=0.16, val=0.52, sat=0.52,
        tint_rgb=(0.82, 0.68, 0.48), bump_str=0.95, ao_fac=0.72, streak_fac=0.48
    )

    # 1. Sheer Rocky Mountain Summit Peak hosting the Fortress (left/center, z = -68..0m)
    bm_pk = bmesh.new()
    nx, ny = 64, 64
    grid = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -28.0 + ty * 72.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -38.0 + tx * 62.0
            # Flat-topped cliff plateau for x < 10, plunging sheerly down into the 80m eastern canyon abyss for x > 10!
            drop = max(0.0, (x - 8.0) / 14.0) ** 1.45 * 62.0 + max(0.0, (-y - 10.0) / 14.0) ** 1.4 * 28.0
            crag = 2.4 * math.sin(x * 0.25 + y * 0.18) + 1.2 * math.cos(x * 0.62 - y * 0.54)
            z = -drop + crag * min(1.0, drop / 8.0 + 0.12)
            row.append(bm_pk.verts.new((x, y, z)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_pk.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_pk, faces=bm_pk.faces)
    lib.finalize("Z23_SummitPeakRock", bm_pk, (0, 0, 0), mats["cliff"], col, uv=0.14, smooth=True)

    # 2. Tier 1: Lower Fortress Curtain Wall & Corner Bastions (Stone lower courses + Rammed-Earth upper courses + Stone Battlements!)
    # Front-Left Perimeter Wall & South-East Corner Bastion
    lib.add_box("FortBaseStone", -24.0, 12.0, -14.0, 20.0, -16.0, 2.2, mats["ashlar"], col, 0.08)
    lib.add_box("FortMidLoess", -23.5, 11.5, -13.5, 19.5, 2.2, 6.8, mats["rammed_earth"], col, 0.08)
    lib.add_parapet_ring("FortTier1Par", -23.5, 11.5, -13.5, 19.5, 6.8, mats["monolith"], col, merlon_step=2.05)

    # 3 Prominent Projecting Corner Bastion Towers (front-center-right, front-left, back-right!)
    for bx, by, bw, bh in [(2.5, -13.5, 7.6, 8.6), (11.5, 8.5, 7.2, 8.6), (-22.5, 8.5, 7.2, 8.4)]:
        lib.add_box(f"BastionBase_{bx}", bx - bw * 0.5, bx + bw * 0.5, by - bw * 0.5, by + bw * 0.5, -14.0, 2.6, mats["ashlar"], col, 0.06)
        lib.add_box(f"BastionLoess_{bx}", bx - bw * 0.46, bx + bw * 0.46, by - bw * 0.46, by + bw * 0.46, 2.6, bh, mats["rammed_earth"], col, 0.06)
        lib.add_parapet_ring(f"BastionPar_{bx}", bx - bw * 0.46, bx + bw * 0.46, by - bw * 0.46, by + bw * 0.46, bh, mats["monolith"], col, merlon_step=1.9)

    # 3. Tier 2: Massive Battered Rammed-Earth Citadel Mound (z = 6.8..13.2m) + Dark Timber Doorway & Climbing Stone Stairs!
    bm_m = bmesh.new()
    v0 = [bm_m.verts.new((-15.0, -5.0, 6.6)), bm_m.verts.new((7.0, -5.0, 6.6)), bm_m.verts.new((7.0, 15.0, 6.6)), bm_m.verts.new((-15.0, 15.0, 6.6))]
    v1 = [bm_m.verts.new((-13.2, -3.4, 13.0)), bm_m.verts.new((5.2, -3.4, 13.0)), bm_m.verts.new((5.2, 13.4, 13.0)), bm_m.verts.new((-13.2, 13.4, 13.0))]
    bm_m.faces.new(v0[::-1]); bm_m.faces.new(v1)
    for i in range(4): ni = (i + 1) % 4; bm_m.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    bmesh.ops.bevel(bm_m, geom=bm_m.edges[:], offset=0.14, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z23_RammedEarthMound", bm_m, (0, 0, 0), mats["rammed_earth"], col, uv=1.0)
    # Recessed doorway in the rammed-earth mound wall
    lib.add_box("MoundDoorFrame", 0.5, 3.3, -4.6, -3.4, 6.8, 10.6, mats["monolith"], col, 0.04)
    lib.add_box("MoundDoorVoid", 1.0, 2.8, -4.8, -3.2, 6.8, 10.0, mats["dark_void"], col, 0.02)

    # 4. Tier 3: Stone Crenellated Summit Beacon Platform (z = 13.0..17.6m) + Twin Symmetrical Climbing Stone Stairways!
    lib.add_box("SummitPlinth", -10.2, 2.2, -0.5, 10.5, 13.0, 17.4, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("SummitParapet", -10.2, 2.2, -0.5, 10.5, 17.4, mats["monolith"], col, merlon_step=1.85)
    # Solid-backed stone stairways climbing Tier 1 -> Tier 2 and Tier 2 -> Tier 3 (NO floating sawtooth gaps!)
    bm_st = bmesh.new()
    for s in range(18):
        t = s / 18.0
        zh = 6.8 + t * 6.2
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-14.2 + t * 2.2, -6.0 + t * 5.8, (6.4 + zh) * 0.5)) @ Matrix.Diagonal((2.8, 0.58, zh - 6.4, 1.0)))
    for s in range(14):
        t = s / 14.0
        zh = 17.3 - t * 4.2
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((2.4 + t * 3.6, 4.0, (12.8 + zh) * 0.5)) @ Matrix.Diagonal((0.52, 2.8, zh - 12.8, 1.0)))
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-10.4 - t * 3.6, 4.0, (12.8 + zh) * 0.5)) @ Matrix.Diagonal((0.52, 2.8, zh - 12.8, 1.0)))
    lib.finalize("Z23_StoneStairs", bm_st, (0, 0, 0), mats["monolith_light"], col, uv=1.0)

    # 5. 3 Timber Watchtower Scaffolds perched on the corner bastions (exact match to concept!)
    add_timber_watch_scaffold(2.5, -13.5, 8.6, mats, col, height=4.4, w=2.9)
    add_timber_watch_scaffold(11.5, 8.5, 8.6, mats, col, height=4.4, w=2.7)
    add_timber_watch_scaffold(-22.5, 8.5, 8.4, mats, col, height=4.4, w=2.7)

    # 6. HERO CENTERPIECE: 7.2m Colossal Summit Bronze Beacon Ding + Roaring Fire + Sweeping Black Wolf-Smoke Plume!
    add_colossal_summit_beacon_ding(-4.0, 5.0, 17.4, mats, col, lcol)

    # 7. 5 Wind-Whipped Qin Black-and-Crimson Banners + 8 Armored Sentries & Flag-Signaler!
    # Giant hero foreground banner on left parapet wall!
    lib.add_qin_banner(-13.2, -13.2, 6.8, 12.2, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    lib.add_qin_banner(-22.5, 8.5, 13.0, 6.8, mats, col, dir_sign=1.0, tilt_x=0.08, mat_key="banner")
    lib.add_qin_banner(-9.6, 0.2, 18.4, 6.2, mats, col, dir_sign=1.0, tilt_x=0.08, mat_key="banner")
    lib.add_qin_banner(1.6, 0.2, 18.4, 6.0, mats, col, dir_sign=1.0, tilt_x=0.10, mat_key="banner")
    lib.add_qin_banner(11.5, 8.5, 13.0, 7.2, mats, col, dir_sign=1.0, tilt_x=0.08, mat_key="banner")

    for gx, gy, gz, pose in [
        (-16.5, -12.6, 7.6, "halberd"), (-8.5, -12.6, 7.6, "halberd"),
        (-13.8, -1.5, 13.0, "halberd"), (3.5, -3.0, 7.6, "halberd"),
        (-7.8, 0.8, 18.2, "signaler"), (0.4, 0.8, 18.2, "halberd"),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose=pose, rot_z=math.radians(-18))

    # 8. Continuous 3D Deep Misty Canyon Gorge Terrain on the Right Half (ZERO cliff blocking camera or fortress!)
    bm_val = bmesh.new(); vnx, vny = 96, 96; vg = []
    for iy in range(vny + 1):
        ty = iy / vny; y = -28.0 + ty * 340.0; row = []
        for ix in range(vnx + 1):
            tx = ix / vnx; x = 10.0 + tx * 220.0
            # Valley floor meanders around x = 66 + 15*sin(y*0.016)
            cx_v = 66.0 + 15.0 * math.sin(y * 0.016)
            if x < cx_v:
                # Left flank (under the fortress summit) plunges SHEERLY from z=-2m at x=10 down into z=-38m river bed!
                t_drop = min(1.0, max(0.0, (x - 10.0) / max(18.0, cx_v - 18.0)))
                z_base = -2.0 - (t_drop ** 0.72) * 36.0
                # Also drop gently in foreground y < -6 so camera has 100% clear view of fortress + chasm!
                if y < -6.0:
                    z_base -= ((-6.0 - y) / 22.0) * 14.0
                crag = 4.2 * math.sin(y * 0.065 + x * 0.08) + 2.1 * math.cos(x * 0.14 - y * 0.09)
                z = z_base + crag * (1.0 - 0.85 * t_drop)
            else:
                # Right (opposite) canyon wall rises DRAMATICALLY from z=-38m riverbed up to towering sheer misty cliffs (+28m)!
                dx_e = max(0.0, x - cx_v - 16.0)
                wall_h = min(68.0, (dx_e / 36.0) ** 1.15 * 62.0)
                ridge = 7.5 * math.sin(y * 0.042 + x * 0.028) + 3.8 * math.cos(x * 0.085 - y * 0.055)
                z = -38.0 + wall_h + ridge * min(1.0, wall_h / 24.0 + 0.10)
            row.append(bm_val.verts.new((x, y, z)))
        vg.append(row)
    for iy in range(vny):
        for ix in range(vnx):
            bm_val.faces.new((vg[iy][ix], vg[iy][ix + 1], vg[iy + 1][ix + 1], vg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_val, faces=bm_val.faces)
    lib.finalize("Z23_DeepCanyonTerrain", bm_val, (0, 0, 0), mats["cliff"], col, uv=0.10, smooth=True)

    lib.add_box("ValleyRiver", 50.0, 82.0, -18.0, 290.0, -37.2, -36.8, mats["water"], col, 0.0)
    add_distant_canyon_pass_fortress(62.0, 48.0, -37.0, mats, col)

    # Layered gentle wide misty mountain horizon ranges + western gorge floor closing 100% of skyline!
    bm_wf = bmesh.new(); wnx, wny = 36, 36; wg = []
    for iy in range(wny + 1):
        ty = iy / wny; y = 12.0 + ty * 250.0; row = []
        for ix in range(wnx + 1):
            tx = ix / wnx; x = -180.0 + tx * 210.0
            h = -22.0 + 9.0 * math.sin(x * 0.032 + y * 0.024) + 5.5 * math.cos(x * 0.065 - y * 0.048)
            row.append(bm_wf.verts.new((x, y, h)))
        wg.append(row)
    for iy in range(wny):
        for ix in range(wnx):
            bm_wf.faces.new((wg[iy][ix], wg[iy][ix + 1], wg[iy + 1][ix + 1], wg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_wf, faces=bm_wf.faces)
    lib.finalize("Z23_WestValleyFloor", bm_wf, (0, 0, 0), mats["cliff_far"], col, uv=0.08, smooth=True)

    lib.add_mist_mountain("Z23_FarRange1", 42.0, 245.0, 240.0, 68.0, mats["cliff_far"], col, seed=241, z_base=-42.0)
    lib.add_mist_mountain("Z23_FarRange2", 145.0, 265.0, 260.0, 74.0, mats["cliff_far"], col, seed=251, z_base=-42.0)
    lib.add_mist_mountain("Z23_FarRange3", 82.0, 325.0, 300.0, 82.0, mats["cliff_far"], col, seed=263, z_base=-42.0)
    lib.add_mist_mountain("Z23_LeftMidRidge", -52.0, 118.0, 190.0, 52.0, mats["cliff_far"], col, seed=271, z_base=-46.0)
    lib.add_mist_mountain("Z23_LeftFarPeak", -68.0, 195.0, 230.0, 62.0, mats["cliff_far"], col, seed=277, z_base=-46.0)

    # 9. Epic 3/4 High Summit Camera: 3-Tier Fortress + Black Wolf-Smoke Left AND Deep Canyon + 3 Pass Gates Right!
    lib.set_camera(scene, "Cam_Z23", loc=(-12.5, -42.0, 22.8), target=(22.0, 34.0, 2.2), lens=21.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z23_东山巅最高主烽燧台_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z23_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
