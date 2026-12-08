# RAG Regression Testing, Part 1: Concept and Setup

**Part 1: Concept and setup** · [Part 2: Running it and deciding](regression_testing_02_running_and_deciding.md) · Previous: [Ops evals, Part 3: Cost and reliability](ops_evals_03_cost_and_reliability.md)

Source: CampusX, RAG evals series: regression testing session.

## Recap: where we are

Over the last 5–6 sessions we built a **RAG evaluation suite**: a bunch of evals that can evaluate any RAG application at three levels: **component, pipeline and application**. Along the way we explored about **14 different metrics** (faithfulness, answer relevance, safety metrics, operational metrics…).

Today: how to **run the whole suite from a single script**, get a summary of how the app is performing right now, and tell whether a change **improved things or broke something**. After this, one RAG evals session is left: **online evals** (evaluating in the production setup).

---

## What is regression testing?

**Regression** (plain English): *returning to a previous, less advanced or worse state*. If your system ends up in a worse state than before, that's regression. Testing for it is **regression testing**.

### Example

Your RAG app works, but you notice **recall isn't good enough**. Two common fixes: **increase k** or **add a reranker**. You do both.

- Recall improves: **85% → 90%**. Good news.
- But because of these changes, **other aspects regressed**: precision took a hit, contextual relevance went down, **latency went up** (you added a reranker).
- You never measured those, because your whole focus was recall. Recall improved, you were happy, you deployed.
- After deployment you realise that, chasing recall, you made 3–4 other important aspects worse. That can be very costly.

So: **whenever you change anything in the system, make sure the application still performs on every aspect the way it did before the change.** No regression.

### How it's done

1. Make a change (e.g. increase k, add a reranker).
2. **Re-run the whole eval suite** (all ~14 metrics) and get their values again.
3. **Compare** them with the previous values, the **baseline**.
4. Conclude whether the change pushed the system backwards. **Only if it didn't**, move forward and deploy the change.

### Not a new idea

Regression testing is a **very old software concept**, not something specific to LLM apps. Websites, Android apps, desktop apps all do it. *Example:* you build **v2 of an API**: it was in **Flask**, now it's in **FastAPI**. Once the new system is in place, you test whether overall performance is better or worse than before. The same concept applies to LLM-based app development.

### Disclaimers

1. **Conceptual, not tool-based.** Everything is written by hand in code (a "bare shell" method). Companies use **dedicated tools** for regression testing, so the procedure at a company may differ, but the **concepts, theory and idea are the same**. Understand the concept and you can adopt any tool.
2. **Our golden datasets are really small** (5, 10, 15 entries), so the numbers **vary a lot** between runs. *Example:* PII leakage was 60% in one run and 80% in the next, with nothing changed. The bigger the dataset, the more stable the system looks.

---

## The setup for our app (CampusX doubt solver)

The suite has three kinds of evals:

| Kind | Metrics |
|---|---|
| **Quality** | Faithfulness, answer relevance, contextual relevance, … |
| **Safety** | Toxicity, PII leakage, scope adherence |
| **Operational** | Latency, cost, … |

Right now each is an **independent Python file**: to run one eval you type its command and hit enter. Running the whole suite means running every file **manually**. We automate that.

### The five steps

```
Step 1  Build one script that runs all three sets of evals in sequence
Step 2  First run → save all ~14 metric results to a JSON file: baseline.json
        (the current state, which later runs are compared against)
Step 3  Make changes (k up/down, chunk size up/down, change the model, change the system prompt…)
Step 4  Re-run the script on the new version → save results to candidate.json
Step 5  Compare baseline.json vs candidate.json, metric by metric:
        "this was X before the change, it's Y now"
        → did any metric get worse than before?
```

At step 4 you have two files: **`baseline.json`** (the state before the changes) and **`candidate.json`** (the eval results after the current changes), each holding all ~14 metric results.

### The code you need

```
run_suite.py ──(first run)──────► baseline.json ─┐
             ──(every later run)► candidate.json ┤
                                                 ▼
                                            compare.py ──► delta per metric
```

- **The run script:** a simple Python script that calls the other eval scripts and executes them in sequence.
- **`compare.py`:** takes both JSON files as input and calculates a **delta** (difference) for every metric. A **negative delta** means that metric **regressed**: its value is lower than before.

---

## The two complications

### 1. Not all metrics are the same: direction

- Some are **better when higher**: faithfulness, recall, precision (the closer to 100 the better).
- Some are **better when lower**: latency, cost, **toxicity**.

So you must store, somewhere, **which direction is good** for each metric. Otherwise a drop in latency would be reported as a "regression".

### 2. LLM judges are non-deterministic: noise

Except for the operational evals, almost all evals (quality, safety) use an **LLM as a judge** under the hood. LLMs are **probabilistic**, so run the suite, then run it again **without changing anything**, and you **won't get exactly the same results**.

*Example:* precision is **85.6** on one run; with no change it may come out **84.8** on the next. A naive `compare.py` would say precision **regressed**, but nothing changed in the system. This non-deterministic behaviour has to be **suppressed** somehow.

(Answers from the live class: "noise threshold", "take the variance". Right idea.)

### The fix: a noise threshold from repeated baseline runs

Don't create the baseline from a **single run**. Instead:

1. In the **same initial setup**, run the whole pipeline **5–10 times**. 10 runs → 10 sets of 14 metric values → **10 values per metric**.
2. For each metric, compute the **standard deviation** of those values, to see how much variability there is.
   *Recall example:* 90, 90.8, 89.7, … → std dev = **0.5**.
3. To be safe, take **2 × std dev** as the **noise threshold**: 2 × 0.5 = **±1**.
4. In future experiments, a change **smaller than the threshold is noise, not regression.**

*Example:* recall baseline = **90**. You change k from **3 to 5** and re-run.

| New recall | Delta | Verdict |
|---|---|---|
| 89.5 | −0.5 | Within ±1 → **noise** (inherent to the system because of the LLM judge), not caused by the change |
| 87.5 | −2.5 | Outside the noise → **regression** |

### Metric registry

So for **every metric** you need two pieces of information:

1. **Direction:** is higher better or lower better?
2. **Noise threshold:** e.g. 1 for one metric, 5 for another, more for some.

These go in a third file, the **metric registry**.

With these three files (the **run script**, **`compare.py`** and the **metric registry**), you can do regression testing. Conceptually, no other machinery is needed.

**Next:** [Part 2: Running it and deciding](regression_testing_02_running_and_deciding.md)
