"""
TripMate — small Streamlit chat UI
==================================

    streamlit run app.py

Type a prompt, get TripMate's answer. Each reply also shows the tool calls
the agent made and its todo list.

Memory: the agent has a checkpointer, so it remembers the chat by thread_id.
We only send the new message; "New chat" starts a new thread_id.
Long-term facts saved under /memories/ are kept across chats (until restart).

Human-in-the-loop: when the agent calls book_hotel, the run pauses. The pending
booking is shown with Approve / Reject buttons; clicking one resumes the run.

Live steps ("Agent Theatre"): runs are streamed (streaming.py), so you watch the
plan, each subagent and each tool call appear as they happen, not a spinner.
"""

import uuid

import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from agent import build_agent, decision_command, pending_booking
from streaming import current_result, stream_steps


@st.cache_resource
def get_agent():
    # Built once and kept across Streamlit reruns, so saved chats and memories survive.
    # InMemorySaver = per-chat history; InMemoryStore = /memories/ shared by all chats.
    return build_agent(checkpointer=InMemorySaver(), store=InMemoryStore())


agent = get_agent()

st.set_page_config(page_title="TripMate", page_icon="🧳")
st.title("🧳 TripMate")
st.caption("Weekend-trip planner — a deep agent with real weather and place search.")

if "messages" not in st.session_state:
    st.session_state.messages = []  # only for showing the chat on screen
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "pending" not in st.session_state:
    st.session_state.pending = []  # bookings waiting for Approve / Reject

if st.sidebar.button("New chat"):
    st.session_state.messages = []
    st.session_state.pending = []
    st.session_state.thread_id = str(uuid.uuid4())  # fresh memory
    st.rerun()

st.sidebar.caption(f"Thread: `{st.session_state.thread_id[:8]}`")
config = {"configurable": {"thread_id": st.session_state.thread_id}}


def show_result(result):
    """Show the answer (or the paused booking) plus tool calls and todos for this turn."""
    msgs = result["messages"]
    pending = pending_booking(result)
    st.session_state.pending = pending

    if pending:
        st.info("Waiting for your approval before booking — see below.")
    else:
        answer = msgs[-1].content
        st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

    # What happened behind the scenes — this turn only.
    # result["messages"] holds the whole thread, so start after the last user message.
    last_user = max(i for i, m in enumerate(msgs) if m.type == "human")
    tool_calls = [
        call
        for m in msgs[last_user + 1 :]
        for call in (getattr(m, "tool_calls", None) or [])
    ]
    with st.expander(f"Tool calls ({len(tool_calls)})"):
        for call in tool_calls:
            st.code(f"{call['name']}({call['args']})", language="python")

    todos = result.get("todos", [])
    if todos:
        with st.expander("Todo list"):
            for todo in todos:
                st.write(f"{TODO_ICONS.get(todo['status'], '•')} {todo['content']}")


TODO_ICONS = {"completed": "✅", "in_progress": "🔄", "pending": "⏳"}


def render_todos(box, todos):
    """Redraw the plan in place each time the agent updates it."""
    lines = [f"{TODO_ICONS.get(t['status'], '•')} {t['content']}" for t in todos]
    box.markdown("**📋 Plan**\n\n" + "\n\n".join(lines))


def render_event(ev):
    """One line per step. Subagent steps are indented under their name."""
    indent = "&nbsp;&nbsp;&nbsp;&nbsp;↳ " if ev["sub"] else ""
    kind = ev["kind"]
    if kind == "delegate":
        st.markdown(f"🧭 **{ev['who']}** asks **{ev['to']}**: _{ev['text']}_")
    elif kind == "tool_call":
        st.markdown(f"{indent}🔧 **{ev['who']}** calls `{ev['tool']}({ev['text']})`")
    elif kind == "tool_result":
        st.markdown(f"{indent}📥 `{ev['tool']}` returned: {ev['text']}")
    elif kind == "subagent_done":
        st.markdown(f"✅ **{ev['from']}** reported back: _{ev['text']}_")
    elif kind == "paused":
        st.markdown("⏸️ **Paused**: waiting for your approval")


def run_live(payload):
    """Stream the run step by step into a status panel, then return the result.

    payload: {"messages": [...]} for a new message, or a resume Command.
    """
    with st.status("TripMate is working… (rate-limited, can take a minute)", expanded=True) as status:
        todo_box = st.empty()
        try:
            for ev in stream_steps(agent, payload, config):
                if ev["kind"] == "todos":
                    render_todos(todo_box, ev["todos"])
                else:
                    render_event(ev)
        except Exception as e:  # bad API key, network, rate limit, ...
            status.update(label="Agent failed", state="error", expanded=True)
            st.error(f"Agent failed: {e}")
            st.stop()
        result = current_result(agent, config)
        done_label = "Paused: needs your approval" if pending_booking(result) else "Done: see the steps"
        status.update(label=done_label, state="complete", expanded=False)
    return result


# Show the conversation so far.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Human-in-the-loop: a booking is paused, waiting for the user's decision.
if st.session_state.pending:
    with st.chat_message("assistant"):
        st.markdown("**🏨 Booking needs your approval**")
        for req in st.session_state.pending:
            st.markdown(f"- {req.get('description') or req['args']}")
        reason = st.text_input("Reason if rejecting (optional)", key="reject_reason")
        approve_col, reject_col = st.columns(2)
        approve = approve_col.button("✅ Approve", type="primary", use_container_width=True)
        reject = reject_col.button("❌ Reject", use_container_width=True)

    if approve or reject:
        n = len(st.session_state.pending)
        label = "✅ Approved booking" if approve else f"❌ Rejected booking{': ' + reason if reason else ''}"
        st.session_state.messages.append({"role": "user", "content": label})
        st.session_state.pending = []
        with st.chat_message("assistant"):
            result = run_live(decision_command(approve, n_actions=n, reason=reason))
            show_result(result)
        st.rerun()

prompt = st.chat_input(
    "e.g. Plan a 2-day trip from Pune to Mahabaleshwar, budget ₹8,000",
    disabled=bool(st.session_state.pending),  # decide on the booking first
)
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # Send only the new message; the checkpointer remembers earlier turns.
        result = run_live({"messages": [{"role": "user", "content": prompt}]})
        show_result(result)
    if st.session_state.pending:
        st.rerun()  # redraw so the Approve / Reject buttons appear
