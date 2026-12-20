# Module 5: Requirement Verification Questions

## 1. HMAC signature format
The signature should be:
- A. HMAC-SHA256 as 64 hexadecimal characters (lowercase)
- B. HMAC-SHA256 as base64-encoded string
- C. HMAC-SHA256 as raw bytes
- D. Other (please describe)

**Recommended: A** — The tests and docstrings specify "64 hex characters" and check that all characters are in "0123456789abcdef". The `.hexdigest()` method produces this format.

[Answer]: A

---

## 2. What to sign
The HMAC signature should be computed over:
- A. The entire token including the signature itself
- B. The first three parts: claim_id.decision.expiry (joined with dots)
- C. Each part separately, then concatenated
- D. Other (please describe)

**Recommended: B** — The docstring says "over the first three parts joined by dots". The token format is claim_id.decision.expiry.signature, so we sign "claim_id.decision.expiry" and append the signature.

[Answer]: B

---

## 3. Signature comparison method
To check if a signature matches:
- A. Use `==` to compare the two strings
- B. Use `hmac.compare_digest()` to compare
- C. Compare character by character in a loop
- D. Other (please describe)

**Recommended: B** — The rules explicitly say "compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right". This prevents timing attacks.

[Answer]: B

---

## 4. Token expiry check
A token expires when:
- A. `now > expires_at` (after the expiry time)
- B. `now >= expires_at` (at or after the expiry time)
- C. `now < expires_at` (before the expiry time means expired)
- D. Other (please describe)

**Recommended: B** — The test `test_an_expired_link_is_refused` shows that `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning when now equals the expiry time, it's expired. So use `>=`.

[Answer]: B

---

## 5. Token validation order
When checking a token, validate in this order:
- A. Check expiry first, then form, then signature
- B. Check form first, then signature, then expiry
- C. Check signature first, then form, then expiry
- D. Other (please describe)

**Recommended: B** — Check the form first (easy, fast, no crypto needed). If it's malformed, return "invalid" immediately. Then check the signature (crypto operation). If it's wrong, return "invalid". Finally check expiry. If expired, return "expired" with the claim_id and decision (which we now know are valid).

[Answer]: B

---

## 6. Record decision SQL approach
To ensure "first click wins":
- A. SELECT status first, check if it's 'manager_review', then UPDATE if it is
- B. UPDATE with WHERE clause including `status = 'manager_review'`, check rowcount
- C. Use a database lock or transaction with serializable isolation
- D. Other (please describe)

**Recommended: B** — The rules say "one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read." Use `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'` and check if rowcount is 1.

[Answer]: B

---

## Assumptions

1. **Token format**: The token is exactly `claim_id.decision.expiry.signature` with three dots. Claim IDs match the pattern `EXP-\d+`, decision is either "approve" or "reject", expiry is a string of 1-12 digits, and signature is exactly 64 hexadecimal characters.

2. **HMAC key encoding**: The key is bytes, and the payload (claim_id.decision.expiry) should be encoded to UTF-8 bytes before computing HMAC.

3. **Return values for check_token**: 
   - Invalid form or bad signature: `("invalid", "", "")`
   - Expired: `("expired", claim_id, decision)` - we return the claim_id and decision even though it's expired
   - Valid and not expired: `("ok", claim_id, decision)`

4. **Decision values**: The `decision` parameter is "approve" or "reject" (from the token), but `new_status` for the database is "approved" or "rejected". The mapping happens in approvals.py.

5. **Database commit**: `record_decision()` does NOT call `conn.commit()`. The caller (approvals.py) manages the transaction.

6. **Rowcount interpretation**: `cursor.rowcount == 1` means the UPDATE changed one row (this was the first click). `rowcount == 0` means no rows changed (claim wasn't in 'manager_review' status, so this is a duplicate click or the claim was already decided).

7. **Timing attack prevention**: Using `hmac.compare_digest()` instead of `==` ensures that comparing two signatures takes constant time regardless of how many characters match, preventing attackers from using timing information to forge signatures.
