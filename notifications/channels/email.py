"""Реализация канала отправки по Email."""

from __future__ import annotations

from typing import Optional

from notifications.channels.base import NotificationChannel, SupportsSend
from notifications.models import Notification


class EmailChannel(NotificationChannel):
    """Канал доставки через электронную почту."""

    def __init__(
        self,
        sender: SupportsSend,
        *,
        name: str = "email",
        default_subject_prefix: Optional[str] = "[Notification]",
    ) -> None:
        super().__init__(name=name)
        self._sender = sender
        self._subject_prefix = default_subject_prefix

    def send(self, notification: Notification) -> None:
        subject = notification.subject
        if self._subject_prefix and not subject.startswith(self._subject_prefix):
            subject = f"{self._subject_prefix} {subject}"
        enhanced_notification = Notification(
            recipient=notification.recipient,
            subject=subject,
            message=notification.message,
            metadata=notification.metadata,
        )
        self._sender(enhanced_notification)

