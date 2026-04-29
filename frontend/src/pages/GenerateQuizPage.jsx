import { useState, useCallback, useEffect, useRef } from "react";
import { generateQuiz, previewUrl } from "../services/api";
import QuizDisplay from "../components/QuizDisplay";
import toast from "react-hot-toast";

const WIKIPEDIA_PATTERN = /^https?:\/\/([\w-]+\.)?wikipedia\.org\/wiki\/[^:]+$/;

export default function GenerateQuizPage() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [preview, setPreview] = useState(null);
  const [previewing, setPreviewing] = useState(false);

  const previewTimeout = useRef(null);

  // Debounced URL preview (bonus feature)
  useEffect(() => {
    setPreview(null);
    setError("");
    if (previewTimeout.current) clearTimeout(previewTimeout.current);

    if (!url.trim() || !WIKIPEDIA_PATTERN.test(url.trim())) return;

    previewTimeout.current = setTimeout(async () => {
      setPreviewing(true);
      try {
        const res = await previewUrl(url.trim());
        if (res.data.is_valid) {
          setPreview(res.data);
        }
      } catch (_) {
        // Non-fatal — preview is a bonus
      } finally {
        setPreviewing(false);
      }
    }, 800);

    return () => clearTimeout(previewTimeout.current);
  }, [url]);

  const handleGenerate = useCallback(async (forceRegenerate = false) => {
    const trimmed = url.trim();

    if (!trimmed) {
      setError("Please enter a Wikipedia URL.");
      return;
    }

    if (!WIKIPEDIA_PATTERN.test(trimmed)) {
      setError("URL must be a valid Wikipedia article link (e.g. https://en.wikipedia.org/wiki/Alan_Turing)");
      return;
    }

    setError("");
    setLoading(true);
    setResult(null);

    try {
      const res = await generateQuiz(trimmed, forceRegenerate);
      setResult(res.data);
      toast.success(`Quiz generated! ${res.data.quiz.length} questions ready.`);
      // Scroll to results
      setTimeout(() => {
        document.getElementById("quiz-result")?.scrollIntoView({ behavior: "smooth" });
      }, 100);
    } catch (err) {
      const msg = err.response?.data?.detail || "Something went wrong. Please try again.";
      setError(msg);
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }, [url]);

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !loading) handleGenerate(false);
  };

  return (
    <div>
      {/* URL Input Card */}
      <div className="card">
        <div className="card-title">🔗 Wikipedia Article URL</div>
        <div className="url-form">
          <div className="input-row">
            <input
              type="url"
              className={`url-input ${error ? "error" : ""}`}
              placeholder="https://en.wikipedia.org/wiki/Alan_Turing"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={loading}
            />
            <button
              className="btn btn-primary"
              onClick={() => handleGenerate(false)}
              disabled={loading || !url.trim()}
            >
              {loading ? (
                <>
                  <span className="spinner" style={{ width: "1rem", height: "1rem", borderWidth: "2px" }} />
                  Generating...
                </>
              ) : "🚀 Generate Quiz"}
            </button>
          </div>

          {/* URL Preview (bonus) */}
          {previewing && (
            <p style={{ fontSize: "0.85rem", color: "var(--gray-400)" }}>
              🔍 Fetching article preview...
            </p>
          )}
          {preview && !loading && (
            <div className="preview-badge">
              📄 <strong>{preview.title}</strong> — article found
              {result && (
                <button
                  className="btn btn-sm btn-secondary"
                  style={{ marginLeft: "auto" }}
                  onClick={() => handleGenerate(true)}
                >
                  🔄 Re-generate
                </button>
              )}
            </div>
          )}

          {error && (
            <p style={{ color: "var(--danger)", fontSize: "0.875rem" }}>⚠️ {error}</p>
          )}

          <p style={{ fontSize: "0.8rem", color: "var(--gray-400)" }}>
            Tip: Paste any English Wikipedia article URL and hit Enter or click Generate.
          </p>
        </div>
      </div>

      {/* Loading state */}
      {loading && (
        <div className="card">
          <div className="loader-wrap">
            <div className="spinner" />
            <p className="loader-text">Scraping article and generating quiz with AI...</p>
            <p style={{ fontSize: "0.8rem", color: "var(--gray-400)" }}>
              This usually takes 15–30 seconds.
            </p>
          </div>
        </div>
      )}

      {/* Quiz Result */}
      {result && !loading && (
        <div id="quiz-result">
          <QuizDisplay data={result} />
        </div>
      )}

      {/* Empty state */}
      {!result && !loading && (
        <div className="empty-state">
          <div className="icon">📖</div>
          <h3>No quiz yet</h3>
          <p>Paste a Wikipedia URL above and hit Generate to create your quiz.</p>
        </div>
      )}
    </div>
  );
}
