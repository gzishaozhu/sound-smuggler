# -*- coding: utf-8 -*-
"""
QI-01 v12 UNIFIED MASTER WORLD SKELETON BUILDER & 3D AABB COLLISION VALIDATOR
Generates:
  1. QI01_v12_MasterWorldSkeleton.json  (Exact 50-space world coords, sizes, portal sockets, AABB check)
  2. QI01_v12_WorldSkeleton.blend       (Interactive 3D Master Skeleton with all 24 Halls + 26 Corridors)
  3. QI01_v12_WorldSkeleton_Overview.jpg (Crisp isometric architectural bird's-eye overview render)
"""
import bpy
import bmesh
import json
import math
import os
from mathutils import Vector, Matrix

V12_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON  = os.path.join(V12_DIR, "QI01_v12_MasterWorldSkeleton.json")
OUT_BLEND = os.path.join(V12_DIR, "QI01_v12_WorldSkeleton.blend")
OUT_JPG   = os.path.join(V12_DIR, "QI01_v12_WorldSkeleton_Overview.jpg")

# ==============================================================================
# 1. OFFICIAL 24 HALLS (H01..H24) — TRUE v12 CINEMATIC FOOTPRINTS & ZERO-COLLISION COORDS
#    (cx, cy, z_floor), (W_x, L_y, H_z)
# ==============================================================================
HALLS = [
    # --- CENTRAL AXIS (C3, C4, C5, C2, C1) + NORTH SANCTUM (N1, N2, N3) ---
    {"id": "H01", "code": "C3", "name": "H01_C3_南入口检声门厅",             "zone": "C", "level": "L1", "built": True,  "pos": [0.0,   -60.0,  4.0],  "size": [34.0, 34.0, 24.0]},
    {"id": "H02", "code": "C4", "name": "H02_C4_西司声署竹简律历库",         "zone": "C", "level": "L1", "built": True,  "pos": [-46.0, -60.0,  4.0],  "size": [28.0, 30.0, 18.0]},
    {"id": "H03", "code": "C5", "name": "H03_C5_东司声署铜器修缮室",         "zone": "C", "level": "L1", "built": True,  "pos": [46.0,  -60.0,  4.0],  "size": [28.0, 30.0, 18.0]},
    {"id": "H04", "code": "C2", "name": "H04_C2_下沉回音天井",               "zone": "C", "level": "L0", "built": True,  "pos": [0.0,    -4.0,  0.0],  "size": [36.0, 36.0, 30.0]},
    {"id": "H05", "code": "C1", "name": "H05_C1_中央下沉巨石兵道与石拱天桥",  "zone": "C", "level": "L0", "built": True,  "pos": [0.0,    68.0,  0.0],  "size": [40.0, 76.0, 34.0]},
    {"id": "H06", "code": "N1", "name": "H06_N1_封声青铜巨门前厅",           "zone": "N", "level": "L1", "built": True,  "pos": [0.0,   158.0,  4.0],  "size": [38.0, 64.0, 39.4]},
    {"id": "H07", "code": "N2", "name": "H07_N2_八角巨石穹顶与三层编钟圣殿",  "zone": "N", "level": "L1", "built": True,  "pos": [0.0,   234.0,  4.0],  "size": [52.0, 52.0, 37.0]},
    {"id": "H08", "code": "N3", "name": "H08_N3_北后壁封土兵道秘厅",         "zone": "N", "level": "L1", "built": True,  "pos": [0.0,   310.0,  4.0],  "size": [38.0, 64.0, 39.4]},

    # --- WEST WING (A-CHANNEL CLEAR ACOUSTICS: W1..W6) ---
    {"id": "H09", "code": "W1", "name": "H09_W1_西翼A音道清音券拱大堂",      "zone": "W", "level": "L1", "built": True,  "pos": [-64.0,  72.0,  4.0],  "size": [34.0, 60.0, 34.0]},
    {"id": "H10", "code": "W2", "name": "H10_W2_错层小篆律令碑林迷宫",       "zone": "W", "level": "L1", "built": True,  "pos": [-124.0, 72.0,  4.0],  "size": [36.0, 72.0, 24.5]},
    {"id": "H11", "code": "W3", "name": "H11_W3_磐石悬磬厅",                "zone": "W", "level": "L1", "built": False, "pos": [-124.0, 160.0, 4.0],  "size": [34.0, 38.0, 26.0]},
    {"id": "H12", "code": "W4", "name": "H12_W4_24米深西声学螺旋钟井",       "zone": "W", "level": "V",  "built": False, "pos": [-68.0,  160.0, -18.0],"size": [28.0, 28.0, 46.0]},
    {"id": "H13", "code": "W5", "name": "H13_W5_西翼拱券石室兵营",           "zone": "W", "level": "L0", "built": False, "pos": [-64.0,   4.0,  0.0],  "size": [32.0, 38.0, 22.0]},
    {"id": "H14", "code": "W6", "name": "H14_W6_西翼隔音听声石牢",           "zone": "W", "level": "B1", "built": False, "pos": [-64.0,  -4.0, -10.0], "size": [28.0, 30.0,  8.2]},

    # --- EAST WING (B-CHANNEL DAMPING & FOUNDRY: E1..E6) ---
    {"id": "H15", "code": "E1", "name": "H15_E1_东翼B音道蜂窝消声巨石堂",    "zone": "E", "level": "L1", "built": False, "pos": [64.0,   72.0,  4.0],  "size": [34.0, 60.0, 34.0]},
    {"id": "H16", "code": "E2", "name": "H16_E2_巨型铸铜炉窟与导声管汇",     "zone": "E", "level": "L1", "built": False, "pos": [124.0,  72.0,  4.0],  "size": [38.0, 66.0, 36.0]},
    {"id": "H17", "code": "E3", "name": "H17_E3_铜壁暗窖与齿轮巨闸厅",       "zone": "E", "level": "L1", "built": False, "pos": [124.0, 160.0,  4.0],  "size": [34.0, 40.0, 26.0]},
    {"id": "H18", "code": "E4", "name": "H18_E4_24米深东配重石闸升降井",     "zone": "E", "level": "V",  "built": False, "pos": [68.0,  160.0, -18.0], "size": [28.0, 28.0, 46.0]},
    {"id": "H19", "code": "E5", "name": "H19_E5_东翼铜车车辙甬道",           "zone": "E", "level": "L0", "built": False, "pos": [64.0,    4.0,  0.0],  "size": [32.0, 38.0, 22.0]},
    {"id": "H20", "code": "E6", "name": "H20_E6_东翼地下蓄水回音石库",       "zone": "E", "level": "B1", "built": False, "pos": [64.0,   -4.0, -10.0], "size": [28.0, 30.0,  8.2]},

    # --- SUBTERRANEAN (B1/B2) & UPPER GALLERY (L2/L3) HUBS ---
    {"id": "H21", "code": "B1", "name": "H21_B1_兵道下窃听地窖",             "zone": "B", "level": "B1", "built": False, "pos": [0.0,    68.0, -10.0], "size": [30.0, 56.0,  8.2]},
    {"id": "H22", "code": "B2", "name": "H22_B2_地下泄洪暗渠枢纽厅",         "zone": "B", "level": "B2", "built": False, "pos": [0.0,   160.0, -18.0], "size": [30.0, 30.0,  7.5]},
    {"id": "H23", "code": "L2", "name": "H23_L2_上层环壁观声眺望台",         "zone": "U", "level": "L2", "built": False, "pos": [0.0,   116.0,  12.0], "size": [36.0, 12.0, 10.0]},
    {"id": "H24", "code": "L3", "name": "H24_L3_八角穹顶高空环廊",           "zone": "U", "level": "L3", "built": False, "pos": [0.0,   199.0,  20.0], "size": [38.0, 10.0, 10.0]},
]

