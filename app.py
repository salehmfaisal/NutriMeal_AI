"""NutriMeal AI — Streamlit GUI entry point.

Run with:  streamlit run app.py
"""

import os
import sys
from datetime import date

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src import auth, bmi_calculator, db_utils, nutrition_lookup, recommender

st.set_page_config(page_title="NutriMeal AI", page_icon="🥗", layout="wide")
db_utils.init_db()

# ----------------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------------
SAGE = "#7FB77E"
OFF_WHITE = "#F8F9FA"
CHARCOAL = "#2D2D2D"
CORAL = "#FF6B6B"
GOLD = "#FFD166"
BLUE = "#4DA6FF"

CUSTOM_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {{
    font-family: 'Poppins', sans-serif;
    color: {CHARCOAL};
}}
.stApp {{
    background-color: {OFF_WHITE};
}}
section[data-testid="stSidebar"] {{
    background-color: #ECF3EC;
    border-right: 1px solid #DCE6DC;
}}
h1, h2, h3 {{
    color: {CHARCOAL} !important;
    font-weight: 600;
}}
.card h2, .card h3, .card b {{
    color: {CHARCOAL} !important;
}}
div.stButton > button {{
    background-color: {SAGE};
    color: white;
    border: none;
    border-radius: 999px;
    padding: 0.5em 1.4em;
    font-weight: 600;
    transition: all 0.15s ease-in-out;
}}
div.stButton > button:hover {{
    background-color: #6BA46A;
    box-shadow: 0 4px 10px rgba(127, 183, 126, 0.4);
    color: white;
}}
.card {{
    background: white;
    border-radius: 18px;
    padding: 1.4em 1.6em;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    margin-bottom: 1em;
}}
.badge {{
    display: inline-block;
    padding: 0.25em 0.9em;
    border-radius: 999px;
    font-weight: 600;
    font-size: 0.9em;
    color: white;
}}
.small-muted {{
    color: #7A7A7A;
    font-size: 0.85em;
}}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def card(content: str):
    st.markdown(f'<div class="card">{content}</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Session defaults
# ----------------------------------------------------------------------------
if "user" not in st.session_state:
    st.session_state.user = None
if "nav" not in st.session_state:
    st.session_state.nav = "Dashboard"


# ----------------------------------------------------------------------------
# Auth screen
# ----------------------------------------------------------------------------
def auth_screen():
    st.markdown("<h1 style='text-align:center;'>🥗 NutriMeal AI</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center;' class='small-muted'>Smart nutrition & meal recommendations, tailored to your goals.</p>",
        unsafe_allow_html=True,
    )
    col_l, col_mid, col_r = st.columns([1, 1.3, 1])
    with col_mid:
        tab_login, tab_signup = st.tabs(["Log In", "Sign Up"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log In", use_container_width=True)
            if submitted:
                success, result = auth.log_in(username, password)
                if success:
                    st.session_state.user = {"user_id": result["user_id"], "username": result["username"]}
                    st.rerun()
                else:
                    st.error(result)

        with tab_signup:
            with st.form("signup_form"):
                new_username = st.text_input("Choose a username")
                new_email = st.text_input("Email")
                new_password = st.text_input("Password", type="password")
                confirm_password = st.text_input("Confirm password", type="password")
                st.caption("At least 8 characters, one uppercase letter, one number.")
                submitted = st.form_submit_button("Create Account", use_container_width=True)
            if submitted:
                success, result = auth.sign_up(new_username, new_email, new_password, confirm_password)
                if success:
                    st.success("Account created! Please log in.")
                else:
                    st.error(result)


# ----------------------------------------------------------------------------
# Profile setup (first-time)
# ----------------------------------------------------------------------------
def profile_setup_screen():
    st.markdown(f"## Welcome, {st.session_state.user['username']}! Let's set up your profile.")
    card("Tell us a bit about yourself so we can calculate your BMI and daily calorie needs.")

    with st.form("profile_setup_form"):
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age", min_value=13, max_value=100, value=25)
            gender = st.selectbox("Gender", ["Female", "Male", "Other"])
            height_unit = st.radio("Height unit", ["cm", "ft/in"], horizontal=True)
            if height_unit == "cm":
                height_cm = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=170.0)
            else:
                feet = st.number_input("Feet", min_value=3, max_value=8, value=5)
                inches = st.number_input("Inches", min_value=0.0, max_value=11.9, value=7.0)
                height_cm = bmi_calculator.ft_in_to_cm(feet, inches)
        with col2:
            weight_unit = st.radio("Weight unit", ["kg", "lb"], horizontal=True)
            if weight_unit == "kg":
                weight_kg = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=70.0)
            else:
                weight_lb = st.number_input("Weight (lb)", min_value=66.0, max_value=660.0, value=154.0)
                weight_kg = bmi_calculator.lb_to_kg(weight_lb)
            activity_level = st.selectbox("Activity level", list(bmi_calculator.ACTIVITY_MULTIPLIERS.keys()))

        st.markdown("#### Your goal")
        goal_type = st.selectbox("What's your goal?", ["Lose Weight", "Gain Weight", "Maintain Weight"])
        target_weight_kg = st.number_input(
            "Target weight (kg)", min_value=30.0, max_value=300.0, value=round(weight_kg, 1)
        )

        submitted = st.form_submit_button("Save Profile & Continue", use_container_width=True)

    if submitted:
        bmi = bmi_calculator.calculate_bmi(weight_kg, height_cm)
        target_bmi = bmi_calculator.calculate_bmi(target_weight_kg, height_cm)
        calorie_target = bmi_calculator.calculate_daily_calorie_target(
            weight_kg, height_cm, age, gender, activity_level, goal_type
        )
        db_utils.upsert_profile(
            st.session_state.user["user_id"],
            age=age,
            gender=gender,
            height_cm=height_cm,
            weight_kg=weight_kg,
            activity_level=activity_level,
            current_bmi=bmi,
            goal_type=goal_type,
            target_bmi=target_bmi,
            target_weight_kg=target_weight_kg,
            daily_calorie_target=calorie_target,
        )
        db_utils.add_history_entry(
            st.session_state.user["user_id"], date.today().isoformat(), weight_kg, bmi, "Initial profile setup"
        )
        st.rerun()


# ----------------------------------------------------------------------------
# BMI gauge chart
# ----------------------------------------------------------------------------
def plot_bmi_gauge(bmi: float):
    label, color = bmi_calculator.classify_bmi(bmi)
    fig, ax = plt.subplots(figsize=(5, 1.3))
    zones = [(12, 18.5, BLUE), (18.5, 25, SAGE), (25, 30, GOLD), (30, 40, CORAL)]
    for lo, hi, c in zones:
        ax.barh(0, hi - lo, left=lo, height=1, color=c)
    marker_x = min(max(bmi, 12), 40)
    ax.plot([marker_x, marker_x], [-0.6, 0.6], color=CHARCOAL, linewidth=3)
    ax.set_xlim(12, 40)
    ax.set_ylim(-1, 1)
    ax.set_yticks([])
    ax.set_xticks([12, 18.5, 25, 30, 40])
    ax.spines[:].set_visible(False)
    ax.set_title(f"BMI {bmi} — {label}", fontsize=13, fontweight="bold", color=CHARCOAL)
    fig.tight_layout()
    return fig


# ----------------------------------------------------------------------------
# Dashboard
# ----------------------------------------------------------------------------
def dashboard_page(user_id, profile):
    st.markdown("## Dashboard")
    label, color = bmi_calculator.classify_bmi(profile["current_bmi"])

    col1, col2, col3 = st.columns(3)
    with col1:
        card(
            f"<div class='small-muted'>Current BMI</div>"
            f"<h2>{profile['current_bmi']}</h2>"
            f"<span class='badge' style='background-color:{color};'>{label}</span>"
        )
    with col2:
        card(
            f"<div class='small-muted'>Goal</div>"
            f"<h2>{profile['goal_type']}</h2>"
            f"<div class='small-muted'>Target BMI: {profile['target_bmi']}</div>"
        )
    with col3:
        card(
            f"<div class='small-muted'>Daily Calorie Target</div>"
            f"<h2>{int(profile['daily_calorie_target'])} kcal</h2>"
        )

    st.markdown("### BMI Gauge")
    st.pyplot(plot_bmi_gauge(profile["current_bmi"]), use_container_width=False)

    st.markdown("### Log Today's Weight")
    with st.form("log_weight_form"):
        new_weight = st.number_input("Current weight (kg)", min_value=30.0, max_value=300.0, value=profile["weight_kg"])
        notes = st.text_input("Notes (optional)")
        logged = st.form_submit_button("Log Weight")
    if logged:
        new_bmi = bmi_calculator.calculate_bmi(new_weight, profile["height_cm"])
        db_utils.add_history_entry(user_id, date.today().isoformat(), new_weight, new_bmi, notes)
        db_utils.upsert_profile(
            user_id,
            age=profile["age"],
            gender=profile["gender"],
            height_cm=profile["height_cm"],
            weight_kg=new_weight,
            activity_level=profile["activity_level"],
            current_bmi=new_bmi,
            goal_type=profile["goal_type"],
            target_bmi=profile["target_bmi"],
            target_weight_kg=profile["target_weight_kg"],
            daily_calorie_target=profile["daily_calorie_target"],
        )
        st.success(f"Logged! New BMI: {new_bmi}")
        st.rerun()

    history = db_utils.get_history(user_id)
    if len(history) > 1:
        st.markdown("### BMI Trend")
        dates = [h["date"] for h in history]
        bmis = [h["bmi"] for h in history]
        fig, ax = plt.subplots(figsize=(7, 3))
        ax.plot(dates, bmis, marker="o", color=SAGE, linewidth=2)
        ax.set_ylabel("BMI")
        ax.tick_params(axis="x", rotation=45)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=False)


