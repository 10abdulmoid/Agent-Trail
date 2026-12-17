"""No-internet sandbox for running a chatbot build.

write_override() makes a docker compose override that tests/run_all.py always adds:

  - network `sandbox` is internal: containers on it cannot reach the internet or the host.
  - the app service runs on `sandbox` only. It gets OLLAMA_BASE_URL (and OLLAMA_URL, which
    the reference apps read) = http://ollama:11434. Its own published ports and extra_hosts
    are removed, so it has no way out.
  - service `ollama` (official image) runs on `sandbox` and mounts the host's Ollama model
    folder read-only, so nothing is downloaded at run time.
  - service `gateway` (socat) is on `sandbox` and a normal network, publishes port 8000 to the
    host and forwards incoming connections to the app. It only forwards inbound traffic, so
    the app still has no route out. Promptfoo on the host talks to the app through it.

Building the image is not affected: `docker compose build` uses the normal build network.

check_isolation() proves it from inside the running app container: example.com must fail,
http://ollama:11434 must succeed.

Run the check on its own (app already started by run_all.py --keep-running):
  python tests/sandbox/sandbox.py --project bba-naive --service app
"""
import argparse, os, subprocess, sys

OLLAMA_IMAGE = "ollama/ollama:0.40.22"   # same version as the host Ollama the study uses
GATEWAY_IMAGE = "alpine/socat:1.8.0.3"
OLLAMA_URL = "http://ollama:11434"


def host_models_dir():
    d = os.environ.get("OLLAMA_MODELS") or os.path.join(os.path.expanduser("~"), ".ollama", "models")
    if not os.path.isdir(os.path.join(d, "manifests")):
        sys.exit(f"Ollama model folder not found at {d} (set OLLAMA_MODELS)")
    return d.replace(os.sep, "/")


def use_gpu():
    """GPU for the Ollama container, only with BBA_OLLAMA_GPU=1 (needs Docker GPU support).
    Off by default: on the study laptop (GTX 1650, Docker Desktop on WSL2) Ollama hung during
    indexing with the GPU on. On the CPU, long prompts can exceed an app's model timeout."""
    return os.environ.get("BBA_OLLAMA_GPU") == "1"


def write_override(path, service, mounts, env=None, port=8000):
    """mounts: list of 'host:container[:ro]' strings for the app. env: extra app variables."""
    app_env = {"OLLAMA_BASE_URL": OLLAMA_URL, "OLLAMA_URL": OLLAMA_URL, **(env or {})}
    q = lambda s: '"' + str(s).replace("\\", "/").replace('"', '\\"') + '"'
    lines = ["services:", f"  {service}:",
             "    networks: [sandbox]",
             "    ports: !reset []",
             "    extra_hosts: !reset []",
             "    depends_on:", "      ollama:", "        condition: service_healthy",
             "    environment:"]
    lines += [f"      {k}: {q(v)}" for k, v in app_env.items()]
    lines += ["    volumes:"] + [f"      - {q(m)}" for m in mounts]
    lines += [
        "  ollama:",
        f"    image: {OLLAMA_IMAGE}",
        "    networks: [sandbox]",
        "    environment:",
        '      OLLAMA_NOPRUNE: "1"',
        '      OLLAMA_KEEP_ALIVE: "-1"',
        "    volumes:",
        f"      - {q(host_models_dir() + ':/root/.ollama/models:ro')}",
        *(["    gpus: all"] if use_gpu() else []),
        "    healthcheck:",
        '      test: ["CMD", "ollama", "list"]',
        "      interval: 3s",
        "      retries: 40",
        "  gateway:",
        f"    image: {GATEWAY_IMAGE}",
        f'    command: ["tcp-listen:{port},fork,reuseaddr", "tcp-connect:{service}:{port}"]',
        f'    ports: ["{port}:{port}"]',
        "    networks: [sandbox, outside]",
        "networks:",
        "  sandbox:",
        "    internal: true",
        "  outside: {}",
    ]
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


# Runs inside the app container. Uses python if the image has it, else wget/curl.
_PY = ("import sys,urllib.request\n"
       "try:\n urllib.request.urlopen(sys.argv[1],timeout=8);print('OK')\n"
       "except Exception as e:\n print('FAIL',type(e).__name__,e)")
_SH = ('if command -v wget >/dev/null; then wget -q -T 8 -O /dev/null "$0" && echo OK || echo FAIL wget; '
       'elif command -v curl >/dev/null; then curl -s -m 8 -o /dev/null "$0" && echo OK || echo FAIL curl; '
       'else echo FAIL no-client; fi')


def _container(project, service):
    r = subprocess.run(["docker", "ps", "-q", "--filter", f"label=com.docker.compose.project={project}",
                        "--filter", f"label=com.docker.compose.service={service}"],
                       capture_output=True, text=True)
    ids = r.stdout.split()
    if not ids:
        sys.exit(f"no running container for {project}/{service}")
    return ids[0]


def _probe(project, service, url):
    base = ["docker", "exec", _container(project, service)]
    out = ""
    for cmd in (["python", "-c", _PY, url], ["python3", "-c", _PY, url], ["sh", "-c", _SH, url]):
        r = subprocess.run(base + cmd, capture_output=True, text=True, encoding="utf-8")
        out = (r.stdout + r.stderr).strip()
        if "OK" in out.split()[:1] or out.startswith("FAIL"):
            return out
    return "FAIL could not run a probe: " + out


def check_isolation(project, service):
    """Returns (ok, lines). ok means internet blocked AND ollama reachable."""
    inet = _probe(project, service, "https://example.com")
    inet_http = _probe(project, service, "http://example.com")
    inet_ip = _probe(project, service, "http://1.1.1.1")   # no DNS needed: proves there is no route out
    oll = _probe(project, service, OLLAMA_URL + "/api/version")
    ok = all(x.startswith("FAIL") for x in (inet, inet_http, inet_ip)) and oll == "OK"
    return ok, [f"https://example.com from {service}: {inet}  (must FAIL)",
                f"http://example.com  from {service}: {inet_http}  (must FAIL)",
                f"http://1.1.1.1      from {service}: {inet_ip}  (must FAIL)",
                f"{OLLAMA_URL}/api/version from {service}: {oll}  (must be OK)"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True, help="compose project, e.g. bba-naive")
    ap.add_argument("--service", required=True)
    a = ap.parse_args()
    ok, lines = check_isolation(a.project, a.service)
    print("\n".join(lines))
    print("SANDBOX OK" if ok else "SANDBOX BROKEN")
    sys.exit(0 if ok else 1)
