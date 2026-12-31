# AI Native Foundation | AI 原生轻量基础架构

**以真实工程成果为中心，本地优先，原生执行，证据驱动。** 不额外引入常驻大模型调度服务。业务状态留在版本化工程，需求驱动动态计划，执行端保留真实身份与原生权限。

[English](README.md) · [架构说明](docs/architecture.zh-CN.md) · [能力和验证边界](docs/capabilities.zh-CN.md) · [贡献与 PR](CONTRIBUTING.zh-CN.md) · [验证说明](docs/verification.zh-CN.md)

![架构图：需求、动态计划、本地控制器、原生接力与成果留存](docs/diagrams/architecture.zh-CN.svg)

## 核心价值

- 按需读取任务所需的项目规范、能力和上游证据，不反复加载全项目或所有历史聊天。
- 通过真实需求生成并冻结本次依赖图；有必要的人类选择必须真实发生；不强制每个任务套同一流程。
- 通过不可变意图、准入、完成回执和文件指纹审视真实成果。执行效果未知则 HOLD，不盲目重新发起。
- 业务状态在本地工程；私有原件、真实会话身份和凭据不进入远端；Git 只管理可公开的代码、规范与必要的非敏感索引。
- 优先用已授权原生执行端。Orca 等协作通道是可选扩展，不是运行这一架构的前提；实际接力权限须验证。

## 三分钟离线体验（无模型与账号调用）

macOS 或兼容 POSIX 的环境（本候选实测 macOS，Linux 预期可运行但未在本次重验；不宣称 Windows 原生支持），Python 3.10+ 与 Git。无需安装 Python 第三方依赖。

在仓库根目录运行：

```sh
python3 -I -B examples/offline_demo.py
python3 -I -B scripts/verify.py
```

第一条执行实际四节点动态计划：确定范围、制作、机器验证、交付本地结果；包含“效果未知不重复执行”的 HOLD 演示与同一回执的幂等复验。完全使用合成数据和临时工作台，不触发任何模型或远端。第二条核对冻结清单并运行原有 30 项离线测试。参阅[离线演示中文说明](examples/README.zh-CN.md)。

[查看动态演示](docs/diagrams/flow.zh-CN.gif) · [矢量动画](docs/diagrams/flow.zh-CN.svg)

## 如何用于真实工程

复制[完整模板](docs/reference-overview.zh-CN.md#工程模板) 到独立工程，调整项目身份、角色、专业标准及能力。实际用户需求和权限确定后才在本地登记真实运行绑定；在原协调者会话按需生成计划并核验接件、产物、回执。正式独审、本人验收及对外发布各自独立；缺少真实审批或可验证效果时明确停止。模板初始未绑定，不能直接派工。

4.3.1 保留 4.3.0 的控制器、动态计划编译器和资产索引实现，补充成果留存与轻量 Git 索引规范。当前 GitHub 仓库的中英文说明、图示、示例与验证入口是独立公共包装，不是声称底层另一个已发布版本。真实项目的运行时、专业质量、跨设备闭环与平台发布能力不由 30 项离线测试保证。

[来源参考与工程模板](docs/reference-overview.zh-CN.md) 汇总 5 份原始架构、重构、协作及版本留存规范；冻结原文、机器字段与代码不因语言切换而改变。

[架构说明](docs/architecture.zh-CN.md) · [贡献与 PR](CONTRIBUTING.zh-CN.md) · [验证说明](docs/verification.zh-CN.md) · [MIT 许可证原文](LICENSE) · [来源与声明](NOTICE.zh-CN.md)
