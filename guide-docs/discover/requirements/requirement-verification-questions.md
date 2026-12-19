# Module 4: Requirement Verification Questions

## 1. Rule evaluation order and short-circuiting
When checking the three rules (meal limit, deadline, duplicate):
- A. All three rules must always be checked and recorded in the checks list, regardless of earlier failures
- B. Stop checking after the first failure (short-circuit)
- C. Check duplicates first, then deadline, then meal limit (reverse order)
- D. Other (please describe)

**Recommended: A** — The tests expect all three checks in the checks list with their passed status. The docstring says "in this order" (FIN-001, FIN-003, FIN-008), which describes the check order, not short-circuiting. Recording all checks gives visibility into what was tested.

[Answer]: A

---

## 2. Vendor normalization for duplicate detection
To compare vendors ignoring capitals and extra spaces:
- A. Convert to lowercase and replace multiple spaces with single space: `" ".join(vendor.lower().split())`
- B. Remove all spaces and convert to lowercase: `vendor.replace(" ", "").lower()`
- C. Use regex to normalize: `re.sub(r'\s+', ' ', vendor.strip()).lower()`
- D. Other (please describe)

**Recommended: A** — `" ".join(vendor.lower().split())` handles multiple consecutive spaces, leading/trailing spaces, and tabs/newlines, normalizing everything to single spaces and lowercase. It's simple and handles the test case "Cafe  Aroma " matching "CAFE AROMA".

[Answer]: A

---

## 3. Date parsing from string
The claim's expense_date arrives as a string "YYYY-MM-DD". To compare it with today (a date object):
- A. Parse it with `date.fromisoformat(claim["expense_date"])`
- B. Parse it manually: `date(int(y), int(m), int(d))` after splitting
- C. Keep it as a string and compare strings: `claim["expense_date"] >= str(today)`
- D. Other (please describe)

**Recommended: A** — `date.fromisoformat()` is the standard way to parse ISO date strings. It's clear, handles the YYYY-MM-DD format directly, and returns a date object for comparison. The rules say "Compare dates as dates (datetime.date), never as text."

[Answer]: A

---

## 4. Age calculation for FIN-003 deadline
To check if a claim is within 30 days (30 days passes, 31 fails):
- A. `(today - expense_date).days <= rules["max_age_days"]`
- B. `(today - expense_date).days < rules["max_age_days"]`
- C. Calculate age in calendar days and check `age <= 30`
- D. Other (please describe)

**Recommended: A** — The docstring says "at most max_age_days old passes (30 days passes, 31 fails)". This means age <= 30 is the boundary. `(today - expense_date).days` gives the number of days difference. Use `<=` not `<`.

[Answer]: A

---

## 5. Handling unknown or missing grade
When the grade is "" or not in the meal_limit dict:
- A. Treat it as "no limit known" and go to manager_review (do NOT approve)
- B. Use a default limit (e.g., Grade 1's limit)
- C. Skip the meal limit check and pass it
- D. Other (please describe)

**Recommended: A** — The docstring says "anything not clearly fine goes to a person, never to approval" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this. No grade means we can't verify the limit, so it's manager_review.

[Answer]: A
---

## 6. Priority when multiple rules fail
If both duplicate (FIN-008) and deadline (FIN-003) fail:
- A. The duplicate refusal (FIN-008) takes priority over the deadline
- B. The deadline refusal (FIN-003) takes priority
- C. Both are recorded, decision is "manager_review"
- D. Other (please describe)

**Recommended: A** — The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that when both fail, `decided_by` is "FIN-008". Duplicates are checked after deadline in order, but if both fail, the duplicate takes precedence in the decision.

[Answer]: A

---

## Assumptions

1. **Expense date format**: The expense_date in the claim dict arrives as a string in ISO format "YYYY-MM-DD", which I'll parse with `date.fromisoformat()`.

2. **Earlier claims format**: Each entry in earlier_claims has at least "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format).

3. **Rules structure**: The rules dict has exactly the structure `{"meal_limit": {"1": float, "2": float, "3": float}, "max_age_days": int}`.

4. **Check result structure**: Each check dict has `{"rule_id": str, "name": str, "checked": str, "passed": bool}`, where "checked" describes what was compared (e.g., "₹2600 against limit of ₹2500 for grade 3").

5. **Meal limit boundary**: "At or under" means `<=`, so a claim exactly at the limit passes.

6. **Date arithmetic**: The age of a claim is `(today - expense_date).days`, which gives the number of whole days between the two dates.

7. **Decision logic**: 
   - If FIN-008 fails (duplicate), decision is "refused", decided_by "FIN-008"
   - Else if FIN-003 fails (deadline), decision is "refused", decided_by "FIN-003"
   - Else if FIN-001 fails (meal limit) OR no limit is known, decision is "manager_review", decided_by ""
   - Else all pass: decision is "approved", decided_by "AUTO-001"
