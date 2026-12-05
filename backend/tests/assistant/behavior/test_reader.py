from pathlib import Path

import pytest

from app.assistant.behavior.errors import InvalidBehavior
from app.assistant.behavior.reader import DEFAULT_BEHAVIOR_DIR, load_behavior

VALID_POLICY = """
version: 3
limits:
  max_message_chars: 500
rules:
  - Regla uno.
  - Regla dos.
messages:
  model_error: Falló.
  understanding_status: Pensando…
  querying_status: Consultando…
  searching_status: Buscando…
  contact_status: Preparando…
  contact_reply: Te paso con un asesor.
  contact_button: Hablar con un asesor
  contact_unavailable: No puedo derivar ahora.
  moderated_reply: Mensaje rechazado.
  fixed_replies:
    fuera_de_tema: Fuera.
"""


VALID_ACTIONS = """
actions:
  - id: convert
    label: "Convertir {meters}"
    prompt: "Cuánto son {meters}"
    when: Siempre.
    params:
      - name: meters
        type: number
        description: Metros
"""


def write(
    directory: Path,
    prompt: str | None = "Eres un asistente.",
    policy: str | None = VALID_POLICY,
    classifier: str | None = "Clasificas mensajes.",
    actions: str | None = VALID_ACTIONS,
    sql: str | None = "Escribes SQL.",
    recommendation: str | None = "Recomiendas telas.",
    contact: str | None = "Resumes consultas.",
    preferences: str | None = "Extraes preferencias.",
) -> Path:
    if preferences is not None:
        (directory / "preferences-prompt.md").write_text(preferences, encoding="utf-8")
    if contact is not None:
        (directory / "contact-prompt.md").write_text(contact, encoding="utf-8")
    if recommendation is not None:
        (directory / "recommendation-prompt.md").write_text(recommendation, encoding="utf-8")
    if sql is not None:
        (directory / "sql-prompt.md").write_text(sql, encoding="utf-8")
    if actions is not None:
        (directory / "actions.yaml").write_text(actions, encoding="utf-8")
    if prompt is not None:
        (directory / "system-prompt.md").write_text(prompt, encoding="utf-8")
    if classifier is not None:
        (directory / "classifier-prompt.md").write_text(classifier, encoding="utf-8")
    if policy is not None:
        (directory / "policy.yaml").write_text(policy, encoding="utf-8")
    return directory


def test_reads_valid_files(tmp_path):
    behavior = load_behavior(write(tmp_path, prompt="  Eres un asistente.\n"))
    assert behavior.system_prompt == "Eres un asistente."
    assert behavior.classifier_prompt == "Clasificas mensajes."
    assert behavior.policy.limits.max_message_chars == 500
    assert behavior.policy.version == 3
    assert behavior.policy.rules == ["Regla uno.", "Regla dos."]
    assert behavior.policy.messages.model_error == "Falló."


def test_html_comments_are_not_part_of_the_prompt(tmp_path):
    prompt = "<!-- nota para quien edita\n     en dos líneas -->\nEres un asistente.\n<!-- otra -->"
    assert load_behavior(write(tmp_path, prompt=prompt)).system_prompt == "Eres un asistente."


def test_classifier_prompt_gets_the_same_treatment_as_the_system_prompt(tmp_path):
    classifier = "<!-- nota -->\nClasificas mensajes.\n<!-- otra -->"
    assert load_behavior(write(tmp_path, classifier=classifier)).classifier_prompt == "Clasificas mensajes."


def test_a_missing_classifier_prompt_names_the_file(tmp_path):
    with pytest.raises(InvalidBehavior, match="classifier-prompt.md"):
        load_behavior(write(tmp_path, classifier=None))


@pytest.mark.parametrize("classifier", ["", "   \n", "<!-- solo una nota -->"])
def test_an_empty_classifier_prompt_is_invalid(tmp_path, classifier):
    with pytest.raises(InvalidBehavior, match="classifier-prompt.md está vacío"):
        load_behavior(write(tmp_path, classifier=classifier))


