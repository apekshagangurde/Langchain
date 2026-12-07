# RAG Component Evals, Part 3: Contextual Recall and Contextual Precision

[Part 1: Setup and retriever](component_evals_01_project_and_retriever.md) · [Part 2: Retriever metrics](component_evals_02_retriever_metrics.md) · **Part 3 of 7: Contextual recall and precision** · [Part 4: Golden dataset and DeepEval](component_evals_04_golden_dataset_and_deepeval.md) · [Part 5: Running and improving](component_evals_05_running_and_improving.md) · [Part 6: Generator metrics](component_evals_06_generator.md) · [Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md)

Recall and precision still measure the same two failure modes. The difference here is **how** they're measured: against an **ideal answer**, using an **LLM as a judge**, instead of a list of chunk IDs.

---

## The new golden dataset: question + ideal answer

| Question | Ideal answer |
|---|---|
| What is regression testing? | A way to check whether the new version of the app is better than the previous one. It runs the eval suite against the app, and it can be used in CI. |
| What is the RAG triad? | A combination of three metrics: answer relevance, faithfulness and context relevance. |
| … (15 / 50 / 500 rows) | |

**The ideal answer is not "the correct answer from Google".** It's the answer **built from what's in the knowledge base**: someone finds the chunks that discuss the topic and combines them into one answer. It may not be the world's best definition, but it's what the lectures actually taught, and that's what the retriever should surface.

---

## Contextual recall (LLM as judge)

**Question:** do the retrieved chunks contain *everything* needed to produce the ideal answer?

**Steps for one question:**

1. Send the question to the retriever → it returns 5 chunks.
2. The **judge LLM** breaks the **ideal answer** into **claims** (atomic statements).
3. For each claim, the judge checks whether **any retrieved chunk** supports it.
4. Recall = claims supported ÷ total claims.

**Example 1:** *What is regression testing?* → retrieved 72, 81, 89, 99, 100

| Claim from the ideal answer | Found in |
|---|---|
| Checks if the new version is better than the previous one | chunk 72 |
| Runs the eval suite against the app | chunk 89 |
| Can be used in CI | chunk 100 |

All 3 claims are covered → **recall = 3/3 = 1.0**

**Example 2:** *What is the RAG triad?* → retrieved 1, 2, 3, 120, 5

| Claim | Found in |
|---|---|
| It's a combination of three metrics | not found |
| The metrics are answer relevance, faithfulness and context relevance | chunk 120 |

→ **recall = 1/2 = 0.5**

Repeat for every question and **average** the results.

### Why this beats chunk IDs

Change the chunk size from 750 to 1000 and the chunks get rebuilt. The **ideal answer stays exactly the same**: the information just moves into different chunks. The golden dataset is built **once** and reused across every experiment.

| Name | How it's computed |
|---|---|
| **Recall@k** | Programmatic, against labelled chunk IDs (Part 2's Method 1) |
| **Contextual recall** | LLM as judge, against an ideal answer (used here; the approach Ragas and DeepEval take) |

### Can the judge split claims badly?

Yes, it can happen. Two design choices keep the risk low:

1. **Write ideal answers as atomic claims.** Short, single-fact sentences are easy for an LLM to split.
2. **Use a strong judge model** with a well-written system prompt that it follows reliably.

---

## Contextual precision (LLM as judge)

**Question:** of the retrieved chunks, how many are **useful** and how many are **noise**?

There's no need to split into claims here. The judge looks at **each chunk on its own**:

```
System prompt for the judge:
Here is the question, the ideal answer, and one retrieved chunk.
Is this chunk relevant, i.e. does it contain information that helps
produce the expected answer? Answer yes or no, and give a reason.
```

Run it for each of the 5 chunks, labelling each one **relevant ✓** or **noise ✗**:

| Chunk | 72 | 81 | 89 | 99 | 100 |
|---|---|---|---|---|---|
| Judge | ✓ | ✗ | ✓ | ✗ | ✓ |

Simple precision = 3/5. Average over all questions.

### Precision should be rank-aware

Two retrievers each return 5 chunks, 2 relevant and 3 noise:

| Position | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **Case A** | ✓ | ✓ | ✗ | ✗ | ✗ |
| **Case B** | ✗ | ✗ | ✗ | ✓ | ✓ |

Plain precision is **2/5 for both**. But A is clearly better: it puts the useful chunks **at the top**, which is what you want to send to the generator.

**Contextual precision** (as in DeepEval) accounts for rank by computing precision **at each position**: "of the chunks seen so far, how many are relevant?"

| Position k | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Case A: precision@k | 1/1 | 2/2 | 2/3 | 2/4 | 2/5 |
| Case B: precision@k | 0/1 | 0/2 | 0/3 | 1/4 | 2/5 |

These values are then averaged. Case A gets a much higher score than case B.

> **Exact DeepEval formula:** it averages precision@k **only at the positions where a relevant chunk appears**:
> `contextual precision = (1 / #relevant) × Σ (precision@k × relevant_k)`
> Case A = (1/1 + 2/2) / 2 = **1.0**   Case B = (1/4 + 2/5) / 2 = **0.325**
> Same idea, ranking good chunks higher scores higher; the exact numbers differ.

So contextual precision captures **both** how much noise came back and **whether the good chunks are ranked first**.

---

## Summary

| Metric | Judge's job | Measures |
|---|---|---|
| **Contextual recall** | Split the ideal answer into claims; check that each is supported by some chunk | Did we fetch everything needed? |
| **Contextual precision** | Label each chunk relevant or noise; score with rank awareness | Is what we fetched useful, and ranked well? |

Both are **reference-based** (they need the ideal answer) and use an **LLM as a judge**, so they're no longer programmatic evals.

**Next:** [Part 4: Golden dataset and DeepEval](component_evals_04_golden_dataset_and_deepeval.md)
