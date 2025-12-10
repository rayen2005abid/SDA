"""
Medical Appointment System - Main Flask Application
All API routes for the system
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from models import Patient, Doctor, TimeSlot, Appointment, Review, Notification, Question, Answer
import database as db
import auth
from datetime import datetime
import mailjet
import seed
import os
import traceback

# Serve the 'dist' folder from the frontend build
frontend_dist = os.path.abspath(os.path.join(os.path.dirname(__file__), '../frontflow-studio-main/dist'))
app = Flask(__name__, static_folder=frontend_dist, static_url_path='/')
CORS(app)  # Enable CORS for all routes

# Global error handler to ensure JSON responses
@app.errorhandler(Exception)
def handle_exception(e):
    # Pass through HTTP errors
    if hasattr(e, 'code'):
        return jsonify({'error': str(e)}), e.code
    
    # Log the full traceback for debugging
    print(traceback.format_exc())
    
    # Return JSON 500
    return jsonify({'error': 'Internal server error', 'details': str(e)}), 500

# Standardize serving index.html for SPA
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    
    # Don't interfere with API routes (they are matched first by Flask usually, but strict checking helps)
    if path.startswith('api/'):
        return jsonify({'error': 'Not found'}), 404
        
    return send_from_directory(app.static_folder, 'index.html')

# Initialize application
def initialize_app():
    """Initialize app with database and seed data"""
    # Create tables if they don't exist
    db.init_db()
    
    # Check if we need to seed
    stats = db.get_stats()
    if stats['total_users'] == 0:
        try:
            seed.main()
            print("✓ Seed data loaded successfully")
        except Exception as e:
            print(f"✗ Error loading seed data: {e}")
    else:
        print("✓ Database already initialized with data")


# ==================== AUTHENTICATION ROUTES ====================

@app.route('/api/register/patient', methods=['POST'])
def register_patient():
    """Patient registration"""
    data = request.json
    
    # Validate data
    is_valid, message = auth.validate_registration_data(data, 'patient')
    if not is_valid:
        return jsonify({'error': message}), 400
    
    # Check if email already exists
    if db.get_user_by_email(data['email']):
        return jsonify({'error': 'Email already registered'}), 400
    
    # Create Patient object
    patient = Patient(
        id=None,
        email=data['email'],
        password=auth.hash_password(data['password']),
        name=data['name']
    )
    
    # Save to database
    db.save_user(patient)
    
    return jsonify({
        'message': 'Patient registered successfully!',
        'user': patient.to_dict()
    }), 201


@app.route('/api/register/doctor', methods=['POST'])
def register_doctor():
    """Doctor registration"""
    data = request.json
    
    # Validate data
    is_valid, message = auth.validate_registration_data(data, 'doctor')
    if not is_valid:
        return jsonify({'error': message}), 400
    
    # Check if email already exists
    if db.get_user_by_email(data['email']):
        return jsonify({'error': 'Email already registered'}), 400
    
    # Create Doctor object
    doctor = Doctor(
        id=None,
        email=data['email'],
        password=auth.hash_password(data['password']),
        name=data['name'],
        specialty=data['specialty']
    )
    
    # Add location if provided
    if 'latitude' in data and 'longitude' in data:
        doctor.set_location(
            latitude=data['latitude'],
            longitude=data['longitude'],
            address=data.get('address', ''),
            clinic_name=data.get('clinic_name', '')
        )
    
    # Save to database
    db.save_user(doctor)
    
    return jsonify({
        'message': 'Doctor registered successfully!',
        'user': doctor.to_dict()
    }), 201


@app.route('/api/login', methods=['POST'])
def login():
    """Login for both patients and doctors"""
    data = request.json
    
    # Validate input
    if 'email' not in data or 'password' not in data:
        return jsonify({'error': 'Email and password required'}), 400
    
    # Find user
    user = db.get_user_by_email(data['email'])
    
    if user and auth.check_password(data['password'], user.password):
        return jsonify({
            'message': 'Login successful!',
            'user': user.to_dict()
        }), 200
    
    return jsonify({'error': 'Invalid email or password'}), 401


# ==================== PATIENT ROUTES ====================

@app.route('/api/admin/login', methods=['POST'])
def login_admin():
    """Dedicated Admin Login"""
    data = request.json
    
    # Validate input
    if 'email' not in data or 'password' not in data:
        return jsonify({'error': 'Email and password required'}), 400
    
    # Find user
    user = db.get_user_by_email(data['email'])
    
    if user and auth.check_password(data['password'], user.password):
        if user.role != 'admin':
            return jsonify({'error': 'Access denied: Admin privileges required'}), 403
            
        return jsonify({
            'message': 'Admin login successful!',
            'user': user.to_dict()
        }), 200
    
    return jsonify({'error': 'Invalid admin credentials'}), 401

@app.route('/api/patients/doctors', methods=['GET'])
def get_doctors_list():
    """Get list of all doctors with basic info"""
    specialty = request.args.get('specialty')
    
    if specialty:
        doctors_list = db.search_doctors(specialty)
    else:
        doctors_list = db.get_all_doctors()
    
    return jsonify([doc.to_dict() for doc in doctors_list]), 200


@app.route('/api/patients/doctors/map', methods=['GET'])
def get_doctors_for_map():
    """Get doctors with location data for map display"""
    doctors_with_location = [
        {
            'id': doc.id,
            'name': doc.name,
            'specialty': doc.specialty,
            'rating': doc.rating,
            'latitude': doc.latitude,
            'longitude': doc.longitude,
            'clinic_name': doc.clinic_name,
            'address': doc.address
        }
        for doc in db.get_doctors_with_location()
    ]
    
    return jsonify(doctors_with_location), 200


@app.route('/api/patients/doctors/<int:doctor_id>', methods=['GET'])
def get_doctor_details(doctor_id):
    """Get detailed information about a doctor"""
    doctor = db.get_doctor_by_id(doctor_id)
    
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    # Get doctor's reviews
    reviews = db.get_doctor_reviews(doctor_id)
    
    doctor_data = doctor.to_dict()
    doctor_data['reviews'] = [review.to_dict() for review in reviews]
    
    return jsonify(doctor_data), 200


@app.route('/api/patients/doctors/<int:doctor_id>/slots', methods=['GET'])
def get_doctor_available_slots(doctor_id):
    """Get available time slots for a doctor"""
    doctor = db.get_doctor_by_id(doctor_id)
    
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    available_slots = db.get_available_slots(doctor_id)
    slots_data = [slot.to_dict() for slot in available_slots]
    
    return jsonify(slots_data), 200


@app.route('/api/patients/appointments', methods=['POST'])
def book_appointment():
    """Book an appointment"""
    data = request.json
    
    # Validate required fields
    required_fields = ['patient_id', 'doctor_id', 'timeslot_id']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    # Get objects
    patient = db.get_patient_by_id(data['patient_id'])
    doctor = db.get_doctor_by_id(data['doctor_id'])
    timeslot = db.get_timeslot_by_id(data['timeslot_id'])
    
    # Validate existence
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    if not timeslot:
        return jsonify({'error': 'Timeslot not found'}), 404
    
    # Check if slot is available
    if not timeslot.is_available:
        return jsonify({'error': 'Timeslot is not available'}), 400
    
    # Create appointment
    appointment = Appointment(
        id=None,
        patient_id=patient.id,
        doctor_id=doctor.id,
        timeslot_id=timeslot.id
    )
    
    if 'notes' in data:
        appointment.notes = data['notes']
    
    # Save and update
    db.save_appointment(appointment)
    timeslot.book()
    db.save_timeslot(timeslot)  # Persist availability change
    patient.book_appointment(appointment)
    doctor.appointments.append(appointment.id)
    
    # Create notification for doctor
    doctor_notification = Notification(
        id=None,
        user_id=doctor.id,
        notification_type='booking',
        message=f'New appointment request from {patient.name}',
        appointment_id=appointment.id
    )
    db.save_notification(doctor_notification)
    
    return jsonify({
        'message': 'Appointment booked successfully!',
        'appointment': appointment.to_dict()
    }), 201


@app.route('/api/patients/<int:patient_id>/appointments', methods=['GET'])
def get_patient_appointments(patient_id):
    """Get all appointments for a patient"""
    patient = db.get_patient_by_id(patient_id)
    
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    filter_type = request.args.get('filter', 'all')
    
    if filter_type == 'upcoming':
        appointments = db.get_upcoming_appointments(patient_id, 'patient')
    elif filter_type == 'past':
        appointments = db.get_past_appointments(patient_id, 'patient')
    else:
        appointments = db.get_patient_appointments(patient_id)
    
    # Enrich with doctor info
    result = []
    for apt in appointments:
        apt_data = apt.to_dict()
        doctor = db.get_doctor_by_id(apt.doctor_id)
        timeslot = db.get_timeslot_by_id(apt.timeslot_id)
        
        if doctor:
            apt_data['doctor_name'] = doctor.name
            apt_data['doctor_specialty'] = doctor.specialty
        if timeslot:
            apt_data['date'] = timeslot.date
            apt_data['start_time'] = timeslot.start_time
            apt_data['end_time'] = timeslot.end_time
            
        # Check if already reviewed
        apt_data['is_reviewed'] = db.has_reviewed_appointment(patient_id, apt.id)
        
        result.append(apt_data)
    
    return jsonify(result), 200


@app.route('/api/appointments/<int:appointment_id>', methods=['DELETE'])
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    appointment = db.get_appointment_by_id(appointment_id)
    
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404
    
    if appointment.status == 'cancelled':
        return jsonify({'error': 'Appointment already cancelled'}), 400
    
    # Get doctor for notification
    doctor = db.get_doctor_by_id(appointment.doctor_id)
    patient = db.get_patient_by_id(appointment.patient_id)
    
    # Cancel appointment
    appointment.cancel()
    db.save_appointment(appointment)
    
    # Release timeslot
    timeslot = db.get_timeslot_by_id(appointment.timeslot_id)
    if timeslot:
        timeslot.release()
        db.save_timeslot(timeslot) # Persist availability change
    
    # Determine who cancelled (optional). Expecting request JSON like: {"cancelled_by": "patient"|"doctor"}
    data = request.json or {}
    cancelled_by = data.get('cancelled_by', 'patient')  # default to patient for backward compatibility

    # Create notification and send email to the other party
    if doctor and patient:
        if cancelled_by == 'doctor':
            # notify patient
            patient_notification = Notification(
                id=None,
                user_id=patient.id,
                notification_type='cancellation',
                message=f'{doctor.name} cancelled the appointment',
                appointment_id=appointment.id
            )
            db.save_notification(patient_notification)

            # send email to patient
            try:
                email_sent = mailjet.send_cancellation_email(
                    to_email=patient.email,
                    to_name=patient.name,
                    cancelled_by_name=doctor.name,
                    appointment=appointment.to_dict(),
                    timeslot=timeslot
                )
                if email_sent:
                    print(f'✓ Cancellation email sent to patient {patient.email}')
                else:
                    print(f'✗ Failed to send cancellation email to patient {patient.email}')
            except Exception as e:
                print(f'✗ Error sending cancellation email to patient: {str(e)}')
        else:
            # default: patient cancelled -> notify doctor
            doctor_notification = Notification(
                id=None,
                user_id=doctor.id,
                notification_type='cancellation',
                message=f'{patient.name} cancelled their appointment',
                appointment_id=appointment.id
            )
            db.save_notification(doctor_notification)

            # send email to doctor
            try:
                email_sent = mailjet.send_cancellation_email(
                    to_email=doctor.email,
                    to_name=doctor.name,
                    cancelled_by_name=patient.name,
                    appointment=appointment.to_dict(),
                    timeslot=timeslot
                )
                if email_sent:
                    print(f'✓ Cancellation email sent to doctor {doctor.email}')
                else:
                    print(f'✗ Failed to send cancellation email to doctor {doctor.email}')
            except Exception as e:
                print(f'✗ Error sending cancellation email to doctor: {str(e)}')
    
    return jsonify({'message': 'Appointment cancelled successfully'}), 200


@app.route('/api/patients/reviews', methods=['POST'])
def create_review():
    """Patient creates a review for a doctor"""
    data = request.json
    
    # Validate required fields
    required_fields = ['doctor_id', 'patient_id', 'appointment_id', 'rating']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    # Check if appointment exists and is completed
    appointment = db.get_appointment_by_id(data['appointment_id'])
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404
    
    if not appointment.is_completed():
        return jsonify({'error': 'Can only review completed appointments'}), 400
    
    # Check if already reviewed
    if db.has_reviewed_appointment(data['patient_id'], data['appointment_id']):
        return jsonify({'error': 'Already reviewed this appointment'}), 400
    
    # Create review
    review = Review(
        id=None,
        doctor_id=data['doctor_id'],
        patient_id=data['patient_id'],
        appointment_id=data['appointment_id'],
        rating=data['rating'],
        comment=data.get('comment', '')
    )
    
    # Validate rating
    try:
        review.validate_rating()
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    
    # Save review
    db.save_review(review)
    
    # Update doctor's rating
    doctor = db.get_doctor_by_id(data['doctor_id'])
    if doctor:
        doctor.update_rating(data['rating'])
    
    return jsonify({
        'message': 'Review submitted successfully!',
        'review': review.to_dict()
    }), 201


# ==================== DOCTOR ROUTES ====================

@app.route('/api/doctors/<int:doctor_id>/availability', methods=['POST'])
def add_doctor_availability(doctor_id):
    """Doctor adds time slots"""
    data = request.json
    doctor = db.get_doctor_by_id(doctor_id)
    
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    # Validate required fields
    required_fields = ['date', 'start_time', 'end_time']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    # Create timeslot
    timeslot = TimeSlot(
        id=None,
        doctor_id=doctor_id,
        date=data['date'],
        start_time=data['start_time'],
        end_time=data['end_time']
    )
    
    # Save and add to doctor
    db.save_timeslot(timeslot)
    # in-memory update not needed as we fetch from DB
    
    return jsonify({
        'message': 'Availability added successfully!',
        'timeslot': timeslot.to_dict()
    }), 201


@app.route('/api/doctors/<int:doctor_id>/availability', methods=['GET'])
def get_doctor_availability(doctor_id):
    """Get doctor's availability schedule"""
    doctor = db.get_doctor_by_id(doctor_id)
    
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    timeslots = db.get_doctor_timeslots(doctor_id)
    return jsonify([slot.to_dict() for slot in timeslots]), 200


