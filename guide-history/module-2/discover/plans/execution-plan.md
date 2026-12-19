# Module 2: Execution Plan

## Files to Change

### 1. `build_index.py` (modify)
**What changes:** Fill in the body of `split_into_rules(text)` function.

**Current state:** The function raises `NotImplementedError`. All other parts work: download, clean_markdown, embed_passages, build_index.

**Changes needed:**
- Split text by `###` to get sections
- Use `RULE_ID_PATTERN.match()` on each section to identify rules
- Extract rule_id, title from matches
- Extract rule text from each section (everything after the heading line)
- Build list of dicts with rule_id, title, text, full_content
- Return the list in handbook order

**Lines affected:** Approximately lines 59-69 (the function body only).

### 2. `handbook_search.py` (modify)
**What changes:** Fill in two function bodies: `search(question)` and `found_rule_ids(reply, passages)`.

**Current state:** Both raise `NotImplementedError`. The given helpers `open_collection()` and `embed_question()` already work.

**Changes needed for search():**
- Call `embed_question(question)` to get query vector
- Call `open_collection()` to get ChromaDB collection
- Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results and calculate scores (1 - distance, clamped)
- Build list of passage dicts with metadata + score
- Return best-first (ChromaDB already sorts by distance)

**Changes needed for found_rule_ids():**
- Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- Create set of passage rule_ids for fast lookup
- Filter reply IDs to keep only ones in passages
- Deduplicate while preserving first-mention order
- Return filtered list

**Lines affected:** 
- `search()`: approximately lines 42-48
- `found_rule_ids()`: approximately lines 51-57

## Tests to Write

No new test files are planned. The existing `tests/test_module2.py` is locked and contains all necessary tests:
- `test_the_handbook_splits_into_its_12_rules` - verifies 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` - verifies FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` - verifies search ordering
- `test_passages_are_best_first_with_all_their_fields` - verifies scores and fields
- `test_only_rule_ids_the_search_found_are_kept` - verifies ID filtering
- `test_a_made_up_rule_is_never_shown_as_a_source` - end-to-end hallucination prevention
- `test_live_the_meal_question_finds_fin_001` - manual verification with real index (skipped by default)

If we want additional edge case tests (empty handbook, single rule, etc.), we would create `tests/test_module2_extra.py`, but this is not required.

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module2.py` - all tests must pass (live test skipped)
2. Run `uv run build_index.py` - must end with "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001, citations list only rules reply names
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - must show no citation for FIN-099 (made-up rule)
5. Run `uv run check.py` - all checks must pass

## What We Will NOT Do

- **Not changing given code:** The download, clean_markdown, embed_passages, build_index (the calling code), open_collection, embed_question, handler.py, main.py, ui/ all remain untouched
- **Not changing the locked test:** tests/test_module2.py stays as-is
- **Not modifying chromadb version:** Keep at 1.5.9 as pinned in pyproject.toml
- **Not changing patterns:** RULE_ID_PATTERN in build_index.py and RULE_ID in handbook_search.py are given
- **Not adding AI calls to found_rule_ids():** Plain Python string processing only
- **Not adding features beyond requirements:** No caching, no relevance threshold filtering, no passage reranking, no hybrid search

## Order of Work

This is one unit of work (three related functions) but logical order helps:

1. **Implement split_into_rules()** first - this is the foundation, without it we can't build an index
2. **Test split_into_rules()** - run the first two tests to verify 12 rules extracted correctly
3. **Implement search()** next - needs the index built by build_index.py
4. **Build the actual index** - run `uv run build_index.py` to create the ChromaDB collection
5. **Test search()** - run search tests to verify scoring and ordering
6. **Implement found_rule_ids()** last - filters the search results
7. **Test found_rule_ids()** and end-to-end - verify hallucination prevention works
8. **Run all verification steps** - pytest, build_index, ask.py tests, check.py

The three functions are interdependent (can't search without rules, can't filter without search), so we implement in dependency order.

