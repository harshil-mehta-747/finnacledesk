# Module 1: Code Generation Plan

## Overview
Fill in the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` with retry logic, timing, and proper error handling.

## Implementation Steps

### Step 1: Create the helper function with retry decorator
- [x] Define a helper function `_make_gemini_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Apply the `@retry` decorator from tenacity with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s between retries
  - `reraise=True` - let the last exception bubble up after all retries fail
- [x] Inside the helper: create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Inside the helper: call `response = client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Inside the helper: return the response object

**Why a helper:** We need to time the entire operation including retries. If we decorate `call_gemini()` directly, we can't time it properly. The helper handles just the API call and retry logic.

### Step 2: Implement the main function body with timing
- [x] Record the start time: `start_time = time.time()`
- [x] Create a try-except block to catch exceptions after all retries fail
- [x] In the try block: call the helper function to get the response
- [x] After getting the response, extract the text: `reply = response.text if hasattr(response, "text") else ""`
- [x] Extract the token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict with all required fields:
  ```python
  {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why extract after timing starts:** The duration must include everything, so we start timing first, then call the helper (which includes all retries), then extract data.

### Step 3: Implement error handling after retry exhaustion
- [x] In the except block: catch `Exception as e` (catches any exception after 3 attempts)
- [x] Log the error with `logger.error(f"Gemini API failed after retries: {e}")`
- [x] Raise `GeminiAPIError` with a combined message: `f"Gemini API failed after 3 attempts: {e}"`
- [x] This gives both the generic description ("failed after 3 attempts") and the original error details

**Why catch all exceptions:** As discussed in requirements, we retry any error (network issues, rate limits, overload). The test uses generic `RuntimeError`, so we catch broadly.

### Step 4: Verify the implementation keeps existing code intact
- [x] Confirm the function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:` is unchanged
- [x] Confirm the docstring is unchanged
- [x] Confirm the `@traceable` decorator line above the function is unchanged
- [x] Confirm all imports at the top of the file remain as they are
- [x] Confirm `MODEL_NAME` and `GeminiAPIError` definitions are unchanged

**Why verify:** The checklist requires that only the function body changes, nothing else in the file.

## Code Structure

```
@traceable(...)                           # Already exists - don't touch
def call_gemini(...) -> dict:             # Already exists - don't touch
    """..."""                              # Already exists - don't touch
    
    # NEW CODE STARTS HERE:
    
    @retry(stop=..., wait=..., reraise=True)
    def _make_gemini_call(message_text, system_instruction):
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
        return response
    
    start_time = time.time()
    
    try:
        response = _make_gemini_call(message_text, system_instruction)
        
        reply = response.text if hasattr(response, "text") else ""
        
        input_tokens = response.usage_metadata.prompt_token_count
        output_tokens = response.usage_metadata.candidates_token_count
        total_tokens = response.usage_metadata.total_token_count
        
        duration = time.time() - start_time
        
        return {
            "reply": reply,
            "usage_metadata": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            },
            "duration": duration
        }
    
    except Exception as e:
        logger.error(f"Gemini API failed after retries: {e}")
        raise GeminiAPIError(f"Gemini API failed after 3 attempts: {e}")
```

## Checklist Verification

After implementation, verify:
- ✓ Uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))`
- ✓ Retry allows 3 attempts with `stop_after_attempt(3)` and `wait_exponential`
- ✓ The `@traceable` line stays unchanged

