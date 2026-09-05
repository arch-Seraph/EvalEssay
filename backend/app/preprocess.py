import re
from functools import lru_cache
from typing import Dict, List

import textstat


@lru_cache(maxsize=1)
def get_nlp():
    import spacy

    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        import spacy

        nlp = spacy.blank("en")
        nlp.add_pipe("sentencizer")
        return nlp


def clean_text(raw_text: str) -> str:
    """Basic whitespace/OCR-artifact cleanup prior to analysis."""
    text = raw_text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _features_from_doc(doc, text: str) -> Dict[str, float]:
    """Computes the feature dict from an already-parsed spaCy doc."""
    sentences = list(doc.sents)
    words = [t for t in doc if not t.is_space and not t.is_punct]
    unique_lemmas = {t.lemma_.lower() for t in words if t.is_alpha}

    word_count = len(words)
    sentence_count = max(len(sentences), 1)
    avg_sentence_len = word_count / sentence_count

    ttr = len(unique_lemmas) / word_count if word_count else 0.0

    long_word_ratio = (
        sum(1 for t in words if t.is_alpha and len(t.text) >= 7) / word_count
        if word_count
        else 0.0
    )

    try:
        flesch = textstat.flesch_reading_ease(text)
    except Exception:
        flesch = 50.0

    try:
        grade_level = textstat.text_standard(text, float_output=True)
    except Exception:
        grade_level = 8.0

    irregular_sentences = sum(1 for s in sentences if len(s) < 4 or len(s) > 45)
    grammar_risk = irregular_sentences / sentence_count

    paragraph_count = max(text.count("\n\n") + 1, 1)

    return {
        "word_count": float(word_count),
        "sentence_count": float(sentence_count),
        "avg_sentence_len": float(avg_sentence_len),
        "type_token_ratio": float(ttr),
        "long_word_ratio": float(long_word_ratio),
        "flesch_reading_ease": float(flesch),
        "grade_level": float(grade_level),
        "grammar_risk": float(grammar_risk),
        "paragraph_count": float(paragraph_count),
    }


def extract_features(text: str) -> Dict[str, float]:
    """Single-essay feature extraction, used by the live /api/evaluate call."""
    nlp = get_nlp()
    doc = nlp(text)
    return _features_from_doc(doc, text)


def extract_features_batch(
    texts: List[str], n_process: int = 1, batch_size: int = 64
) -> List[Dict[str, float]]:
    """
    Batch feature extraction for training. Uses nlp.pipe() to process many
    essays efficiently, optionally spreading work across multiple processes.

    n_process > 1 uses multiple CPU cores (big speedup on a multi-core
    machine for thousands of essays). Keep n_process=1 if you hit
    pickling/multiprocessing errors on Windows - single-process is slower
    but always works.
    """
    nlp = get_nlp()
    results = []
    docs = nlp.pipe(texts, batch_size=batch_size, n_process=n_process)
    for doc, text in zip(docs, texts):
        results.append(_features_from_doc(doc, text))
    return results
