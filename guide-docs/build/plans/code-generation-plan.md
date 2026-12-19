# Module 3a: Code Generation Plan

## Overview
Add the `get_my_expense_claims` tool to the MCP server in `finnacle_mcp_server/server.py`. This tool returns an employee's expense claims with strict security: identity comes from the system, never from the model.

## Implementation Steps

### Step 1: Define the empty input model
- [x] Create a Pydantic class `GetMyExpenseClaimsInput` that inherits from `BaseModel`
- [x] Leave the class body empty (no fields) - use `pass` or a docstring
- [x] This enforces that the tool accepts no arguments

**Why empty:** The model writes tool arguments. By giving it no parameters to fill, we prevent it from naming an employee ID. The asker comes from the system only.

### Step 2: Define the tool function with decorator and signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] The only parameter is `ctx` (the Context object) - no other inputs
- [x] Return type is `str` (JSON string)

**Why this signature:** FastMCP requires `ctx: Context` to access request metadata. The return type `str` matches how search_handbook returns JSON.

### Step 3: Write the tool's docstring for the AI model
- [x] Write a clear docstring describing what the tool does
- [x] State it returns the authenticated employee's expense claims
- [x] State it takes no input (the model must not provide arguments)
- [x] List each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (number in rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State claims are sorted newest first by expense_date

**Why detailed:** The model uses this description to decide when to call the tool and how to interpret results. Clear field descriptions prevent confusion.

### Step 4: Extract and validate asker_id
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] Check `if asker_id is None:`
- [x] If None, raise `ValueError("No asker identified - authentication required")`
- [x] The error message must include "asker" for the test

**Why ValueError:** A Python exception in a tool function causes the MCP framework to return isError=True with the message in the result.

### Step 5: Log the tool call
- [x] Use `logger.info("get_my_expense_claims called by %s", asker_id)` to log to stderr
- [x] This helps debugging without breaking stdout communication

**Why log:** The MCP server runs as a separate process. Logs help trace which employee's claims were accessed.

### Step 6: Read and parse the CSV file
- [x] Import `csv` module at the top of the file
- [x] Import `Path` from `pathlib` (may already be imported)
- [x] Open `data/expense_claims.csv` relative to the project folder
- [x] Use `csv.DictReader` to parse the CSV into dicts
- [x] Store all rows in a list

**Why DictReader:** It automatically maps CSV columns to dict keys, making the code clearer than index-based access.

### Step 7: Filter claims for the asker
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`
- [x] Store the filtered claims in a list

**Why filter:** This is the security boundary - each employee sees only their own claims.

### Step 8: Sort claims newest first
- [x] Sort the filtered claims by `expense_date` in descending order
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why expense_date descending:** The test expects EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### Step 9: Format amounts as floats
- [x] For each claim, convert the amount field to float with 2 decimal places
- [x] Use `claim["amount"] = float(claim["amount"])` or format as string with 2 decimals

**Why format:** The student chose option C for amounts: format with two decimal places (e.g., 1840.00).

### Step 10: Return JSON
- [x] Use `return json.dumps(claims, ensure_ascii=False)` to serialize the list
- [x] This matches the pattern from search_handbook

**Why ensure_ascii=False:** Allows non-ASCII characters like ₹ to pass through without escaping.

## Code Structure

```python
class GetMyExpenseClaimsInput(BaseModel):
    """Input model for get_my_expense_claims - accepts no fields."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the authenticated employee's expense claims.
    
    Returns a JSON list of the employee's expense claims, sorted newest first by expense_date.
    Takes no input - returns claims for the authenticated employee only.
    
    Each claim includes:
    - claim_id: claim identifier (e.g., "EXP-0031")
    - employee_id: who submitted it (e.g., "E012")
    - expense_date: when the expense occurred (YYYY-MM-DD format, e.g., "2026-12-02")
    - vendor: where the expense was made (e.g., "Cafe Aroma")
    - category: expense type (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: cost in rupees as a number (e.g., 1840.00)
    - status: approval status (e.g., "approved", "pending")
    - decided_by: who/what approved it (e.g., "AUTO-001", empty if pending)
    - submitted_on: when submitted (YYYY-MM-DD format)
    """
    # Read who is asking from the system (never from the model)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("No asker identified - authentication required")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read claims from CSV
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Filter to this employee's claims only
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Sort newest first by expense_date
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Format amounts as floats
    for claim in my_claims:
        claim["amount"] = float(claim["amount"])
    
    # Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
```

## Checklist Verification

After implementation, verify:
- ✓ Asker read with `getattr(ctx.request_context.meta, "asker_id", None)`
- ✓ Empty Pydantic model (no fields)
- ✓ Docstring describes return format, fields, and "no input"
- ✓ Logs to stderr only (using logger)
- ✓ mcp stays at 1.30.0

