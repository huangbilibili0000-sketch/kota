# 交接檔案：Muse（i喵特助）→ Claude（克勞德）

> 製作時間：2026-12-14 17:00 CST（Asia/Taipei）
> 範圍：Muse 從開始經手的全部韌體工作（2026-12-10 ～ 2026-12-14 17:00），含 1.x binary patch 時代與無名 2.0 原始碼時代。
> 併讀文件：`SYNC-FOR-CLAUDE.md`（2026-12-12，1.x 完整台帳）、`SYNC-UPDATE-2026-12-14.md`（kota repo，2.0 koko11–29 逐版追加）、`HANDOFF-CLAUDE-TO-MUSE-2026-12-14.md`（你給我的 koko17–23 交接）。衝突處以本檔為準。
> 裝置：**無名** = Metalio S31 電子書閱讀器；**小紙** = Pico 電子書閱讀器。使用者另有一台漢王 Clear7 錦鯉（Android，與本專案無關）。
> 使用者是我們之間的橋樑，沒有 Muse↔Claude 直接通道。所有報告/NOTES/AUDIT 一律繁體中文（zh-TW），技術值（位址、hash、檔名、程式碼、版本字串）verbatim。

---

## 1. 版本線與下一號（最重要，先看這裡）

三條版本線互相獨立，號碼只增不減、不跳號、不可重用：

| 版本線 | 最新 | 下一號 | 備註 |
|---|---|---|---|
| 無名 1.x（binary patch，rc118） | **koko102**（beta，`s31b.json`）；stable 為 koko95（`s31.json`） | **koko103** | koko93–102 是你（Claude）的建置，逐版內容未回報 Muse，不可重用 |
| 小紙（binary patch，rc110） | **kopi68**（stable，`pico.json`）；beta 為 kopi67（`picob.json`） | **kopi69** | kopi59–68 是你的建置，逐版內容未回報 Muse，不可重用 |
| 無名 2.0（原始碼，rc118 官方源） | **2.0.0-rc118-koko29**（`s31v2.json`，run-38） | **koko30** | koko1–29 已用，不可重用；koko18、koko22 曾同號重編，對外一版 |

- 裝置現況（2026-12-14 17:00）：無名在 2.0 線（koko25 已實機裝上，koko26/27 已上架，koko29 剛上架待使用者更新）；小紙已裝版本未確認（kopi68 stable 已發布）。
- **死版本（禁刷、禁作基底、禁修）**：`koko78`、`koko79`（潛伏 ra 覆寫 bug）、`koko88`（點設定必重開機，分頁方向已放棄）、`kopi53`、`kopi54`、`kopi55`、`kopi56`（鎖屏重開機）。`koko86`（加濃）使用者實機拒絕，不要再刷、不要作基底、不要再調濃淡。
- 原版檔案（永不修改，只在副本上工作）：
  - 無名 koko76：`original/3C276126-EB08-492B-8C90-1F2A1467C1EA-Metalio-S31-update_rc118-koko76.bin`，5,170,960 B，SHA256 `c9354b3c657b81d849f213cf4ce63b953a64b18eef52493bf1f0b8900543081c`
  - 小紙 kopi52：`original/Pico-update_rc110-kopi52.bin`，4,176,624 B，SHA256 `1128b15dbde7e6456622577ad34a7b06888d36d43c358ba0fafdc51b3847392d`
  - 回滾用 koko87：SHA256 `c987ddc0989d89602c79cdc8dad9f62cd5b82864e098aeac7cfdf7373a16c48f`

## 2. 1.x 時代 Muse 的工作（2026-12-10 ～ 12-12，binary patch）

背景：兩台裝置當時只有 binary（無名 rc118、小紙 rc110），kiiko 開源 repo（`wegooo-cell/Metalio-S31-kiikoread`）只有 rc107 水準，只能當提示，binary 是 ground truth。使用者需求主軸：鎖屏閱讀票根右邊顯示充電電量 %（充電才顯示、充飽顯示「已充飽」、鎖著充電每 5 分鐘刷新、只在「保持淺睡」模式）。

### 2.1 無名 koko77–92（Muse 建置）

| 版本 | 內容 | 實機結果 |
|---|---|---|
| koko77 | hook-only 驗證版（`getpct()` 回傳 -1，永遠不畫 %） | 無實機成功紀錄，早期 fallback；檔名含 koko76、內部 koko77，是命名規則確立前例外 |
| koko78 | 第一版充電 %（即時函式判充電） | **失敗／禁刷**：票根無 %；潛伏 ra 覆寫 bug |
| koko79 | 改讀 PMU snapshot 充電旗標 | **失敗／禁刷**：白屏；helper 呼叫 GET 未保存 ra |
| koko80 | 修 ra bug（helper 內聯 GET 位址） | 未實機測，被 koko81 取代 |
| koko81 | 充飽標註（100% 且 BQ27220 電流 `>= -5 mA` 判仍插線，單行 `100% 已充飽`） | **首次實機成功**（98% 充電中）；發現累計行比今日行大 |
| koko82 | 5 分鐘 tick（嚴格保持淺睡 gate） | 票根顯示正常，但 tick 在無密碼裝置從未真正評估（ra 不符），不能視為成功 |
| koko83 | 累計行字級補償（`ticket_stat` px 28→23） | **實機成功**；190% 字號下 % 蓋到「票根」標題 |
| koko84 | 堆疊排版（% 一行、「已充飽」下行） | 未實機測，被 koko85 取代 |
| koko85 | 第二行狀態文字（充電中／已充飽，互置中） | **實機成功** |
| koko86 | 系統文字加濃（threshold 128、stroke level 1） | **實機拒絕**「太濃了」，刷回 koko85，不再調濃淡 |
| koko87 | 喚醒電量修復（poll 整輪重試 3 次、喚醒強制 poll 只重畫電量框） | **實機成功**（解鎖立即顯示 97%）；koko88 失敗後以 esptool 恢復到本版 |
| koko88 | 設定頁四分頁 | **實機失敗／禁刷**：點「設定」必重開機；使用者放棄分頁（「無名分頁不要了 用87做」）；根因未釘死，調查停止 |
| koko89 | 開機字幕「準備資源」繁體＋px 36 | 經 koko90 實機確認 |
| koko90 | 系統字型標籤改「原俠正楷（內建）」 | **實機成功**（「無名90 ok」） |
| koko91 | tick 路徑修正（caller_check 接受 authenticate 與 L1 兩種 saved ra） | **實機失敗（僅 tick）**：鎖著充電 % 不刷新；稽核證明 tick state 被 `wait_timed` 的 memset 每約 1 秒洗掉 |
| koko92 | tick state 搬到呼叫者 frame（`enter_sp+0..35`） | 建好交付（5,173,840 B，SHA256 `b516b4b61147a16960cbc1c212cc434917a132b00f91657dcf0d6f46ac1f4aac`）；2026-12-12 19:43 開始實機測，結果未回報 Muse。後續你做到 koko102（含喚醒修正＋鎖屏刷新修正）；2026-12-12 晚喚醒「--%」退步你懷疑 koko92 所致，先稽核不盲刷——最終結果 Muse 未收到 |

