# 来源参考与工程模板

[English](reference-overview.md) · [简体中文首页](../README.zh-CN.md)

为保证可复验性，原始参考资料与已发布模板保持不变。它们以中文原文为主；公开说明提供[架构概述](architecture.zh-CN.md)、[能力矩阵](capabilities.zh-CN.md)、[演示说明](../examples/README.zh-CN.md)和[验证说明](verification.zh-CN.md)。链接到的原文为留存的来源依据，不因界面语言自动翻译或升级底层契约。[公开版本策略](../CHANGELOG.zh-CN.md)说明独立的公开发行版本线及保留的内部来源快照。

| 来源文档 | 内容 |
|---|---|
| [4.3.0 独立基础架构规范](reference/01-AI-Native-4.3.0-独立基础架构规范.md) | 架构原则、责任边界、工程契约、能力选择、证据与执行 Gate |
| [4.3.0 实操与重构手册](reference/02-AI-Native-4.3.0-实操与重构手册.md) | 新工程搭建、迁移与适配方法 |
| [4.3.0 Codex–Orca 协作实践](reference/03-AI-Native-4.3.0-Codex-Orca-协作最佳实践.md) | 历史工具观察及可选协作边界，不是自动安装或当前能力保证 |
| [4.3.1 成果留存与 Git 索引规范](reference/04-AI-Native-4.3.1-成果留存与Git索引规范.md) | 本地原件留存及仅索引元数据的版本化 |
| [4.3.1 跨工作台闭环与接口演进补充规范](reference/05-AI-Native-4.3.1-跨工作台闭环与接口演进补充规范.md) | 跨工作台证据及兼容性边界，属于后续补充，不在原发布压缩包内 |

## 工程模板

适配时将[完整模板目录](../template/)复制到新的独立工作台。原始[冻结模板说明](../template/README.md)保持逐字节不变。设置独立项目 ID，并对齐角色、Spec、能力及工作流契约；仅在有真实授权时登记运行端绑定，且须留在本地。附带模板初始未绑定。

- `controller.py`：本地确定性状态与回执验证，不自动派发模型任务。
- `dynamic_plan.py`：将选定的方案编译为有类型、经验证的依赖图。
- `tools/asset_index.py`：构建并核验本地资产引用，不自动推送 Git。
- `events/`、`agents/`、`specs/`：机器契约、角色约束与工作台规范。

[来源指纹](../SOURCE-PINS.json)保留机器可读指纹与原始参考路径，[验证说明](verification.zh-CN.md)解释测试证据。上述机器文件、代码及原始文档不随语言切换而改变。
