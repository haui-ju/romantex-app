import logging

import pytest

from app.assistant.contact import ContactService, build_contact_fallback
from app.assistant.contact.service import FALLBACK_REASON
from app.common.settings import ServerSettings

pytestmark = pytest.mark.anyio


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_the_fallback_link_carries_the_clients_message_without_a_model():
    link = build_contact_fallback(settings(WHATSAPP_NUMBER="51999888777"), "Hablar con un asesor")(
        "Quiero 200 m de lino"
    )  # type: ignore[misc]
    assert link.label == "Hablar con un asesor" and link.reason == FALLBACK_REASON
    assert link.url == "https://wa.me/51999888777?text=Quiero%20200%20m%20de%20lino"


def test_without_a_number_there_is_no_fallback():
    assert build_contact_fallback(settings(), "Hablar") is None


async def test_a_failed_summary_falls_back_to_the_same_link(caplog):
    class Broken:
        async def summarize(self, message: str):
            raise RuntimeError("OpenAI caído")

    service = ContactService("51999888777", Broken(), "Hablar")  # type: ignore[arg-type]
    with caplog.at_level(logging.ERROR, logger="app"):
        link = await service.link_for("cotízame lino")
    assert link.url == "https://wa.me/51999888777?text=cot%C3%ADzame%20lino" and link.reason == FALLBACK_REASON
