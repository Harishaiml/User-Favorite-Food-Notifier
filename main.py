from recommendation_system import FoodRecommender
from twilio.rest import Client
import pandas as pd
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# -----------------------------------
# Twilio Notification Class
# -----------------------------------
class TwilioNotifier:
    def __init__(self, account_sid, auth_token, twilio_number, user_data_path):
        if not account_sid or not auth_token:
            print("[WARNING] Twilio credentials are not configured. SMS notifications will be mock-simulated.")
            self.client = None
        else:
            self.client = Client(account_sid, auth_token)
        self.twilio_number = twilio_number
        self.user_data = pd.read_csv(user_data_path)

        if 'PhoneNo' not in self.user_data.columns:
            raise ValueError("PhoneNo column not found in user data.")

    def send_notification(self, user_id, message):
        user_info = self.user_data[self.user_data['UserID'] == user_id]
        if user_info.empty:
            print(f"[ERROR] No user found with ID: {user_id}")
            return False
        
        phone = user_info.iloc[0]['PhoneNo']
        if not self.client:
            print(f"[MOCK SMS] sent to {user_id} ({phone}): {message}")
            return True

        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.twilio_number,
                to=phone
            )
            print(f"[SUCCESS] SMS sent to {user_id} ({phone}): {message}")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to send SMS to {user_id} ({phone}): {e}")
            return False

# -----------------------------------
# Main Execution
# -----------------------------------
if __name__ == "__main__":
    # Set your Twilio credentials here
    TWILIO_SID = os.getenv("TWILIO_SID")
    TWILIO_AUTH = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_NUMBER = os.getenv("TWILIO_NUMBER")
    
    user_data_path = "userdata.csv"
    user_profiles_path = "userdata1.csv"
    food_data_path = "fooddata.csv"

    recommender = FoodRecommender(user_data_path, food_data_path)
    notifier = TwilioNotifier(TWILIO_SID, TWILIO_AUTH, TWILIO_NUMBER, user_profiles_path)

    print("\n--- Recommendation Results ---\n")
    for user in recommender.user_data['UserID'].unique():
        status, message = recommender.recommend(user)
        if status == 'notify_user':
            notifier.send_notification(user, message)
        elif status == 'notify_admin':
            print(f"[WARNING] Admin Alert: No items available for user {user} in category {message}")