@app.route('/api/doctors/availability/<int:slot_id>', methods=['DELETE'])
def delete_availability(slot_id):
    """Delete a time slot"""
    timeslot = db.get_timeslot_by_id(slot_id)
    
    if not timeslot:
        return jsonify({'error': 'Timeslot not found'}), 404
    
    if not timeslot.is_available:
        return jsonify({'error': 'Cannot delete booked timeslot'}), 400
    
    # Get doctor and remove from their list
    # Get doctor (check existence only)
    doctor = db.get_doctor_by_id(timeslot.doctor_id)
    if doctor:
        pass # No need to update in-memory list
    
    db.delete_timeslot(slot_id)
    
    return jsonify({'message': 'Availability deleted successfully'}), 200


@app.route('/api/doctors/<int:doctor_id>/appointments', methods=['GET'])
def get_doctor_appointments(doctor_id):
    """Get all appointments for a doctor"""
    doctor = db.get_doctor_by_id(doctor_id)
    
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    filter_type = request.args.get('filter', 'all')
    
    if filter_type == 'upcoming':
        appointments = db.get_upcoming_appointments(doctor_id, 'doctor')
    elif filter_type == 'past':
        appointments = db.get_past_appointments(doctor_id, 'doctor')
    else:
        appointments = db.get_doctor_appointments(doctor_id)
    
    # Enrich with patient info
    result = []
    for apt in appointments:
        apt_data = apt.to_dict()
        patient = db.get_patient_by_id(apt.patient_id)
        timeslot = db.get_timeslot_by_id(apt.timeslot_id)
        
        if patient:
            apt_data['patient_name'] = patient.name
        if timeslot:
            apt_data['date'] = timeslot.date
            apt_data['start_time'] = timeslot.start_time
            apt_data['end_time'] = timeslot.end_time
        
        result.append(apt_data)
    
    return jsonify(result), 200


