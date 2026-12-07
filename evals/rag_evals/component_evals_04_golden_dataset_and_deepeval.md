# RAG Component Evals, Part 4: Building the Golden Dataset and DeepEval Basics

[Part 1: Setup and retriever](component_evals_01_project_and_retriever.md) · [Part 2: Retriever metrics](component_evals_02_retriever_metrics.md) · [Part 3: Contextual recall and precision](component_evals_03_contextual_recall_precision.md) · **Part 4 of 7: Golden dataset and DeepEval** · [Part 5: Running and improving](component_evals_05_running_and_improving.md) · [Part 6: Generator metrics](component_evals_06_generator.md) · [Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md)

---

## Four ways to build the golden dataset (question + ideal answer)

### 1. Hand-authored (best quality)

Someone who **knows the data** writes each entry.

**Example:** the course teacher knows the RAG triad was covered in session 8. They open session 8's chunks, find the 20–30 that mention it, and combine them into an ideal answer. Then they repeat that for 50 questions.

| ✅ | ❌ |
|---|---|
| Human judgment, so the fewest errors | **Not scalable**: tiring for the author, and costly if you hire someone |

### 2. LLM-assisted drafting + human review

Give the transcripts to an LLM (e.g. Claude) with clear instructions: *"I'm evaluating a RAG retriever with contextual precision and recall. Create a golden dataset with columns `question` and `ideal_answer`, using only these transcripts."*

- Generate questions **a few at a time**, not 100 in one go. For example, build up 15 questions one by one.
- **Human review is mandatory.** Read each ideal answer and ask: *"Was this actually taught?"* The LLM may slip in things it knows from the internet rather than the transcripts. Remove those.

| ✅ | ❌ |
|---|---|
| Less cost, time and effort | Higher chance of errors, so it needs careful review |

### 3. DeepEval's Synthesizer

DeepEval has a `Synthesizer` module that generates goldens from your documents: load → chunk → pass chunks to the synthesizer, with an LLM and formatting instructions. The output is JSON with an id, question, ideal answer and source.

The questions it produced on lecture transcripts were often a **poor fit**:

| Generated question | Problem |
|---|---|
| "What grade-school math problems does the GSM8K dataset contain for model training?" | Fine |
| "Assess methodologies to validate LLMs' robustness against adversarial exploits and misinformation generation" | No student asking a doubt talks like this; it's over-formal |
| "Is the platform's success criteria to evaluate UPSC answers exactly as human experts do?" | About the *details of an example*, not the course's actual topic |

The synthesizer doesn't know **which topics matter** or **how real users phrase doubts**. It also can't fill in the source (which session) by itself. It's usable, but it needs human review like any LLM-generated data.

### 4. Production logs

Once the app is live, interactions with **positive signals** (👍) are good candidates for golden entries, since the retriever and chatbot clearly worked there.

This can't be the *first* source, because you need a dataset before launch. It's a great way to **keep growing** the dataset.

### What a good golden dataset looks like

Questions should sound like **real users**:

- "What is an online eval and how is it different from an offline eval?"
- "What's faithfulness vs groundedness?"
- "How do I know if my eval is reference-based or reference-free?"
- "Why can't we test LLM apps the same way we test normal software?"

Ideal answers should be **taken from the knowledge base**, written as **atomic claims**, and **human-checked**.

Save it as `goldens/retriever_goldens.json` with rows G01–G15.

---

## DeepEval: the three building blocks

Every DeepEval eval has the same structure:

| Building block | What it is |
|---|---|
| **`LLMTestCase`** | **One row** of the golden dataset |
| **Metric** | What to score it on, e.g. `AnswerRelevancyMetric`, `ContextualPrecisionMetric`, `ContextualRecallMetric` |
| **`evaluate()`** | Runs the metric(s) on the test case(s) and returns scores |

```python
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import AnswerRelevancyMetric

test_cases = [
    LLMTestCase(input="What is the capital of France?",
                actual_output="The capital of France is Paris."),
    LLMTestCase(input="...", actual_output="..."),
]

metric = AnswerRelevancyMetric(
    model="gpt-4.1",       # the judge LLM
    threshold=0.7,         # score below this → test case FAILS
    include_reason=True,   # explain why it passed or failed
)

evaluate(test_cases=test_cases, metrics=[metric])
```

### `LLMTestCase` fields

| Field | Meaning |
|---|---|
| `input` | The question |
| `actual_output` | What the app/generator answered |
| `expected_output` | The ideal answer from the golden dataset |
| `retrieval_context` | The chunks the retriever returned |

### Metric settings

- **`model`**: which LLM acts as the judge.
- **`threshold`**: the pass/fail cut-off. For example, with threshold 0.7, a test case scoring 0.5 **fails**.
- **`include_reason`**: the judge explains its verdict. Read these reasons to see *why* cases fail.

**Next:** [Part 5: Running the retriever eval and improving it](component_evals_05_running_and_improving.md)
