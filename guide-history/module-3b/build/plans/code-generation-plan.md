# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define regex pattern `r'\b[Ee]\d{3}\b'` to match staff IDs (word boundary, E or e, exactly 3 digits)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Compare each found ID with the asker's ID (case-insensitive using `.upper()`)
- [x] If any ID differs from the asker's ID, return a dict with:
  - `"title": "Access denied"`
  - `"reason": "You can only view your own expense claims and information."`
- [x] Otherwise return `None`

## Step 2: Import dependencies in agent.py
- [x] Import from langgraph: `from langgraph.graph import StateGraph, END`
- [x] Import typing: `from typing import TypedDict`
- [x] Import time module for tracking tool call duration
- [x] Import from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Keep the existing import from google.genai: `types`
- [x] Keep the existing import from mcp: `ClientSession`

## Step 3: Define the state structure in agent.py
- [x] Create a `State` class using `TypedDict` with these fields:
  - `session: ClientSession` — the MCP session (passed through, not modified)
  - `asker_id: str` — who is asking (passed through)
  - `tools: list[dict]` — MCP tools list (fetched once at start)
  - `conversation: list[types.Content]` — Gemini's conversation history
  - `ai_calls: int` — counter for model calls
  - `input_tokens: int` — sum of input tokens
  - `output_tokens: int` — sum of output tokens
  - `total_tokens: int` — sum of total tokens
  - `steps: list[dict]` — "What I did" entries in order
  - `tool_results: list[dict]` — list of {"name": str, "data": any}

## Step 4: Implement model_step function in agent.py
- [x] Define `async def model_step(state: State) -> State`
- [x] Increment `state["ai_calls"]` by 1
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the returned `content` to `state["conversation"]`
- [x] Add the AI call's tokens to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Return the updated state

## Step 5: Implement tool_step function in agent.py
- [x] Define `async def tool_step(state: State) -> State`
- [x] Get the last message from conversation (the model's most recent reply with tool calls)
- [x] Extract tool calls from that message's parts
- [x] For each tool call:
  - [x] Record start time
  - [x] Try to call the tool using `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [x] Catch any exception and store it as the result
  - [x] Calculate duration
  - [x] Append to `state["steps"]` using `tool_step(call.name, result, duration)`
  - [x] If not an exception, append to `state["tool_results"]` as `{"name": call.name, "data": result}`
  - [x] Store tuple of (call, result_or_exception) for tool_reply
- [x] Create tool reply message using `tool_reply(calls_and_results)`
- [x] Append tool reply to `state["conversation"]`
- [x] Return the updated state

## Step 6: Implement routing edge function in agent.py
- [x] Define `def should_continue(state: State) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS` — if yes, return END
- [x] Get the last message from conversation
- [x] Check if it has any tool calls (look for parts with function_call)
- [x] If tool calls exist, return `"tools"` (the name of the tool step node)
- [x] Otherwise return END

## Step 7: Build and run the StateGraph in agent.answer()
- [x] Fetch tools using `tools = await list_tools(session)`
- [x] Create initial state dict with:
  - [x] session, asker_id, tools
  - [x] conversation starting with user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] All counters at 0, empty lists for steps and tool_results
- [x] Create `StateGraph(State)`
- [x] Add "model" node with model_step function
- [x] Add "tools" node with tool_step function
- [x] Set entry point to "model"
- [x] Add conditional edge from "model" using should_continue
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph: `graph = builder.compile()`
- [x] Invoke the graph: `final_state = await graph.ainvoke(initial_state)`
- [x] Extract reply text from the last model message in conversation (empty string if no text)
- [x] Return dict with reply, steps, ai_calls, tokens, and tool_results from final_state

## Step 8: Test with pytest
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass

## Step 9: Test with ask.py commands
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify it's refused with no AI or tool steps

## Step 10: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass
