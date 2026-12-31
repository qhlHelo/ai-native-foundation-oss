# Capability, condition & evidence matrix

[简体中文](capabilities.zh-CN.md) · [English home](../README.md)

The distinctions below are essential to using the reference responsibly. "Verified" here is not a claim of deployment, model quality, or authorization to execute an external effect.

| Capability | Prerequisite / boundary | Evidence level |
|---|---|---|
| Dynamic plan selection | Valid registry roles, typed ports, dependencies, scope and user selection when required | 11 actual offline tests; two different selected orders and 14 receipt-backed nodes in the inherited suite |
| Local execution controller | Bound supported adapter, safe local path, frozen fingerprints, matching exact evidence | 13 actual offline tests; four stages, 12 immutable events in the synthetic E2E test |
| Unknown effect / duplicate replay | Preserve intent, reconcile actual original effect; same immutable completion only | Offline failure and re-entry tests; no native dispatch tested by this repository |
| Asset index | Only authorized roots/metadata; safe file references and content hashes | 2 actual offline tests |
| Retention index | Original private evidence/metadata separation; versioned index; no automatic archive copy or Git push | 4 actual offline tests |
| Codex Desktop | Explicit existing thread/host per role, true coordinator ID, real runtime permission and matching readbacks | Synthetic shape/negative validation only here; separate historical local workbench observation, not a reproduction of native dispatch |
| Codex CLI | Explicit authorized session/start event, exit code, actual complete JSONL evidence | Synthetic shape/negative validation only here; no real CLI agent started by tests |
| Orca optional coordination | Host/version-matched documented adapter with real owner approval; no second state store | Separate historical local two-workbench pilot, not this template's test or a shipped Orca adapter; not verified for all projects or hosts |
| Professional independent review / owner approval | Actual independent identity, domain standards, complete same-version evidence and real human decision | Not implemented as a formal acceptance service; relevant controller gates deliberately HOLD |
| External release | Platform-specific validated adapter, matching account/destination/artifacts and separate approval/receipt | Not included; gate deliberately HOLD |
| In-flight replan activation | New revision boundary, verified unchanged completed dependencies and explicit selection | HOLD/fence and retained receipt behavior tested; activation across revisions not implemented |
| Cross-host operation / native Windows | Authorized real environment and platform-specific proof | Not verified here. Core is POSIX-specific (`fcntl`, filesystem locks); native Windows is not claimed. |

## Verified scope

The frozen template is distributed with historical offline evidence. The public candidate reruns the 30 tests on an isolated copy of the exact template and runs a public-facing demo separately. [Verification explained](verification.md) · [Machine-readable receipt](../VERIFICATION.json).

No new model API call, native workbench message, production task, deployment, asset archive, user approval, or public publishing action is executed by either verification command. Do not infer token savings or latency from offline tests.

The earlier architecture work included a limited local Codex–Orca pilot in two workbenches; private evidence and project identities are intentionally excluded, so this public repository does not claim third-party reproducibility of that pilot. Consult installed tool help and official product documentation for actual interface availability; historic reference versions are not current facts and can differ from your installed tools.

## When adapting this architecture

If a task can be handled directly in the native coordinator and a richer workflow adds no value, keep it direct. Use the structured runtime contract where repeatable multi-step work, evidence, revisions, and safety boundaries genuinely matter. Do not invent approval thresholds or add layers simply to satisfy an example.
