import pytest

from app.orchestration.synthesizer import (
    _validate_synthesis,
    synthesize_final_response,
)


VALID_SYNTHESIS = {
    "conclusion": (
        "As per the combined perspectives of our Curious Contrarian, "
        "Growth Strategist, Risk Analyst, and Operator, the conclusion "
        "is: The idea has potential but needs validation."
    ),
    "key_considerations": [
        "Clear target audience.",
        "Limited budget.",
        "Customer demand needs validation."
    ],
    "recommendation": "Start with a small experiment.",
    "next_steps": [
        "Interview potential customers.",
        "Identify one business problem.",
        "Test a small solution."
    ],
    "confidence": "medium",
    "missing_perspectives": [],
}


def test_valid_synthesis():
    result = _validate_synthesis(VALID_SYNTHESIS)

    assert result == VALID_SYNTHESIS


def test_missing_required_field():
    invalid = VALID_SYNTHESIS.copy()
    del invalid["recommendation"]

    with pytest.raises(ValueError):
        _validate_synthesis(invalid)


def test_incorrect_data_type():
    invalid = VALID_SYNTHESIS.copy()
    invalid["key_considerations"] = "Not a list"

    with pytest.raises(ValueError):
        _validate_synthesis(invalid)


def test_invalid_confidence():
    invalid = VALID_SYNTHESIS.copy()
    invalid["confidence"] = "very confident"

    with pytest.raises(ValueError):
        _validate_synthesis(invalid)


def test_too_many_key_considerations():
    invalid = VALID_SYNTHESIS.copy()
    invalid["key_considerations"] = [
        "Point 1",
        "Point 2",
        "Point 3",
        "Point 4",
        "Point 5",
    ]

    with pytest.raises(ValueError):
        _validate_synthesis(invalid)


def test_too_many_next_steps():
    invalid = VALID_SYNTHESIS.copy()
    invalid["next_steps"] = [
        "Step 1",
        "Step 2",
        "Step 3",
        "Step 4",
    ]

    with pytest.raises(ValueError):
        _validate_synthesis(invalid)


def test_empty_conclusion():
    invalid = VALID_SYNTHESIS.copy()
    invalid["conclusion"] = ""

    with pytest.raises(ValueError):
        _validate_synthesis(invalid)


def test_insufficient_agent_analyses():
    with pytest.raises(ValueError):
        synthesize_final_response(
            original_input="I want to start a business.",
            context={},
            analyses={
                "curious_contrarian": {},
                "growth_strategist": {},
            },
            discussions={},
            evidence_context={},
        )


def test_empty_original_input():
    with pytest.raises(ValueError):
        synthesize_final_response(
            original_input="",
            context={},
            analyses={
                "curious_contrarian": {},
                "growth_strategist": {},
                "risk_analyst": {},
            },
            discussions={},
            evidence_context={},
        )