def test_rules_do_not_go_into_the_classifier_prompt(tmp_path):
    assert "Regla uno" not in load_behavior(write(tmp_path)).classifier_prompt


def test_a_prompt_with_only_comments_is_empty(tmp_path):
    with pytest.raises(InvalidBehavior, match="system-prompt.md está vacío"):
        load_behavior(write(tmp_path, prompt="<!-- solo una nota -->"))


def test_rules_are_optional(tmp_path):
    policy = VALID_POLICY.replace("rules:\n  - Regla uno.\n  - Regla dos.\n", "")
    assert load_behavior(write(tmp_path, policy=policy)).policy.rules == []


@pytest.mark.parametrize("missing", ["prompt", "policy"])
def test_missing_file_names_the_file(tmp_path, missing):
    directory = write(
        tmp_path, prompt=None if missing == "prompt" else "x", policy=None if missing == "policy" else VALID_POLICY
    )
    name = "system-prompt.md" if missing == "prompt" else "policy.yaml"
    with pytest.raises(InvalidBehavior, match=name):
        load_behavior(directory)


@pytest.mark.parametrize("prompt", ["", "   \n\n"])
def test_empty_prompt_is_invalid(tmp_path, prompt):
    with pytest.raises(InvalidBehavior, match="system-prompt.md está vacío"):
        load_behavior(write(tmp_path, prompt=prompt))


def test_invalid_yaml_names_the_file(tmp_path):
    with pytest.raises(InvalidBehavior, match="policy.yaml no es un YAML válido"):
        load_behavior(write(tmp_path, policy="limits: [sin cerrar"))


def test_unknown_key_names_file_and_key_in_spanish(tmp_path):
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*limits\.max_mesage_chars: clave no permitida"):
        load_behavior(write(tmp_path, policy=VALID_POLICY.replace("max_message_chars", "max_mesage_chars")))


@pytest.mark.parametrize("value", ["0", "-5", "99999", "mil"])
def test_out_of_range_limit_names_the_field(tmp_path, value):
    policy = VALID_POLICY.replace("500", value)
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*limits\.max_message_chars: debe ser"):
        load_behavior(write(tmp_path, policy=policy))


@pytest.mark.parametrize("value", ["0", "-1", "uno"])
def test_invalid_version_names_the_field(tmp_path, value):
    policy = VALID_POLICY.replace("version: 3", f"version: {value}")
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*version"):
        load_behavior(write(tmp_path, policy=policy))


def test_version_is_required(tmp_path):
    policy = "limits:\n  max_message_chars: 10\nmessages:\n  model_error: x\n"
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*version"):
        load_behavior(write(tmp_path, policy=policy))


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("  understanding_status: Pensando…\n", "", r"messages\.understanding_status: falta este campo"),
        (
            "  fixed_replies:\n    fuera_de_tema: Fuera.\n",
            "  fixed_replies: {}\n",
            r"messages\.fixed_replies: falta la respuesta de: fuera_de_tema",
        ),
        (
            "fuera_de_tema: Fuera.",
            "fuera_de_tema: ''",
            r"messages\.fixed_replies\.fuera_de_tema: no puede estar vacío",
        ),
        ("  contact_button: Hablar con un asesor\n", "", r"messages\.contact_button: falta este campo"),
        ("  contact_unavailable: No puedo derivar ahora.\n", "", r"messages\.contact_unavailable: falta este campo"),
        (
            "    fuera_de_tema: Fuera.\n",
            "    fuera_de_tema: Fuera.\n    venta: x\n",
            r"fixed_replies\.venta.*no permitido",
        ),
    ],
)
def test_the_router_texts_are_required(tmp_path, old, new, problem):
    assert old in VALID_POLICY
    with pytest.raises(InvalidBehavior, match=rf"policy\.yaml.*{problem}"):
        load_behavior(write(tmp_path, policy=VALID_POLICY.replace(old, new)))


