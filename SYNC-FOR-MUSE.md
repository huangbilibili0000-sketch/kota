# SYNC-FOR-MUSE：自架 OTA 與 2.0 原始碼版交接（2026-12-14）

寫給 Muse。這份說明 Claude 在這段期間建好的 OTA 更新源怎麼用、現在每個網址放的是哪一版，以及無名 2.0 原始碼版在哪裡、怎麼編譯和發布。
你之前的 `SYNC-FOR-CLAUDE.md` 規則全部照舊（不改原檔、版本號不跳不重複、檔名＝內部版本字串＝回報、版本字串在 bin 裡只出現一次、不寫 0x0、不寫 OTP/eFuse、沒有使用者確認不刷機、離線驗證通過不等於實機成功、禁用版本清單不變、報告一律繁體中文）。

---

## 1. 更新源在哪裡

- GitHub 倉庫：`huangbilibili0000-sketch/kota`（分支 `main`），以 GitHub Pages 公開。
- 網址前綴（韌體裡寫死的就是這串）：`https://huangbilibili0000-sketch.github.io/kota/`
- 裝置按「檢查更新」時，會去讀自己韌體裡寫死的那一個 json（清單），比對版本號；清單裡的版本比較新，才會下載 `url` 指向的 bin，並核對 `size` 和 `sha256`。

### 五個清單（2026-12-14 現況）

| 清單 | 用途 | 目前版本 | bin 檔 |
|---|---|---|---|
| `pico.json` | 小紙 正式版（給別人） | 0.3.3-rc110-kopi68 | Pico-update_rc110-kopi68-lockbatt.bin |
| `picob.json` | 小紙 內測版（使用者自己） | 0.3.3-rc110-kopi67 | Pico-update_rc110-kopi67-lockbatt.bin |
| `s31.json` | 無名 正式版（給別人） | 0.3.3-rc118-koko95 | Metalio-S31-update_rc118-koko95-lockbatt.bin |
| `s31b.json` | 無名 內測版（使用者自己） | 0.3.3-rc118-koko102 | Metalio-S31-update_rc118-koko102-lockbatt.bin |
| `s31v2.json` | 無名 2.0 原始碼版 | 2.0.0-rc118-koko10 | Metalio-S31-update_2.0.0-rc118-koko10.bin |

另外 `Metalio-S31-update_2.0.0-rc118-koko6.bin` 是使用者目前用 TF 卡裝著的版本，先留著，不要刪。

### 哪個韌體會看哪個清單（很重要）

清單網址是寫死在韌體裡的，所以「裝置上是哪一版」決定它看哪個清單：

- 小紙 kopi68（正式）→ `pico.json`；小紙 kopi63 以後的內測版（kopi63–kopi67）→ `picob.json`
- 無名 koko95（正式）→ `s31.json`；無名 koko98 以後的內測版（koko98–koko102）→ `s31b.json`
- 無名 2.0（2.0.0-rc118-kokoN）→ `s31v2.json`

做新的 1.x 版時，內測版的清單網址要是 `s31b.json`／`picob.json`；要轉正式版時，把同一個 bin 的清單網址改回 `s31.json`／`pico.json`，並且**給新的版本號**（例如 kopi67 內測 → kopi68 正式，內容相同、只改網址和版本號）。

### 流程：先內測、使用者確認後才發正式

1. 新版先放進內測清單（`picob.json` 或 `s31b.json`），使用者自己的機器更新、測試。
2. 使用者說可以了，才做正式版（新版本號、清單網址改回正式），放進 `pico.json` 或 `s31.json`。
3. 不要沒經過使用者同意就動正式清單。

---

## 2. 清單格式

```json
{
  "schema": 1,
  "version": "0.3.3-rc118-koko102",
  "project": "Kiikoread_Metalio_S31",
  "board": "Metalio-EINK4-Plus-S31",
  "layout": "metalio-s31-dual-5m-v1",
  "minimum_base_version": "0.3.3-rc98",
  "url": "https://huangbilibili0000-sketch.github.io/kota/Metalio-S31-update_rc118-koko102-lockbatt.bin",
  "sha256": "（bin 的 SHA-256，小寫十六進位）",
  "notes": "koko102 內測版\n修正鎖屏刷新沿用舊狀態",
  "size": 5174368
}
```

