# Module 3b Execution Plan

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex pattern `[Ee]\d{3}` to find all staff IDs in the message text
- Extract all matches and check if any ID differs from the asker's ID (case-insensitive comparison)
- If another employee's ID is found, return `{"title": "...", "reason": "..."}` explaining the refusal
- Otherwise return `None` to allow the message through

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import model_tools functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define state using TypedDict or dataclass with: conversation, ai_calls, input_tokens, output_tokens, total_tokens, steps, tool_results
- Create `model_step(state)` node: calls the AI model, updates conversation and counters
- Create `tool_step(state)` node: calls each requested tool, updates conversation with results
- Create `should_continue(state)` edge: returns "tools" if model requested tools and ai_calls < MAX_AI_CALLS, else END
- Build the StateGraph, compile it, and invoke it
- Return the final state as a dict with reply extracted from the last model response

## Tests to Write

No new test files needed. All tests are in the locked `tests/test_module3b.py`.

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3b.py` — all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI/tool steps
5. `uv run check.py` — all checks must pass

## What We Will Not Do

- **Conversation memory**: The agent processes one message at a time with no history from earlier messages (that's in the full build)
- **Questions back to the user**: The agent answers immediately; it doesn't ask clarifying questions
- **YAML allow-list**: No configuration file for which tools to allow; all MCP tools are available
- **Custom error messages per tool**: Tool errors are passed to the model as-is; we don't customize them
- **Retry logic for failed tools**: A failed tool call is an error sent to the model; we don't retry
- **Logging beyond what's already in model_tools.py**: The existing tracing is sufficient
