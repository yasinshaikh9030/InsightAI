import React, { useEffect, useState } from 'react';
import { NavLink, Link } from 'react-router-dom';
import { BrainCircuit, Cpu, Database, CheckCircle, XCircle, Activity, ExternalLink } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';
import logoImg from '../assets/insighAI logo.png';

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
    <header className="sticky top-0 z-40 w-full shrink-0 border-b border-gray-100 bg-white/90 backdrop-blur-md px-3 py-2.5 sm:px-6 sm:py-3.5 flex items-center justify-between gap-3">
      {/* Brand */}
      <Link to="/" className="flex items-center gap-3 group" aria-label="Return to InsightAI landing page">
        <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-2xl bg-white border border-gray-100 p-1 flex items-center justify-center shadow-sm group-hover:scale-105 transition-transform overflow-hidden">
          <img src={logoImg} alt="InsightAI Logo" className="w-full h-full object-contain" />
        </div>
        <div>
          <h1 className="text-lg sm:text-xl font-bold tracking-tight text-dark flex items-center gap-1 leading-none m-0">
            Insight<span className="text-primary">AI</span>
          </h1>
          <p className="hidden sm:block text-[11px] text-gray-400 mt-1">Intelligent Business Analytics &amp; Document AI</p>
        </div>
      </Link>

      {/* System Status & Navigation Indicators */}
      <div className="flex items-center gap-2 sm:gap-4 text-xs font-medium">
        
        {/* MLflow & API Usage Quick Link */}
        <NavLink
          to="/workspace/usage"
          className={({ isActive }) =>
            `hidden sm:flex items-center gap-2 px-3.5 py-1.5 rounded-full border transition-all ${
              isActive
                ? 'bg-primary/10 border-primary/30 text-primary font-bold shadow-sm'
                : 'bg-secondary/60 hover:bg-secondary border-gray-100 text-gray-700 hover:border-gray-200'
            }`
          }
        >
          <Activity className="w-3.5 h-3.5 text-primary" />
          <span>API Usage &amp; MLflow</span>
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
        </NavLink>

        <div className="hidden md:flex items-center gap-2 text-gray-500 bg-secondary/60 px-3 py-1.5 rounded-full border border-gray-100">
          <Database className="w-3.5 h-3.5 text-primary" />
          <span>Neon PostgreSQL</span>
        </div>
        
        <div className="hidden lg:flex items-center gap-2 text-gray-500 bg-secondary/60 px-3 py-1.5 rounded-full border border-gray-100">
          <Cpu className="w-3.5 h-3.5 text-primary" />
          <span>Groq LLaMA 3.3</span>
        </div>

        <div className="flex items-center gap-1.5 bg-secondary/60 px-2 py-1.5 sm:px-3 rounded-full border border-gray-100">
          <span className="hidden sm:inline text-[11px] text-gray-400">API:</span>
          {apiStatus === 'online' && (
            <span className="flex items-center gap-1 text-[11px] font-bold text-emerald-600">
              <CheckCircle className="w-3 h-3 fill-emerald-50 text-emerald-600" />
              Online
            </span>
          )}
          {apiStatus === 'offline' && (
            <span className="flex items-center gap-1 text-[11px] font-bold text-rose-600">
              <XCircle className="w-3 h-3 fill-rose-50 text-rose-600" />
              Offline
            </span>
          )}
          {apiStatus === 'error' && (
            <span className="flex items-center gap-1 text-[11px] font-bold text-amber-600">
              <XCircle className="w-3 h-3 fill-amber-50 text-amber-600" />
              Error
            </span>
          )}
          {apiStatus === 'checking' && (
            <span className="flex items-center gap-1 text-[11px] text-gray-400 animate-pulse">
              Checking...
            </span>
          )}
        </div>
      </div>
    </header>
  );
}

export default Navbar;
