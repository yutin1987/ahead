# Flow Cytometry Data Management API

一個使用 **FastAPI** 和 **SQLAlchemy** 構建的流式細胞儀數據管理 API，提供用戶註冊、登入和檔案上傳功能。

## ✨ 主要功能

- 🔐 **用戶註冊與登入** - JWT Token 認證
- 📁 **檔案上傳** - 支援 FCS 檔案格式
- 👤 **用戶認證** - 基於 JWT 的安全認證
- 📊 **檔案管理** - 查看已上傳的檔案列表
- 🗄️ **資料庫支援** - 使用 SQLAlchemy ORM

## 🏗️ 技術架構

- **Web Framework**: FastAPI
- **ORM**: SQLAlchemy 2.0 (異步支援)
- **Database**: PostgreSQL
- **Authentication**: JWT Token
- **File Upload**: aiofiles (異步檔案處理)
- **Frontend**: React + Vite

## 📋 API 端點

### 認證相關

- `POST /api/register` - 用戶註冊
- `POST /api/login` - 用戶登入
- `POST /api/logout` - 用戶登出

### 檔案管理

- `POST /api/upload` - 上傳檔案 (需要認證)
- `GET /api/files` - 取得用戶檔案列表 (需要認證)

### 其他

- `GET /` - API 狀態檢查

## 🚀 快速開始

### 環境要求

- Python 3.11+
- PostgreSQL
- Node.js (用於前端)

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 設定環境變數

創建 `.env` 檔案：

```env
DATABASE_URL=postgresql://fastapi:fastapi@localhost:5432/fastapidb
JWT_SECRET=your-super-secret-jwt-key-change-in-production
```

### 3. 設定資料庫

確保 PostgreSQL 正在運行，並創建資料庫：

```sql
CREATE USER fastapi WITH PASSWORD 'fastapi';
CREATE DATABASE fastapidb OWNER fastapi;
```

### 4. 測試資料庫連接

```bash
python3 test_db.py
```

### 5. 啟動應用程式

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 6. 構建前端 (可選)

```bash
cd frontend
npm install
npm run build
cd ..
```

## 🐳 Docker 部署

### 使用 Docker Compose

```bash
docker-compose up --build
```

### 手動 Docker 構建

```bash
docker build -t fastapi-app .
docker run -p 8000:8000 fastapi-app
```

## 📁 專案結構

```
ahead/
├── main.py              # FastAPI 應用程式主檔案
├── requirements.txt     # Python 依賴套件
├── Dockerfile           # Docker 配置
├── .env                 # 環境變數 (不要提交到版本控制)
├── test_db.py          # 資料庫測試腳本
├── data/               # 上傳檔案儲存目錄
└── frontend/           # React 前端應用程式
    ├── src/
    ├── public/
    ├── package.json
    └── dist/           # 構建後的前端檔案
```

## 🔧 開發

### 執行測試

```bash
python3 -m pytest test_main.py
```

### API 文檔

啟動應用程式後，可以在以下位址查看自動生成的 API 文檔：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 資料庫遷移

如果修改了資料庫模型，重新啟動應用程式會自動創建表格。

## 🔒 安全考量

1. **環境變數**: 在生產環境中設定強密碼和安全的 JWT Secret
2. **HTTPS**: 在生產環境中使用 HTTPS
3. **檔案驗證**: 目前只允許 `.fcs` 檔案上傳
4. **檔案大小限制**: 預設最大 1GB

## 🚨 已知問題和限制

- 目前只支援 FCS 檔案格式
- 檔案上傳沒有病毒掃描
- 缺少檔案下載功能
- 沒有檔案分享功能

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
