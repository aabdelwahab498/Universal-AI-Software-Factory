"""
Email Service (v0.17.0)
Transactional email dispatch service for member invitations, billing alerts, and security warnings.
"""

from typing import Dict, Any, List, Optional
import time


class EmailService:
    """
    Simulates transactional email dispatch via SMTP / SendGrid / SES.
    """

    def __init__(self):
        self.sent_emails: List[Dict[str, Any]] = []

    def send_email(self, to_address: str, subject: str, body: str) -> Dict[str, Any]:
        """Dispatches an email message."""
        record = {
            "to": to_address,
            "subject": subject,
            "body": body,
            "status": "DELIVERED",
            "timestamp": time.time()
        }
        self.sent_emails.append(record)
        return record
