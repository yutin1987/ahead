# Flow Cytometry Data Management API

### ＊＊＊如何驗收＊＊＊

```sh
1. make dev
2. Wait "ahead_fastapi_dev" ready
2. Open http://localhost:5173/
```

## 1. 主要技術架構與專案亮點

### 🏗️ 技術架構

- **後端框架**: FastAPI - 高效能異步 Web API 框架
- **資料庫**: PostgreSQL + SQLAlchemy 2.0 (異步 ORM)
- **任務佇列**: Celery + Redis - 分散式異步任務處理
- **前端**: React + Vite - 現代前端開發環境
- **FCS 處理**: FlowKit - 專業的流式細胞儀檔案解析庫
- **容器化**: Docker + Docker Compose - 完整容器化部署

### ✨ 專案亮點

- **🔄 異步檔案處理**: 使用 Celery 背景處理 FCS 檔案，支援大檔案無阻塞上傳
- **📊 智能 FCS 解析**: 自動提取 FCS 版本、參數名稱 (PnN) 和 Event 數量
- **🔐 JWT 安全認證**: 支援用戶認證和匿名上傳雙模式
- **📱 響應式前端**: React 前端提供直觀的檔案管理介面
- **🌸 任務監控**: Celery Flower 提供即時任務狀態監控
- **🐳 一鍵部署**: 支援生產環境和開發環境的快速部署

## 2. 環境建置指南

### 📋 系統需求

- **Docker**: 20.10+ 和 Docker Compose 2.0+
- **Python 3.11+**: (僅本地開發需要)
- **Node.js 18+**: (僅前端開發需要)

### 🚀 快速開始

#### 方法一：生產環境 (推薦)

```bash
# 1. 克隆專案
git clone <repository-url>
cd ahead

# 2. 一鍵啟動生產環境
make prod

# 🎉 完成！訪問以下網址：
# - 完整應用: http://localhost:8000
# - API 文檔: http://localhost:8000/docs
# - 任務監控: http://localhost:5555
```

#### 方法二：開發環境 (前後端分離)

```bash
# 1. 啟動開發環境
make dev

# 🎉 完成！訪問以下網址：
# - 前端: http://localhost:5173 (熱重載)
# - 後端 API: http://localhost:8000/docs
# - 任務監控: http://localhost:5555
```

#### 方法三：混合開發模式

```bash
# 1. 啟動基礎服務 (資料庫 + Redis)
make services

# 2. 本地運行 FastAPI (新終端)
uvicorn main:app --reload

# 3. 本地運行前端 (新終端)
cd frontend && npm run dev
```
