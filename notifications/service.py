"""Сервис управления доставкой уведомлений."""

from __future__ import annotations

from typing import Iterable, List, Sequence

from notifications.channels.base import NotificationChannel
from notifications.models import DeliveryAttempt, DeliveryReport, Notification


class NotificationService:
    """Сервис отправки уведомлений с поддержкой fallback."""

    def __init__(self, channels: Sequence[NotificationChannel]) -> None:
        if not channels:
            raise ValueError("Необходимо указать хотя бы один канал отправки.")
        self._channels: List[NotificationChannel] = list(channels)

    @property
    def channels(self) -> Sequence[NotificationChannel]:
        """Список зарегистрированных каналов в порядке приоритета."""
        return tuple(self._channels)

    def register_channel(self, channel: NotificationChannel, *, position: int | None = None) -> None:
        """Добавляет новый канал в сервис.

        Параметр ``position`` позволяет задать приоритет канала (0 — самый высокий).
        По умолчанию канал добавляется в конец списка.
        """
        if position is None:
            self._channels.append(channel)
        else:
            if position < 0 or position > len(self._channels):
                raise IndexError("Некорректная позиция канала.")
            self._channels.insert(position, channel)

    def send(self, notification: Notification) -> DeliveryReport:
        """Пытается доставить уведомление через доступные каналы.

        Если канал не смог доставить уведомление, сервис пробует следующий.
        Возвращает отчёт со списком всех попыток.
        """
        attempts: List[DeliveryAttempt] = []
        for channel in self._channels:
            try:
                channel.send(notification)
            except Exception as exc:  # pragma: no cover - конкретные исключения зависят от внешних сервисов
                attempts.append(
                    DeliveryAttempt(
                        channel=channel.name,
                        success=False,
                        error=str(exc),
                    )
                )
                continue

            attempts.append(
                DeliveryAttempt(
                    channel=channel.name,
                    success=True,
                    error=None,
                )
            )
            break

        return DeliveryReport(notification=notification, attempts=attempts)

    def send_bulk(self, notifications: Iterable[Notification]) -> List[DeliveryReport]:
        """Отправляет серию уведомлений, возвращая отчёты по каждому."""
        return [self.send(notification) for notification in notifications]

