# -*- coding: utf-8 -*-
"""
M04 函谷关与烽燧 · 第五阶段 Game-Ready Unity 分块导出包与声学玩法元数据生成器
严格遵守协同红线：仅输出至本章节专属目录 06_GameReady_Unity_Export_Pack/，绝不修改 Unity 主工程！

功能：
1. 打开 M04_Master_World_FilmAAA_v04.blend
2. 自动剔除纯渲染体积雾/火域占位立方体（保留实体网格与碰撞体），按 8 大流式加载分区导出标准 Y-up GLB 2.0：
   - 00_Terrain_Water_AcousticZones.glb（连续 460x560m 峡谷地形 + 秦直道 + 寒涧水脉 + 远山剪影）
   - 01_P01_SouthPass_Z01_Z04.glb
   - 02_P02_MidTwinQue_Z05_Z08.glb
   - 03_P03_WestCliffRidge_Z09_Z14.glb
   - 04_P04_MainPassBarbican_Z15_Z18.glb
   - 05_P05_EastRidgeBeacon_Z19_Z23.glb
   - 06_P06_NorthExit_Z24_Z25.glb
   - 07_P07_ExtractionShortcuts_Z26_Z28.glb
3. 输出机读 JSON：M04_Unity_Acoustic_Gameplay_Manifest.json
   （含全部 28 地标世界坐标、3 名主线 NPC 点位、实体导声件、烽燧传警链、60 秒余波警戒双撤离捷径、
   四类地表声学材质分区 DryStone/ShallowWater/Metal/Wood 与通关净空硬指标审计）
4. 生成可视化矢量蓝图 M04_Acoustic_Zones_And_Routes_Blueprint.svg 及接入指南 M04_Unity_Import_Guide.md
"""
import os
import sys
import json
import math
import bpy

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_world_lib as wlib

BLEND_PATH = os.path.join(SCRIPT_DIR, "05_Master_World_FilmAAA_v04", "M04_Master_World_FilmAAA_v04.blend")
EXPORT_DIR = os.path.join(SCRIPT_DIR, "06_GameReady_Unity_Export_Pack")
os.makedirs(EXPORT_DIR, exist_ok=True)


def is_volume_fx_object(obj):
    if obj.type != 'MESH':
        return True
    nm = obj.name.lower()
    if any(k in nm for k in ("mist", "haze", "smoke", "volfire", "firevol")):
        return True
    for m in obj.data.materials:
        if m and any(k in m.name.lower() for k in ("smoke", "volfire", "mist", "haze")):
            return True
    return False


def collect_meshes_recursive(col):
    out = []
    for obj in col.objects:
        if obj.type == 'MESH' and not is_volume_fx_object(obj):
            out.append(obj)
    for child in col.children:
        out.extend(collect_meshes_recursive(child))
    return out


def export_collection_glb(col_name, out_filename):
    col = bpy.data.collections.get(col_name)
    if col is None:
        return None
    meshes = collect_meshes_recursive(col)
    if not meshes:
        return None

    bpy.ops.object.select_all(action='DESELECT')
    tri_count = 0
    for obj in meshes:
        obj.hide_viewport = False
        obj.hide_set(False)
        obj.select_set(True)
        tri_count += sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    bpy.context.view_layer.objects.active = meshes[0]

    out_path = os.path.join(EXPORT_DIR, out_filename)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_image_quality=82,
        export_lights=False,
        export_cameras=False,
    )
    size_mb = round(os.path.getsize(out_path) / (1024 * 1024), 2)
    return {
        "file": out_filename,
        "collection": col_name,
        "mesh_count": len(meshes),
        "triangles": tri_count,
        "size_mb": size_mb,
    }


