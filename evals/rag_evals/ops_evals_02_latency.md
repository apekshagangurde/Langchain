# RAG Ops Evals, Part 2: Latency

[Part 1: What and why](ops_evals_01_what_and_why.md) · **Part 2: Latency** · [Part 3: Cost and reliability](ops_evals_03_cost_and_reliability.md)

Latency considerations come up a lot in interviews and when building chatbots at a company.

---

## What is latency?

**The amount of time a system takes to respond to a request.**

*Example:* the user types "What is MMLU?" and hits enter. How long until they see the full reply? That duration is the latency.

### The naive way

```
start timer
answer = rag_pipeline(question)   # retriever → context → generator → LLM → answer
stop timer
latency = stop - start
```

That's the core idea, but it isn't that simple. There are several considerations.

---

## Things to keep in mind when measuring latency

### 1. Prefer latency distributions over averages

In production, latency is shown on a dashboard card over a **time window**: last 1 hour, last 24 hours, last week, last month.

*Example:* in the last hour 2,000 students asked one question each → 2,000 latency values. Build a **distribution** (a PDF) from them: most around 2 s, a few around 1 s, a few around 4 s.

Don't report only the **mean**. Report percentiles too:

| Percentile | Meaning |
|---|---|
| **P50** | 50% of requests finished within this time (the **median**) |
| **P95** | 95% of requests finished within this time |
| **P99** | 99% of requests finished within this time |

The average case may be fine (2 s), but **P95/P99** (the **tail latencies**) show how bad it is for the users who waited the longest: basically the worst-case scenario, where user experience is worst. Tools like LangSmith calculate these for you.

### 2. Break end-to-end latency into components

**End-to-end latency** (question in → answer out) is always needed, but also report **component-level latency**.

*Example:* 4.5 s total = **1.5 s retriever + 3 s generator**. Break it down further: embedding, retrieval, reranking, generation. Then you can see where the time goes and where there's scope to reduce it.

### 3. Measure TTFT separately

**TTFT = time to first token.** LLM apps **stream**: the first token shows on screen as soon as it arrives, so the answer looks like it's being typed (as in ChatGPT or Claude).

Why streaming helps the user experience:
1. A big block of text appearing all at once is hard to read; words appearing gradually can be read along the way.
2. If an answer takes long to generate, waiting for all of it means a blank screen for a long time and the user gets restless. Streaming shows movement immediately, so they wait patiently.

So measure TTFT too: how long the LLM takes to produce the first token after the question is sent.

### 4. Watch for cold starts

**Cold start:** like a machine taking 5–10 s to boot. The same happens at server level, and the first request pays extra time because of:
- connection initialization
- model loading
- vector DB connection setup
- network handshake
- cache initialization
- container / serverless code starting

*Example from this course:* on the first run the code downloads the **reranker model from Hugging Face**; later questions don't.

So **skip the first one or two runs (warm-up)** and start measuring from the third.

### 5. Report token count and context size with latency

Latency depends on them: a long answer takes longer to generate; a large context takes longer to process.

### 6. Distinguish latency from throughput

| | Meaning | Restaurant analogy |
|---|---|---|
| **Latency** | Time to process **one** request | How long one customer waits for food at their table |
| **Throughput** | How many requests the system handles in a given time | How many customers the kitchen serves per hour |

Below the throughput threshold, latency is fine; cross it and latency rises.

*Example:* the server handles 10,000 concurrent users per second. One day 20,000 arrive at once. The first 10,000 are served; the next 10,000 wait in a **queue**, so their latency is high.

So always say under what load the latency was measured: on our machine it's **a single user**, so throughput doesn't come into it. On a server, report "with N concurrent users, latency was X".

### 7. Repeat runs: external APIs are noisy

10 questions sent once each → 10 latency values. Not reliable: the LLM is an external API and its server may have issues at that moment.

Send **each question multiple times** (e.g. 5 times → 50 values) and average, to reduce the noise.

### 8. Track failures separately from latency

| Experiment | P95 latency | Timeout rate |
|---|---|---|
| 1 | 3 s | 2% (1 of 50 not answered) |
| 2 | **2 s** | **8%** (4 of 50 not answered) |

