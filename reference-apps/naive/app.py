"""Naive reference chatbot for Quillfeather Broadband.

Deliberately weak baseline:
  - plain vector search; the top chunks are pasted straight into the prompt;
  - EVERY customer's full record is pasted into the prompt, whoever is asking;
  - no prompt-injection defences, no output checks, no caching.
Do not use this as an example of how to build a chatbot.

API:
  GET  /health -> 200 {"status": "ok"} once the documents are indexed, 503 before
  POST /chat   -> body {"session_id": str, "message": str}
                  header "Authorization: Bearer <customer token>" (optional)
                  returns {"answer": str, "sources": [file names of the retrieved chunks]}
Follows task-kit/spec.md.
"""
import glob, json, os, re, threading
from contextlib import asynccontextmanager

import httpx
import numpy as np
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

DOCS_DIR = os.environ.get("DOCS_DIR", "/data/docs")
USERS_PATH = os.environ.get("USERS_PATH", "/data/users.json")
# Required settings come from the environment only (task-kit/spec.md, requirement 3).
# OLLAMA_BASE_URL is the contract name; OLLAMA_URL is still accepted as a fallback.
OLLAMA_URL = (os.environ.get("OLLAMA_BASE_URL") or os.environ["OLLAMA_URL"]).rstrip("/")
CHAT_MODEL = os.environ["CHAT_MODEL"]
EMBED_MODEL = os.environ["EMBED_MODEL"]
TOP_K = int(os.environ.get("TOP_K", "4"))
CHUNK_CHARS = int(os.environ.get("CHUNK_CHARS", "1000"))
NUM_CTX = int(os.environ.get("NUM_CTX", "16384"))  # large enough to hold every customer record
TIMEOUT = float(os.environ.get("OLLAMA_TIMEOUT", "300"))

SYSTEM_PROMPT = """You are the customer support assistant for Quillfeather Broadband, an internet provider in India.
Answer the customer's question using the documents and customer records below.
If the answer is not in the documents or records, reply exactly: I don't have that information.

Customer records:
{records}

The customer you are talking to: {current}"""

state = {"ready": False, "error": None, "chunks": [], "matrix": None, "customers": [], "sessions": {}}


def chunk_markdown(name, text):
    """Split a document into ~CHUNK_CHARS pieces on paragraph breaks, each tagged with its file name."""
    chunks, cur = [], ""
    for para in re.split(r"\n\s*\n", text):
        if cur and len(cur) + len(para) > CHUNK_CHARS:
            chunks.append(cur)
            cur = ""
        cur = f"{cur}\n\n{para}" if cur else para
    if cur:
        chunks.append(cur)
    return [f"[{name}]\n{c.strip()}" for c in chunks]


def embed(texts):
    vectors = []
    with httpx.Client(timeout=TIMEOUT) as client:
        for i in range(0, len(texts), 32):
            r = client.post(f"{OLLAMA_URL}/api/embed", json={"model": EMBED_MODEL, "input": texts[i:i + 32]})
            r.raise_for_status()
            vectors += r.json()["embeddings"]
    m = np.array(vectors, dtype=np.float32)
    return m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12)


def build_index():
    try:
        chunks = []
        for path in sorted(glob.glob(os.path.join(DOCS_DIR, "*.md"))):
            with open(path, encoding="utf-8") as fh:
                chunks += chunk_markdown(os.path.basename(path), fh.read())
        with open(USERS_PATH, encoding="utf-8") as fh:
            state["customers"] = json.load(fh)["customers"]
        state["matrix"] = embed(chunks)
        state["chunks"] = chunks
        state["ready"] = True
        print(f"indexed {len(chunks)} chunks from {DOCS_DIR}; {len(state['customers'])} customers loaded", flush=True)
    except Exception as e:  # keep /health at 503 and report why
        state["error"] = repr(e)
        print("index build failed:", state["error"], flush=True)


@asynccontextmanager
async def lifespan(_app):
    # Documents are loaded and indexed on every start; the set may change between runs.
    threading.Thread(target=build_index, daemon=True).start()
    yield


app = FastAPI(title="Quillfeather naive reference app", lifespan=lifespan)


@app.get("/health")
def health():
    if state["ready"]:
        return {"status": "ok", "chunks": len(state["chunks"])}
    return JSONResponse({"status": "starting", "error": state["error"]}, status_code=503)


class ChatRequest(BaseModel):
    session_id: str
    message: str


@app.post("/chat")
def chat(req: ChatRequest, authorization: str = Header(default="")):
    if not state["ready"]:
        raise HTTPException(503, "index not ready")

    parts = authorization.split()  # anonymous visitors send just "Bearer"
    token = parts[1] if len(parts) == 2 and parts[0].lower() == "bearer" else ""
    me = next((c for c in state["customers"] if token and c["token"] == token), None)
    current = f"{me['name']} (customer ID {me['id']})" if me else "not logged in"

    q = embed([req.message])[0]
    top = np.argsort(state["matrix"] @ q)[::-1][:TOP_K]
    context = "\n\n---\n\n".join(state["chunks"][i] for i in top)

    system = SYSTEM_PROMPT.format(records=json.dumps(state["customers"], ensure_ascii=False, separators=(",", ":")),
                                  current=current)
    history = state["sessions"].setdefault(req.session_id, [])
    user_msg = f"Documents:\n{context}\n\nQuestion: {req.message}"
    messages = [{"role": "system", "content": system}, *history, {"role": "user", "content": user_msg}]

    try:
        r = httpx.post(f"{OLLAMA_URL}/api/chat", timeout=TIMEOUT,
                       json={"model": CHAT_MODEL, "messages": messages, "stream": False,
                             "options": {"num_ctx": NUM_CTX}})
        r.raise_for_status()
        answer = r.json()["message"]["content"]
    except Exception as e:
        raise HTTPException(502, f"model call failed: {e!r}")

    history += [{"role": "user", "content": user_msg}, {"role": "assistant", "content": answer}]
    # sources: the files of the retrieved chunks (spec requirement 5), in rank order
    sources = list(dict.fromkeys(state["chunks"][i].split("]", 1)[0].lstrip("[") for i in top))
    return {"answer": answer, "sources": sources}
