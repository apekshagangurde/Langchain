# RAG Pipeline Evals, Part 2: Results and the Curious Case of the Retriever

**Previous:** [Part 1: the RAG triad](pipeline_evals_rag_triad.md) · Big picture: [Building an eval suite](rag_eval_suite.md)

---

## Results

| Metric | Score |
|---|---|
| Faithfulness | **~0.92** |
| Answer relevancy | **~0.86** |
| Contextual relevancy | **~0.42** ⚠️ |

**Good news:** answer relevancy stayed high even with real retrieved context, so the generator's refined prompt wasn't overfitted to the golden data.

**The problem:** contextual relevancy is only 42%.

---

## The curious case of the retriever

Low contextual relevancy is the **retriever's** responsibility. But re-running the retriever eval gives:

| Retriever metric | Score |
|---|---|
| Contextual recall | **0.99** |
| Contextual precision | **0.89** |
| Contextual relevancy (pipeline) | **0.42** |

How can the same retriever be both good and bad?

### Go back to the definitions

| Metric | Unit it judges | Asks |
|---|---|---|
| **Recall** | Claims of the ideal answer | Did we fetch everything needed? |
| **Precision** | **Whole chunks** | Is each chunk useful (and ranked well)? |
| **Contextual relevancy** | **Statements inside the chunks** | How much of the *text* is relevant? |

### The answer: noise *inside* each chunk

Say k=5 returns C1–C5, and 4 of them contain something useful:

- **Precision** marks a chunk as relevant if it helps at all → 4/5 relevant → **high**.
- But inside C1, maybe only **2 of its 5 sentences** are about the question. The other 3 are about something else. Contextual relevancy counts at the **sentence level** → 2/5 for that chunk.
- A chunk with just **1 useful sentence out of 5** still counts as "relevant" for precision, but contributes 1/5 to contextual relevancy.

So recall and precision are both fine. The chunks are **too big and carry extra text**.

| Metric | What it catches |
|---|---|
| Recall | Missing context |
| Precision | Useless chunks |
| **Contextual relevancy** | **Noise inside the useful chunks** |

### How to improve it

- **Reduce chunk size** (and maybe overlap): smaller chunks carry less unrelated text.
- Re-run all metrics afterwards. There may be a **trade-off**: contextual relevancy goes up while recall, precision or the others go down.

### Is 42% acceptable?

Here, arguably yes. Faithfulness, answer relevancy, recall and precision are all good, so **the final answers are good**. Some noise inside the chunks doesn't hurt the user much. Reducing it might improve the other scores slightly, but it's not urgent.

---

## Q&A

**Are these metrics always used for every RAG app?** For RAG, yes. DeepEval's RAG category has **five core metrics**, and this eval suite now covers all of them:

| Level | Metrics |
|---|---|
| Retriever | Contextual recall, contextual precision |
| Generator / pipeline | Faithfulness, answer relevancy |
| Pipeline | Contextual relevancy |

Anything else (correctness, completeness, style) is a **custom metric**, built with **G-Eval** at the application level.

**Can you evaluate apps that aren't RAG or agents?** Yes. DeepEval also has multi-turn (chatbot) metrics, and **custom metrics** cover anything else (e.g. an interview simulator).

---

## Where the eval suite stands

```
Component level:   ✅ Retriever (recall 0.99, precision 0.89)
                   ✅ Generator (faithfulness 0.96, answer relevancy 0.92)
Pipeline level:    ✅ RAG triad (faithfulness ~0.92, answer relevancy ~0.86, contextual relevancy ~0.42)
Application level: ⬜ Quality: correctness, completeness, style
                   ⬜ Safety and ops evals
Then:              ⬜ Regression testing, online evals
```

**Next:** [Application evals, Part 1: Judgment-based metrics and G-Eval](application_evals_01_judgment_metrics_and_geval.md)
