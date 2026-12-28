import { useEffect, useRef, useState } from "react";
import { MessageSquareText, Send, Trash2, TrendingUp, TrendingDown, Minus, Landmark, ExternalLink, BarChart3, Table2 } from "lucide-react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import MarketPriceChart from "../components/MarketPriceChart";

const QUICK_PROMPTS = {
  en: [
    "Tomato Early Blight treatment",
    "Organic pest control with Neem oil",
    "How to balance soil pH and NPK?",
    "Weather & irrigation advice",
    "Kharif crop sowing recommendations",
    "Current APMC market rates",
    "PM-KISAN & PMFBY schemes",
  ],
  kn: [
    "ಟೊಮೇಟೊ ಕಂದು ಕಲೆ ರೋಗ ಚಿಕಿತ್ಸೆ",
    "ಸಾವಯವ ಕೀಟ ನಿಯಂತ್ರಣ",
    "ಮಣ್ಣಿನ pH ಮತ್ತು ಗೊಬ್ಬರ ಸಲಹೆ",
    "ಹವಾಮಾನ ಮತ್ತು ನೀರಾವರಿ",
    "ಸರ್ಕಾರಿ ರೈತ ಯೋಜನೆಗಳು",
  ],
  hi: [
    "टमाटर झुलसा रोग का उपचार",
    "जैविक कीट नियंत्रण उपाय",
    "मिट्टी pH और खाद सलाह",
    "मौसम और सिंचाई सलाह",
    "सरकारी किसान योजनाएं",
  ],
};

