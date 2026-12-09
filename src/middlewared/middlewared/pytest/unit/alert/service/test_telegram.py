import json
from unittest.mock import Mock, patch

from pydantic import ValidationError
import pytest

from middlewared.alert.service.telegram import TelegramAlertService
from middlewared.api.current import TelegramServiceModel

CHAT_ID = -1001234567890


@pytest.mark.parametrize(
    ("attributes", "expected_destinations"),
    [
        ({"chat_ids": [123, CHAT_ID]}, [{"chat_id": 123}, {"chat_id": CHAT_ID}]),
        (
            {"chat_ids": [CHAT_ID, -1009876543210, 123], "chat_topics": {str(CHAT_ID): 42, "-1009876543210": 73}},
            [
                {"chat_id": CHAT_ID, "message_thread_id": 42},
                {"chat_id": -1009876543210, "message_thread_id": 73},
                {"chat_id": 123},
            ],
        ),
    ],
)
def test_send_telegram_alert(attributes, expected_destinations):
    service = TelegramAlertService(
        Mock(),
        TelegramServiceModel.model_validate({"type": "Telegram", "bot_token": "test-token", **attributes}),
    )

    with (
        patch.object(service, "_format_alerts_sync", return_value="Disk <offline>"),
        patch("middlewared.alert.service.telegram.requests.post") as post,
    ):
        service.send_sync([], [], [])

    assert [json.loads(call.kwargs["data"]) for call in post.call_args_list] == [
        {**destination, "text": "Disk &lt;offline&gt;", "parse_mode": "HTML"} for destination in expected_destinations
    ]


@pytest.mark.parametrize(
    "chat_topics",
    [
        {str(CHAT_ID): 0},
        {str(CHAT_ID): -1},
        {str(CHAT_ID): 1.5},
        {str(CHAT_ID): True},
        {str(CHAT_ID): "42"},
        {"123": 42},
    ],
)
def test_invalid_telegram_topics(chat_topics):
    with pytest.raises(ValidationError) as error:
        TelegramServiceModel.model_validate(
            {"type": "Telegram", "bot_token": "test-token", "chat_ids": [CHAT_ID], "chat_topics": chat_topics},
        )

    assert error.value.errors()[0]["loc"][0] == "chat_topics"
