import os
import requests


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

    if not api_key or not api_secret:
        print('Mailjet credentials not configured. Skipping email.')
        return False

    subject = f"Appointment Cancelled: #{appointment.get('id')}"
    date = timeslot.date if timeslot and hasattr(timeslot, 'date') else appointment.get('date', 'N/A')
    start_time = timeslot.start_time if timeslot and hasattr(timeslot, 'start_time') else appointment.get('start_time', '')
    end_time = timeslot.end_time if timeslot and hasattr(timeslot, 'end_time') else appointment.get('end_time', '')

    text = (
        f"Hello {to_name},\n\n"
        f"This is to inform you that the appointment (ID: {appointment.get('id')}) scheduled on {date}"
        f" from {start_time} to {end_time} has been cancelled by {cancelled_by_name}.\n\n"
        "If you have any questions, please contact support.\n\n"
        "Regards,\nAppointment System"
    )

    html = (
        f"<p>Hello {to_name},</p>"
        f"<p>This is to inform you that the appointment <strong>ID: {appointment.get('id')}</strong> scheduled on "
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

        print(f"Mailjet send -> status: {resp.status_code}; response: {resp_text}")

        if resp.status_code in (200, 201):
            return True
        else:
            return False
    except Exception as e:
        print(f"Failed to send email via Mailjet: {e}")
        return False
