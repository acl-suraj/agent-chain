# Multi-Agent Handoff — Project Instructions

## 1. Project Objective

Build a Python-based 2-agent workflow that demonstrates agent-to-agent handoff and shared context.

The workflow must contain:

```text
User Input
    ↓
Translator Agent
    ↓
Shared Translation Artifact
    ↓
Reviewer Agent
    ↓
    ├── APPROVED
    │      ↓
    │   Final Output
    │
    └── NEEDS_REVISION
           ↓
      Reviewer Feedback
           ↓
      Translator Agent
           ↓
      Updated Artifact
           ↓
      Reviewer Agent
```

The project should demonstrate the following agentic AI concepts:

1. Multiple specialized agents.
2. Shared context/artifact.
3. Agent handoff.
4. Reviewer feedback.
5. Iterative refinement.
6. Termination conditions.
7. Single-agent vs multi-agent comparison.
8. Quality vs cost/latency trade-off.

---

# 2. Technology Requirements

## Programming Language

Use:

```text
Python 3
```

Do not use:

* Go
* Node.js
* TypeScript
* Java
* other languages for the implementation

---

# 3. LLM Requirement

Use **Google Gemini** as the LLM provider.

The Gemini API key already exists and will be supplied through `.env`.

Expected environment variable:

```env
GEMINI_API_KEY=your_api_key_here
```

Create:

```text
.env.example
```

with:

```env
GEMINI_API_KEY=
GEMINI_MODEL=
MAX_REVISIONS=3
```

The actual `.env` file must never be committed.

Add:

```text
.env
```

to `.gitignore`.

## Prohibited LLM providers

Do NOT use:

* OpenAI
* Anthropic
* Ollama
* local LLMs
* hardcoded API keys

Use the current/recommended Google Gemini Python SDK/API.

Keep Gemini-specific implementation isolated in a provider layer so agents are not tightly coupled to the SDK.

---

# 4. Main Use Case

The system will demonstrate translation with independent review.

Example:

```text
Source Language: English
Target Language: Hindi

Input:
"Artificial intelligence is changing the way software developers build applications."
```

The exact example can be different, but the task must be simple enough to clearly demonstrate the workflow.

---

# 5. Translator Agent

Create a dedicated `TranslatorAgent`.

Responsibilities:

* Translate the original input.
* Respect source and target languages.
* Produce an initial translation.
* Revise an existing translation when reviewer feedback is provided.
* Update the shared translation artifact.

The Translator receives:

```text
Original Input
Source Language
Target Language
Current Translation
Reviewer Feedback
Shared Context
```

The Translator must NOT decide whether the translation is approved.

That responsibility belongs to the Reviewer.

---

# 6. Reviewer Agent

Create a dedicated `ReviewerAgent`.

Responsibilities:

* Review the translation against the original input.
* Check semantic correctness.
* Check completeness.
* Check grammar.
* Check fluency/naturalness.
* Identify meaning changes.
* Provide a review score.
* Decide whether the translation is acceptable.

The Reviewer must return one of:

```text
APPROVED
```

or:

```text
NEEDS_REVISION
```

If revision is required, it must provide actionable feedback.

Example:

```json
{
  "status": "NEEDS_REVISION",
  "score": 7,
  "feedback": [
    "The second sentence changes the meaning.",
    "Use a more natural Hindi expression."
  ]
}
```

The Reviewer should review the translation.

It should NOT rewrite the translation itself.

---

# 7. Shared Artifact

Create an explicit shared artifact/context object.

For example:

```python
TranslationArtifact
```

It should contain appropriate fields such as:

```text
original_text
source_language
target_language
translation
revision_number
review_status
review_feedback
review_score
```

You may improve the exact model if necessary.

The important requirement is:

> The Translator and Reviewer must operate on shared state rather than passing unrelated strings around.

Use an appropriate Python model such as Pydantic or dataclass.

---

# 8. Handoff Mechanism

The Reviewer must be able to send work back to the Translator.

Conceptually:

```text
Translator
    ↓
Artifact
    ↓
Reviewer
    ↓
NEEDS_REVISION
    ↓
Feedback
    ↓
Translator
    ↓
Updated Artifact
    ↓
Reviewer
```

The handoff must be explicit in the workflow.

Example logic:

```python
while revision_count < max_revisions:

    translator.process(artifact)

    review = reviewer.process(artifact)

    if review.status == "APPROVED":
        return artifact

    artifact.review_feedback = review.feedback
```

Do not blindly copy this implementation.

Create a clean design around it.

---

# 9. Revision Limit

The system must prevent infinite loops.

Use:

```env
MAX_REVISIONS=3
```

The value should be configurable.

If the maximum number of revisions is reached:

```text
Workflow → TERMINATED
```

