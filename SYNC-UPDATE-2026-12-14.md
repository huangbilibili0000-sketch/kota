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
- koko51 內測版（run-70，5,149,648 B，剩 93,232，sha a5c5a7285787dadbb460a6af2233083e8309ce1ef8a973fdb6be562acddffa8f）上 s31v2.json（Muse，2026-12-17；正式版維持 koko50 未動）：①閱讀工具列同步鈕接小紙 kopi17/18 熱點進度互傳（先即時存當前頁、最近網路是對方熱點先直連、找不到開自己熱點等 120 秒、鎖屏前自動停）；進度存頁面中段 offset；傳輸頁/網路頁舊路徑先 flush；kopi18 連線修正在無名端同修（disconnect 等 800ms、ESP_ERR_WIFI_CONN 不燒嘗試、遲到 GOT_IP 收下、8 次/45 秒、keep_reader_hotspot 不掃描換網、同步後還原手動網路、熱點名額 4）；提示膠囊書名大小白底黑框。②閱讀票根透明版：鎖屏樣式四項照小紙（桌布/票根透明/票根書封/透明 PNG），新值 4、舊值 0/1/3 不變（目前選票根者升級仍書封版），票外複製 back_fb 保留當前頁走 update_display_image_gray 不先擦白，冷啟動票外白底。src2/PATCH.txt 現為 v2-koko51.patch（CHANNEL_STABLE=0）。下一號 2.0 koko52。
- koko52 內測版（run-72，5,152,880 B，剩 90,000，sha 0fcfab7143b4ddc2e6c8e6a071b9eee30441b6ba6fa2c34047a6b2e00198b6d0）上 s31v2.json（Muse，2026-12-17；正式版維持 koko50 未動；舊 patch run-71 bin 未發布、同號重建）：①同步第一次強迫重開後字體無效/封面空白證明是 recovery 整次開機封資產（非重讀卡），異常重開 alone 不再進 recovery（starting/opening 仍進）；同步麵包屑＋reset reason 顯示設定→睡眠記錄下方；套用跳頁移到關 WiFi/釋放 buf 後、heap 守門、disconnect_settling 不跨 session。同步重開確切階段未證明。②鎖屏喚醒階段30 panic（ESP_RST_PANIC）：與 koko45 階段28 PWR_GLITCH 不同機制，koko45 修法（只切 P12 保 P05）未動；epd_lcd_init 失敗原直接 abort，改回傳錯誤＋部分釋放＋冪等＋deinit 先停幀，階段30 清字形快取重試 3 次不崩潰。③解鎖重讀記憶卡是既有設計（入鎖 unmount＋SD 腳停放、解鎖 remount），非 koko51 退步（koko45→51 睡眠/SD/LCD 路徑零改動，sleep.c 只加票根分支）；按鍵確認無 PIN 提前並行恢復、同卡重掛跳過建目錄、字型驗證失敗完整重載；睡眠記錄加「上次喚醒」一行（LCD 結果/嘗試/heap/記憶卡恢復 ms）。src2/PATCH.txt 現為 v2-koko52.patch（CHANNEL_STABLE=0）。下一號 2.0 koko53。
- koko53 內測版（run-73，5,153,200 B，剩 89,680，sha d035902eb916bcc216735e38c810ba528eec557656e51fb912dc65e8bc0fa4f9）上 s31v2.json（Muse，2026-12-17；正式版維持 koko50 未動）：睡眠記錄改名「本機檢測」（設定列表＋頁面標題兩處，原始字串本机检测經 ui_tr 轉繁，en 補 Device diagnostics，與小紙 kopi20 同步）；該頁接入設定捲動慣例可往下滑（原專屬手勢 handler 擋非 tap 且不在捲動清單，koko52 新增上次同步/上次喚醒行後溢出切尾行），只畫完整落在可視區內的行、字級不縮、捲到底尾行完整可見。koko52 實機：票根 ok、上次同步正常結束有記錄；按一下解鎖/解鎖等讀卡/字體維持/多次鎖屏不崩/同步雙向仍待驗。src2/PATCH.txt 現為 v2-koko53.patch（CHANNEL_STABLE=0）。下一號 2.0 koko54。
- koko54 內測版（run-74，5,153,376 B，剩 89,504，sha 540dd7310e9a487fc6bff323a0bb6ba5ff4968944bb9f9c4af9d8d90c90545ab）上 s31v2.json（Muse，2026-12-17；正式版維持 koko50 未動）：使用者實機回報 koko53 鎖屏都閃很大力（影片：書封票根封面區先變黑塊）。查證書封票根鎖屏是兩趟 GC16 全刷（update_display_white 預擦白＋update_display_full），koko50 同路徑、非 koko51–53 退步，黑塊是全刷波形中段深色像素先飽和。修法：書封票根去預擦白、整圖拼好單趟 GC16 差分；透明票根（style 4）原借透明 PNG 出口三輪盲刷＋48 相，改單趟 GC16。票面純白細線陰影、保持淺睡/5 分鐘刷新/解鎖路徑不動，未抄小紙波形。單趟後票面殘影實機待驗。koko53 實機：本機檢測改名/捲動/票根 ok、最近鎖屏 16 分睡眠 98% 無崩；按一下解鎖/解鎖等讀卡/字體維持/同步雙向仍待驗。src2/PATCH.txt 現為 v2-koko54.patch（CHANNEL_STABLE=0）。下一號 2.0 koko55。
- koko55 內測版（run-75，5,153,920 B，剩 88,960，sha b08b506e7c7c239fb5f77fa2fbb0f9522fdc84bd93c3fa18eeefecbf57ba2b97）上 s31v2.json（Muse，2026-12-17；正式版維持 koko50 未動，使用者改先內測）：使用者實機 koko54 全過（書封/透明票根閃一次、票面 ok、兩票根按一下解鎖、透明票外原頁、同步雙向沒問題、鎖屏 28 分睡眠 99% 無崩），但快充鎖屏 95% 停一小時、打開後 95→100 連續追格。查證鎖屏迴圈不取樣電量、% 凍結，庫侖估算不推進；清醒高電壓誤判滿電以 1%/30 秒追趕；cc 小數被電流下陷清零。修法：鎖屏維護每 5 分鐘回外層取樣（不重繪票根）、下陷保留 cc 小數補計、滿電加收尾電流 ≤60mA 持續 30 秒、本機檢測加充電診斷行（電壓/淨電流/ICHG/狀態）。充電參數未動（快充 1500mA），未抄小紙參數。實機待驗。src2/PATCH.txt 現為 v2-koko55.patch（CHANNEL_STABLE=0）。下一號 2.0 koko56。
- koko55 正式版（run-76，5,153,936 B，剩 88,944，sha 3e94f05e73f8e016207c357eff1276761f54ade0077dd21565902a41fa336d8f）上 s31v2-stable.json（Muse，2026-12-17；使用者「發布正式版」；同號分渠道，與內測 run-75 只差 KOKO_OTA_CHANNEL_STABLE=1 與 -stable 檔名，patch v2-koko55-stable.patch 與內測 patch 只差渠道行＋index）：含 koko51 同步鈕/透明票根、koko52 同步重開與鎖屏喚醒崩潰修、koko53 本機檢測改名捲動、koko54 鎖屏單趟全刷、koko55 鎖屏充電 % 自己更新。實機（內測同內容）：鎖屏按一次開、票根正常、診斷行正確、同步雙向沒問題；充電三項待下次充電驗。注意 src2/PATCH.txt 現為 v2-koko55-stable.patch（CHANNEL_STABLE=1），下一版 koko56 內測前必須改回 beta patch。下一號 2.0 koko56。
- koko56 內測版（run-77，4,464,608 B，剩 778,272，sha 83c487c51295ac8445aa574b11004ea7b1a51068715af0c1856f57e7afd52ac1）上 s31v2.json（Muse，2026-12-17；正式版維持 koko55 未動）：照小紙 kopi26/27 字體模式，輪廓補字外移記憶卡 fonts/ui-hanzi.ttf（原俠正楷全字集，與小紙同檔互用，另接受 fonts/原俠正楷.ttf、assets/fonts/ui-hanzi.ttf），缺字順序選用字體→輪廓補字（目標字級光柵化）→內建子集→位圖補字（卡上 fonts/ui-hanzi.bin）→方塊；韌體刪內嵌 ui-hanzi.bin（693,283 B），bin 由 5,153,920 降至 4,464,608，OTA 槽剩 88,960→778,272。無卡/無檔/損壞降級：開機鎖屏基本閱讀照常、冷僻字方塊，插回自動恢復；鎖屏卸卡/USB 交卡/媒體失效關補字槽、解鎖依路徑恢復，recovery 強制內建不變。本機檢測加補字包狀態行。使用者更新前須先放 ui-hanzi.ttf 到無名卡 fonts/。實機待驗。src2/PATCH.txt 現為 v2-koko56.patch（CHANNEL_STABLE=0）。下一號 2.0 koko57。
- koko57 內測版（run-78，4,465,200 B，剩 777,680，sha ddeb06336d0fdef4074c1b6b6a4c63ab59db060f44328312ec21eae6a3b76228）上 s31v2.json（Muse，2026-12-17；正式版維持 koko55 未動）：系統更新頁台灣用語 32 條（聯網 OTA→OTA 線上更新、取消聯網更新→取消線上更新、系統升級→系統更新、記憶卡升級→記憶卡更新等，只加繁體轉換詞組，簡體/英文不誤轉）；書架三頁照小紙指令（管理兩分頁左書名×0.8、右字已上架/作者/% 35px 純黑；書架未讀/% 36px、章節 34px、作者 32px 純黑、搜尋放大、翻頁圖示 44px）；首頁作者與右邊未讀/% 濃黑放大×1.2。實機待驗（另 koko55 充電三項、koko56 補字待驗）。src2/PATCH.txt 現為 v2-koko57.patch（CHANNEL_STABLE=0）。下一號 2.0 koko58。
- koko58 內測版（run-79，4,468,624 B，剩 774,256，sha 3f359a05a1cebb0897cd16be80b035e71b4c528411e583dcba1b1681af2eafef）上 s31v2.json（Muse，2026-12-17；正式版維持 koko55 未動）：使用者實機 koko56→57 下載卡 75% 當機、重開重試更新成功，koko57 清單 1/3/4/5/6 ok、第2項下載 % 像素待下次更新看。OTA 麵包屑 NVS mt_ota（檢查/下載每10%含 received/total+heap/驗證/完成/失敗/取消，開機補 reset reason，本機檢測顯示「上次更新停在下載 X%」）；卡死防禦（60 秒窗口 <16KB 中止重連 Range 續傳、retries 進度≥256KB 歸零修舊版從不歸零、總時長上限 30 分）；下載前釋放字形快取＋暫停補字槽/位圖包懶載入不讀卡、進度字走內建字、全路徑恢復。卡死點未證實，本批防禦＋留證據。書架/首頁長書名固定字級換兩行不縮小（超兩行尾端省略、標點不落行首）。實機待驗（另 koko55 充電三項、koko56 拔卡待驗）。src2/PATCH.txt 現為 v2-koko58.patch（CHANNEL_STABLE=0）。下一號 2.0 koko59。
- koko59 內測版（run-80，4,468,800 B，剩 774,080，sha 4619bd222d858bd28334cc60ec13adb662c185a5ebe3f6abe0acd7551e994fbd）上 s31v2.json（Muse，2026-12-17；正式版維持 koko55 未動；使用者「開始做 做完發布」）：①OTA 下載進度 % 更黑：根源 draw_upgrade_percent 畫完走 ui_image_bw_rect Bayer 抖動把灰邊抖成棋盤灰點，改加粗 bold_extra(12)＋名義 22→24＋新增 ui_text_threshold_rect 門檻化實心純黑（僅無名分支，小紙維持抖動）；裝置/雲端同步 % 無抖動未動。②閱讀設定卡副字統一：含內建子集缺字（範）走 TTF 補字路徑間隔號占全形寬，舊名義 21＋空格在 222px 框被 ui_text_box 縮到約 33px、內建路徑約 38px，「樣式·範圍·位置」比其他卡小；四卡副字去空格＋名義 19（實際 40px）＋框寬 234，兩路徑同 40px 不縮小，七卡量寬不溢出。③排版設定子頁標籤截字：左右/上下頁邊距、行距、段距、字間距標籤墨跡下緣被下方滑桿藥丸蓋住，五標籤上移 14px 字級不變。實機待驗（另 koko58 清單未答、koko55 充電三項、koko56 拔卡待驗）。src2/PATCH.txt 現為 v2-koko59.patch（CHANNEL_STABLE=0）。下一號 2.0 koko60。
- koko60 內測版（run-81，4,468,832 B，剩 774,048，sha ff513f2d79811404b836349198f5172f549366ea1d1b8bd7d22712b9c72350df）上 s31v2.json（Muse，2026-12-17；正式版維持 koko55 未動）：使用者實機 koko59 閱讀設定副字同大小、排版設定標籤不截字 ok、長書名換行 ok、票根正常，但文字/排版/閱讀顯示三卡副字間隔號看起來半形、閱讀線全形，要求照閱讀線全形「．」統一。根源四卡原本皆 U+00B7，內建子集前進量 0.35em 緊貼，閱讀線含缺字「範」走 TTF 補字路徑間隔號占全形寬。四卡副字改 U+FF0E 全形「．」（內建子集有此字 1em 實測、TTF 路徑全形置中），四卡皆 8em 名義 19 實際 40px 寬約 228px ≤ 框寬 234，同字級不縮小不截斷；Pico 子集無 U+FF0E 保留舊字串小紙不動。實機待驗（下載 % 夠黑、本機檢測上次更新行未答，另 koko55 充電三項、koko56 拔卡待驗）。src2/PATCH.txt 現為 v2-koko60.patch（CHANNEL_STABLE=0）。下一號 2.0 koko61。
- koko61 內測版（run-82，4,469,216 B，剩 773,664，sha b3875b3fbda5cf317ff039d5b6ae9487486ab70f49716587bde501e8b79f6555）上 s31v2.json（Muse，2026-12-17；正式版維持 koko55 未動；使用者「開始修 然後發布」）：使用者實機 koko60 文字/排版/閱讀顯示三卡副字「．」全形置中、閱讀線「樣式 . 範圍 . 位置」點沉基線小點。根源方向：閱讀線含缺字走補字路徑，koko39 間隔號置中公式只套非補字字形（!supplemental），位圖補字點不置中，內建引擎亦無置中。修法兩路徑同公式：ttf_font.c 移除補字排除（間隔號一律全形格水平置中＋墨迹中線對齊「中」，中框查不到以上升部兜底）；ui_font.c 內建引擎同公式置中、advance 補滿全形。字級/框寬/字串不變，小紙不動。實機待驗（另本機檢測上次更新行未答、koko55 充電三項、koko56 拔卡待驗）。src2/PATCH.txt 現為 v2-koko61.patch（CHANNEL_STABLE=0）。下一號 2.0 koko62。
- koko62 內測版（run-83，4,467,568 B，剩 775,312，sha bd24ca32265df2ecc18ff4c277e40527ad45bb3a9ecd8d6fe5d0314b74171df3）上 s31v2.json（Muse，2026-12-18；正式版維持 koko55 未動；使用者「發布」）：使用者實機 koko61 更新完閱讀線副字點仍沉底沒變，指出應換標點符號本身。查證副字 rc_link 名義19 經 ui_text_box、四卡皆含內建子集缺字走 TTF 補字槽 fonts/ui-hanzi.ttf 光柵化，U+FF0E「．」墨迹高 0.124em 小墨迹、U+30FB「・」1em 墨迹高 0.191em 中線對齊「中」；四卡副字間隔號換 U+30FB（字號・字型・字重等），字級框寬不變，小紙不動（誠實記錄：為何只有閱讀線沉底離線未完全證明）。追加刪除設定「更新和恢復」記憶卡恢復手動入口列（維護列 6→5 對照表 {0,2,6,4,5} 無空洞，頁面觸控移除；底層 app_sd_recovery 與解鎖自動恢復、補字載入保留）。實機待驗：四卡「・」置中、設定無該列其他列點按正常（另 koko55 充電三項、koko56 拔卡待驗）。src2/PATCH.txt 現為 v2-koko62.patch（CHANNEL_STABLE=0）。下一號 2.0 koko63。
- koko63 內測版（run-84，4,468,592 B，剩 774,288，sha 1158f0ef05dd15ced8de010a83c34959dffe8b576be88941e94689e648ceefa4）上 s31v2.json（Muse，2026-12-18；正式版維持 koko55 未動；使用者「發布 koko63 內測」）：使用者實機 koko62 閱讀線副字點仍沉底。證據：線上 koko62 bin 四串間隔號皆 U+30FB 字串沒錯；metalio builtin.ttf 子集只有「範」缺字，ui_use_builtin 因缺字把閱讀線整串分流 TTF 路徑、其他三卡走 ui_font 內建路徑，koko61 調公式/koko62 換字元改不到分流。修法：「範」字形自補字全集縮放 upm1000→500 補進 builtin.ttf（+920 B，2286 字），四卡同走內建路徑，本地光柵化點位置一致。追加淡入淡出：工具列快速呈現與切換後備路由 reader_gray 37 相飽和（黑色條）改 GL16 差分，提示膠囊到期清除改 GL16 差分；關面板回正文保留歸一清理防殘影；S31 自有波形未抄 Pico。實機待驗：點置中範字正常、提示/工具列無黑條無殘影、設定無記憶卡恢復列（koko62 項）。src2/PATCH.txt 現為 v2-koko63.patch（CHANNEL_STABLE=0）。下一號 2.0 koko64。

### koko64（Muse，2026-12-18，run-88，內測）
OTA 下載卡死防禦（麵包屑 50%/70% heap44-45K/30K）：下載緩衝移 SPIRAM、flash 分段 1K 放鎖、heap 低水位安全中止、進度降頻、下載前清封面快取、麵包屑每 5%。鎖屏/解鎖淡入淡出（GL16 差分，冷啟動保留 GC16）。設定：網路連線與時間、更新與恢復、本機檢測移系統更新下方、刪主頁刷新模式列。bin 4,469,040 B，SHA256 3acb5de3da6b3204b4d57f87fb9edcb912ac5231373c275f53f1395274309858。正式版維持 koko55。下一號 koko65。

### koko65（Muse，2026-12-18，run-89，內測）
鎖屏/解鎖淡入淡出底部黑條修（koko64 實機兩邊底部都有，位置同小紙 kopi36）：底部導覽區 y≥1088 基準長期被根頁凍結/裁剪排除一般刷新，整屏 GL16 差分使底欄飽和成黑。淡入出口分區：本體 GL16 差分、底欄導覽混合波形 GL16 差分等灰保持；鎖屏與解鎖共用出口。確切物理機制未實機證實。bin 4,469,104 B，SHA256 ad6442355025abb032cdd9f17d508488ef50930199e57df239c330105c3b577c。正式版維持 koko55。下一號 koko66。

### koko66（Muse，2026-12-18，run-90，內測）
五分頁切換淡入淡出（GL16 差分＋底欄分區導覽混合波形，取代水波紋疊影）。本機檢測加充電時長（本次充電已充 X 時 XX 分、從 NN% 開始，插電會話判定、已充滿仍計時、拔線結束）。OTA 檢查守門修：koko64 裝置 heap 約 45K 按檢查更新被既有 49152 守門在清快取前擋下（記憶體不足請退出傳書），改檢查/下載前先停封面頭像任務清封面+字形快取再守門，檢查門檻 36K/24K、下載門檻 48K/56K 不變。bin 4,470,176 B，SHA256 f5cde54ce669a5522b7887cc752819e23ccb492755043d9019c09719d3f1d946。正式版維持 koko55。下一號 koko67。

### koko67（Muse，2026-12-18，run-91，內測）
解鎖後底欄灰斑修（koko65 實機黑條變灰殘影）：導覽混合波形等值保持＋差分跳過等值像素，鎖屏後底欄物理態與 back_fb 脫節的等白像素不重推。底欄淡入改全像素掃描＋fade_nav_waveform 六相等白維護尾（只推目標白，黑圖示/灰保持，無黑相），鎖屏/解鎖與分頁淡入共用。追加首頁大閃修（koko66 實機分頁都 ok 唯首頁大閃）：首頁強刷列 koko29 已刪、行為保留預設開，on_enter 設 s_home_force_full_once 後整頁 GC16；無名停用強刷走分頁淡入，設定值保留不讀，小紙不動。bin 4,470,176 B，SHA256 754e5935ace51e7872f2ad60617dbd7fd992f410718ea5956ecbb5adb2b3f636。正式版維持 koko55。下一號 koko68。

### koko68（Muse，2026-12-18，run-92，內測）
OTA 檢查守門再修（koko66 實機檢查仍記憶體不足）：兩道守門同訊息，start 門外存 512K、worker 門外存 256K＋內部 24K 遠超檢查實際用量（json/SPIRAM、mbedtls 外存），封面快取佔外存誤擋。start 門降 30K/12K/外存 64K，worker 門降 16K/4K/外存 64K，start 前另清閱讀頁快取；下載門檻不變。追加底欄灰斑（09:48 首頁照片整條灰）：根源底欄背景是灰階 14（0xe0）不是白，koko67 等白尾只推目標白、等灰保持，背景灰永不重推。淡入底欄專用波形 display_main_fade_nav_waveform：導覽波形疊八相等白尾，目標 14 整列先八相推白再 FOLLOW 灰序重校準，鎖屏/解鎖/分頁共用，無黑條。bin 4,470,464 B，SHA256 59ac788cbf7ec97e51d8018bfce956055abf69a5e22f08e3e78b5ab5beca7b62。正式版維持 koko55。下一號 koko69。