@app.route('/api/doctors/<int:doctor_id>/dashboard', methods=['GET'])
def get_doctor_dashboard(doctor_id):
    """Get doctor's dashboard statistics"""
    doctor = db.get_doctor_by_id(doctor_id)
    
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    # Get reviews
    reviews = db.get_doctor_reviews(doctor_id)
    
    # Get appointments stats
    all_appointments = db.get_doctor_appointments(doctor_id)
    upcoming = db.get_upcoming_appointments(doctor_id, 'doctor')
    
    dashboard_data = {
        'doctor': doctor.to_dict(),
        'total_appointments': len(all_appointments),
        'upcoming_appointments': len(upcoming),
        'total_reviews': len(reviews),
        'recent_reviews': [review.to_dict() for review in reviews[-5:]]
    }
    
    return jsonify(dashboard_data), 200


@app.route('/api/doctors/<int:doctor_id>/location', methods=['PUT'])
def update_doctor_location(doctor_id):
    """Update doctor's location"""
    data = request.json
    doctor = db.get_doctor_by_id(doctor_id)
    
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    
    # Validate required fields
    if 'latitude' not in data or 'longitude' not in data:
        return jsonify({'error': 'Latitude and longitude required'}), 400
    
    doctor.set_location(
        latitude=data['latitude'],
        longitude=data['longitude'],
        address=data.get('address', ''),
        clinic_name=data.get('clinic_name', '')
    )
    db.save_user(doctor)
    
    return jsonify({
        'message': 'Location updated successfully!',
        'doctor': doctor.to_dict()
    }), 200