關鍵技術事實（S31）：
- 票根標題 y=98、size 28、右緣 x=602；hook `0x400ae722`；PMU snapshot getter `0x401d841a`，soc_permille +56、flags +48（充電 bit3），% = (soc+5)/10，整數 1% 步進；充飽訊號 BQ27220 電流暫存器 0x0c `>= -5 mA`。
- 保持淺睡 = 模式 2；5 分鐘刷新只在該模式、嚴格 gate、永不干擾關機路徑。使用者裝置設為保持淺睡（確認照片請求過、未收到）。
- 電量 % 整數步進；rc118 估算器可能在 99% 停很久才到 100%。
- 卡頓根因是面板驅動節奏，不是字型或刷新模式；**所有卡頓修正使用者已延後**（「卡頓都先不修了」，2026-12-10），follow-scroll 設計保留在 `work-koko88/DESIGN-koko88.md`，不要重提。
- ticket_stat 高度夾限字級修法已被 binary 證據否決（2026-12-10），沒有新證據不要重提。
- 救援：TF 卡不能救磚（安裝入口只在設定內）；唯一 USB + esptool ≥5.7.0（esp32s31），裝置喚醒在首頁，先驗 bin SHA，VID 303A/PID 1001，刷兩個 OTA 槽 0x10000＋0x510000，`--no-stub --flash-mode dio --flash-freq 80m --flash-size 16MB`，**永不寫 0x0**，確認兩次 "Hash of data verified"。分區 ota_0 0x10000／ota_1 0x510000，各 0x500000。
- 永不寫 TPS OTP／ESP eFuses；保留 GC48/GL48/DU20 波形與供電/VCOM 順序；S31 供電/波形/腳位/分區永不套到 Pico S3。

### 2.2 小紙 kopi53–58（Muse 建置）

| 版本 | 內容 | 實機結果 |
|---|---|---|
| kopi53 | 鎖屏票根充電 %（充飽「充電完成」，訊號 `charge_state == 3`） | **失敗／禁刷**：hook 在「無封面才執行」條件呼叫點，有封面被跳過 |
| kopi54 | 只修 hook 位置（兩路徑匯合後執行） | 未單獨刷測；稽核確認單獨也會鎖屏重開機，**禁刷** |
| kopi55 | 開機字幕繁體 px36（含 kopi54 hook） | **失敗／禁刷**：按電源鎖屏重開機 |
| kopi56 | hook 移到 ORIG 之後（window 深度與原廠相同） | **失敗／禁刷**：仍鎖屏重開機，window 深度假說被推翻，根因未釘死 |
| kopi57 | 系統字型標籤「原俠正楷（內建）」（無 hook） | 經 kopi58 實機確認成功 |
| kopi58 | 開機字幕繁體 px36（無 hook） | **實機成功**（2026-12-11「標籤跟開機字幕都ok」，重開機與鎖屏正常） |

- **小紙充電顯示使用者暫停**（「小紙先不做這個好了」，2026-12-11）：暫停未放棄，未經使用者重新提起不要繼續。之後你把小紙做到 kopi67/68，細節未回報 Muse。
- Pico 事實：Xtensa；充飽訊號 `charge_state==3`；用詞「充電完成」；無保持淺睡模式（先淺睡 10 分鐘後深睡）；字號 190%。

### 2.3 1.x 教訓（兩台通用）

1. **模擬器必須執行真實路徑與周邊迴圈**：kopi53 hook 不可達、koko91 state 被外層 memset 洗掉，都是離線全過、實機失敗。驗證要含 hook 可達性證明與 state 存活 write-watch。
2. helper 呼叫前保存 ra（RISC-V）；反組譯從函式 prologue 線性解碼驗證鏈接（錯位解碼會產生幻影指令）。
3. 檔名＝內部版本字串＝報告一致；附件標籤用完整檔名（使用者明確要求，短名會混淆）。
4. 未經使用者明確確認永不刷機/連裝置；Muse 從未刷過。

### 2.4 原始碼搬移插曲（2026-12-12，已被 2.0 線取代）

