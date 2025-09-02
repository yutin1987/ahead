# Flow Cytometry Data Management API

一個使用 **FastAPI**、**SQLAlchemy** 和 **Celery** 構建的流式細胞儀數據管理 API，提供用戶註冊、登入、檔案上傳和 **FCS 檔案自動處理** 功能。

## ✨ 主要功能

- 🔐 **用戶註冊與登入** - JWT Token 認證
- 📁 **檔案上傳** - 支援 FCS 檔案格式（包含匿名上傳）
- 🔄 **自動檔案處理** - 使用 Celery 異步處理 FCS 檔案
- � **FCS 檔案解析** - 自動提取 FCS 版本、參數名稱 (PnN) 和 Event 數量
- �👤 **用戶認證** - 基於 JWT 的安全認證
- � **檔案管理** - 查看已上傳的檔案列表和處理狀態
- 🗄️ **資料庫支援** - 使用 SQLAlchemy ORM
- 🌸 **任務監控** - Celery Flower 介面監控任務狀態

## 🏗️ 技術架構

- **Web Framework**: FastAPI
- **ORM**: SQLAlchemy 2.0 (異步支援)
- **Database**: PostgreSQL
- **Task Queue**: Celery + Redis
- **FCS Processing**: FlowKit
- **Authentication**: JWT Token
- **File Upload**: aiofiles (異步檔案處理)
- **Frontend**: React + Vite
- **Containerization**: Docker + Docker Compose

## � 檔案處理狀態

檔案上傳後會經過以下三個狀態：

1. **pending** - 檔案已上傳，等待處理
2. **running** - 正在處理 FCS 檔案
3. **finished** - 處理完成，已提取檔案資訊

## �📋 API 端點

### 認證相關

- `POST /api/register` - 用戶註冊
- `POST /api/login` - 用戶登入
- `POST /api/logout` - 用戶登出

### 檔案管理

- `POST /api/upload` - 上傳檔案 (支援認證用戶和匿名上傳)
- `GET /api/files` - 取得用戶檔案列表 (需要認證)
- `GET /api/download/{download_key}` - 通過下載金鑰下載檔案 (匿名上傳)

## 🚀 快速開始

### 方法一：生產模式 (前端後端同一網址)

```bash
# 1. 克隆專案
git clone [repository-url]
cd ahead

# 2. 啟動生產環境
make prod

# 訪問應用 - 前端和後端都在同一個網址
# - 完整應用: http://localhost:8000
# - API 文檔: http://localhost:8000/docs
# - Celery 監控: http://localhost:5555
```

### 方法二：開發模式 (前後端分離)

```bash
# 1. 啟動完整開發環境
make dev

# 訪問應用 - 開發時前後端分離
# - 前端: http://localhost:5173 (支援熱重載)
# - 後端 API: http://localhost:8000/docs
# - Celery 監控: http://localhost:5555
```

### 方法三：混合開發模式

```bash
# 1. 啟動基礎服務
make services

# 2. 本地運行 FastAPI
uvicorn main:app --reload

# 3. 本地運行前端
make frontend-dev
```

### 方法二：手動設置

#### 環境要求

- Docker & Docker Compose
- Python 3.11+ (如果要本地運行)
- Node.js 18+ (如果要本地運行前端)

#### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

#### 2. 啟動 Redis 和 PostgreSQL

```bash
# 使用 Docker 啟動服務
docker-compose up -d postgres redis
```

#### 3. 設定環境變數

創建 `.env` 檔案：

```env
DATABASE_URL=postgresql://fastapi:fastapi@localhost:5432/fastapidb
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=your-super-secret-jwt-key-change-in-production
```

#### 4. 啟動 Celery Worker

```bash
# 在新的終端視窗中啟動 Celery Worker
celery -A celery_app worker --loglevel=info --queues=fcs_processing

# (可選) 啟動 Flower 監控介面
celery -A celery_app flower --port=5555
```

#### 5. 啟動 FastAPI 應用

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 6. 構建前端 (可選)

```bash
cd frontend
npm install
npm run build
cd ..
```

## 🧪 測試功能

### 測試 FCS 檔案處理

```bash
# 確保 data/ 目錄中有一些 .fcs 檔案
./test_fcs_processing.py
```

### 執行單元測試

```bash
python3 -m pytest test_main.py
```

## 🐳 Docker 部署

### 使用 Docker Compose (推薦)

```bash
# 啟動所有服務
docker-compose up -d

# 查看服務狀態
docker-compose ps

# 查看日誌
docker-compose logs -f celery-worker
```

### 手動 Docker 構建

```bash
docker build -t fastapi-app .
docker run -p 8000:8000 fastapi-app
```

## 📁 專案結構

```
ahead/
├── main.py                    # FastAPI 應用程式主檔案
├── celery_app.py             # Celery 任務配置
├── requirements.txt          # Python 依賴套件
├── docker-compose.yml        # Docker Compose 配置
├── Dockerfile               # Docker 配置
├── start.sh                 # 快速啟動腳本
├── test_fcs_processing.py   # FCS 處理功能測試
├── test_db.py              # 資料庫測試腳本
├── test_main.py            # 單元測試
├── Makefile                # 構建和運行命令
├── data/                   # 上傳檔案儲存目錄
└── frontend/               # React 前端應用程式
    ├── src/
    ├── public/
    ├── package.json
    └── dist/               # 構建後的前端檔案
```

