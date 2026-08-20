# Multi-Agent Translation Workflow

A Python implementation demonstrating **multi-agent handoff** and **shared context** using specialized AI agents. This project showcases the difference between single-agent and multi-agent approaches for translation tasks with independent review and iterative refinement.

## 🎯 Project Overview

This project implements a translation workflow using **Google Gemini** where two specialized agents collaborate:

1. **Translator Agent**: Creates and revises translations
2. **Reviewer Agent**: Independently evaluates quality and provides feedback

The agents communicate through a **shared artifact** (TranslationArtifact), enabling explicit handoff, feedback loops, and iterative improvement until quality standards are met or maximum revisions are reached.

### Why Multi-Agent?

Multi-agent architectures provide:
- ✅ **Independent validation** - Separate reviewer catches issues the translator might miss
- ✅ **Specialized roles** - Each agent focuses on its core competency
- ✅ **Iterative refinement** - Feedback loop enables progressive improvement
- ✅ **Quality gates** - Explicit approval process ensures standards are met

Trade-offs:
- ⚠️ More LLM calls (higher cost)
- ⚠️ Increased latency
- ⚠️ Additional complexity

**When to use multi-agent**: High-value workflows, expensive errors, tasks requiring validation, compliance/safety-critical systems

**When to use single-agent**: Simple tasks, low-latency requirements, cost-sensitive workloads, straightforward translations

---

## 🏗️ Architecture

```text
┌─────────────────────────────────────────────────────────────┐
│                        USER INPUT                            │
│              (Text + Source + Target Languages)              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  TRANSLATOR AGENT    │
              │  (Creates/Revises)   │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  SHARED ARTIFACT     │
              │  - Original Text     │
              │  - Translation       │
              │  - Revision #        │
              │  - Review Status     │
              │  - Feedback          │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   REVIEWER AGENT     │
              │   (Evaluates)        │
              └──────────┬───────────┘
                         │
                    ┌────┴────┐
                    │         │
                APPROVED  NEEDS_REVISION
                    │         │
                    ▼         ▼
              ┌─────────┐  ┌──────────────┐
              │  DONE   │  │   FEEDBACK   │
              └─────────┘  │   HANDOFF    │
                           └──────┬───────┘
                                  │
                                  ▼
                         (Back to Translator)
                                  │
                         Loop until APPROVED
                         or MAX_REVISIONS
```

### Agent Responsibilities

**Translator Agent** (`agents/translator.py`):
- ✓ Create initial translation
- ✓ Revise based on reviewer feedback
- ✓ Update shared artifact
- ✗ Does NOT approve translations

**Reviewer Agent** (`agents/reviewer.py`):
- ✓ Evaluate translation quality (correctness, completeness, fluency)
- ✓ Provide actionable feedback
- ✓ Decide APPROVED or NEEDS_REVISION
- ✗ Does NOT rewrite translations directly

**Workflow** (`workflow/translation_chain.py`):
- ✓ Orchestrates agent interactions
- ✓ Manages handoff between agents
- ✓ Enforces revision limits
- ✓ Tracks metrics

**Gemini Provider** (`providers/gemini.py`):
- ✓ Abstracts Gemini API calls
- ✓ Handles API key management
- ✓ Extracts usage metadata
- ✓ Provides structured outputs

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone the repository**:
   ```bash
   cd agent-chain
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv .venv
   
   # Linux/macOS:
   source .venv/bin/activate
   
   # Windows:
   .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   GEMINI_MODEL=gemini-flash-latest
   MAX_REVISIONS=3
   ```

---

## 🎮 Usage

### Run the Demo

Compare single-agent vs multi-agent approaches:

```bash
python main.py
```

This will:
1. Translate an example text (English → Hindi)
2. Run both single-agent and multi-agent approaches
3. Display translations, quality scores, and metrics
4. Save detailed results to `comparison_results.json`

### Expected Output

