#!/usr/bin/env python3
"""
測試 SQLAlchemy 連接和基本功能
"""

import asyncio
import sys
import os

# 添加當前目錄到 Python 路徑
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import async_engine, User, FileRecord, Base

async def test_database():
    """測試資料庫連接和表格創建"""
    try:
        # 測試異步連接
        async with async_engine.begin() as conn:
            print("✅ 資料庫連接成功！")
            
            # 創建所有表格
            await conn.run_sync(Base.metadata.create_all)
            print("✅ 資料表創建成功！")
            
            print("\n📋 已創建的資料表：")
            print(f"  - {User.__tablename__}")
            print(f"  - {FileRecord.__tablename__}")
            
        print("\n🎉 SQLAlchemy 設定完成，可以開始使用！")
        
    except Exception as e:
        print(f"❌ 資料庫連接失敗: {e}")
        print("\n💡 請確認：")
        print("  1. PostgreSQL 服務是否已啟動")
        print("  2. DATABASE_URL 環境變數是否正確設定")
        print("  3. 資料庫使用者權限是否正確")

if __name__ == "__main__":
    print("🔧 測試 SQLAlchemy 設定...")
    asyncio.run(test_database())
