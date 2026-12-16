# M04 函谷关与烽燧 · Unity 分块导入与声学分区对接指南

> 本资产包位于独立制作目录 `06_GameReady_Unity_Export_Pack/`，严格遵守协同红线（未改动 Unity 主工程）。Unity 程序侧可直接拖入 `Assets/Scenes/M04_HanguPass/` 使用（推荐配合 Unity glTFast 插件）。

## 一、8 大流式分块 GLB 资产清单（已转 Unity Y-Up 坐标系）

| GLB 分块文件 | Blender 源集合 | 网格数 | 三角面数 | 文件大小 |
| :--- | :--- | ---: | ---: | ---: |
| `00_Terrain_Water_AcousticZones.glb` | `00_v04_SheerCanyonTerrain` | 5 | 103,852 | 10.33 MB |
| `01_P01_SouthPass_Z01_Z04.glb` | `P01_SouthPass_Z01_Z04` | 69 | 22,288 | 17.86 MB |
| `02_P02_MidTwinQue_Z05_Z08.glb` | `P02_MidTwinQue_Z05_Z08` | 56 | 19,788 | 17.91 MB |
| `03_P03_WestCliffRidge_Z09_Z14.glb` | `P03_WestCliffRidge_Z09_Z14` | 28 | 9,688 | 20.04 MB |
| `04_P04_MainPassBarbican_Z15_Z18.glb` | `P04_MainPassBarbican_Z15_Z18` | 85 | 27,136 | 18.07 MB |
| `05_P05_EastRidgeBeacon_Z19_Z23.glb` | `P05_EastRidgeBeacon_Z19_Z23` | 85 | 27,876 | 17.48 MB |
| `06_P06_NorthExit_Z24_Z25.glb` | `P06_NorthExit_Z24_Z25` | 18 | 5,628 | 12.4 MB |
| `07_P07_ExtractionShortcuts_Z26_Z28.glb` | `P07_ExtractionShortcuts_Z26_Z28` | 15 | 4,964 | 16.79 MB |

## 二、声学地表材质分区（Footstep Acoustic Tags）
1. **`DryStone`（1.0× 声压）**：`M04_Ashlar` / `M04_Monolith` / `M04_WetRoad` / `M04_Cliff` — 覆盖全关干石战道与城墙。
2. **`ShallowWater`（1.55× 声压）**：`M04_Water` — 谷底寒涧水脉（`Z02`～`Z08`）与南关逃生水闸（`Z28`）。
3. **`Metal`（1.80× 声压）**：`M04_Verdigris` / `M04_CastBronze` / `M04_BlackIron` — 瓮城十字导声槽（`Z15`）、双阙巨号（`Z05`）、关北黑铁巨闸（`Z24`）。
4. **`Wood`（1.25× 声压）**：`M04_Timber` / `M04_Planks` — 西崖 180m 悬空栈道（`Z09`～`Z10`）、东崖 170m 快撤悬栈（`Z27`）与主鼓楼木台（`Z17`）。

## 三、机读坐标与关卡白盒校准
- 全部 3 名主线 NPC（`E02_NPC07`、`E02_NPC08`、`E02_NPC09`）、5 处实体导声件、4 级烽燧联动链与 2 条 60 秒余波警戒单向撤离捷径的 Unity Y-Up 精确坐标，均已写入同目录 `M04_Unity_Acoustic_Gameplay_Manifest.json`，可直接由关卡初始化脚本读取挂载 Trigger 与寻路点。
