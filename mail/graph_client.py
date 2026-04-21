"""Microsoft Graph API client: list messages, download PDF attachments. Phase C."""
from __future__ import annotations


def list_pdf_messages(since, limit: int | None = None):
    raise NotImplementedError("Phase C")


def download_attachment(message_id: str, attachment_id: str) -> bytes:
    raise NotImplementedError("Phase C")
