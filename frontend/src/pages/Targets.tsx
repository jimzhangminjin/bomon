import { useEffect, useState } from "react";
import { api, type Company } from "../api/client";

const INDUSTRIES = ["全部企业", "钢铁", "化工", "有色金属", "水泥", "造纸"];
const INDUSTRY_OPTIONS = ["未分类", "钢铁", "化工", "有色金属", "水泥", "造纸"];

export default function Targets() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [total, setTotal] = useState(0);
  const [industry, setIndustry] = useState("");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [adding, setAdding] = useState(false);
  const [showAddForm, setShowAddForm] = useState(false);
  const [addName, setAddName] = useState("");
  const [addIndustry, setAddIndustry] = useState("未分类");

  const load = () => {
    setLoading(true);
    api.companies
      .list({
        industry: industry === "全部企业" || !industry ? undefined : industry,
        search: search || undefined,
        limit: 100,
      })
      .then((list) => {
        setCompanies(list);
        return api.companies.count();
      })
      .then((r) => {
        setTotal(r.total);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [industry, search]);

  const openAddForm = () => {
    setAddName("");
    setAddIndustry("未分类");
    setShowAddForm(true);
  };

  const handleAdd = () => {
    if (!addName?.trim()) return;
    setAdding(true);
    api.companies
      .create({ name: addName.trim(), industry: addIndustry || "未分类" })
      .then(() => {
        load();
        setShowAddForm(false);
        setAdding(false);
      })
      .catch(() => setAdding(false));
  };

  const handleDelete = (id: number, name: string) => {
    if (!window.confirm(`确定要删除「${name}」的监控吗？`)) return;
    api.companies.delete(id).then(load);
  };

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h3 className="text-lg font-bold">目标企业名单</h3>
          <p className="text-sm text-slate-500 mt-1">配置需要监控的高耗能企业，支持批量导入</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={openAddForm}
            disabled={adding}
            className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 flex items-center gap-2 disabled:opacity-50"
          >
            <i className="fas fa-plus" /> 添加企业
          </button>
        </div>
      </div>

      <div className="flex gap-2 mb-4 flex-wrap">
        {INDUSTRIES.map((ind) => (
          <button
            key={ind}
            onClick={() => setIndustry(ind === "全部企业" ? "" : ind)}
            className={`px-3 py-1.5 rounded-full text-sm font-medium ${
              (ind === "全部企业" && !industry) || industry === ind
                ? "bg-emerald-100 text-emerald-700"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200"
            }`}
          >
            {ind}
          </button>
        ))}
      </div>

      <div className="relative mb-4">
        <i className="fas fa-search absolute left-4 top-3.5 text-slate-400" />
        <input
          type="text"
          placeholder="搜索企业名称..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full pl-11 pr-4 py-3 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-emerald-500"
        />
      </div>

      <div className="border border-slate-200 rounded-xl overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-slate-50 border-b border-slate-200">
            <tr>
              <th className="px-6 py-3 text-sm font-semibold text-slate-700">企业名称</th>
              <th className="px-6 py-3 text-sm font-semibold text-slate-700">所属行业</th>
              <th className="px-6 py-3 text-sm font-semibold text-slate-700">状态</th>
              <th className="px-6 py-3 text-sm font-semibold text-slate-700 text-right">操作</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {loading ? (
              <tr>
                <td colSpan={4} className="px-6 py-8 text-center text-slate-500">
                  加载中...
                </td>
              </tr>
            ) : companies.length === 0 ? (
              <tr>
                <td colSpan={4} className="px-6 py-8 text-center text-slate-500">
                  暂无企业，请添加或调整筛选条件
                </td>
              </tr>
            ) : (
              companies.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50">
                  <td className="px-6 py-4 font-medium text-slate-800">{c.name}</td>
                  <td className="px-6 py-4">
                    <span className="px-2 py-1 bg-slate-100 text-slate-600 rounded text-xs">{c.industry}</span>
                  </td>
                  <td className="px-6 py-4">
                    <span className="flex items-center gap-1.5 text-sm text-emerald-600">
                      <span className="w-1.5 h-1.5 bg-emerald-500 rounded-full" />
                      监控中
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button
                      onClick={() => handleDelete(c.id, c.name)}
                      className="text-slate-400 hover:text-red-500 transition"
                      title="删除"
                    >
                      <i className="fas fa-trash-alt" />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
      <div className="mt-4 text-sm text-slate-500">
        共 {companies.length} 家企业（总监控 {total} 家）
      </div>

      {showAddForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6">
            <h4 className="text-lg font-bold mb-4">添加企业</h4>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">企业名称</label>
                <input
                  type="text"
                  value={addName}
                  onChange={(e) => setAddName(e.target.value)}
                  placeholder="请输入企业名称"
                  className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">所属行业</label>
                <select
                  value={addIndustry}
                  onChange={(e) => setAddIndustry(e.target.value)}
                  className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
                >
                  {INDUSTRY_OPTIONS.map((ind) => (
                    <option key={ind} value={ind}>
                      {ind}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <div className="flex gap-3 mt-6">
              <button
                onClick={() => setShowAddForm(false)}
                className="flex-1 px-4 py-2 border border-slate-200 text-slate-700 rounded-lg hover:bg-slate-50"
              >
                取消
              </button>
              <button
                onClick={handleAdd}
                disabled={adding || !addName.trim()}
                className="flex-1 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 disabled:opacity-50"
              >
                确定
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
