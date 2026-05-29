# 部署到 Render 說明文件

本專案已配置好可在 Render 部署的環境。

## 部署步驟

1.  **上傳到 GitHub**: 將此專案推送至您的 GitHub 儲存庫。
2.  **在 Render 建立服務**:
    - 登入 [Render](https://render.com/)。
    - 點擊 **New +** -> **Blueprint**。
    - 連結您的 GitHub 儲存庫並選擇此專案。
    - Render 會自動讀取 `render.yaml` 並配置服務。
3.  **配置磁碟 (重要)**:
    - 由於本專案使用 SQLite (`data/dev.db`)，在 Render 的免費計畫中，檔案重啟後會消失。
    - 如果您希望保留資料，建議在 Render 的 Dashboard 中為 Web Service 新增一個 **Disk** (掛載路徑設為 `/data`)。

## 檔案說明

- `render.yaml`: Render 的 Blueprint 配置文件。
- `build.sh`: 部署時執行的腳本（安裝依賴、建立目錄）。
- `flask_server/requirements.txt`: 已加入 `gunicorn` 生產級伺服器。
- `flask_server/run.py`: 已修改為讀取環境變數 `PORT`。

## 注意事項

- 本部署配置會同時啟動 Flask 後端並直接服務位於 `flask_server/app/static` 的 HTML 前端。
- 部署成功後，您可以直接透過 Render 提供的網址訪問系統。
