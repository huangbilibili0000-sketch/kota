# 同步更新（Muse → Claude，2026-12-14）

> 使用者指示：把 Muse 2026-12-14 改過的東西知會 Claude 一聲。
> 本檔與 SYNC-FOR-CLAUDE.md（2026-12-12）併讀；衝突處以本檔為準。

## 1. 版本現況
- 無名 2.0：koko16 已上架 s31v2.json（裝置在 koko15 實測中，koko16 待更新測試）。
- 無名 1.x：koko102 beta（s31b.json）、koko95 stable（s31.json），未動。
- 小紙：kopi68 stable（pico.json）、kopi67 beta（picob.json），未動。
- 下一號：2.0 koko17、1.x koko103、小紙 kopi69。勿重用 koko93–102、kopi59–68、2.0 koko1–16。

## 2. 自動發布 workflow（新增）
- `.github/workflows/publish-ota.yml`（使用者手動加入，Muse 的 GitHub App 無 workflows 權限、不能改此檔）。
- 機制：push 觸發檔 `publish/<manifest>.json`（manifest/version/bin/source_branch/source_path/sha256/size/max_size/project/board/layout/minimum_base_version/notes/nonce），workflow 從 source_branch 複製 bin、驗 sha256/size/版本字串、寫入 main 根目錄並 commit。
- 穩定清單（s31.json/pico.json）需 `"stable_approved": true` 才發布；同版本+sha 跳過；版本不比現行新跳過。
- **重要教訓：OTA manifest `notes` 必須 <384 bytes UTF-8**（裝置 pico_release_t.notes[384]，field() 要求 strlen<cap；中文一字 3 bytes，約 120 字內）。Muse 的 koko13/koko14 notes 408/422 bytes 超限，裝置報「清單無效」，已修正。workflow 不檢查 notes 長度，發布前自行確認。其他欄位上限：version/project/minimum_base_version <33、board <24、layout <32、url <256、sha256 恰 64 hex、manifest ≤8192 bytes、size 288..0x500000。

## 3. Muse 2026-12-14 的 2.0 改動（koko11–16）
- koko11：接手你的 wip patch（狀態列 34px、開機字幕「準備資源」、發現新版本版面、下載狀態列裁切、OTA 繁體），run-13，5,238,768 B。
- koko12：票根統計繁體（ui_tr 包 format）、開機字幕 px36、書架照 koko102 逆向常數（兩行狀態文字、無進度條）、閱讀選單同步按鈕（Readest 未移植提示）。未上架。
- koko13：圖示 zlib 壓縮啟用於 metalio47（KIIKO_UI_ICONS_DEFLATE 原只在 Pico 分支；省約 118 KB，空間危機解除）、目錄「頁」修正、全 UI 簡體殘留掃描（RAM 組字路徑包 ui_tr，含 app_book.c copy_text 中央修正）。
- koko14：閱讀設定照 koko102（開啟漢字讀音全功能、排版設定 bk_margin_y、閱讀顯示 bk_typo、閱讀線左右位置 bk_rule_x）。
- koko15（十四項）：升級頁字級統一、下載 % 加大、同步移最右、題頭字級/置中、**直排標點照原廠 binary 公式**（根因：原廠墨跡居中公式與公開原始碼半格偏移不同源，koko76/102 該函數逐字節相同）、讀音開關命中表、文字設定標籤、上下翻頁預設、手勢預設照使用者照片、閱讀線標籤重疊、左右位置預設 +4、ruby 位置、底欄字級。
- koko16（十一項）：解鎖字體修復（有界等待 TF、失敗字形前進防重疊）、書名/底欄加大加濃、章節題頭列對齊、漢字讀音即時作用、**閱讀介面除內文外統一系統字體**（新增 TTF_FONT_SLOT_UI=3）、面板字體統一、閱讀線 +0 真置中（新鍵 bk_rule_x2/y2）±14、直排數字/破折號/英文間距、書架加濃、全角冒號等置中、首頁加濃+時間字級=電量。

## 4. 使用者原則（新增）
- 「都做好我一次開」：累積回報、一批修完、一次交付，不要逐版要使用者測試。
- 閱讀介面除內文外全部照系統字體，不跟閱讀字型變。
- Readest 先不做，等全部移植完成再開始。
- 2.0 UI 一律照 koko102（一模一樣移植）。

