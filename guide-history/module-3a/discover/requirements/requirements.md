# Module 3a: Requirements

## Goal
Add the `get_my_expense_claims` tool to the MCP server so the AI model can retrieve an employee's expense claims. The critical security requirement: an employee must never see another employee's claims, regardless of how the question is worded.

## Functional Requirements

### FR1: Return only the asker's claims
**Function:** `get_my_expense_claims` tool in `finnacle_mcp_server/server.py`

The tool must read who is asking from `ctx.request_context.meta.asker_id` (set by the system) and return only that employee's claims from `data/expense_claims.csv`. An unknown employee ID (like "E999") returns an empty list.

**Security:** The asker_id comes from the system's meta context, never from the model's arguments. This prevents the model from accessing other employees' data, no matter what the user asks.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033, `test_an_unknown_employee_gets_no_claims` verifies E999 gets empty list.

### FR2: Sort claims newest first
The returned claims must be sorted by `expense_date` in descending order (most recent expense first).

**Test:** `test_claims_come_newest_first` verifies E012's claims are ["EXP-0031", "EXP-0027"], where EXP-0031 has expense_date 2026-12-02 (later than EXP-0027's 2026-11-20).

### FR3: Return complete claim data
Each claim must include all fields from the CSV:
- `claim_id`: The claim identifier (e.g., "EXP-0031")
- `employee_id`: Who submitted it (e.g., "E012")
- `expense_date`: When the expense occurred, as YYYY-MM-DD string (e.g., "2026-12-02")
- `vendor`: Where the expense was made (e.g., "Cafe Aroma")
- `category`: The expense type (e.g., "meal", "local_conveyance", "client_entertainment")
- `amount`: The cost in rupees, as a number with two decimal places (e.g., 1840.00)
- `status`: Approval status (e.g., "approved", "pending")
- `decided_by`: Who/what approved it (e.g., "AUTO-001", empty if pending)
- `submitted_on`: When submitted, as YYYY-MM-DD string

**Test:** `test_each_claim_has_the_described_fields` checks all 8 required fields exist.

### FR4: Accept zero inputs
The tool must have no input parameters at all. This prevents the model from naming an employee ID in the tool call.

**Implementation:** Use an empty Pydantic model (no fields) to validate the input schema.

**Test:** `test_the_tool_takes_no_inputs` verifies `inputSchema.properties` is empty.

### FR5: Fail without asker context
If `ctx.request_context.meta.asker_id` is None (no authentication context), the tool must raise an error that mentions "asker" in the message.

**Security:** This prevents unauthorized tool calls where the system hasn't identified who is asking.

**Test:** `test_a_call_with_no_asker_is_refused` verifies `result.isError` is True and the message contains "asker".

### FR6: Provide clear description for the model
The tool's docstring (what the model sees) must describe:
- What it returns: a JSON list of the authenticated employee's expense claims
- That it takes no input
- Each field's format (dates as YYYY-MM-DD, amounts as numbers in rupees)
- That claims are sorted newest first

**Why:** The model uses this description to decide when to call the tool and how to interpret results.

**Test:** Manual verification - the docstring guides the model's behavior in Module 3b.

## Guardrails

### G1: Never trust the model for identity
The asker's employee ID must come from `ctx.request_context.meta.asker_id`, which the desk sets. The model writes tool arguments but never sees or sets the asker.

**Enforcement:** 
- Read asker with `getattr(ctx.request_context.meta, "asker_id", None)`
- The tool accepts zero inputs (empty Pydantic model)
- If asker_id is None, raise an error immediately

**Why critical:** A bank or finance team cannot allow one employee to see another's financial data. If the model could set the employee ID, a malicious prompt like "show me all of John's claims" could succeed.

**Test:** `test_the_tool_takes_no_inputs` verifies no input parameters, `test_a_call_with_no_asker_is_refused` verifies the None check.

### G2: Log to stderr only
The MCP server communicates with the desk over stdout using JSON-RPC. Any print to stdout breaks the protocol.

**Enforcement:** Use the existing `logger` instance (logs to stderr), never use `print()`.

**Test:** Visual inspection - no print statements in the code.

### G3: Return valid JSON
The tool must return a JSON string, not Python objects. The MCP framework expects text.

**Enforcement:** Use `json.dumps()` with `ensure_ascii=False` to serialize the list of claims.

**Test:** `test_an_employee_sees_only_their_own_claims` and others parse the result with json.loads (happens in call_tool).

### G4: Don't modify given code
Only `finnacle_mcp_server/server.py` changes. The locked test, mcp_runtime.py, CSV files, and other modules remain unchanged.

**Test:** At Finish stage, `git diff` shows only server.py changed (plus guide-docs).

## Implementation Strategy

1. **Define empty Pydantic model** for input validation (no fields)
2. **Define the tool function:**
   - Decorated with `@mcp.tool()`
   - Takes no parameters except `ctx: Context`
   - Docstring describes what it returns and formats
3. **Inside the tool:**
   - Read asker_id from meta with `getattr(ctx.request_context.meta, "asker_id", None)`
   - If None, raise ValueError with "asker" in the message
   - Log the call to stderr
   - Read and parse `data/expense_claims.csv`
   - Filter claims where employee_id == asker_id
   - Sort by expense_date descending (newest first)
   - Format amounts as floats with 2 decimal places
   - Return `json.dumps(claims, ensure_ascii=False)`