## 🔧 開發

### 查看服務狀態

```bash
# 查看所有 Docker 服務
docker-compose ps

# 查看 Celery 任務
docker-compose exec celery-worker celery -A celery_app inspect active

# 訪問 Flower 監控介面
open http://localhost:5555
```

### API 文檔

啟動應用程式後，可以在以下位址查看自動生成的 API 文檔：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Celery Flower: http://localhost:5555

### 資料庫遷移

如果修改了資料庫模型，重新啟動應用程式會自動創建表格。

## 🔧 Makefile 命令

```bash
# 🚀 主要操作
make prod                  # 啟動生產環境 (前端+後端統一網址)
make dev                   # 啟動開發環境 (前後端分離)

# 🔧 開發相關
make dev-down              # 停止開發環境
make dev-restart           # 重啟開發環境
make services              # 只啟動基礎服務 (PostgreSQL + Redis)
make frontend-dev          # 本地運行前端開發服務器

# 🐳 Docker Compose 操作
make up                    # 啟動所有服務
make down                  # 停止所有服務
make build-prod            # 構建生產映像檔
make logs                  # 查看日誌

# 🔄 Celery 相關
make restart-celery        # 重啟 Celery Worker
make celery-status         # 查看 Celery 狀態
make celery-local          # 本地啟動 Celery Worker
make flower-local          # 本地啟動 Flower

# 🧹 清理
make clean                 # 清理 Docker 容器和映像
```

## 🖥️ 開發環境

詳細的開發設置請參考 [DEVELOPMENT_GUIDE.md](DEVELOPMENT_GUIDE.md)

### 快速開發

```bash
# 完整 Docker 開發環境
make dev

# 混合模式（推薦用於調試）
make services
uvicorn main:app --reload
# 在另一個終端
cd frontend && npm run dev
```

### 開發環境端口

- **開發模式**:
  - 前端開發服務器: http://localhost:5173 (支援熱重載)
  - 後端 API: http://localhost:8000
- **生產模式**:
  - 統一應用程式: http://localhost:8000 (前端 + 後端)
- **通用**:
  - API 文檔: http://localhost:8000/docs
  - Celery Flower: http://localhost:5555

## 🔒 安全考量

1. **環境變數**: 在生產環境中設定強密碼和安全的 JWT Secret
2. **HTTPS**: 在生產環境中使用 HTTPS
3. **檔案驗證**: 目前只允許 `.fcs` 檔案上傳
4. **檔案大小限制**: 預設最大 1GB
5. **Redis 安全**: 在生產環境中設定 Redis 密碼

## � FCS 檔案處理詳情

### 處理內容

當 FCS 檔案上傳完成後，Celery 會自動執行以下處理：

1. **版本識別**: 提取 FCS 檔案版本（如 FCS 3.0、FCS 3.1）
2. **參數提取**: 提取所有 PnN (Parameter n Name) 參數名稱
3. **事件計數**: 計算檔案中的 Event 總數
4. **狀態更新**: 將處理結果儲存到資料庫

### 處理時間

- 小檔案 (< 10MB): 通常 1-5 秒
- 中等檔案 (10-100MB): 通常 5-30 秒
- 大檔案 (> 100MB): 可能需要 1-5 分鐘

### 錯誤處理

- 如果檔案格式不正確，狀態會更新為 "failed"
- 系統會自動重試失敗的任務（最多 3 次）
- 可以通過 Flower 介面查看詳細的錯誤訊息

### 支援的 FCS 格式

- FCS 2.0
- FCS 3.0
- FCS 3.1
- FCS 3.2

## �🚨 已知問題和限制

- 目前只支援 FCS 檔案格式
- 檔案上傳沒有病毒掃描
- 非常大的 FCS 檔案 (> 500MB) 可能導致記憶體使用過高
- Celery 任務失敗時缺少詳細的用戶通知機制

## 🔍 監控和除錯

### Celery 監控

```bash
# 查看活躍任務
docker-compose exec celery-worker celery -A celery_app inspect active

# 查看已註冊任務
docker-compose exec celery-worker celery -A celery_app inspect registered

# 查看 Worker 狀態
docker-compose exec celery-worker celery -A celery_app inspect stats
```

### 日誌監控

```bash
# 查看 Celery Worker 日誌
docker-compose logs -f celery-worker

# 查看 FastAPI 日誌
docker-compose logs -f fastapi

# 查看所有服務日誌
docker-compose logs -f
```

## 🛠️ 從 Prisma 遷移到 SQLAlchemy

如果您之前使用的是 Prisma，主要變更：

1. **移除 Prisma 依賴**:

   ```bash
   rm -rf prisma/
   pip uninstall prisma
   ```

2. **資料庫模型**: 現在使用 SQLAlchemy 的 declarative 模式定義
3. **異步支援**: 使用 SQLAlchemy 2.0 的原生異步功能
4. **查詢語法**: 改用 SQLAlchemy 的 `select()` 語法

## 📝 授權

MIT License
