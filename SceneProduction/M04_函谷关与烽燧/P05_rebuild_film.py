import os, sys, math, random
import bpy, bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_film_aaa_lib as lib

PANO_OUT_DIR = os.path.join(SCRIPT_DIR, "04_FilmAAA_07_ZonePanoramas")
os.makedirs(PANO_OUT_DIR, exist_ok=True)


def make_waterfall_mat():
    m = bpy.data.materials.new("P05_Waterfall")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.58, 0.72, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Emission Color"].default_value = (0.42, 0.56, 0.66, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.14
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # Soft feather mask fading alpha to 0.0 at left/right (X=0,1) and top/bottom (Z=0,1) edges!
    sub_x = nt.nodes.new("ShaderNodeMath"); sub_x.operation = 'SUBTRACT'; sub_x.inputs[1].default_value = 0.5
    abs_x = nt.nodes.new("ShaderNodeMath"); abs_x.operation = 'ABSOLUTE'
    map_x = nt.nodes.new("ShaderNodeMapRange"); map_x.inputs["From Min"].default_value = 0.12; map_x.inputs["From Max"].default_value = 0.48
    map_x.inputs["To Min"].default_value = 1.0; map_x.inputs["To Max"].default_value = 0.0; map_x.clamp = True
    nt.links.new(sep.outputs["X"], sub_x.inputs[0]); nt.links.new(sub_x.outputs["Value"], abs_x.inputs[0]); nt.links.new(abs_x.outputs["Value"], map_x.inputs["Value"])
    sub_z = nt.nodes.new("ShaderNodeMath"); sub_z.operation = 'SUBTRACT'; sub_z.inputs[1].default_value = 0.5
    abs_z = nt.nodes.new("ShaderNodeMath"); abs_z.operation = 'ABSOLUTE'
    map_z = nt.nodes.new("ShaderNodeMapRange"); map_z.inputs["From Min"].default_value = 0.20; map_z.inputs["From Max"].default_value = 0.49
    map_z.inputs["To Min"].default_value = 1.0; map_z.inputs["To Max"].default_value = 0.0; map_z.clamp = True
    nt.links.new(sep.outputs["Z"], sub_z.inputs[0]); nt.links.new(sub_z.outputs["Value"], abs_z.inputs[0]); nt.links.new(abs_z.outputs["Value"], map_z.inputs["Value"])
    edge_mul = nt.nodes.new("ShaderNodeMath"); edge_mul.operation = 'MULTIPLY'
    nt.links.new(map_x.outputs["Result"], edge_mul.inputs[0]); nt.links.new(map_z.outputs["Result"], edge_mul.inputs[1])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (18.0, 2.0, 1.4)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5; ns.inputs["Detail"].default_value = 9.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.34; ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.80; ramp.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    fin_mul = nt.nodes.new("ShaderNodeMath"); fin_mul.operation = 'MULTIPLY'
    nt.links.new(edge_mul.outputs["Value"], fin_mul.inputs[0]); nt.links.new(ramp.outputs["Color"], fin_mul.inputs[1])
    nt.links.new(fin_mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def add_stepped_wall_segment(name, p0, p1, width, wall_depth, mats, col, lcol, steps=18, torches=2):
    """Great-Wall-style stepped mountain rampart climbing from p0=(x0,y0,z0) to p1=(x1,y1,z1)."""
    v0 = Vector(p0); v1 = Vector(p1)
    dv = v1 - v0
    horiz = Vector((dv.x, dv.y, 0.0))
    length = horiz.length
    yaw = math.atan2(dv.y, dv.x)
    bm = bmesh.new(); bm_par = bmesh.new()
    step_len = length / steps
    for i in range(steps):
        t = (i + 0.5) / steps
        pt = v0.lerp(v1, t)
        mat = Matrix.Translation((pt.x, pt.y, pt.z - wall_depth * 0.5)) @ Matrix.Rotation(yaw, 4, 'Z')
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat @ Matrix.Diagonal((step_len + 0.18, width, wall_depth, 1.0)))
        for sy in (-1, 1):
            pmat = Matrix.Translation((pt.x, pt.y, pt.z + 0.52)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((0.0, sy * (width * 0.5 - 0.28), 0.0))
            bmesh.ops.create_cube(bm_par, size=1.0, matrix=pmat @ Matrix.Diagonal((step_len + 0.08, 0.52, 1.05, 1.0)))
            if i % 2 == 0:
                mmat = Matrix.Translation((pt.x, pt.y, pt.z + 1.25)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((0.0, sy * (width * 0.5 - 0.28), 0.0))
                bmesh.ops.create_cube(bm_par, size=1.0, matrix=mmat @ Matrix.Diagonal((step_len * 0.62, 0.52, 0.65, 1.0)))
    lib.finalize(f"{name}_Body", bm, (0, 0, 0), mats["ashlar"], col, uv=0.85)
    lib.finalize(f"{name}_Par", bm_par, (0, 0, 0), mats["monolith"], col, uv=0.85)
    for k in range(torches):
        tk = (k + 0.5) / torches
        tp = v0.lerp(v1, tk)
        lib.add_ding_brazier(tp.x, tp.y, tp.z + 1.15, mats, col, lcol, scale=0.58, energy=2000.0, sparks=True, plinth=False)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=128, exposure=0.25)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(36, -26, -34), sun_energy=2.0,
                                 mist_center=(12, 55, 8), mist_size=(240, 260, 120), mist_density=0.0056, mist_y_fade=True)
    mats = lib.make_standard_palette()
    mats["rammed_earth"] = lib.make_qin_stone(
        "P05_RammedLoess", "clay_plaster", uv_scale=0.16, val=0.54, sat=0.52,
        tint_rgb=(0.82, 0.68, 0.48), bump_str=0.95, ao_fac=0.72, streak_fac=0.45
    )

    # 1. Steep Sculpted Mountain Ridges (Left Waterfall Cliff + Right Summit Peak + Deep Abyss + Distant Peaks)
    bm_m = bmesh.new(); nx, ny = 84, 72; mg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -30.0 + ty * 170.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -75.0 + tx * 165.0
            # Left ridge crest around x = -22, y = 25; Right summit peak around x = 24, y = 48; deep saddle between x = 0..14!
            d_left = math.hypot((x + 26.0) / 28.0, (y - 18.0) / 36.0)
            d_right = math.hypot((x - 24.0) / 24.0, (y - 46.0) / 28.0)
            h_left = 36.0 * math.exp(-d_left * d_left * 0.9)
            h_right = 44.0 * math.exp(-d_right * d_right * 1.1)
            saddle_cut = -14.0 * math.exp(-((x - 4.0) / 10.5) ** 2) * math.exp(-((y - 34.0) / 26.0) ** 2)
            crag = 3.2 * math.sin(x * 0.14 + y * 0.11) + 1.6 * math.cos(x * 0.34 - y * 0.28)
            z = -12.0 + max(h_left, h_right) + saddle_cut + crag
            row.append(bm_m.verts.new((x, y, z)))
        mg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_m.faces.new((mg[iy][ix], mg[iy][ix + 1], mg[iy + 1][ix + 1], mg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    lib.finalize("P05_EastRidgeTerrain", bm_m, (0, 0, 0), mats["cliff"], col, uv=0.11, smooth=True)

    # Background towering misty mountain ranges closing 100% of skyline
    lib.add_mist_mountain("P05_BgPeakL", -46.0, 96.0, 140.0, 82.0, mats["cliff_far"], col, seed=141, z_base=-18.0)
    lib.add_mist_mountain("P05_BgPeakC", 6.0, 155.0, 190.0, 74.0, mats["cliff_far"], col, seed=149, z_base=-22.0)
    lib.add_mist_mountain("P05_BgPeakR", 62.0, 138.0, 165.0, 68.0, mats["cliff_far"], col, seed=157, z_base=-22.0)

    # 2. Lower Left Cliffside Bamboo-Scroll Archive Grotto & Feathered Translucent Waterfall (Z19)!
    # Protruding cleanly in front of left cliff slope so warm torchlit archive chambers read clearly!
    lib.add_box("GrottoPlinth", -23.5, -13.0, -17.0, -6.5, -4.0, 3.2, mats["monolith"], col, 0.05)
    lib.add_box("GrottoFrameLow", -22.5, -14.5, -15.5, -8.5, 3.2, 8.6, mats["ashlar"], col, 0.05)
    lib.add_box("GrottoVoidLow", -21.2, -15.8, -16.0, -10.0, 3.2, 7.2, mats["dark_void"], col, 0.02)
    lib.add_box("GrottoFrameUp", -23.0, -15.0, -13.5, -6.5, 8.6, 13.8, mats["ashlar"], col, 0.05)
    lib.add_box("GrottoVoidUp", -21.6, -16.2, -14.0, -8.0, 8.6, 12.4, mats["dark_void"], col, 0.02)
    lib.add_box("GrottoDesk", -19.8, -17.2, -14.6, -13.2, 3.2, 4.15, mats["timber"], col, 0.02)
    for gx, gy, gz in [(-21.6, -15.4, 5.4), (-15.4, -15.4, 5.4), (-21.8, -13.4, 10.6), (-15.8, -13.4, 10.6)]:
        lib.add_wall_torch(gx, gy, gz, mats, col, lcol, energy=2600.0, scale=0.85)
    # Soft edge-feathered translucent waterfall nestled cleanly in the rock cleft beside the grotto
    m_wf = make_waterfall_mat()
    for wi, (wx, wy, ww, wz2) in enumerate([(-11.4, -10.5, 2.4, 17.5), (-10.4, -9.8, 1.8, 15.0)]):
        bm_wf = bmesh.new()
        for iz in range(16):
            t0 = iz / 16.0; t1 = (iz + 1) / 16.0
            z0 = -1.0 + t0 * (wz2 + 1.0); z1 = -1.0 + t1 * (wz2 + 1.0)
            y0 = wy - 1.6 * (1.0 - t0) ** 1.4; y1 = wy - 1.6 * (1.0 - t1) ** 1.4
            w0 = ww * (0.65 + 0.55 * (1.0 - t0)); w1 = ww * (0.65 + 0.55 * (1.0 - t1))
            v0 = bm_wf.verts.new((wx - w0 * 0.5, y0, z0)); v1 = bm_wf.verts.new((wx + w0 * 0.5, y0, z0))
            v2 = bm_wf.verts.new((wx + w1 * 0.5, y1, z1)); v3 = bm_wf.verts.new((wx - w1 * 0.5, y1, z1))
            bm_wf.faces.new((v0, v1, v2, v3))
        lib.finalize(f"P05_WaterfallStream_{wi}", bm_wf, (0, 0, 0), m_wf, col, smooth=True)
    lib.add_box("P05_PlungePool", -16.0, -7.0, -16.0, -6.0, -0.9, -0.5, mats["water"], col, 0.0)

    # 3. Winding Stepped Mountain Ramparts & Slotted Counterweight Winch Tower (Z20)!
    # Foreground climbing rampart (bottom-center -> right mid-bastion -> climbs up to center winch tower -> left upper bastion)
    add_stepped_wall_segment("P05_WallFore", (-5.0, -16.0, -1.0), (16.5, -2.0, 12.2), 4.2, 11.0, mats, col, lcol, steps=22, torches=3)
    lib.add_box("P05_RightMidBastion", 14.5, 22.0, -5.5, 2.0, -6.0, 13.0, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("P05_RightMidPar", 14.5, 22.0, -5.5, 2.0, 13.0, mats["monolith"], col, merlon_step=1.6)
    lib.add_qin_banner(20.5, -1.5, 14.0, 6.8, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    add_stepped_wall_segment("P05_WallMid", (16.5, 0.0, 12.5), (-3.5, 18.0, 21.5), 4.0, 13.0, mats, col, lcol, steps=20, torches=3)
    add_stepped_wall_segment("P05_WallUpperL", (-3.5, 18.0, 21.5), (-18.5, 26.0, 29.0), 4.2, 14.0, mats, col, lcol, steps=16, torches=2)
    add_stepped_wall_segment("P05_WallUpperBridgeApproach", (-18.5, 26.0, 29.0), (-3.0, 32.0, 31.5), 4.5, 15.0, mats, col, lcol, steps=14, torches=2)

    # Slotted Stone Counterweight Winch Tower (center, x = -4.2, y = 14.5, z = 4..24m)
    lib.add_box("WinchTowerL", -6.2, -4.6, 12.2, 16.5, 2.0, 23.0, mats["ashlar"], col, 0.05)
    lib.add_box("WinchTowerR", -3.2, -1.6, 12.2, 16.5, 2.0, 23.0, mats["ashlar"], col, 0.05)
    lib.add_box("WinchTowerBack", -6.2, -1.6, 15.2, 16.8, 2.0, 23.0, mats["ashlar"], col, 0.05)
    # Suspended heavy stone counterweight block inside vertical slot + top timber gantry
    lib.add_box("CounterweightStone", -4.5, -3.3, 13.0, 14.6, 10.5, 13.8, mats["monolith_light"], col, 0.04)
    lib.add_box("WinchCable", -4.0, -3.8, 13.7, 13.9, 13.8, 26.2, mats["iron"], col, 0.01)
    for wx in (-5.4, -2.4):
        lib.add_box(f"WinchPost_{wx}", wx - 0.22, wx + 0.22, 13.5, 14.1, 22.8, 26.8, mats["timber"], col, 0.02)
    lib.add_box("WinchTopBeam", -6.0, -1.8, 13.4, 14.2, 26.2, 26.9, mats["planks"], col, 0.02)

    # 4. High Single-Arch Stone Viaduct Bridge (Z21) spanning the abyss to the Summit Beacon Fortress!
    lib.add_box("BridgeWestBastion", -6.5, 1.5, 28.0, 36.0, 6.0, 33.5, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("BridgeWestPar", -6.5, 1.5, 28.0, 36.0, 33.5, mats["monolith"], col, merlon_step=1.6)
    lib.add_qin_banner(-2.5, 30.0, 34.5, 7.0, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    # Arch spanning x = 1.5..19.5 at y = 34.0, deck z = 31.8m
    lib.add_stone_arch_wall("P05_HighArchBridge", 10.5, 32.0, 5.2, 10.2, 7.6, 22.5, 32.0, mats["ashlar"], mats["monolith_light"], col, segs=28)
    lib.add_corbelled_parapet("P05_HighArchPar", 0.5, 20.5, 32.0, 37.2, 32.0, mats["monolith"], col, merlon_step=1.8)

    # 5. Upper Right Summit Main Beacon Fortress (Z23) + Roaring Fire & Dark Wolf-Smoke Plume!
    fx, fy, fz = 26.0, 42.0, 29.0
    lib.add_box("SummitFortBase", fx - 10.5, fx + 10.5, fy - 9.5, fy + 9.5, 14.0, fz + 4.5, mats["ashlar"], col, 0.08)
    lib.add_box("SummitFortLoess", fx - 9.8, fx + 9.8, fy - 8.8, fy + 8.8, fz + 4.5, fz + 9.2, mats["rammed_earth"], col, 0.08)
    lib.add_parapet_ring("SummitFortPar1", fx - 9.8, fx + 9.8, fy - 8.8, fy + 8.8, fz + 9.2, mats["monolith"], col, merlon_step=1.9)
    lib.add_box("SummitFortTier2", fx - 6.2, fx + 6.2, fy - 5.8, fy + 5.8, fz + 9.2, fz + 15.2, mats["rammed_earth"], col, 0.06)
    lib.add_parapet_ring("SummitFortPar2", fx - 6.2, fx + 6.2, fy - 5.8, fy + 5.8, fz + 15.2, mats["monolith"], col, merlon_step=1.6)
    # Roaring Summit Beacon Fire + Sweeping Dark Charcoal Wolf-Smoke Plume!
    lib.add_vol_fire_volume((fx, fy, fz + 18.8), 4.2, 4.2, 7.2, mats["fire_big"], col)
    ld_b = bpy.data.lights.new("P05_BeaconBlaze", type='POINT')
    ld_b.energy = 32000.0; ld_b.color = (1.0, 0.36, 0.03); ld_b.shadow_soft_size = 2.6
    lo_b = bpy.data.objects.new(ld_b.name, ld_b); lo_b.location = (fx - 1.5, fy - 4.0, fz + 19.2); lo_b.visible_glossy = False
    lcol.objects.link(lo_b)
    m_sm = lib.make_volumetric_smoke_plume("P05_SummitSmoke", density=1.35, color=(0.14, 0.16, 0.18))
    bm_sm = bmesh.new(); bmesh.ops.create_cube(bm_sm, size=2.0)
    for v in bm_sm.verts:
        v.co.z = (v.co.z + 1.0) * 0.5
    mesh_sm = bpy.data.meshes.new("P05_SummitSmokeMesh"); bm_sm.to_mesh(mesh_sm); bm_sm.free()
    obj_sm = bpy.data.objects.new(mesh_sm.name, mesh_sm)
    obj_sm.location = (fx + 1.0, fy, fz + 19.2); obj_sm.scale = (11.5, 11.5, 34.0)
    obj_sm.rotation_euler = (0.0, math.radians(42), 0.0)
    obj_sm.data.materials.append(m_sm); col.objects.link(obj_sm)

    # Flags around summit fortress + pines rooted firmly on cliffs + guards
    for bx, by, bz in [(fx - 5.5, fy - 5.0, fz + 16.0), (fx + 5.5, fy - 5.0, fz + 16.0), (fx - 9.0, fy - 8.0, fz + 10.2), (-18.5, 26.0, 30.0)]:
        lib.add_qin_banner(bx, by, bz, 6.2, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    for px, py, pz, sc in [(-28.0, 14.0, 16.5, 1.3), (-32.0, 26.0, 21.5, 1.4)]:
        lib.add_cliff_pine(px, py, pz, sc, mats, col, seed=int(abs(px * 10)))
    for gx, gy, gz, rot in [(-20.0, -10.8, 2.2, 180), (-16.8, -10.8, 2.2, 180), (17.5, -1.5, 13.0, 40), (8.0, -8.5, 6.2, 35)]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rot))

    # 6. Epic Sweeping Diagonal Mountain Ridge Camera matching P05 Concept Art
    lib.set_camera(scene, "Cam_P05", loc=(-9.5, -40.0, 15.5), target=(3.5, 24.0, 20.0), lens=21.0)
    blend_p = os.path.join(PANO_OUT_DIR, "P05_东山脊盘山秦垣与最高主烽燧全景_FilmAAA.blend")
    jpg_p = os.path.join(PANO_OUT_DIR, "P05_东山脊盘山秦垣与最高主烽燧全景_FilmAAA.jpg")
    lib.save_and_render(scene, blend_p, jpg_p)


if __name__ == "__main__":
    main()
