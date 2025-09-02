# 使用官方 Python 映像檔
FROM python:3.11-slim

# 安裝系統依賴包括 Node.js
RUN apt-get update && \
    apt-get install -y \
    postgresql \
    postgresql-contrib \
    curl \
    git \
    gcc \
    python3-dev \
    libpq-dev \
    nodejs \
    npm && \
    rm -rf /var/lib/apt/lists/*

# 建立工作目錄
WORKDIR /app

# 複製需求檔案並安裝 Python 依賴
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 複製 frontend package.json 並安裝 Node.js 依賴
COPY frontend/package.json frontend/package-lock.json* ./frontend/
WORKDIR /app/frontend
RUN npm install

# 複製 frontend 程式碼並構建
COPY frontend/ ./
RUN npm run build

# 回到根目錄
WORKDIR /app

# 複製專案檔案
COPY . /app

# 設定 PostgreSQL
USER postgres
RUN /etc/init.d/postgresql start && \
    psql --command "CREATE USER fastapi WITH PASSWORD 'fastapi';" && \
    createdb -O fastapi fastapidb
USER root

# 設定環境變數
ENV DATABASE_URL=postgresql://fastapi:fastapi@localhost:5432/fastapidb
ENV JWT_SECRET=your-super-secret-jwt-key-change-in-production

# 暴露端口
EXPOSE 8000

# 啟動命令
CMD service postgresql start && \
    sleep 5 && \
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