# ==================== APPOINTMENT MANAGEMENT ROUTES ====================

@app.route('/api/appointments/<int:appointment_id>/confirm', methods=['PUT'])
def confirm_appointment(appointment_id):
    """Confirm an appointment (doctor action)"""
    appointment = db.get_appointment_by_id(appointment_id)
    
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404
    
    if appointment.status != 'pending':
        return jsonify({'error': 'Only pending appointments can be confirmed'}), 400
    
    appointment.status = 'confirmed'
    db.save_appointment(appointment)
    
    # Create notification for patient
    patient = db.get_patient_by_id(appointment.patient_id)
    doctor = db.get_doctor_by_id(appointment.doctor_id)
    timeslot = db.get_timeslot_by_id(appointment.timeslot_id)
    
    if patient:
        patient_notification = Notification(
            id=None,
            user_id=patient.id,
            notification_type='confirmation',
            message='Your appointment has been confirmed',
            appointment_id=appointment.id
        )
        db.save_notification(patient_notification)
        
        # Send confirmation email to patient
        try:
            email_sent = mailjet.send_booking_confirmation_email(
                to_email=patient.email,
                to_name=patient.name,
                doctor_name=doctor.name if doctor else 'Doctor',
                appointment=appointment.to_dict(),
                timeslot=timeslot
            )
            if email_sent:
                print(f'✓ Confirmation email sent to {patient.email}')
            else:
                print(f'✗ Failed to send confirmation email to {patient.email}')
        except Exception as e:
            print(f'✗ Error sending confirmation email to patient: {str(e)}')
    
    return jsonify({
        'message': 'Appointment confirmed successfully',
        'appointment': appointment.to_dict()
    }), 200


