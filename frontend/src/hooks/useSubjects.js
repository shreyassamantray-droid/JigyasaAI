import { useState, useEffect } from "react";
import api from "../api/axios";

/**
 * Fetches available subjects and class levels from ChromaDB.
 * Returns { subjects, classes, loading }
 * 
 * subjects = { "10": ["Mathematics", "Science"], "12": ["Physics", ...] }
 * classes  = ["10", "12"]
 */
export function useSubjects() {
  const [subjects, setSubjects] = useState({});
  const [loading, setLoading]   = useState(true);

  useEffect(() => {
    api.get("/doubt/subjects")
      .then(res => setSubjects(res.data.subjects || {}))
      .catch(() => setSubjects({}))
      .finally(() => setLoading(false));
  }, []);

  const classes = Object.keys(subjects).sort((a, b) => parseInt(a) - parseInt(b));

  const getSubjects = (classLevel) => subjects[classLevel] || [];

  return { subjects, classes, getSubjects, loading };
}
