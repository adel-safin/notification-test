"""Модели данных для системы уведомлений."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class Notification:
    """Описание уведомления."""

    recipient: str
    subject: str
    message: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class DeliveryAttempt:
    """Информация об одной попытке доставки."""

    channel: str
    success: bool
    error: Optional[str] = None


@dataclass(frozen=True)
class DeliveryReport:
    """Агрегированный отчёт по доставке уведомления."""

    notification: Notification
    attempts: List[DeliveryAttempt]

    @property
    def delivered(self) -> bool:
        """Признак успешной доставки хотя бы через один канал."""
        return any(attempt.success for attempt in self.attempts)

    @property
    def successful_channel(self) -> Optional[str]:
        """Название канала, через который уведомление было доставлено."""
        for attempt in self.attempts:
            if attempt.success:
                return attempt.channel
        return None

