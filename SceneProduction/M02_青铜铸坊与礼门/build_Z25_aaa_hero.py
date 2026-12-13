# -*- coding: utf-8 -*-
"""
Z25 东西城垣望楼与守卫兵舍 · v1 电影级 3A 写实 1:1 精雕版（苍茫暮色版！）
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图苍茫蓝金暮色与宏阔周代城垣防线：
- 远天苍茫蓝金薄暮微光（青灰暮空过渡至地平淡橘霞光）+ 远谷薄雾与右下铸铜坊烟火微光；
- 绵延纵深的【收分夯土王城主城垣】（外壁可见层层夯土纹理与穿墙挑木梁头、城顶粗木双横杆护栏与尖木寨栅女儿墙）；
- 沿城垣依次矗立 4 座巍峨【收分夯土城垣望楼】（巨石基座 + 箭窗 + 挑出木廊栏杆 + 茅草四坡攒尖顶）；
- 望楼之间紧贴内侧建有 2 座【干砌青石茅草屋顶守卫兵舍】（木格窗、板门、压茅草木剪刀脊）；
- 城墙马道上陈设多座炭火青铜鼎火盆（暖橙跃动火苗与柔烟）与持青铜长戈巡守的周代甲士剪影，
  城垣右下方远景可见熊熊燃烧的铸铜连窑与缕缕青烟！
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


def setup_dusk_twilight_world(scene):
    """Blue-gold moody Zhou twilight dusk sky (slate-blue zenith fading to muted warm peach-gold horizon)."""
    world = scene.world or bpy.data.worlds.new("Z25_DuskWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.00
    cr.color_ramp.elements[0].color = (0.48, 0.36, 0.28, 1.0)
    e1 = cr.color_ramp.elements.new(0.14)
    e1.color = (0.42, 0.38, 0.36, 1.0)
    cr.color_ramp.elements[2].position = 0.45
    cr.color_ramp.elements[2].color = (0.18, 0.25, 0.32, 1.0)
    nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Soft low dusk rim sunlight from right-rear horizon
    sd = bpy.data.lights.new("Z25_DuskSun", type='SUN')
    sd.energy = 1.05
    sd.color = (0.98, 0.80, 0.64)
    sd.angle = math.radians(16.0)
    so = bpy.data.objects.new("Z25_DuskSun", sd)
    so.rotation_euler = (math.radians(78.0), 0.0, math.radians(-115.0))
    bpy.context.scene.collection.objects.link(so)


def build_rampart_watchtower(name, loc, w, h_earth, mat_earth, mat_wood, mat_thatch, mat_blk, col, rng):
    """Battered rammed-earth rampart watchtower with recessed arched/square doorway, arrow slits, timber gallery & pyramidal thatch roof."""
    lx, ly, lz = loc
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, w, h_earth), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        t = (v.co.z + h_earth * 0.5) / max(0.01, h_earth)
        taper = 1.0 - 0.18 * t
        v.co.x *= taper
        v.co.y *= taper
        v.co.x += math.sin(v.co.z * 8.5) * 0.03 * (1 if v.co.x > 0 else -1)
    m = bpy.data.meshes.new(f"{name}_EarthBody")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(f"{name}_EarthBody", m)
    o.location = (lx, ly, lz + h_earth * 0.5)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_earth)
    cp.apply_weathering(o, strength=0.055, subdiv=1, tex_name=f"{name}_WD", scale=0.45)
    col.objects.link(o)

    # Recessed timber-lintel doorway grounded flush on wall walk (+X side) + arrow slits
    cp.add_box(f"{name}_DoorVoid", (lx + w * 0.44, ly, lz + 0.98), (0.35, 1.28, 2.05), (0, 0, 0), mat_blk, col, bevel=0.0)
    cp.add_box(f"{name}_DoorLin",  (lx + w * 0.46, ly, lz + 2.08), (0.32, 1.68, 0.22), (0, 0, 0), mat_wood, col, bevel=0.015)
    for sy in (-w * 0.18, w * 0.18):
        cp.add_box(f"{name}_Slit_{sy:+.1f}", (lx + w * 0.40, ly + sy, lz + h_earth - 0.95), (0.28, 0.22, 0.55), (0, 0, 0), mat_blk, col, bevel=0.0)

    # Cantilevered upper timber observation deck, railings, 12 gallery columns & pyramidal hipped thatch roof!
    top_z = lz + h_earth
    gw = w * 0.96
    cp.add_box(f"{name}_Deck", (lx, ly, top_z + 0.16), (gw + 0.95, gw + 0.95, 0.30), (0, 0, 0), mat_wood, col, bevel=0.02)
    for rz_h in (0.58, 1.02):
        for sgn in (-1, 1):
            cp.add_box(f"{name}_RailX_{sgn}_{rz_h:.1f}", (lx, ly + sgn * (gw * 0.5 + 0.38), top_z + rz_h), (gw + 0.88, 0.12, 0.12), (0, 0, 0), mat_wood, col, bevel=0.01)
            cp.add_box(f"{name}_RailY_{sgn}_{rz_h:.1f}", (lx + sgn * (gw * 0.5 + 0.38), ly, top_z + rz_h), (0.12, gw + 0.88, 0.12), (0, 0, 0), mat_wood, col, bevel=0.01)
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            if sx == 0 and sy == 0:
                continue
            cp.add_box(f"{name}_Col_{sx}_{sy}", (lx + sx * (gw * 0.44), ly + sy * (gw * 0.44), top_z + 1.35), (0.20, 0.20, 2.35), (0, 0, 0), mat_wood, col, bevel=0.015)

    # Shaggy pyramidal hipped thatch roof
    bm_r = bmesh.new()
    rw = gw * 0.78
    v0 = bm_r.verts.new((-rw, -rw, 0))
    v1 = bm_r.verts.new(( rw, -rw, 0))
    v2 = bm_r.verts.new(( rw,  rw, 0))
    v3 = bm_r.verts.new((-rw,  rw, 0))
    v4 = bm_r.verts.new((-rw * 0.25, 0, 1.75))
    v5 = bm_r.verts.new(( rw * 0.25, 0, 1.75))
    bm_r.faces.new((v0, v1, v5, v4))
    bm_r.faces.new((v2, v3, v4, v5))
    bm_r.faces.new((v1, v2, v5))
    bm_r.faces.new((v3, v0, v4))
    bm_r.faces.new((v3, v2, v1, v0))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new(f"{name}_Roof")
    bm_r.to_mesh(mr)
    bm_r.free()
    or_ = bpy.data.objects.new(f"{name}_Roof", mr)
    or_.location = (lx, ly, top_z + 2.48)
    or_.data.materials.append(mat_thatch)
    cp.apply_weathering(or_, strength=0.06, subdiv=1, tex_name=f"{name}_RD", scale=0.28)
    col.objects.link(or_)


def build_stone_barracks(name, loc, length, width, h_wall, mat_stone, mat_wood, mat_thatch, mat_blk, col, rng):
    """Low rough-stone Zhou guard barracks with slatted timber window, plank door & crossed-pole thatched gable roof."""
    lx, ly, lz = loc
    cp.add_box(f"{name}_Core", (lx, ly, lz + h_wall * 0.5), (width, length, h_wall), (0, 0, 0), mat_stone, col, bevel=0.04)
    cp.build_cyclopean_wall(f"{name}_FaceE", (lx + width * 0.48, ly - length * 0.5), (lx + width * 0.48, ly + length * 0.5), lz, h_wall, 0.35, mat_stone, col, rng, course_h=0.26, block_w=0.52)
    # Recessed wooden door & barred window on east wall (+X)
    cp.add_box(f"{name}_Door", (lx + width * 0.52, ly + 0.6, lz + 0.98), (0.14, 1.05, 1.95), (0, 0, 0), mat_wood, col, bevel=0.01)
    cp.add_box(f"{name}_Win",  (lx + width * 0.52, ly - 1.2, lz + 1.25), (0.14, 1.15, 0.85), (0, 0, 0), mat_blk, col, bevel=0.0)
    cp.build_thick_thatch_roof(f"{name}_Roof", (lx, ly, lz), length + 0.4, width + 0.5, h_wall - 0.05, h_wall - 0.05,
                               90.0, mat_thatch, mat_wood, col, gable=True, ridge_h=1.25, eave_overhang=0.45)
    # Crossed wind-weight X-poles straddling the thatch ridge (classic Zhou/archaic roof!)
    for i in range(6):
        ry = ly - length * 0.42 + (length * 0.84) * (i / 5.0)
        cp.add_cyl(f"{name}_X1_{i}", (lx - 0.45, ry, lz + h_wall + 0.95), (lx + 0.35, ry, lz + h_wall + 1.65), 0.035, 0.032, mat_wood, col, 6)
        cp.add_cyl(f"{name}_X2_{i}", (lx + 0.45, ry, lz + h_wall + 0.95), (lx - 0.35, ry, lz + h_wall + 1.65), 0.035, 0.032, mat_wood, col, 6)


def build_zhou_sentry(name, loc, rot_z_deg, mat_armor, mat_wood, mat_bronze, col):
    """Solemn silhouetted Zhou armored guard holding a tall bronze halberd (周代甲士)."""
    lx, ly, lz = loc
    cp.add_cyl(f"{name}_Legs",  (lx, ly, lz), (lx, ly, lz + 0.82), 0.16, 0.18, mat_armor, col, 8)
    cp.add_cyl(f"{name}_Torso", (lx, ly, lz + 0.78), (lx, ly, lz + 1.48), 0.21, 0.19, mat_armor, col, 8)
    cp.add_cyl(f"{name}_Helm",  (lx, ly, lz + 1.50), (lx, ly, lz + 1.82), 0.12, 0.08, mat_bronze, col, 8)
    # Tall bronze Ge halberd
    cp.add_cyl(f"{name}_Pole",  (lx + 0.24, ly - 0.10, lz), (lx + 0.24, ly - 0.10, lz + 2.45), 0.020, 0.018, mat_wood, col, 6)
    cp.add_box(f"{name}_Ge",    (lx + 0.24, ly - 0.10, lz + 2.28), (0.32, 0.04, 0.08), (0, 0, rot_z_deg), mat_bronze, col, bevel=0.005)


def build_z25_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(2501)

    setup_dusk_twilight_world(scene)
    cp.setup_cinema_render(scene, samples=128, mist_start=24.0, mist_depth=125.0,
                           mist_color=(0.36, 0.40, 0.44), mist_strength=0.52, exposure=0.14)

    c_wal = cp.make_col("Z25_Rampart_Towers")
    c_fnd = cp.make_col("Z25_LowerFoundry")
    c_prp = cp.make_col("Z25_Sentries_Braziers")
    c_nat = cp.make_col("Z25_TwilightValley_CC0")
    c_cam = cp.make_col("Z25_Camera")

    mat_blk = bpy.data.materials.new("Z25_DarkVoid")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1.0)
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96

    # World-Space BOX PBR Materials
    mat_earth  = cp.make_box_pbr_mat("Z25_RampartEarth",  "sandstone_cracks", scale=0.28, sat=0.72, val=0.66, rough_bias=0.12, bump_str=0.62, moss_tint=0.22)
    mat_dirt   = cp.make_box_pbr_mat("Z25_WallWalkDirt",  "brown_mud_rocks_01", scale=0.40, sat=0.62, val=0.58, rough_bias=0.08, bump_str=0.48)
    mat_stone  = cp.make_box_pbr_mat("Z25_BarracksStone", "mossy_stone_wall", scale=0.46, sat=0.42, val=0.72, rough_bias=0.04, bump_str=0.58, moss_tint=0.26)
    mat_wood   = cp.make_box_pbr_mat("Z25_HeavyTimber",   "rough_wood", scale=0.54, sat=0.44, val=0.30, rough_bias=0.06, bump_str=0.48)
    mat_thatch = cp.make_box_pbr_mat("Z25_TowerThatch",   "reed_roof_04", scale=0.50, sat=0.64, val=0.68, rough_bias=0.16, bump_str=0.65)
    mat_bronze = cp.make_box_pbr_mat("Z25_PatinaBronze",  "green_metal_rust", scale=0.76, sat=0.72, val=0.44, metallic=0.76, rough_bias=-0.16, bump_str=0.36)
    mat_armor  = cp.make_box_pbr_mat("Z25_LeatherArmor",  "rust_coarse_01", scale=1.20, sat=0.48, val=0.22, rough_bias=0.04, bump_str=0.32)
    mat_mtn    = cp.make_box_pbr_mat("Z25_DuskValley",    "rock_wall_08", scale=0.05, sat=0.42, val=0.26, hue=0.56, rough_bias=0.18, bump_str=0.48, moss_tint=0.65)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z25")

    cc0 = cp.CC0Library()

    # 1. Sweeping Massive Battered Rammed-Earth Citadel Rampart Wall (Receding from Y=-10 to Y=+85!)
    # Wall top walk at Z=5.0m; valley floor far below at Z=0.0m!
    cp.add_box("ValleyFloor", (15.0, 35.0, -0.4), (160.0, 150.0, 0.8), (0, 0, 0), mat_mtn, c_nat, bevel=0.0)
    # Main rampart wall body + protruding bastion pier on right
    cp.add_box("RampartCore_Main", (-1.5, 36.0, 2.5), (10.5, 98.0, 5.0), (0, 0, 0), mat_dirt, c_wal, bevel=0.06)
    cp.build_rammed_earth_wall("RampartOuterFace", (3.8, -12.0), (3.8, 82.0), 0.0, 5.05, 1.85, mat_earth, None, c_wal, rng, thatch_cap=False, erode_top=0.04)
    # Protruding defensive rammed-earth bastion tower base in foreground-right
    cp.add_box("RampartBastion_FG", (5.2, 12.5, 2.5), (3.6, 5.2, 5.0), (0, 0, 0), mat_earth, c_wal, bevel=0.06)
    # Iconic protruding square timber tie-beam ends along the outer rammed-earth wall face!
    for y_beam in range(-6, 48, 3):
        cp.add_box(f"WallBeamEnd_{y_beam}", (4.35, y_beam, 4.25), (0.85, 0.24, 0.24), (0, 0, 0), mat_wood, c_wal, bevel=0.015)

    # Outer Timber Parapet Guardrail + Pointed Defensive Log Palisade along Rampart Edge (Z=5.0m)!
    for y_p in range(-10, 44, 2):
        px = 6.6 if 10 <= y_p <= 15 else 3.85
        cp.add_cyl(f"ParPost_{y_p}", (px, y_p, 4.9), (px, y_p, 6.25), 0.085, 0.08, mat_wood, c_wal, 7)
    for rz_h in (5.45, 5.95):
        cp.add_cyl(f"ParRailA_{rz_h:.1f}", (3.85, -10.0, rz_h), (3.85, 10.0, rz_h), 0.065, 0.065, mat_wood, c_wal, 7)
        cp.add_cyl(f"ParRailB_{rz_h:.1f}", (6.60, 10.0, rz_h), (6.60, 15.2, rz_h), 0.065, 0.065, mat_wood, c_wal, 7)
        cp.add_cyl(f"ParRailC_{rz_h:.1f}", (3.85, 15.2, rz_h), (3.85, 44.0, rz_h), 0.065, 0.065, mat_wood, c_wal, 7)
    # Defensive pointed palisade screen between bastions
    for i in range(42):
        py = 5.5 + i * 0.24
        px = 3.65 if py < 10.2 else 6.40 if py < 15.0 else 3.65
        if py > 15.5:
            break
        cp.add_cyl(f"WallPal_{i}", (px, py, 4.95), (px, py, 6.35 + rng.uniform(-0.08, 0.14)), 0.058, 0.032, mat_wood, c_wal, 6)

    # 2. Four Receding Monumental Battered Rammed-Earth Rampart Watchtowers (城垣望楼)!
    build_rampart_watchtower("Tower_FG1",  (-1.8,  2.5, 5.0), 4.8, 4.8, mat_earth, mat_wood, mat_thatch, mat_blk, c_wal, rng)
    build_rampart_watchtower("Tower_Mid2", (-1.8, 17.5, 5.0), 4.6, 4.6, mat_earth, mat_wood, mat_thatch, mat_blk, c_wal, rng)
    build_rampart_watchtower("Tower_Far3", (-1.5, 42.0, 5.0), 4.4, 4.6, mat_earth, mat_wood, mat_thatch, mat_blk, c_wal, rng)
    build_rampart_watchtower("Tower_Far4", (-1.0, 66.0, 5.0), 4.2, 4.5, mat_earth, mat_wood, mat_thatch, mat_blk, c_wal, rng)

    # 3. Two Stone-Walled Thatched Guard Barracks Nestled Between the Watchtowers!
    build_stone_barracks("Barracks_FG",  (-2.6, -3.5, 5.0), 5.6, 4.0, 2.35, mat_stone, mat_wood, mat_thatch, mat_blk, c_wal, rng)
    build_stone_barracks("Barracks_Mid", (-2.6, 10.0, 5.0), 6.2, 4.0, 2.35, mat_stone, mat_wood, mat_thatch, mat_blk, c_wal, rng)

    # 4. Armored Zhou Sentries & Warm Blazing Bronze Ding Braziers Along the Wall Walk!
    for idx, (sl, syaw) in enumerate([
        ((1.25,  3.2, 5.0), 25), ((2.15,  5.2, 5.0), -18), ((3.25, 13.8, 5.0), 12),
    ]):
        build_zhou_sentry(f"RampartSentry_{idx}", sl, syaw, mat_armor, mat_wood, mat_bronze, c_prp)

    for idx, (bl, bs) in enumerate([
        ((0.85,  0.4, 5.0), 0.92), ((1.45,  4.4, 5.0), 0.85),
        ((4.45, 11.8, 5.0), 0.88), ((1.25, 14.8, 5.0), 0.86), ((1.25, 19.2, 5.0), 0.84),
    ]):
        cp.build_hero_bronze_brazier(f"Z25_WallBrazier_{idx}", bl, bs, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=True)

    # 5. Lower-Right Glowing Bronze Foundry Kilns, Thatched Smelting Huts & Smoke Plumes Below the Citadel Wall!
    for idx, (fx, fy) in enumerate([(14.5, 18.5), (18.5, 29.5), (22.5, 42.0)]):
        cp.add_cyl(f"LowKiln_{idx}", (fx, fy, 0.0), (fx, fy, 3.4), 1.45, 0.58, mat_earth, c_fnd, 14)
        cp.add_box(f"LowKilnGlow_{idx}", (fx - 0.85, fy - 0.6, 0.72), (0.8, 0.9, 1.0), (0, 0, -25), mat_flame, c_fnd, bevel=0.05)
        cp.add_safe_point_light(f"LowKilnL_{idx}", (fx - 1.2, fy - 1.0, 1.2), 360.0, (1.0, 0.42, 0.08), 0.65, c_fnd)
        cp.build_zhou_timber_shed(f"LowFoundryHut_{idx}", (fx + 4.2, fy - 2.2, 0.0), 5.2, 3.6, 2.4, 2.4, -18.0, mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=2, gable=True, ridge_h=1.2)
        # Rising pale smoke wisp from foundry kilns below
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=1.0)
        bmesh.ops.scale(bm_s, vec=(1.6, 1.6, 4.2), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"LowKilnSmoke_{idx}")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"LowKilnSmoke_{idx}", ms)
        os_.location = (fx - 0.5, fy, 6.2)
        os_.data.materials.append(mat_smoke)
        os_.visible_shadow = False
        os_.visible_glossy = False
        c_fnd.objects.link(os_)

    # 6. Sweeping Twilight Valley Hills & Grounded CC0 Trees on Far Left & Far Horizon!
    cp.build_layered_mist_mountains(
        "Z25_DuskHorizon", (-75.0, 85.0), (55.0, 145.0), -2.0,
        lambda x, y: (y - 55.0) * 0.16 + 4.5 * math.sin(x * 0.07) + 2.8 * math.cos(x * 0.15),
        mat_mtn, cc0, c_nat, rng, n_trees=32, mist_mat=mat_smoke
    )
    cp.build_layered_mist_mountains(
        "Z25_LeftOuterHills", (-65.0, -14.0), (-5.0, 75.0), -1.0,
        lambda x, y: max(0.0, (-14.0 - x) * 0.18) + 2.5 * math.sin(y * 0.12),
        mat_mtn, cc0, c_nat, rng, n_trees=20, mist_mat=mat_smoke
    )

    # 24mm Elevated Sweeping Rampart Perspective Camera
    cam_d = bpy.data.cameras.new("Z25_HeroCam")
    cam_d.lens = 24.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 420.0
    cam_o = bpy.data.objects.new("Z25_HeroCam", cam_d)
    cam_o.location = (8.8, -8.2, 9.65)
    direction = Vector((1.2, 22.0, 6.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z25_东西城垣望楼与守卫兵舍.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z25_东西城垣望楼与守卫兵舍.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z25 v1 Cinema Twilight Rampart Watchtowers rendered: {out_jpg}")


if __name__ == "__main__":
    build_z25_scene()
