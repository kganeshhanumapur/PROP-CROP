import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import {
  Sprout,
  LayoutDashboard,
  ScanLine,
  History,
  CloudSun,
  MessageSquareText,
  Settings,
  LogOut,
  Menu,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import ThemeToggle from "./ThemeToggle";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/studio", label: "Multimodal Studio", icon: ScanLine },
  { to: "/history", label: "History & Reports", icon: History },
  { to: "/assist", label: "Smart Assist", icon: CloudSun },
  { to: "/hub", label: "Farmer Hub", icon: MessageSquareText },
  { to: "/settings", label: "Settings", icon: Settings },
];

export default function Navbar() {
  const { farmer, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <aside className="sticky top-0 z-40 md:h-screen md:w-64 shrink-0 bg-gradient-to-b from-emerald-900 via-emerald-800 to-green-800 dark:from-slate-900 dark:via-emerald-950 dark:to-slate-900 text-white shadow-md border-b md:border-b-0 md:border-r border-emerald-700/40 dark:border-emerald-900/60 flex flex-col">
      {/* Top / Brand Header */}
      <div className="px-4 sm:px-5 h-16 md:h-auto md:py-5 flex items-center justify-between md:border-b md:border-white/10">
        <NavLink to="/dashboard" className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-emerald-500/20 border border-emerald-400/40 flex items-center justify-center shrink-0">
            <Sprout className="w-5 h-5 text-emerald-200" />
          </div>
          <div>
            <div className="font-bold tracking-wide text-base leading-tight">PROP CROP</div>
            <div className="text-[10px] text-emerald-200">Multimodal Crop Health AI</div>
          </div>
        </NavLink>

        <div className="flex md:hidden items-center gap-2">
          <ThemeToggle variant="navbar" />
          <button
            onClick={() => setMobileOpen((prev) => !prev)}
            className="p-2 rounded-lg hover:bg-white/10"
            aria-label="Toggle Menu"
          >
            {mobileOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Desktop Vertical Navigation */}
      <nav className="hidden md:flex flex-col flex-1 px-3 py-4 gap-1.5 overflow-y-auto">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition ${
                isActive
                  ? "bg-white/15 text-white shadow-inner"
                  : "text-emerald-100 hover:bg-white/10 hover:text-white"
              }`
            }
          >
            <Icon className="w-4 h-4 shrink-0" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Desktop Footer (Farmer Info + Theme Toggle + Logout) */}
      <div className="hidden md:flex flex-col gap-3 p-4 border-t border-white/10">
        {farmer && (
          <div className="text-xs px-1">
            <div className="font-semibold text-white truncate">{farmer.full_name}</div>
            <div className="text-emerald-200 truncate">{farmer.location}</div>
          </div>
        )}
        <div className="flex items-center gap-2">
          <ThemeToggle variant="navbar" />
          <button
            onClick={handleLogout}
            className="flex-1 flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-950/50 hover:bg-emerald-950 text-emerald-100 text-xs font-medium border border-emerald-700 transition"
          >
            <LogOut className="w-3.5 h-3.5" />
            Logout
          </button>
        </div>
      </div>

      {/* Mobile Dropdown Navigation */}
      {mobileOpen && (
        <div className="md:hidden bg-emerald-900 dark:bg-slate-900 border-t border-emerald-700 dark:border-emerald-900 px-4 py-3 space-y-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-sm font-medium ${
                  isActive ? "bg-white/15 text-white" : "text-emerald-100 hover:bg-white/10"
                }`
              }
            >
              <Icon className="w-4 h-4" />
              <span>{label}</span>
            </NavLink>
          ))}
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-sm font-medium text-red-200 hover:bg-white/10"
          >
            <LogOut className="w-4 h-4" />
            Logout ({farmer?.full_name})
          </button>
        </div>
      )}
    </aside>
  );
}
