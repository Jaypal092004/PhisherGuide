import email
from email.message import Message
import re
from typing import List
from src.api.schemas import EmailPayload
import uuid

class EmailIngestor:
    def __init__(self):
        # Basic URL extraction regex
        self.url_pattern = re.compile(r'(https?://[^\s]+)')
        
    def parse_mime(self, raw_email: str) -> EmailPayload:
        """Parses a raw MIME email string into an EmailPayload object."""
        msg: Message = email.message_from_string(raw_email)
        
        subject = msg.get('Subject', '')
        sender = msg.get('From', '')
        recipient = msg.get('To', '')
        message_id = msg.get('Message-ID', str(uuid.uuid4()))
        
        body = ""
        html_body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                if "attachment" not in content_disposition:
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            decoded = payload.decode(errors='ignore')
                            if content_type == "text/plain":
                                body += decoded
                            elif content_type == "text/html":
                                html_body += decoded
                    except Exception:
                        pass
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode(errors='ignore')
                
        # Extract URLs
        urls = self._extract_urls(body + " " + html_body)
        
        return EmailPayload(
            message_id=message_id,
            sender=sender,
            recipient=recipient,
            subject=subject,
            body=body,
            html_body=html_body,
            urls=urls
        )
        
    def _extract_urls(self, text: str) -> List[str]:
        return list(set(self.url_pattern.findall(text)))
