"""Реализация канала отправки через Telegram."""

from __future__ import annotations

from typing import Optional

from notifications.channels.base import NotificationChannel, SupportsSend
from notifications.models import Notification


class TelegramChannel(NotificationChannel):
    """Канал доставки через Telegram."""

    def __init__(
        self,
        sender: SupportsSend,
        *,
        name: str = "telegram",
        parse_mode: Optional[str] = None,
    ) -> None:
        super().__init__(name=name)
        self._sender = sender
        self._parse_mode = parse_mode

    def send(self, notification: Notification) -> None:
        rich_notification = Notification(
            recipient=notification.recipient,
            subject=notification.subject,
            message=notification.message,
            metadata={
                **notification.metadata,
                "parse_mode": self._parse_mode,
            },
        )
        self._sender(rich_notification)

