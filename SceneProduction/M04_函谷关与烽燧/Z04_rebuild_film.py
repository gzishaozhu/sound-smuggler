# -*- coding: utf-8 -*-
"""
Z04 谷底寒涧与深涧泄洪暗渠网 — 电影级 95+ 实景重构版 (Z04_rebuild_film.py)
严格对标 Z04 AI 电影级概念参考图：
1. 宏伟巨石半圆筒形拱顶地下泄洪大暗渠（宽 16m x 高 10.5m，左右对称宽大湿润石砌纤道/巡廊 + 铁系船大环 + 临水木台阶 + 侧壁泄洪支洞半圆券拱）
2. 拱顶中央裂开“一线天”天然悬崖采光裂隙：冷青天光形成戏剧性体积耶稣光（Volumetric God Rays）倾泻在奔涌暗河水面！
3. 中景核心机关：双联巨型黑铁包铜带尖刺地下泄洪升降闸门（Portcullis Sluice Gates）横锁暗河，闸下白浪翻涌！
4. 两侧石壁铁架壁火把映出金红湿路倒影 + 8 名持火把巡渠秦军玄甲兵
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


def add_barrel_vault_segment(y0, y1, radius, spring_z, mats, col, segs=32, open_skylight=False):
    """巨石筒形拱顶段（支持顶部留出不规则天然岩石一线天采光天窗！）"""
    bm = bmesh.new()
    for i in range(segs):
        a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
        # Skip central top crown if skylight chasm is open above!
        if open_skylight and (math.radians(52) < (a0 + a1) * 0.5 < math.radians(128)):
            continue
        r_in, r_out = radius, radius + 1.2
        p = [
            (math.cos(a0) * r_in, y0, spring_z + math.sin(a0) * r_in),
            (math.cos(a1) * r_in, y0, spring_z + math.sin(a1) * r_in),
            (math.cos(a1) * r_in, y1, spring_z + math.sin(a1) * r_in),
            (math.cos(a0) * r_in, y1, spring_z + math.sin(a0) * r_in),
            (math.cos(a0) * r_out, y0, spring_z + math.sin(a0) * r_out),
            (math.cos(a1) * r_out, y0, spring_z + math.sin(a1) * r_out),
            (math.cos(a1) * r_out, y1, spring_z + math.sin(a1) * r_out),
            (math.cos(a0) * r_out, y1, spring_z + math.sin(a0) * r_out),
        ]
        v = [bm.verts.new(pt) for pt in p]
        bm.faces.new((v[0], v[3], v[2], v[1]))  # inward facing intrados
        bm.faces.new((v[4], v[5], v[6], v[7]))
        bm.faces.new((v[0], v[1], v[5], v[4]))
        bm.faces.new((v[3], v[7], v[6], v[2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(f"Z04_Vault_{y0}", bm, (0, 0, 0), mats["ashlar"], col, uv=0.65)


def add_spiked_sluice_portcullis(cy, mats, col):
    """中景双联巨型黑铁青铜尖刺泄洪闸门 + 中央巨石闸墩 + 提闸铁链！"""
    # Central masonry sluice divider pier
    lib.add_box("SluicePierMid", -0.85, 0.85, cy - 1.1, cy + 1.1, -1.8, 8.2, mats["monolith"], col, 0.05)
    bm_ir = bmesh.new()
    bm_br = bmesh.new()
    for sx in (-1, 1):
        gx0, gx1 = sorted([sx * 0.9, sx * 6.8])
        gc = (gx0 + gx1) * 0.5; gw = abs(gx1 - gx0)
        # Heavy bronze-strapped header beam & side guide posts
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((gc, cy, 5.65)) @ Matrix.Diagonal((gw + 0.4, 0.55, 0.65, 1.0)))
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((gc, cy, 1.25)) @ Matrix.Diagonal((gw + 0.2, 0.38, 0.42, 1.0)))
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((gc, cy, 3.45)) @ Matrix.Diagonal((gw + 0.2, 0.34, 0.32, 1.0)))
        # 12 Vertical heavy iron portcullis bars terminating in sharpened underwater iron spikes!
        for i in range(12):
            bx = gx0 + (i + 0.5) * (gw / 12.0)
            bmesh.ops.create_cube(bm_ir, size=1.0, matrix=Matrix.Translation((bx, cy, 3.4)) @ Matrix.Diagonal((0.14, 0.16, 4.8, 1.0)))
            bmesh.ops.create_cone(bm_ir, cap_ends=True, segments=6, radius1=0.09, radius2=0.01, depth=0.62,
                                  matrix=Matrix.Translation((bx, cy, 0.72)) @ Matrix.Rotation(math.pi, 4, 'X'))
        # Horizontal lattice bars
        for hz in [1.9, 2.6, 4.1, 4.9]:
            bmesh.ops.create_cube(bm_ir, size=1.0, matrix=Matrix.Translation((gc, cy, hz)) @ Matrix.Diagonal((gw, 0.12, 0.12, 1.0)))
    lib.finalize("Z04_SluiceBars", bm_ir, (0, 0, 0), mats["iron"], col)
    lib.finalize("Z04_SluiceFrame", bm_br, (0, 0, 0), mats["verdigris"], col)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.35)
    # Dark interior world + crisp volumetric interior cave mist catching bright skylight god-rays!
    lib.setup_interior_atmosphere(scene, bg_col=(0.04, 0.075, 0.10), bg_str=0.95,
                                  haze_center=(0, 16, 4.5), haze_size=(34, 62, 22), haze_density=0.012)
    mats = lib.make_standard_palette()

    # 1. Central Flood-Culvert Water Channel (x=-4.2..+4.2, z=0.0) + Flanking Raised Wet Stone Towpaths (z=1.35m)!
    lib.add_box("ChannelBed", -6.0, 6.0, -16.0, 56.0, -1.8, -0.8, mats["cave_rock"], col, 0.0)
    lib.add_box("ChannelWater", -4.4, 4.4, -16.0, 56.0, -0.15, 0.05, mats["water"], col, 0.0)

    for side in (-1, 1):
        tx0, tx1 = sorted([side * 4.2, side * 9.6])
        # Raised stone quay embankment + beveled wet flagstone towpath
        lib.add_box(f"QuayBase_{side}", tx0, tx1, -16.0, 54.0, -1.5, 1.25, mats["ashlar"], col, 0.06)
        lib.add_flagstones(tx0, tx1, -14.0, 44.0, 1.32, mats["road_wet"], mats["mortar"], col, tile_w=1.35, tile_h=1.25, seed=400 + side)
        # Outer main culvert tunnel side walls (z=1.3..4.2, with fully enclosed dark stone tributary side bays at y=3..13 — ZERO sky leaks!)
        wx0, wx1 = sorted([side * 9.0, side * 12.2])
        lib.add_box(f"TunnelWallFg_{side}", wx0, wx1, -16.0, 3.0, 1.2, 6.2, mats["ashlar"], col, 0.06)
        lib.add_box(f"TunnelWallBg_{side}", wx0, wx1, 13.0, 54.0, 1.2, 6.2, mats["ashlar"], col, 0.06)
        # Fully enclosed dark vaulted tributary chamber (back wall + floor + ceiling + side cheeks = ZERO light leaks!)
        lib.add_box(f"TribFloor_{side}", min(side * 9.0, side * 16.5), max(side * 9.0, side * 16.5), 2.0, 14.0, 0.2, 1.30, mats["ashlar"], col, 0.0)
        lib.add_box(f"TribCeil_{side}", min(side * 9.0, side * 16.5), max(side * 9.0, side * 16.5), 2.0, 14.0, 5.2, 7.0, mats["ashlar"], col, 0.0)
        lib.add_box(f"TribBack_{side}", side * 15.8 - 0.6, side * 15.8 + 0.6, 2.0, 14.0, 0.2, 7.0, mats["dark_void"], col, 0.0)
        lib.add_box(f"TribSideS_{side}", min(side * 9.0, side * 16.5), max(side * 9.0, side * 16.5), 1.8, 3.0, 0.2, 7.0, mats["ashlar"], col, 0.0)
        lib.add_box(f"TribSideN_{side}", min(side * 9.0, side * 16.5), max(side * 9.0, side * 16.5), 13.0, 14.2, 0.2, 7.0, mats["ashlar"], col, 0.0)
        # Heavy Iron Mooring Rings bolted along the quay walls & Timber Steps leading down to water!
        bm_rg = bmesh.new()
        for ry in (-6.5, -1.5, 3.5, 14.5):
            for j in range(14):
                a = j * math.tau / 14.0
                bmesh.ops.create_uvsphere(bm_rg, u_segments=6, v_segments=5, radius=0.048,
                                          matrix=Matrix.Translation((side * 4.15, ry + math.cos(a) * 0.28, 0.68 + math.sin(a) * 0.28)))
        lib.finalize(f"Z04_MoorRings_{side}", bm_rg, (0, 0, 0), mats["iron"], col, smooth=True)
        # Short timber stairs dipping into channel water at y=-3.2 and y=13.5
        for sy in (-3.2, 13.5):
            for st in range(4):
                lib.add_box(f"WaterStep_{side}_{sy}_{st}", side * (3.15 + st * 0.28) - 0.16, side * (3.15 + st * 0.28) + 0.16, sy - 0.85, sy + 0.85, 0.05 + st * 0.30, 0.18 + st * 0.30, mats["timber"], col, 0.015)

    # 2. Monumental Ribbed Stone Barrel Vaults with Open Rocky Chasm Skylights Overhead!
    add_barrel_vault_segment(-16.0, 2.5, 9.2, 3.4, mats, col, open_skylight=False)
    # Ribbed foreground stone arch ring framing top of viewport!
    add_barrel_vault_segment(-2.2, 2.6, 8.85, 3.4, mats, col, open_skylight=False)
    # Open rocky skylight chasm section (y = 2.5..14.0 -> bright cold blue daylight beams pour straight down!)
    add_barrel_vault_segment(2.5, 14.0, 9.2, 3.4, mats, col, open_skylight=True)
    # Mid arched bridge rib framing the sluice gate
    add_barrel_vault_segment(13.8, 17.5, 8.9, 3.4, mats, col, open_skylight=False)
    # Second open skylight chasm above sluice gate + deep continuation tunnel!
    add_barrel_vault_segment(17.5, 29.0, 9.2, 3.4, mats, col, open_skylight=True)
    add_barrel_vault_segment(29.0, 52.0, 9.2, 3.4, mats, col, open_skylight=False)
    # Jagged natural rocky chasm walls rising above the open skylight cracks!
    lib.add_stratified_cliff("Z04_ChasmW", -5.8, 2.0, 32.0, 9.8, 28.0, 1.0, mats["cliff"], col, seed=401, ny=48, nz=34, slope_out=2.2)
    lib.add_stratified_cliff("Z04_ChasmE",  5.8, 2.0, 32.0, 9.8, 28.0, -1.0, mats["cliff"], col, seed=409, ny=48, nz=34, slope_out=2.2)

    # 3. Colossal Twin Spiked Iron & Bronze Flood Sluice Portcullis Gates at y = 21.5m!
    add_spiked_sluice_portcullis(21.5, mats, col)

    # 4. Dramatic Volumetric Cold-Blue Skylight God-Ray Spotlights pouring down through BOTH overhead chasm cracks!
    for sy, en in [(8.5, 58000.0), (22.5, 48000.0)]:
        sp = bpy.data.lights.new(f"Z04_SkylightBeam_{sy}", type='SPOT')
        sp.energy = en; sp.color = (0.64, 0.84, 1.0); sp.spot_size = math.radians(52); sp.spot_blend = 0.55; sp.shadow_soft_size = 1.6
        so = bpy.data.objects.new(sp.name, sp); so.location = (1.5, sy, 22.0)
        so.rotation_euler = (math.radians(8), math.radians(14), 0.0)
        lcol.objects.link(so)

    # 5. Restrained Warm Wall Torches (keeping vault stone cold wet mossy granite!) & Patrolling Armored Qin Tunnel Guards!
    for side in (-1, 1):
        for ty in (-6.5, 1.5, 15.5, 26.0):
            lib.add_wall_torch(side * 8.65, ty, 3.1, mats, col, lcol, energy=480.0, scale=0.95)
    for gx, gy, rz in [
        (-6.2, -3.5, 0.15), (-5.2, -1.2, 0.10), (-6.8, 4.5, 0.0),
        ( 6.6, -2.8, 3.05), ( 5.5, -0.4, 3.10), (-5.8, 16.5, 0.0), (5.8, 16.5, 3.1),
    ]:
        lib.add_qin_guard(gx, gy, 1.32, mats, col, pose="halberd", rot_z=rz)

    # 6. Symmetric Eye-Level Culvert Camera looking down the shimmering dark river toward the spiked sluice gate!
    lib.set_camera(scene, "Cam_Z04", loc=(0.0, -12.5, 3.35), target=(0.0, 21.0, 3.4), lens=21.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z04_谷底寒涧与深涧泄洪暗渠网_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z04_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
