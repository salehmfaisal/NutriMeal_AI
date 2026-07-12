#!/usr/bin/env python3
"""
Generator script for NutriMeal AI sample data.

Produces:
  - ingredients_nutrition.csv (~120 ingredients, USDA-style per-100g values)
  - recipes.csv (~220 recipes, macros computed from ingredient table + portions)

All nutrition math is derived programmatically from the ingredient table so the
two files stay internally consistent (important for downstream TF-IDF ingredient
matching + macro-based diet tagging).
"""

import csv
import os

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
ING_PATH = os.path.join(DATA_DIR, "ingredients_nutrition.csv")
REC_PATH = os.path.join(DATA_DIR, "recipes.csv")

# ---------------------------------------------------------------------------
# 1. INGREDIENTS TABLE
# ---------------------------------------------------------------------------
# Fields: name, calories_per_100g, protein_g, carbs_g, fat_g, fiber_g, category, blurb
# Values are realistic USDA-style per-100g figures (raw or as commonly cooked,
# matching how the ingredient is typically referenced in a recipe ingredient list).

INGREDIENTS = [
    # --- PROTEINS ---
    ("Chicken Breast", 165, 31.0, 0.0, 3.6, 0.0, "protein", "Lean protein that supports muscle repair and growth"),
    ("Chicken Thigh", 209, 26.0, 0.0, 10.9, 0.0, "protein", "Juicy protein source rich in iron and zinc"),
    ("Salmon", 208, 20.4, 0.0, 13.4, 0.0, "protein", "Rich in omega-3s for heart and brain health"),
    ("Tuna", 132, 28.0, 0.0, 1.3, 0.0, "protein", "Very lean protein packed with selenium"),
    ("Eggs", 155, 13.0, 1.1, 11.0, 0.0, "protein", "Complete protein with choline for brain health"),
    ("Egg Whites", 52, 10.9, 0.7, 0.2, 0.0, "protein", "Pure low-fat protein, great for lean bulking"),
    ("Tofu", 76, 8.0, 1.9, 4.8, 0.3, "protein", "Plant protein rich in calcium and iron"),
    ("Tempeh", 192, 20.3, 7.6, 10.8, 9.0, "protein", "Fermented soy protein that aids gut health"),
    ("Lentils", 116, 9.0, 20.1, 0.4, 7.9, "protein", "Plant protein loaded with fiber for fullness"),
    ("Black Beans", 132, 8.9, 23.7, 0.5, 8.7, "protein", "High fiber legume that stabilizes blood sugar"),
    ("Kidney Beans", 127, 8.7, 22.8, 0.5, 6.4, "protein", "Fiber-rich beans supporting heart health"),
    ("Chickpeas", 164, 8.9, 27.4, 2.6, 7.6, "protein", "Versatile legume high in plant protein and fiber"),
    ("Ground Beef (Lean)", 217, 26.1, 0.0, 12.0, 0.0, "protein", "Iron-rich protein that supports energy levels"),
    ("Ground Turkey", 176, 27.0, 0.0, 7.0, 0.0, "protein", "Lean poultry protein lower in saturated fat"),
    ("Pork Tenderloin", 143, 26.0, 0.0, 3.5, 0.0, "protein", "Lean cut rich in thiamine and protein"),
    ("Shrimp", 99, 24.0, 0.2, 0.3, 0.0, "protein", "Low-fat protein high in selenium and B12"),
    ("Cod", 82, 17.8, 0.0, 0.7, 0.0, "protein", "Very lean white fish, gentle on digestion"),
    ("Tilapia", 96, 20.1, 0.0, 1.7, 0.0, "protein", "Mild, lean fish that's an easy protein source"),
    ("Greek Yogurt", 59, 10.0, 3.6, 0.4, 0.0, "protein", "Probiotic-rich protein that supports gut health"),
    ("Cottage Cheese", 98, 11.1, 3.4, 4.3, 0.0, "protein", "High-casein protein that curbs hunger for hours"),
    ("Turkey Breast", 135, 30.1, 0.0, 1.0, 0.0, "protein", "Very lean poultry protein for weight management"),
    ("Bacon", 541, 37.0, 1.4, 42.0, 0.0, "protein", "Savory pork product, best enjoyed in moderation"),
    ("Ham", 145, 21.0, 1.5, 5.5, 0.0, "protein", "Convenient cured protein for quick meals"),
    ("Edamame", 122, 11.9, 9.9, 5.2, 5.2, "protein", "Whole soybean packed with plant protein and folate"),
    ("Whey Protein Powder", 400, 80.0, 8.0, 6.0, 1.0, "protein", "Fast-absorbing protein ideal post-workout"),
    ("Duck Breast", 201, 23.5, 0.0, 11.2, 0.0, "protein", "Rich poultry protein with a deep flavor"),
    ("Sardines", 208, 24.6, 0.0, 11.5, 0.0, "protein", "Small fish loaded with omega-3s and calcium"),

    # --- CARBS / GRAINS ---
    ("Brown Rice", 123, 2.7, 25.6, 0.9, 1.6, "carb", "Whole grain that provides steady, lasting energy"),
    ("White Rice", 130, 2.7, 28.2, 0.3, 0.4, "carb", "Easily digestible carb for quick energy"),
    ("Quinoa", 120, 4.4, 21.3, 1.9, 2.8, "carb", "Complete-protein grain with balanced carbs"),
    ("Oats (Rolled Oats)", 389, 16.9, 66.3, 6.9, 10.6, "carb", "Beta-glucan fiber that helps lower cholesterol"),
    ("Whole Wheat Bread", 247, 13.0, 41.0, 3.5, 6.0, "carb", "Whole grain bread with extra fiber vs white"),
    ("White Bread", 265, 9.0, 49.0, 3.2, 2.4, "carb", "Soft everyday bread, quick source of carbs"),
    ("Whole Wheat Pasta", 124, 5.3, 25.0, 1.1, 3.9, "carb", "Fiber-rich pasta that digests more slowly"),
    ("White Pasta", 131, 5.0, 25.0, 1.1, 1.3, "carb", "Classic pasta, a quick source of carb energy"),
    ("Sweet Potato", 86, 1.6, 20.1, 0.1, 3.0, "carb", "Beta-carotene rich carb that supports eye health"),
    ("Potato", 77, 2.0, 17.0, 0.1, 2.2, "carb", "Filling carb with potassium for muscle function"),
    ("Couscous", 112, 3.8, 23.2, 0.2, 1.4, "carb", "Light semolina grain, quick-cooking carb base"),
    ("Barley", 123, 2.3, 28.2, 0.4, 3.8, "carb", "Chewy grain high in soluble fiber"),
    ("Tortilla (Corn)", 218, 5.7, 44.6, 2.9, 6.3, "carb", "Whole-grain corn wrap, naturally gluten-free"),
    ("Tortilla (Flour)", 310, 8.2, 51.0, 7.5, 2.6, "carb", "Soft wheat wrap, versatile for many dishes"),
    ("Bagel", 250, 10.0, 49.0, 1.5, 2.1, "carb", "Dense bread roll, hearty source of carbs"),
    ("Cornmeal/Polenta", 370, 8.1, 79.0, 3.6, 7.3, "carb", "Ground corn carb, naturally gluten-free"),
    ("Buckwheat", 343, 13.3, 71.5, 3.4, 10.0, "carb", "Gluten-free pseudo-grain rich in fiber"),
    ("Rice Noodles", 109, 1.8, 25.0, 0.2, 1.0, "carb", "Light gluten-free noodle, easy to digest"),
    ("Whole Wheat Flour", 340, 13.2, 72.0, 2.5, 10.7, "carb", "Fiber-rich flour for hearty baking"),
    ("Bulgur", 83, 3.1, 18.6, 0.2, 4.5, "carb", "Quick-cooking wheat grain high in fiber"),
    ("Farro", 340, 13.0, 67.0, 2.5, 8.5, "carb", "Ancient grain with nutty flavor and fiber"),

    # --- VEGETABLES ---
    ("Broccoli", 34, 2.8, 6.6, 0.4, 2.6, "vegetable", "Cruciferous veg high in vitamin C and fiber"),
    ("Spinach", 23, 2.9, 3.6, 0.4, 2.2, "vegetable", "Leafy green rich in iron and folate"),
    ("Kale", 49, 4.3, 8.8, 0.9, 3.6, "vegetable", "Nutrient-dense green high in vitamin K"),
    ("Carrots", 41, 0.9, 9.6, 0.2, 2.8, "vegetable", "Beta-carotene rich veg supporting eye health"),
    ("Bell Pepper", 31, 1.0, 6.0, 0.3, 2.1, "vegetable", "Crisp veg with more vitamin C than an orange"),
    ("Onion", 40, 1.1, 9.3, 0.1, 1.7, "vegetable", "Aromatic base veg with prebiotic fiber"),
    ("Garlic", 149, 6.4, 33.1, 0.5, 2.1, "vegetable", "Pungent bulb with immune-supporting compounds"),
    ("Tomato", 18, 0.9, 3.9, 0.2, 1.2, "vegetable", "Juicy veg rich in antioxidant lycopene"),
    ("Cucumber", 15, 0.7, 3.6, 0.1, 0.5, "vegetable", "Hydrating low-calorie veg with high water content"),
    ("Zucchini", 17, 1.2, 3.1, 0.3, 1.0, "vegetable", "Light summer squash, low-cal and versatile"),
    ("Mushroom", 22, 3.1, 3.3, 0.3, 1.0, "vegetable", "Umami-rich fungus with B vitamins"),
    ("Cauliflower", 25, 1.9, 5.0, 0.3, 2.0, "vegetable", "Low-carb cruciferous veg, a rice substitute"),
    ("Asparagus", 20, 2.2, 3.9, 0.1, 2.1, "vegetable", "Spring veg high in folate and vitamin K"),
    ("Green Beans", 31, 1.8, 7.0, 0.2, 2.7, "vegetable", "Crisp veg with fiber and vitamin C"),
    ("Brussels Sprouts", 43, 3.4, 8.9, 0.3, 3.8, "vegetable", "Mini cabbage packed with fiber and vitamin K"),
    ("Cabbage", 25, 1.3, 5.8, 0.1, 2.5, "vegetable", "Crunchy veg rich in vitamin C and fiber"),
    ("Lettuce", 15, 1.4, 2.9, 0.2, 1.3, "vegetable", "Light, hydrating base for salads"),
    ("Celery", 16, 0.7, 3.0, 0.2, 1.6, "vegetable", "Crunchy low-cal veg with hydrating fiber"),
    ("Eggplant", 25, 1.0, 5.9, 0.2, 3.0, "vegetable", "Meaty veg rich in antioxidants"),
    ("Peas", 81, 5.4, 14.5, 0.4, 5.7, "vegetable", "Sweet veg with plant protein and fiber"),
    ("Corn", 96, 3.4, 21.0, 1.5, 2.4, "vegetable", "Sweet veg providing energizing carbs"),
    ("Beet", 43, 1.6, 9.6, 0.2, 2.8, "vegetable", "Earthy root veg that supports blood flow"),
    ("Radish", 16, 0.7, 3.4, 0.1, 1.6, "vegetable", "Peppery low-cal root veg, crisp texture"),
    ("Pumpkin", 26, 1.0, 6.5, 0.1, 0.5, "vegetable", "Low-cal squash rich in vitamin A"),
    ("Butternut Squash", 45, 1.0, 11.7, 0.1, 2.0, "vegetable", "Sweet winter squash high in vitamin A"),
    ("Bok Choy", 13, 1.5, 2.2, 0.2, 1.0, "vegetable", "Mild Asian green rich in vitamins A and C"),
    ("Sweet Corn", 86, 3.3, 19.0, 1.2, 2.0, "vegetable", "Sweet, fiber-containing veg for energy"),

    # --- FRUITS ---
    ("Banana", 89, 1.1, 22.8, 0.3, 2.6, "fruit", "Potassium-rich fruit that fuels workouts"),
    ("Apple", 52, 0.3, 13.8, 0.2, 2.4, "fruit", "Crisp fruit with fiber that supports fullness"),
    ("Blueberries", 57, 0.7, 14.5, 0.3, 2.4, "fruit", "Antioxidant-rich berry that supports brain health"),
    ("Avocado", 160, 2.0, 8.5, 14.7, 6.7, "fruit", "Creamy fruit rich in heart-healthy fats"),
    ("Orange", 47, 0.9, 11.8, 0.1, 2.4, "fruit", "Vitamin C rich citrus that boosts immunity"),
    ("Strawberries", 32, 0.7, 7.7, 0.3, 2.0, "fruit", "Low-cal berry loaded with vitamin C"),
    ("Grapes", 69, 0.7, 18.1, 0.2, 0.9, "fruit", "Sweet snack fruit with antioxidant polyphenols"),
    ("Mango", 60, 0.8, 15.0, 0.4, 1.6, "fruit", "Tropical fruit rich in vitamin A and C"),
    ("Pineapple", 50, 0.5, 13.1, 0.1, 1.4, "fruit", "Tangy fruit with digestive enzyme bromelain"),
    ("Watermelon", 30, 0.6, 7.6, 0.2, 0.4, "fruit", "Hydrating fruit that's naturally low calorie"),
    ("Raspberries", 52, 1.2, 11.9, 0.7, 6.5, "fruit", "Berry with one of the highest fiber contents"),
    ("Blackberries", 43, 1.4, 9.6, 0.5, 5.3, "fruit", "Dark berry rich in fiber and antioxidants"),
    ("Peach", 39, 0.9, 9.5, 0.3, 1.5, "fruit", "Juicy stone fruit with vitamin C"),
    ("Pear", 57, 0.4, 15.2, 0.1, 3.1, "fruit", "Fiber-rich fruit that supports digestion"),
    ("Kiwi", 61, 1.1, 14.7, 0.5, 3.0, "fruit", "Tangy fruit packing more vitamin C than an orange"),
    ("Lemon", 29, 1.1, 9.3, 0.3, 2.8, "fruit", "Zesty citrus rich in vitamin C"),
    ("Lime", 30, 0.7, 10.5, 0.2, 2.8, "fruit", "Tart citrus that brightens dishes with vitamin C"),
    ("Dates", 277, 1.8, 75.0, 0.2, 6.7, "fruit", "Naturally sweet fruit that's a quick energy source"),
    ("Raisins", 299, 3.1, 79.2, 0.5, 3.7, "fruit", "Concentrated dried fruit, energy-dense snack"),
    ("Cherries", 63, 1.1, 16.0, 0.2, 2.1, "fruit", "Sweet fruit with anti-inflammatory antioxidants"),
    ("Pomegranate", 83, 1.7, 18.7, 1.2, 4.0, "fruit", "Jewel-toned fruit rich in polyphenol antioxidants"),

    # --- DAIRY ---
    ("Milk (Whole)", 61, 3.2, 4.8, 3.3, 0.0, "dairy", "Calcium-rich dairy that supports bone health"),
    ("Milk (2%)", 50, 3.4, 4.9, 2.0, 0.0, "dairy", "Reduced-fat dairy with calcium and vitamin D"),
    ("Cheddar Cheese", 403, 25.0, 1.3, 33.0, 0.0, "dairy", "Sharp cheese rich in calcium and protein"),
    ("Mozzarella Cheese", 280, 22.0, 2.2, 17.0, 0.0, "dairy", "Mild melty cheese with good protein content"),
    ("Butter", 717, 0.9, 0.1, 81.1, 0.0, "dairy", "Rich dairy fat, best used in moderation"),
    ("Cream Cheese", 342, 6.0, 4.1, 34.0, 0.0, "dairy", "Creamy spread, a source of calcium"),
    ("Parmesan Cheese", 431, 38.5, 4.1, 29.0, 0.0, "dairy", "Hard cheese packed with protein and calcium"),
    ("Sour Cream", 198, 2.4, 4.6, 19.0, 0.0, "dairy", "Tangy dairy topping rich in calcium"),
    ("Heavy Cream", 340, 2.1, 2.8, 36.1, 0.0, "dairy", "Rich dairy fat for creamy, indulgent dishes"),
    ("Ricotta Cheese", 174, 11.3, 3.0, 13.0, 0.0, "dairy", "Soft cheese with a good protein-to-fat ratio"),
    ("Feta Cheese", 264, 14.2, 4.1, 21.3, 0.0, "dairy", "Tangy cheese rich in calcium and protein"),
    ("Plain Yogurt", 61, 3.5, 4.7, 3.3, 0.0, "dairy", "Probiotic dairy that supports gut health"),

    # --- FATS / OILS ---
    ("Olive Oil", 884, 0.0, 0.0, 100.0, 0.0, "fat", "Heart-healthy monounsaturated fat"),
    ("Coconut Oil", 862, 0.0, 0.0, 99.1, 0.0, "fat", "Saturated plant fat, stable for high-heat cooking"),
    ("Avocado Oil", 884, 0.0, 0.0, 100.0, 0.0, "fat", "Neutral oil rich in monounsaturated fat"),
    ("Almonds", 579, 21.2, 21.6, 49.9, 12.5, "fat", "Crunchy nut high in vitamin E and healthy fat"),
    ("Peanut Butter", 588, 25.1, 20.0, 50.4, 6.0, "fat", "Creamy spread with protein and healthy fats"),
    ("Almond Butter", 614, 21.0, 19.0, 55.5, 10.3, "fat", "Nutty spread rich in vitamin E and fiber"),
    ("Chia Seeds", 486, 16.5, 42.1, 30.7, 34.4, "fat", "Tiny seed with huge omega-3 and fiber content"),
    ("Walnuts", 654, 15.2, 13.7, 65.2, 6.7, "fat", "Nut rich in plant-based omega-3 fats"),
    ("Flaxseed", 534, 18.3, 28.9, 42.2, 27.3, "fat", "Ground seed high in omega-3s and lignans"),
    ("Cashews", 553, 18.2, 30.2, 43.9, 3.3, "fat", "Creamy nut with magnesium and healthy fat"),
    ("Pumpkin Seeds", 559, 30.2, 10.7, 49.0, 6.0, "fat", "Seed rich in magnesium and plant protein"),
    ("Sunflower Seeds", 584, 20.8, 20.0, 51.5, 8.6, "fat", "Seed packed with vitamin E and healthy fat"),
    ("Sesame Oil", 884, 0.0, 0.0, 100.0, 0.0, "fat", "Nutty oil with antioxidant compounds"),
    ("Tahini", 595, 17.0, 21.2, 53.8, 9.3, "fat", "Sesame paste rich in healthy fats and minerals"),
    ("Pistachios", 560, 20.2, 27.2, 45.3, 10.6, "fat", "Nut high in protein and antioxidants"),

    # --- OTHER ---
    ("Honey", 304, 0.3, 82.4, 0.0, 0.2, "other", "Natural sweetener with trace antioxidants"),
    ("Sugar (White)", 387, 0.0, 100.0, 0.0, 0.0, "other", "Pure sweetener, best used sparingly"),
    ("Salt", 0, 0.0, 0.0, 0.0, 0.0, "other", "Mineral seasoning, use in moderation for sodium"),
    ("Soy Sauce", 53, 8.1, 4.9, 0.6, 0.8, "other", "Savory condiment adding umami depth"),
    ("Black Pepper", 251, 10.4, 63.9, 3.3, 25.3, "other", "Pungent spice with digestive benefits"),
    ("Cinnamon", 247, 4.0, 80.6, 1.2, 53.1, "other", "Warm spice that may help regulate blood sugar"),
    ("Vinegar (Apple Cider)", 21, 0.0, 0.9, 0.0, 0.0, "other", "Tangy condiment linked to blood sugar support"),
    ("Maple Syrup", 260, 0.0, 67.0, 0.1, 0.0, "other", "Natural sweetener with trace minerals"),
    ("Mustard", 66, 4.4, 5.8, 4.0, 3.3, "other", "Tangy condiment, low in calories"),
    ("Ketchup", 101, 1.2, 25.8, 0.2, 0.4, "other", "Sweet-tangy condiment, use in moderation"),
    ("Mayonnaise", 680, 1.0, 0.6, 75.0, 0.0, "other", "Creamy condiment, calorie-dense so use sparingly"),
    ("Vanilla Extract", 288, 0.1, 12.7, 0.1, 0.0, "other", "Aromatic flavoring used in small amounts"),
    ("Baking Powder", 53, 0.0, 27.7, 0.0, 0.2, "other", "Leavening agent used in small quantities"),
    ("Cocoa Powder", 228, 19.6, 57.9, 13.7, 37.0, "other", "Antioxidant-rich flavoring high in fiber"),
    ("Dark Chocolate", 546, 7.8, 45.9, 31.3, 11.0, "other", "Antioxidant-rich treat, best in moderation"),
    ("Vegetable Broth", 5, 0.3, 0.9, 0.1, 0.0, "other", "Low-calorie base that adds savory flavor"),
    ("Chicken Broth", 4, 0.6, 0.3, 0.1, 0.0, "other", "Light savory base rich in flavor"),
]

