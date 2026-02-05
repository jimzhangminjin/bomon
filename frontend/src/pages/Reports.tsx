import { useEffect, useState } from "react";
import { api, type OpportunityRow } from "../api/client";

export default function Reports() {
  const [date, setDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [items, setItems] = useState<OpportunityRow[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api.reports.daily(date).then((r) => {
      setItems(r.items);
      setTotal(r.total);
    }).finally(() => setLoading(false));
  }, [date]);

  const exportUrl = api.reports.exportExcel(date);

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
      <div className="flex justify-between items-center mb-6 flex-wrap gap-4">
        <div>
          <h3 className="text-lg font-bold">商机报表</h3>
          <p className="text-sm text-slate-500 mt-1">
            数据日期：<input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              className="border border-slate-200 rounded px-2 py-1"
            />
          </p>
        </div>
        <div className="flex gap-3">
          <a
            href={exportUrl}
            download
            className="px-4 py-2 border border-emerald-600 text-emerald-600 rounded-lg hover:bg-emerald-50 flex items-center gap-2"
          >
            <i className="fas fa-file-excel" /> 导出Excel
          </a>
        </div>
      </div>

      <div className="overflow-x-auto pb-4">
        <div className="min-w-[1000px]">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200">
                <th className="px-4 py-3 text-sm font-semibold text-slate-700 rounded-tl-lg">信息发布时间</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-700">企业名称</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-700">商机类型</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-700">商机阶段</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-700">关键词匹配</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-700 max-w-md">内容摘要</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-700 rounded-tr-lg">优先级</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-slate-500">加载中...</td>
                </tr>
              ) : items.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-slate-500">该日期暂无商机数据</td>
                </tr>
              ) : (
                items.map((row, i) => (
                  <tr key={i} className="hover:bg-slate-50 border-b border-slate-50">
                    <td className="px-4 py-4 text-sm text-slate-600 whitespace-nowrap">{row.published_at}</td>
                    <td className="px-4 py-4 font-medium text-slate-800">{row.company_name}</td>
                    <td className="px-4 py-4">
                      <span className="px-2 py-1 bg-emerald-50 text-emerald-600 rounded text-xs">{row.type}</span>
                    </td>
                    <td className="px-4 py-4">
                      <span className="px-2 py-1 bg-blue-50 text-blue-600 rounded text-xs">{row.stage}</span>
                    </td>
                    <td className="px-4 py-4 text-sm text-slate-600">{row.keywords}</td>
                    <td className="px-4 py-4 text-sm text-slate-600 max-w-md line-clamp-2">{row.summary}</td>
                    <td className="px-4 py-4">
                      <span
                        className={
                          row.priority === "high"
                            ? "px-1.5 py-0.5 bg-red-100 text-red-600 text-xs rounded"
                            : row.priority === "medium"
                            ? "px-1.5 py-0.5 bg-amber-100 text-amber-600 text-xs rounded"
                            : "px-1.5 py-0.5 bg-slate-100 text-slate-600 text-xs rounded"
                        }
                      >
                        {row.priority === "high" ? "高" : row.priority === "medium" ? "中" : "低"}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
      <div className="mt-4 text-center text-sm text-slate-400">
        左右滑动查看完整表格，共 {total} 条
      </div>
    </div>
  );
}
