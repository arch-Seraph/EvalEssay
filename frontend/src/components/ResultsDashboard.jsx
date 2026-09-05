const SUBSCORES = [
  { key: "grammar_score", label: "Grammar" },
  { key: "vocabulary_score", label: "Vocabulary" },
  { key: "structure_score", label: "Structure" },
  { key: "readability_score", label: "Readability" },
];

function scoreLevel(value) {
  if (value >= 7) return "good";
  if (value >= 4) return "mid";
  return "low";
}

export default function ResultsDashboard({
  scores,
  feedback,
  onDownloadReport,
  onStartOver,
  downloading,
}) {
  return (
    <div className="card">
      <h2>Evaluation results</h2>
      <p className="hint">Scores and feedback generated from your essay.</p>

      <div className="score-hero">
        <div className={`score-circle score-${scoreLevel(scores.overall_score)}`}>
          <span className="value">{scores.overall_score}</span>
          <span className="out-of">/ 10 overall</span>
        </div>
        <div className="score-summary">
          <p>{feedback.summary}</p>
        </div>
      </div>

      <div className="subscore-grid">
        {SUBSCORES.map((s) => (
          <div className={`subscore subscore-${scoreLevel(scores[s.key])}`} key={s.key}>
            <div className="label">{s.label}</div>
            <div className="val">{scores[s.key]}</div>
          </div>
        ))}
      </div>

      <div className="feedback-section">
        {feedback.strengths?.length > 0 && (
          <>
            <h3>Strengths</h3>
            <ul>
              {feedback.strengths.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </>
        )}

        {feedback.improvements?.length > 0 && (
          <>
            <h3>Areas for improvement</h3>
            <ul>
              {feedback.improvements.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </>
        )}

        {feedback.grammar_notes && (
          <>
            <h3>Grammar notes</h3>
            <p>{feedback.grammar_notes}</p>
          </>
        )}

        {feedback.vocabulary_notes && (
          <>
            <h3>Vocabulary notes</h3>
            <p>{feedback.vocabulary_notes}</p>
          </>
        )}

        {feedback.structure_notes && (
          <>
            <h3>Structure notes</h3>
            <p>{feedback.structure_notes}</p>
          </>
        )}

        {feedback.actionable_tip && (
          <div className="tip-box">
            <strong>Try this next: </strong>
            {feedback.actionable_tip}
          </div>
        )}
      </div>

      <div className="btn-row">
        <button className="btn btn-ghost" onClick={onStartOver}>
          Evaluate another essay
        </button>
        <button
          className="btn btn-primary"
          onClick={onDownloadReport}
          disabled={downloading}
        >
          {downloading ? "Preparing PDF..." : "Download PDF report"}
        </button>
      </div>
    </div>
  );
}