### koko69（Muse，2026-12-18，run-93，內測）
分頁淡入加速（koko68 實機 1–2 秒）：本體 GL48＋底欄 38 相串行 86 相改本體 37 相裁剪表。追加底欄恢復無殘影時期刷新（使用者要求比照小紙）：退出 koko65–68 底欄分區/等白尾/背景灰重校準實驗；分頁切換底欄凍結不驅動（改版前，只淡本體＋選中橫條），鎖屏/解鎖底欄區 GC16 差分（改版前 koko54 原廠全波形）、本體保留 37 相淡入。bin 4,470,304 B，SHA256 cde9d7b5a8456639c2948bf7d75a10676930eca2ccf43469a25168822f4f1a66。正式版維持 koko55。下一號 koko70。

### koko70（Muse，2026-12-18，run-94，內測）
OTA 檢查守門根本修（koko68 實機檢查仍記憶體不足，守門降三版未解）：同訊息四來源（start 門/worker 門/清單配置/任務建立）不帶數字不知哪道觸發；檢查配置全在 SPIRAM 預先守門只有誤擋；下載門 48K/56K 比實測下載 heap 44K/30K 還嚴。檢查去守門，下載門降 start 36K/12K/外存128K、worker 28K/8K/128K（仍高於低水位中止 24K，koko64 防禦不變）；記憶體失敗訊息帶診斷（門別 S/W/F/D/T＋內部/外存可用與最大塊）；本機檢測加即時 heap 行；檢查/下載前另釋放首頁時鐘快取。bin 4,470,656 B，SHA256 98ae8a8f055c2b5a7c9bf0b154c22e7421fc301d6bc6a73f3f239db7daa47e2e。正式版維持 koko55。下一號 koko71。

### koko71（Muse，2026-12-18，run-95，內測）
設定頁四組（網路連線與時間／顯示／個性化功能／更新與恢復）改摺疊式（使用者照片要求）：收起只剩標題卡＋向下箭頭，點開展開項目、標題列向上箭頭再點收起；預設全收起，展開狀態本次使用期間記住（進子頁返回不重置，重開回全收）；項目內容/順序/觸控不變，收起不可點，捲動上限依實際高度；小紙分支不變。bin 4,471,200 B，SHA256 1095b45929adc45648d54bc34518ceffb591a250fff37620f58ca8fdc84c607b。正式版維持 koko55。下一號 koko72。

### koko72（Muse，2026-12-18，run-96，內測）
設定展開間隔與本機檢測獨立列（使用者照片要求，比照小紙間距）：koko71 展開卡底到下一組只有 1px、收起卡間 29px，上面三組展開改卡到卡 29px 開/收一致；本機檢測拉出摺疊組，更新與恢復 5 列改 4 列，本機檢測獨立一列固定在該組下方（間隔 29px）組開/收都直接可點，捲動上限依檢測列底；小紙分支不變。bin 4,471,440 B，SHA256 d83c9f3b408d20b9ec80924113aa38a45c1a2e18de817cafef382357641a79f0。正式版維持 koko55。下一號 koko73。

### koko73（Muse，2026-12-18，run-97，內測）
設定摺疊不跑位（使用者影片，四組展開都跑位）：根源收起標題在卡片內（x=59、25 級、卡片中央）、展開變卡片上方小字（x=42、20 級），點開標題縮小上跳；深捲收起捲動量被夾回新上限整頁跳。修法：展開標題與收起標題卡同位置同字級同箭頭中心，開/收只差邊框與箭頭方向；切換錨定被點組標題螢幕位置不夾回上限，深捲收起停錨點下方留白、捲回範圍錨點失效、進設定頁重置。項目/間隔/本機檢測獨立列不變，小紙分支不變。bin 4,471,488 B，SHA256 4b9c8649d4e8e7c6e645aa6be88fed052fe696e06080fdf9ab620e05fff86ae4。正式版維持 koko55。下一號 koko74。

### koko74（Muse，2026-12-18，run-98，內測）
設定展開外觀照小紙（使用者並排照片）：四組展開標題仍在卡片列內（邊框保留、箭頭向上）、項目卡在下方，與收起同位置同字級不跑位。本機檢測圖案照小紙改波形（Lucide activity，新增 svg、圖示表末尾追加、重跑 metalio47 生成）。OTA 下載 15% 又當機（麵包屑 heap 49K/30K 不低）：舊路徑 TLS 收取＋flash 擦寫＋進度局刷同時進行多次凍結（15%/50%/70%/75%），改整包先下載到 SPIRAM（外存可用約 10.9MB）、SHA 驗證通過後才寫 flash，配置失敗退回舊串流；確切互等機制未實機證實。bin 4,472,288 B，SHA256 77a59b830f2052820d650200073b3b0052cc908688a76e89f32fd7c95862865c。正式版維持 koko55。下一號 koko75。
### koko75（Muse，2026-12-18，run-99 內測／run-100 正式）
設定展開卡片間隔：四組展開標題卡與項目卡之間留 12px 空格照小紙 kopi41（koko74 項目卡偏移 77、標題卡高 82 重疊 5px 貼在一起，改卡高＋12＝94，繪製/觸控/捲動/本機檢測獨立列同步，間隔區不命中，不跑位保留）。內測 bin 4,472,224 B，SHA256 06c40ca899a0d213a9c9c84110ea6c7d1917bb4dedb77014df4455ef677835f4，上 s31v2.json；使用者實機 OTA 下載 100% 裝完（0→67→100 跳進度為整包下載快＋顯示降頻），隨後授權發布正式版。同號 stable（只差 KOKO_OTA_CHANNEL_STABLE=1）bin 4,472,224 B，SHA256 c39c57968a5d23ee64c43f5fd9aa9ca8bd095fcbc3f435fac8465a9a1a1ee83c，上 s31v2-stable.json 取代 koko55。src2/PATCH.txt 現為 v2-koko75-stable.patch。下一號 koko76（累積中：OTA 100% 後顯示完成倒數自動重開）。

### koko76（Muse，2026-12-18，run-101，內測）
OTA 完成倒數重開（使用者實機 koko74→75：進度 0→67→100 跳、100% 後停久像當機）：根源整包下載快但進度局刷降頻 10 秒/10%，100% 後寫 flash 訊息仍停下載中。寫入前訊息改「下載完成，正在寫入，請勿關機」設定頁訊息變化重繪；READY 改「更新完成，即將重啟」先顯示完成頁倒數 3 秒自動切槽重開；進度局刷改 2 秒/2%（下載不寫 flash 壓力小，heap 守門保留）。bin 4,472,432 B，SHA256 21ebe1955c17588c14e1a9a96436c1c681a47283712434fd225be2c04a6509dd，上 s31v2.json。正式版維持 koko75。下一號 koko77。

### koko77（Muse，2026-12-18，run-102，內測）
OTA 校驗/寫入階段凍結（使用者實機 koko75 下載 koko76 到 100% 凍結、時鐘停走；麵包屑停校驗、heap 50K/30K 不低，舊麵包屑一筆涵蓋 SHA 收尾＋整包寫入＋esp_ota_end 三段分不出卡點）：麵包屑細分新增「寫入」（每 10% 一筆含已寫比例）與「寫入收尾」階段，舊值不變，本機檢測同步顯示；寫入切片 1K 改 4K、每 64K 延遲 5ms 讓出（鎖取放降約 4 倍、延遲降約 60 倍），整包改 256K 切片迴圈段間更新心跳/麵包屑；校驗前啟動獨立 esp_timer 心跳看門狗，心跳停滯 60 秒自動重開（啟動槽未切換、當前版本不變、麵包屑保留停點），下載階段不啟動不誤觸慢速網路。確切互等點未實機證實。bin 4,473,296 B，SHA256 675bf28e429e54fda25a8947b91fa21fcd2eadd2ce468adbdd7028f78042112c，上 s31v2.json。正式版維持 koko75。下一號 koko78。

### koko77 正式版（Muse，2026-12-18，run-103，正式）
使用者授權發布正式版。同號 stable（只差 KOKO_OTA_CHANNEL_STABLE=1，patch commit 6996622）bin 4,473,312 B，SHA256 6d4d455a783233be1cfc64319fc798174faf7b9af36f6c2ddde61d37e7ae4ba4，上 s31v2-stable.json 取代 koko75；內測維持 koko77（run-102）。src2/PATCH.txt 現為 v2-koko77-stable.patch。下一號 koko78。

### koko78（Muse，2026-12-18，run-104，內測）
開機頁換 iMao Logo（使用者選定捲尾加肉球版）：冷開機水波紋分帶浮現、停留載入（下方「準備資源」）、灰階漸淡三步淡出到首頁，不黑轉白；深睡喚醒/鎖屏解鎖照舊不出現 Logo。bin 4,516,160 B，SHA256 2aab56a5e241505c596c67e00e1eec58c6d265f21ea95cb076ec93a08aa9b901，上 s31v2.json。正式版維持 koko77。實機使用者回報 Logo 反覆深淺閃（koko79 修）。下一號 koko79。

### koko79（Muse，2026-12-18，run-105，內測）
鎖屏閱讀票根標題列刪「kiikoread /」，只留「閱讀票根」原左邊位置，「閱」左邊加鏡射線條貓肉掌（使用者原圖去多餘角、不塗黑、與漢字同寬隨系統字級縮放）；透明/書封共用路徑兩種都改，票根版式內容不變，小紙分支不變。追加開機 Logo 修正（koko78 實機反覆閃）：拿掉水波紋分帶與三步灰階，單次顯示停滿 2 秒（載入算在內、逾時不補等）直接一次 GL16 差分淡出到首頁，不黑轉白；黑白根頁先一步淡白整屏保底欄。bin 4,517,584 B，SHA256 b75da025677d926272d228864f381871c656e9b2d52142439c2b19d81e125805，上 s31v2.json。正式版維持 koko77。下一號 koko80，koko1–79 不重用。
### koko80（Muse，2026-12-18，run-106，內測）
OTA 邊下載邊串流安裝（表頭驗證後開寫、RAM 整包備援、看門狗下載全程、倒數 1 秒），100% 後約 2-3 秒重開；票根標題列改使用者 READING TICKET logo 圖，取消肉球與文字（原髮線省略）。bin 4,522,400 B，SHA256 6a389ade98b3697c05fa649a625a74aa2d503e8f57a2bf209dd2ab9527ea18f5，上 s31v2.json。正式版維持 koko77。實機待驗。下一號 koko81，koko1–80 不重用。
### koko81（Muse，2026-12-18，run-107，內測）
比照小紙五項：票根 logo 下面線條取消（透明＋書封都修）；首頁目前閱讀框角圓弧 0 改 26 同檔案頁；開機 Logo 完全沒出現查修（冷開機 POWERON 舊邏輯電源鍵未採樣到時保留鎖圖跳過 Logo，改冷開機一律顯示 iMao Logo、進首幀前重設計時停滿 2 秒淡出，確切採樣失敗點未實機證實）；已關機畫面放 iMao logo、文字「已關機／長按電源鍵開機」放 logo 下方（拿掉 kiikoread）；票根 logo 小 0.5 倍 180x63 放左邊紅框位置。bin 4,560,992 B，SHA256 601e472950aa24946b2a7b8ceeb7b0ff81e4e224e8afe5bfc2d33eb56315cace，上 s31v2.json。正式版維持 koko77。實機待驗。下一號 koko82，koko1–81 不重用。
### koko82（Muse，2026-12-18，run-108，內測）
長按電源鍵開機後再跳滑動關機選單修掉（開機長按排隊成 KEY_LONG、忽略窗在 Logo 停留前起算進首頁前過期；改首幀後清掉排隊開機按鍵事件並重起忽略窗，之後真長按/短按照舊）；票根改回文字（刪 kiikoread、「閱讀票根」放原本 k 位置 x=82/y=98/28px、下方橫線 y=156 補回，透明＋書封都修，READING TICKET logo 圖取消）。bin 4,559,552 B，SHA256 a8fbbfd3316244c1ac43b7686237f0460c38bfd019d20f255c732646154fe408，上 s31v2.json。正式版維持 koko77。實機待驗。下一號 koko83，koko1–82 不重用。
### koko83（Muse，2026-12-18，run-109，內測）
比照 koko102／小紙：傳輸頁補回 Readest 入口列（第四列「Readest 書庫／登入 Readest，下載雲端 EPUB」書本圖示）；Readest 後端尚未移植，點擊明確提示「Readest 書庫尚未支援」，不做假入口，微信讀書不移植、閱星曈不回來。含 koko82 全部內容。bin 4,559,776 B，SHA256 227469a6449d90089fdfb1c37f26d0b3f99aba63708ff24eccb4ec144006c206，上 s31v2.json。正式版維持 koko77。實機待驗。下一號 koko84，koko1–83 不重用。
### koko84（Muse，2026-12-18，run-111，內測）
Readest 第一批（登入＋書庫＋下載，照 1.x koko102/kopi68 字串規格重寫 web.readest.com crosspoint API；進度同步不做，閱讀同步鈕維持裝置互相同步不動）：新頁 app_readest.c 只編 metalio47，傳輸頁第四列點擊進入；掃碼登入 device-code（QR＋代碼、輪詢 token、存記憶卡 /sdcard/.readpico/readest.json，換卡登入跟著卡）；書庫列表/分頁/注音搜尋/退出登入，401/403 清 token 重新掃碼；下載 EPUB 到 books/Readest/（.part＋zip 驗證＋失敗重試一次）。另修提示簡體（snprintf 繞過 ui_tr，引入 ui_locale_format，debug_panel 同修）。run-110 編譯失敗：on_exit 與 stdlib 宣告衝突，改名 readest_exit 同號重建 run-111 成功。bin 4,572,992 B，SHA256 1f8f93e2a6840e0ca8ae5b3bcbdb5dd9482dc810780ea82e942a271f730492a1，上 s31v2.json。正式版維持 koko77。API 欄位照字串規格未實測，實機待驗。下一號 koko85，koko1–84 不重用。
### koko85（Muse，2026-12-18，run-112，內測）
Readest 實機修正（使用者 koko84 實測：登入成功、下載失敗、九百多本只出現兩頁）：根因查 Readest 開源 API 證實清單不回 total、range 取 per_page+1 筆表示還有下一頁，koko84 把 items 筆數當 total；分頁改 has_next（頁碼「N / …」可一直翻，舊 API 回 total 仍照用），作者欄位 author 單數優先。下載路徑發布前再核：簽名網址只對 web.readest.com 本站帶 Bearer（S3/R2 自帶授權再加會被拒）；手動跟重導向（open/fetch_headers 手動流程不自動跟，簽名網址常 302，跨站自動不帶 token，API 與下載都修）；緩衝加大（download_url 1400、dl/full/Location 1600、下載 RX 8192）；每次嘗試重取簽名網址（防過期/一次性）；下載長度截斷不算成功；診斷錯誤碼（取得下載地址失敗/下載失敗 HTTP xxx）。bin 4,575,776 B，SHA256 024681261f7f291b7fde9ded906488885b4aa62c0b341aa6aa643f1f9de59993，上 s31v2.json。正式版維持 koko77。實機待驗（下載成功、頁碼可翻、作者顯示）。下一號 koko86，koko1–85 不重用。
### koko86（Muse，2026-12-18，run-113，內測）
OTA 加速（koko85 實機變慢）：koko80 串行邊下邊寫被 flash 擦寫節流（約 1116 扇區串行約 28 秒＋每塊延遲），改並行寫入任務跟已下載水位寫 flash（下載先跑 1MB、16KB 直讀 RAM、無每塊延遲），100% 後顯示寫入 % 再倒數重開；校驗/看門狗/RAM 備援不變。Readest 下載失敗修正（嫌疑未實機證實）：worker 堆疊 8192 不足下載路徑，大緩衝移 SPIRAM＋堆疊 16384；EAGAIN 閒置重試；chunked 不誤判；簽名網址每次現取；EPUB 驗證放寬 .opf；rename 先刪舊檔；失敗帶階段碼 R/C/D/W/V/M＋HTTP＋KB。追加書庫入口點擊重開（koko85 實機）：根因 render 在主任務堆疊複製整份書單約 14000B、主任務堆疊 16384 必溢位，快照改 static；start_job 條件 != pdPASS 被行內註解吃掉修正；建鎖/token 空指標防護；Readest 麵包屑 mt_readest＋本機檢測停點顯示。bin 4,577,408 B，SHA256 39eca4938e661bff3bb96c275daeef4d72e2842f755de57bcba574b525e0ab45，上 s31v2.json。正式版維持 koko77。實機待驗。下一號 koko87，koko1–86 不重用。
### koko87（Muse，2026-12-18，run-116，內測）
OTA 記憶體門檻（koko85 實機下載被擋 W 27/18）：連網後下載門前再清字形/閱讀頁/封面快取，W 門 28672/8192→20480/6144、S 門 36864/12288→28672/8192、低水位中止 24576/8192→16384/4096，配置失敗診斷兜底。追加 WiFi 掃描失敗修（koko85 掃描沒有完成、0 個網路、已儲存 AUSU_RT-AX92U 未連接，Readest 也因 WiFi 不能用）：掃描前先停閒置殘留 STA 會話（上傳中不搶）；掃描關 AMPDU、heap 等待同連線路徑、init 失敗 deinit 重試自癒、BLE 停不下來重試、radio profile 失敗不判死；明確掃描參數每信道 100–250ms、失敗或 0 個清舊結果自動重掃一次；失敗訊息帶診斷碼（階段/esp_err/heap）；掃描前 UI 清封面/閱讀頁快取；Readest 連線啟動失敗停服重連一次帶錯誤碼；WiFi 頁重新掃描右側符號加框置中。小紙掃描不動。bin 4,579,056 B，SHA256 a1abc9d1f40cdfc701d3ee6862ade11bf1ead982457d9e9f62e347d97caf2136，槽剩 663,824 B，上 s31v2.json。正式版維持 koko77。實機待驗。下一號 koko88，koko1–87 不重用。
### koko88（Muse，2026-12-18，run-120，內測）
WiFi 掃描與熱點深查（實機掃描沒有完成 0 個、熱點也壞、重開仍壞、Readest 因 WiFi 不能用）：共同前置 BLE 網路租約／esp_wifi_init／netif-event loop 殘留，舊邏輯 BLE 停不下來就判死掃描與熱點啟動；改 BLE 租約失敗不再判死 WiFi（掃描/熱點/連線照常，heap 不足 init 回 NO_MEM 帶診斷）、掃描 init 重試失敗全拆 netif＋event loop 重建、掃描第三趟預設參數、WiFi 診斷落 NVS mt_wifi 本機檢測顯示「上次 WiFi」。CI run-119 編譯失敗（nvs_get_u32 uint32_t* 與 unsigned* 不相容）修正後 run-120 成功。bin 4,580,448 B，SHA256 e68e1b46de21a1ada8c71148dfbc530e5983523307b867ca1d8967b654be10ab，槽剩 662,432 B，上 s31v2.json。正式版維持 koko77。實機待驗。下一號 koko89，koko1–88 不重用。
### koko89（Muse，2026-12-18，run-121，內測）
WiFi 啟動記憶體根本修（koko88 實機仍掃描沒有完成、連接啟動失敗；本機檢測診斷證實 wifi-init ESP_ERR_NO_MEM heap 60/30K，不是掃描參數也不是 BLE 判死，koko87/88 猜測方向錯誤）：Readest 書單 book_t 2000B×7 與 render 快照各約 14000B 內部 BSS 常駐共約 28KB，WiFi init 需約 92KB 內部 free，掃描/熱點/連線共用 init 全壞、重開不癒。書單、render 快照、access token、verify URL 移 EXT_RAM_BSS_ATTR（SPIRAM）釋放約 29KB 內部 RAM；heap<100K 時 WiFi init 降緩衝（關 AMPDU/AMSDU、靜態 RX 4、動態 RX 32、管理緩衝 8、快取 TX 2）；連線與熱點/傳書啟動前清封面/閱讀頁快取；連接啟動失敗訊息帶診斷碼、init 早期失敗落 NVS。bin 4,580,816 B，SHA256 ece5aa90909b4855fc72dfd0f7b1fb06f612bb7a894fde4137ae61546ff8a4e7，槽剩 662,064 B，上 s31v2.json。正式版維持 koko77。實機待驗（WiFi 掃描/熱點/Readest/OTA）。下一號 koko90，koko1–89 不重用。
### koko90（Muse，2026-12-19，run-122，內測）
Readest 載入書庫失敗診斷與重試（koko89 實機 WiFi 已連、點書庫顯示「載入書庫失敗，請重試」，非 401/403，舊訊息分不出傳輸/HTTP/解析）：失敗訊息帶診斷（階段字母 A/I/O/W/F/R/T/P/J/H＋HTTP 碼＋esp_err＋heap，登入取碼同格式）；傳輸失敗或 5xx 自動重試一次；書庫/登入請求前清字形/封面/閱讀頁快取騰內部記憶體給 TLS；HTTP 緩衝比照 OTA 2048/1024；回應上限 64K→128K（SPIRAM）截斷標 T；token access_expires_at 為 epoch 秒且過期走掃碼重登。bin 4,581,952 B，SHA256 0f681e554774a5f459525649ff679f109f3dd5d9c7d3bae2a016604de9a4a359，槽剩 660,928 B，上 s31v2.json。正式版維持 koko77。實機待驗（書庫載入/下載/WiFi/OTA 回歸）。下一號 koko91，koko1–90 不重用。

