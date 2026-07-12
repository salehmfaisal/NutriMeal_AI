"""Ingredient nutrition lookup: search, per-item breakdown, and macro comparisons."""

import os

import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
INGREDIENTS_CSV = os.path.join(DATA_DIR, "ingredients_nutrition.csv")

_CACHE = {"df": None}


def load_ingredients() -> pd.DataFrame:
    if _CACHE["df"] is None:
        df = pd.read_csv(INGREDIENTS_CSV)
        df["ingredient_name"] = df["ingredient_name"].str.strip()
        _CACHE["df"] = df
    return _CACHE["df"]


def all_ingredient_names() -> list:
    return sorted(load_ingredients()["ingredient_name"].tolist())


def search_ingredients(query: str, limit: int = 15) -> list:
    """Case-insensitive substring autocomplete search."""
    if not query:
        return all_ingredient_names()[:limit]
    df = load_ingredients()
    mask = df["ingredient_name"].str.contains(query, case=False, na=False)
    return df.loc[mask, "ingredient_name"].tolist()[:limit]


def get_ingredient_details(name: str) -> dict:
    df = load_ingredients()
    row = df[df["ingredient_name"].str.lower() == name.strip().lower()]
    if row.empty:
        return None
    return row.iloc[0].to_dict()


def get_multiple_details(names: list) -> pd.DataFrame:
    df = load_ingredients()
    lowered = [n.strip().lower() for n in names]
    return df[df["ingredient_name"].str.lower().isin(lowered)].copy()


def macro_totals(names: list) -> dict:
    """Sums per-100g macros across a list of selected ingredients (assumes 100g portions)."""
    matched = get_multiple_details(names)
    if matched.empty:
        return {"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0, "fiber_g": 0}
    return {
        "calories": round(matched["calories_per_100g"].sum(), 1),
        "protein_g": round(matched["protein_g"].sum(), 1),
        "carbs_g": round(matched["carbs_g"].sum(), 1),
        "fat_g": round(matched["fat_g"].sum(), 1),
        "fiber_g": round(matched["fiber_g"].sum(), 1),
    }
