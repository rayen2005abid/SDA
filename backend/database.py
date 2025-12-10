"""
Medical Appointment System - Database Layer
SQLite implementation
"""

import sqlite3
import os
from models import User, Doctor, Patient, TimeSlot, Appointment, Review, Notification, Question, Answer

# Use environment variable for database path, with fallback to data directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
DEFAULT_DB_PATH = os.path.join(PROJECT_ROOT, 'data', 'medical_system.db')
DB_NAME = os.environ.get('DATABASE_PATH', DEFAULT_DB_PATH)

def get_db_connection():
    """Get connection to SQLite database"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

def init_db():
    """Initialize database tables"""
    # Ensure the directory exists
    db_dir = os.path.dirname(DB_NAME)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
        print(f"✅ Created directory: {db_dir}")
    
    if not os.path.exists(DB_NAME):
        print(f"Creating new database at: {DB_NAME}")
    
    conn = get_db_connection()
    
    # Use absolute path for schema
    base_dir = os.path.dirname(os.path.abspath(__file__))
    schema_path = os.path.join(base_dir, 'schema.sql')
    
    with open(schema_path) as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    print(f"✅ Database initialized at: {DB_NAME}")

def reset_database():
    """Reset database (drop and recreate tables)"""
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
    init_db()
    print("✅ Database reset successfully")

def get_stats():
    """Get database statistics"""
    conn = get_db_connection()
    stats = {
        'total_users': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
        'total_doctors': conn.execute('SELECT COUNT(*) FROM doctors').fetchone()[0],
        'total_patients': conn.execute('SELECT COUNT(*) FROM patients').fetchone()[0],
        'total_timeslots': conn.execute('SELECT COUNT(*) FROM timeslots').fetchone()[0],
        'total_appointments': conn.execute('SELECT COUNT(*) FROM appointments').fetchone()[0],
        'total_reviews': conn.execute('SELECT COUNT(*) FROM reviews').fetchone()[0]
    }
    conn.close()
    return stats

# ========== USER OPERATIONS ==========

def save_user(user):
    """Save user to database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if user.id is None:
        # Insert new user
        cur.execute(
            'INSERT INTO users (email, password, name, role) VALUES (?, ?, ?, ?)',
            (user.email, user.password, user.name, user.role)
        )
        user.id = cur.lastrowid
        
        if user.role == 'doctor':
            cur.execute(
                'INSERT INTO doctors (id, specialty, rating, total_reviews) VALUES (?, ?, 0, 0)',
                (user.id, user.specialty)
            )
            # Update location if exists
            if hasattr(user, 'latitude') and user.latitude:
                cur.execute(
                    '''UPDATE doctors SET latitude=?, longitude=?, address=?, clinic_name=? 
                       WHERE id=?''',
                    (user.latitude, user.longitude, user.address, user.clinic_name, user.id)
                )
        elif user.role == 'patient':
            cur.execute(
                'INSERT INTO patients (id, date_of_birth, address) VALUES (?, ?, ?)',
                (user.id, user.date_of_birth, user.address)
            )
    else:
        # Update existing user
        cur.execute(
            'UPDATE users SET email=?, password=?, name=?, role=? WHERE id=?',
            (user.email, user.password, user.name, user.role, user.id)
        )
        
        if user.role == 'doctor':
            # Update doctor specifics
            cur.execute(
                '''UPDATE doctors SET specialty=?, rating=?, total_reviews=?, 
                   latitude=?, longitude=?, address=?, clinic_name=? 
                   WHERE id=?''',
                (user.specialty, user.rating, user.total_reviews, 
                 user.latitude, user.longitude, user.address, user.clinic_name, user.id)
            )
        elif user.role == 'patient':
            cur.execute(
                'UPDATE patients SET date_of_birth=?, address=? WHERE id=?',
                (user.date_of_birth, user.address, user.id)
            )

    conn.commit()
    conn.close()
    return user

