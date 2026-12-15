# -*- coding: utf-8 -*-
"""
Z16 磐石水磨与琢磬大院 · v2 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库彻底重构：
- 湿滑雨水反光青石板地坪（真实水洼映天）+ 2 座周代重木编磬挂架（各挂 5-6 枚 3D 倒角微转石编磬+麻绳捆扎）；
- 3 座粗凿圆角青石水磨水槽（满蓄清水+木流槽注水）+ 2 只编织解玉砂筐 + 真实角形铁锻砧与木凳 + 陶罐 + 左前琢磬木桌；
- 真实块石干砌挡墙与石阶 + 致密周代原木寨栅围栏 + 2 座重木斜坡茅草琢磬敞棚（檐下挂石磬、棚内设案桌与铁砧）；
- 真实 CC0 实拍石灰岩裸崖与苍松（右后）+ 多层青雾林山（左后，彻底消除薄绿纸片与白缝）+ 真实炭火青铜鼎火盆！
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


def build_z16_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(1602)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=62.0, sun_elev=35.0, sun_azim=-34.0, sun_energy=1.45,
                                 preset="misty_valley", sky_sat=0.34, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=16.0, mist_depth=82.0,
                           mist_color=(0.64, 0.69, 0.69), mist_strength=0.54, exposure=0.04)

    c_ter = cp.make_col("Z16_Yard_Cliffs")
    c_str = cp.make_col("Z16_Terrace_Sheds")
    c_rk  = cp.make_col("Z16_Chimes_Troughs")
    c_prp = cp.make_col("Z16_CraftProps")
    c_nat = cp.make_col("Z16_Nature_CC0")
    c_cam = cp.make_col("Z16_Camera")

    # v2.0 True Photogrammetry World-Space BOX PBR Materials
    mat_flag   = cp.make_box_pbr_mat("Z16_WetFlagstone",  "monastery_stone_floor", scale=0.46, sat=0.44, val=0.56, rough_bias=-0.18, bump_str=0.76, wet_puddle=0.56, moss_tint=0.26, ao_strength=0.72, disp_scale=0.022)
    mat_stone  = cp.make_box_pbr_mat("Z16_CycloStone",    "mossy_stone_wall", scale=0.44, sat=0.44, val=0.66, rough_bias=0.04, bump_str=0.84, moss_tint=0.38, ao_strength=0.72, disp_scale=0.035)
    mat_trough = cp.make_box_pbr_mat("Z16_PaleLimestone", "rock_face", scale=0.58, sat=0.32, val=0.74, rough_bias=0.02, bump_str=0.78, moss_tint=0.20, ao_strength=0.72, disp_scale=0.025)
    mat_qing   = cp.make_box_pbr_mat("Z16_AcousticQing",  "lichen_rock", scale=0.76, sat=0.26, val=0.76, rough_bias=-0.04, bump_str=0.58, ao_strength=0.68)
    mat_cliff  = cp.make_box_pbr_mat("Z16_LimestoneCrag", "cliff_side", scale=0.20, sat=0.44, val=0.66, rough_bias=0.06, bump_str=0.88, moss_tint=0.42, ao_strength=0.72, disp_scale=0.055)
    mat_wood   = cp.make_box_pbr_mat("Z16_WeatheredWood", "bark_brown_02", scale=0.54, sat=0.42, val=0.30, rough_bias=0.08, bump_str=0.78, ao_strength=0.72)
    mat_thatch = cp.make_box_pbr_mat("Z16_ShaggyThatch",  "reed_roof_04", scale=0.54, sat=0.68, val=0.50, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_rope   = cp.make_box_pbr_mat("Z16_HempRope",      "reed_roof_04", scale=1.55, sat=0.68, val=0.54, rough_bias=0.16, bump_str=0.74, ao_strength=0.64)
    mat_sand   = cp.make_box_pbr_mat("Z16_QuartzSand",    "sandstone_cracks", scale=1.80, sat=0.48, val=0.68, rough_bias=0.22, bump_str=0.58, ao_strength=0.62)
    mat_iron   = cp.make_box_pbr_mat("Z16_ForgedIron",    "rust_coarse_01", scale=1.20, sat=0.28, val=0.22, metallic=0.86, rough_bias=-0.12, bump_str=0.48, ao_strength=0.68)
    mat_bronze = cp.make_sculpted_bronze_mat("Z16_PatinaBronze")
    mat_mtn    = cp.make_box_pbr_mat("Z16_MistMountain",  "mud_forest", scale=0.14, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.68, moss_tint=0.72, ao_strength=0.48)
    mat_water  = cp.make_clear_shallow_water_mat("Z16_TroughWater", ripple_center=None, ripple_amp=0.10)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z16")

    cc0 = cp.CC0Library()

    # 1. Wide Wet Flagstone Courtyard Floor (extends wide X=-24..+24, Y=-14..+20 so ZERO sky gap!)
    bm_f = bmesh.new()
    bmesh.ops.create_grid(bm_f, x_segments=40, y_segments=32, size=1.0)
    for v in bm_f.verts:
        wx = -24.0 + (v.co.x + 1.0) * 24.0
        wy = -14.0 + (v.co.y + 1.0) * 18.0
        wz = 0.025 * math.sin(wx * 0.65) * math.cos(wy * 0.55)
        v.co = Vector((wx, wy, wz))
    mf = bpy.data.meshes.new("Z16_WetYardFloor")
    bm_f.to_mesh(mf)
    bm_f.free()
    of = bpy.data.objects.new("Z16_WetYardFloor", mf)
    for p in of.data.polygons:
        p.use_smooth = True
    of.data.materials.append(mat_flag)
    c_ter.objects.link(of)

    # 2. Stepped Cyclopean Stone Upper Terrace (left & back-right L-shaped stone terrace at Z=1.55m)
    cp.add_box("UpperDeck_Main", (-1.0, 10.6, 0.76), (34.0, 11.2, 1.54), (0, 0, 0), mat_flag, c_str, bevel=0.04)
    cp.build_cyclopean_wall("TerrWall_Left",  (-16.0, 5.0), (-2.1, 5.0), 0.0, 1.56, 0.75, mat_stone, c_str, rng, course_h=0.32, block_w=0.68)
    cp.build_cyclopean_wall("TerrWall_Right", ( 0.6, 5.0),  (16.0, 5.0), 0.0, 1.56, 0.75, mat_stone, c_str, rng, course_h=0.32, block_w=0.68)
    # Stone stair flight connecting lower yard to upper terrace
    for i in range(6):
        st = cp.add_box(f"TerrStair_{i}", (-0.75, 4.15 + i * 0.42, 0.14 + i * 0.25),
                        (2.85, 0.46, 0.28), (0, 0, 0), mat_stone, c_str, bevel=0.025)
        cp.apply_weathering(st, strength=0.02, subdiv=1, tex_name=f"Z16_St_{i}", scale=0.45)

    # 3. Continuous Dense Zhou Timber Log Palisade Stockade (wrapping back & left-far edge!)
    pal_pts = []
    for i in range(96):
        px = -15.5 + i * 0.30
        py = 13.4 + 0.35 * math.sin(px * 0.28)
        pal_pts.append((px, py))
    for i in range(18):
        pal_pts.append((-15.5, 13.4 - i * 0.30))
    for idx, (px, py) in enumerate(pal_pts):
        ph = rng.uniform(2.05, 2.55)
        r = rng.uniform(0.095, 0.125)
        lean_x = rng.uniform(-0.04, 0.04)
        cp.add_cyl(f"Palisade_{idx}", (px, py, 1.40), (px + lean_x, py, 1.50 + ph), r, r * 0.88, mat_wood, c_str, 7)
    # Horizontal palisade cross-rails tying logs together
    for rz in (2.35, 3.25):
        cp.add_cyl(f"PalRail_{rz:.1f}", (-15.5, 13.18, rz), (13.2, 13.18, rz), 0.065, 0.065, mat_wood, c_str, 7)

    # 4. Right Layered Photogrammetry Limestone Crags & Pine Trees (measured native CC0 scales!)
    right_rocks = [
        ("cliff",   (13.5, 22.5, 2.2), 0.28, (0, 0, -22)),
        ("moss_rk", ( 6.8, 16.5, 2.2), 2.4,  (0, 0,  18)),
        ("moss_rk", (11.5, 16.2, 3.2), 2.9,  (0, 0, -35)),
        ("moss_rk", (16.5, 15.8, 3.6), 3.2,  (0, 0, -52)),
        ("moss_rk", ( 9.2, 18.8, 4.8), 2.8,  (0, 0,  12)),
        ("moss_rk", (14.8, 18.5, 5.4), 3.0,  (0, 0, -40)),
        ("boulder", ( 4.2, 15.5, 1.6), 1.9,  (0, 0,  25)),
        ("boulder", (14.2, 12.2, 1.5), 1.8,  (0, 0, -65)),
    ]
    for i, (k, loc, sc, rot) in enumerate(right_rocks):
        cc0.spawn(k, f"Z16_Crag_{i}", loc, scale=sc, rot_deg=rot, col=c_nat,
                  mat_override=(mat_cliff if k in ("cliff", "moss_rk") else None))
    for i in range(14):
        tx = rng.uniform(2.5, 18.0)
        ty = rng.uniform(14.5, 23.0)
        tz = rng.uniform(4.2, 7.8) if tx > 6.0 else rng.uniform(2.5, 5.2)
        cc0.spawn(rng.choice(["pine", "tree1", "tree2", "shrub"]), f"Z16_RightTree_{i}",
                  (tx, ty, tz), scale=rng.uniform(0.95, 1.65), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 5. Left Layered Misty Forested Limestone Mountain Valley (ZERO flat mint-green paper!)
    cp.build_layered_mist_mountains(
        "Z16_LeftMistValley", (-48.0, 22.0), (16.0, 78.0), -3.5,
        lambda x, y: max(0.0, (y - 16.0) * 0.34) + max(0.0, (-4.0 - x) * 0.24) + 3.4 * math.sin(x * 0.13 + 0.5) + 2.2 * math.cos(y * 0.12),
        mat_mtn, cc0, c_nat, rng, n_trees=36, mist_mat=mat_smoke
    )

    # 6. Two Hero Pitched-Eave Heavy-Timber Thatched Polishing Sheds (Mid-Right + Upper-Left)
    cp.build_zhou_timber_shed("Shed_MidRight",  (4.95, 2.35, 0.0),  6.4, 3.8, 2.85, 2.40, -14.0,
                              mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=3)
    cp.build_zhou_timber_shed("Shed_UpperLeft", (-5.45, 9.2, 1.52), 5.8, 3.6, 2.75, 2.32,  10.0,
                              mat_wood, mat_thatch, mat_stone, c_str, n_cols_x=3)
    # Hang spare Qing stone blanks under both shed front eaves!
    for idx, (cx, cy, cz, yaw, nq) in enumerate([
        (4.6, 0.65, 2.45, -14.0, 5),
        (-5.3, 7.55, 3.85, 10.0, 4),
    ]):
        rz = math.radians(yaw)
        ca, sa = math.cos(rz), math.sin(rz)
        for q in range(nq):
            ox = -1.6 + q * 0.78
            px, py = cx + ox * ca, cy + ox * sa
            cp.add_cyl(f"EaveRope_{idx}_{q}", (px, py, cz + 0.28), (px, py, cz - 0.15), 0.014, 0.014, mat_rope, c_rk, 5)
            cp.build_zhou_qing_stone(f"EaveQing_{idx}_{q}", (px, py, cz - 0.34), 0.54, yaw + 18, mat_qing, c_rk, thick=0.08)

    # Worktables & secondary anvil inside MidRight shed + UpperLeft shed
    cp.add_box("RightShed_Table", (5.4, 2.6, 0.78), (2.2, 0.95, 0.10), (0, 0, -14), mat_wood, c_prp, bevel=0.015)
    for sx in (-0.85, 0.85):
        for sy in (-0.34, 0.34):
            cp.add_cyl(f"RST_Leg_{sx:+.1f}_{sy:+.1f}", (5.4 + sx, 2.6 + sy, 0), (5.4 + sx, 2.6 + sy, 0.76), 0.045, 0.042, mat_wood, c_prp, 6)
    cp.build_horned_anvil("Shed_Anvil", (6.5, 1.8, 0.0), -35.0, mat_iron, mat_trough, mat_wood, c_prp, scale=0.88)

    # 7. Two Foreground Hero Zhou Qing Chime Racks (5-stone Left + 6-stone Right!)
    cp.build_chime_rack("ChimeRack_Left",  (-3.15, -0.95, 0.0), 3.35,  24.0, 5, mat_wood, mat_rope, mat_qing, c_rk, height=1.72)
    cp.build_chime_rack("ChimeRack_Right", ( 2.25, -1.95, 0.0), 3.20, -32.0, 6, mat_wood, mat_rope, mat_qing, c_rk, height=1.66)

    # 8. Three Rounded Hand-Chiseled Limestone Water-Grinding Troughs + Wooden Spout & Pouring Water
    cp.build_stone_water_trough("WaterTrough_Center", (-0.35,  0.55, 0.0), 2.15, 0.96, 0.62, -16.0, mat_trough, mat_water, c_rk)
    cp.build_stone_water_trough("WaterTrough_FG1",    (-2.05, -5.05, 0.0), 2.25, 0.92, 0.48,  26.0, mat_trough, mat_water, c_rk)
    cp.build_stone_water_trough("WaterTrough_FG2",    (-4.45, -6.35, 0.0), 2.00, 0.88, 0.46,  26.0, mat_trough, mat_water, c_rk)
    # Wooden water delivery chute & A-frame stand pouring clear water into center trough
    cp.add_cyl("SpoutStandL", (-1.85, 0.92, 0.0), (-1.65, 0.88, 0.98), 0.045, 0.042, mat_wood, c_rk, 6)
    cp.add_cyl("SpoutStandR", (-1.45, 0.84, 0.0), (-1.65, 0.88, 0.98), 0.045, 0.042, mat_wood, c_rk, 6)
    cp.add_box("WaterChute",  (-1.35, 0.78, 0.82), (1.35, 0.14, 0.10), (0, 12, -14), mat_wood, c_rk, bevel=0.01)
    cp.add_cyl("WaterStream", (-0.75, 0.64, 0.70), (-0.52, 0.58, 0.48), 0.028, 0.036, mat_water, c_rk, 8)

    # 9. Foreground Hero Storytelling Craft Props: Horned Anvil, Wooden Stool, Worktable, Sand Baskets, Ceramic Vases, Braziers!
    cp.build_horned_anvil("FG_HeroAnvil", (-2.65, -3.10, 0.0), 18.0, mat_iron, mat_trough, mat_wood, c_prp, scale=1.05)

    # Small 4-legged wooden craftsman stool beside anvil
    cp.add_box("CraftStool_Top", (-1.65, -3.35, 0.44), (0.48, 0.34, 0.06), (0, 0, 14), mat_wood, c_prp, bevel=0.01)
    for sx in (-0.16, 0.16):
        for sy in (-0.11, 0.11):
            cp.add_cyl(f"StoolL_{sx:+.2f}_{sy:+.2f}", (-1.65 + sx * 1.15, -3.35 + sy * 1.15, 0.0),
                       (-1.65 + sx, -3.35 + sy, 0.43), 0.025, 0.024, mat_wood, c_prp, 6)

    # Left-foreground Qing polishing bench with stone slab, mallet & iron chisels
    cp.add_box("FG_PolishBench", (-4.75, -4.35, 0.68), (1.85, 0.92, 0.09), (0, 0, -24), mat_wood, c_prp, bevel=0.015)
    for sx in (-0.72, 0.72):
        for sy in (-0.32, 0.32):
            cp.add_cyl(f"PB_Leg_{sx:+.1f}_{sy:+.1f}", (-4.75 + sx, -4.35 + sy, 0), (-4.75 + sx, -4.35 + sy, 0.66), 0.048, 0.044, mat_wood, c_prp, 6)
    cp.build_zhou_qing_stone("BenchBlankQing", (-4.72, -4.32, 0.76), 0.78, -24.0, mat_qing, c_prp, thick=0.09, tilt_deg=90.0)
    cp.add_cyl("BenchMallet", (-4.25, -4.55, 0.77), (-4.75, -4.72, 0.77), 0.022, 0.020, mat_wood, c_prp, 6)

    # Thick stone grinding slab resting on stone block behind right chime rack
    cp.add_box("RightGrindBase", (2.85, -3.15, 0.25), (1.05, 0.78, 0.50), (0, 0, -22), mat_trough, c_prp, bevel=0.045)
    cp.add_box("RightGrindSlab", (2.85, -3.15, 0.56), (1.18, 0.74, 0.14), (0, 0, -24), mat_qing, c_prp, bevel=0.025)

    # Woven willow sand baskets filled with pale quartz grinding sand!
    cp.build_woven_basket("SandBasket_FG",    (-0.55, -5.85, 0.0), 0.42, 0.32, mat_thatch, mat_sand, c_prp, filled=True)
    cp.build_woven_basket("SandBasket_Left",  (-5.55, -1.65, 0.0), 0.34, 0.42, mat_thatch, mat_sand, c_prp, filled=True)
    cp.build_woven_basket("SandBasket_Right", ( 5.85, -1.85, 0.0), 0.36, 0.40, mat_thatch, mat_sand, c_prp, filled=True)

    # Round carved stone water basin at front-right corner
    cp.build_stone_water_trough("FG_RoundMortar", (3.85, -6.35, 0.0), 0.95, 0.92, 0.46, 15.0, mat_trough, mat_water, c_prp)

    # CC0 Photogrammetry Ceramic Water Jars! (earthen dark-brown stoneware glaze override!)
    mat_jar = cp.make_box_pbr_mat("Z16_StonewareJar", "clay_plaster", scale=0.85, sat=0.68, val=0.28, hue=0.48, rough_bias=-0.22, bump_str=0.25)
    for i, (loc, sc) in enumerate([
        ((-4.85, -0.55, 0.0), 2.25),
        (( 3.85, -3.55, 0.0), 1.85),
        ((-5.85,  6.55, 1.52), 2.10),
        (( 6.45,  0.45, 0.0), 1.80),
    ]):
        cc0.spawn("vase", f"Z16_Jar_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_jar)

    # Leaning wooden shovels/tools against central stone terrace wall
    for i, lx in enumerate((0.85, 1.25, 1.65)):
        cp.add_cyl(f"ToolHandle_{i}", (lx, 4.35, 0.0), (lx - 0.15, 4.92, 1.85), 0.026, 0.024, mat_wood, c_prp, 6)

    # 4 Cinema-Grade Patinated Zhou Bronze Ding Braziers (charcoal + low orange fire + soft smoke wisps!)
    cp.build_hero_bronze_brazier("Z16_Brazier_FGR",  ( 3.95, -4.65, 0.0),  1.12, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True, rot_z=20)
    cp.build_hero_bronze_brazier("Z16_Brazier_Mid",  (-0.55,  6.35, 1.52), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True,  smoke=True, rot_z=-15)
    cp.build_hero_bronze_brazier("Z16_Ding_TerrL",   (-4.45,  5.85, 1.52), 0.96, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True, rot_z=30)
    cp.build_hero_bronze_brazier("Z16_Ding_TerrR",   ( 1.95,  3.65, 0.0),  0.96, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True, rot_z=-25)

    # Grounded ferns & moss tufts along terrace wall base
    for i in range(14):
        fx = rng.uniform(-7.5, 7.5)
        cc0.spawn(rng.choice(["fern", "grass"]), f"Z16_MossWeed_{i}", (fx, rng.uniform(4.4, 5.4), 0.0),
                  scale=rng.uniform(0.55, 0.95), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 21.5mm Cinema Hero Camera
    cam_d = bpy.data.cameras.new("Z16_HeroCam")
    cam_d.lens = 21.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z16_HeroCam", cam_d)
    cam_o.location = (0.35, -9.85, 2.75)
    direction = Vector((-0.25, 4.2, 1.65)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z16_磐石水磨与琢磬大院.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z16_磐石水磨与琢磬大院.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z16 v2 Cinema Chime-Stone Water Mill Yard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z16_scene()
