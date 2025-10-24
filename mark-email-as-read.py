#!/usr/bin/env python3
"""
Gmail API Script: Mark All Emails as Read

This script uses the Gmail API to mark all unread emails in your inbox as read.

Prerequisites:
1. Install required packages:
   pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib

2. Enable Gmail API in Google Cloud Console:
   - Go to https://console.cloud.google.com/
   - Create a new project (or select existing)
   - Enable Gmail API
   - Create OAuth 2.0 credentials (Desktop app)
   - Download credentials and save as 'credentials.json' in the same directory

3. Run the script - it will open a browser for authentication on first run
"""

import os.path
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.pickle
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']


def authenticate_gmail():
    """
    Authenticate with Gmail API using OAuth 2.0.
    
    Returns:
        service: Authenticated Gmail API service instance
    """
    creds = None
    
    # Token file stores the user's access and refresh tokens
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    service = build('gmail', 'v1', credentials=creds)
    return service


def get_unread_message_ids(service):
    """
    Get all unread message IDs from Gmail.
    
    Args:
        service: Authenticated Gmail API service instance
        
    Returns:
        list: List of unread message IDs
    """
    message_ids = []
    page_token = None
    
    try:
        while True:
            # Search for unread messages
            results = service.users().messages().list(
                userId='me',
                q='is:unread',
                pageToken=page_token
            ).execute()
            
            messages = results.get('messages', [])
            message_ids.extend([msg['id'] for msg in messages])
            
            page_token = results.get('nextPageToken')
            if not page_token:
                break
                
        print(f"Found {len(message_ids)} unread messages")
        return message_ids
        
    except HttpError as error:
        print(f"An error occurred while fetching messages: {error}")
        return []


def mark_messages_as_read(service, message_ids, batch_size=100):
    """
    Mark messages as read in batches.
    
    Args:
        service: Authenticated Gmail API service instance
        message_ids: List of message IDs to mark as read
        batch_size: Number of messages to process in each batch (default: 100)
    """
    if not message_ids:
        print("No unread messages to mark as read.")
        return
    
    total = len(message_ids)
    processed = 0
    
    try:
        # Process messages in batches
        for i in range(0, total, batch_size):
            batch = message_ids[i:i + batch_size]
            
            # Use batchModify to mark multiple messages as read at once
            service.users().messages().batchModify(
                userId='me',
                body={
                    'ids': batch,
                    'removeLabelIds': ['UNREAD']
                }
            ).execute()
            
            processed += len(batch)
            print(f"Marked {processed}/{total} messages as read...")
        
        print(f"\n✓ Successfully marked all {total} messages as read!")
        
    except HttpError as error:
        print(f"An error occurred while marking messages as read: {error}")


def main():
    """
    Main function to authenticate and mark all emails as read.
    """
    print("Gmail: Mark All Emails as Read\n" + "="*40)
    
    # Authenticate with Gmail API
    print("Authenticating with Gmail API...")
    service = authenticate_gmail()
    print("✓ Authentication successful!\n")
    
    # Get all unread message IDs
    print("Fetching unread messages...")
    message_ids = get_unread_message_ids(service)
    
    if not message_ids:
        print("\nNo unread messages found. Your inbox is already clean!")
        return
    
    # Confirm before marking as read
    print(f"\nAbout to mark {len(message_ids)} messages as read.")
    response = input("Continue? (y/n): ").lower().strip()
    
    if response != 'y':
        print("Operation cancelled.")
        return
    
    # Mark all messages as read
    print("\nMarking messages as read...")
    mark_messages_as_read(service, message_ids)


if __name__ == '__main__':
    main()