# ----------------------------------------------------------------------------
# BMI Calculator page
# ----------------------------------------------------------------------------
def bmi_calculator_page(user_id, profile):
    st.markdown("## BMI Calculator")
    card("Recalculate your BMI anytime using updated height/weight.")

    col1, col2 = st.columns(2)
    with col1:
        height_cm = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=profile["height_cm"])
    with col2:
        weight_kg = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=profile["weight_kg"])

    if st.button("Calculate BMI"):
        bmi = bmi_calculator.calculate_bmi(weight_kg, height_cm)
        label, color = bmi_calculator.classify_bmi(bmi)
        st.pyplot(plot_bmi_gauge(bmi), use_container_width=False)
        card(f"Your BMI is <b>{bmi}</b> — classified as <span class='badge' style='background-color:{color};'>{label}</span>")

        calorie_target = bmi_calculator.calculate_daily_calorie_target(
            weight_kg, height_cm, profile["age"], profile["gender"], profile["activity_level"], profile["goal_type"]
        )
        db_utils.upsert_profile(
            user_id,
            age=profile["age"],
            gender=profile["gender"],
            height_cm=height_cm,
            weight_kg=weight_kg,
            activity_level=profile["activity_level"],
            current_bmi=bmi,
            goal_type=profile["goal_type"],
            target_bmi=profile["target_bmi"],
            target_weight_kg=profile["target_weight_kg"],
            daily_calorie_target=calorie_target,
        )
        db_utils.add_history_entry(user_id, date.today().isoformat(), weight_kg, bmi, "BMI recalculation")
        st.info(f"Updated daily calorie target: {int(calorie_target)} kcal")


