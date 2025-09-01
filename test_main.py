import os
import io
from fastapi.testclient import TestClient
from main import app

def test_upload_fcs():
    client = TestClient(app)
    # 建立一個假的 fcs 檔案內容
    fake_fcs = io.BytesIO(b"FCS fake data")
    response = client.post("/upload", files={"file": ("test.fcs", fake_fcs, "application/octet-stream")})
    assert response.status_code == 200
    data = response.json()
    assert data["filename"].endswith(".fcs")
    assert os.path.exists(data["path"])
    # 清理測試檔案
    os.remove(data["path"])

def test_upload_non_fcs():
    client = TestClient(app)
    fake_txt = io.BytesIO(b"not fcs")
    response = client.post("/upload", files={"file": ("test.txt", fake_txt, "text/plain")})
    assert response.status_code == 400
    assert response.json()["detail"] == "只允許 .fcs 檔案"

def test_upload_too_large():
    client = TestClient(app)
    # 建立超過 1GB 的檔案
    big_file = io.BytesIO(b"0" * (1024 * 1024 * 1024 + 1))
    response = client.post("/upload", files={"file": ("big.fcs", big_file, "application/octet-stream")})
    assert response.status_code == 400
    assert response.json()["detail"] == "檔案大小不可超過 1GB"
