# M04 函谷关与烽燧｜Muse 抖音运营专题素材库

- **所属章节**：《声音走私者》时代 02 · 秦代 · 第 06 大章《函谷更鼓》
- **核心场景尺度**：`460m × 560m × 85m` 自然山势高差，S 型蜿蜒崤函深谷、75°～82° 刀劈斧削青岩绝壁、7 大有机地貌分区 × 28 个连贯实景地标。
- **美学定位**：纯正秦代法家冷青灰巨石重台高阙与氧化青铜声学装置（零明清翘角飞檐木楼），暴雨乌云冷青天光 vs 兽足青铜巨鼎局部橙红暖光。

---

## 本专题已通过验收的素材清单

### 1. 策划与空间蓝图（`design/`）
- [M04_函谷关与烽燧_v03_史诗级雄关烽燧大箱庭设计书.md](design/M04_函谷关与烽燧_v03_史诗级雄关烽燧大箱庭设计书.md)
- [M04_函谷关与烽燧_v03_320x380m史诗地形总平面图.svg](design/M04_函谷关与烽燧_v03_320x380m史诗地形总平面图.svg)
- [M04_函谷关与烽燧_v03_62m高差纵横山势剖面图.svg](design/M04_函谷关与烽燧_v03_62m高差纵横山势剖面图.svg)
- [M04_Unity_Acoustic_Gameplay_Manifest.json](design/M04_Unity_Acoustic_Gameplay_Manifest.json)（2026-12-16 入库：8 大分块、4 类地表声学分区、NPC 与地标 Unity Y-Up 机读坐标清单）
- [M04_Acoustic_Zones_And_Routes_Blueprint.svg](design/M04_Acoustic_Zones_And_Routes_Blueprint.svg)（2026-12-16 入库：声学地表分区与三线/撤离路线矢量蓝图）
- [M04_Unity_Import_Guide.md](design/M04_Unity_Import_Guide.md)（2026-12-16 入库：8 大流式分块 GLB 与声学材质分区对接指南，配套导出脚本 `export_m04_unity_pack.py`）

### 2. 已验收高清渲染与概念对照（`renders/`）
- `01_v03_绝壁深切峡谷全景鸟瞰.jpg`：整座 560m S 型绝壁峡谷三关递进、跨谷巨拱石桥与 220m 东脊盘山秦长城全景
- `02_v03_1.8m玩家视角南口古道寒涧.jpg`：1.8m 玩家人眼仰视“车不方轨”深谷古道与寒涧溪流
- `03_v03_传声双阙过街石拱框景主雄关.jpg`：双阙氧化青铜巨喇叭与过街拱门框景远端大瓮城与高空跨谷天桥
- `04_v03_东脊盘山秦垣与西脊烽火俯瞰.jpg`：东山脊盘山秦长城俯瞰云雾群峰与西脊烽火
- `Z17_01_AI电影级概念参考图.jpeg` vs `Z17_02_Blender_Cycles_OptiX_v3.1电影级实渲.jpg` / `Z17_02_Blender_Cycles_OptiX_v3.2电影级实渲.jpg`：核心主声源地标《函谷巨石雄关与主更鼓重台》1:1 电影级精雕对照（v3.2 升级 3D 体积黑体火焰、150×110 平滑层理绝壁与 24 级出挑大石阶）
- `Z01`–`Z28` 全 28 地标 `FilmAAA` 成对对照（2026-12-13 全量入库）：`Z01_01_AI概念参考图.jpeg` + `Z01_02_Blender_Cycles_FilmAAA实渲.jpg` 至 `Z28_01_AI概念参考图.jpeg` + `Z28_02_Blender_Cycles_FilmAAA实渲.jpg`（共 56 张），配套轻量化复现源码已同步至 `SceneProduction/M04_函谷关与烽燧/`
- `P01`–`P07` 全 7 大地貌片区全景 `FilmAAA` 成对对照（2026-12-14 全量入库）：`P01_01_AI概念参考图.jpeg` + `P01_02_Blender_Cycles_FilmAAA片区全景.jpg` 至 `P07_01_AI概念参考图.jpeg` + `P07_02_Blender_Cycles_FilmAAA片区全景.jpg`（共 14 张），配套 `generate_m04_hero_textures.py` 与 `P01_rebuild_film.py`–`P07_rebuild_film.py` 已同步至 `SceneProduction/M04_函谷关与烽燧/`
- `v04` 460m×560m 连续大世界一体化实景核验图（2026-12-15 入库，共 6 张）：`01_v04_Epic_BirdEye_FullPass.jpg`、`02_v04_SouthCamp_To_OuterGate.jpg`、`03_v04_TwinQue_To_MainDrumGate.jpg`、`04_v04_WestCliff_Plankway_BeaconChain.jpg`、`05_v04_EastRidge_GreatWall_To_SummitBeacon.jpg`、`06_v04_NorthGate_To_QinPlains.jpg`，配套总装脚本 `build_m04_master_v04_film_aaa.py` 已同步至 `SceneProduction/M04_函谷关与烽燧/`

### 3. 游戏录屏与建模演示（`videos/`）
- `01_M04_函谷关与烽燧_v04大世界与AI对照3D精雕巡礼.mp4`（2026-12-15 入库，H.264 MP4，`1280×720`，约 5.77 MB）：`v04` 大世界 6 视角全景与 `P01`–`P07` / 核心地标 AI 概念 vs Blender 3D 实渲左右对比巡礼（`build_m04_muse_showcase_reel.py`）
- `02_M04_函谷关与烽燧_v04大世界峡谷一镜到底航拍.mp4`（2026-12-15 入库，H.264 MP4，`1280×720`，约 5.84 MB）：南口秦驿大营穿越双阙、瓮城至东脊主烽燧 6 秒一镜到底峡谷航拍漫游（`render_m04_muse_flythrough.py`）
- `03_M04_函谷关与烽燧_9x16抖音竖屏电影级精雕展示.mp4`（2026-12-16 入库，H.264 MP4，`1080×1920`，`26.80` 秒，约 4.52 MB）：适配抖音移动端全屏展示的上下分屏概念对照与 `v04` 实景精雕竖屏短片（`build_m04_douyin_vertical_reel.py`）

### 4. 配套抖音教程脚本素材
- 制作方法拆解：[../制作方法/M04_函谷关与烽燧_从30分到电影级95分实景重构方法论.md](../制作方法/M04_函谷关与烽燧_从30分到电影级95分实景重构方法论.md)
