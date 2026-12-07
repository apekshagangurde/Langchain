# RAG Pipeline Evals, Part 1: the RAG Triad

**Previous:** [Component evals, Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md) · Big picture: [Building an eval suite](rag_eval_suite.md)

Both components are built and evaluated on their own. Now **connect them** into a RAG pipeline and evaluate the pipeline as a whole.

```
Step 1: build the pipeline   →   Step 2: evaluate it (pipeline level, not application level yet)
```

---

## Building the pipeline (`src/rag_pipeline.py`)

The pipeline is just **glue code** joining the two components:

```python
from src.retriever import build_reranking_retriever
from src.generator import generate

class RAGPipeline:
    def __init__(self):
        self.retriever = build_reranking_retriever()

    def run(self, question: str):
        docs = self.retriever.invoke(question)                 # 1. fetch context
        context = "\n\n".join(d.page_content for d in docs)    # 2. join into one string
        answer = generate(question, context)                   # 3. generate the answer
        return answer, [d.page_content for d in docs]
```

**Sanity check:** `python3 -m src.rag_pipeline` with *"What is drift and why does it matter after deployment?"*. This time the question goes to the **real retriever**, and the real generator answers from the 5 chunks it returns. An answer comes back with no errors, so the pipeline works.

---

## The RAG triad

Every RAG interaction has three things: the **question**, the retrieved **context** and the generated **answer**. Each pair gets one metric:

```
                    Question
                   /        \
 Contextual relevancy      Answer relevancy
                 /            \
           Context ────────── Answer
                 Faithfulness
```

| Pair | Metric | Question it answers |
|---|---|---|
| Answer ↔ Context | **Faithfulness** | Did the answer come from the context? |
| Answer ↔ Question | **Answer relevancy** | Does the answer address the question? |
| Context ↔ Question | **Contextual relevancy** | Is the retrieved context relevant to the question? |

If all three are good, the pipeline is working.

### Didn't we already compute faithfulness and answer relevancy?

Yes, at the component level. The calculation is identical. **What's different is the context:**

| | Context comes from |
|---|---|
| Component level (generator eval) | The **golden dataset** (ideal context) |
| Pipeline level | The **real retriever** |

Real retrieved context can be noisier or incomplete, so the scores can differ. This is also where you find out whether the generator's tuned prompt was overfitted to the golden context.

---

## Contextual relevancy: how it's calculated

**How much of the retrieved context is actually relevant to the question?**

```
question ──► retriever ──► 5 chunks (k = 5)
judge LLM splits EACH chunk into claims/statements   (e.g. 15 in total)
for each claim: is it relevant to the question? (yes / no)
contextual relevancy = relevant claims ÷ total claims
```

**Example:** 15 claims across the 5 chunks, 10 of them relevant → **10/15 ≈ 0.67** for that question. Average over all questions.

It's **reference-free**: the golden dataset only supplies the questions. This also means **LLM-as-judge is the only practical option**, since the alternative is human judges, which is expensive.

---

## The eval script (`evals/eval_rag_pipeline.py`)

Same pattern again. The only change is **where each field comes from**:

```python
from deepeval.metrics import (FaithfulnessMetric, AnswerRelevancyMetric,
                              ContextualRelevancyMetric)
from src.rag_pipeline import RAGPipeline

pipeline = RAGPipeline()
goldens = json.load(open("goldens/faithfulness_dataset.json"))   # only the questions are used

test_cases = []
for g in goldens:
    answer, retrieved = pipeline.run(g["question"])
    test_cases.append(LLMTestCase(
        input=g["question"],            # from the golden dataset
        actual_output=answer,           # from the pipeline
        retrieval_context=retrieved,    # from the pipeline's retriever (NOT the golden context)
    ))

metrics = [FaithfulnessMetric(...), AnswerRelevancyMetric(...), ContextualRelevancyMetric(...)]
evaluate(test_cases=test_cases, metrics=metrics)
```

| Field | Generator eval | Pipeline eval |
|---|---|---|
| `input` | Golden dataset | Golden dataset |
| `actual_output` | Generator | Pipeline |
| `retrieval_context` | Golden context | **Retriever** |

Run it with `python3 -m evals.eval_rag_pipeline`.

**Next:** [Part 2: Results and the curious case of the retriever](pipeline_evals_results.md)
