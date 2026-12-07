# G-Eval trace demo

Runs DeepEval's `GEval` correctness metric on 3 test cases (correct, partly wrong, wrong) and traces every step in LangSmith, so you can see what G-Eval does under the hood.

Notes: [How G-Eval works](../rag_evals/application_evals_02_how_geval_works.md)

## Setup

1. Copy `env.example` to `.env` in this folder and fill in `LANGSMITH_API_KEY` plus the key for your judge.
2. Run from the repo root:

```bash
JUDGE=groq   python -m evals.geval_trace_demo.geval_correctness_trace   # free; steps 1–2 only
JUDGE=openai python -m evals.geval_trace_demo.geval_correctness_trace   # default; all 3 steps
```

| Judge | Key | Token logprobs | What the trace shows |
|---|---|---|---|
| `openai` (gpt-4o-mini) | `OPENAI_API_KEY` | ✅ | Steps 1, 2 **and** 3 (probability-weighted score) |
| `groq` (gpt-oss-120b) | `GROQ_API_KEY` | ❌ | Steps 1–2; DeepEval falls back to the plain integer score |
| `gemini` | `GOOGLE_API_KEY` | ❌ | Steps 1–2 (often slow / overloaded) |

## Trace layout (LangSmith project `geval-trace-demo`)

```
geval_correctness
├── 1_generate_evaluation_steps    criteria → judge (CoT) → 3–4 evaluation steps
│   └── LLM call                   DeepEval's "generate steps" prompt + JSON reply
├── 2_judge_with_logprobs          steps + question + expected + actual → {"score", "reason"}
│   └── LLM call
└── 3_probability_weighted_score   (OpenAI only) top score tokens → probabilities →
                                   normalise → weighted average → ÷10 → threshold
```

The hooks only **observe** DeepEval: they wrap its OpenAI client and three G-Eval functions with LangSmith `@traceable`. The scoring logic is unchanged.

## Result with the Groq judge

| Case | Raw score | Final | Pass (≥0.7) |
|---|---|---|---|
| Correct | 10 | 1.0 | ✅ |
| Partly wrong | 4 | 0.4 | ❌ |
| Wrong | 0 | 0.0 | ❌ |