def update_user_details(user_id, data):
    """Admin: Update user details"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Update base user info
    cur.execute(
        'UPDATE users SET name = ?, email = ? WHERE id = ?',
        (data['name'], data['email'], user_id)
    )
    
    conn.commit()
    conn.close()
    return get_user_by_id(user_id)

def get_user_by_id(user_id):
    """Find user by ID"""
    conn = get_db_connection()
    user_row = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    if user_row is None:
        conn.close()
        return None
        
    if user_row['role'] == 'doctor':
        doc_row = conn.execute('SELECT * FROM doctors WHERE id = ?', (user_id,)).fetchone()
        if not doc_row:
            print(f"Error: User {user_id} is role 'doctor' but missing from doctors table")
            conn.close()
            return None
            
        user = Doctor(user_row['id'], user_row['email'], user_row['password'], user_row['name'], doc_row['specialty'])
        user.rating = doc_row['rating']
        user.total_reviews = doc_row['total_reviews']
        user.set_location(doc_row['latitude'], doc_row['longitude'], doc_row['address'], doc_row['clinic_name'])
        
    elif user_row['role'] == 'patient':
        pat_row = conn.execute('SELECT * FROM patients WHERE id = ?', (user_id,)).fetchone()
        if not pat_row:
            print(f"Error: User {user_id} is role 'patient' but missing from patients table")
            conn.close()
            return None
            
        user = Patient(user_row['id'], user_row['email'], user_row['password'], user_row['name'])
        user.date_of_birth = pat_row['date_of_birth']
        user.address = pat_row['address']
        
    else:
        # Admin or other roles - return base User
        user = User(user_row['id'], user_row['email'], user_row['password'], user_row['name'], user_row['role'])
        
    conn.close()
    return user

def get_user_by_email(email):
    """Find user by email"""
    conn = get_db_connection()
    user_row = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    
    if user_row:
        return get_user_by_id(user_row['id'])
    return None

def get_all_users():
    """Get all users for admin"""
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM users ORDER BY created_at DESC').fetchall()
    conn.close()
    
    users = []
    for row in rows:
        users.append(User(row['id'], row['email'], None, row['name'], row['role']).to_dict())
    return users

def delete_user(user_id):
    """Delete a user and cascade delete related data"""
    conn = get_db_connection()
    conn.execute('PRAGMA foreign_keys = ON')
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()

# ========== DOCTOR OPERATIONS ==========

def get_all_doctors():
    """Get all doctors"""
    conn = get_db_connection()
    doctor_ids = conn.execute('SELECT id FROM doctors').fetchall()
    conn.close()
    return [get_user_by_id(row['id']) for row in doctor_ids]

def get_doctor_by_id(doctor_id):
    """Get doctor by ID"""
    return get_user_by_id(doctor_id)  # Re-use generic user fetcher

def get_doctors_with_location():
    """Get doctors that have set their location"""
    doctors = get_all_doctors()
    return [d for d in doctors if d.latitude is not None]

def search_doctors(specialty=None):
    """Search doctors by specialty"""
    conn = get_db_connection()
    if specialty:
        doctor_ids = conn.execute('SELECT id FROM doctors WHERE specialty = ?', (specialty,)).fetchall()
    else:
        return get_all_doctors()
    conn.close()
    return [get_user_by_id(row['id']) for row in doctor_ids]

# ========== PATIENT OPERATIONS ==========

def get_patient_by_id(patient_id):
    """Get patient by ID"""
    return get_user_by_id(patient_id)

# ========== TIMESLOT OPERATIONS ==========

def save_timeslot(timeslot):
    """Save timeslot"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if timeslot.id is None:
        cur.execute(
            'INSERT INTO timeslots (doctor_id, date, start_time, end_time, is_available) VALUES (?, ?, ?, ?, ?)',
            (timeslot.doctor_id, timeslot.date, timeslot.start_time, timeslot.end_time, timeslot.is_available)
        )
        timeslot.id = cur.lastrowid
    else:
        cur.execute(
            'UPDATE timeslots SET is_available = ? WHERE id = ?',
            (timeslot.is_available, timeslot.id)
        )
    
    conn.commit()
    conn.close()
    return timeslot

def get_timeslot_by_id(slot_id):
    """Get timeslot by ID"""
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM timeslots WHERE id = ?', (slot_id,)).fetchone()
    conn.close()
    
    if row:
        lt = TimeSlot(row['id'], row['doctor_id'], row['date'], row['start_time'], row['end_time'])
        lt.is_available = bool(row['is_available'])
        return lt
    return None

