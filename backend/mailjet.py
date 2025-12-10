import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def send_cancellation_email(to_email: str, to_name: str, cancelled_by_name: str, appointment: dict, timeslot: object = None) -> bool:
    """Send a cancellation email via Mailjet.

    Expects these environment variables to be set:
      - MAILJET_API_KEY
      - MAILJET_API_SECRET
      - MAIL_FROM_EMAIL (optional, defaults to MAILJET account email)
      - MAIL_FROM_NAME (optional)

    Returns True on success, False otherwise (does not raise).
    """
    api_key = os.getenv('MAILJET_API_KEY')
    api_secret = os.getenv('MAILJET_API_SECRET')
    from_email = os.getenv('MAIL_FROM_EMAIL', 'no-reply@example.com')
    from_name = os.getenv('MAIL_FROM_NAME', 'Appointment System')

    print(f"[MAILJET] Preparing cancellation email for {to_email}")
    print(f"[MAILJET] API Key present: {bool(api_key)}")
    print(f"[MAILJET] API Secret present: {bool(api_secret)}")

    if not api_key or not api_secret:
        print('[MAILJET] ERROR: Mailjet credentials not configured. Skipping email.')
        return False

    subject = f"Appointment Cancelled: #{appointment.get('id')}"
    date = timeslot.date if timeslot and hasattr(timeslot, 'date') else appointment.get('date', 'N/A')
    start_time = timeslot.start_time if timeslot and hasattr(timeslot, 'start_time') else appointment.get('start_time', '')
    end_time = timeslot.end_time if timeslot and hasattr(timeslot, 'end_time') else appointment.get('end_time', '')

    text = (
        f"Hello {to_name},\n\n"
        f"This is to inform you that your appointment scheduled on {date}"
        f" from {start_time} to {end_time} has been cancelled by {cancelled_by_name}.\n\n"
        "If you have any questions, please contact support.\n\n"
        "Regards,\nAppointment System"
    )

    html = (
        f"<p>Hello {to_name},</p>"
        f"<p>This is to inform you that your appointment scheduled on "
        f"<strong>{date}</strong> from <strong>{start_time}</strong> to <strong>{end_time}</strong> has been cancelled by "
        f"<strong>{cancelled_by_name}</strong>.</p>"
        "<p>If you have any questions, please contact support.</p>"
        "<p>Regards,<br/>Appointment System</p>"
    )

    payload = {
        "Messages": [
            {
                "From": {"Email": from_email, "Name": from_name},
                "To": [{"Email": to_email, "Name": to_name}],
                "Subject": subject,
                "TextPart": text,
                "HTMLPart": html,
            }
        ]
    }

    try:
        resp = requests.post(
            'https://api.mailjet.com/v3.1/send', auth=(api_key, api_secret), json=payload, timeout=10
        )

        # Log concise request/response info for auditing
        try:
            resp_text = resp.text
            # truncate long bodies to keep logs readable
            if len(resp_text) > 1000:
                resp_text = resp_text[:1000] + '...'
        except Exception:
            resp_text = '<unreadable response>'

        print(f"[MAILJET] Cancellation email -> status: {resp.status_code}; response: {resp_text}")

        if resp.status_code in (200, 201):
            print(f"[MAILJET] ✓ Cancellation email successfully sent to {to_email}")
            return True
        else:
            print(f"[MAILJET] ✗ Failed to send cancellation email (HTTP {resp.status_code})")
            return False
    except Exception as e:
        print(f"[MAILJET] ✗ Exception while sending cancellation email: {str(e)}")
        print(f"[MAILJET] Failed to send email via Mailjet: {e}")
        return False


