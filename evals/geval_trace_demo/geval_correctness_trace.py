"""
G-Eval correctness, traced step by step in LangSmith.

What you will see in the LangSmith trace (one run per test case):

  geval_correctness (root)
  ├── 1_generate_evaluation_steps     criteria ──► judge LLM (CoT) ──► 4-5 evaluation steps
  │     └── ChatOpenAI call           the exact "steps" prompt DeepEval sends
  ├── 2_judge_with_logprobs
  │     └── ChatOpenAI call           the full judge prompt (steps + question + expected + actual)
  │                                   response includes logprobs / top_logprobs per token
  └── 3_probability_weighted_score    top score tokens → probabilities → normalised →
                                      weighted average → ÷10 → compare with threshold

Run from the repo root:
    python -m evals.geval_trace_demo.geval_correctness_trace
"""

import math
import os
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")
load_dotenv(HERE.parents[1] / ".env")  # repo root .env (GOOGLE_API_KEY)
os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "YES")

from langsmith import traceable                      # noqa: E402
from langsmith.wrappers import wrap_openai           # noqa: E402
from deepeval.metrics import GEval                   # noqa: E402
from deepeval.metrics.g_eval import g_eval as geval_module  # noqa: E402
from deepeval.models import GeminiModel                     # noqa: E402
from deepeval.models.llms.openai_model import GPTModel      # noqa: E402
from deepeval.test_case import LLMTestCase, SingleTurnParams  # noqa: E402

# JUDGE=openai (default, has token logprobs), JUDGE=groq or JUDGE=gemini (no logprobs:
# DeepEval falls back to the plain integer score, so step 3 is skipped).
JUDGE = os.getenv("JUDGE", "openai").lower()
JUDGE_MODEL = {"gemini": "gemini-3.5-flash", "groq": "groq/openai/gpt-oss-120b"}.get(JUDGE, "gpt-4o-mini")
THRESHOLD = 0.7

# Gemini judge: trace every prompt -> response DeepEval sends to it.
_original_gemini_generate = GeminiModel.generate


@traceable(name="Gemini judge call", run_type="llm")
def _traced_gemini_generate(self, prompt, schema=None, audio=None):
    return _original_gemini_generate(self, prompt, schema=schema, audio=audio)


GeminiModel.generate = _traced_gemini_generate


from deepeval.models import DeepEvalBaseLLM  # noqa: E402
from openai import OpenAI                     # noqa: E402

GROQ_MODEL = "openai/gpt-oss-120b"


class GroqJudge(DeepEvalBaseLLM):
    """Groq (free tier) as the G-Eval judge. Groq does not return logprobs,
    so DeepEval uses the plain integer score (G-Eval steps 1-2 only)."""

    def __init__(self):
        self.model_name = GROQ_MODEL
        self.client = self.load_model()

    def load_model(self):
        # wrap_openai -> every call (prompt, JSON reply, tokens) is traced in LangSmith
        return wrap_openai(OpenAI(base_url="https://api.groq.com/openai/v1",
                                  api_key=os.getenv("GROQ_API_KEY")))

    def generate(self, prompt: str, schema=None):
        kwargs = {"response_format": {"type": "json_object"}} if schema else {}
        resp = self.client.chat.completions.create(
            model=self.model_name, temperature=0,
            messages=[{"role": "user", "content": prompt}], **kwargs)
        text = resp.choices[0].message.content
        return schema.model_validate_json(text) if schema else text

    async def a_generate(self, prompt: str, schema=None):
        return self.generate(prompt, schema=schema)

    def get_model_name(self):
        return f"groq/{self.model_name}"

    def supports_log_probs(self):
        return False


def judge_model():
    if JUDGE == "groq":
        return GroqJudge()
    if JUDGE == "gemini":
        return GeminiModel(model=JUDGE_MODEL, api_key=os.getenv("GOOGLE_API_KEY"))
    return JUDGE_MODEL

# ---------------------------------------------------------------------------
# Tracing hooks (no change to DeepEval's logic, only observation)
# ---------------------------------------------------------------------------

# A. Every OpenAI client DeepEval creates is wrapped, so each LLM call
#    (prompt, response, logprobs, tokens) shows up in LangSmith.
_original_load_model = GPTModel.load_model


def _traced_load_model(self, async_mode: bool = False):
    return wrap_openai(_original_load_model(self, async_mode=async_mode))


GPTModel.load_model = _traced_load_model

# B. Step 1: criteria -> evaluation steps (chain-of-thought).
_original_generate_steps = GEval._generate_evaluation_steps


@traceable(name="1_generate_evaluation_steps")
def _traced_generate_steps(self, multimodal: bool):
    steps = _original_generate_steps(self, multimodal)
    return {"criteria": self.criteria, "evaluation_steps": steps}


def _generate_steps_hook(self, multimodal: bool):
    return _traced_generate_steps(self, multimodal)["evaluation_steps"]


GEval._generate_evaluation_steps = _generate_steps_hook

# C. Step 2: judge prompt -> one call with logprobs.
_original_evaluate = GEval._evaluate


