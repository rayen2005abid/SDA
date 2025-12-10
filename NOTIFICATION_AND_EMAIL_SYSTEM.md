# 📨 Complete Notification & Email System

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    APPOINTMENT BOOKING                       │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
            ┌───────────────────────────────┐
            │  Appointment Created (Pending) │
            └───────────────────────────────┘
                    │                   │
                    ├──────────────────┤
                    ▼                  ▼
        ┌─────────────────────┐  ┌──────────────────┐
        │ DB Notification     │  │  Doctor Notified │
        │ Type: 'booking'     │  │  (In Dashboard)  │
        └─────────────────────┘  └──────────────────┘
                    │
                    │  (No email at booking)
                    ▼
┌─────────────────────────────────────────────────────────────┐
│                  DOCTOR CONFIRMS APPOINTMENT                 │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
            ┌───────────────────────────────┐
            │  Appointment → 'confirmed'    │
            └───────────────────────────────┘
                    │                   │
                    ├──────────────────┤
                    ▼                  ▼
        ┌─────────────────────┐  ┌──────────────────────┐
        │ DB Notification     │  │ Mailjet Email Sent   │
        │ Type:'confirmation' │  │ To: Patient Email    │
        └─────────────────────┘  └──────────────────────┘
                                        │
                                        ├─► Subject: Appointment Confirmed
                                        ├─► Date/Time Details
                                        ├─► Doctor Info
                                        └─► Arrival Instructions

┌─────────────────────────────────────────────────────────────┐
│              APPOINTMENT CANCELLATION PATH                   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
            ┌───────────────────────────────┐
            │  Appointment → 'cancelled'    │
            │  Timeslot → 'available'       │
            └───────────────────────────────┘
                    │                   │
                    ├──────────────────┤
                    ▼                  ▼
        ┌─────────────────────┐  ┌──────────────────────┐
        │ DB Notification     │  │ Mailjet Email Sent   │
        │ Type:'cancellation' │  │ To: Other Party      │
        └─────────────────────┘  └──────────────────────┘
                                        │
                                        ├─► Subject: Appointment Cancelled
                                        ├─► Who Cancelled
                                        ├─► Original Date/Time
                                        └─► Support Contact
```

---

## Data Flow: Book → Confirm → Emails

### 1️⃣ Patient Books Appointment
```
POST /api/appointments/book
├─ Create Appointment (status: 'pending')
├─ Mark TimeSlot (is_available: false)
├─ Create DB Notification for Doctor
│  └─ type: 'booking'
│     message: 'New appointment request from John'
│     read: false
└─ Response: Appointment created
   (No email sent)
```

### 2️⃣ Doctor Confirms Appointment
```
PUT /api/appointments/{id}/confirm
├─ Update Appointment (status: 'confirmed')
├─ Create DB Notification for Patient
│  └─ type: 'confirmation'
│     message: 'Your appointment has been confirmed'
│     read: false
├─ Send Mailjet Email to Patient
│  └─ subject: 'Appointment Confirmation: #123'
│     includes: date, time, doctor details
│     sender: no-reply@medibook.com
└─ Response: Appointment confirmed + Email queued
```

### 3️⃣ Patient/Doctor Cancels Appointment
```
PUT /api/appointments/{id}/cancel
├─ Update Appointment (status: 'cancelled')
├─ Release TimeSlot (is_available: true)
├─ Create DB Notification for Other Party
│  └─ type: 'cancellation'
│     message: 'Dr. Smith cancelled the appointment'
│     read: false
├─ Send Mailjet Email to Other Party
│  └─ subject: 'Appointment Cancelled: #123'
│     includes: who cancelled, date, time
│     sender: no-reply@medibook.com
└─ Response: Appointment cancelled + Email sent
```

---

## Database Schema Integration

### Notifications Table
```sql
CREATE TABLE notifications (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,              -- Who receives notification
    type TEXT,                     -- booking|confirmation|cancellation|completion
    message TEXT,                  -- "Your appointment has been confirmed"
    appointment_id INTEGER,        -- Link to appointment
    read BOOLEAN DEFAULT 0,        -- Read/unread status
    created_at TIMESTAMP,          -- When notification created
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (appointment_id) REFERENCES appointments(id)
);
```

### Appointments Table
```sql
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER,
    doctor_id INTEGER,
    timeslot_id INTEGER,
    status TEXT,                   -- pending|confirmed|completed|cancelled
    created_at TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(id),
    FOREIGN KEY (timeslot_id) REFERENCES timeslots(id)
);
```

---

## API Endpoints

### Create/Manage Appointments
```bash
# Patient books appointment
POST /api/appointments/book
{
  "patient_id": 1,
  "doctor_id": 5,
  "timeslot_id": 10
}
Response: 201 Created

# Doctor confirms appointment → SENDS EMAIL
PUT /api/appointments/123/confirm
Response: 200 OK + Email sent to patient

# Cancel appointment → SENDS EMAIL
PUT /api/appointments/123/cancel
{
  "cancelled_by": "doctor"  # or "patient"
}
Response: 200 OK + Email sent to other party
```

### Notification API
```bash
# Get all notifications for user
GET /api/notifications/1
Response: [
  {
    "id": 1,
    "user_id": 1,
    "type": "booking",
    "message": "New appointment request from John",
    "appointment_id": 123,
    "read": false,
    "created_at": "2025-12-10 14:30:00"
  },
  {
    "id": 2,
    "user_id": 1,
    "type": "confirmation",
    "message": "Your appointment has been confirmed",
    "appointment_id": 123,
    "read": false,
    "created_at": "2025-12-10 14:35:00"
  }
]