# ----------------------------------------------------------------------------
# Nutrition Lookup page
# ----------------------------------------------------------------------------
def nutrition_lookup_page():
    st.markdown("## Nutrition Lookup")
    card("Search ingredients you have and see their nutritional breakdown.")

    all_names = nutrition_lookup.all_ingredient_names()
    selected = st.multiselect("Select ingredients", options=all_names)

    if selected:
        details = nutrition_lookup.get_multiple_details(selected)
        cols = st.columns(min(3, len(selected)))
        for i, (_, row) in enumerate(details.iterrows()):
            with cols[i % len(cols)]:
                card(
                    f"<b>{row['ingredient_name']}</b><br>"
                    f"<span class='small-muted'>{row['category'].title()}</span><br><br>"
                    f"🔥 {row['calories_per_100g']} kcal/100g<br>"
                    f"💪 Protein: {row['protein_g']}g<br>"
                    f"🌾 Carbs: {row['carbs_g']}g<br>"
                    f"🥑 Fat: {row['fat_g']}g<br>"
                    f"🌿 Fiber: {row['fiber_g']}g<br><br>"
                    f"<i>{row['benefit_blurb']}</i>"
                )

        st.markdown("### Macro Comparison")
        fig, ax = plt.subplots(figsize=(7, 3.5))
        macro_cols = ["protein_g", "carbs_g", "fat_g", "fiber_g"]
        x = np.arange(len(details))
        width = 0.2
        colors = [SAGE, GOLD, CORAL, BLUE]
        for i, col in enumerate(macro_cols):
            ax.bar(x + i * width, details[col], width=width, label=col.replace("_g", ""), color=colors[i])
        ax.set_xticks(x + width * 1.5)
        ax.set_xticklabels(details["ingredient_name"], rotation=30, ha="right")
        ax.legend()
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=False)