```text
========================================================================
  MULTI-AGENT TRANSLATION WORKFLOW DEMO
========================================================================

Original Text (English):
  Artificial intelligence is revolutionizing the way software developers
  build applications, enabling them to create more intelligent and
  responsive systems.

Target Language: Hindi

🚀 Starting translation comparison...

========================================================================
SINGLE AGENT APPROACH STARTED
========================================================================

[SINGLE AGENT] Translating and self-reviewing...
Translation: कृत्रिम बुद्धिमत्ता...
Self-review score: 8/10
LLM calls: 1
Execution time: 2.45s
========================================================================

========================================================================
MULTI-AGENT WORKFLOW STARTED
========================================================================

[TRANSLATOR AGENT] Creating initial translation...
Translation: कृत्रिम बुद्धिमत्ता...

[REVIEWER AGENT] Reviewing translation...
Review status: NEEDS_REVISION
Review score: 7/10
Feedback:
  - Use more natural Hindi expression for "revolutionizing"
  - Improve fluency in the second clause

[HANDOFF] Sending feedback to Translator Agent...
Revised translation: कृत्रिम बुद्धिमत्ता...

[REVIEWER AGENT] Reviewing translation...
✓ Translation APPROVED
Review score: 9/10

WORKFLOW COMPLETED: APPROVED
Final score: 9/10
Revisions: 1
LLM calls: 4
Execution time: 5.12s
========================================================================

📊 METRICS COMPARISON
--------------------------------------------------------------------------------
Metric                         Single-Agent             Multi-Agent
--------------------------------------------------------------------------------
Execution Time                 2.450s                   5.120s
LLM Calls                      1                        4
Revisions                      -                        1
Total Tokens                   1,245                    3,876
Final Score                    8/10                     9/10
Final Status                   N/A                      APPROVED
```

---

## 🧪 Testing

Run the test suite:

```bash
pytest
```

Run with verbose output:

```bash
pytest -v
```

Run specific test file:

```bash
pytest tests/test_workflow.py
```

Run with coverage:

```bash
pytest --cov=. --cov-report=html
```

### Test Coverage

The test suite includes:

- ✅ **Artifact tests** (`test_artifacts.py`) - Data models, validation, state management
- ✅ **Agent tests** (`test_agents.py`) - Translator and Reviewer with mocked LLM calls
- ✅ **Workflow tests** (`test_workflow.py`) - Full orchestration scenarios:
  - Scenario 1: Immediate approval
  - Scenario 2: One revision then approval
  - Scenario 3: Maximum revisions reached

All tests use **mocked Gemini API calls** - no real API key required for testing.

---

## 📊 Single-Agent vs Multi-Agent Comparison

### Single-Agent Approach

**How it works**:
- Single LLM call performs translation + self-review in one prompt
- Fast and cost-effective
- No independent validation

**Use when**:
- Task is straightforward
- Speed and cost are priorities
- Independent validation not critical
- Risk of errors is low

### Multi-Agent Approach

**How it works**:
- Translator Agent creates translation
- Reviewer Agent independently evaluates
- Feedback loop enables iterative improvement
- Explicit approval gate

**Use when**:
- Quality is critical
- Independent validation needed
- Errors are expensive
- Task benefits from specialized roles
- Iterative refinement valuable

### Typical Metrics Comparison

| Metric | Single-Agent | Multi-Agent | Difference |
|--------|--------------|-------------|------------|
| LLM Calls | 1 | 2-8 | +100-700% |
| Latency | Low | Medium-High | +100-300% |
| Token Usage | Baseline | 2-4x baseline | +100-300% |
| Quality Score | 7-8/10 | 8-9/10 | +1-2 points |
| Consistency | Variable | Higher | More reliable |
| Cost | $ | $$-$$$ | +100-300% |

**Key Insight**: Multi-agent trades cost and latency for quality and reliability through independent validation.

---

## 🔧 Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GEMINI_API_KEY` | ✅ Yes | - | Google Gemini API key |
| `GEMINI_MODEL` | ❌ No | `gemini-flash-latest` | Model to use (see options below) |
| `MAX_REVISIONS` | ❌ No | `3` | Maximum revision iterations |

### Model Selection

- **gemini-flash-latest**: Latest Flash model (recommended - always updated)
- **gemini-pro-latest**: Latest Pro model (higher quality, slower)
- **gemini-flash-lite-latest**: Latest lightweight Flash model
- **gemini-3-flash-preview**: Preview of Gemini 3 Flash
- **gemini-3.1-pro-preview**: Preview of Gemini 3.1 Pro

**Note:** Using `-latest` suffixes ensures you always get the most current stable version without code changes.

---

## 📁 Project Structure

```text
agent-chain/
├── agents/                    # Agent implementations
│   ├── __init__.py
│   ├── translator.py         # TranslatorAgent
│   └── reviewer.py           # ReviewerAgent
├── models/                    # Data models
│   ├── __init__.py
│   ├── artifacts.py          # TranslationArtifact, ReviewResponse
│   └── metrics.py            # MetricsCollector
├── providers/                 # LLM provider abstraction
│   ├── __init__.py
│   └── gemini.py             # GeminiProvider
├── workflow/                  # Orchestration
│   ├── __init__.py
│   └── translation_chain.py  # Multi-agent workflow
├── comparison/                # Single vs Multi comparison
│   ├── __init__.py
│   └── single_vs_multi.py    # Comparison utilities
├── examples/                  # Example scripts
│   └── translation_demo.py   # Demo (same as main.py)
├── tests/                     # Test suite
│   ├── __init__.py
│   ├── test_artifacts.py
│   ├── test_agents.py
│   └── test_workflow.py
├── .env                       # Environment config (not in git)
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── requirements.txt          # Python dependencies
├── main.py                   # Demo entry point
├── README.md                 # This file
├── INSTRUCTIONS.md           # Project requirements
└── AGENT.md                  # Implementation guidelines
```

