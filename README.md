# AI-Powered Essay Evaluator

An end-to-end system that accepts a photo of a handwritten or printed essay,
extracts the text with OCR, lets the user correct OCR mistakes, predicts an
essay score with a trained XGBoost model, generates detailed feedback with
an LLM (Gemini or Grok), and produces a downloadable PDF evaluation report.

## Architecture: three independently deployed pieces

```
essay-evaluator/
├── frontend/          React (Vite) UI - deployed on Vercel
├── backend/           FastAPI: preprocessing, XGBoost scoring, LLM feedback,
│                      PDF report - deployed on Render
└── ocr-service/       FastAPI: RapidOCR only - deployed on Render, separately
```

**Why OCR is a separate service:** RapidOCR's models need ~250-400MB of RAM
by themselves. Combined with spaCy + XGBoost in the same process, total
memory exceeds Render's 512MB free-tier limit. Splitting OCR into its own
service means each service gets its own independent 512MB budget, and both
stay free.

The frontend calls both services directly - no proxying:
- `ocr-service` for the upload/OCR step
- `backend` for scoring, feedback, and the PDF report

## System workflow

| Step | What happens | Where |
|---|---|---|
| 1. Essay Image | User uploads a photo | Frontend `UploadStep` |
| 2. OCR | Text extracted via RapidOCR | `ocr-service/app/main.py` |
| 3. Manual Text Correction | User edits OCR output | Frontend `VerifyStep` |
| 4. Text Preprocessing | Cleaning + feature extraction | `backend/app/preprocess.py` |
| 5. ML Score Prediction | XGBoost model scores the essay | `backend/app/scoring.py` |
| 6. LLM Feedback | Gemini/Grok generates detailed feedback | `backend/app/feedback.py` |
| 7. PDF Report | Downloadable evaluation report | `backend/app/report.py` |

## Tools and technologies used

| Component | Technology |
|---|---|
| Frontend | React (Vite), deployed on Vercel |
| Backend | FastAPI, deployed on Render |
| OCR service | FastAPI + RapidOCR (ONNX Runtime), deployed on Render |
| Scoring model | XGBoost |
| LLM feedback | Gemini API / Grok API |
| NLP | spaCy, textstat |
| Report generation | ReportLab |
| Dataset | ASAP – Automated Student Assessment Prize |
