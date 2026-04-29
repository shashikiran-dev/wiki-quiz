import { useEffect, useState } from "react";
import { getQuizById } from "../services/api";
import QuizDisplay from "./QuizDisplay";

export default function DetailsModal({ articleId, onClose }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getQuizById(articleId)
      .then((res) => setData(res.data))
      .catch(() => setError("Failed to load quiz details."))
      .finally(() => setLoading(false));
  }, [articleId]);

  // Close on Escape key
  useEffect(() => {
    const handler = (e) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [onClose]);

  return (
    <div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="modal-box">
        <div className="modal-header">
          <h3>{data ? data.title : "Quiz Details"}</h3>
          <button className="close-btn" onClick={onClose} title="Close">✕</button>
        </div>
        <div className="modal-body">
          {loading && (
            <div className="loader-wrap">
              <div className="spinner" />
              <p className="loader-text">Loading quiz...</p>
            </div>
          )}
          {error && <p style={{ color: "var(--danger)", textAlign: "center" }}>{error}</p>}
          {data && <QuizDisplay data={data} />}
        </div>
      </div>
    </div>
  );
}
