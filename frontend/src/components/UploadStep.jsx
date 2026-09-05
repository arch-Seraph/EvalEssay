import { useRef, useState } from "react";

export default function UploadStep({ onOcrComplete, loading, setLoading, error, setError }) {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef(null);

  function handleFile(selected) {
    if (!selected) return;
    setFile(selected);
    setPreviewUrl(URL.createObjectURL(selected));
    setError(null);
  }

  function handleDrop(e) {
    e.preventDefault();
    setDragOver(false);
    const dropped = e.dataTransfer.files?.[0];
    handleFile(dropped);
  }

  function handleRemove(e) {
    e.stopPropagation();
    setFile(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    if (inputRef.current) inputRef.current.value = "";
  }

  async function handleRunOcr() {
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      await onOcrComplete(file);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2>Upload your essay</h2>
      <p className="hint">
        Upload a photo of a handwritten essay, or a printed/scanned page. JPG or PNG.
      </p>

      <div
        className={`dropzone ${dragOver ? "dragover" : ""}`}
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === "Enter" && inputRef.current?.click()}
      >
        <div className="icon">📝</div>
        <p>
          {file ? file.name : "Drag and drop an essay image, or click to browse"}
        </p>
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          hidden
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
      </div>

      {previewUrl && (
        <div className="preview-wrap">
          <img src={previewUrl} alt="Essay preview" className="preview-thumb" />
          <button
            type="button"
            className="btn btn-ghost btn-remove"
            onClick={handleRemove}
          >
            Remove image
          </button>
        </div>
      )}

      {error && <div className="error-box">{error}</div>}

      {loading && (
        <div className="spinner-row">
          <span className="spinner" />
          Running OCR on your essay...
        </div>
      )}

      <div className="btn-row">
        <button
          className="btn btn-primary"
          disabled={!file || loading}
          onClick={handleRunOcr}
        >
          Extract text
        </button>
      </div>
    </div>
  );
}
