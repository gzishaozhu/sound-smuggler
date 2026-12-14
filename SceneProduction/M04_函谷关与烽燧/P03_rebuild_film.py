import os, sys, math
import bpy, bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_film_aaa_lib as lib

PANO_OUT_DIR = os.path.join(SCRIPT_DIR, "04_FilmAAA_07_ZonePanoramas")
os.makedirs(PANO_OUT_DIR, exist_ok=True)


def add_beacon_bell_tower(name, cx, cy, z0, mats, col, lcol, scale=1.0, smoke=True):
    w = 8.4 * scale; h_st = 4.2 * scale; h_lo = 6.8 * scale
    lib.add_box(f"{name}_Base", cx - w * 0.54, cx + w * 0.54, cy - w * 0.54, cy + w * 0.54, z0 - 6.0 * scale, z0 + h_st, mats["ashlar"], col, 0.06)
    bm = bmesh.new(); hb = w * 0.50; ht = w * 0.44; z1 = z0 + h_st; z2 = z1 + h_lo
    v0 = [bm.verts.new((cx - hb, cy - hb, z1)), bm.verts.new((cx + hb, cy - hb, z1)),
          bm.verts.new((cx + hb, cy + hb, z1)), bm.verts.new((cx - hb, cy + hb, z1))]
    v1 = [bm.verts.new((cx - ht, cy - ht, z2)), bm.verts.new((cx + ht, cy - ht, z2)),
          bm.verts.new((cx + ht, cy + ht, z2)), bm.verts.new((cx - ht, cy + ht, z2))]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    lib.finalize(f"{name}_Loess", bm, (0, 0, 0), mats["rammed_earth"], col, uv=0.8)
    lib.add_parapet_ring(f"{name}_Par", cx - ht, cx + ht, cy - ht, cy + ht, z2, mats["monolith"], col, merlon_step=1.6 * scale)

    bw = 2.4 * scale; bh = 4.2 * scale
    for sx in (-bw, bw):
        for sy in (-bw, bw):
            lib.add_box(f"{name}_BPost_{sx}_{sy}", cx + sx - 0.28 * scale, cx + sx + 0.28 * scale,
                        cy + sy - 0.28 * scale, cy + sy + 0.28 * scale, z2, z2 + bh, mats["timber"], col, 0.02)
    lib.add_box(f"{name}_BTop1", cx - bw - 0.9 * scale, cx + bw + 0.9 * scale, cy - bw - 0.9 * scale, cy + bw + 0.9 * scale,
                z2 + bh, z2 + bh + 0.65 * scale, mats["monolith"], col, 0.03)
    lib.add_box(f"{name}_BTop2", cx - bw * 0.72, cx + bw * 0.72, cy - bw * 0.72, cy + bw * 0.72,
                z2 + bh + 0.65 * scale, z2 + bh + 1.45 * scale, mats["monolith_light"], col, 0.03)
    bm_bl = bmesh.new()
    bmesh.ops.create_cone(bm_bl, cap_ends=True, segments=18, radius1=1.15 * scale, radius2=0.62 * scale, depth=2.1 * scale,
                          matrix=Matrix.Translation((cx, cy, z2 + bh * 0.54)))
    lib.finalize(f"{name}_Bell", bm_bl, (0, 0, 0), mats["bronze"], col, smooth=True)

    for sx in (-ht * 0.72, ht * 0.72):
        lib.add_ding_brazier(cx + sx, cy - ht * 0.45, z2 + 0.4, mats, col, lcol, scale=0.72 * scale, energy=2400.0 * scale, sparks=True, plinth=False)
    if smoke:
        m_sm = lib.make_volumetric_smoke_plume(f"{name}_Smoke", density=1.05, color=(0.18, 0.20, 0.22))
        bm_sm = bmesh.new(); bmesh.ops.create_cube(bm_sm, size=2.0)
        for v in bm_sm.verts:
            v.co.z = (v.co.z + 1.0) * 0.5
        mesh_sm = bpy.data.meshes.new(f"{name}_SmokeMesh"); bm_sm.to_mesh(mesh_sm); bm_sm.free()
        obj_sm = bpy.data.objects.new(mesh_sm.name, mesh_sm)
        obj_sm.location = (cx + ht * 0.65, cy, z2 + 2.2 * scale)
        obj_sm.scale = (4.8 * scale, 4.8 * scale, 18.0 * scale)
        obj_sm.rotation_euler = (0.0, math.radians(32), 0.0)
        obj_sm.data.materials.append(m_sm); col.objects.link(obj_sm)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=128, exposure=0.48)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(38, -24, -36), sun_energy=2.8,
                                 mist_center=(14, 90, 6), mist_size=(240, 320, 130), mist_density=0.0052, mist_y_fade=True)
    mats = lib.make_standard_palette()
    mats["rammed_earth"] = lib.make_qin_stone(
        "P03_RammedLoess", "clay_plaster", uv_scale=0.16, val=0.52, sat=0.50,
        tint_rgb=(0.80, 0.66, 0.46), bump_str=0.95, ao_fac=0.72, streak_fac=0.45
    )

    lib.add_stratified_cliff("P03_WestCliffLower", -14.0, -50.0, 220.0, -28.0, 28.0, 1.0, mats["cliff"], col, seed=71, ny=105, nz=56, slope_out=2.6, pinch_in=2.2)
    lib.add_stratified_cliff("P03_WestCliffUpper", -26.0, -50.0, 220.0, 26.0, 74.0, 1.0, mats["cliff"], col, seed=73, ny=90, nz=42, slope_out=8.5, pinch_in=3.0)
    lib.add_stratified_cliff("P03_EastCliff", 42.0, -40.0, 240.0, -28.0, 68.0, -1.0, mats["cliff"], col, seed=79, ny=100, nz=58, slope_out=7.0, pinch_in=8.0)

    bm_g = bmesh.new(); nx, ny = 36, 72; gg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -45.0 + ty * 290.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -20.0 + tx * 80.0
            cx_r = 16.0 + 7.5 * math.sin(y * 0.032)
            dr = abs(x - cx_r)
            z = -25.0 + min(14.0, max(0.0, dr - 8.0) * 0.6) + 0.7 * math.sin(x * 0.15 + y * 0.08)
            row.append(bm_g.verts.new((x, y, z)))
        gg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_g.faces.new((gg[iy][ix], gg[iy][ix + 1], gg[iy + 1][ix + 1], gg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    lib.finalize("P03_GorgeFloor", bm_g, (0, 0, 0), mats["cliff"], col, uv=0.10, smooth=True)
    lib.add_box("P03_GorgeStream", 10.0, 24.0, -40.0, 230.0, -24.4, -24.0, mats["water"], col, 0.0)

    lib.add_mist_mountain("P03_FarPeak1", 10.0, 248.0, 160.0, 74.0, mats["cliff_far"], col, seed=83, z_base=-30.0)
    lib.add_mist_mountain("P03_FarPeak2", -35.0, 230.0, 180.0, 82.0, mats["cliff_far"], col, seed=89, z_base=-26.0)
    lib.add_mist_mountain("P03_FarPeak3", 58.0, 270.0, 175.0, 78.0, mats["cliff_far"], col, seed=97, z_base=-28.0)

    bm_pl = bmesh.new(); bm_st = bmesh.new()
    n_pl = 145
    for i in range(n_pl):
        t = i / n_pl; y = -34.0 + t * 148.0
        x_edge = -8.5 + 3.2 * math.sin(t * math.pi * 1.45) - (t ** 1.3) * 3.5
        z_deck = 11.5 + t * 7.8
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_edge, y, z_deck)) @ Matrix.Diagonal((4.8, 0.96, 0.24, 1.0)))
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_edge + 2.25, y, z_deck + 0.98)) @ Matrix.Diagonal((0.18, 1.05, 0.16, 1.0)))
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_edge + 2.25, y, z_deck + 0.52)) @ Matrix.Diagonal((0.14, 1.05, 0.12, 1.0)))
        if i % 4 == 0:
            bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((x_edge + 2.25, y, z_deck + 0.58)) @ Matrix.Diagonal((0.46, 0.46, 1.24, 1.0)))
            bmesh.ops.create_cube(bm_pl, size=1.0,
                                  matrix=Matrix.Translation((x_edge - 0.5, y, z_deck - 2.4)) @ Matrix.Rotation(math.radians(38), 4, 'Y') @ Matrix.Diagonal((0.36, 0.36, 6.2, 1.0)))
            bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_edge - 0.6, y, z_deck - 0.42)) @ Matrix.Diagonal((5.8, 0.34, 0.34, 1.0)))
    lib.finalize("P03_CliffPlankwayTimber", bm_pl, (0, 0, 0), mats["timber"], col, uv=1.0)
    lib.finalize("P03_CliffPlankwayPosts", bm_st, (0, 0, 0), mats["monolith_light"], col, uv=1.0)

    # Recessed cliffside ambush cave opening onto the plankway (facing +X, zero cube obstruction!)
    lib.add_box("P03_AmbushCaveVoid", -22.0, -10.2, -13.5, -2.5, 11.8, 17.8, mats["dark_void"], col, 0.02)
    lib.add_box("P03_AmbushCaveLintel", -13.5, -9.8, -14.5, -1.5, 17.6, 20.4, mats["cliff"], col, 0.14)
    ld_c = bpy.data.lights.new("P03_CaveTorch", type='POINT')
    ld_c.energy = 5200.0; ld_c.color = (1.0, 0.46, 0.08); ld_c.shadow_soft_size = 1.4
    lo_c = bpy.data.objects.new(ld_c.name, ld_c); lo_c.location = (-11.8, -8.0, 14.8); lo_c.visible_glossy = False
    lcol.objects.link(lo_c)

    lib.add_box("P03_CliffGatePier", -13.5, -3.5, 12.0, 22.0, -24.0, 14.2, mats["ashlar"], col, 0.08)
    lib.add_box("P03_CliffGatePortal", -16.5, -9.5, 10.0, 22.0, 14.0, 25.5, mats["ashlar"], col, 0.06)
    lib.add_box("P03_CliffGateOpening", -16.0, -9.0, 13.0, 18.8, 14.0, 21.2, mats["dark_void"], col, 0.02)
    lib.add_wall_torch(-9.6, 12.2, 17.5, mats, col, lcol, energy=1800.0, scale=1.0)
    lib.add_wall_torch(-9.6, 19.6, 17.5, mats, col, lcol, energy=1800.0, scale=1.0)

    lib.add_box("P03_HornTerrace", -23.0, -9.5, -16.0, 4.0, 23.0, 27.5, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("P03_HornTerrPar", -23.0, -9.5, -16.0, 4.0, 27.5, mats["monolith"], col, merlon_step=1.8)
    lib.add_box("P03_HornPedestal", -18.8, -12.8, -11.5, -3.5, 27.5, 29.8, mats["ashlar"], col, 0.05)
    lib.add_bronze_horn(-15.5, -7.2, 31.6, 1.0, 1.05, math.radians(16), math.radians(22), mats, col)
    for bx, by in [(-19.5, -12.5), (-11.5, -10.5), (-11.2, -2.0)]:
        lib.add_ding_brazier(bx, by, 27.6, mats, col, lcol, scale=0.88, energy=2800.0, sparks=True, plinth=True)

    add_beacon_bell_tower("P03_Beacon1", -16.5, 38.0, 24.5, mats, col, lcol, scale=1.18, smoke=True)
    lib.add_box("P03_RidgeWall1", -20.5, -14.5, 4.0, 34.0, 23.0, 29.0, mats["ashlar"], col, 0.06)
    lib.add_corbelled_parapet("P03_RidgeWallPar1", -20.5, -14.5, 4.0, 34.0, 29.0, mats["monolith"], col, merlon_step=1.8)
    add_beacon_bell_tower("P03_Beacon2", -12.5, 98.0, 28.0, mats, col, lcol, scale=0.95, smoke=True)
    lib.add_box("P03_RidgeWall2", -16.0, -12.0, 46.0, 94.0, 24.0, 31.0, mats["ashlar"], col, 0.06)
    add_beacon_bell_tower("P03_EastFarWatch", 36.0, 148.0, 36.0, mats, col, lcol, scale=0.85, smoke=False)

    for iy in range(-28, 72, 12):
        t = (iy + 34.0) / 148.0
        xe = -8.5 + 3.2 * math.sin(t * math.pi * 1.45) - (t ** 1.3) * 3.5
        zd = 11.5 + t * 7.8
        lib.add_ding_brazier(xe + 1.4, iy, zd + 0.12, mats, col, lcol, scale=0.52, energy=1600.0, sparks=True, plinth=False)
    for gx, gy, gz, rot in [
        (-7.2, -24.0, 12.1, 10), (-6.8, -16.0, 12.6, 5), (-7.0, -7.0, 13.1, -5),
        (-7.4, 2.0, 13.6, 8), (-8.2, 14.0, 14.3, 0), (-12.5, -9.0, 12.8, 75),
        (-13.8, -12.0, 27.6, 45), (-14.0, 34.0, 36.2, 30),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rot))
    lib.add_qin_banner(-13.5, 34.0, 38.2, 7.2, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    lib.add_qin_banner(-19.5, -2.0, 28.5, 6.2, mats, col, dir_sign=1.0, tilt_x=0.08, mat_key="banner")

    lib.set_camera(scene, "Cam_P03", loc=(18.5, -36.0, 18.5), target=(-11.5, 18.0, 21.5), lens=25.0)
    blend_p = os.path.join(PANO_OUT_DIR, "P03_西绝壁栈道群与西脊烽燧链全景_FilmAAA.blend")
    jpg_p = os.path.join(PANO_OUT_DIR, "P03_西绝壁栈道群与西脊烽燧链全景_FilmAAA.jpg")
    lib.save_and_render(scene, blend_p, jpg_p)


if __name__ == "__main__":
    main()
