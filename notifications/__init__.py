"""Пакет для работы с системой уведомлений."""

from .models import Notification, DeliveryAttempt, DeliveryReport
from .service import NotificationService

__all__ = [
    "Notification",
    "DeliveryAttempt",
    "DeliveryReport",
    "NotificationService",
]

