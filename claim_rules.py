"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    # Normalize vendors (lowercase, collapse spaces) and pair with dates
    earlier_set = set()
    for earlier in earlier_claims:
        normalized = " ".join(earlier["vendor"].lower().split())
        claim_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((normalized, claim_date))
    
    # Step 3: Normalize the current claim's vendor
    normalized_vendor = " ".join(claim["vendor"].lower().split())
    
    # Step 4: Check FIN-001 meal limit
    grade = claim["grade"]
    amount = claim["amount"]
    
    if grade in rules["meal_limit"]:
        limit = rules["meal_limit"][grade]
        fin001_passed = amount <= limit
        fin001_check = {
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"₹{amount:,.0f} against limit of ₹{limit:,.0f} for grade {grade}",
            "passed": fin001_passed
        }
    else:
        # No known limit for this grade
        fin001_check = {
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"grade {grade or '(empty)'} has no known limit",
            "passed": False
        }
        fin001_passed = False
    
    # Step 5: Check FIN-003 deadline
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Deadline",
        "checked": f"{age_days} days old (limit: {max_age} days)",
        "passed": fin003_passed
    }
    
    # Step 6: Check FIN-008 duplicate
    is_duplicate = (normalized_vendor, expense_date) in earlier_set
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate",
        "checked": f"{claim['vendor']} on {claim['expense_date']}" + 
                   (" matches an earlier claim" if is_duplicate else " is not a duplicate"),
        "passed": not is_duplicate
    }
    
    # Step 7: Store all checks in a list
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 8: Determine the decision
    # Priority: duplicate > deadline > meal limit
    if not fin008_check["passed"]:
        # Duplicate: refused
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_check["passed"]:
        # Past deadline: refused
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_check["passed"]:
        # Over limit or no known limit: manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three pass: approved
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 9: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
