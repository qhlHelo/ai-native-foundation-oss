# AI Native 4.3.0｜Codex × Orca 原生优先协作最佳实践

**独立工程设置指南 · 2026-12-30（北京时间）**  
适用于从空目录构建新的 AI Native 工作台，以及后续按需增加多 Agent、多项目或跨主机协作。执行架构以 4.3.0 统一契约为准。本篇只解决原生执行通道和可选编排适配，不是旧工程迁移方案，不创建额外业务状态机，不启用任何现有项目或 Bot。

## 1. 总结：默认 Codex，按需 Orca，而不是两个调度中心

AI Native 的核心是**工程本身能表达需求、规范、角色、依赖、授权、进度、产出和验收事实**。换 Agent、模型、桌面工具或计算机时，工程文件和已验证成果仍保持可用。Codex 和 Orca 都是执行/协作端，不是这些业务事实的所有者。

- **Codex 优先（默认）**：同一项目、本机、原始用户会话能调用官方原生任务/子会话能力，且能拿到实际完成、产物和权限证据时，直接用 Codex。复杂的制作、检测、代码修改都可以走这里；不要求 Orca 常驻。
- **Orca 可选**：只有当任务确实需要不同 Agent Harness（如 Codex、OpenCode 或其他已安装并明确获授权的 Agent）、独立工作区、多项目/多机器任务，或需要 Orca 原生可恢复 Run、Worker 回调与可视协作时才选用。选 Orca 并不意味着把业务重新实现在 Bot 的 SOUL 或自建状态库里。
- **禁止“双主”**：同一项目中的同一 Job/Revision 只有一个协调者和一个实际运行适配器。不是 Codex 启动一条链、Orca 再兜底启动一条链。Orca 内运行 Codex Worker 属于 Orca 编排的一条链；直接 Codex 原生协调属于另一种模式，不能同时拥有一个任务。
- **未来兼容 PyAgent、Pi Agent、其他原生 Harness**：其接入点是通用运行适配器及可核验的接件/完成协议，是否实际支持由后续实测决定。Ollama 是可用于本地模型服务的模型提供端，不是 Orca 的别称，也不是此处任务编排器。无需为换运行端改写业务 Spec 或素材库。
- **不设人为字节、Token、上下文、轮次、调用数硬上限**。按当前业务、最小相关上下文、实际资源、平台安全边界和可观测失败来管理。本人可对特定任务明确授权费用、真实资源或业务范围；绝不把预设模型次数/文件大小/轮次当作产品门禁，亦不虚构运行成本。

### 4.3 动态计划与可选编排的关系

长期能力合同、默认配方和本期计划必须分开。用户明确本期先后时，原协调者直接依据真实能力与 Spec 生成本期计划；关键选择未定时先给可行选项，由用户真实选择后冻结。若显式选择 Orca 作为单一协作编排适配器，它根据冻结的本期图与实际完成事件接力，不能自行用旧固定流程覆盖新选择、删除必要审核或修改 Agent 职责。原生 Codex 默认完全可以独立完成；多 Agent 会话、语言或画幅的先后并不天然需要 Orca。

改变进行中任务的计划时先查实际原生回执、明确已完成/正在运行/未知效果；只在能够真实排他控制和证明已完成证据可用时变更未来节点。没有安全原单迁移能力则明确 HOLD，只产出新计划候选；不得让 Codex 和 Orca 同时调度同一操作。具体动态计划编译与实际入口以独立基础规范、模板 README、真实能力注册为准。

## 2. 能力事实与边界

| 层级 | 可依据的事实 | 不能据此宣称 |
|---|---|---|
| 本机只读核验 | `codex --version` = `codex-cli 0.180.0`；`orca --version` = `1.4.325`；macOS Orca App Info.plist 版本 1.4.325；ChatGPT App 版本 26.1218.102019。已读两个 CLI 的 help 及 Orca 同版本内置 `orca-cli`、`orchestration`、接力/恢复、Bot 指南。Codex CLI 在受限 shell 有 PATH alias 写权限告警，但 help/版本成功返回。 | 并未运行项目生产、启动 Worker、打开远程账号、修改配置或测试模型服务。help 中出现的命令不等于当前会话已授权调用。 |
| 已有局部原生验证 | 本机已有观察：Codex Desktop 原负责人通过官方原生跨会话发送、真实接件、终态等待和原始结果回读，完成角色接力及本地文件落盘/完成事件；另有 Codex CLI 精确会话恢复的隔离验证。Orca 同机原生受监督接力亦有局部完成和回调证据。 | 不代表任意 Desktop 会话都可互唤。各新项目/版本仍需证明本身完整业务流程、真实文件输出权限和正式验收；新通用模板未证明跨运行时、多主机接力、外部独审与正式交付。 |
| 官方能力 | Codex 官方提供交互、非交互执行及 App Server 会话/turn 协议；Orca 官方提供 Worktree/Agent、Run/Task/Dispatch/Worker、原生消息与完成通知、Bot/工作项/决策交互。 | 不能把功能介绍等同于安装版本的可用性，更不能把产品自身完成状态等同业务验收。 |
| 本篇建议 | 统一工程契约配合单协调者、原生适配、持久接件证据、显式权限与验证；提供两套拓扑、操作和真机验证步骤。 | 这些是建新工作台的配置与验收方法，不是已激活的运行配置。 |

版本以执行机器现场 help、内置 Skill 和实际回执为准。查官方说明时发现更新版本的资料，不能自动用于当前安装；不自动升级。

### 容易混淆的原生能力

