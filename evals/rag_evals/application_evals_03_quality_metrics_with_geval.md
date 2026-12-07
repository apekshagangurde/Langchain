# RAG Application Evals, Part 3: G-Eval Setup and Correctness

[Part 1: Judgment-based metrics](application_evals_01_judgment_metrics_and_geval.md) · [Part 2: How G-Eval works](application_evals_02_how_geval_works.md) · **Part 3: Setup and correctness** · [Part 4: Completeness and style](application_evals_04_completeness_and_style.md)

G-Eval is now applied to the three **application-quality** metrics of the doubt-solver. All three go in one file, `evals/eval_application.py`, and run on the full RAG pipeline.

---

## Correctness vs faithfulness

| | Means | Judged against |
|---|---|---|
| **Faithfulness** | The answer comes from the **retrieved context** (what the course taught) | The context |
| **Correctness** | The answer is **factually right in the world** (textbook / Google level) | A correct reference answer |

Four possible combinations:

| | Correct | Incorrect |
|---|---|---|
| **Faithful** | ✅ Ideal | The course taught something wrong and the bot repeated it faithfully |
| **Unfaithful** | The bot ignored the context and answered from its training knowledge (and happened to be right) | ❌ Hallucinated *and* wrong |

The goal is **both faithful and correct**.

---

## Golden dataset (`goldens/correctness_goldens.json`)

15 rows: **question + ideal answer** (+ which session covered it). Written by a **human expert**. "Correct" means **correct by world standards**, not just "what was taught".

The same dataset is reused for completeness. Style needs **no reference answer** at all.

---

## The eval file (`evals/eval_application.py`)

```python
from deepeval import evaluate
from deepeval.metrics import GEval
from deepeval.metrics.g_eval import Rubric
from deepeval.test_case import LLMTestCase, SingleTurnParams
from src.rag_pipeline import RAGPipeline

JUDGE_MODEL, THRESHOLD = "gpt-4o-mini", 0.7
goldens = json.load(open("goldens/correctness_goldens.json"))
pipeline = RAGPipeline()

test_cases = []
for g in goldens:                                   # 15 questions
    answer, _ = pipeline.run(g["question"])
    test_cases.append(LLMTestCase(
        input=g["question"],
        actual_output=answer,                       # from the RAG pipeline
        expected_output=g["ideal_answer"],          # from the golden dataset
    ))

correctness = GEval(
    name="Correctness",
    evaluation_steps=[...],                         # written by us (see below), not `criteria`
    rubric=[...],                                   # scoring bands (see below)
    evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT,
                       SingleTurnParams.EXPECTED_OUTPUT],
    model=JUDGE_MODEL, threshold=THRESHOLD,
    strict_mode=False,                              # keep the probability-weighted score
)
evaluate(test_cases=test_cases, metrics=[correctness])
```

Run it with `python3 -m evals.eval_application`.

### `criteria` vs `evaluation_steps`

| You pass | G-Eval does | Consistency |
|---|---|---|
| `criteria` (one line) | Generates the steps itself with chain-of-thought, **on every run** | Steps can be worded differently each time, which adds variance |
| `evaluation_steps` (your list) | **Skips the CoT step**, using your exact steps every time | No variation in the rules |

**When to use which:**
- **Starting out** (you don't yet know where the app fails): pass **criteria** and let the LLM draft the steps.
- **After 2–3 runs** (you've read the failure reasons and know what matters): write your **own evaluation steps**.

### `strict_mode`

- `False` (keep this): the probability-weighted score is used (e.g. 7.84).
- `True`: no weighting; the judge's raw integer is used (8 is 8).

### `rubric`: take control of the scoring too

Evaluation steps say **what to check**. A rubric says **how many points each outcome gets**. Without a rubric, the judge decides the scoring on its own. With one, the evaluation becomes even more deterministic.

```python
rubric=[
    Rubric(score_range=(0, 4),  expected_outcome="Contains a clear factual error."),
    Rubric(score_range=(5, 8),  expected_outcome="Mostly correct, a couple of minor inaccuracies."),
    Rubric(score_range=(9, 10), expected_outcome="All claims are factually correct."),
]
```

**Good practice:** once you understand your eval, provide **both** evaluation steps and a rubric.

---

## 1. Correctness

### Run 1: 0.66 (8/15 passed)

Reading the **failure reasons** showed a pattern. The golden answers were written very thoroughly by an expert. The bot's answers were **correct but shorter**, covering about 70% of the points. The judge treated "less coverage" as "incorrect", even though the steps already said *"do not penalize omitted information"*.

That's mixing **correctness** (are the statements true?) with **completeness** (are all the points there?).

### Fix: tighter steps + a rubric

Evaluation steps:
1. Compare **only the factual claims** in the actual output against the expected output.
2. A claim is wrong **only if it contradicts** the expected output or is factually false.
3. A factually accurate answer **must score at least 9** even if it's shorter, less detailed, or covers fewer points. **Don't deduct for brevity**, missing elaboration, fewer examples or omitted points.

Plus the 0–4 / 5–8 / 9–10 rubric above.

### Run 2: 0.84 (14/15). Run 3: 0.83 (14/15)

The re-run moved by just **1 point**, and the **same test case (#7)** failed both times. That's G-Eval doing its job: **deterministic, low-variance scores**.

Correctness could be pushed higher by improving the retriever or generator, but that's a separate exercise. The point here is **measuring** it.

**Next:** [Part 4: Completeness and style](application_evals_04_completeness_and_style.md)