# ==============================================================================
# 2. OFFICIAL 26 CORRIDORS (K01..K26) — EXACT PORTAL-TO-PORTAL CONNECTIVITY
# ==============================================================================
CORRIDORS = [
    ("K01", "南门厅至西司声署石廊",             "H01", "W", "H02", "E", "L1", 4.2, 5.0),
    ("K02", "南门厅至东司声署石廊",             "H01", "E", "H03", "W", "L1", 4.2, 5.0),
    ("K03", "南门厅至回音天井仪仗阶廊",         "H01", "N", "H04", "S", "L1->L0", 7.0, 6.5),
    ("K04", "回音天井至中央兵道巨拱过廊",       "H04", "N", "H05", "S", "L0", 10.0, 9.5),
    ("K05", "中央兵道至封声巨门登阶大廊",       "H05", "N", "H06", "S", "L0->L1", 12.0, 12.0),
    ("K06", "西司声署至西兵营下沉阶廊",         "H02", "N", "H13", "S", "L1->L0", 3.6, 4.8),
    ("K07", "兵道至西清音堂三拱听声横廊",       "H05", "W", "H09", "E", "L0->L1", 4.0, 5.2),
    ("K08", "清音堂至碑林双门连廊",             "H09", "W", "H10", "E", "L1", 4.5, 5.5),
    ("K09", "西清音大堂至西螺旋钟井北耳廊",     "H09", "N", "H12", "S", "L1", 3.4, 4.6),
    ("K10", "西声学钟井至磐石悬磬厅静谧石廊",   "H12", "W", "H11", "E", "L1", 3.2, 4.4),
    ("K11", "东司声署至东翼铜车甬道下沉阶廊",   "H03", "N", "H19", "S", "L1->L0", 3.6, 4.8),
    ("K12", "中央兵道至东蜂窝消声堂三拱横廊",   "H05", "E", "H15", "W", "L0->L1", 4.0, 5.2),
    ("K13", "东蜂窝消声堂至巨型铸铜炉窟连廊",   "H15", "E", "H16", "W", "L1", 4.5, 5.6),
    ("K14", "巨型铸铜炉窟至东配重石闸井传声廊", "H16", "N", "H18", "E", "L1", 3.6, 4.8),
    ("K15", "东配重石闸井至铜壁齿轮暗窖铜门廊", "H18", "E", "H17", "W", "L1", 3.4, 4.5),
    ("K16", "封声青铜巨门至八角穹顶仪仗甬道",   "H06", "N", "H07", "S", "L1", 8.0, 12.0),
    ("K17", "八角穹顶至北后壁封土秘厅后殿廊",   "H07", "N", "H08", "S", "L1", 5.0, 6.5),
    ("K18", "北后壁秘厅至西声学钟井潜行暗廊",   "H08", "W", "H12", "N", "L1", 2.8, 3.4),
    ("K19", "北后壁秘厅至东配重石井潜行暗廊",   "H08", "E", "H18", "N", "L1", 2.8, 3.4),
    ("K20", "下沉回音天井至兵道下窃听地窖暗梯", "H04", "N", "H21", "S", "L0->B1", 3.0, 3.4),
    ("K21", "兵道下窃听地窖至西隔音石牢暗道",   "H21", "W", "H14", "E", "B1", 2.8, 3.2),
    ("K22", "兵道下窃听地窖至东蓄水石库暗道",   "H21", "E", "H20", "W", "B1", 2.8, 3.2),
    ("K23", "B2秦制东西横贯泄洪石拱主暗渠",     "H12", "E", "H18", "W", "B2", 5.0, 4.2),
    ("K24", "L2跨兵道南北双单孔巨石拱桥廊",     "H09", "E", "H15", "W", "L2", 5.0, 5.5),
    ("K25", "L2环壁观声石廊与铸铜管网检修廊",   "H10", "N", "H23", "W", "L2", 3.5, 3.8),
    ("K26", "L3东西双井至八角穹顶高空环廊连桥", "H12", "E", "H18", "W", "L3", 3.5, 4.0),
]

