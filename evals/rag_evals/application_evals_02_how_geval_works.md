# RAG Application Evals, Part 2: How G-Eval Works

[Part 1: Judgment-based metrics and why G-Eval exists](application_evals_01_judgment_metrics_and_geval.md) · **Part 2: How G-Eval works** · [Part 3: Setup and correctness](application_evals_03_quality_metrics_with_geval.md) · [Part 4: Completeness and style](application_evals_04_completeness_and_style.md)

**The problem from Part 1:** asking an LLM judge directly for a 0–10 score gives **high-variance** results, for two reasons:
1. The **criteria is a vague one-liner**, so the judge reads it differently on each call.
2. The **score is a single sampled token**, so it flips between 7 and 8 from run to run.

G-Eval fixes each one with one innovation.

---

## The G-Eval steps

### Step 1: You provide the metric name and a high-level criteria

| Input | Example |
|---|---|
| Metric name | Correctness |
| Criteria | "Compare the actual answer against the expected answer and decide how factually correct it is." |

### Step 2: The judge turns the criteria into evaluation steps with chain-of-thought

The judge LLM (the paper found **GPT-4** works best) uses **chain-of-thought (CoT)**, thinking step by step, to break the one-line criteria into **4–5 exact evaluation steps**.

That's the **rulebook / constitution** for measuring correctness. Every later evaluation follows it.

Example evaluation steps for correctness:

1. Compare **only the factual claims** in the actual output against the expected output.
2. A claim is wrong **only if it contradicts** the expected output or is factually false.
3. A factually accurate answer scores high **even if it's shorter** or covers fewer points.
4. **Don't deduct for brevity** or omitted points. Only wrong statements count.
5. **Additional correct information must never lower the score.**

### Step 3: Build the judge prompt

```
You are an evaluator scoring the correctness of an AI-generated answer.
Judge the actual output against the expected output using the evaluation steps below.

Evaluation steps:
1. Compare only the factual claims in the actual output against the expected output.
2. ...

Scoring rubric:
- 9–10: <what a fully correct answer looks like>
- 5–8:  <partly correct>
- 0–4:  <mostly wrong>

Question: {input}
Expected output: {expected_output}
Actual output: {actual_output}

Give a score from 0 to 10.
```

The **evaluation steps** plus the **scoring rubric** leave the judge little room to "use its own brain". It just follows the rules, so its behavior becomes **much more deterministic**.

**→ This fixes reason 1** (vague criteria).

### Step 4: Probability-weighted score instead of a single token

This is G-Eval's second, and main, innovation.

---

## The probability-weighted score

### How an LLM picks its next token

The model's final layer has one node per token in its vocabulary (say 10,000: words, digits, punctuation). For each position it assigns a **probability to every token**, prints the most likely one, appends it to the input, and repeats. This is called **auto-regressive** generation.

When the prompt says *"give a score from 0 to 10"*, most of the probability goes to the **digit tokens 0–10**. Words like "the" or "with" get very low probabilities, because they can't be a valid answer.

### The calculation

1. Take the **top-k tokens** (e.g. top 5) with their probabilities. Looking at all 10,000 would be too much compute; LLM APIs let you see the top-k.

| Token | Probability |
|---|---|
| 8 | 0.70 |
| 7 | 0.20 |
| 9 | 0.05 |
| "the" | 0.01 |
| ":" | … |

2. **Drop non-numeric tokens** ("the", ":").
3. **Normalize** so the remaining probabilities sum to 1. They sum to 0.95, so divide each by 0.95:

| Score | Probability | Normalized |
|---|---|---|
| 8 | 0.70 | 0.737 |
| 7 | 0.20 | 0.211 |
| 9 | 0.05 | 0.053 |

4. **Weighted average:** 8 × 0.737 + 7 × 0.211 + 9 × 0.053 ≈ **7.84**

| Method | Score |
|---|---|
| Normal LLM output (highest-probability token) | **8** |
| G-Eval (probability-weighted) | **7.84** |

### Why this is stable

Normal output takes only the winning token and ignores how sure the model was about 7 and 9. G-Eval **factors in all of them**.

If the model's confidence shifts slightly on the next run, the weighted score moves a little (e.g. 7.84 → 7.9 or 7.4). It **doesn't jump from 6 to 8**.

The paper shows the same effect: standard output **3**, weighted score **2.59**.

**→ This fixes reason 2** (unstable single token).

### Step 5: Normalize and apply a threshold

Divide by 10 to get a 0–1 score: 7.84 → **0.784**. Compare it with the threshold (e.g. **0.7**):

- ≥ 0.7 → **pass** (the answer is correct)
- < 0.7 → **fail**

---

## G-Eval in one line

**G-Eval is still LLM-as-a-judge**, with two innovations:

| Innovation | Fixes |
|---|---|
| **CoT turns the criteria into evaluation steps** (+ a rubric) → a clear rulebook on every call | The judge reading a vague criteria differently each time |
| **Probability-weighted score** from top-k token probabilities (instead of the raw token) | Scores jumping between runs |

Result: **stable, reliable scores** across repeated runs, which is why G-Eval generally beats plain LLM-as-a-judge.

> **Interview answer, "What's special about G-Eval?"** It's LLM-as-a-judge with two upgrades: chain-of-thought generated evaluation steps (a rulebook instead of a one-line criteria), and a probability-weighted score over the top score tokens instead of trusting the single output token. Together they cut the run-to-run variance.

---

## G-Eval in DeepEval

Correctness has **no built-in metric** in DeepEval (unlike recall, precision, faithfulness…). Use the **`GEval`** class instead:

```python
from deepeval import evaluate
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

test_case = LLMTestCase(
    input="What is precision?",
    actual_output="...",          # from the RAG app
    expected_output="...",        # from the golden dataset
)

correctness = GEval(
    name="Correctness",                                   # step 1: metric name
    criteria="Compare the actual answer against the expected answer "
             "and decide how factually correct it is.",   # step 1: criteria
    evaluation_params=[                                   # which fields the judge sees
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.EXPECTED_OUTPUT,
    ],
    model="gpt-4o-mini",          # any GPT-4-class model
    threshold=0.7,
)

evaluate(test_cases=[test_case], metrics=[correctness])
```

When it runs, DeepEval does **everything automatically**:

```
criteria → evaluation steps (CoT) → judge prompt → top-k token probabilities
→ normalize → weighted average → ÷ 10 → compare with threshold → pass / fail
```

You only provide the **name, criteria, fields, model and threshold**.

**Next:** [Part 3: G-Eval setup and correctness](application_evals_03_quality_metrics_with_geval.md) · Hands-on trace demo: [`evals/geval_trace_demo/`](../geval_trace_demo/)
