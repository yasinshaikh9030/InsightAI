import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import Analytics from './pages/Analytics';
import Documents from './pages/Documents';
import ApiUsage from './pages/ApiUsage';
import RCAAgent from './pages/RCAAgent';
import Landing from './pages/Landing';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/workspace/*" element={<Workspace />} />
      </Routes>
    </Router>
  );
}

function Workspace() {
  return (
      <div className="flex flex-col h-[100dvh] w-full overflow-hidden bg-white">
        {/* Top Header Navbar */}
        <Navbar />

        {/* Workspace Layout */}
        <div className="flex flex-1 min-h-0 overflow-hidden">
          {/* Left Sidebar Navigation */}
          <Sidebar />

          {/* Page Container */}
          <main className="flex-1 min-w-0 flex flex-col overflow-hidden bg-white pb-16 md:pb-0">
            <Routes>
              <Route index element={<Dashboard />} />
              <Route path="analytics" element={<Analytics />} />
              <Route path="documents" element={<Documents />} />
              <Route path="usage" element={<ApiUsage />} />
              <Route path="rca" element={<RCAAgent />} />
            </Routes>
          </main>
        </div>
      </div>
  );
}

export default App;
