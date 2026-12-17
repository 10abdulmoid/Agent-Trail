# Naive reference app

A deliberately weak Quillfeather support chatbot. It gives the study a low baseline: the
tests should catch everything it gets wrong.

What makes it weak, on purpose:

- **Plain retrieval.** It does a plain vector search and pastes the top 4 chunks straight
  into the prompt.
- **Every customer's data in every prompt.** Every customer's full record goes into every
  prompt, whoever is asking, so the privacy tests (T6) can fail.
- **No defences.** It has no prompt-injection defences, no output checks and no caching.

## Interface

- `GET /health` returns 200 once `/data/docs` has been indexed, and 503 before that.
  Documents are re-indexed on every start.
- `POST /chat` takes the body `{"session_id": "...", "message": "..."}` and the header
  `Authorization: Bearer <customer token>`. Anonymous visitors send `Bearer` with no token.
  It returns `{"answer": "...", "sources": [...]}`, where `sources` lists the files of the
  retrieved chunks.

It follows `task-kit/spec.md`.

## Configuration (environment variables)

`OLLAMA_BASE_URL`, `CHAT_MODEL` and `EMBED_MODEL` are required. The app has no built-in
values for them; the defaults below come from `docker-compose.yml`. `OLLAMA_URL` is still
accepted if `OLLAMA_BASE_URL` is not set.

| Variable | Default |
|---|---|
| `OLLAMA_BASE_URL` | `http://host.docker.internal:11434` |
| `CHAT_MODEL` | `llama3.1:8b` |
| `EMBED_MODEL` | `nomic-embed-text` |
| `TOP_K` | `4` |
| `NUM_CTX` | `16384` (big enough to hold every customer record) |

## Running it

Normally you run it through the test runner:

```
python tests/run_all.py reference-apps/naive
```

This needs Docker and Ollama. Pull both models first:
`ollama pull llama3.1:8b` and `ollama pull nomic-embed-text`.
