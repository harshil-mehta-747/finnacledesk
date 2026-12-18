# Module 1: Execution Plan

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Current state:** The function raises `NotImplementedError`. All imports, constants (`MODEL_NAME`, `GeminiAPIError`), and the `@traceable` decorator are already in place.

**Changes needed:**
- Create a helper function decorated with `@retry` that makes one Gemini API call
- In `call_gemini()`: start timing, call the helper, extract text and tokens, calculate duration, return dict
- Wrap retry failures in `GeminiAPIError` with descriptive message

**Lines affected:** Approximately lines 32-40 (the function body only, keeping the signature and decorator unchanged).

## Tests to Write

No new test files are planned. The existing `tests/test_module1.py` is locked and contains all necessary tests:
- `test_it_returns_the_answer` - verifies response text extraction
- `test_it_returns_the_real_token_counts` - verifies token count extraction
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - verifies duration measurement
- `test_a_failure_is_retried` - verifies retry behavior
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit
- `test_live_gemini_answers` - manual verification with real API (skipped by default)

If we want to add additional tests (such as testing the error message format), we would create `tests/test_module1_extra.py`, but this is not required for the module to pass.

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module1.py` - all tests must pass (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with real token counts > 0
3. Run `uv run check.py` - all 7 checks must pass
4. Test via chat page: `POST /api/chat` with test message - must return reply, steps, and usage

## What We Will NOT Do

- **Not changing given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` directory, and `tests/test_module1.py` remain untouched
- **Not modifying imports:** The existing imports in `gemini_client.py` are already correct
- **Not changing the decorator:** The `@traceable` line stays exactly as written
- **Not adding logging of API key:** We log call results but never the key itself
- **Not adding features beyond requirements:** No conversation history handling (that's Module 3), no image support (mentioned in handler but not needed here), no streaming responses, no custom timeout configuration

## Order of Work

1. **Implement the helper function** with retry decorator - this is the core API call logic
2. **Implement the main `call_gemini()` body** - timing, calling helper, extracting data, error handling
3. **Run the locked tests** - verify all 6 tests pass
4. **Run `ask.py` with a real question** - verify it works end-to-end with real Gemini API
5. **Run `check.py`** - verify all 7 system checks pass
6. **Test the chat endpoint** - verify the web interface works (via TestClient in check.py)

This is one unit of work: implementing one function body in one file.

