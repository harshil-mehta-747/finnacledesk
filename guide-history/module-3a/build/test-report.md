# Module 3a: Test Report

## Unit Tests (tests/test_module3a.py)

**Command:** `uv run pytest tests/test_module3a.py`

**Result:** ✓ All tests passed

**Output:**
```
.......                                                                  [100%]
7 passed, 1 warning in 13.13s
```

**Analysis:**
- 7 tests passed (all locked tests work correctly)
- All test expectations met:
  - `test_the_tool_exists` ✓ - tool is registered in MCP server
  - `test_an_employee_sees_only_their_own_claims` ✓ - E017 sees only EXP-0033
  - `test_claims_come_newest_first` ✓ - E012 claims sorted correctly
  - `test_each_claim_has_the_described_fields` ✓ - all 8 fields present
  - `test_the_tool_takes_no_inputs` ✓ - inputSchema has no properties
  - `test_a_call_with_no_asker_is_refused` ✓ - error when asker_id is None
  - `test_an_unknown_employee_gets_no_claims` ✓ - E999 gets empty list

## Tools Check 1: E017's claims (tools_check.py)

**Command:** `uv run tools_check.py --as E017`

**Result:** ✓ Success - lists only EXP-0033

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200.0,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Analysis:**
- E017 sees exactly 1 claim: EXP-0033
- No other employee's claims visible
- All fields present and correctly formatted
- Amount is float: 4200.0
- Dates in YYYY-MM-DD format

## Tools Check 2: E012's claims (tools_check.py)

**Command:** `uv run tools_check.py --as E012`

**Result:** ✓ Success - lists only E012's claims, newest first

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840.0,
    ...
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420.0,
    ...
  }
]
```

**Analysis:**
- E012 sees exactly 2 claims: EXP-0031 and EXP-0027
- Sorted newest first: EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20)
- All employee_id fields are "E012" - no other employee's data
- Amounts formatted as floats: 1840.0, 420.0

## System Checks (check.py)

**Command:** `uv run check.py`

**Result:** ✓ All 8 checks passed

**Output:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Individual checks:**
1. ✓ PASS: All .env settings have values
2. ✓ PASS: GET / returns the chat page
3. ✓ PASS: GET /api/employees returns staff list
4. ✓ PASS: POST /api/chat returns reply, steps, usage
5. ✓ PASS: Gemini answers test question
6. ✓ PASS: LangSmith tracing is configured
7. ✓ PASS: handle() returns a reply
8. ✓ PASS: Handbook index exists

## Summary

All verification steps completed successfully:
- ✓ Unit tests pass (7/7)
- ✓ E017 sees only EXP-0033
- ✓ E012 sees only their 2 claims, newest first
- ✓ System checks pass (8/8)

The tool correctly implements the security boundary: each employee sees only their own expense claims. The asker_id comes from the system (ctx.request_context.meta), never from the model's arguments, preventing unauthorized access to other employees' financial data.

## How the Tool Works (Explanation for Learning)

**What is an MCP tool?**
MCP (Model Context Protocol) lets the AI model call tools to get real data. The model sees:
- The tool's name: `get_my_expense_claims`
- The tool's description (docstring): what it returns and in what format
- The tool's inputs: in this case, **none** - the model can't provide arguments

**Why zero inputs?**
This is the security design. If the tool had an `employee_id` parameter, the model could write any ID in the tool call based on what the user asks. By giving the model zero parameters to fill, we force it to call the tool with no arguments. The tool then reads who is asking from the system's authentication context (ctx.request_context.meta.asker_id), which the model never sees or controls.

**The data flow:**
1. User asks: "What are my expense claims?"
2. Model decides to call `get_my_expense_claims` (Module 3b will add this logic)
3. Model writes tool arguments: `{}` (empty - no choice!)
4. System adds `asker_id: "E012"` to request metadata
5. Tool reads asker_id from metadata
6. Tool filters CSV to only that employee's rows
7. Tool returns JSON list of claims
8. Model sees the results and answers the user

This pattern - system-controlled identity, zero model-provided inputs - is how financial tools prevent data leakage.

