# Gmail Helper

Vibe coded a script to mark all unread email in Gmail as read.

Created using [Claude.ai](https://claude.ai/).

## How to run
1. Install required packages:
   pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib

2. Enable Gmail API in Google Cloud Console:
   - Go to https://console.cloud.google.com/
   - Create a new project (or select existing)
   - Enable Gmail API
   - Create OAuth 2.0 credentials (Desktop app)
   - Add the email you want to use this app on as a tester email. (In case of `External` app.)
   - Download credentials and save as 'credentials.json' in the same directory
