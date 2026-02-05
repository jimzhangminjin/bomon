import { useEffect, useState } from "react";
import { api, type Keyword } from "../api/client";

export default function Keywords() {
  const [green, setGreen] = useState<Keyword[]>([]);
  const [project, setProject] = useState<Keyword[]>([]);
  const [loading, setLoading] = useState(true);
  const [newGreen, setNewGreen] = useState("");
  const [newProject, setNewProject] = useState("");

  const load = () => {
    setLoading(true);
    Promise.all([api.keywords.list("green"), api.keywords.list("project")])
      .then(([g, p]) => {
        setGreen(g);
        setProject(p);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const addKeyword = (category: "green" | "project", word: string) => {
    const w = word.trim();
    if (!w) return;
    api.keywords.create({ word: w, category }).then(load);
    if (category === "green") setNewGreen("");
    else setNewProject("");
  };

  const removeKeyword = (id: number) => {
    api.keywords.delete(id).then(load);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <span className="text-slate-500">加载中...</span>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
      <h3 className="text-lg font-bold mb-2">商机监控关键词</h3>
      <p className="text-sm text-slate-500 mb-6">
        设置系统自动识别和提取的关键词，支持多个关键词组合监控
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">绿色转型相关</label>
          <div className="space-y-2" id="greenKeywords">
            {green.map((k) => (
              <div
                key={k.id}
                className="flex items-center gap-2 p-3 bg-emerald-50 border border-emerald-200 rounded-lg group"
              >
                <i className="fas fa-leaf text-emerald-600" />
                <span className="flex-1">{k.word}</span>
                <button
                  onClick={() => removeKeyword(k.id)}
                  className="text-slate-400 hover:text-red-500 opacity-0 group-hover:opacity-100 transition"
                >
                  <i className="fas fa-times" />
                </button>
              </div>
            ))}
          </div>
          <div className="mt-3 flex gap-2">
            <input
              type="text"
              value={newGreen}
              onChange={(e) => setNewGreen(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && addKeyword("green", newGreen)}
              placeholder="添加关键词..."
              className="flex-1 px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500 text-sm"
            />
            <button
              onClick={() => addKeyword("green", newGreen)}
              className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 text-sm"
            >
              <i className="fas fa-plus" />
            </button>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">项目类型相关</label>
          <div className="space-y-2">
            {project.map((k) => (
              <div
                key={k.id}
                className="flex items-center gap-2 p-3 bg-blue-50 border border-blue-200 rounded-lg group"
              >
                <i className="fas fa-project-diagram text-blue-600" />
                <span className="flex-1">{k.word}</span>
                <button
                  onClick={() => removeKeyword(k.id)}
                  className="text-slate-400 hover:text-red-500 opacity-0 group-hover:opacity-100 transition"
                >
                  <i className="fas fa-times" />
                </button>
              </div>
            ))}
          </div>
          <div className="mt-3 flex gap-2">
            <input
              type="text"
              value={newProject}
              onChange={(e) => setNewProject(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && addKeyword("project", newProject)}
              placeholder="添加关键词..."
              className="flex-1 px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
            />
            <button
              onClick={() => addKeyword("project", newProject)}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm"
            >
              <i className="fas fa-plus" />
            </button>
          </div>
        </div>
      </div>

      <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start gap-3">
        <i className="fas fa-lightbulb text-amber-600 mt-0.5" />
        <div className="text-sm text-amber-800">
          <p className="font-medium mb-1">智能提示</p>
          <p className="opacity-80">
            系统将通过NLP自然语言处理技术，自动识别新闻稿中与上述关键词相关的上下文，提取项目信息。建议定期更新关键词以获得更精准的监控效果。
          </p>
        </div>
      </div>
    </div>
  );
}
