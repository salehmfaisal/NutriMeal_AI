"""BMI calculation, WHO classification, unit conversions, and calorie targets."""

ACTIVITY_MULTIPLIERS = {
    "Sedentary (little/no exercise)": 1.2,
    "Lightly active (1-3 days/week)": 1.375,
    "Moderately active (3-5 days/week)": 1.55,
    "Very active (6-7 days/week)": 1.725,
    "Extremely active (physical job/2x training)": 1.9,
}

GOAL_CALORIE_ADJUSTMENT = {
    "Lose Weight": -500,
    "Gain Weight": 500,
    "Maintain Weight": 0,
}

BMI_RANGES = [
    (0, 18.5, "Underweight", "#4DA6FF"),
    (18.5, 25.0, "Normal", "#7FB77E"),
    (25.0, 30.0, "Overweight", "#FFD166"),
    (30.0, float("inf"), "Obese", "#FF6B6B"),
]


def lb_to_kg(lb: float) -> float:
    return lb * 0.45359237


def kg_to_lb(kg: float) -> float:
    return kg / 0.45359237


def ft_in_to_cm(feet: float, inches: float) -> float:
    return (feet * 12 + inches) * 2.54


def cm_to_ft_in(cm: float):
    total_inches = cm / 2.54
    feet = int(total_inches // 12)
    inches = round(total_inches % 12, 1)
    return feet, inches


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100.0
    if height_m <= 0:
        raise ValueError("Height must be greater than zero.")
    return round(weight_kg / (height_m ** 2), 1)


def classify_bmi(bmi: float):
    """Returns (label, color_hex)."""
    for low, high, label, color in BMI_RANGES:
        if low <= bmi < high:
            return label, color
    return "Unknown", "#999999"


def bmi_gauge_fraction(bmi: float) -> float:
    """Maps a BMI value to a 0-1 fraction across a 12-45 display range, clamped."""
    lo, hi = 12.0, 45.0
    return max(0.0, min(1.0, (bmi - lo) / (hi - lo)))


def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """Mifflin-St Jeor equation."""
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    if gender.lower().startswith("m"):
        return base + 5
    elif gender.lower().startswith("f"):
        return base - 161
    return base - 78  # average offset for "other"/non-binary


def calculate_daily_calorie_target(weight_kg, height_cm, age, gender, activity_level, goal_type) -> float:
    bmr = calculate_bmr(weight_kg, height_cm, age, gender)
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
    tdee = bmr * multiplier
    adjustment = GOAL_CALORIE_ADJUSTMENT.get(goal_type, 0)
    target = tdee + adjustment
    return round(max(target, 1200), 0)  # floor to avoid unsafe targets