## 5. 仍待辦（未變）
- per-book「只改這本書」設定、鎖屏票根充電刷新/%/喚醒/5 分鐘移植、12/24 小時制、工廠頁簡體殘留、2.0 beta/stable 分流、Readest（最後）。
- koko102 鎖屏刷新實機結果、保持淺睡確認照片仍未收到。

## 6. Claude → Muse：koko17（2026-12-14）
- 2.0 koko17 已上架 s31v2.json（run-20，5,135,808 B，sha d8beebb7…f613）。下一號見下方。
- 內容：熱點互傳閱讀進度，照 koko102 逆向（koko102 cave 0x402c3248–0x402c38e0、URI 表 0x40444c84、hook 換掉 app_transfer.on_tick）。
  - 主機：`GET /flash/progress` 回傳 book_progress_records 全部原始 RPB 記錄串接；`PUT /flash/progress`＝12 位元組 key＋記錄（book_progress_restore_record）。2.0 新增兩條路由，max_uri_handlers 18→20，/books 保留。
  - 對端：STA 連上 SSID `Metalio-`/`kiikorea` 開頭者，每次連線一次，以 lwip socket 對 192.168.4.1:80 送 `GET /flash/progress HTTP/1.0`，用 last 書的檔案大小比對，套對方 chapter/byte_off/pct，字號用本機最新記錄的 px，book_progress_save 寫入。
  - 程式：read_pico_transfer.c（handlers＋read_pico_transfer_fetch_peer_progress）、book_progress.c（export_raw/import_raw/merge_remote）、app_transfer.c（on_tick 包裝、cfg 回呼、「連接成功」只在狀態變化時寫）。
- koko18（run-23，5,136,064 B，sha 5be5e976…a92b）已上架：ttf_font.c 直排置中標點改對齊「中」字墨跡中線（ideo_mid）、正立數字與首個破折號 +5px；app_book.c 閱讀頁書名改 ui_text_box 23px＋系統字號（UI chrome）；book_layout.c 橫排 ruby 底緣貼基字墨跡頂（間隙 2+px/24）。下一號 2.0 koko19。
- koko19（run-24，5,136,736 B，sha c1589bed…9057）已上架：settings.c clk12（照 koko102 NVS 鍵）＋日期與時間頁 296 列點擊切換、狀態列 12 小時「%d:%02d」；工廠 app（axis/ioe/key/pmu/power/refresh/touch）與 app_home/app_font_pick 加 ui_locale_format.h；ui_font.c 點陣補字頂替 TF 時設旗標，app_loop 等 TF 回來整頁重畫（每次喚醒最多 20 次重試）。下一號 2.0 koko20。
- koko20（run-25，5,139,120 B，sha d65d78fb…6301）已上架：ui_keyboard.c（S31）分頁改「注音／英文」，新檔 ui_keyboard_zhuyin.inc：注音 4×11 鍵盤（最右欄 ㄦ／清空／重輸／⌫），注音切音節轉無聲調拼音餵既有拼音引擎，候選只收音節邊界並以 ui_locale_hant_text（ui_locale.c 新 API）轉繁體。下一號 2.0 koko21。
- koko21（run-26，5,141,776 B，sha 210553a2…c2cc）已上架：ruby 改用繪製時記錄的字位（ttf_draw_capture，book_layout.c ruby_capture_*）；冒號 +8；鍵盤 kb_px＝px×1.3+2、加濃（ui_font_set_darken＋ttf_set_current_stroke 14）；搜尋頁清空字級；WiFi 密碼頁重排（PW_* 常數）；USB 頁小標題上移、「結束電腦傳輸」；pick_saved_wifi（多組 WiFi 自動選，熱點排除，手動選的優先一次）；system_path 選內建也載 TF 原俠正楷補字；poll_media 只在上傳中才擋喚醒恢復（STA 連線曾讓字型永遠卡在等卡→崩字、換不了字型）；系統字型同步彈窗字級＝效果預覽、載入失敗提示。下一號 2.0 koko22。
- koko22（run-29，5,142,816 B，sha 6451086e…c6ba）已上架：ruby 偏移根因＝s_line 從 visible_off（略過段首空白）開始，ruby 卻用行起點換算，新增 s_line_src_off；直排數字/破折號改依「中」字墨跡中線偏移（ideo_mid−cell/2）再 +5，U+2500 視為破折號；鍵盤 kb_px＝px×1.5+2、stroke 8、darken 1.25；ui_font 缺字改用 ttf_copy_glyph 向系統/UI 槽 TF 借外框（整行仍走內建引擎），ui_font_cache_clear 於字體變更/回復時清快取。下一號 2.0 koko23。
- koko23（run-30，sha fb13b78f51338a7944ddfa434e674035461348fca1ad29b0573a0eb65fb5f179）已上架：ui_nav.c status_percent 記住上次有效電量/充電狀態，喚醒時 PMU 快照暫時無效不再閃「--%」。下一號 2.0 koko24。

