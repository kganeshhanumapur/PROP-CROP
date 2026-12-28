import { useEffect, useState } from "react";
import { Download, Eye, FileText, History } from "lucide-react";
import { api } from "../services/api";
import ConfidenceBadge from "../components/ConfidenceBadge";
import DiagnosisResultView from "../components/DiagnosisResultView";

export default function HistoryPage() {
  const [diagnoses, setDiagnoses] = useState([]);
  const [soilReports, setSoilReports] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getHistory()
      .then((res) => {
        setDiagnoses(res.diagnoses || []);
        setSoilReports(res.soil_reports || []);
        if (res.diagnoses?.length > 0) setSelected(res.diagnoses[0]);
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white flex items-center gap-2">
          <History className="w-6 h-6 text-emerald-700 dark:text-emerald-400" />
          Diagnosis History & PDF Reports
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
          Review past multimodal crop diagnoses, parsed soil records, and download printable PDF reports.
        </p>
      </div>

      {loading ? (
        <div className="card-surface p-8 text-center text-slate-500 dark:text-slate-400 text-sm">Loading diagnosis records...</div>
      ) : diagnoses.length === 0 ? (
        <div className="card-surface p-8 text-center text-slate-500 dark:text-slate-400 text-sm">
          No diagnosis records found yet. Run an analysis in Multimodal Studio.
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="space-y-3">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Saved Diagnoses ({diagnoses.length})
            </h2>
            <div className="space-y-2.5 max-h-[600px] overflow-y-auto pr-1">
              {diagnoses.map((d) => (
                <div
                  key={d.id}
                  onClick={() => setSelected(d)}
                  className={`p-4 rounded-2xl border cursor-pointer transition ${
                    selected?.id === d.id
                      ? "bg-emerald-50 border-emerald-400 dark:bg-emerald-950/50 dark:border-emerald-600 shadow-sm"
                      : "bg-white border-emerald-100 hover:border-emerald-300 dark:bg-slate-900 dark:border-emerald-900/60 dark:hover:border-emerald-700"
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="font-bold text-sm text-slate-900 dark:text-white">{d.primary_diagnosis}</div>
                    <ConfidenceBadge confidence={d.confidence} uncertain={d.uncertainty_flag} conflict={d.conflict_flag} />
                  </div>
                  <div className="text-xs text-slate-500 dark:text-slate-400 mt-1.5">
                    #{String(d.id).slice(-6)} • {d.crop_type} • {d.modality_summary} • {(d.created_at || "").slice(0, 10)}
                  </div>
                  <div className="mt-3 flex items-center gap-2">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelected(d);
                      }}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 dark:text-emerald-400 hover:underline"
                    >
                      <Eye className="w-3.5 h-3.5" /> Inspect
                    </button>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        api.downloadReportPdf(d.id);
                      }}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 dark:text-slate-300 hover:text-emerald-800 dark:hover:text-emerald-300 ml-auto"
                    >
                      <Download className="w-3.5 h-3.5" /> PDF
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {soilReports.length > 0 && (
              <div className="pt-4">
                <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-2">
                  Parsed Soil Reports ({soilReports.length})
                </h2>
                <div className="space-y-2">
                  {soilReports.map((sr) => (
                    <div
                      key={sr.id}
                      className="p-3 rounded-xl bg-white dark:bg-slate-900 border border-emerald-100 dark:border-emerald-900/60 text-xs"
                    >
                      <div className="font-semibold text-slate-900 dark:text-white flex items-center gap-1.5">
                        <FileText className="w-3.5 h-3.5 text-emerald-700 dark:text-emerald-400" />
                        {sr.soil_health_status}
                      </div>
                      <div className="text-slate-600 dark:text-slate-400 mt-1">
                        pH: {sr.ph ?? "—"} | N: {sr.nitrogen_kg_ha ?? "—"} | P: {sr.phosphorus_kg_ha ?? "—"} | K:{" "}
                        {sr.potassium_kg_ha ?? "—"} | OC: {sr.organic_carbon_pct ?? "—"}%
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="lg:col-span-2">
            <DiagnosisResultView diagnosis={selected} />
          </div>
        </div>
      )}
    </div>
  );
}