def send_booking_confirmation_email(to_email: str, to_name: str, doctor_name: str, appointment: dict, timeslot: object = None) -> bool:
    """Send a booking confirmation email via Mailjet.
    
    Notifies the recipient that an appointment has been booked.
    """
    api_key = os.getenv('MAILJET_API_KEY')
    api_secret = os.getenv('MAILJET_API_SECRET')
    from_email = os.getenv('MAIL_FROM_EMAIL', 'no-reply@example.com')
    from_name = os.getenv('MAIL_FROM_NAME', 'Appointment System')

    print(f"[MAILJET] Preparing confirmation email for {to_email}")
    print(f"[MAILJET] API Key present: {bool(api_key)}")
    print(f"[MAILJET] API Secret present: {bool(api_secret)}")

    if not api_key or not api_secret:
        print('[MAILJET] ERROR: Mailjet credentials not configured. Skipping email.')
        return False

    subject = f"Appointment Confirmation: #{appointment.get('id')}"
    date = timeslot.date if timeslot and hasattr(timeslot, 'date') else appointment.get('date', 'N/A')
    start_time = timeslot.start_time if timeslot and hasattr(timeslot, 'start_time') else appointment.get('start_time', '')
    end_time = timeslot.end_time if timeslot and hasattr(timeslot, 'end_time') else appointment.get('end_time', '')

    text = (
        f"Hello {to_name},\n\n"
        f"Your appointment with {doctor_name} has been confirmed!\n\n"
        f"Appointment Details:\n"
        f"  - Date: {date}\n"
        f"  - Time: {start_time} - {end_time}\n\n"
        "Please arrive 5-10 minutes early. If you need to cancel, please do so in advance.\n\n"
        "Regards,\nAppointment System"
    )

    html = (
        f"<p>Hello {to_name},</p>"
        f"<p>Your appointment with <strong>{doctor_name}</strong> has been confirmed!</p>"
        f"<h3>Appointment Details:</h3>"
        f"<ul>"
        f"<li><strong>Date:</strong> {date}</li>"
        f"<li><strong>Time:</strong> {start_time} - {end_time}</li>"
        f"</ul>"
        f"<p>Please arrive 5-10 minutes early. If you need to cancel, please do so in advance.</p>"
        f"<p>Regards,<br/>Appointment System</p>"
    )

    payload = {
        "Messages": [
            {
                "From": {"Email": from_email, "Name": from_name},
                "To": [{"Email": to_email, "Name": to_name}],
                "Subject": subject,
                "TextPart": text,
                "HTMLPart": html,
            }
        ]
    }

    try:
        resp = requests.post(
            'https://api.mailjet.com/v3.1/send', auth=(api_key, api_secret), json=payload, timeout=10
        )

        try:
            resp_text = resp.text
            if len(resp_text) > 1000:
                resp_text = resp_text[:1000] + '...'
        except Exception:
            resp_text = '<unreadable response>'

        print(f"[MAILJET] Booking confirmation -> status: {resp.status_code}; response: {resp_text}")

        if resp.status_code in (200, 201):
            print(f"[MAILJET] ✓ Email successfully sent to {to_email}")
            return True
        else:
            print(f"[MAILJET] ✗ Failed to send email (HTTP {resp.status_code})")
            return False
    except Exception as e:
        print(f"[MAILJET] ✗ Exception while sending email: {str(e)}")
        print(f"[MAILJET] Failed to send booking confirmation email via Mailjet: {e}")
        return False


def send_appointment_reminder_email(to_email: str, to_name: str, doctor_name: str, appointment: dict, timeslot: object = None) -> bool:
    """Send an appointment reminder email via Mailjet."""
    api_key = os.getenv('MAILJET_API_KEY')
    api_secret = os.getenv('MAILJET_API_SECRET')
    from_email = os.getenv('MAIL_FROM_EMAIL', 'no-reply@example.com')
    from_name = os.getenv('MAIL_FROM_NAME', 'Appointment System')

    if not api_key or not api_secret:
        print('Mailjet credentials not configured. Skipping email.')
        return False

    subject = f"Reminder: Upcoming Appointment with {doctor_name}"
    date = timeslot.date if timeslot and hasattr(timeslot, 'date') else appointment.get('date', 'N/A')
    start_time = timeslot.start_time if timeslot and hasattr(timeslot, 'start_time') else appointment.get('start_time', '')
    end_time = timeslot.end_time if timeslot and hasattr(timeslot, 'end_time') else appointment.get('end_time', '')

    text = (
        f"Hello {to_name},\n\n"
        f"This is a reminder of your upcoming appointment with {doctor_name}.\n\n"
        f"Appointment Details:\n"
        f"  - Date: {date}\n"
        f"  - Time: {start_time} - {end_time}\n\n"
        "Please arrive 5-10 minutes early.\n\n"
        "Regards,\nAppointment System"
    )

    html = (
        f"<p>Hello {to_name},</p>"
        f"<p>This is a reminder of your upcoming appointment with <strong>{doctor_name}</strong>.</p>"
        f"<h3>Appointment Details:</h3>"
        f"<ul>"
        f"<li><strong>Date:</strong> {date}</li>"
        f"<li><strong>Time:</strong> {start_time} - {end_time}</li>"
        f"</ul>"
        f"<p>Please arrive 5-10 minutes early.</p>"
        f"<p>Regards,<br/>Appointment System</p>"
    )

    payload = {
        "Messages": [
            {
                "From": {"Email": from_email, "Name": from_name},
                "To": [{"Email": to_email, "Name": to_name}],
                "Subject": subject,
                "TextPart": text,
                "HTMLPart": html,
            }
        ]
    }

    try:
        resp = requests.post(
            'https://api.mailjet.com/v3.1/send', auth=(api_key, api_secret), json=payload, timeout=10
        )

        try:
            resp_text = resp.text
            if len(resp_text) > 1000:
                resp_text = resp_text[:1000] + '...'
        except Exception:
            resp_text = '<unreadable response>'

        print(f"Mailjet reminder -> status: {resp.status_code}; response: {resp_text}")

        if resp.status_code in (200, 201):
            return True
        else:
            return False
    except Exception as e:
        print(f"Failed to send reminder email via Mailjet: {e}")
        return False


