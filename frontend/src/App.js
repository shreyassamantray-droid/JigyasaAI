import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import Navbar from "./components/Navbar";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Dashboard from "./pages/Dashboard";
import DoubtSolver from "./pages/DoubtSolver";
import Quizzes from "./pages/Quizzes";
import Flashcards from "./pages/Flashcards";
import PracticePapers from "./pages/PracticePapers";

function ProtectedRoute({ children }) {
  const { token } = useAuth();
  return token ? children : <Navigate to="/login" />;
}

function AppRoutes() {
  const { token } = useAuth();
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login"  element={token ? <Navigate to="/dashboard" /> : <Login />} />
        <Route path="/signup" element={token ? <Navigate to="/dashboard" /> : <Signup />} />
        <Route path="/*" element={
          <ProtectedRoute>
            <Navbar />
            <Routes>
              <Route path="/dashboard"       element={<Dashboard />} />
              <Route path="/doubt-solver"    element={<DoubtSolver />} />
              <Route path="/quizzes"         element={<Quizzes />} />
              <Route path="/flashcards"      element={<Flashcards />} />
              <Route path="/practice-papers" element={<PracticePapers />} />
            </Routes>
          </ProtectedRoute>
        } />
        <Route path="/" element={<Navigate to={token ? "/dashboard" : "/login"} />} />
      </Routes>
    </BrowserRouter>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  );
}
