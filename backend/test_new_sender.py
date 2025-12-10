#!/usr/bin/env python3
import mailjet
import os
from dotenv import load_dotenv

# Force reload
load_dotenv(override=True)

sender = os.getenv("MAIL_FROM_EMAIL")
print(f'Testing with sender: {sender}')
print()

result = mailjet.send_booking_confirmation_email(
    to_email='mazenfehri2024@gmail.com',
    to_name='Mazen Fehri',
    doctor_name='Dr. Ahmed Ben Ali',
    appointment={'id': 1, 'date': '2024-12-15'},
    timeslot=type('obj', (object,), {'date': '2024-12-15', 'start_time': '09:00', 'end_time': '10:00'})()
)

print()
if result:
    print('✅ EMAIL SENT!')
    print('Check your inbox NOW - it should arrive in seconds!')
else:
    print('Failed to send email')
