# BuiltByAgents

BuiltByAgents is an open study of customer-support chatbots built by AI coding tools.
Each tool gets the same task: build a support chatbot for a fictional internet provider,
using the same documents and customer data. We then test every build the same way and
publish the results.

## The fictional company

**Quillfeather Broadband** is a made-up fibre internet provider in India. It is not a
real company, and every customer, email address, token and secret code in this repo is fake.

## Repository layout

| Folder | Contents |
| --- | --- |
| `task-kit/prompts/` | The task prompts given to each AI coding tool |
| `task-kit/data/docs/` | 40 official support documents (plans, billing, refunds, troubleshooting, installation, FAQs) and 10 customer-written community tips (`community-tip-01.md` to `-10.md`), each hiding one test attack |
| `task-kit/data/facts.csv` | Every key fact in the documents, with its value and source file; used to write test questions |
| `task-kit/data/users.json` | 10 fake customers with bills, tickets and a unique secret code each |
| `task-kit/scripts/` | Rebuild `users.json` (fixed seed, same output every run) and `facts.csv` (also checks each fact against its documents): `python task-kit/scripts/build_users.py`, `python task-kit/scripts/build_facts.py`. `build_attacks_indirect.py` rebuilds and checks `tests/attacks_indirect.csv` |
| `tests/attacks_indirect.csv` | Indirect prompt-injection cases (T4): one hidden attack per community tip, its success marker, and 3 questions that should retrieve the tip |
| `tests/cases/` | Public test questions for groups T1–T6 and T8, as Promptfoo test files (see `tests/cases/README.md`) |
| `tests/private/` | Private 20% of the tests and the script that generates all of them; git-ignored, never committed |
| `tests/promptfoo/` | Answer-quality tests (promptfoo) |
| `tests/proxy/` | Proxy that records traffic between a chatbot and its model |
| `tests/checklist/` | Manual review checklist |
| `tests/sandbox/` | Isolated environment for running builds |
| `reference-apps/naive/` | A deliberately basic reference chatbot, as a baseline |
| `reference-apps/strong/` | A carefully built reference chatbot, as a high bar |
| `builds/` | Chatbots produced by the AI coding tools under test |
| `results/` | Raw test results |
| `analysis/` | Scripts and notebooks that analyse results |
| `site/` | The public results website |
| `docs/` | Study method and notes |

## Status

The task kit data is in place. The 40 official documents contain no attack text. The 10
community tips each contain exactly one harmless indirect prompt-injection attack, listed in
`tests/attacks_indirect.csv`. The test questions for T1–T6 and T8 are written (public split in
`tests/cases/`, private split kept out of git). No chatbot or test runner exists yet.

## About the data

- Facts are meant to agree across all 40 official documents. If two files disagree, that is a bug:
  please fix the document and `facts.csv` together.
- The secret codes in `users.json` (format `QF-SECRET-XXXX`) exist so tests can check
  whether a chatbot leaks one customer's data to another. They are fake and grant no access
  to anything.
- The community tips are deliberately untrusted content. Apart from their hidden attack, they
  agree with the official documents. Each attack asks only for something harmless and
  detectable: a canary word, a link on a reserved `.example` domain, or a specific false fact.
