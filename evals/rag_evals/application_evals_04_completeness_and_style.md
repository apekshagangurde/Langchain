# RAG Application Evals, Part 4: Completeness and Style with G-Eval

[Part 1: Judgment-based metrics](application_evals_01_judgment_metrics_and_geval.md) · [Part 2: How G-Eval works](application_evals_02_how_geval_works.md) · [Part 3: Setup and correctness](application_evals_03_quality_metrics_with_geval.md) · **Part 4: Completeness and style**

Same `eval_application.py` and golden dataset as Part 3. Each new quality metric is just **one more `GEval` object** added to the `metrics` list.

---

## 2. Completeness

**Question:** does the answer cover **every point** of the ideal answer?

**Example:** the ideal answer has 3 points (A, B, C). The generated answer covers only A and B → the judge gives something like **6.5/10**.

Same setup: just add a second `GEval` metric (name "Completeness", its own evaluation steps and rubric) and pass `metrics=[correctness, completeness]`.

### Run 1: completeness 0.68 (only 5/15 passed)

**Failure reason:** the **generator prompt** said *"keep the answer clear and concise"* and *"answer only from the context"*. It was restricted to short answers, so it skipped parts.

### Fix: prompt engineering on the generator

Added to the generator's system prompt:
> *Answer thoroughly: identify every distinct part of the question and cover each one, and include all the relevant points the context provides for answering it. If the question has multiple parts or the concept has multiple components, address all of them rather than stopping at the first.*

It still answers **only from the context** (no inventing), but it no longer skips parts.

### Run 2: completeness 0.75 (14/15 passed)

Failures dropped from **10 to 1**.

---

## 3. Style

**Question:** does the answer sound like the course's teaching style?

**No ideal answer is needed.** Describe the style clearly in the evaluation steps and rubric, and the judge compares each answer against that description.

**Evaluation steps (the style, written down):**
- Reward an **intuitive, explanatory tone**: plain language, the **idea explained before** any formula or jargon, technical terms briefly unpacked.
- Reward a **direct, conversational register** that addresses the student like a lecturer would, not a dry, formal textbook tone.
- Reward a **concrete example, analogy, or "why it matters"** framing.

**Rubric:**

| Score | Outcome |
|---|---|
| 9–10 | Clearly in the teaching voice: intuitive, conversational, explains before formalizing |
| 5–8 | Reasonably clear, but somewhat flat, formal or textbook-like |
| 0–4 | Dry, stiff, jargon-heavy or robotic; doesn't read like teaching |

### Run 1: style 0.54

As expected, the generator was never told what the style is.

### Two fixes

**1. Generator prompt:** describe the style.
> *Write in flowing conversational prose, the way a teacher explains something out loud, not as a bulleted or numbered list. Only use a list when the question genuinely calls for enumeration. Explain the intuition first in plain language and briefly unpack any technical terms you use.*

**2. Fix an over-correction in the style metric.** The failure reasons kept saying *"no analogy or example"*. The rubric had made analogies look **mandatory**, but not every answer needs one. Added:
> *An analogy or concrete example is a bonus when the concept is abstract, but a clear, direct, well-explained answer is fully acceptable.*

### Run 2: style ~0.74 (9/15 passed)

Good enough. Pushing style much higher risks hurting **other metrics** (e.g. faithfulness, if the bot starts embellishing). A threshold of **0.7 is harsh** for style; **0.6** is reasonable.

---

## Results summary

| Metric | Before | After | What fixed it |
|---|---|---|---|
| Correctness | 0.66 (8/15) | **0.84 (14/15)** | Tighter evaluation steps + rubric (the **eval** was too strict) |
| Completeness | 0.68 (5/15) | **0.75 (14/15)** | Generator prompt: "answer every part" (the **app** was too terse) |
| Style | 0.54 | **~0.74 (9/15)** | Generator prompt describes the style + removed the over-strict analogy rule (**both**) |

**Workflow for every metric:** run → read the **failure reasons** → decide whether the **app** or the **eval** is wrong → fix it → re-run.

**Prompt engineering matters.** Small, targeted changes to the generator's system prompt moved these scores a lot.

---

## Beyond these three

G-Eval can build **any judgment-based custom metric**: **helpfulness, coherence, tonality**, and the **safety** metrics. DeepEval's G-Eval documentation page lists examples. The method is always the same: name + evaluation steps (or criteria) + rubric + evaluation params + threshold.

## Where the eval suite stands

```
Component level:   ✅ Retriever, generator
Pipeline level:    ✅ RAG triad
Application level: ✅ Quality: correctness 0.84, completeness 0.75, style ~0.74
                   ⬜ Safety, ops
Then:              ⬜ Regression testing, online evals
```

**Next:** [Safety evals, Part 1: LLM safety basics](safety_evals_01_llm_safety.md)
