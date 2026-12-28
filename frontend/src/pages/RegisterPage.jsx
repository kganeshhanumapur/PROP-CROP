import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Sprout } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import ThemeToggle from "../components/ThemeToggle";

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
    preferred_language: "en",
    location: "Bengaluru, Karnataka",
    farm_size_acres: "2.5",
    primary_crops: "Tomato, Rice, Maize",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await register({ ...form, farm_size_acres: Number(form.farm_size_acres) });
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

      <div className="w-full max-w-lg bg-white dark:bg-slate-900 rounded-3xl shadow-2xl p-7 sm:p-9 border border-emerald-100 dark:border-emerald-900/60">
        <div className="flex items-center gap-3 mb-5">
          <div className="w-10 h-10 rounded-2xl bg-emerald-700 text-white flex items-center justify-center">
            <Sprout className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-xl font-extrabold text-emerald-950 dark:text-white">Create Farmer Account</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">Join PROP CROP Smart Agricultural Assistance</p>
          </div>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-xl bg-red-50 dark:bg-red-950/50 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Full Name</label>
            <input
              required
              value={form.full_name}
              onChange={update("full_name")}
              placeholder="Ramesh Gowda"
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Email</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={update("email")}
              placeholder="ramesh@farm.in"
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Phone</label>
            <input
              required
              value={form.phone}
              onChange={update("phone")}
              placeholder="+91 9876543210"
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Password (min 6 chars)</label>
            <input
              type="password"
              required
              minLength={6}
              value={form.password}
              onChange={update("password")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Preferred Language</label>
            <select
              value={form.preferred_language}
              onChange={update("preferred_language")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            >
              <option value="en">English</option>
              <option value="kn">ಕನ್ನಡ (Kannada)</option>
              <option value="hi">हिन्दी (Hindi)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Location (District, State)</label>
            <input
              required
              value={form.location}
              onChange={update("location")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Farm Size (Acres)</label>
            <input
              type="number"
              step="0.1"
              min="0.1"
              required
              value={form.farm_size_acres}
              onChange={update("farm_size_acres")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Primary Crops</label>
            <input
              value={form.primary_crops}
              onChange={update("primary_crops")}
              className="w-full px-3.5 py-2 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="sm:col-span-2 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-semibold text-sm shadow-md transition disabled:opacity-60"
          >
            {submitting ? "Creating Account..." : "Register & Enter Dashboard"}
          </button>
        </form>

        <p className="mt-5 text-center text-sm text-slate-600 dark:text-slate-400">
          Already registered?{" "}
          <Link to="/login" className="text-emerald-700 dark:text-emerald-400 font-semibold hover:underline">
            Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