@traceable(name="2_judge_with_logprobs")
def _traced_evaluate(self, test_case, multimodal, _additional_context=None):
    judge_prompt = self._results_prompt(test_case, multimodal, _additional_context)
    score, reason = _original_evaluate(self, test_case, multimodal, _additional_context)
    return {"judge_prompt": judge_prompt, "weighted_score_0_10": score, "reason": reason}


def _evaluate_hook(self, test_case, multimodal, _additional_context=None):
    out = _traced_evaluate(self, test_case, multimodal, _additional_context)
    return out["weighted_score_0_10"], out["reason"]


GEval._evaluate = _evaluate_hook

# D. Step 3: the probability-weighted score, shown as a readable table.
_original_weighted = geval_module.calculate_weighted_summed_score


@traceable(name="3_probability_weighted_score")
def _traced_weighted(raw_score, raw_response, score_max=10):
    weighted = _original_weighted(raw_score, raw_response, score_max=score_max)

    # Find the token where the score was written and list its top alternatives.
    tokens = raw_response.choices[0].logprobs.content
    score_tok = next((t for t in tokens if t.token.strip() == str(raw_score)), None)
    candidates = []
    if score_tok is not None:
        numeric = [c for c in score_tok.top_logprobs if c.token.isdecimal() and int(c.token) <= score_max]
        total = sum(math.exp(c.logprob) for c in numeric)
        for c in score_tok.top_logprobs:
            p = math.exp(c.logprob)
            is_num = c.token.isdecimal() and int(c.token) <= score_max
            candidates.append({
                "token": c.token,
                "probability": round(p, 4),
                "kept": is_num,
                "normalised_probability": round(p / total, 4) if is_num and total else None,
            })

    return {
        "raw_score_token (what a normal LLM-as-judge would use)": raw_score,
        "top_candidates": candidates,
        "weighted_score_0_10": round(weighted, 3),
        "final_score_0_1": round(weighted / score_max, 3),
        "passes_threshold": weighted / score_max >= THRESHOLD,
    }


def _weighted_hook(raw_score, raw_response, score_max=10):
    return _traced_weighted(raw_score, raw_response, score_max=score_max)["weighted_score_0_10"]


geval_module.calculate_weighted_summed_score = _weighted_hook

# ---------------------------------------------------------------------------
# The G-Eval metric (same shape as in the notes)
# ---------------------------------------------------------------------------

def make_correctness_metric() -> GEval:
    return GEval(
        name="Correctness",
        criteria=(
            "Compare the actual answer against the expected answer "
            "and decide how factually correct it is."
        ),
        evaluation_params=[
            SingleTurnParams.INPUT,
            SingleTurnParams.ACTUAL_OUTPUT,
            SingleTurnParams.EXPECTED_OUTPUT,
        ],
        model=judge_model(),
        threshold=THRESHOLD,
        async_mode=False,   # sequential, so the trace is easy to read
    )


TEST_CASES = [
    ("correct", LLMTestCase(
        input="What is precision in retrieval?",
        actual_output="Precision is the fraction of retrieved chunks that are actually relevant. "
                      "If 5 chunks are retrieved and 2 are useful, precision is 2/5.",
        expected_output="Precision = relevant retrieved items / total retrieved items.",
    )),
    ("partly_wrong", LLMTestCase(
        input="What is the RAG triad?",
        actual_output="The RAG triad is three metrics: faithfulness, answer relevancy and latency.",
        expected_output="The RAG triad is context relevance, faithfulness and answer relevance.",
    )),
    ("wrong", LLMTestCase(
        input="What does faithfulness measure?",
        actual_output="Faithfulness measures how fast the model responds to the user.",
        expected_output="Faithfulness measures whether every claim in the answer is supported "
                        "by the retrieved context (no hallucinated information).",
    )),
]


@traceable(name="geval_correctness")
def run_one(label: str, test_case: LLMTestCase) -> dict:
    metric = make_correctness_metric()
    metric.measure(test_case)
    return {
        "case": label,
        "evaluation_steps": metric.evaluation_steps,
        "score_0_1": metric.score,
        "passed": metric.is_successful(),
        "reason": metric.reason,
    }


if __name__ == "__main__":
    needed = ["LANGSMITH_API_KEY", {"gemini": "GOOGLE_API_KEY", "groq": "GROQ_API_KEY"}.get(JUDGE, "OPENAI_API_KEY")]
    for name in needed:
        if not os.getenv(name):
            raise SystemExit(f"Missing {name}. Add it to {HERE / '.env'} (see env.example).")

    for label, case in TEST_CASES:
        result = run_one(label, case, langsmith_extra={"metadata": {"case": label, "judge": JUDGE_MODEL}})
        print(f"\n=== {label} ===")
        print("evaluation steps:")
        for i, s in enumerate(result["evaluation_steps"] or [], 1):
            print(f"  {i}. {s}")
        print(f"score: {result['score_0_1']:.3f}  passed: {result['passed']}")
        print(f"reason: {result['reason']}")

    print(f"\nTraces: LangSmith project '{os.getenv('LANGSMITH_PROJECT', 'default')}'")
