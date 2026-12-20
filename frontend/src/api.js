const API = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? "http://localhost:8000" : "");
const WS = import.meta.env.VITE_WS_URL || (import.meta.env.DEV ? "ws://localhost:8000" : `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}`);

export const apiUrl = API;
export const wsUrl = WS;

export function getToken() { return localStorage.getItem("rc_token"); }
export function setToken(t) { localStorage.setItem("rc_token", t); }
export function clearToken() { localStorage.removeItem("rc_token"); }

async function req(path, opts = {}) {
  const token = getToken();
  const headers = { "Content-Type": "application/json", ...(opts.headers || {}) };
  if (token) headers["Authorization"] = "Bearer " + token;
  const res = await fetch(API + path, { ...opts, headers });
  if (!res.ok) {
    let msg = res.statusText;
    try { const j = await res.json(); msg = j.detail || msg; } catch {}
    throw new Error(msg);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  register: (d) => req("/api/auth/register", { method: "POST", body: JSON.stringify(d) }),
  login: (d) => req("/api/auth/login", { method: "POST", body: JSON.stringify(d) }),
  me: () => req("/api/auth/me"),
  business: () => req("/api/business/"),
  updateBusiness: (d) => req("/api/business/", { method: "PUT", body: JSON.stringify(d) }),
  aiConfig: () => req("/api/ai-config/"),
  updateAIConfig: (d) => req("/api/ai-config/", { method: "PUT", body: JSON.stringify(d) }),
  testAIConfig: () => req("/api/ai-config/test", { method: "POST" }),
  faqs: () => req("/api/faqs/"),
  createFaq: (d) => req("/api/faqs/", { method: "POST", body: JSON.stringify(d) }),
  deleteFaq: (id) => req("/api/faqs/" + id, { method: "DELETE" }),
  calls: (params = {}) => {
    const q = new URLSearchParams(params).toString();
    return req("/api/calls/" + (q ? "?" + q : ""));
  },
  createCall: (d) => req("/api/calls/", { method: "POST", body: JSON.stringify(d) }),
  callDetail: (id) => req("/api/calls/" + id),
  endCall: (id, summary) => req("/api/calls/" + id + "/end?summary=" + encodeURIComponent(summary || ""), { method: "POST" }),
  addTranscript: (id, role, text) => req(`/api/calls/${id}/transcript?role=${role}&text=${encodeURIComponent(text)}`, { method: "POST" }),
  escalateCall: (id, summary) => req(`/api/calls/${id}/escalate?summary=${encodeURIComponent(summary || "")}`, { method: "POST" }),
  analytics: () => req("/api/analytics/overview"),
  reports: (period) => req("/api/analytics/reports?period=" + period),
  escalations: () => req("/api/escalations/"),
  resolveEscalation: (id) => req("/api/escalations/" + id + "/resolve", { method: "PUT" }),
  settings: () => req("/api/settings/"),
  updateSettings: (d) => req("/api/settings/", { method: "PUT", body: JSON.stringify(d) }),
  deleteAccount: () => req("/api/settings/account", { method: "DELETE" }),
  exportData: () => req("/api/settings/export"),
  health: () => req("/api/health"),
};