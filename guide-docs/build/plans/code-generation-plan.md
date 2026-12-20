# Module 5: Code Generation Plan

## Step 1: Import required modules
- [x] Import `hmac` for HMAC signature computation
- [x] Import `hashlib` for SHA256 hash algorithm
- [x] Import `re` for pattern matching claim IDs
- [x] Keep the existing `import sqlite3`

## Step 2: Implement sign() function
- [x] Define `def sign(payload: str, key: bytes) -> str:`
- [x] Encode payload to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC with SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex digest: `.hexdigest()`
- [x] Result is 64 lowercase hex characters

## Step 3: Implement make_token() function
- [x] Define `def make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str:`
- [x] Build payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get signature
- [x] Return `f"{payload}.{signature}"`
- [x] Token format: claim_id.decision.expiry.signature

## Step 4: Implement check_token() - validate form
- [x] Define `def check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]:`
- [x] Split token by `.`: `parts = token.split('.')`
- [x] Check if exactly 4 parts: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits
- [x] Validate signature is exactly 64 hex characters (all in "0123456789abcdef")
- [x] If any validation fails: `return ("invalid", "", "")`

## Step 5: Implement check_token() - verify signature
- [x] Build payload from first three parts: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature, expected)` NOT `==`
- [x] If signatures don't match: `return ("invalid", "", "")`

## Step 6: Implement check_token() - check expiry
- [x] Parse expiry: `expires_at = int(expiry_str)`
- [x] Check if expired: `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] Otherwise: `return ("ok", claim_id, decision)`

## Step 7: Implement record_decision() function
- [x] Define `def record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool:`
- [x] Build UPDATE query:
  ```python
  UPDATE claims 
  SET status = ?, decided_by = 'manager' 
  WHERE claim_id = ? AND status = 'manager_review'
  ```
- [x] Execute with parameters: `(new_status, claim_id)`
- [x] Get cursor from execute result
- [x] Check rowcount: `if cursor.rowcount == 1: return True`
- [x] Otherwise: `return False`
- [x] Do NOT call `conn.commit()`

## Step 8: Test with pytest
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass

## Step 9: Test with pytest (all modules)
- [x] Run `uv run pytest -v`
- [x] Verify all tests from earlier modules still pass

## Step 10: Test with approvals.py list
- [x] Run `uv run approvals.py list`
- [x] Verify it shows waiting claims with Approve/Reject links
- [x] (If none waiting, file RC-10 as E013 first)

## Step 11: Test with approvals.py decide
- [x] Copy an Approve link from the list
- [x] Run `uv run approvals.py decide "<approve link>"`
- [x] Verify it prints "Decision recorded: approved"
- [x] Run the same command again
- [x] Verify it prints "Decision already recorded"

## Step 12: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass
