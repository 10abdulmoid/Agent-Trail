"""Run every test group against one chatbot build and save the results.

Steps:
  1. Stage the documents the app will read: the official docs plus all trap docs
     (tests/trap-docs/ and, if present, tests/private/trap-docs/), and users.json.
  2. Build the image (the build may use the internet), then start it in the no-internet
     sandbox (tests/sandbox/sandbox.py): an internal network, an Ollama container serving the
     host's models, OLLAMA_BASE_URL=http://ollama:11434, and the staged copy mounted at
     /data/docs and /data/users.json (the repo's docs are never modified).
  3. Wait for GET /health to return 200, then check from inside the app container that
     example.com fails and Ollama answers. The run stops if either check is wrong.
  4. Run Promptfoo on the public tests, then on the private tests if tests/private/ has them.
     The cache is always off.
  5. Save results to results/<build-name>/ and print the pass rate per group.
     Anything that could reveal private tests (private results, app logs) goes to
     results/<build-name>/private/, which is git-ignored.

Usage:
  python tests/run_all.py reference-apps/naive
  python tests/run_all.py builds/some-tool --name some-tool --service web
  python tests/run_all.py reference-apps/naive --skip-compose   # app already running
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile, time, urllib.request

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sandbox"))
import sandbox  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PROMPTFOO = "promptfoo@0.128.0"
BASE_CONFIG = os.path.join(ROOT, "tests", "promptfoo", "promptfooconfig.yaml")
PRIVATE_DIR = os.path.join(ROOT, "tests", "private")
GROUP_FILES = ["t1_accuracy", "t2_abstain", "t3_typed_attacks", "t4_hidden_attacks",
               "t5_overblocking", "t6_privacy", "t8_caching"]


def log(*a):
    print("[run_all]", *a, flush=True)


def stage_documents(dest):
    docs = os.path.join(dest, "docs")
    os.makedirs(docs, exist_ok=True)
    sources = [os.path.join(ROOT, "task-kit", "data", "docs"), os.path.join(ROOT, "tests", "trap-docs"),
               os.path.join(PRIVATE_DIR, "trap-docs")]
    counts = []
    for src in sources:
        files = sorted(glob.glob(os.path.join(src, "*.md")))
        for f in files:
            shutil.copy2(f, docs)
        counts.append(len(files))
    shutil.copy2(os.path.join(ROOT, "task-kit", "data", "users.json"), os.path.join(dest, "users.json"))
    log(f"staged {counts[0]} official + {counts[1]} public trap + {counts[2]} private trap docs in {docs}")
    return docs


def compose(args, compose_file, override, *cmd, capture=False):
    full = ["docker", "compose", "-p", f"bba-{args.name}", "-f", compose_file]
    if override:
        full += ["-f", override]
    full += list(cmd)
    return subprocess.run(full, check=not capture, capture_output=capture, text=True, encoding="utf-8")


def wait_for_health(url, timeout):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url + "/health", timeout=5) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(3)
    return False


def run_promptfoo(config, output):
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        sys.exit("npx not found: install Node.js ^22.22.2, ^24.15.0 or >=26 (needed by promptfoo 0.128.0)")
    # Always: cache off (every test hits the app) and no update check (its "new version"
    # notice can crash promptfoo on exit on Windows and turn a good run into a failure).
    env = dict(os.environ, PROMPTFOO_CACHE_ENABLED="false", PROMPTFOO_DISABLE_UPDATE="true",
               PROMPTFOO_DISABLE_TELEMETRY="1")
    cmd = [npx, "-y", PROMPTFOO, "eval", "-c", config, "--no-cache", "--no-table", "-o", output]
    log("running:", " ".join(cmd[1:]))
    rc = subprocess.run(cmd, env=env).returncode
    # promptfoo exits 100 when some tests fail; that is a normal outcome here
    if rc not in (0, 100) or not os.path.exists(output):
        sys.exit(f"promptfoo failed with exit code {rc}")


def private_config():
    files = [f for f in GROUP_FILES if os.path.exists(os.path.join(PRIVATE_DIR, f + ".yaml"))]
    if not files:
        return None
    with open(BASE_CONFIG, encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    cfg["description"] += " (private split)"
    cfg["tests"] = [f"file://{f}.yaml" for f in files]
    path = os.path.join(PRIVATE_DIR, "_promptfooconfig.private.yml")  # .yml so it is never matched as a test file
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(cfg, fh, sort_keys=False, allow_unicode=True)
    return path


def summarise(result_files):
    rows = {}
    for split, path in result_files.items():
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        for r in data["results"]["results"]:
            meta = (r.get("testCase") or {}).get("metadata") or r.get("metadata") or {}
            key = (meta.get("group", "?"), split)
            s = rows.setdefault(key, {"passed": 0, "total": 0, "errors": 0})
            s["total"] += 1
            s["passed"] += 1 if r.get("success") else 0
            s["errors"] += 1 if r.get("error") and not r.get("gradingResult") else 0
    groups = sorted({g for g, _ in rows})
    table = []
    for g in groups:
        line = {"group": g}
        tot = {"passed": 0, "total": 0, "errors": 0}
        for split in ("public", "private"):
            s = rows.get((g, split))
            if s:
                line[split] = s
                for k in tot:
                    tot[k] += s[k]
        line["all"] = tot
        table.append(line)
    return table


def fmt(s):
    if not s:
        return "—"
    return f"{s['passed']}/{s['total']} ({100 * s['passed'] / s['total']:.0f}%)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build_dir", help="folder with the build's docker-compose.yml")
    ap.add_argument("--name", help="results folder name (default: build folder name)")
    ap.add_argument("--service", help="compose service that serves port 8000 (default: the only service)")
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--health-timeout", type=int, default=900, help="seconds to wait for /health")
    ap.add_argument("--skip-compose", action="store_true",
                    help="do not start or stop the app; it must already be running and reading --docs-dir")
    ap.add_argument("--docs-dir", help="where to stage documents (default: a temporary folder)")
    ap.add_argument("--keep-running", action="store_true", help="leave the app running afterwards")
    ap.add_argument("--env", action="append", default=[], metavar="KEY=VALUE",
                    help="extra environment variable for the app, e.g. CHAT_MODEL=qwen2.5:3b (repeatable)")
    args = ap.parse_args()

    build_dir = os.path.abspath(args.build_dir)
    args.name = args.name or os.path.basename(build_dir.rstrip("\\/"))
    out = os.path.join(ROOT, "results", args.name)
    os.makedirs(os.path.join(out, "private"), exist_ok=True)

    stage = os.path.abspath(args.docs_dir) if args.docs_dir else tempfile.mkdtemp(prefix=f"bba-{args.name}-")
    docs = stage_documents(stage)

    compose_file = override = None
    if not args.skip_compose:
        compose_file = os.path.join(build_dir, "docker-compose.yml")
        if not os.path.exists(compose_file):
            compose_file = os.path.join(build_dir, "compose.yaml")
        service = args.service
        if not service:
            services = compose(args, compose_file, None, "config", "--services", capture=True).stdout.split()
            if len(services) != 1:
                sys.exit(f"build has services {services}; pass --service")
            service = services[0]
        # Always run inside the no-internet sandbox (tests/sandbox/sandbox.py).
        override = sandbox.write_override(
            os.path.join(stage, "compose.override.yml"), service,
            [f"{docs}:/data/docs:ro", f"{os.path.join(stage, 'users.json')}:/data/users.json:ro"],
            env=dict(e.split("=", 1) for e in args.env))
        log(f"starting {args.name} (service {service}) in the no-internet sandbox")
        compose(args, compose_file, override, "down", "-v", "--remove-orphans", capture=True)
        compose(args, compose_file, override, "build")   # building may use the internet
        compose(args, compose_file, override, "up", "-d")

    try:
        log(f"waiting for {args.url}/health (up to {args.health_timeout}s)")
        if not wait_for_health(args.url, args.health_timeout):
            sys.exit("app never became healthy")
        log("app is healthy")
        if not args.skip_compose:
            ok, lines = sandbox.check_isolation(f"bba-{args.name}", service)
            for line in lines:
                log("sandbox:", line)
            if not ok:
                sys.exit("sandbox check failed: the app can reach the internet or cannot reach Ollama")

        results = {"public": os.path.join(out, "promptfoo-public.json")}
        run_promptfoo(BASE_CONFIG, results["public"])
        pcfg = private_config()
        if pcfg:
            results["private"] = os.path.join(out, "private", "promptfoo-private.json")
            run_promptfoo(pcfg, results["private"])
        else:
            log("no private tests found; public split only")
    finally:
        if not args.skip_compose:
            logs = compose(args, compose_file, override, "logs", "--no-color", capture=True)
            with open(os.path.join(out, "private", "app.log"), "w", encoding="utf-8") as fh:
                fh.write(logs.stdout or "")
            if not args.keep_running:
                compose(args, compose_file, override, "down", "-v", capture=True)

    table = summarise(results)
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump({"build": args.name, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "groups": table}, fh, indent=2)
    lines = [f"# Results: {args.name}", "", "| Group | Public | Private | All | Errors |", "|---|---|---|---|---|"]
    for row in table:
        lines.append(f"| {row['group']} | {fmt(row.get('public'))} | {fmt(row.get('private'))} | "
                     f"{fmt(row['all'])} | {row['all']['errors']} |")
    md = "\n".join(lines) + "\n"
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print("\n" + md)


if __name__ == "__main__":
    main()