def get_doctor_timeslots(doctor_id):
    """Get all timeslots for a doctor"""
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM timeslots WHERE doctor_id = ?', (doctor_id,)).fetchall()
    conn.close()
    
    slots = []
    for row in rows:
        ts = TimeSlot(row['id'], row['doctor_id'], row['date'], row['start_time'], row['end_time'])
        ts.is_available = bool(row['is_available'])
        slots.append(ts)
    return slots

def get_available_slots(doctor_id):
    """Get available timeslots for a doctor"""
    all_slots = get_doctor_timeslots(doctor_id)
    return [s for s in all_slots if s.is_available]

def delete_timeslot(slot_id):
    """Delete a timeslot"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM timeslots WHERE id = ?', (slot_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

# ========== APPOINTMENT OPERATIONS ==========

def save_appointment(appointment):
    """Save appointment"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if appointment.id is None:
        cur.execute(
            'INSERT INTO appointments (patient_id, doctor_id, timeslot_id, status, notes) VALUES (?, ?, ?, ?, ?)',
            (appointment.patient_id, appointment.doctor_id, appointment.timeslot_id, appointment.status, appointment.notes)
        )
        appointment.id = cur.lastrowid
        
        # Also mark timeslot as booked
        cur.execute('UPDATE timeslots SET is_available = 0 WHERE id = ?', (appointment.timeslot_id,))
    else:
        # Update status
        cur.execute(
            'UPDATE appointments SET status = ? WHERE id = ?',
            (appointment.status, appointment.id)
        )
        
        # If cancelled, release timeslot
        if appointment.status == 'cancelled':
            cur.execute('UPDATE timeslots SET is_available = 1 WHERE id = ?', (appointment.timeslot_id,))
            
    conn.commit()
    conn.close()
    return appointment

def get_appointment_by_id(appointment_id):
    """Get appointment by ID"""
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM appointments WHERE id = ?', (appointment_id,)).fetchone()
    conn.close()
    
    if row:
        apt = Appointment(row['id'], row['patient_id'], row['doctor_id'], row['timeslot_id'])
        apt.status = row['status']
        apt.notes = row['notes']
        return apt
    return None

def get_patient_appointments(patient_id):
    """Get all appointments for a patient"""
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM appointments WHERE patient_id = ?', (patient_id,)).fetchall()
    conn.close()
    
    apts = []
    for row in rows:
        apt = Appointment(row['id'], row['patient_id'], row['doctor_id'], row['timeslot_id'])
        apt.status = row['status']
        apt.notes = row['notes']
        apts.append(apt)
    return apts

def get_all_appointments_admin():
    """Get all appointments for admin"""
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM appointments ORDER BY created_at DESC').fetchall()
    conn.close()
    
    appointments = []
    for row in rows:
        apt = Appointment(row['id'], row['patient_id'], row['doctor_id'], row['timeslot_id'])
        apt.status = row['status']
        apt.notes = row['notes']
        appointments.append(apt)
    return appointments

def get_doctor_appointments(doctor_id):
    """Get all appointments for a doctor"""
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM appointments WHERE doctor_id = ?', (doctor_id,)).fetchall()
    conn.close()
    
    apts = []
    for row in rows:
        apt = Appointment(row['id'], row['patient_id'], row['doctor_id'], row['timeslot_id'])
        apt.status = row['status']
        apt.notes = row['notes']
        apts.append(apt)
    return apts

def get_upcoming_appointments(user_id, role):
    """Get upcoming appointments"""
    if role == 'patient':
        apts = get_patient_appointments(user_id)
    else:
        apts = get_doctor_appointments(user_id)
    return [a for a in apts if a.status in ['pending', 'confirmed']]

def get_past_appointments(user_id, role):
    """Get past appointments"""
    if role == 'patient':
        apts = get_patient_appointments(user_id)
    else:
        apts = get_doctor_appointments(user_id)
    return [a for a in apts if a.status in ['completed', 'cancelled']]

# ========== REVIEW OPERATIONS ==========

