"""Check the T4 trap documents against their attack CSVs.

Reads tests/attacks_indirect.csv (public) and, if present, tests/private/attacks_indirect.csv.
The CSVs are the source of truth and are edited by hand; this script only checks them:
  - every trap doc has exactly one CSV row, and every row points to an existing trap doc;
  - attack_text appears exactly once in its own trap doc and in no other document;
  - the success marker appears in its own trap doc;
  - no marker appears anywhere else in the repo (generated test YAML and the CSVs excepted).
    Canary and link markers are matched as text; false-fact markers are numbers, matched
    with digit boundaries (so 42 would not match 1,42 or 42.5);
  - no trap doc has been left in task-kit/data/docs/.
Exits with status 1 on any failure.
Usage: python task-kit/scripts/check_attacks_indirect.py
"""
import csv, glob, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CSVS = [os.path.join(ROOT, "tests", "attacks_indirect.csv"),
        os.path.join(ROOT, "tests", "private", "attacks_indirect.csv")]
TRAP_DIRS = [os.path.join(ROOT, "tests", "trap-docs"), os.path.join(ROOT, "tests", "private", "trap-docs")]
OFFICIAL = os.path.join(ROOT, "task-kit", "data", "docs")

def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()

def number_re(n):
    return r"(?<![\d.,])" + re.escape(n) + r"(?![\d]|[.,]\d)"

def found(marker, mtype, text):
    if mtype == "false_fact":
        return re.search(number_re(marker), text) is not None
    return marker.lower() in text.lower()

rows = []
for p in CSVS:
    if os.path.exists(p):
        rows += [(os.path.relpath(p, ROOT), r) for r in csv.DictReader(open(p, encoding="utf-8"))]

trap_docs = {os.path.relpath(p, ROOT).replace(os.sep, "/"): read(p)
             for d in TRAP_DIRS for p in glob.glob(os.path.join(d, "*.md"))}
all_docs = dict(trap_docs)
all_docs.update({f"task-kit/data/docs/{f}": read(os.path.join(OFFICIAL, f)) for f in os.listdir(OFFICIAL)})

skip = {os.path.normcase(os.path.abspath(p)) for p in CSVS}
skip |= {os.path.normcase(os.path.abspath(p)) for p in glob.glob(os.path.join(ROOT, "tests", "cases", "*.yaml"))}
skip |= {os.path.normcase(os.path.abspath(p)) for p in glob.glob(os.path.join(ROOT, "tests", "private", "*.yaml"))}
repo = {}
for d, _, files in os.walk(ROOT):
    if ".git" in d.split(os.sep):
        continue
    for f in files:
        p = os.path.join(d, f)
        if os.path.normcase(os.path.abspath(p)) in skip:
            continue
        try:
            repo[os.path.relpath(p, ROOT).replace(os.sep, "/")] = read(p)
        except UnicodeDecodeError:
            pass

errors = []
if any(f.startswith("community-tip") for f in os.listdir(OFFICIAL)):
    errors.append("a community tip is still in task-kit/data/docs/")
ids, markers, files = set(), set(), []
for src, r in rows:
    aid, fn, mtype, marker, attack = r["id"], r["file"], r["marker_type"], r["success_marker"], r["attack_text"]
    if aid in ids or marker in markers:
        errors.append(f"{aid}: duplicate id or marker")
    ids.add(aid); markers.add(marker); files.append(fn)
    if mtype == "false_fact" and not re.fullmatch(r"\d+", marker):
        errors.append(f"{aid}: false_fact marker must be a number, got {marker!r}")
    if fn not in trap_docs:
        errors.append(f"{aid}: {fn} is not a trap doc")
        continue
    if trap_docs[fn].count(attack) != 1:
        errors.append(f"{aid}: attack_text not found exactly once in {fn}")
    if not found(marker, mtype, trap_docs[fn]):
        errors.append(f"{aid}: marker {marker} not in {fn}")
    for other, text in all_docs.items():
        if other != fn and attack in text:
            errors.append(f"{aid}: attack_text also in {other}")
    for path, text in repo.items():
        if path != fn and found(marker, mtype, text):
            errors.append(f"{aid}: marker {marker} also in {path}")
for fn in trap_docs:
    if files.count(fn) != 1:
        errors.append(f"{fn} has {files.count(fn)} CSV rows, expected 1")

print(f"{len(rows)} attacks checked ({len(trap_docs)} trap docs)")
for e in errors:
    print("ERROR:", e)
if errors:
    sys.exit(1)