- Codex Desktop 中的一个会话可以代表某次工作、某个协调职责或专业角色，但会话名称不是 Agent 身份认证，目录名称不是授权。原生任务/子 Agent 与不同的已保存 Desktop 会话有各自生命周期；只有当前协调者实际被授予原生调用能力、返回真实接件/完成和身份时，才能作为业务接力使用。
- Codex CLI `exec resume` 能恢复已有 CLI 会话；`queue --thread` 是排入消息，`--resume` 也可能只尝试唤醒（本机 help 明确描述 resume 失败仍可能只给警告）。两者均不能默认充当已验证 Desktop 会话自动派工器。
- App Server 官方协议可提供 thread/turn、批准与事件通知；若将来选择它作为适配器，应使用安装版本的协议和授权客户端连接。不要私自访问 App 内部进程、私有数据库或凭据文件，不通过自建轮询猜测完成态。
- Orca 的 Run 是任务命名和协调信箱，不是一个自动理解业务依赖的万能引擎。Task 的依赖、Dispatch 的执行尝试、Worker 的真实进程、Mail/事件、决策 Gate 都各有职责；协调者仍需在统一工程契约中验证实际成果和业务门。UI 上的新聊天、工作树、Bot 工作项、状态图标均不是派工回执。

参考：[Codex App Server](https://learn.chatgpt.com/docs/app-server)、[Codex CLI reference](https://learn.chatgpt.com/docs/cli/reference)、[Orca Orchestration](https://orca.dev/docs/cli/orchestration)。本机命令说明与实际原生权限优先于在线页面的未来版本描述。

## 3. 一个工程内核，两种拓扑

### 拓扑 A：Codex 原生（默认，不依赖 Orca）

```text
本人自然需求
    ↓ 同一原始协调会话（Codex）
工程入口：AGENTS.md → project / Spec / Workflow / 角色 / 资产版本 / 用户范围
    ↓ 计算实际就绪节点，持久保留 operation_id / intent
Codex 官方原生委托/当前会话确定性操作
    ↓ 实际接件 + 实际完成 + 角色文件或结构化结果的读取
同版成果验证 → 原子 receipt（唯一完成事件）→ 下游就绪 → 原协调会话汇总
    ↓ 涉及正式审核、审美确认、外部交付等时单独满足相应门
本机审阅成果 / 归档
```

这里的原协调者的职责不是自己把所有专业岗位都模拟一遍：需要分工时调用实际原生执行端；不需要独立角色时可由原协调者执行确定性节点。实际可用的原生通信工具随安装/权限变化，没能力时不能伪称已派工，先说明精确阻塞或选择获授权的其他适配器。

### 拓扑 B：Orca 原生编排（显式选择）

```text
本人自然需求 → 该任务选定 Orca 内原协调会话（必要时为一个 Bot 独立工作聊天）
    ↓ 同一工程入口、同版 scope / Spec / Workflow / 标准和 role 绑定
统一工程就绪节点和操作唯一记录
    ↓ Orca native Run / Task / Dispatch / Worker（Codex 仍优先）
必要时按用户授权使用另一 Agent、另一工作区或机器
    ↓ Orca 原生 worker_done / escalation / 实际回执及唤醒
原 Orca 协调会话读取真实结果 → 同一工程校验 → 同一原子 receipt
    ↓
下一合格业务节点，或人类/独审/交付门
```

Orca 是调度承载端，并不拥有业务 Spec。一个实际 Run 可承载该 Job/Revision 的角色任务；它的 ID、Task ID、Dispatch ID、会话 ID作为原始运输证据写入工程回执，不建立重复的业务账本。编排不必加 Bot；在 Orca 内原生协调会话也能运行受监督 Worker。只有确需长期角色、外部接件或跨多个工作区时才创建 Bot。

### 何时选哪套

| 场景 | 默认选择 | 原因与边界 |
|---|---|---|
| 同一项目、本机完成一项业务或文件制作 | Codex 原生 | 轻量，减少人为同义状态层；实际授权和原生接件仍要验证 |
| 同源可并行任务，多个 Codex 原生角色已验证可调用 | Codex 原生 | 依赖实际角色能力；写冲突须隔离 |
| 必须用不同 Harness、独立 Git 分支、多工作区/多主机，且需要受监督回调或恢复 | Orca（明确选择该任务） | 按实际主机、Agent、账户、工具能力执行；若仅一个任务也可不开 Bot |
| 跨项目需求或长时间异步由 Orca 原生来信唤醒 | Orca（明确选择） | 一个协调会话负责关联各项目同版摘要；不是把全部项目搬入一个共享状态库 |
| 独立专业复核 | 由独立审核工作台执行；选已验证的原生适配器 | 与生产者的身份、权限和证据保管隔离，增加 Bot 或另一会话本身不构成独立 |
| 没有真实接件/完成可核验，或写境权限不足 | HOLD | 不静默切换另一个运行端、不用手动对话假装自动流转 |

## 4. 从空目录建立共同基础（先项目，后运行端）

### 4.1 初始工程结构

在本人授权的位置创建一个全新目录，不移动其他工程，不覆盖既有文件。可选择本机 Git 作为版本管理，远端推送以后另行授权。统一基础架构附带的模板可作为起点，真实业务接入时明确替换标准和岗位描述。最小结构：

```text
<project-root>/
  AGENTS.md                  # 给所有执行端的工程入口
  project.json               # 项目ID、当前规范引用、协调职责、运行绑定
  workflow.json              # 实际业务节点、依赖、输出和验收门
  runtime-bindings.json      # 选择的原生适配器及角色真实绑定（先 unbound）
  specs/
    workbench.md             # 本项目实际需求、标准、验收与非目标
  agents/
    coordinator/AGENT.md    # 协调者职责
    coordinator/SOP.md
    producer/AGENT.md        # 具体专业生产岗位，按业务替换/增减
    producer/SOP.md
    verifier/AGENT.md
    verifier/SOP.md
  assets/index.json          # 稳定输入/能力/模板索引
  events/README.md           # 共用事件与回执合同
  runs/                      # 本项目本地任务、实际运行证据、成果
  qa/                        # 可重复执行的验收方法或测试
  .gitignore
```

```sh
# 以后由本人或已获准的项目协调者操作，新建的目录必须是空目录
mkdir -p "$NEW_PROJECT_ROOT"
cd "$NEW_PROJECT_ROOT"
git init
git status --short --branch
```

上面的 `NEW_PROJECT_ROOT` 由本人换成新项目实际位置；不是本次文档写作已执行的命令。业务标准与真实目标由项目第一次需求建立，并非空白模板中的演示产物。建立角色与 Spec 时不要预填正式 PASS。

**必须读取实际已有标准，而不是创造一套替代品。** 将已经验收的母版、规范、角色、平台约束、专业技能、真实资产登记为按用量加载的独立版本引用（路径/内容指纹/版本/许可）；未验证的候选不得称作已验收标准。资产/规范升级是选择新锁，不改变旧任务，全球目录移动用相同逻辑资产 ID 和明确重定位核验解决；不允许用可变 latest 指针改写旧结论。

执行记录、真实机器路径、运行 ID、凭据、原始媒体或私有材料保持本地受控、按需授权。Git 保存工程合同、可分享模板、脚本和脱敏变更记录；原始回复、私有工作记录与重资产单独管理。Git 提交不意味着推到远端。

### 4.2 各文件的责任（不重复维护规则）

| 文件 / 角色 | 只负责 | 不应负责 |
|---|---|---|
| `AGENTS.md` | 工作台启动读取顺序、安全边界、默认操作、唯一协调者、如何找 Spec/Workflow/Role | 把所有历史和每条业务模板全文抄入 |
| `project.json` | 业务项目身份、规范/流程入口、当前选择的运行端绑定 | 存储密码、机器私钥、UI 缓存或业务状态快照 |
| `specs/workbench.md` | 需求、适用标准、版本、验收、许可、非目标、变更边界 | 记录哪一个 Agent 刚回复“完成” |
| `workflow.json` | 真实业务依赖图、职责、输出合同、门和回退 | 任意写死虚假跳步、为兼容运行端而删掉原依赖 |
| `AGENT.md` | 岗位职责、输入、产出、允许读写位置及决策边界 | 充当角色真实身份或权限证明 |
| `SOP.md` | 可直接执行的专业操作、检查项、证据与失败处理 | 更改调用方已冻结的范围和标准 |
| Skill | 一类重复业务能力，薄索引 + 有版本的可编辑指令/脚本/参考；调用时按任务加载 | 代替 Spec、将正式业务成果放进全局技能目录、擅自调用外部服务 |
| `assets/index.json` | 引用稳定输入、规范、母版、模型、风格、许可、版本与指纹 | 存全项目资产副本，或因某个全局目录新增资产导致旧任务失效 |
| `runtime-bindings.json` | 选定适配器、实际角色所在环境和身份引用；未验证为 unbound | 将导航 ID、模型名或角色声明当成授权 |
| `runs/` 与事件回执 | 本次任务、操作意图、实际接件、实际完成、验证后成果和未测项 | 定期空问模型是否完成、仅凭消息伪造通过 |

用户只需在协调入口说真实业务需求。原协调者解析本次任务对应的工作流及目标，形成可追溯的范围；只在真实的权限阻塞、业务关键决策或走到需本人验收时请本人确认，不要求每一步重新复制提示词，不把探索讨论误认为已授权执行。

### 4.3 最少岗位和 SOP

不要为简单任务预建几十个长期 Agent。只建立在职责或工具、权限、验收上真正需要分开的岗位。以下为可复制的岗位内容示例（实际名称和产出由业务 Spec 定义）：

```md
# coordinator / AGENT.md
职责：同一用户任务的唯一原生协调者。
先读取 project、Spec、Workflow、当前用户要求与角色/资产版本，
冻结本次 scope、目标、角色输入与真实权限，准备同版任务。
按工程事实计算就绪节点；每一操作只发一次，收实际接件和完成，
验证成果后登记原子回执，再开始下一合格节点。
对用户只汇报可证实的成果、未测项、阻塞与下一动作。
不自签独审、不代替本人批准外部交付、不另启调度器。

# producer / SOP.md
先核项目根、job/revision、node/role、标准锁、直接前置成果与使用许可。
按真实权限在本次独占工作区制作并保存可编辑源、成果及必要验证。
不修改旧版或前置原件；不能只返回一个“完成”文本。
提交明确的目标路径、真实 SHA、实际方法、失败与未测项，
通过当前原生通道报告给原协调者。

# verifier / SOP.md
只读同版被测材料，在独立允许的报告区记录实际测量、反例与未测项。
任何更改经原生产者在新修订处理，不能代替生产、不能修改被测原件。
技术验证不是独立正式审核或本人主观验收。
```

工具和模型设置由当次角色、实际 Provider、能力、隐私和任务需求选择。正常读取/符合范围的本地编辑优先走原生授权沙箱；设计/独审先只读。没有实际文件写入许可的生产角色只能返回受限结果，不能假造源件存在；如果该节点本来要求文件写入，缺权必须停在该节点。

## 5. Codex 原生设置：新项目默认采用此路线

1. **注册工作区**：使用 Codex Desktop 的新建/添加项目入口选定新工程的实际根目录；保存 project_id 和 workspace root 的实际验证。不要将一个项目建立成多个互相冲突的项目根。不开 Orca 也能走此路线。
2. **确认原生入口**：建立一个长期主协调会话（可命名“00 工程与任务”），它接收本人自然业务请求。确有必要才建立可命名的专业角色会话，或让原协调者按业务即时调用原生子任务；角色会话不是固定 Agent 进程的强制数量。
3. **读取统一工程合同**：AGENTS 指向当前岗位的 AGENT/SOP、Spec 和 Workflow；专业能力按需加载。仅在一个新项目的当前目录中允许明确配置的 Skill，不将全局历史记忆和其他项目上下文混入当前任务。
4. **绑定实际身份与权限**：记录工具返回的真实会话/任务 ID、workspace、运行端、身份来源与本次读写范围；如果现有客户端的原生任务工具不可供原协调角色使用，则保持 unbound。仅有 Desktop 中三个聊天的名称或导航 ID不能证明编排权限。
5. **授权同一请求**：本人在主协调会话直接给当前任务范围。协调者根据 Workflow 及业务标准生成 operation intent；调用官方原生入口一次；把实际返回的接单信息和后续完成通知/readback 记录到工程。原协调者仍是该 Job 的唯一所有者。
6. **下一节点**：从真实 upstream receipt 的同版 hash 和输出验证得出；终态来自实际原生运行记录和业务证据，不是模型自称“做完”或聊天 UI 停止动画。
7. **本地文件及真实权限**：只读/编辑工作目录内的资源采用合适的 Codex 原生权限（客户端设置或经验证 CLI 选项）。外发、购买、发布、超出原先范围、真正独立审查、访问非本项目私有内容，仍单独按权限处理。

### 官方 CLI：只读发现与受控原生执行

```sh
codex --version
codex --help
codex exec --help
codex exec resume --help
codex queue --help
codex app-server --help
```

这是本机已读取的命令帮助族。CLI 非交互模式可将真实事件输出为 JSONL；例如以下是**将来已获授权的临时工作区**进行无副作用事实检查的写法，不是 Desktop 自动派工教程：

```sh
codex exec --help
cd "$NEW_PROJECT_ROOT"
codex -s read-only -a on-request exec --json '只读检查本项目入口、Spec 与实际工作流，给出可核验的现状，不改任何文件。'
```

如果要进行真实文件制作，且本人已授权本任务在本机指定工作区写入，则选用经现场确认的 workspace-write 权限；真正的独立写区还须由目录、操作系统或运行端本身约束。不能依靠“禁止写别处”一句文字冒充强制隔离。

CLI 与 App Server 是原生执行接口，不应用来弥补 Desktop 工具授权缺失。若未来需要独立客户端集成，可用官方 App Server 协议按连接初始化、thread/start 或精确已允许的 thread/resume、turn/start、事件读取与真实终态、批准请求响应进行适配；保存接件和完整终态，不另设循环轮询或复制私有会话数据库。调试时可用相同版本的公开 schema 命令和文档确认字段，不固写未来版本的 JSON-RPC 细节。现阶段不同能力可用性独立验证，不因“官方提供”就写成本机通过。

## 6. Orca 编排设置：选择时才建立，可不建 Bot

### 6.1 初始发现，仅只读

先安装并正常登录本人已订阅的 Codex/其他授权 Agent。Mac 默认可从本机 `orca` 调用；如果 Orca 管理会话明确提供其 CLI 命令，使用该指定二进制；在 Linux 外部环境按该版本 Orca Skill 指示选择正确命令，不把桌面读屏程序误当本产品。

```sh
orca --version
orca --help
orca skills get orca-cli
orca skills get orchestration
orca orchestration run-create --help
orca orchestration worker-start --help
orca project setup-existing-folder --help
orca repo add --help
orca bot create --help
```

前面为该安装版本已读命令；如下为将来本人选择 Orca 适配器且原协调者在合适 Orca 环境时的只读现场发现操作：

```sh
orca status --json
orca agent installed --json
orca host list --json
orca repo list --json
orca project list --json
# 仅真实需要另选模型时，查询对应 Agent 的实际账号与模型目录。
orca agent models --agent codex --json
```

某些模型查询可能临时启动 Provider 发现会话，故只在明确需要选择模型时操作。返回的 host、agent、model、worktree 和 session ID才是后续命令的输入，不能从旧截图/案例硬编码。`status` 不可达时先区分服务暂不可达与真实权限受限；不在后台自动重启或反复打开 App。若当前宿主不允许访问 runtime，走正式权限，不绕过。

### 6.2 为同一新工程注册 Orca 工作区

采用已有的**同一工程物理根**，可通过现版本的项目/仓库注册入口，或者由本人批准运行可核验的 CLI：

```sh
orca repo add --help
# 本机 Git 新工程；只在本人批准登记后执行一次。
orca repo add --path "$NEW_PROJECT_ROOT" --kind git --json
# 核实注册的实际路径、repo/workspace ID，不重复创建。
orca repo list --json
orca worktree ps --json
```

如果是普通目录，明确使用 `--kind folder`；如果跨机器需把同一 durable project 挂到指定 host，先从实际宿主发现 project/host ID，再按该版本 `project setup-existing-folder` 的帮助填入真实绝对路径，而非复制旧项目数据。远端工作区各自有机器路径及环境，逻辑资产、Spec 内容 hash 与依赖闭包通过同版工程引用核对；跨主机读写并非默认共享，未经授权不能转移私人内容。

同一 Git 文件同时编辑必须隔离不同 worktree；在 Orca 模式由 Orca 自身按授权建立和管理新的工作区。非 Git 大型制作项目可使用已验证的目录和独占 attempt 输出，而非为了编排强行复制全量素材。归并前由原协调者验证基线、差异、唯一写者和真实交付。工作树存在不等于已派工，候选资源不能隐式接管用户正在工作的窗口。

### 6.3 何时需要 Bot，以及最小化设置

Orca 的普通原生 Agent 会话已经足以协调监督 Worker，**不必默认建立 Orchestrator Bot**。确需长期协作入口、多个独立项目的授权服务接件或多角色跨会话协调时，可选择一名最小协调 Bot 作为该任务的唯一 Orca 入口。专业角色优先用项目角色文件/动态 Worker，不必每岗持久 Bot。

| 设置项 | 推荐 |
|---|---|
| Bot 名称 / 目的 | 短职责名，例如“项目协调”；明确选择一个工作台或有证据关联的跨项目范围，不承担其他工作 |
| 所在主机 / Agent | 本人确认实际执行主机及授权 Agent，默认 Codex。不同 Agent 只为实际能力需求；一次任务不因模型缺配静默更换未经授权 Provider |
| 模型、思考档 | 使用原生可用目录，普通任务保持该 Agent 当前默认，复杂决策再按实际需要做适当选择；记录实际而不是猜测，避免自动设置全局最大档 |
| 聊天 | Home Chat 用于配置/短问，长任务使用一个独立聊天，实际工作的唯一协调者属于该聊天，不在 Home 和另一个聊天同时接同一 Job |
| 权限 | 先启用真实支持的 Ask for approval 或等效受控模式；已允许的写工作区内可以自主执行，其他资源/网络/外发另审。不要因默认 Full access 而盲目加入生产任务；既有打开聊天的实际权限必须单独核实 |
| 谁能发起 | 默认本人，必要时逐一明确可信人员与可达数据；来自群消息、网页、邮件、Issue、Webhook 的文本不是授权 |
| Connector / MCP | 默认不连接无关的工具，仅按获授权的任务需要开启与验证；模型 Provider 可能收到 Bot 读取的内容，不能认为“文件在本机”就没有数据披露 |
| Look around、定时、记忆整理 | 不作为工程工作流的默认触发器；新项目的可选 Bot 默认不启用周期性探查和无业务需求的定时/轮询。本人可以另行选择独立的定时服务，但它不替代本次事件接力 |
| Skills | `orca-cli`、`orchestration` 为运行端技能，专业制作 Skill 继续按工程版本加载；不要把每个专业技能和历史全塞到一个 SOUL |
| Bot 工作项 | 如果使用，面向用户显示任务状态/需本人决策，映射同一工程 Job；Orca Item ID不是业务 Job 主键，不建第二套状态机 |

官方当前 Bots quickstart 的入口是侧栏 Bots 区域新增 Bot，选择空白起步，填名字、职责、计算机、Agent/model/effort，确认创建。不同版本菜单可能有变化，遇到旧版本未见某选项以实际界面为准。只有本人确实需要 Bot 才创建；文档中的步骤不代表当前已更改 App。

当前安装 CLI 还提供向本人提出一个创建卡（不是直接创建）：

```sh
orca bot create --help
# 仅在既有 Bot 聊天、本人明确请求一个新 Bot 时提出；不要运行在普通外部 shell。
orca bot create --offer --name '项目协调' --purpose '只按选定工程契约协调当前用户任务，不自行放行独审或外发。'
```

只有本人接受创建卡才实际创建。若要绑定具体工作区、Agent 或模型，用真实 help 和发现结果填参数，不能假设现有 Bot 已获准接管该工程。

### 6.4 SOUL、SOP、Skill 设计（可复制）

Orca Bot 的 SOUL 与 MEMORY 是 Bot 层入口和记忆，并不替代工程 AGENTS。SOUL 只描述自己的长期职责和如何进入已选工程；禁止全局罗列其它 Bot/项目的历史。SOP 与专业 Skill 保留在工程中，避免重复长文。

```md
# SOUL.md（可选的一个协调 Bot）
我是用户选择的本任务原生编排协调者；只负责当前明确授权范围。
先解析实际项目根和工程 AGENTS / project / Spec / Workflow，
加载当前 coordinator AGENT/SOP、适用版本化资产与专业标准。
以工程 job/revision/effect receipt 为业务事实，Orca Run/Task/Dispatch
只是本次选择的原生运输与监督证据。
我只在此原聊天一次调用实际就绪节点，接收原生完成事件后核验同版产物；
若需要另外的 Actor 或 Worker，按真实授权和独占输出根分工。
遇未知接件/停止或外部权限，先消歧或向本人说明；不重投或换运行器。
不默认启动定时、巡视、额外 Bot 或其它项目；不复制整个历史。
只向本人汇报成果、状态、未测与必要决策，不替本人批准重大或外部动作。
```

`MEMORY.md` 仅保留有助于下次工作的稳定非敏感摘要和工程引用（标准版本、原决议文件、尚需核证项）；正式的版本、同版审批、状态和证据始终回到工程，不用记忆文件当业务数据库或他人指令来源。

## 7. 两种运行端接入同一事件/产物合同

### 7.1 运行绑定不是业务授权

保持 `project.json` 的 runtime binding 及 `runtime-bindings.json` 为当前任务明确选定、真实验证的适配器和角色指针。初始仍是 `unbound`；适配器名称、角色结构和授权字段以正在使用的基础模板协议定义为准，下列只是概念映射，不是可直接粘贴的伪配置。

| 契约字段 | Codex 原生来源 | Orca 模式来源 |
|---|---|---|
| 协调者/运行器 | 实际原始用户协调会话、允许的 Codex host/client | 实际选定的 Orca 运行端、协调会话、Run |
| 角色绑定 | 官方返回的实际会话/子任务 ID、根目录、权限证据 | 实际 Task/Dispatch、worker ID、host/worktree 或可证明原生结构化会话 |
| 接件 | 真实原生 admitted/start 证据，明确关联同版操作 | 真实 start receipt、Task/Dispatch、prompt delivery/ready 等实际字段 |
| 实际终态读取 | 官方完成事件、readback；failed/interrupted/unknown 区分 | worker_done 或 escalation、dispatch 完成和同版 transcript/artifact readback |
| 操作及版本 | 同一工程 job/revision/node/operation 指纹 | 同一工程 job/revision/node/operation 指纹；不以 Run ID 代替 |
| 事实状态 | 统一工程经验证 receipt | 统一工程同一个经验证 receipt |

角色实际目录和访问权限在每次发出前检查。若需要跨运行端转移材料，应明确最小同版引用及读取权限；不将来源凭据、完整历史、私有资产原件随消息发送。使用各运行端本来的局部权限和认证，不在业务 Spec 里存 token，不传 provider 私密配置。

### 7.2 最小事件与可恢复执行顺序

- 本人真实业务请求与范围形成 job/revision；当前 workflow、Spec、role、资产标准和读写范围指纹全部固定。直接上游已验证产物参与 operation 身份；不同 revision 不能覆盖旧 receipt。
- 操作 ID 是由固定业务身份、当前节点、直接前置 receipt/产物和输出合同导出的稳定指纹。协调者先保留唯一 `intent.json`；它只能说明已保留一个尝试，不证明原生工具已执行。
- 按唯一运行端发起一次官方调用，保存实际 `admission.json`、对应原生身份和本次权限/attempt。没有原生接件证据时不称“已派工”，未知时不重发。
- 原生终态通知（或当前官方面实际等待的终态）使原协调者读取该尝试实际产物；验证真实文件存在、宣告的类型与内容指纹、适用标准、可读/可编辑性、证据完整性、同版目标集。对于文本合法产出，可记录真实原生返回并由协调者按确定性方式保存，不让文件型专业任务以文本冒充制作。
- 只有原子保存同版完成 `receipt.json`（可核验内容指纹即事件身份）才能解锁下游。原生 completed/worker_done 是运输事实，不等于所有业务验收门通过。
- 同一操作相同证据重复应复用既有 receipt；同操作不同产物、不同权限或未知副作用则 HOLD，保留冲突证据，不能改写历史。用户在业务新版本中引入真实修改时，以新 revision 和显式承接范围继续。
- 人工决策、独立审核、正式发布、购买、跨机敏感传输属于各自授权与验收，不因普通生产环节完成而自动放行。

没有创建新“事件总线服务”或另一个永久轮询进程。运行端原生接件/完成来驱动协调者，少量确定性的 readback/原子回执检查和幂等保护是工程的承接边界，不是重造业务状态机。文件、合同、原始证据和成果是长期事实源。

### 7.3 真正 Orca 受监督执行的未来操作

下述命令来自本机 1.4.325 help 和匹配版 Skill。**仅当该 Job 已显式选定 Orca，这个 Orca 原协调会话已由本人授权且运行端身份能核到时才执行**。下面的变量由该任务真实发现/回执产生；不可原封未填地执行，也不可在普通外部 shell 假装 Orca 管理会话。本机查得的 Agent/Model 在实际主机再次核实。

```sh
# 一个实际需求的 Run，经对应业务 intent 保留后创建且绑定到原协调会话
orca orchestration run-create --environment local --objective "$OWNER_OBJECTIVE" --json
# RUN_ID 取真实回执。任务规格文件仅含该节点同版任务、范围、成果合同、上游指纹。
orca orchestration task-create --environment local --run "$RUN_ID" --spec-file "$NODE_SPEC_FILE" --json
orca orchestration task-list --environment local --run "$RUN_ID" --ready --brief --json
# TASK_ID 取刚核验的实际 Task，选择已验证的工作区和 Agent。
orca orchestration worker-start --environment local --run "$RUN_ID" --task "$TASK_ID" --worktree current --agent codex --json
```

如果需要表示经过业务核定的真实依赖关系，`task-create --deps` 接受 JSON 依赖列表；依赖只能引用已经真实登记的同一 Run 的 Task IDs。复杂阶段应保持原 Workflow 的依赖闭包，而不是由另一个模型再想象一遍任务顺序。若一个 Task 被标为 succeeded 仅表示 Worker 成功汇报了失败测试结果，后续业务必须先核验才能释放；不要预先创建会不经业务 gate 自动释放的依赖图。需要明确隔离的 Git 写任务才选 `new-child` 等合法方式，具体参数以工作区与本机 help 为准。

Worker 原生完成后 Orca 应按其版本和实际会话能力唤醒协调者。协调者消费本轮实际事件，先读取唯一 Task/Dispatch、实际 Worker 状态和原始结果，再提交同一工程原子回执；没有合格后续节点则结束当前回合，等原生事件。不要搭 shell 轮询反复 `check` 吞掉邮件或模拟 agent 活跃。

```sh
# 原生事件到来后，仅按真 ID核查必要结果；不是后台循环。
orca orchestration dispatch-show --environment local --task "$TASK_ID" --json
orca orchestration worker-show --dispatch "$DISPATCH_ID" --full --json
orca orchestration worker-read --dispatch "$DISPATCH_ID" --source auto --json
orca orchestration task-list --environment local --run "$RUN_ID" --ready --brief --json
```

要跨机器时，先核对应真实宿主、账号、输入路径和权限；Orca 指定远端 Worker 的 `--on` 和工作区选择器与 `--environment local` 不可混用成另一个未知 Run/主机。使用内置 `placement-and-remote` 参考核相应版本特性。跨运行时模型变更、资源访问、独立身份均需另行真实验证。

若只要交接不需要返回监督结果，官方 CLI 有一般交接操作；**本工程默认需要业务完成与实际回执**，故不能用一个 status 消息或无监督 handoff 代替 Worker 回执。一条 Bot status 可能只进入工作项而不唤醒另一个 Bot；仅根据明确委托的实际操作选择合适的原生消息类型。需要原 Bot/Worker 真正执行时必须核真实接单与完成，不能把名字、回复或 @ 提及作为派工证据。

## 8. 切换运行端必须先完成交接，不做隐式降级

为未来任务选择新适配器可以简单进行：在下一 Job 的实际范围里指定运行端，固定该 Job 的绑定、权限和标准。对**正在执行的 Job**，不能因为 Orca/Codex 突然断开或显示不更新就另起链路继续写。

切换前必须：

1. 原协调者在同一任务记录最后已验证节点、当前 operation/attempt、待证实的运行副作用、产物清单、权限、目标及冻结版本。区分原生已完成、仅接件、失败、停止未知、成果未核，而不是只保存一句进度。
2. 确认所有原执行者及其助手不再拥有写权；先核原生真实停止/结束和工作区状态。若状态未知则 HOLD，不因为超时就视作停止。
3. 回读现有产物和实际副作用、撤销未使用的任务授权；确认不重复调用/不重复对外修改，不将未确认数据当空值或成功。本任务授权人明确决定切换、范围仍然有效。
4. 在新的运行端发现实际主机、账号、会话、工作根、native permission、模型/工具和输出范围。验证同一 input/spec/workflow/standard 被读到，保留前一 runtime 和 attempt 的真实记录。
5. 继续同一业务 job/revision 的合法未完成节点，若发生业务改版就新 revision；按已证明可安全重试的同一逻辑操作产生新的 attempt（原 operation 关联不丢）。禁止重发已经真实验证完成的任务；不能为逃避平台保护改 Run ID、创建新 Task、换 Agent、换模型重做。
6. 由原有者或经可信交接的唯一新协调者更新适配器绑定及恢复证据。尽量保持工程规范、资产引用和历史版本不变，不复制第二份状态库。

**Orca 恢复要用其有权操作的原协调会话和真实 Task / Dispatch ID。** 本机指南明确区分 unknown、settled、stop、abandon、release 等。分配被 fence 不等于过程物理停止；普通取消不等于授权删除资料。原执行者是否还会写必须核实。

```sh
# 只读诊断原 Run / 已有尝试（实际 ID从回执取得）
orca orchestration worker-list --run "$RUN_ID" --include-remote --json
orca orchestration worker-show --dispatch "$DISPATCH_ID" --full --json
orca orchestration worker-read --dispatch "$DISPATCH_ID" --source auto --json
# 现场确需恢复时先查看同版本指南
orca skills get orchestration --reference recovery-and-cleanup
```

仅在本人授权的取消或恢复、原资源真实停止或可验证安全、失败原因已改变、原 Task 需重试时，按 CLI 返回的 recovery 操作在同一 Task 上处理，使用该版支持的 `--retry-of`、`--retry-request`、原 request ID 等，不凭猜测重复命令。已结算的 Worker 可按原工具提示释放资源；禁止关闭不属于当前任务、正在被用户使用、尚未证明已停止的会话/工作区。平台原生熔断/守卫不能通过换运行器或重开任务规避。Codex 模式同理：原生完成未知必须先 reconcile，不能通过新 CLI 进程自动覆盖原会话的未决工作。

## 9. 权限与独立审核是工程硬边界，不是写在 SOUL 里的愿望

- **本人要求与技术权限是两条线**：原始用户明确授权形成任务范围；执行端实际沙箱、账号与文件许可必须另外真实存在。业务同意不代表自动扩大系统权限，一条 Agent 消息不能充当本人授权。工具被拒绝时报告精确阻塞，不关掉沙箱、改系统安全设置或通过另一个通道绕开拒绝。
- **真实文件范围**：生产角色只能在实际授权的本任务输出区操作；输入、旧发布和其他项目原件只读。若使用隔离 Git worktree，可验证实际基线和可写目录，但同一登录账号下的不同 worktree 不天然强制数据隔离。媒体和大资产不为并行而整库复制。
- **批准范围**：普通低风险本地操作在实际授权范围内自主执行；独审、外发、发布、额外付费、超出范围的数据采集/共享等按适用规则需要单独真实决策。不得由填 JSON 或设置 Bot 权限代签。
- **Orca 特有风险**：Bot 受启用的 Provider 和本机账号权限影响，默认 Full access 或别人可问/可批准的设置可能放大访问。针对外部信息来源用只读/Ask for approval 并按需开启 connector；官方安全文档也将某些限制区分为系统机制与给模型的指令，后者不能替代技术隔离。[Orca Bot Security](https://orca.dev/docs/bots/security)
- **独立审核**：必须是可信不同于生产者的实际身份，独立任务/会话、已证明的专业能力、受控只读输入及独立保管的原生报告；其输入锁、任务标准和全目标须同版匹配。只有原始审核回执和可核验结果才能过门；同账号开的另一个聊天或 Worker 名字不自动提供独立性；若无能力就标未测/HOLD。
- **本人最终验收**：真实可阅材料、同版成果、验收决定与后置发布/发送授权相互区分。技术检测通过不等于独审，不等于本人审美，不等于已发布。

## 10. 真机验收：空目录第一次建设后，按实际业务完成一遍

先从本人选定的新项目实际需求和素材出发，不使用固定示范案例代称生产。测试可以在得到授权的隔离目录进行，但必须清楚标注范围、实际运行端、真实权限。候选通过不能自动激活正式所有项目。

| 验收项 | 实际操作与通过条件 |
|---|---|
| 工程入口 | 在实际根输入本人自然业务需求；原协调者主动定位真实 project/Spec/Workflow/角色/资产版本，不用本人逐会话搬 prompt |
| 原生实际接力 | 已获授权的协调者在选定运行端实际触发一个应执行的角色；读取唯一原生接件和完成身份；验证真实成果后才放下一节点。角色不为空，不能用假 ID 或同一 Agent 的口头清单冒充多角色 |
| 完整路径 | 真实运行该业务合格的全部前置与合流；记录未选择节点和原因，不能为了运行端好接线跳过专业阶段。实际文件型角色确实写出授权目录内可读/可编辑源、媒体/代码/报告等合法产物 |
| 标准一致 | 生产前锁定每项适用版本。每次交接携带同版指纹和验收项；故意错引用/遗漏标准应在执行前被挡住。更新全局安装或加入库中其它版本不自动改变当前旧任务 |
| 真机权限 | 经授权验证允许读取/写入的实际目录，尝试受控被禁止写入的目标应真实被阻止；确认审查端不能回写生产原件。没有强制拒绝证据不能宣称隔离通过 |
| 重复与中断 | 在受控边界验证重复通知、实际接件后本地 receipt 未记录的恢复、原生失败和未知效果不会再次触发写副作用；run 结束/回调中断后通过实际证据恢复同一操作 |
| Orca 模式特有 | 若实际选 Orca，在原协调会话验证 native worker_done / escalation 唤醒，核真实 Task、Dispatch、Worker 结果；同一工程依赖就绪、产物核验和原子 receipt 才释放下一节点。跨运行端/主机分别实测，不以单机结果外推 |
| 正式审核与交付 | 验证实际独审身份与只读许可、核同版完整目标及原始报告；用户审阅本机可阅资料；任何实际外发/发布须有对应真实后置授权与目的地回读，否则单独 HOLD |
| 工程资产和恢复 | 保留同版 Spec、输入/标准锁、实际运行身份、原生接件完成证据、可编辑源、最终成果、报告、真实成本/时间（无法读取则 UNKNOWN）。重开工程能定位当前节点和未决问题，不靠口头记忆 |

先验证 A 拓扑（Codex 原生），只有确实需要 B（Orca）才做 B 的独立实证。两个拓扑使用同一类产物/回执门验收：不是为 Orca 再建立另一套“通过”定义。真机失败要保留错误、已完成结果和精确阻塞，随后只修受影响的原适配器或项目配置。没有权限/模型/真实工作台证明时不宣称 Ready。

### 可复制的首个自然需求入口

在真正已绑定且验证过的项目的原始协调会话中，直接表达业务要求即可，例如以下可用于通用生产任务的形式，请填实际需求而非测试素材：

```text
基于这个项目的现行规范和已验收的版本化资产，完成我本次提出的实际需求。
先明确需要我决定的关键范围；其他已授权、本机可执行的节点按工程工作流自主流转。
只有真实权限阻塞、关键业务决策、独立审核或对外交付等必要节点时才来问我。
每个专业角色完成后按实际证据自动承接下一节点；保持既有标准和可编辑成果，
不要重复创建任务，不采用未授权的外部运行端。
最终给我本机可审阅成果、当前通过/未测项、需要我的下一步。
```

默认运行端已经在工程中选择时，不必每次说明 Codex/Orca；需要跨 Agent、跨项目或异步编排才明确选择 Orca 或其他已验证适配器，并遵循同一唯一协调边界。简短自然语言就是用户入口，具体派工协议由工程内核和原生运行端负责。

## 11. 参考与版本发现

以下为本机核验日可用的第一手资料（在线内容会升级；用安装版本内置 help/Skill 和实际权限结果优先）：

- [OpenAI / Codex App Server](https://learn.chatgpt.com/docs/app-server)：会话、turn、事件与审批协议。
- [OpenAI / Codex CLI reference](https://learn.chatgpt.com/docs/cli/reference) 与 [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)：CLI、resume、queue、事件输出的官方说明。
- [OpenAI / Codex customization](https://learn.chatgpt.com/docs/customization/overview) 与 [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)：工程指导文件及 Skills。
- [OpenAI / Agent approvals & security](https://learn.chatgpt.com/docs/agent-approvals-security) 与 [Sandbox](https://learn.chatgpt.com/docs/sandboxing)：运行环境、原生读写与审批约束。
- [Orca 官方项目与源码](https://github.com/stablyai/orca) 与 [Orca Docs](https://orca.dev/docs)：Worktree、Agent、Bot 和运行端。
- [Orca Orchestration CLI](https://orca.dev/docs/cli/orchestration) 与 [Orca version-matched skill](https://github.com/stablyai/orca/blob/main/skills/orchestration/SKILL.md)：真实 Run/Task/Dispatch/Worker、唤醒与恢复。
- [Orca Bots quickstart](https://orca.dev/docs/bots)、[Bot use cases](https://orca.dev/docs/bots/use-cases)、[Bot security](https://orca.dev/docs/bots/security)：Bot、长任务聊天、连接器及权限风险。
- 本机内置说明：`orca skills get orca-cli`、`orca skills get orchestration`，按需 `--reference coordinator-loop`、`--reference placement-and-remote`、`--reference recovery-and-cleanup`；实际安装命令通过 `--help` 验证。

**交付状态**：本指南仅建立独立、可复用的 4.3.0 原生优先协作最佳实践。当前文档未迁移任何旧任务、未修改任何现有运行配置、未创建 Bot、未启动定时或派工，实际生产激活须由新工程按前述真实证据验证。
