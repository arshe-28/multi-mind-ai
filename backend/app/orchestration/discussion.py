import asyncio
import logging
import time
from typing import Any, Callable
from openai import APIConnectionError, APITimeoutError, RateLimitError
from app.agents import contrarian, growth, risk, operator
from app.services.llm_service import client
from app.services.model_config import LIGHTNING_MODEL
from app.services.safety import AGENT_SECURITY_RULES
from app.services.token_config import AGENT_ANALYSIS_MAX_TOKENS, AGENT_DISCUSSION_MAX_TOKENS
from app.orchestration.evidence_check import build_evidence_context
from app.orchestration.synthesizer import synthesize_final_response

logger = logging.getLogger(__name__)
AGENTS = {"curious_contrarian": contrarian, "growth_strategist": growth, "risk_analyst": risk, "operator": operator}
MAX_AGENT_TOKENS = AGENT_ANALYSIS_MAX_TOKENS
MAX_DISCUSSION_TOKENS = AGENT_DISCUSSION_MAX_TOKENS
MAX_API_ATTEMPTS = 1
MIN_SUCCESSFUL_AGENTS = 3

class AgentExecutionError(Exception):
    pass

def _call_model(messages: list[dict[str, str]], max_tokens: int) -> str:
    for attempt in range(MAX_API_ATTEMPTS):
        try:
            response = client.chat.completions.create(model=LIGHTNING_MODEL, messages=messages, max_tokens=max_tokens, extra_body={"thinking": {"type": "disabled"}})
            content = response.choices[0].message.content
            if not content or not content.strip():
                raise AgentExecutionError("Model returned an empty response.")
            return content.strip()
        except (APIConnectionError, APITimeoutError, RateLimitError):
            if attempt == MAX_API_ATTEMPTS - 1:
                raise
    raise AgentExecutionError("Model request failed.")

def _execute_agent(agent_name: str, messages: list[dict[str, str]], max_tokens: int) -> str:
    try:
        # Keep security policy in the highest-priority message for both analysis and discussion.
        secured_messages = [dict(message) for message in messages]
        system_message = next((m for m in secured_messages if m.get("role") == "system"), None)
        if system_message:
            system_message["content"] = str(system_message.get("content", "")) + "\n\n" + AGENT_SECURITY_RULES
        else:
            secured_messages.insert(0, {"role": "system", "content": AGENT_SECURITY_RULES})
        return _call_model(secured_messages, max_tokens)
    except Exception as exc:
        raise AgentExecutionError(f"{agent_name} failed: {exc}") from exc

async def run_independent_analysis(original_input: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    if not isinstance(original_input, str) or not original_input.strip():
        raise ValueError("Original input must be a non-empty string.")
    context = context or {}
    tasks = {name: asyncio.to_thread(_execute_agent, name, module.build_analysis_messages(original_input, context), MAX_AGENT_TOKENS) for name, module in AGENTS.items()}
    results = await asyncio.gather(*tasks.values(), return_exceptions=True)
    analyses, failures = {}, {}
    for name, result in zip(tasks, results):
        if isinstance(result, BaseException):
            failures[name] = str(result); logger.warning("Agent %s failed: %s", name, result)
        else:
            analyses[name] = result
    return {"analyses": analyses, "failures": failures, "successful_agents": list(analyses), "failed_agents": list(failures)}

def _observations_for_agent(current: str, analyses: dict[str, str]) -> str:
    return "\n".join(f"{name}: {text}" for name, text in analyses.items() if name != current)

async def run_controlled_discussion(original_input: str, analyses: dict[str, str], shared_evidence: dict[str, Any] | None = None) -> dict[str, Any]:
    if len(analyses) < MIN_SUCCESSFUL_AGENTS:
        return {"discussions": {}, "failures": {"discussion": "At least three agents are required."}, "successful_agents": [], "failed_agents": []}
    tasks = {}
    for name, own in analyses.items():
        module = AGENTS.get(name)
        if not module: continue
        messages = module.build_discussion_messages(original_input, own, _observations_for_agent(name, analyses))
        if shared_evidence and shared_evidence.get("documents"):
            docs = shared_evidence["documents"][:3]
            compact_docs = "\n".join(f"[{d.get('source_id','S?')}] {d.get('doc_name','Document')}, page {d.get('page_number','?')}: {str(d.get('text',''))[:350]}" for d in docs if isinstance(d,dict))
            messages.append({"role":"user","content":"Relevant document evidence (use only if relevant; cite source IDs):\n"+compact_docs})
        tasks[name] = asyncio.to_thread(_execute_agent, name, messages, MAX_DISCUSSION_TOKENS)
    results = await asyncio.gather(*tasks.values(), return_exceptions=True)
    discussions, failures = {}, {}
    for name, result in zip(tasks, results):
        if isinstance(result, BaseException): failures[name] = str(result)
        else: discussions[name] = result
    return {"discussions": discussions, "failures": failures, "successful_agents": list(discussions), "failed_agents": list(failures)}

async def run_multi_agent_discussion(original_input: str, context: dict[str, Any] | None = None, shared_evidence: dict[str, Any] | None = None) -> dict[str, Any]:
    if not isinstance(original_input,str) or not original_input.strip(): raise ValueError("Original input must be a non-empty string.")
    context = context or {}; shared_evidence = shared_evidence or {}; started=time.perf_counter()
    agent_context=dict(context)
    if shared_evidence.get("documents"): agent_context["shared_evidence"] = shared_evidence
    analysis=await run_independent_analysis(original_input,agent_context)
    analyses=analysis["analyses"]
    if len(analyses)<MIN_SUCCESSFUL_AGENTS:
        return {"status":"incomplete","analysis":analysis,"discussion":{"discussions":{},"failures":{"discussion":"Fewer than three agents completed analysis."},"successful_agents":[],"failed_agents":[]},"shared_evidence":shared_evidence,"evidence_context":None,"final_synthesis":None}
    discussion=await run_controlled_discussion(original_input,analyses,shared_evidence)
    discussions=discussion["discussions"]
    missing=sorted(set(analysis["failed_agents"])|set(discussion["failed_agents"]))
    evidence=build_evidence_context(original_input,context,analyses,discussions,shared_evidence)
    try:
        synthesis=await asyncio.to_thread(synthesize_final_response,original_input,context,analyses,discussions,evidence,missing)
    except Exception as exc:
        logger.exception("Final synthesis failed")
        return {"status":"synthesis_failed","analysis":analysis,"discussion":discussion,"shared_evidence":shared_evidence,"evidence_context":evidence,"final_synthesis":None,"error":str(exc)}
    logger.info("MULTI-MIND workflow completed in %.2f seconds",time.perf_counter()-started)
    return {"status":"completed","analysis":analysis,"discussion":discussion,"shared_evidence":shared_evidence,"evidence_context":evidence,"final_synthesis":synthesis}
