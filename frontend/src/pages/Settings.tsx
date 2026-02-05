import { useEffect, useState } from "react";
import { api, type SettingResponse } from "../api/client";

export default function Settings() {
  const [s, setS] = useState<SettingResponse | null>(null);
  const [email, setEmail] = useState("");
  const [dailyEmail, setDailyEmail] = useState(true);
  const [highOnly, setHighOnly] = useState(false);
  const [frequency, setFrequency] = useState("daily");
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState("");

  useEffect(() => {
    api.settings.get().then((r) => {
      setS(r);
      setEmail(r.email || "");
      setDailyEmail(r.daily_email_enabled);
      setHighOnly(r.high_priority_only);
      setFrequency(r.frequency || "daily");
    });
  }, []);

  const save = () => {
    setSaving(true);
    api.settings
      .update({
        email: email || undefined,
        daily_email_enabled: dailyEmail,
        high_priority_only: highOnly,
        frequency,
      })
      .then(() => {
        setToast("设置已保存");
        setTimeout(() => setToast(""), 3000);
      })
      .finally(() => setSaving(false));
  };

  if (!s) {
    return (
      <div className="flex items-center justify-center h-64">
        <span className="text-slate-500">加载中...</span>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
      <h3 className="text-lg font-bold mb-6">系统设置</h3>

      <div className="space-y-6 max-w-2xl">
        <div className="border-b border-slate-100 pb-6">
          <h4 className="font-medium mb-4 flex items-center gap-2">
            <i className="fas fa-envelope text-slate-400" /> 邮件推送设置
          </h4>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-slate-600 mb-2">接收邮箱</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="example@company.com"
                className="w-full px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-600">每日自动发送报表</span>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={dailyEmail}
                  onChange={(e) => setDailyEmail(e.target.checked)}
                  className="sr-only peer"
                />
                <div className="w-11 h-6 bg-slate-200 rounded-full peer peer-checked:bg-emerald-600 after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:after:translate-x-full" />
              </label>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-600">仅发送重要商机（高优先级）</span>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={highOnly}
                  onChange={(e) => setHighOnly(e.target.checked)}
                  className="sr-only peer"
                />
                <div className="w-11 h-6 bg-slate-200 rounded-full peer peer-checked:bg-emerald-600 after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:after:translate-x-full" />
              </label>
            </div>
          </div>
        </div>

        <div className="border-b border-slate-100 pb-6">
          <h4 className="font-medium mb-4 flex items-center gap-2">
            <i className="fas fa-clock text-slate-400" /> 监控频率设置
          </h4>
          <div className="grid grid-cols-3 gap-4">
            {[
              { value: "realtime", label: "实时监控", sub: "每15分钟刷新", icon: "bolt" },
              { value: "hourly", label: "每小时", sub: "整点刷新", icon: "hourglass-half" },
              { value: "daily", label: "每日", sub: "每天早上8:30", icon: "calendar-day" },
            ].map((opt) => (
              <label key={opt.value} className="cursor-pointer">
                <input
                  type="radio"
                  name="frequency"
                  value={opt.value}
                  checked={frequency === opt.value}
                  onChange={() => setFrequency(opt.value)}
                  className="peer sr-only"
                />
                <div className="p-4 border-2 border-slate-200 rounded-xl peer-checked:border-emerald-500 peer-checked:bg-emerald-50 text-center transition-all">
                  <i className={`fas fa-${opt.icon} text-2xl mb-2 text-slate-400 peer-checked:text-emerald-600`} />
                  <p className="font-medium text-sm">{opt.label}</p>
                  <p className="text-xs text-slate-400 mt-1">{opt.sub}</p>
                </div>
              </label>
            ))}
          </div>
        </div>

        <div className="flex gap-4">
          <button
            onClick={save}
            disabled={saving}
            className="px-6 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition disabled:opacity-50"
          >
            {saving ? "保存中..." : "保存设置"}
          </button>
        </div>
      </div>

      {toast && (
        <div className="fixed bottom-6 right-6 bg-slate-800 text-white px-6 py-3 rounded-lg shadow-xl z-50 flex items-center gap-3">
          <i className="fas fa-check-circle text-emerald-400" />
          <span>{toast}</span>
        </div>
      )}
    </div>
  );
}