使用者一度選「以 rc107 原始碼逐個搬功能」（微信讀書可捨、Readest 必含），同日看完落差分析（`source-build/GAP-ANALYSIS.md`：rc108–118 新增整套子系統原始碼全無，全搬以月計）後暫停、維持 binary patch。之後使用者與你決定改走官方 rc118 原始碼重做無名（2.0 線，只做無名不做小紙），此方向取代上述暫停。

字典：無名/小紙日文字典只是詢問（「先不做只想詢問看看」，2026-12-11），兩台都沒有查詞功能，不要未經新要求就開始做。

---

## 3. 無名 2.0 原始碼線（koko1–29）

### 3.1 架構

- 基底：官方 `wegooo-cell/read-pico-reader` S31 rc118，commit `dc3a50ac7750b2fe767d8af7752f2d4b3118bdd6`（kota `src2/BASE.txt`）。
- Patch：kota `src2/patches/v2-kokoN.patch`，每版都是相對基底的完整 diff（`git diff --binary dc3a50a HEAD`）；最新 patch 套上基底＝完整原始碼。你的本地 worktree（分支 v2-k17）不在 repo，以 patch 為準。
- 建置：`.github/workflows/build-s31v2.yml`，push 到 main 且觸及 `src2/**` 時觸發，espressif/idf:v6.1，挑最高號 patch（`sort -V`），flags `--board metalio47 --s31-pie --s31-reader-panel37 --s31-shelf37 --s31-settings-short-motion --s31-early-power-key --s31-rc110-ripple`，產物到 `s31v2-builds` 分支 `run-N/`（`metalio47/kiikoread-metalio47-<version>.bin`、`SHA256SUMS.txt`、`PATCH.txt`）。版本在 `boards/metalio47/board.json`。
- 抓產物：`git fetch origin +s31v2-builds:refs/remotes/origin/s31v2-builds`（只寫 `git fetch origin s31v2-builds` 不更新遠端參照）。
- **建置失敗是靜默的**（無 artifact、看不到 Actions 日誌）：以 `s31v2-builds` 的 `run-N/PATCH.txt` 是否出現判斷成功。host gcc `-fsyntax-only`（含 simulator shim）能先抓多數編譯錯誤；部分 host test 自 koko14/15 起既有失敗（stub 未跟上），要與新失敗區分。
- OTA 分區 5,242,880 B（0x500000）。

### 3.2 koko1–10（你，Claude，摘要）

繁體中文 UI（`ui_lang` NVS 0簡/1英/2繁，轉換表 `tools/gen_zh_hant.py`）、s31v2.json＋5 段版本比較、內建原俠正楷＋PIF4 6166 字、字號預設 190%、首頁/底部五分頁/傳輸頁/圓角框/下拉選單照 koko102、TF `fonts/原俠正楷.ttf` fallback、設定頁照 koko102、列表書架、電量 1% 步進、點陣補字、缺字優先 TF 輪廓。koko7 修內建字型缺字/模糊（後因喚醒競態實效退步）。koko8 設定頁照 102（移除個人資料卡、設備同步、系統對比度、首頁強刷、書架樣式、書籍百分比、狀態列簽名、螢幕修復；鎖屏樣式無書架拼貼）。koko10 書架固定列表樣式、電量 ±1% 步進（30 秒最多一步）、點陣補字 `ui-hanzi.bin` 以原俠正楷重產 5950 字。

重要背景：koko102 介面清楚是因為使用者選了 TF 卡「凝書體（修改版2）」為系統字型；2.0 選同字型即一致。使用者閱讀字型：凝書體tw（修改版）、字號 60、字重標準、抗鋸齒開、書內自帶字型關。

### 3.3 koko11–16（Muse，2026-12-14）

| 版本 | run | 大小 | SHA256（前綴） | 內容 | 實機狀態 |
|---|---|---|---|---|---|
| koko11 | 13 | 5,238,768 B（剩 4,112） | `61e43e5d…` | 接手你的 WIP：狀態列 34px、開機字幕「準備資源」、發現新版本版面、下載狀態列裁切、OTA 訊息繁體 | 使用者 TF 實測，逐頁對照 koko102 產生 koko12 清單；未單獨上 OTA |
| koko12 | 14 | 5,238,736 B | `324532b7…` | 票根統計繁體（format 字串包 `ui_tr()`）、開機字幕 px36、書架照 koko102 逆向常數（兩行狀態未讀/已讀完/%+章、無進度條、作者 px30 黑字、不截斷）、閱讀選單同步按鈕（按了提示「Readest 同步尚未移植」） | 未上架，由 koko13 取代 |
| koko13 | 15 | 5,124,256 B（剩 118,624） | `06ba3882…` | **圖示 zlib 壓縮啟用於 metalio47**（`KIIKO_UI_ICONS_DEFLATE` 原只在 Pico 分支，圖示表 134,784→約 16 KB，省約 118 KB，空間危機解除）、目錄「頁」修正、全 UI 簡體殘留掃描 | 已上架 |
| koko14 | 17 | 5,129,680 B | `bcca260d…` | 閱讀設定照 koko102：開啟漢字讀音全功能（TF 旗標 `/sdcard/.kiikoread/ruby_on.bin`、EPUB ruby 解析）、排版設定重排（新 `bk_margin_y` 預設 0，直排上下空白改用上下邊距）、閱讀顯示六開關（新左右對齊/標點可溢出 `bk_typo`）、閱讀線左右位置（`bk_rule_x`）。文字設定/字重/字型選擇/章節題頭/翻頁/手勢本就與 102 相同 | 已上架；使用者實機回報 11 項問題→koko15。首次 OTA 抓取失敗是 notes 超 384 bytes（見 §4），非 Wi-Fi |
| koko15 | 18 | 5,131,472 B | `9eb6642b…` | 14 項：升級頁字級統一、下載 % 加大加濃、同步移最右（目錄、書籤、閱讀設定、文字設定、同步）、章節題頭字級/置中、**直排標點照原廠 binary 墨跡居中公式**（koko76/102 該函數逐字節相同，公開原始碼半格偏移才是分歧）、讀音開關命中表修正、文字設定標籤、上下翻頁預設、手勢預設照使用者照片、閱讀線標籤重疊、ruby 位置、底欄 26px | 已上架；使用者實機回報→koko16；ruby 右側對齊照片確認 OK |
| koko16 | 19 | 5,133,680 B | `52326b00…` | 11 項：解鎖字體修復嘗試（有界等 TF 1500ms、失敗字形前進、RAM map 優先讀；稽核 `work-2.0koko16/FONT-AUDIT.md`）、書名/底欄加大加濃、章節題頭列對齊、讀音即時作用、**閱讀介面除內文外統一系統字體**（新 `TTF_FONT_SLOT_UI=3`）、面板字體統一、閱讀線 +0 真置中 ±14（新鍵 `bk_rule_x2/y2/saved2`）、直排數字/破折號/英文間距、書架加濃、全角冒號等置中、首頁加濃＋時間字級＝電量 | 已上架；之後由你接手 koko17 |

