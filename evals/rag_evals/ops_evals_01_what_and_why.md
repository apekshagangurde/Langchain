# RAG Ops Evals, Part 1: What Operational Evals Are and Why Run Them Offline

**Part 1: What and why** · [Part 2: Latency](ops_evals_02_latency.md) · [Part 3: Cost and reliability](ops_evals_03_cost_and_reliability.md) · Previous: [Safety evals, Part 4: Scope adherence](safety_evals_04_scope_adherence.md)

Source: CampusX, *RAG Operational Evals: Building Faster & Cheaper RAG Systems*.

The eval suite so far: component level and pipeline level are done; at the application level, quality and safety are done. The **only part left is operations**. Regression testing moves to the next session.

---

## What are operational evals?

Quality evals (correctness, faithfulness, relevance, completeness…) judge **how good the output is**. Ops evals answer a different question:

> **Even if the RAG system gives good answers, can it run reliably, quickly and economically in production?**

**How they differ from everything so far:**

| Quality evals | Ops evals |
|---|---|
| Mostly use an **LLM as a judge** | **No LLM judge** |
| Some need a **golden dataset** | **No golden dataset** |
| Judge the output | Simply **measure** a software system: software and telemetry driven |

So the ops eval scripts are **free to run** in the sense that there's no judging cost (the questions still go to the app's LLM).

### The three main ops evals

| Eval | Question it answers |
|---|---|
| **Latency** | How long do users wait to see an answer? |
| **Cost** | How much money do you spend to answer one query? |
| **Reliability** | How often does the pipeline run correctly, and how often does it error? |

A fourth one, **throughput**, isn't covered: it needs **load testing**, which is out of scope.

---

## If ops evals tell you whether the *deployed* system behaves well, why run them offline?

By definition they sound useful **after deployment**. So should they be in the offline (pre-deployment) suite at all, or is that a waste of time?

**Yes, you need them before deployment too.** You must know latency, cost per query and reliability before you deploy.

### Scenario

You built a RAG app: top-5 chunks from the retriever → LLM → answer.

| | Before | After changes |
|---|---|---|
| Correctness | 91% | 95% |
| Faithfulness | 94% | 96% |
| Answer relevance | 93% | 95% |
| Avg latency (on your laptop) | 2.3 s | **4.1 s** |
| P95 latency | 4.8 s | **6.2 s** |
| Avg cost per query | ₹0.72 | **₹1.08** |
| Timeout rate | 2% | 1% |
| Success rate | 99.8% | 99.9% |

The changes: added a **reranker**, went from top-5 to **top-10 chunks**, and **replaced the LLM with a bigger one**. Quality went up.

Without ops evals you'd miss the whole bottom half. You'd deploy, and suddenly users say the app got slow, and you're paying more without knowing how much.

### Absolute values vs the differential

- The **absolute** numbers aren't dependable offline: 2.3 s on your laptop doesn't mean 2.3 s once deployed.
- The **differential** is true: 2.3 s → 4.1 s clearly says the changes increased latency. That **direction** tells you what broke.

That's the benefit of keeping ops evals in the offline suite. The assumption: when comparing two experiments, **keep the setup exactly the same**; change the setup and the direction isn't reliable any more.

Their bigger use is still **post-deployment**: observability tools like **LangSmith** or **Confident AI** log all these values by default (covered in online evals).

> **Don't wait until production to discover your RAG pipeline is too slow or too expensive.**

**Next:** [Part 2: Latency](ops_evals_02_latency.md)
