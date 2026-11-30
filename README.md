# 團隊 3D 辦公室

用一座即時運作的 3D 辦公室，觀察團隊怎麼分工、交接，以及工作卡在哪裡。

- 線上版：https://kevincheng840505.github.io/ai-office/ （已開啟 GitHub Pages）
- 單一 HTML 檔，用 CDN 載入 Three.js，直接用瀏覽器打開 `index.html` 即可
- 雙首長：COO 負責媒體／業務、CEO 負責工程，重大決策兩人一起決定；角色以職稱顯示
- 「現況分工／建議分工」切換：兩種分工跑同一批任務，右側並排比較完成數、交付時間、卡關數、最高負載
- 操作：拖曳旋轉、滾輪縮放、右鍵平移、點人物看負載與建議、跟拍、白天／夜晚切換
- 角色：7 位真人比例的 3D 人物（`models/*.glb`），用開源工具 ara3d 從 MakeHuman 的 CC0 素材產生，再依團隊成員的髮型、身形與穿著調整，眼鏡另外建模；動作有走路、坐下、打字、交談，動作資料來自 CMU Graphics Lab Motion Capture Database（mocap.cs.cmu.edu）

任務與工時是依職稱估的模擬值，不使用任何真人照片。
