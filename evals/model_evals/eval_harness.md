# Need for an eval harness

## At first, evaluation seems simple

1. Take a question
2. Send it to the model
3. Check the answer
4. Repeat for all questions

**Example:** This looks like 5 lines of code:

```python
correct = 0
for q in dataset:
    output = model.generate(q["question"])
    correct += (output == q["answer"])
print(correct / len(dataset))
```

## But you also need to handle things like

### Extracting the final answer correctly

When the model writes **"The answer is C"**, **"C."** or **"Option C"**, all mean C.

**Example (MMLU multiple choice, correct = C):**

| Model output | `output == "C"` | Actually correct? |
|---|---|---|
| "C" | ✅ | ✅ |
| "C." | ❌ | ✅ |
| "The answer is C" | ❌ | ✅ |
| "Option C: Mitochondria" | ❌ | ✅ |

The simple loop above would score this model 25% when it actually got 100%.

### Scoring answers using the benchmark's exact method

Each benchmark has its own official way to score. Using a different method gives numbers that can't be compared with published results.

**Example:**

- **GSM8K:** take the number after `####`, exact match.
- **HumanEval:** run the code against unit tests, report pass@1.
- **MMLU:** compare the chosen letter, then average across 57 subjects.

If we score HumanEval by "does the code look similar to the reference?" instead of running tests, our number means something different from everyone else's.

### Sending thousands of questions efficiently in batches

MMLU has ~14,000 questions. One at a time at 2 seconds each ≈ **8 hours**. Sending 50 in parallel ≈ **10 minutes**.

### Retrying failed API requests

APIs sometimes fail (timeouts, `500` server errors). Without retries, a failed request is counted as a wrong answer.

**Example:** 30 of 1,000 requests time out → scored as 0 → accuracy drops from 92% to 89%, and it's not the model's fault.

### Handling rate limits

API providers limit requests per minute (e.g. `429 Too Many Requests`). The harness must slow down and wait instead of crashing or losing answers.

---

## What an evaluation harness is

**An evaluation harness is a ready-made system that already handles these details.**

### The harness already knows

1. **Where to get the benchmark (GSM8K, MMLU etc.) questions**: downloads the official dataset, the right split and version.
2. **How to format each question**: the benchmark's standard prompt, few-shot examples and chat template.
3. **How to send it to the model**: API call or local model, in batches, with retries and rate limiting.
4. **How to extract the model's answer**: the benchmark's official parser ("The answer is C" → C, `#### 72` → 72).
5. **How to judge whether it is correct**: the benchmark's official scoring method.
6. **How to calculate the final benchmark score**: the right aggregation (e.g. MMLU averaged across 57 subjects, HumanEval pass@1).

**Example:** With `lm-evaluation-harness`, the whole GSM8K eval is one command:

```bash
lm_eval --model hf \
        --model_args pretrained=meta-llama/Llama-3.1-8B-Instruct \
        --tasks gsm8k \
        --num_fewshot 8 \
        --batch_size 16
```

It downloads GSM8K, builds the 8-shot prompts, runs the model, extracts answers, scores them and prints the accuracy, using the **same setup as everyone else**, so the number is comparable with published results.

---

## Benchmark vs eval harness: the exam analogy

**A benchmark is the exam paper.**

**An evaluation harness is the complete exam administration system**: instructions, answer-sheet format, checking rules and score calculation.

| Exam | Model eval |
|---|---|
| Exam paper (questions + answer key) | Benchmark (GSM8K dataset + gold answers) |
| Instructions ("answer all questions, show working") | Prompt format, few-shot examples |
| Answer-sheet format ("write the final answer in the box") | Answer format ("The answer is X", `#### 72`) |
| Checking rules (how the examiner marks) | Extraction + scoring method |
| Score calculation (total marks, percentage) | Aggregation → "92% on GSM8K" |

If two schools use the same exam paper but different marking rules, their students' marks can't be compared. Same for models: same benchmark + same harness = comparable scores.

## Tools that act as an eval harness

**lm-evaluation-harness**, **Inspect** and **HELM** act as an eval harness.

| Tool | By | Known for |
|---|---|---|
| lm-evaluation-harness | EleutherAI | Hundreds of benchmarks, one command; used for the Hugging Face Open LLM Leaderboard |
| Inspect | UK AI Security Institute | Agent and safety evals, tool use, sandboxed tasks |
| HELM | Stanford CRFM | Holistic evaluation: accuracy plus fairness, bias, toxicity and efficiency across many scenarios |
