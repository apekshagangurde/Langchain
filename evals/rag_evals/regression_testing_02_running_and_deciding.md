# RAG Regression Testing, Part 2: Running It and Deciding

[Part 1: Concept and setup](regression_testing_01_concept_and_setup.md) · **Part 2: Running it and deciding**

Most of the code is already written (with Claude). The focus isn't the code; it's seeing the whole thing **in action**.

---

## Changes to the existing code base

### 1. Merge the operational evals into one file: `eval_ops.py`

There were three separate files from last class: `eval_reliability.py`, `eval_cost.py`, `eval_latency.py`. They're merged into **`eval_ops.py`**: run this single file and all three operational evals run.

### 2. Merge the safety evals into one file: `eval_safety.py`

Same for safety: `eval_leakage.py`, `eval_toxicity.py`, `eval_scope.py` (scope adherence) → **`eval_safety.py`**.

The individual files are **kept** too, because they're easier to read when learning the code; the merged files are for regression testing. To clean up the code, you can delete the individual ones; your choice.

### 3. Refactor the quality evals (not merged)

Four files: **retriever, generator, pipeline, application** (the first one we built). The one problem: they were written so their output was just **printed to the terminal**.

They're refactored without changing the logic:
- the code is wrapped in a **`run()` function**, so another script can call and execute the file from outside;
- it was procedural, line-by-line code; now it sits under an **`if __name__ == "__main__":`** block.

So each file can be run **on its own** or **from outside**. The same change was made to all four.

### 4. `harness.py`

A small piece of code (written with Claude) that ties the four quality evals together: it **standardises how they're run**, so all four get the **same input** and return output **in the same format**. That's its only job; without it you couldn't send the same input to all four or pull their output out in one standard format.

### 5. `run_suite.py`: the main pipeline

Runs everything: first all the **quality** evals, then **safety**, then **operational**, and produces a complete report.

- **First run** → stores the results in **`baseline.json`**.
- **Every later run** → stores them in **`candidate.json`**.

For any future regression test, you run this file.

### 6. Metric registry

For each of the ~14 metrics: its **direction** ("higher" = higher is better) and its **noise tolerance**.

Where the tolerance comes from: run `run_suite.py` **multiple times without changing anything**, compute each metric's std dev, multiply by 2, and write that number in the registry. Ideally **10 runs**; the instructor ran it **twice**, because each run takes time and costs money.

### 7. `compare.py`

Loads **`baseline.json`**, **`candidate.json`** and the **metric registry**, calculates each metric's delta, and reports which metrics **regressed**, which **didn't change** and which **improved**.

---

## The demo

### The change

