# ArchHunter

**An architecture-first reasoning engine for bug bounty recon.** It reads raw recon
signals, builds a data-flow diagram of the target, and ranks attack hypotheses by
the mechanism they touch — not by the payload you send.

[![CI](https://github.com/3bkader-gpt/ArchHunter/actions/workflows/ci.yml/badge.svg)](https://github.com/3bkader-gpt/ArchHunter/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

This is a research reference implementation. Read the [disclaimer](#disclaimer)
before you run anything.

---

## What it does

Most recon tooling stops at a list of live hosts. ArchHunter starts there:

1. **Ingest** httpx, katana, nmap or similar JSONL output.
2. **Normalise** each record into an architectural signal with provenance.
3. **Build a graph** of assets, then infer edges: protocol translation, trust
   boundaries, parser boundaries, identity propagation.
4. **Detect trust boundaries** and the attack paths that cross them.
5. **Generate hypotheses** per mechanism, score them, and export a machine-readable
   DFD plus a ranked hypothesis report.

Every output is a hypothesis for a human to validate. ArchHunter does not send
exploit traffic and does not confirm vulnerabilities.

---

## Architecture

```mermaid
flowchart TD
    A["Recon signals (JSONL)<br/>httpx · katana · nmap"] --> B["Ingestion<br/>normalise + provenance"]
    B --> C["Signal classification<br/>gateway · parser · identity · state"]
    C --> D["Graph engine<br/>nodes, edges, layers"]
    D --> E["Trust-boundary extraction<br/>boundary-crossing paths"]
    E --> F["Mechanism correlation<br/>identity flow · parser differential<br/>async · distributed state"]
    F --> G["Hypothesis generation<br/>risk + confidence score"]
    G --> H["Ranking and filtering<br/>tier 1 / 2 / 3"]
    H --> I[("MachineReadableDFD.json<br/>HypothesisReport.json")]
    D -. "gRPC GraphSnapshot" .-> W["Python inference workers<br/>reasoning · parser · identity<br/>confidence · state"]
    W -. "InferenceResult" .-> G
```

The Go core owns ingestion, the graph and the scoring. The Python workers are
optional gRPC agents that add hypotheses from a graph snapshot. When no worker
endpoint is reachable, the core runs its built-in mock inference and says so.

---

## Quick start

### Requirements

* **Go 1.21+** for the runtime engine.
* **Python 3.10+** only if you want the gRPC inference workers.

### Build and run the engine

```bash
git clone https://github.com/3bkader-gpt/ArchHunter.git
cd ArchHunter/Runtime

go build ./...
go run ./cmd/runtime -input testdata/sample_signals.jsonl -output outputs
```

The run prints a 7-phase summary and writes:

* `outputs/MachineReadableDFD.json` — nodes, edges, trust boundaries, snapshots.
* `outputs/HypothesisReport.json` — ranked hypotheses with mechanism, path and score.

Useful flags:

| Flag | Meaning |
|---|---|
| `-input` | Comma-separated JSONL files to ingest |
| `-output` | Output directory (default `outputs`) |
| `-format` | `json` or `markdown` |
| `-min-confidence` | Drop hypotheses below this score (0.0–1.0) |
| `-workers-addr` | gRPC worker endpoint, for example `localhost:50051` |
| `-verbose` | Print graph state |
| `-legacy` | Run the older MVP pipeline |

### Optional: run the Python workers

```bash
cd Runtime
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r workers/requirements.txt

python workers/reasoning_worker.py --port 50051
```

In a second shell, point the engine at the worker:

```bash
cd Runtime
go run ./cmd/runtime -input testdata/sample_signals.jsonl -workers-addr localhost:50051 -legacy
```

### Run the tests

```bash
cd Runtime
go test ./...

cd workers
python -m unittest test_workers -v
```

---

## Repository layout

```
ArchHunter/
├── Runtime/               Go reasoning engine
│   ├── cmd/runtime/       CLI entry point
│   ├── internal/          ingestion, normalization, graph, correlation,
│   │                      inference, orchestration
│   ├── proto/             gRPC contracts (.proto + generated Go)
│   ├── workers/           Python inference agents (+ generated stubs, tests)
│   ├── schemas/           JSON schemas for signals, DFD, boundaries, hypotheses
│   ├── docs/              runtime design notes (01–10)
│   ├── configs/           example runtime config
│   └── testdata/          sample signals and expected outputs
├── Architecture_Inference/  design series: how architecture is inferred from recon
├── Workflow/              12-step manual workflow, target selection to reporting
├── Methodology/           playbooks, trust-boundary method, STRIDE, Burp notes
├── skills/                mechanism library: auth, infrastructure, state, mobile,
│                          emerging (LLM/MCP) categories
├── payloads/              header sets, GF patterns, wordlists
├── scripts/               bash and PowerShell helpers for the recon stages
└── templates/             session, chaining, authz-matrix and report templates
```

---

## How a hypothesis is built

The design series in `Architecture_Inference/` explains each step. The short
version:

1. **A signal** is one tool record, normalised with a source, a timestamp and a
   confidence value.
2. **The graph** places signals as nodes and infers edges from behaviour, not from
   the tool that found them.
3. **A trust boundary** is an edge where identity or privilege changes. A
   boundary-crossing path is the interesting unit.
4. **A mechanism** names why the path could break: identity re-validation, parser
   differential, async state, distributed state.
5. **A hypothesis** ties a mechanism to a path, with a risk score and a confidence
   score. Both scores are estimates, not proof.

---

## Docs index

| Document | What it covers |
|---|---|
| [`Runtime/docs/01_runtime_architecture.md`](Runtime/docs/01_runtime_architecture.md) | Engine components and data flow |
| [`Runtime/docs/04_trust_boundary_extraction.md`](Runtime/docs/04_trust_boundary_extraction.md) | How boundaries are detected |
| [`Runtime/docs/06_attack_hypothesis_ranking.md`](Runtime/docs/06_attack_hypothesis_ranking.md) | Scoring and ranking |
| [`Runtime/docs/09_machine_readable_dfd_schema.md`](Runtime/docs/09_machine_readable_dfd_schema.md) | DFD JSON schema |
| [`Architecture_Inference/index.md`](Architecture_Inference/index.md) | Design series index |
| [`Methodology/Architectural_Trust_Boundary_Analysis.md`](Methodology/Architectural_Trust_Boundary_Analysis.md) | The analysis method |
| [`Workflow/01_target_selection.md`](Workflow/01_target_selection.md) | Workflow start |
| [`skills/_INDEX.md`](skills/_INDEX.md) | Skill library index |

---

## Known limitations

* **High hypothesis volume.** The sample data yields 215 hypotheses from 35
  signals. Tier 1 is small, but a human still has to triage the rest.
* **Mock inference by default.** The Go core ships a built-in mock so the pipeline
  runs without workers. Real inference needs `-workers-addr` and the Python worker.
* **Generated code is fixed to one module path.** The check-in gRPC stubs point at
  `github.com/hacker/runtime`. Change the path only if you also regenerate the
  protobuf code, or the generated descriptors will not parse.
* **No packaged binary.** There are no releases, no install script and no Docker
  image. You build from source.
* **Input formats are permissive.** Ingestion reads JSONL and tolerates missing
  fields, so a malformed tool record can appear as a weak signal instead of an
  error.
* **Documentation is mixed language.** Most docs are English; parts of the
  operational playbook are Arabic.
* **The engine is not a scanner.** It reads signals you already collected. It does
  not discover hosts, and it does not test them.
* **Scores are heuristics.** Risk and confidence values come from fixed rules, not
  a validated model.

---

## Scope and ethics

* Use ArchHunter only on assets you are allowed to test, under a program's rules or
  a signed agreement.
* Every hypothesis needs manual validation. Do not submit a hypothesis as a
  finding.
* You are responsible for the traffic your own tooling sends and for staying in
  scope.
* The authors take no responsibility for misuse or damage.

See [`SECURITY.md`](SECURITY.md) to report a bug in ArchHunter itself.

---

## License

MIT. See [LICENSE](LICENSE).
