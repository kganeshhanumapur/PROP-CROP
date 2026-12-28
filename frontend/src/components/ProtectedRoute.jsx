import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute({ children }) {
  const { farmer, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-emerald-50 dark:bg-slate-950">
        <div className="animate-pulse text-emerald-800 dark:text-emerald-300 font-semibold">Loading PROP CROP...</div>
      </div>
    );
  }
  return farmer ? children : <Navigate to="/login" replace />;
}
