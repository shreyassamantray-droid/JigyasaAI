import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

const CLASSES   = Array.from({ length: 12 }, (_, i) => String(i + 1));
const SUBJECTS  = ["Mathematics", "Science", "History", "Geography", "Civics", "Economics", "Hindi", "English"];
const LANGUAGES = [{ code: "en", label: "English" }, { code: "hi", label: "हिंदी" }, { code: "as", label: "অসমীয়া" }];

export default function Signup() {
  const [form, setForm]       = useState({ name: "", email: "", password: "", class_level: "7", language: "en" });
  const [subjects, setSubjects] = useState([]);
  const [error, setError]     = useState("");
  const [loading, setLoading] = useState(false);
  const { login }             = useAuth();
  const navigate              = useNavigate();

  const toggleSubject = (subject) => {
    setSubjects(prev =>
      prev.includes(subject) ? prev.filter(s => s !== subject) : [...prev, subject]
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (subjects.length === 0) { setError("Please select at least one subject."); return; }
    setLoading(true);
    setError("");
    try {
      const res = await api.post("/auth/signup", { ...form, subjects });
      login(res.data.access_token, res.data.user);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.error || "Signup failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0A1628] flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">
            जिज्ञासा <span className="text-[#FF6B35]">AI</span>
          </h1>
          <p className="text-gray-400">Start your learning journey</p>
        </div>

        <div className="bg-[#0F2040] rounded-2xl p-8 shadow-2xl border border-[#1a3a6e]">
          <h2 className="text-2xl font-semibold text-white mb-6">Create account</h2>

          {error && (
            <div className="bg-red-900/30 border border-red-500 text-red-400 rounded-lg p-3 mb-4 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="text-gray-400 text-sm mb-1 block">Full Name</label>
              <input
                type="text"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] transition-colors"
                placeholder="Shreyash Kumar"
                required
              />
            </div>

            <div>
              <label className="text-gray-400 text-sm mb-1 block">Email</label>
              <input
                type="email"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] transition-colors"
                placeholder="you@example.com"
                required
              />
            </div>

            <div>
              <label className="text-gray-400 text-sm mb-1 block">Password</label>
              <input
                type="password"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] transition-colors"
                placeholder="••••••••"
                required
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-gray-400 text-sm mb-1 block">Class</label>
                <select
                  value={form.class_level}
                  onChange={(e) => setForm({ ...form, class_level: e.target.value })}
                  className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] transition-colors"
                >
                  {CLASSES.map(c => <option key={c} value={c}>Class {c}</option>)}
                </select>
              </div>

              <div>
                <label className="text-gray-400 text-sm mb-1 block">Language</label>
                <select
                  value={form.language}
                  onChange={(e) => setForm({ ...form, language: e.target.value })}
                  className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] transition-colors"
                >
                  {LANGUAGES.map(l => <option key={l.code} value={l.code}>{l.label}</option>)}
                </select>
              </div>
            </div>

            <div>
              <label className="text-gray-400 text-sm mb-2 block">Subjects</label>
              <div className="flex flex-wrap gap-2">
                {SUBJECTS.map(s => (
                  <button
                    type="button"
                    key={s}
                    onClick={() => toggleSubject(s)}
                    className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
                      subjects.includes(s)
                        ? "bg-[#FF6B35] text-white"
                        : "bg-[#0A1628] border border-[#1a3a6e] text-gray-400 hover:border-[#FF6B35]"
                    }`}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-[#FF6B35] hover:bg-[#e55a24] text-white font-semibold py-3 rounded-lg transition-colors disabled:opacity-50 mt-2"
            >
              {loading ? "Creating account..." : "Create Account"}
            </button>
          </form>

          <p className="text-center text-gray-400 text-sm mt-6">
            Already have an account?{" "}
            <Link to="/login" className="text-[#FF6B35] hover:underline">Login</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
