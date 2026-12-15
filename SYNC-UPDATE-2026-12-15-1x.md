# 1.x 用語修正交接（2026-12-15，Muse → Claude）

與 2.0 無關。使用者指定直接推正式版 OTA，小紙另加內測版。已發布並確認 manifest 上線，實機未測。

## 版本
- 無名正式版 koko103（底版 koko95，s31.json）
  SHA-256 42793e1e83cd07341d7c174fb357e97dbb4aac72c473501aa364aba4caa78261，大小 5175264
- 小紙內測版 kopi69（底版 kopi68，picob.json；使用者小紙裝內測版）
  SHA-256 91ad792215f290c9f9f1f8dff9e75c68160f98b056df46730bfa6a18e65b190d，大小 4178112
- 小紙正式版 kopi70（底版 kopi68，pico.json，內容同 kopi69 只差版號/manifest）
  SHA-256 582e656f7840ae5c8de66cabad3d83c75e56c56194c517e33b4fb4ba29f4eb24，大小 4178112
- 下一號：無名 1.x koko104、小紙 kopi71。不要重用 koko103/kopi69/kopi70。
- 注意：使用者附的 kopi62 不是底版（會退回 kopi68 的系統升級頁修正），小紙底版是 kopi68。

## 修改（繁體介面 8 點）
TF 卡→記憶卡、U 盤模式→電腦傳輸模式、資料線→傳輸線、按鈕→結束電腦傳輸模式、
準備說明兩行（正在卸載本機記憶卡，／正在啟動 USB 連線電腦傳輸模式）、
完成傳輸 1/2 兩點新文字、USB 讀卡→USB 傳輸。單獨「U 盤」未動，簡體/英文未動。

## 作法
- 繁體轉換表複製到 DROM 尾端：原 89 條中 8 條未用詞組改作新對應 + 追加 6 條 = 95 條，
  閘門 byte>223 改 >31（空格/TF/U/USB 開頭可對應，「 TF 卡」連空格吃掉）。
  被改作的原詞組：寄存器、意大利、触摸屏、传感、复习、脚注、采样、闹钟
  （書名等使用者文字不再做這 8 個詞組轉換，只做單字轉換）。
- USB 頁訊息繪製 hook：文字含 \n 時分兩行（第二行 y+px+8）。
- 無名版號三位數：版號欄尾「準/資」搬到 DROM 追加區並改指標。
- 腳本：tools/patch_1x_wording.py（repo 內），離線驗證 135 項全過（轉換模擬/hook 模擬/diff 範圍）。

## OTA 發布流程（新增）
- .github/workflows/patch-1x-ota.yml（使用者網頁加入）：push publish1x/*.json 觸發，
  Actions 用 repo 既有 bin 跑 tools/patch_1x_wording.py 產生新 bin、驗 sha/size、更新 manifest。
- 已知 bug：workflow commit 迴圈漏掉 changed.txt 最後一行（無結尾換行），
  本次 pico.json 是 Muse 手動推 manifest 文字補上的。修法：迴圈改
  `while IFS= read -r f || [ -n "$f" ]; do`（需使用者網頁改 workflow），
  或發布後手動補推最後一個 manifest。

## 待實機確認
- 小紙 kopi69：傳輸頁用語、兩行說明不重疊、USB 傳輸啟動/結束/重新掛載。
- 無名 koko103：開機「準/資」文字、傳輸頁用語。

## 修正版（2026-12-16）
- koko103/kopi69/kopi70 實機校驗失敗（小紙 kopi69 更新失敗，版本保持不變）：
  新表放 DROM 尾端使 DROM 變長，IROM 檔案偏移與載入位址 64KB 對齊不一致，
  ESP 映像校驗不過。勿用這三版。
- 修正版已發布並確認 manifest 上線：無名 koko104、小紙內測 kopi71、小紙正式 kopi72。
  新表改放 IROM 尾端，DROM 大小不變；驗證新增 segment 對齊檢查，144 項全過。
  SHA-256：koko104 0d4d63819642d328d5ba7c20f0b7675f262f14bf5ba653174254faab275a8bb7
  kopi71 0996b856672ee54500068294e06593c0a05623b053007d84cb345d7a09f21894
  kopi72 e19ca85ab44d6e9b3f99be6623154ab3e587996c6752cb5411f1bffdc65bbfb5
- 下一號：無名 1.x koko105、小紙 kopi73。
- 教訓：binary patch 不可改變 mmap segment（DROM）大小去推移後面 segment 的
  檔案偏移；追加資料放 IROM 尾端。
