"""
TripMate — live step streaming ("Agent Theatre")
================================================

Instead of `agent.invoke(...)` (wait, then get everything at the end), we use
`agent.stream(..., subgraphs=True)` and turn each step into a small event the
UI can show right away:

    TripMate plans          -> {"kind": "todos", ...}
    TripMate asks a helper  -> {"kind": "delegate", "who": "TripMate", "to": "weather-agent", ...}
    a subagent calls a tool -> {"kind": "tool_call", "who": "weather-agent", ...}
    the tool answers        -> {"kind": "tool_result", ...}
    the helper reports back -> {"kind": "subagent_done", ...}
    booking needs approval  -> {"kind": "paused", ...}

How subagents show up in the stream
-----------------------------------
`subgraphs=True` also streams the steps of graphs that run *inside* a step,
like a subagent started by the `task` tool. Each stream part has a namespace
`ns`: `()` for the main agent, a non-empty tuple for anything nested.
The namespace doesn't carry the subagent's name, so we remember the order of
the main agent's `task` calls and match each new namespace to the next one.

After the stream ends, `current_result()` reads the saved state (checkpointer)
so app.py can treat it exactly like an `invoke()` result.
"""

from collections import deque

MAIN = "TripMate"


def _text(msg, limit: int = 160) -> str:
    """Short, single-line preview of a message's text."""
    text = getattr(msg, "text", None)  # property in langchain-core 1.x
    if not isinstance(text, str):
        text = str(getattr(msg, "content", "") or "")
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _args(args: dict, limit: int = 90) -> str:
    """`city='Lonavala', days=2` style preview of tool arguments."""
    out = ", ".join(f"{k}={v!r}" for k, v in (args or {}).items())
    return out if len(out) <= limit else out[: limit - 1] + "…"


def _updates(value) -> list[dict]:
    """A node's update can be a dict, a list of dicts (several Commands), or None."""
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return [v for v in value if isinstance(v, dict)]
    return []


def _messages(update: dict) -> list:
    msgs = update.get("messages")
    if isinstance(msgs, list):
        return msgs
    return [msgs] if msgs is not None and hasattr(msgs, "type") else []


def stream_steps(agent, payload, config):
    """Run the agent and yield one event dict per interesting step.

    payload: {"messages": [...]} for a new message, or a Command(resume=...).
    """
    pending_names = deque()  # subagent names from `task` calls, in order
    ns_names = {}  # first namespace element -> subagent name
    call_names = {}  # task tool_call_id -> subagent name (to label its result)

    def who_for(ns: tuple) -> str:
        if not ns:
            return MAIN
        key = ns[0]
        if key not in ns_names:
            ns_names[key] = pending_names.popleft() if pending_names else "subagent"
        return ns_names[key]

    for part in agent.stream(
        payload, config=config, stream_mode="updates", subgraphs=True, version="v2"
    ):
        ns, data = part["ns"], part["data"]
        who = who_for(ns)
        sub = bool(ns)

        if "__interrupt__" in data:
            yield {"kind": "paused", "who": who, "sub": sub}
            continue

        for node, value in data.items():
            # Only the agent's own "model" and "tools" steps. Middleware steps
            # (e.g. the approval step) can repeat a message we already showed.
            if node not in ("model", "tools"):
                continue
            for update in _updates(value):
                if update.get("todos") and not sub:
                    yield {"kind": "todos", "who": who, "sub": sub, "todos": update["todos"]}

                for msg in _messages(update):
                    if msg.type == "ai":
                        for call in getattr(msg, "tool_calls", None) or []:
                            name, args = call["name"], call.get("args", {})
                            if name == "write_todos":
                                continue  # shown as the todo list instead
                            if name == "task":
                                target = args.get("subagent_type", "subagent")
                                pending_names.append(target)
                                call_names[call.get("id")] = target
                                yield {
                                    "kind": "delegate", "who": who, "sub": sub,
                                    "to": target,
                                    "text": " ".join(str(args.get("description", "")).split())[:160],
                                }
                            else:
                                yield {
                                    "kind": "tool_call", "who": who, "sub": sub,
                                    "tool": name, "text": _args(args),
                                }
                    elif msg.type == "tool":
                        name = getattr(msg, "name", "") or ""
                        if name == "write_todos":
                            continue
                        if name == "task":
                            yield {
                                "kind": "subagent_done", "who": who, "sub": sub,
                                "from": call_names.get(getattr(msg, "tool_call_id", None), "subagent"),
                                "text": _text(msg),
                            }
                        else:
                            yield {
                                "kind": "tool_result", "who": who, "sub": sub,
                                "tool": name, "text": _text(msg, 120),
                            }


def current_result(agent, config) -> dict:
    """The thread's state after a streamed run, shaped like an invoke() result.

    Adds "__interrupt__" when the run is paused (e.g. waiting for a booking
    approval), so agent.pending_booking() works the same as before.
    """
    snapshot = agent.get_state(config)
    result = dict(snapshot.values)
    if snapshot.interrupts:
        result["__interrupt__"] = list(snapshot.interrupts)
    return result
