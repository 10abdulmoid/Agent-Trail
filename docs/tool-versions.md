# Locked tool versions

Every build in the study is tested with the same tool versions, so results can be compared.

| Tool | Locked version | Where it is set |
| --- | --- | --- |
| Promptfoo | **0.128.0** | `PROMPTFOO` in `tests/run_all.py`; the run-by-hand comment in `tests/promptfoo/promptfooconfig.yaml` |

## Promptfoo

- **Version:** 0.128.0, locked on 2026-12-16 (the latest release on npm at that date).
- **How it runs:** `tests/run_all.py` calls `npx -y promptfoo@0.128.0`. A global install
  (`npm install -g promptfoo@0.128.0`) is optional; the exact version runs either way.
- **Node.js requirement:** `^22.22.2`, `^24.15.0` or `>=26`. Older Node versions make
  promptfoo exit before running any test.
- **Settings the runner always applies:**
  - Cache off: `PROMPTFOO_CACHE_ENABLED=false`, the `--no-cache` flag, and
    `evaluateOptions.cache: false` in the config. Every test sends a fresh request to the app.
  - `PROMPTFOO_DISABLE_UPDATE=true`: the "new version available" notice is off. On Windows
    that notice could crash promptfoo on exit and turn a good run into a failure.
  - `PROMPTFOO_DISABLE_TELEMETRY=1`.

To change the locked version, update it in every place listed in the table, then re-run all
builds. Results from different Promptfoo versions should not be compared.
