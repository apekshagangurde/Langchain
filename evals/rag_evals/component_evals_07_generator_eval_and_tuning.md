# RAG Component Evals, Part 7: Running the Generator Eval and Tuning It

[Part 1: Setup and retriever](component_evals_01_project_and_retriever.md) · [Part 2: Retriever metrics](component_evals_02_retriever_metrics.md) · [Part 3: Contextual recall and precision](component_evals_03_contextual_recall_precision.md) · [Part 4: Golden dataset and DeepEval](component_evals_04_golden_dataset_and_deepeval.md) · [Part 5: Running and improving](component_evals_05_running_and_improving.md) · [Part 6: Generator metrics](component_evals_06_generator.md) · **Part 7 of 7: Generator eval and tuning** · Next level: [Pipeline evals (RAG triad)](pipeline_evals_rag_triad.md)

Part 6 defined faithfulness and answer relevancy. This part builds the golden dataset, runs the eval, and improves the generator.

---

## Building the faithfulness golden dataset

1. **Export every chunk** from the vector DB (Chroma) to a JSON file. Here that was **862 chunks**.
2. Give the JSON to an LLM (e.g. Claude): *"Create a dataset of question + golden context pairs."*
3. **One pair at a time:** generate a question and its context, **review it**, and only then add it to the file.
4. Repeat until there are **15 questions** → `goldens/faithfulness_dataset.json`.

Review works best when the reviewer **knows the content** (e.g. the person who taught it). The other options are the same as before: fully manual, or DeepEval's Synthesizer (with careful review).

---

## The eval script (`evals/eval_generator.py`)

Same structure as the retriever eval: **test cases + metrics + `evaluate()`**.

```python
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import FaithfulnessMetric, AnswerRelevancyMetric
from src.generator import generate

JUDGE_MODEL = "gpt-4o-mini"     # a stronger judge is better if budget allows
THRESHOLD = 0.7

goldens = json.load(open("goldens/faithfulness_dataset.json"))

test_cases = []
for g in goldens:
    context = g["golden_context"]
    test_cases.append(LLMTestCase(
        input=g["question"],                              # from the golden dataset
        actual_output=generate(g["question"], context),   # from the generator
        retrieval_context=[context],                      # golden context, NOT the retriever
    ))

metrics = [
    FaithfulnessMetric(model=JUDGE_MODEL, threshold=THRESHOLD, include_reason=True),
    AnswerRelevancyMetric(model=JUDGE_MODEL, threshold=THRESHOLD, include_reason=True),
]
evaluate(test_cases=test_cases, metrics=metrics)
```

Run it as a module from the project root: `python3 -m evals.eval_generator`

`evaluate()` runs test cases **in parallel**, not one by one, which is why it's fast.

---

## Results and improving the generator

| Run | Faithfulness | Answer relevancy |
|---|---|---|
| Baseline (simple prompt) | **0.91** | **0.73** |
| Refined system prompt (after 3–4 iterations) | **0.96** | **0.92** (14/15 passed) |

### Why faithfulness was high from the start

The generator is told: *"answer this question using this context."* Modern LLMs follow instructions very well, so the answer will very likely come from the context. **Scoring well on faithfulness is relatively easy.** Answer relevancy is the harder one.

### Levers for improving a generator

The retriever had several (chunk size, embedding model, re-ranker, k). The generator has essentially **two**:

1. **Switch to a better model** with stronger instruction-following.
2. **Improve the system prompt.** This matters a lot.

### How the prompt was refined

Run the eval → collect the **failed test cases and their reasons** → give them to an LLM → revise the prompt → run again. After 3–4 rounds, rules like these had been added:

- Use only information present in the context; don't add outside knowledge.
- **Don't strengthen or overstate claims.** If the context says two things differ, don't upgrade that into "two separate methods" or stronger wording.
- The context is an **informal lecture transcript**: synthesize and rephrase what's there.
- **Don't require the question's exact wording** to appear in the context before answering.

### Watch out for overfitting

Tuning the prompt too tightly to one small golden dataset can **overfit**: great scores on the test data, worse scores on new questions. The real check comes at the **pipeline level**, where the context comes from the real retriever instead of the golden dataset.

---

## Notes on LLM-as-judge

- **Same LLM for splitting claims and judging them?** That's fine. Each API call is independent and shares no context, so there's no reason to use two different models.
- **The judge can make mistakes** (false positives and negatives). But it makes the **same kind of mistakes on every run**, like a bad cricket pitch that's bad for both teams. Comparing two runs judged by the same judge is still fair.
- **Use the strongest judge you can afford.** Evals run on a small sample, not millions of users, so a powerful judge costs little.
- **The number of claims isn't a hyperparameter.** The judge decides how to split the answer.
- **Rate limits:** some models (e.g. GPT-5) limit how many parallel calls you can make, which clashes with DeepEval's parallel runs. Use a model without that limit (e.g. `gpt-4o-mini`) or adjust your account settings.
- **Open-source judges** are possible with DeepEval, but need some glue code.
- **Results are reproducible within a few points.** LLMs are probabilistic, so expect small run-to-run variation, not big jumps.

---

## Tracking experiments with Confident AI

Every prompt change is an experiment, so save each run with its scores and configuration.

**Confident AI** (made by the DeepEval team) can store DeepEval runs:

1. Create an account and a project, and copy its API key.
2. Run `deepeval view` and log in with that key.
3. The last run appears in the dashboard: pass/fail per test case (e.g. 14/15), the reason for each failure, and the per-row details. You can store the config (system prompt, chunk size…) alongside it.

It's the same idea as experiment tracking in MLflow. This is more LLMOps than evals, but it answers *"how do I keep track of all my prompt versions and their scores?"*

---

## Component level: done

| Component | Metrics |
|---|---|
| Retriever | Contextual recall, contextual precision |
| Generator | Faithfulness, answer relevancy |

**Next:** [Pipeline evals: the RAG triad](pipeline_evals_rag_triad.md)
