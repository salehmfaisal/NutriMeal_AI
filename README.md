# NutriMeal AI — Smart Nutrition & Meal Recommendation System

A Streamlit application that helps users track BMI, set health goals, and get
AI-driven meal recommendations from ingredients they already have.

## Features

- **Accounts**: signup/login with bcrypt-hashed passwords, data persisted in SQLite.
- **BMI Calculator**: WHO-standard classification with a color-coded gauge, unit toggles (cm/ft-in, kg/lb), and history tracking.
- **Goal setting**: lose/gain/maintain weight with a Mifflin-St Jeor based daily calorie target.
- **Nutrition Lookup**: searchable ingredient database with per-ingredient macro breakdown and benefit blurbs.
- **AI Meal Recommender**: TF-IDF + cosine similarity ingredient matching, re-ranked by a trained RandomForest classifier that predicts whether a recipe fits a weight-loss or weight-gain goal.
- **Dashboard**: BMI status, goal progress, calorie target, and a BMI trend chart.

## Project structure

```
nutrimeal_ai/
├── data/
│   ├── recipes.csv
│   └── ingredients_nutrition.csv
├── database/
│   └── users.db              # created automatically on first run
├── models/
│   ├── train_model.py
│   └── saved_model.pkl       # created by train_model.py
├── src/
│   ├── auth.py
│   ├── bmi_calculator.py
│   ├── nutrition_lookup.py
│   ├── recommender.py
│   └── db_utils.py
├── app.py                    # Streamlit GUI (run with `streamlit run app.py`)
├── main.py                   # convenience launcher
├── requirements.txt
└── README.md
```

## Setup (first time on a new machine)

You need **Python 3.10 or newer** installed ([python.org/downloads](https://www.python.org/downloads/) — on Windows, check "Add Python to PATH" during install).

Open a terminal (Mac: Terminal app / Windows: PowerShell), then:

**Mac / Linux:**
```bash
cd NutriMeal_AI                      # the unzipped folder
python3 -m venv .venv                # create an isolated environment
.venv/bin/pip install -r requirements.txt
.venv/bin/python models/train_model.py   # train & save the AI model
.venv/bin/python main.py             # launch the app
```

**Windows (PowerShell):**
```powershell
cd NutriMeal_AI
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python models\train_model.py
.venv\Scripts\python main.py
```

The app opens in your browser at http://localhost:8501. Create an account on the Sign Up tab and you're in — your account and history are saved locally in `database/users.db`.

> A pre-trained `models/saved_model.pkl` is already included, so the
> train step is optional — but running it shows the evaluation metrics
> (accuracy, confusion matrix) and only takes a few seconds.

## Model evaluation

`train_model.py` trains two RandomForestClassifiers (weight-loss-friendly and
weight-gain-friendly suitability) on an 80/20 train/test split of `recipes.csv`
and prints accuracy, a full classification report (precision/recall/F1), and
a confusion matrix for each — this is the trained-model evaluation artifact
for the course report.

## Limitations & future work

- Nutrition values in `recipes.csv`/`ingredients_nutrition.csv` are
  reasonable estimates, not lab-verified figures.
- No barcode/photo ingredient recognition (would require a CV model — out of
  scope here, listed as future work).
- Recommendation ranking is a heuristic blend of similarity, ML suitability
  score, and calorie fit rather than a single end-to-end learned ranker.
