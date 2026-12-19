# Module 3b: Requirement Verification Questions

## 1. Staff ID detection scope
The guard checks for staff IDs in the message text. Should it detect:
- A. Only the exact format E012 or e012 (letter E + 3 digits)
- B. Any staff ID pattern mentioned in context (like "employee 012" or "staff member E12")
- C. Only the uppercase and lowercase variants of the exact E + 3-digit pattern
- D. Other (please describe)

**Recommended: A** — The tests show E012 and e012, which are uppercase E or lowercase e followed by exactly 3 digits. This is simple, predictable, and matches the test cases.

[Answer]: A

---

## 2. Multiple staff IDs in one message
If a message mentions multiple staff IDs, one of which is the asker's own:
- A. Refuse it (any mention of another employee's ID triggers refusal)
- B. Allow it (the asker's own ID being present makes it okay)
- C. Check if the asker's ID is the only one mentioned
- D. Other (please describe)

**Recommended: A** — The guardrail is meant to prevent asking about *other* employees' claims. If the message has both the asker's ID and another person's ID, it should be refused.

[Answer]: A

---

## 3. Agent loop termination
The agent stops after 4 AI calls. When that limit is reached:
- A. Return the last AI response text, even if it asked for tools but couldn't call them
- B. Return an empty reply with the steps showing what was attempted
- C. Return a generated message explaining the limit was reached
- D. Other (please describe)

**Recommended: A** — The test checks that `result["reply"]` exists but doesn't specify what happens at the limit. Returning the model's last text (which may be empty if it only requested tools) is simplest and matches test expectations.

[Answer]: A

---

## 4. LangGraph state structure
The agent's state should track:
- A. Only the conversation (list of Content objects) and let the agent recalculate everything else each step
- B. Conversation, plus counters for ai_calls and tokens, plus accumulated steps and tool_results
- C. Only what LangGraph requires; calculate the return dict at the end from the conversation
- D. Other (please describe)

**Recommended: B** — The agent must return ai_calls, tokens, steps, and tool_results. These accumulate over multiple steps, so tracking them in state is cleaner than recalculating from the conversation history each time.

[Answer]: B

---

## 5. Tool call error handling
When a tool call fails (raises an exception):
- A. Add the error to the conversation for the model to see, continue the loop
- B. Stop immediately and raise the error
- C. Add the error to steps but don't send it to the model, stop the loop
- D. Other (please describe)

**Recommended: A** — The model_tools.py provides tool_reply() which accepts (call, result_or_error) tuples and formats errors for Gemini. The agent should handle errors gracefully and let the model see them so it can explain the issue to the user.

[Answer]: A (but it should the return the reason it failed along with the last ans it got)

---

## 6. Edge routing condition
The routing edge after the model step should go to the tool step if:
- A. The model requested tools AND ai_calls < MAX_AI_CALLS
- B. The model requested tools (don't check the limit in the edge; the model step will handle it)
- C. The model requested tools AND ai_calls < MAX_AI_CALLS, otherwise go to END
- D. Other (please describe)

**Recommended: C** — The edge chooses the next node. It should check both conditions: whether tools were requested and whether we're under the limit. If either is false, end the graph.

[Answer]: C

---

## Assumptions

1. **Staff ID pattern**: I assume the pattern is exactly `[Ee]\d{3}` (letter E, uppercase or lowercase, followed by exactly 3 digits), based on the test examples E012, e012, E013, E017, e017.

2. **Guard placement**: The guard runs before the agent (handler.py already does this), so a refused message never creates an MCP session or calls the model.

3. **State changes**: LangGraph requires state changes to happen in nodes (steps), not in edges. The edge is a pure function that only decides routing.

4. **Return format**: The agent returns a dict matching what handler.py expects: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results.

5. **Tool list**: The agent calls `list_tools(session)` once at the start and uses that list for all AI calls in one message.

6. **Conversation start**: The conversation starts with one user message containing the question text. No system message or history is prepended in this module.
