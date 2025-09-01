# 使用官方 Python 映像檔
FROM python:3.11-slim

# 安裝必要套件
RUN apt-get update && \
    apt-get install -y postgresql postgresql-contrib && \
    rm -rf /var/lib/apt/lists/*

# 建立工作目錄
WORKDIR /app

# 複製專案檔案
COPY . /app

# 安裝 Python 依賴
RUN pip install --no-cache-dir -r requirements.txt

# 啟動 PostgreSQL 並初始化資料庫
USER postgres
RUN /etc/init.d/postgresql start && \
    psql --command "CREATE USER fastapi WITH PASSWORD 'fastapi';" && \
    createdb -O fastapi fastapidb
USER root

# 設定環境變數
ENV DATABASE_URL=postgresql://fastapi:fastapi@localhost:5432/fastapidb

# 啟動 FastAPI 與 PostgreSQL
CMD service postgresql start && uvicorn main:app --host 0.0.0.0 --port 8000 --reload
