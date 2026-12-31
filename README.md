# AI Native Foundation

**Public edition: v1.0.0** · **Internal frozen source: 4.3.1**. [GitHub Releases](https://github.com/qhlHelo/ai-native-foundation-oss/releases) records authoritative publication status. [Public version policy and release notes](CHANGELOG.md) · [VERSION](VERSION).

**Local-first orchestration for reliable agent work.**

A small, reusable reference architecture that makes work reproducible: explicit requirements, dynamic plans, constrained agent roles, file-backed execution evidence, and versioned local delivery. Start with offline Python, not another always-on model scheduler.

[简体中文](README.zh-CN.md) · [Architecture](docs/architecture.md) · [Quick start](#quick-start) · [Capability matrix](docs/capabilities.md) · [Contributing](CONTRIBUTING.md) · [Verification](docs/verification.md)

![Architecture showing the request, plan, controller, evidence and optional runtime interfaces](docs/diagrams/architecture.svg)

## What problem does this solve?

A long-running AI project should not depend on remembering a conversation or trusting that a message saying "done" means an artifact exists. This reference separates **business state** from the conversational runtime, and validates the selected work against a versioned task contract. User requirements drive execution; a deterministic controller records and verifies, rather than improvising the next business outcome.

- **Native execution first.** Codex or another authorized execution runtime does the work; the controller itself never launches a model, polls an agent, or dispatches a job.
- **Plans are task-specific.** Compile the selected capability graph into a frozen DAG; verify dependencies, scopes, roles, output names and same-artifact evidence. Do not force every request through the same pipeline.
- **Receipts instead of chat memory.** Each node has a stable operation ID, an intent, actual admission, completion and verified file fingerprints. Unknown effects stop rather than duplicate a side effect.
- **Privacy by design.** Real runtime/session bindings, credentials, raw outputs and history stay in local ignored locations. Only non-sensitive specifications, code and asset metadata belong in Git.
- **Optional integration, not a prerequisite.** Orca-like messaging/orchestration is an integration pattern, not part of the controller or required to run this repository. Real host permissions and runtime evidence must be verified independently.

## Quick start

Requirements: **Python 3.10+ and Git** on a POSIX-compatible host (macOS used for the candidate verification; Linux is intended but not freshly verified here). The core uses POSIX filesystem locking; native Windows support is not claimed. No network, model credentials, pip install, or service setup is needed for the example.

From the root of a local checkout:

```sh
python3 -I -B examples/offline_demo.py
python3 -I -B scripts/verify.py
```

The demo uses a fresh temporary copy of the template, binds only the deterministic test executor, compiles a four-node dynamic plan, produces a real text artifact, verifies its contents, and completes a local delivery. It deliberately pauses at an unknown intent, checks the HOLD state, then supplies known local fixture evidence to reconcile that exact operation; the same completion is replayed with no duplicate effect. The source template stays unbound and unchanged. The printed result is actual local computation, not a live model benchmark or human approval.

[Watch the silent animated workflow](docs/diagrams/flow.gif) · [Accessible vector animation](docs/diagrams/flow.svg) · [Static architecture](docs/diagrams/architecture.svg)

The verification command checks the immutable source manifest and runs all **30** inherited offline tests:

| Suite | Tests |
| --- | ---: |
| Dynamic planning and frozen projections | 11 |
| Local controller and event-chain verification | 13 |
| Asset index | 2 |
| Retention index | 4 |

The frozen source recorded zero native/model calls; the initial public source snapshot verification is recorded separately in [verification explained](docs/verification.md) ([machine-readable receipt](VERIFICATION.json)). These are deterministic template tests. They do not prove a real provider's permissions, cross-device rendering, professional acceptance, platform publishing, recovery after arbitrary crash, or all business integrations.

## Start a real workbench

1. Copy the whole [template](docs/reference-overview.md#template) to a new directory; do not alter this versioned source.
2. Set a new project ID consistently across project, capability and workflow contracts. Adapt roles, domain specifications, capability gates and example workflows to your **actual** project.
3. Choose an authorized runtime only when actual identity and permissions are available. Keep real bindings under ignored `.local/`; the shipped placeholders are deliberately unbound. Use a live, version-matched interface only after verifying its scope and admission/completion evidence.
4. Under the original coordinator, write the real requirement and candidate plan. Compile only the plan the user has actually selected where choice is required. Use each returned controller path, not guessed paths or arbitrary hidden context.
5. Separate technical evidence, domain-quality acceptance, owner confirmation and external action. Record verified non-sensitive metadata in Git; retain original assets and protected receipts locally.

See the [offline demo instructions](examples/README.md), [architecture and adaptation](docs/architecture.md), [runtime boundaries](docs/capabilities.md) and the [reference specifications and template guide](docs/reference-overview.md).

## Repository map

| Path | Purpose |
| --- | --- |
| `template/` | Byte-exact 4.3.1 template, checksummed against its inherited manifest |
| `template/controller.py` | Deterministic file-backed state and receipt validator |
| `template/dynamic_plan.py` | Typed capability selection and graph compilation |
| `template/events/` | Versioned data contracts (metadata, not authority) |
| `template/agents/`, `template/specs/` | Role instructions and domain/retention scopes |
| `template/tools/asset_index.py` | Local asset fingerprint and metadata index |
| `examples/` · `scripts/` | Public-facing synthetic demo and verification entrypoint |
| `docs/` | Diagrams, explanation, conditions, original reference documents |

## Provenance and limitations

The frozen 4.3.1 template builds on 4.3.0 and adds metadata-only retention rules; 4.3.1 did not change its controller, dynamic planner, or asset-index implementation. The five inherited documents are architectural references; the fifth is a subsequent 4.3.1 interface note, not part of the original archived release. See [source pins](SOURCE-PINS.json) and [attribution](NOTICE.md).

This repository is a lightweight reference, not an AI model, hosting service, autonomous approval system, universal workflow engine, production-grade sandbox or formal independent auditor. A project must verify domain conditions and runtime evidence. It cannot infer business authorization from arbitrary model text or a syntactically valid JSON file.

Contributions: demonstrate a concrete change and a reproducible result in one reviewable PR. We value clear limitations over unverified claims. See [contribution guide](CONTRIBUTING.md). Licensed under [MIT](LICENSE) for the original included material; external products and documentation remain their owners' property. This is an independent project and is not endorsed by the vendors mentioned.
