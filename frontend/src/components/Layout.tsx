import { useState } from "react";
import { Link, useLocation } from "react-router-dom";

const navItems = [
  { path: "/dashboard", label: "仪表盘", icon: "chart-line" },
  { path: "/targets", label: "目标企业配置", icon: "bullseye" },
  { path: "/sources", label: "数据源配置", icon: "rss" },
  { path: "/keywords", label: "监控关键词", icon: "tags" },
  { path: "/reports", label: "每日商机报表", icon: "newspaper" },
  { path: "/history", label: "历史报表", icon: "history" },
  { path: "/settings", label: "系统设置", icon: "cog" },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();

  return (
    <div className="min-h-screen flex">
      <aside
        className={`fixed left-0 top-0 h-full w-64 bg-slate-900 text-white shadow-2xl z-50 transform transition-transform duration-300 lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="p-6 border-b border-slate-800 flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-lg flex items-center justify-center">
            <i className="fas fa-leaf text-white text-lg" />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight">商机监控助手</h1>
            <p className="text-xs text-slate-400">绿色转型智能监控</p>
          </div>
        </div>
        <nav className="p-4 space-y-2">
          {navItems.map(({ path, label, icon }) => (
            <Link
              key={path}
              to={path}
              onClick={() => setSidebarOpen(false)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                location.pathname === path
                  ? "bg-emerald-600 text-white"
                  : "text-slate-400 hover:bg-slate-800 hover:text-white"
              }`}
            >
              <i className={`fas fa-${icon} w-5`} />
              <span>{label}</span>
            </Link>
          ))}
        </nav>
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-slate-800">
          <div className="flex items-center gap-3 text-sm text-slate-400">
            <div className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" />
            <span>监控运行中</span>
          </div>
        </div>
      </aside>

      <main className="flex-1 lg:ml-64 min-h-screen p-8">
        <header className="flex justify-between items-center mb-8 bg-white/95 backdrop-blur p-4 rounded-2xl shadow-sm sticky top-4 z-40">
          <button
            onClick={() => setSidebarOpen(true)}
            className="lg:hidden text-slate-600 hover:text-slate-900"
          >
            <i className="fas fa-bars text-xl" />
          </button>
          <h2 className="text-2xl font-bold text-slate-800">
            {navItems.find((n) => n.path === location.pathname)?.label || "商机监控助手"}
          </h2>
          <div className="w-10 h-10 bg-gradient-to-br from-slate-700 to-slate-900 rounded-full flex items-center justify-center text-white">
            <i className="fas fa-user" />
          </div>
        </header>
        {children}
      </main>
    </div>
  );
}
