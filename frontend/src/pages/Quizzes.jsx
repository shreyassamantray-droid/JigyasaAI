import { useState, useEffect } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import { useSubjects } from "../hooks/useSubjects";

export default function Quizzes() {
  const { user }                    = useAuth();
  const { classes, getSubjects, loading: subjectsLoading } = useSubjects();
  const [classLevel, setClass]      = useState(user?.class_level || "");
  const [subject, setSubject]       = useState("");
  const [chapter, setChapter]       = useState("");
  const [numQuestions, setNum]      = useState(5);
  const [quiz, setQuiz]             = useState(null);
  const [answers, setAnswers]       = useState({});
  const [_answers, set_Answers]     = useState(null);
  const [result, setResult]         = useState(null);
  const [loading, setLoading]       = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError]           = useState("");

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

  const generateQuiz = async () => {
    setLoading(true);
    setError("");
    setQuiz(null);
    setResult(null);
    setAnswers({});

    try {
      const res = await api.post("/quizzes/generate", {
        subject,
        class_level  : classLevel,
        chapter      : chapter || undefined,
        num_questions: numQuestions
      });
      setQuiz(res.data.questions);
      set_Answers(res.data._answers);
    } catch (err) {
      setError("Failed to generate quiz. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const submitQuiz = async () => {
    if (Object.keys(answers).length < quiz.length) {
      setError("Please answer all questions before submitting.");
      return;
    }
    setSubmitting(true);
    setError("");

    try {
      const convertedAnswers = {};
      Object.entries(answers).forEach(([key, val]) => {
        convertedAnswers[String(parseInt(key) + 1)] = val;
      });
      const res = await api.post("/quizzes/submit", { answers: convertedAnswers, _answers });
      setResult(res.data);
      setQuiz(null);
    } catch (err) {
      console.log("Submit error:", err.response?.data);
      setError("Failed to submit quiz. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const resetQuiz = () => {
    setQuiz(null);
    setResult(null);
    setAnswers({});
    set_Answers(null);
    setError("");
  };

  const currentSubjects = getSubjects(classLevel);

  // ── Result Screen ──
  if (result) {
    return (
      <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
        <div className="max-w-2xl mx-auto">
          <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-10 text-center mb-8">
            <div className="text-6xl mb-4">
              {result.percentage >= 80 ? "🏆" : result.percentage >= 50 ? "👍" : "📚"}
            </div>
            <h2 className="text-3xl font-bold text-white mb-2">{result.percentage}%</h2>
            <p className="text-gray-400 mb-1">{result.score} out of {result.total} correct</p>
            <p className="text-[#FF6B35] font-semibold mb-6">{result.message}</p>
            <div className="bg-[#0A1628] rounded-xl p-4 mb-6">
              <p className="text-gray-400 text-sm">Points Earned</p>
              <p className="text-2xl font-bold text-white">+{result.points_earned} pts</p>
            </div>
            <button onClick={resetQuiz} className="w-full bg-[#FF6B35] hover:bg-[#e55a24] text-white font-semibold py-3 rounded-xl transition-colors">
              Try Another Quiz
            </button>
          </div>

          <h2 className="text-lg font-semibold text-white mb-4">Answer Review</h2>
          <div className="space-y-4">
            {result.results?.map((q, i) => (
              <div key={i} className={`bg-[#0F2040] border rounded-2xl p-6 ${q.is_correct ? "border-green-700" : "border-red-800"}`}>
                <div className="flex items-start gap-3 mb-3">
                  <span className="text-lg">{q.is_correct ? "✅" : "❌"}</span>
                  <p className="text-white font-medium">Q{i + 1}. {q.question}</p>
                </div>
                <div className="ml-8 space-y-1 text-sm">
                  <p className="text-gray-400">Your answer: <span className={q.is_correct ? "text-green-400" : "text-red-400"}>{q.your_answer || "Not answered"}</span></p>
                  {!q.is_correct && <p className="text-gray-400">Correct answer: <span className="text-green-400">{q.correct_answer}</span></p>}
                  {q.explanation && <p className="text-gray-500 mt-2 italic">{q.explanation}</p>}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  // ── Quiz Screen ──
  if (quiz) {
    return (
      <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
        <div className="max-w-2xl mx-auto">
          <div className="flex items-center justify-between mb-6">
            <h1 className="text-2xl font-bold text-white">🧠 {subject} Quiz</h1>
            <span className="text-gray-400 text-sm">{Object.keys(answers).length}/{quiz.length} answered</span>
          </div>
          {error && <div className="bg-red-900/30 border border-red-500 text-red-400 rounded-lg p-3 mb-4 text-sm">{error}</div>}
          <div className="space-y-6">
            {quiz.map((q, i) => (
              <div key={i} className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl p-6">
                <p className="text-white font-medium mb-4"><span className="text-[#FF6B35] mr-2">Q{i + 1}.</span>{q.question}</p>
                <div className="space-y-2">
                  {Object.entries(q.options).map(([key, val]) => (
                    <button
                      key={key}
                      onClick={() => setAnswers(prev => ({ ...prev, [i]: key }))}
                      className={`w-full text-left px-4 py-3 rounded-xl text-sm transition-colors border ${
                        answers[i] === key
                          ? "bg-[#FF6B35] border-[#FF6B35] text-white"
                          : "bg-[#0A1628] border-[#1a3a6e] text-gray-300 hover:border-[#FF6B35]"
                      }`}
                    >
                      <span className="font-semibold mr-2">{key}.</span>{val}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
          <div className="flex gap-3 mt-8">
            <button onClick={resetQuiz} className="px-6 py-3 border border-[#1a3a6e] text-gray-400 rounded-xl hover:border-[#FF6B35] transition-colors">Cancel</button>
            <button onClick={submitQuiz} disabled={submitting} className="flex-1 bg-[#FF6B35] hover:bg-[#e55a24] disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-colors">
              {submitting ? "Submitting..." : "Submit Quiz →"}
            </button>
          </div>
        </div>
      </div>
    );
  }

  // ── Setup Screen ──
  return (
    <div className="min-h-screen bg-[#0A1628] px-4 py-8 md:px-10">
      <div className="max-w-lg mx-auto">
        <h1 className="text-2xl font-bold text-white mb-2">🧠 Take a Quiz</h1>
        <p className="text-gray-400 text-sm mb-8">Test your NCERT knowledge</p>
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

          <div>
            <label className="text-gray-400 text-sm mb-1 block">Number of Questions</label>
            <div className="flex gap-2">
              {[5, 10, 15].map(n => (
                <button key={n} onClick={() => setNum(n)}
                  className={`flex-1 py-3 rounded-xl text-sm font-semibold transition-colors border ${
                    numQuestions === n ? "bg-[#FF6B35] border-[#FF6B35] text-white" : "bg-[#0A1628] border-[#1a3a6e] text-gray-400 hover:border-[#FF6B35]"
                  }`}>
                  {n} Qs
                </button>
              ))}
            </div>
          </div>

          <button onClick={generateQuiz} disabled={loading || subjectsLoading}
            className="w-full bg-[#FF6B35] hover:bg-[#e55a24] disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-colors mt-2">
            {loading ? "Generating Quiz..." : "Start Quiz →"}
          </button>
        </div>
      </div>
    </div>
  );
}
