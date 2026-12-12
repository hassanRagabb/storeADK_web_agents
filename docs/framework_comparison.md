# Lab 2c — ADK team vs LangGraph / LangChain

Team: ____  ·  We ran: LangGraph / LangChain (circle one)  ·  Model: groq/openai/gpt-oss-20b

## Routing results on the same 8 messages

| | ADK coordinator (`run_routing.py`) | Other framework |
| --- | --- | --- |
| Routed correctly (of 8) | 8 / 8 |  8 / 8 |
| Messages it got wrong | none | none |
| Model calls per message (roughly) |1 to route; ~3–4 with the specialist answering |  1 to route (structured output); ~3–4 with the specialist; complaints +1 for the plan node |

## Five lines

1. **How routing is defined:** ADK: the coordinator's model calls `transfer_to_agent` after reading each specialist's description, so routing lives in prompts and descriptions. LangGraph: a `route` node asks the model for a structured decision, and a conditional edge we write in code (`add_conditional_edges`) sends it to `orders`, `returns` or `plan_complaint`.
2. **Where state lives:**  ADK: the session (events plus `session.state`, e.g. `plan` and `current_order`), managed by the Runner and session service. LangGraph: an explicit typed `SupportState` (messages, route, plan) that every node reads and returns, saved per thread by the checkpointer (`InMemorySaver`).
3. **How approval works:** ADK: `FunctionTool(..., require_confirmation=True)` makes the agent emit `adk_request_confirmation`, and the tool runs only when the user answers `{"confirmed": true}`. LangGraph: the write tools call `interrupt()`, the graph pauses with its state checkpointed, and we resume with `Command(resume="approve"/"reject")`.
4. **How we debugged it:** ADK: `adk web` shows every event, which agent spoke (`author`), each transfer and tool call, and the session state; `run_routing.py` scores routing. LangGraph: we printed the state after each node and each `__interrupt__` payload; because the graph is explicit, a wrong route is easy to pin on the route node or the edge.
5. **Which we'd pick for Dukkan, and why:** ADK — it routes by meaning across English, Arabic, Egyptian and Franco from good descriptions, with less code, and confirmation for write tools is built in. LangGraph is the better choice once we need strict, auditable control over every step and branch.
