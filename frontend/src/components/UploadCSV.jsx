import React, { useState, useCallback } from 'react';
import { UploadCloud, CheckCircle, AlertCircle, FileSpreadsheet, Layers, BarChart2 } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function UploadCSV({ onUploadSuccess }) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [profile, setProfile] = useState(null);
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
    if (!file.name.endsWith('.csv')) {
      setError("Only CSV files (.csv) are supported.");
      return;
    }

    setUploading(true);
    setError(null);
    setProfile(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/csv/upload`, formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setProfile(response.data);
      if (onUploadSuccess) {
        onUploadSuccess(response.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || "An error occurred while uploading. Ensure the backend server is running.");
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
          id="csv-file-input" 
          className="hidden" 
          accept=".csv" 
          onChange={handleChange}
          disabled={uploading}
        />
        <label htmlFor="csv-file-input" className="w-full h-full cursor-pointer flex flex-col items-center">
          <div className="bg-primary/10 p-4 rounded-full text-primary mb-4">
            <UploadCloud className="w-8 h-8" />
          </div>
          
          <h3 className="text-lg font-bold text-dark mb-1">Upload Business Dataset</h3>
          <p className="text-sm text-gray-400 mb-6 max-w-sm">
            Drag & drop your CSV file here, or click to browse. The assistant will clean and profile it automatically.
          </p>

          <span className="bg-white border border-gray-100 text-dark text-xs font-bold px-4 py-2 rounded-xl shadow-sm hover:shadow-md transition-shadow">
            Select CSV File
          </span>
        </label>

        {uploading && (
          <div className="absolute inset-0 bg-white/95 rounded-3xl flex flex-col items-center justify-center p-8 z-10 animate-fade-in">
            <div className="w-12 h-12 border-4 border-primary border-t-transparent rounded-full animate-spin mb-4"></div>
            <h4 className="text-base font-bold text-dark mb-1">Cleaning &amp; Indexing Dataset...</h4>
            <p className="text-xs text-gray-500 mb-6 text-center max-w-xs">Please wait while the AI standardizes data types and generates statistics.</p>
            
            <div className="w-full max-w-xs bg-secondary/80 rounded-2xl p-4 border border-gray-100 flex flex-col gap-2.5 text-xs">
              <div className="flex items-center gap-2 text-emerald-600 font-semibold">
                <CheckCircle className="w-4 h-4 fill-emerald-100" />
                <span>1. Uploading CSV to server</span>
              </div>
              <div className="flex items-center gap-2 text-primary font-semibold animate-pulse">
                <div className="w-4 h-4 rounded-full border-2 border-primary border-t-transparent animate-spin"></div>
                <span>2. Cleaning data &amp; imputing nulls</span>
              </div>
              <div className="flex items-center gap-2 text-gray-400">
                <div className="w-3.5 h-3.5 rounded-full border border-gray-300 ml-0.5"></div>
                <span>3. Calculating summary stats &amp; types</span>
              </div>
              <div className="flex items-center gap-2 text-gray-400">
                <div className="w-3.5 h-3.5 rounded-full border border-gray-300 ml-0.5"></div>
                <span>4. Indexing into database tables</span>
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
            <h4 className="text-sm font-bold">Upload Failed</h4>
            <p className="text-xs mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Profiling Result Summary */}
      {profile && (
        <div className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm animate-fade-in">
          <div className="flex items-center justify-between border-b border-gray-100 pb-4 mb-6">
            <div className="flex items-center gap-3">
              <div className="bg-emerald-50 text-emerald-600 p-2.5 rounded-xl">
                <FileSpreadsheet className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-md font-bold text-dark">Table: <span className="text-primary">{profile.table_name}</span></h3>
                <p className="text-xs text-emerald-600 flex items-center gap-1 mt-0.5">
                  <CheckCircle className="w-3.5 h-3.5 fill-emerald-50" /> Loaded in SQLite & ready for queries
                </p>
              </div>
            </div>
            <div className="flex items-center gap-6">
              <div className="text-right">
                <span className="text-xxs text-gray-400 uppercase tracking-wider block">Rows</span>
                <span className="text-lg font-extrabold text-dark">{profile.row_count.toLocaleString()}</span>
              </div>
              <div className="text-right">
                <span className="text-xxs text-gray-400 uppercase tracking-wider block">Columns</span>
                <span className="text-lg font-extrabold text-dark">{profile.column_count}</span>
              </div>
            </div>
          </div>

          <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Schema & Columns Profile</h4>
          
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-gray-100 text-gray-400 text-xs">
                  <th className="pb-2 font-medium">Name</th>
                  <th className="pb-2 font-medium">Type</th>
                  <th className="pb-2 font-medium text-right">Null Count (%)</th>
                  <th className="pb-2 font-medium text-right">Unique Vals</th>
                  <th className="pb-2 font-medium pl-6">Sample Values</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {profile.columns.map((col) => (
                  <tr key={col.name} className="hover:bg-secondary/20">
                    <td className="py-2.5 font-bold text-dark font-mono text-xs">{col.name}</td>
                    <td className="py-2.5">
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                        col.type === 'numeric' 
                          ? 'bg-blue-50 text-blue-600' 
                          : col.type === 'datetime' 
                          ? 'bg-amber-50 text-amber-600' 
                          : 'bg-purple-50 text-purple-600'
                      }`}>
                        {col.type}
                      </span>
                    </td>
                    <td className="py-2.5 text-right font-semibold text-gray-600">
                      {col.null_count > 0 ? `${col.null_count} (${col.null_percentage.toFixed(1)}%)` : '0 (0%)'}
                    </td>
                    <td className="py-2.5 text-right font-semibold text-gray-600">{col.unique_count}</td>
                    <td className="py-2.5 pl-6 text-xs text-gray-400 truncate max-w-xs">
                      {col.sample_values.map(String).join(', ')}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

export default UploadCSV;
