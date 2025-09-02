import React, { useState } from 'react';

function UploadPage() {
  const [result, setResult] = useState('');
  const [downloadUrl, setDownloadUrl] = useState('');
  const [copySuccess, setCopySuccess] = useState(false);
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    const fileInput = e.target.elements.file;
    if (!fileInput.files.length) return;
    
    // 重置狀態
    setResult('');
    setDownloadUrl('');
    setCopySuccess(false);
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    try {
      const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });
      
      if (res.ok) {
        const data = await res.json();
        setResult('上傳成功！');

        console.log(data);
        
        // 如果有 download_key，生成下載網址
        if (data.download_key) {
          const downloadLink = `${window.location.origin}/api/download/${data.download_key}`;
          setDownloadUrl(downloadLink);
        }
      } else {
        const text = await res.text();
        setResult(`錯誤：${text}`);
      }
    } catch {
      setResult('上傳失敗');
    }
  };
  
  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(downloadUrl);
      setCopySuccess(true);
      setTimeout(() => setCopySuccess(false), 2000); // 2秒後重置
    } catch (err) {
      console.error('複製失敗:', err);
      // 降級方案：使用傳統的複製方法
      const textArea = document.createElement('textarea');
      textArea.value = downloadUrl;
      document.body.appendChild(textArea);
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
      setCopySuccess(true);
      setTimeout(() => setCopySuccess(false), 2000);
    }
  };
  
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div className="bg-white rounded-lg shadow-lg p-8 border border-gray-200">
          <div className="text-center">
            <h2 className="text-3xl font-bold text-gray-900 mb-8">檔案上傳</h2>
          </div>
          
          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label htmlFor="fileInput" className="block text-sm font-medium text-gray-700 mb-2">
                選擇檔案
              </label>
              <input
                type="file"
                name="file"
                id="fileInput"
                required
                className="block w-full text-sm text-gray-900 border border-gray-300 rounded-lg cursor-pointer bg-gray-50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 file:mr-4 file:py-2 file:px-4 file:rounded-l-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 transition-all duration-200"
              />
            </div>
            
            <button
              type="submit"
              className="w-full flex justify-center py-3 px-4 border border-transparent text-sm font-medium rounded-lg text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors duration-200 transform hover:scale-105"
            >
              上傳檔案
            </button>
          </form>
          
          {result && (
            <div className={`mt-6 p-4 rounded-lg text-center font-medium ${
              result.includes('成功') 
                ? 'bg-green-50 text-green-800 border border-green-200' 
                : 'bg-red-50 text-red-800 border border-red-200'
            }`}>
              {result}
            </div>
          )}
          
          {downloadUrl && (
            <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h3 className="text-sm font-semibold text-blue-900 mb-3">下載網址</h3>
              <div className="flex items-center space-x-2">
                <input
                  type="text"
                  value={downloadUrl}
                  readOnly
                  className="flex-1 px-3 py-2 text-sm bg-white border border-blue-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <button
                  onClick={copyToClipboard}
                  className={`px-4 py-2 text-sm font-medium rounded-lg transition-all duration-200 ${
                    copySuccess
                      ? 'bg-green-600 text-white'
                      : 'bg-blue-600 text-white hover:bg-blue-700'
                  }`}
                >
                  {copySuccess ? '已複製!' : '複製'}
                </button>
              </div>
              <p className="text-xs text-blue-700 mt-2">
                請保存此網址，您可以使用它來下載您的檔案
              </p>
            </div>
          )}
        </div>
        
        {/* Desktop-specific enhancements */}
        <div className="hidden lg:block text-center">
          <p className="text-sm text-gray-600">
            支援的檔案格式：FCS 檔案
          </p>
        </div>
      </div>
    </div>
  );
}

export default UploadPage;
