const API = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(API + path, {
    ...options,
    cache: "no-store",
    headers: { "Content-Type": "application/json", ...options?.headers },
  });
  if (!res.ok) throw new Error(await res.text());
  if (res.status === 204 || res.headers.get("content-length") === "0") return undefined as T;
  return res.json();
}

export const api = {
  dashboard: {
    stats: () => request<DashboardStats>("/dashboard/stats"),
  },
  companies: {
    list: (params?: { industry?: string; search?: string; skip?: number; limit?: number }) => {
      const sp = new URLSearchParams();
      if (params?.industry) sp.set("industry", params.industry);
      if (params?.search) sp.set("search", params.search);
      if (params?.skip != null) sp.set("skip", String(params.skip));
      if (params?.limit != null) sp.set("limit", String(params.limit));
      return request<Company[]>(`/companies?${sp}`);
    },
    count: () => request<{ total: number }>("/companies/count"),
    create: (body: { name: string; industry?: string; status?: string }) =>
      request<Company>("/companies", { method: "POST", body: JSON.stringify(body) }),
    delete: (id: number) => request<void>(`/companies/${id}`, { method: "DELETE" }),
  },
  keywords: {
    list: (category?: string) =>
      request<Keyword[]>(`/keywords${category ? `?category=${category}` : ""}`),
    create: (body: { word: string; category: string }) =>
      request<Keyword>("/keywords", { method: "POST", body: JSON.stringify(body) }),
    delete: (id: number) => request<void>(`/keywords/${id}`, { method: "DELETE" }),
  },
  opportunities: {
    list: (params?: { date_from?: string; date_to?: string; skip?: number; limit?: number }) => {
      const sp = new URLSearchParams();
      if (params?.date_from) sp.set("date_from", params.date_from);
      if (params?.date_to) sp.set("date_to", params.date_to);
      if (params?.skip != null) sp.set("skip", String(params.skip));
      if (params?.limit != null) sp.set("limit", String(params.limit));
      return request<{ items: Opportunity[]; total: number }>(`/opportunities?${sp}`);
    },
    today: () => request<{ items: Opportunity[]; total: number }>("/opportunities/today"),
    latest: (limit?: number) =>
      request<Opportunity[]>(`/opportunities/latest${limit ? `?limit=${limit}` : ""}`),
  },
  reports: {
    daily: (date?: string) =>
      request<{ date: string; items: OpportunityRow[]; total: number }>(
        `/reports/daily${date ? `?report_date=${date}` : ""}`
      ),
    historyDays: (month?: string) => {
      const sp = month ? `?month=${month}` : "";
      return request<HistoryDayItem[]>(`/reports/history/days${sp}`);
    },
    monthly: (month: string) =>
      request<{ month: string; total_opportunities: number; company_count: number; conversion_rate: number }>(
        `/reports/monthly/${month}`
      ),
    exportExcel: (date?: string) => {
      const q = date ? `?report_date=${date}` : "";
      return `${API}/reports/export/excel${q}`;
    },
  },
  settings: {
    get: () => request<SettingResponse>("/settings"),
    update: (body: Partial<SettingUpdate>) =>
      request<SettingResponse>("/settings", { method: "PATCH", body: JSON.stringify(body) }),
  },
  dataSources: {
    list: (params?: { company_id?: number; source_type?: string; enabled?: boolean }) => {
      const sp = new URLSearchParams();
      if (params?.company_id != null) sp.set("company_id", String(params.company_id));
      if (params?.source_type) sp.set("source_type", params.source_type);
      if (params?.enabled != null) sp.set("enabled", String(params.enabled));
      return request<DataSource[]>(`/data-sources?${sp}`);
    },
    create: (body: DataSourceCreate) =>
      request<DataSource>("/data-sources", { method: "POST", body: JSON.stringify(body) }),
    update: (id: number, body: Partial<DataSourceUpdate>) =>
      request<DataSource>(`/data-sources/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
    delete: (id: number) => request<void>(`/data-sources/${id}`, { method: "DELETE" }),
  },
};

export interface DashboardStats {
  today_new: number;
  company_count: number;
  month_total: number;
  high_priority_count: number;
  type_distribution: { label: string; value: number }[];
  trend_7d: { date: string; count: number }[];
  latest_opportunities: { id: number; company_name: string; published_at: string; type: string; stage: string; summary: string }[];
}

export interface Company {
  id: number;
  name: string;
  industry: string;
  status: string;
}

export interface Keyword {
  id: number;
  word: string;
  category: string;
}

export interface Opportunity {
  id: number;
  company_id: number;
  company_name?: string;
  published_at: string;
  type: string;
  stage: string;
  keywords_matched: string[];
  summary: string;
  url?: string;
  priority: string;
}

export interface OpportunityRow {
  published_at: string;
  company_name: string;
  type: string;
  stage: string;
  keywords: string;
  summary: string;
  priority: string;
}

export interface HistoryDayItem {
  date: string;
  count: number;
  high_priority_count: number;
}

export interface SettingResponse {
  email?: string;
  daily_email_enabled: boolean;
  high_priority_only: boolean;
  frequency: string;
}

export interface SettingUpdate {
  email?: string;
  daily_email_enabled?: boolean;
  high_priority_only?: boolean;
  frequency?: string;
}

export interface DataSource {
  id: number;
  company_id: number | null;
  company_name: string | null;
  source_type: string;
  name: string;
  url: string;
  crawl_interval_minutes: number;
  enabled: boolean;
  last_crawled_at: string | null;
  created_at: string | null;
}

export interface DataSourceCreate {
  company_id?: number | null;
  source_type: string;
  name: string;
  url: string;
  crawl_interval_minutes?: number;
  enabled?: boolean;
}

export interface DataSourceUpdate {
  company_id?: number | null;
  source_type?: string;
  name?: string;
  url?: string;
  crawl_interval_minutes?: number;
  enabled?: boolean;
}
