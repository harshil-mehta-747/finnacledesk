# Module 2: Requirement Verification Questions

## Question 1: What should split_into_rules() do if the handbook has no rules?
If the cleaned markdown text contains no matches for RULE_ID_PATTERN, what should the function return?

**Options:**
A. Return an empty list `[]` ✓ **[Recommended]**  
B. Raise an exception  
C. Return a list with one generic rule  
D. Other (please describe)

**Why A:** The function's docstring says it returns a list. An empty list is the natural result when no rules match, and the caller in `build_index.py` already checks `if not rules` and exits with an error.

[Answer]: A

---

## Question 2: How should split_into_rules() handle the rule text extraction?
Each rule's text runs from the end of its heading to the start of the next heading. How do we find where each rule ends?

**Options:**
A. Split the entire text by `###` headings, then process each section ✓ **[Recommended]**  
B. Use RULE_ID_PATTERN.finditer() to find all rule positions, then slice between them  
C. Process line by line, accumulating text until the next heading  
D. Other (please describe)

**Why B:** The pattern already finds all rule headings with their positions (match.start(), match.end()). We can use these positions to slice the text: each rule's text starts at the end of its heading and ends at the start of the next heading (or end of document). This is cleaner than splitting on `###` which might match non-rule headings.

[Answer]: A

---

## Question 3: What should search() return if the collection is empty or has fewer than TOP_K passages?
ChromaDB's query() might return fewer results than requested. How should we handle this?

**Options:**
A. Pad the results with empty passages to always return exactly TOP_K  
B. Return whatever ChromaDB gives us, even if it's fewer than TOP_K ✓ **[Recommended]**  
C. Raise an exception if fewer than TOP_K results  
D. Other (please describe)

**Why B:** The test says `len(passages) <= handbook_search.TOP_K`, meaning "at most" TOP_K. If the collection has only 3 rules, returning 3 is correct. The docstring says "the TOP_K... passages" which naturally means "up to TOP_K".

[Answer]: B

---

## Question 4: How should search() handle negative cosine distances?
Cosine distance can theoretically be negative (though rare with embeddings). The score is `1 - distance`, but should we clamp it to [0, 1]?

**Options:**
A. Clamp the score: `max(0, min(1, 1 - distance))` ✓ **[Recommended]**  
B. Trust that distances are always in [0, 2] and don't clamp  
C. Raise an exception if the score is outside [0, 1]  
D. Other (please describe)

**Why A:** The rules say "kept between 0 and 1", which means clamping. Even if distances are normally well-behaved, clamping is defensive and ensures the score is always valid. The test checks `all(0.0 <= s <= 1.0 for s in scores)`.

[Answer]: A

---

## Question 5: How should found_rule_ids() handle repeated rule IDs in the reply?
If the reply mentions "FIN-001" twice, should it appear twice in the returned list?

**Options:**
A. Return each rule ID only once, in the order it first appears ✓ **[Recommended]**  
B. Return rule IDs with duplicates preserved  
C. Return rule IDs sorted alphabetically  
D. Other (please describe)

**Why A:** The docstring says "in the order the reply first names them", and handler.py uses the result to build a citations list. Each citation should appear once. The word "first" implies deduplication.

[Answer]: A

---

## Question 6: How should found_rule_ids() handle rule IDs that appear in both the reply and passages?
The function must check that each ID in the reply is also in the passages. How do we efficiently check membership?

**Options:**
A. Create a set of passage rule_ids, then filter reply IDs against it ✓ **[Recommended]**  
B. Loop through passages for each ID in the reply (nested loop)  
C. Sort both lists and use a merge algorithm  
D. Other (please describe)

**Why A:** A set lookup is O(1), making the overall algorithm O(n + m) where n is reply IDs and m is passages. This is simpler and faster than nested loops O(n*m).

[Answer]: A

---

## Assumptions

1. **Handbook structure:** I assume the cleaned handbook text follows the format shown in the saved file: each rule has a heading `### **RULE-ID Title**` with no extra sections before the first rule or between rules that would cause false matches.

2. **Rule ID pattern:** I assume RULE_ID_PATTERN correctly matches all rule headings and only rule headings. The pattern is given and I won't modify it.

3. **Full content format:** I assume `full_content` for embedding should be `f"{rule_id} {title}\n\n{text}"` - the rule ID and title on the first line, blank line, then the text. This matches the test's check that it "startswith('FIN-001 Meals')".

4. **ChromaDB query API:** I assume `collection.query(query_embeddings=[vector], n_results=TOP_K)` returns a dict with `ids`, `distances`, `documents`, and `metadatas` lists, where the first element is the best match. This is the standard ChromaDB API.

5. **Distance metric:** I assume ChromaDB returns cosine distance in the `distances` field when the collection uses `"hnsw:space": "cosine"`. The distance is typically in [0, 2] where 0 means identical vectors.

6. **Rule ID extraction:** I assume the RULE_ID pattern in handbook_search.py (`r"\b[A-Z]+-\d{3}\b"`) correctly matches rule IDs in any text. I'll use `re.findall()` to extract all matches from the reply.

7. **Empty passages:** I assume if `passages` is an empty list, `found_rule_ids()` should return an empty list (no IDs can be "found" if nothing was found).

