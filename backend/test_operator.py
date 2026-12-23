import json
import pytest

from backend.app.agents.operator import (
    AGENT_NAME,
    OPERATOR_ANALYSIS_SYSTEM_PROMPT,
    OPERATOR_DISCUSSION_SYSTEM_PROMPT,
    build_analysis_messages,
    build_discussion_messages,
)


def test_agent_name():
    assert AGENT_NAME == "Operator"


def test_analysis_messages():
    messages = build_analysis_messages(
        "Build an AI-powered appointment booking system."
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"

    payload = json.loads(messages[1]["content"])

    assert payload["original_input"] == (
        "Build an AI-powered appointment booking system."
    )


def test_analysis_with_context():
    context = {
        "budget": "Limited",
        "team_size": 2,
        "timeline": "One month",
    }

    messages = build_analysis_messages(
        "Build an AI appointment system.",
        context,
    )

    payload = json.loads(messages[1]["content"])

    assert payload["additional_context"] == context


def test_analysis_empty_input():
    with pytest.raises(ValueError):
        build_analysis_messages("")


def test_analysis_invalid_context():
    with pytest.raises(ValueError):
        build_analysis_messages(
            "Build an AI system.",
            ["invalid context"],
        )


def test_discussion_messages():
    own_analysis = {
        "agent": "Operator",
        "execution_summary": "Build a small prototype.",
    }

    observations = {
        "Growth Strategist": {
            "summary": "There is market potential."
        },
        "Risk Analyst": {
            "overall_risk_level": "Medium"
        },
    }

    messages = build_discussion_messages(
        "Build an AI appointment system.",
        own_analysis,
        observations,
    )

    assert len(messages) == 2

    payload = json.loads(messages[1]["content"])

    assert payload["operator_initial_analysis"] == own_analysis
    assert payload["other_agent_observations"] == observations


def test_discussion_empty_input():
    with pytest.raises(ValueError):
        build_discussion_messages(
            "",
            {},
            {},
        )


def test_discussion_invalid_analysis():
    with pytest.raises(ValueError):
        build_discussion_messages(
            "Build an AI system.",
            "invalid",
            {},
        )


def test_discussion_invalid_observations():
    with pytest.raises(ValueError):
        build_discussion_messages(
            "Build an AI system.",
            {},
            "invalid",
        )


def test_system_prompts_not_empty():
    assert len(OPERATOR_ANALYSIS_SYSTEM_PROMPT) > 100
    assert len(OPERATOR_DISCUSSION_SYSTEM_PROMPT) > 100