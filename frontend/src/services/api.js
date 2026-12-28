const ROOT_API_URL = (import.meta.env.VITE_API_URL || "").replace(/\/+$/, "");
const API_BASE = ROOT_API_URL ? `${ROOT_API_URL}/api` : "/api";

export function getToken() {
  return localStorage.getItem("prop_crop_token") || "";
}

export function setToken(token) {
  if (token) localStorage.setItem("prop_crop_token", token);
  else localStorage.removeItem("prop_crop_token");
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = new Headers(options.headers || {});
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (!(options.body instanceof FormData) && !headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    const isLocalHost = ["localhost", "127.0.0.1"].includes(window.location.hostname);
    if (!ROOT_API_URL && !isLocalHost && (res.status === 404 || res.status === 405)) {
      throw new Error(
        "Backend API is not connected yet. Host backend/ (Render, Railway, or Hugging Face Spaces), set VITE_API_URL in Vercel Environment Variables, and redeploy."
      );
    }
    try {
      const errJson = await res.json();
      message = errJson.error || message;
    } catch {
      // ignore non-json
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  health: () => request("/health"),
  register: (payload) => request("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  getProfile: () => request("/auth/profile"),
  updateProfile: (payload) => request("/auth/profile", { method: "PUT", body: JSON.stringify(payload) }),

  diagnoseMultimodal: (formData) => request("/diagnose/multimodal", { method: "POST", body: formData }),
  diagnoseImage: (formData) => request("/diagnose/image", { method: "POST", body: formData }),
  diagnoseVideo: (formData) => request("/diagnose/video", { method: "POST", body: formData }),
  diagnoseVoice: (formData) => request("/diagnose/voice", { method: "POST", body: formData }),
  diagnoseSoil: (formData) => request("/diagnose/soil", { method: "POST", body: formData }),
  getHistory: () => request("/diagnose/history"),

  downloadReportPdf: async (diagId) => {
    const token = getToken();
    const res = await fetch(`${API_BASE}/diagnose/report/${diagId}/pdf`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!res.ok) throw new Error("Failed to download PDF report");
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `PROP_CROP_Diagnosis_${diagId}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  },

  getWeather: (location) =>
    request(`/assistant/weather${location ? `?location=${encodeURIComponent(location)}` : ""}`),
  getIrrigation: (payload) => request("/assistant/irrigation", { method: "POST", body: JSON.stringify(payload) }),
  recommendCrop: (payload) => request("/assistant/recommend-crop", { method: "POST", body: JSON.stringify(payload) }),
  getChatHistory: () => request("/assistant/chat"),
  sendChat: (payload) => request("/assistant/chat", { method: "POST", body: JSON.stringify(payload) }),
  clearChat: () => request("/assistant/chat", { method: "DELETE" }),
  getMarketPrices: (crop = "") =>
    request(`/assistant/market-prices${crop ? `?crop=${encodeURIComponent(crop)}` : ""}`),
  getSchemes: (category = "") =>
    request(`/assistant/schemes${category ? `?category=${encodeURIComponent(category)}` : ""}`),
  getPesticides: (query = "") =>
    request(`/assistant/pesticides${query ? `?q=${encodeURIComponent(query)}` : ""}`),
};
