# RAG Component Evals, Part 1: Project Setup and Building the Retriever

**Part 1 of 7: Setup and retriever** · [Part 2: Retriever metrics](component_evals_02_retriever_metrics.md) · [Part 3: Contextual recall and precision](component_evals_03_contextual_recall_precision.md) · [Part 4: Golden dataset and DeepEval](component_evals_04_golden_dataset_and_deepeval.md) · [Part 5: Running and improving](component_evals_05_running_and_improving.md) · [Part 6: Generator metrics](component_evals_06_generator.md) · [Part 7: Generator eval and tuning](component_evals_07_generator_eval_and_tuning.md)

Big picture: [Building an eval suite](rag_eval_suite.md)

The **eval suite** tests a RAG app at three levels: **component**, **pipeline** and **application**. This part covers the first level, the **components**:

| Component | Job |
|---|---|
| **Retriever** | Given a query, fetch the relevant context from the vector DB |
| **Generator** | Given the query + context, write a relevant answer |

The order is **build → evaluate → move on**, the same way you write and test one function at a time in software:

```
build retriever → evaluate retriever → build generator → evaluate generator
→ build pipeline → evaluate pipeline → full app → application-level evals
```

Running example: the **course doubt-solver**, a chatbot that answers students' doubts using lecture transcripts.

---

## Project setup

### Folder structure

Use a fixed structure from day one, rather than creating files randomly:

```
rag-eval-project/
├── data/       # knowledge base: lecture transcripts (.vtt files)
├── src/        # the app: retriever.py, generator.py, rag_pipeline.py, UI later
├── evals/      # eval pipelines: retriever eval, generator eval, pipeline eval…
├── goldens/    # golden datasets
├── .env        # API keys (e.g. OPENAI_API_KEY)
└── pyproject.toml
```

### The knowledge base

Each lecture has a **transcript** in `.vtt` format, which looks like movie subtitles: a timestamp line followed by what was said at that moment.

```
00:12:04.000 --> 00:12:09.500
Regression testing means running the eval suite on the new version...
```

Long lectures (around 2 hours each) give long files. These transcripts are the chatbot's knowledge base.

### Environment

Use **uv** to create a project-local virtual environment (Python 3.11) instead of installing packages globally:

```bash
uv init --python 3.11
uv add langchain langchain-openai langchain-chroma openai deepeval pytest python-dotenv
```

| Library | Why |
|---|---|
| `langchain` | Loading, chunking, vector store, retriever |
| `openai` | Embedding model + LLM |
| `deepeval` | Running the evals |
| `pytest` | DeepEval's tests are pytest-style |
| `python-dotenv` | Load the API key from `.env` |

---

## Building the retriever (`src/retriever.py`)

A retriever takes a query, **embeds** it into a vector, searches the vector DB and returns the **k nearest chunks**. These chunks become the **context**.

### Flow

```
.vtt transcripts
   │  load_transcripts(): drop timestamp lines, keep only the text,
   │                      store the session number in metadata
   ▼
LangChain Documents
   │  chunk: chunk_size=750, chunk_overlap=100
   ▼
chunks (~800)
   │  embed with text-embedding-3-small → store in Chroma ("chroma_store/")
   ▼
vector DB ──► .as_retriever(k=5) ──► retriever.invoke("What is regression testing?")
```

### Key decisions

**1. Strip the timestamps.** If timestamp lines stay mixed into the text, every chunk is broken up by things like `00:12:04 --> 00:12:09`. The embedding then captures the meaning poorly, which hurts retrieval quality. So the loader skips any line containing a timestamp and joins the rest into plain text.

**2. Keep the session number in metadata.** Each document records which session it came from. Later, the generator can **cite** it: "This was covered in Session 5."

```python
Document(page_content=text, metadata={"session": "session_05"})
```

**3. Build the vector DB only once.** `load_store()` checks whether `chroma_store/` already exists. If it doesn't, it loads, chunks, embeds and saves. If it does, it just loads it. This avoids paying for embeddings on every run.

**4. Starting parameters** (to be tuned later using the evals):

| Parameter | Value |
|---|---|
| Embedding model | `text-embedding-3-small` |
| Chunk size | 750 |
| Chunk overlap | 100 |
| k (chunks returned) | 5 |

### Sanity check

Run `retriever.py` with *"What is regression testing?"*. The first run is slower because the vector DB is being created. If the 5 returned chunks talk about regression testing, the retriever **works**.

"Works" is not the same as "works **well**". That's what the evaluation in Part 2 measures.

### When documents change

Suppose a new lecture transcript is added. In this simple setup you **delete `chroma_store/` and re-run** so everything gets re-embedded.

In production, **ingestion** (load → chunk → embed → store) and **retrieval** (query → search) should be **decoupled**, so new documents are added incrementally. The code here is kept basic on purpose because the focus is evaluation, not app engineering.

**Next:** [Part 2: Evaluating the retriever](component_evals_02_retriever_metrics.md)
