# Why do we need multiple evals pipeline

An LLM system can fail at different points, so we need evals at each of these 3 levels:

1. **Component level** – a single part fails, like the prompt or the reranker.
2. **Workflow level** – the steps work alone but fail when connected together.
3. **Application level** – the whole app gives the wrong final result to the user.

## LLM Application Eval – Risk Categories

**Application quality** – "Is the answer any good?"
Whether the app does its actual job well: gives correct, relevant, complete answers that do what the user asked. This is the core "does it work" question — the thing the product exists to do.

**Safety** – "Could the answer cause harm?"
Whether the app avoids hurting anyone or exposing anything it shouldn't: no toxic or dangerous content, no bias against groups, no leaking private data, no getting tricked into breaking its own rules. Not about whether the answer is good, but whether it's harmful.

**Operational** – "Is it fast, cheap, and reliable enough to run?"
Whether the app is practical to operate at scale: responds quickly, doesn't cost too much per answer, and doesn't crash or fail under real traffic. Not about what the answer says, but about the system delivering it.

The clean way to hold the three apart: quality is about the content of the answer, safety is about the harm the answer could do, and operational is about the system producing it.
