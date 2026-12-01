import { useState, useEffect } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import { useSubjects } from "../hooks/useSubjects";

export default function Flashcards() {
  const { user }                      = useAuth();
  const { classes, getSubjects, loading: subjectsLoading } = useSubjects();
  const [classLevel, setClass]        = useState(user?.class_level || "");
  const [subject, setSubject]         = useState("");
  const [chapter, setChapter]         = useState("");
  const [cards, setCards]             = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [flipped, setFlipped]         = useState(false);
  const [mastered, setMastered]       = useState([]);
  const [reviewing, setReviewing]     = useState([]);
  const [sessionDone, setSessionDone] = useState(false);
  const [result, setResult]           = useState(null);
  const [loading, setLoading]         = useState(false);
  const [saving, setSaving]           = useState(false);
  const [error, setError]             = useState("");

  useEffect(() => {
    if (classes.length > 0 && !classLevel) {
      const defaultClass = classes.includes(user?.class_level) ? user.class_level : classes[0];
      setClass(defaultClass);
    }
  }, [classes]);

  useEffect(() => {
    const subs = getSubjects(classLevel);
    if (subs.length > 0 && !subs.includes(subject)) {
      setSubject(subs[0]);
    }
  }, [classLevel, subjectsLoading]);

  const generateCards = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.post("/flashcard/generate", {
        subject,
        class_level: classLevel,
        chapter    : chapter || undefined,
      });
      setCards(res.data.cards);
      setCurrentIndex(0);
      setFlipped(false);
      setMastered([]);
      setReviewing([]);
      setSessionDone(false);
      setResult(null);
    } catch (err) {
      setError("Failed to generate flashcards. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleMastered = () => { setMastered(prev => [...prev, currentIndex]); nextCard(); };
  const handleReview   = () => { setReviewing(prev => [...prev, currentIndex]); nextCard(); };

  const nextCard = () => {
    setFlipped(false);
    if (currentIndex + 1 >= cards.length) setSessionDone(true);
    else setCurrentIndex(prev => prev + 1);
  };

  const saveSession = async () => {
    setSaving(true);
    try {
      const res = await api.post("/flashcard/session", {
        subject,
        class_level   : classLevel,
        chapter       : chapter || null,
        cards_total   : cards.length,
        cards_mastered: mastered.length,
      });
      setResult(res.data);
    } catch (err) {
      setError("Failed to save session.");
    } finally {
      setSaving(false);
    }
  };

  const resetSession = () => {
    setCards([]); setCurrentIndex(0); setFlipped(false);
    setMastered([]); setReviewing([]); setSessionDone(false);
    setResult(null); setError("");
  };

  const currentSubjects = getSubjects(classLevel);

  if (result) {
    return (
      <div className="min-h-screen bg-[#0A1628] flex items-center justify-center px-4">
        <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-10 max-w-md w-full text-center">
          <div className="text-6xl mb-4">{result.percentage >= 80 ? "🌟" : result.percentage >= 50 ? "👍" : "📚"}</div>
          <h2 className="text-3xl font-bold text-white mb-2">{result.percentage}%</h2>
          <p className="text-gray-400 mb-1">{result.cards_mastered} of {result.cards_total} mastered</p>
          <p className="text-[#FF6B35] font-semibold mb-6">{result.message}</p>
          <div className="bg-[#0A1628] rounded-xl p-4 mb-6">
            <p className="text-gray-400 text-sm">Points Earned</p>
            <p className="text-2xl font-bold text-white">+{result.points_earned} pts</p>
          </div>
          <button onClick={resetSession} className="w-full bg-[#FF6B35] hover:bg-[#e55a24] text-white font-semibold py-3 rounded-xl transition-colors">Study More Cards</button>
        </div>
      </div>
    );
  }

  if (sessionDone && cards.length > 0) {
    return (
      <div className="min-h-screen bg-[#0A1628] flex items-center justify-center px-4">
        <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-10 max-w-md w-full text-center">
          <div className="text-5xl mb-4">🃏</div>
          <h2 className="text-2xl font-bold text-white mb-2">Session Complete!</h2>
          <p className="text-gray-400 mb-6">
            <span className="text-green-400 font-semibold">{mastered.length} mastered</span>
            {" · "}
            <span className="text-yellow-400 font-semibold">{reviewing.length} to review</span>
          </p>
          {error && <div className="bg-red-900/30 border border-red-500 text-red-400 rounded-lg p-3 mb-4 text-sm">{error}</div>}
          <button onClick={saveSession} disabled={saving}
            className="w-full bg-[#FF6B35] hover:bg-[#e55a24] disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-colors mb-3">
            {saving ? "Saving..." : "Save Session →"}
          </button>
          <button onClick={resetSession} className="w-full border border-[#1a3a6e] text-gray-400 hover:border-[#FF6B35] py-3 rounded-xl transition-colors">
            Discard & Start Over
          </button>
        </div>
      </div>
    );
  }

  if (cards.length > 0) {
    const card = cards[currentIndex];
    return (
      <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
        <div className="max-w-xl mx-auto">
          <div className="flex items-center justify-between mb-6">
            <h1 className="text-xl font-bold text-white">🃏 {subject} Flashcards</h1>
            <span className="text-gray-400 text-sm">{currentIndex + 1} / {cards.length}</span>
          </div>
          <div className="w-full bg-[#1a3a6e] rounded-full h-1.5 mb-8">
            <div className="bg-[#FF6B35] h-1.5 rounded-full transition-all" style={{ width: `${((currentIndex + 1) / cards.length) * 100}%` }} />
          </div>
          <div onClick={() => setFlipped(!flipped)}
            className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-10 min-h-64 flex flex-col items-center justify-center cursor-pointer hover:border-[#FF6B35] transition-all select-none mb-6">
            <p className="text-xs text-[#FF6B35] uppercase tracking-widest mb-4">{flipped ? "Answer" : "Question — tap to reveal"}</p>
            <p className="text-white text-center text-lg leading-relaxed">{flipped ? card.back : card.front}</p>
          </div>
          {flipped ? (
            <div className="grid grid-cols-2 gap-4">
              <button onClick={handleReview} className="py-4 rounded-xl border border-yellow-600 text-yellow-400 hover:bg-yellow-900/20 font-semibold transition-colors">🔄 Review Again</button>
              <button onClick={handleMastered} className="py-4 rounded-xl bg-green-700 hover:bg-green-600 text-white font-semibold transition-colors">✅ Got It!</button>
            </div>
          ) : (
            <p className="text-center text-gray-500 text-sm">Tap the card to see the answer</p>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
      <div className="max-w-lg mx-auto">
        <h1 className="text-2xl font-bold text-white mb-2">🃏 Flashcards</h1>
        <p className="text-gray-400 text-sm mb-8">Quick revision cards from NCERT</p>
        <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-8 space-y-5">
          {error && <div className="bg-red-900/30 border border-red-500 text-red-400 rounded-lg p-3 text-sm">{error}</div>}

          <div>
            <label className="text-gray-400 text-sm mb-1 block">Class</label>
            <select value={classLevel} onChange={e => setClass(e.target.value)} disabled={subjectsLoading}
              className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] disabled:opacity-50">
              {classes.map(c => <option key={c} value={c}>Class {c}</option>)}
            </select>
          </div>

          <div>
            <label className="text-gray-400 text-sm mb-1 block">Subject</label>
            <select value={subject} onChange={e => setSubject(e.target.value)} disabled={subjectsLoading}
              className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] disabled:opacity-50">
              {currentSubjects.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>

          <div>
            <label className="text-gray-400 text-sm mb-1 block">Chapter (optional)</label>
            <input type="text" value={chapter} onChange={e => setChapter(e.target.value)} placeholder="e.g. 6"
              className="w-full bg-[#0A1628] border border-[#1a3a6e] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#FF6B35] placeholder-gray-500" />
          </div>

          <button onClick={generateCards} disabled={loading || subjectsLoading}
            className="w-full bg-[#FF6B35] hover:bg-[#e55a24] disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-colors mt-2">
            {loading ? "Generating Cards..." : "Start Flashcards →"}
          </button>
        </div>
      </div>
    </div>
  );
}