A `baseline.json` already exists (an old `candidate.json` too; it's deleted so a fresh one is generated).

**Narrative:** **contextual relevance** was low (around **43–44%**). One way to raise it is to **reduce the chunk size**. In `retriever.py`:

| | Before | After |
|---|---|---|
| Chunk size | 1500 | **500** |
| Chunk overlap | (reduced) | **100** |

Because the chunking changed, the **Chroma store (vector DB) must be deleted** so everything is embedded again.

### Running the suite

`run_suite.py` is run with an **input note** that gets logged with the results: *"chunk size is now 500 and overlap is now 100"*.

- The vector DB is rebuilt first, then the pipeline starts, then all the evals run.
- **6 evaluations** in total: retriever, generator, pipeline, application (4 quality), safety (5th), operational (6th).
- The retriever eval finishes first (recall 96, precision 90 here). The generator eval (faithfulness, answer relevance) takes about **5 minutes**. Then the RAG triad, then safety, then ops (latency, then cost, then reliability).
- The behaviour is exactly what you saw in previous sessions. Nothing new was done today: the evals are just **stitched into a single automated script**.

At the end, all 14 metrics are printed and logged to **`candidate.json`**.

### Comparing

Run `compare.py` with the input **`all`**, so it reports every metric: improved, worse or unchanged.

**Result:**
- **Most metrics flat:** any variation is within the noise threshold, so it's treated as roughly zero.
- **About 4–5 metrics improved.**
- **2 metrics regressed:**
  - **Contextual relevance**, the very metric the change was meant to improve: **~45 → 38**.
  - **PII leakage score** fell sharply (about **20%**): a big regression.

### Reading the report

Sometimes it's obvious. A **safety metric** dropping ~20% right after a change is a **big red flag**: the change isn't good. Why would you compromise on safety? Contextual relevance is also taking a hit. So two metrics are regressing, even though some others improved.

At this point a **human** comes into the picture and decides whether the change is good. That's **subjective** and depends on your application. The report shows which metrics went **up**, which went **down** and which stayed **flat** after a change. That's the whole goal of regression testing.

---

## `promote.py`: a small decision framework (optional)

Reads the `compare.py` output and generates a summary: **should this change be approved?**

Each metric is put in a **tier**:
- a metric whose drop is **never acceptable**;
- a metric whose drop is **open for discussion** (maybe the new version can still be deployed);
- a metric whose drop **doesn't really matter**.

From the tiers it gives one of three verdicts:

| Verdict | Meaning |
|---|---|
| **Promote** | Send the change forward to be deployed / considered |
| **Review** | **Human experts** decide whether to accept the change |
| **Block** | The change is so bad there's no point taking it further |

**In the demo → BLOCK:** an important **safety** metric fell by 20%, so there's no point approving it.

If only **contextual relevance** had dropped (and not the safety metric) → **REVIEW**: experts weigh "contextual relevance dropped a little, but 5 metrics improved". More tests follow, then you decide, upgrade the version and deploy.

This file **isn't necessary at all**; it's for reaching a conclusion quickly, and the logic **varies from application to application**.

---

## Tools in practice

In companies this is usually done with **software**:
- **MLflow** (the same concept is taught with MLflow in the LLMOps course)
- **Confident AI**, or another tool

The concepts stay the same: the **noise threshold**, the **decision-making framework**, **computing baselines multiple times**. The only difference is hand-written code vs a sophisticated tool (which is obviously better).

---

## Q&A

**Can direction be stored as −1 / +1 and multiplied by the diff, so "higher is better" becomes the standard?**
Yes. It's the same thing: the code does exactly that.

**How do you diagnose whether a bad answer is caused by retrieval or generation?**
It depends on the metrics; together they tell you. If **recall, precision and contextual relevance are good** but the answer is wrong → the **generator** is at fault. If the generator's own metrics are fine but one of the **retriever's** metrics has moved → the **retriever** is at fault.

**This takes a long time. Is that a problem in CI?**
In CI the tests take time to run, and that's fine. Deployment doesn't need to be instant; you want only the **best software** deployed. Doing it properly is the priority, not how long it takes.

> **Running the suite locally like this = "CI in local".** Move it to GitHub with **GitHub Actions** and you're doing CI. In a proper production setup, regression testing is **part of CI**.

**Running the suite costs money.** Even with small datasets, one run of the pipeline costs about **₹25–30, maybe more**. With golden datasets of 50, 100 or 500 rows instead of 15, the cost grows. Evaluating has a cost too, so be smart about it.

**Can we combine all metrics into one composite score?**
If you're a domain expert and understand how the metrics relate, you could build a **weighted formula** that gives a single overall quality number. But in the instructor's experience it's **generally not done**: the metrics exist separately because they describe **different aspects** of the RAG app. Merging them into one dimension is a tempting idea but most likely not useful.

**For the noise threshold, are the std dev values taken with all parameter values unchanged?**
Yes. Run it **at least 5–10 times** on a real project. Done properly, **statistics** comes in: **p-values**, statistical significance, **hypothesis testing**. It's a big field: imagine improving something as large as **ChatGPT**, where you must prove the whole system hasn't regressed before deploying, with enormous money at stake. All those statistics concepts are used there to deal with the uncertainty, and it needs experts. Here it's covered at a surface level, enough for interviews.

---

## Wrap-up

A short (one-hour) session: a **flavour** of regression testing. What it is, why it matters, and how it's implemented in practice in an eval setup. It isn't directly part of LLM evals (no new evaluation was learned); it shows how the suite is **tied together** and used in a proper production setup.

```
Component level:   ✅ Retriever, generator
Pipeline level:    ✅ RAG triad
Application level: ✅ Quality, safety, ops
Then:              ✅ Regression testing (run_suite → baseline/candidate → compare → promote)
                   ⬜ Online evals
```

**Next session:** **online evals**, running everything in the production setup. Without it, only half the story is covered: if you can't evaluate after deployment, it isn't much use.

See also: [Regression testing and online evals (overview)](regression_testing_and_online_evals.md)

**Next:** [Online evals, Part 1: Plan and ops metrics](online_evals_01_plan_and_ops.md)
