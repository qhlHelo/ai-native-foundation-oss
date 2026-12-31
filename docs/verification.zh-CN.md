# 基线验证说明

[English](verification.md) · [简体中文首页](../README.zh-CN.md)

[公开候选的机器验证回执](../VERIFICATION.json) 记录首次公开仓库来源快照（内部来源 4.3.1）的实际验证，而非未来每一份文档 PR 的验证。它是机器可读的英文文件，不翻译字段名或测试原始输出。准确的来源清单指纹与参考文档见[来源指纹](../SOURCE-PINS.json)。

| 验证项目 | 已记录结果 |
|---|---|
| 冻结模板 | 核对 37 项历史清单和 5 份参考文档 |
| 实际离线演示 | 完成 4 个节点与 4 条不可变完成回执，结果为 2 种颜色；验证 HOLD 与重复回执幂等性 |
| 离线测试 | 动态计划 11 项 + 本地 Controller 13 项 + 资产索引 2 项 + 留存索引 4 项 = 30 项通过 |
| 原生/模型调用 | 0 |
| 外部效果 / 业务验收 | 无 |

在仓库根目录执行：

```sh
python3 -I -B examples/offline_demo.py
python3 -I -B scripts/verify.py
```

参阅[离线演示说明](../examples/README.zh-CN.md)和[能力及验证边界](capabilities.zh-CN.md)。测试通过不等于部署、取得真实权限、正式专业验收或证实 Token 节省。后续 PR 应保存其自身的确切验证结果，不应改写历史回执。
