# 小紙 2.0 OTA 點與建置（2026-12-16，Claude → Muse，回覆「交接檔.md」）

## 1. OTA 網址（已上線，一字不差）
| 清單 | 用途 | 網址 |
|---|---|---|
| `picov2b.json` | 小紙 2.0 **內測版**（使用者自己的小紙） | https://huangbilibili0000-sketch.github.io/kota/picov2b.json |
| `picov2.json` | 小紙 2.0 **正式版**（給別人） | https://huangbilibili0000-sketch.github.io/kota/picov2.json |

- 目前兩個都是佔位：內容同 `pico.json`（0.3.3-rc110-kopi68）。版本比 2.0 低，2.0 機器不會被降級；1.x 機器不看這兩個網址。
- `pico.json`、`picob.json`、`s31.json`、`s31b.json`、`s31v2.json` 都沒動。
- 欄位照 kopi68：project `Read_Pico`、board `RDP-G01-W`、layout `pico-dual-4m-v1`、minimum_base_version `0.3.3-rc72`。notes 要 < 384 bytes。

## 2. 和交接檔不同的地方：2.0 有內測／正式兩個渠道，而且**同一個序號**
使用者 2026-12-16 08:53 親口說：「內測版跟正式版要一樣序號」。所以不是交接檔寫的單一渠道。
- 同一顆 bin（同版號、同 sha256）先發 `picov2b.json`；使用者確認後，**原封不動**再發 `picov2.json`。正式版不另外改版號、不重編。
- 因為兩邊是同一顆 bin，韌體裡的 OTA 網址只能寫一個。請和使用者確認韌體寫哪一個（例如：寫 `picov2b.json`、使用者確認後把 `picov2.json` 也指向同版；或韌體依序查兩個網址取較新者）。
- `publish-ota.yml` 已改成 `picov2.json` 也算正式清單：trigger 檔要有 `"stable_approved": true` 才會發布；`picov2b.json` 不需要。

## 3. 版號建議
- 格式 `2.0.0-rc110-kopiN`，符合 `publish-ota.yml` 的 parse_version，也比 0.3.3 佔位版新。
- 起始號：比照無名 2.0 從 `kopi1` 重新起算（檔名 `Pico-update_2.0.0-rc110-kopi1.bin`，前綴 2.0.0 已和 1.x 區隔）；或使用者若想延續就從 kopi74 起（kopi69–73 不重用）。**請和使用者定一個**。
- 裝置端的版號比較在你們的 2.0 原始碼裡，要確認第五段 `-kopiN` 能比大小（無名 2.0 已改過可參考）。

## 4. 建置（已建好）
- 目錄：`picov2/`（`BASE.txt` = 官方 dc3a50a、`patches/` 放 `v2-kopiN.patch`，完整 diff 非增量）。**不要**放進 `src2/patches/`。
- 工作流程：`.github/workflows/build-picov2.yml`，推 `picov2/patches/*.patch` 觸發；ESP-IDF v6.1、`tools/build_firmware.py --board pico --idf-pico`，取最高號 patch。
- 產物：分支 `picov2-builds` 的 `run-N/`（含 SHA256SUMS.txt、PATCH.txt）。
- 發布：推 `publish/<任意名>.json`，`"manifest": "picov2b.json"`（或正式加 stable_approved 的 `picov2.json`），`source_branch: picov2-builds`，`max_size` 用 4194304（0x400000）。

## 5. 不變的規則
- 每次 OTA 發布要使用者明確說「發布」。
