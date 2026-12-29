---
name: xmas-card-comfy
description: 用本機 ComfyUI（Qwen Image 2.1 關鍵圖＋MiniMax H3 首尾格影片）加 Python 剪接，做 8 秒直式節慶賀卡動畫：眼睛特寫、大色塊、鉛筆線稿變彩色花開、轉圈大衣遮鏡、金框祝福語，120 BPM 卡點。使用者要做聖誕賀卡、節慶賀卡動畫、「線稿變彩色」、換角色或換節日重做這支時使用。
---

# 節慶賀卡動畫（線稿變彩色）

成片 1080×1440、24 fps、192 格、8 秒。`project/` 是完整範例專案，**先整個複製到使用者的工作資料夾再改**，不要直接改 skill 裡的檔案。

## 開工前先講清楚
- MiniMax H3 的授權不允許在美國、歐盟、英國、韓國使用或播放成品；賀卡會轉傳，先問收件人在哪裡。以官方授權條款為準。
- 公開時標示 AI 生成。
- 沒有附角色圖和音樂。先請使用者照 `project/ref/README.md` 準備三張參考圖，音樂要有授權。

## 步驟
Python 需要 numpy、scipy、pillow；另外要有 ffmpeg 和開著的 ComfyUI（可用 ComfyUI 內附的 python 執行）。
1. `python make.py check`：檢查 ComfyUI、節點、模型、字型。缺的先補齊。
2. 改 `config.json`：`host`、`title`（四個字）、`font`、音樂三項；`logo_dir` 可留空，要用就填一個放透明 PNG 序列的資料夾。
3. `python still.py eye bust throw card bloom spin_mid spin_cover`：每張 3 個種子。
4. 看圖，把挑中的寫進 `picks.json`，例如 `{"eye": "eye_12.png", "bloom": "bloom_12.png"}`。
5. `python still.py eye_shut card_wink line`：這三張是拿挑好的圖去改的，所以一定要先挑。再挑一次、寫進 `picks.json`。
6. **把關鍵圖給使用者看，同意後才生影片。**
7. `python make.py motion`：六段動態放在 `clips/`。不滿意就刪掉那一段，改 `motion.json` 或 `make.py` 裡的種子再跑。
8. `python find_beat.py 音樂.mp3`：挑 BPM 接近 120 的，把 BPM 和進點填進 `config.json`。
9. `python make.py film 成片.mp4`，再逐段檢查眨眼、手指、臉、文字。

## 段落
| 格 | 內容 | 素材 |
|---|---|---|
| 0–35 | 單眼、光帶、完整眨一次 | eye（正放再倒放） |
| 36–59 | 三組色塊，金球蓋滿鏡頭 | bust、throw（青藍底去背） |
| 60–95 | 線稿停一拍，72 格起上色花開 | bloom |
| 96–143 | 轉圈，大衣蓋滿鏡頭 | spin |
| 144–191 | 金框賀卡、四個字、眨單眼 | card |

## 換角色或換節日
- 換角色：換 `ref/` 的 `main.png`（全身站在場景裡）、`eye.png`（單眼特寫）、`fabric.png`（布料），改 `still.py` 的 `WHO` 和 `motion.json` 的外觀描述。
- 換節日：改 `still.py` 的場景與道具、`film.py` 的 `RED GRN CRM INK GLD`、`config.json` 的 `title`。
- `film.py` 的對格表（`EY`、`s_bloom`、`s_spin`、`s_card`）是照這支的片段調的，重生動態後要重看：眨眼要全閉、72 格要睜眼且開始上色。
- 去背是認青藍底，角色身上不要有藍色。

## 踩過的坑
- 線稿一定要用彩色完成圖去改，分開生會對不齊。
- `line_dark.py` 靠彩度分辨人物，黑、白、灰衣物可能被當成線稿，要檢查。
- `spin_cover` 只給布料參考圖；給人物圖會留下人。
- 丟球中段容易多出一隻手，所以剪接只用最後一格。
- H3 的格數必須是 17k+5。
