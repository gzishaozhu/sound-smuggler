import os, sys, math
import bpy, bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_film_aaa_lib as lib

PANO_OUT_DIR = os.path.join(SCRIPT_DIR, "04_FilmAAA_07_ZonePanoramas")
os.makedirs(PANO_OUT_DIR, exist_ok=True)


def add_qin_hall(name, cx, cy, z0, w, d, h_col, mats, col):
    """Pure Qin heavy colonnaded timber-and-stone command hall (straight low-pitched hipped slate roof, ZERO curved eaves)."""
    lib.add_box(f"{name}_Plinth", cx - w * 0.55, cx + w * 0.55, cy - d * 0.55, cy + d * 0.55, z0 - 0.6, z0 + 0.9, mats["monolith"], col, 0.04)
    lib.add_box(f"{name}_Core", cx - w * 0.40, cx + w * 0.40, cy - d * 0.36, cy + d * 0.36, z0 + 0.9, z0 + 0.9 + h_col, mats["timber"], col, 0.03)
    lib.add_box(f"{name}_Door", cx - 1.6, cx + 1.6, cy - d * 0.37, cy + d * 0.37, z0 + 0.9, z0 + 0.9 + h_col * 0.72, mats["dark_void"], col, 0.01)
    bm_c = bmesh.new()
    for sx in (-1, 1):
        for iy in range(4):
            py = cy - d * 0.46 + iy * (d * 0.92 / 3.0)
            bmesh.ops.create_cone(bm_c, cap_ends=True, segments=10, radius1=0.28, radius2=0.25, depth=h_col,
                                  matrix=Matrix.Translation((cx + sx * w * 0.47, py, z0 + 0.9 + h_col * 0.5)))
    for ix in range(1, 4):
        px = cx - w * 0.47 + ix * (w * 0.94 / 4.0)
        for sy in (-1, 1):
            bmesh.ops.create_cone(bm_c, cap_ends=True, segments=10, radius1=0.28, radius2=0.25, depth=h_col,
                                  matrix=Matrix.Translation((px, cy + sy * d * 0.46, z0 + 0.9 + h_col * 0.5)))
    lib.finalize(f"{name}_Cols", bm_c, (0, 0, 0), mats["timber"], col, uv=1.0)
    rz = z0 + 0.9 + h_col
    lib.add_box(f"{name}_Lintel", cx - w * 0.56, cx + w * 0.56, cy - d * 0.54, cy + d * 0.54, rz, rz + 0.55, mats["planks"], col, 0.03)
    bm_r = bmesh.new()
    ew, ed = w * 0.62, d * 0.60
    tw, td = w * 0.34, d * 0.24
    v0 = [bm_r.verts.new((cx - ew, cy - ed, rz + 0.50)), bm_r.verts.new((cx + ew, cy - ed, rz + 0.50)),
          bm_r.verts.new((cx + ew, cy + ed, rz + 0.50)), bm_r.verts.new((cx - ew, cy + ed, rz + 0.50))]
    v1 = [bm_r.verts.new((cx - tw, cy - td, rz + 2.35)), bm_r.verts.new((cx + tw, cy - td, rz + 2.35)),
          bm_r.verts.new((cx + tw, cy + td, rz + 2.35)), bm_r.verts.new((cx - tw, cy + td, rz + 2.35))]
    bm_r.faces.new(v0[::-1]); bm_r.faces.new(v1)
    for i in range(4):
        ni = (i + 1) % 4
        bm_r.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    lib.finalize(f"{name}_Roof", bm_r, (0, 0, 0), mats["monolith"], col, uv=0.6)
    lib.add_box(f"{name}_Ridge", cx - tw - 0.3, cx + tw + 0.3, cy - 0.25, cy + 0.25, rz + 2.32, rz + 2.75, mats["monolith_light"], col, 0.02)


