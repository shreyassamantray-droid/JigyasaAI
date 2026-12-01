import { useState, useRef, useEffect } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import { useSubjects } from "../hooks/useSubjects";

function cleanResponse(text) {
  let cleaned = text;
  if (text.includes("<think>") && !text.includes("</think>")) {
    cleaned = text.replace(/<think>/gi, "");
  } else {
    cleaned = text.replace(/<think>[\s\S]*?<\/think>/gi, "");
  }
  return cleaned
    .replace(/\*\*(.*?)\*\*/g, "$1")
    .replace(/\*(.*?)\*/g, "$1")
    .replace(/#{1,6}\s/g, "")
    .trim();
}

export default function DoubtSolver() {
  const { user }                = useAuth();
  const { classes, getSubjects, loading: subjectsLoading } = useSubjects();
  const [messages, setMessages] = useState([
    { role: "ai", text: "नमस्ते! 👋 Ask me anything from your NCERT textbooks. Select your subject and class, then type your doubt below!" }
  ]);
  const [input, setInput]       = useState("");
  const [classLevel, setClass]  = useState(user?.class_level || "");
  const [subject, setSubject]   = useState("");
  const [source, setSource]     = useState("ncert");
  const [loading, setLoading]   = useState(false);
  const bottomRef               = useRef(null);

  // Set defaults once subjects load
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

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const question = input.trim();
    setInput("");
    setMessages(prev => [...prev, { role: "user", text: question }]);
    setLoading(true);

    try {
      const res = await api.post("/doubt/ask", {
        question,
        source,
        subject,
        class_level: classLevel,
      });
      console.log("Raw response:", res.data.answer);
      const cleaned = cleanResponse(res.data.answer);
      console.log("Cleaned:", cleaned);
      setMessages(prev => [...prev, { role: "ai", text: cleaned }]);
    } catch (err) {
      setMessages(prev => [...prev, {
        role : "ai",
        text : "Sorry, I couldn't process that. Please try again! 🙏",
        error: true
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const currentSubjects = getSubjects(classLevel);

  return (
    <div className="min-h-screen bg-[#0A1628] flex flex-col">
      <div className="px-6 py-6 border-b border-[#1a3a6e]">
        <h1 className="text-2xl font-bold text-white">🤔 Ask a Doubt</h1>
        <p className="text-gray-400 text-sm mt-1">Powered by NCERT content</p>

        <div className="flex flex-wrap gap-3 mt-4">
          <select
            value={classLevel}
            onChange={e => setClass(e.target.value)}
            disabled={subjectsLoading}
            className="bg-[#0F2040] border border-[#1a3a6e] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-[#FF6B35] disabled:opacity-50"
          >
            {classes.map(c => <option key={c} value={c}>Class {c}</option>)}
          </select>

          <select
            value={subject}
            onChange={e => setSubject(e.target.value)}
            disabled={subjectsLoading}
            className="bg-[#0F2040] border border-[#1a3a6e] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-[#FF6B35] disabled:opacity-50"
          >
            {currentSubjects.map(s => <option key={s} value={s}>{s}</option>)}
          </select>

          <div className="flex bg-[#0F2040] border border-[#1a3a6e] rounded-lg overflow-hidden">
            <button
              onClick={() => setSource("ncert")}
              className={`px-4 py-2 text-sm font-medium transition-colors ${
                source === "ncert" ? "bg-[#FF6B35] text-white" : "text-gray-400 hover:text-white"
              }`}
            >
              NCERT
            </button>
            <button
              onClick={() => setSource("upload")}
              className={`px-4 py-2 text-sm font-medium transition-colors ${
                source === "upload" ? "bg-[#FF6B35] text-white" : "text-gray-400 hover:text-white"
              }`}
            >
              My Uploads
            </button>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-4">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
            {msg.role === "ai" && (
              <div className="w-8 h-8 rounded-full bg-[#FF6B35] flex items-center justify-center text-sm mr-3 mt-1 flex-shrink-0">
                🤖
              </div>
            )}
            <div className={`max-w-2xl rounded-2xl px-5 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
              msg.role === "user"
                ? "bg-[#FF6B35] text-white rounded-tr-sm"
                : msg.error
                ? "bg-red-900/30 border border-red-500 text-red-300 rounded-tl-sm"
                : "bg-[#0F2040] border border-[#1a3a6e] text-gray-200 rounded-tl-sm"
            }`}>
              {msg.text}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="w-8 h-8 rounded-full bg-[#FF6B35] flex items-center justify-center text-sm mr-3 mt-1">🤖</div>
            <div className="bg-[#0F2040] border border-[#1a3a6e] rounded-2xl rounded-tl-sm px-5 py-4">
              <div className="flex gap-1 items-center">
                <span className="w-2 h-2 bg-[#FF6B35] rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                <span className="w-2 h-2 bg-[#FF6B35] rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                <span className="w-2 h-2 bg-[#FF6B35] rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="px-6 py-4 border-t border-[#1a3a6e] bg-[#0F2040]">
        <div className="flex gap-3 items-end">
          <textarea
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type your doubt here... (Enter to send)"
            rows={1}
            className="flex-1 bg-[#0A1628] border border-[#1a3a6e] rounded-xl px-4 py-3 text-white text-sm focus:outline-none focus:border-[#FF6B35] resize-none transition-colors placeholder-gray-500"
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            className="bg-[#FF6B35] hover:bg-[#e55a24] disabled:opacity-40 text-white rounded-xl px-5 py-3 font-semibold text-sm transition-colors flex-shrink-0"
          >
            Send →
          </button>
        </div>
        <p className="text-gray-500 text-xs mt-2">Enter to send • Shift+Enter for new line • +5 points per question</p>
      </div>
    </div>
  );
}
