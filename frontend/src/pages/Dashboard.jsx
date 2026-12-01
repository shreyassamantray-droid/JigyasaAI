import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

const FEATURE_CARDS = [
  { path: "/doubt-solver",    emoji: "🤔", label: "Ask a Doubt",      desc: "Get instant answers from NCERT" },
  { path: "/quizzes",         emoji: "🧠", label: "Take a Quiz",       desc: "Test your knowledge" },
  { path: "/flashcards",      emoji: "🃏", label: "Flashcards",        desc: "Quick revision cards" },
  { path: "/practice-papers", emoji: "📝", label: "Practice Papers",   desc: "CBSE pattern papers" },
];

export default function Dashboard() {
  const { user }          = useAuth();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/gamification/profile")
      .then(res => setProfile(res.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white">
          नमस्ते, <span className="text-[#FF6B35]">{user?.name?.split(" ")[0]}</span> 👋
        </h1>
        <p className="text-gray-400 mt-1">Class {user?.class_level} • Ready to learn?</p>
      </div>

      {/* Stats Row */}
      {loading ? (
        <div className="text-gray-400 text-sm mb-8">Loading your stats...</div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <StatCard emoji="⭐" label="Total Points" value={profile?.total_points ?? 0} />
          <StatCard emoji="🔥" label="Current Streak" value={`${profile?.current_streak ?? 0} days`} />
          <StatCard emoji="🏆" label="Badges" value={profile?.badges_count ?? 0} />
          <StatCard emoji="📚" label="Quizzes Taken" value={profile?.stats?.quizzes_taken ?? 0} />
        </div>
      )}

      {/* Feature Cards */}
      <h2 className="text-lg font-semibold text-white mb-4">What do you want to do?</h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-10">
        {FEATURE_CARDS.map(card => (
          <Link
            key={card.path}
            to={card.path}
            className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-6 hover:border-[#FF6B35] hover:bg-[#152848] transition-all group"
          >
            <div className="text-4xl mb-3">{card.emoji}</div>
            <h3 className="text-white font-semibold group-hover:text-[#FF6B35] transition-colors">{card.label}</h3>
            <p className="text-gray-400 text-sm mt-1">{card.desc}</p>
          </Link>
        ))}
      </div>

      {/* Badges Section */}
      {profile?.badges?.length > 0 && (
        <div>
          <h2 className="text-lg font-semibold text-white mb-4">Your Badges</h2>
          <div className="flex flex-wrap gap-3">
            {profile.badges.map((badge, i) => (
              <div key={i} className="bg-[#0F2040] border border-[#1a3a6e] rounded-xl px-4 py-3 flex items-center gap-3">
                <span className="text-2xl">{badge.icon}</span>
                <div>
                  <p className="text-white text-sm font-medium">{badge.name}</p>
                  <p className="text-gray-400 text-xs">{badge.earned_at}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent Activity */}
      {profile?.points_log?.length > 0 && (
        <div className="mt-8">
          <h2 className="text-lg font-semibold text-white mb-4">Recent Activity</h2>
          <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl overflow-hidden">
            {profile.points_log.map((log, i) => (
              <div key={i} className={`flex items-center justify-between px-6 py-4 ${i !== profile.points_log.length - 1 ? "border-b border-[#1a3a6e]" : ""}`}>
                <div>
                  <p className="text-white text-sm capitalize">{log.action.replace(/_/g, " ")}</p>
                  <p className="text-gray-400 text-xs">{log.earned_at}</p>
                </div>
                <span className="text-[#FF6B35] font-semibold text-sm">+{log.points} pts</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function StatCard({ emoji, label, value }) {
  return (
    <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-5">
      <div className="text-2xl mb-2">{emoji}</div>
      <p className="text-gray-400 text-xs mb-1">{label}</p>
      <p className="text-white text-xl font-bold">{value}</p>
    </div>
  );
}