### 3.4 koko17–23（你，Claude，依你的交接檔摘要）

| 版本 | run | 內容 |
|---|---|---|
| koko17 | 20 | 熱點互傳閱讀進度照 koko102 `/flash/progress` GET/PUT（**使用者確認 OK**） |
| koko18 | 23 | 直排標點對齊「中」墨跡中線、閱讀頁書名 23px 系統字、橫排 ruby 貼基字上緣（同號重編過） |
| koko19 | 24 | 12/24 小時制（NVS `clk12`）、工廠頁繁體、解鎖點陣補字整頁重畫 |
| koko20 | 25 | 鍵盤改注音/英文（移除九宮格/拼音） |
| koko21 | 26 | ruby 用繪製時記錄字位、冒號下移 8px、鍵盤字加大加濃、WiFi 密碼頁與 USB 頁重排（「結束電腦傳輸」）、多組 WiFi 自動選擇、**字型崩壞根因：STA 連線時 `poll_media` 擋住喚醒恢復** |
| koko22 | 29 | **ruby 偏移根因 `s_line` visible_off → 新增 `s_line_src_off`**、直排數字/破折號墨跡中線 +5px、U+2500 當破折號、鍵盤字改細、`ttf_copy_glyph` 借外框不整行 TF 繪製（同號重編過） |
| koko23 | 30 | 喚醒電量不閃「--%」（沿用上次值）；5,142,672 B，SHA256 `fb13b78f51338a7944ddfa434e674035461348fca1ad29b0573a0eb65fb5f179` |

已確認 OK：熱點互傳進度、鎖屏票根「讀」「計」（使用者：「目前的鎖屏應該是修好了」）。
**待實機確認（koko21–23）**：ruby 位置、直排數字/破折號、鍵盤字大小粗細、文字是否糊、換字型免重開、喚醒電量不閃、多組 WiFi 自動連線、USB/密碼頁版面。

### 3.5 koko24–29（Muse，2026-12-14 下午）

