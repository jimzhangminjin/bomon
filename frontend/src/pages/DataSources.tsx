import { useEffect, useState } from "react";
import {
  api,
  type DataSource,
  type DataSourceCreate,
  type Company,
} from "../api/client";

const SOURCE_TYPES = [
  { value: "company_website", label: "企业官网" },
  { value: "rss", label: "RSS/订阅" },
  { value: "news_site", label: "第三方新闻" },
];

const INTERVALS = [
  { value: 60, label: "每小时" },
  { value: 360, label: "每 6 小时" },
  { value: 720, label: "每 12 小时" },
  { value: 1440, label: "每日" },
];

export default function DataSources() {
  const [sources, setSources] = useState<DataSource[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<DataSourceCreate>({
    company_id: undefined,
    source_type: "company_website",
    name: "",
    url: "",
    crawl_interval_minutes: 1440,
    enabled: true,
  });

  const load = () => {
    setLoading(true);
    // 用 allSettled 分别处理结果，避免一个接口失败导致数据源列表被清空
    Promise.allSettled([
      api.dataSources.list(),
      api.companies.list({ limit: 200 }),
    ]).then(([sResult, cResult]) => {
      if (sResult.status === "fulfilled") {
        setSources(Array.isArray(sResult.value) ? sResult.value : []);
      } else {
        console.error("加载数据源失败", sResult.reason);
        setSources([]);
      }
      if (cResult.status === "fulfilled") {
        setCompanies(Array.isArray(cResult.value) ? cResult.value : []);
      } else {
        console.error("加载企业列表失败", cResult.reason);
      }
    }).finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const openAdd = () => {
    setEditingId(null);
    setForm({
      company_id: undefined,
      source_type: "company_website",
      name: "",
      url: "",
      crawl_interval_minutes: 1440,
      enabled: true,
    });
    setShowForm(true);
  };

  const openEdit = (s: DataSource) => {
    setEditingId(s.id);
    setForm({
      company_id: s.company_id ?? undefined,
      source_type: s.source_type,
      name: s.name,
      url: s.url,
      crawl_interval_minutes: s.crawl_interval_minutes,
      enabled: s.enabled,
    });
    setShowForm(true);
  };

  const submit = () => {
    if (!form.name.trim() || !form.url.trim()) return;
    if (editingId != null) {
      api.dataSources
        .update(editingId, {
          company_id: form.company_id ?? null,
          source_type: form.source_type,
          name: form.name.trim(),
          url: form.url.trim(),
          crawl_interval_minutes: form.crawl_interval_minutes ?? 1440,
          enabled: form.enabled ?? true,
        })
        .then(() => {
          setShowForm(false);
          load();
        });
    } else {
      api.dataSources
        .create({
          company_id: form.company_id ?? undefined,
          source_type: form.source_type,
          name: form.name.trim(),
          url: form.url.trim(),
          crawl_interval_minutes: form.crawl_interval_minutes ?? 1440,
          enabled: form.enabled ?? true,
        })
        .then(() => {
          setShowForm(false);
          load();
        });
    }
  };

  const remove = (id: number, name: string) => {
    if (!window.confirm(`确定删除数据源「${name}」？`)) return;
    api.dataSources.delete(id).then(load);
  };

  const typeLabel = (t: string) => SOURCE_TYPES.find((x) => x.value === t)?.label ?? t;
  const intervalLabel = (m: number) =>
    INTERVALS.find((x) => x.value === m)?.label ?? `${m} 分钟`;

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h3 className="text-lg font-bold">数据源配置</h3>
          <p className="text-sm text-slate-500 mt-1">
            配置爬取来源（企业官网、RSS、新闻站），供真实商机生成使用；不关联企业则作为行业通用源
          </p>
        </div>
        <button
          onClick={openAdd}
          className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 flex items-center gap-2"
        >
          <i className="fas fa-plus" /> 添加数据源
        </button>
      </div>

      {loading ? (
        <div className="py-8 text-center text-slate-500">加载中...</div>
      ) : sources.length === 0 ? (
        <div className="py-12 text-center text-slate-500 border border-dashed border-slate-200 rounded-xl">
          <i className="fas fa-rss text-3xl text-slate-300 mb-3 block" />
          暂无数据源，点击「添加数据源」配置企业官网、RSS 或新闻站
        </div>
      ) : (
        <div className="border border-slate-200 rounded-xl overflow-hidden">
          <table className="w-full text-left">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="px-6 py-3 text-sm font-semibold text-slate-700">名称</th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-700">类型</th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-700">关联企业</th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-700">URL</th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-700">抓取间隔</th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-700">状态</th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-700 text-right">操作</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {sources.map((s) => (
                <tr key={s.id} className="hover:bg-slate-50">
                  <td className="px-6 py-4 font-medium text-slate-800">{s.name}</td>
                  <td className="px-6 py-4">
                    <span className="px-2 py-1 bg-slate-100 text-slate-600 rounded text-xs">
                      {typeLabel(s.source_type)}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-slate-600">
                    {s.company_name ?? "— 行业通用"}
                  </td>
                  <td className="px-6 py-4 text-sm text-slate-600 max-w-xs truncate" title={s.url}>
                    {s.url}
                  </td>
                  <td className="px-6 py-4 text-sm text-slate-600">
                    {intervalLabel(s.crawl_interval_minutes)}
                  </td>
                  <td className="px-6 py-4">
                    {s.enabled ? (
                      <span className="text-emerald-600 text-sm">启用</span>
                    ) : (
                      <span className="text-slate-400 text-sm">已停用</span>
                    )}
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button
                      onClick={() => openEdit(s)}
                      className="text-slate-400 hover:text-emerald-600 mr-3"
                      title="编辑"
                    >
                      <i className="fas fa-edit" />
                    </button>
                    <button
                      onClick={() => remove(s.id, s.name)}
                      className="text-slate-400 hover:text-red-500"
                      title="删除"
                    >
                      <i className="fas fa-trash-alt" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {showForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full p-6">
            <h4 className="text-lg font-bold mb-4">
              {editingId != null ? "编辑数据源" : "添加数据源"}
            </h4>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">显示名称</label>
                <input
                  type="text"
                  value={form.name}
                  onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                  placeholder="如：宝武钢铁新闻中心"
                  className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">类型</label>
                <select
                  value={form.source_type}
                  onChange={(e) => setForm((f) => ({ ...f, source_type: e.target.value }))}
                  className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
                >
                  {SOURCE_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>
                      {t.label}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  关联企业（可选，不选则为行业通用源）
                </label>
                <select
                  value={form.company_id ?? ""}
                  onChange={(e) =>
                    setForm((f) => ({
                      ...f,
                      company_id: e.target.value ? Number(e.target.value) : undefined,
                    }))
                  }
                  className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
                >
                  <option value="">— 不关联 —</option>
                  {companies.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  URL（列表页或 RSS 地址）
                </label>
                <input
                  type="url"
                  value={form.url}
                  onChange={(e) => setForm((f) => ({ ...f, url: e.target.value }))}
                  placeholder="https://..."
                  className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">抓取间隔</label>
                <select
                  value={form.crawl_interval_minutes ?? 1440}
                  onChange={(e) =>
                    setForm((f) => ({
                      ...f,
                      crawl_interval_minutes: Number(e.target.value),
                    }))
                  }
                  className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
                >
                  {INTERVALS.map((i) => (
                    <option key={i.value} value={i.value}>
                      {i.label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="enabled"
                  checked={form.enabled ?? true}
                  onChange={(e) => setForm((f) => ({ ...f, enabled: e.target.checked }))}
                  className="rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
                />
                <label htmlFor="enabled" className="text-sm text-slate-600">
                  启用该数据源
                </label>
              </div>
            </div>
            <div className="flex justify-end gap-3 mt-6">
              <button
                onClick={() => setShowForm(false)}
                className="px-4 py-2 border border-slate-300 rounded-lg hover:bg-slate-50"
              >
                取消
              </button>
              <button
                onClick={submit}
                disabled={!form.name.trim() || !form.url.trim()}
                className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 disabled:opacity-50"
              >
                {editingId != null ? "保存" : "添加"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
