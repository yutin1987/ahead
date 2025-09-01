from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import os
import hashlib
from datetime import datetime

app = FastAPI()

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    # 檢查副檔名
    if not file.filename.lower().endswith(".fcs"):
        raise HTTPException(status_code=400, detail="只允許 .fcs 檔案")
    # 檢查檔案大小
    contents = await file.read()
    if len(contents) > 1024 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="檔案大小不可超過 1GB")
    # 產生新檔名：年月日時分秒 + hash
    now_str = datetime.now().strftime("%Y%m%d%H%M%S")
    file_hash = hashlib.sha256(contents).hexdigest()[:8]
    new_filename = f"{now_str}_{file_hash}.fcs"
    save_path = os.path.join("data", new_filename)
    # 儲存檔案
    with open(save_path, "wb") as f:
        f.write(contents)
        # 寫入資料庫
        from prisma import Prisma
        prisma = Prisma()
        await prisma.connect()
        await prisma.file.create({
            'data': {
                'filename': new_filename,
                'size': len(contents),
                'status': 'pending',
            }
        })
        await prisma.disconnect()
    return JSONResponse({"filename": new_filename, "path": save_path})

app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="frontend")