# ==============================================================================
# 3. COMPUTE PORTAL SOCKETS & RUN STRICT 3D AABB ZERO-COLLISION VERIFICATION
# ==============================================================================
hall_map = {}
for h in HALLS:
    cx, cy, z0 = h["pos"]
    wx, ly, hz = h["size"]
    h["aabb_min"] = [cx - wx * 0.5, cy - ly * 0.5, z0]
    h["aabb_max"] = [cx + wx * 0.5, cy + ly * 0.5, z0 + hz]
    # Standard portal socket elevation (L1=4.0 for vertical shafts unless corridor specifies B2/L3)
    z_sock = 4.0 if h["level"] == "V" else z0
    h["portals"] = {
        "N": [cx, cy + ly * 0.5, z_sock],
        "S": [cx, cy - ly * 0.5, z_sock],
        "W": [cx - wx * 0.5, cy, z_sock],
        "E": [cx + wx * 0.5, cy, z_sock],
    }
    hall_map[h["id"]] = h

# Automated pairwise 3D AABB overlap check across all 24 halls!
collisions = []
for i in range(len(HALLS)):
    for j in range(i + 1, len(HALLS)):
        a, b = HALLS[i], HALLS[j]
        amin, amax = a["aabb_min"], a["aabb_max"]
        bmin, bmax = b["aabb_min"], b["aabb_max"]
        overlap_x = min(amax[0], bmax[0]) - max(amin[0], bmin[0])
        overlap_y = min(amax[1], bmax[1]) - max(amin[1], bmin[1])
        overlap_z = min(amax[2], bmax[2]) - max(amin[2], bmin[2])
        if overlap_x > 0.01 and overlap_y > 0.01 and overlap_z > 0.01:
            collisions.append({
                "hall_a": a["id"], "hall_b": b["id"],
                "overlap": [round(overlap_x, 2), round(overlap_y, 2), round(overlap_z, 2)]
            })

