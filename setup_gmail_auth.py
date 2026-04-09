"""
Gmail OAuth Setup - Authorize Gmail access for the first time
Run this once to generate authorized credentials
"""
import os
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from pathlib import Path

# Include both read and send scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send'
]

def setup_gmail_auth():
    """DISABLED - Gmail functionality removed for security"""
    print('❌ Gmail authentication is DISABLED')
    print('Gmail functionality has been removed due to security concerns')
    print('Email sending is permanently disabled')

if __name__ == '__main__':
    setup_gmail_auth()