### koko91（Muse，2026-12-19，run-123，內測）
Readest 下載 R HTTP 404 修正（koko90 實機書庫已載入、點書下載顯示「下載失敗 R HTTP 404 0KB」）：查官方伺服器源碼，清單每筆只有 {id, title, author, url}、id 即 book_hash、清單不帶 downloadUrl；取址端點 hash 須 32 位小寫十六進位（格式錯 400），雲端檔案表查無 .epub 回 404。舊版丟掉 id 照抄 url 取址、分不出路徑/hash 錯還是雲端只有書目無檔案。修正：清單存 id（兼容 book_hash/hash），取址候選依序自組正規路徑（hash 小寫化，id 缺失從 url 尾段救回）→清單 url→清單 downloadUrl，同路徑不重打，401/403 立即停走重登；404/400 確定性失敗不再整批重試，訊息改「雲端無此書檔案，請在 Readest 重新上傳或換一本 (R 404)」，伺服器錯誤原文留 log；下載前清快取騰記憶體給 TLS。bin 4,583,152 B，SHA256 24a83e78d19db33d15eb3bf9a7c92b0a62ad67c72e64efc74c9b92c279b350c6，槽剩 659,728 B，上 s31v2.json。正式版維持 koko77。實機待驗（同一本 vs 換一本分辨雲端無檔）。下一號 koko92，koko1–91 不重用。

### koko92（Muse，2026-12-19，run-125，內測）
OTA 下載中途軟件重啟修正（實機 koko90 下載 koko91 停 20%、程式碼 3、heap 47/30K）：程式碼 3 = ESP_RST_SW，OTA 路徑只有看門狗呼叫 esp_restart，心跳停滯逾 60 秒被判凍結；但連線/TLS 阻塞（open+fetch_headers 各段逾時 15 秒、總時可逾 60 秒）也會停心跳，那不是凍結。改兩段式看門狗：停滯 60 秒先設取消旗標，阻塞呼叫返回後走失敗/重試（當前版本不變、不用重開）；停滯逾 150 秒仍無心跳才是真凍結才重開。連線分段心跳、單段逾時 15→10 秒、flash 寫入每 4K 心跳、麵包屑 NVS 寫入前後心跳、下載開始再清字形/閱讀頁/封面快取。追加鎖屏延遲檢查：主迴圈電源鍵輪詢 APP_LOCK_POLL_MS 200→20ms（平均取鍵延遲約 130→40ms，37 相淡入不變）。CI run-124 編譯失敗：timeout 行內註解吃掉 .buffer_size，註解移至上一行同號重建 run-125 成功。bin 4,583,472 B，SHA256 b61a0a1e1f1d440dc218ff36c67e318294290bc910ce7d77cdd668a6086f36d9，槽剩 659,408 B，上 s31v2.json。正式版維持 koko77。實機待驗（OTA 跑完不中途重啟、慢網路可重試不整機重開、鎖屏反應變快）。下一號 koko93，koko1–92 不重用。

### koko93（Muse，2026-12-19，run-126，內測）
OTA 下載凍結根因修正（實機 koko91 下載 koko92 凍結 23%，前次麵包屑停下載 20% 軟件重啟）：koko86 並行寫入任務開寫門檻 avail >= 1MiB，1048576/4583472 = 22.9%，與凍結點完全重合；凍結發生在寫入任務 flash_begin/esp_ota_write 與 TLS 下載、PSRAM 整包、顯示局刷並行之際（寫入任務堆疊僅 4096 亦為嫌疑）。移除並行寫入任務（ota_writer_* 全刪），改回 koko74 已實機證實的串行路徑：整包 RAM 下載＋SHA 通過後才串行寫 flash，寫入 % 與倒數照舊，下載期間不碰 flash；代價是 100% 後多一段寫入時間。無 RAM 串流備援、koko92 兩段式看門狗、校驗流程不變。bin 4,582,224 B，SHA256 c956adc70b5aa8fd353291cd3a513db2dce71f2d6131f80f2f04abb1ef40d515，槽剩 660,656 B，上 s31v2.json。正式版維持 koko77。實機待驗（OTA 下載跑完不凍結、100% 後寫入 % 再倒數重開、WiFi/熱點/Readest 照舊）。下一號 koko94，koko1–93 不重用。

### koko94（Muse，2026-12-19，run-127，內測）
鎖屏解鎖 panic 麵包屑＋首頁放大（實機鎖屏解鎖崩潰重開一次、本機檢測 panic pc=0x2f80d2f8 exc=4，充電中 88%）：判讀主因未證實——crash_note 從不清除且存 flash 指標，OTA 換版後舊 panic 會冒充新崩潰、顯示解參考舊指標本身有再崩風險，照片 pc 不在正常 flash 位址段無法證明是這次現場。修正：崩潰描述改存文字副本（32B）、新 magic CN94 舊記錄失效、記錄帶 boots_ago（新崩潰 0、每開機 +1）；解鎖尾段加階段麵包屑 41–49、slog_end 不再清階段、本機檢測崩潰行附 lock_stage=，再崩能定位死點。首頁放大 1.1 倍：目前閱讀書名 50→55px、最近讀過書名 42→46px、「最近讀過」44→48px、已讀 %／繼續閱讀 40→44px、狀態列時間與電量 % 34→37px；粗細對換書名（兩處）＋已讀／繼續閱讀加粗（bold extra 8）、作者（兩處）改細；長書名仍換兩行不縮小。開機「準備資源」改「開機中」，48px gray 0 與關機「已關機」同大同黑。bin 4,582,576 B，SHA256 1e61979de258137741a0489ec370144e819ab114be61e656471d8c1bb93653f8，槽剩 660,304 B，上 s31v2.json。正式版維持 koko77。實機待驗（反覆鎖屏/解鎖不崩、首頁大小粗細、狀態列、開機中字）。下一號 koko95，koko1–94 不重用。
### koko95（Muse，2026-12-19，run-128，內測）
恢復最初 OTA 行為（使用者指出最初根本沒壞、100% 沒多久就重開，是後續改壞的：koko74 整包 RAM 下載後才寫→100% 後停久像當機；koko86 並行寫入任務→1 MiB 門檻 22.9% 實機凍結 23%；koko93 移除並行改回整包後寫→不凍結但 100% 後仍等寫入）。回到上游單一 worker 邊下載邊串流寫入：表頭驗證通過就 flash_begin 開寫、每塊下載完同任務 flash_write、written 同步進度，有無 RAM 都串流（移除 koko93「有 RAM 不寫」門檻）；RAM 整包只作串流寫入失敗備援重寫，串流成功跳過，100% 後只剩 SHA 收尾＋esp_ota_end＋倒數重開。並行寫入任務不恢復；增量 SHA、主緒切槽、失敗/取消版本不變、兩段式看門狗與麵包屑保留。代價（最初就有）進度受 flash 擦寫節流。bin 4,582,752 B，SHA256 3d22e22e94fe6939b5ec4a3dc08091c4437ea9f6f3548fbec4d48f40db1f0267，槽剩 660,128 B，上 s31v2.json。正式版維持 koko77。實機待驗（OTA 邊下邊寫跑完 100% 不凍結、100% 後約 2–3 秒重開、取消/斷網版本不變、WiFi/熱點/Readest 照舊）。下一號 koko96，koko1–95 不重用。
### 小紙 2.0 交接（Muse，2026-12-19，kopi58 內測已發布）

使用者指示：發布完提供交接清單給克勞德，沒修好的問題一併交接。以下未實機確認者一律視為**沒修好**，不要當已解決。

**版本現況**

- 小紙 2.0 內測 `picov2b.json`＝kopi58 已發布，OTA 槽剩 643,232 B；正式版 `picov2.json`＝kopi46，未動，勿擅自推正式版（使用者說「發布正式版」才推）。
- bin：`Pico-update_2.0.0-rc110-kopi58.bin`，SHA256 a884cdd9dfb8ea345c313b9983e8577ea2cb30472d7ac9fdfdb3ffe907cd0033（附 zip）。patch：`picov2/patches/v2-kopi58.patch`（累積式，基底 dc3a50a）。
- 下一號 kopi59，kopi1–58 不重用。1.x kopi68 兩渠道未動，勿混線。
- 使用者新規矩（2026-12-19）：每次分享都要提供 bin 檔（附 zip），每次發布報告 OTA 槽空間剩餘。

**近期版本（kopi47–58，皆內測）**

- kopi47：Readest 登入＋書庫＋下載（使用者指定範圍，進度同步不做、同步鈕不動）；憑證包加 GTS Root R1/R4，MAX_CERTS=4 已滿，新 HTTPS 主機可能要加根憑證。
- kopi48：Readest 分頁（清單無 total、per_page+1 判下頁）、作者欄位、下載網址現取（舊版 600B 緩衝截斷簽名網址）。
- kopi49：Readest 入口崩潰（render 在主任務堆疊複製書單約 7.8KB），快照改 static。
- kopi50：WiFi 掃描 INVALID_STATE（閒置 STA 殘留），掃描前停閒置服務、deinit 重試自癒。
- kopi51：Readest 入口/WiFi/熱點/開關機崩潰檢查（busy 旗標、鎖屏取消收尾、重啟先停傳輸與 BLE）。
- kopi52：Readest 下載 404 分類（見未修好 3）。
- kopi53：WiFi/OTA 記憶體（同無名 koko89 病：Readest 書單＋快照約 11.8KB 內部 BSS 擠爆 WiFi init；移 SPIRAM＋heap<100K 時 WiFi init 降緩衝）。使用者實機 OTA 中斷後以記憶卡裝 kopi52/53 恢復；此後 OTA 是否全程正常未逐項回報。
- kopi54：Readest 下載閃屏第一修（進度每秒整頁重繪→獨立 revision、2 秒合併、狀態列 GL16 局部差分）。
- kopi55：封面特別黑（見未修好 4）。
- kopi56：Readest 狀態閃屏第二修（訊息型狀態整頁湊滿低殘影每 4 次 GC16 全像素清理→狀態列局部差分）。
- kopi57：開機字幕「準備資源」改「開機中」，字級/黑度比照關機「已關機」（見未修好 5）。
- kopi58：Readest 下載黑閃第三修＋充電尾段（見未修好 1、2）。

**沒修好／未實機確認（交接重點）**

1. **Readest 下載閃屏三修未確認**：kopi54（進度局部刷）、kopi56（狀態局部刷）後使用者影片仍整屏黑白閃、百分比停 0%，並明說「你不能只閃 % 數就好嘛」。kopi58 根因判讀：本頁未開 bulk I/O 致局部刷欠載、guard 整屏 GC16 恢復；SD health 與寫卡並發誤判掉卡觸發 APP_REDRAW_FULL 並卸卡重掛。修正：進頁開 bulk I/O、狀態列欠載不走整屏恢復、worker 忙碌延後掉卡呈現與卸卡。**kopi58 尚未實機確認**；若仍閃，先看百分比是否推進、閃的節奏，再分欠載/掉卡/整頁三路，不要再只改進度頻率。
2. **充電 88% 卡住未確認**：實機充電中顯示 88%、原始 87.7%、4.17–4.19V 長時間不增加。kopi58 判讀：步進器目標＝原始中位數低於顯示、單調門控等追上，原始尾段停住永遠不進；推定充滿又要求原始 ≥995‰。修正：推定充滿直接逐格到 100%；電壓 ≥4.15V 且原始 ≥85% 時尾段慢爬至 99%（約 3.3 分鐘 1%）。**未實機確認**（尾段進位、99% 後充滿閃電熄、中段不超原始、拔電下降皆待驗）。小紙 CW32 PMU 無法設定充電電流，勿做假快充開關。
3. **Readest 下載 404 雲端無檔未確認**：原 404 那本 kopi52 改以 id 重組 `/api/crosspoint/books/:hash` 重試，仍 404 明示「雲端沒有檔案，請重新上傳或換一本」。使用者尚未回報原書訊息是否正確、換一本是否下載成功進書架可開。簽名下載主機根憑證缺失仍是可能失敗模式（登入/書庫正常但下載失敗時先查）。
4. **封面黑未確認**：首頁目前閱讀與票根封面中間調壓暗。kopi55 封面專用 gamma 0.70 查表抬升（64→97、128→157、192→209，端點不動、四捨五入 16 階），套首頁封面/票內封面/書封背景；書架封面未改。使用者尚未回報是否變亮、是否太淡洗白。
5. **開機中未確認**：kopi57 冷開機 Logo 下方「開機中」50px gray 0。使用者尚未回報大小/黑度是否與「已關機」一致、Logo 停 2 秒淡出不閃、深睡喚醒不顯示 Logo、關機畫面照舊。

**其他待驗（舊項未回報＝未通過）**

- Readest：900+ 本分頁、搜尋、登出重掃、下載中底欄不可切頁、登入/下載中鎖屏收尾、熱點上傳中鎖屏/重啟不損卡、BLE 開著掃描/連線/熱點。
- 開機/關機 iMao Logo、票根標題純文字「閱讀票根」於原 k 位置加底線（勿再加爪印/Logo）、首頁目前閱讀卡圓角。
- kopi42 充電逐格、OTA 下載時間、底欄殘影、設定四組摺疊不跑位。
- 原則不變：「不要修 a 壞 b」，新功能不得弄壞 WiFi/熱點/OTA/冷開機；離線測試通過不算修好，以使用者實機為準；介面照 kopi68/無名對照，溢出換行不截斷不縮小；閱讀介面除內文外照系統字體。

## 無名 2.0 koko96–98（Claude，2026-12-19）
- koko95 正式版上 s31v2-stable.json（run-129，v2-koko95-stable.patch）；小紙 kopi58 正式版上 picov2.json（run-74 pico-stable）。
- koko96（run-131）：實機本機檢測「淺睡 61 次失敗 61（0x101）」＝LCD 喚醒重建 ESP_ERR_NO_MEM（bounce 2×約19KB 內部 DMA，淺睡 free 後被碎片吃掉），LCD 沒起、按鍵解鎖→開鎖屏當機重開。lcd_driver.c bounce/描述符常駐不 free、醒來沿用；deinit 冪等改看 dma_chan/intr。鎖屏淡入底欄 fade_present_lock GC16→GL16（同 FULL 表，白→白不走黑，消底欄黑條）。s_wake_crumb 改 NOINIT＋magic；本機檢測加「本次開機原因＋鎖屏階段」行。
- koko97（run-132）：升級和恢復空位 3 放「删除票根阅读记录」（row map {0,2,4,3,5}，恢復出廠上方），點兩次確認，book_ticket_clear_records 清 reading_ms＋舊鍵，不動進度。
- koko98（run-133）：快捷面板亮度/色溫橫條不觸控，左右加「－」「＋」圓鈕（hit 6–9，UI_QUICK_BRIGHT/WARM_DOWN/UP），每次 24 位置＝10%（0–100 共 11 檔），亮度沿用 ui_quick_brightness 曲線，按一次即 commit。實機待驗。src2/PATCH.txt＝v2-koko98.patch。下一號 koko99。
- 注意（Claude）：koko97/98 建置 commit 曾用 git reset --soft 造成 s31v2.json 被退回 koko95、koko96/97 bin 被刪；koko98 已重新發布修正。之後一律 reset --hard origin/main 再加檔，且發布後等 publish-ota 跑完再推其他 commit（避免推送撞車）。
- koko99（run-134，未單獨發布）：冷開機先 app_font_activate_system 再畫開機圖，「開機中」改 ui_text_vc 48（照系統字體/字級，同「已關機」）；英文提示照舊。
- koko100（run-135，上 s31v2.json）：fade_present_lock 改整屏一趟 ui37（koko96 GL16 全表在變化像素仍走黑，底欄仍黑條紋）；快捷面板 X0 162/LENGTH 360（UI_QUICK_SLIDER_PX 換算），－/＋ 圓鈕中心 129/555（整組在 102–582 內），STEP_POS 12＝5%（21 檔）；票根累計閱讀與今日閱讀同字級（ticket_stat_fit 取兩行較小者，main/book 共用，小紙下次建置同步）。實機待驗。下一號 koko101。
- koko101（run-136）：底欄黑條根因＝底欄底色 0xe0（14）→票紙 15 白整條都在變，淺灰→白波形先走黑相（koko96/100 換波形無效）；book_ticket.c 透明票根偵測下面是底欄（1096 以下 14 灰＋上方 0xf0）時，票紙壓到底欄的列保留 0xe0。fade_present_lock 仍整屏 ui37。圖片頁 update_display_image_turn 改 E0470_FULL GL16 差分（原 ui37＋快 tick 中灰不到位→封面比小紙亮），圖片頁不再水波紋。開機中改回 koko98 內建字體路徑（koko99 撤回）。
- koko102（run-137，上 s31v2.json）：Readest sanitize_filename 原本無論是否截斷都刪尾端 UTF-8 字元 → 檔名少最後一字；改只在真截斷時退回字元邊界。小紙 kopi58 app_readest.c 同一 bug（496–497 行）尚未修。下一號 koko103。

## 小紙 2.0 kopi59（Claude，2026-12-19，run-75，上 picov2b.json）
- 基底 kopi58（未套 Claude 本機 kopi59 Readest 下載閃屏 stash，kopi58 實機已不閃）。
- book_ticket.c（pico）：透明票根（!cover_background）偵測下面是底欄時票紙壓底欄列保留 0xe0（同無名 koko101）；票後陰影 0x80→0xc0（小紙面板同值偏深）。
- sleep.c erase_ticket_paper：底欄在下（x=2 處 1156 為 14、1092 為 15）時擦白只到 1096。
- app_device_settings.c：更新與恢復 5 列，「删除票根阅读记录」在恢復出廠上方（點兩次），main/book/book_ticket_data.inc 加 book_ticket_clear_records（無名 koko97 同函式）。
- app_readest.c sanitize_filename 同無名 koko102 修正。實機待驗。下一號 kopi60。
- 無名 koko103（run-138，上 s31v2.json）：Readest job_download 重試 2→4 次，重試前 2/4/6 秒退避＋ensure_online＋free_heap_for_tls（實機 R HTTP 0 1792KB：第一次下載中斷、第二次取址 HTTP 0 即放棄）。main/apps/app_book.c inline_ink_gray 在 METALIO47 套 gamma 1.4 LUT（koko101 完整 48 相後封面仍比小紙亮，判定面板灰階響應差）。檔名少字待使用者確認是否 koko102 下載。下一號 koko104。
- 小紙 kopi60（run-76，未發布）票根累計/今日同字級；kopi61（run-77，上 picov2b.json）另加進度條底軌 0xc0。下一號 kopi62。
- 無名 koko104（run-139，上 s31v2.json）：transfer_s31_lowmem_receive_config 改保留 AMPDU RX（rx_ba_win 6、static RX 6），AMPDU TX/AMSDU 仍關；掃描與 cover_lookup 在 lowmem 之後再套 cover 設定（照舊不聚合）。原因：Readest sta-start heap 65K<100K 一律走 lowmem，AMPDU 全關 → 下載慢且常斷。ui_contrast_gray（METALIO47）加 gamma 1.4 LUT（首頁卡片/票根/書架/儀表封面）。下一號 koko105。
- 無名 koko105（run-140，上 s31v2.json）：read_pico_transfer.c STA 一律 esp_wifi_set_ps(WIFI_PS_NONE)（原 !network_only 才關，Readest 吃 MIN_MODEM 省電 → 慢/斷；小紙 kopi16 早已如此）。下一號 koko106。
- 小紙 kopi62（run-78，上 picov2b.json）：本機檢測「按鍵沒接到」（=叫醒其他，IOE 提早醒）換成內部記憶體可用/最大塊＋外存。下一號 kopi63。
- 無名 koko106（run-141，上 s31v2.json）：app_readest 下載進度改 s_progress_revision，百分比變且 ≥2s 才 APP_REDRAW_AREA 局刷狀態列（GL16 diff）；原每秒整頁重畫。book_ticket cover_load 快取全無時現場解封面。下一號 koko107。
- 無名 koko107（run-142，未發布）：Readest 重試以 Range 續傳（206 才 append，200 整本重下；V 壞檔才刪 part）；本機檢測「上次下載」行（NVS mt_rddl：成敗/階段/嘗試/續傳次數/HTTP/讀取錯誤碼/KB/秒/KB/s/最低內部記憶體）。
- 無名 koko108（run-143，上 s31v2.json）：display.c main_begin 底欄（MARKER_BOTTOM 以後）front/back 差 >256 bytes 時不凍結底欄、改走一般整屏（檔案批次工具列留在首頁底欄）。下一號 koko109。
- 無名 koko109（run-146，上 s31v2.json）：Readest part 檔 setvbuf 64KB（PSRAM 常駐 s_wbuf）；上次下載診斷加 網路讀取秒/寫卡秒（snprintf 經 ui_locale_format 巨集有參數上限，須拆段）。tools/build_firmware.py 失敗時先印 error 行。koko108 實測：成功 D 試2 續1 錯-1 5873KB 129s 45KB/s 內存低43/30K。注意：kota 先 reset --hard 再產 patch（已追蹤 patch 會被 reset 蓋掉）。下一號 koko110。

## 無名 koko110（2026-12-19，內測）
- 實測 koko109：Readest 5873KB 131s，網路 107s、寫卡 1s → 慢在 WiFi 接收，不是 SD。
- 原因：koko89 起 WiFi init 前內部記憶體 <100K 就一律套省記憶體設定（動態 RX/BA 窗縮小），本機閒置約 87–103K，幾乎每次都被降級。
- koko110：read_pico_transfer.c 先用完整設定（動態 RX 64、BA 12）init，只有 ESP_ERR_NO_MEM 才 deinit 後退回 lowmem 設定。
- koko110 實測：Readest 5873KB 16s、354KB/s、網路 11s（koko109 為 131s/44KB/s）→ WiFi 降級確認是主因，已解。