@app.route('/api/appointments/<int:appointment_id>/complete', methods=['PUT'])
def complete_appointment(appointment_id):
    """Mark an appointment as completed (doctor action)"""
    appointment = db.get_appointment_by_id(appointment_id)
    
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404
    
    if appointment.status not in ['confirmed', 'pending']:
        return jsonify({'error': 'Only confirmed or pending appointments can be marked as completed'}), 400
    
    appointment.status = 'completed'
    db.save_appointment(appointment)
    
    # Create notification for patient and send email
    patient = db.get_patient_by_id(appointment.patient_id)
    doctor = db.get_doctor_by_id(appointment.doctor_id)
    timeslot = db.get_timeslot_by_id(appointment.timeslot_id)
    
    if patient:
        patient_notification = Notification(
            id=None,
            user_id=patient.id,
            notification_type='completion',
            message='Your appointment has been completed',
            appointment_id=appointment.id
        )
        db.save_notification(patient_notification)
        
        # Send completion email to patient
        try:
            email_sent = mailjet.send_completion_email(
                to_email=patient.email,
                to_name=patient.name,
                doctor_name=doctor.name if doctor else 'Doctor',
                appointment=appointment.to_dict(),
                timeslot=timeslot
            )
            if email_sent:
                print(f'✓ Completion email sent to {patient.email}')
            else:
                print(f'✗ Failed to send completion email to {patient.email}')
        except Exception as e:
            print(f'✗ Error sending completion email to patient: {str(e)}')
    
    return jsonify({
        'message': 'Appointment marked as completed',
        'appointment': appointment.to_dict()
    }), 200


# ==================== NOTIFICATION ROUTES ====================

@app.route('/api/notifications/<int:user_id>', methods=['GET'])
def get_notifications(user_id):
    """Get all notifications for a user"""
    user = db.get_user_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    notifications = db.get_user_notifications(user_id)
    return jsonify([notif.to_dict() for notif in notifications]), 200


