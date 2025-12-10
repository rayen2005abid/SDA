#!/usr/bin/env python3
"""
Simulate the exact confirm_appointment flow
"""
import sys
sys.path.insert(0, '.')

import database as db
import mailjet
from models import Notification

print("=" * 70)
print("SIMULATING CONFIRM APPOINTMENT FLOW")
print("=" * 70)

# Get appointment ID 1
appointment = db.get_appointment_by_id(1)

if not appointment:
    print("✗ Appointment not found!")
    sys.exit(1)

print(f"\nAppointment Details:")
print(f"  ID: {appointment.id}")
print(f"  Status: {appointment.status}")
print(f"  Patient ID: {appointment.patient_id}")
print(f"  Doctor ID: {appointment.doctor_id}")
print(f"  Timeslot ID: {appointment.timeslot_id}")

# Get patient and doctor
patient = db.get_patient_by_id(appointment.patient_id)
doctor = db.get_doctor_by_id(appointment.doctor_id)
timeslot = db.get_timeslot_by_id(appointment.timeslot_id)

print(f"\nPatient: {patient.name}")
print(f"  Email: {patient.email}")
print(f"\nDoctor: {doctor.name}")
print(f"  Email: {doctor.email}")

print(f"\nTimeslot:")
if timeslot:
    print(f"  Date: {timeslot.date}")
    print(f"  Time: {timeslot.start_time} - {timeslot.end_time}")

# Simulate confirm (even though it's already confirmed)
print("\n" + "=" * 70)
print("CONFIRMING APPOINTMENT...")
print("=" * 70)

# Update status
appointment.status = 'confirmed'
db.save_appointment(appointment)
print("✓ Appointment status saved to 'confirmed'")

# Create notification
patient_notification = Notification(
    id=None,
    user_id=patient.id,
    notification_type='confirmation',
    message='Your appointment has been confirmed',
    appointment_id=appointment.id
)
db.save_notification(patient_notification)
print(f"✓ Notification created in database")

# Send email
print("\nSending confirmation email...")
try:
    email_sent = mailjet.send_booking_confirmation_email(
        to_email=patient.email,
        to_name=patient.name,
        doctor_name=doctor.name if doctor else 'Doctor',
        appointment=appointment.to_dict(),
        timeslot=timeslot
    )
    if email_sent:
        print(f"✓ Confirmation email sent to {patient.email}")
    else:
        print(f"✗ Failed to send confirmation email to {patient.email}")
except Exception as e:
    print(f'✗ Error sending confirmation email to patient: {str(e)}')

print("\n" + "=" * 70)
print("FLOW COMPLETE")
print("=" * 70)
