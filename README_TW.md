<img align="right" src="./assets/app/images/mascot/chibi_cloud.webp" width="132" alt="坐在雲上操作電腦的三月七">

# 三月七小助手 · 網易雲遊戲版

[简体中文](README.md) · **繁體中文** · [English](README_EN.md) · [日本語](README_JA.md) · [한국어](README_KR.md)

本專案以 [moesnow/March7thAssistant](https://github.com/moesnow/March7thAssistant) 為基礎，為桌面版新增了 **網易雲遊戲**。你可以在瀏覽器裡完成《崩壞：星穹鐵道》的日常任務，電腦上不必安裝遊戲，也不用連接手機。

[從原始碼啟動](#從原始碼啟動) · [試刷一次花萼](#試刷一次花萼) · [按星期安排任務](#按星期安排任務) · [網易雲遊戲詳細指南（簡中）](assets/docs/NeteaseCloud.md)

## 兩種雲遊戲怎麼選

| 在「設定 → 執行方式」中選擇 | 遊戲介面 | 適合的任務 |
| --- | --- | --- |
| **網易雲遊戲**（實驗性） | 普通區 Android 版，觸控操作 | 清體力、每日實訓、領取獎勵、歷戰餘響、中國大陸伺服器兌換碼 |
| **雲·星穹鐵道**（米哈遊官方） | 桌面版，鍵鼠操作 | 日常，以及貨幣戰爭、差分宇宙、混沌回憶等每週任務 |

網易模式透過瀏覽器擷取畫面、模擬點按和滑動，與 Android 裝置共用 `touch_720` 任務流程。小助手會自動設定 1280 × 720 的橫向畫面，無需調整桌面解析度。**貨幣戰爭、差分宇宙等桌面任務在網易模式下不可用。**

本地客戶端、Android 裝置（ADB）和 PlayCover 也可以繼續使用，詳見[通用設定](assets/docs/Reference_zh_TW.md)。

## 從原始碼啟動

這個分支尚未提供安裝檔。請用以下指令取得原始碼，原本安裝的上游版本可以保留。

準備好 [Git](https://git-scm.com/downloads)、[uv](https://docs.astral.sh/uv/getting-started/installation/) 和 Chrome 或 Chromium。專案支援 Python 3.12 至 3.14，下面用 uv 準備 Python 3.12 環境。

```sh
git clone --recurse-submodules https://github.com/silverwolf-lv9999/March7thAssistant.git March7thAssistant-netease
cd March7thAssistant-netease
uv sync --locked --python 3.12
uv run python -m tools.i18n compile
uv run python app.py --data-dir ../m7a-netease
```

最後一行開啟圖形介面。範例將設定、登入狀態和執行紀錄放在原始碼目錄旁的 `m7a-netease` 資料夾裡。下次從原始碼目錄執行最後一行即可，記得保留 `--data-dir` 參數。

### 首次登入

1. 完成首次使用確認，在精靈或「設定 → 執行方式」選擇「網易雲遊戲」，點「開啟瀏覽器準備登入」。
2. 手動登入網易帳號。輸入手機號碼後點 **「密码登录」（密碼登入）**，不要點會傳送簡訊驗證碼的「下一步」。
3. 小助手會進入普通區，**從這時起就會消耗免費時數**。如遊戲要求登入米哈遊帳號，請在遊戲內完成登入。進入主介面後核對角色，並把遊戲語言設為簡體中文。
4. 回到小助手，點「完成並關閉瀏覽器」。等登入狀態儲存完畢，再啟動任務。

### 試刷一次花萼

第一次建議保留瀏覽器視窗，親自看一輪。下面的操作會實際消耗開拓力。

1. 在「任務 → 清體力 → 體力計畫」裡只放一項 **擬造花萼（金）· 回憶之蕾 × 1**，取消勾選「完成計畫後繼續清體力」。
2. 關閉「使用燃料」和「使用後備開拓力」。在總覽單獨啟動「清體力」。
3. 開啟「執行 → 執行紀錄」，確認只完成了 1 次挑戰並正常退出。體力計畫預設會移除已完成的項目，**再次執行前先檢查計畫和預設副本**。

試跑成功後，可以在「任務」裡選好每天要做的項目，再點「開始完整執行」。需要背景執行時，到「設定 → 執行方式」開啟「啟用無視窗模式（背景執行）」。

## 按星期安排任務

同一個角色可以在週一用官方雲完成每週任務，週二到週日用網易雲做日常。每個資料目錄儲存一種執行方式，用兩個排程分別啟動。

**週一用官方雲。** 結束小助手，用單獨的資料目錄開啟圖形介面。

```sh
uv run python app.py --data-dir ../m7a-official
```

選擇「雲·星穹鐵道」，確認登入的是同一個角色並啟用所需每週任務。在「執行 → 定時計畫」新增「完整運行」，只勾週一。小助手要在觸發前啟動，可以縮小至系統匣。

**週二到週日用網易雲。** 沿用上面準備好的 `../m7a-netease`。在作業系統的排程工具中把工作目錄設為原始碼目錄，只勾週二到週日，執行以下指令。

```sh
uv run python main.py main --data-dir ../m7a-netease --non-interactive --after-finish None --scheduled
```

兩個目錄各自記錄進度。建議只在一邊啟用歷戰餘響和自動兌換功能，避免重複執行。檢查兩個排程的下次執行時間，避免同時操作同一角色。Windows 上如需顯示瀏覽器，請在工作排程器中選擇「只有使用者登入時才執行」。

## 執行中遇到問題

| 現象 | 小助手的處理和下一步 |
| --- | --- |
| 排隊一直沒進遊戲 | 預設最多等 10 分鐘。可以在「執行方式」調整「網易最大排隊時間（秒）」 |
| 免費時數讀不到或不足 1 分鐘 | 停止進入遊戲，不會自動購買時數。先在網易普通區確認餘額 |
| 左側懸浮球或網頁選單遮擋畫面 | 小助手會隱藏懸浮球。其他彈窗擋住落點時會停止點選，看到 `input_obstructed` 可切回有視窗模式檢查 |
| 畫面停住或斷線 | 最多嘗試重新連線兩次。若副本中途斷線，重試前先核對執行紀錄和剩餘開拓力 |
| 無視窗模式提示登入失效 | 回到「開啟瀏覽器準備登入」重新登入。換電腦可用「移轉登入狀態」匯出和匯入 |

**登入狀態檔案可以直接用於登入帳號。** 只在自己的裝置間私下傳輸。請勿把登入狀態、瀏覽器資料、完整設定或含帳號資訊的截圖上傳到 GitHub。

## 實測範圍與部署

在 Linux 上，無視窗執行的 Chromium 已完成一次「回憶之蕾」挑戰。2027-01-01，Windows 有視窗 Chrome 單次完整執行完成了 6 次侵蝕隧洞、每日實訓 500/500 和領獎，並正常退出。長期定時執行的穩定性、實際排隊、時數用盡和副本中途斷線恢復仍待驗證。

- [實測記錄](assets/docs/NeteaseCloud.md#本次验证)包含副本結算、懸浮球防誤觸和兌換碼輸入的驗證結果。
- [Docker 部署](assets/docs/NeteaseCloud.md#docker-部署)使用本分支的 [Compose 檔案](docker-compose.netease.yml) 從原始碼建置。先在桌面完成登入。完整映像檔和 macOS 上的網易模式尚未實機驗證。
- [設定範例](assets/config/config.example.yaml)列出了瀏覽器、逾時和任務參數。執行 `uv run python main.py --data-dir ../m7a-netease --list` 可以檢視目前設定支援的指令。

## 更新與切回

程式內的更新來源仍指向上游。要保留這個分支的功能，請在原始碼目錄更新，隨後用原來的 `--data-dir` 啟動。

```sh
git pull --ff-only
git submodule update --init --recursive
uv sync --locked
uv run python -m tools.i18n compile
```

想改回官方雲遊戲，先停用網易的定時計畫，等目前的任務結束後，在「設定 → 執行方式」選擇「雲·星穹鐵道」。如果已經按星期分開設定，直接使用官方雲的資料目錄即可。

## 專案來源

感謝 [moesnow 和原專案貢獻者](https://github.com/moesnow/March7thAssistant/graphs/contributors) 提供桌面介面、辨識資源和自動化任務。本分支沿用 [GNU GPL v3](LICENSE)。網易雲遊戲適配的上游討論見 [PR #1770](https://github.com/moesnow/March7thAssistant/pull/1770)。