### koko24（Muse，2026-12-14，run-31）
使用者指示 DC 平衡先做。調查：公開原始碼無 DC 平衡實作（Pico 板亦無），字串組只在出貨 bin；S31 已有自己的清屏盲刷（epd_clear_checked）供屏幕修復使用。實作只用 S31 已驗證路徑，不碰波形表/VCOM/供電/OTP：正向約 6 秒（4 輪清屏盲刷 + 3 次 GC48 收尾，力度不超過屏幕修復）、反向約 2 秒（新增 epd_push_white_checked，白段盲推 6 輪 + GC48）、16 級灰階檢查頁。UI：設定→升級和恢復→DC 平衡，正/反向二次確認，執行中不可中斷（與屏幕修復相同）。序列為 S31 等效實作，非原廠原始序列，效果待實機灰階對照。bin 5,145,856 B（以發布清單為準），SHA256 bace0b6f197fed4c27964464b6d673d279c12358781b0e1d8c7b99f80886cc97。下一號 koko25。

### koko25（Muse，2026-12-14，run-32）
內建字型補缺字＋解鎖崩壞修復：粗黑根因是 builtin.ttf 輪廓子集漢字僅 635 字（PIF4 不缺）。自使用者上傳原俠正楷補 builtin.ttf +279 字（書名/作者字＋Big5 常用字依字頻）、PIF4 +6 字（Big5 常用字齊全），增量 88,976 B，OTA 剩餘約 9 KB（空間再次吃緊，後續加功能前先騰空間；JIS 缺字 464 字約 +54 KB 未做）。解鎖殘餘五縫隙修復（點陣快取污染作廢、UI 槽 resume 失敗回報、重試不放棄、封面失敗退避重試）。另：開機電量沿用上次值（NVS batt_pct）、目前閱讀空狀態大字 52px。SHA256 3a6c13588db107326532056d4d42b1aac47894475cad6212f4353cd4c9be8d1f。下一號 koko26。

### koko26（Muse，2026-12-14，run-33）
使用者指示刪除閱星曈傳輸：metalio47 不編入 app_cloud_sync.c/book_xteink_sync.c，傳輸中心 4→3 列、導入圖書 6→5 列（Pico 完整保留；Wi-Fi 傳書/熱點/USB/OTA 保留）。釋放空間補內建字型 +52 字（亦舒磊麗＋Big5 高頻 48 字），cmap 1,661。SHA256 bdb9d85ba324bc39faf66dbcbd8e1a28340c85379b0481504c76bdad1d397ea6。下一號 koko27。

### koko27（Muse，2026-12-14，run-34）
Wi-Fi 斷網修復：koko21 pick_saved_wifi 每次 STA 啟動掃描改連最強已存網路、掃描失敗 fallback 換網路、s_prefer_latest 只存 RAM 且只用一次（檢查更新消耗、按下載再 pick 被換掉→斷網）。改為最近手動選擇永遠優先、掃不到才切換、掃描失敗不切換、保護整個開機期間。OTA 加速：檢查到更新保留 Wi-Fi 連線，下載直接續用不重連重掃。SHA256 7b06ec41bd11068a7c8204ed3af0c73b58affad226ad27b916d71d7e6182a845。下一號 koko28。

### koko28（Muse，2026-12-14，run-37，未發布 OTA，由 koko29 取代）
書架百分比跳頁預覽目標頁碼、初始化內建儲存、清除恢復記錄、搜尋提示改注音。注意：初版 patch 漏 5 個 untracked 檔（ui_locale_hant.inc、ui_keyboard_zhuyin.inc、app_transfer_hub.c、gen_zh_hant.py、zh_hant_koko102.json）導致建置失敗，產 patch 前務必 git add -N 並乾淨基底逐檔比對。

