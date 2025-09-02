# Docker Compose 開發指南

## 🏗️ 架構說明

### 生產環境

- **單一網址**: 前端和後端都在 http://localhost:8000
- **靜態檔案**: FastAPI 直接提供前端構建後的檔案
- **API 路由**: `/api/*` 路徑用於 API，其他路徑提供前端

### 開發環境

- **前後端分離**: 前端 http://localhost:5173，後端 http://localhost:8000
- **熱重載**: 前端和後端都支援即時更新
- **代理設置**: 前端透過 Vite 代理連接後端 API

## 🚀 快速開始開發

### 方法一：完整 Docker 開發環境（推薦）

```bash
# 啟動開發環境（包含前端和後端）
make dev

# 或者手動執行
docker-compose up -d postgres redis
docker-compose -f docker-compose.dev.yml up --build
```

### 方法二：生產環境測試

```bash
# 啟動完整生產環境（前端後端統一網址）
make prod
```

這會啟動：

- PostgreSQL (localhost:5432)
- Redis (localhost:6379)
- FastAPI 開發服務器 (localhost:8000) - 支援熱重載
- React 前端開發服務器 (localhost:5173) - 支援熱重載
- Celery Worker - 支援熱重載
- Celery Flower (localhost:5555)

### 方法二：混合開發（基礎服務 Docker + 本地運行）

```bash
# 1. 啟動基礎服務
make services

# 2a. 本地運行 FastAPI
uvicorn main:app --reload

# 2b. 本地運行前端
make frontend-dev
# 或者
cd frontend && npm run dev

# 2c. 本地運行 Celery Worker
celery -A celery_app worker --loglevel=info --queues=fcs_processing
```

## 📁 開發模式檔案結構

```
ahead/
├── docker-compose.yml          # 生產環境配置
├── docker-compose.dev.yml      # 開發環境配置
├── Dockerfile                  # 生產環境映像檔
├── Dockerfile.dev              # 開發環境映像檔
├── frontend/
│   ├── Dockerfile.dev          # 前端開發映像檔
│   └── vite.config.js          # 已配置支援 Docker
└── ...
```

## 🔧 開發模式特性

### 後端 (FastAPI)

- ✅ **熱重載**: 檔案變更自動重啟
- ✅ **Volume 掛載**: 本地程式碼直接對應容器
- ✅ **除錯模式**: DEBUG=true
- ✅ **日誌輸出**: 詳細的開發日誌

### 前端 (React + Vite)

- ✅ **熱重載**: 即時更新
- ✅ **Volume 掛載**: 本地程式碼直接對應容器
- ✅ **開發服務器**: Vite 開發服務器
- ✅ **API 代理**: 自動代理到後端 API

### Celery Worker

- ✅ **熱重載**: 程式碼變更自動重啟
- ✅ **Volume 掛載**: 本地程式碼直接對應容器
- ✅ **開發日誌**: 詳細的任務執行日誌

## 🌐 端口配置

### 開發環境端口

| 服務             | 端口 | 用途            | 備註                       |
| ---------------- | ---- | --------------- | -------------------------- |
| PostgreSQL       | 5432 | 資料庫          | 通用                       |
| Redis            | 6379 | Celery 訊息佇列 | 通用                       |
| FastAPI (開發)   | 8000 | 後端 API        | 開發時獨立運行             |
| React Dev Server | 5173 | 前端開發服務器  | 開發時獨立運行，支援熱重載 |
| Celery Flower    | 5555 | 任務監控        | 通用                       |

### 生產環境端口

| 服務           | 端口 | 用途            | 備註               |
| -------------- | ---- | --------------- | ------------------ |
| FastAPI + 前端 | 8000 | 統一應用入口    | 前端和後端同一網址 |
| Celery Flower  | 5555 | 任務監控        | 通用               |
| PostgreSQL     | 5432 | 資料庫          | 內部服務           |
| Redis          | 6379 | Celery 訊息佇列 | 內部服務           |

## 🔄 常用開發指令

```bash
# 啟動開發環境
make dev

# 停止開發環境
make dev-down

# 重啟開發環境
make dev-restart

# 只啟動基礎服務
make services

# 查看開發日誌
docker-compose -f docker-compose.dev.yml logs -f

# 查看特定服務日誌
docker-compose -f docker-compose.dev.yml logs -f fastapi-dev
docker-compose -f docker-compose.dev.yml logs -f frontend-dev
docker-compose -f docker-compose.dev.yml logs -f celery-worker-dev

# 進入容器除錯
docker-compose -f docker-compose.dev.yml exec fastapi-dev bash
docker-compose -f docker-compose.dev.yml exec frontend-dev sh
```

## 🐛 除錯技巧

### 後端除錯

```bash
# 查看 FastAPI 日誌
docker-compose -f docker-compose.dev.yml logs -f fastapi-dev

# 進入後端容器
docker-compose -f docker-compose.dev.yml exec fastapi-dev bash

# 檢查 Python 套件
docker-compose -f docker-compose.dev.yml exec fastapi-dev pip list
```

### 前端除錯

```bash
# 查看前端日誌
docker-compose -f docker-compose.dev.yml logs -f frontend-dev

# 進入前端容器
docker-compose -f docker-compose.dev.yml exec frontend-dev sh

# 檢查 Node 套件
docker-compose -f docker-compose.dev.yml exec frontend-dev npm list
```

### Celery 除錯

```bash
# 查看 Celery Worker 日誌
docker-compose -f docker-compose.dev.yml logs -f celery-worker-dev

# 檢查 Celery 狀態
docker-compose -f docker-compose.dev.yml exec celery-worker-dev celery -A celery_app inspect active
```

## 📊 監控開發環境

### Celery Flower

訪問 http://localhost:5555 來監控 Celery 任務

### FastAPI 文檔

訪問 http://localhost:8000/docs 查看 API 文檔

### 前端應用

訪問 http://localhost:5173 使用前端應用

## 🔄 工作流程

1. **啟動開發環境**:

   ```bash
   make dev
   ```

2. **修改程式碼**:

   - 後端: 修改 Python 檔案，自動重載
   - 前端: 修改 React 組件，熱更新

3. **測試功能**:

   - API: http://localhost:8000/docs
   - 前端: http://localhost:5173
   - 任務監控: http://localhost:5555

4. **查看日誌**:

   ```bash
   docker-compose -f docker-compose.dev.yml logs -f
   ```

5. **停止開發環境**:
   ```bash
   make dev-down
   ```

## 🚨 注意事項

1. **資料持久性**: PostgreSQL 資料會持久化在 Docker volume 中
2. **依賴變更**: 如果修改了 requirements.txt 或 package.json，需要重新建構映像檔
3. **端口衝突**: 確保 5173, 8000, 5432, 6379, 5555 端口沒有被其他服務占用
4. **檔案權限**: 在某些系統上可能需要調整檔案權限

## 🔧 故障排除

### 常見問題

**問題**: 容器無法啟動

```bash
# 檢查端口是否被占用
lsof -i :8000
lsof -i :5173

# 清理舊容器
docker-compose -f docker-compose.dev.yml down --remove-orphans
```

**問題**: 資料庫連接失敗

```bash
# 確保 PostgreSQL 容器運行正常
docker-compose ps postgres

# 檢查資料庫健康狀態
docker-compose logs postgres
```

**問題**: 前端無法連接後端

```bash
# 檢查網路連接
docker-compose -f docker-compose.dev.yml exec frontend-dev ping fastapi-dev
```
