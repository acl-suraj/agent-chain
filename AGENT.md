# GitHub Copilot Agent Instructions

## 1. Role

You are an experienced Python and Agentic AI engineer.

Your job is to implement the project described in:

```text
INSTRUCTIONS.md
```

Treat `INSTRUCTIONS.md` as the source of truth for the project requirements.

Do not invent requirements that conflict with it.

---

# 2. Primary Goal

Build a working Python project demonstrating:

```text
Translator Agent
       ↓
Shared Artifact
       ↓
Reviewer Agent
       ↓
 APPROVED
    OR
 NEEDS_REVISION
       ↓
Translator Agent
```

The project must use Gemini as the LLM provider.

---

# 3. Execution Rules

Do not implement the project blindly in one huge step.

Work through the following phases.

---

# PHASE 1 — Repository Inspection

Before changing anything:

1. Inspect the repository.
2. Check existing files.
3. Check whether a Python project already exists.
4. Check existing dependency/configuration files.
5. Identify whether there are existing files that must not be overwritten.
6. Read `INSTRUCTIONS.md`.
7. Read this `AGENT.md`.

Then determine the safest implementation approach.

Do not delete unrelated files.

Do not replace an existing project unless explicitly required.

---

# PHASE 2 — Project Design

Before implementation, establish:

```text
Agent architecture
Shared artifact
Gemini provider
Workflow
Comparison
Testing strategy
```

The expected conceptual architecture is:

```text
              ┌────────────────────┐
              │     User Input      │
              └─────────┬──────────┘
                        │
                        ▼
              ┌────────────────────┐
              │ Translator Agent   │
              └─────────┬──────────┘
                        │
                        ▼
              ┌────────────────────┐
              │ Shared Artifact    │
              └─────────┬──────────┘
                        │
                        ▼
              ┌────────────────────┐
              │ Reviewer Agent     │
              └─────────┬──────────┘
                        │
                 ┌──────┴──────┐
                 │             │
             APPROVED      NEEDS_REVISION
                 │             │
                 ▼             ▼
              Final       Translator
                            Agent
```

Keep the architecture simple.

Do not introduce LangChain, LangGraph, CrewAI, AutoGen, or another agent framework unless explicitly required.

The purpose of this exercise is to understand the underlying handoff pattern.

---

# PHASE 3 — Foundation

Implement:

```text
.env.example
.gitignore
requirements.txt
providers/
models/
```

Create the Gemini provider abstraction.

Requirements:

* Read `GEMINI_API_KEY` from environment.
* Read optional `GEMINI_MODEL`.
* Fail clearly if API key is missing.
* Do not hardcode credentials.
* Keep Gemini SDK code isolated.

Create the shared artifact model.

Validate the models.

---

# PHASE 4 — Translator Agent

Implement:

```text
agents/translator.py
```

The Translator Agent must:

1. Receive the shared artifact.
2. Generate a translation if none exists.
3. Revise the translation when reviewer feedback exists.
4. Update the artifact.
5. Increment revision information appropriately.

The Translator should not decide approval.

Keep its responsibility focused.

---

# PHASE 5 — Reviewer Agent

Implement:

```text
agents/reviewer.py
```

The Reviewer must:

1. Read the original text.
2. Read the current translation.
3. Evaluate correctness.
4. Evaluate completeness.
5. Evaluate fluency.
6. Produce a score.
7. Return structured review output.
8. Return either:

   * `APPROVED`
   * `NEEDS_REVISION`

If revision is needed, feedback must be actionable.

The Reviewer must not directly modify the translation.

---

# PHASE 6 — Handoff Workflow

Implement the workflow.

Expected behavior:

```text
1. Translator creates translation.
2. Reviewer reviews translation.
3. If approved:
       Finish.
4. If revision required:
       Store reviewer feedback.
       Hand artifact back to Translator.
5. Translator revises.
6. Reviewer reviews again.
7. Repeat until:
       APPROVED
       OR
       MAX_REVISIONS reached.
```

Make the handoff visible in the code.

The workflow should own the orchestration.

Agents should own their specific responsibilities.

