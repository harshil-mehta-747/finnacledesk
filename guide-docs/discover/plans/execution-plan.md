# Module 4 Execution Plan

## Files to Change

### 1. `claim_rules.py`
Fill in `decide_claim(claim, rules, earlier_claims, today)`:
- Parse the expense_date string to a date object using `date.fromisoformat()`
- Build a set of (normalized_vendor, expense_date) tuples from earlier_claims for duplicate detection
- Check FIN-001: meal limit by grade (amount <= limit for the grade, or fail if grade not in limits)
- Check FIN-003: deadline (age in days <= max_age_days)
- Check FIN-008: duplicate (check if (normalized_vendor, expense_date) is in the earlier claims set)
- Record all three checks with their passed status and what was compared
- Determine decision based on which checks passed: duplicate → refused (FIN-008), late → refused (FIN-003), over limit or unknown grade → manager_review, all pass → approved (AUTO-001)
- Return dict with decision, decided_by, and checks list

## Tests to Write

No new test files needed. All tests are in the locked `tests/test_module4.py`.

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module4.py` — all tests must pass
2. `uv run pytest` — all tests from earlier modules must still pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — should give AUTO-001 approval
4. `uv run check.py` — all checks must pass

## What We Will Not Do

- **AI-based decision making**: The decision logic stays in pure Python code; no AI call inside decide_claim()
- **Database lookups inside decide_claim**: Earlier claims are passed as an argument; the function doesn't query the database
- **Configuration files**: The rules are passed as a dict argument; we don't read rule_card.csv inside the function
- **Dynamic limit adjustments**: The limits in the rules dict are used as-is; no inflation adjustment or time-based changes
- **Partial approval**: A claim is either approved, refused, or sent to manager review; there's no "approved for ₹1,500 of ₹2,000"
- **Multiple expense types**: This module handles meals only; the full system (shown by the facilitator) handles other expense types
