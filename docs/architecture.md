# MULTI-MIND — System Architecture

## 1. Architecture Overview

MULTI-MIND follows a **Centralised Multi-Agent Orchestration with Bounded Deliberation** architecture.

The system uses four specialised AI agents to analyse a user's idea, problem or decision from different perspectives. After completing their independent analysis, the agents participate in one controlled discussion round. A separate synthesis model then combines their contributions into one balanced conclusion.

The entire workflow is coordinated by a Python-based Discussion Manager.

### Core Principle

**Four perspectives. One controlled discussion. One balanced conclusion. The user makes the decision.**

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React + Vite |
| Backend | Python + FastAPI |
| AI Integration | NVIDIA API |
| Agent Model | Nemotron 3.5 Lightning 30B |
| Synthesis Model | Nemotron 3.5 Super VL 120B |
| Orchestration | Python |
| API Communication | OpenAI-compatible API |
| Environment Management | Python dotenv |
| Version Control | Git + GitHub |

## 3. Model Configuration

MULTI-MIND uses two underlying NVIDIA models.

**Agent Model:**
`nvidia/nemotron-3.5-lightning-30b-a3b`

This model powers all four specialised agents. Each agent receives a different system prompt defining its role, responsibilities, reasoning approach and output structure.

**Synthesis Model:**
`nvidia/nemotron-3.5-super-vl-120b-a12b`

This model receives the agents' analyses and discussion responses and produces the final consolidated output.

The four agents are separate role-based instances, not four different foundation models.

## 4. High-Level Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Input Validation]
    D --> E[Input and Context Manager]
    E --> F[Discussion Manager / Orchestrator]

    F --> G1[Curious Contrarian]
    F --> G2[Growth Strategist]
    F --> G3[Risk Analyst]
    F --> G4[Operator]

    G1 --> H[Collect Independent Analyses]
    G2 --> H
    G3 --> H
    G4 --> H

    H --> I[One Controlled Discussion Round]
    I --> J[Evidence and Context Check]
    J --> K[Nemotron Super VL]
    K --> L[Final Output Validation]
    L --> M[FastAPI Response]
    M --> B
    B --> A
