"""
Celery 應用配置

用於處理非同步任務，如 FCS 檔案解析
"""

import os
import json
from datetime import datetime
from celery import Celery
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import fcsparser

# 配置
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://fastapi:fastapi@localhost:5432/fastapidb")

# 創建 Celery 應用
celery_app = Celery(
    "fcs_processor",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["celery_app"]
)

# Celery 配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "celery_app.process_fcs_file": {"queue": "fcs_processing"}
    }
)

# 資料庫設定
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 定義 FileRecord 模型（避免循環匯入）
Base = declarative_base()

class FileRecord(Base):
    """檔案記錄資料模型"""
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_path = Column(Text, nullable=False)
    status = Column(String(50), default="pending")
    download_key = Column(String(20), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    # FCS 檔案相關欄位
    fcs_version = Column(String(10), nullable=True)
    parameter_names = Column(Text, nullable=True)
    event_count = Column(Integer, nullable=True)
    processed_at = Column(DateTime, nullable=True)


@celery_app.task(bind=True)
def process_fcs_file(self, file_id: int):
    """
    處理 FCS 檔案的 Celery 任務
    
    Args:
        file_id: 檔案記錄的 ID
        
    Returns:
        dict: 處理結果，包含成功狀態和相關資訊
    """
    db = SessionLocal()
    
    try:
        # 取得檔案記錄
        file_record = db.query(FileRecord).filter(FileRecord.id == file_id).first()
        
        if not file_record:
            raise Exception(f"找不到檔案記錄 ID: {file_id}")
        
        # 更新狀態為 running
        file_record.status = "running"
        db.commit()
        
        # 使用 fcsparser 讀取 FCS 檔案
        try:
            # 讀取 FCS 檔案
            meta, data = fcsparser.parse(file_record.file_path, reformat_meta=True)
            
            # 取得 FCS 版本 - 從 meta 資料中提取
            fcs_version = "Unknown"
            
            # 嘗試從不同的欄位獲取版本資訊
            if '$FIL' in meta:
                fcs_version = meta['$FIL']
            elif 'FCS' in meta:
                fcs_version = meta['FCS']
            elif '$VER' in meta:
                fcs_version = meta['$VER']
            
            # 取得所有參數名稱 (PnN)
            parameter_names = []
            
            # 取得參數數量
            if '$PAR' in meta:
                par_count = int(meta['$PAR'])
                
                # 提取每個參數的名稱
                for i in range(1, par_count + 1):
                    pn_name_key = f'P{i}N'
                    pn_short_key = f'P{i}S'
                    
                    if pn_name_key in meta:
                        parameter_names.append(meta[pn_name_key])
                    elif pn_short_key in meta:
                        parameter_names.append(meta[pn_short_key])
                    else:
                        parameter_names.append(f"Parameter_{i}")
            
            # 如果沒有找到參數，使用 dataframe 的 column 名稱
            if not parameter_names:
                try:
                    parameter_names = list(data.columns)
                except:
                    parameter_names = ["Unknown"]
            
            # 取得 event 數量
            try:
                if '$TOT' in meta:
                    event_count = int(meta['$TOT'])
                else:
                    # 如果沒有 $TOT，計算資料行數
                    event_count = len(data)
            except:
                event_count = 0
            
            # 將參數名稱轉換為 JSON 字串
            parameter_names_json = json.dumps(parameter_names, ensure_ascii=False)
            
            # 更新資料庫記錄
            file_record.fcs_version = fcs_version
            file_record.parameter_names = parameter_names_json
            file_record.event_count = event_count
            file_record.status = "finished"
            file_record.processed_at = datetime.utcnow()
            
            db.commit()
            
            return {
                "success": True,
                "file_id": file_id,
                "fcs_version": fcs_version,
                "parameter_count": len(parameter_names),
                "event_count": event_count,
                "message": "FCS 檔案處理完成"
            }
            
        except Exception as fcs_error:
            # FCS 檔案處理失敗
            file_record.status = "failed"
            db.commit()
            
            raise Exception(f"FCS 檔案處理失敗: {str(fcs_error)}")
            
    except Exception as e:
        # 任務執行失敗
        if 'file_record' in locals():
            file_record.status = "failed"
            db.commit()
        
        # 記錄錯誤並重新拋出
        self.retry(countdown=60, max_retries=3, exc=e)
        
    finally:
        db.close()


@celery_app.task
def get_task_status(task_id: str):
    """
    取得任務狀態
    
    Args:
        task_id: Celery 任務 ID
        
    Returns:
        dict: 任務狀態資訊
    """
    result = celery_app.AsyncResult(task_id)
    
    return {
        "task_id": task_id,
        "status": result.status,
        "result": result.result if result.ready() else None
    }


if __name__ == "__main__":
    # 啟動 Celery worker
    celery_app.start()
