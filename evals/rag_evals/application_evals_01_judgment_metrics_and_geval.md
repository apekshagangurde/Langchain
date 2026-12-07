# RAG Application Evals, Part 1: Judgment-Based Metrics and Why G-Eval Exists

**Part 1** · [Part 2: How G-Eval works](application_evals_02_how_geval_works.md) · [Part 3: Setup and correctness](application_evals_03_quality_metrics_with_geval.md) · [Part 4: Completeness and style](application_evals_04_completeness_and_style.md) · Previous: [Pipeline evals, Part 2: Results](pipeline_evals_results.md) · Big picture: [Building an eval suite](rag_eval_suite.md)

The component and pipeline levels are done. The last level of the offline eval suite is the **application level**, which has three parts:

| Part | Checks | Metrics |
|---|---|---|
| **Quality** | Is the answer good for the user? | **Correctness, completeness, style** |
| Safety | Is the app safe? | Toxicity, PII leakage, jailbreaks… |
| Ops | Is it fast and affordable? | Latency, cost, tokens |

This part covers **quality**, and the technique it needs: **G-Eval**, an important concept that often comes up in interviews.

### The three quality metrics

| Metric | Question | Example |
|---|---|---|
| **Correctness** | Is the answer factually right? | "What is precision?" → the definition must actually be correct |
| **Completeness** | Does it cover **every part** of the question? | "What are recall *and* precision?" → explaining only recall is a partial answer |
| **Style** | Does it explain the way the course teaches? | The course explains topics as **Why → What → How**; the doubt-solver should too |

---

## So far, every metric has been count-based

The five metrics used so far (recall, precision, faithfulness, answer relevancy, contextual relevancy) follow the **same pattern**:

1. An LLM breaks the text into **claims**.
2. An LLM checks each claim (in the context? relevant to the question?).
3. **Count** the passing claims and compute a **ratio**.

**Example (faithfulness):** the answer has 4 claims, 3 are found in the context and 1 is invented → **3/4**.

The LLM only does a **small task** (split, then yes/no per claim). The score comes from **counting**.

---

## Some metrics can't be counted: they need judgment

### Style

Say the house style is **Why → What → How**. That structure exists at the level of the **whole answer**, not in each sentence. Splitting the answer into sentences and asking "does this sentence follow Why-What-How?" makes no sense.

What's needed is **judgment**: someone reads the whole answer and says, *"On a 1–5 scale, this matches the style at a 4."*

### Correctness

You *could* try counting: split the answer into claims and check each against a golden answer. But suppose the chatbot uses an **analogy** to explain something. On its own, the analogy has nothing to do with the golden answer, so the judge marks it as wrong and **penalizes a perfectly good answer**.

An analogy only makes sense **inside the full answer**. Correctness has to be judged at the **answer level**, not the claim level.

### Judgment-based metrics

| Count-based | Judgment-based |
|---|---|
| Recall, precision, faithfulness, answer relevancy, contextual relevancy | **Correctness, completeness, style**, helpfulness, **all safety metrics** |
| Split into claims → count → ratio | Read the whole answer → give a score |

The judgment can come from a **human** (expensive) or an **LLM**.

---

## The direct approach: just ask an LLM for a score

Take **correctness**.

**1. Golden dataset: question + correct answer.**

| Question | Expected (correct) answer |
|---|---|
| What is precision? | Of the retrieved items, the fraction that are relevant… |
| … (15 rows) | |

Here, "correct" means the **universally accepted answer** (what you'd find in a textbook or on Google), not necessarily how the course phrased it.

**2. Run the app:** send each question to the RAG chatbot → generated (actual) answer.

**3. Ask the judge:**

```
You are evaluating whether an AI's answer is correct.
Question: {question}
Expected answer: {expected_answer}
Actual answer: {actual_answer}

Compare the actual answer against the expected answer and decide how
factually correct it is. Give a score from 0 to 10, where 10 is fully
correct and 0 is completely wrong.
```

**4. Average** the scores over all 15 questions.

The difference from before: there's **no ratio**. The LLM does the **whole judgment** and returns a number. Swap the prompt and the same flow gives **completeness**, **helpfulness** and so on.

---

## Why the direct approach isn't reliable: high variance

It works in theory, but in practice the scores **vary a lot between runs**, even when nothing has changed (same question, same expected answer, same generated answer).

| Run | Average correctness |
|---|---|
| 1 | 60 |
| 2 | 70 |
| 3 | 75 |

With the count-based metrics, re-runs moved by about ±1 point (85 → 84 or 86), not by 10–15.

Other concerns are real but **not the main problem** here:
- **The judge can make mistakes:** assume a strong, state-of-the-art judge.
- **Latency and cost:** small, since it's only ~15 questions.
- **Prompt too long:** it isn't. The question, expected answer and actual answer are only a few lines each.

### Reason 1: the criteria is too vague (no "rulebook")

The only instruction is one line: *"decide how factually correct it is."* Each question is a **separate, independent LLM call**, and the judge can read that line **differently each time**. In one call it might focus on one aspect of correctness, in the next a different one.

There's no tight **constitution** saying exactly how to measure correctness.

### Reason 2: a single sampled score is unstable

The judge outputs one token, e.g. "8", and that token is **sampled from probabilities**:

| Score token | Run 1 | Run 2 |
|---|---|---|
| 6 | 9% | 9% |
| 7 | 40% | **51%** |
| 8 | **51%** | 40% |
| Output | **8** | **7** |

The judge was torn between 7 and 8. A small shift in how it reads the case flips the answer. Across 15 questions, these flips add up to big swings in the average.

**Try it yourself:** write a direct-scoring correctness eval and run it 3–4 times. The scores will vary a lot.

That's why **LLM-as-judge is not used directly** like this in industry for judgment metrics.

---

## The fix: G-Eval

**G-Eval** is a technique from a **2023 research paper** (*"G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment"*). It is designed to solve exactly this reliability problem. The paper is worth reading.

### Step 1: You provide two things

| Input | Example |
|---|---|
| **Metric name** | Correctness |
| **Criteria** (high-level) | "Compare the actual answer against the expected answer and decide how factually correct it is." |

### Step 2: The judge turns the criteria into evaluation steps

G-Eval brings in a judge LLM (the paper found **GPT-4** works best). It first asks the judge to use **chain-of-thought (CoT)** to convert the one-line criteria into detailed **evaluation steps**, the tight rulebook that was missing in the direct approach.

**Next:** [Part 2: How G-Eval works](application_evals_02_how_geval_works.md)