@app.route('/api/notifications/<int:user_id>/unread', methods=['GET'])
def get_unread_notifications(user_id):
    """Get unread notifications for a user"""
    user = db.get_user_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    notifications = db.get_unread_notifications(user_id)
    return jsonify([notif.to_dict() for notif in notifications]), 200


@app.route('/api/notifications/<int:notification_id>/read', methods=['PUT'])
def mark_notification_read(notification_id):
    """Mark notification as read"""
    notification = db.get_notification_by_id(notification_id)
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    
    notification.mark_as_read()
    return jsonify({
        'message': 'Notification marked as read',
        'notification': notification.to_dict()
    }), 200


# ==================== ADMIN ROUTES ====================

@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    """Get system statistics"""
    return jsonify(db.get_stats()), 200

@app.route('/api/admin/users', methods=['GET'])
def get_all_users():
    """Get all users"""
    return jsonify(db.get_all_users()), 200

@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    db.delete_user(user_id)
    return jsonify({'message': 'User deleted successfully'}), 200

@app.route('/api/admin/appointments', methods=['GET'])
def get_all_appointments_admin():
    """Get all appointments"""
    appointments = db.get_all_appointments_admin()
    
    result = []
    for apt in appointments:
        apt_data = apt.to_dict()
        # Enrich info
        patient = db.get_patient_by_id(apt.patient_id)
        doctor = db.get_doctor_by_id(apt.doctor_id)
        timeslot = db.get_timeslot_by_id(apt.timeslot_id)
        
        if patient: apt_data['patient_name'] = patient.name
        if doctor: apt_data['doctor_name'] = doctor.name
        if timeslot:
            apt_data['date'] = timeslot.date
            apt_data['start_time'] = timeslot.start_time
        
        result.append(apt_data)
        
    return jsonify(result), 200

@app.route('/api/admin/appointments/<int:appointment_id>', methods=['DELETE'])
def delete_appointment_admin(appointment_id):
    """Delete/Cancel an appointment"""
    # Reuse cancel logic but maybe force delete?
    # For now let's just use the existing cancel if status is not cancelled
    # Or force delete from DB?
    # Let's use cancel logic to be safe and keep records
    return cancel_appointment(appointment_id)


# ==================== UTILITY ROUTES ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Medical Appointment System API is running',
        'stats': db.get_stats()
    }), 200


@app.route('/api/reset', methods=['POST'])
def reset_database():
    """Reset database (for testing only!)"""
    db.reset_database()
    return jsonify({'message': 'Database reset successfully'}), 200

@app.route('/api/admin/reviews', methods=['GET'])
def get_all_reviews():
    """Admin: Get all reviews"""
    reviews = db.get_all_reviews()
    
    # Serialize reviews
    reviews_list = []
    for r in reviews:
        # Manually construct dict since Review might not have all fields in to_dict
        r_dict = {
            'id': r.id,
            'doctor_id': r.doctor_id,
            'patient_id': r.patient_id,
            'rating': r.rating,
            'comment': r.comment,
            'created_at': r.created_at,
            'doctor_name': getattr(r, 'doctor_name', 'Unknown'),
            'patient_name': getattr(r, 'patient_name', 'Unknown')
        }
        reviews_list.append(r_dict)
        
    return jsonify(reviews_list)

@app.route('/api/admin/reviews/<int:review_id>', methods=['DELETE'])
def delete_review(review_id):
    """Admin: Delete a review"""
    db.delete_review(review_id)
    return jsonify({'message': 'Review deleted successfully'})

