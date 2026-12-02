# RAG Evaluation: Regression Testing and Online Evals

**Previous:** [Building an eval suite](rag_eval_suite.md)

Once the eval suite exists, it's used in two places: **before deployment** (regression testing) and **after deployment** (online evals).

---

## Regression testing

**Regression testing = running the whole eval suite on a new version of the app and comparing it with the previous version.**

It answers: *"Is version 2 objectively not worse than version 1?"*

**Example:** v1 of the doubt-solver has retriever recall 82% and faithfulness 90%. You change the chunk size and get v2. Running the suite shows recall rose to 86%, but faithfulness dropped to 84%. Now you know v2 **regressed** on faithfulness, and you can decide whether to ship it.

`run_evals.py` runs every file in `evals/` and produces a report. Each file tells you whether its part improved: the retriever eval says whether the new retriever beats the old one, the generator eval does the same for the generator, and so on.

### Three levels of regression testing

#### Level 1: Basic (manual comparison)

1. Run the suite on the first version → the scores become the **baseline**.
2. After each change, run the suite again.
3. Compare the new scores with the baseline **by hand**.

#### Level 2: Experiment tracking + dashboard

Log every run, with its **configuration** and its **metric scores**, to an experiment tracker.

| Run | Chunk size | Overlap | Temperature | Recall | Precision | Faithfulness |
|---|---|---|---|---|---|---|
| 1 (baseline) | 500 | 100 | 0.2 | 82 | 68 | 90 |
| 2 | 800 | 50 | 0.2 | 86 | 65 | 84 |
| 3 | 800 | 100 | 0.0 | 87 | 70 | 91 |

The dashboard shows how every metric moved over the last N runs, so you can see which settings helped.

Tools: **MLflow**, **Weights & Biases**, **Confident AI** (made by the DeepEval team), and others.

**Focus on the concept, not the tool.** MLflow is the de facto standard for classic ML, but there's no single standard yet for LLM apps, and your company may use something else. If you understand the idea, you can pick up any tool in a week.

#### Level 3: CI gating (fully automated)

Add **Continuous Integration** (e.g. **GitHub Actions**):

```
git push (e.g. changed chunk size)
      │
      ▼
CI automatically runs the full eval suite
      │
      ▼
Compare new scores with the baseline (with a threshold, e.g. "no metric may drop more than 3 points")
      │
      ├── Worse than baseline → ❌ block deployment (the app has regressed)
      └── Better than baseline → ✅ deploy, and make these scores the new baseline
```

This creates a **gating mechanism**: the team can keep making changes and pushing them without worry, because only changes that improve on (or at least don't hurt) the baseline reach production.

(Setting up CI pipelines belongs more to LLMOps, but it's built directly on the eval suite.)

---

## Online evals (after deployment)

Evaluation doesn't stop at deployment. Once the app is live, you keep evaluating real traffic.

### 1. Capture signals (tracing / observability)

Add tracing code to the app so **every live interaction is logged**:

| Signal | Example |
|---|---|
| Latency | This answer took 2.4 s |
| Cost | This answer cost ₹0.18 |
| Tokens | 1,200 input + 250 output |
| User feedback | Student clicked 👍 or 👎 |

Tools: **LangSmith**, **Langfuse**, **Confident AI**. All of this shows up in one dashboard.

### 2. Compute quality metrics online

Run the same metrics as offline (**faithfulness, answer relevance, correctness**) on a sample of **real** questions and answers.

### 3. Detect drift

**Drift** = performance degrading over time.

**Example:** track faithfulness hourly over the last 24 hours. If the curve suddenly drops over the last 8 hours (maybe new transcripts were added with bad chunking, or the model provider changed something), that's drift. Set up **alerts** so the team finds out fast and fixes it.

### 4. Self-improving loop

When the app misbehaves on a real question (wrong answer, 👎, hallucination), **add that case to the offline golden dataset**.

```
Live app ──► failure found ──► add to golden dataset ──► next version is tested on it offline
     ▲                                                                   │
     └──────────────────────────── deploy improved version ◄─────────────┘
```

The golden dataset keeps getting richer, so each new version is tested against the real mistakes of the previous one.

---

## The complete answer: "How do you evaluate a RAG chatbot?"

1. **Build an eval suite** and test at three levels:
   - **Component:** retriever (recall, precision) and generator in isolation (faithfulness, answer relevance, citation accuracy).
   - **Pipeline:** the **RAG triad** (context relevance, faithfulness, answer relevance).
   - **Application:** quality (correctness, completeness, style), **safety** (toxicity, PII leakage, jailbreaks) and **ops** (latency, cost, tokens).
2. **Regression testing** with the suite before every release, at a level that fits the company: basic manual comparison → experiment tracking + dashboard → CI gating against a baseline.
3. **Deploy** only when the new version beats the baseline.
4. **Online evals** after deployment: tracing (latency, cost, tokens, feedback), online quality metrics, drift detection with alerts.
5. **Self-improving loop:** feed production failures back into the offline golden dataset.

Listing a few metrics is a partial answer. Describing this **framework** shows you've actually done it.
