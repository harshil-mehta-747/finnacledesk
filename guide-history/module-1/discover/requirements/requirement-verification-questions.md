# Module 1: Requirement Verification Questions

## Question 1: What should the function return when the response has no text?
The Gemini response might have empty text in edge cases. What should `call_gemini()` return for the "reply" field?

**Options:**
A. Return `None` for the reply field  
B. Return an empty string `""` for the reply field ✓ **[Recommended]**  
C. Raise a `GeminiAPIError`  
D. Other (please describe)

**Why B:** The docstring says `reply: the answer's text ("" if there is none)`, and `handler.py` expects a string. An empty string is safer than None.

[Answer]: "Return the empty string as it is."

---

## Question 2: Which exceptions from Gemini should trigger a retry?
When calling `generate_content()`, various exceptions can occur. Which ones should we retry?

**Options:**
A. Retry all exceptions (any `Exception` subclass) ✓ **[Recommended]**  
B. Retry only network errors (like `ConnectionError`, `TimeoutError`)  
C. Retry only exceptions with "503" or "overloaded" in the message  
D. Other (please describe)

**Why A:** The module prompt says "try again when Gemini is busy", but doesn't specify which errors mean "busy". The tests show a generic `RuntimeError`. Retrying all exceptions is simpler and matches the test's expectation, though it means transient errors (overloaded, network) and permanent errors (invalid key) all retry.

[Answer]: "Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them. and retry all"

---

## Question 3: Should the duration include retry wait times?
If the first attempt fails and we wait before retrying, should that wait time be included in the returned duration?

**Options:**
A. Include only the actual API call times, not the waits between retries  
B. Include everything: all calls plus all waits between them ✓ **[Recommended]**  
C. Other (please describe)

**Why B:** The docstring says "the seconds the call took, including any retries", and from the user's perspective, the total time waiting for an answer is what matters for showing "how long this took".

[Answer]: "Yes: the total time, including the retries and waits, as the docstring says."

---

## Question 4: Where should we apply the tenacity retry decorator?
Tenacity provides a `@retry` decorator that handles retries automatically. Where should we apply it?

**Options:**
A. Apply `@retry(...)` directly to `call_gemini()` itself  
B. Create a helper function that only does the Gemini call, apply `@retry` to it, and call it from `call_gemini()` ✓ **[Recommended]**  
C. Use tenacity's `Retrying` context manager inside `call_gemini()`  
D. Other (please describe)

**Why B:** We need to time the entire operation including retries (Question 3), and we need to catch `GeminiAPIError` after all retries fail. If we decorate `call_gemini()` itself, the timing and final exception handling become awkward. A helper function keeps the retry logic separate from the timing and error wrapping.

[Answer]: B

---

## Question 5: What message should GeminiAPIError contain?
After 3 failed attempts, we raise `GeminiAPIError`. What should the message say?

**Options:**
A. Include the original exception details ✓ **[Recommended]**  
B. A generic message like "Gemini API failed after 3 attempts"  
C. Include retry history with timestamps  
D. Other (please describe)

**Why A:** The module prompt says "raise GeminiAPIError with a short message", and including the original error (like "503 The model is overloaded") helps debugging while staying short. `handler.py` doesn't show this to users, so it's for logs.

[Answer]: D : 
INCLUDE BOTH
A. Include the original exception details ✓ **[Recommended]**  
B. A generic message like "Gemini API failed after 3 attempts"

---

## Assumptions

1. **Response structure:** I assume the Gemini response always has a `usage_metadata` attribute with the three token count fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`), even if the counts are zero.

2. **Text extraction:** I assume the response has a `.text` attribute that gives the answer as a string, based on the test's `SimpleNamespace(text="Hello from Gemini.", usage_metadata=usage)`.

3. **Config structure:** I assume `types.GenerateContentConfig(system_instruction=system_instruction)` is the correct way to pass the system instruction, as stated in the rules and confirmed by the test.

4. **Timing precision:** I assume returning duration in seconds as a float (not milliseconds) is correct, since the test checks `isinstance(duration, (int, float))`.

5. **No streaming:** I assume we use a single blocking call, not streaming, since the tests expect a simple response object with `.text` and `.usage_metadata`.

