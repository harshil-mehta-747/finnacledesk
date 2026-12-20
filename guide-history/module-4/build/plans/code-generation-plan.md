# Module 4: Code Generation Plan

## Step 1: Parse the expense date
- [x] Extract `claim["expense_date"]` (a string in "YYYY-MM-DD" format)
- [x] Parse it with `date.fromisoformat(claim["expense_date"])` to get a date object
- [x] Store it in a variable `expense_date` for use in checks

## Step 2: Build the duplicate detection set
- [x] Create an empty set called `earlier_set`
- [x] For each claim in `earlier_claims`:
  - [x] Normalize the vendor: `normalized = " ".join(claim["vendor"].lower().split())`
  - [x] Parse the expense_date: `claim_date = date.fromisoformat(claim["expense_date"])`
  - [x] Add tuple `(normalized, claim_date)` to the set
- [x] This set is built once before checking, so each duplicate check is O(1)

## Step 3: Normalize the current claim's vendor
- [x] Extract `claim["vendor"]`
- [x] Normalize it: `normalized_vendor = " ".join(claim["vendor"].lower().split())`
- [x] This will be used for the duplicate check

## Step 4: Check FIN-001 meal limit
- [x] Extract `claim["grade"]` and `claim["amount"]`
- [x] Check if `claim["grade"]` is in `rules["meal_limit"]`
- [x] If yes, get the limit: `limit = rules["meal_limit"][claim["grade"]]`
- [x] Check if `claim["amount"] <= limit`
- [x] Record the check:
  ```python
  {
    "rule_id": "FIN-001",
    "name": "Meal limit",
    "checked": f"₹{claim['amount']:,.0f} against limit of ₹{limit:,.0f} for grade {claim['grade']}",
    "passed": claim["amount"] <= limit
  }
  ```
- [x] If grade not in limits, the check fails:
  ```python
  {
    "rule_id": "FIN-001",
    "name": "Meal limit",
    "checked": f"grade {claim['grade'] or '(empty)'} has no known limit",
    "passed": False
  }
  ```

## Step 5: Check FIN-003 deadline
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Get max age: `max_age = rules["max_age_days"]`
- [x] Check if `age_days <= max_age`
- [x] Record the check:
  ```python
  {
    "rule_id": "FIN-003",
    "name": "Deadline",
    "checked": f"{age_days} days old (limit: {max_age} days)",
    "passed": age_days <= max_age
  }
  ```

## Step 6: Check FIN-008 duplicate
- [x] Check if `(normalized_vendor, expense_date)` is in `earlier_set`
- [x] Record the check:
  ```python
  {
    "rule_id": "FIN-008",
    "name": "Duplicate",
    "checked": f"{claim['vendor']} on {claim['expense_date']}" + (" matches an earlier claim" if is_duplicate else " is not a duplicate"),
    "passed": not is_duplicate
  }
  ```

## Step 7: Store all checks in a list
- [x] Create a list `checks = []`
- [x] Append the FIN-001 check result
- [x] Append the FIN-003 check result
- [x] Append the FIN-008 check result
- [x] All three checks are always added, regardless of pass/fail

## Step 8: Determine the decision
- [x] Check the results in priority order:
  - [x] If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - [x] Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
  - [x] Else if FIN-001 failed (meal limit): `decision = "manager_review"`, `decided_by = ""`
  - [x] Else all passed: `decision = "approved"`, `decided_by = "AUTO-001"`

## Step 9: Return the result
- [x] Return a dict:
  ```python
  {
    "decision": decision,
    "decided_by": decided_by,
    "checks": checks
  }
  ```

## Step 10: Test with pytest
- [x] Run `uv run pytest tests/test_module4.py -v`
- [x] Verify all tests pass

## Step 11: Test with pytest (all modules)
- [x] Run `uv run pytest -v`
- [x] Verify all tests from earlier modules still pass

## Step 12: Test with ask.py (receipt filing)
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [x] Verify the receipt is read and shown for confirmation
- [x] Run `uv run ask.py "Yes, file it" --as E012`
- [x] Verify it's approved with AUTO-001

## Step 13: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass
