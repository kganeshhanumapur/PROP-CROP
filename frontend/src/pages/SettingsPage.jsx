import { useEffect, useState } from "react";
import {
  Settings,
  User,
  Sun,
  Moon,
  Server,
  CheckCircle2,
  Save,
  BookOpen,
  Camera,
  Video,
  Mic,
  FileText,
  GitMerge,
  ShieldCheck,
  CloudSun,
  Download,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { api } from "../services/api";

const WORKFLOW_STEPS = [
  {
    icon: Camera,
    step: "1. Crop Image Analysis",
    detail:
      "Uploaded leaf/pest photos are validated (format, size, magic bytes) and analyzed by a 38-class PlantVillage TensorFlow MobileNetV2 CNN combined with OpenCV chlorophyll, chlorosis, necrotic lesion, and sharpness checks.",
  },
  {
    icon: Video,
    step: "2. Video Frame Extraction",
    detail:
      "Field walk videos are sampled by OpenCV to select sharp keyframes across the clip, evaluated frame-by-frame, and aggregated with temporal consistency scoring.",
  },
  {
    icon: Mic,
    step: "3. Multilingual Voice (EN / KN / HI)",
    detail:
      "Spoken WAV/audio notes or typed symptoms in English, Kannada, and Hindi are transcribed via OpenAI Whisper and matched against multilingual symptom keywords.",
  },
  {
    icon: FileText,
    step: "4. PDF Soil Report Parsing",
    detail:
      "PyMuPDF extracts text from lab soil PDFs (falling back to Tesseract OCR for scanned pages) to parse pH, Nitrogen (N), Phosphorus (P), Potassium (K), and Organic Carbon (%).",
  },
  {
    icon: GitMerge,
    step: "5. Late-Fusion Engine",
    detail:
      "Weighted modality probabilities from all provided inputs are fused together. Conflicting findings across modalities or narrow confidence margins automatically raise Uncertainty or Conflict warnings.",
  },
  {
    icon: ShieldCheck,
    step: "6. Expert System & Pesticide Safety",
    detail:
      "Deterministic IF-THEN agricultural rules couple diagnosis, soil health, and weather with verified pesticide & non-chemical guidance (blocking curative sprays for healthy or viral crops).",
  },
  {
    icon: CloudSun,
    step: "7. Smart Assist & Farmer Hub",
    detail:
      "Provides localized agro-weather & spray windows, irrigation scheduling, NPK crop recommendations, multilingual agricultural chatbot, APMC price bar graphs, and government schemes.",
  },
  {
    icon: Download,
    step: "8. MongoDB Persistence & PDF Reports",
    detail:
      "All diagnoses, soil reports, and chat history are stored securely per farmer in MongoDB with JWT authentication and downloadable ReportLab PDF diagnostic reports.",
  },
];

export default function SettingsPage() {
  const { farmer, updateProfile } = useAuth();
  const { theme, setTheme } = useTheme();

  const [form, setForm] = useState({
    full_name: farmer?.full_name || "",
    phone: farmer?.phone || "",
    preferred_language: farmer?.preferred_language || "en",
    location: farmer?.location || "",
    farm_size_acres: String(farmer?.farm_size_acres ?? "2.5"),
    primary_crops: farmer?.primary_crops || "",
  });
  const [saving, setSaving] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [health, setHealth] = useState(null);

  useEffect(() => {
    if (farmer) {
      setForm({
        full_name: farmer.full_name || "",
        phone: farmer.phone || "",
        preferred_language: farmer.preferred_language || "en",
        location: farmer.location || "",
        farm_size_acres: String(farmer.farm_size_acres ?? "2.5"),
        primary_crops: farmer.primary_crops || "",
      });
    }
  }, [farmer]);

  useEffect(() => {
    api.health().then(setHealth).catch(() => {});
  }, []);

  const updateField = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }));

  const handleSave = async (e) => {
    e.preventDefault();
    setStatusMsg("");
    setErrorMsg("");
    setSaving(true);
    try {
      await updateProfile({
        ...form,
        farm_size_acres: Number(form.farm_size_acres),
      });
      setStatusMsg("Profile and farm settings saved.");
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white flex items-center gap-2">
          <Settings className="w-6 h-6 text-emerald-700 dark:text-emerald-400" />
          Dashboard Settings
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
          Manage your farmer profile, default voice/chatbot language, farm location, and display theme.
        </p>
      </div>

      {/* Farmer & Farm Profile Settings */}
      <form onSubmit={handleSave} className="card-surface p-5 sm:p-6 space-y-5">
        <div className="flex items-center justify-between border-b border-emerald-100 dark:border-emerald-900/60 pb-3">
          <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <User className="w-4 h-4 text-emerald-700 dark:text-emerald-400" />
            Farmer & Farm Profile
          </h2>
          <span className="text-xs text-slate-500 dark:text-slate-400">{farmer?.email}</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Full Name</label>
            <input
              required
              minLength={2}
              value={form.full_name}
              onChange={updateField("full_name")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Phone Number</label>
            <input
              required
              value={form.phone}
              onChange={updateField("phone")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Default Language (Voice & Chatbot)
            </label>
            <select
              value={form.preferred_language}
              onChange={updateField("preferred_language")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
            >
              <option value="en">English (en)</option>
              <option value="kn">ಕನ್ನಡ — Kannada (kn)</option>
              <option value="hi">हिन्दी — Hindi (hi)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Farm Location (Weather & Advisories)
            </label>
            <input
              required
              value={form.location}
              onChange={updateField("location")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Farm Size (Acres)
            </label>
            <input
              type="number"
              step="0.1"
              min="0.1"
              required
              value={form.farm_size_acres}
              onChange={updateField("farm_size_acres")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Primary Crops
            </label>
            <input
              value={form.primary_crops}
              onChange={updateField("primary_crops")}
              placeholder="Tomato, Rice, Maize"
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>
        </div>

        {statusMsg && (
          <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 text-emerald-800 dark:text-emerald-200 text-xs font-semibold flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            {statusMsg}
          </div>
        )}
        {errorMsg && (
          <div className="p-3 rounded-xl bg-red-50 dark:bg-red-950/50 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 text-xs">
            {errorMsg}
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-sm font-semibold shadow-sm transition disabled:opacity-60"
          >
            <Save className="w-4 h-4" />
            {saving ? "Saving..." : "Save Settings"}
          </button>
        </div>
      </form>

      {/* Appearance Settings */}
      <div className="card-surface p-5 sm:p-6 space-y-4">
        <h2 className="font-bold text-slate-900 dark:text-white">Appearance Theme</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => setTheme("light")}
            className={`p-4 rounded-2xl border text-left flex items-center gap-3 transition ${
              theme === "light"
                ? "bg-emerald-50 border-emerald-400 dark:bg-emerald-950/40 dark:border-emerald-600"
                : "bg-white dark:bg-slate-800/60 border-slate-200 dark:border-slate-700 hover:border-emerald-300"
            }`}
          >
            <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-600 flex items-center justify-center shrink-0">
              <Sun className="w-5 h-5" />
            </div>
            <div>
              <div className="font-bold text-sm text-slate-900 dark:text-white">Light Theme</div>
              <div className="text-xs text-slate-500 dark:text-slate-400">Bright daylight farm readability</div>
            </div>
          </button>

          <button
            type="button"
            onClick={() => setTheme("dark")}
            className={`p-4 rounded-2xl border text-left flex items-center gap-3 transition ${
              theme === "dark"
                ? "bg-emerald-50 border-emerald-400 dark:bg-emerald-950/40 dark:border-emerald-600"
                : "bg-white dark:bg-slate-800/60 border-slate-200 dark:border-slate-700 hover:border-emerald-300"
            }`}
          >
            <div className="w-10 h-10 rounded-xl bg-slate-800 text-amber-300 flex items-center justify-center shrink-0">
              <Moon className="w-5 h-5" />
            </div>
            <div>
              <div className="font-bold text-sm text-slate-900 dark:text-white">Dark Theme</div>
              <div className="text-xs text-slate-500 dark:text-slate-400">Low-glare evening & night mode</div>
            </div>
          </button>
        </div>
      </div>

      {/* System Status */}
      {health && (
        <div className="card-surface p-5 sm:p-6 space-y-3">
          <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Server className="w-4 h-4 text-emerald-700 dark:text-emerald-400" />
            System & AI Engine Status
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            <div className="p-3 rounded-xl bg-emerald-50/70 dark:bg-slate-800/70 border border-emerald-100 dark:border-slate-700">
              <div className="text-slate-500 dark:text-slate-400">Database Backend</div>
              <div className="font-bold text-slate-900 dark:text-white mt-0.5">{health.database_backend}</div>
            </div>
            <div className="p-3 rounded-xl bg-emerald-50/70 dark:bg-slate-800/70 border border-emerald-100 dark:border-slate-700">
              <div className="text-slate-500 dark:text-slate-400">Database Name</div>
              <div className="font-bold text-slate-900 dark:text-white mt-0.5">{health.database_name}</div>
            </div>
            <div className="p-3 rounded-xl bg-emerald-50/70 dark:bg-slate-800/70 border border-emerald-100 dark:border-slate-700">
              <div className="text-slate-500 dark:text-slate-400">MobileNetV2 Model</div>
              <div className="font-bold text-emerald-700 dark:text-emerald-400 mt-0.5">
                {health.mobilenet_model_ready ? "Loaded (38 Classes)" : "OpenCV Fallback"}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* How PROP CROP Works */}
      <div className="card-surface p-5 sm:p-6 space-y-4">
        <div className="border-b border-emerald-100 dark:border-emerald-900/60 pb-3">
          <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-emerald-700 dark:text-emerald-400" />
            How PROP CROP Works
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            End-to-end multimodal pipeline combining computer vision, speech recognition, soil OCR, late fusion, and agronomic rules.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
          {WORKFLOW_STEPS.map(({ icon: Icon, step, detail }) => (
            <div
              key={step}
              className="p-3.5 rounded-2xl bg-emerald-50/50 dark:bg-slate-800/60 border border-emerald-100 dark:border-slate-700/80 flex items-start gap-3"
            >
              <div className="w-9 h-9 rounded-xl bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-300 flex items-center justify-center shrink-0 mt-0.5">
                <Icon className="w-4 h-4" />
              </div>
              <div>
                <h3 className="font-bold text-xs text-slate-900 dark:text-white">{step}</h3>
                <p className="text-xs text-slate-600 dark:text-slate-300 mt-1 leading-relaxed">{detail}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
