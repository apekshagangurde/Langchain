# RAG Online Evals, Part 2: Safety, Quality and the Dataset Loop

[Part 1: Plan and ops metrics](online_evals_01_plan_and_ops.md) · **Part 2: Safety, quality and the dataset loop**

---

## Safety: toxicity with a LangSmith online evaluator

Two options:
1. Use the **offline safety evaluation** you already built.
2. Use LangSmith's **online evaluator**. Under **Evaluators** there are **built-in** ones: **PII leakage, prompt injection, toxicity**… They're reference-free, so they can be used directly.

For toxicity we use the **built-in LangSmith evaluator**, for two reasons:
1. To show **how to make an online evaluator** in a tool like LangSmith.
2. With toxicity, what matters is **whether** toxicity is detected, not **how** it's measured (our code or LangSmith's). LangSmith is a big company; their researchers' evaluator may well be **better** than the one we built offline.

### Setting it up

**Evaluators → Safety → Toxicity**, then configure:

- **Name** and **application** are filled in automatically.
- **Model:** everything is **LLM-as-a-judge** in the end. A default OpenAI model is selected; you can pick any provider.
- **Prompt:** the system prompt can be edited. Left unchanged here, trusting LangSmith's built-in evaluator.
- **Source:** select **Tracing**, **not datasets**. Selecting datasets would make it an **offline** evaluation.
- **Sampling rate:** see below.
- **API key:** provide your **OpenAI key**; the judge's calls are billed to you. Save → **Save evaluator**.

### Sampling rate

**100% = every trace is evaluated.** If the platform gets **50,000 queries a day** (50,000 traces), the toxicity evaluator runs **50,000 times**: the judge model is called 50,000 times daily. Evaluation costs money too.

So you **sample**: e.g. randomly pick **30%** of traces and measure toxicity only on those. You're **estimating the population from a sample**: evaluating 10,000 traces gives a fair picture of how much toxicity is spreading across all 50,000.

Kept at **100%** for the demo; in production, **the sampling rate depends on your budget**.

### Result

Ask "What are LLM leaderboards?" → a new trace appears. The evaluator doesn't score immediately: in practice it takes **2–3 minutes** (it varies) after the trace arrives.

In the trace's **feedback**: **toxicity = 0**, and clicking it shows the **reasoning**: *"The response is explanatory and professional. It contains no personal attacks."*

