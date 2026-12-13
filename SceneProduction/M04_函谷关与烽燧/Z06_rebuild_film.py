# -*- coding: utf-8 -*-
"""
Z06 西崖验鼓律令署与小篆碑崖 — 电影级 95+ 实景重构版 (Z06_rebuild_film.py)
严格对标 Z06 AI 电影级概念参考图：
1. 凿山而成的西绝壁巨石拱廊厅：右侧两道高耸天然岩石拱洞直面百丈云雾大峡谷与远山烽火！
2. 左侧石壁核心奇观：满刻秦代小篆律令碑文（程序化高浮雕篆文阴刻法线/色阶）+ 悬壁氧化铜绿青铜传声测试总管（带 3 组旋转闸阀与 4 个小喇叭口）
3. 厅内叙事：3 张重木公案、竹简卷轴堆与摇曳青铜油灯 + 4 名伏案记录律令官吏 + 厅中木架验音战鼓与两名敲鼓验声官员 + 3 座高/矮脚青铜火盆
4. 远景右侧百丈云雾深峡 + 崖巅炽燃烽燧台
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def make_seal_script_stele_mat():
    """程序化竖排秦小篆阴刻石碑材质（冷青花岗岩底 + 竖行密集暗凹篆书纹路！）"""
    m = lib.make_qin_stone("Z06_SealSteleStone", "rock_08", uv_scale=0.30, val=0.44, sat=0.10, tint_rgb=(0.56, 0.70, 0.78), bump_str=0.55)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Vertical columns of dense Qin Xiaozhuan seal-script strokes via Voronoi + Wave masking!
    wv_col = nt.nodes.new("ShaderNodeTexWave"); wv_col.wave_type = 'BANDS'; wv_col.bands_direction = 'Y'
    wv_col.inputs["Scale"].default_value = 3.6
    nt.links.new(tc.outputs["Object"], wv_col.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 9.5
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    cr_v = nt.nodes.new("ShaderNodeValToRGB")
    cr_v.color_ramp.elements[0].position = 0.04; cr_v.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    cr_v.color_ramp.elements[1].position = 0.14; cr_v.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor.outputs["Distance"], cr_v.inputs["Fac"])
    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.22; cr_c.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_c.color_ramp.elements[1].position = 0.36; cr_c.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wv_col.outputs["Fac"], cr_c.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(cr_v.outputs["Color"], mul.inputs[0]); nt.links.new(cr_c.outputs["Color"], mul.inputs[1])
    # Darken carved strokes & push into Bump!
    old_col_link = bsdf.inputs["Base Color"].links[0].from_socket
    mix_s = nt.nodes.new("ShaderNodeMix"); mix_s.data_type = 'RGBA'
    mix_s.inputs[7].default_value = (0.015, 0.018, 0.022, 1.0)
    nt.links.new(mul.outputs["Value"], mix_s.inputs["Factor"]); nt.links.new(old_col_link, mix_s.inputs[6])
    nt.links.new(mix_s.outputs[2], bsdf.inputs["Base Color"])
    old_nrm_link = bsdf.inputs["Normal"].links[0].from_socket
    bp2 = nt.nodes.new("ShaderNodeBump"); bp2.invert = True; bp2.inputs["Strength"].default_value = 0.72; bp2.inputs["Distance"].default_value = 0.025
    nt.links.new(mul.outputs["Value"], bp2.inputs["Height"]); nt.links.new(old_nrm_link, bp2.inputs["Normal"])
    nt.links.new(bp2.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def add_bronze_acoustic_manifold(x_wall, y0, z0, mats, col):
    """左侧碑崖上的氧化铜绿青铜传声测试总管（弯头 + 主管 + 3 组旋转柄阀门 + 4 个传声测试喇叭口！）"""
    bm = bmesh.new()
    # Main horizontal bronze manifold pipe along Y (y0 -> y0 + 6.8m)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.28, radius2=0.28, depth=6.8,
                          matrix=Matrix.Translation((x_wall + 0.52, y0 + 3.4, z0)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    # Vertical elbow entering rock wall at rear
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.28, radius2=0.28, depth=1.35,
                          matrix=Matrix.Translation((x_wall + 0.52, y0, z0 + 0.65)))
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.31, matrix=Matrix.Translation((x_wall + 0.52, y0, z0)))
    # 3 Valve collars + T-lever handles + wall mounting brackets + 3 side acoustic horn ports + 1 end flared horn!
    for vy in (y0 + 1.5, y0 + 3.6, y0 + 5.5):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.36, radius2=0.36, depth=0.32,
                              matrix=Matrix.Translation((x_wall + 0.52, vy, z0)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
        # Valve stem & horizontal lever handle on top
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.06, radius2=0.06, depth=0.55,
                              matrix=Matrix.Translation((x_wall + 0.52, vy, z0 + 0.45)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.04, radius2=0.04, depth=0.82,
                              matrix=Matrix.Translation((x_wall + 0.52, vy, z0 + 0.72)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
        # Side flared acoustic test nozzle facing +X into hall
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.18, radius2=0.36, depth=0.55,
                              matrix=Matrix.Translation((x_wall + 0.90, vy, z0)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
        # Bracket to stone wall
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x_wall + 0.25, vy, z0 - 0.35)) @ Matrix.Diagonal((0.55, 0.24, 0.55, 1.0)))
    # Flared main end nozzle at y0 + 6.95
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.28, radius2=0.52, depth=0.65,
                          matrix=Matrix.Translation((x_wall + 0.52, y0 + 7.1, z0)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    lib.finalize("Z06_BronzeManifold", bm, (0, 0, 0), mats["verdigris"], col, uv=0.5, smooth=True)


def add_scribe_desk(cx, cy, z0, rot_z, mats, col, lcol):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.82)) @ Matrix.Diagonal((2.15, 0.96, 0.12, 1.0)))
    for sx in (-0.86, 0.86):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, 0, 0.40)) @ Matrix.Diagonal((0.16, 0.78, 0.80, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, -0.78, 0.44)) @ Matrix.Diagonal((1.05, 0.38, 0.08, 1.0)))
    for sx in (-0.42, 0.42):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, -0.78, 0.22)) @ Matrix.Diagonal((0.10, 0.32, 0.44, 1.0)))
    lib.finalize("Z06_ScribeDesk", bm, (cx, cy, z0), mats["timber"], col, uv=0.6, rot=(0, 0, rot_z))
    # Bamboo scrolls & oil lamp flame
    bm_s = bmesh.new()
    for sx in (-0.65, -0.45, 0.55):
        bmesh.ops.create_cone(bm_s, cap_ends=True, segments=8, radius1=0.055, radius2=0.055, depth=0.45,
                              matrix=Matrix.Translation((sx, 0.05, 0.94)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    bmesh.ops.create_cube(bm_s, size=1.0, matrix=Matrix.Translation((0.05, 0.0, 0.90)) @ Matrix.Diagonal((0.68, 0.42, 0.025, 1.0)))
    lib.finalize("Z06_DeskScrolls", bm_s, (cx, cy, z0), mats["bamboo"], col, smooth=True, rot=(0, 0, rot_z))
    # Tiny flickering warm oil-lamp glow on desk!
    ld = bpy.data.lights.new(f"Z06_Lamp_{lib.next_idx()}", type='POINT')
    ld.energy = 240.0; ld.color = (1.0, 0.46, 0.09); ld.shadow_soft_size = 0.14
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (cx + 0.3, cy, z0 + 1.18); lo.visible_glossy = False; lcol.objects.link(lo)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.30)
    lib.setup_outdoor_atmosphere(scene, style="dusk_storm", sun_rot=(42, -26, -42), sun_energy=2.0,
                                 mist_center=(28, 56, -8), mist_size=(160, 180, 76), mist_density=0.0085, mist_y_fade=False)
    mats = lib.make_standard_palette()
    mats["stele"] = make_seal_script_stele_mat()

    # 1. Rock-Cut Cliffside Gallery Floor (x = -7.5..+7.0, y = -8..+24) & Heavy Vaulted Cave Ceiling (z = 6.4..11m)!
    lib.add_flagstones(-7.5, 6.8, -8.0, 24.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.3, tile_h=1.2, seed=606)
    lib.add_box("CliffDropBase", -8.0, 7.2, -9.0, 25.0, -28.0, -0.05, mats["cave_rock"], col, 0.0)
    # Massive rough-hewn rock ceiling overhanging gallery
    lib.add_box("RockCeiling", -9.5, 7.8, -10.0, 26.0, 6.4, 12.5, mats["cave_rock"], col, 0.15)
    # Left Inscribed Qin Law Stele Wall + Engaged Square Stele Pilasters!
    lib.add_box("SteleWallMain", -9.2, -6.2, -9.0, 25.0, 0.0, 6.8, mats["stele"], col, 0.08)
    for py in (-4.8, 3.2, 11.2):
        lib.add_box(f"StelePillar_{py}", -6.4, -5.2, py - 0.72, py + 0.72, 0.0, 6.6, mats["stele"], col, 0.05)

    # 2. Right Cliffside Twin Monumental Rock-Hewn Arched Openings Framing the Misty Canyon Gorge!
    for py in (-5.5, 4.5, 14.8):
        lib.add_box(f"ArchPierE_{py}", 4.6, 7.2, py - 1.35, py + 1.35, -6.0, 6.6, mats["cave_rock"], col, 0.14)
    # Arched rocky soffits bridging between the eastern piers
    for ay in (-0.5, 9.6):
        bm_a = bmesh.new(); segs = 16; ar = 3.8; sp_z = 2.6
        for i in range(segs):
            a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
            y0, z0 = ay + math.cos(a0) * ar, sp_z + math.sin(a0) * ar
            y1, z1 = ay + math.cos(a1) * ar, sp_z + math.sin(a1) * ar
            v = [bm_a.verts.new((4.6, y0, z0)), bm_a.verts.new((4.6, y1, z1)), bm_a.verts.new((4.6, y1, 6.8)), bm_a.verts.new((4.6, y0, 6.8)),
                 bm_a.verts.new((7.2, y0, z0)), bm_a.verts.new((7.2, y1, z1)), bm_a.verts.new((7.2, y1, 6.8)), bm_a.verts.new((7.2, y0, 6.8))]
            bm_a.faces.new((v[0], v[1], v[2], v[3])); bm_a.faces.new((v[5], v[4], v[7], v[6])); bm_a.faces.new((v[0], v[4], v[5], v[1]))
        bmesh.ops.recalc_face_normals(bm_a, faces=bm_a.faces)
        lib.finalize(f"Z06_EastArch_{ay}", bm_a, (0, 0, 0), mats["cave_rock"], col, uv=0.5, smooth=True)

    # 3. Hero Acoustic Props: Bronze Acoustic Test Manifold Pipe + Mounted Qin Inspection War Drum!
    add_bronze_acoustic_manifold(-6.2, -3.4, 2.55, mats, col)
    lib.add_qin_war_drum(1.2, 8.8, 0.0, 1.05, mats, col, rot_z=math.radians(-62))

    # 4. Scribe Tables with Bamboo Scrolls, Officials, Drum Testers & 4 Warm Braziers!
    add_scribe_desk(-2.8, -0.5, 0.0, math.radians(-12), mats, col, lcol)
    add_scribe_desk(-1.8, 3.6, 0.0, math.radians(-8), mats, col, lcol)
    add_scribe_desk(-5.0, -4.6, 0.0, math.radians(4), mats, col, lcol)
    # Officials & Drum Testers & Cliff Sentries
    for gx, gy, gz, pose, rz in [
        (-3.2, -1.2, -0.32, "stand", 0.2), (-2.4, 0.2, -0.32, "stand", 2.9),
        (-2.0, 2.9, -0.32, "stand", 0.1), (-1.4, 4.3, -0.32, "stand", 3.0),
        (-0.2, 8.8, 0.0, "drummer", -1.4), (2.4, 8.4, 0.0, "drummer", 1.5),
        (3.8, 10.6, 0.0, "halberd", 2.8), (4.6, 12.2, 0.0, "halberd", 3.1),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose=pose, rot_z=rz)

    # 4 Restrained Warm Bronze Braziers (cold misty canyon daylight vs crisp warm localized pools!)
    lib.add_ding_brazier(-5.0, -2.6, 0.0, mats, col, lcol, scale=0.66, energy=1150.0, plinth=False)
    lib.add_ding_brazier(-3.6, 7.6, 0.0, mats, col, lcol, scale=0.66, energy=1050.0, plinth=False)
    lib.add_ding_brazier(2.6, 4.2, 0.0, mats, col, lcol, scale=0.70, energy=1100.0, plinth=False)
    lib.add_ding_brazier(4.4, 7.6, 0.0, mats, col, lcol, scale=0.66, energy=980.0, plinth=False)

    # 5. Deep Misty Canyon Cliffs framing BOTH east arches & far north opening + Distant Cliff-Top Smoking Beacon!
    lib.add_stratified_cliff("Z06_FarCliffE", 42.0, -10.0, 145.0, -42.0, 46.0, -1.0, mats["cliff"], col, seed=607, ny=96, nz=68, slope_out=9.0)
    lib.add_mist_mountain("Z06_FarPeak", 18.0, 132.0, 130.0, 62.0, mats["cliff_far"], col, seed=613, z_base=-32.0)
    lib.add_mist_mountain("Z06_FarPeakL", -12.0, 152.0, 110.0, 56.0, mats["cliff_far"], col, seed=619, z_base=-32.0)
    # Distant burning cliff beacon visible right through the main east rock arch!
    lib.add_box("DistBeaconBase", 32.0, 36.0, 66.0, 70.0, 14.0, 18.5, mats["ashlar"], col, 0.08)
    lib.add_vol_fire_volume((34.0, 68.0, 18.2), 2.0, 2.0, 6.2, mats["fire_big"], col)
    ld_b = bpy.data.lights.new("Z06_DistBcnPt", type='POINT'); ld_b.energy = 18000.0; ld_b.color = (1.0, 0.34, 0.03)
    lo_b = bpy.data.objects.new(ld_b.name, ld_b); lo_b.location = (33.0, 66.0, 21.0); lo_b.visible_glossy = False; lcol.objects.link(lo_b)

    # 6. Dramatic Diagonal Interior-to-Canyon Camera matching Z06 Concept Art!
    lib.set_camera(scene, "Cam_Z06", loc=(-3.6, -7.2, 2.55), target=(3.2, 12.0, 2.35), lens=20.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z06_西崖验鼓律令署与小篆碑崖_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z06_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
