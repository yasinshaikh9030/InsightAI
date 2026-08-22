import React, { useEffect, useState } from 'react';
import { BrainCircuit, Cpu, Database, CheckCircle, XCircle } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function Navbar() {
  const [apiStatus, setApiStatus] = useState('checking');

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/health`);
        if (response.data && response.data.status === 'healthy') {
          setApiStatus('online');
        } else {
          setApiStatus('error');
        }
      } catch (err) {
        setApiStatus('offline');
      }
    };
    
    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="sticky top-0 z-40 w-full border-b border-gray-100 bg-white/80 backdrop-blur-md px-6 py-4 flex items-center justify-between">
      {/* Brand */}
      <div className="flex items-center gap-3">
        <div className="bg-primary p-2 rounded-xl text-white shadow-md shadow-primary/20">
          <BrainCircuit className="w-6 h-6 animate-pulse" />
        </div>
        <div>
          <h1 className="text-xl font-bold tracking-tight text-dark flex items-center gap-1.5 leading-none m-0">
            Insight<span className="text-primary">AI</span>
          </h1>
          <p className="text-xs text-gray-400 mt-1">AI-Powered Business Intelligence Assistant</p>
        </div>
      </div>

      {/* System Status Indicators */}
      <div className="flex items-center gap-5 text-sm font-medium">
        <div className="flex items-center gap-2 text-gray-500 bg-secondary/80 px-3 py-1.5 rounded-full border border-gray-100">
          <Database className="w-4 h-4 text-primary" />
          <span>Neon PostgreSQL</span>
        </div>
        
        <div className="flex items-center gap-2 text-gray-500 bg-secondary/80 px-3 py-1.5 rounded-full border border-gray-100">
          <Cpu className="w-4 h-4 text-primary" />
          <span>Groq Llama 3.3</span>
        </div>

        <div className="flex items-center gap-2 bg-secondary/80 px-3 py-1.5 rounded-full border border-gray-100">
          <span className="text-xs text-gray-400">API Status:</span>
          {apiStatus === 'online' && (
            <span className="flex items-center gap-1.5 text-xs text-emerald-600">
              <CheckCircle className="w-3.5 h-3.5 fill-emerald-50 text-emerald-600" />
              Online
            </span>
          )}
          {apiStatus === 'offline' && (
            <span className="flex items-center gap-1.5 text-xs text-rose-600">
              <XCircle className="w-3.5 h-3.5 fill-rose-50 text-rose-600" />
              Offline
            </span>
          )}
          {apiStatus === 'error' && (
            <span className="flex items-center gap-1.5 text-xs text-amber-600">
              <XCircle className="w-3.5 h-3.5 fill-amber-50 text-amber-600" />
              Error
            </span>
          )}
          {apiStatus === 'checking' && (
            <span className="flex items-center gap-1.5 text-xs text-gray-400 animate-pulse">
              Checking...
            </span>
          )}
        </div>
      </div>
    </header>
  );
}

export default Navbar;
