import { useState } from "react";

const OPTION_LABELS = ["A", "B", "C", "D"];

function DifficultyBadge({ level }) {
  return <span className={`badge badge-${level}`}>{level}</span>;
}

function QuestionCard({ q, index, takeQuizMode }) {
  const [selected, setSelected] = useState(null);
  const [revealed, setRevealed] = useState(false);

  const handleSelect = (opt) => {
    if (!takeQuizMode || revealed) return;
    setSelected(opt);
    setRevealed(true);
  };

  const getOptionClass = (opt) => {
    if (!takeQuizMode) return "option-btn";
    if (!revealed) return selected === opt ? "option-btn selected" : "option-btn";
    if (opt === q.answer) return "option-btn correct";
    if (opt === selected && opt !== q.answer) return "option-btn wrong";
    return "option-btn";
  };

  return (
    <div className="question-card">
      <div className="question-header">
        <div className="question-num">{index + 1}</div>
        <div style={{ flex: 1 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "0.5rem" }}>
            <span className="question-text">{q.question}</span>
            <DifficultyBadge level={q.difficulty} />
          </div>
        </div>
      </div>

      <div className="options-grid">
        {q.options.map((opt, i) => (
          <button
            key={i}
            className={getOptionClass(opt)}
            onClick={() => handleSelect(opt)}
            disabled={takeQuizMode && revealed}
          >
            <span className="option-label">{OPTION_LABELS[i]}</span>
            {opt}
            {!takeQuizMode && opt === q.answer && (
              <span style={{ marginLeft: "auto", fontSize: "0.85rem" }}>✓</span>
            )}
          </button>
        ))}
      </div>

      {/* Show explanation: always in study mode, after answering in quiz mode */}
      {(!takeQuizMode || revealed) && q.explanation && (
        <div className="explanation">
          💡 {q.explanation}
          {takeQuizMode && revealed && (
            <span style={{ marginLeft: "0.5rem", fontWeight: 600 }}>
              {selected === q.answer ? " — Correct! ✅" : ` — Correct answer: ${q.answer}`}
            </span>
          )}
        </div>
      )}
    </div>
  );
}

export default function QuizDisplay({ data, compact = false }) {
  const [takeQuizMode, setTakeQuizMode] = useState(false);

  if (!data) return null;

  const { title, summary, sections, key_entities, related_topics, quiz, url, created_at } = data;

  return (
    <div>
      {/* Article hero */}
      {!compact && (
        <div className="article-hero">
          <h2>{title}</h2>
          {summary && <p>{summary}</p>}
          <div className="quiz-meta">
            <span className="badge badge-white">📝 {quiz.length} Questions</span>
            {sections?.length > 0 && (
              <span className="badge badge-white">📚 {sections.length} Sections</span>
            )}
            <span className="badge badge-white">
              🔗 <a href={url} target="_blank" rel="noreferrer" style={{ color: "inherit" }}>
                Wikipedia
              </a>
            </span>
          </div>
        </div>
      )}

      {/* Sections */}
      {!compact && sections?.length > 0 && (
        <div className="card">
          <div className="card-title">📑 Article Sections</div>
          <div className="sections-list">
            {sections.map((s, i) => <span key={i} className="section-pill">{s}</span>)}
          </div>
        </div>
      )}

      {/* Key entities */}
      {!compact && key_entities && (
        <div className="card">
          <div className="card-title">🏷 Key Entities</div>
          <div className="entities-grid">
            {["people", "organizations", "locations"].map((type) => (
              key_entities[type]?.length > 0 && (
                <div className="entity-group" key={type}>
                  <h4>{type}</h4>
                  {key_entities[type].map((e, i) => (
                    <span key={i} className="entity-tag">{e}</span>
                  ))}
                </div>
              )
            ))}
          </div>
        </div>
      )}

      {/* Quiz questions */}
      <div className="quiz-toolbar">
        <div className="card-title" style={{ margin: 0 }}>
          🧠 Quiz — {quiz.length} Questions
        </div>
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <button
            className={`btn btn-sm ${!takeQuizMode ? "btn-primary" : "btn-secondary"}`}
            onClick={() => setTakeQuizMode(false)}
          >
            📖 Study Mode
          </button>
          <button
            className={`btn btn-sm ${takeQuizMode ? "btn-primary" : "btn-secondary"}`}
            onClick={() => setTakeQuizMode(true)}
          >
            ✏️ Take Quiz
          </button>
        </div>
      </div>

      {takeQuizMode && (
        <div className="score-bar">
          🎯 Quiz Mode — Select an answer to reveal explanation
        </div>
      )}

      {quiz.map((q, i) => (
        <QuestionCard
          key={q.id || i}
          q={q}
          index={i}
          takeQuizMode={takeQuizMode}
        />
      ))}

      {/* Related topics */}
      {related_topics?.length > 0 && (
        <div className="card">
          <div className="card-title">🔍 Related Topics for Further Reading</div>
          <div className="topics-list">
            {related_topics.map((t, i) => (
              <a
                key={i}
                className="topic-tag"
                href={`https://en.wikipedia.org/wiki/${encodeURIComponent(t.replace(/ /g, "_"))}`}
                target="_blank"
                rel="noreferrer"
              >
                {t}
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
