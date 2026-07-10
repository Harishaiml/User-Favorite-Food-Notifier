import pandas as pd
import random
from collections import Counter
import os

class FoodRecommender:
    def __init__(self, user_data_path, food_data_path, history_path="recommendation_history.csv"):
        self.user_data_path = user_data_path
        self.food_data_path = food_data_path
        self.history_path = history_path

        # Load user & food data
        self.user_data = pd.read_csv(user_data_path, names=["UserID", "FoodItem", "Category"], header=0)
        self.food_data = pd.read_csv(food_data_path)

        # Normalize 'New' column
        if self.food_data['New'].dtype == object:
            self.food_data['New'] = self.food_data['New'].str.upper() == "TRUE"

        # Load or create recommendation history
        if os.path.exists(history_path):
            self.history = pd.read_csv(history_path)
        else:
            self.history = pd.DataFrame(columns=["UserID", "FoodItem"])

    def get_user_food_type(self, user_id):
        user_orders = self.user_data[self.user_data['UserID'] == user_id]
        if user_orders.empty:
            return None

        type_counts = Counter(user_orders['Category'])
        if len(type_counts) == 1:
            return list(type_counts.keys())[0]
        else:
            most_common = type_counts.most_common()
            top_count = most_common[0][1]
            top_types = [t for t, c in most_common if c == top_count]
            if len(top_types) == 1:
                return top_types[0]
            else:
                recent_order = user_orders.iloc[-1]
                return recent_order['Category'] if recent_order['Category'] in top_types else top_types[0]

    def recommend(self, user_id):
        user_type = self.get_user_food_type(user_id)
        if not user_type:
            return None, None

        previously_ordered = set(self.user_data[self.user_data['UserID'] == user_id]['FoodItem'])
        previously_recommended = set(self.history[self.history['UserID'] == user_id]['FoodItem'])

        # STEP 1: Try NEW items first
        new_items = self.food_data[
            (self.food_data['Category'] == user_type) &
            (~self.food_data['FoodItem'].isin(previously_ordered)) &
            (~self.food_data['FoodItem'].isin(previously_recommended)) &
            (self.food_data['New'] == True)
        ]
        if not new_items.empty:
            recommendation = new_items.sample(1).iloc[0]['FoodItem']
            self.save_recommendation(user_id, recommendation)
            return 'notify_user', self.create_message(recommendation, is_new=True)

        # STEP 2: Try REGULAR items
        regular_items = self.food_data[
            (self.food_data['Category'] == user_type) &
            (~self.food_data['FoodItem'].isin(previously_ordered)) &
            (~self.food_data['FoodItem'].isin(previously_recommended)) &
            (self.food_data['New'] == False)
        ]
        if not regular_items.empty:
            recommendation = regular_items.sample(1).iloc[0]['FoodItem']
            self.save_recommendation(user_id, recommendation)
            return 'notify_user', self.create_message(recommendation, is_new=False)

        # STEP 3: Fallback — previously recommended items
        fallback_items = self.food_data[
            (self.food_data['Category'] == user_type) &
            (self.food_data['FoodItem'].isin(previously_recommended))
        ]
        if not fallback_items.empty:
            recommendation = fallback_items.sample(1).iloc[0]['FoodItem']
            return 'notify_user', f"Revisiting a favorite: Enjoy {recommendation} again!"

        return 'notify_admin', user_type

    def create_message(self, food_item, is_new=False):
        if is_new:
            templates = [
                f"New arrival! Try our {food_item} today!",
                f"Fresh on the menu: {food_item} - grab it while it's hot!",
                f"Just added: {food_item} - don't miss out!",
                f"Introducing a tasty new dish: {food_item}. Try it now!",
                f"{food_item} is finally here! Be the first to taste it!",
                f"Hot & new! Experience the flavor of {food_item}.",
                f"{food_item} just dropped - taste the trend!",
                f"Exciting new flavors await! {food_item} is on the menu now!",
            ]
        else:
            templates = [
                f"Craving something familiar? {food_item} is a top choice!",
                f"{food_item} is a fan favorite - why not give it a try?",
                f"Enjoy a delicious treat: {food_item} today!",
                f"{food_item} always hits the spot - order now!",
                f"You loved it before - time to enjoy {food_item} again!",
                f"{food_item} never goes out of style. Grab yours today!",
                f"A classic delight awaits: {food_item}.",
                f"Satisfy your hunger with the timeless taste of {food_item}.",
            ]
        return random.choice(templates)

    def save_recommendation(self, user_id, food_item):
        new_record = pd.DataFrame([[user_id, food_item]], columns=["UserID", "FoodItem"])
        self.history = pd.concat([self.history, new_record], ignore_index=True)
        self.history.to_csv(self.history_path, index=False)

# -------------------------------
# Run Recommender
# -------------------------------
if __name__ == "__main__":
    recommender = FoodRecommender("userdata.csv", "fooddata.csv")

    print("\n--- Recommendation Results ---\n")
    for user in recommender.user_data['UserID'].unique():
        status, result = recommender.recommend(user)
        if status == 'notify_user':
            print(f"User {user}: {result}")
        elif status == 'notify_admin':
            print(f"User {user}: ⚠️ Admin Alert – No available food in '{result}' category.")
