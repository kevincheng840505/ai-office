# 角色模型怎麼產生

`models/*.glb` 是用開源工具 [ara3d](https://www.npmjs.com/package/ara3d)（MIT）從 MakeHuman 的 CC0 素材產生的，不使用任何真人照片。

```bash
# 1. 產生角色（不含動作）與一份共用動作
for n in jay kyle lian alvin harry ryan nina; do npx ara3d export --params tools/characters/$n.json --no-animations --out out; done
npx ara3d export --params tools/characters/anim.json --animations idle,walk,sit_idle,talk_gestures,talk,look_around,phone_call --out out

# 2. 後處理：換衣服顏色、縮小貼圖、移除用不到的資料（需要 numpy 和 Pillow）
for n in jay kyle lian alvin harry ryan nina anim; do python3 tools/postprocess_glb.py out/$n.glb models/$n.glb $n; done
```

要改外觀：身形、髮型在 `tools/characters/<角色>.json`，衣服顏色在 `postprocess_glb.py` 的 `RECIPES`，眼鏡在 `index.html` 的 `ROLES[].look`。
