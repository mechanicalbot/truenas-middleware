import pytest

from middlewared.api.base.handler.accept import validate_model
from middlewared.api.base.handler.version import APIVersion, APIVersionsAdapter
from middlewared.api.v27_1_0.alertservice import AlertServiceUpdateResult as LegacyUpdateResult
from middlewared.api.v28_0_0.alertservice import AlertServiceUpdateResult

from .utils import TestModelProvider


@pytest.mark.asyncio
async def test_telegram_update_result_keeps_numeric_chat_ids_on_older_api():
    model_name = AlertServiceUpdateResult.__name__
    adapter = APIVersionsAdapter(
        [
            APIVersion("v27.1.0", TestModelProvider({model_name: LegacyUpdateResult})),
            APIVersion("v28.0.0", TestModelProvider({model_name: AlertServiceUpdateResult})),
        ]
    )
    result = await adapter.adapt(
        {
            "result": {
                "id": 1,
                "name": "Telegram",
                "level": "CRITICAL",
                "type__title": "Telegram",
                "attributes": {"type": "Telegram", "bot_token": "test-token", "chat_ids": ["-100123:42", 456]},
            },
        },
        model_name,
        "v28.0.0",
        "v27.1.0",
    )
    assert result["result"]["attributes"]["chat_ids"] == [-100123, 456]
    validate_model(LegacyUpdateResult, result)
