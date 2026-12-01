import { useState, useEffect } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import { useSubjects } from "../hooks/useSubjects";

export default function PracticePapers() {
  const { user }                    = useAuth();
  const { classes, getSubjects, loading: subjectsLoading } = useSubjects();
  const [classLevel, setClass]      = useState(user?.class_level || "");
  const [subject, setSubject]       = useState("");
  const [chapter, setChapter]       = useState("");
  const [paper, setPaper]           = useState(null);
  const [answerKey, setAnswerKey]   = useState(null);
  const [showKey, setShowKey]       = useState(false);
  const [loading, setLoading]       = useState(false);
  const [error, setError]           = useState("");
  const [pointsEarned, setPoints]   = useState(0);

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

  const generatePaper = async () => {
    setLoading(true);
    setError("");
    setPaper(null);
    setAnswerKey(null);
    setShowKey(false);
    try {
      const res = await api.post("/paper/generate", {
        subject,
        class_level: classLevel,
        chapter    : chapter || undefined,
      });
      setPaper(res.data.paper);
      setAnswerKey(res.data.answer_key);
      setPoints(res.data.points_earned);
    } catch (err) {
      setError("Failed to generate paper. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const resetPaper = () => { setPaper(null); setAnswerKey(null); setShowKey(false); setError(""); };

  const currentSubjects = getSubjects(classLevel);

  if (paper) {
    return (
      <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
        <div className="max-w-3xl mx-auto">
          <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-6 mb-6">
            <div className="flex items-start justify-between flex-wrap gap-4">
              <div>
                <h1 className="text-2xl font-bold text-white">{paper.title}</h1>
                <div className="flex gap-4 mt-2 text-sm text-gray-400">
                  <span>⏱ {paper.time_allowed}</span>
                  <span>📝 {paper.total_marks} marks</span>
                  <span className="text-[#FF6B35]">+{pointsEarned} pts earned</span>
                </div>
              </div>
              <div className="flex gap-3">
                <button onClick={() => setShowKey(!showKey)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium border transition-colors ${showKey ? "bg-[#FF6B35] border-[#FF6B35] text-white" : "border-[#1a3a6e] text-gray-400 hover:border-[#FF6B35]"}`}>
                  {showKey ? "Hide Answer Key" : "Show Answer Key"}
                </button>
                <button onClick={resetPaper} className="px-4 py-2 rounded-lg text-sm font-medium border border-[#1a3a6e] text-gray-400 hover:border-[#FF6B35] transition-colors">New Paper</button>
              </div>
            </div>
          </div>

          {paper.sections?.map((section, si) => (
            <div key={si} className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-6 mb-4">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-bold text-white">{section.name}</h2>
                <span className="text-sm text-gray-400">{section.marks_each} mark{section.marks_each > 1 ? "s" : ""} each · {section.type}</span>
              </div>
              <div className="space-y-6">
                {section.questions?.map((q, qi) => (
                  <div key={qi} className="border-b border-[#1a3a6e] pb-5 last:border-0 last:pb-0">
                    <p className="text-white mb-3"><span className="text-[#FF6B35] font-semibold mr-2">{q.q_no}.</span>{q.question}</p>
                    {q.options && (
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 ml-4">
                        {Object.entries(q.options).map(([key, val]) => (
                          <div key={key} className={`px-3 py-2 rounded-lg text-sm border transition-colors ${
                            showKey && answerKey[`${section.name}_Q${q.q_no}`] === key
                              ? "border-green-600 bg-green-900/20 text-green-300"
                              : "border-[#1a3a6e] text-gray-300"
                          }`}>
                            <span className="font-semibold mr-2">{key}.</span>{val}
                          </div>
                        ))}
                      </div>
                    )}
                    {showKey && !q.options && answerKey[`${section.name}_Q${q.q_no}`] && (
                      <div className="ml-4 mt-2 bg-green-900/20 border border-green-700 rounded-lg px-4 py-3 text-sm text-green-300">
                        <span className="font-semibold">Answer: </span>{answerKey[`${section.name}_Q${q.q_no}`]}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
      <div className="max-w-lg mx-auto">
        <h1 className="text-2xl font-bold text-white mb-2">📝 Practice Papers</h1>
        <p className="text-gray-400 text-sm mb-8">CBSE pattern papers generated from NCERT</p>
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

          <div className="bg-[#0A1628] border border-[#1a3a6e] rounded-xl p-4 text-sm text-gray-400">
            💡 Classes 10 & 12 follow official CBSE paper patterns. Other classes get AI-generated papers.
          </div>

          <button onClick={generatePaper} disabled={loading || subjectsLoading}
            className="w-full bg-[#FF6B35] hover:bg-[#e55a24] disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-colors mt-2">
            {loading ? "Generating Paper..." : "Generate Paper →"}
          </button>
        </div>
      </div>
    </div>
  );
}
