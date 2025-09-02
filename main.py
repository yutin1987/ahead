"""
Flow Cytometry Data Management API

A FastAPI application for managing flow cytometry (.fcs) files with user authentication.
Uses SQLAlchemy ORM for database operations and Celery for async FCS file processing.
"""

import hashlib
import jwt
import os
import secrets
import string
from datetime import datetime, timedelta
from typing import Optional, List

import aiofiles
from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from sqlalchemy import Column, Integer, String, DateTime, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select

# Celery
from celery_app import celery_app

# Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "your_jwt_secret_key")  # 建議從環境變數讀取
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24
MAX_FILE_SIZE = 1024 * 1024 * 1024  # 1GB
ALLOWED_EXTENSIONS = {".fcs"}
DATA_DIRECTORY = "data"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://fastapi:fastapi@localhost:5432/fastapidb")

# 將同步 URL 轉換為異步 URL
ASYNC_DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

# 確保資料目錄存在
os.makedirs(DATA_DIRECTORY, exist_ok=True)

# Database Setup
# 延遲連接資料庫，只在需要時建立連線
def get_database_engines():
    """取得資料庫引擎"""
    async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=True)
    sync_engine = create_engine(DATABASE_URL)
    return async_engine, sync_engine

def get_async_session_maker():
    """取得異步會話製造器"""
    async_engine, _ = get_database_engines()
    return async_sessionmaker(
        async_engine, 
        class_=AsyncSession, 
        expire_on_commit=False
    )

Base = declarative_base()

