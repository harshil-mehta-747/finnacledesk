# Module 2: Requirements

## Goal
Implement retrieval-augmented generation (RAG) over the Finance handbook so FinnacleDesk answers questions from company policy instead of from Gemini's training data. The system must be verifiable: citations show only rules the search actually found, never made-up IDs.

## Functional Requirements

### FR1: Split handbook into individual rules
**Function:** `split_into_rules(text)` in `build_index.py`

The function must parse the cleaned handbook text and extract each rule as a separate passage. Each rule starts with a heading that matches `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`). The pattern captures:
- Group 1: rule ID (e.g., "FIN-001")
- Group 2: title (e.g., "Meals")

**Rule text extraction:** A rule's text starts after its heading and runs until the start of the next rule's heading (or end of document). This prevents one rule from "swallowing" the next one.

**Return value:** List of dicts in handbook order, each containing:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's body text, with leading/trailing whitespace trimmed
- `full_content`: The text that will be embedded, formatted as `f"{rule_id} {title}\n\n{text}"`

**Edge cases:**
- If no rules match the pattern, return an empty list (the caller in `build_index.py` checks and exits with an error)

**Test:** `test_the_handbook_splits_into_its_12_rules` verifies 12 rules are found, `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has correct fields and text stops before FIN-003.

### FR2: Search for relevant passages by semantic similarity
**Function:** `search(question)` in `handbook_search.py`

The function must find the handbook passages most relevant to a question using vector similarity.

**Process:**
1. Convert the question to a vector using `embed_question(question)` (already implemented)
2. Open the ChromaDB collection using `open_collection()` (already implemented)
3. Query the collection for the TOP_K (currently 5) nearest passages
4. Convert each passage's cosine distance to a score: `score = 1 - distance`
5. Clamp scores to [0, 1] range to handle any edge cases
6. Return passages sorted best-first (highest score first)

**Return value:** List of up to TOP_K dicts, each containing:
- `rule_id`: From the passage's metadata
- `title`: From the passage's metadata
- `text`: From the passage's metadata
- `source`: From the passage's metadata
- `score`: Similarity score from 0 to 1, where 1 means nearly identical meaning

**Edge cases:**
- If fewer than TOP_K passages exist, return all available passages
- Scores are clamped: `max(0, min(1, 1 - distance))`

**Test:** `test_the_closest_rule_comes_first` verifies FIN-003 is first (fake embedder points there), `test_passages_are_best_first_with_all_their_fields` verifies descending scores, range [0,1], and all fields present.

### FR3: Filter cited rule IDs to only those actually found
**Function:** `found_rule_ids(reply, passages)` in `handbook_search.py`

The function must extract rule IDs from Gemini's reply and return only those that the search actually found. This prevents hallucinated rule IDs (like FIN-099) from appearing as sources.

**Process:**
1. Extract all rule IDs from the reply text using the RULE_ID regex pattern (e.g., matches "FIN-001", "AUTO-001")
2. Create a set of rule IDs from the passages for fast lookup
3. Keep only reply IDs that appear in the passage set
4. Deduplicate: each ID appears once, in the order it first appears in the reply
5. Return the filtered, ordered list

**No AI calls:** This is plain Python string processing - no calls to Gemini or any AI model.

**Edge cases:**
- If passages is empty, return empty list (nothing was found)
- If reply mentions no rule IDs, return empty list
- If reply mentions rule IDs but none match the passages, return empty list
- Duplicate mentions of the same ID: return each ID only once

**Test:** `test_only_rule_ids_the_search_found_are_kept` verifies FIN-099 is filtered out, FIN-001 is kept. `test_a_made_up_rule_is_never_shown_as_a_source` verifies end-to-end: reply mentions FIN-099 but only FIN-001 is cited.

## Guardrails

### G1: Rule text boundaries must be exact
When extracting rule text in `split_into_rules()`, each rule's text must stop exactly at the next rule's heading. If a rule's text includes the next rule's heading or content, the index will be corrupted and searches will return wrong information.

**Enforcement:** Split text by `###` to get sections, then use RULE_ID_PATTERN to identify which sections are rules and extract their content. Each section naturally ends where the next `###` begins.

**Test:** `test_each_rule_has_its_id_title_and_text` explicitly checks FIN-001's text does not contain "FIN-003".

### G2: Scores must reflect actual similarity
The score is `1 - cosine_distance` and must be kept in [0, 1] range. A score outside this range would mislead users about match quality and break the confidence levels in handler.py ("verified" = 0.7+, "partial" < 0.7).

**Enforcement:** Clamp the calculated score using `max(0, min(1, 1 - distance))`.

**Test:** `test_passages_are_best_first_with_all_their_fields` checks `all(0.0 <= s <= 1.0 for s in scores)`.

### G3: Never show a rule ID the search didn't find
This is the core guardrail: a hallucinated or made-up rule ID must never appear as a source. The finance team must be able to verify every citation against the actual handbook.

**Enforcement:** `found_rule_ids()` creates a set of passage rule_ids and filters the reply IDs against it. Only IDs in both lists are returned.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source` is the key test - reply says "FIN-099" but only FIN-001 appears in citations.

### G4: API keys stay in .env
Like Module 1, keys must never be printed, logged, or committed to git.

**Enforcement:** Keys are read from environment only. No code prints or logs key values.

**Test:** At Finish stage, the key check grep command finds no keys in staged files.

### G5: Don't modify given code
Only the three function bodies change. All the given helpers (download, embedding, collection management, handler logic) remain unchanged.

**Enforcement:** Visual inspection during code review.

**Test:** At Finish stage, `git diff` shows only `build_index.py` and `handbook_search.py` changed (plus guide-docs).

## Implementation Strategy

### For split_into_rules():
1. Split the text by `###` to get sections
2. For each section, check if it matches RULE_ID_PATTERN at the start
3. If it matches, extract rule_id from group 1, title from group 2
4. The rule text is everything after the heading in that section
5. Strip whitespace from the text
6. Build the dict with rule_id, title, text, and full_content
7. Return the list

**Why split approach:** Splitting by `###` gives us natural section boundaries. We then filter to keep only sections that start with a rule heading pattern. This is straightforward and handles the section boundaries cleanly.

### For search():
1. Call `embed_question(question)` to get the query vector
2. Call `open_collection()` to get the ChromaDB collection
3. Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
4. Extract ids, distances, and metadatas from the result
5. For each passage: calculate score = `max(0, min(1, 1 - distance))`
6. Build dicts with metadata fields plus the score
7. Return the list (already sorted best-first by ChromaDB)

### For found_rule_ids():
1. Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
2. Create a set: `passage_ids = {p["rule_id"] for p in passages}`
3. Filter: keep only reply IDs that are in passage_ids
4. Deduplicate while preserving order: use a dict or list+set pattern
5. Return the list

