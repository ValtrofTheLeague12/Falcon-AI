# Terminal AI — Code Generation RAG System (Chroma + Binary History)

> A terminal-first Retrieval-Augmented Generation (RAG) assistant focused on **code generation**. Supports **online models** (OpenAI GPT-4 via LangChain) and **offline** local models (Llama 3). Uses **Chroma DB** for vector storage (persistent via DuckDB/Parquet) and stores interactive session history as **binary files** for compact, fast persistence. Includes a helpful REPL with `clear` and `reset` commands to help users learn and experience the true power of AI-assisted development.

---

## Highlights

* Terminal REPL + single-shot CLI for code prompts.
* RAG: ingest code & docs → embed → store in Chroma → retrieve top-k context.
* **Online**: OpenAI GPT-4 (via LangChain `ChatOpenAI`).
* **Offline**: Llama 3 local runtimes (via `llama-cpp-python`, `vLLM`, or text-generation servers).
* **Hybrid**: Try online first; on failure, fallback to offline Llama 3 invocation.
* Vector store: **Chroma DB** with a persistent collection.
* **History persistence**: session history stored in compact binary files (custom protobuf, msgpack, or Python `pickle` with encryption) for efficiency and privacy.
* CLI commands: `clear` (clear screen), `reset` (clear conversation context), `history` (list recent prompts), `export` (export history), `ingest` (add repo/docs), `quit`.

---

## Architecture Overview

```
[Repo / Docs / Code] --> Ingestor --> Text Splitter --> Embeddings --> Chroma DB (DuckDB + Parquet)
                                           ↑
                                 Retriever (top-k)
                                           ↓
[User Prompt] --> Prompt Builder + Retrieved Context --> Model (Online GPT-4 OR Local Llama3)
                                           ↓
                            Post-processor (lint, tests, safety checks)
                                           ↓
                               Terminal UI (REPL / CLI)
                                     ↕
               Binary History Storage (msgpack/protobuf/pickled blobs) + Logs
```

---

## Commands

The following commands mirror functionality similar to your **Falcon.py** script:

### General Commands

* `-h, --help` : Show help menu.
* `-i, --info` : Show system information.
* `-v, --version` : Show version.
* `-b, --backup` : Backup system data.
* `-cc, --clear-cache` : Clear cache.
* `-gui, --graphical-interface` : Launch graphical interface.

### Prompt Execution

* `prompt run -q <query>` : Execute a prompt query.
* `prompt run -q <query> -r` : Execute with RAG enabled.
* `prompt` : If no query provided, interactive input will be requested.

### History Management

* `history -l, --logs` : Show logs.
* `history -ph, --prompt-history` : Show prompt history.
* `history -ch, --command-history` : Show command history.
* `clear` : Clear terminal screen (preserves history in binary files).
* `reset` : Reset current chat session.

### QA & Conversations

* `qa -sc` : Start QA session and save conversation.
* `qa -lo` : Load previous QA conversation.
* `qa -di` : Discard conversation.
* `-cr, --conversate-rag` : Conversational RAG mode (future expansion).

### Code Generation

* `generate` : Start code generator (online or offline fallback).
* `generate -gc` : Generate code with offline language choice:

  * `[1]` C → `.c`
  * `[2]` Python → `.py`
  * `[3]` Java → `.java`
  * `[4]` Bash → `.sh`

### RAG Operations

* `feed <file>` : Feed a document into RAG system.
* `-ur, --update-rag` : Update RAG vector storage (online or offline).

---

## Example Usage

```bash
# Prompt online
python Falcon.py prompt run -q "Refactor this function in Python" 

# Prompt with RAG offline fallback
python Falcon.py prompt run -q "Explain quicksort" -r

# Code generation
python Falcon.py generate

# History
python Falcon.py history --logs

# Feed documents to RAG
python Falcon.py feed ./docs/guide.md

# Update vector storage
python Falcon.py --update-rag
```
