function countStats(text) {
  const trimmed = text.trim();
  const words = trimmed ? trimmed.split(/\s+/).length : 0;
  const chars = text.length;
  return { words, chars };
}

export default function VerifyStep({ text, setText, onConfirm, onBack, loading, error }) {
  const { words, chars } = countStats(text);

  return (
    <div className="card">
      <h2>Verify extracted text</h2>
      <p className="hint">
        OCR extracted the text below. Fix any recognition errors before evaluation.
      </p>

      <textarea
        className="essay-text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        spellCheck={true}
      />

      <div className="text-stats">
        {words} {words === 1 ? "word" : "words"} · {chars} {chars === 1 ? "character" : "characters"}
      </div>

      {error && <div className="error-box">{error}</div>}

      {loading && (
        <div className="spinner-row">
          <span className="spinner" />
          Scoring essay and generating feedback...
        </div>
      )}

      <div className="btn-row">
        <button className="btn btn-ghost" onClick={onBack} disabled={loading}>
          Back
        </button>
        <button
          className="btn btn-primary"
          onClick={onConfirm}
          disabled={loading || !text.trim()}
        >
          Evaluate essay
        </button>
      </div>
    </div>
  );
}
