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
1. As an Engineer, we should write the code which is RESUABLE and has less redundancy so for each work we have a module so it can be repeatdly used by other parts.
4. It tries for max 3 times and also gives response for failed respose. Also offline working verified.
5. Only demo data is sent to the model and keys remain in local pc only.
7. it can vary...
8. We are making AI Chatbot which is able to ans to some of our queries.

Module-2
2. We crosscheck with the handbook in the code and citations in ai's ans.
6. Top-K frequent problem is solved using Priority Queue.
8. We are building RAG based TOP-K retrieval of the queries from our handbook.

Module-3
1. I implemented an MCP tool that allows an employee to retrieve their own expense claims.
The chat page sends the employee's message to the server. The server passes the message and the authenticated employee's identity to the handler. The handler uses the MCP runtime to communicate with the MCP server, where the get_my_expense_claims tool is defined.
The tool reads the expense claims from the CSV file, filters them using the employee's authenticated ID, sorts them by expense date, and returns the results.
Each part has a separate responsibility. This makes the system easier to maintain, test and extend.
3. The most important restriction is that the AI cannot choose whose expense claims to retrieve.
The get_my_expense_claims tool does not accept an employee ID as an input argument. Instead, it gets the employee's identity from the request metadata using ctx.
5. The tool works with employee and expense claim data stored in CSV files. The employee's identity is passed through request metadata, not taken from the user's message or from an argument generated by the model.
The tool uses this identity to retrieve only the employee's own claims. This is important because the model should not be trusted to decide which employee's private data it can access.
8. I implemented the get_my_expense_claims MCP tool in finnacle_mcp_server/server.py.
The tool retrieves an employee's own expense claims using their authenticated identity from request metadata. 