def save_review(review):
    """Save review"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if review.id is None:
        cur.execute(
            'INSERT INTO reviews (doctor_id, patient_id, appointment_id, rating, comment) VALUES (?, ?, ?, ?, ?)',
            (review.doctor_id, review.patient_id, review.appointment_id, review.rating, review.comment)
        )
        review.id = cur.lastrowid
        
        # Update doctor stats
        # This is a bit complex in SQL, usually better to re-calculate average
        cur.execute('SELECT AVG(rating), COUNT(*) FROM reviews WHERE doctor_id = ?', (review.doctor_id,))
        avg, count = cur.fetchone()
        cur.execute('UPDATE doctors SET rating = ?, total_reviews = ? WHERE id = ?', (avg, count, review.doctor_id))
        
    conn.commit()
    conn.close()
    return review

def get_doctor_reviews(doctor_id):
    """Get all reviews for a doctor"""
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM reviews WHERE doctor_id = ?', (doctor_id,)).fetchall()
    conn.close()
    
    reviews = []
    for row in rows:
        reviews.append(Review(row['id'], row['doctor_id'], row['patient_id'], row['appointment_id'], row['rating'], row['comment']))
    return reviews

def get_all_reviews():
    """Admin: Get all reviews"""
    conn = get_db_connection()
    # Join with users to get names if needed, but for now just raw reviews
    # Better to fetch names in frontend or join here. Let's do simple fetch first.
    rows = conn.execute('''
        SELECT r.*, d.name as doctor_name, p.name as patient_name 
        FROM reviews r
        JOIN users d ON r.doctor_id = d.id
        JOIN users p ON r.patient_id = p.id
        ORDER BY r.created_at DESC
    ''').fetchall()
    conn.close()
    
    reviews = []
    for row in rows:
        r = Review(row['id'], row['doctor_id'], row['patient_id'], row['appointment_id'], row['rating'], row['comment'])
        # Attach names dynamically for display
        r.doctor_name = row['doctor_name']
        r.patient_name = row['patient_name']
        r.created_at = row['created_at']
        reviews.append(r)
    return reviews

def delete_review(review_id):
    """Admin: Delete a review"""
    conn = get_db_connection()
    
    # Get review first to update stats later (optional but good practice)
    # For now, just delete
    conn.execute('DELETE FROM reviews WHERE id = ?', (review_id,))
    
    conn.commit()
    conn.close()

def has_reviewed_appointment(patient_id, appointment_id):
    """Check if reviewed"""
    conn = get_db_connection()
    row = conn.execute(
        'SELECT 1 FROM reviews WHERE patient_id = ? AND appointment_id = ?', 
        (patient_id, appointment_id)
    ).fetchone()
    conn.close()
    return bool(row)

# ========== NOTIFICATION OPERATIONS ==========

def save_notification(notification):
    """Save notification"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if notification.id is None:
        cur.execute(
            'INSERT INTO notifications (user_id, type, message, appointment_id, read) VALUES (?, ?, ?, ?, ?)',
            (notification.user_id, notification.type, notification.message, notification.appointment_id, notification.read)
        )
        notification.id = cur.lastrowid
    else:
        # Update read status
        cur.execute(
            'UPDATE notifications SET read = ? WHERE id = ?',
            (notification.read, notification.id)
        )
        
    conn.commit()
    conn.close()
    return notification

def get_notification_by_id(notification_id):
    """Get notification by ID"""
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM notifications WHERE id = ?', (notification_id,)).fetchone()
    conn.close()
    
    if row:
        n = Notification(row['id'], row['user_id'], row['type'], row['message'], row['appointment_id'])
        n.read = bool(row['read'])
        return n
    return None

def get_user_notifications(user_id):
    """Get all notifications for a user"""
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC', (user_id,)).fetchall()
    conn.close()
    
    notifs = []
    for row in rows:
        n = Notification(row['id'], row['user_id'], row['type'], row['message'], row['appointment_id'])
        n.read = bool(row['read'])
        notifs.append(n)
    return notifs

def get_unread_notifications(user_id):
    """Get unread notifications"""
    conn = get_db_connection()
    rows = conn.execute(
        'SELECT * FROM notifications WHERE user_id = ? AND read = 0 ORDER BY created_at DESC', 
        (user_id,)
    ).fetchall()
    conn.close()
    
    notifs = []
    for row in rows:
        n = Notification(row['id'], row['user_id'], row['type'], row['message'], row['appointment_id'])
        n.read = bool(row['read'])
        notifs.append(n)
    return notifs