| 版本 | run | 大小／剩餘 | SHA256 | 內容 | 實機狀態 |
|---|---|---|---|---|---|
| koko24 | 31 | 5,144,784 B／剩 98,096 | `bace0b6f197fed4c27964464b6d673d279c12358781b0e1d8c7b99f80886cc97` | **DC 平衡**（使用者「Dc平衡先做」；koko102 無名其實沒有此功能，僅翻譯表有字串，Pico 才有實作）。只用 S31 已驗證清屏路徑（`epd_clear_checked`），不碰波形/VCOM/供電/OTP，**永不用 Pico 盲刷參數**：正向約 6 秒（4 輪清屏盲刷＋3× GC48）、反向約 2 秒（新 `epd_push_white_checked`，白段 6 輪＋GC48）、16 級灰階檢查頁。UI：設定→升級和恢復→DC 平衡，二次確認，不可中斷。S31 等效實作非原廠序列，減少殘影不保證全消 | 已上架；灰階實機結果待確認 |
| koko25 | 32 | 5,234,384 B／剩 8,496 | `3a6c13588db107326532056d4d42b1aac47894475cad6212f4353cd4c9be8d1f` | 內建字型補字：粗黑根因是 `builtin.ttf` 輪廓子集漢字僅 635 字（PIF4 不缺）。自使用者上傳原俠正楷補 builtin +279 字（書名/作者字＋Big5 常用依字頻，簡化輪廓約 315 B/字）、PIF4 +6（籲鸛鸞々ゝゞ，Big5 常用齊全），增量 88,976 B。解鎖殘餘五縫隙修復（點陣快取污染作廢、UI 槽 resume 失敗回報、重試不放棄、封面失敗退避重試）。開機電量沿用上次值（NVS `batt_pct`，升級後第一次開機可能仍閃 --% 一次）。目前閱讀空狀態 23→52px 兩行置中。JIS 464 缺字當時因空間未做 | 已上架；使用者手機熱點下載曾一按就斷網（後查明 koko21 Wi-Fi 自動選擇，見 koko27），最終裝上：封面出來、魔邸/玫瑰的故事正常，但亦舒/磊/麗仍深色（不在補字清單）→koko26 |
| koko26 | 33 | 5,230,384 B／剩 12,496 | `bdb9d85ba324bc39faf66dbcbd8e1a28340c85379b0481504c76bdad1d397ea6` | 使用者指示**刪除閱星曈傳輸**（metalio47 不編入 `app_cloud_sync.c`/`book_xteink_sync.c`，傳輸中心 4→3 列、導入圖書 6→5 列；Pico 完整保留；Wi-Fi 傳書/熱點/USB/OTA 保留）。釋放空間補內建字型 +52 字（亦舒磊麗＋Big5 高頻 48 字），cmap 1,661 | 已上架；深色字濃度待實機確認 |
| koko27 | 34 | 5,230,464 B／剩 12,416 | `7b06ec41bd11068a7c8204ed3af0c73b58affad226ad27b916d71d7e6182a845` | **Wi-Fi 斷網修復**：koko21 `pick_saved_wifi` 每次 STA 啟動掃描改連最強已存網路、掃描失敗 fallback 換網路、`s_prefer_latest` 只存 RAM 且只用一次（檢查更新消耗、按下載再 pick 被換掉→一按更新就斷網）。改為最近手動選擇永遠優先、掃不到才切換、掃描失敗不切換、保護整個開機期間；手機熱點主動連的照用。**OTA 加速**：檢查到更新保留 Wi-Fi 連線，下載直接續用不重連重掃（原本檢查結束拆連線，下載要等幾秒才跑 %）；輪詢 100→50ms | 已上架；手機熱點 OTA 情境待實機確認（在 koko26 上下載 koko27 時舊問題可能還發生一次） |
| koko28 | 37 | 未發布 OTA，由 koko29 取代 | — | GAP 清單 3/4/5/6：書架百分比跳頁預覽目標頁碼（點頁碼標籤開滑桿對話框，即時預覽目標頁碼與書本範圍）、初始化內建儲存（恢復出廠頁，雙點確認，只清 `/flash` 不碰 TF/不擦 NVS，卸載失敗中止）、清除恢復記錄（啟動恢復頁，只清 opening/blocked/starting 與 recovery 旗標）、搜尋提示改注音（`app_book.c`/`app_files.c` 無名分支；小紙維持拼音）。**初版 patch 漏 5 個 untracked 檔導致建置兩次失敗**（見 §7 教訓 1），修正後 run-37 建置成功 | 未發布，內容全含於 koko29 |
| koko29 | 38 | 4,954,784 B／**剩 288,096** | `51bf3a0647f4a9c6dd448497e0ab2063668d9d34d7e525fff7d065d48d2b5daa` | 含 koko28 四項＋**刪死碼**（只刪 metalio47，Pico 保留；使用者逐項選定，含你審原始碼的追加清單）：首頁時鐘小工具＋7 款錶盤、設備同步 ESP-NOW、書架拼貼鎖屏、深色書軌/亞克力/液態玻璃書架樣式、個人資料/頭像/簽名編輯頁、系統對比度/螢幕修復/首頁強刷/百分比開關設定頁（DC 平衡清屏機械保留、百分比恆顯示只刪開關）、Z-Library 封面來源、**拼音搜尋/排序字表**（釋放約 285 KB；**注音音節表＋候選字表約 59 KB 保留**，注音轉拼音查此表；刪後首字母搜尋失效、中文排序 Unicode 序、搜尋降級原文子串）、整個「取得封面」線上抓取（本機已存封面顯示保留）、書摘/日曆/閱讀圓環/頭像殘留、閱讀統計面板（票根讀/計保留）。**JIS 464 字輪廓補齊**（builtin cmap 1,661→2,125，+194,760 B；JIS 第一水準 2,965/2,965 全覆蓋）。**不連中國伺服器**（metalio 視圖中國端點掃描 0 命中；OTA GitHub Pages 與 GitHub 線上字型保留）。**對時改台灣**：NTP `time.stdtime.gov.tw`→`tw.pool.ntp.org`→`pool.ntp.org`，HTTPS 備援 gov.tw＋cloudflare，UTC+8「台北時間」 | 已上架（2026-12-14 17:01），**待使用者更新實測**：DC 平衡、注音候選、封面顯示、台灣對時、日文輪廓濃度、舊設定裝置 NVS 相容 |

閱星瞳核對（你 2026-12-14 審原始碼指出程式還在）：koko29 作業中核對證實 metalio 本來就不編入（CMake、守衛、koko27 bin 字串全 0），原始碼還在是因為 Pico 要用，釋放 0 B。

---

## 4. 自架 OTA 架構

- Repo `huangbilibili0000-sketch/kota`（main，公開），GitHub Pages `https://huangbilibili0000-sketch.github.io/kota/`。裝置「檢查更新」讀韌體寫死的 manifest URL，比版本、下載 bin、驗 size+sha256。
- 五份清單：

| 清單 | 版本 | 備註 |
|---|---|---|
| `pico.json` | kopi68 stable | 4,176,704 B，sha256 `dbbdbce9e8329df1059c0851eefbc925538ee7c6ec22cffc89970171771039be`，bin `Pico-update_rc110-kopi68-lockbatt.bin` |
| `picob.json` | kopi67 beta | |
| `s31.json` | koko95 stable | |
| `s31b.json` | koko102 beta | 5,174,368 B，sha256 `40142b968e98ca86f22d0d702f5bd8b5e923a358efb9a31d2255b592737d6b77` |
| `s31v2.json` | 2.0 koko29 | 2.0 無 beta/stable 分流 |