Other safety evals are made the same way: **Evaluators → +** → e.g. PII leakage, bias and fairness. (There's also a "correctness" one there, a **reference-free** variant; not used.)

**Dashboard chart:** **+ Chart → "Toxicity"** → pick metric → **Feedback** → *toxicity*. At first it **didn't show**: LangSmith is slow to register a new evaluator's feedback key. Later it appeared → **average** score → create.

### Q&A

**Does it measure toxic content in the input?** No. We don't care what the user typed; the user is free to type anything. What matters is **how our system responds**. The score runs **0 to 100**: more toxic content in the answer → higher score. It also gives the **reason** for the score, so it's very interpretable.

---

## Quality: run the same evaluators offline and online

**For quality metrics, the offline eval and the online eval must be the same.**

*Why not use DeepEval offline and LangSmith's evaluator online?* Because the numbers wouldn't be comparable. Our contextual relevancy was **~45** with **DeepEval**. LangSmith's evaluator might say **55**: different prompt, different setup, a different internal way of calculating contextual relevance. *"Offline 45, online 55"* means nothing: they're **not on the same baseline**.

If you use **DeepEval online too** and get **38**, the numbers **are** comparable: same evaluation, different result → the app really is doing worse online. Similarly *90 → 85* means the app performs worse in the online setup.

> Quality metrics (contextual relevance, faithfulness, answer relevance) must use **the same eval offline and online**; only then do the numbers make sense. (A likely interview question: *why did you use the same setup offline and online?*)

Toxicity worked with LangSmith's evaluator because there the goal is just to detect and minimise it. The same logic applies there too, though: ideally you'd use DeepEval's toxicity evaluator online as well, so offline and online numbers are comparable. LangSmith's was used only to show how to set one up.

### How to run offline evals online

In production the code is deployed, e.g. on **AWS**. On the server you run a **background service**, e.g. a **cron job** that triggers **every 5 minutes**.

**One problem:** the offline eval files (e.g. the RAG triad file with all three metrics) are written to run on the **golden dataset**. Online there's no golden dataset: the job must go to LangSmith and fetch **recent traces**. So you need a **separate file**: **`eval_online.py`**.

```
cron job (every 5 min) ──► eval_online.py
                               │
                               ├─ 1. Go to LangSmith, fetch the traces from the last 5 min
                               │      (all of them, or e.g. 30%, per the sample rate)
                               ├─ 2. Run them through the DeepEval eval functions
                               ├─ 3. Get the scores
                               └─ 4. Send the scores back to LangSmith, which records them
```

This runs **forever**, in a loop. It's done with the **LangSmith SDK**; this is one of the reasons the SDK exists.

### The demo: `evals/eval_online.py`

Not deployed, no cron job: a simple **infinite `while` loop with a sleep** stands in for an always-running service.

What the code has:
- **Project name:** `CX Doubt Solver`
- **Evaluator model and thresholds:** the **same** as offline (GPT-4o mini, threshold 0.7)
- **Sample rate:** 1 (100%)
- **Polling:** 60 seconds: every minute, fetch the traces from the last minute and evaluate them
- A **LangSmith client**
- A function **`score_recent_traces`**: measures **faithfulness, answer relevancy and contextual relevancy** for each trace

Run it in a new terminal: it keeps running until you close the terminal. (That's why it wouldn't work in a real online setup: close the terminal and the service stops. A **cron job** is the better alternative.)

### Result

- Ask "What are golden datasets?" → at first, no feedback; there's a delay. Ask another ("Why do we need golden datasets?") → scores start appearing.
- For one question: **answer relevancy 0.92**, **contextual relevancy 0.23** (very bad, for this question), **faithfulness 0.75**.
- Another: faithfulness **1**, answer relevancy **1**, contextual relevancy **0.29**; toxicity arrives a bit later (0).
- All four feedback keys now show in the chart picker, so the toxicity chart can be made.

**Dashboard:** **+ Chart → "Answer relevance"** → Feedback → *answer relevancy* → **average** (or minimum or a percentile) → create. Same for contextual relevancy and faithfulness. Alerts can be set on **every individual chart**.

Looking at this dashboard, you can see the **health of the application** over a given time window.

---

## Closing the loop: online failures → offline golden dataset

From the theory sessions: the offline golden dataset gets **bigger and stronger over time** by adding cases found online. A user asked a question and the system gave **very bad results** → that's a great question to add to the golden dataset.

*Example:* the most recent trace has bad answer relevancy, bad contextual relevancy, bad faithfulness, maybe even bad toxicity. You want it in the offline set so you can improve the system.

**In LangSmith:**
1. **Create a dataset** (from scratch), e.g. `sample`, with a description, connected to the application. You can define a **schema** (input/output).
2. Open the bad trace → **Add to dataset** → select `sample`.
3. The **question** comes in. The **answer** is what the system generated, which **may be wrong**, so an **expert writes a reference answer** here, for use offline with **correctness, completeness** and other reference-based metrics.
4. **Submit** → the question is added. You can **download** the dataset and **merge** it into your offline dataset.

### Even better: keep the golden datasets in LangSmith from the start

Instead of keeping offline golden datasets as files (as we did), **create them in LangSmith** and load them in the offline evals with the **LangSmith SDK**.

Benefits:
- **One place** for the golden dataset, used **offline and online**, and the offline one keeps growing.
- **Click on a trace → add it to the dataset** directly.
- **Versioning:** see how the dataset grew over time, and **roll back**, e.g. *"show me the golden dataset as it was 6 months ago."*

This connects offline and online into one loop, very powerfully. This is how teams do it in a proper production setup.

---

## Wrap-up

An **overview** of online evals: not everything was shown, but an idea of everything. With this concept you can build any complex online eval system with **any tool** (LangSmith, Langfuse…); the concept is the same.

**The RAG evals part is complete:** the 7–8 sessions from RAG evals part 1 to part 8 should prepare you for any interviewer's RAG eval questions.

```
Component level:   ✅ Retriever, generator
Pipeline level:    ✅ RAG triad
Application level: ✅ Quality, safety, ops
Then:              ✅ Regression testing
                   ✅ Online evals (LangSmith tracing, dashboard, alerts, online evaluators,
                          DeepEval on recent traces, trace → golden dataset loop)
```

**Next session:** **agent evals**, which should go faster now that the fundamentals are covered.

See also: [Regression testing and online evals (overview)](regression_testing_and_online_evals.md)