# Get unread notifications
GET /api/notifications/1/unread
Response: [unread notifications only]

# Mark notification as read
PUT /api/notifications/2/read
Response: 200 OK
```

---

## Email Details

### Mailjet Configuration
```
From Email: no-reply@medibook.com
From Name: Medical Appointment System
API Key: 0700b05cb6038bc7018a68a043559048
Secret: a10015691e7a0b59ff79ec3ecf5d3fd7
```

### Email Types Sent

#### 🔴 Cancellation Email
```
To: Cancelled party (patient or doctor)
Subject: Appointment Cancelled: #123
Body:
  - Who cancelled
  - Date/Time of appointment
  - Support contact
```

#### 🟢 Confirmation Email
```
To: Patient
Subject: Appointment Confirmation: #123
Body:
  - Confirmation message
  - Doctor name
  - Date and time
  - Arrive 5-10 min early instruction
```

#### 🟡 Reminder Email (Ready)
```
To: Patient
Subject: Reminder: Upcoming Appointment with Dr. Smith
Body:
  - Appointment date/time
  - Doctor details
  - Reminder to arrive early
```

---

## Notification States

### Patient Perspective
```
Appointment Booked (Pending)
  ↓
Doctor Confirms
  ├─ DB Notification: "Your appointment has been confirmed"
  ├─ Email Received: "Appointment Confirmation"
  ↓
Before Appointment
  ├─ DB Notification: "Reminder: Appointment tomorrow"
  ├─ Email Received: "Reminder: Upcoming Appointment"
  ↓
On Appointment Day
  ├─ Appointment Completed
  └─ Patient can leave review

OR

Doctor Cancels
  ├─ DB Notification: "Dr. Smith cancelled your appointment"
  ├─ Email Received: "Appointment Cancelled"
```

### Doctor Perspective
```
Patient Books
  ├─ DB Notification: "New appointment request from John"
  ├─ No Email (at request)
  ↓
Review in Dashboard
  ├─ Confirm appointment
  ├─ DB Notification: "You confirmed patient appointment"
  ├─ Email Sent to Patient
  ↓
Appointment Day
  └─ Mark Complete
     ├─ DB Notification: "Appointment completed"
     └─ Patient can review

OR

Cancel Appointment
  ├─ DB Notification: "You cancelled appointment with John"
  ├─ Email to Patient: "Your appointment was cancelled"
```

---

## File Structure

```
backend/
├── app.py                    # Flask routes (uses mailjet)
├── mailjet.py               # Email functions
│   ├─ send_cancellation_email()
│   ├─ send_booking_confirmation_email()
│   └─ send_appointment_reminder_email()
├── models.py               # Notification model
├── database.py             # DB operations
├── schema.sql              # Notifications table
├── .env                    # Mailjet credentials
├── requirements.txt        # python-dotenv dependency
└── test_mailjet.py         # Test script
```

---

## State Transitions

### Appointment Status Flow
```
┌─────────────┐
│   PENDING   │  (Just booked, awaiting doctor confirmation)
└──────┬──────┘
       │
       ├─► CONFIRMED ──┐  (Doctor accepted, email to patient)
       │               │
       └─► CANCELLED ──┘  (Cancelled, email to other party)
           (timeslot released)

       CONFIRMED ──┬──► COMPLETED ──┐
                   │                │
                   └──► CANCELLED ──┘  (Patient cancels confirmed apt)
                       (timeslot released)
```

### Notification Type Mapping
```
Appointment Status    →    Notification Type    →    Email Sent?
─────────────────────────────────────────────────────────────────
pending              →    'booking'             →    ❌ No
pending→confirmed    →    'confirmation'        →    ✅ Yes (to patient)
confirmed→completed  →    'completion'          →    ❓ Optional
any→cancelled        →    'cancellation'        →    ✅ Yes (to other)
```

---

## Testing Checklist

- [x] Mailjet credentials configured
- [x] Environment variables loaded
- [x] Email functions created
- [x] Test script passing all tests
- [x] Confirmation email integration in app.py
- [x] Cancellation email integration in app.py
- [ ] Test with real patient/doctor accounts
- [ ] Monitor Mailjet dashboard
- [ ] Check email deliverability
- [ ] Verify notifications appear in DB

---

## Live Testing Steps

1. **Start backend**
   ```bash
   cd backend
   python app.py
   ```

2. **Book appointment as patient**
   - Go to doctor listing
   - Book appointment with available slot
   - Check: Notification created in DB ✓

3. **Confirm as doctor**
   - Login as doctor
   - Go to pending appointments
   - Click "Confirm"
   - Check: Email sent ✓
   - Check: Notification in DB ✓

4. **Verify email received**
   - Check patient email inbox
   - Verify subject, date, time, doctor info
   - Check spam folder if not found

5. **Monitor Mailjet**
   - Login to https://app.mailjet.com
   - View Messages → Messages section
   - See sent emails with delivery status

---

## Summary

✅ **Complete System Features:**
- Database notifications for all events
- Email notifications for key events (confirmation, cancellation)
- Notification read/unread tracking
- API endpoints to fetch notifications
- Graceful error handling
- Mailjet integration with credentials
- Test suite for all email functions

🎯 **Next Phase:**
- Implement reminder scheduler
- Add custom email templates
- Track email open rates
- Add unsubscribe functionality