The system should clearly indicate that the maximum revision limit was reached.

---

# 10. Structured Outputs

Do not rely on fragile string parsing.

Avoid logic such as:

```python
if "approved" in response:
```

Use structured outputs.

Recommended models:

```python
TranslationResponse
ReviewResponse
```

For example:

```json
{
  "status": "APPROVED",
  "score": 9,
  "feedback": []
}
```

and:

```json
{
  "translation": "...",
  "notes": "..."
}
```

Validate model responses before using them.

---

# 11. Single-Agent Implementation

Implement a single-agent version of the same task.

The single agent should perform:

```text
Input
 ↓
Translation
 ↓
Self Review
 ↓
Final Output
```

For example:

```python
single_agent_translation(...)
```

The purpose is to establish a baseline.

---

# 12. Multi-Agent Implementation

Implement:

```text
Translator Agent
       ↓
Reviewer Agent
       ↓
Revision if required
       ↓
Final Output
```

For example:

```python
multi_agent_translation(...)
```

Both implementations must receive the same input.

---

# 13. Comparison

Compare the two approaches.

Measure real metrics wherever possible.

Potential metrics:

```text
LLM calls
Execution time
Revision count
Token usage
Quality/review score
Estimated cost
```

Do not invent metrics.

If the Gemini API does not expose a particular metric through the selected SDK/API:

1. Do not fabricate it.
2. Clearly state that the metric is unavailable.
3. Measure everything that can actually be measured.

The comparison should demonstrate that multi-agent workflows generally introduce additional:

* LLM calls
* latency
* complexity
* token usage/cost

while potentially providing better:

* validation
* reliability
* quality
* separation of responsibilities

The actual results should come from the implementation.

---

# 14. Quality Evaluation

The multi-agent workflow should use the Reviewer score as one quality signal.

The single-agent workflow should also be evaluated using the same review criteria where practical.

The goal is not to prove that multi-agent is always better.

The goal is to demonstrate:

```text
Quality
   vs
Cost
   vs
Latency
   vs
Complexity
```

---

# 15. Project Structure

Use a clean structure similar to:

```text
multi-agent-handoff/
│
├── agents/
│   ├── __init__.py
│   ├── translator.py
│   └── reviewer.py
│
├── models/
│   ├── __init__.py
│   └── artifacts.py
│
├── providers/
│   ├── __init__.py
│   └── gemini.py
│
├── workflow/
│   ├── __init__.py
│   └── translation_chain.py
│
├── comparison/
│   ├── __init__.py
│   └── single_vs_multi.py
│
├── examples/
│   └── translation_demo.py
│
├── tests/
│   ├── test_artifacts.py
│   ├── test_agents.py
│   └── test_workflow.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── INSTRUCTIONS.md
├── AGENT.md
└── main.py
```

This structure is a guideline.

The implementation may use a cleaner structure if justified.

Do not over-engineer the project.

---

# 16. Gemini Provider Layer

Create a provider abstraction.

For example:

```text
providers/
    gemini.py
```

The provider should handle:

* Gemini client initialization.
* Model selection.
* API calls.
* Basic error handling.
* Structured response handling where supported.
* Token/usage information where available.

Agents should depend on this abstraction instead of directly creating Gemini clients everywhere.

---

# 17. Configuration

Use environment variables.

Required:

```env
GEMINI_API_KEY=
```

Recommended:

```env
GEMINI_MODEL=
MAX_REVISIONS=3
```

Do not hardcode configuration unnecessarily.

---

# 18. Logging

Use Python's `logging` module.

Avoid scattered `print()` statements.

The workflow should clearly show:

```text
INFO - Starting translation workflow
INFO - Translator Agent: creating translation
INFO - Reviewer Agent: reviewing translation
WARNING - Reviewer Agent: revision requested
INFO - Handoff: sending feedback to Translator Agent
INFO - Translator Agent: revising translation
INFO - Reviewer Agent: reviewing revised translation
INFO - Reviewer Agent: APPROVED
INFO - Workflow completed
```

---

# 19. Error Handling

Handle:

* Missing API key.
* Gemini API failure.
* Invalid Gemini response.
* Invalid structured output.
* Empty input.
* Maximum revision limit.
* Unexpected reviewer status.

Errors should be meaningful and should not silently disappear.

---

# 20. Testing Requirements

Create unit tests.

Tests should not require a real Gemini API call.

Mock the Gemini provider.

Test:

## Artifact

* Creation.
* Updating translation.
* Revision count.
* Review state.
* Feedback.

## Translator

* Initial translation.
* Revision using reviewer feedback.

## Reviewer

* Approved result.
* Revision-required result.

## Workflow

At minimum:

```text
Scenario 1:
Translator → Reviewer → APPROVED
```

and:

