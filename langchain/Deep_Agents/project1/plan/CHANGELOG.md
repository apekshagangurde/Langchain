# TripMate — Changelog

Newest first. One entry per step / commit: what changed, which files, and why.

---

## 2026-11-26 — Live step streaming ("Agent Theatre")

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `streaming.py`: `stream_steps()` turns `agent.stream(..., subgraphs=True)` into UI events; `current_result()` reads the final state.
- Updated `app.py`: a live status panel shows the plan, subagent calls and tool calls as they happen (also on Approve/Reject).
- Added `decision_command()` in `agent.py` so a resume can be streamed too.

## 2026-11-26 — Plan: personal travel assistant (part 3)

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `plan/PLAN-personal-assistant.md`: auth, per-user memory, background memory curator, embedding search, calendar/email/expense connectors, durable execution, proactivity and multi-channel.

## 2026-11-21 — G4: fork-mode critic

**Branch:** `deep-agents-project1` · **Status:** committed

- Set `mode="fork"` on `critic-agent` in `subagents.py` and updated its prompt.
- Updated the delegation rules in `prompts.py`: the critic only needs the draft.

## 2026-11-21 — D1–D3: human-in-the-loop booking

**Branch:** `deep-agents-project1` · **Status:** committed

- Added fake `book_hotel` tool in `tools.py` and a `## Booking` section in `prompts.py`.
- Added `interrupt_on` for `book_hotel` (approve / reject) and `pending_booking()` / `resume()` helpers in `agent.py`.
- Added Approve / Reject buttons for pending bookings in `app.py`.

## 2026-11-21 — C1: budget-planner skill

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `skills/budget-planner/SKILL.md` (cost split, typical prices, output table).
- Gave `budget-agent` `skills=["/skills/"]` in `subagents.py` and told it to follow the skill.

## 2026-11-21 — B2–B5: more subagents + delegation prompt

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `places-agent`, `budget-agent` and `critic-agent` to `subagents.py`.
- Added a `## Subagents` section to `prompts.py` and pointed the rules at the subagents.

## 2026-11-21 — B1: weather-agent subagent

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `subagents.py` with a `weather-agent` spec (tools=[get_weather]).
- Passed `subagents=SUBAGENTS` in `agent.py`.

## 2026-11-20 — A3: AGENTS.md defaults

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `memory/AGENTS.md` with TripMate defaults for all users (no home city).
- Added `/memory/` route and `memory=["/memory/AGENTS.md"]` in `agent.py`.
- Updated `prompts.py`: ask for the home city if unknown and save it to `/memories/`.

## 2026-11-20 — A2: long-term memory

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `/memories/` → `StoreBackend` route and a `store` argument to `build_agent` in `agent.py`.
- Updated `app.py` to pass `InMemoryStore()`.
- Added a `## Memory` section to `prompts.py`.
- Updated the Studio note in `README.md`.

## 2026-11-20 — A1: short-term memory

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `build_agent(checkpointer=None)` to `agent.py`.
- Updated `app.py` to use `InMemorySaver` + a per-chat `thread_id`.
- Added a Studio memory note to `README.md`.

## 2026-11-20 — Model-agnostic setup

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `llm.py`: `get_model()` picks the model from `TRIPMATE_MODEL` in `.env`.
- Updated `agent.py` to use `get_model()` instead of `ChatGroq`.
- Added "Choosing the model" to `README.md`.

## 2026-11-17 — LangGraph Studio

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `langgraph.json` to run TripMate with `langgraph dev`.
- Added `.gitignore` for `.langgraph_api/` and `memories/`.
- Added "Run in LangGraph Studio" to `README.md`.

## 2026-11-17 — Step 8: Streamlit UI

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `app.py`: chat UI that sends prompts to the agent and shows the reply, tool calls and todo list.

## 2026-11-17 — Step 7: real weather

**Branch:** `deep-agents-project1` · **Status:** committed

- Replaced the fake `get_weather` in `tools.py` with a real Open-Meteo forecast (no API key).
- Added a `get_weather` rule to the prompt in `prompts.py`.

## 2026-11-17 — Step 6: Tavily place search

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `search_places` (Tavily web search) to `tools.py`; removed `get_places`.
- Switched the agent in `agent.py` to `search_places`.
- Added a `search_places` rule to the prompt in `prompts.py`.
- Installed `langchain-tavily`; `TAVILY_API_KEY` goes in `project1/.env`.

## 2026-11-17 — Step 5: skills

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `skills/itinerary-writer/SKILL.md`.
- Added a `CompositeBackend` and `skills=["/skills/"]` to the agent in `agent.py`.
- Added a `## Skills` section to the prompt in `prompts.py`; `## Output` now uses the skill's format.

## 2026-11-17 — Step 4: planning (todo list)

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `TodoListMiddleware` to the agent in `agent.py`; it prints the final todo list.
- Added a `## Planning` section to the prompt in `prompts.py`.

## 2026-11-17 — Step 3: second tool

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `get_places` to `tools.py`.
- Added `get_places` to the agent in `agent.py`.

## 2026-11-17 — Step 2: smallest working agent + first tool

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `tools.py` with `get_weather`.
- Added `agent.py`: deep agent with Groq (`openai/gpt-oss-120b`) and `get_weather`.
- Added `project1/.env` (git-ignored) for API keys.

## 2026-11-17 — Step 1: system prompt + tracking folder

**Branch:** `deep-agents-project1` · **Status:** committed

- Added `prompts.py` with a **starter** `TRIPMATE_SYSTEM_PROMPT`: role, job,
  Rules and a plain Output section only.
- Added `plan/CHANGELOG.md` (this file) to track changes step by step.

## 2026-11-17 — Step 0: README

**Branch:** `deep-agents-project1` · **Commit:** `fa7e534`

- Added `README.md`: problem statement, concept map (rows 1–20), six
  orchestration patterns, planned folder structure, Streamlit UI design,
  "Must use in this project" section after reviewing the Deep Agents docs,
  and the list of concepts intentionally not used.
