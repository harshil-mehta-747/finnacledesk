# Module 1: Requirements

## Goal
Implement `call_gemini()` to reliably communicate with Google's Gemini API and report accurate token usage. The function must handle temporary failures with retries and provide real cost data for LangSmith tracking.

## Functional Requirements

### FR1: Call Gemini API with proper configuration
The function must create a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, and call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined in `gemini_client.py`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Extract and return the response text
The function must extract the answer text from the response and return it in the "reply" field. If the response has no text, return an empty string `""`.

**Test:** `test_it_returns_the_answer` verifies the reply field contains the response text.

### FR3: Extract and return real token counts
The function must read three token counts from the response's `usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`
- `total_token_count` → returned as `total_tokens`

These counts must come directly from the API response. Never estimate or invent them. LangSmith calculates cost from these numbers.

**Test:** `test_it_returns_the_real_token_counts` verifies the exact token counts match the response's usage_metadata.

### FR4: Measure and return duration
The function must measure the total time taken (in seconds, as a float) and return it in the "duration" field. The duration includes all API calls, all retries, and all waits between retries.

**Test:** `test_it_reports_how_long_the_call_took` verifies duration is a number >= 0.

### FR5: Retry failed calls automatically
If a call fails with any exception, retry it. Make at most 3 attempts in all, waiting between attempts:
- After 1st failure: wait 1 second, then try again
- After 2nd failure: wait 2 seconds, then try again (exponential backoff: 1, 2, 4 with min=1, max=4)
- After 3rd failure: stop retrying and raise `GeminiAPIError`

Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` verifies a single failure triggers one retry, and `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts happen before giving up.

### FR6: Raise GeminiAPIError after all retries fail
If all 3 attempts fail, raise `GeminiAPIError` with a message that includes both a generic description and the original exception details. For example: `"Gemini API failed after 3 attempts: RuntimeError('503 The model is overloaded')"`.

The handler (`handler.py`) catches this exception and shows the user a friendly message: "I apologize, but I'm having trouble connecting right now."

**Test:** `test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` is raised after 3 failures.

## Guardrails

### G1: API key security
The API key must remain in the `.env` file and never be printed, logged, or written to any other file. The function reads it using `os.getenv("GEMINI_API_KEY")` only.

**Test:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. No output means no keys leaked.

### G2: Preserve tracing configuration
The `@traceable` decorator above `call_gemini()` must remain exactly as given. It sends each call to LangSmith with the model name, token counts, and calculated cost. Any change to this line breaks cost tracking.

**Test:** Visual inspection during code review. The `@traceable` line stays unchanged.

### G3: Don't modify given files
Only `gemini_client.py` changes (specifically, only the body of `call_gemini()`). The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) and the locked test (`tests/test_module1.py`) must not be modified.

**Test:** At Finish stage, `git diff` shows only `gemini_client.py` changed (plus any extra test file, and the guide-docs).

## Implementation Strategy

The function will use a helper function pattern:
1. Start timing (record start time)
2. Create a helper function that makes one Gemini API call
3. Apply tenacity's `@retry` decorator to the helper (3 attempts, exponential backoff)
4. Try to call the helper inside a try-except block
5. If successful: extract text and tokens, calculate duration, return dict
6. If all retries fail: wrap the exception in `GeminiAPIError` with both generic message and original details, then raise it

This keeps retry logic separate from timing and error handling.

