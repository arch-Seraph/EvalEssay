import logging
import tempfile
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Essay Evaluator - OCR Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def _get_engine():
    from rapidocr_onnxruntime import RapidOCR

    return RapidOCR()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/ocr")
async def ocr_endpoint(file: UploadFile = File(...)):
    suffix = Path(file.filename or "essay.jpg").suffix or ".jpg"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        engine = _get_engine()
        result, _elapse = engine(tmp_path)
    except Exception as exc:
        logger.exception("RapidOCR failed")
        raise HTTPException(status_code=503, detail=f"OCR failed: {exc}") from exc
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    if not result:
        return {"extracted_text": ""}

    lines = [text for _box, text, _score in result]
    return {"extracted_text": "\n".join(lines)}