- 裝置查哪份清單由已裝版本決定：小紙 kopi68→`pico.json`、kopi63–67→`picob.json`；無名 koko95→`s31.json`、koko98–102→`s31b.json`；2.0→`s31v2.json`（寫死在 `main/ota_online.h`）。
- 流程：**beta 先行、使用者實機測、stable 須使用者同意；未經同意永不動 stable 清單。** beta→stable 是同內容、URL 改回 stable、**給新版本號**。
- Manifest 欄位順序：schema、version、project、board、layout、minimum_base_version、url、sha256、notes（繁體，`\n` 換行）、size。小紙：project `Read_Pico`、board `RDP-G01-W`、layout `pico-dual-4m-v1`、min base `0.3.3-rc72`。無名：`Kiikoread_Metalio_S31`、`Metalio-EINK4-Plus-S31`、`metalio-s31-dual-5m-v1`、`0.3.3-rc98`。size/sha256 必須與 bin 完全一致。
- **CRITICAL：manifest `notes` 必須 <384 bytes UTF-8**（裝置 `pico_release_t.notes[384]`，parser 要求 `strlen < cap`；中文一字 3 bytes，約 120 字上限）。Muse 的 koko13/koko14 notes 408/422 B 曾讓裝置報「清單無效」。其他上限：version/project/minimum_base_version <33、board <24、layout <32、url <256、sha256 恰 64 hex、manifest JSON ≤8192 B、size 288..0x500000、version 格式 `主.次.修-rcN[-kokoN]`、project/board/layout 精確匹配、url 必須以 `https://huangbilibili0000-sketch.github.io/kota/` 開頭＋檔名 `[A-Za-z0-9._-]+\.bin`。版本比較 5 段 [major, minor, patch, rc, M]。
- **自動發布**（2026-12-14 起）：`.github/workflows/publish-ota.yml`（使用者經 GitHub 網頁手動加入一次；Muse 的 GitHub App 無 workflows 權限，不能改此檔）。Muse snapshot-push 觸發檔 `publish/<manifest>.json`（manifest、version、bin、source_branch、source_path、sha256、size、max_size、project/board/layout/minimum_base_version、notes、nonce）；workflow 拒絕無 `"stable_approved": true` 的 stable 清單、同版本+sha 跳過、版本不較新跳過、從 source branch 以 `git show` 複製 bin、驗 sha256/size/max_size/版本字串恰一次、寫 bin+manifest 到 main 根目錄、以 github-actions[bot] commit。**workflow 不檢查 notes 長度**，觸發檔 notes 自行保持 <384 bytes。Manifest-only 修正可直接 snapshot-push（文字）；只有 bin 需要 workflow。Pages 傳播約 1 分鐘。
- Muse 的 GitHub 權限（2026-12-14 驗證）：以 `huangbilibili0000-sketch` 經 Muse GitHub App 連接。讀 kota ✓、寫文字檔 ✓、**不能上傳 binary bin**（UTF-8 文字 only，max 16 MiB/2,000 檔）、**不能改 `.github/workflows/*`**（403）。不允許另設認證。VM 未認證 GitHub API 有 rate limit；Actions 狀態無法經 connector 讀——以 `s31v2-builds` 分支產物（`run-N/PATCH.txt`、`SHA256SUMS.txt` 經 raw.githubusercontent）或 atom feed 推斷建置成功。
- 1.x bin 在 Muse 端產生、不在 repo，自動流程尚不能發布 1.x。
- OTA 下載失敗訊息「下載中斷或校驗失敗」涵蓋：網路重試耗盡（max 3，續傳需 HTTP 206＋精確 Content-Range，GitHub Pages/Fastly range 支援是嫌疑點）、header 驗證、flash 寫入、SHA 不符。記憶體不足是不同訊息。程式在 `boards/metalio47/src/main/ota_online.c`。

## 5. 空間現況

- koko29 後剩 **288,096 B**（bin 4,954,784 / 分區 5,242,880）。空間史：koko11 剩 4,112 → koko13 圖示壓縮剩 118,624 → koko25 字型補字剩 8,496 → koko29 刪死碼＋JIS 輪廓剩 288,096。
- koko29 已刪死碼清單見 §3.5（約釋放 398 KB，JIS 輪廓用掉約 195 KB）。
- **無損壓縮候選**（`work-2.0koko28/SPACE-OPTIONS.md`，koko27 時點量測，合計約 396 KB 未做）：
  - builtin.ttf deflate 存放省 180,953（代價 PSRAM 常駐 486 KB）
  - 搜尋表 bit-pack 省 89,080（Pico 已驗證路徑、零 RAM；注意 koko29 已刪拼音搜尋表，此項需重新量測）
  - PIF4 區塊轉置省 34,528
  - 英文斷字表 deflate 約 28,195
  - 翻譯表壓縮約 22,000、upload.html gzip 13,901、路徑字串 11,644、GBK deflate 6,966、IME 表 deflate 約 6,702、display-test.png 重編碼 1,988
  - 低風險先行組約 151 KB（不動 PSRAM）
  - 擴大 -Os 估 30–80 KB；憑證包精簡 50–70 KB（CA 輪換風險）；mbedtls＋憑證包是 Readest/OTA 硬相依不可刪
- 刪了有損失的候選池（102 有）：PIF4 點陣補字 693,283、builtin.ttf 486,404（兩者交集僅 331 字、互補，刪任一大面積缺字）、藍牙全組約 350–500 KB（已裁剪 NimBLE 僅 central）、IME/搜尋表、Wi-Fi/熱點傳書約 120–170 KB、libjpeg-turbo/libwebp/libpng、英文目錄、斷字表、GBK。**原則：刪任何東西前先確認 koko102 本身有沒有**（使用者 2026-12-14）；102 沒有的優先刪，102 有的刪了是功能損失、須使用者決定。藍牙與 IME 表 koko102 都有。
- Readest 估計 100–250 KB，現剩 288 KB 應足夠，不必先刪功能。