export default function FarmerHubPage() {
  const { farmer } = useAuth();
  const [messages, setMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLang, setChatLang] = useState(farmer?.preferred_language || "en");
  const [prices, setPrices] = useState([]);
  const [cropFilter, setCropFilter] = useState("");
  const [priceView, setPriceView] = useState("graph"); // 'graph' | 'table'
  const [schemes, setSchemes] = useState([]);
  const [pesticides, setPesticides] = useState([]);
  const [pestQuery, setPestQuery] = useState("");
  const [clearingChat, setClearingChat] = useState(false);
  const [sendingChat, setSendingChat] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    api.getChatHistory().then((res) => setMessages(res.messages || [])).catch(() => {});
    api.getMarketPrices().then((res) => setPrices(res.prices || [])).catch(() => {});
    api.getSchemes().then((res) => setSchemes(res.schemes || [])).catch(() => {});
    api.getPesticides().then((res) => setPesticides(res.pesticides || [])).catch(() => {});
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const submitChatMessage = async (text) => {
    const clean = (text || "").trim();
    if (!clean || sendingChat) return;
    setChatInput("");
    setSendingChat(true);
    try {
      const res = await api.sendChat({ message: clean, language: chatLang });
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
    } finally {
      setSendingChat(false);
    }
  };

  const sendChat = async (e) => {
    e.preventDefault();
    await submitChatMessage(chatInput);
  };

  const handleClearChat = async () => {
    if (messages.length === 0 || clearingChat) return;
    setClearingChat(true);
    try {
      await api.clearChat();
      setMessages([]);
    } finally {
      setClearingChat(false);
    }
  };

  const filterPrices = async (val) => {
    setCropFilter(val);
    const res = await api.getMarketPrices(val);
    setPrices(res.prices || []);
  };

  const filterPesticides = async (val) => {
    setPestQuery(val);
    const res = await api.getPesticides(val);
    setPesticides(res.pesticides || []);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">
          Farmer Hub: AI Chatbot, Market Prices & Schemes
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
          Ask crop questions in English, Kannada, or Hindi, monitor APMC mandi rates, and explore government subsidies.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Chatbot */}
        <div className="card-surface p-5 flex flex-col h-[500px]">
          <div className="flex items-center justify-between border-b border-emerald-100 dark:border-emerald-900/60 pb-3 mb-3">
            <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <MessageSquareText className="w-5 h-5 text-emerald-700 dark:text-emerald-400" />
              PROP CROP Agricultural Chatbot
            </h2>
            <div className="flex items-center gap-2">
              <select
                value={chatLang}
                onChange={(e) => setChatLang(e.target.value)}
                className="px-2.5 py-1 rounded-lg border input-surface text-xs font-semibold"
              >
                <option value="en">English</option>
                <option value="kn">ಕನ್ನಡ</option>
                <option value="hi">हिन्दी</option>
              </select>
              <button
                type="button"
                onClick={handleClearChat}
                disabled={messages.length === 0 || clearingChat}
                title="Clear chat history"
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 text-red-700 dark:text-red-300 hover:bg-red-100 dark:hover:bg-red-900/50 text-xs font-semibold transition disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>{clearingChat ? "Clearing..." : "Clear"}</span>
              </button>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto space-y-3 pr-1">
            {messages.length === 0 && (
              <div className="text-xs text-slate-600 dark:text-slate-300 bg-emerald-50 dark:bg-emerald-950/40 p-3.5 rounded-xl border border-emerald-100 dark:border-emerald-900/60 space-y-2">
                <div className="font-semibold text-emerald-900 dark:text-emerald-200">
                  Welcome to PROP CROP Agricultural Assistant! Tap a topic or ask your own question:
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(QUICK_PROMPTS[chatLang] || QUICK_PROMPTS.en).map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      onClick={() => submitChatMessage(prompt)}
                      className="px-2.5 py-1 rounded-full bg-white dark:bg-slate-800 border border-emerald-200 dark:border-emerald-800 text-[11px] font-medium text-emerald-800 dark:text-emerald-200 hover:bg-emerald-100 dark:hover:bg-emerald-900/50 transition"
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            )}
            {messages.map((m, idx) => (
              <div key={m.id || idx} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[85%] px-3.5 py-2.5 rounded-2xl text-sm whitespace-pre-line ${
                    m.role === "user"
                      ? "bg-emerald-700 text-white rounded-br-none"
                      : "bg-emerald-50 text-slate-800 border border-emerald-100 dark:bg-slate-800 dark:text-slate-200 dark:border-slate-700 rounded-bl-none"
                  }`}
                >
                  {m.message}
                </div>
              </div>
            ))}
            <div ref={chatEndRef} />
          </div>

          <div className="mt-2.5 flex gap-1.5 overflow-x-auto pb-1">
            {(QUICK_PROMPTS[chatLang] || QUICK_PROMPTS.en).slice(0, 4).map((prompt) => (
              <button
                key={`chip-${prompt}`}
                type="button"
                disabled={sendingChat}
                onClick={() => submitChatMessage(prompt)}
                className="shrink-0 px-2.5 py-1 rounded-full bg-emerald-50 dark:bg-slate-800 border border-emerald-200 dark:border-slate-700 text-[11px] font-medium text-emerald-800 dark:text-emerald-300 hover:bg-emerald-100 dark:hover:bg-slate-700 transition disabled:opacity-50"
              >
                {prompt}
              </button>
            ))}
          </div>

          <form onSubmit={sendChat} className="mt-2 flex gap-2">
            <input
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              placeholder="Ask about crop pests, soil, weather, or schemes..."
              className="flex-1 px-3.5 py-2 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
            />
            <button
              disabled={sendingChat}
              className="px-4 py-2 rounded-xl bg-emerald-700 text-white hover:bg-emerald-800 flex items-center gap-1.5 text-sm font-semibold disabled:opacity-60"
            >
              <Send className="w-4 h-4" /> {sendingChat ? "..." : "Send"}
            </button>
          </form>
        </div>

        {/* Market Prices */}
        <div className="card-surface p-5 flex flex-col h-[500px]">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-emerald-100 dark:border-emerald-900/60 pb-3 mb-3">
            <h2 className="font-bold text-slate-900 dark:text-white">APMC Market Prices (INR / Quintal)</h2>
            <div className="flex items-center gap-2">
              <div className="inline-flex rounded-lg border border-emerald-200 dark:border-slate-700 overflow-hidden">
                <button
                  type="button"
                  onClick={() => setPriceView("graph")}
                  className={`inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold transition ${
                    priceView === "graph"
                      ? "bg-emerald-700 text-white"
                      : "bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-emerald-50 dark:hover:bg-slate-700"
                  }`}
                >
                  <BarChart3 className="w-3.5 h-3.5" /> Graph
                </button>
                <button
                  type="button"
                  onClick={() => setPriceView("table")}
                  className={`inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold transition ${
                    priceView === "table"
                      ? "bg-emerald-700 text-white"
                      : "bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-emerald-50 dark:hover:bg-slate-700"
                  }`}
                >
                  <Table2 className="w-3.5 h-3.5" /> Table
                </button>
              </div>
              <input
                value={cropFilter}
                onChange={(e) => filterPrices(e.target.value)}
                placeholder="Filter crop..."
                className="w-28 sm:w-32 px-3 py-1 rounded-lg border input-surface text-xs outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>

          {priceView === "graph" ? (
            <MarketPriceChart prices={prices} />
          ) : (
            <div className="overflow-y-auto flex-1">
              <table className="w-full text-left text-xs">
                <thead className="bg-emerald-50 dark:bg-emerald-950/70 text-emerald-900 dark:text-emerald-200 sticky top-0">
                  <tr>
                    <th className="p-2.5">Crop</th>
                    <th className="p-2.5">Market</th>
                    <th className="p-2.5">Modal ₹</th>
                    <th className="p-2.5">Trend</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {prices.map((p) => (
                    <tr key={p.id} className="hover:bg-emerald-50/40 dark:hover:bg-emerald-950/30">
                      <td className="p-2.5">
                        <div className="font-bold text-slate-900 dark:text-white">{p.crop_name}</div>
                        <div className="text-[11px] text-slate-500 dark:text-slate-400">{p.variety}</div>
                      </td>
                      <td className="p-2.5 text-slate-700 dark:text-slate-300">
                        {p.market_name}
                        <div className="text-[11px] text-slate-400 dark:text-slate-500">{p.state}</div>
                      </td>
                      <td className="p-2.5 font-bold text-emerald-800 dark:text-emerald-300">₹{p.modal_price_inr}</td>
                      <td className="p-2.5">
                        {p.trend === "up" && <TrendingUp className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />}
                        {p.trend === "down" && <TrendingDown className="w-4 h-4 text-red-500 dark:text-red-400" />}
                        {p.trend === "stable" && <Minus className="w-4 h-4 text-slate-400 dark:text-slate-500" />}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Verified Pesticide & Disease Safety Guide */}
      <div className="card-surface p-5 sm:p-6 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="font-bold text-lg text-slate-900 dark:text-white">
              Verified Crop Disease & Pesticide Reference Guide
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Powered by PROP_CROP_Pest_Disease_Dataset_Updated.csv (always verify local product label)
            </p>
          </div>
          <input
            value={pestQuery}
            onChange={(e) => filterPesticides(e.target.value)}
            placeholder="Search crop, disease, or pesticide..."
            className="px-3.5 py-1.5 rounded-xl border input-surface text-xs outline-none focus:ring-2 focus:ring-emerald-500"
          />
        </div>
        <div className="overflow-x-auto max-h-96">
          <table className="w-full text-left text-xs">
            <thead className="bg-emerald-50 dark:bg-emerald-950/70 text-emerald-900 dark:text-emerald-200 sticky top-0">
              <tr>
                <th className="p-2.5">Crop & Disease</th>
                <th className="p-2.5">Pathogen</th>
                <th className="p-2.5">Preferred Treatment</th>
                <th className="p-2.5">Non-Chemical Management</th>
                <th className="p-2.5">Safety Note</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {pesticides.map((item, idx) => (
                <tr key={idx} className="hover:bg-emerald-50/40 dark:hover:bg-emerald-950/30 align-top">
                  <td className="p-2.5">
                    <div className="font-bold text-slate-900 dark:text-white">{item.Disease_Name}</div>
                    <div className="text-[11px] text-slate-500 dark:text-slate-400">{item.Crop_Species}</div>
                  </td>
                  <td className="p-2.5 text-slate-700 dark:text-slate-300">{item.Pathogen_Type}</td>
                  <td className="p-2.5 font-semibold text-emerald-800 dark:text-emerald-300">
                    {item.Preferred_Pesticide_or_Treatment}
                  </td>
                  <td className="p-2.5 text-slate-600 dark:text-slate-400 max-w-xs">{item.Non_Chemical_Management}</td>
                  <td className="p-2.5 text-amber-800 dark:text-amber-300 max-w-xs">{item.Dataset_Notes_and_Safety}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Government Schemes */}
      <div className="card-surface p-5 sm:p-6">
        <h2 className="font-bold text-lg text-slate-900 dark:text-white flex items-center gap-2 mb-4">
          <Landmark className="w-5 h-5 text-emerald-700 dark:text-emerald-400" />
          Government Agricultural Schemes & Subsidies
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {schemes.map((s) => (
            <div
              key={s.id}
              className="p-4 rounded-2xl border border-emerald-100 dark:border-emerald-900/60 bg-emerald-50/30 dark:bg-emerald-950/25 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <span className="px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-900 dark:text-emerald-300 text-[11px] font-semibold">
                    {s.category}
                  </span>
                  <span className="text-[11px] text-slate-500 dark:text-slate-400">{s.state_scope}</span>
                </div>
                <h3 className="font-bold text-sm text-slate-900 dark:text-white">{s.scheme_name}</h3>
                <p className="text-xs text-slate-600 dark:text-slate-300 mt-1.5">
                  <b>Benefits:</b> {s.benefits}
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                  <b>Eligibility:</b> {s.eligibility}
                </p>
              </div>
              <a
                href={s.application_url}
                target="_blank"
                rel="noreferrer"
                className="mt-3 inline-flex items-center gap-1 text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline"
              >
                Official Portal <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
