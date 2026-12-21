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
