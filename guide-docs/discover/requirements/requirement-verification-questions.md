# Module 3a: Requirement Verification Questions

## Question 1: What should the tool do if the asker_id is None?
If `getattr(ctx.request_context.meta, "asker_id", None)` returns None, what should happen?

**Options:**
A. Return an empty list (no claims) ✓ **[Recommended]**  
B. Raise an error that says the asker is missing  
C. Log a warning and return an empty list  
D. Other (please describe)

**Why B:** The rules say "If there is no asker, raise an error that says so." This prevents the tool from being called without authentication context. The test `test_a_call_with_no_asker_is_refused` expects `result.isError` to be True with "asker" in the error message.

[Answer]: B

---

## Question 2: How should the tool handle an unknown employee ID?
If the asker_id doesn't match any claims in the CSV (like "E999"), what should the tool return?

**Options:**
A. Return an empty list `[]` ✓ **[Recommended]**  
B. Raise an error saying "employee not found"  
C. Check if the employee exists in employees.csv first, then raise an error if not  
D. Other (please describe)

**Why A:** The test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`. An employee with no claims is valid (they just haven't submitted any yet).

[Answer]: A

---

## Question 3: What date format should expense_date use in the returned JSON?
The CSV has dates like "2026-12-07". What format should the tool return?

**Options:**
A. Keep as string in YYYY-MM-DD format (e.g., "2026-12-07") ✓ **[Recommended]**  
B. Convert to ISO 8601 with time (e.g., "2026-12-07T00:00:00Z")  
C. Convert to epoch timestamp  
D. Other (please describe)

**Why A:** The rules say "dates as YYYY-MM-DD" and the test checks `claim["expense_date"] == "2026-12-07"`. This is the format in the CSV, so we pass it through.

[Answer]: A

---

## Question 4: Should amounts be returned as numbers or strings?
The CSV has amounts like "1840" (rupees). What type should the tool return?

**Options:**
A. Number (int or float, e.g., 1840) ✓ **[Recommended]**  
B. String with the original value (e.g., "1840")  
C. Number with two decimal places (e.g., 1840.00)  
D. Other (please describe)

**Why A:** The description says "amounts in rupees" and amounts are naturally numbers for calculations. The CSV values are integers, so we return them as int (or float if the CSV has decimals).

[Answer]: C

---

## Question 5: What fields should each claim include?
The CSV has: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should we return all of them?

**Options:**
A. Return all fields from the CSV ✓ **[Recommended]**  
B. Return only the fields the test checks (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on)  
C. Return a subset excluding internal fields like decided_by  
D. Other (please describe)

**Why A:** The test checks for 8 specific fields but doesn't prohibit others. Including all fields is safest and gives the model maximum context. The test `test_each_claim_has_the_described_fields` checks the 8 fields exist, not that only 8 exist.

[Answer]: A

---

## Question 6: How should "newest first" be determined?
The test expects claims sorted newest first. Which date field determines this?

**Options:**
A. Sort by expense_date descending ✓ **[Recommended]**  
B. Sort by submitted_on descending  
C. Sort by claim_id descending (assuming higher IDs are newer)  
D. Other (please describe)

**Why A:** The module prompt says "newest first" referring to expense claims. The natural interpretation is the date of the expense itself (expense_date), not when it was submitted. The test for E012 expects ["EXP-0031", "EXP-0027"], where EXP-0031 has expense_date 2026-12-02 and EXP-0027 has 2026-11-20, confirming expense_date descending.

[Answer]: A

---

## Assumptions

1. **CSV format:** I assume the CSV files are well-formed with headers matching the first line, and all required fields are present in every row.

2. **Empty Pydantic model:** I assume an empty Pydantic model (class with no fields) is the correct way to enforce zero inputs. This makes the tool's inputSchema have no properties.

3. **JSON serialization:** I assume using `json.dumps()` with `ensure_ascii=False` (like search_handbook) is correct for returning non-ASCII characters (like ₹).

4. **CSV location:** I assume the CSV is at `data/expense_claims.csv` relative to the project root, accessible from the MCP server process.

5. **Error format:** I assume raising a Python exception in the tool function causes the MCP framework to return `result.isError = True` with the exception message in `result.content[0].text`.

6. **No header validation:** I assume we don't need to validate the CSV headers - we trust the given file structure.

7. **Logger usage:** I assume using the existing `logger` instance (already imported) is correct for stderr logging, not creating a new one.

