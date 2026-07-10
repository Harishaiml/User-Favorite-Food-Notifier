import pandas as pd
import os

FOODDATA_FILE = "fooddata.csv"

def load_food_data():
    if os.path.exists(FOODDATA_FILE):
        return pd.read_csv(FOODDATA_FILE)
    else:
        return pd.DataFrame(columns=["FoodItem", "Category", "New"])

def save_food_data(df):
    df.to_csv(FOODDATA_FILE, index=False)

def normalize_text(text):
    return text.strip().lower()

def add_or_update_food(food_item, category):
    food_data = load_food_data()
    food_item_norm = normalize_text(food_item)
    matched = food_data['FoodItem'].str.lower() == food_item_norm

    if matched.any():
        idx = matched.idxmax()
        food_data.at[idx, 'New'] = False
        message = f"✅ Updated '{food_item}' and marked as not new."
    else:
        new_row = pd.DataFrame([{
            "FoodItem": food_item,
            "Category": category.capitalize(),
            "New": True
        }])
        food_data = pd.concat([food_data, new_row], ignore_index=True)
        message = f"✅ Added new food: '{food_item}' under {category.capitalize()}."

    save_food_data(food_data)
    return message

# Optional: run from terminal
def run_admin_console():
    while True:
        food_item = input("Enter food name: ").strip()
        category = input("Enter food category: ").strip()
        print(add_or_update_food(food_item, category))

        another = input("Add another item? (yes/no): ").strip().lower()
        if another != 'yes':
            break

if __name__ == "__main__":
    run_admin_console()
