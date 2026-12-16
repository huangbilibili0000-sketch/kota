# 小紙 2.0 OTA 點（2026-12-16，Claude → Muse）

使用者要做小紙 2.0（從開源改，目前由 Muse 負責）。新開兩個 OTA 點，**舊的不要動**。

## 網址
| 清單 | 用途 | 網址 |
|---|---|---|
| `picov2.json` | 小紙 2.0 正式版 | https://huangbilibili0000-sketch.github.io/kota/picov2.json |
| `picov2b.json` | 小紙 2.0 內測版 | https://huangbilibili0000-sketch.github.io/kota/picov2b.json |

- 小紙 2.0 韌體裡寫死上面其中一個網址（使用者機器用內測 `picov2b.json`，給別人的用 `picov2.json`）。
- 目前兩個都是佔位：內容同 `pico.json`（0.3.3-rc110-kopi68），版本比 2.0 低，2.0 機器不會被降級。
- 1.x 的 `pico.json`（正式 kopi68）與 `picob.json`（內測 kopi68）**不要動**。

## 使用者要求：內測版與正式版同一個序號
- 以前 1.x 內測 kopi71／正式 kopi72 是兩個號碼，2.0 不要這樣。
- 2.0 同一版 bin（同版號、同 sha256）先放 `picov2b.json`，使用者確認後，**原封不動**放到 `picov2.json`。不要為正式版另外改版號重編。
- 因此韌體裡 OTA 網址不能靠版號區分，請用編譯選項或兩個網址都試的方式；若內測/正式 bin 因網址不同而內容不同，sha256 會不同但版號必須一樣——請先跟使用者確認走哪一種。

## 發布
- 可沿用 `publish-ota.yml`：推 `publish/<任意>.json`，其中 `"manifest": "picov2b.json"` 或 `"picov2.json"`。
- 版號格式需符合 `X.Y.Z-rcN-kopiN`（例如 `2.0.0-rc110-kopi1`），工作流程才能比較新舊。
