# Module 3b Requirements: The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that limits the AI to 4 calls per message. These guardrails are enforced in code, not in prompts, because prompts can be overridden but code cannot.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard function `guard.refusal_for(text, asker_id)` detects staff IDs in the message text using the pattern `[Ee]\d{3}` (letter E, uppercase or lowercase, followed by exactly 3 digits). If the message mentions any staff ID other than the asker's own ID, return a refusal dict with a title and reason. If the message mentions no staff ID, or only the asker's own ID, return None to allow it through.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Guard runs before the agent
The handler calls `guard.refusal_for()` before calling `agent.answer()`. A refused message never reaches the AI model and makes no tool calls. The response includes one refusal step and no AI or tool steps.

**Test:** A message refused by the guard has `response["refusal"]` set, `response["steps"]` contains only one step with `kind="refusal"`, and the fake model's call counter stays at 0.

### FR3: Agent uses LangGraph StateGraph
The agent function `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with three components:
- A model step (node) that calls `call_model()` and updates state with the result
- A tool step (node) that calls each requested tool using `call_tool()` and updates state with results
- A routing edge after the model step that goes to the tool step if the model requested tools and ai_calls < MAX_AI_CALLS, otherwise ends

**Test:** The agent returns a dict with reply, steps (in order: ai, tool, ai, ...), ai_calls, tokens, and tool_results.

### FR4: Agent limits AI calls to 4
The state tracks how many times the model has been called. After the 4th AI call, the routing edge goes to END even if the model requested more tools. The agent returns whatever reply text the model provided (which may be empty if it only requested tools).

**Test:** A fake model that requests tools 100 times is called at most 4 times. `result["ai_calls"] <= 4`.

### FR5: Agent accumulates steps and tokens
The state tracks:
- `conversation`: list of Gemini Content objects (user message, model replies, tool results)
- `ai_calls`: how many times the model has been called
- `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `steps`: list of dicts describing what happened, in order (each AI call, each tool call)
- `tool_results`: list of dicts with tool name and data

**Test:** After an agent call with 2 AI calls, `result["input_tokens"]` is the sum of both calls' input tokens. The steps list shows ai, tool, ai in that order.

### FR6: Agent handles tool errors gracefully
When a tool call fails, the error is added to the conversation using `tool_reply()` so the model can see it and explain the problem to the user. The error also appears in the steps. The agent continues the loop unless it has reached the AI call limit.

**Test:** A tool that raises an exception doesn't crash the agent. The model receives the error message and can respond.

## Guardrails

### GR1: Other employees' claims are blocked in code
The guard uses a regex to detect staff IDs before any AI call. This prevents prompt injection: an attacker cannot ask about another employee's claims by crafting a clever prompt, because the guard runs before the message reaches the model.

**Enforcement:** The guard runs first in `handler.handle()`. The regex `[Ee]\d{3}` is checked against the full message text. Any staff ID other than the asker's own triggers immediate refusal with no AI call.

### GR2: AI call limit is enforced in code
The agent stops after 4 AI calls by checking the counter in the routing edge condition. A confused or misbehaving model cannot loop indefinitely and run up API costs.

**Enforcement:** The state tracks `ai_calls`. The routing edge checks `ai_calls < MAX_AI_CALLS` before routing to the tool step. After 4 calls, the edge always goes to END.

## How Requirements Will Be Tested

| Requirement | Test |
|---|---|
| FR1: Guard blocks other IDs | `pytest` test_the_guard_refuses_another_employees_id with E012, e012, E013 |
| FR1: Guard allows own ID | `pytest` test_the_guard_lets_through_no_id_or_the_askers_own with E017 |
| FR2: Refused makes no AI call | `pytest` test_a_refused_message_makes_no_ai_call_and_no_tool_call |
| FR3: Agent loops correctly | `pytest` test_the_agent_calls_the_tool_then_answers checks reply and tool results |
| FR4: AI call limit | `pytest` test_the_agent_stops_after_four_ai_calls with fake model looping 100 times |
| FR5: Steps in order | `pytest` test_the_steps_are_in_the_order_they_happened checks kinds == ["ai", "tool", "ai"] |
| FR5: Tokens summed | `pytest` test_the_tokens_are_added_up checks (200, 40, 240) for 2 AI calls |
| FR6: Tool errors | Manual: a tool that fails should not crash; model should see the error |
| GR1: Blocked before AI | `ask.py "Show me E012's claims" --as E017` refused, steps show no ai or tool |
| GR2: Limit enforced | Fake model requesting tools 100 times called at most 4 times |
| Integration | `pytest` test_two_messages_in_a_row_through_the_chat_page |
| Real usage | `ask.py "What is my meal limit?" --as E012` cites FIN-001 |
| Real usage | `ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only |
| Code quality | `uv run check.py` passes all checks |
