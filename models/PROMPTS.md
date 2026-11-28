# 角色 3D 模型生成描述（text-to-3D）

把下面的英文描述貼到 Meshy、Tripo 這類工具的 **Text to 3D**，然後下載 `.glb` 檔。
**不要上傳任何真人照片。** 外觀可以照自己的想法改，例如髮型、衣服顏色、配件。

所有角色共用的風格（每段描述都已經包含）：
`chibi style, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, clean topology, game-ready, low poly friendly`

| 檔名 | 角色 | 描述 |
| --- | --- | --- |
| `ceo.glb` | CEO・雙首長（工程） | chibi style young man, short black hair, thin black glasses, navy blue hoodie, dark jeans, holding a laptop, calm confident pose, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, game-ready |
| `coo.glb` | COO・雙首長（營運） | chibi style young man, short side-parted dark brown hair, charcoal blazer over white shirt, orange tie, holding a smartphone, friendly smile, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, game-ready |
| `engineer.glb` | 工程師 | chibi style engineer, long straight black hair, teal t-shirt, black over-ear headphones around neck, holding a mechanical keyboard, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, game-ready |
| `scout.glb` | 分析師・球探 | chibi style baseball scout, dark green baseball cap, green polo shirt, khaki pants, holding a clipboard and a stopwatch, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, game-ready |
| `media.glb` | 分析師・媒體 | chibi style media analyst, spiky brown hair, coral red sweater, holding a microphone, cheerful expression, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, game-ready |
| `designer.glb` | 設計師 | chibi style designer, auburn hair in a top bun, lavender cardigan, holding a drawing tablet and stylus, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, game-ready |
| `ai-scientist.glb` | AI 科學家 | chibi style AI scientist, short black hair, round glasses, light blue lab coat over dark t-shirt, small glowing robot companion floating beside him, big head small body, cute stylized office worker figure, soft pastel PBR materials, standing A-pose, full body, game-ready |

## 生成之後

1. 檔案控制在每個 2 MB 以內。工具通常有「減面」或 low-poly 選項，可以拿來縮小檔案。
2. 把 `.glb` 放進這個 `models/` 資料夾，或直接傳給 Claude，由 Claude 接進辦公室。
3. 如果工具有「自動綁骨／動畫」選項（rig + walk / idle），一起勾選，角色走路會更自然。
