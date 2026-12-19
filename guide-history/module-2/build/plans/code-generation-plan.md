# Module 2: Code Generation Plan

## Overview
Fill in three functions: `split_into_rules()` in `build_index.py`, and `search()` and `found_rule_ids()` in `handbook_search.py`. These implement the RAG pipeline: parse → index → search → filter citations.

## Implementation Steps

### Part 1: split_into_rules() - Parse handbook into individual rules

#### Step 1.1: Split text into sections by headings
- [x] Split the text using `text.split("###")` to get sections
- [x] Skip the first element (content before first heading)
- [x] Store remaining sections in a list

**Why split on ###:** Each rule heading starts with `###`, so splitting gives us natural section boundaries. Each section contains a potential rule heading followed by its content.

#### Step 1.2: Process each section to identify rules
- [x] Create an empty list `rules = []`
- [x] For each section, check if it starts with a rule heading using `RULE_ID_PATTERN.match(section)`
- [x] If it matches, extract `rule_id` from group(1) and `title` from group(2)
- [x] Extract the rule text: everything after the heading line in that section
- [x] Strip whitespace from the text

**Why check with match:** Not every `###` heading is a rule - there might be other level-3 headings. RULE_ID_PATTERN identifies which sections are actual rules (e.g., `### **FIN-001 Meals**`).

#### Step 1.3: Build and return the rules list
- [x] For each identified rule, build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with `rule_id`, `title`, `text`, `full_content` to rules list
- [x] Return the rules list

**Why full_content format:** The test checks it starts with "FIN-001 Meals". The format matches how Gemini will see it: ID and title as a header, then the content.

### Part 2: search() - Find relevant passages by vector similarity

#### Step 2.1: Prepare the query
- [x] Call `embed_question(question)` to convert the question to a vector
- [x] Store result in `query_vector` variable
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Store result in `collection` variable

**Why these helpers:** They're already implemented and handle API calls and ChromaDB connection. We just need to use them.

#### Step 2.2: Query ChromaDB for nearest passages
- [x] Call `collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
- [x] Store the result dict
- [x] Extract `ids`, `distances`, and `metadatas` from the result (each is a list of lists, outer list has one element since we sent one query)
- [x] Get the actual lists: `ids[0]`, `distances[0]`, `metadatas[0]`

**Why query API:** ChromaDB's `query()` takes a list of query vectors and returns a dict with parallel lists. We're sending one query, so results are at index [0].

#### Step 2.3: Build passage dicts with scores
- [x] Create empty list `passages = []`
- [x] Loop through `zip(ids[0], distances[0], metadatas[0])`
- [x] For each passage, calculate `score = max(0, min(1, 1 - distance))`
- [x] Build a dict with metadata fields (`rule_id`, `title`, `text`, `source`) plus `score`
- [x] Append to passages list
- [x] Return passages (already sorted best-first by ChromaDB)

**Why clamp score:** Cosine distance is usually in [0, 2], so `1 - distance` is usually in [-1, 1]. We clamp to [0, 1] as the rules require. The test checks all scores are in [0, 1].

### Part 3: found_rule_ids() - Filter citations to prevent hallucinations

#### Step 3.1: Extract rule IDs from the reply
- [x] Use `RULE_ID.findall(reply)` to get all rule ID matches in the reply
- [x] Store in `reply_ids` list (may contain duplicates)

**Why findall:** The RULE_ID pattern (`r"\b[A-Z]+-\d{3}\b"`) matches rule IDs like "FIN-001". `findall()` gives us a list of all matches in order.

#### Step 3.2: Get rule IDs that the search found
- [x] Create a set comprehension: `passage_ids = {p["rule_id"] for p in passages}`
- [x] This gives us fast O(1) lookup to check if an ID was found

**Why a set:** We need to check "is this reply ID in the passages?" for each reply ID. A set gives O(1) lookup vs O(n) for a list.

#### Step 3.3: Filter and deduplicate
- [x] Create empty list `found = []`
- [x] Create empty set `seen = set()` to track IDs we've already added
- [x] Loop through `reply_ids` in order
- [x] For each ID: if it's in `passage_ids` and not in `seen`, add it to `found` and add to `seen`
- [x] Return `found`

**Why this pattern:** We preserve the order the reply first mentions each ID (first mention = first in found list), deduplicate (each ID once), and filter (only IDs from passages). Using `seen` set makes the deduplication O(1) per ID.

**Alternative approach:** Could use `dict.fromkeys([id for id in reply_ids if id in passage_ids])` and convert to list, which also preserves order and deduplicates, but less explicit about the logic.

## Code Structure

### split_into_rules() structure:
```python
def split_into_rules(text: str) -> list[dict]:
    """..."""
    sections = text.split("###")
    rules = []
    
    for section in sections[1:]:  # Skip content before first ###
        match = RULE_ID_PATTERN.match(section)
        if match:
            rule_id = match.group(1)
            title = match.group(2)
            
            # Text is everything after the heading line
            rule_text = section[match.end():].strip()
            full_content = f"{rule_id} {title}\n\n{rule_text}"
            
            rules.append({
                "rule_id": rule_id,
                "title": title,
                "text": rule_text,
                "full_content": full_content
            })
    
    return rules
```

### search() structure:
```python
def search(question: str) -> List[dict]:
    """..."""
    query_vector = embed_question(question)
    collection = open_collection()
    
    result = collection.query(
        query_embeddings=[query_vector],
        n_results=TOP_K
    )
    
    passages = []
    for id, distance, metadata in zip(result["ids"][0], result["distances"][0], result["metadatas"][0]):
        score = max(0, min(1, 1 - distance))
        passages.append({
            "rule_id": metadata["rule_id"],
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        })
    
    return passages
```

### found_rule_ids() structure:
```python
def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    """..."""
    reply_ids = RULE_ID.findall(reply)
    passage_ids = {p["rule_id"] for p in passages}
    
    found = []
    seen = set()
    for id in reply_ids:
        if id in passage_ids and id not in seen:
            found.append(id)
            seen.add(id)
    
    return found
```

## Checklist Verification

After implementation, verify:
- ✓ `split_into_rules()` uses the given `RULE_ID_PATTERN` and each rule's text stops at the next heading
- ✓ `search()` uses the given `embed_question()` and `open_collection()`, and score is `1 - distance`
- ✓ `found_rule_ids()` keeps only IDs in passages, in reply order, no AI call

