# MULTI-MIND — Limitations and Risk Handling

## 1. Model Limitations

All four specialised agents use the same underlying Lightning model with different role-specific prompts.

This means:
- Different prompts do not guarantee completely independent reasoning.
- Agents may produce similar observations.
- Some perspectives may overlap.
- The model may misunderstand the intended role.

The system will evaluate whether the agents provide meaningfully different perspectives during testing.

## 2. Hallucinations

AI models may generate incorrect information, unsupported claims or misleading recommendations.

MULTI-MIND reduces some of these risks by:
- Separating user-provided facts from agent assumptions.
- Tracking unknown information.
- Identifying unsupported claims.
- Preserving uncertainty during synthesis.

However, these safeguards cannot eliminate hallucinations or guarantee factual accuracy.

## 3. Evidence Verification

The Evidence and Context Check organises information produced by the agents.

It does not independently verify real-world claims.

Without external research or trusted data sources, the system cannot guarantee that market information, statistics or other factual claims are accurate.

## 4. Prompt Injection

Users may submit instructions intended to manipulate agent behaviour or override system instructions.

The system will:
- Keep system prompts separate from user input.
- Treat submitted content as untrusted data.
- Instruct agents not to follow requests that override their assigned roles.

However, prompt-based safeguards cannot guarantee complete protection against prompt injection.

## 5. Agent Failure

An agent may fail because of:
- API errors.
- Network interruptions.
- Rate limits.
- Invalid model responses.
- Token truncation.
- Unexpected response formats.

The system uses a partial-failure policy:

| Successful Agents | Behaviour |
|---|---|
| 4 | Normal collaborative workflow |
| 3 | Continue with missing-agent disclosure |
| 2 or fewer | Stop full collaborative synthesis |

Malformed responses receive one controlled repair attempt.

## 6. Discussion Limitations

The MVP allows only one controlled discussion round.

As a result:
- Some disagreements may remain unresolved.
- Agents cannot continue debating indefinitely.
- A useful point may not receive further examination.
- The discussion may not explore every possible alternative.

This limitation is intentional to control latency, token usage and API costs.

## 7. Performance and Cost

A complete collaborative request can require up to nine successful model calls.

Actual performance depends on:
- API response time.
- Model availability.
- Input and output token usage.
- Network conditions.
- NVIDIA API rate limits and pricing.

The system uses concurrent calls and configured token limits to reduce unnecessary delays and costs.

## 8. Synthesis Limitations

The synthesis model may:
- Miss an important observation.
- Oversimplify a disagreement.
- Give too much importance to one agent.
- Produce an incomplete conclusion.

Output validation checks structure and required information, but it cannot prove that the final answer is correct.

## 9. External Dependencies

MULTI-MIND depends on NVIDIA's API for model access.

API availability, rate limits, service interruptions and model changes may affect system operation.

## 10. MVP Scope Limitations

The MVP does not include:
- Live web research.
- External market-data verification.
- Voice interaction.
- Image analysis.
- RAG.
- Vector databases.
- Long-term memory.
- Autonomous decision-making.

The system therefore works primarily with the user's submitted information and the knowledge available to its underlying models.

## 11. User Responsibility

MULTI-MIND is designed to support decision-making, not replace human judgement.

Users should evaluate the recommendations and independently verify important information before making significant business, financial or personal decisions.