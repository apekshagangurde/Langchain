# RAG Component Evals, Part 2: Evaluating the Retriever

[Part 1: Setup and retriever](component_evals_01_project_and_retriever.md) · **Part 2 of 7: Retriever metrics** · [Part 3: Contextual recall and precision](component_evals_03_contextual_recall_precision.md) · [Part 4: Golden dataset and DeepEval](component_evals_04_golden_dataset_and_deepeval.md) · [Part 5: Running and improving](component_evals_05_running_and_improving.md) · [Part 6: Generator metrics](component_evals_06_generator.md) · [Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md)

The retriever works. Now the question is: **does it fetch the right context?**

---

## How a retriever fails

Suppose the vector DB holds chunks 1–100, and the question *ABC* can only be answered from chunks **1, 13 and 15**.

| Failure mode | Retrieved (k=5) | Problem |
|---|---|---|
| **1. Misses the right context** | 27, 28, 29, … | None of the needed chunks came back, so the generator has nothing to answer from |
| **2. Right context, but noisy** | 1, 15, 27, 28, 29 | 2 useful chunks plus 3 useless ones. The generator gets information *and* noise, so the answer quality drops |

Each failure mode gives one metric.

## The two metrics

| Metric | Measures | Formula | Example |
|---|---|---|---|
| **Recall** | How much of the correct context was fetched? (failure 1) | correct retrieved ÷ all correct chunks that exist | 5 correct chunks exist, 3 fetched → **3/5 = 0.6** |
| **Precision** | How much of what was fetched is useful? (failure 2) | correct retrieved ÷ total retrieved | 5 fetched, 2 useful → **2/5 = 0.4** |

The **ideal retriever has both close to 1**.

### The trade-off: k

Recall and precision pull against each other, especially through **k**:

- Recall is 3/5 with k=5. The quick fix is to raise **k to 10**. Now the 2 missing chunks probably come back too, so **recall ↑**.
- But now 10 chunks come back, and only 5 are correct, so **precision ↓** (5/10).

As recall approaches 1 by increasing k, precision approaches 0. Improving both at once takes more than tuning k: you also need better chunking, a better embedding model, re-ranking and so on.

---

## Recall and precision are reference-based evals

| Type | Needs a golden answer/dataset? |
|---|---|
| **Reference-based** | Yes |
| **Reference-free** | No |

To know whether recall is high, you must know **what the correct context is for each query**. That requires a **golden dataset**, which makes both metrics **reference-based**.

It's worth labelling every eval this way, because it tells you up front whether you need to build a golden dataset first.

---

## Method 1: golden dataset of chunk IDs (the textbook way)

**Golden dataset:** a question plus the **IDs of the chunks** that contain its answer.

| Question | Correct chunk IDs |
|---|---|
| What is regression testing? | 72, 89, 100 |
| What is the RAG triad? | 111, 120 |
| What are online evals? | 121, 130, 151 |
| … (~50 questions) | |

**Scoring, per question:**

| Question | Retrieved (k=5) | Recall | Precision |
|---|---|---|---|
| Regression testing | 72, 81, 89, 99, 100 | 3/3 = **1.0** | 3/5 = **0.6** |
| RAG triad | 1, 2, 3, 5, 120 | 1/2 = **0.5** | 1/5 = **0.2** |

Then **average over all questions** to get the retriever's mean recall and mean precision.

### Why this method doesn't work here

It's logical and widely taught, but for this app it breaks down:

**1. Building the dataset is brutal.** There are roughly **800 chunks**. For each question, someone has to read all 800 and mark which ones are relevant. Across 50 questions that's 50 × 800 chunk reads.

**2. Tuning invalidates it.** Say recall comes out at 0.65 and you want to improve it. One option is to change chunking from 750/100 to **1000/150**. But new chunk sizes give **different chunks** (maybe ~700 instead of ~800) with different IDs. The old golden dataset is now **void**, and that painful labelling has to be redone **every time a chunking parameter changes**.

Tuning is exactly what evals exist for, so a dataset that breaks on every tweak is bad engineering.

### When chunk-ID golden datasets *are* fine

They work when the documents are **cleanly separated** (doc 1 is very different from doc 2, and so on) and the **chunking parameters stay fixed** from the start. In that case the IDs stay valid.

The doubt-solver isn't like that. Lectures are related, and one topic can be explained in session 1 *and* session 5, so chunking will keep being tuned.

---

## The fix

Use a golden dataset that **doesn't depend on chunk IDs**: question + **ideal answer**, scored by an **LLM as a judge**.

**Next:** [Part 3: Contextual recall and precision](component_evals_03_contextual_recall_precision.md)
