"""
Medical Appointment System - Main Flask Application
All API routes for the system
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from models import Patient, Doctor, TimeSlot, Appointment, Review, Notification
import database as db
import auth
from datetime import datetime
import seed

app = Flask(__name__)
CORS(app)  # Allow frontend to connect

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
    
    # Create notification for doctor (if patient cancelled)
    if doctor and patient:
        doctor_notification = Notification(
            id=None,
            user_id=doctor.id,
            notification_type='cancellation',
            message=f'{patient.name} cancelled their appointment',
            appointment_id=appointment.id
        )
        db.save_notification(doctor_notification)
    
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
    if patient:
        patient_notification = Notification(
            id=None,
            user_id=patient.id,
            notification_type='confirmation',
            message='Your appointment has been confirmed',
            appointment_id=appointment.id
        )
        db.save_notification(patient_notification)
    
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
    
    # Create notification for patient
    patient = db.get_patient_by_id(appointment.patient_id)
    if patient:
        patient_notification = Notification(
            id=None,
            user_id=patient.id,
            notification_type='completion',
            message='Your appointment has been completed',
            appointment_id=appointment.id
        )
        db.save_notification(patient_notification)
    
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
