import { BrowserRouter, Navigate, Outlet, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Navbar from "./components/Navbar";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import DashboardPage from "./pages/DashboardPage";
import MultimodalStudioPage from "./pages/MultimodalStudioPage";
import HistoryPage from "./pages/HistoryPage";
import SmartAssistPage from "./pages/SmartAssistPage";
import FarmerHubPage from "./pages/FarmerHubPage";
import SettingsPage from "./pages/SettingsPage";

function AppShell() {
  return (
    <ProtectedRoute>
      <div className="min-h-screen flex flex-col md:flex-row bg-emerald-50/40 dark:bg-slate-950 text-slate-800 dark:text-slate-100 transition-colors duration-200">
        <Navbar />
        <main className="flex-1 min-w-0 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
          <Outlet />
        </main>
      </div>
    </ProtectedRoute>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route element={<AppShell />}>
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/studio" element={<MultimodalStudioPage />} />
              <Route path="/history" element={<HistoryPage />} />
              <Route path="/assist" element={<SmartAssistPage />} />
              <Route path="/hub" element={<FarmerHubPage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
