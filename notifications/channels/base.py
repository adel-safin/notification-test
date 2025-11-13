"""Базовые абстракции для каналов уведомлений."""

from __future__ import annotations

import abc
from typing import Protocol

from notifications.models import Notification


class SupportsSend(Protocol):
    """Протокол для внешних отправителей."""

    def __call__(self, notification: Notification) -> None:
        ...


class NotificationChannel(abc.ABC):
    """Базовый класс для канала доставки уведомлений."""

    name: str

    def __init__(self, name: str) -> None:
        self.name = name

    @abc.abstractmethod
    def send(self, notification: Notification) -> None:
        """Отправка уведомления. При ошибке следует выбросить исключение."""