# sanity: unique names
_names = [row[0] for row in INGREDIENTS]
assert len(_names) == len(set(_names)), "Duplicate ingredient names found!"

VALID_CATEGORIES = {"protein", "carb", "vegetable", "fruit", "dairy", "fat", "other"}
for row in INGREDIENTS:
    assert row[6] in VALID_CATEGORIES, f"Bad category for {row[0]}: {row[6]}"

# Lookup dict: name -> nutrition per 100g
NUTRI = {row[0]: {
    "calories": row[1], "protein": row[2], "carbs": row[3], "fat": row[4], "fiber": row[5]
} for row in INGREDIENTS}


def write_ingredients_csv():
    with open(ING_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        writer.writerow([
            "ingredient_name", "calories_per_100g", "protein_g", "carbs_g",
            "fat_g", "fiber_g", "category", "benefit_blurb"
        ])
        for name, cal, prot, carb, fat, fiber, cat, blurb in INGREDIENTS:
            writer.writerow([
                name,
                cal,
                f"{prot:.1f}",
                f"{carb:.1f}",
                f"{fat:.1f}",
                f"{fiber:.1f}",
                cat,
                blurb,
            ])
    print(f"Wrote {len(INGREDIENTS)} ingredient rows to {ING_PATH}")


# ---------------------------------------------------------------------------
# 2. RECIPES TABLE
# ---------------------------------------------------------------------------
# Each recipe: name, [(ingredient_name, grams), ...], cuisine, meal_type, prep_time_minutes

RECIPES_RAW = [
    # ---------------- BREAKFAST (~48 recipes, ~22%) ----------------
    ("Veggie Scramble with Spinach", [("Eggs", 150), ("Spinach", 40), ("Onion", 30), ("Bell Pepper", 30), ("Olive Oil", 10), ("Salt", 1)], "American", "breakfast", 12),
    ("Greek Yogurt Berry Bowl", [("Greek Yogurt", 200), ("Blueberries", 60), ("Strawberries", 60), ("Honey", 15), ("Almonds", 15)], "American", "breakfast", 5),
    ("Classic Oatmeal with Banana", [("Oats (Rolled Oats)", 60), ("Milk (2%)", 150), ("Banana", 100), ("Cinnamon", 2), ("Honey", 10)], "American", "breakfast", 10),
    ("Avocado Toast", [("Whole Wheat Bread", 70), ("Avocado", 100), ("Lemon", 10), ("Salt", 1), ("Black Pepper", 1)], "American", "breakfast", 8),
    ("Bagel with Cream Cheese", [("Bagel", 90), ("Cream Cheese", 40), ("Tomato", 30)], "American", "breakfast", 5),
    ("Protein Pancakes", [("Eggs", 100), ("Oats (Rolled Oats)", 60), ("Banana", 80), ("Whey Protein Powder", 30), ("Maple Syrup", 20)], "American", "breakfast", 15),
    ("Breakfast Burrito", [("Eggs", 120), ("Tortilla (Flour)", 60), ("Black Beans", 60), ("Cheddar Cheese", 30), ("Bell Pepper", 30), ("Onion", 20)], "Mexican", "breakfast", 15),
    ("Shakshuka", [("Eggs", 120), ("Tomato", 200), ("Onion", 50), ("Bell Pepper", 50), ("Garlic", 6), ("Olive Oil", 15), ("Feta Cheese", 30)], "Middle Eastern", "breakfast", 25),
    ("Smoothie Bowl", [("Banana", 100), ("Blueberries", 80), ("Greek Yogurt", 120), ("Chia Seeds", 15), ("Almond Butter", 15)], "American", "breakfast", 8),
    ("Cottage Cheese with Peaches", [("Cottage Cheese", 200), ("Peach", 120), ("Honey", 10), ("Walnuts", 15)], "American", "breakfast", 5),
    ("Whole Wheat Waffles", [("Whole Wheat Flour", 100), ("Eggs", 60), ("Milk (2%)", 120), ("Butter", 15), ("Maple Syrup", 20)], "American", "breakfast", 15),
    ("Breakfast Quesadilla", [("Tortilla (Flour)", 60), ("Eggs", 100), ("Cheddar Cheese", 40), ("Ham", 40)], "Mexican", "breakfast", 10),
    ("Chia Pudding", [("Chia Seeds", 40), ("Milk (2%)", 200), ("Honey", 15), ("Raspberries", 50)], "American", "breakfast", 5),
    ("French Toast", [("White Bread", 90), ("Eggs", 100), ("Milk (2%)", 60), ("Cinnamon", 2), ("Maple Syrup", 20), ("Butter", 10)], "French", "breakfast", 15),
    ("Turkey Bacon and Eggs", [("Bacon", 40), ("Eggs", 120), ("Whole Wheat Bread", 60)], "American", "breakfast", 12),
    ("Mango Yogurt Parfait", [("Plain Yogurt", 180), ("Mango", 100), ("Oats (Rolled Oats)", 30), ("Honey", 10)], "Indian", "breakfast", 5),
    ("Vegetable Tofu Scramble", [("Tofu", 150), ("Spinach", 40), ("Mushroom", 50), ("Onion", 30), ("Olive Oil", 10), ("Black Pepper", 1)], "American", "breakfast", 12),
    ("Buckwheat Porridge", [("Buckwheat", 60), ("Milk (2%)", 180), ("Blueberries", 50), ("Honey", 10)], "Eastern European", "breakfast", 15),
    ("Egg White Veggie Omelet", [("Egg Whites", 180), ("Spinach", 40), ("Mushroom", 40), ("Tomato", 40), ("Feta Cheese", 25)], "Mediterranean", "breakfast", 10),
    ("Peanut Butter Banana Toast", [("Whole Wheat Bread", 70), ("Peanut Butter", 30), ("Banana", 100), ("Cinnamon", 1)], "American", "breakfast", 5),
    ("Breakfast Polenta with Berries", [("Cornmeal/Polenta", 60), ("Milk (2%)", 150), ("Blueberries", 60), ("Maple Syrup", 15)], "Italian", "breakfast", 15),
    ("Salmon and Egg Breakfast Plate", [("Salmon", 80), ("Eggs", 100), ("Cucumber", 40), ("Lemon", 10)], "Scandinavian", "breakfast", 12),
    ("Ricotta Toast with Honey", [("Whole Wheat Bread", 70), ("Ricotta Cheese", 80), ("Honey", 15), ("Walnuts", 15)], "Italian", "breakfast", 6),
    ("Breakfast Burrito Bowl", [("Black Beans", 100), ("Eggs", 100), ("Avocado", 60), ("Tomato", 40), ("Corn", 50)], "Mexican", "breakfast", 15),
    ("Apple Cinnamon Oatmeal", [("Oats (Rolled Oats)", 60), ("Apple", 100), ("Milk (2%)", 150), ("Cinnamon", 2), ("Raisins", 15)], "American", "breakfast", 12),
    ("Kale and Feta Egg Muffins", [("Eggs", 150), ("Kale", 40), ("Feta Cheese", 30), ("Onion", 20)], "Mediterranean", "breakfast", 20),
    ("Cocoa Overnight Oats", [("Oats (Rolled Oats)", 60), ("Milk (2%)", 150), ("Cocoa Powder", 10), ("Banana", 80), ("Honey", 10)], "American", "breakfast", 8),
    ("Breakfast Hash with Sweet Potato", [("Sweet Potato", 150), ("Eggs", 100), ("Onion", 30), ("Bell Pepper", 30), ("Olive Oil", 10)], "American", "breakfast", 20),
    ("Muesli with Milk", [("Oats (Rolled Oats)", 60), ("Almonds", 20), ("Raisins", 20), ("Milk (2%)", 180)], "European", "breakfast", 5),
    ("Spinach and Mushroom Frittata", [("Eggs", 200), ("Spinach", 50), ("Mushroom", 60), ("Parmesan Cheese", 20), ("Olive Oil", 10)], "Italian", "breakfast", 25),
    ("Pumpkin Spice Oatmeal", [("Oats (Rolled Oats)", 60), ("Pumpkin", 80), ("Milk (2%)", 150), ("Cinnamon", 2), ("Maple Syrup", 15)], "American", "breakfast", 12),
    ("Smoked Salmon Bagel", [("Bagel", 90), ("Salmon", 60), ("Cream Cheese", 30), ("Cucumber", 30), ("Lemon", 5)], "American", "breakfast", 8),
    ("Tropical Fruit Salad", [("Mango", 100), ("Pineapple", 100), ("Kiwi", 80), ("Lime", 10)], "Caribbean", "breakfast", 10),
    ("Cinnamon Raisin Bagel", [("Bagel", 90), ("Cream Cheese", 30), ("Raisins", 20), ("Cinnamon", 1)], "American", "breakfast", 5),
    ("Veggie Breakfast Wrap", [("Tortilla (Flour)", 60), ("Eggs", 100), ("Spinach", 30), ("Tomato", 30), ("Cheddar Cheese", 25)], "American", "breakfast", 10),
    ("Barley Porridge with Fruit", [("Barley", 60), ("Milk (2%)", 150), ("Apple", 80), ("Honey", 10)], "European", "breakfast", 20),
    ("Egg and Avocado Salad Cups", [("Eggs", 150), ("Avocado", 80), ("Lettuce", 30), ("Lemon", 10)], "American", "breakfast", 10),
    ("Banana Walnut Muffuletta Toast", [("Whole Wheat Bread", 70), ("Banana", 90), ("Walnuts", 20), ("Honey", 10)], "American", "breakfast", 6),
    ("Sunrise Smoothie", [("Banana", 100), ("Orange", 100), ("Greek Yogurt", 120), ("Honey", 10)], "American", "breakfast", 5),
    ("Chorizo-Style Turkey Breakfast Skillet", [("Ground Turkey", 100), ("Eggs", 100), ("Bell Pepper", 40), ("Onion", 30), ("Olive Oil", 10)], "Mexican", "breakfast", 18),
    ("Cornbread with Butter", [("Cornmeal/Polenta", 80), ("Eggs", 60), ("Milk (2%)", 100), ("Butter", 20), ("Honey", 10)], "American", "breakfast", 25),
    ("Dates and Almond Butter Toast", [("Whole Wheat Bread", 70), ("Almond Butter", 25), ("Dates", 30)], "Middle Eastern", "breakfast", 5),
    ("Pistachio Yogurt Bowl", [("Plain Yogurt", 180), ("Pistachios", 25), ("Honey", 15), ("Pomegranate", 40)], "Middle Eastern", "breakfast", 6),
    ("Broccoli Cheddar Egg Bake", [("Eggs", 180), ("Broccoli", 60), ("Cheddar Cheese", 40), ("Milk (2%)", 40)], "American", "breakfast", 25),
    ("Rice Porridge (Congee)", [("White Rice", 60), ("Chicken Broth", 250), ("Ginger", 5), ("Egg Whites", 60)], "Chinese", "breakfast", 30),
    ("Fig and Ricotta Toast", [("Whole Wheat Bread", 70), ("Ricotta Cheese", 70), ("Honey", 12), ("Walnuts", 15)], "Italian", "breakfast", 6),
    ("Turkey Sausage Breakfast Bowl", [("Ground Turkey", 100), ("Sweet Potato", 100), ("Spinach", 40), ("Olive Oil", 10)], "American", "breakfast", 20),
]

# NOTE: "Ginger" used once above but not in table; replace with Garlic-free approach -> fix below.

LUNCH = [
    ("Grilled Chicken Caesar Salad", [("Chicken Breast", 150), ("Lettuce", 100), ("Parmesan Cheese", 20), ("Olive Oil", 15), ("White Bread", 30)], "American", "lunch", 20),
    ("Turkey and Avocado Wrap", [("Tortilla (Flour)", 70), ("Turkey Breast", 100), ("Avocado", 60), ("Lettuce", 30), ("Tomato", 30)], "American", "lunch", 10),
    ("Quinoa Chickpea Salad", [("Quinoa", 120), ("Chickpeas", 100), ("Cucumber", 60), ("Tomato", 60), ("Feta Cheese", 40), ("Olive Oil", 15)], "Mediterranean", "lunch", 20),
    ("Chicken Burrito Bowl", [("Chicken Breast", 150), ("Brown Rice", 150), ("Black Beans", 80), ("Corn", 50), ("Avocado", 50), ("Tomato", 40)], "Mexican", "lunch", 25),
    ("Tuna Salad Sandwich", [("Tuna", 120), ("Whole Wheat Bread", 70), ("Mayonnaise", 20), ("Celery", 30), ("Lettuce", 20)], "American", "lunch", 10),
    ("Greek Salad with Feta", [("Cucumber", 100), ("Tomato", 100), ("Feta Cheese", 60), ("Onion", 30), ("Olive Oil", 15), ("Kidney Beans", 60)], "Greek", "lunch", 12),
    ("Beef and Vegetable Stir Fry", [("Ground Beef (Lean)", 150), ("Broccoli", 80), ("Carrots", 50), ("Bell Pepper", 50), ("Soy Sauce", 15), ("Sesame Oil", 10)], "Chinese", "lunch", 20),
    ("Lentil Soup", [("Lentils", 150), ("Carrots", 60), ("Onion", 50), ("Celery", 40), ("Vegetable Broth", 300), ("Olive Oil", 10)], "Mediterranean", "lunch", 35),
    ("Falafel Wrap", [("Chickpeas", 150), ("Tortilla (Flour)", 70), ("Lettuce", 40), ("Tomato", 40), ("Tahini", 20)], "Middle Eastern", "lunch", 25),
    ("Chicken Caesar Wrap", [("Chicken Breast", 130), ("Tortilla (Flour)", 70), ("Lettuce", 40), ("Parmesan Cheese", 20)], "American", "lunch", 12),
    ("Shrimp Tacos", [("Shrimp", 150), ("Tortilla (Corn)", 60), ("Cabbage", 50), ("Lime", 10), ("Avocado", 40)], "Mexican", "lunch", 18),
    ("Mediterranean Couscous Bowl", [("Couscous", 120), ("Chickpeas", 80), ("Cucumber", 60), ("Tomato", 60), ("Olive Oil", 15), ("Feta Cheese", 30)], "Mediterranean", "lunch", 15),
    ("Turkey Chili", [("Ground Turkey", 150), ("Kidney Beans", 100), ("Tomato", 120), ("Onion", 50), ("Bell Pepper", 40)], "American", "lunch", 35),
    ("Vietnamese Rice Noodle Salad", [("Rice Noodles", 120), ("Shrimp", 100), ("Carrots", 50), ("Cucumber", 50), ("Lime", 10), ("Peanut Butter", 15)], "Thai", "lunch", 20),
    ("Chicken Quinoa Power Bowl", [("Chicken Breast", 150), ("Quinoa", 120), ("Spinach", 50), ("Avocado", 50), ("Tomato", 40)], "American", "lunch", 25),
    ("Egg Salad Sandwich", [("Eggs", 150), ("Whole Wheat Bread", 70), ("Mayonnaise", 20), ("Celery", 20)], "American", "lunch", 10),
    ("Black Bean and Corn Salad", [("Black Beans", 120), ("Corn", 80), ("Bell Pepper", 50), ("Onion", 30), ("Lime", 10), ("Olive Oil", 10)], "Mexican", "lunch", 10),
    ("Chicken Noodle Soup", [("Chicken Breast", 100), ("Rice Noodles", 80), ("Carrots", 50), ("Celery", 40), ("Chicken Broth", 300)], "American", "lunch", 30),
    ("Caprese Sandwich", [("White Bread", 80), ("Tomato", 80), ("Mozzarella Cheese", 60), ("Olive Oil", 10)], "Italian", "lunch", 8),
    ("Pork Tenderloin with Roasted Vegetables", [("Pork Tenderloin", 150), ("Broccoli", 80), ("Carrots", 60), ("Olive Oil", 15)], "American", "lunch", 35),
    ("Chickpea Curry Bowl", [("Chickpeas", 150), ("Brown Rice", 130), ("Onion", 40), ("Tomato", 60), ("Coconut Oil", 15)], "Indian", "lunch", 30),
    ("Cobb Salad", [("Chicken Breast", 120), ("Eggs", 60), ("Bacon", 30), ("Lettuce", 80), ("Avocado", 50), ("Cheddar Cheese", 30)], "American", "lunch", 20),
    ("Miso Salmon with Rice", [("Salmon", 150), ("White Rice", 130), ("Bok Choy", 60), ("Soy Sauce", 10), ("Sesame Oil", 8)], "Japanese", "lunch", 25),
    ("Tempeh Buddha Bowl", [("Tempeh", 120), ("Brown Rice", 130), ("Kale", 50), ("Carrots", 50), ("Tahini", 15)], "American", "lunch", 25),
    ("Chicken Pesto Pasta", [("Chicken Breast", 130), ("Whole Wheat Pasta", 130), ("Olive Oil", 15), ("Parmesan Cheese", 25), ("Tomato", 50)], "Italian", "lunch", 22),
    ("Turkey Club Sandwich", [("Turkey Breast", 100), ("Bacon", 30), ("Whole Wheat Bread", 80), ("Lettuce", 30), ("Tomato", 30), ("Mayonnaise", 15)], "American", "lunch", 12),
    ("Beef Barley Soup", [("Ground Beef (Lean)", 120), ("Barley", 80), ("Carrots", 60), ("Celery", 40), ("Vegetable Broth", 300)], "American", "lunch", 40),
    ("Edamame Rice Bowl", [("Edamame", 120), ("Brown Rice", 130), ("Carrots", 50), ("Soy Sauce", 10), ("Sesame Oil", 8)], "Japanese", "lunch", 15),
    ("Cauliflower Rice Chicken Bowl", [("Chicken Breast", 150), ("Cauliflower", 150), ("Bell Pepper", 50), ("Olive Oil", 12)], "American", "lunch", 20),
    ("Shrimp and Avocado Salad", [("Shrimp", 130), ("Avocado", 70), ("Lettuce", 80), ("Tomato", 50), ("Lime", 10)], "Mexican", "lunch", 15),
    ("Grilled Cheese and Tomato Soup", [("White Bread", 80), ("Cheddar Cheese", 60), ("Butter", 10), ("Tomato", 150)], "American", "lunch", 15),
    ("Moroccan Chickpea Stew", [("Chickpeas", 150), ("Sweet Potato", 100), ("Tomato", 100), ("Onion", 40), ("Cinnamon", 2)], "Middle Eastern", "lunch", 35),
    ("Salmon Salad with Quinoa", [("Salmon", 130), ("Quinoa", 100), ("Spinach", 50), ("Lemon", 10), ("Olive Oil", 12)], "Mediterranean", "lunch", 20),
    ("Ham and Cheese Sandwich", [("Ham", 90), ("Cheddar Cheese", 40), ("White Bread", 80), ("Mustard", 10)], "American", "lunch", 8),
    ("Thai Peanut Chicken Salad", [("Chicken Breast", 140), ("Cabbage", 80), ("Carrots", 50), ("Peanut Butter", 20), ("Lime", 10)], "Thai", "lunch", 18),
    ("Vegetarian Chili", [("Black Beans", 120), ("Kidney Beans", 100), ("Tomato", 120), ("Onion", 50), ("Bell Pepper", 40)], "American", "lunch", 35),
    ("Cod and Vegetable Bake", [("Cod", 150), ("Zucchini", 70), ("Tomato", 60), ("Olive Oil", 12)], "Mediterranean", "lunch", 25),
    ("Chicken Fajita Bowl", [("Chicken Breast", 150), ("Bell Pepper", 70), ("Onion", 50), ("Brown Rice", 120), ("Lime", 10)], "Mexican", "lunch", 20),
    ("Butternut Squash Soup", [("Butternut Squash", 200), ("Onion", 40), ("Vegetable Broth", 250), ("Heavy Cream", 30)], "American", "lunch", 30),
    ("Turkey Meatball Sub", [("Ground Turkey", 150), ("White Bread", 80), ("Tomato", 60), ("Mozzarella Cheese", 40)], "Italian", "lunch", 25),
    ("Tofu Stir Fry Bowl", [("Tofu", 150), ("Broccoli", 80), ("Carrots", 50), ("Brown Rice", 120), ("Soy Sauce", 12)], "Chinese", "lunch", 20),
    ("Spinach Feta Wrap", [("Tortilla (Flour)", 70), ("Spinach", 50), ("Feta Cheese", 40), ("Tomato", 40)], "Mediterranean", "lunch", 8),
    ("Chicken Tortilla Soup", [("Chicken Breast", 130), ("Tortilla (Corn)", 40), ("Tomato", 100), ("Corn", 50), ("Chicken Broth", 250)], "Mexican", "lunch", 30),
    ("Roast Beef Sandwich", [("Ground Beef (Lean)", 120), ("White Bread", 80), ("Lettuce", 30), ("Mustard", 10)], "American", "lunch", 20),
    ("Salmon Poke Bowl", [("Salmon", 140), ("White Rice", 130), ("Cucumber", 50), ("Avocado", 50), ("Soy Sauce", 10)], "Japanese", "lunch", 15),
    ("Barley Vegetable Salad", [("Barley", 100), ("Cucumber", 60), ("Tomato", 60), ("Feta Cheese", 30), ("Olive Oil", 12)], "Mediterranean", "lunch", 20),
    ("Chicken Shawarma Bowl", [("Chicken Thigh", 150), ("Couscous", 100), ("Cucumber", 50), ("Tomato", 50), ("Tahini", 15)], "Middle Eastern", "lunch", 25),
    ("Southwest Black Bean Bowl", [("Black Beans", 130), ("Brown Rice", 120), ("Corn", 60), ("Avocado", 50), ("Lime", 10)], "Mexican", "lunch", 15),
    ("Pesto Zucchini Noodles with Shrimp", [("Zucchini", 150), ("Shrimp", 130), ("Olive Oil", 15), ("Parmesan Cheese", 20)], "Italian", "lunch", 18),
    ("Chicken and Rice Soup", [("Chicken Breast", 100), ("White Rice", 80), ("Carrots", 50), ("Celery", 40), ("Chicken Broth", 300)], "American", "lunch", 30),
    ("Steak Salad", [("Ground Beef (Lean)", 150), ("Lettuce", 100), ("Tomato", 50), ("Bell Pepper", 40), ("Olive Oil", 12)], "American", "lunch", 20),
    ("Vegetable Fried Rice", [("White Rice", 150), ("Peas", 50), ("Carrots", 40), ("Eggs", 60), ("Soy Sauce", 12), ("Sesame Oil", 8)], "Chinese", "lunch", 15),
    ("Hummus and Veggie Plate", [("Chickpeas", 130), ("Cucumber", 60), ("Carrots", 60), ("Bell Pepper", 50), ("Olive Oil", 12)], "Middle Eastern", "lunch", 10),
    ("Turkey Lettuce Wraps", [("Ground Turkey", 150), ("Lettuce", 60), ("Carrots", 40), ("Soy Sauce", 10)], "Asian", "lunch", 15),
    ("Baked Tilapia with Quinoa", [("Tilapia", 150), ("Quinoa", 110), ("Asparagus", 70), ("Olive Oil", 12)], "American", "lunch", 25),
    ("Chicken Waldorf Salad", [("Chicken Breast", 130), ("Apple", 80), ("Walnuts", 20), ("Lettuce", 60), ("Greek Yogurt", 40)], "American", "lunch", 15),
    ("Vegetable Barley Stew", [("Barley", 90), ("Carrots", 60), ("Celery", 40), ("Onion", 40), ("Vegetable Broth", 300)], "European", "lunch", 40),
    ("Buffalo Chicken Wrap", [("Chicken Breast", 140), ("Tortilla (Flour)", 70), ("Lettuce", 40), ("Cheddar Cheese", 30)], "American", "lunch", 15),
]

DINNER = [
    ("Baked Salmon with Asparagus", [("Salmon", 180), ("Asparagus", 100), ("Olive Oil", 15), ("Lemon", 15)], "American", "dinner", 25),
    ("Spaghetti with Turkey Meatballs", [("Whole Wheat Pasta", 150), ("Ground Turkey", 150), ("Tomato", 150), ("Parmesan Cheese", 25), ("Garlic", 6)], "Italian", "dinner", 35),
    ("Beef Stir Fry with Brown Rice", [("Ground Beef (Lean)", 160), ("Brown Rice", 150), ("Broccoli", 80), ("Bell Pepper", 50), ("Soy Sauce", 15)], "Chinese", "dinner", 25),
    ("Chicken Tikka Masala", [("Chicken Thigh", 180), ("White Rice", 150), ("Tomato", 100), ("Heavy Cream", 40), ("Garlic", 6)], "Indian", "dinner", 40),
    ("Grilled Steak with Sweet Potato", [("Ground Beef (Lean)", 200), ("Sweet Potato", 150), ("Green Beans", 80), ("Butter", 10)], "American", "dinner", 30),
    ("Shrimp Scampi", [("Shrimp", 180), ("White Pasta", 150), ("Garlic", 8), ("Butter", 20), ("Olive Oil", 12)], "Italian", "dinner", 20),
    ("Roast Chicken with Vegetables", [("Chicken Thigh", 200), ("Carrots", 80), ("Potato", 120), ("Onion", 50), ("Olive Oil", 15)], "American", "dinner", 60),
    ("Beef Tacos", [("Ground Beef (Lean)", 160), ("Tortilla (Corn)", 80), ("Cheddar Cheese", 40), ("Lettuce", 40), ("Tomato", 40)], "Mexican", "dinner", 25),
    ("Pork Chops with Mashed Potato", [("Pork Tenderloin", 180), ("Potato", 180), ("Butter", 15), ("Green Beans", 70)], "American", "dinner", 35),
    ("Vegetable Curry with Rice", [("Chickpeas", 130), ("Cauliflower", 100), ("White Rice", 150), ("Coconut Oil", 15), ("Onion", 40)], "Indian", "dinner", 35),
    ("Baked Cod with Quinoa Pilaf", [("Cod", 180), ("Quinoa", 130), ("Spinach", 60), ("Olive Oil", 12)], "Mediterranean", "dinner", 30),
    ("Chicken Parmesan", [("Chicken Breast", 180), ("Whole Wheat Pasta", 130), ("Mozzarella Cheese", 50), ("Tomato", 100)], "Italian", "dinner", 40),
    ("Beef and Broccoli", [("Ground Beef (Lean)", 170), ("Broccoli", 100), ("White Rice", 130), ("Soy Sauce", 15), ("Sesame Oil", 10)], "Chinese", "dinner", 25),
    ("Salmon Teriyaki Bowl", [("Salmon", 170), ("White Rice", 140), ("Broccoli", 70), ("Soy Sauce", 15), ("Maple Syrup", 10)], "Japanese", "dinner", 25),
    ("Turkey Meatloaf with Green Beans", [("Ground Turkey", 200), ("Green Beans", 100), ("Ketchup", 20), ("Whole Wheat Flour", 20)], "American", "dinner", 55),
    ("Lamb-Style Beef Curry", [("Ground Beef (Lean)", 180), ("White Rice", 140), ("Onion", 50), ("Tomato", 80), ("Coconut Oil", 12)], "Indian", "dinner", 45),
    ("Vegetable Lasagna", [("Whole Wheat Pasta", 130), ("Zucchini", 80), ("Ricotta Cheese", 100), ("Mozzarella Cheese", 60), ("Tomato", 120)], "Italian", "dinner", 55),
    ("Chicken Fried Rice", [("Chicken Breast", 150), ("White Rice", 150), ("Peas", 50), ("Eggs", 60), ("Soy Sauce", 15)], "Chinese", "dinner", 25),
    ("Baked Tilapia Tacos", [("Tilapia", 160), ("Tortilla (Corn)", 70), ("Cabbage", 50), ("Avocado", 50), ("Lime", 10)], "Mexican", "dinner", 25),
    ("Beef Bourguignon", [("Ground Beef (Lean)", 200), ("Carrots", 80), ("Onion", 50), ("Potato", 100), ("Vegetable Broth", 200)], "French", "dinner", 90),
    ("Chickpea and Spinach Stew", [("Chickpeas", 160), ("Spinach", 80), ("Tomato", 100), ("Onion", 40), ("Olive Oil", 12)], "Middle Eastern", "dinner", 35),
    ("Grilled Salmon with Couscous", [("Salmon", 170), ("Couscous", 130), ("Zucchini", 70), ("Lemon", 10)], "Mediterranean", "dinner", 25),
    ("Chicken Alfredo Pasta", [("Chicken Breast", 160), ("Whole Wheat Pasta", 140), ("Heavy Cream", 60), ("Parmesan Cheese", 30), ("Butter", 15)], "Italian", "dinner", 30),
    ("Turkey Chili with Cornbread", [("Ground Turkey", 170), ("Kidney Beans", 100), ("Tomato", 100), ("Cornmeal/Polenta", 60)], "American", "dinner", 40),
    ("Duck Breast with Roasted Vegetables", [("Duck Breast", 170), ("Carrots", 70), ("Brussels Sprouts", 80), ("Olive Oil", 12)], "French", "dinner", 35),
    ("Baked Ziti", [("Whole Wheat Pasta", 150), ("Mozzarella Cheese", 60), ("Tomato", 120), ("Ricotta Cheese", 60), ("Ground Beef (Lean)", 120)], "Italian", "dinner", 45),
    ("Pad Thai", [("Rice Noodles", 150), ("Shrimp", 130), ("Eggs", 60), ("Peanut Butter", 20), ("Lime", 10), ("Bell Pepper", 50)], "Thai", "dinner", 25),
    ("Beef and Vegetable Kebabs", [("Ground Beef (Lean)", 180), ("Bell Pepper", 60), ("Onion", 50), ("Zucchini", 60), ("Olive Oil", 12)], "Middle Eastern", "dinner", 30),
    ("Baked Chicken Thighs with Rice", [("Chicken Thigh", 200), ("Brown Rice", 150), ("Green Beans", 80), ("Olive Oil", 12)], "American", "dinner", 45),
    ("Vegetable Paella", [("White Rice", 160), ("Bell Pepper", 60), ("Peas", 50), ("Tomato", 60), ("Olive Oil", 15), ("Shrimp", 100)], "Spanish", "dinner", 40),
    ("Coq au Vin Style Chicken", [("Chicken Thigh", 200), ("Mushroom", 80), ("Onion", 50), ("Carrots", 60), ("Vegetable Broth", 150)], "French", "dinner", 60),
    ("Sesame Ginger Salmon", [("Salmon", 170), ("Brown Rice", 140), ("Bok Choy", 70), ("Sesame Oil", 12), ("Soy Sauce", 12)], "Asian", "dinner", 25),
    ("Beef Enchiladas", [("Ground Beef (Lean)", 160), ("Tortilla (Corn)", 90), ("Cheddar Cheese", 50), ("Tomato", 80)], "Mexican", "dinner", 40),
    ("Miso Glazed Cod", [("Cod", 170), ("White Rice", 140), ("Bok Choy", 70), ("Soy Sauce", 12)], "Japanese", "dinner", 25),
    ("Vegetable Stir Fry with Tofu", [("Tofu", 170), ("Broccoli", 90), ("Carrots", 50), ("Bell Pepper", 50), ("Brown Rice", 140), ("Soy Sauce", 15)], "Chinese", "dinner", 25),
    ("Herb Roasted Turkey Breast", [("Turkey Breast", 200), ("Sweet Potato", 130), ("Green Beans", 80), ("Olive Oil", 12)], "American", "dinner", 50),
    ("Lentil Shepherd's Pie", [("Lentils", 160), ("Potato", 180), ("Carrots", 60), ("Onion", 40), ("Butter", 15)], "British", "dinner", 55),
    ("Grilled Shrimp Skewers with Quinoa", [("Shrimp", 160), ("Quinoa", 130), ("Bell Pepper", 60), ("Lime", 10), ("Olive Oil", 12)], "Mediterranean", "dinner", 25),
    ("Beef and Mushroom Stroganoff", [("Ground Beef (Lean)", 170), ("Mushroom", 90), ("White Pasta", 140), ("Sour Cream", 40)], "Eastern European", "dinner", 35),
    ("Baked Chicken Parmesan Zucchini Boats", [("Chicken Breast", 160), ("Zucchini", 150), ("Mozzarella Cheese", 50), ("Tomato", 80)], "Italian", "dinner", 40),
    ("Sweet and Sour Pork", [("Pork Tenderloin", 170), ("Pineapple", 80), ("Bell Pepper", 60), ("White Rice", 140), ("Ketchup", 20)], "Chinese", "dinner", 30),
    ("Spinach Stuffed Chicken Breast", [("Chicken Breast", 190), ("Spinach", 60), ("Feta Cheese", 40), ("Olive Oil", 10)], "Mediterranean", "dinner", 35),
    ("Butternut Squash Risotto", [("White Rice", 160), ("Butternut Squash", 120), ("Parmesan Cheese", 30), ("Butter", 15), ("Vegetable Broth", 200)], "Italian", "dinner", 40),
    ("Fish Curry with Rice", [("Tilapia", 170), ("White Rice", 150), ("Tomato", 80), ("Onion", 40), ("Coconut Oil", 15)], "Indian", "dinner", 35),
    ("Chicken Souvlaki with Couscous", [("Chicken Breast", 180), ("Couscous", 130), ("Cucumber", 60), ("Tomato", 50), ("Olive Oil", 12)], "Greek", "dinner", 30),
    ("Beef and Barley Stew", [("Ground Beef (Lean)", 180), ("Barley", 100), ("Carrots", 70), ("Celery", 40), ("Vegetable Broth", 250)], "American", "dinner", 75),
    ("Teriyaki Tofu with Vegetables", [("Tofu", 180), ("Brown Rice", 150), ("Broccoli", 80), ("Carrots", 50), ("Soy Sauce", 15), ("Maple Syrup", 10)], "Japanese", "dinner", 25),
    ("Chicken Marsala", [("Chicken Breast", 180), ("Mushroom", 90), ("White Pasta", 130), ("Butter", 15)], "Italian", "dinner", 35),
    ("Baked Ham with Roasted Vegetables", [("Ham", 180), ("Sweet Potato", 130), ("Brussels Sprouts", 80), ("Olive Oil", 12)], "American", "dinner", 45),
    ("Eggplant Parmesan", [("Eggplant", 200), ("Mozzarella Cheese", 60), ("Tomato", 120), ("Parmesan Cheese", 25), ("Olive Oil", 15)], "Italian", "dinner", 45),
    ("Salmon Cakes with Quinoa Salad", [("Salmon", 160), ("Quinoa", 120), ("Egg Whites", 40), ("Bell Pepper", 40)], "American", "dinner", 30),
    ("Vegetable Chow Mein", [("Rice Noodles", 150), ("Cabbage", 70), ("Carrots", 50), ("Bell Pepper", 50), ("Soy Sauce", 15), ("Sesame Oil", 10)], "Chinese", "dinner", 20),
    ("Beef Bulgogi with Rice", [("Ground Beef (Lean)", 180), ("White Rice", 140), ("Carrots", 50), ("Soy Sauce", 15), ("Sesame Oil", 10)], "Korean", "dinner", 25),
    ("Chicken and Vegetable Skewers", [("Chicken Breast", 180), ("Zucchini", 60), ("Bell Pepper", 60), ("Onion", 40), ("Olive Oil", 12)], "Mediterranean", "dinner", 30),
    ("Baked Halibut-Style Cod with Farro", [("Cod", 170), ("Farro", 120), ("Asparagus", 70), ("Olive Oil", 12)], "Mediterranean", "dinner", 35),
    ("Stuffed Bell Peppers", [("Ground Turkey", 160), ("Bell Pepper", 150), ("Brown Rice", 100), ("Tomato", 80), ("Cheddar Cheese", 30)], "American", "dinner", 45),
    ("Chicken Pot Pie Filling with Biscuit Top", [("Chicken Breast", 170), ("Carrots", 60), ("Peas", 50), ("Whole Wheat Flour", 40), ("Butter", 20), ("Milk (2%)", 60)], "American", "dinner", 50),
    ("Vegetable and Bean Stew", [("Kidney Beans", 130), ("Black Beans", 100), ("Tomato", 120), ("Carrots", 60), ("Onion", 40)], "Mexican", "dinner", 40),
    ("Pan Seared Duck with Cherries", [("Duck Breast", 180), ("Cherries", 80), ("Brown Rice", 120), ("Butter", 10)], "French", "dinner", 35),
    ("Pistachio Crusted Salmon", [("Salmon", 170), ("Pistachios", 30), ("Quinoa", 120), ("Asparagus", 70)], "Mediterranean", "dinner", 30),
    ("Chicken Vindaloo", [("Chicken Thigh", 190), ("White Rice", 150), ("Tomato", 90), ("Onion", 50), ("Coconut Oil", 12)], "Indian", "dinner", 45),
    ("Baked Salmon with Sweet Potato Mash", [("Salmon", 170), ("Sweet Potato", 160), ("Butter", 12), ("Green Beans", 70)], "American", "dinner", 35),
    ("Sausage and Peppers (Turkey)", [("Ground Turkey", 170), ("Bell Pepper", 100), ("Onion", 60), ("Olive Oil", 12), ("Whole Wheat Pasta", 100)], "Italian", "dinner", 30),
    ("Vegetable Ratatouille", [("Eggplant", 100), ("Zucchini", 100), ("Tomato", 120), ("Bell Pepper", 60), ("Olive Oil", 15)], "French", "dinner", 40),
    ("Ginger Beef with Bok Choy", [("Ground Beef (Lean)", 170), ("Bok Choy", 90), ("White Rice", 140), ("Soy Sauce", 15), ("Sesame Oil", 10)], "Chinese", "dinner", 25),
    ("Baked Chicken with Butternut Squash", [("Chicken Breast", 180), ("Butternut Squash", 130), ("Olive Oil", 12), ("Kale", 50)], "American", "dinner", 40),
    ("Slow Cooked Pork Stew", [("Pork Tenderloin", 180), ("Potato", 130), ("Carrots", 70), ("Onion", 50), ("Vegetable Broth", 200)], "American", "dinner", 90),
]

SNACK = [
    ("Apple Slices with Peanut Butter", [("Apple", 120), ("Peanut Butter", 25)], "American", "snack", 5),
    ("Mixed Nuts", [("Almonds", 20), ("Walnuts", 20), ("Cashews", 20)], "American", "snack", 2),
    ("Greek Yogurt with Honey", [("Greek Yogurt", 150), ("Honey", 12)], "American", "snack", 3),
    ("Hummus with Carrots", [("Chickpeas", 100), ("Tahini", 15), ("Olive Oil", 8), ("Carrots", 80)], "Middle Eastern", "snack", 8),
    ("Trail Mix", [("Raisins", 25), ("Almonds", 20), ("Dark Chocolate", 15), ("Pumpkin Seeds", 15)], "American", "snack", 3),
    ("Cottage Cheese with Pineapple", [("Cottage Cheese", 150), ("Pineapple", 80)], "American", "snack", 3),
    ("Edamame Snack Bowl", [("Edamame", 120), ("Salt", 1)], "Japanese", "snack", 8),
    ("Rice Cake with Almond Butter", [("Brown Rice", 30), ("Almond Butter", 20), ("Banana", 50)], "American", "snack", 3),
    ("Cheese and Crackers", [("Cheddar Cheese", 50), ("White Bread", 30)], "American", "snack", 3),
    ("Dark Chocolate and Almonds", [("Dark Chocolate", 25), ("Almonds", 20)], "American", "snack", 2),
    ("Veggie Sticks with Tzatziki-Style Yogurt Dip", [("Cucumber", 80), ("Bell Pepper", 60), ("Plain Yogurt", 60), ("Lemon", 5)], "Mediterranean", "snack", 8),
    ("Protein Shake", [("Whey Protein Powder", 35), ("Milk (2%)", 250), ("Banana", 60)], "American", "snack", 5),
    ("Roasted Chickpeas", [("Chickpeas", 130), ("Olive Oil", 10), ("Salt", 1)], "Mediterranean", "snack", 30),
    ("Fruit and Yogurt Cup", [("Plain Yogurt", 140), ("Strawberries", 60), ("Blueberries", 40)], "American", "snack", 3),
    ("Pumpkin Seed and Dried Fruit Mix", [("Pumpkin Seeds", 25), ("Dates", 30), ("Cherries", 20)], "American", "snack", 2),
    ("Deviled Eggs", [("Eggs", 120), ("Mayonnaise", 15), ("Mustard", 5)], "American", "snack", 15),
    ("Banana with Almond Butter", [("Banana", 100), ("Almond Butter", 20)], "American", "snack", 3),
    ("Popcorn-Style Corn Snack", [("Corn", 100), ("Butter", 8), ("Salt", 1)], "American", "snack", 10),
    ("Sliced Pear with Walnuts", [("Pear", 120), ("Walnuts", 20)], "American", "snack", 3),
    ("Turkey Roll-Ups", [("Turkey Breast", 90), ("Cheddar Cheese", 30), ("Cucumber", 40)], "American", "snack", 5),
    ("Tahini Date Bites", [("Dates", 60), ("Tahini", 20), ("Chia Seeds", 10)], "Middle Eastern", "snack", 10),
    ("Watermelon and Feta Bites", [("Watermelon", 150), ("Feta Cheese", 30)], "Mediterranean", "snack", 5),
    ("Sunflower Seed Snack Mix", [("Sunflower Seeds", 25), ("Raisins", 20), ("Dark Chocolate", 15)], "American", "snack", 2),
    ("Pomegranate and Pistachio Bowl", [("Pomegranate", 100), ("Pistachios", 20)], "Middle Eastern", "snack", 5),
    ("Celery with Peanut Butter", [("Celery", 80), ("Peanut Butter", 25), ("Raisins", 15)], "American", "snack", 5),
]

EXTRA = [
    # more breakfast
    ("Peach Melba Yogurt Parfait", [("Plain Yogurt", 180), ("Peach", 100), ("Raspberries", 50), ("Honey", 10)], "American", "breakfast", 6),
    ("Spinach and Cheddar Egg Wrap", [("Tortilla (Flour)", 60), ("Eggs", 120), ("Spinach", 40), ("Cheddar Cheese", 35)], "American", "breakfast", 10),
    ("Almond Butter Banana Smoothie", [("Banana", 120), ("Almond Butter", 20), ("Milk (2%)", 200), ("Oats (Rolled Oats)", 30)], "American", "breakfast", 6),
    ("Pear and Walnut Oatmeal", [("Oats (Rolled Oats)", 60), ("Pear", 100), ("Walnuts", 20), ("Milk (2%)", 150), ("Cinnamon", 2)], "American", "breakfast", 12),
    ("Huevos Rancheros", [("Eggs", 130), ("Tortilla (Corn)", 60), ("Black Beans", 80), ("Tomato", 60), ("Cheddar Cheese", 30)], "Mexican", "breakfast", 18),
    # more lunch
    ("Asian Sesame Noodle Salad", [("Rice Noodles", 130), ("Cucumber", 50), ("Carrots", 50), ("Edamame", 60), ("Sesame Oil", 10), ("Soy Sauce", 10)], "Asian", "lunch", 15),
    ("Mediterranean Tuna Salad", [("Tuna", 130), ("Chickpeas", 80), ("Cucumber", 60), ("Tomato", 60), ("Olive Oil", 12), ("Feta Cheese", 30)], "Mediterranean", "lunch", 12),
    ("Turkey and Hummus Wrap", [("Tortilla (Flour)", 65), ("Turkey Breast", 100), ("Chickpeas", 60), ("Lettuce", 30), ("Tahini", 12)], "Middle Eastern", "lunch", 10),
    ("Chicken and Barley Bowl", [("Chicken Breast", 150), ("Barley", 100), ("Kale", 50), ("Olive Oil", 12)], "American", "lunch", 25),
    ("Crab-Style Shrimp Roll", [("Shrimp", 140), ("White Bread", 70), ("Mayonnaise", 15), ("Lettuce", 30), ("Celery", 20)], "American", "lunch", 15),
    ("Roasted Vegetable Quinoa Salad", [("Quinoa", 120), ("Zucchini", 60), ("Bell Pepper", 60), ("Onion", 40), ("Olive Oil", 12), ("Feta Cheese", 30)], "Mediterranean", "lunch", 25),
    # more dinner
    ("Baked Salmon with Farro Pilaf", [("Salmon", 170), ("Farro", 120), ("Spinach", 50), ("Lemon", 10)], "Mediterranean", "dinner", 30),
    ("Chicken Cacciatore", [("Chicken Thigh", 190), ("Tomato", 130), ("Bell Pepper", 60), ("Onion", 50), ("Mushroom", 60)], "Italian", "dinner", 50),
    ("Pork and Vegetable Stir Fry", [("Pork Tenderloin", 170), ("Broccoli", 80), ("Carrots", 50), ("Brown Rice", 140), ("Soy Sauce", 15)], "Chinese", "dinner", 25),
    ("Baked Turkey Meatballs in Marinara", [("Ground Turkey", 180), ("Whole Wheat Pasta", 140), ("Tomato", 130), ("Parmesan Cheese", 25)], "Italian", "dinner", 35),
    ("Cod en Papillote with Vegetables", [("Cod", 170), ("Zucchini", 70), ("Tomato", 70), ("Olive Oil", 12), ("Lemon", 10)], "French", "dinner", 30),
    ("Beef and Black Bean Chili", [("Ground Beef (Lean)", 180), ("Black Beans", 130), ("Tomato", 110), ("Onion", 50)], "Mexican", "dinner", 40),
    ("Chicken Korma", [("Chicken Thigh", 190), ("White Rice", 150), ("Heavy Cream", 40), ("Onion", 50), ("Coconut Oil", 12)], "Indian", "dinner", 45),
    ("Grilled Swordfish-Style Tuna Steak", [("Tuna", 180), ("Quinoa", 120), ("Asparagus", 80), ("Olive Oil", 12), ("Lemon", 10)], "Mediterranean", "dinner", 25),
    # more snack
    ("Cucumber Hummus Bites", [("Cucumber", 100), ("Chickpeas", 90), ("Tahini", 12), ("Olive Oil", 8)], "Mediterranean", "snack", 8),
    ("Cottage Cheese and Berries", [("Cottage Cheese", 150), ("Blueberries", 60), ("Honey", 8)], "American", "snack", 3),
    ("Peanut Butter Rice Cakes", [("Brown Rice", 30), ("Peanut Butter", 20)], "American", "snack", 3),
    ("Dried Fruit and Nut Bar Style Mix", [("Dates", 40), ("Cashews", 20), ("Chia Seeds", 10)], "American", "snack", 3),
]

RECIPES_RAW += LUNCH + DINNER + SNACK + EXTRA

# Fix the accidental "Ginger" ingredient reference (not in table) -> replace with Garlic
for i, (name, ings, cuisine, meal, prep) in enumerate(RECIPES_RAW):
    new_ings = []
    changed = False
    for iname, grams in ings:
        if iname == "Ginger":
            new_ings.append(("Garlic", grams))
            changed = True
        else:
            new_ings.append((iname, grams))
    if changed:
        RECIPES_RAW[i] = (name, new_ings, cuisine, meal, prep)

# Validate every referenced ingredient exists
missing = set()
for name, ings, cuisine, meal, prep in RECIPES_RAW:
    for iname, grams in ings:
        if iname not in NUTRI:
            missing.add((name, iname))
if missing:
    raise SystemExit(f"Missing ingredient references: {missing}")

print(f"Total recipes defined: {len(RECIPES_RAW)}")

# ---------------------------------------------------------------------------
# Keyword sets for diet tag derivation
# ---------------------------------------------------------------------------
MEAT_POULTRY_FISH_SEAFOOD = {
    "Chicken Breast", "Chicken Thigh", "Salmon", "Tuna", "Ground Beef (Lean)",
    "Ground Turkey", "Pork Tenderloin", "Shrimp", "Cod", "Tilapia", "Turkey Breast",
    "Bacon", "Ham", "Duck Breast", "Sardines",
}
DAIRY_KEYWORDS = {
    "Milk (Whole)", "Milk (2%)", "Cheddar Cheese", "Mozzarella Cheese", "Butter",
    "Cream Cheese", "Parmesan Cheese", "Sour Cream", "Heavy Cream", "Ricotta Cheese",
    "Feta Cheese", "Plain Yogurt", "Greek Yogurt", "Cottage Cheese",
}
EGG_HONEY_KEYWORDS = {"Eggs", "Egg Whites", "Honey"}
GLUTEN_KEYWORDS = {
    "Whole Wheat Bread", "White Bread", "Whole Wheat Pasta", "White Pasta",
    "Tortilla (Flour)", "Bagel", "Whole Wheat Flour", "Bulgur", "Barley",
    "Couscous", "Farro",
}

VALID_TAGS = {
    "high-protein", "low-carb", "low-fat", "high-fiber", "vegetarian", "vegan",
    "weight-loss-friendly", "weight-gain-friendly", "gluten-free", "dairy-free",
    "quick-meal", "balanced",
}


def compute_nutrition(ings):
    cal = prot = carb = fat = fiber = 0.0
    for iname, grams in ings:
        n = NUTRI[iname]
        factor = grams / 100.0
        cal += n["calories"] * factor
        prot += n["protein"] * factor
        carb += n["carbs"] * factor
        fat += n["fat"] * factor
        fiber += n["fiber"] * factor
    return cal, prot, carb, fat, fiber


def derive_tags(ings, cal, prot, carb, fat, fiber):
    names = {iname for iname, _ in ings}
    tags = []

    has_meat = bool(names & MEAT_POULTRY_FISH_SEAFOOD)
    has_dairy = bool(names & DAIRY_KEYWORDS)
    has_egg_honey = bool(names & EGG_HONEY_KEYWORDS)
    has_gluten = bool(names & GLUTEN_KEYWORDS)

    is_vegetarian = not has_meat
    is_vegan = not has_meat and not has_dairy and not has_egg_honey
    is_gluten_free = not has_gluten

    protein_cal_ratio = (prot * 4 / cal) if cal > 0 else 0

    if protein_cal_ratio > 0.28 or prot >= 25:
        tags.append("high-protein")
    if carb < 25:
        tags.append("low-carb")
    if fat < 12:
        tags.append("low-fat")
    if fiber >= 6:
        tags.append("high-fiber")
    if is_vegetarian:
        tags.append("vegetarian")
    if is_vegan:
        tags.append("vegan")
    if cal < 500 and prot >= 10:
        tags.append("weight-loss-friendly")
    if cal >= 600:
        tags.append("weight-gain-friendly")
    if is_gluten_free:
        tags.append("gluten-free")
    if not has_dairy:
        tags.append("dairy-free")

    # balanced: no extreme skew - moderate protein/carb/fat cal proportions
    if cal > 0:
        p_pct = (prot * 4) / cal
        c_pct = (carb * 4) / cal
        f_pct = (fat * 9) / cal
        if 0.15 <= p_pct <= 0.45 and 0.20 <= c_pct <= 0.55 and 0.15 <= f_pct <= 0.45:
            tags.append("balanced")

    return tags


def finalize_tags(tags, prep_time):
    # quick-meal depends on prep_time, add separately, then cap to 4 total
    final = list(tags)
    if prep_time < 20:
        final.append("quick-meal")
    # de-dupe preserving order
    seen = set()
    deduped = []
    for t in final:
        if t not in seen:
            seen.add(t)
            deduped.append(t)
    # cap at 4 tags - prioritize most informative order already roughly reflects priority
    return deduped[:4]


def write_recipes_csv():
    with open(REC_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        writer.writerow([
            "recipe_id", "recipe_name", "ingredients", "cuisine_type", "meal_type",
            "calories", "protein_g", "carbs_g", "fat_g", "fiber_g",
            "prep_time_minutes", "diet_tags"
        ])
        for idx, (name, ings, cuisine, meal, prep) in enumerate(RECIPES_RAW, start=1):
            cal, prot, carb, fat, fiber = compute_nutrition(ings)
            tags = derive_tags(ings, cal, prot, carb, fat, fiber)
            tags = finalize_tags(tags, prep)
            ingredients_str = ", ".join(iname.lower() for iname, _ in ings)
            writer.writerow([
                idx,
                name,
                ingredients_str,
                cuisine,
                meal,
                round(cal),
                f"{prot:.1f}",
                f"{carb:.1f}",
                f"{fat:.1f}",
                f"{fiber:.1f}",
                prep,
                ";".join(tags),
            ])
    print(f"Wrote {len(RECIPES_RAW)} recipe rows to {REC_PATH}")


# ---------------------------------------------------------------------------
# 3. VERIFICATION
# ---------------------------------------------------------------------------

def verify():
    print("\n=== VERIFICATION ===")

    # --- Ingredients checks ---
    with open(ING_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        ing_rows = list(reader)
        ing_header = reader.fieldnames

    expected_ing_header = [
        "ingredient_name", "calories_per_100g", "protein_g", "carbs_g",
        "fat_g", "fiber_g", "category", "benefit_blurb"
    ]
    print(f"Ingredients header match: {ing_header == expected_ing_header}")
    print(f"Ingredients row count: {len(ing_rows)}")

    names = [r["ingredient_name"] for r in ing_rows]
    dupes = len(names) != len(set(names))
    print(f"Ingredients duplicate ingredient_name found: {dupes}")

    bad_cats = [r["ingredient_name"] for r in ing_rows if r["category"] not in VALID_CATEGORIES]
    print(f"Ingredients rows with invalid category: {len(bad_cats)} {bad_cats if bad_cats else ''}")

    # --- Recipes checks ---
    with open(REC_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rec_rows = list(reader)
        rec_header = reader.fieldnames

    expected_rec_header = [
        "recipe_id", "recipe_name", "ingredients", "cuisine_type", "meal_type",
        "calories", "protein_g", "carbs_g", "fat_g", "fiber_g",
        "prep_time_minutes", "diet_tags"
    ]
    print(f"Recipes header match: {rec_header == expected_rec_header}")
    print(f"Recipes row count: {len(rec_rows)}")

    ids = [int(r["recipe_id"]) for r in rec_rows]
    expected_ids = list(range(1, len(rec_rows) + 1))
    print(f"Recipe IDs sequential no gaps/dupes: {ids == expected_ids}")

    # meal_type distribution
    from collections import Counter
    meal_counts = Counter(r["meal_type"] for r in rec_rows)
    total = len(rec_rows)
    print("Meal type distribution:")
    for mt in ["breakfast", "lunch", "dinner", "snack"]:
        c = meal_counts.get(mt, 0)
        print(f"  {mt}: {c} ({100*c/total:.1f}%)")

    # ingredient token overlap check
    ing_name_set_lower = {n.lower() for n in names}
    total_tokens = 0
    matched_tokens = 0
    for r in rec_rows:
        tokens = [t.strip() for t in r["ingredients"].split(",")]
        for t in tokens:
            total_tokens += 1
            if t in ing_name_set_lower:
                matched_tokens += 1
    print(f"Ingredient token overlap: {matched_tokens}/{total_tokens} ({100*matched_tokens/total_tokens:.1f}%) match ingredient file exactly")

    # diet tag consistency violations
    violations = []
    for r in rec_rows:
        tags = set(r["diet_tags"].split(";")) if r["diet_tags"] else set()
        ing_tokens = {t.strip() for t in r["ingredients"].split(",")}
        ing_names_title = {t for t in names if t.lower() in ing_tokens}
        has_meat = bool(ing_names_title & MEAT_POULTRY_FISH_SEAFOOD)
        has_dairy = bool(ing_names_title & DAIRY_KEYWORDS)
        has_egg_honey = bool(ing_names_title & EGG_HONEY_KEYWORDS)
        has_gluten = bool(ing_names_title & GLUTEN_KEYWORDS)

        prot = float(r["protein_g"])
        cal = float(r["calories"])
        carb = float(r["carbs_g"])
        fat = float(r["fat_g"])

        if "vegan" in tags and (has_meat or has_dairy or has_egg_honey):
            violations.append((r["recipe_id"], r["recipe_name"], "vegan but has meat/dairy/egg/honey"))
        if "vegetarian" in tags and has_meat:
            violations.append((r["recipe_id"], r["recipe_name"], "vegetarian but has meat/fish"))
        if "gluten-free" in tags and has_gluten:
            violations.append((r["recipe_id"], r["recipe_name"], "gluten-free but has gluten ingredient"))
        if "dairy-free" in tags and has_dairy:
            violations.append((r["recipe_id"], r["recipe_name"], "dairy-free but has dairy"))
        if "high-protein" in tags and not (prot >= 25 or (prot * 4 / cal > 0.28 if cal > 0 else False)):
            violations.append((r["recipe_id"], r["recipe_name"], "high-protein tag but doesn't meet threshold"))
        if "low-carb" in tags and carb >= 25:
            violations.append((r["recipe_id"], r["recipe_name"], "low-carb tag but carbs >= 25"))
        if "low-fat" in tags and fat >= 12:
            violations.append((r["recipe_id"], r["recipe_name"], "low-fat tag but fat >= 12"))
        if "weight-gain-friendly" in tags and cal < 600:
            violations.append((r["recipe_id"], r["recipe_name"], "weight-gain-friendly but cal < 600"))

    print(f"Diet tag consistency violations: {len(violations)}")
    for v in violations[:20]:
        print(f"  {v}")

    # sample rows
    print("\nSample ingredient rows:")
    for r in ing_rows[:3]:
        print(f"  {r}")

    print("\nSample recipe rows:")
    for r in rec_rows[:3]:
        print(f"  {r}")

    return {
        "ing_count": len(ing_rows),
        "rec_count": len(rec_rows),
        "ing_header_ok": ing_header == expected_ing_header,
        "rec_header_ok": rec_header == expected_rec_header,
        "dupes": dupes,
        "meal_counts": dict(meal_counts),
        "violations": violations,
    }


if __name__ == "__main__":
    write_ingredients_csv()
    write_recipes_csv()
    verify()
