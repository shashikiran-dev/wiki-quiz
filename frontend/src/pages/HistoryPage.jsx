import { useState, useEffect, useCallback } from "react";
import { getHistory } from "../services/api";
import DetailsModal from "../components/DetailsModal";

function formatDate(isoStr) {
  return new Date(isoStr).toLocaleString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit",
  });
}

export default function HistoryPage() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedId, setSelectedId] = useState(null);

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const res = await getHistory();
      setHistory(res.data.items || []);
    } catch (_) {
      setError("Failed to load quiz history. Make sure the backend is running.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchHistory(); }, [fetchHistory]);

  return (
    <div>
      <div className="card">
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "1rem" }}>
          <div className="card-title" style={{ margin: 0 }}>
            🕒 Quiz History — {history.length} articles processed
          </div>
          <button className="btn btn-sm btn-secondary" onClick={fetchHistory} disabled={loading}>
            🔄 Refresh
          </button>
        </div>

        {loading && (
          <div className="loader-wrap">
            <div className="spinner" />
            <p className="loader-text">Loading history...</p>
          </div>
        )}

        {error && (
          <p style={{ color: "var(--danger)", textAlign: "center", padding: "2rem" }}>
            ⚠️ {error}
          </p>
        )}

        {!loading && !error && history.length === 0 && (
          <div className="empty-state">
            <div className="icon">📭</div>
            <h3>No quizzes yet</h3>
            <p>Generate your first quiz in Tab 1!</p>
          </div>
        )}

        {!loading && history.length > 0 && (
          <div className="history-table-wrap">
            <table className="history-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Title</th>
                  <th>URL</th>
                  <th>Questions</th>
                  <th>Generated</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item, idx) => (
                  <tr key={item.id}>
                    <td style={{ color: "var(--gray-400)", fontWeight: 600 }}>{idx + 1}</td>
                    <td style={{ fontWeight: 600, maxWidth: 220 }}>{item.title}</td>
                    <td>
                      <a
                        href={item.url}
                        target="_blank"
                        rel="noreferrer"
                        className="url-cell"
                        style={{ display: "block" }}
                        title={item.url}
                      >
                        {item.url}
                      </a>
                    </td>
                    <td>
                      <span className="badge badge-medium">{item.quiz?.length ?? 0} Qs</span>
                    </td>
                    <td style={{ color: "var(--gray-400)", fontSize: "0.85rem", whiteSpace: "nowrap" }}>
                      {formatDate(item.created_at)}
                    </td>
                    <td>
                      <button
                        className="btn btn-sm btn-primary"
                        onClick={() => setSelectedId(item.id)}
                      >
                        Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Details modal */}
      {selectedId !== null && (
        <DetailsModal
          articleId={selectedId}
          onClose={() => setSelectedId(null)}
        />
      )}
    </div>
  );
}
