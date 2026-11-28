# Reference-based vs reference-free evals

When we evaluate an LLM's output, there are two ways to judge it:

1. **Reference-based**: compare the output with a **correct answer (reference)** that we already have.
2. **Reference-free**: judge the output **on its own**, without any correct answer to compare with.

---

## 1. Reference-based evals

In reference-based evals, our golden dataset has a **reference** (the expected / gold answer) for every input.
We run the system and check how close its output is to that reference.

> Output + **Reference answer** → compare → score

### Example 1: Email routing (from the Zomato use case)

| Email | Reference (expected) | LLM output | Result |
|---|---|---|---|
| "I was charged twice for my order." | Billing | Billing | ✅ |
| "OTP is not coming." | Technical | General | ❌ |

We know the correct label, so we just compare: **Accuracy = correct / total**.

### Example 2: RAG retrieval

| Question | Reference (correct doc IDs) | Retrieved IDs | Recall |
|---|---|---|---|
| "What is the refund policy?" | doc_12 | doc_12, doc_4, doc_9 | 1 / 1 = 100% |

### Example 3: UPSC answer grading

The **SME marks** are the reference. We compare the LLM judge's marks with the SME marks using **MAE**.

### Common reference-based metrics

- **Exact match / accuracy**: output is exactly the same as the reference (labels, numbers)
- **Recall / precision**: did we find the correct items?
- **MAE**: how far the predicted score is from the reference score
- **Semantic similarity**: does the output *mean* the same as the reference, even with different words?

### Pros and cons

- ✅ Objective and easy to automate with code
- ✅ Clear right/wrong answer
- ❌ Someone must create the reference answers, which is slow and expensive
- ❌ Doesn't work well when many different answers can be correct

---

## 2. Reference-free evals

In reference-free evals, there is **no correct answer to compare with**.
We judge the output directly using **criteria or a rubric**, often with an LLM-as-a-judge or humans.

> Output (+ input / context) → judge with criteria → score

### Example 1: Chatbot helpfulness

> **Question:** "How do I make my resume stand out for a data analyst job?"
>
> **Answer:** "Highlight SQL, Excel and Python, add 2–3 projects, show results with numbers, keep it to one page."

There is no single "correct" answer here. A judge (human or LLM) asks: **"Is this helpful, clear and relevant?"** and gives a score out of 5.

### Example 2: Faithfulness in RAG (is the answer grounded in the context?)

> **Context retrieved:** "Refunds are processed within 5–7 working days."
>
> **Answer:** "Your refund will arrive within 24 hours."

We don't need a gold answer. We only check: **is the answer supported by the retrieved context?** Here it is not, so it's a hallucination. ❌

### Example 3: Safety / tone

> **Answer:** "That's a stupid question, just Google it."

No reference needed. The judge checks: **is it polite? Is it safe?** ❌ Not polite.

### Common reference-free checks

- **Helpfulness / relevance**: does it answer what the user asked?
- **Faithfulness / groundedness**: is it supported by the given context (no hallucination)?
- **Safety / toxicity**: is it harmful, biased or rude?
- **Format checks**: is it valid JSON, within the word limit, in the right language?

### Pros and cons

- ✅ No need to create gold answers, so it's faster to set up
- ✅ Works for open-ended answers where many answers can be correct
- ✅ Can run on **live production traffic** (where we never have a reference)
- ❌ More subjective; depends on how good the judge and rubric are
- ❌ LLM judges can be biased or inconsistent, so they need checking

---

## Reference-based vs reference-free: summary

| Aspect | Reference-based | Reference-free |
|---|---|---|
| Needs a correct answer? | Yes (gold / expected answer) | No |
| How it judges | Compare output with reference | Judge output using criteria / rubric |
| Typical method | Code-based (exact match, recall, MAE) | LLM-as-a-judge or human |
| Best for | Classification, retrieval, extraction, scoring | Open-ended answers, helpfulness, safety, faithfulness |
| Example | Email label = "Billing"? | Is this chatbot answer helpful? |
| Works in production? | Hard (no reference for live data) | Yes |