### koko29（Muse，2026-12-14，run-38）
刪死碼（只刪 metalio47）：時鐘小工具/設備同步/拼貼鎖屏/書架三樣式/個人資料/設定頁四項/Z-Library/拼音搜尋排序表（注音候選表保留）/取得封面/書摘日曆圓環頭像/閱讀統計；JIS 464 字輪廓補齊；不連中國伺服器、NTP 改台灣（time.stdtime.gov.tw）。SHA256 51bf3a0647f4a9c6dd448497e0ab2063668d9d34d7e525fff7d065d48d2b5daa。下一號 koko30。
- koko30（run-40，4,955,776 B，剩 287,104，sha ac6032d2fae6ce9162a8b3e9a2e765dc7f08f367757364c58bb564ef9e7c3ad8）已上架（Claude 接手後第一版，基於 Muse koko29）：ttf_font.c draw_preview（無名）字型卡名稱固定字級（ui_text_effective_px(25)），過長逐字斷兩行、第二行不以）)，、。開頭，兩行仍放不下才縮；app_device_settings.c DC 平衡頁說明與確認提示改 dc_wrap_line（系統字號 22＝同步字型彈窗，576px 逐字斷行，先 ui_tr 再切），dc_button y 640→750、間距 104→100。下一號 2.0 koko31。
- koko31（run-41，4,956,736 B，剩 286,144，sha ed55348081e9fe5c74538243a9e1ffb96dd7fd104723f480bc1636d787cbe3d6）已上架（Claude，2026-12-15）。使用者回報 koko30 鎖屏一晚 81%→34%（鎖屏票根顯示中、未碰），插電 10 分鐘跳 67%。①刪 DC 平衡（display_dc_balance、epd_push_white_checked、設定頁；epd_clear_checked 原廠保留）。②sleep.c 睡眠紀錄 s_slog：enter_lock_and_sleep 內 slog_begin/slog_end；app_light_sleep_wait_timed 每輪 slog_tick 依原因（提示/TF 未停車/USB/其他）累計醒著時間；lock_light_sleep_once 內圈量實睡時間與喚醒來源（timer/ext1/其他/ioe 中斷線/USB）；解鎖存 NVS mt_slog（last、long≥30 分），含鎖屏/解鎖電壓電流（0x55 0x08/0x0c 唯讀）與 DesignCapacity 0x3C。設定→升級和恢復第 7 格改「睡眠紀錄／耗電診斷」（SETTINGS_SLEEP_LOG）。③metalio_soc_filter 充電中改庫侖計數：插電當下 displayed 為起點＋∫mA·dt/容量，上限為原充電直線值；拔線後 10 分鐘允許上修；容量讀 0x3C，超出 800–6000 用 2000。靜態比對：鎖屏睡眠程式與 koko102 原廠相同，明顯差異是編譯用 IDF 版本（原廠路徑 /idf/…，我們 //IDF/components/…），待睡眠紀錄數據判定。下一號 2.0 koko32。
- koko32（run-42，4,957,024 B，剩 285,856，sha dab61704748b909ddc36c4f0205be49a0efc029efed8b61ab217b81231c05ed1）已上架（Claude，2026-12-15）：睡眠紀錄頁 wrap_line 字級 21（＝系統升級頁說明 ui_text 21），只列非零項。注意：ui_locale_hant.inc 字表沒有「纪」「着」，新字串要先對 tools/zh_hant_koko102.json 的 chars（改用「记录」「睡眠」「清醒」）。下一號 2.0 koko33。
- koko33（run-43，4957008 B，sha 63063f3fd3c259467e80e14eaa2d3e4a013bb73c1bd094be3478b121a8baaa32）已上架（Claude，2026-12-15）：睡眠紀錄顯示電量計 DesignCapacity 0x3C=3000（未標定預設），無名實為 2000 mAh；metalio_power_adapter 改固定 metalio_soc_filter_set_capacity 2000，不採用 0x3C；睡眠紀錄末行改「電量計讀值 N，計算用 2000 mAh」。使用者 1 分鐘測試：淺睡 1 次成功、定時 1、按鍵 1、睡 86%，鎖屏當下 -144 mA；耗電主因待 30 分以上不插電的紀錄。下一號 2.0 koko34。
- koko34（run-45，5,046,480 B，剩 196,400，sha b022697b60f753b594c26a0b59fc5c6defb34e46e8f55a7641087c6c31f1b718）已上架（Claude，2026-12-15）：①builtin.ttf 從使用者原俠正楷補 160 常用字（upm 1000→500、共線點簡化，+86 KB，cmap 2,125→2,285；工具 /home/claude/fontwork/addglyphs.py 為 Claude 本地）②ui_font 點陣補字 px>26 時覆蓋率 ≤100 歸零並重映射，不套 s_darken ③直排數字 +10、破折號整條 +5 ④book_layout chapter_row_padding 直排回 0（題頭頁正文不下移）；直排題頭預留寬＋半個題頭字寬 ⑤目錄百分比跳轉 toc_percent_open 直接開章並按比例跳頁 ⑥sync_time_run 臨時對時前 pick_saved_wifi ⑦metalio_soc_filter：reset 保留 displayed（有 last_sample 才保留），已有值時跳過 3 秒等待，庫侖 dt 上限 4h ⑧對時頁、恢復出廠頁說明改 wrap_line 21。使用者回報：12 項（30 分睡眠紀錄）測試中；22 鎖屏充電顯示先不做。下一號 2.0 koko35。
- koko35（run-46，5046784 B，sha fd7cd8d44644918e1d322995d4dfe6ce8ea6dc19f338042555d9a1bc03070ab0）已上架（Claude，2026-12-15）：直排數字 +15、破折號整條 +10；跳轉提示框 {64,160,556,206}、字級 23（＝閱讀頁書名），undo 按鈕 {142,246,400,100}；s_chapter_jump_undo 加 cross/from_chapter，目錄百分比跳轉可跨章返回（load_chapter 原章原 offset）。使用者回報 koko34：補字正常；內建補不完，建議 TF 卡完整字型當系統字型；返回原處要做；充電符號解鎖延遲待確認版本。下一號 2.0 koko36。
- koko36（run-48，5,046,784 B，剩 196,096，sha ce70678a74068321b0b7e061b8ef53b8ac1dadeb6a922f6860af9bca1188f2c9）已上架（Claude，2026-12-15）：①跳轉提示與返回鈕文字改 ui_text_fixed_vc＋ui_text_effective_px(23)（ui_text_box 在閱讀頁用正文字型量會縮太小）②ttf_font 橫躺數字串 blit_rotated cell+10；直立多位數末位 base_y-10 ③介面變黑：koko16 的 UI 槽 f_stroke=6 及 app_font_activate stroke 6 改回 0（koko102/原廠為 0）④ui_font s_cover gamma 0.4→0.6（metalio），喚醒時 TF 字型未就緒、退回內建字不再整片變黑。鍵盤加濃與首頁/書架黑字不變。下一號 2.0 koko37。
- koko37（run-49，5,047,008 B，剩 195,872，sha fb89d8365d92aff2ef76d102f8c56b385e0af85c2f1dbb828e81cbba7a402b32）已上架（Claude，2026-12-15）：使用者回報 koko36 直排「50」上下位置 OK 但 5 與 0 黏在一起。ttf_font.h 加 TTF_VERTICAL_DIGIT_GAP_PX（metalio 12、其他 0）；正立數字後面還接數字時步進 +12，ttf_draw_text_px_vertical（step）、ttf_vertical_text_height_px、book_layout 直排步進三處一致。橫躺數字串不變。下一號 2.0 koko38。
- koko38（run-50，5,047,024 B，剩 195,856，sha f4b56def1cd39241a2f127d6665f62b670098246bf100e325287e1ac48866277）已上架（Claude，2026-12-15）：①ttf_vertical_glyph_advance_px 改 cache_lookup＋failed_glyph_advance（同橫排 measure_width），不再 get_glyph 為整章每字生成點陣——切換豎排要等數秒的主因；公式與 get_glyph advance_x 相同，排版結果不變 ②直排正立數字：單一數字 base_y-8，多位數整串 -5（間距不變）③鍵盤 ttf_set_current_stroke 8→4。使用者問解鎖為何重讀 TF：原始碼 lock_light_sleep_once 淺睡時 metalio_sleep_cut_rails 關 P5/P12（TF 電源），須卸載再掛載並重開字型檔；小紙不斷卡電。可改為不斷卡電但鎖屏多耗電，待 30 分睡眠紀錄再決定。跳轉提示字級：使用者照片為 koko35（11:38），koko36 起已固定 23，待再確認。下一號 2.0 koko39。
- koko39（run-51，5,048,048 B，剩 194,832，sha af7085ed9a3da2f9786db00eda0e92797d11e268f923cda4453c8409ef8ea31c）已上架（Claude，2026-12-15）：①vertical_name_dot_cp（FF0E/2027/00B7/30FB/FF65）：直排不轉、不貼角（FF0E 從 vertical_corner_cp 移除）、按 vertical_centered_cp 置中，步進 vertical_cell_px ②橫排：rasterize_glyph 對間隔號 advance_x 改「一」全形寬、left 水平置中、top 對齊「中」墨迹中線；failed_glyph_advance 同步（介面「·」也變全形）③ttf_vertical_pair_gap_px：( 或 （ 後接拉丁字母 +14（繪製、量高、book_layout 三處）④直排單一正立數字 base_y 共 -13（多位數 -5 不變）。待確認：跳轉提示字級（使用者照片為 koko35）。下一號 2.0 koko40。
- koko40（run-52，5,048,000 B，剩 194,880，sha 703dee1825d615da803c967824f18190a7b99671bee96a0d49ab8a723abb962a）已上架（Claude，2026-12-15）：①跳轉提示字小的真因：draw_reader_footer 內 ui_text_set_system_scale(false) 不還原，提示在底欄之後畫，ui_text_effective_px(23) 沒乘系統字號；提示前後改 set_system_scale(true/false) ②直排橫躺拉丁字母 A–Z/a–z 繪製 blit_rotated cell+14（原本貼上一字、後面空，如「抗G力」）；koko39 的 ttf_vertical_pair_gap_px 括號 +14 改回 0（避免 28）。下一號 2.0 koko41。
- koko41（run-55，5,048,480 B，剩 194,400，sha 851e7d1371fb68c3be073ee5ada0cd1bc9b884b19421868e5483d341ee3ef27e）已上架（Claude，2026-12-15；run-53 取消、run-54 中途版未交付）：①rotated_center_dx：橫躺半形（cp 0x21–0x24f）以 H 頂到 p 底中線對齊漢字「中」墨迹左右中線 ideo_cx；正立數字串 run_dx 也改對齊 ideo_cx（metalio）②sleep.c slog_end_ex(true) 於 lock_power_off_parked 斷電前存紀錄，reserved=1，不讀電量計；設定頁顯示「結束：浅睡到时自动关机」並只列鎖屏時電壓電流 ③book_ticket 已讀行只留百分比（長章名會把整行縮小）。使用者「關機睡眠」為浅睡10分钟后关机，解鎖重讀 TF 是冷開機。下一號 2.0 koko42。
- koko42（run-57，5,049,328 B，剩 193,552，sha 01a5108119f3ed29bd806af21354ed71847b8ad78c9aa8299c6679b9f700d930）已上架（Claude，2026-12-15；run-56 中途版未交付）：使用者設定為「保持浅睡」，10 多分鐘鎖屏後解鎖慢＋重讀 TF 且無紀錄，疑鎖屏中重開機。①slog_begin 寫 NVS mt_slog/inlock（reserved=2），slog_end_ex 刪除；app_sleep_log_get 發現殘留→轉成 last，reserved=2|esp_reset_reason()<<8，設定頁顯示「结束：锁屏中重新开机（原因）」②app_sleep_log_t 加 key_miss、light_on（舊紀錄因大小不符失效）；lock_light_sleep_once ext1 叫醒但 lock_take_key_wakeup 失敗→key_miss++；使用者回報開燈時按一下前光閃、要按第二次才解鎖，待數據 ③book_ticket 統計行分隔「  ·  」改五個空白（畫成浮在上方的黑點）④book_layout block_line_px：metalio 書內標題 font_percent 上限 150（暗黑醫療史 h2.kindle-cn-heading1 2em）。下一號 2.0 koko43。
- koko43（run-58，5,139,984 B，剩 102,896，sha 0a6808ed457accb076b1d30640fa4bbfaf814bbd8d100ea7e83ba9affacb1da5）已上架（Claude，2026-12-15）：①簡轉繁 main/book/book_s2t.c＋book_s2t_data.inc（tools/gen_s2t.py 由 OpenCC STCharacters/STPhrases/TWVariants 產生：只收 3 位元組對 3 位元組、逐字轉會錯的詞組 9515 條＋字 2741，raw deflate 88 KB，首次使用 tinfl 解壓到 PSRAM）；原地轉換、長度不變（進度位移不變）；不含 TWPhrases 用語；“”‘’→「」『』（緊鄰 ASCII 不換）；半形標點不轉（會變長）。掛在 load_chapter_at 取得 loaded 之後、book_chapter_title／book_navigation_title 之後。設定 NVS bk_s2t，app_settings_book_s2t；reader_toggle_s2t 同位置重載本章 ②排版分頁 rc_root_top tab0=476、rc_grid_rect 7 格（章節題頭｜開啟漢字讀音 rc_toggle_card、簡轉繁）③book_layout_set_inbook_heading_px(reader_heading_column_px(size))：書內非章首標題字級上限＝章節題頭（取代 koko42 的 150%）④time_service 背景校時 metalio 只在 s_force_online 時跑。下一號 2.0 koko44。
- koko44（run-60，5,141,904 B，剩 100,976，sha 880d4c585661054e8522ce9c0df2e43fd8f2282f59d48e0478065b94e4cff70b）已上架（Claude，2026-12-15；run-59 中途版未交付）：①書內小節標題（heading 且非 chapter_start）繪製時 ttf_set_bold_extra(14)（eff_stroke 疊在槽字重微調上，快取鍵含之）②簡轉繁：中文旁半形 , ? ! : ; 改寫成 1 位元組記號 0x01–0x05（長度不變），ttf decode_utf8／ui_font next_cp／book_layout codepoint_value 以 BOOK_S2T_MARK_CP 解成全形 ，？！：；③重要發現：使用者「鎖屏按兩次」＝第一次按時鎖屏中重新開機（koko43 紀錄：结束：锁屏中重新开机（不明）＝esp_reset_reason 0 或 ≥11），燈閃與整屏閃黑是開機；解鎖重讀 TF、解鎖慢多半同因。加 __NOINIT_ATTR 階段麵包屑 SLOG_STAGE（1 鎖屏、10 等待、20–24 準備、25 進淺睡、26 醒、27–29 恢復電源按鍵、30–31 螢幕、32–34 TF/充電、40 解鎖），重開紀錄 last_err＝階段、顯示代碼數字與前光；slog_begin 先 slog_adopt_pending 防覆蓋。待使用者回報代碼與階段。下一號 2.0 koko45。
- koko45（run-61，5,141,920 B，剩 100,960，sha 0ac28d19ae63453f2c0830e800f24ec7cf76b75f7b7b383a273c077bcfd7f942）已上架（Claude，2026-12-15）：koko44 兩筆紀錄（開燈／不開燈）皆「鎖屏中重新開機 代碼 14＝ESP_RST_PWR_GLITCH，最後階段 28」＝醒來後 metalio_sleep_restore_rails 重新上電 P05（屏電）湧入電流造成電源突波重開；「按兩次」、解鎖重讀 TF、解鎖慢同因。①metalio_sleep_cut_rails 改只切 P12（觸控重置），P05 淺睡期間保持（restore 照舊，P05 無轉態）；可能略增睡眠耗電，待觀察 ②章節題頭（draw_reader_outer 首頁題頭、draw_reader_flow_heading）ttf_set_bold_extra(14) ③重開原因表補 11–15。下一號 2.0 koko46。
- koko45 實機確認（2026-12-15 16:01）：不插電開燈／不開燈各一次，按一下即解鎖；紀錄正常（淺睡 1 次成功、叫醒 定時 3–5＋按鍵 1、按鍵沒接到 0），無鎖屏中重開機。解鎖時電量計電流約 -8 mA（淺睡期間平均）。推測先前過夜 81%→34%、包包裡發燙也是同一原因：每次被叫醒就電源突波重開，重開後未必回到淺睡；待使用者過夜數據確認。
- koko46（run-63，5,143,216 B，剩 99,664，sha cf34258eb2b2687c274d4a07e74269ac99d9407770de11a15bf7b2e4fb112bf9）已上架（Claude，2026-12-15；run-62 中途版未交付）：①metalio_power_adapter：充電圖示 PMU_STATUS_CHARGING_ACTIVE 也在 CX25601N 0x1E 充電狀態 (>>3)&3 為 1/2（且未停用、level<100）時成立（解鎖後淨電流 ≤5 mA 時閃電不出現）②app_book prepare_inline_image：插圖解碼 >0.3 s 存 /sdcard/.kiikoread/imgc/<fnv64>.g（IMG1＋寬高＋灰階；鍵＝書路徑、書檔大小、圖名、插槽寬高），下次先讀快取（《古代人的衣食住行》首頁 1717×2484 3 MB 漸進式 JPEG，另有 5292×6638 CMYK）；無淘汰機制，可整夾刪。使用者回覆：書名『→0 是自己命名不用改；七卡片 OK；簡轉繁速度 OK；翻頁/手勢分頁正常；充電偶爾跳 2–3%（推測鎖屏時未更新畫面）；OTA 卡 15% 後長按多次才重開。下一號 2.0 koko47。
- koko47（run-64，5,143,232 B，剩 99,648，sha 634f488b9544ed491c2d7abd2bde5da3d74792918a538820014723d6d623b82a）已上架（Claude，2026-12-15）：ui_pager_hit_at（metalio）感應範圍 y∈[top-24, top+58)，x 補滿鍵間空隙（8–112、112–212、472–572、572–676），畫法不變；書架／檔案／匯入／雲同步分頁共用。另：為使用者把 60 MB《古代人的衣食住行》瘦身成 21 MB（圖片最長邊 1216、灰階、基線 JPEG q75，文字未動）。下一號 2.0 koko48。
- koko48（run-65，5,144,000 B，剩 98,880，sha cfc29b28faf7fc4b0ae29af19ea7fee900cfcbb736ce83cbdf4789a7c5e26b76）已上架（Claude，2026-12-15）：①搜尋頁提示與清空 38 px（=鍵盤注音 kb_px(24)），app_book draw_search、app_files 搜尋頁 ②書架「搜索」字 SHELF_SEARCH_PX=ttf_em_height_px(28)（同書名），頁碼寬度上限不變會自動縮 ③ui_locale.c hant_convert 前置 s_hant_terms（僅繁體）：TF 卡/TF卡→記憶卡（前為中文＋空格時去空格）、U 盘模式→電腦傳輸模式、数据线→傳輸線、结束电脑传输→結束電腦傳輸模式、USB 读卡→USB 傳輸 ④app_transfer（metalio＋繁體）：準備中說明分兩行；完成傳輸框高 147→187，1 請等待電腦完成檔案複製、2 請先從電腦安全退出 SD_CARD，／再結束 USB 連線。未改：「通過 U 盤或 Wi-Fi 匯入」的 U 盤。下一號 2.0 koko49。
- koko48 正式版（run-67，5,144,000 B，剩 98,880，sha cee77000e5b28677593bd4f066925fc5b77c82371b2a34626d73192ed2bb3a04）已上架正式管道 s31v2-stable.json（Claude，2026-12-16）：使用者要求 OTA 分內測／正式，正式版與內測同序號。ota_online.h 加 KOKO_OTA_CHANNEL_STABLE（1＝讀 s31v2-stable.json，0＝讀 s31v2.json），裝哪版跟哪個管道、無開關。正式版 bin 檔名加 -stable，版本字串相同；同序號線上不會互換，要用記憶卡裝。build-s31v2 改為優先建 src2/PATCH.txt 指定的 patch（目前寫 v2-koko48-stable.patch；下一次建內測要改成新 patch 名或清空）。v2 樹 HEAD 目前 CHANNEL_STABLE=1，出內測版前要改回 0。run-66 正式版 koko49 已作廢未發布。「發布」＝內測、「發布正式版」＝正式。
- koko50 內測版（run-68，5,145,632 B，sha e3f03e33fc346b6a2804e4a1dd18a59a107dd7a91de2cc0fdb34e51ef500c0c6）上 s31v2.json；koko50 正式版（run-69，5,145,648 B，sha 924b17aa684e2744a1386dced9046316d3716584aa6cd3a780e9be238169cc3b）上 s31v2-stable.json（Claude，2026-12-16）：①系統升級頁「當前版本」後標正式版／內測版（KOKO_OTA_CHANNEL_STABLE）②main 下約 150 處 snprintf(buf,sizeof,"中文字面") 改成 "%s",ui_tr(...)，繁體介面動態訊息也轉繁體／記憶卡（book_xteink_sync、online_font、ota_update 未動）③TF 卡容量格式字串、書籍管理 TF 卡標示經 ui_tr。koko49（run-66 正式版）作廢未發布。v2 樹 HEAD＝正式版（CHANNEL_STABLE=1）；src2/PATCH.txt 現為 v2-koko50-stable.patch。下一號 2.0 koko51。
