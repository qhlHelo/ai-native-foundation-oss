# Contributing

[简体中文](CONTRIBUTING.zh-CN.md) · [English home](README.md)

Make one independently valuable change at a time. This project uses local-first engineering and ordinary Git pull requests. We do not create dummy pull requests or manufacture contribution history.

1. Open an issue or clearly define the problem, affected scope, acceptance conditions, and what is out of scope.
2. If contributing from outside, fork the repository to your own account; create a feature/fix/docs branch in the fork based on the current `main` branch. Open the PR to the upstream repo; do not need write access to `main`. Maintainers may branch in the upstream repo directly. Keep a coherent change in that branch across the necessary incremental commits; do not generate one PR per routine edit.
3. Preserve the frozen 4.3.1 template. If changing the template is genuinely necessary, propose a new version with a matching manifest and new test evidence; do not silently rewrite a released baseline.
4. Run `python3 -I -B examples/offline_demo.py` and `python3 -I -B scripts/verify.py`, then add narrowly targeted tests for the changed behavior. Provide a reproduction, results and explicit untested limits.
5. Check staged files and all proposed commits for sensitive data, credentials, private paths, raw input, assets, personal account bindings and logs. Keep private work in a separate local checkout.
6. Open a draft PR with why, change scope, tests, known limits, compatibility/rollback, and source/rights information for new material. Mark ready only after validation. The owner or an explicitly designated maintainer reviews the exact revision, requests changes as needed and authorizes merge. No automatic merge or independent approval claim by the author. A merged change is not an automatic upgrade of downstream projects.

Possible future real contributions: portable demo/tooling improvements, negative tests for a known receipt edge case, clarified compatibility boundaries, tested capability additions. Do not imply these are known defects if not reproduced.

Please report security-sensitive observations privately to the maintainer rather than sharing credentials or protected artifacts in issues. The project is not a production sandbox.
