import asyncio
from unittest.mock import patch

from app.orchestration.discussion import run_multi_agent_discussion


def mock_success(agent_name, *args, **kwargs):
    return {
        "agent": agent_name,
        "summary": f"Analysis from {agent_name}",
    }


def mock_three_success(agent_name, *args, **kwargs):
    if agent_name == "risk_analyst":
        raise Exception("Simulated agent failure")

    return mock_success(agent_name)


def mock_two_success(agent_name, *args, **kwargs):
    if agent_name in ["risk_analyst", "operator"]:
        raise Exception("Simulated agent failure")

    return mock_success(agent_name)


def run_workflow():
    return asyncio.run(
        run_multi_agent_discussion(
            original_input="I want to start an AI automation agency.",
            context={"budget": "Limited"},
        )
    )


def test_all_four_agents_succeed():
    with patch(
        "app.orchestration.discussion._execute_agent",
        side_effect=mock_success,
    ) as mocked:

        result = run_workflow()

    assert result["status"] == "completed"
    assert len(result["analysis"]["analyses"]) == 4
    assert len(result["discussion"]["discussions"]) == 4
    assert mocked.call_count == 8


def test_three_agents_succeed():
    with patch(
        "app.orchestration.discussion._execute_agent",
        side_effect=mock_three_success,
    ):

        result = run_workflow()

    assert result["status"] == "completed"
    assert len(result["analysis"]["analyses"]) == 3
    assert "risk_analyst" in result["analysis"]["failed_agents"]
    assert len(result["discussion"]["discussions"]) == 3


def test_two_agents_succeed():
    with patch(
        "app.orchestration.discussion._execute_agent",
        side_effect=mock_two_success,
    ):

        result = run_workflow()

    assert result["status"] == "incomplete"
    assert len(result["analysis"]["analyses"]) == 2
    assert result["discussion"]["discussions"] == {}


def test_invalid_input():
    with patch(
        "app.orchestration.discussion._execute_agent",
        side_effect=mock_success,
    ):

        try:
            asyncio.run(run_multi_agent_discussion(""))

        except ValueError:
            pass

        else:
            raise AssertionError("Empty input should be rejected.")