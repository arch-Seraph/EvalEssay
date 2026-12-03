import { useEffect, useState } from "react";
import Stepper from "./components/Stepper.jsx";
import UploadStep from "./components/UploadStep.jsx";
import VerifyStep from "./components/VerifyStep.jsx";
import ResultsDashboard from "./components/ResultsDashboard.jsx";
import {
  runOcr,
  evaluateEssay,
  downloadReport,
  extractErrorMessage,
  wakeServices,
} from "./api.js";

const STAGE = {
  UPLOAD: 1,
  VERIFY: 3,
  RESULTS: 5,
};

export default function App() {
  const [stage, setStage] = useState(STAGE.UPLOAD);
  const [essayText, setEssayText] = useState("");
  const [scores, setScores] = useState(null);
  const [feedback, setFeedback] = useState(null);
  const [loading, setLoading] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    wakeServices();
  }, []);

  async function handleOcrComplete(file) {
    try {
      const text = await runOcr(file);
      setEssayText(text);
      setStage(STAGE.VERIFY);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleEvaluate() {
    setLoading(true);
    setError(null);
    try {
      const { scores, feedback } = await evaluateEssay(essayText);
      setScores(scores);
      setFeedback(feedback);
      setStage(STAGE.RESULTS);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function handleDownloadReport() {
    setDownloading(true);
    try {
      await downloadReport(essayText, scores, feedback);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setDownloading(false);
    }
  }

  function handleStartOver() {
    setEssayText("");
    setScores(null);
    setFeedback(null);
    setError(null);
    setStage(STAGE.UPLOAD);
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <p className="eyebrow">Github: arch-Seraph</p>
        <h1 className="app-title">ScoreCraft</h1>
        <p className="app-subtitle">
          Upload a handwritten or printed essay, verify the extracted text, and get a
          ML-predicted score alongside detailed LLM feedback and a downloadable PDF report.
        </p>
      </header>

      <Stepper currentStep={stage} />

      {stage === STAGE.UPLOAD && (
        <UploadStep
          onOcrComplete={handleOcrComplete}
          loading={loading}
          setLoading={setLoading}
          error={error}
          setError={setError}
        />
      )}

      {stage === STAGE.VERIFY && (
        <VerifyStep
          text={essayText}
          setText={setEssayText}
          onConfirm={handleEvaluate}
          onBack={() => setStage(STAGE.UPLOAD)}
          loading={loading}
          error={error}
        />
      )}

      {stage === STAGE.RESULTS && scores && feedback && (
        <ResultsDashboard
          scores={scores}
          feedback={feedback}
          onDownloadReport={handleDownloadReport}
          onStartOver={handleStartOver}
          downloading={downloading}
        />
      )}
    </div>
  );
}
