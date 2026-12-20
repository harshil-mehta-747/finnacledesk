# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` to let managers approve or reject expense claims using signed links. Two security properties must be enforced in code: links cannot be forged or altered (cryptographic signature), and only the first decision counts (atomic database operation). These ensure the manager stays in control of the decision, not the AI or any attacker.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
Implement `sign(payload, key)` that returns the HMAC-SHA256 of the payload (UTF-8 encoded) with the given key, as 64 lowercase hexadecimal characters. Use Python's `hmac` module with `hashlib.sha256` and the `.hexdigest()` method.

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c". Different payloads or keys produce different signatures.

### FR2: Build signed tokens
Implement `make_token(claim_id, decision, expires_at, key)` that returns a token in the format `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` over the first three parts joined by dots.

**Test:** A token for EXP-0035, approve, expiry 1800172800 starts with "EXP-0035.approve." and has exactly 3 dots. The signature at the end is 64 hex characters.

### FR3: Validate token form
Check that the token has exactly the right format:
- Four parts separated by exactly 3 dots
- Claim ID matches pattern `EXP-\d+` (EXP- followed by digits)
- Decision is exactly "approve" or "reject"
- Expiry is 1-12 digits
- Signature is exactly 64 hexadecimal characters (0-9, a-f)

If the form is wrong, return `("invalid", "", "")`. Parse the token before checking the signature.

**Test:** Tokens like "" (empty), "EXP-0035.approve" (too few parts), "EXP-0035.pay.1800172800.<sig>" (wrong decision), or "nonsense" all return "invalid".

### FR4: Verify signatures with constant-time comparison
After validating the form, compute the expected signature by calling `sign()` on the first three parts. Compare it with the signature in the token using `hmac.compare_digest()`, never `==`. This prevents timing attacks where an attacker measures how long comparison takes to guess the signature byte by byte.

**Test:** A token with one character changed in the signature, claim ID, decision, or expiry returns "invalid". A token signed with a different key returns "invalid".

### FR5: Check expiry time
After validating form and signature, check if the token is expired: `now >= expires_at` (at or after the expiry time means expired). If expired, return `("expired", claim_id, decision)`. If still valid, return `("ok", claim_id, decision)`.

**Test:** A token with expiry = NOW - 1 is expired. A token with expiry = NOW is also expired (boundary case). A token with expiry = NOW + 1 is ok.

### FR6: Validation order
Check in this order: form first (fast, no crypto), signature second (requires HMAC computation), expiry last. This minimizes work for obviously bad tokens and ensures we only return claim_id and decision for tokens with valid form and signature.

**Test:** A malformed token returns "invalid" immediately without computing any signature. An expired token with valid signature returns "expired" with the claim_id and decision.

### FR7: Record decision atomically
Implement `record_decision(conn, claim_id, new_status)` with one UPDATE statement:
```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```
Check `cursor.rowcount`: if it's 1, this was the first click (return True). If it's 0, the claim wasn't in 'manager_review' status, so this is a duplicate click or the claim was already decided (return False). Do NOT commit; the caller manages the transaction.

**Test:** First call with claim in 'manager_review' status returns True and updates the row. Second call returns False and changes nothing. A call for a claim that's already 'approved' or 'refused' returns False.

### FR8: Race condition safety
Two clicks at the same moment both execute the UPDATE with the WHERE clause. Only one finds `status = 'manager_review'` and changes it; the other finds the status already changed and updates 0 rows. No separate read-then-write: the WHERE clause is the guard.

**Test:** Calling `record_decision()` twice in a row (simulating fast double-click or two browsers) results in the first returning True, the second returning False, with the status set by the first call.

## Guardrails

### GR1: Links can't be forged
Each link carries an HMAC-SHA256 signature made with a secret key (32 random bytes in `data/approval.key`) that only the desk holds. HMAC is a keyed hash: without the key, an attacker cannot create a valid signature for a modified token. Changing even one character (claim ID, decision, expiry) invalidates the signature.

**Enforcement:** `check_token()` computes the expected signature and compares it with the provided one using `hmac.compare_digest()`. If they don't match, the token is refused.

### GR2: Timing attacks are prevented
Using `==` to compare signatures would stop as soon as the first differing character is found, taking different amounts of time depending on how many characters match. An attacker could measure these timing differences to guess the signature byte by byte. `hmac.compare_digest()` takes constant time regardless of where the difference is.

**Enforcement:** All signature comparisons use `hmac.compare_digest()`, never `==`.

### GR3: First click wins
The database UPDATE includes `status = 'manager_review'` in the WHERE clause. Only the first click finds that status and changes it; subsequent clicks find the status already changed and update 0 rows. This works even if both clicks arrive at the same moment, because the database transaction ensures atomicity.

**Enforcement:** One guarded UPDATE whose rowcount determines if this was the first click. No separate SELECT to read the status first.

### GR4: The manager decides, not the AI
The AI reads receipts and answers questions, but it never approves or rejects claims. The manager makes that decision by clicking a signed link. The code enforces that decision can't be forged, changed, or duplicated.

**Enforcement:** Approval links are created by `approvals.py` and signed with the secret key. The AI has no access to the key and no code path to approve claims.

## How Requirements Will Be Tested

| Requirement | Test |
|---|---|
| FR1: HMAC signature | `pytest` test_the_signature_is_hmac_sha256_in_hex checks known signature |
| FR2: Token format | `pytest` test_a_good_link_works checks token starts with claim_id.decision. |
| FR3: Form validation | `pytest` test_a_badly_formed_token_is_refused with "", "EXP-0035.approve", "nonsense" |
| FR4: Signature verification | `pytest` test_a_changed_letter_is_refused for each part of token |
| FR4: Different key refused | `pytest` test_a_link_signed_with_another_key_is_refused |
| FR5: Expiry check | `pytest` test_an_expired_link_is_refused with NOW - 1 and NOW |
| FR6: Validation order | Implicitly tested by form and expiry tests |
| FR7: First click | `pytest` test_the_first_click_records_the_decision updates status and decided_by |
| FR8: Second click | `pytest` test_a_second_click_changes_nothing returns False, no change |
| FR8: Already decided | `pytest` test_a_claim_that_is_not_waiting_is_never_changed |
| GR1: Can't forge | Changing any character in token makes it invalid |
| GR2: Timing attack prevention | Use of hmac.compare_digest in code |
| GR3: First click wins | Atomic UPDATE with WHERE clause including status |
| GR4: Manager decides | Manager clicks Approve/Reject link to record decision |
| Integration | `uv run approvals.py decide` records decision on first call, refuses second |
| All earlier modules | `uv run pytest` passes every test |
| Code quality | `uv run check.py` passes all checks |
