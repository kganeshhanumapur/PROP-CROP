import { useEffect, useState } from "react";
import { CloudSun, Droplets, Sprout, FlaskConical } from "lucide-react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function SmartAssistPage() {
  const { farmer } = useAuth();
  const [location, setLocation] = useState(farmer?.location || "Bengaluru, Karnataka");
  const [weather, setWeather] = useState(null);

  const [irrForm, setIrrForm] = useState({ crop: "Tomato", soil_type: "Loamy", growth_stage: "Vegetative" });
  const [irrPlan, setIrrPlan] = useState(null);

  const [cropForm, setCropForm] = useState({ ph: 6.5, nitrogen: 240, phosphorus: 25, potassium: 180, season: "Kharif" });
  const [cropRecs, setCropRecs] = useState(null);

  const [soilFile, setSoilFile] = useState(null);
  const [soilAnalysis, setSoilAnalysis] = useState(null);
  const [soilErr, setSoilErr] = useState("");

  useEffect(() => {
    api.getWeather(location).then(setWeather).catch(() => {});
  }, []);

  const refreshWeather = async (e) => {
    e.preventDefault();
    const res = await api.getWeather(location);
    setWeather(res);
  };

  const runIrrigation = async (e) => {
    e.preventDefault();
    const res = await api.getIrrigation(irrForm);
    setIrrPlan(res);
  };

  const runCropRec = async (e) => {
    e.preventDefault();
    const res = await api.recommendCrop({
      ph: Number(cropForm.ph),
      nitrogen: Number(cropForm.nitrogen),
      phosphorus: Number(cropForm.phosphorus),
      potassium: Number(cropForm.potassium),
      season: cropForm.season,
    });
    setCropRecs(res);
  };

  const runSoilUpload = async (e) => {
    e.preventDefault();
    setSoilErr("");
    if (!soilFile) return setSoilErr("Select a soil report PDF first.");
    const fd = new FormData();
    fd.append("soil_pdf", soilFile);
    try {
      const res = await api.diagnoseSoil(fd);
      setSoilAnalysis(res.analysis);
    } catch (err) {
      setSoilErr(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">Smart Farmer Assistance</h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
          Agro-weather alerts, precision irrigation schedules, NPK-based crop recommendations, and standalone soil PDF health audits.
        </p>
      </div>

      {/* Weather Card */}
      <div className="card-surface p-5 sm:p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
          <h2 className="font-bold text-lg text-slate-900 dark:text-white flex items-center gap-2">
            <CloudSun className="w-5 h-5 text-emerald-700 dark:text-emerald-400" />
            Agro-Weather & Spray Window
          </h2>
          <form onSubmit={refreshWeather} className="flex gap-2">
            <input
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              className="px-3 py-1.5 rounded-xl border input-surface text-sm outline-none focus:ring-2 focus:ring-emerald-500"
              placeholder="City, State"
            />
            <button className="px-4 py-1.5 rounded-xl bg-emerald-700 text-white text-xs font-semibold hover:bg-emerald-800">
              Update
            </button>
          </form>
        </div>

        {weather && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-100 dark:border-emerald-900/60">
              <div className="text-xs text-slate-500 dark:text-slate-400">Temperature</div>
              <div className="text-2xl font-extrabold text-emerald-900 dark:text-emerald-300">{weather.temp_c}°C</div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">{weather.condition}</div>
            </div>
            <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-100 dark:border-emerald-900/60">
              <div className="text-xs text-slate-500 dark:text-slate-400">Humidity & Rain Risk</div>
              <div className="text-2xl font-extrabold text-emerald-900 dark:text-emerald-300">{weather.humidity_pct}% RH</div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">Rain Prob: {weather.rain_probability_pct}%</div>
            </div>
            <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-100 dark:border-emerald-900/60">
              <div className="text-xs text-slate-500 dark:text-slate-400">Spray Window</div>
              <div className="text-sm font-bold text-emerald-900 dark:text-emerald-300 mt-1">{weather.spray_window}</div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">Wind: {weather.wind_kmh} km/h</div>
            </div>
            <div className="p-4 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-100 dark:border-amber-800">
              <div className="text-xs font-bold text-amber-900 dark:text-amber-300 uppercase">Field Advisories</div>
              <ul className="text-xs text-amber-900 dark:text-amber-200 mt-1 space-y-1 list-disc list-inside">
                {(weather.advisories || []).map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Irrigation */}
        <div className="card-surface p-5 sm:p-6 space-y-4">
          <h2 className="font-bold text-lg text-slate-900 dark:text-white flex items-center gap-2">
            <Droplets className="w-5 h-5 text-sky-600 dark:text-sky-400" />
            Smart Irrigation Planner
          </h2>
          <form onSubmit={runIrrigation} className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <select
              value={irrForm.crop}
              onChange={(e) => setIrrForm({ ...irrForm, crop: e.target.value })}
              className="px-3 py-2 rounded-xl border input-surface text-sm"
            >
              {["Tomato", "Rice", "Maize", "Potato", "Cotton", "Chilli", "Sugarcane", "Pulses"].map((c) => (
                <option key={c}>{c}</option>
              ))}
            </select>
            <select
              value={irrForm.soil_type}
              onChange={(e) => setIrrForm({ ...irrForm, soil_type: e.target.value })}
              className="px-3 py-2 rounded-xl border input-surface text-sm"
            >
              {["Loamy", "Sandy", "Clay", "Red", "Black"].map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
            <select
              value={irrForm.growth_stage}
              onChange={(e) => setIrrForm({ ...irrForm, growth_stage: e.target.value })}
              className="px-3 py-2 rounded-xl border input-surface text-sm"
            >
              {["Seedling", "Vegetative", "Flowering", "Fruiting", "Maturity"].map((g) => (
                <option key={g}>{g}</option>
              ))}
            </select>
            <button className="sm:col-span-3 py-2.5 rounded-xl bg-emerald-700 text-white text-sm font-semibold hover:bg-emerald-800">
              Calculate Irrigation Schedule
            </button>
          </form>

          {irrPlan && (
            <div className="p-4 rounded-xl bg-sky-50 dark:bg-sky-950/40 border border-sky-200 dark:border-sky-800 text-sm space-y-1.5">
              <div className="font-bold text-sky-950 dark:text-sky-200">
                Schedule: {irrPlan.next_irrigation} (ET: {irrPlan.daily_evapotranspiration_mm} mm/day)
              </div>
              <p className="text-slate-700 dark:text-slate-300">{irrPlan.recommendation}</p>
              <p className="text-xs text-sky-900 dark:text-sky-300 font-medium">Tip: {irrPlan.water_saving_tip}</p>
            </div>
          )}
        </div>

        {/* Crop Recommender */}
        <div className="card-surface p-5 sm:p-6 space-y-4">
          <h2 className="font-bold text-lg text-slate-900 dark:text-white flex items-center gap-2">
            <Sprout className="w-5 h-5 text-emerald-700 dark:text-emerald-400" />
            Soil-Based Crop Recommender
          </h2>
          <form onSubmit={runCropRec} className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {[
              ["pH", "ph", "0.1"],
              ["Nitrogen (kg/ha)", "nitrogen", "1"],
              ["Phosphorus (kg/ha)", "phosphorus", "1"],
              ["Potassium (kg/ha)", "potassium", "1"],
            ].map(([label, key, step]) => (
              <div key={key}>
                <label className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">{label}</label>
                <input
                  type="number"
                  step={step}
                  value={cropForm[key]}
                  onChange={(e) => setCropForm({ ...cropForm, [key]: e.target.value })}
                  className="w-full px-3 py-1.5 rounded-xl border input-surface text-sm"
                />
              </div>
            ))}
            <div>
              <label className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">Season</label>
              <select
                value={cropForm.season}
                onChange={(e) => setCropForm({ ...cropForm, season: e.target.value })}
                className="w-full px-3 py-1.5 rounded-xl border input-surface text-sm"
              >
                <option>Kharif</option>
                <option>Rabi</option>
                <option>Zaid</option>
              </select>
            </div>
            <div className="flex items-end">
              <button className="w-full py-2 rounded-xl bg-emerald-700 text-white text-sm font-semibold hover:bg-emerald-800">
                Recommend
              </button>
            </div>
          </form>

          {cropRecs && (
            <div className="space-y-2">
              {cropRecs.recommendations.map((r) => (
                <div
                  key={r.crop}
                  className="p-3 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/40 border border-emerald-100 dark:border-emerald-900/60 flex items-start justify-between gap-3"
                >
                  <div>
                    <div className="font-bold text-sm text-emerald-950 dark:text-emerald-200">{r.crop}</div>
                    <div className="text-xs text-slate-600 dark:text-slate-400">{r.reasons.join(" • ")}</div>
                    <div className="text-xs text-emerald-800 dark:text-emerald-400 mt-0.5">{r.management_note}</div>
                  </div>
                  <span className="px-2.5 py-1 rounded-full bg-emerald-700 text-white text-xs font-bold shrink-0">
                    {r.suitability_score}%
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Standalone Soil PDF Health Check */}
      <div className="card-surface p-5 sm:p-6 space-y-4">
        <h2 className="font-bold text-lg text-slate-900 dark:text-white flex items-center gap-2">
          <FlaskConical className="w-5 h-5 text-emerald-700 dark:text-emerald-400" />
          Quick PDF Soil Report Analyzer
        </h2>
        <form onSubmit={runSoilUpload} className="flex flex-col sm:flex-row gap-3 items-start sm:items-center">
          <input
            type="file"
            accept="application/pdf"
            onChange={(e) => setSoilFile(e.target.files?.[0] || null)}
            className="text-xs text-slate-600 dark:text-slate-300 file:mr-3 file:py-2 file:px-4 file:rounded-xl file:border-0 file:bg-emerald-100 dark:file:bg-emerald-900 file:text-emerald-900 dark:file:text-emerald-200 file:font-semibold"
          />
          <button className="px-5 py-2 rounded-xl bg-emerald-700 text-white text-sm font-semibold hover:bg-emerald-800">
            Parse Soil PDF
          </button>
        </form>
        {soilErr && <div className="text-sm text-red-600 dark:text-red-400">{soilErr}</div>}
        {soilAnalysis && (
          <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 space-y-2 text-sm">
            <div className="font-bold text-emerald-950 dark:text-emerald-200">
              Status: {soilAnalysis.soil_health_status} ({soilAnalysis.extraction_method})
            </div>
            <div className="text-slate-700 dark:text-slate-300">
              pH: <b>{soilAnalysis.ph ?? "—"}</b> • N: <b>{soilAnalysis.nitrogen_kg_ha ?? "—"}</b> kg/ha • P:{" "}
              <b>{soilAnalysis.phosphorus_kg_ha ?? "—"}</b> kg/ha • K: <b>{soilAnalysis.potassium_kg_ha ?? "—"}</b> kg/ha • OC:{" "}
              <b>{soilAnalysis.organic_carbon_pct ?? "—"}</b>%
            </div>
            <ul className="list-disc list-inside text-xs text-slate-700 dark:text-slate-300 space-y-1">
              {(soilAnalysis.evidence || []).map((line, i) => (
                <li key={i}>{line}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
