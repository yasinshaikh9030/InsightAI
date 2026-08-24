import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import Analytics from './pages/Analytics';
import Documents from './pages/Documents';
import ApiUsage from './pages/ApiUsage';
import RCAAgent from './pages/RCAAgent';

function App() {
  return (
    <Router>
      <div className="flex flex-col h-screen w-screen overflow-hidden bg-white">
        {/* Top Header Navbar */}
        <Navbar />

        {/* Workspace Layout */}
        <div className="flex flex-1 overflow-hidden">
          {/* Left Sidebar Navigation */}
          <Sidebar />

          {/* Page Container */}
          <main className="flex-1 flex flex-col overflow-hidden bg-white">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/documents" element={<Documents />} />
              <Route path="/usage" element={<ApiUsage />} />
              <Route path="/rca" element={<RCAAgent />} />
            </Routes>
          </main>
        </div>
      </div>
    </Router>
  );
}

export default App;