def test_a_fixed_reply_for_a_path_that_already_writes_is_rejected(tmp_path):
    policy = VALID_POLICY.replace("    fuera_de_tema: Fuera.\n", "    fuera_de_tema: Fuera.\n    consulta: x\n")
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*fixed_replies: no admite respuesta fija: consulta"):
        load_behavior(write(tmp_path, policy=policy))


@pytest.mark.parametrize(
    ("sql", "problem"), [(None, "Falta sql-prompt.md"), ("<!-- nota -->", "sql-prompt.md está vacío")]
)
def test_the_sql_prompt_is_required(tmp_path, sql, problem):
    with pytest.raises(InvalidBehavior, match=problem):
        load_behavior(write(tmp_path, sql=sql))


@pytest.mark.parametrize(
    ("recommendation", "problem"),
    [(None, "Falta recommendation-prompt.md"), ("<!-- nota -->", "recommendation-prompt.md está vacío")],
)
def test_the_recommendation_prompt_is_required(tmp_path, recommendation, problem):
    with pytest.raises(InvalidBehavior, match=problem):
        load_behavior(write(tmp_path, recommendation=recommendation))


def test_a_fixed_reply_for_recommendation_is_rejected(tmp_path):
    policy = VALID_POLICY.replace("    fuera_de_tema: Fuera.\n", "    fuera_de_tema: Fuera.\n    recomendacion: x\n")
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*no admite respuesta fija: recomendacion"):
        load_behavior(write(tmp_path, policy=policy))


def test_a_fixed_reply_for_contact_is_rejected(tmp_path):
    policy = VALID_POLICY.replace("    fuera_de_tema: Fuera.\n", "    fuera_de_tema: Fuera.\n    contacto: x\n")
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*no admite respuesta fija: contacto"):
        load_behavior(write(tmp_path, policy=policy))


@pytest.mark.parametrize(
    ("contact", "problem"),
    [(None, "Falta contact-prompt.md"), ("<!-- nota -->", "contact-prompt.md está vacío")],
)
def test_the_contact_prompt_is_required(tmp_path, contact, problem):
    with pytest.raises(InvalidBehavior, match=problem):
        load_behavior(write(tmp_path, contact=contact))


@pytest.mark.parametrize(
    ("preferences", "problem"),
    [(None, "Falta preferences-prompt.md"), ("<!-- nota -->", "preferences-prompt.md está vacío")],
)
def test_the_preferences_prompt_is_required(tmp_path, preferences, problem):
    with pytest.raises(InvalidBehavior, match=problem):
        load_behavior(write(tmp_path, preferences=preferences))


def test_the_history_limit_defaults_to_ten_and_rejects_out_of_range_values(tmp_path):
    assert load_behavior(write(tmp_path)).policy.limits.history_messages == 10
    policy = VALID_POLICY.replace("  max_message_chars: 500\n", "  max_message_chars: 500\n  history_messages: 1\n")
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*limits\.history_messages"):
        load_behavior(write(tmp_path, policy=policy))


def test_the_searching_status_is_required(tmp_path):
    policy = VALID_POLICY.replace("  searching_status: Buscando…\n", "")
    with pytest.raises(InvalidBehavior, match=r"policy\.yaml.*messages\.searching_status: falta este campo"):
        load_behavior(write(tmp_path, policy=policy))


def test_reads_the_actions(tmp_path):
    (action,) = load_behavior(write(tmp_path)).actions
    assert action.id == "convert" and [param.name for param in action.params] == ["meters"]


def test_a_missing_actions_file_is_named(tmp_path):
    with pytest.raises(InvalidBehavior, match="Falta actions.yaml"):
        load_behavior(write(tmp_path, actions=None))


