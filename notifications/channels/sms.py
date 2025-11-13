"""Реализация канала отправки SMS."""

from __future__ import annotations

from notifications.channels.base import NotificationChannel, SupportsSend
from notifications.models import Notification


class SMSChannel(NotificationChannel):
    """Канал доставки через SMS."""

    def __init__(self, sender: SupportsSend, *, name: str = "sms") -> None:
        super().__init__(name=name)
        self._sender = sender

    def send(self, notification: Notification) -> None:
        if len(notification.message) > 160:
            raise ValueError("SMS не может содержать более 160 символов.")
        self._sender(notification)

