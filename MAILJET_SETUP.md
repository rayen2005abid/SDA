# Mailjet Email Integration Setup

## Overview
This system uses **Mailjet** to send transactional emails for appointment-related events such as:
- Cancellation notifications
- Booking confirmations
- Appointment reminders

## Configuration

### Environment Variables
The system requires the following environment variables to be set:

```
MAILJET_API_KEY=0700b05cb6038bc7018a68a043559048
MAILJET_API_SECRET=a10015691e7a0b59ff79ec3ecf5d3fd7
MAIL_FROM_EMAIL=no-reply@yourapp.com
MAIL_FROM_NAME=Medical Appointment System
```

### Setup Methods

#### Method 1: Using `.env` File (Recommended for Development)
A `.env` file has been created at `backend/.env` with your credentials. This file is loaded automatically via `python-dotenv`.

```
# backend/.env
MAILJET_API_KEY=0700b05cb6038bc7018a68a043559048
MAILJET_API_SECRET=a10015691e7a0b59ff79ec3ecf5d3fd7
MAIL_FROM_EMAIL=no-reply@yourapp.com
MAIL_FROM_NAME=Medical Appointment System
```

#### Method 2: System Environment Variables (Production)
Set environment variables at the system level:

**Windows (PowerShell):**
```powershell
[System.Environment]::SetEnvironmentVariable('MAILJET_API_KEY', '0700b05cb6038bc7018a68a043559048', 'User')
[System.Environment]::SetEnvironmentVariable('MAILJET_API_SECRET', 'a10015691e7a0b59ff79ec3ecf5d3fd7', 'User')
```

**Linux/macOS:**
```bash
export MAILJET_API_KEY=0700b05cb6038bc7018a68a043559048
export MAILJET_API_SECRET=a10015691e7a0b59ff79ec3ecf5d3fd7
```

## Available Email Functions

### 1. `send_cancellation_email()`
Sends cancellation notification to the affected party (patient or doctor).

**Usage:**
```python
from mailjet import send_cancellation_email

send_cancellation_email(
    to_email='patient@example.com',
    to_name='John Doe',
    cancelled_by_name='Dr. Smith',
    appointment={'id': 123, 'date': '2025-12-15'},
    timeslot=timeslot_obj
)
```

**Triggered by:** `POST /api/appointments/<appointment_id>/cancel`

---

### 2. `send_booking_confirmation_email()`
Sends confirmation when an appointment is confirmed by the doctor.

**Usage:**
```python
from mailjet import send_booking_confirmation_email

send_booking_confirmation_email(
    to_email='patient@example.com',
    to_name='John Doe',
    doctor_name='Dr. Smith',
    appointment={'id': 123},
    timeslot=timeslot_obj
)
```

**Triggered by:** `PUT /api/appointments/<appointment_id>/confirm`

---

### 3. `send_appointment_reminder_email()`
Sends reminder before appointment date.

**Usage:**
```python
from mailjet import send_appointment_reminder_email

send_appointment_reminder_email(
    to_email='patient@example.com',
    to_name='John Doe',
    doctor_name='Dr. Smith',
    appointment={'id': 123},
    timeslot=timeslot_obj
)
```

---

## Email Flow

### Appointment Booking
1. Patient books appointment → Appointment created with `pending` status
2. Doctor is notified in-database (Notification table)
3. No email sent at this stage

### Appointment Confirmation
1. Doctor confirms appointment via dashboard → Status changes to `confirmed`
2. **Email sent to patient** with confirmation details
3. Patient is notified in-database (Notification table)

### Appointment Cancellation
1. Doctor or Patient cancels appointment
2. **Email sent to the other party** (patient if doctor cancelled, vice versa)
3. Timeslot is released back to available pool
4. Both parties are notified in-database

## Testing

Run the test script to verify all email functions:

```bash
cd backend
python test_mailjet.py
```

**Expected Output:**
```
TEST 1: Sending Cancellation Email
✓ Success

TEST 2: Sending Booking Confirmation Email
✓ Success

TEST 3: Sending Appointment Reminder Email
✓ Success
```

## Database Integration

All emails are coordinated with the **Notification** table which stores:
- `id`: Unique notification ID
- `user_id`: User receiving the notification
- `type`: cancellation | confirmation | booking | completion
- `message`: Human-readable message
- `appointment_id`: Related appointment
- `read`: Boolean flag for read status
- `created_at`: Timestamp

## API Endpoints for Notifications

### Get all notifications for a user
```
GET /api/notifications/<user_id>
```

### Get unread notifications
```
GET /api/notifications/<user_id>/unread
```

### Mark notification as read
```
PUT /api/notifications/<notification_id>/read
```

## Error Handling

If Mailjet credentials are not configured:
- Email sending fails gracefully (no exception thrown)
- Notifications are still created in the database
- Log message: "Mailjet credentials not configured. Skipping email."

If email sending fails:
- Error is caught and logged
- The appointment operation completes successfully
- Error message: "Failed to send email via Mailjet: {error}"

## Security Notes

⚠️ **Important:**
- `.env` file is loaded into environment variables at runtime
- Never commit `.env` file with real credentials to version control
- Use system environment variables in production instead
- Mailjet API credentials should be treated as sensitive data

## Next Steps

1. **Verify credentials** are working (done ✓)
2. **Test in development** with real emails
3. **Add reminder scheduler** for appointment reminders (coming soon)
4. **Customize email templates** as needed
5. **Deploy to production** with secure credential management

## Troubleshooting

**Emails not sending?**
1. Check if credentials are properly set: `echo $env:MAILJET_API_KEY`
2. Verify `.env` file exists: `Test-Path backend\.env`
3. Check backend logs for Mailjet response status
4. Test with `python test_mailjet.py`

**Wrong sender email?**
- Update `MAIL_FROM_EMAIL` in `.env` or environment variables
- Default is `no-reply@example.com`

**Credentials invalid?**
- Verify API key and secret from Mailjet dashboard
- Check for typos or whitespace issues
- Regenerate credentials if needed

