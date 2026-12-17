# Sandbox

Every build runs with no internet access. `tests/run_all.py` always does this; there is no
switch to turn it off.

- **Building** the image (`docker compose build`) may use the internet, for example to install
  packages.
- **Running** it may not. The app runs only on `sandbox`, an internal Docker network. It can
  reach two things: the `ollama` container and the `gateway` container.
- **Ollama** runs as a container on that network (`ollama/ollama:0.40.22`, the same version as
  the host). It mounts the host's model folder read-only (`~/.ollama/models`, or `OLLAMA_MODELS`
  if set), so no model is downloaded. The app gets `OLLAMA_BASE_URL=http://ollama:11434`, and
  `OLLAMA_URL` with the same value, because the reference apps read that name.
- **Gateway** is a socat container on `sandbox` and on a normal network. It publishes port 8000
  to the host and forwards incoming connections to the app, so Promptfoo can reach the app. It
  only forwards inbound traffic; it gives the app no way out.
- The app's own published ports and `extra_hosts` (such as `host.docker.internal`) are removed.

After the app is healthy, the runner checks from inside the app container that
`https://example.com` and `http://example.com` fail, and that `http://ollama:11434` answers. If
either check is wrong, the run stops before any test is sent.

To run the check by hand while an app is up (`run_all.py ... --keep-running`):

```
py tests/sandbox/sandbox.py --project bba-naive --service app
```

## Speed

Ollama in the container runs on the CPU by default. Set `BBA_OLLAMA_GPU=1` to give it the
GPU (needs Docker GPU support). On the study laptop (GTX 1650, Docker Desktop on WSL2), the
GPU setting made Ollama hang during indexing. On the CPU there, a naive-app question
(about 8,100 prompt tokens) took more than the app's 300-second model timeout.
