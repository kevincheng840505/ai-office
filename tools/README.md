# 動作骨架怎麼產生

角色本身是 `index.html` 裡的 `person()` 用圓潤形狀畫在骨架上（外觀設定在 `ROLES[].look`）。
共用的人形骨架與動作檔 `models/anim.glb` 是用開源工具 [ara3d](https://www.npmjs.com/package/ara3d)（MIT）從 MakeHuman 的 CC0 素材匯出的，動作來自 CMU 動態捕捉資料庫。

```bash
npx ara3d export --params tools/characters/anim.json --animations idle,walk,sit_idle,talk_gestures,talk,look_around,phone_call --out out
python3 tools/postprocess_glb.py out/anim.glb models/anim.glb anim   # 只留骨架與旋轉動作（需要 numpy 和 Pillow）
```

想換成 Blender 做的模型：匯出含 Mixamo 命名骨架的 GLB 放進 `models/`，在 `person()` 載入即可沿用同一組動作。