# Database Models
class User(Base):
    """使用者資料模型"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class FileRecord(Base):
    """檔案記錄資料模型"""
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)  # 暫時允許為空，之後可以加入外鍵約束
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_path = Column(Text, nullable=False)
    status = Column(String(50), default="pending")
    download_key = Column(String(20), nullable=True)  # 匿名上傳時的下載金鑰
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    # FCS 檔案相關欄位
    fcs_version = Column(String(10), nullable=True)  # FCS 版本 (如 3.0, 3.1)
    parameter_names = Column(Text, nullable=True)  # PnN 參數名稱，以 JSON 格式儲存
    event_count = Column(Integer, nullable=True)  # event 數量
    processed_at = Column(DateTime, nullable=True)  # 處理完成時間

# FastAPI Application
app = FastAPI(
    title="Flow Cytometry Data Management API",
    description="API for managing flow cytometry files with user authentication using SQLAlchemy",
    version="2.0.0"
)

# 在應用啟動時創建表格
@app.on_event("startup")
async def startup_event():
    """應用程式啟動時執行"""
    try:
        _, sync_engine = get_database_engines()
        Base.metadata.create_all(bind=sync_engine)
        print("✅ 資料表創建成功")
    except Exception as e:
        print(f"⚠️ 資料庫連接失敗，將在運行時重試: {e}")

# Database Dependency
async def get_db() -> AsyncSession:
    """取得資料庫會話"""
    session_maker = get_async_session_maker()
    async with session_maker() as session:
        try:
            yield session
        finally:
            await session.close()

# Database Dependency
async def get_db() -> AsyncSession:
    """取得資料庫會話"""
    session_maker = get_async_session_maker()
    async with session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
class LoginRequest(BaseModel):
    """登入請求模型"""
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    """註冊請求模型"""
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    """Token 回應模型"""
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    """使用者回應模型"""
    id: int
    email: str
    created_at: datetime

class FileResponseModel(BaseModel):
    """檔案回應模型"""
    id: int
    filename: str
    file_size: int
    status: str
    download_key: Optional[str] = None  # 匿名上傳時提供
    uploaded_at: datetime
    
    # FCS 檔案相關欄位
    fcs_version: Optional[str] = None
    parameter_names: Optional[str] = None  # JSON 字串格式
    event_count: Optional[int] = None
    processed_at: Optional[datetime] = None

# Security
security = HTTPBearer()

# Pydantic Models

# Authentication Helper Functions
def hash_password(password: str) -> str:
    """產生密碼雜湊值"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_jwt_token(user_id: int, email: str) -> str:
    """產生 JWT Token"""
    payload = {
        "user_id": user_id, 
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def generate_filename(original_filename: str, content: bytes) -> str:
    """產生唯一檔名"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    file_hash = hashlib.sha256(content).hexdigest()[:8]
    extension = os.path.splitext(original_filename)[1]
    return f"{timestamp}_{file_hash}{extension}"

def generate_download_key() -> str:
    """產生20字元的下載金鑰（只包含小寫英文字母和數字）"""
    characters = string.ascii_lowercase + string.digits
    return ''.join(secrets.choice(characters) for _ in range(20))

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """驗證並取得當前用戶"""
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="無效的認證憑證"
            )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="無效的認證憑證"
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用戶不存在"
        )
    return user

async def get_current_user_optional(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """可選的用戶驗證，允許匿名訪問"""
    authorization = request.headers.get("Authorization")
    
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    token = authorization.split(" ")[1]
    
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            return None
            
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        return user
        
    except jwt.InvalidTokenError:
        return None

# API Endpoints
@app.post("/api/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(req: RegisterRequest, db: AsyncSession = Depends(get_db)) -> UserResponse:
    """
    使用者註冊
    
    Args:
        req: 註冊請求，包含 email 和 password
        db: 資料庫會話
        
    Returns:
        UserResponse: 新創建的使用者資訊
        
    Raises:
        HTTPException: 當 email 格式錯誤或已註冊時
    """
    # 基本密碼驗證
    if len(req.password) < 6:
        raise HTTPException(status_code=400, detail="密碼長度至少需要 6 個字元")
    
    # 檢查 email 是否已存在
    result = await db.execute(select(User).where(User.email == req.email))
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="Email 已註冊")
    
    # 建立新使用者
    password_hash = hash_password(req.password)
    new_user = User(
        email=req.email,
        password_hash=password_hash
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return UserResponse(
        id=new_user.id,
        email=new_user.email,
        created_at=new_user.created_at
    )

@app.post("/api/login", response_model=TokenResponse)
async def login_user(req: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    """
    使用者登入
    
    Args:
        req: 登入請求，包含 email 和 password
        db: 資料庫會話
        
    Returns:
        TokenResponse: 包含 access_token 的回應
        
    Raises:
        HTTPException: 當帳號或密碼錯誤時
    """
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=401, detail="帳號或密碼錯誤")
    
    password_hash = hash_password(req.password)
    if user.password_hash != password_hash:
        raise HTTPException(status_code=401, detail="帳號或密碼錯誤")
    
    token = generate_jwt_token(user.id, user.email)
    return TokenResponse(access_token=token)

@app.post("/api/logout")
async def logout(
    request: Request, 
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> JSONResponse:
    """
    使用者登出
    
    Note:
        JWT 為 stateless，通常前端只需移除 token
        若要實作 blacklist，可在資料庫儲存已登出的 token
        
    Returns:
        JSONResponse: 登出成功訊息
    """
    return JSONResponse({"message": "登出成功，請移除本地 token"})

@app.post("/api/upload", response_model=FileResponseModel, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    request: Request = None,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
) -> FileResponseModel:
    """
    上傳 FCS 檔案（支援匿名上傳）
    
    Args:
        file: 上傳的檔案
        request: HTTP 請求物件
        db: 資料庫會話
        current_user: 當前登入的用戶（可選）
        
    Returns:
        FileResponseModel: 上傳的檔案資訊
        
    Raises:
        HTTPException: 當檔案格式不正確或檔案過大時
    """
    # 檢查檔案名稱是否存在
    if not file.filename:
        raise HTTPException(status_code=400, detail="檔案名稱不能為空")
    
    # 檢查副檔名
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"只允許 {', '.join(ALLOWED_EXTENSIONS)} 檔案"
        )
    
    # 讀取檔案內容
    contents = await file.read()
    
    # 檢查檔案大小
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400, 
            detail=f"檔案大小不可超過 {MAX_FILE_SIZE // (1024*1024*1024)}GB"
        )
    
    # 產生新檔名
    new_filename = generate_filename(file.filename, contents)
    save_path = os.path.join(DATA_DIRECTORY, new_filename)
    
    # 確保資料目錄存在
    os.makedirs(DATA_DIRECTORY, exist_ok=True)
    
    # 儲存檔案
    try:
        async with aiofiles.open(save_path, "wb") as f:
            await f.write(contents)
        
        # 為匿名上傳生成下載金鑰
        download_key = None
        if current_user is None:
            download_key = generate_download_key()
        
        # 寫入資料庫
        file_record = FileRecord(
            user_id=current_user.id if current_user else None,
            filename=new_filename,
            file_size=len(contents),
            file_path=save_path,
            status='pending',
            download_key=download_key
        )
        
        db.add(file_record)
        await db.commit()
        await db.refresh(file_record)
        
        # 觸發 Celery 任務處理 FCS 檔案
        try:
            task = celery_app.send_task(
                "celery_app.process_fcs_file",
                args=[file_record.id],
                queue="fcs_processing"
            )
            print(f"✅ 已排程 FCS 檔案處理任務，任務 ID: {task.id}, 檔案 ID: {file_record.id}")
        except Exception as celery_error:
            print(f"⚠️ Celery 任務排程失敗: {str(celery_error)}")
            # 即使 Celery 任務排程失敗，檔案上傳仍然成功
        
        return FileResponseModel(
            id=file_record.id,
            filename=file_record.filename,
            file_size=file_record.file_size,
            status=file_record.status,
            download_key=file_record.download_key,
            uploaded_at=file_record.uploaded_at,
            fcs_version=file_record.fcs_version,
            parameter_names=file_record.parameter_names,
            event_count=file_record.event_count,
            processed_at=file_record.processed_at
        )
    
    except Exception as e:
        # 如果資料庫寫入失敗，清理已儲存的檔案
        if os.path.exists(save_path):
            os.remove(save_path)
        raise HTTPException(status_code=500, detail=f"檔案上傳失敗: {str(e)}")

@app.get("/api/files", response_model=List[FileResponseModel])
async def get_user_files(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[FileResponseModel]:
    """
    取得當前用戶的所有檔案
    
    Args:
        current_user: 當前登入的用戶
        db: 資料庫會話
    
    Returns:
        List[FileResponseModel]: 用戶的檔案列表
    """
    result = await db.execute(
        select(FileRecord).where(FileRecord.user_id == current_user.id)
    )
    files = result.scalars().all()
    
    return [
        FileResponseModel(
            id=file.id,
            filename=file.filename,
            file_size=file.file_size,
            status=file.status,
            download_key=file.download_key,
            uploaded_at=file.uploaded_at,
            fcs_version=file.fcs_version,
            parameter_names=file.parameter_names,
            event_count=file.event_count,
            processed_at=file.processed_at
        )
        for file in files
    ]

@app.get("/api/download/{download_key}")
async def download_file_by_key(
    download_key: str,
    db: AsyncSession = Depends(get_db)
):
    """
    通過下載金鑰下載檔案（用於匿名上傳的檔案）
    
    Args:
        download_key: 檔案的下載金鑰
        db: 資料庫會話
        
    Returns:
        FileResponse: 檔案下載回應
        
    Raises:
        HTTPException: 當找不到檔案或檔案不存在時
    """
    # 查找具有指定 download_key 的檔案
    result = await db.execute(
        select(FileRecord).where(FileRecord.download_key == download_key)
    )
    file_record = result.scalar_one_or_none()
    
    if not file_record:
        raise HTTPException(
            status_code=404, 
            detail="找不到指定的檔案或下載金鑰無效"
        )
    
    # 檢查檔案是否存在於檔案系統中
    if not os.path.exists(file_record.file_path):
        raise HTTPException(
            status_code=404, 
            detail="檔案不存在於伺服器上"
        )
    
    # 返回檔案下載回應
    return FileResponse(
        path=file_record.file_path,
        filename=file_record.filename,
        media_type='application/octet-stream'
    )

# 首先掛載靜態文件
app.mount("/static", StaticFiles(directory="frontend/dist/assets"), name="static")

# 添加一個根路徑處理器來處理 SPA 路由
@app.get("/")
async def read_index():
    """提供首頁"""
    return FileResponse("frontend/dist/index.html")

@app.get("/users")
async def read_users():
    """提供用戶頁面（SPA 路由）"""
    return FileResponse("frontend/dist/index.html")

# 處理其他前端資源
@app.get("/{file_path:path}")
async def read_file(file_path: str):
    """提供其他前端文件或回退到 index.html"""
    full_path = f"frontend/dist/{file_path}"
    
    # 如果是實際存在的文件，直接提供
    if os.path.exists(full_path) and os.path.isfile(full_path):
        return FileResponse(full_path)
    
    # 否則提供 index.html 讓 React Router 處理
    return FileResponse("frontend/dist/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