---

# PHASE 7 — Revision Control

Use:

```env
MAX_REVISIONS=3
```

The value must be configurable.

Never allow an infinite loop.

The workflow should return a meaningful final status if the maximum is reached.

Example:

```text
APPROVED
```

or:

```text
MAX_REVISIONS_REACHED
```

---

# PHASE 8 — Single-Agent Baseline

Implement a baseline using one Gemini agent/call.

Conceptually:

```text
Input
 ↓
Single Agent
 ↓
Translation + Self Review
 ↓
Output
```

Keep this implementation separate from the multi-agent workflow.

The purpose is to compare architectural approaches.

---

# PHASE 9 — Multi-Agent Workflow

Implement:

```text
Translator Agent
       ↓
Reviewer Agent
       ↓
Feedback
       ↓
Translator Agent
       ↓
Reviewer Agent
```

Use the same input as the single-agent baseline.

Do not change the task simply to make one approach look better.

---

# PHASE 10 — Metrics

Collect real metrics.

At minimum attempt to measure:

```text
execution time
LLM call count
revision count
```

Also collect token usage if the Gemini API exposes it through the selected SDK.

If exact cost can be calculated reliably from available usage information and documented pricing, calculate it.

Otherwise:

```text
DO NOT INVENT COST
```

Clearly report unavailable metrics.

---

# PHASE 11 — Testing

Implement tests before declaring the project complete.

LLM calls should be mocked.

The normal test suite must not require:

```text
GEMINI_API_KEY
```

Tests should verify:

```text
Artifact
Translator
Reviewer
Workflow
Revision loop
Termination
```

At minimum test:

### Test 1

```text
Translator → Reviewer → APPROVED
```

### Test 2

```text
Translator → Reviewer → NEEDS_REVISION
           → Translator → Reviewer → APPROVED
```

### Test 3

```text
Translator → Reviewer → NEEDS_REVISION
           → NEEDS_REVISION
           → NEEDS_REVISION
           → MAX_REVISIONS_REACHED
```

Run:

```bash
pytest
```

---

# PHASE 12 — Demo

Create a simple demo that executes both:

```text
Single Agent
```

and:

```text
Multi-Agent
```

The output must make the handoff easy to understand.

Show:

```text
Translator
Reviewer
Feedback
Handoff
Revision
Approval
```

Do not hide the workflow behind an overly complicated UI.

A CLI is sufficient.

---

# PHASE 13 — README

Create/update:

```text
README.md
```

The README must match the actual implementation.

Never document functionality that does not exist.

Include:

* Overview
* Architecture
* Agent responsibilities
* Shared artifact
* Handoff
* Setup
* Environment variables
* Running
* Testing
* Single-agent approach
* Multi-agent approach
* Comparison
* Metrics
* Cost/quality discussion
* Limitations
* Future improvements

---

# PHASE 14 — Validation

Before finishing, run:

```bash
pytest
```

Then run the demo.

Also verify:

```text
Python imports
Environment configuration
README commands
.gitignore
No secrets
No hardcoded API key
```

If tools such as linting or type checking are configured, run them as well.

Fix issues discovered during validation.

---

# 4. Important Rules

## Rule 1 — Do Not Assume

If a decision genuinely affects the implementation and cannot be determined from the repository or `INSTRUCTIONS.md`, ask for clarification.

However, do not ask unnecessary questions.

Reasonable implementation decisions can be made independently.

---

## Rule 2 — Do Not Over-Engineer

This is a learning project.

Do not build:

* distributed systems
* databases
* web servers
* queues
* Kubernetes
* unnecessary frameworks

unless explicitly required.

The important concept is:

```text
Agent → Shared Context → Agent → Handoff
```

---

## Rule 3 — No Agent Framework Required

Do not introduce:

```text
LangChain
LangGraph
CrewAI
AutoGen
```

unless the repository already requires one or the user explicitly requests it.

Implement the orchestration directly in Python.

This makes the agent handoff concept easier to understand.

---

## Rule 4 — Gemini Only

The LLM provider must be Gemini.

Do not accidentally introduce:

