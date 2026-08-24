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
    <aside className="fixed inset-x-0 bottom-0 z-50 h-16 border-t border-gray-100 bg-white/95 backdrop-blur-md flex p-1.5 md:static md:w-64 md:h-auto md:border-t-0 md:border-r md:flex-col md:justify-between md:p-4">
      {/* Navigation */}
      <nav className="flex w-full items-stretch justify-around gap-1 md:flex-col">
        <p className="hidden text-xxs font-bold text-gray-400 px-3 uppercase tracking-wider mb-2 md:block">Workspace</p>
        
        {menuItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex flex-1 flex-col items-center justify-center gap-0.5 px-1 py-1.5 rounded-xl font-medium text-[9px] transition-all duration-200 md:flex-none md:flex-row md:justify-start md:gap-3 md:px-3 md:py-2.5 md:text-sm ${
                  isActive
                    ? 'bg-primary/10 text-primary'
                    : 'text-gray-500 hover:bg-secondary hover:text-dark'
                }`
              }
            >
              <Icon className="w-4 h-4 md:w-5 md:h-5" />
              <span>{item.name}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Footer Info */}
      <div className="hidden bg-secondary/50 p-4 rounded-2xl border border-gray-100/50 md:block">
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
