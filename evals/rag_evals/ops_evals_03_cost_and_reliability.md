# RAG Ops Evals, Part 3: Cost and Reliability

[Part 1: What and why](ops_evals_01_what_and_why.md) · [Part 2: Latency](ops_evals_02_latency.md) · **Part 3: Cost and reliability**

---

## Cost

**How much money the system spends to answer one query.**

### Where money goes in a RAG app

| Cost | Example |
|---|---|
| **LLM** (the biggest) | OpenAI / Anthropic API, charged per request based on input and output tokens |
| **Vector database** | A paid/commercial one like **Pinecone**, for better service and performance |
| **Reranker** | A paid reranking API like **Cohere** |
| **Embedding model** | Converting every question to a vector; small cost, but a cost |
| **Infrastructure** | Hosting the whole application |

Ask any company where they spent money like water and they'll say **LLM token burn**: it's the dominant factor. A real ops eval measures the whole system's cost, but here we assume the vector DB and reranker are free, the embedding model is small/local, and nothing is deployed, so **only LLM cost** is measured.

> **Cost** = the monetary expense of processing a user query, driven primarily by the LLM tokens consumed during generation.

### Calculating it

Each provider has a **rate per model**, usually per **1 million tokens**, different for **input** and **output**. Find it e.g. on **OpenRouter**. Rule of thumb: **output is ~4× more expensive** than input.

```
input cost  = input tokens  (system prompt + context + question) × input rate
output cost = output tokens (the LLM's answer)                   × output rate
LLM cost    = input cost + output cost
```

### Things to keep in mind

1. **Cost per query** is the most important number (more than cost in the last hour/day/month, though those are tracked too).
2. **Break total cost into input and output** to see where there's scope to reduce.
3. **Measure cost as a distribution:** e.g. 2,000 queries in an hour → 2,000 cost values. Look at **P95** and the **long tail**: normally a question costs 2 paise, but some cost ₹1.5 or ₹3. Analyse why.
4. **Segment by query type:** simple, medium, difficult.
5. **Set a cost budget:** the business team says "we can't spend more than X per month running this app". Translate it to per query, e.g. *no more than 50 paise on a complex question*.

### The script: `evals/eval_cost.py`

