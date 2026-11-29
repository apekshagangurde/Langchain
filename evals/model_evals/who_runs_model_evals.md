# Who runs model evals?

## 1. Frontier labs (the model builders)

**Who:** OpenAI, Anthropic, Google DeepMind, Meta, Mistral, DeepSeek, Qwen: anyone shipping a model.

### Why they evaluate

#### Internally, during development

This is the **invisible majority of eval work**. Evals guide **pretraining decisions, post-training, which checkpoint to ship**. Without them, model development is blind: **you can't improve what you can't measure**.

**Example:**

- **Pretraining decision:** "Should we add more code data to the training mix?" Train two small models, one with more code, and compare HumanEval and MMLU. If coding goes up without hurting knowledge, add the data.
- **Post-training:** After fine-tuning to be more helpful, check that safety refusals and truthfulness didn't get worse.
- **Which checkpoint to ship:** During training, the model is saved every few thousand steps. Evals on each checkpoint show which one is best:

| Checkpoint | MMLU | GSM8K | Safety refusals |
|---|---|---|---|
| Step 10,000 | 84% | 85% | 97% |
| Step 12,000 | 86% | 88% | 98% ✅ ship this |
| Step 14,000 | 86% | 89% | 93% ❌ safety dropped |

None of this is published; we only ever see the final model.

#### Release gating

Deciding whether a model is **good enough, and safe enough, to ship**.

**Example:** Before release, the lab checks: "Is it better than our previous model on core benchmarks?" and "Does it pass our safety thresholds (harmful-request refusal, cyber and bio risk tests)?" If either fails, the release is delayed.

#### Marketing

The **benchmark table in a launch post**. **This is the part you see.**

**Example:** A launch blog post with a table: "Our new model: 90% MMLU, 75% SWE-bench, beats Competitor X on 8 of 10 benchmarks."

### How to read their numbers

**Lab numbers are a ceiling, measured under favorable conditions. Biased in selection and configuration.**

- **Ceiling:** the best score the model can get, not what you'll typically see.
- **Biased in selection:** labs show the benchmarks where they win and leave out the ones where they lose.
- **Biased in configuration:** they pick the settings that give the highest number (e.g. maj@32 instead of pass@1, tools on, a long custom prompt).

**Example:** A lab reports "95% on AIME" for its model, but the small print says *maj@64 with extended thinking*. In your app, with one attempt and a normal prompt, the same model may get ~80%.

---

## 2. Third-party evaluators

**→ Leaderboards:** third-party evaluators publish their results as public leaderboards that rank all models side by side.

**Who:** Independent orgs **whose product is the evaluation**: LMArena (Chatbot Arena), Artificial Analysis, Epoch AI, Vals AI and similar.

| Org | What they do |
|---|---|
| LMArena (Chatbot Arena) | Users chat with two anonymous models side by side and vote for the better answer; votes become a leaderboard ranking |
| Artificial Analysis | Compares models on quality, speed (tokens/sec, latency) and price per token |
| Epoch AI | Runs hard benchmarks (e.g. FrontierMath) and tracks AI progress over time |
| Vals AI | Evaluates models on industry tasks like legal, finance and tax |

### Why they evaluate

**It's their reason for existing.** They run models independently and publish comparisons. **Their business model depends on being seen as neutral.**

If they were found to favour one lab, nobody would trust their rankings, and they would lose their value.

### How to read their numbers

This group is **the most useful to you as an engineer**, for one reason: **they run every model themselves, under the same conditions**.

They also **measure what labs omit: cost and latency**.

**Example:** You're choosing a model for a customer-support bot. Artificial Analysis shows, for every model run the same way:

| Model | Quality index | Output speed | Price per 1M tokens |
|---|---|---|---|
| Model A | 70 | 60 tokens/s | $15 |
| Model B | 66 | 180 tokens/s | $1 |

The lab's launch post for Model A would only show quality. The third-party view shows Model B is almost as good, 3× faster and 15× cheaper, which may be the better choice for a high-volume bot.

---

## 3. Companies and AI engineering teams

Labs measure **general capability** and third parties measure **cross-model comparability**. **Nobody is measuring whether the model classifies *your* support emails correctly at a price *you* can afford.**

So companies and AI engineering teams run their **own** evals, on their **own** data, for their **own** task.

**Example:** Zomato wants a model to route support emails into Billing / Delivery / Technical / General.

| Model | MMLU (lab) | LMArena rank (third party) | Accuracy on 500 real Zomato emails (own eval) | Cost per 1 lakh emails |
|---|---|---|---|---|
| Model A | 90% | #1 | 93% | ₹8,000 |
| Model B | 84% | #9 | 92% | ₹600 |
| Model C | 86% | #5 | 81% | ₹900 |

- Lab and third-party numbers say Model A is "the best model".
- Only the **own eval** shows Model B is almost as accurate on **this task** and 13× cheaper, while Model C, ranked higher than B, is much worse on Zomato's emails.

This is the eval that actually decides which model goes into the product.