def add_stone_arch_bridge(name, cx, cy, span_x, width_y, deck_z, water_z, mats, col, lcol, rot_z=0.0):
    bm = bmesh.new()
    n_seg = 24
    ar = span_x * 0.34
    spring_z = deck_z - ar - 1.15
    for i in range(n_seg):
        x0 = -span_x * 0.5 + (i / n_seg) * span_x
        x1 = -span_x * 0.5 + ((i + 1) / n_seg) * span_x
        xm = 0.5 * (x0 + x1)
        zb = (spring_z + math.sqrt(max(0.01, ar * ar - xm * xm))) if abs(xm) < ar else (water_z - 2.5)
        zt = deck_z + 0.65 * max(0.0, 1.0 - (xm / (span_x * 0.5)) ** 2)
        bmesh.ops.create_cube(bm, size=1.0,
                              matrix=Matrix.Translation((xm, 0.0, 0.5 * (zb + zt))) @ Matrix.Diagonal((span_x / n_seg + 0.08, width_y, max(0.6, zt - zb), 1.0)))
        for sy in (-1, 1):
            bmesh.ops.create_cube(bm, size=1.0,
                                  matrix=Matrix.Translation((xm, sy * (width_y * 0.5 - 0.32), zt + 0.48)) @ Matrix.Diagonal((span_x / n_seg + 0.05, 0.55, 0.96, 1.0)))
    lib.finalize(name, bm, (cx, cy, 0.0), mats["ashlar"], col, uv=0.9, rot=(0.0, 0.0, rot_z))
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    for sx in (-span_x * 0.42, span_x * 0.42):
        for sy in (-width_y * 0.44, width_y * 0.44):
            lib.add_ding_brazier(cx + sx * ca - sy * sa, cy + sx * sa + sy * ca, deck_z + 1.15, mats, col, lcol, scale=0.62, energy=1800.0, sparks=True, plinth=False)


def add_wooden_cart(name, x, y, z, rot_z, mats, col):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.85)) @ Matrix.Diagonal((1.45, 2.35, 0.65, 1.0)))
    for sx in (-0.82, 0.82):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.58, radius2=0.58, depth=0.14,
                              matrix=Matrix.Translation((sx, 0, 0.58)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx * 0.55, 1.85, 0.72)) @ Matrix.Diagonal((0.12, 1.6, 0.12, 1.0)))
    lib.finalize(name, bm, (x, y, z), mats["timber"], col, uv=1.0, rot=(0, 0, rot_z))


