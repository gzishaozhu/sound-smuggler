# -*- coding: utf-8 -*-
"""
生成《M02 青铜铸坊与礼门》实时左右对照总图册 HTML
顶部：全 48 区无缝合体大世界 6 视角 1600×900 Cycles OptiX 全景总览
主体：全 48 区（Z01~Z28 + P01~P20）左：AI 电影级概念参考图 vs 右：Blender Cycles OptiX 3D 精雕实渲
"""
import os
from urllib.parse import quote

ROOT_SERVE = r"E:\game\ZH01_Blender_Rebuild\OtherScenes"
BASE_DIR   = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
AI_DIR     = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\设计图\时代01\章节02\M02_青铜铸坊与礼门_宏大复杂版_设计包_v01\AI电影级概念参考图"
ZONES_DIR  = os.path.join(BASE_DIR, "zones")
OUT_HTML   = os.path.join(BASE_DIR, "M02_左右对照总图册.html")

MASTER_VIEWS = [
    ("M02_FullWorld_01_DayFoundry_Aerial.jpg",     "01 · 昼间多云全景鸟瞰（420m×520m 全 48 区合体）"),
    ("M02_FullWorld_02_NightRitual_Aerial.jpg",    "02 · 第03章月夜礼门宫城与庭燎全景"),
    ("M02_FullWorld_03_SouthGate_EyeLevel.jpg",    "03 · 南郭水关玩家入口人视角（纵览中轴御道与明堂）"),
    ("M02_FullWorld_04_WestFoundry_Overview.jpg",  "04 · 西翼十里青铜重工铸坊大区俯瞰（Z06–Z14）"),
    ("M02_FullWorld_05_EastAcoustic_Overview.jpg", "05 · 东翼钟石声学石苑与水庭俯瞰（Z15–Z22）"),
    ("M02_FullWorld_06_TopDown_MasterMap.jpg",     "06 · 高空全 48 区 3D 总平面建筑布局图"),
]

def to_file_uri(p):
    rel = os.path.relpath(p, ROOT_SERVE).replace("\\", "/")
    return "/" + quote(rel)

def main():
    # 1. Master 48-zone unified world panorama showcase
    master_panes = []
    master_cnt = 0
    for fname, title in MASTER_VIEWS:
        p = os.path.join(BASE_DIR, fname)
        if os.path.isfile(p):
            master_cnt += 1
            mtime = int(os.path.getmtime(p))
            master_panes.append(f"""
            <div class="pane">
              <div class="label">{title}</div>
              <img src="{to_file_uri(p)}?t={mtime}" alt="{title}">
            </div>
            """)
    master_html = ""
    if master_panes:
        master_html = f"""
        <section class="card is-master">
          <div class="card-head">
            <h2>M02《青铜铸坊与礼门》· 全 48 区无缝合体大世界总览（M02_青铜铸坊与礼门_FullWorld_Master.blend）</h2>
            <span class="badge master">48 区实拍合体 · {master_cnt}/6 视角已渲</span>
          </div>
          <div class="master-grid">
            {''.join(master_panes)}
          </div>
        </section>
        """

    # 2. All 48 side-by-side zone/path cards
    ai_files = sorted(
        [f for f in os.listdir(AI_DIR) if f.lower().endswith(".jpg")],
        key=lambda x: (0 if x.startswith("Z") else 1, x)
    )
    done_cnt = 0
    cards = []
    for f in ai_files:
        tag = os.path.splitext(f)[0]
        ai_path = os.path.join(AI_DIR, f)
        r3d_path = os.path.join(ZONES_DIR, f)
        has_3d = os.path.isfile(r3d_path)
        if has_3d:
            done_cnt += 1
            mtime = int(os.path.getmtime(r3d_path))
            right_html = f'<img src="{to_file_uri(r3d_path)}?t={mtime}" alt="{tag} 3D">'
            badge = '<span class="badge done">3D 已精雕实渲</span>'
        else:
            right_html = '<div class="pending-box">待逐区精雕中…</div>'
            badge = '<span class="badge todo">待制作</span>'
        cards.append(f"""
        <section class="card {'is-done' if has_3d else 'is-todo'}">
          <div class="card-head">
            <h2>{tag}</h2>
            {badge}
          </div>
          <div class="pair">
            <div class="pane">
              <div class="label">AI 电影级概念参考图</div>
              <img src="{to_file_uri(ai_path)}" alt="{tag} AI">
            </div>
            <div class="pane">
              <div class="label">Blender 5.1.2 Cycles OptiX 3D 实渲</div>
              {right_html}
            </div>
          </div>
        </section>
        """)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>M02 青铜铸坊与礼门 · 48区合体大世界 & AI 概念 vs 3D 精雕总图册</title>
<style>
  body {{ margin:0; background:#0e1116; color:#e6dfd3; font-family:"Microsoft YaHei",sans-serif; }}
  header {{ position:sticky; top:0; z-index:10; background:#141820ee; backdrop-filter:blur(8px); padding:16px 28px; border-bottom:1px solid #2b323d; display:flex; justify-content:space-between; align-items:center; }}
  h1 {{ margin:0; font-size:20px; color:#f3e5cc; }}
  .stats {{ font-size:14px; color:#5eead4; font-weight:bold; }}
  main {{ max-width:1680px; margin:20px auto; padding:0 20px 60px; }}
  .card {{ background:#161b23; border:1px solid #2b3340; border-radius:10px; margin-bottom:22px; overflow:hidden; }}
  .card.is-done {{ border-color:#3f6b5d; }}
  .card.is-master {{ border-color:#b48342; box-shadow:0 0 24px rgba(180,131,66,0.16); }}
  .card-head {{ display:flex; justify-content:space-between; align-items:center; padding:12px 18px; background:#1b212b; border-bottom:1px solid #28303d; }}
  .card-head h2 {{ margin:0; font-size:16px; color:#f8fafc; }}
  .badge {{ padding:3px 10px; border-radius:12px; font-size:12px; font-weight:bold; }}
  .badge.done {{ background:#164e3e; color:#6ee7b7; }}
  .badge.master {{ background:#5c3d16; color:#fcd34d; }}
  .badge.todo {{ background:#2b313c; color:#94a3b8; }}
  .pair {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; padding:14px; }}
  .master-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; padding:14px; }}
  .pane {{ background:#0f1319; border-radius:6px; overflow:hidden; border:1px solid #232a35; }}
  .label {{ padding:6px 12px; font-size:12px; color:#94a3b8; background:#141922; border-bottom:1px solid #202630; }}
  .pane img {{ width:100%; display:block; aspect-ratio:16/9; object-fit:cover; }}
  .pending-box {{ aspect-ratio:16/9; display:flex; align-items:center; justify-content:center; color:#475569; font-size:15px; background:repeating-linear-gradient(45deg,#11151c,#11151c 12px,#151a23 12px,#151a23 24px); }}
</style>
</head>
<body>
<header>
  <h1>M02《青铜铸坊与礼门》· 全 48 区合体大世界 & AI 概念 vs Cycles OptiX 3D 精雕总图册</h1>
  <div class="stats">全 48 区精雕：{done_cnt} / {len(ai_files)} ｜ 大世界全景：{master_cnt} / 6</div>
</header>
<main>
{master_html}
{''.join(cards)}
</main>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as fp:
        fp.write(html)
    print(f"[OK] Generated HTML gallery ({done_cnt}/{len(ai_files)} zones, {master_cnt}/6 master views): {OUT_HTML}")

if __name__ == "__main__":
    main()
