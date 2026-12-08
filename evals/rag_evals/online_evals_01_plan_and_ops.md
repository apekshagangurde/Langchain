# RAG Online Evals, Part 1: The Plan, LangSmith Setup and Ops Metrics

**Part 1: Plan and ops metrics** · [Part 2: Safety, quality and the dataset loop](online_evals_02_safety_quality_and_dataset_loop.md) · Previous: [Regression testing, Part 2](regression_testing_02_running_and_deciding.md)

Source: CampusX, RAG evals series, the last RAG evals session: online evals.

## Where we are

- **Offline evaluation is done:** an eval suite of ~14–15 metrics, tested before deployment, and tied together as **regression testing** (does a change make the system regress?).
- Next step: **deploy**. The system goes online and people start using it. That doesn't mean you **stop** evaluating. A company that deploys a chatbot or LLM app keeps evaluating it **continuously**: that's **online evaluation**.
- Not a new concept: an earlier session explained online evals in theory, with tools like **LangSmith** and **Langfuse** for **observability + monitoring + evaluation**. Today it's done practically.

**Assumption for today:** the CampusX doubt solver **has been deployed**. We run eval tests continuously in the production environment, bring the data back and watch it, to make sure the system isn't breaking.

---

## Which offline metrics can run online?

The offline suite:

| Level | Metrics |
|---|---|
| Retriever | Contextual recall, contextual precision |
| Generator | Faithfulness, answer relevancy |
| RAG pipeline (triad) | Contextual relevancy, faithfulness, answer relevancy |
| Application: quality | Correctness, completeness, style |
| Application: safety | Scope, leakage, toxicity |
| Application: ops | Latency, cost, reliability |

**Hard truth:** you **can't run all of these online**.

**Why: online there is no reference (correct answer).** Offline, the golden dataset contains the correct answer for each question, so you can measure things like **correctness**. Online, a user asks a completely new question; you don't know what users will ask, so you don't have its answer, so you can't measure correctness.

> **Reference-based metrics can't run online.**

| Metric | Needs a reference? | Online? |
|---|---|---|
| Contextual recall | Yes (what the correct chunk looks like) | ❌ |
| Contextual precision | Yes | ❌ |
| Faithfulness | No | ✅ |
| Answer relevancy | No | ✅ |
| Contextual relevancy | No | ✅ |
| Correctness | Yes | ❌ |
| Completeness | Yes | ❌ |
| Style | No | ✅ |
| Scope, leakage, toxicity | No (mostly reference-free) | ✅ |
| Latency, cost, reliability | No: not judged, just **logged** | ✅ |

### What we actually build today (6 metrics)

Simplified to fit a two-hour session:

- **Quality:** no separate generator-level eval; just run the **RAG triad**: **contextual relevancy, faithfulness, answer relevancy**.
- **Style is skipped online:** (1) less time; (2) style **doesn't deviate much**. If it's ~80 offline, it won't suddenly drop to 30 once the chatbot goes online. (You could theoretically do it; there's no need.)
- **Safety:** all three are possible; only **toxicity** is shown. The others work the same way.
- **Ops:** **latency** and **cost**. **Reliability** needs external tools like **Grafana** and **Prometheus**: out of scope.

| Area | Online metrics |
|---|---|
| Quality | Contextual relevancy, faithfulness, answer relevancy |
| Safety | Toxicity |
| Ops | Latency, cost |

All built with **LangSmith**.

### Strategy

1. **Ops metrics first:** the easiest. Once every trace is logged in LangSmith, it **automatically** records latency and cost. You just connect the app.
2. Then the **safety** metric.
3. Then the **quality** metrics.
4. Then a **custom dashboard** with everything on it, plus **alerts** when a threshold breaks (e.g. *faithfulness fell below X in the last hour → raise an alert*).

---

## Step 1: Connect the app to LangSmith

1. Go to **smith.langchain.com**, make an account (Google login works).
2. **Tracing** tab → first time it says *no tracing project found*. Under all applications, click **+** to create a new application: **`CX Doubt Solver`** (a short name to avoid naming conflicts).
3. Click the button to **generate an API key**, copy it.
4. In the project's **`.env`** add:
   ```
   LANGSMITH_TRACING=true
   LANGSMITH_ENDPOINT=...
   LANGSMITH_API_KEY=<the key you just generated>
   LANGSMITH_PROJECT=CX Doubt Solver
   ```
5. Install the SDK if needed: `uv add langsmith`.

That's it: the code is now connected to the LangSmith application.

### Check that traces are captured

Run the pipeline with a question ("What is GSM8K?"):

