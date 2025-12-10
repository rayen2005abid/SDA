#!/usr/bin/env python3
"""
Diagnostic script to check appointment confirmation email flow
"""
import sys
sys.path.insert(0, '.')

import database as db
from models import Appointment, Notification
import mailjet
import os

print("=" * 70)
print("MAILJET EMAIL DIAGNOSTIC TEST")
print("=" * 70)

# Check environment variables
print("\n1. CHECKING ENVIRONMENT VARIABLES")
print("-" * 70)
api_key = os.getenv('MAILJET_API_KEY')
api_secret = os.getenv('MAILJET_API_SECRET')
from_email = os.getenv('MAIL_FROM_EMAIL')
from_name = os.getenv('MAIL_FROM_NAME')

print(f"MAILJET_API_KEY: {'✓ Present' if api_key else '✗ Missing'}")
if api_key:
    print(f"  Value: {api_key[:10]}...")
print(f"MAILJET_API_SECRET: {'✓ Present' if api_secret else '✗ Missing'}")
if api_secret:
    print(f"  Value: {api_secret[:10]}...")
print(f"MAIL_FROM_EMAIL: {from_email}")
print(f"MAIL_FROM_NAME: {from_name}")

# Check database
print("\n2. CHECKING DATABASE")
print("-" * 70)

# Get patients
all_users = db.get_all_users()
print(f"Total users in database: {len(all_users)}")

patients = [u for u in all_users if u['role'] == 'patient']
doctors = [u for u in all_users if u['role'] == 'doctor']

print(f"Patients: {len(patients)}")
for p in patients:
    print(f"  - ID: {p['id']}, Name: {p['name']}, Email: {p['email']}")

print(f"Doctors: {len(doctors)}")
for d in doctors:
    print(f"  - ID: {d['id']}, Name: {d['name']}, Email: {d['email']}")

# Check appointments
print("\n3. CHECKING APPOINTMENTS")
print("-" * 70)
all_appointments = db.get_all_appointments_admin()
print(f"Total appointments: {len(all_appointments)}")

for apt in all_appointments[-5:]:  # Last 5 appointments
    patient = db.get_patient_by_id(apt.patient_id)
    doctor = db.get_doctor_by_id(apt.doctor_id)
    timeslot = db.get_timeslot_by_id(apt.timeslot_id)
    
    print(f"\n  Appointment ID: {apt.id}")
    print(f"    Status: {apt.status}")
    print(f"    Patient: {patient.name if patient else 'Unknown'} ({patient.email if patient else 'N/A'})")
    print(f"    Doctor: {doctor.name if doctor else 'Unknown'} ({doctor.email if doctor else 'N/A'})")
    if timeslot:
        print(f"    Date: {timeslot.date}, Time: {timeslot.start_time}-{timeslot.end_time}")

# Test email sending
print("\n4. TESTING EMAIL SEND")
print("-" * 70)

if patients and doctors:
    patient = db.get_patient_by_id(patients[0]['id'])
    doctor = db.get_doctor_by_id(doctors[0]['id'])
    
    test_appointment = {
        'id': 999,
        'patient_id': patient.id,
        'doctor_id': doctor.id
    }
    
    timeslot = type('obj', (object,), {
        'date': '2025-12-15',
        'start_time': '10:00',
        'end_time': '11:00'
    })()
    
    print(f"\nSending test confirmation email:")
    print(f"  To: {patient.email} ({patient.name})")
    print(f"  Doctor: {doctor.name}")
    
    result = mailjet.send_booking_confirmation_email(
        to_email=patient.email,
        to_name=patient.name,
        doctor_name=doctor.name,
        appointment=test_appointment,
        timeslot=timeslot
    )
    
    print(f"\nResult: {'✓ SUCCESS' if result else '✗ FAILED'}")
else:
    print("✗ Not enough users in database to test")

print("\n" + "=" * 70)
print("DIAGNOSTIC COMPLETE")
print("=" * 70)
