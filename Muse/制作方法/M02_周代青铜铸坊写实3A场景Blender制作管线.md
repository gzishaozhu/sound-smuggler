# M02 周代青铜铸坊与礼门｜Blender 5.1 电影级写实 3A 场景制作管线

> 适用选题：抖音「独立游戏是怎么做的」「Blender 写实场景避坑指南」「国产历史题材美术考据」

---

## 一、核心原则：历史考据红线决定第一眼真实感

在制作《声音走私者》时代 01 · 周代大箱庭 **`M02 青铜铸坊与礼门`**（`420m × 520m`，48 区块）时，我们定下了三条不可逾越的美术红线：
1. **严格锁定西周/东周礼乐与青铜铸坊形制**：厚重分层夯土台基、粗砺巨石基础、重檐/四阿素木构与茅草/灰陶覆顶、青铜导声槽与熔炉烟道。
2. **严禁明清飞檐木楼、朱漆游廊、仙侠发光特效或塑料 CG 感**。
3. **先做 48 区块世界骨架与声学动线，再一区一区 1:1 电影级精雕**：确保每个角落既符合电影镜头构图，又满足游戏内主通道 `≥ 4.0m`、二层护栏 `0.95m`、四种地面声学材质分区的可玩性硬指标。

---

## 二、四步写实 3A 渲染管线（Blender 5.1.2 + Cycles OptiX）

### 1. 告别纯程序化“塑料墙”：17 套真实 2K 摄影测量 PBR + 物理置换
- 早期用纯节点噪声/波纹贴图做夯土墙和石块，近看极易出现机械重复与塑料反光。
- 改进方案：在 `m02_zhou_pbr_lib.py` 中统一接入 **17 套 Poly Haven CC0 真实 2K 摄影扫描 PBR 材质**（夯土泥墙 `clay_plaster`、`brown_mud_02`、青苔古石板 `mossy_cobblestone`、`monastery_stone_floor`、风化原木 `weathered_brown_planks`、`rough_wood`、茅草顶 `reed_roof_04`、林地腐叶 `forest_floor` 等），配合 `SUBSURF(SIMPLE)` + `DISPLACE` 几何风化修饰器，让夯土墙角、石阶边缘与岩壁具备真实凹凸剪影。

### 2. 告别“纸片树”：真实 3D 扫描植被/山石 + 自动尺寸归一化
- 场景中的山石、悬崖、灌木、古树全部替换为真实 3D 扫描 glTF 资产（`boulder_01`、`coast_rocks_01`、`grass_medium_01`、`island_tree_01` 等）。
- **实战踩坑与技巧**：外部扫描模型原始比例差异极大（例如 `coast_rocks_01` 原生高达 `59.5m`，直接放大后会把相机整个埋进石头里导致全黑渲染）。我们在导入函数 `load_gltf_template` 中强制按模型包围盒 `max(dimensions)` 做归一化缩放，彻底杜绝穿帮与比例失控。

### 3. 阴雨冷雾氛围的正确解法：2K 真实阴天 HDRI + Blender 5.1 Mist Pass
- **实战踩坑**：在 Cycles 中开启全局无限范围 `World Volume Scatter` 时，会把真实天空 HDRI 和日光全部挡死，导致阴天场景变成浑浊发黄的“沙尘暴”且噪点爆炸。
- **正确解法**：
  1. 关闭全局体积雾，使用真实 2K 阴天环境贴图（`overcast_soil_puresky_2k.exr`）提供柔和自然的漫反射天光；
  2. 利用 **Blender 5.1 新版合成器 API**（`CompositorNodeTree` 赋值给 `scene.compositing_node_group`）开启 **Mist Pass（深度雾通道）**，用零噪点深度衰减叠加远山与溪谷的冷灰青色薄雾，RTX 5070 OptiX `128 samples` + `AgX - High Contrast` 下单张 `1280×720` 成图仅需 `15–26 秒`。

### 4. AI 概念图 vs 3D 实渲左右对照逐区验收
- 通过 `generate_m02_gallery_html.py` 自动生成本地左右对照总图册，左边放定稿概念图、右边放最新 Cycles 实渲图，一区一区打磨结构、材质与光影。
- 只有人工验收通过的区块，才会登记进 `SceneProduction/M02_青铜铸坊与礼门/M02_APPROVED_MANIFEST.json`，由每晚 22:45 定时任务自动同步到 GitHub 供 Muse 制作对比视频。
