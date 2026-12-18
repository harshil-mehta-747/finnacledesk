# Module 2: Test Report

## Unit Tests (tests/test_module2.py)

**Command:** `uv run pytest tests/test_module2.py`

**Result:** ✓ All tests passed

**Output:**
```
......s                                                                  [100%]
6 passed, 1 skipped, 1 warning in 1.11s
```

**Analysis:**
- 6 tests passed (all locked tests work correctly)
- 1 test skipped (`test_live_the_meal_question_finds_fin_001` - requires RUN_LIVE=1)
- All test expectations met:
  - `test_the_handbook_splits_into_its_12_rules` ✓ - 12 rules extracted
  - `test_each_rule_has_its_id_title_and_text` ✓ - FIN-001 structure correct, text stops before FIN-003
  - `test_the_closest_rule_comes_first` ✓ - best match first (FIN-003 with fake embedder)
  - `test_passages_are_best_first_with_all_their_fields` ✓ - descending scores, all fields present
  - `test_only_rule_ids_the_search_found_are_kept` ✓ - FIN-099 filtered out, FIN-001 kept
  - `test_a_made_up_rule_is_never_shown_as_a_source` ✓ - end-to-end hallucination prevention

## Index Building (build_index.py)

**Command:** `uv run build_index.py`

**Result:** ✓ Success - ended with "Rules indexed: 12"

**Output (final lines):**
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```

**Analysis:**
- Downloaded handbook from Google Docs (3916 characters)
- Cleaned markdown artifacts
- Split into 12 rules successfully
- Generated embeddings for all 12 passages using Gemini embedding model
- Stored in ChromaDB with cosine distance metric
- Index saved to chroma_data/ directory

## CLI Test 1: Real question (ask.py)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ Success - cites FIN-001, only FIN-001 in citations

**Output (key sections):**
```json
"reply": "Your meal limit depends on your grade... The limits per meal (the whole bill) are:\n\n* **Grade 1:** ₹1,500 (FIN-001)\n* **Grade 2:** ₹2,000 (FIN-001)\n* **Grade 3:** ₹2,500 (FIN-001)",
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "score": 0.72
  }
],
"confidence": {
  "level": "verified",
  "score": 0.72
}
```

**Analysis:**
- Search found 5 passages, best match 0.72 (FIN-001)
- Reply mentions FIN-001 multiple times
- Citations list contains only FIN-001 (the rule the search found)
- Confidence level is "verified" (score >= 0.7)

## CLI Test 2: Made-up rule (ask.py)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✓ Success - NO citation for FIN-099 (made-up rule)

**Output (key sections):**
```json
"reply": "The provided handbook passages do not cover rule FIN-099. Please ask the Finance team for assistance regarding this rule.",
"confidence": {
  "level": "unsure",
  "score": 0.74,
  "note": "The answer cites no handbook rule."
}
```

**Analysis:**
- Search found 5 passages (best match 0.74)
- Reply correctly states FIN-099 is not covered
- **NO "citations" field in response** - this is correct because no rule IDs from the search appeared in the reply
- Confidence is "unsure" with note explaining no citations

This demonstrates the hallucination prevention: even if Gemini mentions a rule ID, it only appears as a source if the search actually found it.

## System Checks (check.py)

**Command:** `uv run check.py`

**Result:** ✓ All 8 checks passed

**Output:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Individual checks:**
1. ✓ PASS: All .env settings have values
2. ✓ PASS: GET / returns the chat page
3. ✓ PASS: GET /api/employees returns staff list
4. ✓ PASS: POST /api/chat returns reply, steps, usage
5. ✓ PASS: Gemini answers test question
6. ✓ PASS: LangSmith tracing is configured
7. ✓ PASS: handle() returns a reply
8. ✓ PASS: Handbook index exists

## Summary

All verification steps completed successfully:
- ✓ Unit tests pass (6/6)
- ✓ Index builds with 12 rules
- ✓ Real question cites correct rule (FIN-001)
- ✓ Made-up rule (FIN-099) is NOT cited
- ✓ System checks pass (8/8)

The RAG system is working correctly:
1. **Parsing**: Handbook splits into 12 individual rules
2. **Search**: Semantic similarity finds relevant passages with scores 0-1
3. **Citation filtering**: Only rule IDs the search found appear as sources

