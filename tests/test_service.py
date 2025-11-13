from __future__ import annotations

import pytest

from notifications import DeliveryAttempt, Notification, NotificationService
from notifications.channels.email import EmailChannel
from notifications.channels.sms import SMSChannel
from notifications.channels.telegram import TelegramChannel


class DummySender:
    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail
        self.calls = 0

    def __call__(self, notification: Notification) -> None:
        self.calls += 1
        if self.fail:
            raise RuntimeError("failure")


@pytest.fixture()
def sample_notification() -> Notification:
    return Notification(
        recipient="user@example.com",
        subject="Test",
        message="Message",
    )


def test_notification_delivered_by_first_channel(sample_notification: Notification) -> None:
    sender = DummySender()
    service = NotificationService([EmailChannel(sender)])

    report = service.send(sample_notification)

    assert report.delivered is True
    assert report.successful_channel == "email"
    assert sender.calls == 1


def test_notification_falls_back_to_next_channel(sample_notification: Notification) -> None:
    failing_sender = DummySender(fail=True)
    success_sender = DummySender()
    service = NotificationService(
        [
            EmailChannel(failing_sender),
            SMSChannel(success_sender),
        ]
    )

    report = service.send(sample_notification)

    assert report.delivered is True
    assert report.successful_channel == "sms"
    assert [attempt.channel for attempt in report.attempts] == ["email", "sms"]
    assert report.attempts[0] == DeliveryAttempt(channel="email", success=False, error="failure")
    assert report.attempts[1] == DeliveryAttempt(channel="sms", success=True, error=None)
    assert failing_sender.calls == 1
    assert success_sender.calls == 1


def test_notification_not_delivered(sample_notification: Notification) -> None:
    failing_email = DummySender(fail=True)
    failing_sms = DummySender(fail=True)
    service = NotificationService(
        [
            EmailChannel(failing_email),
            SMSChannel(failing_sms),
            TelegramChannel(failing_sms),
        ]
    )

    report = service.send(sample_notification)

    assert report.delivered is False
    assert report.successful_channel is None
    assert len(report.attempts) == 3
    assert all(attempt.success is False for attempt in report.attempts)

