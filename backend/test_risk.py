import pytest

from backend.app.agents.risk import (
    AGENT_NAME,
    RISK_ANALYSIS_SYSTEM_PROMPT,
    RISK_DISCUSSION_SYSTEM_PROMPT,
    build_analysis_messages,
    build_discussion_messages,
)


def test_agent_name():
    assert AGENT_NAME == "risk_analyst"


def test_analysis_messages_generation():
    messages = build_analysis_messages(
        "I want to launch an AI automation agency."
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert "AI automation agency" in messages[1]["content"]


def test_empty_analysis_input():
    with pytest.raises(ValueError):
        build_analysis_messages("")


def test_analysis_with_context():
    context = {
        "budget": "50000",
        "experience": "beginner"
    }

    messages = build_analysis_messages(
        "Launch an AI agency",
        context
    )

    assert "50000" in messages[1]["content"]
    assert "beginner" in messages[1]["content"]


def test_discussion_messages_generation():
    own_analysis = {
        "agent": "risk_analyst",
        "overall_risk_level": "medium",
        "identified_risks": []
    }

    other_observations = {
        "growth_strategist": {
            "recommendation": "Expand quickly"
        }
    }

    messages = build_discussion_messages(
        "Launch an AI agency",
        own_analysis,
        other_observations
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert "Expand quickly" in messages[1]["content"]


def test_empty_discussion_input():
    with pytest.raises(ValueError):
        build_discussion_messages(
            "",
            {},
            {}
        )


def test_system_prompts_not_empty():
    assert len(RISK_ANALYSIS_SYSTEM_PROMPT) > 100
    assert len(RISK_DISCUSSION_SYSTEM_PROMPT) > 100