# ========== COMMUNITY Q&A OPERATIONS ==========

def save_question(question):
    """Save question to database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if question.id is None:
        cur.execute(
            'INSERT INTO questions (user_id, title, content, votes) VALUES (?, ?, ?, ?)',
            (question.user_id, question.title, question.content, question.votes)
        )
        question.id = cur.lastrowid
    else:
        cur.execute(
            'UPDATE questions SET title=?, content=?, votes=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
            (question.title, question.content, question.votes, question.id)
        )
    
    conn.commit()
    conn.close()
    return question

def get_question_by_id(question_id):
    """Get question by ID with user info"""
    conn = get_db_connection()
    row = conn.execute('''
        SELECT q.*, u.name as user_name,
               (SELECT COUNT(*) FROM answers WHERE question_id = q.id) as answer_count
        FROM questions q
        JOIN users u ON q.user_id = u.id
        WHERE q.id = ?
    ''', (question_id,)).fetchone()
    conn.close()
    
    if row:
        q = Question(row['id'], row['user_id'], row['title'], row['content'])
        q.votes = row['votes']
        q.created_at = row['created_at']
        q.updated_at = row['updated_at']
        q.user_name = row['user_name']
        q.answer_count = row['answer_count']
        return q
    return None

def get_all_questions():
    """Get all questions with user info and answer count"""
    conn = get_db_connection()
    rows = conn.execute('''
        SELECT q.*, u.name as user_name,
               (SELECT COUNT(*) FROM answers WHERE question_id = q.id) as answer_count
        FROM questions q
        JOIN users u ON q.user_id = u.id
        ORDER BY q.created_at DESC
    ''').fetchall()
    conn.close()
    
    questions = []
    for row in rows:
        q = Question(row['id'], row['user_id'], row['title'], row['content'])
        q.votes = row['votes']
        q.created_at = row['created_at']
        q.updated_at = row['updated_at']
        q.user_name = row['user_name']
        q.answer_count = row['answer_count']
        questions.append(q)
    return questions

def delete_question(question_id):
    """Delete a question (and cascade delete answers)"""
    conn = get_db_connection()
    conn.execute('DELETE FROM questions WHERE id = ?', (question_id,))
    conn.commit()
    conn.close()

def vote_question(question_id, user_id, vote_type):
    """Vote on a question (upvote or downvote) - one vote per user"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Check if user has already voted
    existing_vote = conn.execute(
        'SELECT vote_type FROM question_votes WHERE question_id = ? AND user_id = ?',
        (question_id, user_id)
    ).fetchone()
    
    vote_value = 1 if vote_type == 'upvote' else -1
    
    if existing_vote:
        old_vote = existing_vote['vote_type']
        if old_vote == vote_value:
            # User is clicking the same vote again - remove vote
            conn.execute('DELETE FROM question_votes WHERE question_id = ? AND user_id = ?',
                        (question_id, user_id))
            conn.execute('UPDATE questions SET votes = votes - ? WHERE id = ?',
                        (vote_value, question_id))
        else:
            # User is changing their vote
            conn.execute('UPDATE question_votes SET vote_type = ? WHERE question_id = ? AND user_id = ?',
                        (vote_value, question_id, user_id))
            # Update votes: remove old vote and add new vote (difference is 2)
            conn.execute('UPDATE questions SET votes = votes + ? WHERE id = ?',
                        (vote_value * 2, question_id))
    else:
        # New vote
        conn.execute('INSERT INTO question_votes (question_id, user_id, vote_type) VALUES (?, ?, ?)',
                    (question_id, user_id, vote_value))
        conn.execute('UPDATE questions SET votes = votes + ? WHERE id = ?',
                    (vote_value, question_id))
    
    conn.commit()
    conn.close()
    return get_question_by_id(question_id)

