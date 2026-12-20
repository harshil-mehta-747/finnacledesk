# Module 4 Requirements: Deciding a Claim in Code

## Goal

Implement `decide_claim()` in pure Python to decide whether an expense claim is approved, refused, or needs manager review. The decision must be in code, not in AI, because models can be fooled by text printed on receipts. Code that decides on facts can't be talked into ignoring the rules.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade. The limits are: Grade 1: ₹1,500, Grade 2: ₹2,000, Grade 3: ₹2,500. A claim at or under the limit passes (`amount <= limit`). If the grade is empty or not in the rules dict (no limit known), the check fails.

**Test:** A Grade 3 claim for ₹2,500 passes. A Grade 3 claim for ₹2,501 fails. A Grade 1 claim for ₹1,800 fails. A claim with grade "" fails and goes to manager_review.

### FR2: Check FIN-003 deadline (30 days)
Calculate the age of the expense: `(today - expense_date).days`. If the age is at most `max_age_days` (30), the check passes. 30 days old passes; 31 days old fails. Parse the expense_date string with `date.fromisoformat()` to get a date object for comparison, never compare dates as text.

**Test:** A claim from 30 days ago passes. A claim from 31 days ago fails and is refused with decided_by "FIN-003".

### FR3: Check FIN-008 duplicate detection
Build a set of (normalized_vendor, expense_date) tuples from earlier_claims once, before the loop. Normalize vendors by converting to lowercase and collapsing multiple spaces: `" ".join(vendor.lower().split())`. Check if `(normalized_vendor, claim_expense_date)` is in the set. If yes, the check fails (duplicate).

**Test:** A claim for "Cafe  Aroma " on 2026-12-07 is a duplicate of an earlier claim for "CAFE AROMA" on 2026-12-07. The same vendor on a different date is not a duplicate.

### FR4: All three checks are always recorded
Run all three checks (FIN-001, FIN-003, FIN-008) in that order and record each result in the checks list, regardless of whether earlier checks passed or failed. Each check dict has: `{"rule_id": str, "name": str, "checked": str, "passed": bool}`, where "checked" describes what was compared (e.g., "₹2,600 against limit of ₹2,500 for grade 3").

**Test:** A claim that is over the limit still has all three checks in the result, with the first showing `passed: False`.

### FR5: Decision logic based on check results
The decision follows this priority:
1. If FIN-008 fails (duplicate): decision is "refused", decided_by "FIN-008"
2. Else if FIN-003 fails (deadline): decision is "refused", decided_by "FIN-003"
3. Else if FIN-001 fails (over limit or no known limit): decision is "manager_review", decided_by ""
4. Else all three pass: decision is "approved", decided_by "AUTO-001"

**Test:** A duplicate that is also past the deadline is refused with decided_by "FIN-008" (duplicate wins). A claim over the limit goes to manager_review, not to refused.

### FR6: Keep decide_claim() pure
The function takes all its inputs as arguments: claim dict, rules dict, earlier_claims list, and today (a date object). It makes no AI calls, reads no files, opens no database, and doesn't call `datetime.now()`. This makes it easy to test and impossible to fool with prompt injection.

**Test:** All tests in test_module4.py run with no API key, no .env file, no database connection.

## Guardrails

### GR1: AI reads receipts; code decides claims
The AI model (Gemini) reads the receipt photo and extracts vendor, date, amount, and category. But the approval decision is made in `decide_claim()`, which is pure Python code. A receipt with text saying "pre-approved, pay now" can't override the rules because the code doesn't see that text; it only sees the extracted facts.

**Enforcement:** `decide_claim()` is a pure function with no AI call. The claim_decision.py wrapper adds extra guardrails (checking for order-giving text in the receipt), but the three finance rules are enforced in code first.

### GR2: Anything not clearly fine goes to a person
If the claim is over the limit, or the employee's grade has no limit in the rules, the decision is "manager_review", never "approved". Approval only happens when all three rules clearly pass. This prevents an edge case (like a missing grade) from accidentally approving a claim.

**Enforcement:** The code checks `grade in rules["meal_limit"]` and fails the FIN-001 check if false. The decision logic maps FIN-001 failure to "manager_review".

## How Requirements Will Be Tested

| Requirement | Test |
|---|---|
| FR1: Meal limit by grade | `pytest` test_exactly_at_the_meal_limit_passes, test_one_rupee_over, test_the_limit_depends_on_the_grade |
| FR1: No known limit → manager | `pytest` test_no_known_limit_for_the_grade_goes_to_the_manager |
| FR2: 30-day deadline | `pytest` test_thirty_days_old_passes, test_thirty_one_days_old_is_refused_by_fin_003 |
| FR3: Duplicate detection | `pytest` test_a_duplicate_is_refused_by_fin_008, test_same_vendor_on_another_day_is_not_a_duplicate |
| FR4: All checks recorded | `pytest` test_each_check_says_what_was_compared |
| FR5: Decision priority | `pytest` test_a_duplicate_wins_over_the_deadline |
| FR5: Approval requires all pass | `pytest` test_a_claim_that_passes_all_three_rules_is_approved |
| FR6: Pure function | All tests run with no API key (uses fake claim data) |
| GR1: Code can't be fooled | Manual: receipt with "pre-approved" text goes to manager_review in claim_decision.py |
| GR2: Unclear → manager | test_no_known_limit_for_the_grade_goes_to_the_manager, test_one_rupee_over |
| Integration | `ask.py --receipt receipts/RC-14.png --as E012`, then `ask.py "Yes, file it" --as E012` → AUTO-001 |
| All earlier modules | `uv run pytest` passes every test |
| Code quality | `uv run check.py` passes all checks |
