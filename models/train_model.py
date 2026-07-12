"""Trains the NutriMeal AI recommendation model:
  1. A TF-IDF vectorizer over recipe ingredient lists (for similarity matching).
  2. Two RandomForestClassifiers that predict whether a recipe is
     'weight-loss-friendly' or 'weight-gain-friendly' from its nutrition
     features, evaluated with a held-out test split.

Run with:  python models/train_model.py
Produces:  models/saved_model.pkl
"""

import os
import sys

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

RECIPES_CSV = os.path.join(BASE_DIR, "data", "recipes.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "models", "saved_model.pkl")

FEATURE_COLUMNS = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "prep_time_minutes"]


def normalize_ingredient_text(ingredients: str) -> str:
    items = [i.strip() for i in str(ingredients).split(",") if i.strip()]
    return " ".join(items).lower()


def train_classifier(df: pd.DataFrame, tag: str, label: str):
    y = df["diet_tags"].str.contains(tag, case=False, na=False).astype(int)
    X = df[FEATURE_COLUMNS].fillna(0)

    if y.nunique() < 2:
        print(f"\n[{label}] Skipped — dataset has only one class for tag '{tag}'.")
        clf = RandomForestClassifier(n_estimators=200, random_state=42)
        clf.fit(X, y)
        return clf

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42)
    clf.fit(X_train, y_train)

    preds = clf.predict(X_test)
    acc = accuracy_score(y_test, preds)

    print(f"\n===== {label} classifier =====")
    print(f"Positive class prevalence: {y.mean():.2%}  (n={len(y)})")
    print(f"Test accuracy: {acc:.3f}")
    print("Classification report:")
    print(classification_report(y_test, preds, target_names=["not_" + tag, tag], zero_division=0))
    print("Confusion matrix (rows=actual, cols=predicted):")
    print(confusion_matrix(y_test, preds))

    return clf


def main():
    df = pd.read_csv(RECIPES_CSV)
    df["ingredients"] = df["ingredients"].fillna("")
    df["diet_tags"] = df["diet_tags"].fillna("")
    print(f"Loaded {len(df)} recipes from {RECIPES_CSV}")

    corpus = df["ingredients"].apply(normalize_ingredient_text)
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)
    print(f"TF-IDF vocabulary size: {len(vectorizer.vocabulary_)}")

    wl_classifier = train_classifier(df, "weight-loss-friendly", "Weight-loss-friendly")
    wg_classifier = train_classifier(df, "weight-gain-friendly", "Weight-gain-friendly")

    bundle = {
        "tfidf_vectorizer": vectorizer,
        "tfidf_matrix": tfidf_matrix,
        "wl_classifier": wl_classifier,
        "wg_classifier": wg_classifier,
        "feature_columns": FEATURE_COLUMNS,
    }
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    joblib.dump(bundle, OUTPUT_PATH)
    print(f"\nSaved trained model bundle to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