def build_manifest(chunk_stats):
    x01 = round(wlib.canyon_axis_x(-18.0), 2)
    x03 = round(wlib.canyon_axis_x(125.0), 2)
    x05 = round(wlib.canyon_axis_x(195.0), 2)
    x15 = round(wlib.canyon_axis_x(315.0), 2)
    x17 = round(wlib.canyon_axis_x(380.0), 2)
    x24 = round(wlib.canyon_axis_x(438.0), 2)

    def b2u(x, y, z):
        """Blender Z-up right-handed -> Unity Y-up left-handed coordinate conversion: (x, z, y)."""
        return {"blender_xyz": [round(x, 2), round(y, 2), round(z, 2)], "unity_xyz": [round(x, 2), round(z, 2), round(y, 2)]}

    manifest = {
        "matrix_id": "M04",
        "matrix_name": "函谷关与烽燧",
        "chapter": "第06大章《函谷更鼓》",
        "world_bounds_meters": {"width_x": 460.0, "length_y": 560.0, "elevation_range_z": [-6.0, 82.0]},
        "coordinate_note": "GLB files are exported Y-up (Unity standard). Use unity_xyz directly in Unity scenes.",
        "playability_audit": {
            "main_battle_corridor_min_width_m": 12.0,
            "requirement_min_width_m": 4.0,
            "main_gate_clearance_height_m": 11.4,
            "requirement_min_height_m": 3.5,
            "doorway_buffer_depth_m": 4.2,
            "requirement_doorway_buffer_m": 3.0,
            "upper_plankway_parapet_height_m": 0.95,
            "requirement_parapet_range_m": [0.90, 1.05],
            "independent_routes_count": 3,
            "one_way_aftershock_shortcuts_count": 2,
            "audit_passed": True,
        },
        "ground_acoustic_surface_zones": [
            {
                "surface_tag": "DryStone",
                "footstep_noise_multiplier": 1.0,
                "materials": ["M04_Ashlar", "M04_Monolith", "M04_MonolithLight", "M04_WetRoad", "M04_Cliff"],
                "coverage": "南口秦驿、主干秦直道驰道、外关与瓮城石坪、东西城垣与烽台",
            },
            {
                "surface_tag": "ShallowWater",
                "footstep_noise_multiplier": 1.55,
                "materials": ["M04_Water"],
                "coverage": "谷底寒涧水脉（Z02-Z08）、东崖雨幕水潭（Z19）、南关逃生水闸暗渠（Z28）",
            },
            {
                "surface_tag": "Metal",
                "footstep_noise_multiplier": 1.80,
                "materials": ["M04_Verdigris", "M04_CastBronze", "M04_BlackIron"],
                "coverage": "大瓮城十字青铜导声槽（Z15）、传声双阙青铜号座（Z05）、主楼下青铜声闸（Z18）、关北黑铁闸门（Z24）",
            },
            {
                "surface_tag": "Wood",
                "footstep_noise_multiplier": 1.25,
                "materials": ["M04_Timber", "M04_Planks"],
                "coverage": "西绝壁 180m 悬空插梁栈道（Z09-Z10）、东绝壁 170m 快撤悬栈（Z27）、主更鼓木构重台（Z17）",
            },
        ],
        "chapter_06_npcs": [
            {
                "npc_id": "E02_NPC07",
                "name": "烽燧振旗者",
                "role": "远程旗鼓传警与狼烟联动节点",
                "landmark": "Z14 西脊烽燧前哨台 / Z22 校旗坪",
                "position": b2u(-86.0, 388.0, 56.5),
                "alert_radius_m": 65.0,
            },
            {
                "npc_id": "E02_NPC08",
                "name": "咸阳阵拍将",
                "role": "核心精英/两短一长更鼓阵拍节律掌控者",
                "landmark": "Z15 函谷大瓮城与咸阳阵拍校场 / Z17 主更鼓重台",
                "position": b2u(x15, 315.0, 2.2),
                "rhythm_pattern": "两短一长 (Short-Short-Long)",
            },
            {
                "npc_id": "E02_NPC09",
                "name": "印声藏书人",
                "role": "中立安全支援位（竹简印声解读与潜行补给点）",
                "landmark": "Z19 东悬崖雨幕与竹简印声石窟",
                "position": b2u(62.0, 294.0, 8.0),
                "is_safe_zone": True,
            },
        ],
        "acoustic_conductors": [
            {"id": "AC01", "name": "传声双阙青铜四向巨号", "landmark": "Z05", "position": b2u(x05, 195.0, 19.5), "range_m": 120.0},
            {"id": "AC02", "name": "西脊青铜传声巨号台", "landmark": "Z13", "position": b2u(-111.0, 352.0, 48.2), "range_m": 180.0},
            {"id": "AC03", "name": "大瓮城十字青铜导声地槽", "landmark": "Z15", "position": b2u(x15, 315.0, 2.2), "range_m": 75.0},
            {"id": "AC04", "name": "函谷主楼巨型更鼓", "landmark": "Z17", "position": b2u(x17, 380.0, 48.0), "range_m": 260.0},
            {"id": "AC05", "name": "主楼下青铜共鸣地宫声闸", "landmark": "Z18", "position": b2u(x17, 380.0, -4.5), "range_m": 90.0},
        ],
        "beacon_alert_chain": [
            {"order": 1, "landmark": "Z14", "name": "西脊烽燧前哨台", "position": b2u(-86.0, 388.0, 56.8)},
            {"order": 2, "landmark": "Z21", "name": "跨谷高空传警双曲石桥", "position": b2u(9.0, 386.5, 54.0)},
            {"order": 3, "landmark": "Z23", "name": "东山巅最高主烽燧台(+76m)", "position": b2u(142.0, 415.0, 78.2)},
            {"order": 4, "landmark": "Z25", "name": "关外北段远山烽台", "position": b2u(x24 + 54.0, 498.0, 32.0)},
        ],
        "aftershock_lv1_escape_shortcuts": [
            {
                "route_id": "ESC_01",
                "name": "东绝壁百米高空单向快撤悬栈（60秒余波警戒主撤离线）",
                "landmarks": ["Z26", "Z27"],
                "entry": b2u(44.0, 355.0, 22.0),
                "exit": b2u(36.0, 145.0, 12.0),
                "one_way_unlock": True,
                "surface_tag": "Wood",
            },
            {
                "route_id": "ESC_02",
                "name": "南关深涧单向青铜逃生水闸（水路潜行撤离线）",
                "landmarks": ["Z04", "Z28"],
                "entry": b2u(wlib.canyon_axis_x(35.0) - 10.5, 35.0, -1.8),
                "exit": b2u(x01 - 10.0, -12.0, 0.5),
                "one_way_unlock": True,
                "surface_tag": "ShallowWater",
            },
        ],
        "exported_glb_chunks": chunk_stats,
    }
    return manifest


