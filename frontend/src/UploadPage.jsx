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
