# RAG Component Evals, Part 5: Running the Retriever Eval and Improving It

[Part 1: Setup and retriever](component_evals_01_project_and_retriever.md) · [Part 2: Retriever metrics](component_evals_02_retriever_metrics.md) · [Part 3: Contextual recall and precision](component_evals_03_contextual_recall_precision.md) · [Part 4: Golden dataset and DeepEval](component_evals_04_golden_dataset_and_deepeval.md) · **Part 5 of 7: Running and improving** · [Part 6: Generator metrics](component_evals_06_generator.md) · [Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md)

---

## The eval script: `evals/eval_retriever.py`

```python
import json
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import ContextualRecallMetric, ContextualPrecisionMetric
from src.retriever import build_retriever

GOLDENS = "goldens/retriever_goldens.json"
JUDGE_MODEL = "gpt-4.1"
THRESHOLD = 0.7

retriever = build_retriever()
goldens = json.load(open(GOLDENS))            # 15 rows: G01–G15

test_cases = []
for g in goldens:
    docs = retriever.invoke(g["question"])    # top-5 chunks
    test_cases.append(LLMTestCase(
        input=g["question"],
        expected_output=g["ideal_answer"],
        retrieval_context=[d.page_content for d in docs],
        actual_output="Generator not evaluated in this run",  # placeholder
    ))

metrics = [
    ContextualRecallMetric(model=JUDGE_MODEL, threshold=THRESHOLD, include_reason=True),
    ContextualPrecisionMetric(model=JUDGE_MODEL, threshold=THRESHOLD, include_reason=True),
]

evaluate(test_cases=test_cases, metrics=metrics)

# Log the configuration of this run
config = {"embedding": "text-embedding-3-small", "chunk_size": 750,
          "chunk_overlap": 100, "k": 5, "judge": JUDGE_MODEL, "goldens": GOLDENS}
```

The core is three things: **15 test cases** (one per golden row), **2 metrics**, and **one `evaluate()` call**. The generator isn't part of this eval, so `actual_output` is just a placeholder.

**Log the configuration** with every run: embedding model, chunk size, overlap, k, judge and dataset. Without it you can't tell which settings produced which scores.

### Gotcha: `ModuleNotFoundError: No module named 'src'`

Running `python3 evals/eval_retriever.py` fails because, from inside `evals/`, the `src/` folder isn't on the import path.

**Fix:** make both folders packages and run the eval as a module from the project root.

```bash
touch src/__init__.py evals/__init__.py
python3 -m evals.eval_retriever
```

---

## Experiments: tuning the retriever

Threshold 0.7, 15 golden questions.

| # | Change | Chunks | Contextual recall | Contextual precision | Failed cases |
|---|---|---|---|---|---|
| 1 | **Baseline**: chunk 750 / overlap 100, `text-embedding-3-small`, k=5 | ~800 | 80 | 80 | 5 / 15 |
| 2 | Chunk **1000 / overlap 150** | 697 | **97** | 83 | 3 / 15 |
| 3 | + **Re-ranker** | 697 | ~92 | **85** | **2 / 15** |
| 4 | + **`text-embedding-3-large`** | 697 | **99** | 85 | 3 / 15 |
| 5 | k = **3** | 697 | — | 84 | no gain |

**Final:** recall **95+**, precision **~85**. That's good enough to move on and build the generator with confidence.

### Why each change helped (or didn't)

**Bigger chunks (run 2).** The baseline was set deliberately small. Bigger chunks with more overlap kept related information together, so recall jumped from 80 to 97.

**Re-ranker (run 3).** A re-ranker re-orders the retriever's chunks so the most meaningful ones go **to the top** and noise goes to the bottom. Since **contextual precision is rank-aware**, moving good chunks up should **raise precision by definition**. It did go from 83 to 85, with fewer failures. (The re-ranker here was a small Hugging Face sentence-transformers cross-encoder. A stronger re-ranker would likely help more.)

**Larger embedding model (run 4).** Better embeddings give better semantic matching, and recall reached 99. The trade-off is higher embedding cost.

**Smaller k (run 5).** In theory, fewer chunks means less noise and higher precision, at some cost to recall. In practice there was **no gain**.

**After any change to chunking or embeddings, delete `chroma_store/`** so the vector DB is rebuilt with the new settings. Changing **k** doesn't need a rebuild.

### Variance

Re-running with the **same settings** gives slightly different scores (e.g. 85 → 84). With only **15 rows**, a single question swings the score noticeably, and the judge LLM isn't perfectly deterministic. Don't over-read 1–2 point differences. Use a bigger golden dataset or multiple runs to be sure.

### After each run

- Note the scores: the best run becomes the **new baseline**.
- **Read the reasons** for the failed test cases (`include_reason=True`). That's how you find out *what kind* of mistakes the retriever makes.

---

## Ways to improve a retriever

| Lever | Mainly helps | Note |
|---|---|---|
| Chunk size / overlap | Recall | Needs a vector DB rebuild |
| Better embedding model | Recall | Costs more |
| Re-ranker (better quality = better) | Precision (rank-aware) | Extra model call per query |
| Increase k | Recall ↑ | Precision ↓ |
| Decrease k | Precision ↑ (maybe) | Recall ↓ |

---

## Where this leaves the eval suite

```
Component level:  ✅ Retriever built + evaluated (recall 95+, precision ~85)
                  ⬜ Generator: build + evaluate (faithfulness, answer relevance, citation accuracy)
Pipeline level:   ⬜ RAG triad
Application level:⬜ quality, safety, ops
```

**Next:** [Part 6: Building the generator and its metrics](component_evals_06_generator.md) · Big picture: [Building an eval suite](rag_eval_suite.md)
