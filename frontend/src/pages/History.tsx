import { useEffect, useState } from "react";
import { api, type HistoryDayItem } from "../api/client";

export default function History() {
  const [month, setMonth] = useState("");
  const [days, setDays] = useState<HistoryDayItem[]>([]);
  const [summary, setSummary] = useState<{
    month: string;
    total_opportunities: number;
    company_count: number;
    conversion_rate: number;
  } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api.reports.historyDays(month || undefined).then(setDays).finally(() => setLoading(false));
  }, [month]);

  useEffect(() => {
    if (!month) {
      setSummary(null);
      return;
    }
    api.reports.monthly(month).then(setSummary);
  }, [month]);

  const months = (() => {
    const m: string[] = [];
    const d = new Date();
    for (let i = 0; i < 12; i++) {
      m.push(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`);
      d.setMonth(d.getMonth() - 1);
    }
    return m;
  })();

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
      <div className="flex justify-between items-center mb-6">
        <h3 className="text-lg font-bold">历史报表归档</h3>
        <div className="flex gap-3">
          <select
            value={month}
            onChange={(e) => setMonth(e.target.value)}
            className="px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
          >
            <option value="">选择月份查看汇总</option>
            {months.map((m) => (
              <option key={m} value={m}>
                {m.replace("-", "年")}月
              </option>
            ))}
          </select>
        </div>
      </div>

      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <div className="bg-gradient-to-br from-emerald-500 to-teal-600 rounded-xl p-6 text-white">
            <p className="text-emerald-100 text-sm mb-1">该月总商机数</p>
            <h3 className="text-3xl font-bold">{summary.total_opportunities}</h3>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-6">
            <p className="text-slate-500 text-sm mb-1">覆盖企业数</p>
            <h3 className="text-3xl font-bold text-slate-800">{summary.company_count}</h3>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-6">
            <p className="text-slate-500 text-sm mb-1">转化率</p>
            <h3 className="text-3xl font-bold text-slate-800">{summary.conversion_rate}%</h3>
          </div>
        </div>
      )}

      <div className="space-y-3">
        {loading ? (
          <div className="py-8 text-center text-slate-500">加载中...</div>
        ) : days.length === 0 ? (
          <div className="py-8 text-center text-slate-500">暂无历史日报</div>
        ) : (
          days.map((d) => (
            <div
              key={d.date}
              className="flex items-center justify-between p-4 bg-slate-50 rounded-xl hover:bg-slate-100 transition"
            >
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 bg-white rounded-lg flex items-center justify-center text-slate-400 shadow-sm">
                  <i className="fas fa-file-alt text-xl" />
                </div>
                <div>
                  <h4 className="font-semibold text-slate-800">{d.date} 商机日报</h4>
                  <p className="text-sm text-slate-500">共计 {d.count} 条商机</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-sm text-slate-400">{d.high_priority_count} 条高优先级</span>
                <a
                  href={api.reports.exportExcel(d.date)}
                  download
                  className="px-3 py-1.5 text-emerald-600 hover:bg-emerald-50 rounded-lg transition text-sm"
                >
                  <i className="fas fa-download mr-1" /> 下载
                </a>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