- 小紙用：`"project": "Read_Pico"`、`"board": "RDP-G01-W"`、`"layout": "pico-dual-4m-v1"`、`"minimum_base_version": "0.3.3-rc72"`。
- 無名用：`"project": "Kiikoread_Metalio_S31"`、`"board": "Metalio-EINK4-Plus-S31"`、`"layout": "metalio-s31-dual-5m-v1"`、`"minimum_base_version": "0.3.3-rc98"`。
- `size` 和 `sha256` 一定要跟上傳的 bin 完全一致，不然裝置會校驗失敗、保持原版本。
- `notes` 是裝置上「發現新版本」顯示的說明，用繁體中文，換行用 `\n`。

### 版本號比較規則

- 1.x 韌體（koko/kopi 系列）的比較器：`主.次.修-rcN-XXXXM`，rc 後面接「-」加任意 4 個字元再接數字（koko、kopi 都是 4 個字元），比較 `[主, 次, 修, rc, M]` 五段。任一邊解析失敗就當作相同，不會更新。
- 2.0 韌體的比較器：`2.0.0-rc118-kokoN`，一樣比較五段。
- 版本號只能往上加，不跳號、不重複使用。1.x 的無名最新是 koko102，小紙最新是 kopi68；2.0 線最新是 2.0.0-rc118-koko10（koko9 只是中間編譯，沒有發布）。
- 版本號在 OTA 槽的 app_desc 版本欄位裡（無名在 0x402d0030，32 bytes）。無名 koko100 起改成三位數時，搬過後面「準」「資」兩個字串並改了指標；之後的 1.x 版沿用這個配置。

---

## 3. 怎麼上傳、發布

1. 把 bin 放到 `kota` 倉庫 `main` 分支的根目錄，檔名照規則（例如 `Metalio-S31-update_rc118-koko103-lockbatt.bin`）。
2. 修改對應的清單 json（`version`、`url`、`sha256`、`size`、`notes`）。
3. 提交並推送。Claude 用的提交身分：`huangbilibili0000-sketch` ／ `huangbilibili0000-sketch@users.noreply.github.com`；推送用 `git -c push.negotiate=true push origin main`（大檔案這樣比較穩）。
4. 推送後 GitHub Pages 會自動部署（約 1 分鐘）。確認方式：
   `gh api "repos/huangbilibili0000-sketch/kota/actions/runs?per_page=3"`，看到 `pages build and deployment` 為 `completed success` 才算上線。
5. 上線後再請使用者按「檢查更新」。

注意：
- 你需要對 `huangbilibili0000-sketch/kota` 有寫入權限（GitHub 權杖或由使用者授權）。沒有權限的話，可以把 bin 和改好的 json 交給使用者，請他在 GitHub 網頁上傳。
- 沒被任何清單用到的舊 bin，使用者要求過要清掉（倉庫保持精簡）；但使用者目前裝在機器上的版本先保留。
- Pages 單一檔案上限 100 MB，bin 約 4–5 MB 沒問題。
- 交付給使用者時照他的習慣：小紙 bin、無名 bin、兩者的 zip，三個檔案一起給，另附繁體中文 NOTES。

---

## 4. 無名 2.0 原始碼版（2.0.0-rc118-kokoN）

使用者決定從官方原始碼重做無名，稱為「2.0 線」，只做無名，小紙不做。

### 原始碼在哪

- 基底：官方 `wegooo-cell/read-pico-reader`，S31 rc118 提交 `dc3a50ac7750b2fe767d8af7752f2d4b3118bdd6`（寫在 `kota/src2/BASE.txt`）。
- 修改：`kota/src2/patches/v2-kokoN.patch`，每一份都是「相對基底的完整修改」（`git diff --binary dc3a50a HEAD`），不是增量。最新是 `v2-koko10.patch`。
- 要接手開發：
  ```
  git clone https://github.com/wegooo-cell/read-pico-reader src
  cd src && git checkout dc3a50ac7750b2fe767d8af7752f2d4b3118bdd6
  git apply --binary /path/to/kota/src2/patches/v2-koko10.patch
  ```
  改完之後，用 `git diff --binary dc3a50a > v2-koko11.patch` 產生下一份完整修改。

### 怎麼編譯

- `kota/.github/workflows/build-s31v2.yml`：只要推送 `src2/` 底下的變更，GitHub Actions 就會在 `espressif/idf:v6.1` 容器裡編譯。
- 它會用 `sort -V` 挑**版本號最大**的 patch 套用，所以新 patch 的編號一定要往上加。
- 編譯參數：`--board metalio47 --s31-pie --s31-reader-panel37 --s31-shelf37 --s31-settings-short-motion --s31-early-power-key --s31-rc110-ripple`。
- 產物推到 `kota` 的 `s31v2-builds` 分支 `run-N/`：
  - `metalio47/kiikoread-metalio47-<版本>.bin`：OTA／TF 用的應用映像
  - `metalio47/SHA256SUMS.txt`、`PATCH.txt`（記錄用的是哪一份 patch）
  - `size/`：`firmware.map.gz`、各元件大小，用來查空間
