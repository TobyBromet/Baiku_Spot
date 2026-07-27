import json
import pytest

from jmpsa.llm.jmpsa_notes_summary import get_note_summary
from tests.llm_examples.test_notes import NOTE_SUMMARY_TEST_CASES

STRUCTURED_FIELDS = [
    "reservation_required",
    "has_covered_parking",
    "has_engine_restrictions",
    "supports_large",
    "dimensions_length_cm",
    "dimensions_width_cm",
]

# Run test with: pytest -m llm -v

@pytest.mark.llm
@pytest.mark.parametrize(
    "case",
    NOTE_SUMMARY_TEST_CASES,
    ids=lambda case: case["name"],
)

def test_note_summary(case):
    actual = get_note_summary(case["input"])

    # Only needed if get_note_summary returns JSON text.
    if isinstance(actual, str):
        actual = json.loads(actual)

    expected = case["expected"]

    # Verify that no fields are missing or unexpectedly added.
    assert set(actual) == set(expected)

    # Structured fields must match exactly.
    for field in STRUCTURED_FIELDS:
        assert actual[field] == expected[field], (
            f"\nCase: {case['name']}"
            f"\nInput: {case['input']}"
            f"\nField: {field}"
            f"\nExpected: {expected[field]!r}"
            f"\nActual: {actual[field]!r}"
            f"\nFull output: {actual!r}"
        )

    # Notes are subjective, so allow the count to differ by one.
    assert abs(
        len(actual["notes_en"]) - len(expected["notes_en"])
    ) <= 1

    assert abs(
        len(actual["notes_jp"]) - len(expected["notes_jp"])
    ) <= 1

    # Verify every note is actually a string.
    assert all(isinstance(note, str) for note in actual["notes_en"])
    assert all(isinstance(note, str) for note in actual["notes_jp"])