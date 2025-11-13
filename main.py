"""Пример использования сервиса уведомлений."""

from __future__ import annotations

import random
from typing import Callable

from notifications import Notification, NotificationService
from notifications.channels.email import EmailChannel
from notifications.channels.sms import SMSChannel
from notifications.channels.telegram import TelegramChannel


def unreliable_sender(name: str, success_rate: float) -> Callable[[Notification], None]:
    """Генерирует отправителя, который иногда «падает»."""

    def _sender(notification: Notification) -> None:
        if random.random() > success_rate:
            raise RuntimeError(f"{name}: не удалось доставить сообщение")
        print(f"{name}: сообщение доставлено -> {notification.recipient}")

    return _sender


def main() -> None:
    email_sender = unreliable_sender("Email", success_rate=0.5)
    sms_sender = unreliable_sender("SMS", success_rate=0.7)
    telegram_sender = unreliable_sender("Telegram", success_rate=0.9)

    service = NotificationService(
        [
            EmailChannel(email_sender),
            SMSChannel(sms_sender),
            TelegramChannel(telegram_sender, parse_mode="Markdown"),
        ]
    )

    notification = Notification(
        recipient="user@example.com",
        subject="Привет!",
        message="Это проверка системы уведомлений.",
    )

    report = service.send(notification)
    print("Доставлено:", report.delivered)
    for attempt in report.attempts:
        print(f"- {attempt.channel}: {'успех' if attempt.success else attempt.error}")


if __name__ == "__main__":
    main()

