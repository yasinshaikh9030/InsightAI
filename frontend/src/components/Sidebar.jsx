import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, BarChart3, FileText, Activity, HelpCircle, SearchCheck } from 'lucide-react';

function Sidebar() {
  const menuItems = [
    { name: 'Dashboard', path: '/workspace', icon: LayoutDashboard },
    { name: 'CSV Analytics', path: '/workspace/analytics', icon: BarChart3 },
    { name: 'PDF Documents', path: '/workspace/documents', icon: FileText },
    { name: 'RCA Agent', path: '/workspace/rca', icon: SearchCheck },
    { name: 'API Usage & MLflow', path: '/workspace/usage', icon: Activity }
  ];

  return (
    <aside className="w-64 border-r border-gray-100 bg-white h-[calc(100vh-73px)] flex flex-col justify-between p-4">
      {/* Navigation */}
      <nav className="flex flex-col gap-1">
        <p className="text-xxs font-bold text-gray-400 px-3 uppercase tracking-wider mb-2">Workspace</p>
        
        {menuItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium text-sm transition-all duration-200 ${
                  isActive
                    ? 'bg-primary/10 text-primary'
                    : 'text-gray-500 hover:bg-secondary hover:text-dark'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              <span>{item.name}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Footer Info */}
      <div className="bg-secondary/50 p-4 rounded-2xl border border-gray-100/50">
        <div className="flex items-center gap-2 mb-1.5">
          <HelpCircle className="w-4 h-4 text-primary" />
          <span className="text-xs font-semibold text-dark">Need Help?</span>
        </div>
        <p className="text-xxs text-gray-400 leading-normal">
          Ask questions like: "What were sales last month?" or "Retrieve refund policy from files".
        </p>
      </div>
    </aside>
  );
}

export default Sidebar;
