# Baseline verification explained

[简体中文](verification.zh-CN.md) · [English home](../README.md)

The immutable [public-candidate verification receipt](../VERIFICATION.json) records the initial public-repository source snapshot (internal source 4.3.1) verification, not every future documentation PR. It is machine-readable English; no field names or test output are translated. For the exact source-manifest hashes and reference documents see [source pins](../SOURCE-PINS.json).

| Check | Recorded result |
|---|---|
| Frozen template | 37 historical manifest entries, 5 reference documents verified |
| Actual offline demo | 4 executed nodes, four immutable completion receipts, 2 distinct colors; HOLD and duplicate-replay behavior verified |
| Offline tests | 11 dynamic-plan + 13 local controller + 2 asset index + 4 retention index = 30 passed |
| Native/model calls | Zero |
| External effects / business acceptance | None |

Run these in the repository root:

```sh
python3 -I -B examples/offline_demo.py
python3 -I -B scripts/verify.py
```

See the [offline demo instructions](../examples/README.md) and [capability boundaries](capabilities.md). A test pass is not a deployment, live authorization, professional acceptance, or proof of token savings. Later PRs should attach their own exact test output rather than altering historical receipts.