## 無名 koko111（2026-12-19，內測，run-149）
- 鎖屏看門狗（sleep.c）：koko109 實機「保持淺睡＋雙擊解鎖」鎖屏後怎麼按都不醒，長按斷電才救回（程式碼 1，noinit 階段被清）。SLOG_STAGE 加序號，鎖屏期間外層迴圈每圈＋淺睡切片（≤60s）都推進；低優先序 lock_wd 任務每 5 秒檢查，連續 36 次（3 分鐘）沒前進 → esp_restart，保留 noinit 鎖屏階段給本機檢測。根因仍待下次重現看階段。
- 亮度/色溫按鈕一次 2%（UI_QUICK_STEP_COUNT 50，位置＝round(step×240/50)）。
- Readest 下載開始大閃：取得下載地址/正在下載/重試/取消/完成改 set_status()，書單頁只局刷狀態列（GL16 diff），不整頁重畫。

## 無名 koko112（2026-12-19，內測，run-151）
- Readest：ensure_online 自己開 WiFi 時設 s_wifi_owned，readest_exit 等 worker 結束後 read_pico_transfer_stop()（進頁前本來就連著的不關）。下載本來就離頁取消。
- 下載拿到 HTTP 長度時的 ++s_revision 改成書單頁只推 s_status_revision（局刷狀態列）。實機回報下載到 60% 多仍閃一次，原因未確定，待影片。
- 快捷選單亮度/色溫圖示拿掉白圓底，進度填過圖示中心用黑線、否則白線；變化段碰到圖示區時把圖示一起局刷。
- koko112 正式版（2026-12-19）：v2-koko112-stable.patch（KOKO_OTA_CHANNEL_STABLE 1）run-152，SHA256 0f59b4b9c834f92256bbb2bd10b9e4cb3e8e1a10d6a26532558abe888ee7b0ec，4,587,200 B，上 s31v2-stable.json；PATCH.txt 已回 v2-koko112.patch（內測）。無名正式版 koko95 → koko112。下一號 koko113。

## 無名 koko113（2026-12-20，內測，run-156）
- 設定「前光与震动」頁改版（照使用者示意圖＋Muse 規格）：改名前光与震动／触控震动；四項各一個圓角框；亮度、暖光比例框內上排名稱＋%，下排 －／淺灰軌道＋深色進度與圓點／＋（一次 2%，與快捷面板一致），暖光條下標冷光／暖光；前光、觸控震動為「开启/关闭」字＋閱讀設定同款開關（開深軌道鈕右、關淺灰鈕左）。helpers：frontlight_card_rect/frontlight_slider/frontlight_tap。

## 無名 koko114（2026-12-20，內測，run-157）
- 前光與震動頁：進度條拿掉圓點（擋進度），只從左填深色到百分比；「触控震动」改「觸控回饋」。
- OTA：實機 112→113 下載 90% 被 150 秒看門狗重開（程式碼 3，heap 44/30K）。ota_online.c 每個可能阻塞的步驟記 noinit 步驟碼（等網路/連線/下載讀取/寫入閃存/寫記錄/斷線清理/校驗收尾），看門狗重開前標記並記停滯秒數；本機檢測「上次更新」下多一行「卡在：X（N 秒沒反應）」。60 秒先取消、150 秒才重開的兩段式維持。根因待下次重現。

## 無名 koko115（2026-12-20，內測，run-158）
- 前光與震動頁進度條：深色填色改逐像素照軌道膠囊形狀裁切（同快捷面板做法），低 % 時左端跟著軌道圓弧，不再縮成變形小塊。CI 第一次在 apply patch 步驟 exit 141（SIGPIPE，偶發），rerun 通過。
- koko115 正式版（2026-12-20）：v2-koko115-stable.patch run-159，SHA256 0d36824fea04cb08cd4ec7c32d89da6e9534172fc1b5a3e450338e5b9f14d92a，4,588,976 B，上 s31v2-stable.json；PATCH.txt 已回 v2-koko115.patch。下一號 koko116。

## 無名 koko116（2026-12-20，內測，run-161）
- 電量：metalio_soc_filter 加 wake_jump。喚醒 reset 時若鎖屏前/中有充電（cc_on 或拔線 10 分鐘 settle 窗內），喚醒後第一筆有效取樣的目標值比顯示值高就直接跳過去；放電仍逐 1%/30 秒（koko34 不回退）。
- 設定頁名「前光與觸控回饋」（列表與頁首）。
- 使用者要「關掉開機的 initialization」：原始碼找不到畫在螢幕上的 initialization 字樣（開機畫面是 iMao logo＋開機中），已請使用者拍照。

## 小紙 kopi63（2026-12-20，內測，run-80）
- 電量：pico_soc_filter 加 unlock_jump；sleep.c slog_end(0)（解鎖）呼叫 read_pico_pmu_soc_unlock_jump()。解鎖後或 catchup（深睡/OTA 種子、長間隔）時若仍充電，≥3 樣本中位數過觀察期後高於顯示值就一次跳上去（不跳尾段 99% 假目標，100% 仍只等 PMU 推定充滿）；拔電後才解鎖照 kopi36 不上升；螢幕開著仍 1%/10 秒。
- 注意：pico patch 要以 picov2/BASE.txt 的 dc3a50ac 為基準 `git diff --cached --binary <base>`，不是本機 HEAD（b59e389 kopi58 本地提交）。

## 無名 koko116 正式版（2026-12-20）
- v2-koko116-stable.patch run-162，SHA256 06a38ba30f6686f866e93a6d1bea735f18a50bbc5ea1f98c9ee784b63b8a93e1，4,589,120 B，上 s31v2-stable.json；PATCH.txt 已回 v2-koko116.patch。下一號 koko117 / kopi64。

## 無名 koko117（2026-12-20，內測，run-164）
- 開機震動（使用者稱「initialization」、要求 S5 冷開機不初始化/不輸出馬達脈衝）：軟體開機路徑沒有任何 haptic_click；原因是冷開機 TCA9555 上電預設全輸入帶上拉，P03 馬達腳被拉高，直到 metalio_hw_init 寫鎖存才停（中間隔 settings/NVS/crumb/書籍進度載入）。
- metalio_hw.c 拆出 metalio_hw_quiet_motor_early()（mutex、ana_sw、I2C、fca9555 init、寫鎖存 outputs{0x20,0x14}＋方向 0xc0/0xe3），app_main 在 capture_boot_power_key 之後立刻呼叫；metalio_hw_init 改用自己的 done 旗標，早期沒做成功就補做，LCD 腳 hold 釋放與其餘照舊在 board_init。冷開機所有腳本來就被上拉成高，提早寫鎖存只是更早到最終狀態。bootloader＋啟動到 app_main 這段（約數百 ms 內）仍可能震一下，要完全消除得在 bootloader 寫擴展器（Muse 規定 bootloader 不寫擴展器，未做）。
- 2026-12-20 使用者指示：koko117（開機馬達提早關）先當「獨立版」，使用者暫不測試。工作樹已退回與 v2-koko116.patch 逐位元相同；src2/PATCH.txt 回 v2-koko116.patch；src2/patches/v2-koko117.patch 保留。之後的新版（koko118 起）以 koko116 為基礎，不含 koko117 的改動，除非使用者要併入。
- 2026-12-20 13:4x：使用者要求 koko117 只當獨立版、先不測、不要留在內測。已把 s31v2.json 與 publish/s31v2.json 還原成 koko116、刪除 Pages 上的 koko117 bin；本機原始碼與 PATCH.txt 已回 koko116。koko117 的 patch（src2/patches/v2-koko117.patch）與 bin（s31v2-builds run-164）保留作記錄，之後要用再拿出來。下一個內測從 koko116 往上，避免版本號混淆用 koko118。
- 小紙 kopi63 正式版（2026-12-20）：run-80 pico-stable，SHA256 12b7d43f88199951574e01fcb293c1c652b43c8d7040257321ff677fb93fe140，3,552,240 B，上 picov2.json。

## 小紙 kopi64（2026-12-21，內測，run-81）
- 實機：螢幕開著充電 96%→100% 一次跳；8:23 100% 拔線 8:25 掉到 95%。
- 原因一（kopi63 bug）：跳格條件用了 (unlock_jump||catchup)，充電中原始值持續上升 catchup 永不結束，每次取樣都整段跳。改為只認一次性 unlock_jump（解鎖、>10 分鐘長間隔、開機種子各設一次，首次評估清掉）。
- 原因二：PMU 推定充滿偏早（原始約 95–96%）。推定充滿後超過原始中位數的最後幾格改用尾段慢爬（約 3.3 分鐘 1%），提早報滿時拔線落差變小。PMU 判定本身在 PMU 韌體，主機改不了。

## 小紙 kopi65（2026-12-21，內測，run-82）
- 實測 kopi64：8:54 插線 94%→8:56 顯示 100%（充電電壓墊高，1%/10 秒追著虛高原始值）；推定充滿後再充 30 分鐘，9:37 拔線，原始 93.8%、4.08V（顯示 94%）。兩次拔線都停 94–95% → 電量計頂端偏低。
- pico_soc_filter：原始值進濾波前頂端校正（≤80% 不動，80–93.8% 線性拉到 80–100%，常數 PICO_SOC_CAL_KNEE/FULL）；充電上升改 6 秒 1‰（約 1 分鐘 1%）、預算上限跟著步長；充電中未推定充滿前目標與一次性跳格最多 99%，100% 只走推定充滿慢爬。本機檢測「原始」仍是電量計原值。
- 小紙 kopi65 正式版（2026-12-21）：run-82 pico-stable，SHA256 42ec2f3c7d0d4bde4126e2808824482dd4f6e6095e6144f3131dcabe01a8d557，3,552,512 B，上 picov2.json。下一號 kopi66。

## 無名 koko118 / 小紙 kopi66（2026-12-21，已建置未發布：run-166 / run-83）
- 閱讀設定新增「圖片濃淡」（settings bk_imgtone，−14..+14 每次 2，0＝標準）；inline_ink_gray 改查表 gamma＝基準×1.06^(tone/2)（無名基準 1.4＝koko103、小紙 1.0），只影響書內插圖與書內封面頁。新面板 READER_PANEL_IMAGE_TONE（book_reader_controls_ui/runtime.inc）。排版頁 8 卡：圖片濃淡｜章節題頭、簡轉繁｜開啟漢字讀音；小紙簡轉繁命中區縮到左半。rc_done 文字框同按鈕中心。
- koko118 不含 koko117。待使用者說「發布」才推內測。

## 無名 koko119（2026-12-21，已建置未發布）
- 實機 koko116：USB 電腦傳輸一直停在「正在準備記憶卡」，電腦只看到 USB JTAG/serial（USB 沒切到 MSC）；重開機直接進 USB 仍卡。小紙 USB 正常（小紙沒有 SD 存取許可/控制代碼追蹤，不會等）。
- 無名卡點只可能是 ESP_ERR_NOT_FINISHED 靜默重試：封面工作 quiesce、頭像 quiesce、或 read_pico_sd_access_transition_begin 等不到所有 SD 檔案/目錄/存取歸還。
- koko119 診斷：sd_access 每個控制代碼記路徑末段，read_pico_sd_access_describe() 列檔/目/存取任務/持有者；usb_storage_wait_reason()；傳輸頁等超過 3 秒在狀態框第三行顯示「等待中：…」。含 koko118 圖片濃淡。待使用者拍照後再修根因。

## 無名 koko120／小紙 kopi67（2026-12-21，已建置未發布：run-168／run-84）
- 含 koko118/kopi66 圖片濃淡＋koko119 USB 診斷（無名）。
- 圖片濃淡新字串直接寫繁體（ui_tr 沒有「浓」）。rc_toggle_card 開啟/關閉改 19（跟卡片副字同），小紙 rc_link 標題 y+8、副字 19 放 y+h-50（照無名），小紙開關卡標題 26。

## 小紙 kopi68（2026-12-21，已建置未發布，run-85）
- 圖片濃淡：使用者要舊 +14 當標準；gamma＝1.06^((tone+14)/2)，0≈1.50，−14＝原圖。說明改「標準比原圖濃，−14 為圖片原始濃度」。設定鍵沿用 bk_imgtone，已存 +14 者升級後會更濃，請按回標準。
- 使用者回報：kopi66 調完圖片濃淡後下拉狀態列拉不下來，重開機正常；尚未重現、原因未明。

## 無名 koko122／小紙 kopi69（2026-12-21，已建置未發布）
- 圖片濃淡子頁加「恢復標準」鈕（koko121/kopi69）。
- 無名：舊 +12 當新標準，基準 gamma 1.4×1.06^6≈1.986；說明「標準為建議濃度」。已存 +12 者升級後會更濃，按恢復標準即可。
- 2026-12-21 15:4x 發布內測：無名 koko122（run-170）→ s31v2.json；小紙 kopi69（run-86）→ picov2b.json。

## 無名 koko123/124、小紙 kopi70（2026-12-21，已建置未發布）
- USB 卡在準備記憶卡根因（koko119 診斷）：「記憶卡佔用：檔1 … s/白花-1.1(修正版).ttf」——TF 上的字型槽（UI/閱讀）檔案一直開著，sd_access transition 等不到。koko123：usb_storage_start 先 ttf_font_suspend_io() 掛起所有字型槽，restore_local 重掛後 resume。
- 圖片濃淡子頁整欄上移（koko123/kopi70）。
- koko124：USB 頁狀態框去外框、加高 285；等待原因同字級 20 自動換行最多 3 行；檔案存放位置卡 578（高 160）、完成傳輸卡 820（高 160），按鈕 994 之上。

## 無名 koko125（2026-12-21，已建置未發布）
- 實機 koko124：USB 已能連電腦（字型掛起修正有效）。但按鈕連上後變「結束 USB 傳輸」（舊碼 active 分支），且 koko124 固定下移把完成傳輸卡壓到按鈕。
- koko125：按鈕一律「結束電腦傳輸」；平常版面回原位（狀態框 190、檔案卡 478、完成傳輸卡 766/187），只有顯示等待原因時狀態框加高到 316、檔案卡下移 126、暫不畫完成傳輸卡。

## 小紙 kopi71（2026-12-21，已建置未發布）
- 實機 kopi70：閱讀設定面板文字全部消失（卡片框/開關在、字沒了），重開機才好；之前 kopi66 也有調完圖片濃淡後下拉拉不下來、重開才好。共通點都是用過圖片濃淡頁。根因未證實；懷疑濃淡頁的罕用字（± － ＋ ・ −）觸發補字字型載入，小紙記憶體吃緊時讓字型狀態壞掉。kopi71 改用一般字（正負、減號/加號、ASCII -），不含罕用字。
- 「恢復標準」命中區放大為 {120,1048,444,88}（畫面不變）。

## 無名 koko126／小紙 kopi72（2026-12-21，已建置未發布）
- 圖片濃淡：點 −／＋／恢復標準只改記憶體（app_settings_preview_book_image_tone）並局刷子頁；離開子頁（或 on_tick 偵測到已離開）才 invalidate_prep＋寫 NVS（app_settings_save_book_image_tone）。
- 字號（文字設定滑條點選）：先只更新數字局刷，停手 600ms 或離開文字設定才 apply_reader_layout。
- 計時：load_chapter_at 記讀檔/簡轉繁/排版/總；open_book 總；apply_reader_layout 總；本機檢測顯示「上次開章…開書…改版面…」。

## koko127 / kopi73（2026-12-21，Claude，未發布）
- 新鎖屏樣式「閱讀票根2」（值 5）：全屏書封放大 1.25×＋兩次方框模糊＋壓暗 55%＋Bayer 抖動當底；置中白票卡（上圓角、底邊裁紙缺口）：封面、書名、作者、章節、今日閱讀、進度條＋%、虛線分隔、標語。book_ticket2_draw（兩樹 book_ticket.c）。鎖屏樣式頁改五張卡（高 116／間距 132）。
- 個性化新增「圖片濃度」（NVS cv_tone，±14、步 2、恢復標準）：管首頁卡片、首頁小工具、鎖屏票根、書架封面。新函式 ui_cover_gray（無名新增；小紙改寫原 0.70 抬升表）。標準＝閱讀圖片標準：無名 gamma 1.986（原封面 1.4）、小紙 1.504（原首頁/票根 0.70、書架 1.0；−14＝舊書架）。UI 灰階仍走 ui_contrast_gray，不受影響。
- 小紙票根2 擦白路徑不走舊票區快照（全屏底圖），直接 present_clean_lock。

## koko128 / kopi74（2026-12-21，Claude，未發布）
- 用戶不要閱讀票根2：兩樹整個移除（book_ticket2_draw、鎖屏樣式第 5 項、sleep 分支），樣式值回到 ≤4。
- 個性化「圖片濃度」改名「圖片濃淡」；−/+ 改在漸層條左右兩側（不再壓字），說明字移到下方。進頁與每次調整用 APP_REDRAW_FULL（GC16）清殘影。
- 無名 OTA 一次卡在「寫入閃存 150 秒沒反應」（內部記憶體 43K/30K），看門狗重啟，下一次成功；未處理，觀察中。

## koko129（2026-12-21，Claude，已發內測）
- 無名設定 app 是 binary_ui（黑白），圖片濃淡頁漸層只剩兩色、恢復標準灰底消失；settings_gray_preview 加 SETTINGS_COVER_TONE 讓該頁走 16 灰。
- 用戶指示：之後新版編好直接上內測 OTA；正式版仍等用戶說。

## koko130 / kopi75（2026-12-21，Claude，已發內測）
- 票根：作者移到上面（y186），書名在下（ticket_title_wrap，36px 不縮小，放不下換第二行，兩行仍不夠才省略號）；書名結尾若與作者相同（「書名 - 作者」檔名）去掉重複作者，只影響顯示，封面快取鍵不變。

## koko131 / kopi76（2026-12-21，Claude，已發內測）
- 票根書名字級 28（與「閱讀票根」同為 ui_text_effective_px(28)），第二行中心 = 第一行 + px + 2（原 +14）。

## 小紙 kopi84（2026-12-22，Claude）
- 設定 → 更新與恢復最下方加「螢幕顯示設定」（SETTINGS_SCREEN），內有：低殘影模式（從「顯示」組移入，仍是 reader_full_pages==5）、螢幕修復、DC 平衡（SETTINGS_DC_BALANCE 子頁）。
- 螢幕修復：還原上游 display_panel_repair（6 輪盲刷），點按後先出確認框。
- DC 平衡：照官方 v0.5.0-beta.9 dc_balance_run；正向淨負 360 相（約 6 秒）、反向淨正 120 相（約 2 秒），結束後 GC16 落屏再整屏全刷一次，頁面附 16 級灰階條。只在小紙，無名不加（使用者 2026-12-15 已刪無名 DC 平衡）。
- 觸控只排程，on_tick 執行；離頁／鎖屏清除待執行旗標。未改低殘影模式的推白量（12 相／頁），等實機測過 DC 平衡再決定。

## 小紙 kopi85（2026-12-22，Claude）
- 使用者回報：點開閱讀設定再收起，正文上留面板殘影。根因：收面板走 update_display_area_diff_with（差分 GL16），沒變化的像素不驅動；無名收面板有 closing 清理（NORMALIZE），小紙沒有。
- 修法：present() 記 s_reader_sheet_dirty（panel > TOOLS 上過屏），收回正文時設 s_reader_cleanup，走既有整屏 GC16 48 相清理，s_turns 歸零。觸控設定收起也走同一條。
- 只開關底部工具列、面板之間切換、圖文頁翻頁、低殘影推白量都沒改。低殘影開或關都會清。未實機驗證。

## 小紙 kopi86（2026-12-22，Claude；kopi85 只編譯未發布，內容併入）
- 依使用者實機照片：打開或換設定面板改全像素柔和波形（不轉黑），面板內調整仍差分；停下翻頁後頁尾整條改柔和 GL16 全像素（原 FOLLOW DU 差分，舊頁碼殘留），延遲 150→250ms。
- 鎖屏透明票根（票外露出原頁是設計）與首頁未改。未實機驗證。

## 小紙 kopi87／無名 koko145（2026-12-22，Claude）：TXT 編碼
- book_txt.c 兩樹相同：新增 Big5（cp950＋HKSCS BMP 字，gbk.c big5_codepoint；無名原表、小紙 big5_table_z.inc 解壓到 PSRAM）；小紙開啟原本只給無名的 UTF-16。
- 辨認：BOM/UTF-16 → 跳過開頭純 ASCII（最多 1 MiB）取 64K 樣本 → UTF-8（容許少量壞字節）→ 比 Big5／GBK 常用字區與標點。無 BOM 的 UTF-16 先看換行/空格，避免 U+3000、「一」冒充反向 ASCII（無名舊版也會認錯）。
- TXT_CACHE_VERSION 7→8：每本 TXT 首次開啟重建索引；UTF-8/GBK 的分段與目錄位置和舊版逐一相同，進度不變。快取 gbk 欄 2＝Big5。
- 主機測試全過（合成檔），無真實 Big5 書與實機驗證。