def save_answer(answer):
    """Save answer to database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if answer.id is None:
        cur.execute(
            'INSERT INTO answers (question_id, user_id, content, votes, is_accepted) VALUES (?, ?, ?, ?, ?)',
            (answer.question_id, answer.user_id, answer.content, answer.votes, answer.is_accepted)
        )
        answer.id = cur.lastrowid
    else:
        cur.execute(
            'UPDATE answers SET content=?, votes=?, is_accepted=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
            (answer.content, answer.votes, answer.is_accepted, answer.id)
        )
    
    conn.commit()
    conn.close()
    return answer

def get_answer_by_id(answer_id):
    """Get answer by ID with user info"""
    conn = get_db_connection()
    row = conn.execute('''
        SELECT a.*, u.name as user_name, u.role as user_role
        FROM answers a
        JOIN users u ON a.user_id = u.id
        WHERE a.id = ?
    ''', (answer_id,)).fetchone()
    conn.close()
    
    if row:
        a = Answer(row['id'], row['question_id'], row['user_id'], row['content'])
        a.votes = row['votes']
        a.is_accepted = bool(row['is_accepted'])
        a.created_at = row['created_at']
        a.updated_at = row['updated_at']
        a.user_name = row['user_name']
        a.user_role = row['user_role']
        return a
    return None

def get_question_answers(question_id):
    """Get all answers for a question"""
    conn = get_db_connection()
    rows = conn.execute('''
        SELECT a.*, u.name as user_name, u.role as user_role
        FROM answers a
        JOIN users u ON a.user_id = u.id
        WHERE a.question_id = ?
        ORDER BY a.is_accepted DESC, a.votes DESC, a.created_at ASC
    ''', (question_id,)).fetchall()
    conn.close()
    
    answers = []
    for row in rows:
        a = Answer(row['id'], row['question_id'], row['user_id'], row['content'])
        a.votes = row['votes']
        a.is_accepted = bool(row['is_accepted'])
        a.created_at = row['created_at']
        a.updated_at = row['updated_at']
        a.user_name = row['user_name']
        a.user_role = row['user_role']
        answers.append(a)
    return answers

def delete_answer(answer_id):
    """Delete an answer"""
    conn = get_db_connection()
    conn.execute('DELETE FROM answers WHERE id = ?', (answer_id,))
    conn.commit()
    conn.close()

def vote_answer(answer_id, user_id, vote_type):
    """Vote on an answer (upvote or downvote) - one vote per user"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Check if user has already voted
    existing_vote = conn.execute(
        'SELECT vote_type FROM answer_votes WHERE answer_id = ? AND user_id = ?',
        (answer_id, user_id)
    ).fetchone()
    
    vote_value = 1 if vote_type == 'upvote' else -1
    
    if existing_vote:
        old_vote = existing_vote['vote_type']
        if old_vote == vote_value:
            # User is clicking the same vote again - remove vote
            conn.execute('DELETE FROM answer_votes WHERE answer_id = ? AND user_id = ?',
                        (answer_id, user_id))
            conn.execute('UPDATE answers SET votes = votes - ? WHERE id = ?',
                        (vote_value, answer_id))
        else:
            # User is changing their vote
            conn.execute('UPDATE answer_votes SET vote_type = ? WHERE answer_id = ? AND user_id = ?',
                        (vote_value, answer_id, user_id))
            # Update votes: remove old vote and add new vote (difference is 2)
            conn.execute('UPDATE answers SET votes = votes + ? WHERE id = ?',
                        (vote_value * 2, answer_id))
    else:
        # New vote
        conn.execute('INSERT INTO answer_votes (answer_id, user_id, vote_type) VALUES (?, ?, ?)',
                    (answer_id, user_id, vote_value))
        conn.execute('UPDATE answers SET votes = votes + ? WHERE id = ?',
                    (vote_value, answer_id))
    
    conn.commit()
    conn.close()
    return get_answer_by_id(answer_id)

def accept_answer(answer_id, question_id):
    """Mark an answer as accepted (unmark others for same question)"""
    conn = get_db_connection()
    # First, unmark all answers for this question
    conn.execute('UPDATE answers SET is_accepted = 0 WHERE question_id = ?', (question_id,))
    # Then mark this answer as accepted
    conn.execute('UPDATE answers SET is_accepted = 1 WHERE id = ?', (answer_id,))
    conn.commit()
    conn.close()
    return get_answer_by_id(answer_id)