def add_cheval_de_frise(name, x1, x2, y, z, mats, col, count=9):
    bm = bmesh.new()
    length = x2 - x1
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.5 * (x1 + x2), y, z + 0.75)) @ Matrix.Diagonal((length, 0.22, 0.22, 1.0)))
    for i in range(count):
        px = x1 + (i + 0.5) * (length / count)
        for ang in (-35, 35):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.09, radius2=0.02, depth=2.1,
                                  matrix=Matrix.Translation((px, y, z + 0.85)) @ Matrix.Rotation(math.radians(ang), 4, 'X'))
    lib.finalize(name, bm, (0, 0, 0), mats["timber"], col, uv=1.0)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=128, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(42, -18, -28), sun_energy=2.2,
                                 mist_center=(8, 95, 18), mist_size=(260, 320, 120), mist_density=0.0055, mist_y_fade=True)
    mats = lib.make_standard_palette()

    bm_fl = bmesh.new(); nx, ny = 60, 90; fg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -50.0 + ty * 280.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -55.0 + tx * 120.0
            cx_riv = 16.5 + 5.0 * math.sin(y * 0.048)
            dr = abs(x - cx_riv)
            if dr < 6.5:
                z = -3.8 + (dr / 6.5) ** 2 * 3.5
            elif x < cx_riv - 6.5:
                z = 0.0 + max(0.0, (-x - 4.0) * 0.28) + 0.45 * math.sin(x * 0.2 + y * 0.14)
            else:
                z = 0.2 + max(0.0, (x - cx_riv - 7.0) * 0.35) + 0.4 * math.cos(x * 0.22 - y * 0.12)
            row.append(bm_fl.verts.new((x, y, z)))
        fg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_fl.faces.new((fg[iy][ix], fg[iy][ix + 1], fg[iy + 1][ix + 1], fg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_fl, faces=bm_fl.faces)
    lib.finalize("P01_CanyonFloor", bm_fl, (0, 0, 0), mats["cliff"], col, uv=0.14, smooth=True)

    lib.add_box("P01_CreekWater", 4.0, 32.0, -48.0, 220.0, -1.6, -1.25, mats["water"], col, 0.0)
    lib.add_flagstones(-3.8, 8.8, -42.0, 74.0, 0.15, mats["road_wet"], mats["mortar"], col, tile_w=1.8, tile_h=1.5, seed=101)
    for rx in (-0.8, 2.6):
        lib.add_box(f"CartRut_{rx}", rx - 0.25, rx + 0.25, -42.0, 70.0, 0.08, 0.18, mats["mortar"], col, 0.0)
    lib.add_box("RightBankPath", 24.5, 31.0, -35.0, 62.0, -0.4, 0.4, mats["road_wet"], col, 0.05)

    lib.add_stratified_cliff("P01_LeftCliff", -38.0, -52.0, 235.0, -4.0, 76.0, 1.0, mats["cliff"], col, seed=11, ny=100, nz=60, slope_out=7.5, pinch_in=4.5)
    lib.add_stratified_cliff("P01_RightCliff", 34.0, -52.0, 235.0, -4.0, 82.0, -1.0, mats["cliff"], col, seed=23, ny=100, nz=60, slope_out=8.0, pinch_in=5.5)
    lib.add_mist_mountain("P01_FarGorge1", -28.0, 225.0, 155.0, 88.0, mats["cliff_far"], col, seed=31, z_base=-10.0)
    lib.add_mist_mountain("P01_FarGorge2", 26.0, 255.0, 160.0, 84.0, mats["cliff_far"], col, seed=37, z_base=-10.0)

    lib.add_box("CampLowTerrace", -34.0, -9.0, -30.0, 22.0, -2.0, 5.5, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("CampLowPar", -34.0, -9.0, -30.0, 22.0, 5.5, mats["monolith"], col, merlon_step=2.0)
    lib.add_box("CampMidTerrace", -36.0, -11.5, -14.0, 32.0, 5.2, 10.5, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("CampMidPar", -36.0, -11.5, -14.0, 32.0, 10.5, mats["monolith"], col, merlon_step=2.0)
    lib.add_box("CampHighTerrace", -38.0, -19.0, -12.0, 22.0, 10.2, 14.8, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("CampHighPar", -38.0, -19.0, -12.0, 22.0, 14.8, mats["monolith"], col, merlon_step=2.0)
    add_qin_hall("P01_CommandHall", -28.0, 4.0, 14.8, 12.5, 16.0, 4.2, mats, col)
    add_qin_hall("P01_BarrackSouth", -29.5, -19.5, 10.5, 7.2, 8.0, 2.8, mats, col)
    add_qin_hall("P01_BarrackNorth", -22.0, 24.5, 10.5, 6.4, 7.0, 2.7, mats, col)

    for tx, ty, tw, tz in [(-15.5, -16.5, 6.2, 16.5), (-11.0, 19.5, 5.8, 18.0), (-21.0, 33.5, 6.5, 20.5)]:
        lib.add_box(f"CampTower_{tx}", tx - tw * 0.5, tx + tw * 0.5, ty - tw * 0.5, ty + tw * 0.5, 0.0, tz, mats["ashlar"], col, 0.06)
        lib.add_parapet_ring(f"CampTowerPar_{tx}", tx - tw * 0.5, tx + tw * 0.5, ty - tw * 0.5, ty + tw * 0.5, tz, mats["monolith"], col, merlon_step=1.7)
        lib.add_qin_banner(tx, ty, tz + 1.0, 6.8, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    bm_st = bmesh.new()
    for s in range(18):
        t = s / 18.0; zh = 0.2 + t * 5.3
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-8.2 - t * 2.2, -16.0 + t * 11.0, 0.5 * zh)) @ Matrix.Diagonal((3.6, 0.72, zh, 1.0)))
    for s in range(16):
        t = s / 16.0; zh = 5.5 + t * 5.0
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-10.5, -4.5 + t * 10.0, 0.5 * (5.2 + zh))) @ Matrix.Diagonal((3.8, 0.72, zh - 5.2, 1.0)))
    for s in range(14):
        t = s / 14.0; zh = 10.5 + t * 4.3
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-18.5 + (1.0 - t) * 4.5, 6.0, 0.5 * (10.2 + zh))) @ Matrix.Diagonal((0.52, 4.0, zh - 10.2, 1.0)))
    lib.finalize("P01_CampStairs", bm_st, (0, 0, 0), mats["monolith_light"], col, uv=1.0)

    add_stone_arch_bridge("P01_BridgeSouth", 17.5, -14.0, 18.0, 4.8, 2.2, -1.6, mats, col, lcol, rot_z=math.radians(8))
    add_stone_arch_bridge("P01_BridgeNorth", 17.2, 24.0, 17.5, 4.6, 2.2, -1.6, mats, col, lcol, rot_z=math.radians(-6))

    lib.add_stone_arch_wall("P01_OuterPassWall", 7.0, 68.0, 6.5, 38.0, 5.2, 5.5, 14.5, mats["ashlar"], mats["monolith_light"], col, segs=24)
    lib.add_corbelled_parapet("P01_OuterWallPar", -31.0, 45.0, 68.0, 74.5, 14.5, mats["monolith"], col, merlon_step=2.2)
    for gx in (-2.5, 16.5):
        lib.add_box(f"OuterGateTower_{gx}", gx - 4.2, gx + 4.2, 66.5, 76.0, 0.0, 22.0, mats["ashlar"], col, 0.06)
        lib.add_parapet_ring(f"OuterGatePar_{gx}", gx - 4.2, gx + 4.2, 66.5, 76.0, 22.0, mats["monolith"], col, merlon_step=1.9)
        lib.add_qin_banner(gx, 71.0, 23.0, 7.2, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    add_cheval_de_frise("P01_BarricadeL", -8.0, 1.5, 56.0, 0.1, mats, col, count=8)
    add_cheval_de_frise("P01_BarricadeR", 12.5, 22.0, 56.0, 0.1, mats, col, count=8)

    for bx, by, bz in [
        (-8.2, -18.0, 0.2), (-9.8, -4.0, 5.6), (-12.5, 4.0, 10.6), (-12.5, 14.0, 10.6),
        (-20.0, -4.0, 15.0), (-20.0, 12.0, 15.0), (1.0, 64.0, 0.2), (13.0, 64.0, 0.2),
    ]:
        lib.add_ding_brazier(bx, by, bz, mats, col, lcol, scale=0.88, energy=2600.0, sparks=True, plinth=True)

    add_wooden_cart("P01_Cart1", 1.8, 12.0, 0.2, math.radians(-8), mats, col)
    add_wooden_cart("P01_Cart2", 3.4, 38.0, 0.2, math.radians(6), mats, col)
    add_wooden_cart("P01_CartCamp", -15.5, 8.5, 10.5, math.radians(22), mats, col)

    for gx, gy, gz, rot in [
        (-13.5, -14.0, 16.5, 20), (-15.5, 4.0, 10.6, 80), (-14.8, 11.0, 10.6, 60),
        (-0.5, 2.0, 0.2, 5), (3.2, 16.0, 0.2, 10), (1.5, 44.0, 0.2, 0),
        (5.2, 52.0, 0.2, -12), (27.5, 8.0, 0.4, -15), (-22.0, 4.0, 15.0, 90),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rot))

    lib.set_camera(scene, "Cam_P01", loc=(-28.0, -49.0, 35.5), target=(4.0, 28.0, 6.0), lens=24.0)
    blend_p = os.path.join(PANO_OUT_DIR, "P01_关南秦驿大营与外关峡口全景_FilmAAA.blend")
    jpg_p = os.path.join(PANO_OUT_DIR, "P01_关南秦驿大营与外关峡口全景_FilmAAA.jpg")
    lib.save_and_render(scene, blend_p, jpg_p)


if __name__ == "__main__":
    main()
