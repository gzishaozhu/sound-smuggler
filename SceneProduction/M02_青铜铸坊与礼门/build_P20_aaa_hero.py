# -*- coding: utf-8 -*-
"""
P20 引溪淬火石砌总暗涵 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图幽深潮湿的地下块石拱券引溪暗涵：
- 真·径向块石拱券砌筑而成的【宏伟地下石砌圆拱暗涵隧道】（纵深 42m，左右粗犷潮湿青苔乱石边墙 +
  高起青苔石板步廊 + 顶部留出 3 口方正【铸铁方格栅透光天窗井】，洒下清冷天光柱！）；
- 隧道每隔 5.5m 矗立一榀【重木横梁 + 双侧斜撑木构架】，梁柱接点与墙锚均饰以【绿锈青铜包角铁件与悬垂青铜铁环】！
- 涵底中央为【清澈泛光浅石槽引溪水道】，倒映头顶铁栅天光；左右石墙泄水孔顺壁泻下晶莹水帘！
- 零体积雾噪点，纯物理高对比天光 + 潮湿苔石高光反射，电影级《神海/瘟疫传说》质感！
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


def build_p20_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(12001)

    # Bright cool overcast sky OUTSIDE the tunnel so crisp daylight shafts pour down ONLY through the 3 skylight grates!
    cp.setup_overcast_hdri_world(scene, strength=3.40, rot_deg=115.0, sun_elev=72.0, sun_azim=150.0, sun_energy=4.80, preset="overcast_clouds", sky_sat=0.30, sky_contrast=0.30)
    cp.setup_cinema_render(scene, samples=128, mist_start=16.0, mist_depth=64.0,
                           mist_color=(0.48, 0.50, 0.46), mist_strength=0.32, exposure=0.45)

    c_tun = cp.make_col("P20_VaultedStoneCulvert")
    c_tmb = cp.make_col("P20_TimberBraces_Grates")
    c_wat = cp.make_col("P20_Stream_Waterfalls")
    c_lgt = cp.make_col("P20_SkylightShafts")
    c_cam = cp.make_col("P20_Camera")

    # World-Space BOX PBR Materials (warm damp earthy mossy stone, matte wet curb flagstones, dark rough timber, verdigris bronze!)
    mat_vault  = cp.make_box_pbr_mat("P20_WetVaultStone", "mossy_stone_wall", scale=0.46, sat=0.62, val=0.64, rough_bias=0.06, bump_str=0.84, wet_puddle=0.14, moss_tint=0.42, ao_strength=0.72, disp_scale=0.035)
    mat_curb   = cp.make_box_pbr_mat("P20_WetCurbFlag",   "monastery_stone_floor", scale=0.48, sat=0.58, val=0.56, rough_bias=0.02, bump_str=0.76, wet_puddle=0.22, moss_tint=0.38, ao_strength=0.72, disp_scale=0.022)
    mat_bed    = cp.make_box_pbr_mat("P20_StreamBed",     "stony_dirt_path", scale=0.48, sat=0.64, val=0.48, rough_bias=-0.04, bump_str=0.80, wet_puddle=0.35, moss_tint=0.30, ao_strength=0.70)
    mat_wood   = cp.make_box_pbr_mat("P20_DampTimber",    "bark_brown_02", scale=0.58, sat=0.48, val=0.26, rough_bias=0.04, bump_str=0.80, ao_strength=0.74)
    mat_bronze = cp.make_sculpted_bronze_mat("P20_PatinaBracket")
    mat_iron   = cp.make_box_pbr_mat("P20_GrateIron",     "rusty_metal_02", scale=0.85, sat=0.28, val=0.22, metallic=0.82, rough_bias=-0.04, bump_str=0.42)
    mat_water  = cp.make_clear_shallow_water_mat("P20_CulvertStream", ripple_center=None, ripple_amp=0.38)

    # Delicate glassy water-cascade shader for thin sidewall water trickles
    mat_fall = bpy.data.materials.new("P20_WaterCascade")
    mat_fall.use_nodes = True
    nt = mat_fall.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.88, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.333
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.92
    bsdf.inputs["Alpha"].default_value = 0.22

    cc0 = cp.CC0Library()

    # 1. Tunnel Floor, Raised Wet Stone Curb Walkways & Central Glistening Shallow Stream!
    # Tunnel runs along Y = -4.0..+44.0 (width X = -2.6..+2.6, arch springline Z = 2.15, crown Z = 4.45)
    cp.add_box("StreamBedFloor", (0.0, 20.0, -0.35), (6.5, 52.0, 0.65), (0, 0, 0), mat_bed, c_wat, bevel=0.0)
    cp.add_box("CentralStreamWater", (0.0, 20.0, 0.08), (2.45, 50.0, 0.10), (0, 0, 0), mat_water, c_wat, bevel=0.0)
    # Raised left & right uneven stone walkway curbs flanking the central water channel
    for sx in (-1.92, 1.92):
        for seg in range(28):
            sy = -3.0 + seg * 1.68
            cp.add_box(f"CurbSlab_{sx:+.1f}_{seg}", (sx + rng.uniform(-0.06, 0.06), sy, 0.16 + rng.uniform(-0.02, 0.02)),
                       (1.48, 1.62, 0.36), (0, 0, rng.uniform(-1.5, 1.5)), mat_curb, c_tun, bevel=0.035)
    # Rear dark end-cap + front light-seal behind camera so ONLY the 3 ceiling skylights admit daylight!
    cp.add_box("TunnelBackCap",  (0.0, 44.5, 2.4), (7.5, 1.2, 6.2), (0, 0, 0), mat_vault, c_tun, bevel=0.0)
    cp.add_box("TunnelFrontCap", (0.0, -4.5, 2.4), (7.5, 1.2, 6.2), (0, 0, 0), mat_vault, c_tun, bevel=0.0)

    # 2. Cyclopean Mossy Sidewalls + True Radial Stone-Voussoir Barrel Vault Arch (Leaving 3 Skylight Wells Open!)
    skylight_ys = [5.2, 15.2, 25.6]  # Each skylight opening is 2.6m long along Y, 1.95m wide along X!

    # Vertical mossy stone lower sidewalls (Z = 0.0..2.25)
    for sx in (-2.75, 2.75):
        cp.build_cyclopean_wall(f"LowerSideWall_{sx:+.1f}", (sx, -4.0), (sx, 44.0), 0.0, 2.25, 0.95,
                                mat_vault, c_tun, rng, course_h=0.36, block_w=0.68)

    # Radial barrel-vault stone voussoir rings running every 1.25m along Y from -3.5 to +43.5!
    arch_r = 2.65
    spring_z = 2.10
    n_vous = 15
    y_cur = -3.5
    ring_i = 0
    while y_cur < 43.5:
        in_skylight = any(abs(y_cur - sy) < 1.45 for sy in skylight_ys)
        for vi in range(n_vous):
            ang = math.pi * (vi + 0.5) / n_vous  # 0 (right) -> pi/2 (crown) -> pi (left)
            # Leave crown center open where a skylight shaft pierces the vault!
            if in_skylight and (5 <= vi <= 9):
                continue
            vx = arch_r * math.cos(ang)
            vz = spring_z + arch_r * math.sin(ang) * 0.88
            tilt_y = math.degrees(ang - math.pi * 0.5)
            # Thick stone voussoir block with subtle rustic irregularity
            cp.add_box(f"Vous_{ring_i}_{vi}",
                       (vx + rng.uniform(-0.025, 0.025), y_cur, vz + rng.uniform(-0.025, 0.025)),
                       (0.72, 1.28, 0.68), (0, tilt_y, 0), mat_vault, c_tun, bevel=0.04)
        y_cur += 1.22
        ring_i += 1

    # 3. 3 Shallow Recessed Overhead Square Skylight Wells with Crisscrossed Iron Grates (Bright Sky Shines Through!)
    for si, sy in enumerate(skylight_ys):
        # Shallow stone well collar framing the skylight opening (Z = 4.25..4.85m so sky is clearly visible!)
        cp.add_box(f"SkyWellN_{si}", ( 0.0,  sy + 1.48, 4.55), (2.45, 0.34, 0.65), (0, 0, 0), mat_vault, c_tun, bevel=0.03)
        cp.add_box(f"SkyWellS_{si}", ( 0.0,  sy - 1.48, 4.55), (2.45, 0.34, 0.65), (0, 0, 0), mat_vault, c_tun, bevel=0.03)
        cp.add_box(f"SkyWellL_{si}", (-1.22, sy,        4.55), (0.34, 3.05, 0.65), (0, 0, 0), mat_vault, c_tun, bevel=0.03)
        cp.add_box(f"SkyWellR_{si}", ( 1.22, sy,        4.55), (0.34, 3.05, 0.65), (0, 0, 0), mat_vault, c_tun, bevel=0.03)
        # Crisscrossed forged-iron drainage grate bars across top of well (Z = 4.62m)
        for gx in (-0.85, -0.52, -0.18, 0.18, 0.52, 0.85):
            cp.add_box(f"GrateBarX_{si}_{gx:+.2f}", (gx, sy, 4.62), (0.06, 2.75, 0.07), (0, 0, 0), mat_iron, c_tmb, bevel=0.008)
        for gy_off in (-1.05, -0.70, -0.35, 0.0, 0.35, 0.70, 1.05):
            cp.add_box(f"GrateBarY_{si}_{gy_off:+.2f}", (0.0, sy + gy_off, 4.62), (2.25, 0.06, 0.07), (0, 0, 0), mat_iron, c_tmb, bevel=0.008)
        # Soft diffused skylight bounce illuminating warm mossy stone walls & timber beams (NO harsh white water hotspot!)
        ld = bpy.data.lights.new(f"SkylightArea_{si}", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = 2.0
        ld.size_y = 2.6
        ld.energy = 240.0 if si < 2 else 190.0
        ld.color = (0.94, 0.96, 0.92)
        ld.spread = math.radians(125.0)
        lo = bpy.data.objects.new(f"SkylightArea_{si}", ld)
        lo.location = (0.0, sy, 4.30)
        lo.rotation_euler = (0.0, 0.0, 0.0)
        lo.visible_glossy = False
        c_lgt.objects.link(lo)
    # Subtle foreground bounce fill behind camera so foreground collar beam, bronze rings & masonry shine richly!
    cp.add_safe_point_light("ForeBounceFill", (0.0, 0.4, 2.45), 85.0, (0.92, 0.94, 0.88), 1.4, c_lgt)

    # 4. Receding Heavy Dark-Timber Collar-Beam & Knee-Strut Bracing Frames with Patinated Bronze Brackets & Hanging Rings!
    brace_ys = [2.2, 10.2, 20.2, 30.6]
    for bi, by in enumerate(brace_ys):
        # Heavy horizontal collar beam spanning the upper vault (Z = 3.55)
        cp.add_box(f"CollarBeam_{bi}", (0.0, by, 3.58), (3.85, 0.28, 0.30), (0, 0, 0), mat_wood, c_tmb, bevel=0.02)
        # Twin angled diagonal knee struts anchoring collar beam into left/right stone haunches
        cp.add_cyl(f"KneeStrutL_{bi}", (-2.38, by, 2.22), (-1.22, by, 3.55), 0.14, 0.14, mat_wood, c_tmb, 6)
        cp.add_cyl(f"KneeStrutR_{bi}", ( 2.38, by, 2.22), ( 1.22, by, 3.55), 0.14, 0.14, mat_wood, c_tmb, 6)
        # Patinated green bronze wall anchor plates + collar beam iron straps + hanging bronze mooring rings!
        for sx in (-2.42, 2.42):
            cp.add_box(f"WallPlate_{bi}_{sx:+.1f}", (sx, by, 2.15), (0.14, 0.44, 0.56), (0, 0, 0), mat_bronze, c_tmb, bevel=0.015)
        for rx in (-0.98, 0.98):
            cp.add_box(f"BeamStrap_{bi}_{rx:+.1f}", (rx, by, 3.58), (0.16, 0.34, 0.38), (0, 0, 0), mat_bronze, c_tmb, bevel=0.01)
            # Hanging patinated bronze ring beneath strap (matching concept art!)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.11, minor_radius=0.022, location=(rx, by, 3.28), rotation=(math.radians(90), 0, 0))
            ring_o = bpy.context.active_object
            ring_o.name = f"BronzeRing_{bi}_{rx:+.1f}"
            ring_o.data.materials.append(mat_bronze)
            for col in list(ring_o.users_collection):
                col.objects.unlink(ring_o)
            c_tmb.objects.link(ring_o)

    # 5. Thin Translucent Sidewall Water Trickles Hugging the Damp Stone Wall & Wet Pebbles!
    for wi, (sx, wy) in enumerate([(-2.22, 4.8), (2.22, 6.2), (-2.22, 15.0), (2.22, 16.8)]):
        cp.add_box(f"DrainSlot_{wi}", (sx * 1.06, wy, 2.02), (0.32, 0.44, 0.28), (0, 0, 0), mat_iron, c_wat, bevel=0.0)
        for st_i in range(5):
            xo = sx * (0.985 + (st_i % 2) * 0.008)
            yo = wy + (st_i - 2.0) * 0.065
            cp.add_cyl(f"WaterFall_{wi}_{st_i}", (xo, yo, 1.98), (xo * 0.975, yo, 0.32), 0.012, 0.022, mat_fall, c_wat, 6)

    # Scattered damp pebbles & stones along the edges of the stream bed
    for i in range(18):
        cc0.spawn("boulder", f"P20_Pebble_{i}",
                  (rng.choice([-1.25, 1.25]) + rng.uniform(-0.25, 0.25), rng.uniform(1.0, 26.0), 0.06),
                  scale=rng.uniform(0.14, 0.28), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_wat)

    # 21mm Atmospheric Subterranean Culvert Camera (symmetrical receding perspective framed by foreground collar beam & overhead grates!)
    cam_d = bpy.data.cameras.new("P20_HeroCam")
    cam_d.lens = 21.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 180.0
    cam_o = bpy.data.objects.new("P20_HeroCam", cam_d)
    cam_o.location = (0.06, -1.65, 1.72)
    direction = Vector((0.0, 22.0, 2.32)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P20_引溪淬火石砌总暗涵.jpg")
    out_blend = os.path.join(ZONES_DIR, "P20_引溪淬火石砌总暗涵.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P20 v1 Cinema Vaulted Subterranean Stone Culvert rendered: {out_jpg}")


if __name__ == "__main__":
    build_p20_scene()
