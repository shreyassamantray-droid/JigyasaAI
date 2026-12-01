import { Link, useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const LANGUAGES = [{ code: "en", label: "EN" }, { code: "hi", label: "हि" }, { code: "as", label: "অ" }];

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate         = useNavigate();
  const location         = useLocation();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const navLinks = [
    { path: "/dashboard",       label: "Dashboard" },
    { path: "/doubt-solver",    label: "Ask a Doubt" },
    { path: "/quizzes",         label: "Quizzes" },
    { path: "/flashcards",      label: "Flashcards" },
    { path: "/practice-papers", label: "Practice Papers" },
  ];

  return (
    <nav className="bg-[#0F2040] border-b border-[#1a3a6e] px-6 py-4 flex items-center justify-between sticky top-0 z-50">
      {/* Logo */}
      <Link to="/dashboard" className="text-xl font-bold text-white">
        जिज्ञासा <span className="text-[#FF6B35]">AI</span>
      </Link>

      {/* Nav Links */}
      <div className="hidden md:flex items-center gap-6">
        {navLinks.map(link => (
          <Link
            key={link.path}
            to={link.path}
            className={`text-sm font-medium transition-colors ${
              location.pathname === link.path
                ? "text-[#FF6B35]"
                : "text-gray-400 hover:text-white"
            }`}
          >
            {link.label}
          </Link>
        ))}
      </div>

      {/* Right side */}
      <div className="flex items-center gap-4">
        {/* Language toggle */}
        <div className="flex bg-[#0A1628] rounded-lg border border-[#1a3a6e] overflow-hidden">
          {LANGUAGES.map(l => (
            <button
              key={l.code}
              className="px-3 py-1.5 text-xs text-gray-400 hover:text-white hover:bg-[#1a3a6e] transition-colors"
            >
              {l.label}
            </button>
          ))}
        </div>

        {/* User + logout */}
        <span className="text-gray-400 text-sm hidden md:block">{user?.name}</span>
        <button
          onClick={handleLogout}
          className="text-sm text-gray-400 hover:text-[#FF6B35] transition-colors"
        >
          Logout
        </button>
      </div>
    </nav>
  );
}
