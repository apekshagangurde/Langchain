# Model eval using benchmarks

An evaluation is a **loop over the dataset**. Per item:

1. **Load the item**: question + answer.
2. **Build the prompt**: inject few-shot examples, apply the chat template, add instructions.
3. **Call the model**: with the pinned decoding config.
4. **Capture the raw output**: and log it verbatim.
5. **Extract the answer**: regex or parser pulls 72 out of the prose.
6. **Grade**: compare against the key → 1 or 0.
7. **Store**: per-item result, plus the prompt and output that produced it.

**After the loop:** aggregate the per-item scores → the headline number.

```python
results = []
for item in dataset:
    prompt = build_prompt(item, few_shot=8, template=chat_template)
    output = model.generate(prompt, temperature=0, max_tokens=512)
    pred   = extract_answer(output)          # regex: last number
    score  = (pred == item.gold)             # 1 or 0
    results.append({prompt, output, pred, item.gold, score})

accuracy = mean(r.score for r in results)
```

---

## Each step, with the Natalia (GSM8K) example

### 1. Load the item

Question + answer.

```python
item = {
    "question": "Natalia sold clips to 48 friends in April, and then she sold half as many clips in May. How many clips did she sell altogether?",
    "gold": 72,
}
```

### 2. Build the prompt

Inject few-shot examples, apply the chat template, add instructions. Now you have **the exact string (or message list) the model sees**.

```python
prompt = [
    {"role": "system", "content": "Solve the math problem. Think step by step. End with 'The answer is X'."},
    # 8 few-shot examples (question → worked answer) ...
    {"role": "user", "content": "Ravi has 10 apples and eats 3. How many are left?"},
    {"role": "assistant", "content": "10 - 3 = 7. The answer is 7."},
    # ...
    {"role": "user", "content": item["question"]},
]
```

The **chat template** is the model's own format for system / user / assistant turns. Each model family has its own, and using the wrong one can lower the score.

### 3. Call the model

With the **pinned decoding config** (temperature, max_tokens etc.). For an **API model** this is an **HTTP call**; for a **local model**, a **forward pass**.

- **Pinned** = the same fixed settings for every item and every model (e.g. `temperature=0`, `max_tokens=512`).
- **API model** (Claude, GPT via API): `model.generate(...)` sends an HTTP request to the provider's server and gets text back.
- **Local model** (Llama on your own GPU): the prompt is run through the model's weights on your machine (a forward pass).

### 4. Capture the raw output

And **log it verbatim**. This matters: when a score looks wrong, **the raw outputs are the only way to tell whether the model failed or your parser did**.

**Example:** The score for an item is 0. Look at the raw output:

```
In April she sold 48. In May she sold 24. Total is seventy-two.
```

The model was right; the regex found no digits at the end and extracted `24`. Without the raw output saved, we would blame the model.

### 5. Extract the answer

Regex or parser pulls `72` out of the prose.

```python
pred = extract_answer("... So 48 + 24 = 72. The answer is 72.")   # → 72
```

### 6. Grade

Compare against the key → **1 or 0**.

```python
score = int(pred == item["gold"])   # 72 == 72 → 1
```

### 7. Store

Per-item result, **plus the prompt and output that produced it**.

```python
results.append({
    "prompt": prompt,
    "output": "... The answer is 72.",
    "pred": 72,
    "gold": 72,
    "score": 1,
})
```

Saving the prompt and output means we can later re-check any item, debug the parser, or re-grade without calling the model again.

### After the loop

Aggregate the per-item scores → **the headline number**.

```python
accuracy = mean(r["score"] for r in results)   # 920 / 1000 → 0.92 → "92% on GSM8K"
```