corridor_records = []
for cid, cname, ha_id, pa, hb_id, pb, lvl, cw, ch in CORRIDORS:
    p0 = list(hall_map[ha_id]["portals"][pa])
    p1 = list(hall_map[hb_id]["portals"][pb])
    if lvl == "B2":
        p0[2] = -18.0; p1[2] = -18.0
    elif lvl == "L2":
        p0[2] = 12.0; p1[2] = 12.0
    elif lvl == "L3":
        p0[2] = 20.0; p1[2] = 20.0
    dist = math.dist(p0, p1)
    corridor_records.append({
        "id": cid, "name": cname, "from": f"{ha_id}:{pa}", "to": f"{hb_id}:{pb}",
        "level": lvl, "width": cw, "height": ch,
        "start_xyz": [round(v, 2) for v in p0],
        "end_xyz":   [round(v, 2) for v in p1],
        "length_m":  round(dist, 2),
        "built": False
    })

skeleton_data = {
    "project": "Sound Smuggler — QI-01 石室回响 (v12 Master World Skeleton)",
    "version": "v12.0",
    "total_spaces": len(HALLS) + len(corridor_records),
    "halls_count": len(HALLS),
    "corridors_count": len(corridor_records),
    "built_halls_count": sum(1 for h in HALLS if h["built"]),
    "aabb_collision_count": len(collisions),
    "aabb_collisions": collisions,
    "elevation_levels_m": {"B2": -18.0, "B1": -10.0, "L0": 0.0, "L1": 4.0, "L2": 12.0, "L3": 20.0},
    "halls": HALLS,
    "corridors": corridor_records,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(skeleton_data, f, ensure_ascii=False, indent=2)

print(f"SKELETON_JSON_SAVED: {OUT_JSON}")
print(f"AABB_COLLISIONS: {len(collisions)} | BUILT: {skeleton_data['built_halls_count']}/24 | TOTAL_SPACES: {skeleton_data['total_spaces']}")
if collisions:
    print("COLLISION_DETAILS:", collisions)

# ==============================================================================
# 4. BUILD 3D INTERACTIVE WORLD SKELETON IN BLENDER & RENDER ISOMETRIC OVERVIEW!
# ==============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_built = bpy.data.collections.new("01_Built_Halls_H01_H10")
col_plan  = bpy.data.collections.new("02_Planned_Halls_H11_H24")
col_corr  = bpy.data.collections.new("03_Corridors_K01_K26")
col_sock  = bpy.data.collections.new("04_Portal_Sockets")
col_grid  = bpy.data.collections.new("05_World_Grid_Cam")
for c in (col_built, col_plan, col_corr, col_sock, col_grid):
    scene.collection.children.link(c)

def make_mat(name, col, emit=0.0, rough=0.45, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    return m

m_built_c = make_mat("Built_Central_Gold",  (0.88, 0.66, 0.22), emit=0.25, rough=0.35)
m_built_w = make_mat("Built_West_Emerald",  (0.18, 0.72, 0.56), emit=0.25, rough=0.35)
m_plan_w  = make_mat("Plan_West_Cyan",      (0.16, 0.42, 0.55), emit=0.12, rough=0.55)
m_plan_e  = make_mat("Plan_East_Amber",     (0.62, 0.36, 0.16), emit=0.12, rough=0.55)
m_plan_b  = make_mat("Plan_Sub_Indigo",     (0.24, 0.28, 0.65), emit=0.18, rough=0.50)
m_plan_u  = make_mat("Plan_Upper_Teal",     (0.32, 0.68, 0.78), emit=0.20, rough=0.45)
m_corr    = make_mat("Corridor_Bridge",     (0.82, 0.86, 0.90), emit=0.30, rough=0.40)
m_sock    = make_mat("Portal_Socket_Glow",  (0.20, 0.95, 0.85), emit=2.80, rough=0.20)
m_base    = make_mat("Ground_Grid_Dark",    (0.03, 0.04, 0.055), rough=0.85)

# Dark architectural blueprint base plane
bm_bg = bmesh.new()
bmesh.ops.create_cube(bm_bg, size=1.0, matrix=Matrix.Translation((0.0, 125.0, -24.0)) @ Matrix.Diagonal((380.0, 460.0, 1.0, 1.0)))
me_bg = bpy.data.meshes.new("WorldBlueprintBase"); bm_bg.to_mesh(me_bg); bm_bg.free()
ob_bg = bpy.data.objects.new("WorldBlueprintBase", me_bg); ob_bg.data.materials.append(m_base); col_grid.objects.link(ob_bg)

# Build 3D hall volumes + portal socket markers
for h in HALLS:
    cx, cy, z0 = h["pos"]
    wx, ly, hz = h["size"]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, z0 + hz * 0.5)) @ Matrix.Diagonal((wx, ly, hz, 1.0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.45, segments=1, affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new(h["name"]); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(h["name"], me)
    if h["built"]:
        mat = m_built_w if h["zone"] == "W" else m_built_c
        col_built.objects.link(ob)
    else:
        mat = {"W": m_plan_w, "E": m_plan_e, "B": m_plan_b, "U": m_plan_u}.get(h["zone"], m_plan_w)
        col_plan.objects.link(ob)
    ob.data.materials.append(mat)

    # Floating 3D text label above each hall!
    bpy.ops.object.text_add(location=(cx, cy, z0 + hz + 2.8))
    txt = bpy.context.active_object
    txt.name = f"Label_{h['id']}"
    txt.data.body = f"{h['id']} ({h['code']})"
    txt.data.size = 7.5
    txt.data.align_x = 'CENTER'
    txt.data.extrude = 0.25
    txt.rotation_euler = (math.radians(45), 0.0, math.radians(-25))
    txt.data.materials.append(m_sock if h["built"] else m_corr)
    scene.collection.objects.unlink(txt)
    col_sock.objects.link(txt)

# Build all 26 3D corridor bridges + glowing portal socket nodes!
for cr in corridor_records:
    p0 = Vector(cr["start_xyz"])
    p1 = Vector(cr["end_xyz"])
    dv = p1 - p0
    L = dv.length
    if L < 0.2:
        continue
    mid = (p0 + p1) * 0.5
    q = dv.to_track_quat('Y', 'Z')
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((max(cr["width"], 2.8), L, max(cr["height"], 3.2), 1.0)))
    me = bpy.data.meshes.new(f"{cr['id']}_{cr['name']}"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f"{cr['id']}_{cr['name']}", me)
    ob.data.materials.append(m_corr)
    col_corr.objects.link(ob)

    for pt in (p0, p1):
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=1.6, matrix=Matrix.Translation(pt))
        me_s = bpy.data.meshes.new(f"Socket_{cr['id']}"); bm_s.to_mesh(me_s); bm_s.free()
        ob_s = bpy.data.objects.new(f"Socket_{cr['id']}", me_s)
        ob_s.data.materials.append(m_sock)
        col_sock.objects.link(ob_s)

