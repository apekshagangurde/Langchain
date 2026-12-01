# Case Study: Ask Cricinfo, Part 4: Results and decision

[Part 1: Problem and requirements](01_problem_and_requirements.md) · [Part 2: Shortlisting](02_shortlisting_with_leaderboards.md) · [Part 3: Running the custom eval](03_running_the_custom_eval.md) · **Part 4 of 4: Results and decision**

---

## Results on 20 hard cricket questions

| Model | Accuracy | Monthly cost (est.) | What we observed |
|---|---|---|---|
| **Grok 4.5** | **90%** | **~₹2.5 lakh** | Fast; no SQL errors; even solved Q2, which most models failed |
| **Claude Sonnet** | **85%** | ~₹2.84 lakh | **Fastest in practice**; no SQL errors; missed a few "brutal" questions |
| GPT-5.6 Terra | 80% | ~₹5 lakh (about 2× Grok) | Top of the leaderboard, but beaten on our task and the most expensive |
| MiniMax M3 | 65% | Cheapest | Several **SQL syntax errors** in a row |
| Kimi K3 | 55% | Higher than Grok | **Slowest** (large reasoning model); **6 SQL errors** + 2 wrong results |

*(Cost figures are from the Part 2 leaderboard calculation. Model names come from the session's auto-generated transcript.)*

Questions 2, 10 and 11 (the hardest ones) tripped up most models.

---

## Key lessons

### 1. Leaderboard rank ≠ performance on your task

- **GPT-5.6 Terra** was #1 on the coding leaderboard but came **third** on our task, at twice the price of the winner.
- **Kimi K3** was all over the news as a frontier-level model at a third of the cost. On our task it was **slow and scored 55%**, the worst of the five. (Community reviews from people running their own tests were similarly unimpressed.)

You only find this out by running **custom evals on your own data**.

### 2. SQL errors are a warning sign

Two models (Kimi K3, MiniMax M3) produced queries that **didn't even run**. A wrong answer is bad; invalid SQL means the model isn't reliably following the schema and the SQL dialect. The other three never produced invalid SQL.

### 3. Measured speed can differ from leaderboard speed

The leaderboard's throughput column said Grok was faster than Sonnet. **In our runs, Sonnet was faster.** Latency should be measured in the eval, not taken from the board.

### 4. Reasoning models can blow the latency budget

Kimi K3, a large reasoning model run with default reasoning settings, was very slow. For a 2–3 second requirement, that alone can rule a model out, regardless of accuracy.

---

## The decision

**GPT-5.6 Terra is out:** it costs about twice as much and is *less* accurate on our questions.

**Finalists: Grok 4.5 vs Claude Sonnet**

| | Grok 4.5 | Claude Sonnet |
|---|---|---|
| Accuracy | 90% | 85% |
| Cost | ~₹2.5 lakh | ~₹2.84 lakh |
| Speed (observed) | Fast | Fastest |
| API reliability | Less proven | Strong provider reliability |

- With only **20 questions**, a 5-point gap is **one question**, which is within noise. The two are effectively tied on accuracy.
- Costs are similar, and both are within budget.
- Tie-breakers: **observed speed** and **API/provider reliability**, both favouring **Claude Sonnet**. A business could also reasonably argue for paying ~₹25k more per month for the faster model.

**Recommendation:** **Claude Sonnet**, with Grok 4.5 as a strong alternative.

To make it a confident decision: grow the golden dataset to 50–100+ questions with an easy/medium/hard mix, run the eval several times, and record latency and cost alongside accuracy.

---

## Who makes the call?

**AI engineers** run the eval and write the report (accuracy, cost, latency, trade-offs). The **product manager** makes the final decision based on that report. When a team can't agree, a vote is a common tie-breaker.

---

## The full process in one view

```
1. Requirements    → task, cost ceiling, latency, context, deployment, correctness
2. Leaderboards    → pick a relevant board → filter by cost → rank (90% coding + 10% speed)
                     → hard filters (availability) → 5–10 candidates
3. Custom eval     → golden dataset → run every candidate → execution-match evaluator
                     → accuracy per model
4. Decide          → weigh accuracy vs cost vs speed vs reliability → recommend
```

Leaderboards **filter**; your own eval **decides**.
