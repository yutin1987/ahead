import React, { useState } from 'react';

function UploadPage() {
  const [result, setResult] = useState('');
  const handleSubmit = async (e) => {
    e.preventDefault();
    const fileInput = e.target.elements.file;
    if (!fileInput.files.length) return;
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    try {
  const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });
      const text = await res.text();
      setResult(res.ok ? '上傳成功！' : `錯誤：${text}`);
    } catch (err) {
      setResult('上傳失敗');
    }
  };
  return (
    <div className="container">
      <h2>檔案上傳</h2>
      <form id="uploadForm" onSubmit={handleSubmit}>
        <input type="file" name="file" id="fileInput" required />
        <button type="submit">上傳</button>
      </form>
      <div id="result">{result}</div>
      <style>{`
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 400px; margin: 40px auto; padding: 20px; border: 1px solid #ccc; border-radius: 8px; }
        h2 { text-align: center; }
        input[type='file'] { margin-bottom: 16px; }
        button { width: 100%; padding: 8px; }
        #result { margin-top: 16px; text-align: center; }
      `}</style>
    </div>
  );
}

export default UploadPage;
