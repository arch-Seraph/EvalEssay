# AI-Powered Essay Evaluator

Minor project — ECE-1, 7th Sem — Maharaja Surajmal Institute of Technology
Submitted by Mohammad Imaad · Supervisor: Ms. Neelam Nehra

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

## 1. Local development setup

### Backend

```bash
cd backend
uv venv
uv pip install -r requirements.txt
uv run python -m spacy download en_core_web_sm

cp .env.example .env
# edit .env and paste in your Gemini or Grok API key

uv run uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/api/health` — should show `{"status": "ok"}`.

A trained model must exist at `backend/app/models/essay_scorer.joblib`
before `/api/evaluate` will work. See "Training the model" below.

### OCR service

```bash
cd ocr-service
uv venv
uv pip install -r requirements.txt
uv run uvicorn app.main:app --reload --port 8001
```

Visit `http://localhost:8001/health` — should show `{"status": "ok"}`.
No API keys needed - RapidOCR's models ship inside the pip package.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env   # points at localhost:8000 and localhost:8001 by default
npm run dev
```

Visit `http://localhost:5173`.

## 2. Training the XGBoost model

```bash
cd backend
# Real ASAP dataset (recommended):
#   1. Join https://www.kaggle.com/c/asap-aes and download training_set_rel3.tsv
#   2. Place it anywhere, e.g. backend/data/training_set_rel3.tsv
uv run python train_model.py --dataset data/training_set_rel3.tsv --n-process 4

# Or, without the real dataset, generate synthetic data for a quick demo:
uv run python train_model.py
```

`--n-process 4` parallelizes feature extraction across CPU cores - much
faster on real data (~13,000 essays). Drop to `--n-process 1` if you hit
multiprocessing errors.

## 3. Deploying to production (all free tier)

### Step 1 — push to GitHub

Make sure `render.yaml` (repo root), the trained `essay_scorer.joblib`
(inside `backend/app/models/`), and all three project folders are committed
and pushed.

### Step 2 — deploy both backend services to Render

1. Go to render.com → sign in with GitHub
2. **New +** → **Blueprint** → select this repo
3. Render reads `render.yaml` and shows two services:
   `essay-evaluator-backend` and `essay-evaluator-ocr`
4. Fill in the requested env vars for the backend service:
   `GEMINI_API_KEY` (or `GROK_API_KEY`), and `FRONTEND_ORIGIN` (your Vercel
   URL — can leave blank for now and fill in after step 3)
5. Click **Apply** — both services build and deploy
6. Once live, note both URLs, e.g.:
   - `https://essay-evaluator-backend.onrender.com`
   - `https://essay-evaluator-ocr.onrender.com`

### Step 3 — deploy the frontend to Vercel

1. Go to vercel.com → sign in with GitHub
2. **Add New** → **Project** → select this repo
3. Set **Root Directory** to `frontend`
4. Add environment variables:
   - `VITE_API_BASE_URL` = your Render backend URL
   - `VITE_OCR_SERVICE_URL` = your Render OCR service URL
5. Click **Deploy**

### Step 4 — close the loop

Go back to Render → `essay-evaluator-backend` → Environment → set
`FRONTEND_ORIGIN` to your Vercel URL (no trailing slash). This is required
for CORS - without it, the browser blocks the frontend's requests to the
backend even though the API itself works fine.

## What to expect on Render's free tier

- **Cold starts**: free services sleep after ~15 min idle, first request
  after that takes 30-60s. The frontend pings both services on page load
  (see `frontend/src/api.js` → `wakeServices()`) to reduce how often users
  actually feel this.
- **OCR accuracy**: RapidOCR handles printed/typed text well and does
  reasonably on clear handwriting, but isn't as strong as a full
  PaddleOCR/PaddlePaddle deployment on messy cursive handwriting - that
  tradeoff is what makes it light enough to fit the free tier.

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
