import { Moon, Sun } from "lucide-react";
import { useTheme } from "../context/ThemeContext";

export default function ThemeToggle({ variant = "navbar" }) {
  const { isDark, toggleTheme } = useTheme();

  const baseClass =
    variant === "navbar"
      ? "inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-white/15 hover:bg-white/25 text-white border border-white/20 text-xs font-semibold transition"
      : "inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white/90 hover:bg-white text-emerald-900 border border-emerald-200 shadow-sm dark:bg-slate-800/90 dark:hover:bg-slate-800 dark:text-slate-100 dark:border-slate-700 text-xs font-semibold backdrop-blur-sm transition";

  return (
    <button
      type="button"
      onClick={toggleTheme}
      className={baseClass}
      aria-label={isDark ? "Switch to light mode" : "Switch to dark mode"}
      title={isDark ? "Switch to light mode" : "Switch to dark mode"}
    >
      {isDark ? (
        <Sun className="w-4 h-4 text-amber-300 shrink-0" />
      ) : (
        <Moon className="w-4 h-4 text-current shrink-0" />
      )}
      <span>{isDark ? "Light" : "Dark"}</span>
    </button>
  );
}
