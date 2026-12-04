"""El archivo real de frases: lo que se evalúa a mano tiene que seguir siendo una medida honesta."""

from collections import Counter

from app.assistant.behavior.reader import load_behavior
from app.assistant.classifier.evaluation.reader import load_eval_set
from app.assistant.classifier.models import Intent


def test_every_intent_has_at_least_ten_phrases():
    counts = Counter(case.expected for case in load_eval_set().cases)
    assert all(counts[intent] >= 10 for intent in Intent), counts


def test_no_phrase_is_copied_from_the_classifier_prompt():
    prompt = load_behavior().classifier_prompt.casefold()
    assert [case.phrase for case in load_eval_set().cases if case.phrase.casefold() in prompt] == []
