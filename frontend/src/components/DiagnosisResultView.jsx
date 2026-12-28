import { AlertTriangle, CheckCircle2, Download, ShieldAlert, Leaf, FlaskConical } from "lucide-react";
import ConfidenceBadge from "./ConfidenceBadge";
import { api } from "../services/api";

export default function DiagnosisResultView({ diagnosis, modalityOutputs = null }) {
  if (!diagnosis) return null;

  const expert = diagnosis.expert_recommendations || {};
  const evidenceMap = diagnosis.evidence || {};
  const possible = diagnosis.possible_diagnoses || [];
  const soilData = modalityOutputs?.soil_pdf || null;

  return (
    <div className="space-y-5">
      <div className="card-surface p-5 sm:p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-emerald-100 dark:border-emerald-900/60 pb-4">
          <div>
            <div className="text-xs font-semibold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
              Late-Fusion Diagnosis • {diagnosis.modality_summary?.toUpperCase()} • Crop: {diagnosis.crop_type}
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white mt-1">
              {diagnosis.primary_diagnosis}
            </h3>
          </div>
          <div className="flex flex-wrap items-center gap-2.5">
            <ConfidenceBadge
              confidence={diagnosis.confidence}
              uncertain={diagnosis.uncertainty_flag}
              conflict={diagnosis.conflict_flag}
            />
            {diagnosis.id && (
              <button
                onClick={() => api.downloadReportPdf(diagnosis.id)}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-semibold shadow-sm transition"
              >
                <Download className="w-4 h-4" />
                Download PDF Report
              </button>
            )}
          </div>
        </div>

        {(diagnosis.uncertainty_flag || diagnosis.conflict_flag) && (
          <div className="mt-4 p-4 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
            <div className="text-sm text-amber-900 dark:text-amber-100">
              <div className="font-semibold">
                {diagnosis.conflict_flag ? "Conflicting Modality Signals Detected" : "Uncertain Prediction — Field Verification Advised"}
              </div>
              <p className="mt-0.5 text-amber-800 dark:text-amber-200/90">
                {diagnosis.conflict_reason ||
                  "Confidence separation is narrow. Capture a sharp close-up leaf photo under daylight or add voice/soil inputs."}
              </p>
            </div>
          </div>
        )}

        {diagnosis.voice_transcript && (
          <div className="mt-4 p-3.5 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/40 border border-emerald-100 dark:border-emerald-900/60 text-sm">
            <span className="font-semibold text-emerald-900 dark:text-emerald-300">
              Voice Transcript ({(diagnosis.voice_language || "en").toUpperCase()}):{" "}
            </span>
            <span className="text-slate-700 dark:text-slate-300">"{diagnosis.voice_transcript}"</span>
          </div>
        )}

        <div className="mt-5">
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-2.5">
            Top Candidate Diagnoses
          </h4>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {possible.map((item, idx) => (
              <div
                key={item.disease_key || idx}
                className={`p-3 rounded-xl border ${
                  idx === 0
                    ? "bg-emerald-50 border-emerald-300 dark:bg-emerald-950/50 dark:border-emerald-700"
                    : "bg-slate-50 border-slate-200 dark:bg-slate-800/70 dark:border-slate-700"
                }`}
              >
                <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
                  <span className="uppercase font-semibold">{item.category}</span>
                  <span className="font-bold text-emerald-800 dark:text-emerald-300">
                    {Math.round((item.confidence || 0) * 100)}%
                  </span>
                </div>
                <div className="font-semibold text-sm text-slate-900 dark:text-white mt-1">{item.label}</div>
                <div className="w-full h-1.5 bg-slate-200 dark:bg-slate-700 rounded-full mt-2 overflow-hidden">
                  <div
                    className="h-full bg-emerald-600 dark:bg-emerald-500 rounded-full"
                    style={{ width: `${Math.min(100, Math.round((item.confidence || 0) * 100))}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {soilData && (
        <div className="card-surface p-5">
          <h4 className="font-bold text-slate-900 dark:text-white flex items-center gap-2 mb-3">
            <FlaskConical className="w-4 h-4 text-emerald-700 dark:text-emerald-400" />
            Extracted Soil Report Metrics ({soilData.extraction_method})
          </h4>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-center">
            {[
              ["pH", soilData.ph ?? "—"],
              ["Nitrogen (kg/ha)", soilData.nitrogen_kg_ha ?? "—"],
              ["Phosphorus (kg/ha)", soilData.phosphorus_kg_ha ?? "—"],
              ["Potassium (kg/ha)", soilData.potassium_kg_ha ?? "—"],
              ["Organic Carbon %", soilData.organic_carbon_pct ?? "—"],
            ].map(([label, val]) => (
              <div
                key={label}
                className="p-3 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/40 border border-emerald-100 dark:border-emerald-900/60"
              >
                <div className="text-xs text-slate-500 dark:text-slate-400">{label}</div>
                <div className="text-lg font-bold text-emerald-900 dark:text-emerald-300 mt-0.5">{val}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="card-surface p-5">
          <h4 className="font-bold text-slate-900 dark:text-white flex items-center gap-2 mb-3">
            <CheckCircle2 className="w-4 h-4 text-emerald-700 dark:text-emerald-400" />
            Supporting Evidence by Modality
          </h4>
          <div className="space-y-3">
            {Object.entries(evidenceMap).map(([mod, items]) => (
              <div key={mod} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/70 border border-slate-100 dark:border-slate-700">
                <div className="text-xs font-bold uppercase text-emerald-800 dark:text-emerald-400 mb-1">{mod}</div>
                <ul className="space-y-1 text-sm text-slate-700 dark:text-slate-300 list-disc list-inside">
                  {(items || []).map((line, i) => (
                    <li key={i}>{line}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <div className="card-surface p-5 space-y-4">
          <h4 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Leaf className="w-4 h-4 text-emerald-700 dark:text-emerald-400" />
            Rule-Based Expert System Recommendations
          </h4>
          {expert.triggered_rules && (
            <div className="flex flex-wrap gap-1.5">
              {expert.triggered_rules.map((r) => (
                <span
                  key={r}
                  className="px-2 py-0.5 text-[11px] font-mono bg-emerald-100 text-emerald-900 dark:bg-emerald-950/70 dark:text-emerald-300 rounded"
                >
                  {r}
                </span>
              ))}
            </div>
          )}
          <div className="space-y-2.5 text-sm">
            <div>
              <div className="font-semibold text-emerald-900 dark:text-emerald-300">Immediate Action Plan</div>
              <ul className="list-disc list-inside text-slate-700 dark:text-slate-300 space-y-1 mt-1">
                {(expert.action_plan || []).map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
            </div>
            <div>
              <div className="font-semibold text-emerald-900 dark:text-emerald-300">Non-Chemical & Cultural Management</div>
              <ul className="list-disc list-inside text-slate-700 dark:text-slate-300 space-y-1 mt-1">
                {(expert.organic_treatment || []).map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
            </div>
            <div>
              <div className="font-semibold text-slate-900 dark:text-white flex items-center gap-1">
                <ShieldAlert className="w-3.5 h-3.5 text-amber-600 dark:text-amber-400" />
                Pesticide & Treatment Guidance
              </div>
              {expert.preferred_pesticide && (
                <div className="mt-1 px-3 py-2 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-xs text-amber-950 dark:text-amber-200">
                  <b>Preferred Treatment:</b> {expert.preferred_pesticide}
                </div>
              )}
              <ul className="list-disc list-inside text-slate-700 dark:text-slate-300 space-y-1 mt-1.5">
                {(expert.chemical_treatment || []).map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
              {expert.reference_source && (
                <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1.5">
                  Source: {expert.reference_source}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
