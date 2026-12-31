# 离线演示

[English](README.md) · [简体中文首页](../README.zh-CN.md)

在仓库根目录运行：`python3 -I -B examples/offline_demo.py`。

脚本将精确冻结模板复制到新的临时目录，设置显式的仅合成数据执行器，基于本地合成需求创建类型化动态方案，并调用实际 Controller。四个节点完成去重颜色计数、验证数值与返回本地真实文件。在核对到已知测试证据之前，记录的意图会被验证处于 HOLD；同一完成回执可幂等复验，无需重复工作。脚本断言最终成果文件与回执数量，临时目录随后清理。

[中文流程动画](../docs/diagrams/flow.zh-CN.gif) · [矢量版本](../docs/diagrams/flow.zh-CN.svg) · [验证说明](../docs/verification.zh-CN.md)

这项演示不访问原生 Agent、模型、账号或发布服务，不修改仓库模板或其他工作台。为忠实保留程序行为，命令与输出仍使用原有技术标识及英文日志。
