#!/usr/bin/env python3
"""
Check Mailjet verified senders
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv(override=True)
api_key = os.getenv('MAILJET_API_KEY')
api_secret = os.getenv('MAILJET_API_SECRET')

print("Checking verified senders in Mailjet account...")
print("=" * 60)

# Get list of verified senders
resp = requests.get(
    'https://api.mailjet.com/v3/REST/sender',
    auth=(api_key, api_secret)
)

print(f'Status: {resp.status_code}')
data = resp.json()

if 'Data' in data:
    senders = data['Data']
    if len(senders) == 0:
        print('\n❌ NO VERIFIED SENDERS FOUND!')
        print('\nThis is the problem! You need to verify a sender email in Mailjet.')
        print('\nTo fix this:')
        print('1. Login to https://app.mailjet.com')
        print('2. Go to Settings -> Sender Addresses')
        print('3. Add and verify your email address')
        print('4. Once verified, update MAIL_FROM_EMAIL in .env')
    else:
        print(f'\n✓ Found {len(senders)} verified sender(s):\n')
        for sender in senders:
            email = sender.get('Email', 'N/A')
            status = sender.get('Status', 'N/A')
            verified = sender.get('IsVerified', False)
            print(f"  Email: {email}")
            print(f"  Status: {status}")
            print(f"  Verified: {verified}")
            print()
else:
    print('Unexpected response:')
    print(data)

print("=" * 60)
