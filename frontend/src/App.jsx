import { useState } from "react";
import { Toaster } from "react-hot-toast";
import GenerateQuizPage from "./pages/GenerateQuizPage";
import HistoryPage from "./pages/HistoryPage";
import "./index.css";

export default function App() {
  const [activeTab, setActiveTab] = useState("generate");

  return (
    <>
      <Toaster
        position="top-right"
        toastOptions={{ duration: 4000, style: { fontSize: "0.9rem" } }}
      />

      <header className="app-header">
        <div className="header-inner">
          <div className="logo">
            🧠 WikiQuiz
          </div>
          <nav className="tabs">
            <button
              className={`tab-btn ${activeTab === "generate" ? "active" : ""}`}
              onClick={() => setActiveTab("generate")}
            >
              ✨ Generate Quiz
            </button>
            <button
              className={`tab-btn ${activeTab === "history" ? "active" : ""}`}
              onClick={() => setActiveTab("history")}
            >
              🕒 Past Quizzes
            </button>
          </nav>
        </div>
      </header>

      <main className="main-content">
        {activeTab === "generate" && <GenerateQuizPage />}
        {activeTab === "history" && <HistoryPage />}
      </main>
    </>
  );
}
