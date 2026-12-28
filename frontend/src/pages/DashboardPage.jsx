import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Camera,
  Mic,
  Video,
  FileText,
  CloudRain,
  ArrowRight,
  Activity,
  AlertCircle,
  Sprout,
  Settings,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import ConfidenceBadge from "../components/ConfidenceBadge";

export default function DashboardPage() {
  const { farmer } = useAuth();
  const [profileData, setProfileData] = useState(null);
  const [weather, setWeather] = useState(null);

  useEffect(() => {
    api.getProfile().then(setProfileData).catch(() => {});
    api.getWeather(farmer?.location).then(setWeather).catch(() => {});
  }, [farmer?.location]);

  const stats = profileData?.stats || { total_diagnoses: 0, total_soil_reports: 0, uncertain_count: 0 };
  const recent = profileData?.recent_diagnoses || [];

  const featureLinks = [
    { icon: Camera, title: "Image Disease & Pest AI", desc: "MobileNetV2 CNN + OpenCV lesion analysis", to: "/studio" },
    { icon: Mic, title: "Kannada / Hindi / English Voice", desc: "Whisper multilingual speech-to-symptom NLP", to: "/studio" },
    { icon: Video, title: "Video Frame Extraction", desc: "Multi-frame temporal crop inspection", to: "/studio" },
    { icon: FileText, title: "PDF Soil Analyzer", desc: "PyMuPDF + OCR extraction for pH, NPK & OC", to: "/studio" },
  ];

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <div className="rounded-3xl bg-gradient-to-r from-emerald-800 via-emerald-700 to-green-700 dark:from-emerald-950 dark:via-emerald-900 dark:to-slate-900 border border-transparent dark:border-emerald-800/60 text-white p-6 sm:p-8 shadow-lg">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-5">
          <div>
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/15 text-xs font-semibold mb-3">
              <Sprout className="w-3.5 h-3.5" />
              Welcome back, {farmer?.full_name}
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold">PROP CROP Smart Farm Dashboard</h1>
            <p className="text-emerald-100 text-sm mt-1">
              {farmer?.location} • {farmer?.farm_size_acres} acres • Crops: {farmer?.primary_crops}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2.5 shrink-0">
            <Link
              to="/settings"
              className="inline-flex items-center justify-center gap-2 px-4 py-3 rounded-2xl bg-white/15 hover:bg-white/25 text-white font-semibold text-sm border border-white/25 transition"
            >
              <Settings className="w-4 h-4" />
              Settings
            </Link>
            <Link
              to="/studio"
              className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-2xl bg-white text-emerald-900 font-bold text-sm hover:bg-emerald-50 dark:bg-emerald-500 dark:text-slate-950 dark:hover:bg-emerald-400 shadow transition"
            >
              Start Multimodal Diagnosis
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </div>

      {/* Farm Overview Stats (Horizontal Grid) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="card-surface p-5">
          <div className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase">Total Diagnoses</div>
          <div className="mt-2 flex items-center justify-between">
            <span className="text-3xl font-extrabold text-emerald-900 dark:text-emerald-300">{stats.total_diagnoses}</span>
            <Activity className="w-7 h-7 text-emerald-600 dark:text-emerald-400" />
          </div>
        </div>
        <div className="card-surface p-5">
          <div className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase">Soil Reports Parsed</div>
          <div className="mt-2 flex items-center justify-between">
            <span className="text-3xl font-extrabold text-emerald-900 dark:text-emerald-300">{stats.total_soil_reports}</span>
            <FileText className="w-7 h-7 text-emerald-600 dark:text-emerald-400" />
          </div>
        </div>
        <div className="card-surface p-5">
          <div className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase">Flagged Uncertain</div>
          <div className="mt-2 flex items-center justify-between">
            <span className="text-3xl font-extrabold text-amber-700 dark:text-amber-400">{stats.uncertain_count}</span>
            <AlertCircle className="w-7 h-7 text-amber-500 dark:text-amber-400" />
          </div>
        </div>
        <div className="card-surface p-5">
          <div className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase">Local Agro-Weather</div>
          <div className="mt-2 flex items-center justify-between">
            <div>
              <div className="text-2xl font-extrabold text-slate-900 dark:text-white">{weather ? `${weather.temp_c}°C` : "—"}</div>
              <div className="text-xs text-slate-500 dark:text-slate-400">
                {weather ? `RH ${weather.humidity_pct}% • ${weather.condition}` : "Loading..."}
              </div>
            </div>
            <CloudRain className="w-7 h-7 text-sky-600 dark:text-sky-400" />
          </div>
        </div>
      </div>

      {/* Left Vertical Diagnostic Modalities + Right Recent Diagnoses */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <aside className="lg:col-span-4 flex flex-col gap-3">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 px-1">
            Diagnostic Modalities
          </h2>
          {featureLinks.map(({ icon: Icon, title, desc, to }) => (
            <Link
              key={title}
              to={to}
              className="card-surface p-4 flex items-center justify-between gap-3 hover:border-emerald-400 dark:hover:border-emerald-600 hover:shadow-md transition group"
            >
              <div className="flex items-center gap-3.5">
                <div className="w-10 h-10 rounded-xl bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-300 flex items-center justify-center shrink-0 group-hover:bg-emerald-700 group-hover:text-white transition">
                  <Icon className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 dark:text-white text-sm">{title}</h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{desc}</p>
                </div>
              </div>
              <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-emerald-600 dark:group-hover:text-emerald-400 shrink-0 transition" />
            </Link>
          ))}
        </aside>

        <div className="lg:col-span-8 card-surface p-5 sm:p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-bold text-lg text-slate-900 dark:text-white">Recent Diagnoses</h2>
            <Link to="/history" className="text-sm font-semibold text-emerald-700 dark:text-emerald-400 hover:underline">
              View All History →
            </Link>
          </div>

          {recent.length === 0 ? (
            <div className="text-center py-8 text-sm text-slate-500 dark:text-slate-400">
              No crop diagnoses yet. Open <strong>Multimodal Studio</strong> to analyze your first leaf photo, video, voice note, or soil PDF.
            </div>
          ) : (
            <div className="divide-y divide-emerald-100 dark:divide-emerald-900/50">
              {recent.map((d) => (
                <div key={d.id} className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div>
                    <div className="font-semibold text-slate-900 dark:text-white">{d.primary_diagnosis}</div>
                    <div className="text-xs text-slate-500 dark:text-slate-400">
                      Crop: {d.crop_type} • Modalities: {d.modality_summary} • {(d.created_at || "").slice(0, 10)}
                    </div>
                  </div>
                  <ConfidenceBadge confidence={d.confidence} uncertain={d.uncertainty_flag} conflict={d.conflict_flag} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