# ----------------------------------------------------------------------------
# Meal Recommender page
# ----------------------------------------------------------------------------
def meal_recommender_page(profile):
    st.markdown("## AI Meal Recommender")
    card("Enter the ingredients you have on hand — we'll recommend meals that fit your goal.")

    all_names = nutrition_lookup.all_ingredient_names()
    selected = st.multiselect("Ingredients you have", options=all_names)
    meal_type = st.selectbox("Meal type", ["Any", "breakfast", "lunch", "dinner", "snack"])

    if st.button("Find Meals") and selected:
        with st.spinner("Finding meals that match your ingredients and goal..."):
            recs = recommender.recommend_meals(
                selected,
                goal_type=profile["goal_type"],
                daily_calorie_target=profile["daily_calorie_target"],
                meal_type=meal_type,
                top_n=5,
            )

        if not recs:
            st.warning("No matching recipes found. Try different ingredients or meal type.")
        for r in recs:
            tags_html = " ".join(
                f"<span class='badge' style='background-color:{SAGE};margin-right:4px;'>{t}</span>"
                for t in r["diet_tags"]
            )
            card(
                f"<h3>{r['recipe_name']} <span class='small-muted'>({r['cuisine_type']}, {r['meal_type']})</span></h3>"
                f"{tags_html}<br><br>"
                f"🔥 {r['calories']} kcal &nbsp; 💪 {r['protein_g']}g protein &nbsp; "
                f"🌾 {r['carbs_g']}g carbs &nbsp; 🥑 {r['fat_g']}g fat &nbsp; 🌿 {r['fiber_g']}g fiber &nbsp; "
                f"⏱ {r['prep_time_minutes']} min<br><br>"
                f"✅ <b>You have:</b> {', '.join(r['matched_ingredients']) or '—'}<br>"
                f"🛒 <b>You'll need:</b> {', '.join(r['missing_ingredients']) or '—'}<br><br>"
                f"<i>Why this fits: {r['reason']}</i>"
            )
    elif st.session_state.get("_meal_search_attempted"):
        st.info("Select at least one ingredient to search.")


# ----------------------------------------------------------------------------
# Profile page
# ----------------------------------------------------------------------------
def profile_page(user_id, profile):
    st.markdown("## Profile & Goals")
    with st.form("profile_edit_form"):
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age", min_value=13, max_value=100, value=profile["age"])
            gender = st.selectbox("Gender", ["Female", "Male", "Other"], index=["Female", "Male", "Other"].index(profile["gender"]))
            height_cm = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=profile["height_cm"])
        with col2:
            weight_kg = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=profile["weight_kg"])
            activity_options = list(bmi_calculator.ACTIVITY_MULTIPLIERS.keys())
            activity_level = st.selectbox("Activity level", activity_options, index=activity_options.index(profile["activity_level"]))

        goal_options = ["Lose Weight", "Gain Weight", "Maintain Weight"]
        goal_type = st.selectbox("Goal", goal_options, index=goal_options.index(profile["goal_type"]))
        target_weight_kg = st.number_input("Target weight (kg)", min_value=30.0, max_value=300.0, value=profile["target_weight_kg"])

        submitted = st.form_submit_button("Update Profile", use_container_width=True)

    if submitted:
        bmi = bmi_calculator.calculate_bmi(weight_kg, height_cm)
        target_bmi = bmi_calculator.calculate_bmi(target_weight_kg, height_cm)
        calorie_target = bmi_calculator.calculate_daily_calorie_target(
            weight_kg, height_cm, age, gender, activity_level, goal_type
        )
        db_utils.upsert_profile(
            user_id,
            age=age,
            gender=gender,
            height_cm=height_cm,
            weight_kg=weight_kg,
            activity_level=activity_level,
            current_bmi=bmi,
            goal_type=goal_type,
            target_bmi=target_bmi,
            target_weight_kg=target_weight_kg,
            daily_calorie_target=calorie_target,
        )
        st.success("Profile updated.")
        st.rerun()


# ----------------------------------------------------------------------------
# Main routing
# ----------------------------------------------------------------------------
def main():
    if st.session_state.user is None:
        auth_screen()
        return

    user_id = st.session_state.user["user_id"]
    profile = db_utils.get_profile(user_id)

    if profile is None or profile.get("height_cm") is None:
        profile_setup_screen()
        return

    with st.sidebar:
        st.markdown(f"### 🥗 NutriMeal AI\nWelcome, **{st.session_state.user['username']}**")
        nav = st.radio(
            "Navigate",
            ["Dashboard", "BMI Calculator", "Nutrition Lookup", "Meal Recommender", "Profile"],
            index=["Dashboard", "BMI Calculator", "Nutrition Lookup", "Meal Recommender", "Profile"].index(st.session_state.nav),
        )
        st.session_state.nav = nav
        st.markdown("---")
        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.rerun()

    if nav == "Dashboard":
        dashboard_page(user_id, profile)
    elif nav == "BMI Calculator":
        bmi_calculator_page(user_id, profile)
    elif nav == "Nutrition Lookup":
        nutrition_lookup_page()
    elif nav == "Meal Recommender":
        meal_recommender_page(profile)
    elif nav == "Profile":
        profile_page(user_id, profile)


if __name__ == "__main__":
    main()
