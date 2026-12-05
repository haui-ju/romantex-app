import logging
from urllib.parse import parse_qs, urlparse

import pytest
from pydantic import ValidationError

from app.assistant.contact import ContactService, ContactSummary, build_contact
from app.assistant.contact.link import build_whatsapp_url, clean
from app.assistant.contact.models import MAX_MESSAGE_CHARS, MAX_REASON_CHARS
from app.assistant.contact.service import FALLBACK_REASON
from app.assistant.contact.summarizer import ContactSummarizer
from app.common.settings import ServerSettings

from ..classifier.fakes import StructuredFakeModel

pytestmark = pytest.mark.anyio

NUMBER = "51999888777"


def text_of(url: str) -> str:
    return parse_qs(urlparse(url).query)["text"][0]


def test_the_url_carries_the_number_and_the_encoded_message():
    url = build_whatsapp_url(NUMBER, "Quiero 200 m de lino & drill")
    assert url.startswith(f"https://wa.me/{NUMBER}?text=")
    assert " " not in url and "&" not in url.split("?text=")[1]
    assert text_of(url) == "Quiero 200 m de lino & drill"


def test_a_long_message_is_cut_and_control_characters_become_spaces():
    url = build_whatsapp_url(NUMBER, "a\nb\r\x00c" + "x" * 400)
    assert len(text_of(url)) == MAX_MESSAGE_CHARS and text_of(url).startswith("a b c")


def test_clean_trims_and_limits():
    assert clean("  hola\n\n", 3) == "hol"


class Summarizer:
    def __init__(self, outcome: ContactSummary | Exception) -> None:
        self.outcome = outcome
        self.seen: list[str] = []

    async def summarize(self, message: str) -> ContactSummary:
        self.seen.append(message)
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome


async def test_the_link_uses_the_summary_and_the_button_label():
    summary = ContactSummary(reason="Cotización de popelina", message="Hola, quiero cotizar 500 m de popelina.")
    link = await ContactService(NUMBER, Summarizer(summary), "Hablar con un asesor").link_for("cotizame 500 mts")
    assert link.label == "Hablar con un asesor" and link.reason == "Cotización de popelina"
    assert text_of(link.url) == "Hola, quiero cotizar 500 m de popelina."


async def test_when_the_summary_fails_the_client_text_is_the_message_and_the_button_still_arrives(caplog):
    service = ContactService(NUMBER, Summarizer(RuntimeError("sin red")), "Hablar")
    with caplog.at_level(logging.ERROR, logger="app"):
        link = await service.link_for("cotizame 500 mts de popelina")
    assert text_of(link.url) == "cotizame 500 mts de popelina" and link.reason == FALLBACK_REASON
    assert "falló el resumen" in caplog.text


async def test_a_reason_longer_than_the_limit_is_cut():
    summary = ContactSummary(reason="r" * 200, message="Hola")
    link = await ContactService(NUMBER, Summarizer(summary), "Hablar").link_for("x")
    assert len(link.reason) == MAX_REASON_CHARS


async def test_the_summarizer_sends_the_prompt_and_the_message_and_validates_the_answer():
    model = StructuredFakeModel(reply={"reason": "Pedido", "message": "Hola, quiero un pedido."})
    summary = await ContactSummarizer(model, "Resumes.").summarize("quiero hacer un pedido")
    assert summary == ContactSummary(reason="Pedido", message="Hola, quiero un pedido.")
    system, human = model.seen[0]
    assert system.content == "Resumes." and human.content == "quiero hacer un pedido"


async def test_a_model_that_cannot_summarize_fails_when_used_not_when_built():
    from app.assistant.llm import FakeAnswerModel

    summarizer = ContactSummarizer(FakeAnswerModel(responses=["x"]), "Resumes.")  # construir no falla
    with pytest.raises(ValidationError):  # el modelo falso devuelve None; el servicio lo cubre con el respaldo
        await summarizer.summarize("hola")


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_it_is_built_only_with_a_number(caplog):
    model = StructuredFakeModel(reply={"reason": "r", "message": "m"})
    assert build_contact(settings(WHATSAPP_NUMBER=NUMBER), model, "Resumes.", "Hablar") is not None
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_contact(settings(), model, "Resumes.", "Hablar") is None
    assert "WHATSAPP_NUMBER" in caplog.text


def test_the_summary_call_is_tagged_so_it_is_not_streamed_as_the_reply():
    summarizer = ContactSummarizer(StructuredFakeModel(reply={"reason": "r", "message": "m"}), "Resumes.")
    assert "nostream" in summarizer.chain().config["tags"]  # type: ignore[attr-defined]
