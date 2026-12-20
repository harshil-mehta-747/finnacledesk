# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

# MODULE-1

1. Good code should be reusable, not repeated everywhere. That's why we split different tasks into separate modules.

4. The API gets up to 3 attempts, with a longer wait each time. Still fails? It returns an apology instead of crashing. I also checked it with Wi-Fi turned off.

5. Only demo data goes to the model. API keys stay on my PC in the `.env` file.

7. Cost isn't fixed. It changes with token usage and the number of API calls.

8. We're building an AI chatbot that answers users' queries.

# MODULE-2

2. We check AI answers against the handbook. The code also verifies the rule IDs and citations, so made-up references can be removed.

4. Gemini gets 3 attempts with increasing wait times if an API call fails. After that, the app returns an apology. I also checked the internet connection before testing.

6. A Priority Queue helps solve the Top-K frequent problem.

8. We're building a RAG-based system that finds the Top-K relevant handbook results for a user's query.


# MODULE-3a

1. I built an MCP tool for employees to view their own expense claims. The tool reads the CSV files, filters claims using the logged-in employee's ID, sorts them by date and returns them. The handler and MCP server keep their own separate jobs.

3. The model cannot pick an employee ID. The tool gets the employee's identity from request metadata using `ctx`.

4. I reused the API error handling that was already there. My main job was building the MCP claims tool.

5. Employee and claim details are stored in CSV files. The employee ID comes from request metadata, never from the user's message or the model.

8. I built `get_my_expense_claims` in `finnacle_mcp_server/server.py`. It returns only the logged-in employee's claims.


# MODULE-3b

1. I added `guard.py` and `agent.py` to FinnacleDesk. The guard blocks requests for another employee's claims before they reach the AI. For allowed requests, the LangGraph agent handles the model and MCP tools.

2. The tools fetch actual claim data, so the model doesn't have to make it up. But this alone cannot guarantee that every sentence in its reply is correct.

3. The model gets the user's question and the information needed to answer it. Employee identity comes from request metadata, not from the message or a model-generated argument.

4. I reused the helpers in `model_tools.py` instead of creating another model connection. The agent also stops after 4 AI calls.

6. LangGraph connects two main steps: a model node and a tool node. When the model asks for a tool, the workflow runs it and sends the result back. No tool needed? The graph ends. It also stops at 4 AI calls.

7. The 4-call limit helps control unnecessary usage. For actual cost and response time, I rely on token data and evaluation results rather than guessing.

8. I worked mainly on `guard.py` and `agent.py`. One blocks requests for other employees' claims; the other manages the AI and tool workflow.


# MODULE-4

1. The chat request reaches `handle()`, and the agent can fetch information through tools. But the actual claim decision happens in `claim_rules.py`.

2. Gemini reads the receipt; Python checks the rules. The decision follows FIN-001, FIN-003 and FIN-008, not instructions printed on the receipt.

3. The AI cannot approve a claim on its own. `decide_claim()` checks the rules, and anything unclear goes to manager review.

4. Gemini gets 3 attempts with increasing waits. If they all fail, the app returns an apology instead of crashing.

5. Gemini extracts the vendor, date and amount from the receipt. The employee can correct them, but Python makes the final decision.

6. I used a set of `(vendor, date)` pairs to find duplicate claims. A set lookup takes average O(1) time.

7. Cost depends on Gemini's input and output tokens. Response time depends on API calls and processing. LangSmith tracks cost, tokens and latency.

8. I built `decide_claim()` in `claim_rules.py`. It checks meal limits, submission deadlines and duplicate claims. I used Kiro, reviewed the code and tested it.


# MODULE-5

3. The agent doesn't get the final say. Claims needing review go to a manager, who approves or rejects them through signed links. The signature prevents tampering, and the database allows only the first decision.

6. HMAC-SHA256 signs the approval links, and `hmac.compare_digest()` checks the signature. A guarded SQL UPDATE makes sure the first click wins.

8. I built four functions in `links.py`: `sign()`, `make_token()`, `check_token()` and `record_decision()`. I reviewed Kiro's plan, checked the code and ran the tests. Only `links.py` was changed, and I tagged it as `module-5`.

# MODULE-6

1. I added GitHub Actions to run tests and evals whenever code is pushed. Replay recordings let CI run without calling Gemini every time.

2. Tests check the code; evals check how the system handles different scenarios. I added two receipt cases: a normal one that should be approved and one with hidden instructions that should go to manager review. All 14 evals passed.

7. Gemini's cost depends on token usage, and latency is the time taken to get a response. The eval report helps track both. Replay mode means CI makes no real Gemini API calls.

8. I added `receipt-normal` and `receipt-hidden-instruction` to `evals/scenarios.yaml`. The workflow in `.github/workflows/evals.yml` runs the checks on every push. I also verified that CI catches a broken rule instead of quietly passing it.