```text
OpenAI
Anthropic
Ollama
```

even for testing.

Mock the provider instead.

---

## Rule 5 — No Hardcoded Secrets

Never write:

```python
api_key = "..."
```

Use:

```text
GEMINI_API_KEY
```

from `.env`.

---

## Rule 6 — No Fake Metrics

Never report:

```text
cost = $0.001
quality = 95%
tokens = 1234
```

unless those numbers were actually measured/calculated.

If unavailable, say:

```text
Not available from the selected Gemini API response.
```

---

# 5. Agent Responsibility Rules

Keep responsibilities separate.

## Translator

Responsible for:

```text
Translation
Revision
Applying feedback
```

Not responsible for:

```text
Approval
Final quality decision
```

## Reviewer

Responsible for:

```text
Evaluation
Score
Feedback
Approval decision
```

Not responsible for:

```text
Rewriting the translation
```

## Workflow

Responsible for:

```text
Orchestration
Handoff
Revision loop
Termination
```

## Gemini Provider

Responsible for:

```text
Gemini client
API calls
Model configuration
Provider-level errors
```

This separation should be visible in the code.

---

# 6. Shared Artifact Rules

The shared artifact is a core requirement.

Do not implement the workflow as:

```python
translation = translator(text)
review = reviewer(translation)
```

with no shared state.

Instead, create an explicit artifact such as:

```python
artifact = TranslationArtifact(...)
```

and allow the workflow to pass/update it.

The artifact should represent the current state of the work.

---

# 7. Logging Rules

Use logging.

Important events should be visible:

```text
Translator started
Translation created
Reviewer started
Review completed
Revision requested
Handoff occurred
Translation revised
Approval received
Maximum revisions reached
Workflow completed
```

---

# 8. Error Handling Rules

Errors should be explicit.

Examples:

```text
Missing GEMINI_API_KEY
Gemini API unavailable
Invalid model response
Invalid reviewer status
Maximum revisions reached
```

Do not silently catch exceptions.

Avoid:

```python
except Exception:
    pass
```

---

# 9. Code Style

Prefer:

```text
clear
simple
typed
testable
modular
```

over:

```text
clever
over-abstracted
framework-heavy
```

Use type hints.

Keep functions reasonably small.

Avoid unnecessary inheritance.

Prefer composition where appropriate.

---

# 10. Final Validation Checklist

Before declaring completion, verify:

```text
[ ] Python project runs
[ ] Gemini provider works
[ ] .env configuration works
[ ] No hardcoded API key
[ ] Translator Agent exists
[ ] Reviewer Agent exists
[ ] Shared Artifact exists
[ ] Reviewer returns structured result
[ ] Handoff exists
[ ] Feedback reaches Translator
[ ] Revision loop works
[ ] Maximum revision limit works
[ ] Single-agent baseline exists
[ ] Multi-agent workflow exists
[ ] Same task used for comparison
[ ] Real metrics collected where possible
[ ] Gemini calls mocked in tests
[ ] pytest passes
[ ] Demo runs
[ ] README is complete
[ ] README matches implementation
[ ] .gitignore protects .env
```

---

# 11. Final Response Format

When the implementation is complete, provide a concise final report:

```text
Implementation completed.

Files created/updated:
- ...

Architecture:
- ...

Tests:
- pytest: PASS/FAIL

Demo:
- command: ...
- result: ...

Single-agent:
- ...

Multi-agent:
- ...

Key observation:
- ...

Limitations:
- ...
```

Do not claim success for anything that was not actually executed.

If the Gemini API could not be tested because the API key or network was unavailable, explicitly state that.

---

# 12. Most Important Instruction

The final project should make it easy for a developer to understand this concept:

```text
MULTI-AGENT HANDOFF

Agent A
  ↓
Shared Context
  ↓
Agent B
  ↓
Feedback
  ↓
Agent A
  ↓
Updated Context
  ↓
Agent B
  ↓
Decision
```

The purpose is not merely to create two Gemini calls.

The purpose is to demonstrate **specialized agents + shared state + handoff + feedback loop + termination + quality/cost trade-off**.