```

## 5. Component Responsibilities

### 5.1 React Frontend

The frontend provides the user interface.

Responsibilities:
- Accept the user's idea, problem or decision.
- Send the input to the FastAPI backend.
- Display the final response.
- Show relevant loading, error and incomplete-result states.

### 5.2 FastAPI Backend

The backend handles communication between the frontend and the AI orchestration system.

Responsibilities:
- Receive user requests.
- Validate incoming data.
- Assign a request ID.
- Pass valid input to the orchestration layer.
- Return the final response to the frontend.

### 5.3 Input Validation

Input validation checks whether the submitted request is suitable for processing.

It handles:
- Empty input.
- Unsupported input formats.
- Requests exceeding the configured length limit.
- Invalid request structures.

Invalid requests are rejected before making unnecessary model API calls.

### 5.4 Input and Context Manager

This component prepares a consistent context package for all four agents.

It identifies and preserves:
- Original user input.
- Facts explicitly provided by the user.
- Known constraints.
- Relevant context.
- Missing information.

All four agents receive the same original input and context to maintain consistency.

### 5.5 Discussion Manager / Orchestrator

The Discussion Manager is the central Python-based component responsible for coordinating the complete multi-agent workflow.

It is not an additional AI model.

Responsibilities:
- Start the four independent agent calls.
- Run independent analyses concurrently.
- Collect and validate agent responses.
- Manage the controlled discussion.
- Handle failed or incomplete agent responses.
- Prepare the information for final synthesis.

The Discussion Manager coordinates the workflow from beginning to end, but the actual discussion begins only after independent analyses are completed.

## 6. Specialised AI Agents

All four agents use the same Lightning model but have different role-specific system prompts.

### 6.1 Curious Contrarian

Inspired by Nikhil Kamath's publicly expressed approach to questioning assumptions and exploring unconventional perspectives.

Responsibilities:
- Question assumptions.
- Identify overlooked possibilities.
- Challenge conventional thinking.
- Explore alternative interpretations.

### 6.2 Growth Strategist

Inspired by Raj Shamani's publicly expressed approach to entrepreneurship, business growth and opportunity exploration.

Responsibilities:
- Identify growth opportunities.
- Explore business potential.
- Consider scalability.
- Suggest practical growth directions.

### 6.3 Risk Analyst

A functional specialist role focused on identifying uncertainty and potential problems.

Responsibilities:
- Identify potential risks.
- Examine weak assumptions.
- Highlight financial, operational and strategic concerns.
- Consider possible negative outcomes.

### 6.4 Operator

A functional specialist role focused on execution and practical implementation.

Responsibilities:
- Evaluate feasibility.
- Identify required resources.
- Consider implementation challenges.
- Suggest practical next steps.

The agents are inspired by publicly expressed thinking approaches or functional responsibilities. They are not intended to impersonate real individuals.

## 7. Independent Analysis

The Discussion Manager sends the same input and context package to all four agents.

The four calls run concurrently to reduce unnecessary waiting time.

Each agent produces a structured response containing:
- Main perspective.
- Key observations.
- Supporting reasoning.
- Assumptions.
- Potential concerns.
- Recommendations.

Responses are validated before entering the discussion stage.

## 8. Controlled Agent Discussion

After collecting the independent analyses, the Discussion Manager starts one controlled discussion round.

Each successful agent receives:
- Original user input.
- Its own independent analysis.
- Concise observations from the other successful agents.

Each agent can respond once.

An agent may:
- Agree with another perspective.
- Disagree with an observation.
- Challenge an assumption.
- Clarify an important point.
- Abstain if it has nothing meaningful to add.

The system does not force disagreement or agreement.

The discussion is centrally coordinated by Python. Agents do not independently call or communicate with one another.

## 9. Agent Failure Handling

The system follows a defined partial-failure policy.

| Successful Agents | System Behaviour |
|---|---|
| 4 agents | Continue normally |
| 3 agents | Continue with an explicit missing-perspective disclosure |
| 2 or fewer agents | Stop full collaborative synthesis and return an incomplete-result message |

The system must never present a failed agent as if it participated.

Malformed agent responses receive one controlled repair attempt.

## 10. Evidence and Context Check

Before final synthesis, the system organises the information produced during the analysis and discussion stages.

It tracks:
- User-provided facts.
- Agent assumptions.
- Interpretations.
- Unknown information.
- Agreements.
- Disagreements.
- Unsupported or unverified claims.

The system also tracks which agent introduced a claim.

A claim does not become a verified fact simply because another agent repeats it.

**Important:** This component organises and tracks claims. It does not independently verify real-world information or perform external fact-checking.

## 11. Final Synthesis

The final synthesis is handled by:

`nvidia/nemotron-3.5-super-vl-120b-a12b`

The synthesis model receives:
- Original user input.
- Prepared context.
- Successful independent analyses.
- Discussion responses.
- Evidence and uncertainty labels.
- Agreements and disagreements.
- Missing-agent information.

It produces one balanced response.

The final response should contain:

1. Overall Perspective
2. Points of Agreement
3. Points of Disagreement
4. Important Considerations
5. Suggested Next Step
6. Follow-up Question, only when required

The synthesis model must preserve meaningful disagreements and uncertainty instead of forcing all agents into one opinion.

## 12. Final Output Validation

Before returning the result, Python validates:
- Required output fields.
- Expected response structure.
- Output length.
- Missing-agent disclosure.
- Preservation of important disagreements.

One controlled repair attempt is allowed for malformed output.

Structural validation does not guarantee factual accuracy.

## 13. Token, Cost and Performance Management

A complete collaborative request can require a maximum of nine successful model calls:

| Stage | Maximum Calls |
|---|---:|
| Independent analysis | 4 |
| Controlled discussion | 4 |
| Final synthesis | 1 |
| **Total** | **9** |

Performance controls include:
- Concurrent independent agent calls.
- Concurrent discussion responses.
- Maximum input length.
- Configured output token limits.
- One discussion round.
- Limited retries.
- No unnecessary conversation history.

Actual token limits will be adjusted through testing.

## 14. Security Considerations

- API keys remain in the backend environment file.
- API keys must never be exposed in frontend code or GitHub.
- User input is treated as untrusted data.
- User instructions must not override the agents' system instructions.
- Input and output validation are applied.
- API failures and malformed responses are handled through bounded recovery.

No prompt-based protection can guarantee complete prevention of prompt injection or hallucinations.

## 15. Architecture Boundaries

The MVP does not include:
- Voice-based conversations.
- Image-based analysis.
- Vector databases.
- Retrieval-Augmented Generation (RAG).
- Live web research.
- External market-data integration.
- MCP integrations.
- Autonomous agent decisions.
- Unlimited agent discussions.
- Four separate foundation models.
- Long-term memory.

These may be considered as future enhancements.

## 16. Final Architecture Principle

MULTI-MIND is a collaborative decision-support system, not an autonomous decision-making system.

It provides multiple perspectives, identifies uncertainty, highlights disagreements and suggests possible next steps.

The final decision always remains with the user.