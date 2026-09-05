const STEPS = [
  { n: 1, label: "Upload" },
  { n: 2, label: "OCR" },
  { n: 3, label: "Verify" },
  { n: 4, label: "Evaluating" },
  { n: 5, label: "Score" },
  { n: 6, label: "Feedback" },
  { n: 7, label: "Report" },
];

const RESULTS_GROUP_START = 5;

export default function Stepper({ currentStep }) {
  const inResultsGroup = currentStep === RESULTS_GROUP_START;

  return (
    <nav className="stepper" aria-label="Evaluation progress">
      {STEPS.map((step) => {
        const isActive = inResultsGroup
          ? step.n >= RESULTS_GROUP_START
          : step.n === currentStep;
        const isDone = inResultsGroup
          ? step.n < RESULTS_GROUP_START
          : step.n < currentStep;

        return (
          <div
            key={step.n}
            className={`step-tab ${isActive ? "active" : ""} ${isDone ? "done" : ""}`}
            aria-current={isActive ? "step" : undefined}
          >
            <span className="num">{String(step.n).padStart(2, "0")}</span>
            <span className="label">{step.label}</span>
          </div>
        );
      })}
    </nav>
  );
}