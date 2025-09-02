# 基本操作
build:
	docker build -t fastapi-app .

run:
	docker run -p 8000:8000 fastapi-app

all: build run

# 生產環境
prod:
	@echo "🚀 啟動生產環境 (前端 + 後端統一在 http://localhost:8000)..."
	@mkdir -p data
	docker-compose build
	docker-compose up -d postgres redis
	@echo "⏳ 等待基礎服務啟動..."
	@sleep 15
	docker-compose up -d celery-worker celery-flower
	docker-compose up -d fastapi
	@echo "✅ 生產環境啟動完成！"
	@echo "   應用程式: http://localhost:8000"
	@echo "   API 文檔: http://localhost:8000/docs"
	@echo "   Celery 監控: http://localhost:5555"

# 生產環境 - 包含前端構建
build-prod:
	docker-compose build

# 基礎 Docker Compose 操作
up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

# 開發模式
dev:
	@echo "🚀 啟動開發環境 (前端: http://localhost:5173, 後端: http://localhost:8000)..."
	@mkdir -p data
	docker-compose -f docker-compose.dev.yml up --build

dev-down:
	docker-compose -f docker-compose.dev.yml down

# 只啟動基礎服務（用於本地開發）
services:
	docker-compose up -d postgres redis

# 前端開發（本地運行）
frontend-dev:
	cd frontend && npm run dev

# 快速重啟開發環境
dev-restart:
	make dev-down
	make dev

# 啟動所有服務（包含 Celery）
start-all:
	docker-compose up -d postgres redis
	sleep 10
	docker-compose up -d celery-worker celery-flower

# 重新啟動 Celery worker
restart-celery:
	docker-compose restart celery-worker

# 查看 Celery 狀態
celery-status:
	docker-compose exec celery-worker celery -A celery_app inspect active

# 安裝依賴（本地開發）
install:
	pip install -r requirements.txt

# 啟動本地 Celery worker（需要 Redis 和 PostgreSQL 運行）
celery-local:
	celery -A celery_app worker --loglevel=info --queues=fcs_processing

# 啟動本地 Flower 監控（需要 Redis 運行）
flower-local:
	celery -A celery_app flower --port=5555

# 清理
clean:
	docker-compose down -v
	docker system prune -f