def send_completion_email(to_email: str, to_name: str, doctor_name: str, appointment: dict, timeslot: object = None) -> bool:
    """Send an appointment completion email via Mailjet."""
    api_key = os.getenv('MAILJET_API_KEY')
    api_secret = os.getenv('MAILJET_API_SECRET')
    from_email = os.getenv('MAIL_FROM_EMAIL', 'no-reply@example.com')
    from_name = os.getenv('MAIL_FROM_NAME', 'Appointment System')

    print(f"[MAILJET] Preparing completion email for {to_email}")
    print(f"[MAILJET] API Key present: {bool(api_key)}")
    print(f"[MAILJET] API Secret present: {bool(api_secret)}")

    if not api_key or not api_secret:
        print('[MAILJET] ERROR: Mailjet credentials not configured. Skipping email.')
        return False

    subject = f"Appointment Completed: #{appointment.get('id')}"
    date = timeslot.date if timeslot and hasattr(timeslot, 'date') else appointment.get('date', 'N/A')
    start_time = timeslot.start_time if timeslot and hasattr(timeslot, 'start_time') else appointment.get('start_time', '')
    end_time = timeslot.end_time if timeslot and hasattr(timeslot, 'end_time') else appointment.get('end_time', '')

    text = (
        f"Hello {to_name},\n\n"
        f"Your appointment with {doctor_name} has been completed.\n\n"
        f"Appointment Details:\n"
        f"  - Date: {date}\n"
        f"  - Time: {start_time} - {end_time}\n\n"
        "Thank you for your visit! If you would like to leave a review, please visit our system.\n\n"
        "Regards,\nAppointment System"
    )

    html = (
        f"<p>Hello {to_name},</p>"
        f"<p>Your appointment with <strong>{doctor_name}</strong> has been completed.</p>"
        f"<h3>Appointment Details:</h3>"
        f"<ul>"
        f"<li><strong>Date:</strong> {date}</li>"
        f"<li><strong>Time:</strong> {start_time} - {end_time}</li>"
        f"</ul>"
        f"<p>Thank you for your visit! If you would like to leave a review, please visit our system.</p>"
        f"<p>Regards,<br/>Appointment System</p>"
    )

    payload = {
        "Messages": [
            {
                "From": {"Email": from_email, "Name": from_name},
                "To": [{"Email": to_email, "Name": to_name}],
                "Subject": subject,
                "TextPart": text,
                "HTMLPart": html,
            }
        ]
    }

    try:
        resp = requests.post(
            'https://api.mailjet.com/v3.1/send', auth=(api_key, api_secret), json=payload, timeout=10
        )

        try:
            resp_text = resp.text
            if len(resp_text) > 1000:
                resp_text = resp_text[:1000] + '...'
        except Exception:
            resp_text = '<unreadable response>'

        print(f"[MAILJET] Completion email -> status: {resp.status_code}; response: {resp_text}")

        if resp.status_code in (200, 201):
            print(f"[MAILJET] ✓ Completion email successfully sent to {to_email}")
            return True
        else:
            print(f"[MAILJET] ✗ Failed to send completion email (HTTP {resp.status_code})")
            return False
    except Exception as e:
        print(f"[MAILJET] ✗ Exception while sending completion email: {str(e)}")
        print(f"[MAILJET] Failed to send email via Mailjet: {e}")
        return False

