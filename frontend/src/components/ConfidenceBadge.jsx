export default function ConfidenceBadge({ confidence = 0, uncertain = false, conflict = false }) {
  const pct = Math.round(confidence * 100);
  let tone =
    "bg-emerald-100 text-emerald-800 border-emerald-200 dark:bg-emerald-950/70 dark:text-emerald-200 dark:border-emerald-800";
  let label = "High Confidence";

  if (conflict || uncertain || pct < 48) {
    tone =
      "bg-amber-100 text-amber-900 border-amber-300 dark:bg-amber-950/70 dark:text-amber-200 dark:border-amber-800";
    label = conflict ? "Conflicting Evidence" : "Uncertain — Verify";
  } else if (pct < 70) {
    tone =
      "bg-lime-100 text-lime-900 border-lime-300 dark:bg-lime-950/70 dark:text-lime-200 dark:border-lime-800";
    label = "Moderate Confidence";
  }

  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border ${tone}`}>
      <span>{pct}%</span>
      <span>•</span>
      <span>{label}</span>
    </span>
  );
}
