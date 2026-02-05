import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { PieChart, Pie, Cell, ResponsiveContainer, Legend } from "recharts";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer as RC2 } from "recharts";
import { api, type DashboardStats } from "../api/client";

const COLORS = ["#059669", "#0d9488", "#0891b2", "#6366f1", "#94a3b8"];

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.dashboard.stats().then(setStats).finally(() => setLoading(false));
  }, []);

  if (loading || !stats) {
    return (
      <div className="flex items-center justify-center h-64">
        <span className="text-slate-500">加载中...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-sm text-slate-500 mb-1">今日新增商机</p>
              <h3 className="text-3xl font-bold text-emerald-600">{stats.today_new}</h3>
            </div>
            <div className="w-12 h-12 bg-emerald-50 rounded-xl flex items-center justify-center text-emerald-600">
              <i className="fas fa-bolt text-xl" />
            </div>
          </div>
        </div>
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-sm text-slate-500 mb-1">监控企业数</p>
              <h3 className="text-3xl font-bold text-slate-800">{stats.company_count}</h3>
            </div>
            <div className="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center text-blue-600">
              <i className="fas fa-building text-xl" />
            </div>
          </div>
        </div>
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-sm text-slate-500 mb-1">本月累计商机</p>
              <h3 className="text-3xl font-bold text-slate-800">{stats.month_total}</h3>
            </div>
            <div className="w-12 h-12 bg-amber-50 rounded-xl flex items-center justify-center text-amber-600">
              <i className="fas fa-chart-bar text-xl" />
            </div>
          </div>
        </div>
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-sm text-slate-500 mb-1">重点跟进项目</p>
              <h3 className="text-3xl font-bold text-red-600">{stats.high_priority_count}</h3>
            </div>
            <div className="w-12 h-12 bg-red-50 rounded-xl flex items-center justify-center text-red-600">
              <i className="fas fa-exclamation-triangle text-xl" />
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
          <h3 className="text-lg font-bold mb-4">商机类型分布</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie data={stats.type_distribution} dataKey="value" nameKey="label" cx="50%" cy="50%" outerRadius={70} label>
                {stats.type_distribution.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
          <h3 className="text-lg font-bold mb-4">近7天商机趋势</h3>
          <RC2 width="100%" height={200}>
            <LineChart data={stats.trend_7d}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Line type="monotone" dataKey="count" stroke="#059669" fill="rgba(5,150,105,0.1)" fillOpacity={1} strokeWidth={2} />
            </LineChart>
          </RC2>
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="p-6 border-b border-slate-100 flex justify-between items-center">
          <h3 className="text-lg font-bold">最新商机动态</h3>
          <Link to="/reports" className="text-emerald-600 hover:text-emerald-700 text-sm font-medium">
            查看全部 <i className="fas fa-arrow-right ml-1" />
          </Link>
        </div>
        <div className="divide-y divide-slate-100">
          {stats.latest_opportunities.length === 0 ? (
            <div className="p-8 text-center text-slate-500">暂无商机数据</div>
          ) : (
            stats.latest_opportunities.map((o) => (
              <div key={o.id} className="p-4 hover:bg-slate-50 flex items-start gap-4">
                <div className="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center text-emerald-600 flex-shrink-0">
                  <i className="fas fa-bolt" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex justify-between items-start mb-1">
                    <h4 className="font-semibold text-slate-800 truncate">{o.company_name}</h4>
                    <span className="text-xs text-slate-400">{o.published_at}</span>
                  </div>
                  <p className="text-sm text-slate-600 mb-2 line-clamp-2">{o.summary}</p>
                  <div className="flex gap-2">
                    <span className="px-2 py-0.5 bg-emerald-50 text-emerald-600 text-xs rounded">{o.type}</span>
                    <span className="px-2 py-0.5 bg-blue-50 text-blue-600 text-xs rounded">{o.stage}</span>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
