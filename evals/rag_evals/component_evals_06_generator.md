# RAG Component Evals, Part 6: Building the Generator and Its Metrics

[Part 1: Setup and retriever](component_evals_01_project_and_retriever.md) · [Part 2: Retriever metrics](component_evals_02_retriever_metrics.md) · [Part 3: Contextual recall and precision](component_evals_03_contextual_recall_precision.md) · [Part 4: Golden dataset and DeepEval](component_evals_04_golden_dataset_and_deepeval.md) · [Part 5: Running and improving](component_evals_05_running_and_improving.md) · **Part 6 of 7: Generator metrics** · [Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md)

The retriever is built and evaluated. The second component is the **generator**: same rhythm, **build it → evaluate it in isolation**.

---

## Building the generator (`src/generator.py`)

The generator is a function with **two inputs** (question + context) and **one output** (the answer). It's just an LLM call.

```python
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)   # cheap; temp 0 for consistency

prompt = ChatPromptTemplate.from_template("""
You are a helpful teaching assistant for a course on LLM evaluations.
Answer the student's question ONLY from the context provided below.

Rules:
- Use only information present in the context. Do not add outside knowledge.
- If the context does not contain enough information, say:
  "I don't have enough information in the course material to answer that."
- Keep the answer clear and concise.

Context: {context}
Question: {question}
""")

chain = prompt | llm | StrOutputParser()

def generate(query: str, context: str) -> str:
    return chain.invoke({"context": context, "question": query})
```

- **"Only from the context"**: a RAG bot answers from the documents, not from its training data.
- **"Say you don't know"**: an explicit instruction not to hallucinate.

**Smoke test:** pass a hand-written dummy context and a question ("What is an online eval?"). If a sensible answer comes back, the generator **works**. Whether it works **well** is what the eval measures.

---

## How a generator fails

First principles: to evaluate any system, list its **failure modes** first. A generator fails in two major ways.

### Failure 1: Unfaithful (hallucinated) answer

The generator reads the context but **adds information of its own**.

| | |
|---|---|
| **Question** | Does the AI Engineering program include live classes? |
| **Context** | The program includes recorded lessons, coding assignments, projects and weekly doubt-solving sessions. *(Says nothing about live classes.)* |
| **Answer** | "Yes, the program includes **two live classes every week**, along with weekly doubt-solving sessions." ❌ |

The context never mentions live classes, so the model invented them. This is **very dangerous** in production.

**Real-world example:** Air Canada's support chatbot told a customer they could book now and claim a bereavement refund later, which went against the airline's actual policy. The airline was held responsible. That was a **generator failure**: it ignored the context and made up policy.

→ Metric: **Faithfulness**, i.e. how faithful the answer is to the context.

**Faithful ≠ correct.** If the retriever brings the *wrong* context, a faithful generator builds a wrong answer from it. Faithfulness only promises: *"Everything in my answer came from the context. Right or wrong, I didn't add a single bit myself."*

### Failure 2: Faithful but irrelevant answer

| | |
|---|---|
| **Question** | Does the AI Engineering program include live classes? |
| **Answer** | "The program includes coding assignments, projects, recorded lessons and weekly doubt-solving sessions." |

Is it **faithful**? ✅ Yes: it's almost word for word from the context.
Does it **answer the question**? ❌ No: the user asked about live classes and still doesn't know.

A **relevant and faithful** answer would be:
> "The provided context doesn't confirm that the program includes live classes. It only mentions recorded lessons, coding assignments, projects and weekly doubt-solving sessions."

→ Metric: **Answer relevancy**, i.e. does the answer actually address the question?

Other generator metrics (citation accuracy, completeness, correctness) are tested later, at the **application level**.

---

## Faithfulness: how it's calculated

### Golden dataset: question + golden context

| Question | Golden context |
|---|---|
| What is the RAG triad? | *(all the chunks that discuss the RAG triad, copied in)* |
| What are online evals? | *(all the chunks that discuss online evals)* |
| … (10 / 15 / 50 rows) | |

### Evaluate the generator **in isolation**

The generator is **not connected to the retriever** yet. The context it receives comes from the **golden dataset**, not the retriever. Any failure is then the generator's fault alone.

### Steps

```
question + golden context ──► generator ──► answer
                                              │
                         judge LLM splits the answer into claims (e.g. 5)
                                              │
              for each claim: does it exist anywhere in the golden context?
                                              │
          faithfulness = claims supported by the context ÷ total claims
```

**Example:** *"What does it mean for a benchmark to get saturated?"*

| Claim in the answer | In the golden context? |
|---|---|
| Claim 1 | ✅ |
| Claim 2 | ✅ |
| Claim 3 | ❌ |

Faithfulness = **2/3 ≈ 0.67**. Repeat for every question and average.

### Not the same as contextual recall

The two look alike but run in **opposite directions**:

| | Starts from | Checks against |
|---|---|---|
| **Contextual recall** (retriever) | Ideal **answer**, split into claims | Retrieved **context** |
| **Faithfulness** (generator) | Generated **answer**, split into claims | Golden / retrieved **context** |

---

## Answer relevancy: how it's calculated

**Reference-free:** no golden answer is needed. The dataset is only used to supply questions (and context so the generator can answer). Nothing in it is used as a "correct" reference.

```
question + context ──► generator ──► answer
judge LLM splits the answer into claims
for each claim: does it help answer the question? (yes / no)
answer relevancy = relevant claims ÷ total claims
```

**Example:** *"What does it mean for a benchmark to get saturated?"*
Answer: *"A benchmark gets saturated when model scores cluster high and close together, so it can no longer tell models apart. Separately, benchmark contamination happens when test data leaks into training data."*

| Claim | Relevant? |
|---|---|
| Saturation = model scores cluster high and close together | ✅ |
| The benchmark can't tell good models apart | ✅ |
| Contamination = test data leaking into training data | ❌ off-topic |

Answer relevancy = **2/3 ≈ 0.67**.

**Relevant ≠ correct either.** If the answer makes two claims and one is off-topic, relevancy is 50%, regardless of whether the other claim is true. **Correctness** is a separate metric.

**Next:** [Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md)