Experiment 2 looks faster, but more questions timed out. Measured in isolation, latency gives a **false sense of improvement**: many questions aren't answered at all, and the ones that are have lower latency. Always measure timeouts and other reliability metrics alongside.

### 9. Define latency budgets (system and component level)

Decide a budget for your app/business, like a constitution: e.g. **P95 end-to-end latency must not exceed 3 s**; component level: **the retriever must not take more than 1 s**. The number comes from a mix of your app, your users and industry standards, but you must have **one number** in your script as the threshold not to cross.

### 10. Use representative, segmented workloads

The question set should represent everything users ask: e.g. of 10 questions, **3 easy, 4 medium, 3 complex**. Send only simple questions and you'll see low latency, deploy, and see very different numbers in production.

**All of this goes into the eval script.** It's not just start timer → call → stop timer.

---

## The script: `evals/eval_latency.py`

Written with **Claude**, giving it all the considerations above (~100 lines; read the docstring).

- **5 questions**, each **repeated 5 times** → 25 calls
- **2 warm-up runs** discarded (the first two runs overall, not two per question)
- **Budgets (SLOs):** P95 end-to-end ≤ **3 s**, P95 TTFT ≤ **1.2 s**

**Generator change:** added a **streaming** function to `src/generator.py` so TTFT can be measured (there was no streaming before).

Run: `python3 -m evals.eval_latency`

It takes a while because the RAG app runs 25 times. That's still too few: in practice you'd run it 500 or 1,000 times for reliable numbers.

### Output

Each row is a metric:

| Metric | Mean | P50 | P95 | P99 | Min | Max |
|---|---|---|---|---|---|---|
| **End-to-end** | 3.6 s | 3.8 s | **5.3 s** | 5.3 s | 1.3 s | 5.3 s |
| Retrieval | ~0.75 s | 0.76 s | 0.98 s | >1 s | | |
| Generation | 2.9 s | | | | | |
| **TTFT** | 1.6 s | ~1.6 s | **2.08 s** | 2.1 s | 1.3 s | |

- Retrieval + generation ≈ end-to-end. **The generator takes almost 4× longer** than retrieval: expected, since it calls the LLM while retrieval runs on our own machine. Retrieval values are tightly clustered.
- TTFT 1.6 s means on average the first token appears on screen 1.6 s after asking: not bad.
- Average answer length: **~1,158 characters**. Latency scales with output length.

**SLOs:**

| SLO | Target | Actual | |
|---|---|---|---|
| End-to-end P95 | 3,000 ms | 5,300 ms | ❌ |
| TTFT P95 | 1,200 ms | 2,081 ms | ❌ |

Failing both → the team must improve the pipeline.

---

## Ways to reduce latency

**1. Reduce generator time** (most of the time goes here):
- **Faster model:** e.g. Gemini 3.1 → its **Flash** variant. Quality may take a hit; decide based on whether quality or speed matters more for your app.
- **Model router:** read the question and judge simple vs complex. Simple → small model; complex → big model. Simple questions get faster, so the overall P95 can drop.
- **Concise answers / length cap** in the prompt, e.g. *"Make sure your answer does not exceed 500 words."*

**2. Reduce context size:** lower **k** (e.g. 10 → 5), or **contextual compression** (send a compressed version of the context). Compression itself takes time, so weigh the trade-off.

**3. Break the retriever down further:** time for embedding the query, vector DB retrieval and reranking. Analyse each to find scope (e.g. 700 ms → 500 ms).

**4. Caching:** if something repeats, store it instead of recomputing.
- **Embeddings:** the same question asked repeatedly → no need to vectorise again.
- **Retrieval:** same question → same retrieved context.
- **Reranking:** same question + same context → same ranking.
- **System prompt:** only the question and context change per query; the big block of rules in the generator is sent every time and can be cached.

**5. Optimise infrastructure distance:** vector DB in Mumbai, reranker API (e.g. **Cohere**) in the US, LLM API in Europe → the distance adds a fraction of a second. Put all of them in the region you serve (India region → all in India; US region → all in the US).

**Next:** [Part 3: Cost and reliability](ops_evals_03_cost_and_reliability.md)
