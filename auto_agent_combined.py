import os
import time
import base64
import pandas as pd
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from recommendation_system import FoodRecommender
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.send'
]

# ----------------------------
# USERS
# ----------------------------
users = [
    {"UserID": "Harish", "Email": "harishharish89460@gmail.com"}
]

# ----------------------------
# Gmail Auth
# ----------------------------
def authenticate_gmail():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Build client secrets from environment variables
            client_secrets = {
                "installed": {
                    "client_id": os.getenv("GMAIL_CLIENT_ID"),
                    "project_id": os.getenv("GMAIL_PROJECT_ID"),
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                    "client_secret": os.getenv("GMAIL_CLIENT_SECRET"),
                    "redirect_uris": ["http://localhost"]
                }
            }
            flow = InstalledAppFlow.from_client_config(client_secrets, SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

# ----------------------------
# Send Email
# ----------------------------
def send_email(service, to_email, subject, message_text):
    message = MIMEText(message_text)
    message['to'] = to_email
    message['subject'] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(userId='me', body={'raw': raw}).execute()
    print(f"✅ Email sent to {to_email}")

# ----------------------------
# Check and Auto Reply
# ----------------------------
def check_and_auto_reply(service, target_email):
    query = f"is:unread from:{target_email}"
    result = service.users().messages().list(userId='me', q=query).execute()
    messages = result.get('messages', [])

    for msg in messages:
        msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
        headers = msg_data.get('payload', {}).get('headers', [])
        sender_email = next((h['value'] for h in headers if h['name'] == 'From'), '')

        if target_email in sender_email:
            reply = MIMEText("Hi! Thanks for reaching out. We'll get back to you shortly.")
            reply['to'] = sender_email
            reply['subject'] = "Re: Your message"
            raw = base64.urlsafe_b64encode(reply.as_bytes()).decode()
            service.users().messages().send(userId='me', body={'raw': raw}).execute()

            # Mark original message as read
            service.users().messages().modify(
                userId='me',
                id=msg['id'],
                body={'removeLabelIds': ['UNREAD']}
            ).execute()

            print(f"📨 Replied to {sender_email}")

# ----------------------------
# MAIN
# ----------------------------
if __name__ == '__main__':
    print("🔐 Authenticating Gmail...")
    gmail_service = authenticate_gmail()
    print("✅ Gmail authenticated!\n")

    # Load recommendation system
    recommender = FoodRecommender("userdata.csv", "fooddata.csv")

    # Send food recommendations
    print("--- Sending Food Recommendations ---\n")
    for user in users:
        try:
            user_id = user["UserID"]
            email = user["Email"]
            status, message = recommender.recommend(user_id)

            if status == 'notify_user':
                send_email(gmail_service, email, "🍽️ Your Food Recommendation", message)
            elif status == 'notify_admin':
                print(f"⚠️ No suitable food in '{message}' category for user {user_id}.")
        except Exception as e:
            print(f"❌ Error for {user['Email']}: {e}")

    # Continuously check for replies
    print("\n--- Listening for Customer Replies ---\n")
    while True:
        for user in users:
            check_and_auto_reply(gmail_service, user["Email"])
        time.sleep(30)
