import json
import logging
from typing import Dict

import requests

from app.config import settings

logger = logging.getLogger(__name__)

PROMPT_TEMPLATE = """You are an experienced English writing teacher grading a student's essay.

Essay text:
---
{essay_text}
---

Computed scores (0-10 scale, already calculated by a statistical model):
- Overall: {overall_score}
- Grammar: {grammar_score}
- Vocabulary: {vocabulary_score}
- Structure: {structure_score}
- Readability: {readability_score}

Write feedback for the student. Respond ONLY with valid JSON (no markdown
fences, no preamble) matching this exact schema:

{{
  "summary": "2-3 sentence overall summary of the essay's quality",
  "strengths": ["short bullet", "short bullet", "short bullet"],
  "improvements": ["short bullet", "short bullet", "short bullet"],
  "grammar_notes": "1-2 sentences on grammar issues found, or praise if clean",
  "vocabulary_notes": "1-2 sentences on word choice/vocabulary",
  "structure_notes": "1-2 sentences on paragraph/essay structure",
  "actionable_tip": "one concrete, specific next step the student should practice"
}}
"""


def _call_gemini(prompt: str) -> str:
    import google.generativeai as genai

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set in the environment (.env).")

    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel(settings.GEMINI_MODEL)
    response = model.generate_content(prompt)
    return response.text


def _call_grok(prompt: str) -> str:
    if not settings.GROK_API_KEY:
        raise RuntimeError("GROK_API_KEY is not set in the environment (.env).")

    resp = requests.post(
        f"{settings.GROK_API_BASE}/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.GROK_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.GROK_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.4,
        },
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def _parse_json_response(raw: str) -> Dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("LLM did not return valid JSON, wrapping raw text.")
        return {
            "summary": cleaned[:500],
            "strengths": [],
            "improvements": [],
            "grammar_notes": "",
            "vocabulary_notes": "",
            "structure_notes": "",
            "actionable_tip": "",
        }


def generate_feedback(essay_text: str, scores: Dict[str, float]) -> Dict:
    prompt = PROMPT_TEMPLATE.format(
        essay_text=essay_text,
        overall_score=scores["overall_score"],
        grammar_score=scores["grammar_score"],
        vocabulary_score=scores["vocabulary_score"],
        structure_score=scores["structure_score"],
        readability_score=scores["readability_score"],
    )

    if settings.LLM_PROVIDER == "grok":
        raw = _call_grok(prompt)
    else:
        raw = _call_gemini(prompt)

    return _parse_json_response(raw)
