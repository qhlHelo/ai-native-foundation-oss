# Changelog and release notes

[简体中文](CHANGELOG.zh-CN.md) · [English home](README.md)

The public release line and the original internal architecture source line are independent. [VERSION](VERSION) records the target public version; a published Git tag and GitHub Release establish the formal release, not a version declaration in a draft PR. Internal source provenance remains pinned in [SOURCE-PINS.json](SOURCE-PINS.json).

## v1.0.0 — first public edition

**Publication status:** the public `v1.0.0` tag and the corresponding [GitHub Release](https://github.com/qhlHelo/ai-native-foundation-oss/releases) establish the formal release of the approved and merged revision.

- Public foundation derived from the frozen internal 4.3.1 reference. The byte-exact template, source manifests, original reference documents and core implementations remain unchanged.
- Complete English and Simplified Chinese navigation and documentation with matching localized static architecture and animated workflow diagrams.
- Independent local demo, deterministic verification command, contribution workflow and MIT license for the original included material.
- Original offline verification: 30 inherited tests passed; actual four-node synthetic demo produced a local result and verified HOLD and duplicate receipt handling. No new native/model calls or production deployment, professional acceptance, cross-host completion or external publishing are claimed from those tests.

## Retained source snapshot v4.3.1

The existing public-repository [v4.3.1 source snapshot](https://github.com/qhlHelo/ai-native-foundation-oss/tree/v4.3.1) preserves the initial import with exact internal-source provenance. It is retained; it is not a new formal release on the public 1.x line, and is not renamed, overwritten or deleted. The private/internal 4.3.1 source baseline remains an independent version line.

## Public version policy

Follow Semantic Versioning for the public edition, starting at `v1.0.0`. Its compatibility surface is the documented offline POSIX reference kit, not a guarantee of production, native-provider or platform integration behavior:

- PATCH (`1.0.x`): backward-compatible fixes and documentation improvements.
- MINOR (`1.x.0`): backward-compatible capability or interface additions.
- MAJOR (`x.0.0`): incompatible changes to a public contract.

Each release follows a real, scoped, reviewed PR with test evidence and owner approval. Update [VERSION](VERSION) and the paired release notes when preparing a version; create the tag and GitHub Release only after approval and merge. An internal architecture update does not automatically imply a public version change or update any downstream workbench.
