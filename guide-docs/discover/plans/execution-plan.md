# Module 3a: Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
**What changes:** Add the `get_my_expense_claims` tool function at the end of the file (after the comment "# Module 3a: add the get_my_expense_claims tool below this line").

**Current state:** The file has the MCP server setup, logger, the `asker_id_from()` helper, and the `search_handbook` tool. A comment marks where the new tool goes.

**Changes needed:**
- Define an empty Pydantic model for input validation (no fields)
- Define the `get_my_expense_claims` function with `@mcp.tool()` decorator
- Read asker_id from ctx.request_context.meta
- Raise error if asker_id is None
- Read and parse data/expense_claims.csv
- Filter claims by employee_id == asker_id
- Sort by expense_date descending
- Format amounts as floats with 2 decimal places
- Return JSON string of claims

**Lines affected:** Approximately 10-15 new lines after line 60.

## Tests to Write

No new test files are planned. The existing `tests/test_module3a.py` is locked and contains all necessary tests:
- `test_the_tool_exists` - verifies tool is registered
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012 claims sorted correctly
- `test_each_claim_has_the_described_fields` - all 8 fields present
- `test_the_tool_takes_no_inputs` - inputSchema has no properties
- `test_a_call_with_no_asker_is_refused` - error when asker_id is None
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

If we want additional tests (like testing CSV parsing edge cases), we would create `tests/test_module3a_extra.py`, but this is not required.

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module3a.py` - all tests must pass
2. Run `uv run tools_check.py --as E017` - must list only EXP-0033
3. Run `uv run tools_check.py --as E012` - must list only E012's claims (EXP-0031, EXP-0027)
4. Run `uv run check.py` - all checks must pass

## What We Will NOT Do

- **Not changing given files:** `mcp_runtime.py`, `tests/test_module3a.py`, CSV files, `handler.py`, and other modules remain untouched
- **Not modifying mcp version:** Keep at 1.30.0 as pinned
- **Not adding authentication:** The desk (mcp_runtime.py) handles setting asker_id in meta; we just read it
- **Not validating employee exists:** An unknown employee simply gets an empty list (they have no claims)
- **Not caching CSV data:** Read the CSV each time (simple and correct for this module's scope)
- **Not adding features beyond requirements:** No claim filtering by status, date range, or category - just return all of the employee's claims

## Order of Work

This is one unit of work (one tool function), implemented in one sequence:

1. **Define empty Pydantic model** - establishes zero-input requirement
2. **Define tool function skeleton** - decorator, signature, docstring
3. **Implement asker_id extraction and validation** - security check
4. **Implement CSV reading and parsing** - data access
5. **Implement filtering and sorting** - business logic
6. **Implement amount formatting** - format as float with 2 decimal places
7. **Implement JSON serialization** - return format
8. **Run tests** - verify all locked tests pass
9. **Run tools_check commands** - verify real data access works
10. **Run check.py** - verify system integration