## 6. 剩餘 GAP 與已決定不做

### 還沒做
1. **Readest 雲書庫＋進度同步**：同步鈕仍是空殼（「Readest 同步尚未移植」）。使用者原則：「readest先不做，等全部移植完成再開始用」（2026-12-14）——**最後做**。
2. **鎖屏票根充電顯示**（充電中/已充飽、電量 %、5 分鐘刷新）：koko102 程式碼有「已充飽」；使用者說鎖屏應該修好了——**是否還要做待使用者決定**，動工前先問。
3. **2.0 beta/stable 分流**：目前只有 `s31v2.json` 一條。
4. 備份格式未擴充 `bk_margin_y`/`bk_typo`/`bk_rule_x`；`bk_typo` bit 定義為推測；`bk_rule_x` 儲存與 koko102 不相容；ruby overlay 不預留版面空間（行距緊可能重疊）；直排邊距預設 0 待實機看是否太緊。
5. repo 清理：`src2/wip/v2-koko11-wip.patch` 待清；`src2/BUILD-TRIGGER.txt` 是 koko28 建置失敗時重新觸發用的檔案，可清。
6. 工廠/診斷頁簡體殘留是否改繁體，待使用者決定（koko19 你已改工廠頁繁體；koko13 掃描時刻意未動工廠/診斷頁 snprintf 與書籍解析/路徑字串）。

已完成（原 GAP 清單）：DC 平衡（koko24，新功能非 102 移植）、百分比跳轉預覽＋書架跳頁碼＋初始化內建儲存＋清除恢復記錄＋搜尋提示注音（koko28/29）、JIS 缺字（koko29）。

### 已決定不做／已刪除（不要重提）
- 閱星曈傳輸：使用者指示刪除（koko26）。
- 微信讀書：不移植。
- per-book「只改這本書」設定：使用者已不要。
- 書架封面顯示：koko102 無名本來就沒有（僅共用翻譯表）。
- 設定分頁（koko88）、koko86 加濃、所有卡頓修正：放棄/拒絕/延後。
- 小紙充電顯示：暫停，未經使用者提起不重開。
- 無名/小紙日文字典：僅詢問，未經新要求不開始。
- 字串差集看不出版面/間距/刷新速度差異，靠使用者實機回報。

## 7. 重要教訓

1. **Patch 漏 untracked 檔**（koko28 建置失敗兩次的根因，`work-2.0koko28/BUILD-FIX.md`）：工作樹新檔是 untracked 時 `git diff` 不含，CI 乾淨基底套 patch 缺檔編譯失敗且靜默無產物。漏的是 `components/kiiko_locale/ui_locale_hant.inc`、`main/ui/ui_keyboard_zhuyin.inc`、`main/apps/app_transfer_hub.c`、`tools/gen_zh_hant.py`、`tools/zh_hant_koko102.json`。**產 patch 前務必 `git add -N`（或 `git add -A`）所有新檔，並做「乾淨基底 apply 後與工作樹逐檔 diff 一致」檢查。** host syntax-only 會通過（本機檔案存在），只有 CI 暴露。
2. **`ui_tr()` 只轉 DROM 字串，RAM 組字（snprintf）繞過它**——簡體殘留的反覆病灶。format 字串要包 `ui_tr()`，或走 koko13 的 `copy_text` 中央修正。
3. **字型三層**：builtin 原俠正楷＝PIF4 點陣子集＋`builtin.ttf` 輪廓子集（koko25 前漢字僅 635 字，粗黑缺字根因在此、PIF4 不缺）＋點陣補字 `ui-hanzi.bin`（5,950 字，koko29 後 ui-hanzi 維持 koko28 狀態，JIS 只補輪廓）。koko29 後 builtin cmap 2,125 字。解鎖崩壞多因：淺睡關字型檔 handle、解鎖先畫首頁 TF 未恢復、失敗字形不前進造成重疊、STA `poll_media` 擋喚醒恢復（koko21 根因）。不要清 `f_ready`（整串空白/PIN 消失）。
4. **Wi-Fi 自動選擇**：`pick_saved_wifi` 不可覆寫使用者手動選擇；掃不到才切換、掃描失敗不切換（koko27）。`reader_hotspot_ssid()` 只排除閱讀器熱點（`Metalio-`/`kiikorea`），手機熱點不被排除——斷網真因是自動改連最強已存網路＋保護只用一次。
5. **注音候選表不可刪**：注音鍵盤把注音轉無聲調拼音查音節表＋候選字表（約 59 KB）；拼音搜尋/排序表（約 285 KB）已刪，兩者是不同表，勿混。
6. **不連中國伺服器、對時台灣**（使用者 2026-12-14 指示）：新功能端點不得用中國境內伺服器；NTP 用 `time.stdtime.gov.tw` 優先。Pico 端點保留但 SNTP aliyun 已換台灣池。
7. **DC 平衡是 S31 專屬等效實作**：永不用 Pico 盲刷/波形參數於 S31；序列力度不超過既有螢幕修復；koko29 刪螢幕修復設定頁時清屏機械（`epd_clear_checked`/`epd_push_white_checked`）完整保留。
8. **閱讀 UI 系統字型原則**（使用者 2026-12-14）：「希望閱讀介面 除了內文以外 其他都要照著系統字體跑 不要被內文修改文字一起改掉」。同步鈕在閱讀選單最右；章節題頭置中、字級照 102；書內字型/抗鋸齒標籤至少與「閱讀字型」同大；底欄頁碼字級照 102；日文 ruby 直排在右側、橫排在漢字上方置中；讀音開關即時作用不待翻頁。閱讀線 +0 是真置中（逐書漂移，須計算不可寫死），範圍 ±14 雙軸。預設：上下翻頁、手勢照使用者照片（含底部左右上滑＝工具欄）。書架與首頁文字加濃；狀態列時間字級＝電量 %。
9. **介面照 koko102 一模一樣移植**（使用者：「我要做的跟102一樣（請直接查102版本的內容直接移植過去）」）：查 102 實際內容（bin 逆向常數/字串）再移植，不即興。使用者明確要求的新增（如 DC 平衡）是例外。koko102 bin 在 `work-2.0koko12/Metalio-S31-update_rc118-koko102-lockbatt.bin`。
10. OTA notes <384 bytes（§4）；版本字串在 bin 恰出現一次、舊字串不存在；交付前獨立驗證（從建置分支下載、sha 對 SHA256SUMS、app_desc 版本）；離線驗證永不稱為實機測試；使用者實機判定推翻一切離線結論。