```
python -m src.rag_pipeline
```

LangSmith captures the trace **behind the scenes**: no code needed. Clicking the trace shows the **question, the context and the output**, plus:
- **latency:** 4.14 s
- **cost:** $0.0004

So **latency and cost are measured as soon as you connect.**

*Q: Does latency include the time taken for tracing?* No. Tracing happens **asynchronously**, so it doesn't add time.

---

## Step 2: Fix the missing retrieval step with `@traceable`

**The problem:** the trace shows only **prompt template → LLM call (~4 s) → string output parser**. Was that the whole RAG pipeline? No. **Where is retrieval?** The time spent fetching documents from the vector DB and the **reranker** isn't shown, so the latency is understated.

LangSmith's default tracing only picked up the generator part (why isn't clear; tricky behaviour).

**The fix:** whatever isn't traced implicitly, **trace explicitly** with LangSmith's **`@traceable` decorator**:

1. On the RAG pipeline's `invoke` function → name it **`rag_pipeline`**, so the retriever running inside it is traced too.
2. On the **reranker's** `invoke` function → name it **`retriever`** (the similarity search *and* the reranking both happen inside the reranker).

Run again:
- The trace is now named **`rag_pipeline`**.
- It shows the **retriever** step first, then chat prompt template, the LLM, and the string output parser.
- Latency is now **4.79 s** (vs 4.14 s): a bit higher, because retrieval is now counted as part of the process.

Rule: *if something isn't traced, put the decorator on it and it will be.*

*Q: Can explicit tracing log something twice?* No. Traces are **hierarchical**: a decorator at the top level creates one trace, and the things traced inside it are added under it. No duplication.

### Generate some traffic

To have data for graphs, run the pipeline with **different questions** (each run = one trace): *What is MMLU? Why do we need LLM evals? What are LLM evals? What is the difference between model evals and application evals? What are benchmarks?*

This replicates traffic: once deployed, people keep asking questions and every one is logged. Here it's one person doing it manually → 8–9 traces.

---

## Step 3: A custom dashboard

**Idea:** at any point, open one dashboard and see the **health** of the app: latency, cost, safety metrics, quality metrics. Plus **alerts** (e.g. on **Slack**) when something crosses a threshold in a time window.

**Monitoring** tab → two options: **prebuilt** (LangSmith's own dashboard, already has data) and **custom**. We make our own:

1. **Custom** → *no dashboard found* → create one: **`CX Doubt Solver dashboard`**, add a description, **create**.
2. **+ Chart → "Latency P95":** project = CX Doubt Solver, metric = **latency**, aggregation = **percentile → 95** → create.
3. **+ Chart → "Average cost":** metric = **cost**. You can chart **input cost** and **output cost** separately (they're charged differently); here, **total cost** with **average** (not sum): not "how much did I pay in total in the last hour" but "**how much did it cost to answer one query**".

Every chart covers a **time window** you can change: last 1 hour, 3 hours, 6 hours, 30 days… so you can always see how a metric performed in the last X amount of time.

---

## Step 4: Alerts

**Alerts** tab → **create alert** → select the project, name it.

**Latency alert:** *if P95 latency in the last 60 minutes is more than 7–8 s, something's wrong → raise an alert.* Notification channel: connect **Slack** and it messages you.

**The catch:** you can't select **P95**; it forces **average** latency. (A student checked: expected behaviour per LangSmith's docs. The latency alert metric is defined as **average run execution time**; no P50/P99 option.)

Why might that be? P95 shows **tail latency**: the outliers, the users waiting longest. Average latency describes **everyone**. Maybe alerting on outliers isn't the use case; alerting when **the whole public** gets more latency is. (The instructor doesn't fully agree, but that's the likely reasoning.)

**Cost alert:** *total LLM cost > $5 in the last 60 minutes* → message on Slack ("$10 went in the last hour, something's wrong").

**Ops part done:** operational metrics traced, plotted on a dashboard, alerts set (average latency, since P95 isn't available). The process matters more than the tool; tool details vary.

### Q&A

**Is P95 useful statistically?** Yes. It tells you how unhappy your slowest users are. Maybe not for alerting, since it represents outliers, not the general population; that may be why LangSmith offers only average for alerts.

**How do you pick the alert threshold, e.g. for a sensitive latency alert?** It comes from your **SLO (service level objective)**: the limit the business can bear. *Example:* a **research assistant** researches, then synthesises, and may take a minute, which is fine for that use case. It's a business decision; you just set the number that's agreed.

**Next:** [Part 2: Safety, quality and the dataset loop](online_evals_02_safety_quality_and_dataset_loop.md)