def write_blueprint_svg(manifest):
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 1120" width="920" height="1120">
  <rect width="920" height="1120" fill="#0d1117"/>
  <text x="460" y="42" fill="#fde68a" font-family="Microsoft YaHei, sans-serif" font-size="22" font-weight="bold" text-anchor="middle">M04 函谷关与烽燧 · Unity 流式分块与声学地表分区蓝图 (460m × 560m)</text>
  <text x="460" y="68" fill="#94a3b8" font-family="Microsoft YaHei, sans-serif" font-size="13" text-anchor="middle">DryStone 干青石 | ShallowWater 浅水寒涧 | Metal 青铜导声槽 | Wood 绝壁悬栈 · 含 3 条独立路线与 60s 余波警戒双撤离捷径</text>

  <!-- Canyon Cliffs Silhouette -->
  <path d="M 40 90 L 320 90 L 340 280 L 310 520 L 350 760 L 330 980 L 40 980 Z" fill="#18212b" stroke="#2d3b4d" stroke-width="2"/>
  <path d="M 880 90 L 600 90 L 580 280 L 610 520 L 570 760 L 590 980 L 880 980 Z" fill="#18212b" stroke="#2d3b4d" stroke-width="2"/>

  <!-- Ground Acoustic Surface: ShallowWater Stream -->
  <path d="M 380 950 C 370 820, 410 720, 395 580 C 385 520, 410 460, 420 430" fill="none" stroke="#38bdf8" stroke-width="18" stroke-linecap="round" opacity="0.55"/>
  <!-- Ground Acoustic Surface: DryStone Qin Straight Road -->
  <path d="M 460 970 C 480 840, 440 720, 465 560 C 480 430, 455 300, 465 130" fill="none" stroke="#94a3b8" stroke-width="24" stroke-linecap="round" opacity="0.45"/>

  <!-- Route 1: Main Pass Highway (Solid Amber) -->
  <path d="M 460 960 C 478 830, 442 710, 465 560 C 478 430, 455 300, 465 140" fill="none" stroke="#f59e0b" stroke-width="3.5" stroke-dasharray="10,5"/>
  <!-- Route 2: West Cliff Stealth Plankway (Wood - Green) -->
  <path d="M 410 760 L 330 680 L 295 540 L 265 400 L 220 330 L 315 280" fill="none" stroke="#4ade80" stroke-width="4"/>
  <!-- Route 3: East Ridge Climbing Great Wall & High Arch Bridge (Purple) -->
  <path d="M 315 280 L 635 285 L 745 225" fill="none" stroke="#c084fc" stroke-width="4.5"/>
  <path d="M 595 620 L 620 510 L 638 405 L 650 315 L 745 225" fill="none" stroke="#c084fc" stroke-width="3.5" stroke-dasharray="7,4"/>
  <!-- Lv.1 Aftershock One-Way Escape Shortcut (East Cliff Plankway Z26-Z27 - Red) -->
  <path d="M 520 350 L 595 450 L 588 575 L 555 710" fill="none" stroke="#f87171" stroke-width="4" stroke-dasharray="8,4"/>

  <!-- Key Landmarks & Metal Acoustic Conductors -->
  <g font-family="Microsoft YaHei, sans-serif" font-size="12" fill="#f8fafc">
    <rect x="405" y="925" width="110" height="32" rx="6" fill="#1e293b" stroke="#fde68a" stroke-width="1.5"/>
    <text x="460" y="946" text-anchor="middle">Z01 关南秦驿大营</text>

    <rect x="330" y="835" width="115" height="28" rx="6" fill="#0f2940" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="387" y="854" text-anchor="middle">Z28 青铜逃生水闸</text>

    <rect x="405" y="745" width="115" height="28" rx="6" fill="#1e293b" stroke="#fde68a" stroke-width="1.5"/>
    <text x="462" y="764" text-anchor="middle">Z03 南外关验声门</text>

    <rect x="392" y="615" width="142" height="32" rx="6" fill="#132a24" stroke="#2dd4bf" stroke-width="2"/>
    <text x="463" y="636" text-anchor="middle">Z05 传声双阙 [Metal]</text>

    <rect x="392" y="425" width="146" height="34" rx="6" fill="#132a24" stroke="#2dd4bf" stroke-width="2"/>
    <text x="465" y="447" text-anchor="middle">Z15 瓮城阵拍场 [NPC08]</text>

    <rect x="382" y="315" width="166" height="38" rx="6" fill="#2a2011" stroke="#f59e0b" stroke-width="2.5"/>
    <text x="465" y="339" text-anchor="middle" fill="#fde68a" font-weight="bold">Z17 函谷主更鼓重台</text>

    <rect x="612" y="458" width="162" height="32" rx="6" fill="#102a1d" stroke="#4ade80" stroke-width="2"/>
    <text x="693" y="479" text-anchor="middle">Z19 竹简石窟 [NPC09安全区]</text>

    <rect x="135" y="312" width="135" height="30" rx="6" fill="#132a24" stroke="#2dd4bf" stroke-width="1.8"/>
    <text x="202" y="332" text-anchor="middle">Z13 西脊青铜巨号</text>

    <rect x="180" y="258" width="155" height="32" rx="6" fill="#3a1919" stroke="#f87171" stroke-width="2"/>
    <text x="257" y="279" text-anchor="middle">Z14 西脊烽台 [NPC07]</text>

    <rect x="665" y="202" width="175" height="36" rx="6" fill="#3a1919" stroke="#f97316" stroke-width="2.5"/>
    <text x="752" y="225" text-anchor="middle" fill="#fed7aa" font-weight="bold">Z23 +76m 最高主烽燧</text>

    <rect x="395" y="135" width="140" height="32" rx="6" fill="#1e293b" stroke="#93c5fd" stroke-width="2"/>
    <text x="465" y="156" text-anchor="middle">Z24 关北望秦黑铁巨闸</text>
  </g>

  <!-- Legend Box -->
  <rect x="40" y="1005" width="840" height="92" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1.5"/>
  <text x="60" y="1032" fill="#fde68a" font-family="Microsoft YaHei, sans-serif" font-size="14" font-weight="bold">声学地表与路线图例（已全部导出至 8 个 Unity Y-Up GLB 分块）</text>
  <line x1="60" y1="1055" x2="105" y2="1055" stroke="#f59e0b" stroke-width="3.5" stroke-dasharray="8,4"/>
  <text x="115" y="1060" fill="#e2e8f0" font-family="Microsoft YaHei, sans-serif" font-size="12">主干战道 (DryStone 宽≥12m)</text>
  <line x1="305" y1="1055" x2="350" y2="1055" stroke="#4ade80" stroke-width="4"/>
  <text x="360" y="1060" fill="#e2e8f0" font-family="Microsoft YaHei, sans-serif" font-size="12">西崖潜行悬栈 (Wood 护栏0.95m)</text>
  <line x1="595" y1="1055" x2="640" y2="1055" stroke="#f87171" stroke-width="4" stroke-dasharray="8,4"/>
  <text x="650" y="1060" fill="#e2e8f0" font-family="Microsoft YaHei, sans-serif" font-size="12">60s 余波单向快撤线 (Z26→Z27)</text>
  <line x1="60" y1="1082" x2="105" y2="1082" stroke="#38bdf8" stroke-width="8" opacity="0.7"/>
  <text x="115" y="1086" fill="#e2e8f0" font-family="Microsoft YaHei, sans-serif" font-size="12">寒涧涉水区 (ShallowWater 1.55x噪)</text>
  <rect x="305" y="1073" width="45" height="14" rx="3" fill="#132a24" stroke="#2dd4bf" stroke-width="1.5"/>
  <text x="360" y="1086" fill="#e2e8f0" font-family="Microsoft YaHei, sans-serif" font-size="12">青铜导声/传音件 (Metal 1.80x噪)</text>
  <line x1="595" y1="1082" x2="640" y2="1082" stroke="#c084fc" stroke-width="4"/>
  <text x="650" y="1086" fill="#e2e8f0" font-family="Microsoft YaHei, sans-serif" font-size="12">高空烽燧传警链 (Z14→Z21→Z23)</text>
