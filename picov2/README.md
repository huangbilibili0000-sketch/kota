# 小紙 2.0（開源原始碼版）

- 基底：`BASE.txt`（官方 wegooo-cell/read-pico-reader，與無名 2.0 同一提交 dc3a50a）
- 修改：`patches/v2-kopiN.patch`，每份都是相對基底的**完整** diff（`git add -N` 後 `git diff --binary dc3a50a`），不是增量。
- 推 `picov2/**` → `.github/workflows/build-picov2.yml` 用 ESP-IDF v6.1 編 `--board pico`，取最高號 patch。
- 產物：分支 `picov2-builds` 的 `run-N/`（內含 SHA256SUMS.txt、PATCH.txt）。
- **不要**把小紙 patch 放進 `src2/patches/`（那是無名 2.0）。
- OTA 清單：`picov2b.json`（內測）、`picov2.json`（正式，需 stable_approved）。見根目錄 `SYNC-PICO-2.0-OTA-2026-12-16.md`。
