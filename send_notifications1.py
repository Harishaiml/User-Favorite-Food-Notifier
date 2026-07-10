import pandas as pd
from recommendation_system import FoodRecommender
from twilio.rest import Client
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ----------------------------
# Twilio credentials
# ----------------------------
ACCOUNT_SID = os.getenv("TWILIO_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
FROM_PHONE = os.getenv("TWILIO_NUMBER")

if not ACCOUNT_SID or not AUTH_TOKEN:
    print("[WARNING] Twilio credentials are not configured. SMS notifications will be mock-simulated.")
    client = None
else:
    client = Client(ACCOUNT_SID, AUTH_TOKEN)

# ----------------------------
# Hardcoded users and numbers
# ----------------------------
users = [
    {"UserID": "Harish", "Phone": "+916379568467"},
    {"UserID": "Dhivyakanth", "Phone": "+919876543210"},
    {"UserID": "Giridhar", "Phone": "+918765432109"}
]

# ----------------------------
# Create recommender instance
# ----------------------------
recommender = FoodRecommender("userdata.csv", "fooddata.csv")

# ----------------------------
# Send SMS notifications
# ----------------------------
print("\n--- Sending Notifications ---\n")
for user in users:
    try:
        user_id = user["UserID"]
        phone = str(user["Phone"]).strip().replace(" ", "").replace("-", "")

        # Validate Indian phone number
        if not phone.startswith("+91") or len(phone) != 13:
            print(f"[WARNING] Skipped user {user_id}: Invalid Indian number format -> {phone}")
            continue

        status, message = recommender.recommend(user_id)

        if status == 'notify_user':
            if client:
                client.messages.create(
                    body=message,
                    from_=FROM_PHONE,
                    to=phone
                )
                print(f"[SUCCESS] SMS sent to {user_id} ({phone})\n")
            else:
                print(f"[MOCK SMS] sent to {user_id} ({phone}): {message}\n")
        elif status == 'notify_admin':
            print(f"[WARNING] No suitable food in '{message}' category for user {user_id}.\n")

    except Exception as e:
        print(f"[ERROR] Error processing user {user_id}: {e}\n")