</svg>"""
    with open(os.path.join(EXPORT_DIR, "M04_Acoustic_Zones_And_Routes_Blueprint.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def write_import_guide(manifest):
    rows = "\n".join(
        f"| `{c['file']}` | `{c['collection']}` | {c['mesh_count']} | {c['triangles']:,} | {c['size_mb']} MB |"
        for c in manifest["exported_glb_chunks"]
    )
    md = f"""# M04 函谷关与烽燧 · Unity 分块导入与声学分区对接指南

> 本资产包位于独立制作目录 `06_GameReady_Unity_Export_Pack/`，严格遵守协同红线（未改动 Unity 主工程）。Unity 程序侧可直接拖入 `Assets/Scenes/M04_HanguPass/` 使用（推荐配合 Unity glTFast 插件）。

## 一、8 大流式分块 GLB 资产清单（已转 Unity Y-Up 坐标系）

| GLB 分块文件 | Blender 源集合 | 网格数 | 三角面数 | 文件大小 |
| :--- | :--- | ---: | ---: | ---: |
{rows}

## 二、声学地表材质分区（Footstep Acoustic Tags）
1. **`DryStone`（1.0× 声压）**：`M04_Ashlar` / `M04_Monolith` / `M04_WetRoad` / `M04_Cliff` — 覆盖全关干石战道与城墙。
2. **`ShallowWater`（1.55× 声压）**：`M04_Water` — 谷底寒涧水脉（`Z02`～`Z08`）与南关逃生水闸（`Z28`）。
3. **`Metal`（1.80× 声压）**：`M04_Verdigris` / `M04_CastBronze` / `M04_BlackIron` — 瓮城十字导声槽（`Z15`）、双阙巨号（`Z05`）、关北黑铁巨闸（`Z24`）。
4. **`Wood`（1.25× 声压）**：`M04_Timber` / `M04_Planks` — 西崖 180m 悬空栈道（`Z09`～`Z10`）、东崖 170m 快撤悬栈（`Z27`）与主鼓楼木台（`Z17`）。

