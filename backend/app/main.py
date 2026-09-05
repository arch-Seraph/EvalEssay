import logging
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from app.config import settings
from app.feedback import generate_feedback
from app.preprocess import clean_text
from app.report import build_report_pdf
from app.scoring import score_essay

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI-Powered Essay Evaluator - Backend", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EvaluateRequest(BaseModel):
    text: str


class ReportRequest(BaseModel):
    text: str
    scores: dict
    feedback: dict


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/evaluate")
def evaluate_endpoint(payload: EvaluateRequest):
    """
    Steps 4-6: Cleans the (user-corrected, OCR-service-provided) text,
    predicts scores with the ML model, and generates detailed LLM feedback.
    """
    if not payload.text or not payload.text.strip():
        raise HTTPException(status_code=400, detail="Essay text is empty.")

    cleaned = clean_text(payload.text)

    try:
        scores = score_essay(cleaned)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        feedback = generate_feedback(cleaned, scores)
    except Exception as exc:
        logger.exception("LLM feedback generation failed")
        raise HTTPException(
            status_code=502, detail=f"Feedback generation failed: {exc}"
        ) from exc

    return {"scores": scores, "feedback": feedback}


@app.post("/api/report")
def report_endpoint(payload: ReportRequest):
    """
    Step 7: Builds a downloadable PDF report from the essay, scores, and
    feedback already computed by /api/evaluate.
    """
    pdf_bytes = build_report_pdf(payload.text, payload.scores, payload.feedback)
    filename = f"essay_report_{uuid.uuid4().hex[:8]}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