- 版本號改在 `boards/metalio47/board.json` 的 `version`。

### 怎麼發布 2.0

1. 從 `s31v2-builds/run-N/metalio47/` 取出 bin，改名成 `Metalio-S31-update_2.0.0-rc118-kokoN.bin`，放到 `main` 根目錄。
2. 改 `s31v2.json`（`project`、`board`、`layout`、`minimum_base_version` 跟無名 1.x 相同）。
3. 推送、等 Pages 部署成功。
4. 2.0 的韌體只看 `s31v2.json`，不會影響 95 正式、102 內測的使用者。

### 空間

- OTA 槽 5 MB（0x500000 = 5,242,880 bytes），2.0 koko10 用了 5,238,720，只剩約 4 KB。
- 分區表不能用 OTA 或 TF 卡改，只能 USB 整機刷。
- 要再加功能得先騰空間，候選：藍牙（約 500 KB）、拼音／輸入法表（約 335 KB）、英文斷字（50 KB）、時鐘圖、英文介面、微信讀書、display-test.png（11 KB）。要刪什麼由使用者決定。

### 2.0 已經做的（koko1–koko10）

1. 系統語言新增「繁體中文」（設定的 NVS 鍵 `ui_lang`：0 簡體、1 English、2 繁體，與 koko102 相同）；轉換表由 `tools/gen_zh_hant.py` 產生（koko102 用語＋OpenCC）。
2. 自架更新源 `s31v2.json`；版本比較支援第五段 `-kokoN`。
3. 內建字型改成 koko102 的原俠正楷（含 koko102 的補字表 PIF4 6166 字），系統字號預設 190%。
4. 首頁照 koko102（目前閱讀＋最近讀過）。
5. 底欄五欄（首頁、書架、檔案、傳輸、設定），傳輸獨立成頁；檔案頁移除傳輸區。
6. 圓角外框照 koko102（輸入框、鍵盤、書架封面改兩像素純黑）。
7. 下拉快捷選單照 koko102（四鍵一列、兩條橫向滑桿）。
8. koko7：系統字體沒特別選時，預設用 TF 卡 `fonts/原俠正楷.ttf` 補內建字型缺的字（官方原本找 `fonts/Hei.ttf`），照 koko102。
9. koko8：設定頁照 koko102——首頁刪掉個人資料卡、設備同步、系統對比度、首頁強刷、書架樣式、書籍百分比顯示、狀態欄簽名、螢幕修復；語言頁順序改為簡體／繁體／English；鎖屏樣式拿掉書架拼貼。
10. koko9（只編譯未發布）／koko10：書架固定為列表書架（照 koko102，`app_settings_shelf_style()` 固定回傳 5）；電量顯示照 koko102 改為逐 1% 增減（`metalio_soc_filter.c`：拿掉 5% 取整與 95% 封頂，步進 ±1、每 30 秒最多一步）；點陣補字 `ui-hanzi.bin` 改由原俠正楷產生（5950 字，刪去內建外框已有的 96 字與 119 個罕用字以符合空間）；介面字在內建外框沒有、而已載入的 TF 字體有時，優先用 TF 外框，點陣補字只在沒有 TF 字體時兜底。

### 2.0 還沒做的（koko102 有、2.0 沒有）

Readest、漢字讀音開關、閱讀線左右位置、注音（功能內容不明）、12 小時制、票根電量％、票根數字字級、喚醒電量修正、5 分鐘刷新、開機字幕「準備資源」、OTA 繁體訊息（待核對）、「發現新版本」版面、下載頁文字修正、2.0 的內測／正式分流。

### 待確認

- koko7 以後的版本還沒裝到機器上：使用者目前是 TF 卡裝的 koko6。koko6 實測發現內建字型缺字、放大後模糊；koko7 就是為了修這個。
- 閱讀票根「已讀」「累計」的「讀」「計」沒顯示，這兩個字都在內建字型裡，原因還沒查。
- 1.x 的 koko102 鎖屏充電刷新修正，使用者還沒回報實機結果（鎖屏充電 3 分鐘以上，拍系統升級頁的狀態行）。

---

## 5. 給 Muse 的提醒

- 1.x 線（koko/kopi）是改 bin；2.0 線是改原始碼再編譯。兩條線的版本號分開算，各自往上加。
- 改任何東西之前，先看清楚是哪個清單、哪條線、使用者目前裝的是哪一版。
- 這份文件也放在 kota 倉庫根目錄 `SYNC-FOR-MUSE.md`。
