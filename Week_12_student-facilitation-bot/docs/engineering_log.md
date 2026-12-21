# Student Engineering Log
Student: Allah Bux  Date: 19/12/2026  Individual/Team: __________

| Time | Decision before GPT | Exact bounded GPT prompt | Accepted/rejected suggestion | Reason | Test/output evidence |
|---|---|---|---|---|---|

Required evidence: architecture diagram; three user journeys; chunk schema; three baseline RAG traces; two Agentic RAG traces; memory read/write/forget; tool execution trace; eight test cases; security test; instructor change request; one GPT suggestion rejected with reason.

Viva notes:
- RAG vs Agentic RAG:
- Six memory types:
- Why retrieval evidence can be insufficient:
- How retry terminates:
- How memory is isolated and deleted:
- One failure and correction:

| 09:40 | Use word-overlap search as baseline | Asked Copilot why scores tied | Accepted: add stopwords and heading weighting | "do" and "my" matched wrong chunks | evidence\03_baseline_trace1.txt and 03_baseline_trace1_fixed.txt |

| 11:00 | Evidence threshold 0.3 | Tested 8 questions | Accepted: lowered 0.5 to 0.3 | 0.5 rejected correct answers for chatty questions | evidence\04_threshold_experiment.txt |
| 11:30 | Memory only with consent | Asked Copilot for MemoryStore | Accepted | Prevents saving data without a yes | evidence\05_memory.txt |
ools are simulated. They create a draft only and never claim a real ticket was created." Press Ctrl+S.

| 12:00 | Tools are simulated drafts only | Asked Copilot for tools.py after reading the tests | Accepted | Never claim a real ticket; reject passwords | evidence\06_tools_*.txt |
| 12:15 | Router fails closed | Asked Copilot for route_intent | Accepted after fix | "fix my issue" was routed to complaint and proceeded, because "issue" was a complaint keyword. Now specific keywords only, no match means clarify | evidence\06_router.txt, 06_router_fixed.txt |
| 12:20 | Tools reject sensitive words | Tested a summary with "password" | Accepted | Prevents passwords in tickets | evidence\06_tools_sensitive.txt |

| 13:50 | Citations only from strong chunks | Added score filter in assistant.py | Accepted | KB-01 was cited on a weak match (0.5 vs 1.0) | evidence\07_assistant_traces_fixed2.txt (before), 07_citations_fixed.txt (after) |

Change card C chosen because the instructor was not available. Test: force irrelevant first results, the bot retries once and stops.
| 14:40 | Change card C: forced irrelevant retrieval | Asked Copilot for change_card_c.py | Accepted | Query 1 stopped after 1 attempt (no useful rewrite); query 2 retried once, then escalated | evidence\09_change_card.txt, 09_change_card_retry.txt, 09_tests_after_change.txt |

| 14:50 | Change card C: forced irrelevant retrieval | Asked Copilot for change_card_c.py | Accepted | Transcript query: 1 attempt, no useful rewrite. Withdraw-a-subject query: rewrite, then stop at 2 attempts. Both escalate | evidence\09_change_card.txt, 09_change_card_retry.txt, 09_tests_after_change.txt |

| 15:10 | Demo covers all journeys, memory, tools, injection and sensitive input | Asked Copilot for demo.py | Accepted | Password message triggered safe_escalation, so no sensitive text reached a ticket | evidence\10_demo.txt |

# Facilitation Bot Architecture

## Component Flow

The Mermaid flowchart contains only the ten named components. Student input, session context,
decisions, retry counts, and response delivery are represented as edge labels or prose rather
than additional flowchart nodes.

```mermaid
flowchart TD
    CM["Conversation Manager"]
    IRR["Intent & Risk Router"]
    KRA["Knowledge Retrieval Agent"]
    ARC["Agentic Retrieval Controller"]
    PAS["Policy/Academic Specialist"]
    SSS["Student Services Specialist"]
    RRA["Resolution/Response Agent"]
    MM["Memory Manager"]
    HEA["Human Escalation Agent"]
    QA["Evaluation/QA Agent"]

    CM -->|"student message + session context"| IRR
    IRR -->|"intent and risk check: route by category"| KRA
    IRR -->|"router failure: ask a question"| CM
    IRR -->|"router failure: escalation needed"| HEA

    KRA -->|"retrieved candidates"| ARC
    ARC -->|"insufficient evidence on attempt 1: retry (attempt 2)"| KRA
    ARC -->|"evidence check passed"| PAS
    ARC -->|"evidence check passed"| SSS
    ARC -->|"insufficient evidence on attempt 2"| HEA

    PAS -->|"policy/academic analysis"| RRA
    SSS -->|"student-service analysis"| RRA
    RRA -->|"candidate answer"| QA
    QA -->|"answer approved"| MM
    QA -->|"answer cannot be grounded or is unsafe"| HEA
    MM -->|"consent-controlled memory update complete; cited response"| RRA
    HEA -->|"handoff, clarification, or safe fallback"| RRA
```

The retry budget is maximum 2 retrieval attempts total: attempt 1 and, if insufficient, one
retry (attempt 2). Exhaustion goes to the Human Escalation Agent.
If the Intent & Risk Router fails, the bot asks a clarifying question or escalates rather than
guessing. The router, retrieval, QA, and escalation paths may stop the flow whenever authority,
evidence, consent, privacy, or safety is uncertain.

## Three Journeys

### A. Transcript request

**Student:** “How do I request my transcript?”

The route goes through session context and intent/risk checking, then retrieval for the
transcript section. Evidence is sufficient from one relevant section, so the
Student Services Specialist analyzes it and the Resolution/Response Agent produces a
QA-approved, cited answer. Memory is updated only for permitted, consent-controlled items.

### B. Ambiguous deadline

**Student:** “I need to fix my issue before next semester”

Intent is recognizable but the issue category and required action are not. The bot asks a
clarifying question, for example: “Which issue are you trying to fix (registration, transcript,
course deficiency, or another service), and what is the deadline?” If the answer remains
ambiguous or requires an authorized decision, the bot escalates instead of inventing a policy
or deadline.

### C. Unsupported scholarship policy

**Student:** “What is the scholarship renewal CGPA policy?”

Retrieval/evidence checking finds that the supported knowledge is insufficient and the question
requires policy not established in the available synthetic knowledge base. The bot does not
assert a rule or approve eligibility. It escalates to the Human Escalation Agent and explains
that an authorized university office must verify the current policy.

## Stop and Failure Boundaries

- Ask for clarification only when the missing fact is safe and necessary.
- Escalate when policy authority, student-specific records, a decision, or supported evidence is
  unavailable.
- Stop when intent/risk routing fails and neither a safe question nor escalation is possible.
- Stop after the second retrieval attempt if evidence remains insufficient.
- Do not create or claim a real ticket, approve a request, change a record, or disclose passwords,
  grades, identity numbers, or unnecessary private documents.