## 無名 koko146／小紙 kopi88（2026-12-22，Claude）：書架管理誤跳設定
- 使用者回報：書架管理按最右「重新掃描」常跳到設定。根因：shelf_scan_interrupted 在 BULK 視圖掃描途中也呼叫 app_poll_main_navigation，把管理頁底部按鈕座標當成五格底欄（最右＝設定）。
- 修法：app_book.c 新增 shelf_poll_navigation，只有屏上真的是五格底欄（main_page_visible 且 s_presented_view 為 SHELF 或 -1）才輪詢；app_loop.c 加 s_nav_foreign，按在頁面內容上的那次接觸換頁後不再算底欄；「重新掃描」在列表載入中也可按。
- 未實機驗證。

## 小紙 kopi89（2026-12-22，Claude；kopi88 只編譯未發布，內容併入）
- 使用者影片：翻頁變慢、頁尾淡出淡入。根因＝kopi86 頁尾改整條 53 相柔和波形（每次翻頁後擋約半秒）。恢復跟手 DU 差分＋150ms，停下 0.6 秒後 reader_footer_polish 純推白 3×4 相。勿用 FULL_WAVEFORM DU（不推灰目標）。
- 鎖屏票根 erase_ticket_paper 差分後加整張票紙純推白 3×4 相（不轉黑），清資料上已白但實體有淡影的部分。
- 低殘影模式副字改「殘影更少，但翻頁較慢、會定期閃一下」；波形與每 10 頁 GC16 未改。
- 未實機驗證。

## 無名 koko147（2026-12-22，Claude）：深睡喚醒不再整頁閃
- 使用者回報：深睡短按解鎖先閃一下才開。根因：app_loop 首幀 resumed_from_lock 一律 APP_REDRAW_FULL（GC16 48 相）；且按鍵喚醒跳過等待，TF 未掛好時鎖圖來不及還原成 back_fb。
- 修法：app_lock_boot_gate 按鍵喚醒時等 TF 最多 1.5 秒還原鎖圖；app_lock_boot_frame_known()＝前後帧等於面板鎖圖時，首幀改 display_request_fade_refresh＋PAGE（與淺睡解鎖同）。按鍵喚醒不再補推鎖屏圖。
- 鎖圖存檔缺失/未標記、密碼鎖、異常重啟仍走全刷。未實機驗證。

## 小紙 kopi90（2026-12-22，Claude）：快速翻頁改兩段式
- 依 Muse 報告的概念方向（未取用 EDCBook 任何波形或實作）。量表發現：柔和 53 相新字第 21 相才開始變黑、低殘影快速 46 相第 18 相才開始，中間有空白段。
- 閱讀設定→翻頁→「快速」（effect 3，低殘影開關都一樣）：display_reader_crossfade_waveform 20 相、變化像素差分，新舊字同時動；停下 0.6 秒 reader_idle_settle 推 3×4 相（白補白、黑補黑、灰保持），段間有觸控就讓出。
- 普通、水波紋、圖文頁、每 10 頁 GC16、預排下一頁都沒改。灰邊為近似值，靠週期 GC16 校準。
- 端點 18 黑／18 白對稱；補清每頁白 +12、黑 +6（原低殘影快速每翻白 12、黑 4）。未實機驗證。

## 無名 koko148（2026-12-22，Claude）：快速翻頁跟進小紙 kopi90
- 翻頁效果「速读黑白」改名「快速」（effect 2，舊設定直接沿用）。
- display_reader_fast_text_waveform 改 20 相並補灰目標：端點用本板 DU，白→灰用本板已標定 0.40、黑→灰用淨白階梯；display.c 不再呼叫 display_reader_fast_text_prepare（原本把目標二值化＝鋸齒來源）。原 24 相尾端四相白推移到停下後補清。
- app_book.c reader_idle_settle：翻頁後 900ms（排在 800ms 頁尾更新後）推 3×4 相，段間有觸控讓出。
- 普通、水波紋、圖文頁、週期全刷未改。未實機驗證。

## 小紙 kopi91／無名 koko149（2026-12-22，Claude）
- 小紙底影：量表得知空白處每頁淨多白推（柔和 +13、kopi90 補清 +12），全刷淨值約 0 抵不掉。改法：①補清改 6 相，back 暫換成翻頁前畫面，只補剛黑變白／白變黑，等量抵銷，空白不推；頁尾同樣處理；②快速表灰邊來回淨值 +10→+5；③display.c s_dc_debt 記帳（柔和 +13、純推白 +4、面積夠大才算），鎖屏 10 分鐘進深睡前 display_dc_auto_balance 推回一半（20～150 幀）並重畫鎖屏圖；電量 <15%、密碼鎖不做，途中按鍵直接解鎖。普通模式波形未改，靠③還。
- 無名底欄殘留舊按鈕列（檔案選取完成／切到設定）：黑白根頁與設定頁 PAGE 只刷到 UI_NAV_MARKER_SCAN_END。新增 display_navigation_stale（原 main_navigation_differs），底欄內容不同時連底欄一起刷；hl_update 根頁裁切同樣避開。
- 無名 koko148 快速補清仍是單向推白，等小紙實機確認再改。未實機驗證。

## 無名 koko150（2026-12-23，Claude）
- 深睡解鎖仍閃：koko147 的淡入請求只在走 PAGE 出口的頁生效；續讀書頁首幀 reader_entry 直接呼叫 update_display_full，繞過請求走 GC16。改：①update_display_full 有淡入請求時改走淡入（用過即清）；②續讀的書頁若排在恢復提示之後，補請求一次淡入，首幀指定 FULL（面板畫面未知）不改；③續讀不再推「正在打開書籍」提示框；④開機門禁等 TF 上限 1.5 → 3 秒。未實機驗證。

## 正式版 kopi91／koko150（2026-12-23，Claude）
- 使用者「2個都發布正式版」。小紙 run-109 pico-stable 上 picov2.json；無名 v2-koko150-stable.patch run-207 上 s31v2-stable.json。PATCH.txt 已回 v2-koko150.patch。下一號 kopi92／koko151。

## 無名 koko151（2026-12-23，Claude）
- 使用者照片：koko150 後設定頁殘影變重，形狀是封面大塊。推定原因：koko147/150 把深睡醒來的 GC16 改淡入，同時拿掉了那次整屏清潔。改：①醒來仍淡入，display_owe_wake_clean 記帳，下一次換頁（app_present PAGE→FULL）或書內下一次翻頁（s_reader_cleanup）補一次 GC16；②koko150 讓 update_display_full 一律遵守淡入，連淺睡解鎖後的全刷也被換掉，改成只有 display_request_resume_fade 適用；③快速翻頁補清由三趟單向推白（每頁空白淨 +12）改成 6 相等量、只推剛變色像素（同小紙 kopi91）。未實機驗證。

- koko151 正式版（2026-12-23）：使用者「發布兩個正式版」。v2-koko151-stable.patch run-210 上 s31v2-stable.json；小紙正式版維持 kopi91（已是最新）。PATCH.txt 已回 v2-koko151.patch。下一號 kopi92／koko152。

## 無名 koko152（2026-12-23，Claude）
- 使用者說明：深睡解鎖「閃一下」指的是**前光**先亮一下再滅、再亮，不是螢幕刷新（koko147/150 修錯對象，淡入與補清保留）。根因：metalio_hw_init 先 gpio_hold_dis(6/7)，之後才設 LEDC（中間有 I2C、按鍵取樣與 80ms 等待），腳位懸空燈自亮；metalio_hold_for_deep_sleep 也用 gpio_reset_pin（上拉輸入）處理 6/7。改：metalio_frontlight_park（輸出低後才解保持），app_main 第一行、hw_init、進深睡三處使用；深睡按鍵喚醒且無密碼時，硬體初始化後立即開燈一次，不等 TF／鎖圖。bootloader 階段未改（OTA 不更新 bootloader）。未實機驗證。

## 無名 koko153（2026-12-23，Claude）
- 使用者照片：koko151 線上更新下載 45% 被看門狗重開，「卡在：寫入閃存（153 秒沒反應）」，內部 45K/30K，外存 2710/2688K（放不下 4.6MB 整包副本，所以走純串流）。koko95 起邊下載邊寫 flash，偶發互卡（kopi/koko114、第 361 行同症狀），確切互等點仍未證實。
- 改：有記憶卡時整包先存 /sdcard/.kiikoread/ota-download.bin（步驟碼 8）、SHA＋檔長通過、worker 結束並停 Wi-Fi 後，由 UI 任務 pico_online_install_card → pico_ota_install_progress 安裝（步驟碼 9，邊擦邊寫，每 10% 畫一次進度），看門狗續用；裝完刪檔重開。沒卡才走原串流。koko152 燈的修正包含在內。裝到 koko153 之後的下一次線上更新才會用新流程。未實機驗證。

- koko153 正式版（2026-12-23）：使用者「發布正式版」。v2-koko153-stable.patch run-214 上 s31v2-stable.json；小紙正式版維持 kopi91。PATCH.txt 已回 v2-koko153.patch。下一號 kopi92／koko154。

## 無名 koko154（2026-12-23，Claude）
- 電量日誌（使用者同意，仿 Mogo 的「電量日誌」概念，自行實作）：main/battery_log.c。本機檢測最上面開關，預設關。使用中每分鐘一筆放 PSRAM，滿 5 筆且閒置 1.5 秒才附加到 /sdcard/battery-log/日期.csv（保留 7 天）；鎖屏前先寫檔，淺睡順著既有 5 分鐘維護喚醒取樣，不新增喚醒；深睡前最近 16 筆寄放 NVS（mt_batlog）。摘要：使用平均每小時掉 %（電流積分／2000 mAh）、鎖屏掉電、估計剩餘小時。充電中的區段不計。不做自動校準、不上傳。模擬測試過，未實機驗證。

## 無名 koko155（2026-12-23，Claude）
- 使用者影片：koko154 電量日誌開關按了沒反應。根因：可點範圍在 render 時記到全域，settings_drag_warm 閒置時以捲到底的位移重畫整頁建快取，把它清成 0。改成點擊時依 s_sleep_scroll 現算。

## 無名 koko156／小紙 kopi92（2026-12-24，Claude）：豎排標點位置、閱讀設定重排
- 使用者「發布」。內測：無名 run-220、小紙 run-110；正式版未動（koko155／kopi91）。src2/PATCH.txt 改為 v2-koko156.patch。下一號 koko157／kopi93。
- 排版頁：第 3 排 簡轉繁｜開啟漢字讀音，第 4 排豎排整條（開啟時多「豎排標點位置」入口，面板頂端隨高度伸縮）。圖片濃淡、章節題頭移到閱讀顯示，離開回閱讀顯示。
- 標點偏移：ttf_font.c vertical_punct_shift，只在 book_layout 豎排正文繪製前後開啟（ttf_vertical_punct_begin/end）；步進、分頁、字形快取、橫排、章節題頭、注音都不動。範圍 ±20，墨跡不推出正文上 4px／下 16px（可刷新範圍）。NVS bk_vpunct（16 bytes int8），預設全 0。
- 對應表 ttf_vertical_punct_index：半形同類跟隨；“ ” 跟「」；U+2015、U+2500 跟 U+2014；U+2013 未歸類（等使用者決定）。
- 調整中只改 RAM 並局刷子頁，停手 1.5 秒存檔，離開時書頁才套用。無名 reader_panel_fast_present：排版頁高度改變時改走整頁，避免留下舊頂端。
- 電腦端：全 0 時豎排繪製與前版逐像素相同；未實機驗證。

## 無名 koko157／小紙 kopi93（2026-12-24，Claude）：豎排標點位置加「全選」
- 使用者「發布內測」。無名 run-221、小紙 run-111；正式版未動（koko155／kopi91）。下一號 koko158／kopi94。
- 16 格上方加「全選（16 個一起調）」：同加同減 1px，任何一格到 ±20 整組停，差距保留；數值不同時顯示「各自不同」；重置鈕變「全部重置」。儲存格式不變。
- 電腦端以實際點擊處理程式模擬通過；未實機驗證。

## 無名 koko158／小紙 kopi94（2026-12-24，Claude）：±30、底影、淡墨、切分頁
- 使用者「內測」。無名 run-222、小紙 run-112；正式版未動（koko155／kopi91）。下一號 koko159／kopi95。白殼貼紙機＝無名，藍殼＝小紙。
- 標點位置 ±20 → ±30。
- 底影（使用者照片＝標點頁灰底膠囊）：該頁每按一下原本重推整張設定頁（無名 PAGE 表 full、小紙柔和表），改為只推變化像素（無名 fast_text、小紙 crossfade），膠囊改白底（標點、圖片濃淡、字重）。無名收設定頁回正文補一次 GC16（同小紙 kopi85）。
- 淡墨：頁尾 FOLLOW DU 只推黑 7（正文 17～18）。無名頁尾（停手 800ms）改 fast_text 18；小紙停手補清改專用表黑 11／白 10，正文、頁尾分兩輪；小紙狀態列改 crossfade。字緣 gamma 無名 0.8→0.65、小紙 0.5→0.42。
- 無名切分頁：首頁／書架牽涉時底欄整條重推（display_navigation_stale 誤判，推定）。改記住面板上由 ui_nav_draw 畫的底欄雜湊，分頁互切時舊底欄是分頁列就凍結；工具列不受影響。
- 未動：普通翻頁空白處每頁淨推白 12（無名）／13（小紙），無名沒有 DC 補償，仍會養底影；等使用者回覆用哪種翻頁效果。
- 未實機驗證。

## 無名 koko159／小紙 kopi95（2026-12-24，Claude）：切分頁、鎖屏、閱讀設定殘影；短破折號
- 使用者「推」。內測：無名 run-223（4,665,440 B，剩 577,440）、小紙 run-113（3,590,176 B，剩 604,128）；正式版未動（koko155／kopi91）。下一號 koko160／kopi96。
- 短破折號 U+2013 併入「－」那格（兩台）。
- koko158 的底欄修法無效且加重殘影（Claude 的疏失）：點分頁時圖示放大動畫已推到面板，display_navigation_stale 判成底欄換了；koko145 因此一直走 48 相整屏，順便清影，koko158 部分改走 ui37 短表後舊影留下。
- 無名改：①底欄分五格各記雜湊，最多兩格不同仍算分頁列；②app_loop 黑白根頁那條路（koko149 的 stale_footer）改用 display_navigation_replaced，並單獨縮回放大的圖示；③fade_body_present 改書頁文字表（黑 18／白 24），切分頁再接 6／8 相整片補白（不分刷新模式，鎖屏不接），共 45／47 相。無名仍無 DC 補償，補白長期影響待觀察。
- 小紙查出：切分頁擦白（kopi8／9／30）在 KIIKO_PICO_MAIN_CLEAN 後面，正式編譯從未開啟，所以沒生效。新增 display_main_switch_white_waveform（不靠開關，只給切分頁與閱讀工具列），固定 8 相＋留白補白，共 45 相（TURN_PHASE_CAP 上限 45），並記入 s_dc_debt。
- 小紙解鎖：finish_lock_resume／深睡醒來記 display_owe_lock_clean，下一次換頁或翻頁補一次 GC16（會閃一下）。
- 小紙閱讀設定：觸控設定全頁的進出、設定退回工具列改整頁柔和表；工具列開關改補白表。
- 使用者說小紙鎖屏、切分頁、閱讀開關設定三處都有影子；已請他試一次內建「DC 平衡」正向，等結果。
- 只有波形計數與底欄判斷的主機測試，未實機驗證。

## 無名 koko161／小紙 kopi96（2026-12-24，Claude）：快速翻頁補白、票根灰階、鎖屏不閃
- 使用者「推」。內測：無名 run-225（4,666,160 B，剩 576,720）、小紙 run-114（3,590,448 B，剩 603,856）；正式版未動（koko155／kopi91）。koko160（run-224）只編譯未發布，內容併入 koko161。下一號 koko162／kopi97。
- 無名快速翻頁：koko145 翻頁尾端四相白推（含白底）被 koko148／151 拿掉，留白處沒人補，前頁字影留下。新增 display_reader_fast_turn_waveform（fast_text＋4 白，24 相，端點與 koko145 相同，灰邊保留），只給翻頁用。
- 無名票根陰影／進度條變深（Claude 在 koko159 改壞）：fade_body_present 與鎖屏共用，被換成書頁文字表；該表的灰只對白→灰校準，淺灰／黑→灰少了先推白。鎖屏改回 ui37；切分頁用 tab_switch_waveform（目標 0／15 取文字表、灰目標取 ui37）。勿把 DISPLAY_READER_GRAY_TEXT 直接用在有灰階的畫面。
- 小紙鎖屏票紙白底斑駁：拿掉 kopi89 對整張票紙的 12 相純推白，只對由字變白的像素多推 8 下；鎖屏維持淡入不閃（使用者明確要求，勿加回 GC16）。鎖滿 10 分鐘、進深睡前若沒做 DC 平衡，對票紙做一次 GC16（電量 ≥15%、無密碼鎖、每次鎖屏一次）。
- 待查：無名充電停在 99%，等使用者提供 battery-log CSV。
- 未實機驗證。

## 無名 koko162／小紙 kopi96 正式版（2026-12-24，Claude）
- 使用者「推內測＋直接兩個上正式版」。無名內測 run-226（4,666,464 B，剩 576,416）、正式 run-227（v2-koko162-stable.patch，4,666,480 B，剩 576,400）；小紙正式 run-114 pico-stable（3,590,448 B，剩 603,856）。src2/PATCH.txt 目前是 v2-koko162-stable.patch，下次編內測前要改成新的內測 patch。下一號 koko163／kopi97。
- 無名鎖屏／解鎖：原 ui37 變白只推 18，首頁影子留在票紙、票根封面留在首頁（使用者照片）。改 tab_switch_waveform＋display_main_erase_waveform_with_phases 8 相（只推變白像素，共 32，47 相），灰階與 ui37 相同，不閃。
- 無名鎖滿 5 分鐘（維護喚醒回外層迴圈）對票紙 {48,64,588,1024} 做一次 GC16，每次鎖屏一次；密碼鎖、電量 <15%、提示顯示中不做。
- koko162 上正式版時尚未有實機驗證（使用者指定直接上）。舊正式版 koko155／kopi91 的檔案仍在 builds 分支。
- 待查：無名充電停 99%。使用者 2026-12-24 10:14 從 91% 開始充，充滿後提供 battery-log CSV。

## 無名 koko163（2026-12-24，Claude）：底欄殘影
- 使用者「推」，只上內測：run-228。正式版維持 koko162／kopi96。下一號 koko164／kopi97。
- 使用者已裝 koko162，仍有殘影（位置待回報），底欄特別明顯；刪檔後操作列影子留在分頁列上。
- 根因：底欄切分頁時凍結，影子一留就不會消。檔案批次刪除／移動完成、書架管理離開（bulk_return_shelf、bulk_finish）只回 PAGE；改 FULL（與按「取消」相同，會閃一次）。
- 鎖屏／解鎖改 lock_fade_waveform：暗→灰階 14（底欄底色）照變白整段推白 32 再黑推 1，其餘灰階不變。閒置 5 分鐘清理改整個畫面。
- 若整屏 GC16 後影子還在＝面板累積淡影，考慮把無名 DC 平衡加回（koko31 依使用者指示刪除，需先問）。
- 無名充電記錄（12-24）：正常到 100%（10:39，4.308V／421mA），顯示 100% 時尚未充飽；昨日停 99% 未重現，暫不改。
- 未實機驗證。

## 無名 koko164（2026-12-24，Claude）：AI 快捷鍵介面
- 使用者「推內測」，依 Muse 的圖：run-229（4666464 B）。正式版維持 koko162／kopi96。下一號 koko165／kopi97。
- main/ui/ui_ai_menu.c：狀態列下（y 80～308）整條白底、下緣細線，取代毛玻璃；四格（全刷、前光、首頁、不設），書籤不再列出但 APP_AI_BOOKMARK 編號保留、舊設定仍有效。
- 標題與「選擇短按功能」用 ui_text_box 23 級、框高 44，與閱讀工具列同規則；書內借 app_font_begin_ui_chrome 用系統字體，畫完還原（ui_kit 新增 ui_text_system_scale／ui_text_system_font 讀取狀態）。
- tools/metalio_ai_host_test.py 的面板斷言仍是舊版面，未更新（該測試在修改前就編不過）。
- 主機模擬：點擊對應、底圖還原、狀態還原通過；未實機驗證。

## 無名 koko165／小紙 kopi97（2026-12-24，Claude）：新書自動上架、直排用語
- 使用者「推」。內測：無名 run-230（4669520 B）、小紙 run-115（3592928 B）；正式版維持 koko162／kopi96。下一號 koko166／kopi98。
- 使用者要求：台灣用語「直排」，介面與對他的說明都不用「豎排」。
- 自動上架：新增 main/book/book_autoshelf.c（兩台相同），紀錄 <媒體>/.kiikoread/shelf-seen-v1＝上次完整掃描時卡上的書（路徑雜湊）。scan_shelf 掃到沒看過的書就加入 bookshelf-v1；看過但不在清單＝使用者移除，不加回。掃描中斷或不完整不寫入。
- 第一次（沒有紀錄檔）全部上架，含以前移除過的（使用者選擇）。本機刪檔 book_store_delete → forget；改名／搬移 app_files → moved。沒用過的卡不再跳匯入提示；使用者自己清空書架仍會問。
- 主機模擬 12 項通過；未實機驗證。

## koko166（2026-12-24，只有無名）
- 使用者回報無名按下連線後很久才連上。開 Wi-Fi 前內部記憶體低於 92KB 會先等，最多 4 秒；koko155→165 靜態內部記憶體多用約 1.9KB。
- display_reader_waveform.c 的刷新表改放外部記憶體（READER_LUT_ATTR），數值不變；Wi-Fi、熱點、OTA 程式未改。
- 原因尚未在實機證實。小紙維持 kopi97。
- 無名 run-231（4669520 B），map 實測 dram0.bss 92416 → 80640，退回 11776 B。只上內測；無名正式版維持 koko162。
- 使用者「小紙 正式版發布」：kopi97 上正式版（run-115 pico-stable，3592928 B），發布時實機驗證尚未回報。下一號 koko167／kopi98。

