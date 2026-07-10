import pandas as pd
import time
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

# ----------------------------
# Load users from CSV
# ----------------------------
try:
    users_df = pd.read_csv('userdata1.csv', dtype={'Phone': str})
    print(f"Loaded users: \n{users_df.head()}")  # Debugging print
    # Strip any unwanted spaces, tabs, or other characters
    users_df['Phone'] = users_df['Phone'].apply(lambda x: str(x).strip().replace(" ", "").replace("-", "").replace("\t", ""))
    users = users_df.to_dict(orient='records')
except FileNotFoundError:
    print("[ERROR] userdata1.csv file not found!")
    users = []

# Exit if no users or no credentials
if not users or not all([ACCOUNT_SID, AUTH_TOKEN, FROM_PHONE]):
    print("Exiting: Missing user data or Twilio credentials in .env file.")
    exit()
client = Client(ACCOUNT_SID, AUTH_TOKEN)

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
        user_id = user.get("UserID", "Unknown")
        phone = str(user.get("Phone", "")).strip().replace(" ", "").replace("-", "").replace("\t", "")

        print(f"[INFO] Processing {user_id} with phone: {phone}")  # Debugging print

        # If phone number is missing or empty
        if not phone or phone.lower() == 'nan':
            print(f"[WARNING] Skipped user {user_id}: Missing or invalid phone number.")
            continue

        # Prepend +91 if not present
        if not phone.startswith("+91"):
            phone = "+91" + phone

        # Validate number format
        if len(phone) != 13 or not phone[1:].isdigit():
            print(f"[WARNING] Skipped user {user_id}: Invalid Indian number format -> {phone}")
            continue

        # Get recommendation
        status, message = recommender.recommend(user_id)

        if status == 'notify_user':
            # Debugging before sending SMS
            print(f"Sending SMS to {phone}...")  # Debug message before sending
            
            # Send SMS using Twilio
            msg = client.messages.create(
                body=message,
                from_=FROM_PHONE,
                to=phone
            )
            print(f"[SUCCESS] SMS sent to {user_id} ({phone}) - SID: {msg.sid}")
            
            # Poll for final delivery status
            timeout = 30  # seconds
            interval = 5  # seconds
            elapsed = 0

            while elapsed < timeout:
                msg_status = client.messages(msg.sid).fetch().status
                print(f"[WAIT] Waiting... Status: {msg_status}")

                if msg_status in ['delivered', 'failed', 'undelivered']:
                    break

                time.sleep(interval)
                elapsed += interval

            final_status = client.messages(msg.sid).fetch().status
            print(f"[INFO] Final delivery status for {user_id}: {final_status}\n")

        elif status == 'notify_admin':
            print(f"[WARNING] No suitable food in '{message}' category for user {user_id}.\n")

    except Exception as e:
        print(f"[ERROR] Error processing user {user_id}: {e}\n")
