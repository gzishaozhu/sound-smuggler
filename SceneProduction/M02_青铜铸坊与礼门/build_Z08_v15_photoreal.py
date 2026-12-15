# -*- coding: utf-8 -*-
"""
Z08 依崖陶范阴干土窖群 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 阴云天穹 + 26 套 CC0 实拍模型：
- 1:1 复刻概念图粗犷壮观的黄土石崖四孔阴干窑洞群与湿泞制范院坪！
- 左侧巍峨层理黄土岩崖（cliff_side + clay_plaster 真几何位移 + 崖顶荒草灌木 + 烟熏黑岩缝），
  崖壁依次深凿【4 座大型拱顶陶范阴干土窖洞窟】，洞口均架设【绿锈青铜包角与麻绳缠绕的粗树皮原木门框与挑檩】！
- 洞窟深处温暖火光映亮【三层木架上整齐排列的周代编钟范、鼎范与大型陶范】，洞口台基为【3D 青苔乱石高台与石阶】；
- 院坪微湿泥水反光（stony_dirt_path 湿洼水洼 + 编织草席 + 石泥浆槽 + 雕刻大型陶范胚 + 2 座重木工作台与木槌 +
  3 尊绿锈浮雕青铜大鼎 + 2 座露地烘范暖火泥灶 + 右侧茅草棚檐角），彻底告别旧版塑料火锥与平滑泥块！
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


def build_cliff_drying_cave(name, cy, x_face, z_floor, width, height, depth,
                            mat_cliff, mat_bark, mat_wood, mat_bronze, mat_mold, mat_stone, col, rng, warm_glow=True):
    """Deep arched rock-cut drying cellar with bronze-bracketed timber portal, cantilevered roof beams & 3-tier mold racks inside!"""
    # Deep excavated interior arched chamber (solid ceiling, back wall & side piers so zero sky leak!)
    cp.add_box(f"{name}_BackWall", (x_face - depth, cy, z_floor + height * 0.52), (0.6, width + 1.2, height + 1.2), (0, 0, 0), mat_cliff, col, bevel=0.05)
    cp.add_box(f"{name}_Floor",    (x_face - depth * 0.5, cy, z_floor - 0.15), (depth + 0.8, width + 0.8, 0.32), (0, 0, 0), mat_stone, col, bevel=0.02)
    # Curved barrel-arch interior ceiling
    for vi in range(7):
        ang = math.pi * (vi + 0.5) / 7.0
        ay = cy + (width * 0.52) * math.cos(ang)
        az = z_floor + height * 0.62 + (height * 0.42) * math.sin(ang)
        cp.add_box(f"{name}_Vault_{vi}", (x_face - depth * 0.5, ay, az), (depth + 0.6, width * 0.28, 0.55),
                   (math.degrees(ang - math.pi * 0.5), 0, 0), mat_cliff, col, bevel=0.04)

    # Heavy weathered bark timber portal frame with patinated bronze L-brackets & cantilevered log lintel rafters!
    for sy in (-width * 0.46, width * 0.46):
        cp.add_box(f"{name}_Post_{sy:+.1f}", (x_face + 0.18, cy + sy, z_floor + height * 0.48), (0.30, 0.30, height * 0.96), (0, 0, 0), mat_bark, col, bevel=0.02)
        cp.add_box(f"{name}_Base_{sy:+.1f}", (x_face + 0.18, cy + sy, z_floor + 0.14), (0.46, 0.46, 0.28), (0, 0, 0), mat_stone, col, bevel=0.03)
        # Diagonal knee brace + verdigris bronze T-bracket plate!
        sgn = -1 if sy > 0 else 1
        cp.add_cyl(f"{name}_Knee_{sy:+.1f}", (x_face + 0.18, cy + sy, z_floor + height * 0.72),
                   (x_face + 0.18, cy + sy + sgn * 0.78, z_floor + height * 0.94), 0.10, 0.10, mat_bark, col, 6)
        cp.add_box(f"{name}_BrkV_{sy:+.1f}", (x_face + 0.34, cy + sy, z_floor + height * 0.92), (0.06, 0.36, 0.58), (0, 0, 0), mat_bronze, col, bevel=0.01)
        cp.add_box(f"{name}_BrkH_{sy:+.1f}", (x_face + 0.34, cy + sy + sgn * 0.22, z_floor + height * 0.94), (0.06, 0.65, 0.24), (0, 0, 0), mat_bronze, col, bevel=0.01)
    # Main header lintel beam + 7 projecting cantilevered log rafter ends overhead!
    cp.add_box(f"{name}_Lintel", (x_face + 0.18, cy, z_floor + height * 0.95), (0.32, width + 0.75, 0.32), (0, 0, 0), mat_bark, col, bevel=0.02)
    for ri in range(7):
        ry = cy - width * 0.45 + ri * (width * 0.90 / 6.0)
        cp.add_cyl(f"{name}_Raft_{ri}", (x_face - 0.55, ry, z_floor + height * 1.07), (x_face + 0.68, ry, z_floor + height * 1.07), 0.085, 0.08, mat_bark, col, 7)

    # Interior 3-tier timber drying shelves packed with Zhou bronze bell & vessel terracotta molds!
    sx_r = x_face - depth * 0.56
    for ti, sz in enumerate((0.45, 1.15, 1.85)):
        cp.add_box(f"{name}_Shelf_{ti}", (sx_r, cy, z_floor + sz), (0.68, width * 0.74, 0.06), (0, 0, 0), mat_wood, col, bevel=0.01)
        n_m = max(4, int(width * 2.1))
        for mi in range(n_m):
            my = cy - width * 0.32 + (width * 0.64) * (mi / max(1, n_m - 1)) + rng.uniform(-0.04, 0.04)
            cp.add_cyl(f"{name}_Mold_{ti}_{mi}", (sx_r + rng.uniform(-0.12, 0.12), my, z_floor + sz + 0.03),
                       (sx_r + rng.uniform(-0.12, 0.12), my, z_floor + sz + rng.uniform(0.38, 0.56)),
                       rng.uniform(0.11, 0.17), rng.uniform(0.08, 0.13), mat_mold, col, 10)
    for py in (-width * 0.36, 0.0, width * 0.36):
        cp.add_box(f"{name}_ShelfPost_{py:+.1f}", (sx_r, cy + py, z_floor + 1.15), (0.10, 0.10, 2.30), (0, 0, 0), mat_wood, col, bevel=0.01)

    if warm_glow:
        cp.add_safe_point_light(f"{name}_WarmFill", (x_face - 1.35, cy, z_floor + height * 0.68), 320.0, (1.0, 0.56, 0.22), 0.75, col)


def build_z08_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10815)

    # 1. REAL 4K Moody Overcast Sky + Soft Front-Right Overcast Daylight illuminating the cliff caves cleanly!
    cp.setup_overcast_hdri_world(scene, strength=1.18, rot_deg=85.0, sun_elev=36.0, sun_azim=42.0,
                                 sun_energy=1.55, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.28,
                                 sun_color=(0.94, 0.96, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=26.0, mist_depth=125.0,
                           mist_color=(0.58, 0.63, 0.62), mist_strength=0.52, exposure=0.06)

    c_clf = cp.make_col("Z08_LoessCliff_Caves")
    c_ter = cp.make_col("Z08_WetYard_StoneTerrace")
    c_prp = cp.make_col("Z08_Tables_Ovens_Dings_Molds")
    c_nat = cp.make_col("Z08_CliffShrubs_Weeds")
    c_cam = cp.make_col("Z08_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS
    mat_mud    = cp.make_box_pbr_mat("Z08_WetClayYard",   "stony_dirt_path", scale=0.44, sat=0.68, val=0.50, rough_bias=-0.06, bump_str=0.76, wet_puddle=0.48, moss_tint=0.22, ao_strength=0.66)
    mat_stone  = cp.make_box_pbr_mat("Z08_MossyTerrace",  "mossy_stone_wall", scale=0.42, sat=0.46, val=0.66, rough_bias=0.02, bump_str=0.78, moss_tint=0.48, ao_strength=0.66, disp_scale=0.03)
    mat_cliff  = cp.make_hero_rammed_earth_mat("Z08_LoessCliff", "cliff_side", "clay_plaster", scale=0.22, sat=0.76, val=0.62, ground_z=0.5, disp_scale=0.055)
    mat_kiln   = cp.make_hero_rammed_earth_mat("Z08_YardOven", "clay_plaster", "plastered_wall_02", scale=0.80, sat=0.76, val=0.52, ground_z=0.0, disp_scale=0.02)
    mat_bark   = cp.make_box_pbr_mat("Z08_PortalTimber",  "bark_brown_02", scale=0.58, sat=0.46, val=0.30, rough_bias=0.08, bump_str=0.74, ao_strength=0.68)
    mat_wood   = cp.make_box_pbr_mat("Z08_TablePlanks",   "weathered_planks", scale=0.62, sat=0.46, val=0.36, rough_bias=0.06, bump_str=0.66, ao_strength=0.64)
    mat_thatch = cp.make_box_pbr_mat("Z08_RightShedRf",   "reed_roof_04", scale=0.60, sat=0.72, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.74, disp_scale=0.05)
    mat_mold   = cp.make_box_pbr_mat("Z08_ClayMold",      "clay_plaster", scale=1.35, sat=0.74, val=0.54, rough_bias=0.10, bump_str=0.58, ao_strength=0.62)
    mat_reed   = cp.make_box_pbr_mat("Z08_ReedMat",       "bamboo_wall", scale=1.45, sat=0.68, val=0.52, rough_bias=0.10, bump_str=0.68, ao_strength=0.58)
    mat_bronze = cp.make_sculpted_bronze_mat("Z08_SculptedBronze")
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z08")

    # Muddy ochre clay-slurry water for foreground stone trough
    mat_slip = bpy.data.materials.new("Z08_ClaySlurry")
    mat_slip.use_nodes = True
    bs_s = mat_slip.node_tree.nodes["Principled BSDF"]
    bs_s.inputs["Base Color"].default_value = (0.40, 0.30, 0.18, 1.0)
    bs_s.inputs["Roughness"].default_value = 0.06

    cc0 = cp.CC0Library()

    # 3. WET MUDDY COURTYARD + MOSSY CYCLOPEAN STONE CAVE TERRACE + 4 CRAGGY ROCK-CUT DRYING CAVES!
    cp.add_box("YardFloor", (2.5, 16.0, -0.35), (36.0, 56.0, 0.70), (0, 0, 0), mat_mud, c_ter, bevel=0.0)
    # Raised stone terrace apron along cliff base (Z = 0..0.72m, X = -5.5..-1.8) + mossy cyclopean retaining edge + steps!
    cp.add_box("CaveTerrApron", (-4.2, 16.0, 0.35), (4.8, 42.0, 0.72), (0, 0, 0), mat_stone, c_ter, bevel=0.04)
    cp.build_cyclopean_wall("CaveTerrEdge_1", (-1.8, -4.0), (-1.8,  2.2), -0.1, 0.82, 0.85, mat_stone, c_ter, rng, course_h=0.28, block_w=0.68)
    cp.build_cyclopean_wall("CaveTerrEdge_2", (-1.8,  5.0), (-1.8, 34.0), -0.1, 0.82, 0.85, mat_stone, c_ter, rng, course_h=0.28, block_w=0.68)
    for st in range(4):
        cp.add_box(f"CaveStep_{st}", (-1.15 - st * 0.36, 3.6, 0.12 + st * 0.18), (0.42, 2.8, 0.20), (0, 0, 0), mat_stone, c_ter, bevel=0.03)

    # Massive craggy eroded loess cliff massif on the left (leaving 4 excavated cave bays at Y = 2.0, 9.5, 16.5, 23.0!)
    # Upper overhanging craggy cliff crown above ALL 4 caves (Z = 3.9..10.2m, displaced!)
    o_top = cp.add_box("CliffUpperMass", (-7.6, 15.0, 7.2), (8.6, 44.0, 6.8), (0, 0, 0), mat_cliff, c_clf, bevel=0.25)
    cp.apply_weathering(o_top, strength=0.35, subdiv=3, tex_name="Z08_TopEr", scale=0.55)
    # Solid rock piers separating the 4 excavated cave mouths!
    pier_spans = [(-3.8, -0.4), (4.4, 7.2), (11.6, 14.2), (18.4, 21.0), (25.0, 34.0)]
    for pi, (y0, y1) in enumerate(pier_spans):
        o_p = cp.add_box(f"CliffPier_{pi}", (-5.8, (y0 + y1) * 0.5, 2.35), (5.4, (y1 - y0) + 0.15, 4.4), (0, 0, 0), mat_cliff, c_clf, bevel=0.14)
        cp.apply_weathering(o_p, strength=0.18, subdiv=2, tex_name=f"Z08_Pr_{pi}", scale=0.45)
    # Rear enclosing cliff extending fully past far-right edge (ZERO horizon sky sliver!)
    o_bk = cp.add_box("BackCanyonCliff", (10.5, 34.5, 4.2), (38.0, 5.5, 9.2), (0, 0, -6), mat_cliff, c_clf, bevel=0.22)
    cp.apply_weathering(o_bk, strength=0.28, subdiv=2, tex_name="Z08_BkEr", scale=0.52)

    # 4 Excavated Arched Drying Cellars with Bronze-Bracketed Timber Portals & 3-Tier Mold Shelves!
    cave_specs = [
        ("Cave_1",  2.0, 4.6, 3.35, 4.6),
        ("Cave_2",  9.4, 4.2, 3.20, 4.2),
        ("Cave_3", 16.3, 4.0, 3.10, 4.0),
        ("Cave_4", 23.0, 3.8, 3.00, 3.8),
    ]
    for cn, cy_c, cw, ch, cd in cave_specs:
        build_cliff_drying_cave(cn, cy_c, -3.25, 0.72, cw, ch, cd, mat_cliff, mat_bark, mat_wood, mat_bronze, mat_mold, mat_stone, c_clf, rng, warm_glow=True)

    # 4. HERO YARD PROPS: WORKTABLES, SCULPTED BRONZE DINGS, CLAY OVENS, SLURRY TROUGH & CARVED BELL MOLD!
    # Foreground & midground heavy wooden mold-finishing worktables
    for ti, (tx, ty, tw, td, tyaw) in enumerate([(0.65, 4.85, 2.15, 0.95, 16), (3.45, 0.85, 2.35, 1.15, -10)]):
        cp.add_box(f"YardTableTop_{ti}", (tx, ty, 0.78), (tw, td, 0.08), (0, 0, tyaw), mat_wood, c_prp, bevel=0.015)
        rz_t = math.radians(tyaw)
        for lx in (-tw * 0.42, tw * 0.42):
            for ly in (-td * 0.40, td * 0.40):
                cp.add_box(f"YTLeg_{ti}_{lx:+.1f}_{ly:+.1f}",
                           (tx + lx * math.cos(rz_t) - ly * math.sin(rz_t), ty + lx * math.sin(rz_t) + ly * math.cos(rz_t), 0.39),
                           (0.10, 0.10, 0.78), (0, 0, tyaw), mat_bark, c_prp, bevel=0.01)
    # Woven reed work mat on wet mud beside first table + foreground carved stone clay-slurry trough & large carved bell mold!
    cp.add_box("ReedWorkMat", (1.25, 3.25, 0.025), (1.35, 1.85, 0.03), (0, 0, 14), mat_reed, c_prp, bevel=0.01)
    cp.build_stone_water_trough("FG_SlurryTrough", (1.85, -0.55, 0.0), 1.25, 0.95, 0.46, -12, mat_stone, mat_slip, c_prp)
    cp.add_cyl("FG_CarvedBellMold", (2.65, -0.95, 0.0), (2.65, -0.95, 0.88), 0.34, 0.24, mat_mold, c_prp, 16)

    # Sculpted patinated bronze Dings (on stone plinth, on foreground table, & beside cave 1!) + 3 glowing yard drying ovens!
    cp.add_box("FG_DingStone", (2.15, 1.35, 0.16), (0.95, 0.95, 0.32), (0, 0, 8), mat_stone, c_prp, bevel=0.03)
    cp.build_hero_bronze_brazier("Z08_Ding_FG",   ( 2.15,  1.35, 0.32), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z08_Ding_Tbl",  ( 3.25,  1.15, 0.82), 0.76, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z08_Ding_Cv1",  (-1.35,  6.25, 0.72), 0.85, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Z08_CoalPan_1", (-1.55,  5.25, 0.72), 0.62, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)

    # 3 Warm Glowing Clay Yard Drying Ovens (Cave 1 mouth, midground center, far right) — NO white flame cones!
    for oi, (ox, oy, oz, osc) in enumerate([(-3.95, 0.25, 0.72, 0.85), (1.35, 11.8, 0.0, 1.02), (4.65, 22.5, 0.0, 0.95)]):
        cp.add_cyl(f"YardOven_{oi}", (ox, oy, oz), (ox, oy, oz + 1.55 * osc), 0.95 * osc, 0.58 * osc, mat_kiln, c_prp, 16)
        cp.add_box(f"OvenMouth_{oi}", (ox + 0.55 * osc, oy - 0.55 * osc, oz + 0.45 * osc), (0.55 * osc, 0.38 * osc, 0.62 * osc), (0, 0, -40), mat_char, c_prp, bevel=0.03)
        cp.add_safe_point_light(f"OvenLight_{oi}", (ox + 0.95 * osc, oy - 0.95 * osc, oz + 0.62 * osc), 460.0 * osc, (1.0, 0.42, 0.06), 0.42, c_prp)

    # Right foreground shaggy-thatch drying shelter edge framing the right border!
    cp.build_zhou_timber_shed("RightYardShed", (6.8, 4.5, 0.0), 4.6, 8.8, 2.75, 3.25, -90.0, mat_bark, mat_thatch, mat_stone, c_prp, n_cols_x=3)
    cp.build_woven_basket("YardBasket_1", (1.85, 5.45, 0.0), 0.34, 0.42, mat_reed, mat_mud, c_prp, filled=False)

    # Cliff-top shrubs, wild grass & lone distant trees crowning the eroded loess cliff rim!
    for i, (k, loc, sc) in enumerate([("tree2", (-5.5, 19.5, 9.8), 1.65), ("tree1", (2.5, 36.5, 8.2), 1.85)]):
        cc0.spawn(k, f"Z08_CliffTree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)
    for i in range(36):
        if i < 20:
            gx, gy, gz = rng.uniform(-5.2, -3.4), rng.uniform(-1.0, 28.0), rng.uniform(9.4, 10.4)
        else:
            gx, gy, gz = rng.uniform(-1.5, 2.5), rng.uniform(-2.0, 14.0), 0.02
        cc0.spawn(rng.choice(["grass", "bermuda", "fern"]), f"Z08_Veg_{i}",
                  (gx, gy, gz), scale=rng.uniform(0.65, 1.35), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 5. 22.5mm Diagonal Cliffside Cellars Camera (1:1 composition framing all 4 receding caves & foreground mold workshop!)
    cam_d = bpy.data.cameras.new("Z08_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z08_HeroCam", cam_d)
    cam_o.location = (2.15, -4.45, 2.35)
    direction = Vector((-2.45, 13.5, 2.45)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z08_依崖陶范阴干土窖群.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z08_依崖陶范阴干土窖群.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z08 v15 True Photogrammetry Cinema Cliffside Mold Cellars rendered: {out_jpg}")


if __name__ == "__main__":
    build_z08_photoreal()