---

## 🔑 Key Concepts Demonstrated

### 1. Agent Specialization
Each agent has a single, clear responsibility:
- Translator: Translation creation/revision only
- Reviewer: Evaluation only
- Workflow: Orchestration only

### 2. Shared Context
The `TranslationArtifact` serves as shared state between agents, containing:
- Original text and languages
- Current translation
- Revision history
- Review status and feedback

### 3. Explicit Handoff
Workflow explicitly passes the artifact between agents:
```python
# Translator creates/revises
artifact, usage = translator.translate(artifact)

# Reviewer evaluates
review, usage = reviewer.review(artifact)

# Update artifact with feedback
artifact.update_from_review(review)

# Handoff back to translator if needed
if review.status == NEEDS_REVISION:
    artifact, usage = translator.translate(artifact)
```

### 4. Feedback Loop
Reviewer provides actionable feedback that translator uses for revision:
- "Use more natural expression for X"
- "Improve fluency in clause Y"
- "Fix grammar issue with Z"

### 5. Termination Conditions
Workflow terminates on:
- ✅ **APPROVED**: Reviewer accepts translation (score ≥ 8)
- ⚠️ **MAX_REVISIONS_REACHED**: Revision limit exceeded

---

## 📈 Metrics & Observability

### Collected Metrics

1. **Execution Time**: Wall-clock time from start to finish
2. **LLM Call Count**: Number of Gemini API calls
3. **Token Usage**: Prompt, completion, and total tokens
4. **Revision Count**: Number of translation revisions
5. **Quality Score**: Final reviewer score (0-10)

### Cost Calculation

Token usage is captured from Gemini API metadata. Cost calculation requires current pricing data and is marked as "unavailable" if pricing cannot be reliably determined.

**Note**: Actual costs depend on:
- Model used (flash vs pro)
- Token counts (varies by language and complexity)
- Current Gemini API pricing

---

## ⚠️ Limitations

1. **API Dependency**: Requires active Gemini API key and internet connection
2. **Model Nondeterminism**: LLM outputs can vary between runs
3. **Language Support**: Quality varies by language pair and model training
4. **JSON Parsing**: Reviewer responses parsed from JSON - may fail on malformed output (has fallback)
5. **No Human-in-the-Loop**: Fully automated - no manual intervention between iterations
6. **Simple Review Criteria**: Uses generic quality metrics (could be more domain-specific)
7. **No Persistent State**: Artifacts not saved between runs

---

## 🚀 Future Improvements

### Near-Term
- [ ] Add human-in-the-loop approval gate
- [ ] Support multiple reviewers with voting
- [ ] Configurable review criteria per use case
- [ ] Persistent artifact storage (database)
- [ ] More language pairs and domain-specific models
- [ ] Structured JSON mode for more reliable parsing

### Long-Term
- [ ] Distributed tracing (OpenTelemetry)
- [ ] Evaluation datasets with benchmarks
- [ ] Cost optimization strategies
- [ ] A/B testing framework for prompt engineering
- [ ] Multi-turn context (conversational translation)
- [ ] Support for other LLM providers (OpenAI, Anthropic)
- [ ] Web UI for interactive translation
- [ ] Batch processing for multiple documents

---

## 🤝 Contributing

This is a learning project demonstrating agentic AI concepts. Contributions are welcome!

Areas for contribution:
- Additional test coverage
- Support for more languages
- Alternative LLM providers
- Performance optimizations
- Documentation improvements

---

## 📄 License

This project is for educational purposes.

---

## 🙏 Acknowledgments

This project demonstrates concepts from:
- **Agentic AI**: Specialized agents with clear responsibilities
- **Multi-agent systems**: Agent collaboration and handoff patterns
- **Shared context**: State management across agent boundaries
- **Iterative refinement**: Feedback loops for quality improvement

Built with:
- [Google Gemini](https://ai.google.dev/) - LLM provider
- [Pydantic](https://docs.pydantic.dev/) - Data validation
- [pytest](https://pytest.org/) - Testing framework

---

## 📚 Learn More

Related documentation:
- [INSTRUCTIONS.md](INSTRUCTIONS.md) - Detailed project requirements
- [AGENT.md](AGENT.md) - Implementation guidelines and phases

For questions or issues, please check existing documentation first.