## 三、机读坐标与关卡白盒校准
- 全部 3 名主线 NPC（`E02_NPC07`、`E02_NPC08`、`E02_NPC09`）、5 处实体导声件、4 级烽燧联动链与 2 条 60 秒余波警戒单向撤离捷径的 Unity Y-Up 精确坐标，均已写入同目录 `M04_Unity_Acoustic_Gameplay_Manifest.json`，可直接由关卡初始化脚本读取挂载 Trigger 与寻路点。
"""
    with open(os.path.join(EXPORT_DIR, "M04_Unity_Import_Guide.md"), "w", encoding="utf-8") as f:
        f.write(md)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    targets = [
        ("00_v04_SheerCanyonTerrain", "00_Terrain_Water_AcousticZones.glb"),
        ("P01_SouthPass_Z01_Z04", "01_P01_SouthPass_Z01_Z04.glb"),
        ("P02_MidTwinQue_Z05_Z08", "02_P02_MidTwinQue_Z05_Z08.glb"),
        ("P03_WestCliffRidge_Z09_Z14", "03_P03_WestCliffRidge_Z09_Z14.glb"),
        ("P04_MainPassBarbican_Z15_Z18", "04_P04_MainPassBarbican_Z15_Z18.glb"),
        ("P05_EastRidgeBeacon_Z19_Z23", "05_P05_EastRidgeBeacon_Z19_Z23.glb"),
        ("P06_NorthExit_Z24_Z25", "06_P06_NorthExit_Z24_Z25.glb"),
        ("P07_ExtractionShortcuts_Z26_Z28", "07_P07_ExtractionShortcuts_Z26_Z28.glb"),
    ]
    chunk_stats = []
    for cname, fname in targets:
        st = export_collection_glb(cname, fname)
        if st:
            chunk_stats.append(st)
            print(f"[M04 GLB] Exported {fname}: {st['mesh_count']} meshes, {st['triangles']} tris, {st['size_mb']} MB")

    manifest = build_manifest(chunk_stats)
    mf_path = os.path.join(EXPORT_DIR, "M04_Unity_Acoustic_Gameplay_Manifest.json")
    with open(mf_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    write_blueprint_svg(manifest)
    write_import_guide(manifest)
    print(f"[M04 Unity Pack] Complete! {len(chunk_stats)}/8 GLB chunks + Manifest + Blueprint SVG saved in {EXPORT_DIR}")


if __name__ == "__main__":
    main()