# World & studio lighting for clean architectural isometric render
world = bpy.data.worlds.new("SkeletonWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.015, 0.022, 0.032, 1.0)
bg.inputs["Strength"].default_value = 0.65

for lname, loc, eng, col in (
    ("KeySun", (-180, -120, 260), 4.5, (0.95, 0.96, 1.0)),
    ("FillSun", (220, 280, 180), 2.2, (0.55, 0.80, 1.0)),
):
    ld = bpy.data.lights.new(lname, type='SUN')
    ld.energy = eng
    ld.color = col
    lo = bpy.data.objects.new(lname, ld)
    lo.location = loc
    lo.rotation_euler = (Vector((0, 120, 10)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    col_grid.objects.link(lo)

# Isometric-style wide overview camera showing ALL 50 spaces cleanly!
cam_d = bpy.data.cameras.new("SkeletonOverviewCam")
cam_d.lens = 36.0
cam_d.clip_end = 2000.0
cam_o = bpy.data.objects.new("SkeletonOverviewCam", cam_d)
cam_o.location = Vector((230.0, -210.0, 290.0))
cam_o.rotation_euler = (Vector((0.0, 118.0, 8.0)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
col_grid.objects.link(cam_o)
scene.camera = cam_o

scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'OPTIX')
    scene.cycles.device = 'GPU'
except Exception:
    scene.cycles.device = 'CPU'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 95
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SKELETON_BLEND_SAVED: {OUT_BLEND}")
scene.render.filepath = OUT_JPG
bpy.ops.render.render(write_still=True)
print(f"SKELETON_RENDER_DONE: {OUT_JPG}")
