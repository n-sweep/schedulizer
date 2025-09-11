import os
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

TOKEN_PATH = 'schedulizer/.secrets/token.json'
CLIENT_SECRET_PATH = 'schedulizer/.secrets/client_secret.json'
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/tasks',
]

def get_credentials():
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, 'w') as token:
            token.write(creds.to_json())
    return creds

creds = get_credentials()

calendar_service = build('calendar', 'v3', credentials=creds)
tasks_service = build('tasks', 'v1', credentials=creds)

# Example API call to list Keep notes
print(tasks_service.tasklists().list().execute())
# print(calendar_service.events().list(calendarId='primary').execute())
