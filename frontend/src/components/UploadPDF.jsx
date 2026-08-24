import React, { useState, useCallback } from 'react';
import { UploadCloud, CheckCircle, AlertCircle, FileText, Layers } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function UploadPDF({ onUploadSuccess }) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const uploadFile = async (file) => {
    if (!file) return;
    if (!file.name.endsWith('.pdf')) {
      setError("Only PDF files (.pdf) are supported.");
      return;
    }

    setUploading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/pdf/upload`, formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setResult(response.data);
      if (onUploadSuccess) {
        onUploadSuccess(response.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || "An error occurred while uploading the PDF. Check if the server is active.");
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      uploadFile(e.dataTransfer.files[0]);
    }
  }, []);

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      uploadFile(e.target.files[0]);
    }
  };

  return (
    <div className="flex flex-col gap-6">
      {/* Upload Zone */}
      <div 
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-3xl p-6 sm:p-10 flex flex-col items-center justify-center text-center cursor-pointer transition-all duration-300 relative ${
          dragActive 
            ? 'border-primary bg-primary/5 scale-[0.99]' 
            : 'border-gray-200 hover:border-primary/50 hover:bg-secondary/50'
        }`}
      >
        <input 
          type="file" 
          id="pdf-file-input" 
          className="hidden" 
          accept=".pdf" 
          onChange={handleChange}
          disabled={uploading}
        />
        <label htmlFor="pdf-file-input" className="w-full h-full cursor-pointer flex flex-col items-center">
          <div className="bg-primary/10 p-4 rounded-full text-primary mb-4">
            <FileText className="w-8 h-8" />
          </div>
          
          <h3 className="text-lg font-bold text-dark mb-1">Upload Report / PDF Guide</h3>
          <p className="text-sm text-gray-400 mb-6 max-w-sm">
            Drag & drop your PDF file here, or click to browse. The document will be text-extracted, chunked, and embedded into ChromaDB.
          </p>

          <span className="bg-white border border-gray-100 text-dark text-xs font-bold px-4 py-2 rounded-xl shadow-sm hover:shadow-md transition-shadow">
            Select PDF File
          </span>
        </label>

        {uploading && (
          <div className="absolute inset-0 bg-white/95 rounded-3xl flex flex-col items-center justify-center p-8 z-10 animate-fade-in">
            <div className="w-12 h-12 border-4 border-primary border-t-transparent rounded-full animate-spin mb-4"></div>
            <h4 className="text-base font-bold text-dark mb-1">Indexing PDF into Vector Store...</h4>
            <p className="text-xs text-gray-500 mb-6 text-center max-w-xs">Please wait while the AI extracts text and calculates embeddings.</p>
            
            <div className="w-full max-w-xs bg-secondary/80 rounded-2xl p-4 border border-gray-100 flex flex-col gap-2.5 text-xs">
              <div className="flex items-center gap-2 text-emerald-600 font-semibold">
                <CheckCircle className="w-4 h-4 fill-emerald-100" />
                <span>1. Uploading file to storage</span>
              </div>
              <div className="flex items-center gap-2 text-primary font-semibold animate-pulse">
                <div className="w-4 h-4 rounded-full border-2 border-primary border-t-transparent animate-spin"></div>
                <span>2. Extracting text &amp; chunking</span>
              </div>
              <div className="flex items-center gap-2 text-gray-400">
                <div className="w-3.5 h-3.5 rounded-full border border-gray-300 ml-0.5"></div>
                <span>3. Vectorizing with embeddings model</span>
              </div>
              <div className="flex items-center gap-2 text-gray-400">
                <div className="w-3.5 h-3.5 rounded-full border border-gray-300 ml-0.5"></div>
                <span>4. Indexing in ChromaDB</span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Error Message */}
      {error && (
        <div className="bg-rose-50 border border-rose-100 text-rose-700 px-4 py-3 rounded-2xl flex items-start gap-3">
          <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
          <div>
            <h4 className="text-sm font-bold">PDF Ingestion Failed</h4>
            <p className="text-xs mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* RAG Profiling Result */}
      {result && (
        <div className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm animate-fade-in">
          <div className="flex items-center justify-between border-b border-gray-100 pb-4 mb-5">
            <div className="flex items-center gap-3">
              <div className="bg-emerald-50 text-emerald-600 p-2.5 rounded-xl">
                <CheckCircle className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-md font-bold text-dark">{result.filename}</h3>
                <p className="text-xs text-emerald-600 flex items-center gap-1 mt-0.5">
                  Vector index loaded successfully in ChromaDB
                </p>
                {result.url && (
                  <p className="text-xs text-sky-600 font-medium mt-1">
                    ☁️ Saved to Cloudinary: <a href={result.url} target="_blank" rel="noreferrer" className="underline font-bold hover:text-sky-800">View file</a>
                  </p>
                )}
              </div>
            </div>
          </div>

          <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4">Indexing Details</h4>

          <div className="grid grid-cols-3 gap-4">
            <div className="bg-secondary/50 p-4 rounded-2xl border border-gray-100/50">
              <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider block">Characters</span>
              <span className="text-lg font-black text-dark mt-1 block">{result.stats?.char_count?.toLocaleString()}</span>
            </div>
            
            <div className="bg-secondary/50 p-4 rounded-2xl border border-gray-100/50">
              <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider block">Words</span>
              <span className="text-lg font-black text-dark mt-1 block">{result.stats?.word_count?.toLocaleString()}</span>
            </div>

            <div className="bg-secondary/50 p-4 rounded-2xl border border-gray-100/50 flex items-center justify-between">
              <div>
                <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider block">Vector Chunks</span>
                <span className="text-lg font-black text-dark mt-1 block">{result.stats?.chunk_count}</span>
              </div>
              <div className="bg-primary/10 text-primary p-2 rounded-xl">
                <Layers className="w-5 h-5" />
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default UploadPDF;