```text
Scenario 2:
Translator → Reviewer → NEEDS_REVISION
         → Translator → Reviewer → APPROVED
```

and:

```text
Scenario 3:
Repeated NEEDS_REVISION
→ Maximum revision limit
→ Workflow terminates
```

Run:

```bash
pytest
```

---

# 21. README.md Requirements

Create a complete README.

The README must explain:

## Project Overview

What the project demonstrates.

## Why Multi-Agent?

Explain the motivation.

## Architecture

Include an ASCII diagram.

## Agent Responsibilities

Clearly explain:

```text
Translator Agent
Reviewer Agent
Shared Artifact
Workflow
```

## Handoff

Explain how Reviewer feedback goes back to Translator.

## Shared Context

Explain what the artifact contains.

## Single-Agent Approach

Explain the baseline.

## Multi-Agent Approach

Explain the chain.

## Comparison

Explain measured metrics.

## Setup

Include exact setup commands.

Example:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Also provide Windows activation instructions.

## Environment

Explain `.env`.

## Running

Explain how to run the demo.

## Testing

Explain:

```bash
pytest
```

## When Multi-Agent Is Worth the Cost

Discuss:

* independent validation
* specialized roles
* high-value workflows
* expensive errors
* iterative refinement
* human approval/gates

Also discuss when single-agent is better:

* simple tasks
* low-risk tasks
* low-latency requirements
* cost-sensitive workloads
* tasks where independent review provides little value

## Limitations

Document:

* Gemini API dependency.
* API/network requirements.
* Model nondeterminism.
* Any unavailable usage metrics.
* Evaluation limitations.

## Future Improvements

Possible improvements:

* Human-in-the-loop approval.
* Multiple reviewers.
* Persistent artifacts.
* Tracing.
* Evaluation datasets.
* Better observability.
* Configurable models.

---

# 22. Demo Requirements

Create a runnable demo.

The output should make the workflow understandable.

Example:

```text
=============================
SINGLE AGENT
=============================

Input:
...

Translation:
...

Review:
...

Metrics:
LLM calls: 1
Execution time: ...


=============================
MULTI AGENT
=============================

[Translator]
Creating translation...

[Reviewer]
Reviewing translation...

[Reviewer]
NEEDS_REVISION

[Handoff]
Sending feedback to Translator...

[Translator]
Revising...

[Reviewer]
APPROVED

Final Translation:
...

Metrics:
LLM calls: ...
Revisions: ...
Execution time: ...


=============================
COMPARISON
=============================

Single Agent:
...

Multi Agent:
...
```

Do not fake output.

The actual demo should generate its output from the real implementation.

---

# 23. Code Quality

Use:

* type hints
* clear naming
* small functions
* appropriate classes
* Pydantic/dataclasses where useful
* clean imports
* meaningful error handling
* logging
* testable components

Avoid:

* unnecessary abstractions
* giant files
* giant functions
* duplicated Gemini calls
* hardcoded API keys
* fragile JSON parsing
* unused dependencies
* unnecessary frameworks

The goal is educational clarity.

---

# 24. Important Conceptual Requirements

The implementation must clearly demonstrate these five concepts:

### 1. Agent Responsibility

Each agent has one clear responsibility.

### 2. Shared State

Both agents interact with the same artifact.

### 3. Handoff

Reviewer can send the work back to Translator.

### 4. Feedback Loop

Translator can revise based on Reviewer feedback.

### 5. Termination

The workflow eventually ends through:

```text
APPROVED
```

or:

```text
MAX_REVISIONS_REACHED
```

---

# 25. Final Deliverables

The final repository must contain:

```text
[ ] Python implementation
[ ] Gemini integration
[ ] Environment configuration
[ ] Translator Agent
[ ] Reviewer Agent
[ ] Shared artifact
[ ] Agent handoff
[ ] Revision loop
[ ] Maximum revision limit
[ ] Structured outputs
[ ] Single-agent implementation
[ ] Multi-agent implementation
[ ] Comparison
[ ] Metrics
[ ] Unit tests
[ ] Mocked LLM tests
[ ] Runnable demo
[ ] README.md
[ ] INSTRUCTIONS.md
[ ] AGENT.md
[ ] .env.example
[ ] .gitignore
```

---

# 26. Definition of Done

The task is complete only when:

1. The project runs.
2. Gemini integration works with `.env`.
3. Translator Agent works.
4. Reviewer Agent works.
5. Shared artifact is used.
6. Reviewer can hand work back to Translator.
7. Revision loop works.
8. Maximum revisions are enforced.
9. Single-agent baseline exists.
10. Multi-agent workflow exists.
11. Both use the same task/input.
12. Tests pass.
13. README accurately documents the implementation.
14. No secrets are committed.
15. No fake metrics are reported.
16. The code is understandable to someone learning agentic AI.
