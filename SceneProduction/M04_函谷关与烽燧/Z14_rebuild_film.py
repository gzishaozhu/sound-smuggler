# -*- coding: utf-8 -*-
"""
Z14 西脊烽燧前哨台与振旗副台 — 电影级 95+ 实景重构版 (Z14_rebuild_film.py)
严格对标 Z14 AI 电影级概念参考图：
1. 画面左中前景：悬崖山脊之巅的秦制方形前哨烽燧堡（石垒基墙 + 风化夯土中段与排水石槽 + 青石垛口顶台 + 左下接连山脊边墙）
2. 顶台三大核心声视觉节点：
   - 左侧重石门架悬挂青铜绿锈警钟（粗麻绳吊挂）
   - 中前高耸 10.5m 十字木质振旗大桅杆（斜撑木座 + 拉索 + 迎风猎猎裂尾玄黑朱红秦字令旗）
   - 右侧三足铁火盆炽燃烽火 + 斜扫右上方雾山的浓重黑青狼烟！
3. 画面右侧壮阔奇观：云雾深壑间飞架绝壁的百米高空单孔巨石拱桥 + 沿崖凿出的山道 + 谷底蜿蜒寒涧 + 层层冷青雾山远景！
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


def add_stone_bell_gantry(cx, cy, z0, mats, col, rot_z=0.0):
    """参考图顶台左侧粗凿巨石门架与吊挂青铜警钟"""
    bm_f = bmesh.new()
    for sx in (-1.35, 1.35):
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((sx, 0, 1.65)) @ Matrix.Diagonal((0.46, 0.46, 3.30, 1.0)))
        # Angled timber/stone side buttress struts
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((sx, 0.55, 0.95)) @ Matrix.Rotation(math.radians(-28), 4, 'X') @ Matrix.Diagonal((0.28, 0.28, 2.2, 1.0)))
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((sx, -0.55, 0.95)) @ Matrix.Rotation(math.radians(28), 4, 'X') @ Matrix.Diagonal((0.28, 0.28, 2.2, 1.0)))
    bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((0, 0, 3.35)) @ Matrix.Diagonal((3.55, 0.52, 0.48, 1.0)))
    bmesh.ops.bevel(bm_f, geom=bm_f.edges[:], offset=0.03, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z14_BellGantry", bm_f, (cx, cy, z0), mats["monolith"], col, uv=0.7, rot=(0, 0, rot_z))

    # Verdigris bronze warning bell hanging from thick rope
    bm_b = bmesh.new(); segs = 28
    prof = [(0.0, 0.86), (0.14, 0.78), (0.35, 0.66), (0.72, 0.54), (0.92, 0.46), (1.0, 0.22)]
    rings = [[bm_b.verts.new((math.cos(j * math.tau / segs) * r, math.sin(j * math.tau / segs) * r, 0.95 + t * 1.65)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm_b.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm_b.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    lib.finalize("Z14_BronzeBell", bm_b, (cx, cy, z0), mats["verdigris"], col, uv=0.6, smooth=True, rot=(0, 0, rot_z))
    lib.add_box("BellRope", cx - 0.08, cx + 0.08, cy - 0.08, cy + 0.08, z0 + 2.55, z0 + 3.55, mats["rope"], col, 0.01)


def add_signal_flag_mast(cx, cy, z0, mats, col):
    """参考图顶台高耸 10.5m 十字木质振旗大桅杆 + 斜撑底座 + 拉索 + 双色裂尾令旗"""
    bm_m = bmesh.new()
    bmesh.ops.create_cone(bm_m, cap_ends=True, segments=12, radius1=0.22, radius2=0.11, depth=10.4, matrix=Matrix.Translation((0, 0, 5.2)))
    # Top crossyard spar at z = 9.0m
    bmesh.ops.create_cone(bm_m, cap_ends=True, segments=10, radius1=0.09, radius2=0.07, depth=3.6,
                          matrix=Matrix.Translation((0, 0, 9.0)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y') @ Matrix.Rotation(math.radians(14), 4, 'Z'))
    # 4 heavy diagonal wooden base struts
    for ang in (0.4, 1.97, 3.54, 5.11):
        p0 = Vector((math.cos(ang) * 1.15, math.sin(ang) * 1.15, 0.0)); p1 = Vector((math.cos(ang) * 0.16, math.sin(ang) * 0.16, 2.3))
        seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.18, 0.18, seg.length, 1.0)))
    lib.finalize("Z14_SignalMast", bm_m, (cx, cy, z0), mats["timber"], col, uv=0.6, smooth=True)

    # Real Textured Tattered Qin Xiaozhuan '秦' Signal Banner hanging from yardarm (alpha frayed swallowtail!)
    bm_fl = bmesh.new()
    bmesh.ops.create_grid(bm_fl, x_segments=16, y_segments=10, size=1.0)
    uv = bm_fl.loops.layers.uv.verify()
    for f in bm_fl.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
    for v in bm_fl.verts:
        u = v.co.x + 0.5; vv = v.co.y
        v.co.x = 0.18 + u * 4.2
        v.co.z = 8.15 + vv * 1.95 - 0.34 * u * u + math.sin(u * 6.0 + vv * 2.0) * 0.14 * u
        v.co.y = math.sin(u * 5.2) * 0.28 * u
    lib.finalize("Z14_HeroSignalFlag", bm_fl, (cx, cy, z0), mats["banner"], col, smooth=True, auto_uv=False)


def add_high_chasm_arch_bridge(cx, cy, z_deck, span, mats, col):
    """参考图右下方惊险震撼的百米高空跨涧单孔巨石拱桥！"""
    hw = span * 0.5; ar = span * 0.38; spring_z = z_deck - ar - 1.6
    # Main stone spandrel arch body + deep chasm piers plunging to z = z_deck - 42m
    lib.add_stone_arch_wall("Z14_ChasmBridge", cx, cy - 2.6, 5.2, hw, ar, spring_z, z_deck, mats["ashlar"], mats["monolith_light"], col, segs=36)
    for sx in (-1, 1):
        px = cx + sx * (ar + 2.4)
        lib.add_box(f"ChasmPier_{sx}", px - 2.4, px + 2.4, cy - 3.0, cy + 3.0, z_deck - 44.0, spring_z + 1.0, mats["ashlar"], col, 0.08)
    lib.add_box("ChasmBridgeDeck", cx - hw - 10.0, cx + hw + 10.0, cy - 3.0, cy + 3.0, z_deck, z_deck + 0.65, mats["monolith"], col, 0.04)
    for sy in (-2.75, 2.75):
        lib.add_box(f"ChasmBridgeRail_{sy}", cx - hw - 8.0, cx + hw + 8.0, cy + sy - 0.3, cy + sy + 0.3, z_deck + 0.65, z_deck + 1.65, mats["monolith"], col, 0.03)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(40, -20, -30), sun_energy=2.3,
                                 mist_center=(28, 72, -26), mist_size=(260, 260, 115), mist_density=0.0072, mist_y_fade=False)
    mats = lib.make_standard_palette()
    mats["rammed_earth"] = lib.make_qin_stone(
        "Z14_RammedLoess", "clay_plaster", uv_scale=0.16, val=0.52, sat=0.52,
        tint_rgb=(0.82, 0.68, 0.48), bump_str=0.95, ao_fac=0.72, streak_fac=0.48
    )

    # 1. Foreground Ridge Summit Rock + Square Outpost Beacon Bastion (Stone Base + Rammed-Earth Mid + Stone Battlements!)
    bm_rk = bmesh.new(); nx, ny = 56, 56; rg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -22.0 + ty * 60.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -28.0 + tx * 46.0
            drop = max(0.0, (x - 4.0) / 10.0) ** 1.45 * 44.0 + max(0.0, (y - 6.0) / 14.0) ** 1.4 * 26.0
            crag = 2.0 * math.sin(x * 0.28 + y * 0.22) + 1.1 * math.cos(x * 0.58 - y * 0.46)
            row.append(bm_rk.verts.new((x, y, -drop + crag * min(1.0, drop / 8.0 + 0.14))))
        rg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_rk.faces.new((rg[iy][ix], rg[iy][ix + 1], rg[iy + 1][ix + 1], rg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_rk, faces=bm_rk.faces)
    lib.finalize("Z14_RidgeCrag", bm_rk, (0, 0, 0), mats["cliff"], col, uv=0.12, smooth=True)

    # Main square outpost tower (x=-6.2..+4.2, y=-5.4..+5.0)
    lib.add_box("OutpostStoneBase", -6.4, 4.4, -5.6, 5.2, -16.0, 2.2, mats["ashlar"], col, 0.08)
    lib.add_box("OutpostLoessMid", -6.0, 4.0, -5.2, 4.8, 2.2, 6.4, mats["rammed_earth"], col, 0.08)
    # Stone cornice + drainage waterspouts projecting from rammed-earth walls (authentic detail from concept!)
    for spx in (-3.2, 0.8):
        lib.add_box(f"SpoutS_{spx}", spx - 0.16, spx + 0.16, -6.1, -5.1, 5.8, 6.08, mats["monolith_light"], col, 0.02)
    for spy in (-2.4, 1.8):
        lib.add_box(f"SpoutE_{spy}", 3.9, 4.9, spy - 0.16, spy + 0.16, 5.8, 6.08, mats["monolith_light"], col, 0.02)
    lib.add_flagstones(-5.6, 3.6, -4.8, 4.4, 6.55, mats["road_wet"], mats["mortar"], col, tile_w=1.15, tile_h=1.05, seed=140)
    lib.add_parapet_ring("OutpostParapet", -6.1, 4.1, -5.3, 4.9, 6.35, mats["monolith"], col, merlon_step=1.88)
    # Connecting stone ridge curtain wall descending bottom-left!
    lib.add_box("RidgeLinkWall", -14.5, -6.0, -5.6, -3.6, -6.0, 3.6, mats["ashlar"], col, 0.06, rot=(0, -0.26, 0))

    # 2. Deck Hero Props: Stone Bell Gantry + Tall Signal Flag Mast + Iron Tripod Brazier & Dark Diagonal Wolf-Smoke!
    add_stone_bell_gantry(-3.8, -0.2, 6.55, mats, col, rot_z=math.radians(18))
    add_signal_flag_mast(-1.5, -2.5, 6.55, mats, col)
    lib.add_qin_banner(-1.2, 3.8, 6.55, 5.4, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    # Roaring beacon fire brazier on right edge of platform + crisp DARK charcoal smoke plume (NO orange blob!)
    lib.add_ding_brazier(2.2, 0.4, 6.55, mats, col, lcol, scale=1.02, energy=1800.0, sparks=True, fire_key="fire", plinth=False)
    mats_sm = lib.make_volumetric_smoke_plume("Z14_OutpostSmoke", density=2.6, color=(0.030, 0.036, 0.044))
    for nd in mats_sm.node_tree.nodes:
        if nd.type == 'MAP_RANGE':
            if abs(nd.inputs["To Min"].default_value - 2.8) < 0.2:
                nd.inputs["To Min"].default_value = 0.22
            if abs(nd.inputs["To Max"].default_value - 0.96) < 0.05:
                nd.inputs["To Max"].default_value = 0.65
    bm_sm = bmesh.new(); bmesh.ops.create_cube(bm_sm, size=2.0)
    for v in bm_sm.verts: v.co.z = (v.co.z + 1.0) * 0.5
    m_sm = bpy.data.meshes.new(f"Z14_SmokePlume_{lib.next_idx()}"); bm_sm.to_mesh(m_sm); bm_sm.free()
    o_sm = bpy.data.objects.new(m_sm.name, m_sm); o_sm.location = (2.6, 0.8, 8.8); o_sm.scale = (6.8, 6.8, 26.0)
    o_sm.rotation_euler = (math.radians(-6), math.radians(46), math.radians(-8)); o_sm.data.materials.append(mats_sm); col.objects.link(o_sm)

    # Supply crates + 4 Armored Outpost Signalers & Sentries!
    for crx, cry in [(-0.8, 2.2), (0.6, 2.6)]:
        lib.add_box(f"SupplyCrate_{crx}", crx - 0.52, crx + 0.52, cry - 0.42, cry + 0.42, 6.55, 7.25, mats["planks"], col, 0.02)
    lib.add_qin_guard(-2.5, -0.4, 6.55, mats, col, pose="halberd", rot_z=math.radians(-20))
    lib.add_qin_guard(0.5, -3.2, 6.55, mats, col, pose="stand", rot_z=math.radians(-55))
    lib.add_qin_guard(0.7, 0.6, 6.55, mats, col, pose="stand", rot_z=math.radians(-78))
    lib.add_qin_guard(-0.2, 3.2, 6.55, mats, col, pose="stand", rot_z=math.radians(-110))

    # 3. RIGHT-SIDE SPECTACLE: Continuous 3D Deep Misty Canyon Terrain + Dramatic High Single-Arch Stone Bridge (ZERO empty white sky gaps!)
    bm_g = bmesh.new(); gnx, gny = 64, 64; gg = []
    for iy in range(gny + 1):
        ty = iy / gny; y = -45.0 + ty * 320.0; row = []
        for ix in range(gnx + 1):
            tx = ix / gnx; x = -150.0 + tx * 340.0
            cx_v = 32.0 + 12.0 * math.sin(y * 0.018)
            dx = abs(x - cx_v)
            flank = min(64.0, (max(0.0, dx - 14.0) / 42.0) ** 1.18 * 54.0)
            crag = 5.5 * (1.0 - abs(math.sin(x * 0.06 + y * 0.045))) + 2.5 * math.cos(x * 0.12 - y * 0.09)
            # Keep foreground left clear of outpost bastion
            z = -46.0 + flank + crag
            if x < 14.0 and y < 14.0:
                z = min(z, -4.0)
            row.append(bm_g.verts.new((x, y, z)))
        gg.append(row)
    for iy in range(gny):
        for ix in range(gnx):
            bm_g.faces.new((gg[iy][ix], gg[iy][ix + 1], gg[iy + 1][ix + 1], gg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    lib.finalize("Z14_CanyonTerrain", bm_g, (0, 0, 0), mats["cliff"], col, uv=0.07, smooth=True)
    lib.add_box("ChasmRiver", 20.0, 44.0, -10.0, 240.0, -45.4, -44.9, mats["water"], col, 0.0)
    add_high_chasm_arch_bridge(34.0, 24.0, -0.5, 28.0, mats, col)

    # Layered jagged misty Qinling mountain ranges wrapping 180° across the horizon!
    lib.add_mist_mountain("Z14_LeftPeak", -44.0, 105.0, 185.0, 68.0, mats["cliff_far"], col, seed=151, z_base=-46.0)
    lib.add_mist_mountain("Z14_CenterPeak", 22.0, 175.0, 230.0, 66.0, mats["cliff_far"], col, seed=163, z_base=-46.0)
    lib.add_mist_mountain("Z14_FarRange1", 112.0, 155.0, 240.0, 74.0, mats["cliff_far"], col, seed=173, z_base=-46.0)
    lib.add_mist_mountain("Z14_FarRange2", 34.0, 255.0, 290.0, 78.0, mats["cliff_far"], col, seed=181, z_base=-48.0)

    # 4. Concept-Matched Elevated 3/4 Hero Camera: Outpost Bastion Left (50%) + High Stone Arch Bridge & Misty Chasm Right (50%)!
    lib.set_camera(scene, "Cam_Z14", loc=(-12.8, -16.2, 13.8), target=(14.5, 16.0, 2.2), lens=21.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z14_西脊烽燧前哨台与振旗副台_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z14_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
