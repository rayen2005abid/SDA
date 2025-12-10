"""
Medical Appointment System - Domain Models
All classes for the system (OOP principles demonstration)
"""

class User:
    """Base class for Patient and Doctor (Inheritance concept)"""
    def __init__(self, id, email, password, name, role):
        self.id = id
        self.email = email
        self.password = password
        self.name = name
        self.role = role  # 'patient' or 'doctor'
    
    def to_dict(self):
        """Convert object to dictionary (for JSON responses)"""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role
        }


class Patient(User):
    """Patient inherits from User (Inheritance)"""
    def __init__(self, id, email, password, name):
        super().__init__(id, email, password, name, role='patient')
        self.appointments = []  # List of appointment IDs
        self.date_of_birth = None
        self.address = None
    
    def book_appointment(self, appointment):
        """Business logic: patient books appointment"""
        self.appointments.append(appointment.id)
        return True
    
    def view_appointments(self):
        """Get all patient's appointments"""
        return self.appointments
    
    def cancel_appointment(self, appointment_id):
        """Remove appointment from patient's list"""
        if appointment_id in self.appointments:
            self.appointments.remove(appointment_id)
            return True
        return False


class Doctor(User):
    """Doctor inherits from User (Inheritance)"""
    def __init__(self, id, email, password, name, specialty):
        super().__init__(id, email, password, name, role='doctor')
        self.specialty = specialty
        self.timeslots = []  # List of TimeSlot objects
        self.appointments = []  # List of appointment IDs
        self.rating = 0.0
        self.total_reviews = 0
        
        # Location data for Google Maps
        self.latitude = None
        self.longitude = None
        self.address = None
        self.clinic_name = None
    
    def set_location(self, latitude, longitude, address, clinic_name):
        """Set doctor's location for map display"""
        self.latitude = latitude
        self.longitude = longitude
        self.address = address
        self.clinic_name = clinic_name
    
    def add_timeslot(self, timeslot):
        """Doctor adds availability"""
        self.timeslots.append(timeslot)
    
    def remove_timeslot(self, timeslot_id):
        """Remove a time slot"""
        self.timeslots = [slot for slot in self.timeslots if slot.id != timeslot_id]
    
    def get_available_slots(self):
        """Get only available (not booked) slots"""
        return [slot for slot in self.timeslots if slot.is_available]
    
    def update_rating(self, new_rating):
        """Update doctor's average rating"""
        total_score = self.rating * self.total_reviews
        self.total_reviews += 1
        self.rating = (total_score + new_rating) / self.total_reviews
    
    def to_dict(self):
        """Override parent method (Polymorphism)"""
        data = super().to_dict()
        data['specialty'] = self.specialty
        data['rating'] = round(self.rating, 1)
        data['total_reviews'] = self.total_reviews
        data['latitude'] = self.latitude
        data['longitude'] = self.longitude
        data['address'] = self.address
        data['clinic_name'] = self.clinic_name
        return data


class TimeSlot:
    """Represents a time slot in doctor's schedule"""
    def __init__(self, id, doctor_id, date, start_time, end_time):
        self.id = id
        self.doctor_id = doctor_id
        self.date = date  # Format: "YYYY-MM-DD"
        self.start_time = start_time  # Format: "HH:MM"
        self.end_time = end_time  # Format: "HH:MM"
        self.is_available = True
    
    def book(self):
        """Mark slot as booked"""
        if not self.is_available:
            raise Exception("Slot already booked!")
        self.is_available = False
    
    def release(self):
        """Make slot available again (after cancellation)"""
        self.is_available = True
    
    def to_dict(self):
        return {
            'id': self.id,
            'doctor_id': self.doctor_id,
            'date': self.date,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'is_available': self.is_available
        }


class Appointment:
    """Represents a booked appointment (Association between Patient and Doctor)"""
    def __init__(self, id, patient_id, doctor_id, timeslot_id):
        self.id = id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.timeslot_id = timeslot_id
        self.status = 'pending'  # pending, confirmed, completed, cancelled
        self.notes = None
        self.created_at = None
    
    def confirm(self):
        """Change status to confirmed"""
        self.status = 'confirmed'
    
    def complete(self):
        """Mark appointment as completed"""
        self.status = 'completed'
    
    def cancel(self):
        """Cancel the appointment"""
        self.status = 'cancelled'
    
    def is_completed(self):
        """Check if appointment is completed"""
        return self.status == 'completed'
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'doctor_id': self.doctor_id,
            'timeslot_id': self.timeslot_id,
            'status': self.status,
            'notes': self.notes
        }


class Review:
    """Rating system (Composition: Review is part of Doctor)"""
    def __init__(self, id, doctor_id, patient_id, appointment_id, rating, comment):
        self.id = id
        self.doctor_id = doctor_id
        self.patient_id = patient_id
        self.appointment_id = appointment_id
        self.rating = rating  # 1-5
        self.comment = comment
    
    def validate_rating(self):
        """Ensure rating is between 1 and 5"""
        if not (1 <= self.rating <= 5):
            raise ValueError("Rating must be between 1 and 5")
    
    def to_dict(self):
        return {
            'id': self.id,
            'doctor_id': self.doctor_id,
            'patient_id': self.patient_id,
            'appointment_id': self.appointment_id,
            'rating': self.rating,
            'comment': self.comment
        }


class Notification:
    """Notification system for appointments"""
    def __init__(self, id, user_id, notification_type, message, appointment_id=None):
        self.id = id
        self.user_id = user_id
        self.type = notification_type  # 'booking', 'cancellation', 'confirmation', 'completion'
        self.message = message
        self.appointment_id = appointment_id
        self.read = False
        self.created_at = None
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.read = True
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'message': self.message,
            'appointment_id': self.appointment_id,
            'read': self.read,
            'created_at': self.created_at
        }


class Question:
    """Community question (Stack Overflow style)"""
    def __init__(self, id, user_id, title, content):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.content = content
        self.votes = 0
        self.created_at = None
        self.updated_at = None
        self.answer_count = 0  # Will be populated by database query
        self.user_name = None  # Will be populated by database query
    
    def upvote(self):
        """Increase vote count"""
        self.votes += 1
    
    def downvote(self):
        """Decrease vote count"""
        self.votes -= 1
    
    def validate(self):
        """Validate question data"""
        if not self.title or len(self.title.strip()) < 5:
            raise ValueError("Title must be at least 5 characters")
        if not self.content or len(self.content.strip()) < 10:
            raise ValueError("Content must be at least 10 characters")
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'title': self.title,
            'content': self.content,
            'votes': self.votes,
            'answer_count': self.answer_count,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }


class Answer:
    """Answer to a community question"""
    def __init__(self, id, question_id, user_id, content):
        self.id = id
        self.question_id = question_id
        self.user_id = user_id
        self.content = content
        self.votes = 0
        self.is_accepted = False
        self.created_at = None
        self.updated_at = None
        self.user_name = None  # Will be populated by database query
        self.user_role = None  # Will be populated by database query
    
    def upvote(self):
        """Increase vote count"""
        self.votes += 1
    
    def downvote(self):
        """Decrease vote count"""
        self.votes -= 1
    
    def accept(self):
        """Mark answer as accepted"""
        self.is_accepted = True
    
    def validate(self):
        """Validate answer data"""
        if not self.content or len(self.content.strip()) < 10:
            raise ValueError("Answer must be at least 10 characters")
    
    def to_dict(self):
        return {
            'id': self.id,
            'question_id': self.question_id,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'user_role': self.user_role,
            'content': self.content,
            'votes': self.votes,
            'is_accepted': self.is_accepted,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
