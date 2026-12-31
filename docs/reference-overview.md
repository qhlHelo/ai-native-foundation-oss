# Source references and template

[简体中文](reference-overview.zh-CN.md) · [English home](../README.md)

The original references and released template remain unchanged for reproducibility. Their original text is predominantly Chinese; the English [architecture overview](architecture.md), [capability matrix](capabilities.md), [demo guide](../examples/README.md) and [verification explanation](verification.md) are the public-facing guides. The linked originals are preserved source documents, not automatically translated or updated contracts. The [public version policy](../CHANGELOG.md) explains the independent public release line and the retained internal source snapshot.

| Source document | English description |
|---|---|
| [4.3.0 foundation architecture specification (original Chinese)](reference/01-AI-Native-4.3.0-独立基础架构规范.md) | Architecture principles, responsibility boundaries, project contracts, capability selection, evidence and execution gates |
| [4.3.0 practical reconstruction manual (original Chinese)](reference/02-AI-Native-4.3.0-实操与重构手册.md) | New-project setup and migration/adaptation steps |
| [4.3.0 Codex–Orca collaboration guide (original Chinese)](reference/03-AI-Native-4.3.0-Codex-Orca-协作最佳实践.md) | Historical tool observations and optional collaboration boundaries; not an auto-install or current feature guarantee |
| [4.3.1 artifact retention and Git indexing (original Chinese)](reference/04-AI-Native-4.3.1-成果留存与Git索引规范.md) | Local original retention and metadata-only versioning |
| [4.3.1 cross-workbench interface supplement (original Chinese)](reference/05-AI-Native-4.3.1-跨工作台闭环与接口演进补充规范.md) | Cross-workbench evidence and compatibility boundaries; subsequent supplement, not part of the original archive |

## Template

Copy [the full template directory](../template/) into a new independent workbench when adapting the architecture. Its original [frozen README (Chinese source)](../template/README.md) is retained byte-for-byte. Set a unique project ID and align the role, Spec, capability and workflow contracts; use only explicitly authorized runtime bindings, kept locally. The shipped template is initially unbound.

- `controller.py`: deterministic local state and receipt verification, no automatic model dispatch.
- `dynamic_plan.py`: compile a typed, validated dependency graph from the chosen proposal.
- `tools/asset_index.py`: build and verify local asset references; no automatic Git push.
- `events/`, `agents/`, `specs/`: machine contracts, role constraints and workbench guidelines.

[Source pins](../SOURCE-PINS.json) preserve machine-readable digests and original reference paths; [verification explained](verification.md) describes test evidence. These files, source code and historical documents are not altered by switching language.