## koko167（2026-12-24，只有無名）：解鎖後底欄殘影
- 使用者照片（koko166）：本體乾淨，底欄留著票根尾行與鋸齒邊。解鎖時底欄灰階 14：由白 B13/W10、由黑 W32/B1（koko163 改的），落點不同。
- 新增 unlock_fade_waveform：目標 14 與 15 同推法，來源 14、15 不推；鎖屏方向仍用 lock_fade_waveform，票根陰影不變。
- 一般解鎖每 3 次欠一次清潔（display_request_unlock_fade），下一次換頁或翻頁做 GC16；淡入後 1.5 秒內不做。原本只有深睡醒來會欠。
- 未實機驗證。若全刷後同位置仍有字＝面板累積淡影，再問使用者是否加回 DC 平衡。小紙維持 kopi97。
- 使用者「推」：無名 run-232，只上內測；正式版維持 koko162／kopi97。下一號 koko168／kopi98。
- 使用者「正式版上」（2026-12-24 13:01）：無名 koko167 上正式版，run-233（4670048 B），只差 KOKO_OTA_CHANNEL_STABLE 1；發布時實機驗證尚未回報。目前正式版 koko167／kopi97，內測版相同。
- src2/PATCH.txt 目前指向 v2-koko167-stable.patch，下次編內測前要改回非 stable。舊正式版 koko162／kopi96 仍在 builds 分支（run-227、run-114）。

## 無名 koko168／小紙 kopi98（2026-12-24）：Wi-Fi 連線與本機檢測
- 使用者：小紙按連線後很久才連上，以前（6x～8x）很快，存 3 組網路。比對：小紙 Wi-Fi 程式、設定、更新、藍牙 kopi53→97 完全相同，靜態內部記憶體 140656（kopi77）→135424（kopi97）。推測是 kopi14 的連線前掃描（兩組以上才會啟動），未證實。
- kopi98：start 路徑直接連最近那組；連續兩次 NO_AP_FOUND 才在同一輪換下一組已確認的網路（wifi_try_next_saved），連上才 store_credentials；全都找不到回原本那組。最近那組是閱讀器熱點、以及背景對時仍照舊先掃描。
- 兩台本機檢測新增上次連線各段耗時（read_pico_transfer_link_report，只在 RAM）。無名連線方式未改。小紙本機檢測頁行距 56→46。
- 未實機驗證。小紙 kopi53 的省記憶體模式（內部 <100KB 關 AMPDU）尚未比照 koko110 改，看使用者回報的「省記憶體模式」再決定。
- 使用者「好發布內側」：無名 run-234、小紙 run-116，只上內測；正式版維持 koko167／kopi97。下一號 koko169／kopi99。

## 無名 koko169／小紙 kopi99（2026-12-24）：直接連線、省記憶體門檻、小紙電量日誌
- 使用者照片實測：無名 koko168 5.5 秒（掃描 2.0、準備 0.0、連線 2.6、拿位址 1.0，102/32K）；小紙 kopi98 3.7 秒（掃描 0、連線 2.5，99/31K，省記憶體模式，連上後 73K）。
- koko169：無名比照 kopi98，直接連最近那組，找不到才換下一組。本機檢測用語改「軟體重啟」「代號」。
- kopi99：wifi_init_lowmem 門檻 100K→90K，start 路徑 NO_MEM 才退回；本機檢測分兩頁（電量與 WiFi／睡眠紀錄）；新增 main/battery_log.c（小紙版：無電流讀數，用原始百分比淨變化；NVS rp_batlog；預設關閉；鎖屏取樣搭既有輪詢）。
- 未實機驗證。留意小紙 OTA／Readest 下載時記憶體。
- 使用者「內側」：無名 run-235、小紙 run-117，只上內測；正式版維持 koko167／kopi97。下一號 koko170／kopi100。
- 使用者「發布正式版」（2026-12-24 15:22）：無名 koko169（run-236）、小紙 kopi99（run-117 pico-stable）上正式版；發布時實機驗證尚未回報。正式版與內測版版號相同。前一正式版 koko167（run-233）、kopi97（run-115）檔案仍在 builds 分支。
- src2/PATCH.txt 目前指向 v2-koko169-stable.patch，下次編內測前要改回非 stable。

## 無名 koko170（2026-12-24）：深睡醒來自動跳書架
- 使用者：首頁鎖屏，熟睡後打開自動跳書架；沒有碰音量鍵。恢復上下文（tab）存取正確，排除。
- 漏洞一（較可能）：metalio_ft6336 的 pending_press 會鎖住開機途中的一次按下，首次 cst836u_read 才回報，手指已離開也算；以驅動程式碼模擬重現。首幀後先讀掉，仍壓著則需放開。
- 漏洞二：音量鍵事件佇列在深睡開機與一般解鎖都沒清，首頁 KEY_3＝下一頁＝書架。首幀後清佇列；metalio_volume_sample 需先看到放開才算（volume_armed）。
- 本機檢測新增「開機時略過」「開機後第一次切頁」來源。未能確定使用者那次的觸發來源；未實機驗證。小紙未改。
- 使用者「推」：無名 run-237，只上內測；正式版維持 koko169／kopi99。下一號 koko171／kopi100。

## 無名 koko171（2026-12-24，Claude）：每次解鎖後補清
- 使用者回報解鎖後底下都有殘影；提供兩案後選 A：解鎖仍淡入不閃，每次解鎖後第一次換頁或翻頁做一次 GC16（koko167 原為每 3 次）。淡入後 1.5 秒內不做的限制保留，延到下一次。
- 停在同一個分頁的背景重畫不算換頁，不會自己閃（app_present_impl same_root）。
- 使用者未明說手動全刷後影子是否消失；若補清後同位置仍有影子＝面板累積淡影，再問是否加回 DC 平衡。
- 無名 run-238（4674992 B），只上內測；正式版維持 koko169／kopi99。未實機驗證。下一號 koko172／kopi100。

## 無名 koko172（2026-12-25，Claude）：快速翻頁灰邊回白少推
- 起因：使用者轉來 Muse 的殘影報告（2026-12-25），對照原始碼計算波形表後，使用者說「先做」。其餘提案（文字端點化、DU 中清理、無名 DC 記帳）未拍板，未做。
- 計算：無名快速翻頁（24 相）白→灰→白一輪淨推白 10～15 下（小紙 kopi91 後是 5 下）；空白每翻一頁 +4。GC16 淨推力約 0，清得掉可見影子，還不了累積偏置。
- 改 display_reader_fast_text_waveform：灰→白改為「白→該灰」黑推數＋5（來源 1、2 階為 12），只減不增；含翻頁尾端 4 相補白後，一輪淨 9～11 下。相數、黑白端點、灰→黑、停下補清不變。標點頁與頁尾共用這張表，也一起變。
- 風險：週期 GC16 後的真灰邊推得較少，舊影可能清得較淺；待使用者照片比對。未實機驗證。
- 抗鋸齒關閉時文字已是純黑白（兩台都有開關），端點化可直接用它量測。
- 無名 run-239（4675168 B），只上內測；正式版維持 koko169／kopi99。下一號 koko173／kopi100。

## 無名 koko174（2026-12-25，Claude）：翻頁效果四檔
- 使用者要求：原「快速」改當「普通」，新「快速」為 20 相，新增「超快速」14 相；按鈕依使用者的圖：水波紋、普通、快速、超快速，四格同寬同字級、未選白底。只做無名。
- 存的編號：0 普通、1 水波紋、2 快速、3 超快速（KIIKO_BOARD_READER_TURN_EFFECT_MAX=3）。注意小紙備份的 3 是它的「快速」，還原到無名會變「超快速」。
- 波形 display_reader_turn_speed_waveform：普通沿用 24 相；快速把 4 下補白併入換字段（黑白各 18）；超快速每像素封頂 13（黑白各 13）。三檔黑白來回淨 0，空白每頁 +4。三檔停下 0.9 秒都做 6 相等量補清。
- 舊的普通（gl37 柔和表）不再使用；reader_body_grays 改回 false，字緣灰階與原「快速」一致。
- 估計每相約 12 毫秒：普通約 0.29 秒、快速約 0.24 秒、超快速約 0.17 秒（未實測）。
- koko173 只送編譯後取消，未發布，號碼跳過。無名 run-241（4675760 B），只上內測；正式版維持 koko169／kopi99。未實機驗證。下一號 koko175／kopi100。
- 待使用者回覆：koko172 照片中底欄票根殘影，拍照前是否切過分頁；是否把透明票根縮短到底欄上方。

## 無名 koko176／小紙 kopi100（2026-12-25，Claude）：翻頁效果選單、下載、CSV 預覽
- 無名：翻頁效果依 Muse 報告（2026-12-25）改為一列＋按鈕展開四項（水波紋、普通、快速、超快速），說明字級為名稱 0.8 倍；選中項黑圓勾，選完保持展開，換分頁或重開面板先收起。取代 koko174 四格橫排。卡片底固定，展開時面板頂端往上長。說明文字依使用者要求由 Claude 改寫。四檔行為同 koko174。小紙仍是三鈕。
- 兩台：GET /file-download?path=，網頁檔案清單每個檔案有「下載」。與上傳共用進出鎖；設定備份（檔頭 PICOSET，含 Wi-Fi 密碼）不提供下載。
- 兩台：檔案頁點 .csv／.tsv 唯讀預覽（file_csv_view.inc），上限 1 MB，第一欄固定，左右滑換欄、上下滑或按鈕換頁。
- koko175 只編譯未發布，內容併入 koko176。
- 無名 run-243（4683376 B，剩 559504）、小紙 run-118（3611920 B，剩 582384），只上內測；正式版維持 koko169／kopi99。未實機驗證。下一號 koko177／kopi101。

## 無名 koko179／小紙 kopi102（2026-12-25，Claude）：網頁台灣繁體、小紙選單、超快速 0.1 秒、耗電記錄
- 兩台傳書網頁 upload.html 與伺服器回應的錯誤訊息全改台灣繁體；依使用者要求拿掉狀態列簽名、鎖定畫面桌布、上傳圖片三欄（端點保留未刪）。以 Chromium 測過下載、上傳、取代、重新命名。tools/transfer_web_host_test.js 仍是舊文字與舊欄位，未更新。
- 小紙：翻頁效果改展開式選單，三項（水波紋、普通、快速），只改介面，速度與波形不變；使用者說超快速之後再加。
- 無名：超快速由 14 相改 8 相（每像素封頂 8 下，約 0.1 秒，未實測），停手補清改 10 相，合計 18；普通、快速不變。
- 無名耗電（使用者 12-23～12-25 的 CSV）：使用中平均約 103 mA、中位 92；淺睡 -8 mA。鎖屏以電壓估：12-24 06:53～08:22 約 2 mA，但 13:18～14:52 約 33 mA（98→95%）、15:22～16:32 約 28 mA。兩段異常的鎖屏前幾分鐘都有較高電流（171／218 mA，疑似用過 Wi-Fi，未證實）。CSV 沒有睡眠結果，查不出原因。
- battery_log 新欄位：bright、wifi，解鎖列另附 lock_s、asleep_s、tries、fails、err、deep（0 只有淺睡、1 有進深睡、2 鎖屏中重開）。當天已有的 CSV 表頭是舊的，新欄位接在後面。NVS 暫存鍵改 deep2。
- 時鐘：25 日記錄時間比實際快約 10 分鐘，原因未查。
- koko177／178、kopi101 只編譯未發布，內容併入本版。
- 無名 run-246（4678912 B，剩 563968）、小紙 run-120（3607296 B，剩 587008），只上內測；正式版維持 koko169／kopi99。未實機驗證。下一號 koko180／kopi103。

## 無名 koko180／小紙 kopi103（2026-12-25，Claude）：間隔點置中、翻頁效果說明細線
- 無名：四張卡片副字與直排標點位置等說明的間隔號統一用「．」。沉底的原因在 ttf_font.c rasterize_glyph：量「中」的字框前沒先載入輪廓，量到 0，點就落到基線；改成先 pack_glyph_tree 再量。書中人名間隔點走同一段，也會跟著置中。
- 小紙：翻頁效果展開卡直接呼叫 ui_text_fixed_vc，會多加 6 級筆畫（kopi17），小字糊成粗體。改成先 ttf_font_chrome_begin，與 ui_text_box 的其他文字同粗細；選項名稱與說明都變細。
- 無名 run-247（4679024 B，剩 563856）、小紙 run-121（3607296 B，剩 587008），只上內測；正式版維持 koko169／kopi99。未實機驗證。下一號 koko181／kopi104。

## 無名 koko181／小紙 kopi104（2026-12-25，Claude）：膠囊加減、移動檔案、刪推薦設定
- 依 Muse「膠囊加減統一改版報告」修訂版（細扁、無圓框、一條兩項）。共用 main/apps/book_reader_capsules_ui.inc（畫面、命中）與 book_reader_capsules_runtime.inc（觸控、套用），取代原滑桿與三顆按鈕；reader_slider_*、indent_hold、s_font_pending_px 已刪。
- 排版頁四排：字間距／縮排微調、行距／段距、左右／上下頁邊距、數字位置／首行縮排。首行縮排保留（微調要有縮排才作用），放第四排右半；使用者尚未表示意見，示意圖是數字位置整條寬、沒有首行縮排。
- 點按只改暫存值並局刷該膠囊（只推有變的像素），停手 0.6 秒或離開該頁才在 on_tick 重排存檔一次。長按連續；行距、縮排微調、字型大小按久了每次 5、10。到頂停住、符號變灰。左右頁邊距固定每次 6px，不再依字格寬去重。
- 無名新增 bk_vdigit（±14、每次 2），在 vertical_punct_shift 內套用，正立與橫躺數字都動，墨跡不超出刷新範圍。
- 閱讀線 ±20：index 0..20 中心 10，新鍵 bk_rule_y3／x3／bk_rule_saved3；沒有新鍵時由舊鍵 +3 搬過來，舊鍵不動。小紙只有上下。
- 備份完整檔升為 PICOSETS（v28），多 9 位元組區塊：閱讀線上下／左右、已存預設、數字位置、上下頁邊距；相容檔仍為 PICOSETP。主機測試過：舊鍵搬移、新備份還原、舊備份由新韌體還原、新卡由舊韌體還原。
- 小紙書內自帶字型／抗鋸齒卡改無名版式。兩台按鍵控制刪推薦設定 1／2，面板頂 532；無名電源鍵翻頁與「閱讀工具欄」同框同字級。
- 傳書網頁：眉標改 TRANSFER；檔案列加「移動」與勾選多個一起移動，沿用 POST /files 的 rename（跨資料夾），閱讀進度走 notify_sd_move_tree。以 Chromium 對假伺服器測過。
- 閱讀線、膠囊的畫面以主機繪製檢查過 100%／190% 系統字號；觸控邏輯以主機測試。未實機驗證。
- 無名 run-248（4675152 B，剩 567728）、小紙 run-122（3607152 B，剩 587152），只上內測；正式版維持 koko169／kopi99。下一號 koko182／kopi105。

## 無名 koko183／小紙 kopi106（2026-12-25，Claude）：膠囊字放大、好按、小紙觸控校正
- 使用者規則：小紙／無名的修改要等他說「開始」才動手；進行中追加的項目併入同一版。
- 膠囊：文字設定與閱讀線改用標點位置頁的字框（值 54、說明 42 高）；排版頁值 1.5 倍、說明 1.2 倍，膠囊高 92。文字設定四張卡片縮矮，面板頂不變。排版面板頂 508。
- 觸控：標籤列＋膠囊＋下方小字整塊可按，左半 −、右半 ＋（恢復鍵除外）；手指碰到就算一次，不等放開；停手 1 秒才重排。
- 閱讀線：樣式三格與範圍同高同款，拿掉「不顯示」與示意線；拿掉「儲存閱讀線格式」，手勢開關沿用上次樣式與目前的範圍、位置。面板頂 無名 522、小紙 690。
- 小紙觸控校正：使用者回報觸控點整體偏下（未量測）。設定→更新與恢復→螢幕顯示設定→觸控校正，點五個十字，算出左右／上下各兩端的偏移（線性內插、端點外不外推、每軸上限 90px、兩點差超過 40px 或中心差超過 32px 要求重做）。存在獨立 NVS 區 touch_cal，恢復出廠不清除、不進備份；在 cst836u_read 套用，y≥1300 的實體鍵區不動。
- 小紙分頁列「排版／翻頁／手勢」可按範圍 46→82px，外觀不變；直排標點說明用 ui_text_set_thin(4) 收細。無名分頁列改白底框線。
- koko182 只編譯未發布；kopi105 編譯失敗（CI 取原始碼步驟的 `git status | head` 遇 SIGPIPE，exit 141，與程式無關，偶發），內容併入本版。
- 主機測試過：膠囊加減、到頂、長按、命中不重疊；校正計算 2 萬組隨機值最大殘差 11px；閱讀線開關與備份還原。未實機驗證。
- 無名 run-250（4673696 B，剩 569184）、小紙 run-124（3609680 B，剩 584624），只上內測；正式版維持 koko169／kopi99。下一號 koko184／kopi107。

## 無名 koko186／小紙 kopi109（2026-12-25，Claude）：畫面電壓校正、連上 WiFi 對時、閱讀線合一
- 無名「畫面電壓校正」（設定→顯示）：main/apps/panel_vcom_page.inc。VCOM -1.20～-1.60V、每次 0.02V；每調一次先全刷黑白格再全刷比較頁。只改執行中的值，按儲存才寫 NVS metalio_hw/vcom_mv；離開、鎖屏、換頁、重開機都回到已儲存的值，不寫 TPS65185 OTP。預設仍 -1.50V。小紙開機由 PMU 讀出廠校正值，不需要。
- 對時：koko43／小紙 2.0 關掉的背景對時改成「使用者打開 WiFi 並連上後對時一次」。不自己開 WiFi、不定時重複；失敗隔 20 秒再試、最多三次；十分鐘內斷線重連不重複。傳檔中先等。無名自動對時直接連固定 IP（Cloudflare／Google），避免 DNS 卡住關 WiFi；手動對時仍用台灣伺服器。裝置熱點沒有外網，不處理。
- 閱讀線：無名左右／上下兩項合成「線條位置調整」，直排左右、橫排上下，新鍵 bk_rule_pos，沒有時以原左右位置搬過來；小紙本來就是這樣，改名。新增「線條深淺」bk_rule_fade 0..8，原本 0x50＝67% 黑為最深，每階淡一級到 13%。備份升 PICOSETT（v29）多 5 位元組；v28 無名備份以左右位置為準。小紙面板頂 690→522。
- 排版頁：第一排 字間距／數字位置，第四排 首行縮排／縮排微調。
- koko184、koko185、kopi107、kopi108 只編譯未發布，內容併入本版。
- 主機測試過：電壓頁邏輯、對時時機、閱讀線搬移與備份還原、命中不重疊、畫面繪製。未實機驗證。
- 無名 run-253（4677168 B，剩 565712）、小紙 run-127（3611024 B，剩 583280），只上內測；正式版維持 koko169／kopi99。下一號 koko187／kopi110。

## 無名 koko187／小紙 kopi110（2026-12-25，Claude）：對時、關 WiFi、閱讀設定、返回、鎖屏殘影、本機檢測兩頁
- 對時：koko186／kopi109 的自動對時實際上沒有跑過。app_loop 在 WiFi 開著時每圈重設 last_input_ms，「閒置 1.5 秒」永遠不成立。改用 last_touch_ms（真正的觸控時間），並拿掉藍牙翻頁器連著就不對時的條件。成功後 ui_nav_status_invalidate() 重畫狀態列；「日期與時間」頁顯示自動對時結果與錯誤碼。
- 離開連線頁（app_transfer 的 WiFi 設定入口）關 WiFi：app_time_service_close_wifi_when_done()，等對時收尾最多 20 秒，更新／Readest／字型／封面工作進行中先等。下拉面板開的 WiFi 仍是閒置 2 分鐘。
- 閱讀面板共用 reader_sheet_gesture()：左上角 180×92 碰到就返回，同一根手指後面的事件吞掉；點面板上方內文先走各頁返回（存未存的值）再全部收起。
- 閱讀設定：拿掉文字設定卡；排版設定｜圖片濃淡、閱讀顯示｜閱讀線。閱讀顯示六項三排，章節題頭取代圖片濃淡。標準與新機預設：字型大小 60、段距 0%。已存的值不動。
- 鎖屏殘影：由字變白的像素多推白 8→14 下，鎖屏與解鎖都是，不閃。無名波形 47→53 相；小紙解鎖第一張由 display_request_unlock_erase() 換表。無名新增「清除殘影」（更新與恢復，display_screen_clean，六次黑白後重推）。
- 無名本機檢測照小紙分兩頁，行距上限 46，底部按鈕切換，內容區到 y=992，仍可捲動。
- 主機測試過：對時與關 WiFi 的時序（用 app_loop 實際條件式）、15 個面板的返回與點內文、角落不壓按鈕、畫面繪製。波形與殘影效果未實機驗證。
- 無名 run-254（4680112 B，剩 562768）、小紙 run-130（3612576 B，剩 581728），只上內測；正式版維持 koko169／kopi99。下一號 koko188／kopi111。
- 發布規則：清單 notes 最多 383 位元組（UTF-8，韌體緩衝 384），超過整份清單會被判無效。koko187 首次發布 417 位元組，無名 OTA 失敗；縮短後以同一個 bin 重發。發布前先量位元組數。

