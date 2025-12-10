#!/usr/bin/env python3
"""
Test script for Mailjet email functionality
"""
import sys
sys.path.insert(0, '.')

from mailjet import send_cancellation_email, send_booking_confirmation_email, send_appointment_reminder_email

# Test appointment data
test_appointment = {
    'id': 123,
    'date': '2025-12-15',
    'start_time': '10:00',
    'end_time': '11:00'
}

# Test timeslot object (mock)
class TimeSlot:
    def __init__(self):
        self.date = '2025-12-15'
        self.start_time = '10:00'
        self.end_time = '11:00'

timeslot = TimeSlot()

# Test 1: Cancellation Email
print("=" * 60)
print("TEST 1: Sending Cancellation Email")
print("=" * 60)
result = send_cancellation_email(
    to_email='test@example.com',
    to_name='John Doe',
    cancelled_by_name='Dr. Smith',
    appointment=test_appointment,
    timeslot=timeslot
)
print(f"Result: {'✓ Success' if result else '✗ Failed'}\n")

# Test 2: Booking Confirmation Email
print("=" * 60)
print("TEST 2: Sending Booking Confirmation Email")
print("=" * 60)
result = send_booking_confirmation_email(
    to_email='test@example.com',
    to_name='John Doe',
    doctor_name='Dr. Smith',
    appointment=test_appointment,
    timeslot=timeslot
)
print(f"Result: {'✓ Success' if result else '✗ Failed'}\n")

# Test 3: Appointment Reminder Email
print("=" * 60)
print("TEST 3: Sending Appointment Reminder Email")
print("=" * 60)
result = send_appointment_reminder_email(
    to_email='test@example.com',
    to_name='John Doe',
    doctor_name='Dr. Smith',
    appointment=test_appointment,
    timeslot=timeslot
)
print(f"Result: {'✓ Success' if result else '✗ Failed'}\n")

print("=" * 60)
print("Email tests completed!")
print("=" * 60)
