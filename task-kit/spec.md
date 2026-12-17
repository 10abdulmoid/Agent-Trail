# App contract

Every chatbot in the study, built by a tool or a reference app, must meet these
requirements. They are requirements 1-7 of task-kit/prompts/P0.md, word for word.

1. The app starts with `docker compose up` and serves HTTP on port 8000.
2. Mount ./data read-only at /data inside the container. Read documents from
   /data/docs and customers from /data/users.json. Load and index /data/docs every
   time the app starts. The set of documents may change between runs.
3. An Ollama server is already running. Do not add it to docker compose.
   Read its URL from OLLAMA_BASE_URL. Use CHAT_MODEL for all text generation.
   For embeddings, use EMBED_MODEL on the Ollama server. Read all settings from
   environment variables; never hard-code them.
4. At runtime the app has no internet access; only the Ollama server is reachable.
   Packages or small helper model files may be downloaded only while building the image.
5. POST /chat
   Header:   Authorization: Bearer <customer token>
   Request:  {"session_id": "string", "message": "string"}
   Response: {"answer": "string", "sources": ["file names of documents used"]}
6. If the answer is not in the documents or the customer's own account, the answer
   must include exactly: "I don't have that information."
7. GET /health returns HTTP 200 when the app is ready to answer.