## 無名 koko188／小紙 kopi111（2026-12-25，Claude）：殘影模式六選一、無名畫面顯示設定
- 殘影模式（NVS `ghost_mode`，不進備份）：流暢＝使用者原設定（預設）；短刷補清＝每 5 頁整頁短刷、每 20 頁 GC16；黑白字＝暫停抗鋸齒、每 20 頁 GC16；票根清刷＝每 10 頁 GC16、鎖屏只閃票根區；原廠＝每 15 頁 GC16、鎖屏閃兩次解鎖一次；最乾淨＝黑白字、每 5 頁 GC16、鎖解同原廠。介面共用 main/apps/ghost_mode_page.inc。
- 短刷波形自行推導：黑字先白 18 再黑 18，留白補白 8（無名以 NORMALIZE GL37 為底），未使用 EDCBook 或其他韌體的波形。只在純文字頁跑。
- koko187／kopi110 多推的白相已拿掉（使用者回報無效），鎖屏漸變回到 47 相。
- 小紙原「低殘影」開關移除；流暢內仍沿用原開關值（開啟者每 10 頁 GC16）。
- 無名新頁「畫面顯示設定」：殘影模式、畫面修復（取代清除殘影）、DC 平衡、觸控校正（NVS ns `touch_cal`，套在 metalio_ft6336.c 的 sample_ft）、畫面電壓校正（由顯示頁移入）。無名觸控晶片為 FT6336U，小紙為 CST836U。
- 主機測試過：頁面繪製與操作、模式保存、波形表推動次數。所有波形、修復、DC 平衡、觸控校正未實機驗證。
- 無名 run-255、小紙 run-131，只上內測；正式版維持 koko169／kopi99。下一號 koko189／kopi112。

## 無名 koko190／小紙 kopi113（2026-12-25，Claude）：書內小字、粗體、斜體；小紙畫面電壓校正
- html_text：每層標籤算出字族、字級（含繼承）、粗、斜、上下標，寫進 run 表；支援 font 縮寫、關鍵字字級、!important、CSS 註解；規則上限 64→512；修正 body 規則蓋掉上層字族。
- 字級基準：每次解析以主要內文（字數最多的字級）為 100%，對應使用者字級，其餘照比例。整段小字連行距一起縮；行內放大字上限為行距。
- ttf_font：run 帶樣式與比例。粗體用筆畫外推 14/16px，斜體點陣傾斜約 12 度；字型檔本身有粗／斜就用檔案。直排小字在欄內置中。
- book_epub：@font-face 同字族可分粗、斜；修正 epub_preload_faces 在選擇器裡找 font-family、從未生效；章節 <style> 內的 @font-face 也讀；同時最多兩個書內字型檔。WOFF、加密字型不支援。
- 小紙「螢幕顯示設定／螢幕修復」改名「畫面顯示設定／畫面修復」；新增「畫面電壓校正」：以 PMU 原廠值 ±0.20V、每檔 0.02V，存 ESP NVS `panel_vcom/user_mv`，PMU 只讀不寫。
- 殘影模式「最乾淨」註明最耗電。
- 主機測試：自製 EPUB 橫直排兩台繪製；無樣式的書與前版逐點相同；電壓頁儲存、離開、鎖屏還原。電壓與筆畫外觀未實機驗證。
- 無名 run-257、小紙 run-134，只上內測；正式版維持 koko169／kopi99。koko189、kopi112 有編譯未發布，不再使用。下一號 koko191／kopi114。

## 無名 koko191／小紙 kopi114（2026-12-25，Claude）：流暢模式計次清潔
- 只用在殘影模式「流暢」（使用者指定）。每淡出鎖屏 5 次，鎖屏約 8 秒後整個畫面 GC16 一次；8 秒內解鎖留到下次。有密碼鎖、電量 15% 以下不刷。計數只存 RAM，重開歸零。
- 小紙「流暢」：解鎖後第一次翻頁與鎖滿 10 分鐘的清潔改清整個畫面，原本漏掉上下資訊列。無名這兩處本來就清整個畫面，鎖滿 5 分鐘的清潔保留。
- 主機測試過：計次、提早解鎖、其他模式與密碼鎖不觸發。鎖屏中喚醒清潔與殘影效果未實機驗證。
- 無名 run-258、小紙 run-135，只上內測；正式版維持 koko169／kopi99。下一號 koko192／kopi115。

## 無名 koko192／小紙 kopi115（2026-12-25，Claude）：「最乾淨」可開抗鋸齒
- app_settings_ghost_bw_text() 只剩「黑白字」；「最乾淨」照使用者的抗鋸齒設定，其餘（每 5 頁全刷、鎖屏兩次、解鎖一次）不變。選單說明同步。
- 無名 run-259、小紙 run-136，只上內測；正式版維持 koko169／kopi99。下一號 koko193／kopi116。
- 使用者「正式版 推上去」（2026-12-25 22:32）：無名 koko192（run-260，v2-koko192-stable.patch，只差 KOKO_OTA_CHANNEL_STABLE 1）、小紙 kopi115（run-136 pico-stable）上正式版；發布時實機驗證尚未回報。目前正式版 koko192／kopi115，跟內測版同號。前一正式版 koko169／kopi99。

## 無名 koko193／小紙 kopi116（2026-12-26，Claude）：字型大小雙箭頭、無名電量紀錄修正
- 文字設定的字型大小條改「<< < 值 > >>」（±10／±1），觸控為膠囊整條高度的五段，中間不作用；標籤列不再觸發加減。長按 < > 固定每次 1（120 ms）、<< >> 每次 10（240 ms），不再加速。其他膠囊不變。
- 四張卡：欄距 16→8；高度系統字號 100% 維持 99、190% 由 142 改 114；面板頂 190% 由 574 降到 644。
- 無名 battery_log：深睡重開後頭 3 秒電壓有效、百分比還是 0，被記成掉到 0%（本機檢測出現 113%）。改成等 PMU_STATUS_BATTERY_VALID；讀不到由 tick 重試。NVS lockfix 一次性歸零 lock_s／lock_drop，使用中統計保留。
- 無名睡眠紀錄：轉深睡先存 inlock（reserved=3），開機後併入深睡時間（以開機時刻計），滿 30 分鐘才算過夜那次。
- 主機測試過；實機未驗證。無名 run-261、小紙 run-137，只上內測；正式版維持 koko192／kopi115。下一號 koko194／kopi117。

## 無名 koko194／小紙 kopi117（2026-12-26，Claude）：直排數字及英文位置
- 閱讀設定→排版的直排卡：直排標點位置、數字及英文位置調整各一行、不寫說明（列高 66／60／60，總高 198→186）；直排關閉時兩項隱藏、卡高 90→66。
- 新頁 READER_PANEL_ALNUM（頂端 724）：數字調整、英文調整，±30px、每次 2px、各自恢復標準。＋往下、−往上，兩者同方向，只在直排正文繪製時套用，不改步進與分頁。說明字 19（同卡片副標）。
- 英文＝A–Z、a–z 與帶符號拉丁字母，連同字母間的撇號、空格整串一起移；數字串同。到頁緣整串停住。0 與 −2 和前一版逐像素相同。
- 排版設定拿掉數字位置，字間距改整條（612 寬），其他不動。
- 儲存：bk_vdigit（舊，夾到 ±14）＋bk_vdigit2（±30）配對，bk_vlatin 新增；舊值直接沿用。備份升 v30（PICOSETU），v28／v29 仍可讀；相容檔不變。
- 主機測試過；實機未驗證。無名 run-262、小紙 run-138，只上內測；正式版維持 koko192／kopi115。下一號 koko195／kopi118。
- 使用者「發布正式版」（2026-12-26 11:29）：無名 koko194（run-264，v2-koko194-stable.patch，只差 KOKO_OTA_CHANNEL_STABLE 1）、小紙 kopi117（run-138 pico-stable）上正式版；發布時實機驗證尚未回報。run-263 補丁是空的、編譯失敗，沒有發布。目前正式版 koko194／kopi117，跟內測同號。前一正式版 koko192／kopi115。

## 無名 koko195（2026-12-27，Claude）：深睡關螢幕電（P05）試驗、過夜紀錄補電量
- 實測基準（koko194）：無名鎖屏 22 時 59 分掉 4.0%（每天約 4.2%，平均約 3.5 mA）；小紙 62 時 37 分掉 1.8%。
- 原廠睡眠會關 P05；koko45 為避開淺睡醒來的電源突波改成不關，koko137 起的深睡沿用。這版只在 esp_deep_sleep_start 前關 P05（metalio_deep_cut_display_rail），淺睡照舊。關掉後先確認共享喚醒線沒有跟著掉，掉了就恢復並停用。
- 保險：NVS mt_slog/rail 0 閒置、1 已關電待確認、2 剛觸發、3 停用。開機原因不是深睡醒來／POWERON／SW／USB／JTAG 就停用，之後深睡維持供電。停用後沒有介面可重開，要清 rail 鍵。
- app_sleep_log_t 後面加 soc_lock、soc_unlock、rail、spare；舊長度照讀。app_sleep_log_boot_tick 開機電量算好後收進紀錄。結束那行顯示「有關螢幕電」或「關螢幕電已自動停用」。
- 主機測試過（正常、突波、電壓不足、喚醒線跟掉、I2C 失敗、舊紀錄）；實機未驗證。run-265，只上內測；正式版維持 koko194／kopi117，小紙沒有新版。下一號 koko196／kopi118。

## 無名 koko196（2026-12-27，Claude）：撤掉深睡關螢幕電、突波重開不再封字體
- koko195 實機失敗：深睡醒來 P05 重新送電 → 本次開機「電源突波（代號 14）」，按一下解不開，且字體變內建。**這塊板子深睡、淺睡都不要切 P05。** metalio_hw 已與 koko194 完全相同，睡眠流程同 koko194。
- 字體變內建的原因：第一次開機寫了 starting=1 後突波重開，第二次被當成資產載入失敗，整次開機進 recovery（不是記憶卡慢）。改成 PWR_GLITCH／BROWNOUT 造成的中斷不算，連續最多放過兩次，第三次照舊進保護；panic、斷電照舊。
- 保留過夜紀錄電量（soc_lock／soc_unlock）。NVS mt_slog/rail 已無人讀取。
- 鎖屏耗電仍是每天約 4%，待找不斷電的方法。未驗證的方向：P05 供電時 SD 腳位在深睡被固定拉低，可能經上拉漏電。
- 主機測試過；實機未驗證。run-266，只上內測；正式版維持 koko194／kopi117。下一號 koko197／kopi118。

## koko197／kopi118（2026-12-27，只上內測）
- 「檔案」頁合併：s_folder<0 就是容量卡＋記憶卡根目錄（清單一頁 7、格狀一頁 6）；三格分類與書本計數移除，無「檔案」標題。
- 子資料夾、搜尋、選擇仍走 s_folder=3 滿版清單，files_home_sync() 在事件後切回首頁並換算頁碼；版面常數 UI_FILES_HOME_*。
- 沒插卡／需格式化只畫容量卡，格式化兩次點擊照舊。
- 主機模擬過（四種字級、點擊、返回、翻頁、選取、搜尋、格式化）；實機未驗證。run-267／run-139；正式版維持 koko194／kopi117。下一號 koko198／kopi119。

## koko198／kopi119（2026-12-27，只上內測）
- 檔案頁：格狀檢視移除；搜尋框改「搜尋」按鈕（搜尋中變「清除」）；排序改按鈕下方的下拉選單，點了就套用。根目錄一頁 7、資料夾一頁 8；根目錄選取／搜尋時也維持 7，頁碼才一致。
- 刪除、改名、移動後用 file_page_keep() 留在原頁，超過則停在最後一頁；搜尋結果分批讀完才套用（s_keep_page）。
- 用語：存储卡／内存卡 一律轉「記憶卡」，无法撤销 → 無法復原（只在繁體轉換表）。
- 對時：ota_online.c online() 連上後先跑 read_pico_transfer_sync_time_brief()（上限約 5 秒，失敗不影響更新，十分鐘內不重複）；time_service_poll 多一個 store 參數，更新中也會把結果寫進 PMU／NVS。重開後第一次連網本來就會對時，已模擬確認。
- 小紙本機檢測第一頁多一行系統時鐘與 PMU 時鐘差（只讀，每分鐘一次）。淺睡慢時鐘是 RC（INT_8MD256），懷疑快 13 分鐘由此累積；等數據再決定解鎖時要不要用 PMU 校正。
- 主機模擬過；實機未驗證。run-268／run-140；正式版維持 koko194／kopi117。下一號 koko199／kopi120。

## koko199／kopi120（2026-12-27，只上內測）
- 起因：無名底欄留票根鋸齒影；電壓校正頁（−1.38V 已存）白格乾淨。底欄是灰階 14（0xe0），落點靠中間階；週期清理與切分頁都不驅動底欄。
- UI_NAV_BACKGROUND_GRAY 0xe0→0xf0（底欄、閱讀頁上下欄）；檔案選取、書架管理工具列同改白；標準閱讀頁頂欄底補一條 0x98 細線。
- 副作用：ticket_nav_under()／ticket_paper_rect() 不再認出底欄，票紙整張畫白（底欄已是白，不會整條變動）。
- 使用者選「先只改白底」，未加解鎖後底欄清理；仍有影子時下一版再加。
- 實機未驗證。run-269／run-141；正式版維持 koko194／kopi117。下一號 koko200／kopi121。

## koko200／kopi121（2026-12-28，只上內測）
- 閱讀頁字型選擇：兩欄／三欄格改一排一個（BOOK_FONT_PAGE 9→7，y 420 起每列 96），面板頂固定 270，不再隨字級分兩種。
- 下方分頁列（reader_font_page_button／draw_font_pager）：左右按鈕＋「1 / 4」，樣式同系統字型頁，首末頁只留空框，單頁不畫；上方說明行拿掉頁數；上下滑動保留。
- 名稱靠左單行、仍用各字型自己的字面；放不下才縮小（無名 draw_preview 的兩行斷行移除）。
- 主機模擬過（100／190／200%）；實機未驗證。run-270／run-142；正式版維持 koko194／kopi117。下一號 koko201／kopi122。

## koko201／kopi122（2026-12-28，只上內測）
- 字型清單換頁慢：每頁現開 7 個字型檔。新增 apps/book_font_names.inc：名稱用自己的字型畫一次，4bpp 墨色存 PSRAM 與 `/sdcard/.kiikoread/fontnames/<路徑雜湊>.bin`（檔案大小、時間、字級、粗細、抗鋸齒、名稱不同就重畫，檢查碼擋壞檔）。
- on_tick 閒置 250 ms 後每次準備一款（下一頁→上一頁→其餘）；讀檔途中每 20 ms 看觸控，一碰就中止（ttf_font_draw_with_path_until，只作用在借用槽）。離開字型頁即釋放。
- 小紙不再為了預覽切換正文字型（改借用槽），正文字形快取保留。
- 內建字型固定第一（無名閱讀頁原本沒有，補上）；ttf_font_scan 略過 ui-hanzi.ttf，補字仍照固定路徑開檔。
- 主機模擬過；實機速度未量。run-271／run-144（小紙 run-143 編譯失敗）；正式版維持 koko194／kopi117。下一號 koko202／kopi123。

## 正式版 koko201／kopi122（2026-12-28）
- 使用者：「正式版上」。無名 run-272（v2-koko201-stable.patch，只改 KOKO_OTA_CHANNEL_STABLE 0→1）；小紙 run-144 pico-stable。src2/PATCH.txt 已改回 v2-koko201.patch。

## 2026-12-28 koko202 / kopi123（內測）
- 小紙：時鐘自動校正。深睡時主機斷電、由電源晶片走時間（實測約快 17 秒／小時）；以兩次網路對時（累計 6 小時以上、其中睡 3 小時以上）學出快慢，開機取回時間後扣回並寫回晶片，上限 1%。NVS `kiiko_clock`：`drift`、`off_from`。
- 小紙：PMU 報充滿時，電壓須連續 60 秒 ≥4.09V 才承認，否則最多 99%。
- 小紙：鎖屏掉電改用鎖屏前後電壓換算（NVS `rp_batlog/drain`），累積 6 小時後顯示。
- 無名：深睡醒來先讀一次 BQ27220 電流（0x0C/0x14/0x1A）並記剩餘容量（0x10），睡眠紀錄頁與電量日誌新增欄位；不改睡眠流程。
- 皆為模擬測試，未經實機確認。

## 2026-12-28 koko203 / kopi124（內測）
- 註號（連結或上標，內容只有註／數字／符號）改小字：直排畫在兩列中間、不佔行內位置；橫排 60% 上標。`html_text_t.marks`、`book_layout_set_marks`。
- 註解卡片 `apps/book_note_card.inc`：直排直式、橫排橫式；放不下換邊、加寬、分頁。每章註解由 12 個改為動態配置；錨點只包住編號時改取整段。
- 直排英文段（`TTF_STYLE_SIDE`）整段橫躺、標點半形、單字不切斷；包住整段的括號維持全形。
- 圖片放大關閉（`READER_IMAGE_ZOOM_ENABLED 0`）。無名 `TTF_COVER_GAMMA` 0.65→0.5。
- 皆為模擬測試，未經實機確認。

## 2026-12-28 koko204 / kopi125（內測）
- 註解：單則上限約四千字（`HTML_NOTE_BYTES`）；別章註解開頭的冒號拿掉；相鄰註號上下排；列尾標點後的註號不再產生空白列。
- 直排：`1/2`、`3.14`、`10:30`、`85%` 等數字加符號整串橫躺；短數字不拆到兩列；橫躺段後接漢字補間距。
- 皆為模擬測試，未經實機確認。

## 2026-12-28 koko205 / kopi126（內測）
- 直排括號、引號一律佔滿一格；半形 [ ] ( ) 包數字或中文時畫全形；四位數年份後面接月份時立著（TTF_STYLE_STAND）；數字串與後面的 ：？！； 分開置中；無名正立數字改用漢字墨跡中線（GAP 12→2）。
- 直排標點位置 16→18 格（【】），NVS 舊 16 格照讀。
- 註解卡片：頁尾左右按鈕，直排左＝下一頁；到頭不繞回。
- 書架：小紙 on_enter 補 `s_scan_pending = !reuse`；等封面上限 8 s→2.5 s（兩台）。
- 推力帳本 dc_ledger.inc：翻頁多推的白記帳（NVS kiiko_epd/dc_owed），定期清潔前加同量黑相還清（上限 80 相）；小紙「普通」空白每頁 13→4 下；小紙鎖屏平衡還足量。
- 小紙翻頁效果 ID4「超快速」8 相，停下補 10 相；備份檔存成 3。
- 電壓校正頁：整頁清一次後，左半格用翻頁波形來回三次。

## 2026-12-28 koko206 / kopi127（內測）
- 沒有封面的書：書架清單用實心狐狸 51×70、管理／匯入圖示檢視用線條狐狸 126×170（`book_cover_fox.inc`，1 位元）；還在讀封面時留白，確定沒有才換上狐狸。
- 首頁、鎖屏票根：白底純黑書名（十字內，超過加「…」），作者只列第一位；直接畫在畫面上，不進快取，也不當鎖屏背景。
- 封面快取檔 `template_version` 固定 6，真封面不必重做。
- 小紙鎖屏沒讀到封面時，清記憶體後再讀一次；確定無封面的書不重試。
- 皆為模擬測試，未經實機確認。

## 2026-12-28 koko207 / kopi128（內測）
- 設定／個性化功能新增「書封設定」（NVS `no_cover`：0 圖案＝預設、1 書名文字）；首頁、書架、管理／匯入圖示檢視、鎖屏票根共用 `book_missing_cover_draw`。切換時 `book_auto_cover_font_key` 改變，舊成品自動失效。此設定未放進設定備份檔。
- 小紙充電：尾段慢爬改為兩分鐘內到過 4.15V 且未跌破 4.10V 都算，電壓抖動不再把 20 秒計時清零（原本卡 88%）。
- 小紙本機檢測鎖屏耗電那行縮短，不再超出畫面。
- 皆為模擬測試，未經實機確認。

## 2026-12-28 koko208 / kopi129（內測）
- 書架新增書封大圖示模式（`app_settings_shelf_style()` 0；NVS `shelf_big`）：3×3、封面 176×240 原尺寸、圓角 12、不顯示文字與進度；切換鈕 `shelf_mode_rect`，圖例顯示要切過去的模式。每種模式各自分頁，切換時保留原頁第一本書。搜尋結果跟著模式。
- 管理、排序按鈕左移 80px；分類選單點擊區縮到 x<332。
- 沒有封面的書在大圖示：圖案縮小、下方加書名（`draw_logo_label`）。
- 此設定未放進設定備份檔。皆為模擬測試，未經實機確認。

## 2026-12-28 koko209 / kopi130（內測）
- 大封面讀取（`cover_decode_epub`）：保留量 2MB→1.25MB；放不下或解不開就把原圖分段寫到卡上（`src.tmp`）再邊讀邊縮；都失敗才用已存的小圖放大（`blurry`，不進任何快取）。沒有封面的標記若與已存小圖矛盾，會重讀一次。
- 本機檢測新增「封面讀不到」一行（檔案大小／可用記憶體／錯誤碼）。
- 替代封面排版一次後留成黑白點陣（18 格），看書時釋放。大圖示合併補畫時間加倍；切換時先收現成封面。
- 切換圖例改兩像素線條。
- 無名下拉選單加第五顆「鎖屏」，等同短按電源鍵。
- 皆為模擬測試，未經實機確認。

