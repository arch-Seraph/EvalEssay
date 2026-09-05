import argparse
import random
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor

from app.preprocess import extract_features_batch, clean_text
from app.scoring import FEATURE_ORDER

RANDOM_SEED = 42


def load_asap_dataset(path: str) -> pd.DataFrame:
    """Loads the real Kaggle ASAP dataset (tab-separated, latin-1 encoded)."""
    df = pd.read_csv(path, sep="\t", encoding="latin-1")
    df = df[["essay", "domain1_score", "essay_set"]].dropna()

    df["score_0_10"] = df.groupby("essay_set")["domain1_score"].transform(
        lambda s: 10 * (s - s.min()) / max((s.max() - s.min()), 1)
    )
    return df[["essay", "score_0_10"]].rename(columns={"essay": "text", "score_0_10": "score"})


WORD_BANK_GOOD = (
    "consequently furthermore substantial perspective demonstrates "
    "significant however therefore analysis nevertheless "
    "comprehensive articulate coherent nuanced compelling"
).split()
WORD_BANK_SIMPLE = "the a it is was good bad thing stuff went said".split()


def _fabricate_essay(quality: float) -> str:
    n_paragraphs = 2 + int(quality * 3)
    paragraphs = []
    for _ in range(n_paragraphs):
        n_sentences = 3 + int(quality * 5)
        sentences = []
        for _ in range(n_sentences):
            n_words = int(8 + quality * 15 + random.gauss(0, 2))
            n_words = max(4, n_words)
            bank = WORD_BANK_GOOD if random.random() < quality else WORD_BANK_SIMPLE
            words = [random.choice(bank + WORD_BANK_SIMPLE) for _ in range(n_words)]
            words[0] = words[0].capitalize()
            sentences.append(" ".join(words) + ".")
        paragraphs.append(" ".join(sentences))
    return "\n\n".join(paragraphs)


def synthesize_dataset(n_samples: int = 600) -> pd.DataFrame:
    random.seed(RANDOM_SEED)
    rows = []
    for _ in range(n_samples):
        quality = random.random()
        text = _fabricate_essay(quality)
        score = round(quality * 10 + random.gauss(0, 0.5), 2)
        score = max(0.0, min(10.0, score))
        rows.append({"text": text, "score": score})
    return pd.DataFrame(rows)


def build_feature_matrix(df: pd.DataFrame, n_process: int = 1) -> np.ndarray:
    cleaned_texts = [clean_text(t) for t in df["text"]]
    feature_dicts = extract_features_batch(cleaned_texts, n_process=n_process)
    rows = [[feats[f] for f in FEATURE_ORDER] for feats in feature_dicts]
    return np.array(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default=None)
    parser.add_argument("--out", type=str, default="app/models/essay_scorer.joblib")
    parser.add_argument("--n-process", type=int, default=1)
    args = parser.parse_args()

    if args.dataset:
        print(f"Loading real ASAP dataset from {args.dataset} ...")
        df = load_asap_dataset(args.dataset)
    else:
        print("No --dataset provided. Generating synthetic training data ...")
        df = synthesize_dataset()

    print(f"Building features for {len(df)} essays (n_process={args.n_process}) ...")
    start = time.time()
    X = build_feature_matrix(df, n_process=args.n_process)
    print(f"Feature extraction took {time.time() - start:.1f}s")

    y = df["score"].to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_SEED
    )

    model = XGBRegressor(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=RANDOM_SEED,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    print(f"Validation MAE: {mae:.3f} (scale 0-10)")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, out_path)
    print(f"Model saved to {out_path}")


if __name__ == "__main__":
    main()
