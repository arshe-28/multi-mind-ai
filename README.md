# MULTI-MIND
### The Collaborative AI Decision Engine

MULTI-MIND is an AI-powered decision-support application that brings together four specialised AI perspectives to analyse ideas, problems and decisions.

Instead of relying on a single AI response, MULTI-MIND allows four specialised agents to independently analyse an input, participate in one controlled discussion round and contribute to a balanced final conclusion.

**Four perspectives. One controlled discussion. One balanced conclusion. The user makes the decision.**

## How It Works

1. The user submits an idea, problem or decision.
2. FastAPI validates the input.
3. The Discussion Manager coordinates four specialised agents.
4. All four agents independently analyse the input.
5. The agents participate in one controlled discussion round.
6. The system organises facts, assumptions, disagreements and unknowns.
7. A separate synthesis model generates the final response.
8. The result is returned to the frontend.

## The Four Agents

| Agent | Responsibility |
|---|---|
| Curious Contrarian | Questions assumptions and explores alternatives |
| Growth Strategist | Identifies opportunities and growth possibilities |
| Risk Analyst | Evaluates risks and uncertainties |
| Operator | Examines feasibility and execution |

## AI Models

**Specialised agents:**
`nvidia/nemotron-3.5-lightning-30b-a3b`

**Final synthesis:**
`nvidia/nemotron-3.5-super-vl-120b-a12b`

All four agents use the same underlying agent model with different role-specific prompts.

## Technology Stack

- React + Vite
- Python
- FastAPI
- NVIDIA API
- OpenAI-compatible API
- Git and GitHub

## Project Structure

```text
multi-mind-ai/
├── frontend/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── contrarian.py
│   │   │   ├── growth.py
│   │   │   ├── risk.py
│   │   │   └── operator.py
│   │   ├── orchestration/
│   │   │   ├── discussion.py
│   │   │   └── synthesizer.py
│   │   ├── services/
│   │   │   ├── llm_service.py
│   │   │   └── model_config.py
│   │   └── main.py
│   ├── requirements.txt
│   └── test_nvidia.py
├── docs/
│   ├── project-design.md
│   ├── architecture.md
│   └── limitations.md
├── .env.example
├── .gitignore
└── README.md
```

## Current Development Status

- [x] Project structure created.
- [x] NVIDIA API connectivity tested.
- [x] Agent and synthesis models tested individually.
- [x] Initial architecture defined.
- [ ] Specialised agent prompts.
- [ ] Independent agent execution.
- [ ] Controlled discussion.
- [ ] Evidence and context tracking.
- [ ] Final synthesis.
- [ ] Backend integration.
- [ ] Frontend integration.
- [ ] System evaluation.

## Important Limitations

- All four agents share the same underlying foundation model.
- Different prompts do not guarantee completely independent reasoning.
- The system does not perform live fact-checking in the MVP.
- One discussion round may leave disagreements unresolved.
- AI-generated responses may contain incorrect or unsupported information.

See `docs/limitations.md` for further details.

## Project Principle

MULTI-MIND supports human decision-making. It does not make decisions on behalf of the user.