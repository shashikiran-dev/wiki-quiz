import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
  timeout: 120000, // 2 min timeout — LLM calls can be slow
  headers: { "Content-Type": "application/json" },
});

export const generateQuiz = (url, forceRegenerate = false) =>
  api.post("/api/quiz/generate", { url, force_regenerate: forceRegenerate });

export const getHistory = (skip = 0, limit = 50) =>
  api.get("/api/quiz/history", { params: { skip, limit } });

export const getQuizById = (id) => api.get(`/api/quiz/${id}`);

export const previewUrl = (url) =>
  api.get("/api/quiz/preview", { params: { url } });

export default api;