@pytest.mark.parametrize(
    ("actions", "problem"),
    [
        ("actions: [", "no es un YAML válido"),
        ("actions: []", "actions: no puede estar vacío"),
        (VALID_ACTIONS + "    color: x\n", r"color: clave no permitida"),
        (VALID_ACTIONS.replace('{meters}"', '{metros}"'), "acción convert: label y prompt usan"),
        (VALID_ACTIONS + VALID_ACTIONS.split("actions:\n")[1], "ids repetidos: convert"),
    ],
)
def test_an_invalid_actions_file_stops_the_start(tmp_path, actions, problem):
    with pytest.raises(InvalidBehavior, match=rf"actions\.yaml.*{problem}"):
        load_behavior(write(tmp_path, actions=actions))


def test_empty_policy_file_is_invalid(tmp_path):
    with pytest.raises(InvalidBehavior, match="policy.yaml es inválido"):
        load_behavior(write(tmp_path, policy=""))


def test_the_real_files_are_valid():
    """Evita publicar un archivo roto: el servidor no arrancaría."""
    behavior = load_behavior(DEFAULT_BEHAVIOR_DIR)
    assert behavior.system_prompt
    assert behavior.classifier_prompt
    assert behavior.policy.limits.max_message_chars > 0
    assert behavior.policy.messages.model_error
    assert behavior.policy.version >= 1
    assert behavior.policy.cache.ttl_seconds == 3600
    params = {action.id: [(p.name, p.type) for p in action.params] for action in behavior.actions}
    assert params == {
        "recommend_fabric": [],
        "convert_to_yards": [("meters", "number")],
        "compare_fabrics": [("fabrics", "text")],
        "show_detail": [("sku", "text"), ("fabric", "text")],
        "contact_advisor": [],
    }
    detail = next(action for action in behavior.actions if action.id == "show_detail")
    assert detail.frontend_action == "ver_detalle" and detail.prompt is None


def test_the_prices_are_optional_and_read_per_model(tmp_path):
    assert load_behavior(write(tmp_path)).policy.pricing == {}
    policy = VALID_POLICY + "pricing:\n  luna:\n    input_per_million: 2\n    output_per_million: 8.5\n"
    price = load_behavior(write(tmp_path, policy=policy)).policy.pricing["luna"]
    assert (price.input_per_million, price.output_per_million) == (2, 8.5)


@pytest.mark.parametrize("field", ["input_per_million", "output_per_million"])
def test_a_negative_price_names_the_field(tmp_path, field):
    other = "output_per_million" if field == "input_per_million" else "input_per_million"
    policy = VALID_POLICY + f"pricing:\n  luna:\n    {field}: -1\n    {other}: 1\n"
    with pytest.raises(InvalidBehavior, match=rf"policy\.yaml.*{field}"):
        load_behavior(write(tmp_path, policy=policy))


def test_the_cache_has_defaults_and_is_read_from_the_policy(tmp_path):
    default = load_behavior(write(tmp_path)).policy.cache
    assert (default.ttl_seconds, default.max_entries) == (3600, 256)
    policy = VALID_POLICY + "cache:\n  ttl_seconds: 60\n  max_entries: 5\n"
    custom = load_behavior(write(tmp_path, policy=policy)).policy.cache
    assert (custom.ttl_seconds, custom.max_entries) == (60, 5)


@pytest.mark.parametrize(("field", "value"), [("ttl_seconds", 0), ("ttl_seconds", 90000), ("max_entries", 0)])
def test_an_invalid_cache_setting_names_the_field(tmp_path, field, value):
    other = "max_entries: 5" if field == "ttl_seconds" else "ttl_seconds: 60"
    policy = VALID_POLICY + f"cache:\n  {field}: {value}\n  {other}\n"
    with pytest.raises(InvalidBehavior, match=rf"policy\.yaml.*{field}"):
        load_behavior(write(tmp_path, policy=policy))
