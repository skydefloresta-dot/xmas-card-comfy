# xmas-card-comfy

8 秒直式節慶賀卡動畫的完整做法：鉛筆線稿變彩色、轉圈大衣遮鏡、照 120 BPM 卡點。可以當 Claude 的 skill 安裝，也可以直接執行裡面的 Python 程式。

> **使用前請先看授權限制**：影片模型 MiniMax H3 的社群授權不允許在美國、歐盟、英國、韓國使用或播放成品，請自行閱讀官方條款。公開成品時請標示 AI 生成。

## 需要
- ComfyUI（在 0.44.0 測試過）與 NVIDIA 顯示卡（在 RTX 5090 測試過；其他顯卡沒測過）
- 模型檔：執行 `python make.py check` 會列出缺哪些
- ffmpeg；Python 套件 numpy、scipy、pillow
- 字型：預設是源石黑體 Heavy，可在 `config.json` 換成別的
- 自備角色參考圖三張（沒有附，見 [project/ref/README.md](project/ref/README.md)）
- 自備音樂（沒有附）

## 安裝成 Claude Code 的 skill
把這個資料夾放到 `~/.claude/skills/xmas-card-comfy/`，再對 Claude 說「用 xmas-card-comfy 做一張節慶賀卡」。

## 直接執行
把 `project/` 複製出來，照 [SKILL.md](SKILL.md) 的步驟做。

## 授權
程式與說明採 [MIT 授權](LICENSE)。模型、字型、音樂與你自備的圖片，各依其原本的授權。