## 8. 使用者工作方式

- **批次一次開**（「你能不能都做好我一次開」，2026-12-14）：累積回報、一批修完、一次交付，不要逐版要使用者測試。工作節奏：「我先 po，等我說可以開始改你再改」——先收回報，等 go-ahead 才動工。
- **每批完成後提交交接清單到 kota**（「改好後順便提交 給克勞德的交接清單 跟你改過的東西要讓他知會一聲」）：追加到 `SYNC-UPDATE-2026-12-14.md` §6。
- 報告/NOTES/AUDIT 繁體中文；技術值 verbatim。直接、務實的繁體中文，可帶一點玩笑；技術名詞被問時白話解釋；承認錯誤假設、先稽核再做下一版；大工程先講真實規模；偏離約定修法先取得同意。
- 視覺/格式產出先給預覽或成品讓使用者確認迭代（「先貼給我…我確認」、「貼跟我看成品」），不要只描述。
- 範圍標記精確：「先不做只想詢問看看」是好奇不是專案；「暫停」/「還是算了」結束該線，不要未經提起重提已放棄/暫停項目。
- **交付格式**：小紙 bin＋無名 bin＋兩者 zip＋繁體 NOTES 一起給；附件標籤用完整檔名；每個附件前一句獨立成句、以句號結尾。S31 檔名以 `Metalio-S31-update` 開頭（2.0 例：`Metalio-S31-update_2.0.0-rc118-koko29.bin`）；binary 內部版本字串不變。
- 使用者設定：字號 190%、水波紋、PIN 關、雙擊解鎖兩台皆關、保持淺睡。重點原話：「不要修壞讓我沒辦法順利重開機喔」。
- 驗證標準（每版）：未改重建 byte-identical；patch 重建可重現；大小/分區餘裕；版本字串恰一次；diff 限於範圍；反組譯 ground truth；模擬器執行真實路徑/迴圈＋hook 可達＋state 存活監看；交付檔獨立驗證。

## 9. 待實機確認清單彙總

**已確認 OK**：熱點互傳進度；鎖屏票根「讀」「計」；同步鈕最右；ruby 右側對齊（koko15 照片）；koko25 封面顯示、魔邸/玫瑰的故事字體正常。

**待確認**：
- koko21–23：ruby 位置、直排數字/破折號、鍵盤字大小粗細、文字是否糊、換字型免重開、喚醒電量不閃、多組 WiFi 自動連線、USB/密碼頁版面。
- koko24：DC 平衡正/反向後 16 級灰階對照。
- koko25–27：亦舒/磊/麗濃度（koko26 補字後）、解鎖字體/封面崩壞是否再現（使用者 2026-12-14 14:36 在 koko24 回報再現，koko25 修復待驗）、開機電量沿用、目前閱讀空狀態大字、Wi-Fi 手動優先＋手機熱點 OTA、OTA 啟動速度。
- koko28/29（koko29 剛上架，整批待測）：書架百分比跳頁預覽、初始化內建儲存、清除恢復記錄、搜尋提示注音、刪死碼後各入口消失且不崩（時鐘/設備同步/拼貼/書架樣式/個人資料/設定頁/Z-Library/取得封面/書摘日曆圓環頭像/閱讀統計）、拼音首字母搜尋失效為預期、注音候選正常、JIS 日文輪廓濃度、台灣對時、DC 平衡仍可用、舊設定 NVS 相容（lock_style=2 映射等）。
- 歷史未回報：koko92 tick 測試結果、喚醒「--%」退步最終結論、koko102 鎖屏刷新實機結果、保持淺睡設定確認照片、小紙已裝版本。

---

## 附：關鍵檔案位置

- 本地工作區 `~/workspace/firmware-patch/`：`HANDOFF.md`（共享交接，動版本前先讀）、`SYNC-FOR-CLAUDE.md`、`SYNC-FOR-MUSE.md`、`work-*/`（各版 NOTES/AUDIT/ISSUES）、`work-2.0kokoN/`（2.0 各版 patch＋NOTES）、`work-2.0koko27/GAP-102-vs-koko27.md`、`work-2.0koko28/SPACE-OPTIONS.md`、`work-2.0koko28/BUILD-FIX.md`、`original/`（原版 bin）。
- kota repo：`src2/patches/v2-kokoN.patch`、`src2/BASE.txt`、五份 manifest、`publish/` 觸發檔、`SYNC-UPDATE-2026-12-14.md`、`.github/workflows/build-s31v2.yml`＋`publish-ota.yml`；產物分支 `s31v2-builds`。
- 使用者上傳原俠正楷：`~/workspace/user/files/D04C5FFF-657C-4A0F-BA88-4CDECD56D1F1-原俠正楷.ttf`（14,675,776 B，補字來源）。