Also generated with Claude from these considerations (the **distribution** part isn't implemented yet; you can add it).

- **4 questions**, each sent **3 times** → 12 samples
- Pricing set for the model in use; budgets defined
- Fixed the USD→INR conversion: the script had 88; changed to ~95

**Runnable version in this repo:** [`evals/ops_eval_demo/eval_cost.py`](../ops_eval_demo/eval_cost.py) (Groq, includes the distribution and per-type breakdown). Run: `python -m evals.ops_eval_demo.eval_cost`

**Unlike latency, cost doesn't fluctuate much** offline vs after deployment, because the rates are the same. It's a more reliable offline metric.

### Output

- Model: **GPT-4o mini** for the RAG chatbot (and for the evals; don't confuse them). Pricing: **$0.15 input, $0.60 output** per 1M tokens (4×).
- Avg input tokens **~1,753**, of which **~1,109 cached** automatically. Avg output tokens **~209**.
- **Avg cost per query ≈ 2 paise.** Min and max are in a **very tight range**: cost is **stable**, unlike latency.
- **Input costs more than output here.** Usually it's the other way round: e.g. a coding agent gets one instruction as input ("generate this file") and does all the work in the output. Our app is the opposite.
- **Projection:** at 2,000 questions/day → **₹57/day, ~₹1,700/month**. More requests → higher numbers.
- **Within budget** → the SLO passes.

**About the caching:** we wrote no caching code. **OpenAI caches prompts automatically** on its side. It's caching aggressively here because the same question is sent 3–4 times in a row; in real production questions vary, so the cached share will be lower.

### Ways to reduce cost

1. **Reduce context size:** smaller chunks or contextual compression → fewer input tokens, and maybe shorter outputs too, since there's less to process.
2. **Make the system prompt efficient:** e.g. 1,000 tokens → 800 without losing the essence.
3. **Instruct concise answers / a word limit.**
4. **Use a cheaper model.**
5. **Caching** wherever possible; at least **prompt caching**, done effectively.

There aren't as many levers as for latency (where you can improve at every level of the system). Since most cost comes from the LLM, the **biggest lever is which model you use**: if cost grows too much at scale, switch to **open-source models** hosted on your own infra. Everything else gives roughly ±5%.

---

## Reliability

> **Reliability** = the ability of a RAG system to successfully serve requests without errors, timeouts, crashes or broken pipeline stages.

*Example:* 10 users ask one question each. 8 get answers; 2 see "try again after some time" (the API failed, the reranking API failed, the vector DB couldn't return context, the server was down…). The system is **80% reliable**.

### What to measure

| Metric | Meaning |
|---|---|
| **Success rate** | % of requests served successfully |
| **Error rate** | % of requests that failed (= 1 − success rate; they're complementary) |
| **Timeout rate** | % of requests that exceed the allowed time (different from an error) |
| **Retry rate** | % of requests that needed at least one retry |

### Things to keep in mind

1. **Measure overall success and failure rates.**
2. **Categorise failures** instead of one generic error rate. If the failure rate is 20%, break it down: LLM API failure, retriever failure, reranker failure, timeout, **rate limit** (more API requests than allowed in a time window), parser/formatting errors, internal exceptions in your code. This needs extra code: lots of `try/except` blocks around each API call, reranking step, etc., so you know where it broke. We haven't done this; a company-grade eval would.
3. **Measure reliability under load separately.** A pipeline can be highly reliable in a single-user offline test and start failing as **concurrency** rises. Thousands of users from different machines → failure rate always goes up.
4. **Use enough samples.** 25 or 50 questions is too few: 25/25 will likely pass. Send 1,000 and you'll see the one that errors.
5. **Use representative requests:** simple, long-context, complex, long-answer and edge-case queries. Complex queries may have a higher error rate than simple ones, so keep the segmentation.

### The script: `evals/eval_reliability.py`

Not production-grade, but does the job. Measures **error rate, success rate and retry rate**.

- **4 questions × 5 times** → 20 API hits; **max retries = 2**

**Output:** success rate **100%**, error rate **0%**, no retries needed (every answer on the first try).

Our setup is **too ideal to show bad numbers**: 20 requests from one laptop to a very reliable API (OpenAI). With e.g. **Ollama cloud models**, the reliability score would be a bit lower. Increase requests and users, or use a less reliable API, and these numbers spike. (Running DeepEval with 5 metrics on 100 goldens, or using an expensive model, also starts hitting **rate-limit errors**.) These numbers become meaningful **post-deployment**, with thousands of users in a time window.

### Q&A: separate budgets for dev testing vs production?

Generally no, at least not for **cost** (it stays the same). You might for **latency**, since production latency is usually higher than on your machine (servers in different places).

---

## Throughput (not covered)

How many requests you can serve in a given time. Tested with **load / stress testing** using dedicated software that simulates many requests hitting the app. Out of scope here, but important in a real company production setup.

---

## Wrap-up: the RAG eval suite is complete

```
Component level:   ✅ Retriever, generator
Pipeline level:    ✅ RAG triad
Application level: ✅ Quality: correctness, completeness, style
                   ✅ Safety: toxicity, leakage, scope adherence
                   ✅ Ops: latency (fails both SLOs), cost (~2 paise/query, within budget),
                          reliability (100% success)
Then:              ⬜ Regression testing, online evals
```

It took five sessions. Next: build a **regression testing** flow that uses this suite to tell, for any change, whether the system **improved, stayed the same or got worse**, and from that whether to deploy the new version. Then one session on **online evals**, and then **agent evaluation** (faster now that the fundamentals are clear).

**Next:** [Regression testing, Part 1: Concept and setup](regression_testing_01_concept_and_setup.md)
