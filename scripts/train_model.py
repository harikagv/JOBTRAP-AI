"""
Training script for JOBTRAP AI's TF-IDF + Random Forest & XGBoost models.

Supports:
1. EMSCAD Employment Scam Aegean Dataset (`backend/datasets/fake_job_postings.csv`) if provided.
2. Optional phishing URL / extra job datasets placed in `backend/datasets/`.
3. Clearly labelled Synthetic Demonstration Dataset (`backend/datasets/demo_job_scams.csv`) fallback.

Usage:
    python scripts/train_model.py
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier


ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.ml.preprocessor import clean_text_for_ml  # noqa: E402


DATASET_DIR = BACKEND_DIR / "datasets"
MODEL_DIR = BACKEND_DIR / "trained_models"


def load_training_dataframe() -> tuple[pd.DataFrame, str, bool]:
    """Load EMSCAD if available; otherwise load the clearly labelled demonstration dataset."""
    emscad_path = DATASET_DIR / "fake_job_postings.csv"
    demo_path = DATASET_DIR / "demo_job_scams.csv"

    if emscad_path.exists():
        print(f"[INFO] Found EMSCAD dataset at {emscad_path}")
        df = pd.read_csv(emscad_path)
        text_cols = [
            col
            for col in ["title", "location", "department", "salary_range", "company_profile", "description", "requirements", "benefits"]
            if col in df.columns
        ]
        df["combined_text"] = df[text_cols].fillna("").agg(" ".join, axis=1)
        df = df[["combined_text", "fraudulent"]].dropna()
        df["fraudulent"] = df["fraudulent"].astype(int)
        return df, "EMSCAD Employment Scam Aegean Dataset (fake_job_postings.csv)", False

    if not demo_path.exists():
        raise FileNotFoundError(f"Neither {emscad_path} nor {demo_path} exists.")

    print("[NOTICE] EMSCAD dataset (fake_job_postings.csv) not found.")
    print(f"[INFO] Using clearly labelled synthetic demonstration dataset: {demo_path}")
    print("[DISCLAIMER] Models trained on the synthetic demonstration dataset are for academic testing only and do NOT represent real-world generalization accuracy.")

    df = pd.read_csv(demo_path)
    df["combined_text"] = df["text"].fillna("")
    df["fraudulent"] = df["fraudulent"].astype(int)
    return df[["combined_text", "fraudulent"]], "Synthetic Demonstration Dataset (demo_job_scams.csv)", True


def train_and_save() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    df, dataset_name, is_demo = load_training_dataframe()

    df["cleaned_text"] = df["combined_text"].apply(clean_text_for_ml)
    X_text = df["cleaned_text"].tolist()
    y = df["fraudulent"].values

    X_train_text, X_test_text, y_train, y_test = train_test_split(
        X_text,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    vectorizer = TfidfVectorizer(
        max_features=8000,
        ngram_range=(1, 2),
        stop_words="english",
        sublinear_tf=True,
    )
    X_train = vectorizer.fit_transform(X_train_text)
    X_test = vectorizer.transform(X_test_text)

    # Class weight / scale_pos_weight for imbalanced datasets like EMSCAD
    pos_count = int(np.sum(y_train == 1))
    neg_count = int(np.sum(y_train == 0))
    scale_pos_weight = float(neg_count / max(pos_count, 1))

    rf_model = RandomForestClassifier(
        n_estimators=200,
        max_depth=18,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    rf_model.fit(X_train, y_train)

    xgb_model = XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        scale_pos_weight=scale_pos_weight,
        eval_metric="logloss",
        random_state=42,
    )
    xgb_model.fit(X_train, y_train)

    def _eval_model(name: str, model) -> dict:
        preds = model.predict(X_test)
        probs = model.predict_proba(X_test)[:, 1]
        metrics = {
            "accuracy": round(float(accuracy_score(y_test, preds)), 4),
            "precision": round(float(precision_score(y_test, preds, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, preds, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_test, preds, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, probs)), 4) if len(set(y_test)) > 1 else None,
        }
        print(f"\n=== {name} Evaluation ===")
        print(json.dumps(metrics, indent=2))
        print(classification_report(y_test, preds, zero_division=0))
        return metrics

    rf_metrics = _eval_model("Random Forest", rf_model)
    xgb_metrics = _eval_model("XGBoost", xgb_model)

    joblib.dump(vectorizer, MODEL_DIR / "tfidf_vectorizer.joblib")
    joblib.dump(rf_model, MODEL_DIR / "random_forest_model.joblib")
    joblib.dump(xgb_model, MODEL_DIR / "xgboost_model.joblib")

    metadata = {
        "dataset_name": dataset_name,
        "is_demo_dataset": is_demo,
        "total_samples": int(len(df)),
        "train_samples": int(len(y_train)),
        "test_samples": int(len(y_test)),
        "fraudulent_samples": int(np.sum(y == 1)),
        "legitimate_samples": int(np.sum(y == 0)),
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "metrics": {
            "random_forest": rf_metrics,
            "xgboost": xgb_metrics,
        },
        "disclaimer": (
            "Synthetic demonstration dataset only; metrics reflect held-out synthetic samples, not real-world accuracy."
            if is_demo
            else "Trained on EMSCAD dataset; treat predictions as probabilistic risk indicators alongside explainable rules."
        ),
    }
    (MODEL_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"\n[SUCCESS] Saved trained models & metadata to {MODEL_DIR}")


if __name__ == "__main__":
    train_and_save()
