# Module 5 Execution Plan

## Files to Change

### 1. `links.py`
Fill in four functions:

**`sign(payload, key)`**
- Import `hmac` and `hashlib`
- Encode payload to UTF-8 bytes
- Compute HMAC-SHA256 with the key
- Return as 64 hex characters using `.hexdigest()`

**`make_token(claim_id, decision, expires_at, key)`**
- Build payload: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign(payload, key)` to get signature
- Return `f"{payload}.{signature}"`

**`check_token(token, key, now)`**
- Split token by `.` and check it has exactly 4 parts
- Validate each part's format (claim ID pattern, decision in {approve, reject}, expiry is digits, signature is 64 hex chars)
- Compute expected signature by calling `sign()` on first three parts
- Compare with actual signature using `hmac.compare_digest()`
- Check if `now >= expires_at`
- Return appropriate tuple based on validation results

**`record_decision(conn, claim_id, new_status)`**
- Execute UPDATE with WHERE clause including `status = 'manager_review'`
- Check `cursor.rowcount` to determine if this was the first click
- Return True if rowcount is 1, False otherwise
- Do NOT commit

## Tests to Write

No new test files needed. All tests are in the locked `tests/test_module5.py`.

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module5.py` — all tests must pass
2. `uv run pytest` — all tests from earlier modules must still pass
3. `uv run approvals.py list` — shows waiting claim with Approve/Reject links
4. `uv run approvals.py decide "<approve link>"` — records decision on first call, refuses second
5. `uv run check.py` — all checks must pass

## What We Will Not Do

- **Logging the secret key**: The key stays in `data/approval.key` and is never printed or logged
- **Custom expiry logic**: Link expiry is a simple timestamp comparison; no timezone conversions or grace periods
- **Multiple signatures**: One HMAC-SHA256 signature per token; no additional checksums or validation layers
- **Signature caching**: Each validation computes the signature fresh; no caching or memoization
- **Custom timing attack prevention**: Use Python's built-in `hmac.compare_digest()`; don't implement our own
- **Transaction management in record_decision()**: The caller (approvals.py) manages BEGIN/COMMIT/ROLLBACK
- **Email notifications**: The manager sees links in the approval list; no email sending in this module
- **Audit logging of decisions**: The database stores the decision; no separate audit log file
