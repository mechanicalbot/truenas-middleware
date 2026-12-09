from unittest.mock import AsyncMock, Mock

import pytest

from middlewared.api.current import AlertServiceCreate, AlertServiceEntry
from middlewared.plugins.alert.alertservice_crud import AlertServiceServicePart


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("preserve_topics", "expected"),
    [(True, ["-100123:42", 789]), (False, [-100123, 789])],
)
async def test_update_telegram_destinations(preserve_topics, expected):
    attributes = {"type": "Telegram", "bot_token": "test-token"}
    before = AlertServiceEntry.model_validate(
        {
            "id": 1,
            "name": "Telegram",
            "level": "CRITICAL",
            "type__title": "Telegram",
            "attributes": {**attributes, "chat_ids": ["-100123:42", "-100456:73"]},
        }
    )
    update = AlertServiceCreate.model_validate(
        {
            "name": "Telegram",
            "level": "CRITICAL",
            "attributes": {**attributes, "chat_ids": [-100123, 789]},
        }
    )
    service = Mock(spec=AlertServiceServicePart)
    service.get_instance = AsyncMock(return_value=before)
    service._update = AsyncMock()
    await AlertServiceServicePart.do_update(service, 1, update, preserve_topics=preserve_topics)
    assert service._update.await_args.args[1]["attributes"]["chat_ids"] == expected
