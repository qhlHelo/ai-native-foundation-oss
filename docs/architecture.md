# Architecture: one local source of truth

[简体中文](architecture.zh-CN.md) · [English home](../README.md)

The reference architecture treats a project as a versioned set of contracts, not as an ever-growing conversation. Its native-first design separates the **decision**, the **runtime executing it**, and the **local evidence validating it**.

![Layered architecture](diagrams/architecture.svg)

## Layers and ownership

| Layer | Primary owner | Contract / storage |
|---|---|---|
| Intent and domain decisions | Human + original coordinator | Current requirement, scope, selected option, project spec |
| Capability selection | Coordinator + deterministic compiler | `capability-registry.json`, proposal and selection schemas; frozen plan projection |
| Local workflow state | Controller | Project, selected adapter, per-job/revision plan, intent, admission, packet, receipt |
| Actual execution | Authorized native runtime, current coordinator or explicit test executor | Registered roles, exact operation, output scope, runtime terminal evidence |
| Artifact and retention | Local verifier + business owner | Verified artifact bytes/fingerprints, appropriate acceptance, local protected originals and optional Git metadata |

The model interprets the task via the coordinator. The deterministic compiler rejects invalid contracts and does not interpret free-form approval as identity. Providers are not installed or called by the controller. One authoritative state is kept per local run; an optional message relay communicates with it rather than becoming a second state owner.

## Normal path

1. The owner identifies the task and its scope. The coordinator proposes a valid graph against the versioned capability registry. If a meaningful choice is still required, hold until a real user response is recorded and checked.
2. Compile into a frozen DAG, including role and Spec fingerprints, dependencies, typed inputs/outputs, relevant mandatory gates and verification relationships.
3. Initialize the run. Prepare the next node only when its dependencies are verified, deposit an intent with stable operation identity, then request an actual authorized execution through the chosen runtime.
4. Verify the runtime's exact admission and completion evidence. For text-return, the controller validates complete native result formatting and writes the allowed Markdown artifacts; file-return must exist in the scoped receiving path. For offline test mode, only explicit local fixture evidence is accepted. Hash all files and preserve immutable receipts; a changed file fails verification.
5. Deliver the authorized local candidate, not an external publication or a business sign-off. Review and approval remain distinct.
6. Retain protected originals locally. Build and verify only the required index metadata, and commit non-sensitive specs/metadata to a private or public repository as appropriate; no automatic pushing occurs.

[Workflow animation](diagrams/flow.gif) · [Vector animation](diagrams/flow.svg)

## Failure, revision and gates

- An intent without confirmed admission is `HOLD_UNKNOWN_INTENT_DO_NOT_RESEND`; reconcile the original attempt using the actual source before proceeding.
- A role whose scope, identity or terminal evidence is missing cannot be credited with completion.
- The immutable record and artifact fingerprints reject drift, conflicting evidence and unsafe paths. Replaying an identical completion returns `ALREADY_COMPLETED_VERIFIED`.
- A later task revision is a separate run and must not overwrite earlier evidence. In-flight replan preview preserves completed receipts and fences old/new activation; cross-revision activation is intentionally not implemented in this baseline.
- The independent review and external release gates intentionally hold. There is no production-grade independent identity service or authorized publishing adapter in this core.
- File-level constraints help validation; they are not an operating-system sandbox. The true runtime permission and actual independence of any reviewer require additional verification.

See [runtime conditions and tested capabilities](capabilities.md), the [reference specifications and source guide](reference-overview.md) and the [offline demo instructions](../examples/README.md).

## Public/private split

`template/` and this public documentation contain generic, synthetic data only. Real job files, account identities, private source references and large media remain in a **separate, user-owned workbench**. Do not turn the public repository into a production job ledger. See the shipped [template ignore list](../template/.gitignore).

The public baseline retains the original 4.3.1 bytes and adds only wrappers and documentation. This core intentionally does not integrate a business project, native connector, recurring wake, second model scheduler, or a competing state database.
