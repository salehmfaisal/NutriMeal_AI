"""AI meal recommendation engine: TF-IDF ingredient matching + goal-based
re-ranking, boosted by a trained RandomForest suitability classifier.
"""

import os

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")
RECIPES_CSV = os.path.join(DATA_DIR, "recipes.csv")
SAVED_MODEL_PATH = os.path.join(MODELS_DIR, "saved_model.pkl")

FEATURE_COLUMNS = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "prep_time_minutes"]

_CACHE = {"recipes": None, "vectorizer": None, "matrix": None, "model_bundle": None}


def load_recipes() -> pd.DataFrame:
    if _CACHE["recipes"] is None:
        df = pd.read_csv(RECIPES_CSV)
        df["ingredients"] = df["ingredients"].fillna("")
        df["diet_tags"] = df["diet_tags"].fillna("")
        _CACHE["recipes"] = df
    return _CACHE["recipes"]


def _normalize_ingredient_text(ingredients) -> str:
    if isinstance(ingredients, str):
        items = [i.strip() for i in ingredients.split(",") if i.strip()]
    else:
        items = [str(i).strip() for i in ingredients if str(i).strip()]
    return " ".join(items).lower()


def get_vectorizer_and_matrix():
    """Loads the trained TF-IDF vectorizer from the saved model bundle if
    available, otherwise fits one on the fly (fallback for first-run)."""
    if _CACHE["vectorizer"] is not None:
        return _CACHE["vectorizer"], _CACHE["matrix"]

    bundle = load_model_bundle()
    df = load_recipes()
    corpus = df["ingredients"].apply(_normalize_ingredient_text)

    if bundle is not None and "tfidf_vectorizer" in bundle:
        vectorizer = bundle["tfidf_vectorizer"]
        matrix = vectorizer.transform(corpus)
    else:
        vectorizer = TfidfVectorizer()
        matrix = vectorizer.fit_transform(corpus)

    _CACHE["vectorizer"] = vectorizer
    _CACHE["matrix"] = matrix
    return vectorizer, matrix


def load_model_bundle():
    if _CACHE["model_bundle"] is None and os.path.exists(SAVED_MODEL_PATH):
        _CACHE["model_bundle"] = joblib.load(SAVED_MODEL_PATH)
    return _CACHE["model_bundle"]


def _suitability_scores(df: pd.DataFrame, goal_type: str) -> np.ndarray:
    """Uses the trained RandomForest classifier(s) to score how well each
    recipe's nutrition profile fits the user's goal. Falls back to a simple
    rule-based heuristic if no trained model is available yet."""
    bundle = load_model_bundle()
    key = "wl_classifier" if goal_type == "Lose Weight" else "wg_classifier"

    if bundle is not None and key in bundle:
        clf = bundle[key]
        X = df[FEATURE_COLUMNS].fillna(0)
        proba = clf.predict_proba(X)
        return proba[:, 1] if proba.shape[1] > 1 else proba[:, 0]

    # Heuristic fallback
    if goal_type == "Lose Weight":
        protein_density = df["protein_g"] / df["calories"].replace(0, np.nan)
        score = protein_density.fillna(0) - (df["calories"] / df["calories"].max())
    elif goal_type == "Gain Weight":
        score = df["calories"] / df["calories"].max()
    else:
        score = pd.Series(0.5, index=df.index)
    return (score - score.min()) / (score.max() - score.min() + 1e-9)


def recommend_meals(
    user_ingredients: list,
    goal_type: str = "Maintain Weight",
    daily_calorie_target: float = 2000,
    meal_type: str = None,
    top_n: int = 5,
) -> list:
    df = load_recipes().copy()
    if meal_type and meal_type != "Any":
        df = df[df["meal_type"].str.lower() == meal_type.lower()]
    if df.empty:
        return []

    vectorizer, full_matrix = get_vectorizer_and_matrix()
    matrix = full_matrix[df.index] if meal_type and meal_type != "Any" else full_matrix

    user_text = _normalize_ingredient_text(user_ingredients)
    user_vec = vectorizer.transform([user_text])
    similarity = cosine_similarity(user_vec, matrix).flatten()

    df = df.reset_index(drop=True)
    df["similarity"] = similarity
    df["suitability"] = _suitability_scores(df, goal_type)

    per_meal_budget = daily_calorie_target / 3.0
    calorie_fit = 1 - (abs(df["calories"] - per_meal_budget) / per_meal_budget).clip(upper=1.5) / 1.5

    df["score"] = (0.5 * df["similarity"]) + (0.3 * df["suitability"]) + (0.2 * calorie_fit)
    df = df.sort_values("score", ascending=False).head(top_n)

    user_set = {i.strip().lower() for i in user_ingredients if i.strip()}
    results = []
    for _, row in df.iterrows():
        recipe_ingredients = [i.strip() for i in row["ingredients"].split(",") if i.strip()]
        matched = [i for i in recipe_ingredients if i.lower() in user_set]
        missing = [i for i in recipe_ingredients if i.lower() not in user_set]
        results.append(
            {
                "recipe_id": row["recipe_id"],
                "recipe_name": row["recipe_name"],
                "cuisine_type": row["cuisine_type"],
                "meal_type": row["meal_type"],
                "calories": row["calories"],
                "protein_g": row["protein_g"],
                "carbs_g": row["carbs_g"],
                "fat_g": row["fat_g"],
                "fiber_g": row["fiber_g"],
                "prep_time_minutes": row["prep_time_minutes"],
                "diet_tags": [t.strip() for t in row["diet_tags"].split(";") if t.strip()],
                "matched_ingredients": matched,
                "missing_ingredients": missing,
                "similarity": round(float(row["similarity"]), 2),
                "reason": _build_reason(row, goal_type, per_meal_budget),
            }
        )
    return results


def _build_reason(row, goal_type, per_meal_budget) -> str:
    bits = []
    if row["protein_g"] >= 20:
        bits.append(f"{int(row['protein_g'])}g protein")
    if goal_type == "Lose Weight" and row["calories"] <= per_meal_budget * 1.1:
        bits.append("fits your calorie-deficit target")
    elif goal_type == "Gain Weight" and row["calories"] >= per_meal_budget * 0.9:
        bits.append("calorie-dense to support weight gain")
    elif goal_type == "Maintain Weight":
        bits.append("balanced for maintaining your weight")
    if row["fiber_g"] >= 5:
        bits.append("high fiber")
    if not bits:
        bits.append("good ingredient match")
    return ", ".join(bits).capitalize()