@app.route('/api/admin/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Admin: Update user details"""
    data = request.json
    
    # helper validation
    if 'name' not in data or 'email' not in data:
        return jsonify({'error': 'Name and email are required'}), 400
        
    updated_user = db.update_user_details(user_id, data)
    return jsonify({'message': 'User updated successfully', 'user': updated_user.to_dict()})


# ==================== COMMUNITY Q&A ROUTES ====================

@app.route('/api/community/questions', methods=['GET'])
def get_all_community_questions():
    """Get all community questions"""
    questions = db.get_all_questions()
    
    # Enrich with answers (needed for admin dashboard)
    result = []
    for q in questions:
        q_data = q.to_dict()
        answers = db.get_question_answers(q.id)
        q_data['answers'] = [a.to_dict() for a in answers]
        result.append(q_data)
        
    return jsonify(result), 200


@app.route('/api/community/questions', methods=['POST'])
def create_question():
    """Create a new community question"""
    data = request.json
    
    # Validate required fields
    required_fields = ['user_id', 'title', 'content']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    # Create question
    question = Question(
        id=None,
        user_id=data['user_id'],
        title=data['title'],
        content=data['content']
    )
    
    # Validate
    try:
        question.validate()
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    
    # Save
    db.save_question(question)
    
    # Fetch back with user info
    saved_question = db.get_question_by_id(question.id)
    
    return jsonify({
        'message': 'Question posted successfully!',
        'question': saved_question.to_dict()
    }), 201


@app.route('/api/community/questions/<int:question_id>', methods=['GET'])
def get_question_detail(question_id):
    """Get question details with answers"""
    question = db.get_question_by_id(question_id)
    
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    # Get answers
    answers = db.get_question_answers(question_id)
    
    question_data = question.to_dict()
    question_data['answers'] = [answer.to_dict() for answer in answers]
    
    return jsonify(question_data), 200


@app.route('/api/community/questions/<int:question_id>', methods=['DELETE'])
def delete_community_question(question_id):
    """Delete a question (author or admin only)"""
    question = db.get_question_by_id(question_id)
    
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    # In production, add authorization check here
    # For now, allow deletion
    
    db.delete_question(question_id)
    return jsonify({'message': 'Question deleted successfully'}), 200


@app.route('/api/community/questions/<int:question_id>/vote', methods=['PUT'])
def vote_on_question(question_id):
    """Vote on a question (upvote or downvote)"""
    data = request.json
    
    if 'vote_type' not in data or data['vote_type'] not in ['upvote', 'downvote']:
        return jsonify({'error': 'Invalid vote_type. Must be "upvote" or "downvote"'}), 400
    
    if 'user_id' not in data:
        return jsonify({'error': 'user_id is required'}), 400
    
    question = db.get_question_by_id(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    updated_question = db.vote_question(question_id, data['user_id'], data['vote_type'])
    
    return jsonify({
        'message': 'Vote recorded',
        'question': updated_question.to_dict()
    }), 200


@app.route('/api/community/questions/<int:question_id>/answers', methods=['POST'])
def post_answer(question_id):
    """Post an answer to a question"""
    data = request.json
    
    # Validate required fields
    required_fields = ['user_id', 'content']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    # Check if question exists
    question = db.get_question_by_id(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    # Create answer
    answer = Answer(
        id=None,
        question_id=question_id,
        user_id=data['user_id'],
        content=data['content']
    )
    
    # Validate
    try:
        answer.validate()
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    
    # Save
    db.save_answer(answer)
    
    # Fetch back with user info
    saved_answer = db.get_answer_by_id(answer.id)
    
    return jsonify({
        'message': 'Answer posted successfully!',
        'answer': saved_answer.to_dict()
    }), 201


@app.route('/api/community/answers/<int:answer_id>', methods=['DELETE'])
def delete_community_answer(answer_id):
    """Delete an answer (author or admin only)"""
    answer = db.get_answer_by_id(answer_id)
    
    if not answer:
        return jsonify({'error': 'Answer not found'}), 404
    
    # In production, add authorization check here
    
    db.delete_answer(answer_id)
    return jsonify({'message': 'Answer deleted successfully'}), 200


@app.route('/api/community/answers/<int:answer_id>/vote', methods=['PUT'])
def vote_on_answer(answer_id):
    """Vote on an answer (upvote or downvote)"""
    data = request.json
    
    if 'vote_type' not in data or data['vote_type'] not in ['upvote', 'downvote']:
        return jsonify({'error': 'Invalid vote_type. Must be "upvote" or "downvote"'}), 400
    
    if 'user_id' not in data:
        return jsonify({'error': 'user_id is required'}), 400
    
    answer = db.get_answer_by_id(answer_id)
    if not answer:
        return jsonify({'error': 'Answer not found'}), 404
    
    updated_answer = db.vote_answer(answer_id, data['user_id'], data['vote_type'])
    
    return jsonify({
        'message': 'Vote recorded',
        'answer': updated_answer.to_dict()
    }), 200


@app.route('/api/community/answers/<int:answer_id>/accept', methods=['PUT'])
def accept_community_answer(answer_id):
    """Mark an answer as accepted (question author only)"""
    data = request.json
    
    if 'question_id' not in data:
        return jsonify({'error': 'Missing question_id'}), 400
    
    answer = db.get_answer_by_id(answer_id)
    if not answer:
        return jsonify({'error': 'Answer not found'}), 404
    
    # Verify answer belongs to the question
    if answer.question_id != data['question_id']:
        return jsonify({'error': 'Answer does not belong to this question'}), 400
    
    # In production, verify that the requester is the question author
    
    updated_answer = db.accept_answer(answer_id, data['question_id'])
    
    return jsonify({
        'message': 'Answer accepted',
        'answer': updated_answer.to_dict()
    }), 200


# ==================== ADMIN Q&A CONTROLS ====================

@app.route('/api/admin/community/questions/<int:question_id>', methods=['PUT'])
def admin_edit_question(question_id):
    """Admin: Edit a question"""
    data = request.json
    
    # Verify admin role
    if 'user_id' not in data:
        return jsonify({'error': 'user_id is required'}), 400
    
    user = db.get_user_by_id(data['user_id'])
    if not user or user.role != 'admin':
        return jsonify({'error': 'Unauthorized. Admin access required'}), 403
    
    question = db.get_question_by_id(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    # Update question fields
    if 'title' in data:
        question.title = data['title']
    if 'content' in data:
        question.content = data['content']
    
    try:
        question.validate()
        db.save_question(question)
        updated_question = db.get_question_by_id(question_id)
        return jsonify({
            'message': 'Question updated successfully',
            'question': updated_question.to_dict()
        }), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/admin/community/questions/<int:question_id>', methods=['DELETE'])
def admin_delete_question(question_id):
    """Admin: Delete a question"""
    data = request.json or {}
    
    # Verify admin role
    if 'user_id' not in data:
        return jsonify({'error': 'user_id is required'}), 400
    
    user = db.get_user_by_id(data['user_id'])
    if not user or user.role != 'admin':
        return jsonify({'error': 'Unauthorized. Admin access required'}), 403
    
    question = db.get_question_by_id(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    db.delete_question(question_id)
    return jsonify({'message': 'Question deleted successfully'}), 200


@app.route('/api/admin/community/answers/<int:answer_id>', methods=['PUT'])
def admin_edit_answer(answer_id):
    """Admin: Edit an answer"""
    data = request.json
    
    # Verify admin role
    if 'user_id' not in data:
        return jsonify({'error': 'user_id is required'}), 400
    
    user = db.get_user_by_id(data['user_id'])
    if not user or user.role != 'admin':
        return jsonify({'error': 'Unauthorized. Admin access required'}), 403
    
    answer = db.get_answer_by_id(answer_id)
    if not answer:
        return jsonify({'error': 'Answer not found'}), 404
    
    # Update answer content
    if 'content' in data:
        answer.content = data['content']
    
    try:
        answer.validate()
        db.save_answer(answer)
        updated_answer = db.get_answer_by_id(answer_id)
        return jsonify({
            'message': 'Answer updated successfully',
            'answer': updated_answer.to_dict()
        }), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/admin/community/answers/<int:answer_id>', methods=['DELETE'])
def admin_delete_answer(answer_id):
    """Admin: Delete an answer"""
    data = request.json or {}
    
    # Verify admin role
    if 'user_id' not in data:
        return jsonify({'error': 'user_id is required'}), 400
    
    user = db.get_user_by_id(data['user_id'])
    if not user or user.role != 'admin':
        return jsonify({'error': 'Unauthorized. Admin access required'}), 403
    
    answer = db.get_answer_by_id(answer_id)
    if not answer:
        return jsonify({'error': 'Answer not found'}), 404
    
    db.delete_answer(answer_id)
    return jsonify({'message': 'Answer deleted successfully'}), 200


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ==================== RUN APPLICATION ====================

if __name__ == '__main__':
    print("🏥 Medical Appointment System API")
    print("=" * 50)
    print("Server running on: http://localhost:5000")
    print("API Documentation:")
    print("  - POST /api/register/patient")
    print("  - POST /api/register/doctor")
    print("  - POST /api/login")
    print("  - GET  /api/patients/doctors/map")
    print("  - GET  /api/health")
    print("=" * 50)
    
    # Initialize seed data
    initialize_app()
    
    app.run(debug=True, port=5000, host='0.0.0.0')
