"""
Medical Appointment System - Database Layer
In-memory storage using Python dictionaries
(In production, replace with PostgreSQL/MySQL)
"""

# In-memory "database" (just Python dictionaries)
users = {}          # {user_id: User object}
doctors = {}        # {doctor_id: Doctor object}
patients = {}       # {patient_id: Patient object}
timeslots = {}      # {slot_id: TimeSlot object}
appointments = {}   # {appointment_id: Appointment object}
reviews = {}        # {review_id: Review object}
notifications = {}  # {notification_id: Notification object}

# Counters for generating IDs
next_user_id = 1
next_timeslot_id = 1
next_appointment_id = 1
next_review_id = 1
next_notification_id = 1


# ========== USER OPERATIONS ==========

def save_user(user):
    """Save user to 'database'"""
    global next_user_id
    user.id = next_user_id
    users[user.id] = user
    next_user_id += 1
    return user


def get_user_by_id(user_id):
    """Find user by ID"""
    return users.get(user_id)


def get_user_by_email(email):
    """Find user by email"""
    for user in users.values():
        if user.email == email:
            return user
    return None


def get_all_users():
    """Get all users"""
    return list(users.values())


# ========== DOCTOR OPERATIONS ==========

def get_all_doctors():
    """Get all doctors"""
    return list(doctors.values())


def get_doctor_by_id(doctor_id):
    """Get doctor by ID"""
    return doctors.get(doctor_id)


def get_doctors_with_location():
    """Get doctors that have set their location (for map)"""
    return [
        doc for doc in doctors.values() 
        if doc.latitude is not None and doc.longitude is not None
    ]


def search_doctors(specialty=None):
    """Search doctors by specialty"""
    if specialty:
        return [doc for doc in doctors.values() if doc.specialty == specialty]
    return get_all_doctors()


# ========== PATIENT OPERATIONS ==========

def get_patient_by_id(patient_id):
    """Get patient by ID"""
    return patients.get(patient_id)


# ========== TIMESLOT OPERATIONS ==========

def save_timeslot(timeslot):
    """Save timeslot"""
    global next_timeslot_id
    timeslot.id = next_timeslot_id
    timeslots[timeslot.id] = timeslot
    next_timeslot_id += 1
    return timeslot


def get_timeslot_by_id(slot_id):
    """Get timeslot by ID"""
    return timeslots.get(slot_id)


def get_doctor_timeslots(doctor_id):
    """Get all timeslots for a doctor"""
    return [slot for slot in timeslots.values() if slot.doctor_id == doctor_id]


def get_available_slots(doctor_id):
    """Get available timeslots for a doctor"""
    return [
        slot for slot in timeslots.values() 
        if slot.doctor_id == doctor_id and slot.is_available
    ]


def delete_timeslot(slot_id):
    """Delete a timeslot"""
    if slot_id in timeslots:
        del timeslots[slot_id]
        return True
    return False


# ========== APPOINTMENT OPERATIONS ==========

def save_appointment(appointment):
    """Save appointment"""
    global next_appointment_id
    appointment.id = next_appointment_id
    appointments[appointment.id] = appointment
    next_appointment_id += 1
    return appointment


def get_appointment_by_id(appointment_id):
    """Get appointment by ID"""
    return appointments.get(appointment_id)


def get_patient_appointments(patient_id):
    """Get all appointments for a patient"""
    return [
        apt for apt in appointments.values() 
        if apt.patient_id == patient_id
    ]


def get_doctor_appointments(doctor_id):
    """Get all appointments for a doctor"""
    return [
        apt for apt in appointments.values() 
        if apt.doctor_id == doctor_id
    ]


def get_upcoming_appointments(user_id, role):
    """Get upcoming appointments (pending/confirmed)"""
    if role == 'patient':
        all_appointments = get_patient_appointments(user_id)
    else:
        all_appointments = get_doctor_appointments(user_id)
    
    return [
        apt for apt in all_appointments 
        if apt.status in ['pending', 'confirmed']
    ]


def get_past_appointments(user_id, role):
    """Get past appointments (completed/cancelled)"""
    if role == 'patient':
        all_appointments = get_patient_appointments(user_id)
    else:
        all_appointments = get_doctor_appointments(user_id)
    
    return [
        apt for apt in all_appointments 
        if apt.status in ['completed', 'cancelled']
    ]


# ========== REVIEW OPERATIONS ==========

def save_review(review):
    """Save review"""
    global next_review_id
    review.id = next_review_id
    reviews[review.id] = review
    next_review_id += 1
    return review


def get_doctor_reviews(doctor_id):
    """Get all reviews for a doctor"""
    return [
        review for review in reviews.values() 
        if review.doctor_id == doctor_id
    ]


def has_reviewed_appointment(patient_id, appointment_id):
    """Check if patient already reviewed an appointment"""
    for review in reviews.values():
        if review.patient_id == patient_id and review.appointment_id == appointment_id:
            return True
    return False


# ========== NOTIFICATION OPERATIONS ==========

def save_notification(notification):
    """Save notification"""
    global next_notification_id
    notification.id = next_notification_id
    notifications[notification.id] = notification
    next_notification_id += 1
    return notification


def get_notification_by_id(notification_id):
    """Get notification by ID"""
    return notifications.get(notification_id)


def get_user_notifications(user_id):
    """Get all notifications for a user"""
    return [
        notif for notif in notifications.values()
        if notif.user_id == user_id
    ]


def get_unread_notifications(user_id):
    """Get unread notifications for a user"""
    return [
        notif for notif in notifications.values()
        if notif.user_id == user_id and not notif.read
    ]


# ========== UTILITY FUNCTIONS ==========

def reset_database():
    """Clear all data (for testing)"""
    global users, doctors, patients, timeslots, appointments, reviews, notifications
    global next_user_id, next_timeslot_id, next_appointment_id, next_review_id, next_notification_id
    
    users = {}
    doctors = {}
    patients = {}
    timeslots = {}
    appointments = {}
    reviews = {}
    notifications = {}
    
    next_user_id = 1
    next_timeslot_id = 1
    next_appointment_id = 1
    next_review_id = 1
    next_notification_id = 1
    
    print("✅ Database reset successfully")


def get_stats():
    """Get database statistics"""
    return {
        'total_users': len(users),
        'total_doctors': len(doctors),
        'total_patients': len(patients),
        'total_timeslots': len(timeslots),
        'total_appointments': len(appointments),
        'total_reviews': len(reviews)
    }
