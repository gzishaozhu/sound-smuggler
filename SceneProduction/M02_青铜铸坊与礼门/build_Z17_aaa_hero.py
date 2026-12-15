# -*- coding: utf-8 -*-
"""
Z17 试音浅水方庭与悬磬石亭 · v2 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库彻底重构，1:1 复刻概念图构图与材质：
- 3/4 斜向悬山茅草重木试音亭（粗黑方木柱+石柱础+屋架山花+粗麻绳缠梁+厚实蓬松茅草双坡顶+屋脊草丛），
  亭中双麻绳悬吊 2.8m 巨型 3D 倒角周代石编磬；
- 6cm 清澈透明浅水方池（清晰透见水底湿润苔藓青石板！+ 巨磬正下方同心声波水纹波纹！）；
- 四周真实块石干砌下沉石阶与高台、自然风化收分夯土断墙（顶部青苔蕨草，彻底消除直角土方块）、
  6 座真实炭火青铜鼎火盆（黑炭+微火+柔烟）与 3 座池边小磬架；
- 真实 CC0 实拍石灰岩群崖与苍松（彻底消除矩形黑岩盒与浮空树盘），中央云雾山谷！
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


def build_z17_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(1702)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=66.0, sun_elev=34.0, sun_azim=-34.0, sun_energy=1.40,
                                 preset="misty_valley", sky_sat=0.34, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=16.0, mist_depth=78.0,
                           mist_color=(0.64, 0.69, 0.68), mist_strength=0.52, exposure=0.04)

    c_ter = cp.make_col("Z17_Pool_Terraces")
    c_pav = cp.make_col("Z17_HeroPavilion")
    c_prp = cp.make_col("Z17_Chimes_Braziers")
    c_nat = cp.make_col("Z17_Cliffs_Pines_CC0")
    c_cam = cp.make_col("Z17_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_sub_flag = cp.make_box_pbr_mat("Z17_SubmergedFlags", "monastery_stone_floor", scale=0.50, sat=0.46, val=0.38, rough_bias=-0.12, bump_str=0.72, moss_tint=0.42, ao_strength=0.72)
    mat_wet_flag = cp.make_box_pbr_mat("Z17_WetWalkway",     "monastery_stone_floor", scale=0.46, sat=0.44, val=0.54, rough_bias=-0.16, bump_str=0.76, wet_puddle=0.56, moss_tint=0.32, ao_strength=0.72, disp_scale=0.022)
    mat_stone    = cp.make_box_pbr_mat("Z17_CycloStone",     "mossy_stone_wall", scale=0.46, sat=0.44, val=0.62, rough_bias=0.02, bump_str=0.84, moss_tint=0.42, ao_strength=0.72, disp_scale=0.035)
    mat_earth    = cp.make_hero_rammed_earth_mat("Z17_RammedEarth", "clay_plaster", "sandstone_cracks", scale=0.36, sat=0.72, val=0.60, ground_z=0.8, disp_scale=0.038)
    mat_wood     = cp.make_box_pbr_mat("Z17_DarkTimber",     "bark_brown_02", scale=0.54, sat=0.40, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch   = cp.make_box_pbr_mat("Z17_ShaggyThatch",   "reed_roof_04", scale=0.54, sat=0.66, val=0.48, rough_bias=0.14, bump_str=0.95, moss_tint=0.28, ao_strength=0.74, disp_scale=0.055)
    mat_rope     = cp.make_box_pbr_mat("Z17_HempRope",       "reed_roof_04", scale=1.50, sat=0.66, val=0.52, rough_bias=0.16, bump_str=0.74, ao_strength=0.65)
    mat_qing     = cp.make_box_pbr_mat("Z17_HeroQingStone",  "rock_face", scale=0.55, sat=0.28, val=0.68, rough_bias=0.02, bump_str=0.78, moss_tint=0.18, ao_strength=0.72, disp_scale=0.022)
    mat_cliff    = cp.make_box_pbr_mat("Z17_LimestoneCliff", "cliff_side", scale=0.18, sat=0.42, val=0.64, rough_bias=0.06, bump_str=0.88, moss_tint=0.45, ao_strength=0.72, disp_scale=0.055)
    mat_bronze   = cp.make_sculpted_bronze_mat("Z17_PatinaBronze")
    mat_mtn      = cp.make_box_pbr_mat("Z17_MistMountain",   "mud_forest", scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.70, ao_strength=0.48)
    mat_water    = cp.make_clear_shallow_water_mat("Z17_AcousticWater", ripple_center=(-0.2, 0.2), ripple_amp=0.16)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z17")

    cc0 = cp.CC0Library()

    # 1. Submerged Wet Flagstone Pool Floor (Z=-0.08m) + Crystal-Clear Shallow Acoustic Water (Z=0.0m)!
    bm_pf = bmesh.new()
    bmesh.ops.create_grid(bm_pf, x_segments=32, y_segments=28, size=1.0)
    bmesh.ops.scale(bm_pf, vec=(11.5, 10.5, 1.0), verts=bm_pf.verts)
    for v in bm_pf.verts:
        v.co.z = -0.08 + 0.012 * math.sin(v.co.x * 1.4) * math.cos(v.co.y * 1.4)
    mpf = bpy.data.meshes.new("Z17_PoolFlagstoneFloor")
    bm_pf.to_mesh(mpf)
    bm_pf.free()
    opf = bpy.data.objects.new("Z17_PoolFlagstoneFloor", mpf)
    for p in opf.data.polygons:
        p.use_smooth = True
    opf.data.materials.append(mat_sub_flag)
    c_ter.objects.link(opf)

    # Clear refractive shallow water surface right above flagstones (Z = -0.015m)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=48, y_segments=40, size=1.0)
    bmesh.ops.scale(bm_w, vec=(11.2, 10.2, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("Z17_ClearShallowWater")
    bm_w.to_mesh(mw)
    bm_w.free()
    ow = bpy.data.objects.new("Z17_ClearShallowWater", mw)
    ow.location = (0, 0, -0.015)
    for p in ow.data.polygons:
        p.use_smooth = True
    ow.data.materials.append(mat_water)
    c_ter.objects.link(ow)

    # 2. Raised Wet Flagstone Perimeter Courtyard Walkways + Cyclopean Pool Curbing + Corner Steps!
    # Back, Left, Right, Foreground walkways at Z=1.05m
    cp.add_box("Deck_Back",  ( 0.0,  9.2, 0.50), (36.0, 9.2, 1.05), (0, 0, 0), mat_wet_flag, c_ter, bevel=0.04)
    cp.add_box("Deck_Left",  (-11.8, 0.0, 0.50), (11.2, 22.0, 1.05), (0, 0, 0), mat_wet_flag, c_ter, bevel=0.04)
    cp.add_box("Deck_Right", ( 11.8, 0.0, 0.50), (11.2, 22.0, 1.05), (0, 0, 0), mat_wet_flag, c_ter, bevel=0.04)
    # Angled foreground left & right stone ledges framing the bottom corners
    cp.add_box("FG_LedgeL", (-6.2, -7.2, 0.25), (4.8, 2.2, 0.65), (0, 0, -32), mat_wet_flag, c_ter, bevel=0.04)
    cp.add_box("FG_LedgeR", ( 5.8, -7.0, 0.25), (6.2, 2.4, 0.65), (0, 0,  26), mat_wet_flag, c_ter, bevel=0.04)

    # Cyclopean stone curbing walls around the sunken water court (with gaps for 2 rear stone stairs!)
    cp.build_cyclopean_wall("Curb_BackL",  (-6.6, 4.65), (-3.8, 4.65), -0.10, 1.18, 0.65, mat_stone, c_ter, rng, course_h=0.28, block_w=0.65)
    cp.build_cyclopean_wall("Curb_BackC",  (-1.3, 4.65), ( 1.8, 4.65), -0.10, 1.18, 0.65, mat_stone, c_ter, rng, course_h=0.28, block_w=0.65)
    cp.build_cyclopean_wall("Curb_BackR",  ( 4.3, 4.65), ( 8.8, 4.65), -0.10, 1.18, 0.65, mat_stone, c_ter, rng, course_h=0.28, block_w=0.65)
    cp.build_cyclopean_wall("Curb_Left",   (-6.5, -6.5), (-6.5, 4.8),  -0.10, 1.18, 0.65, mat_stone, c_ter, rng, course_h=0.28, block_w=0.65)
    cp.build_cyclopean_wall("Curb_Right",  ( 6.5, -6.5), ( 6.5, 4.8),  -0.10, 1.18, 0.65, mat_stone, c_ter, rng, course_h=0.28, block_w=0.65)

    # Two wide stone stairways descending into the water court + foreground left steps
    for sx_c in (-2.55, 3.05):
        for i in range(5):
            cp.add_box(f"PoolStair_{sx_c:+.1f}_{i}", (sx_c, 3.85 + i * 0.34, 0.08 + i * 0.21),
                       (2.55, 0.38, 0.22), (0, 0, 0), mat_stone, c_ter, bevel=0.025)
    for i in range(4):
        cp.add_box(f"FG_LeftStep_{i}", (-5.4 + i * 0.36, -5.2 - i * 0.22, 0.10 + (3 - i) * 0.16),
                   (2.4, 0.38, 0.18), (0, 0, -32), mat_stone, c_ter, bevel=0.025)

    # 3. Eroded Battered Zhou Rammed-Earth Perimeter Walls (organic top erosion, moss/ferns, stone base — NO crisp beige boxes!)
    wall_segs = [
        ("RE_Left",   (-11.5, 6.2), (-5.2, 6.2), 2.35),
        ("RE_MidL",   (-3.6,  6.8), ( 0.2, 6.8), 2.25),
        ("RE_MidR",   ( 1.4,  6.8), ( 5.2, 6.8), 2.25),
        ("RE_Right",  ( 6.8,  6.2), (12.5, 6.2), 2.35),
    ]
    for wn, p0, p1, wh in wall_segs:
        cp.build_cyclopean_wall(f"{wn}_Base", p0, p1, 1.0, 0.42, 0.86, mat_stone, c_ter, rng, course_h=0.24, block_w=0.58)
        cp.build_rammed_earth_wall(wn, p0, p1, 1.38, wh, 0.82, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.22)
        # Crown each rammed-earth wall top with mossy ferns & hanging grass tufts
        for k in range(5):
            t = 0.12 + 0.76 * (k / 4.0)
            wx = p0[0] + (p1[0] - p0[0]) * t
            wy = p0[1] + (p1[1] - p0[1]) * t
            cc0.spawn(rng.choice(["fern", "grass", "shrub"]), f"{wn}_TopVeg_{k}",
                      (wx, wy, 1.38 + wh - 0.20), scale=rng.uniform(0.55, 0.95),
                      rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    # Upper stone stairs behind openings in the rammed-earth walls
    for ux in (-4.4, 6.0):
        for i in range(4):
            cp.add_box(f"UpStair_{ux:+.1f}_{i}", (ux, 5.8 + i * 0.42, 1.15 + i * 0.24),
                       (1.85, 0.45, 0.25), (0, 0, 0), mat_stone, c_ter, bevel=0.025)

    # 4. HERO CENTERPIECE: 3/4-Angled Zhou Gable Thatched Acoustic Pavilion + Colossal 2.75m Suspended Qing!
    pav_yaw = -32.0
    cp.build_zhou_timber_shed("Z17_AcousticPavilion", (-0.15, 0.45, -0.05), 5.0, 3.6, 3.45, 3.45, pav_yaw,
                              mat_wood, mat_thatch, mat_stone, c_pav, n_cols_x=2, gable=True, ridge_h=1.48)
    # Extra prominent dark timber double crossbeams + heavy braided rope wrappings & knots suspending the colossal Qing!
    rz = math.radians(pav_yaw)
    ca, sa = math.cos(rz), math.sin(rz)
    px0, py0 = -0.15, 0.45

    def pav_w(x, y, z):
        return (px0 + x * ca - y * sa, py0 + x * sa + y * ca, z)

    # Heavy central hanging beam across pavilion
    cp.add_box("Pav_HangBeam", pav_w(0, 0, 3.22), (5.5, 0.28, 0.28), (0, 0, pav_yaw), mat_wood, c_pav, bevel=0.025)
    # Double braided rope suspension loops + thick binding wraps on beam
    for sx in (-0.68, 0.68):
        # Rope wraps around overhead crossbeam
        for k in range(4):
            cp.add_cyl(f"BeamWrap_{sx:+.2f}_{k}", pav_w(sx - 0.14 + k * 0.09, -0.16, 3.22),
                       pav_w(sx - 0.14 + k * 0.09, 0.16, 3.22), 0.036, 0.036, mat_rope, c_pav, 7)
        # Double vertical suspension ropes down to Qing eyelets
        cp.add_cyl(f"HeroRopeA_{sx:+.2f}", pav_w(sx - 0.05, 0, 3.16), pav_w(sx * 0.85, 0, 1.85), 0.028, 0.026, mat_rope, c_pav, 7)
        cp.add_cyl(f"HeroRopeB_{sx:+.2f}", pav_w(sx + 0.05, 0, 3.16), pav_w(sx * 0.85, 0, 1.85), 0.028, 0.026, mat_rope, c_pav, 7)
        # Heavy knot collar right above stone chime
        cp.add_cyl(f"HeroKnot_{sx:+.2f}", pav_w(sx * 0.85, 0, 1.72), pav_w(sx * 0.85, 0, 1.98), 0.068, 0.062, mat_rope, c_pav, 8)

    # Colossal 2.75m 3D Beveled Acoustic Limestone Hero Qing Chime suspended low over rippling water!
    hq = cp.build_zhou_qing_stone("Z17_ColossalHeroQing", pav_w(0, 0, 1.24), 2.45, pav_yaw, mat_qing, c_pav, thick=0.14)
    cp.apply_weathering(hq, strength=0.022, subdiv=1, tex_name="Z17_HQDisp", scale=0.35)
    # Tufts of wild grass sprouting naturally along the shaggy thatch ridge (like concept art!)
    for gx in (-1.6, -0.4, 0.9, 1.8):
        cc0.spawn("grass", f"PavRidgeGrass_{gx:+.1f}", pav_w(gx, 0.05, 4.92), scale=0.68, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 5. Three Secondary Perimeter Qing Chime Racks + 6 Cinema-Grade Patinated Zhou Bronze Ding Braziers!
    cp.build_chime_rack("PoolRack_Left",  (-4.95, 2.85, -0.05), 2.35,  14.0, 4, mat_wood, mat_rope, mat_qing, c_prp, height=1.22)
    cp.build_chime_rack("PoolRack_MidR",  ( 1.95, 3.25, -0.05), 2.10, -18.0, 4, mat_wood, mat_rope, mat_qing, c_prp, height=1.18)
    cp.build_chime_rack("PoolRack_Right", ( 5.55, 1.85, -0.05), 2.35, -34.0, 5, mat_wood, mat_rope, mat_qing, c_prp, height=1.22)

    # Stone water plinths + Cinema Bronze Ding Braziers (charcoal + low orange fire + soft smoke wisps!)
    brazier_specs = [
        ("Z17_Ding_FGL",  (-3.55, -4.65, 0.22), 1.05, False, True,  25),
        ("Z17_Ding_FGR",  ( 2.35, -4.55, 0.22), 1.08, True,  True, -22),
        ("Z17_Ding_MidR", ( 5.15, -2.55, 0.22), 0.96, True,  True, -35),
        ("Z17_Ding_UpL",  (-6.25,  5.35, 1.04), 0.92, True,  True,  15),
        ("Z17_Ding_UpR",  ( 7.65,  5.35, 1.04), 0.92, True,  True, -18),
        ("Z17_Ding_MidL", (-4.85, -1.65, 0.16), 0.78, False, False, 12),
    ]
    for bn, bloc, bsc, blit, bsmk, brot in brazier_specs:
        if bloc[2] < 0.5:
            cp.add_box(f"{bn}_Plinth", (bloc[0], bloc[1], 0.08), (1.35, 1.35, 0.28), (0, 0, brot), mat_stone, c_prp, bevel=0.04)
        cp.build_hero_bronze_brazier(bn, bloc, bsc, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng,
                                     lit=blit, smoke=bsmk, rot_z=brot)

    # 6. Layered Real CC0 Photogrammetry Limestone Cliffs + Grounded Gnarled Pine Trees + Center Mist Valley!
    # Rear ground embankment behind rammed earth walls (Z=1.0..18m) so trees are 100% grounded!
    cp.add_box("RearGroundSlope", (0.0, 14.5, 1.4), (42.0, 14.0, 2.6), (0, 0, 0), mat_cliff, c_ter, bevel=0.1)

    cliff_specs = [
        ("cliff",   (-12.5, 18.5, 2.2), 0.30, (0, 0,  28)),
        ("cliff",   ( 13.5, 17.5, 2.6), 0.32, (0, 0, -34)),
        ("moss_rk", (-10.5, 12.2, 3.2), 2.8,  (0, 0,  32)),
        ("moss_rk", ( -6.8, 13.8, 2.8), 2.6,  (0, 0,  14)),
        ("moss_rk", (  7.6, 13.2, 3.6), 3.0,  (0, 0, -28)),
        ("moss_rk", ( 12.2, 11.2, 4.2), 3.4,  (0, 0, -52)),
        ("moss_rk", ( 13.5,  5.5, 2.6), 2.8,  (0, 0, -82)),
        ("moss_rk", (-12.5,  6.5, 1.8), 2.4,  (0, 0,  65)),
        ("boulder", (  4.8, 13.2, 1.8), 2.2,  (0, 0, -18)),
        ("boulder", ( -9.2,  8.8, 1.2), 1.6,  (0, 0,  22)),
        ("boulder", (  9.5,  8.5, 1.4), 1.8,  (0, 0, -40)),
    ]
    for i, (k, loc, sc, rot) in enumerate(cliff_specs):
        cc0.spawn(k, f"Z17_Cliff_{i}", loc, scale=sc, rot_deg=rot, col=c_nat,
                  mat_override=(mat_cliff if k in ("cliff", "moss_rk") else None))

    # Grounded iconic gnarled cliffside pines (far-left overhanging pine + right cliff pines + center distant pines!)
    pine_specs = [
        ("pine",  (-9.6,  8.8, 2.2), 1.65, (0, 0,  38)),
        ("tree1", (-7.4, 10.6, 2.5), 1.35, (0, 0, 110)),
        ("pine",  ( 4.6, 11.8, 3.2), 1.35, (0, 0, -25)),
        ("pine",  ( 9.4,  9.2, 2.6), 1.55, (0, 0, -68)),
        ("tree2", (11.5,  6.5, 2.4), 1.45, (0, 0,  15)),
        ("pine",  (-4.2, 16.5, 5.5), 1.40, (0, 0,  82)),
        ("pine",  ( 8.2, 16.2, 6.2), 1.50, (0, 0, -42)),
    ]
    for i, (k, loc, sc, rot) in enumerate(pine_specs):
        cc0.spawn(k, f"Z17_Pine_{i}", loc, scale=sc, rot_deg=rot, col=c_nat)

    # Misty forested valley mountains closing the entire distant horizon cleanly
    cp.build_layered_mist_mountains(
        "Z17_FarMistPeaks", (-44.0, 44.0), (18.0, 72.0), -2.0,
        lambda x, y: (y - 18.0) * 0.28 + 3.2 * math.sin(x * 0.14) + 2.4 * math.cos(x * 0.25 + 1.0),
        mat_mtn, cc0, c_nat, rng, n_trees=26, mist_mat=mat_smoke
    )

    # 22mm Cinema Low-Angle Courtyard Camera
    cam_d = bpy.data.cameras.new("Z17_HeroCam")
    cam_d.lens = 22.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("Z17_HeroCam", cam_d)
    cam_o.location = (-0.35, -8.85, 2.35)
    direction = Vector((0.05, 1.8, 1.95)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z17_试音浅水方庭与悬磬石亭.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z17_试音浅水方庭与悬磬石亭.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z17 v2 Cinema Shallow Water Chime Pavilion rendered: {out_jpg}")


if __name__ == "__main__":
    build_z17_scene()