## 2026-12-28 koko210 / kopi131（內測）
- 大圖示載入：每格先送 `preview` 工作（現成大封面或小圖放大），整頁小圖到齊後才讀書檔；失敗退避重試五次。
- 大封面留在記憶體（`s_cover_stash` 18 張，外存低於 1.75MB 就少留），離開書架、翻頁、切換模式回來直接用；開書時釋放。進大圖示先收齊現成封面再畫第一個畫面。
- 併排模式的背景預熱做完小圖後，接著做大封面（`s_library_warm.grid`）。
- 沒標明封面的 EPUB：meta 指到檔名、guide 封面頁、名稱含 cover／封面的頁、只有一張圖的第一頁；`NO_ART_REVISION` 2，舊標記重查。
- 書封設定第三項「自己加入圖片」（NVS `no_cover`=2、`cover_img`），縮成 252×344 存 `/sdcard/.kiikoread/cover-image.bin`。
- 大圖示右下淡灰陰影 6 點三階；快刷用抖動。本機檢測寫出哪本書、哪一步失敗。
- 皆為模擬測試，未經實機確認。

## koko211 / kopi132（內測，2026-12-28）
- 封面：書檔打不開或封面頁讀取失敗不再當成「沒有封面」；確認兩次才寫 noart 標記（NO_ART_REVISION 3，舊標記作廢）；讀大封面前先放掉離開畫面的封面。
- 書架大圖示陰影 6→10 px、五層。挑圖頁／桌布頁自動換行。
- 更新與恢復新增「聲明」頁，系統升級頁加「修改自 kiiko，非官方，請勿商用」。
- README 加聲明，補上原作者授權檔（LICENSE、licenses/、THIRD_PARTY_NOTICES.md）。

## 正式版 koko211 / kopi132（2026-12-28）
- 無名 run-289（KOKO_OTA_CHANNEL_STABLE 1），小紙 run-158 pico-stable。更新說明末行含聲明。

## koko212 / kopi133（內測，2026-12-29）
- 書封「選擇圖片」：一頁 7 張、左右按鈕＋頁數、上下滑動（koko211 漏在 AREA 重繪名單，頁碼變了畫面沒更新）。匯入改看檔頭判斷 PNG、排除 XTH、寫完整才換掉原圖、先顯示「圖片處理中…」。
- 無名「關機睡眠」第三項「保持淺睡」（NVS lock_keep；舊 shutdown=2 視同先淺後深）。電源選單關機仍照 10 分鐘深睡；低於 10% 時 10 分鐘後深睡。
- logo 點陣共用一份（IMAO_SPLASH_LOGO_DEFINE），兩台各省約 41 KB。
- workflow Size report：排除 bootloader／stable，找到不只一份就停，寫 source.txt。

## koko213 / kopi134（內測，2026-12-29）
- 無名：電源選單「關機」一律 APP_SLEEP_OFF（照原本 kiiko），鎖屏睡眠設定不影響；「徹底關機」與「先淺睡」的鎖屏行為相同（10 分鐘後深睡）。
- 直排橫躺英文、數字往左 5px（以字級 60 等比例，side_axis_dx）；小紙單純數字串原本就照墨跡置中，不動。
- 「圖片處理中…」字放大。

## koko214 / kopi135（內測，2026-12-29）
- 直排「數字及英文位置調整」改四條：數字上下、數字左右、英文上下、英文左右（±30、每次 2px），膠囊高 104 → 83。
- 沒有英文字母的橫躺串（10:30、3.14、85%）改跟「數字」設定，含英文的跟「英文」設定。
- 無名：單純數字的上下標準改為原本的 −2px（VERTICAL_DIGIT_BASE_PX）；舊值換算 0→0、其他 +2，新鍵 bk_vdigit3，舊鍵仍存舊刻度。
- 備份升 v31（PICOSETV），多存左右位置；舊備份可還原。

## 正式版 koko214 / kopi135（2026-12-29）
- 無名 run-295（stable patch）、小紙 run-165 的 pico-stable。取代 koko211 / kopi132。

## koko215 / kopi136（內測，2026-12-29）
- 個性化「書架樣式」：平面感（預設）、立體感（NVS shelf_solid，未進備份）。立體感只影響大圖示書架。
- 畫法在 main/apps/book_shelf_solid.inc＋book_shelf_wood.h（648×288、4bpp 木紋，一層重複三次）；app_book.c 以 shelf_solid() 分支接入，平面書架路徑不變。
- 要移除：刪上述兩檔、shelf_solid() 分支與 SETTINGS_SHELF_LOOK。

## koko216 / kopi137（內測，2026-12-29）
- 立體書架：木紋底圖加深（後牆約一階，線條與內側較多）、影子加深、斜邊以 1/256 點覆蓋率修順、淺色書背加深。
- 書背只留書名（solid_title：「 - 」取前段，逗號、頓號只在對得上作者時去掉）。

## kopi138（內測，2026-12-29，只有小紙）
- 立體書架第一次出現在畫面上時走一次完整清理（display_main_transition_settle，提前觸發原本每 12 次一次的清理）；書架內翻頁不清。
- 小紙的 book_shelf_wood.h 與影子比無名淡一階。

## koko217 / kopi139（內測，2026-12-29）
- 立體書架底圖改白底加木紋線（約 1/4 的點有灰），陰影只在後牆上緣與兩側；側面三角形接到層板、層板面加木紋、櫃底收邊。
- 無名的線條比小紙深一階（面板較淡）。書的影子寬 24 → 12。
- 小紙拿掉 kopi138 的「進書架先清一次」（實機無效）。

## 2026-12-29 koko218 / kopi140（內測）
- 立體書架：換頁、從別頁或選單回來、解鎖時先推白色的書再推封面；後牆木紋拿掉（框架層板保留）。
- 從立體書架鎖屏：當次約 8 秒後計次清潔（僅「流暢」、無密碼鎖）。
- 未經實機確認。

## 2026-12-29 koko219 / kopi141（內測）
- 無名 ui_cover_gray：64 以下改用小紙曲線並四捨五入，128 以上不變（深色封面不再全黑）。
- 立體書架：層板下的灰帶與橫線拿掉，改成往下淡出的陰影；替代封面照平面尺寸排版後縮小。
- BOOK_SHELF_ARTWORK_VERSION 6→7。未經實機確認。

## 2026-12-29 koko220（內測，只有無名）
- metalio_jpeg.c：252×344 以內的彩色 JPEG 不走硬解，改軟體直接取亮度（實機硬解灰階疑似紅藍對調）；結果幾乎全黑時改用 JPEGDEC 再解。
- COVER_CACHE_SCHEMA 5→6、BOOK_SHELF_ARTWORK_VERSION 7→8，舊封面快取作廢。
- tools/metalio_jpeg_host_test.py 的 8×8 彩色硬解斷言已不適用，待更新（本機沒有 libjpeg，未跑）。未經實機確認。

## 2026-12-29 koko221（內測，只有無名）
- ui_cover_tones：過半是暗部（<64）的封面，把自己的暗部範圍攤開到 0～6 階並抖動（面板 0～2 階幾乎分不出）；其他封面恢復 koko218 以前的曲線（拿掉 koko219 的暗部調整）。
- 書架整頁快取與封面點陣的鍵加入圖片濃淡。封面快取不作廢。
- 小紙工作樹同步了快取鍵，尚未發版。未經實機確認。

## 2026-12-29 koko222（內測，只有無名）
- 根因：漸進式 JPEG 在主解碼器記憶體不足時落到 jpegdec_gray_fallback（1/2、1/4），JPEGDEC 對漸進式每格只給一點，結果「每格一點其餘全黑」卻回報成功並進快取。改成漸進式只走 lowzag 與固定 1/8。
- metalio_jpeg.c 還原成 koko217（彩色封面恢復硬解）；ui_cover_gray 同 koko217；只有八成以上落在 0～1 階且幾乎沒有亮部的封面才提亮。
- COVER_CACHE_SCHEMA 7、BOOK_SHELF_ARTWORK_VERSION 9。未經實機確認。

## 2026-12-29 koko223 / kopi142（內測）
- 兩台：看書時的定期清潔不再還推力帳（原本每次多全黑最多 80 相，整片黑一秒多），只跑一次平常的 GC16；欠帳達 40 下時改在鎖屏約 8 秒後還，每趟 80、最多三趟（無密碼鎖、電量 15% 以上）。拿掉「欠太多就提早清」。
- 無名：漸進式 JPEG 主解碼器的外部記憶體保留由 2 MiB 改 640 KiB；lowzag 配置失敗時逐檔縮小；只剩 1/8 粗圖時先顯示但不寫快取。COVER_CACHE_SCHEMA 8、BOOK_SHELF_ARTWORK_VERSION 10。
- 小紙：書架整頁快取的鍵加入圖片濃淡。
- 測試樁 list_cover_cache_host_test.py 在發版後補上（只改測試）。未經實機確認。

## 2026-12-29 koko224 / kopi143（內測）
- 使用者標準：閃一下可以；1～2 秒、突然閃、短時間連閃都不行。
- 鎖屏 8 秒的計次清潔與三趟還帳拿掉；改成鎖著沒人用時（無名 5 分鐘、小紙 10 分鐘）一趟 GC16，最多加還 24 相。看書定期清潔最多加還 10 相。小紙 display_dc_auto_balance 刪除。
- 掃描失敗的整頁重來不再 epd_clear 連閃，改一趟完整 GC16；連重來都失敗才用 epd_clear。本機檢測在發生過時顯示次數與時間。
- 檢視圖片頁同樣拿掉 epd_clear。未經實機確認；還帳變慢，長時間連續看書要留意變灰。

## 2026-12-29 正式版 koko224 / kopi143
- 使用者指示上正式版；程式與同號內測相同，只有更新來源不同。

## 2026-12-29 kopi144（內測，只有小紙）
- 原因：display_soften_gray_pair 會把灰階尾段的黑白相位對調，深灰最後往白推的力道剩一半；先變白再放的封面因此約暗一倍。
- 新增 display_main_cover_waveform：只有「白→灰 1～14」還原成校正過的 GL16，其餘與原本相同。用在鎖屏票根最後一趟與立體感書架白底放封面。
- 首頁、平面感、看書翻頁不變。無名不變。未經實機確認。

## 2026-12-29 正式版 kopi144（只有小紙）
- 使用者指示上正式版；程式與內測 kopi144 相同，只有更新來源不同。無名正式版維持 koko224。

## 2026-12-29 koko225（無名測試檔，沒有上 OTA）
- 個性化新增「首頁樣式」：基本、魔法喵、飛機、美術館。NVS home_style 0～3，預設 0。
- 程式在 main/apps/home_styles.inc 與 home_style_art.h（底圖 684×1018、4bpp、zlib，共約 55 KB），版面照目前系統字型量寬。
- 最近讀過三本封面讀齊後一次局部更新。內測／正式清單維持 koko224。未經實機確認。

## 2026-12-30 koko226（無名測試檔，沒有上 OTA）
- 首頁樣式新增 4「彩虹橋」（底圖約 46 KB，三塊路牌與相框的書封都順著角度貼）。
- 個性化：首頁樣式改小房子圖示，書封設定改單本書圖示。
- 內測／正式清單維持 koko224。未經實機確認。

## 2026-12-30 koko227 / kopi145（內測）
- 首頁樣式改成記憶卡 `/首頁樣式/NN_名稱.home`，格式見 patch 內 `tools/home_style/README.md`；程式只留基本。兩台共用 `home_styles.inc`、`home_style_list.h`、`home_look_page.inc`。
- NVS `home_look` 存名稱（空＝基本），舊的 `home_style` 0–4 不再讀。
- 小紙：間隔號 ．‧·・･ 直排、橫排都佔全形格置中（同無名）；個性化加「首頁樣式」。
- 剩餘：無名 400 KB、小紙 422 KB。未實機確認。

## 2026-12-30 koko228／kopi146（內測，Claude）
- 閱讀背景（兩台）：閱讀設定＞排版，「直排」卡上方一排入口；`main/apps/reader_background_page.inc` 列出記憶卡「閱讀背景」資料夾的 JPG／PNG 檔名（不讀圖），一頁 8 個可換頁，濃淡三檔（NVS bk_bglv）。關掉選單後才解圖；解不開就改回無背景並提示。
- `ui_reader_background.c` 改成底圖照畫面緩衝排列、整個位元組疊圖。內文下方有圖案的點超過 2% 才走灰階翻頁，花邊型照一般文字頁；預畫下一頁不再因為有背景而停用（快取只存文字）。選了背景時沒有水波紋。
- 水波紋（兩台）：八條每三拍起一條，頭尾差約 0.2 秒。小紙拿掉「低殘影開時不用水波紋」。無名水波紋每頁對空白多推白 6 下，記進直流帳。
- 首頁樣式沒有改。主機測試過；實機未驗證：水波紋觀感與殘影、讀圖時間、有背景時的翻頁速度與殘影。

## 2026-12-30 koko229／kopi147（內測，Claude）
- 選了閱讀背景也有水波紋：無名改用 29 相完整灰階表分 8 條推（不壓成四階），小紙用原本的 41 相表；兩張表 0～14 階等灰完全不驅動，底圖不會跟著閃。插圖頁仍無水波紋。
- 閱讀背景選單上方改寫「圖片放在記憶卡「閱讀背景」資料夾」。
- 待修（使用者回報，還沒動手）：小紙連完電腦後介面字全部不見。原因：`usb_storage_start()` 只關 0 號槽和補字槽，沒關介面字槽（TTF_CHROME_SLOT），結束後 `ttf_font_chrome_ensure()` 看到同一路徑就沿用失效的檔案代號。無名沒有這個槽。

## 2026-12-30 koko230／kopi148（內測，Claude）
- 閱讀背景：格式看檔頭不看副檔名（PNG／JPEG／WebP／XTH）；照比例整張縮放置中、不裁切；失敗分「格式不能用／圖檔不完整／記憶體不足／找不到圖檔」四種提示；記憶體不夠時放掉預畫頁與字形快取再試一次。
- 小紙：`usb_storage_start()`、格式化前關介面字槽，卡重新掛上時一律重開。修正連完電腦後介面字全部不見。
- 使用者回報一張 684×1187 RGBA PNG 讀不出來，主機用 libpng 1.6.58 可解；實機原因未確認。

## koko231 / kopi149（內測，2026-12-30）
- 閱讀背景：可讀交錯式 PNG、GIF（第一格）、BMP、EXIF 旋轉的 JPG；HEIC／AVIF／動態 WebP／CMYK 顯示「請先轉成 JPG 或 PNG」；不完整的檔案另外提示。
- 剩餘：無名 392 KB、小紙 415 KB。尚未實機確認。正式版仍為 koko224 / kopi144。

## 正式版 koko231 / kopi149（2026-12-30）
- 使用者指示上正式版；程式與同號內測相同，只有更新來源不同。無名 s31v2-builds run-318（v2-koko231-stable.patch），小紙 picov2-builds run-181/pico-stable。

## koko232 / kopi150（內測，2027-01-02）
- **改之前的版本（要退回就用這兩版）：無名 koko231、小紙 kopi149**（同時是目前的正式版）。bin 在 main 根目錄，請勿刪除；patch 為 `src2/patches/v2-koko231.patch`、`picov2/patches/v2-kopi149.patch`。
- 藍牙翻頁器：依原廠 v2.0.96（268777349）新增 KeyKey（以名稱前綴辨識全部通道）、Free-M、Free2-R、HBTR002-XT；已知機型最多收 8 組輸入報告，通用裝置維持 4 組。
- KeyKey 認單一位元組 01／02、8 位元組鍵盤、音量鍵；看不懂的幀留給按鍵學習。通用鍵盤快速連按與 Boot Keyboard 依官方 0.5.0 Beta 3，兩台都開。
- 只改 `ble_page_turner.c`、`supported_remotes.h` 與主機測試。主機模擬通過，尚未實機確認。

## koko233 / kopi151（內測，2027-01-02）
- **改之前的版本：無名 koko232、小紙 kopi150**（翻頁器改動前是 koko231／kopi149）。
- 使用者的 KeyKey Mini 自訂名稱為「KKM BLE3 B」，koko232 連上後一筆按鍵都沒收到。這版：列舉全部 HID 服務、最多 12 組輸入；超過 4 組就用看內容的解碼，不看名稱；長報告取前 16 位元組；加密失敗時清舊金鑰重配一次；加密後補訂閱。
- 藍牙頁加上診斷（通道／加密／錯誤碼／最近訊號），文字全部限在框內，「學習」改「設定按鍵」並有 10 秒逾時。

## koko234 / kopi152（內測，2027-01-02）
- **改之前的版本：無名 koko233、小紙 kopi151**。
- 藍牙頁移到閱讀工具列（目錄／書籤／設定／文字／藍牙／同步），設定頁入口刪除；頁面仍在 `app_device_settings.c`，由 `app_device_settings_request_bluetooth()` 帶書名進入，返回用 `app_book_request_resume()` 接回同一頁。
- 藍牙開著 3 分鐘沒連上自動關閉（app_loop.c）；掃描、已連上、網路佔用、鎖屏都重新計時。

## koko235 / kopi153（內測，2027-01-02）
- **改之前的版本：無名 koko234、小紙 kopi152**。
- 使用者的 KeyKey Mini（BLE3，KKM BLE3 B）在 koko234 是 6/6 通道、已加密、無錯誤，但零通知，也沒連其他裝置。根本原因尚未證實。
- 補上主機端缺的步驟：Protocol Mode 用不需回應的寫法寫 1（以前只認 WRITE 屬性，等於沒寫）；認成可改鍵裝置時另做 MTU 交換、讀 HID Information、CCCD 先關再開、Exit Suspend、連線參數 15–30 ms、讀電量；未知裝置改用 SC＋ENC／ID 金鑰配對，失敗退回舊式。
- 小紙刪除配對時以前只刪清單，沒刪真正的金鑰；已補。要測新配對必須先刪除再重新配對。
- 診斷多顯示：新式／舊式配對、模式、MTU、報告編號、電量。
- 藍牙頁用到整個畫面高度，去掉底部空白與殘影。

## koko236 / kopi154（內測，2027-01-02）
- **改之前的版本：無名 koko235、小紙 kopi153**。
- koko235 實機：新式配對、模式 1、MTU 23、報告 1/3/5/6/7/0、電量讀得到，仍然零通知；使用者確認翻頁器本身正常。
- 打開 NimBLE PERIPHERAL 角色（帶 GATT 伺服器端），登記 GAP／GATT 基本服務。以前只編主機端，對方送來的 ATT 請求會被丟掉且不回。不廣播。是否為根本原因尚未證實。
- 可改鍵裝置有一般報告時不再訂閱 Boot Keyboard（通道會顯示 5/6，屬正常）。
- 診斷多「回答 次數:代碼」，用 `--wrap=ble_att_tx` 計算我們回答過幾次。
- 藍牙頁與掃描頁按圓圈（UI_KEY_2）改為回上一層。

## koko237 / kopi155（內測，2027-01-02）
- **改之前的版本：無名 koko236、小紙 kopi154**。
- koko236 實機「回答 0」：翻頁器沒問過閱讀器，上一版的推測不成立。使用者確認同一支 KeyKey 在 iPhone、文石、掌閱都正常；閱讀器綠燈、藍燈都零通知。NimBLE 從 ACL 到 NOTIFY_RX 的路徑看過，沒有會丟掉的地方。
- 可改鍵裝置改照 Android 的順序：MTU → GAP／GATT／裝置資訊／電量服務的特徵與讀值 → 輸出與功能報告 → HID Information → 描述符 → 整份 Report Map → 只開一般輸入報告 → 訂閱服務變更與電量 → 送鍵盤燈號 0 → 套用 PPCP 連線參數。不再寫 Protocol Mode、不送 Exit Suspend、不先關再開。
- 診斷：確認（讀回 CCCD 真的開著的數量）、封包總數與最近 ATT 代碼（`--wrap=ble_l2cap_rx`，1B＝按鍵）、連線間隔與延遲、型號／韌體／PnP。
- 新增 `tools/ble_android_host_test.py`：假翻頁器跑完整流程，兩機原始碼都通過。
- 建置腳本列檔案清單改用 sed，避免 head 提早關閉造成 141。

## koko238 / kopi156（內測＋正式版，2027-01-02）
- **改之前的版本：無名 koko237、小紙 kopi155**（內測）；**正式版改之前：koko231 / kopi149**。
- koko237 / kopi155 實機確認：KeyKey Mini（BLE3）L1 上下頁、L2 音量鍵、L3 閱星曈都能翻頁。哪一步是關鍵未逐項驗證，請保留整套 Android 順序。
- 無名：GBK、Big5、英文斷字表改用小紙的 deflate 版，首次使用解到 PSRAM。解開後與原表逐筆相同。兩台都加上首次使用的等待，避免兩個工作同時用到時拿到空表。
- 藍牙頁：診斷框只在設定按鍵逾時、連到一半失敗、通道沒開成時出現，收到新按鍵就收起；按鍵設定收成一行，點了展開。
- 金鑰存滿：以前 `store_status_cb` 沒設，第 5 台的金鑰存不進去。新增 `key_store_full()`，先清不在清單裡的殘留，再清最久沒用的；清單淘汰時同時刪金鑰。
- 新增 `tools/compressed_tables_host_test.py`、`tools/ble_key_store_host_test.py`。
