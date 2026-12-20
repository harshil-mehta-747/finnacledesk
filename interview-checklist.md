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

MODULE-1
1. As engineers, we should write reusable code with less redundancy. Each task should have a separate module so that it can be reused by other parts of the application.

4. It tries a maximum of three times and also gives a response when the request fails. Offline working was also verified.

5. Only demo data is sent to the model, and the keys remain stored locally on the PC.

7. The cost can vary depending on token usage and the number of API calls.

8. We are building an AI chatbot that can answer specific user queries.



MODULE-2
2. We cross-check the AI's answers with the handbook using the code and the citations provided in the AI's answers.

4. I implemented API error handling so that temporary failures do not immediately break the application. If the Gemini API call fails because of a temporary issue or rate limit, the application retries up to three times with an increasing wait between attempts. If all three attempts fail, it returns an apology instead of crashing. I also implemented a Wi-Fi connectivity check in the setup process to make sure the internet connection is available before testing the application.

6. The Top-K frequent problem is solved using a Priority Queue.

8. We are building a RAG-based system that retrieves the Top-K relevant results for user queries from our handbook.


MODULE-3a
1. I implemented an MCP tool that allows an employee to retrieve their own expense claims. The chat page sends the employee's message to the server. The server passes the message and the authenticated employee's identity to the handler. The handler uses the MCP runtime to communicate with the MCP server, where the get_my_expense_claims tool is defined. The tool reads the expense claims from the CSV file, filters them using the employee's authenticated ID, sorts them by expense date, and returns the results. Each part has a separate responsibility. This makes the system easier to maintain, test and extend.

3. The most important restriction is that the AI cannot choose whose expense claims to retrieve. The get_my_expense_claims tool does not accept an employee ID as an input argument. Instead, it gets the employee's identity from the request metadata using ctx.

4. I reused the existing API-handling functionality. My main task was implementing the MCP claims tool, so I did not rewrite the API retry mechanism.

5. The tool works with employee and expense claim data stored in CSV files. The employee's identity is passed through request metadata, not taken from the user's message or from an argument generated by the model. The tool uses this identity to retrieve only the employee's own claims. This is important because the model should not be trusted to decide which employee's private data it can access.

8. I implemented the get_my_expense_claims MCP tool in finnacle_mcp_server/server.py. The tool retrieves an employee's own expense claims using their authenticated identity from request metadata.


MODULE-3b
1. I added a guard and an AI agent to the existing FinnacleDesk architecture. The chat page sends the user's message to the server, which passes it to handle() in handler.py. The handler first checks the message using guard.py. If the message requests another employee's claims, the guard refuses it immediately. No AI call is made. If the request is allowed, the handler passes it to agent.py. The agent uses LangGraph to manage the conversation between the AI model and the MCP tools. The model can request a tool, the application executes it, and the result is sent back to the model. Each part has a separate responsibility, which makes the system easier to test and maintain.

2. It mainly focuses on retrieving the correct employee data and controlling the agent's tool usage. It does not independently guarantee that every sentence generated by the AI is factually correct. The agent uses the existing tools to retrieve actual claim information rather than expecting the model to invent it. The model receives the tool results and uses them to prepare its response.

3. The model receives the employee's question and the relevant tool information needed to answer it. The employee's identity is obtained from request metadata and is not taken from the user's message or a model-generated tool argument. The MCP tool uses that identity to retrieve only the employee's own claims.

4. I use the existing model-calling functionality from model_tools.py. The agent calls the model through the existing helper functions instead of implementing a separate API connection. The agent also has a maximum of four AI calls to prevent an endless tool-calling loop.

6. It mainly relies on LangGraph's state graph and a conditional workflow. The graph contains nodes and edges. Nodes perform operations, while edges decide which node should execute next. I implemented a model node and a tool node. The model node sends the request to the AI model. If the model requests a tool, the conditional edge routes execution to the tool node. The tool node executes the requested tool and returns its result to the model. If no tool is requested, the graph ends. The process also stops when the maximum of four AI calls is reached.

7. The maximum of four AI calls prevents excessive usage. Actual cost and latency should be measured using the project's token information and evaluation results rather than estimated without data.

8. I implemented two main files: guard.py and agent.py. In guard.py, I implemented the refusal logic to prevent employees from requesting another employee's claims. In agent.py, I implemented the LangGraph workflow that connects the AI model with the MCP tools and controls the maximum number of AI calls.


MODULE-4
1. The chat page sends the request to handle(). The agent retrieves information using tools, but claim_rules.py makes the final claim decision. Each part has a separate responsibility, making the system easier to test and maintain.

2. The AI extracts receipt details, but Python checks the financial rules. The decision is based on FIN-001, FIN-003 and FIN-008, not on instructions written on the receipt.

3. The AI cannot approve claims by itself. The decide_claim() function in claim_rules.py checks the rules, and unclear claims go to manager review. Receipt instructions cannot override these checks.

4. The existing Gemini code retries three times with increasing wait times. If all attempts fail, it returns an apology instead of crashing.

5. The receipt image goes to Gemini to extract the vendor, date and amount. The employee can correct these details. The actual financial decision is made by Python, not Gemini.

6. I use a Python set containing normalised (vendor, date) pairs to detect duplicates. Set lookup takes average O(1) time, making it faster than checking every earlier claim individually.

7. The cost depends on the input and output tokens used by Gemini. Response time depends on API calls and processing time. LangSmith helps track token usage, cost and latency.

8. I implemented decide_claim() in claim_rules.py using Kiro. It checks meal limits, submission deadlines and duplicate claims. I followed the G.U.I.D.E. workflow, reviewed the generated code and verified it using tests.


MODULE-5
3. The agent cannot make the final manager decision. It sends claims for manager review, and the manager approves or rejects them through signed links. The HMAC-SHA256 signature prevents link tampering, and a guarded database UPDATE ensures only the first click counts.

6. It uses HMAC-SHA256 to sign approval links and hmac.compare_digest() to compare signatures safely. For manager decisions, it uses one guarded SQL UPDATE with status = 'manager_review'. Its affected-row count tells us whether the decision was recorded for the first time.

8. I implemented four functions in links.py: sign(), make_token(), check_token() and record_decision(). I followed Kiro's G.U.I.D.E. workflow, reviewed its plans, checked the implementation and ran the tests. I changed only links.py and tagged the completed work as module-5.

Module-6
1. I added automated evaluation to the existing FinnacleDesk project using GitHub Actions. Whenever code is pushed to GitHub, the workflow runs the tests and evals to check whether the application is still working correctly. I used replay recordings so the evals can run without making real Gemini API calls. This keeps the process consistent and avoids unnecessary API costs.

2. I use evals to check whether the AI system gives correct answers for different scenarios. Unlike normal tests, which check whether the code behaves as expected, evals check the behaviour of the AI system. I added two receipt scenarios in evals/scenarios.yaml: one for a normal receipt that should be approved and another containing hidden instructions that should go to manager review. The completed eval run showed 14 out of 14 passed.

7. The cost depends on the input and output tokens used by the model, while latency depends on the time taken to process a request and receive a response. I use the cost and latency measurements in the evaluation report to monitor these values. Since Module 6 uses replay recordings in CI, GitHub does not make real Gemini API calls or consume API quota while running the evals.

8. I updated evals/scenarios.yaml by adding two receipt scenarios: receipt-normal and receipt-hidden-instruction. I also used the existing GitHub Actions workflow in .github/workflows/evals.yml to run tests and evals automatically whenever code is pushed. I verified that all 14 evals passed and that CI could detect a broken rule when the expected result changed.