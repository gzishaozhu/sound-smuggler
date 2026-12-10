# `CG_01_ZH_to_QI` Google Flow（Veo 首尾帧 Frames-to-Video）生产指令单

采用 **3 张关键帧 → 2 段 8 秒首尾帧视频 → 本地 FFmpeg 无缝拼接（16 秒成片）** 方案，画面连续性最强且省一半积分。

---

## Clip A（00:00–00:08）：周代编钟三轨合鸣 → 声波撕裂时空 → 材质变形为秦代青铜导声廊

- **模式**：Google Flow → `Frames to Video`（首尾帧模式），比例 `16:9`
- **Start Frame（首帧）**：`01_关键帧参考图/CG_01_ZH_to_QI/KF01_ZH_Bianzhong_Glow.jpg`
- **End Frame（尾帧）**：`01_关键帧参考图/CG_01_ZH_to_QI/KF02_QI_Bronze_Channel_Corridor.jpg`
- **输出保存路径**：`02_工程与中间素材/CG_01_ZH_to_QI/clipA_ZH_to_corridor.mp4`
- **Prompt（直接复制使用）**：
```text
Cinematic UE5 photorealistic one-take transition shot, 24fps anamorphic film aesthetic. The camera slowly pushes in toward the ancient Zhou Dynasty bronze Bianzhong chime bells as the coiling golden melody threads, rising cyan mist, and pulsing crimson floor rings intensify and violently converge into the center of the bells. A massive translucent spherical acoustic shockwave erupts outward with realistic air-refraction distortion; the bronze bells dissolve into swirling molten-gold acoustic particles. As the shockwave sweeps forward and the camera rushes dynamically through the rift, the warm amber wooden courtyard pillars seamlessly petrify into colossal dark grey-black Qin Dynasty carved stone corridor walls, and molten bronze streaks slam into the wet flagstones to solidify into two parallel recessed bronze acoustic channels glowing faintly with residual energy. The warm furnace glow fades into cold cyan subterranean mist as the camera glides smoothly down the dark Qin stone corridor. No text, no UI, hyper-detailed PBR stone, verdigris bronze, and volumetric dust.
```

---

## Clip B（00:08–00:16）：高速穿行秦代青铜导声廊 → 破门进入八角传声穹顶地宫（QI-01）

- **模式**：Google Flow → `Frames to Video`（首尾帧模式），比例 `16:9`
- **Start Frame（首帧）**：`01_关键帧参考图/CG_01_ZH_to_QI/KF02_QI_Bronze_Channel_Corridor.jpg`
- **End Frame（尾帧）**：`01_关键帧参考图/CG_01_ZH_to_QI/KF03_QI_Octagon_Dome_Hero.jpg`
- **输出保存路径**：`02_工程与中间素材/CG_01_ZH_to_QI/clipB_corridor_to_dome.mp4`
- **Prompt（直接复制使用）**：
```text
Cinematic UE5 photorealistic continuous tracking shot, 24fps anamorphic film aesthetic. A faint golden-cyan acoustic energy pulse races forward along the two parallel recessed bronze floor channels as the low-angle camera glides swiftly down the damp, mist-filled Qin Dynasty stone corridor past flickering wall torches and verdigris bronze trim. The camera surges through the mist and emerges into the colossal subterranean octagonal stone resonance chamber, smoothly tilting upward and settling into a grand symmetrical establishing shot. A dramatic vertical shaft of cold cyan volumetric skylight pours down through the ceiling fissure onto the tiered central stone dais and ancient bronze acoustic resonator, illuminating massive verdigris bronze acoustic horns mounted high on the octagonal walls, wet reflective flagstones, and slowly drifting dust motes. Quiet awe, epic architectural scale, subtle warm brazier flicker at the edges, no text, no UI.
```

---

## 本地后期合成规格（待两段 MP4 落盘后由本对话自动执行）
1. 去除 Clip A 末帧与 Clip B 首帧的重复静止帧，做 6 帧动态光流/叠化无缝衔接；
2. 统一 `1920x1080`、`24 fps`、H.264 高码率封装（并同步输出 `1280x720` 预览版）；
3. 导出 `03_最终成片/CG_01_ZH_to_QI_v01.mp4`，并生成无损音轨合轨脚本，等待【音乐对话】交付 `BGM_E01_ZH_FULL_TO_E02_QI.wav` 后一键合成定稿 `CG_01_ZH_to_QI.mp4`。
