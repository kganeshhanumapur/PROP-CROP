import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Sprout, Lock, Mail } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import ThemeToggle from "../components/ThemeToggle";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="relative min-h-screen flex items-center justify-center bg-gradient-to-br from-emerald-50 via-green-50 to-teal-100 dark:from-slate-950 dark:via-emerald-950 dark:to-slate-900 px-4 py-10 transition-colors duration-200">
      <div className="absolute top-4 right-4">
        <ThemeToggle variant="floating" />
      </div>

      <div className="w-full max-w-md bg-white dark:bg-slate-900 rounded-3xl shadow-2xl p-7 sm:p-9 border border-emerald-100 dark:border-emerald-900/60">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-11 h-11 rounded-2xl bg-emerald-700 text-white flex items-center justify-center">
            <Sprout className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-2xl font-extrabold text-emerald-950 dark:text-white">PROP CROP</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">AI Crop Health & Smart Farmer Assistance</p>
          </div>
        </div>

        <h2 className="text-lg font-bold text-slate-900 dark:text-white">Farmer Login</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400 mb-5">
          Access your crop diagnostics, soil reports, and advisories.
        </p>

        {error && (
          <div className="mb-4 p-3 rounded-xl bg-red-50 dark:bg-red-950/50 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Email Address</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="ramesh@farm.in"
                className="w-full pl-10 pr-3 py-2.5 rounded-xl border input-surface focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 text-sm outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Password</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full pl-10 pr-3 py-2.5 rounded-xl border input-surface focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 text-sm outline-none"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-semibold text-sm shadow-md transition disabled:opacity-60"
          >
            {submitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-600 dark:text-slate-400">
          New to PROP CROP?{" "}
          <Link to="/register" className="text-emerald-700 dark:text-emerald-400 font-semibold hover:underline">
            Register Farmer Account
          </Link>
        </p>
      </div>
    </div>
  );
}
