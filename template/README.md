# AI Native 4.3 independent workbench template / 独立工作台模板

从干净目录开始的最小工程，不依赖任何旧工程、旧文档、旧任务或历史聊天。默认工作台尚未绑定任何运行端，**不可执行真实原生派工**。实际业务内容与专业质量由本项目Spec及用户当前直接明确的需求决定。这个模板不是通用自动发布器、不是独立审核身份、不是另一个LLM scheduler。

## 目录和首次设置
- `AGENTS.md`：唯一工程入口；`project.json`：项目身份和入口配置；`agents/<role>/AGENT.md` 与 `SOP.md`：稳定岗位职责和操作；`specs/`：本项目专业真值；`capability-registry.json`：稳定能力/角色/证据及必经门；本次真实节点图由动态计划选择后冻结。根 `workflow.json` 只供兼容离线回归，非真实任务默认流程。
- `events/*.schema.json`：契约元数据，入口代码也实际检查依赖、路径、哈希、状态与身份；JSON schema本身不是授权。`assets/index.json`：本地资产目录的索引；默认空。具体资产建议记录 path/ref、sha256、bytes、version、source、license/owner approval、用途及读取范围；资产的实体不必复制或进入Git。
- `runtime-bindings.json`：可提交的**空占位模板**。真实会话ID/授权/私有来源不得推远端，实际登记必须在本项目 `.local/` 或 `local/` 私有忽略目录内，推荐 `.local/runtime-bindings.json`，且 `project.json.runtime_binding.registry_ref` 指向该相对路径。`/.local/`、`/local/`、`runs/`、`credentials/`、`secrets/`、专门私有资产/媒体/输出目录均被Git忽略；不全局禁止业务必要的小图片或规范示意资源。先检查 `.gitignore` 与 Git staged 内容，不把凭据、授权原文、native原始记录或大媒体推送。
- `runs/<job>/<revision>/`：实际任务版本、不可变原始证据、产物、事件；由控制器创建且默认不进Git。`qa/`：离线验证代码，实际测试数据在临时目录中生成、结束自动删除。根模板没有历史任务或运行数据。

将整个模板复制到新的项目目录，修改 `project_id`（在项目、能力目录、离线回归示范图及登记中一致），按实际工程职责配置角色/专业Spec/能力约束，不固定每个业务任务的顺序，更新项目配置后可独立初始化Git。按你的真实工作角色决定是否启用单独持久会话、当前主会话内的原生subagent，或者其他适配器；当前模板的实际实现覆盖**持久Desktop会话、明确CLI事件格式候选**，不是对原生subagent/其他产品能力的实证。

在 Codex 默认使用一个原协调者会话，各执行角色实际登记同一项目工作目录下已存在的唯一官方native thread/host。`project.runtime_binding.selected`及私有登记中 `adapter` 选择 `codex-desktop`，`roles` 的每个真实岗位登记 `{"thread_id":"<实际thread UUID>","host_id":"<实际host>"}`。此记录只是导航/核验，不授予权限；控制器检查协调者 `CODEX_THREAD_ID` 必须是实际登记者。若官方会话工具确有权限不足，必须取得真实用户授权，不能自行授予。普通明确业务请求依其范围生成并冻结本次计划，不要求用户重复指定角色顺序。探索或不明确范围不执行。用同项目运行的原00/协调者自然理解用户需求并保存实际 request，不假定其他聊天看过本项目历史。

## 每次真实任务：自然语言 → 本次动态计划 → 可核验原生接力

角色/能力长期稳定，专业 Spec 及安全、审批、证据约束保持版本化；真实 Workflow 不是固定语言、固定流程或某个历史会话。用户只需向原协调者自然说明需求及必要边界。如果流程明确，由协调者按真实要求形成单选 `DIRECT` 方案，不额外要求确认顺序；若关键流程/方案仍待用户选择，则给简短可选方案并采用 `CHOICE_REQUIRED`，没有真实选项回复原件及核验不得启动。协调者负责理解自然语言，编译器只做确定性校验，不代替用户语义决策，不调用第二个模型调度器。

- `workbench-capability-registry/1`：真实能力声明允许角色、输出模式、必需/可选输入证据类型、可否外部引用、输出类型、gate、必经祖先 gate 及验证证明与产物同标的关系。单次计划可复用同一能力多次，但必须采用不同实例ID和不同逻辑产物ID，写入分离；专业必需数据依赖不可移除。
- `workbench-dynamic-proposal/1`：本项目真实原需、job/revision、实际 `owner_request_ref`（项目内私有原件相对路径/SHA/bytes；不保存密钥或其他群内容）、自然语言 requirement、实际运行端、明确选用且获准的外部输入引用；候选 options 各有id/标题/概要/目标及 instances。每实例指定 capability、role、具体 goal、explicit requires、typed inputs、typed outputs（独立逻辑 artifact_id、相对输出路、kind）及 output_mode。输入端口指向明确的前置实例+输出端口，或仅在规则允许时指向外部输入ID。任意可选排序仍须符合真实依赖DAG、同件验收、唯一写域及能力角色允许范围。
- `workbench-plan-selection/1`：仅用于实际需要用户选择时，记录同一 project/job/revision 的选定 option_id 及独立真实 owner_response_ref。机器只核文件与结构，不认证人类自由文本的语义或凭文件字节授予正式许可；由原协调者根据本人真实直接回复归一化。多个方案且未明确选择时必须HOLD；不能擅自挑默认。
- `.local/dynamic-plans/<job>/<revision>/`：原候选集合、选择、业务原件引用、能力/Spec/编译器哈希、冻结 `workflow-projection.json`、`controller-request.json`、`plan-evidence.json`。不进Git、不展示给用户大段机器JSON。每次接件再次核同版选择与投影，角色只获取本节点明确目标和直接证据文件，不自动加载无关前序历史。

```sh
python3 -I -B controller.py plan-options --proposal .local/current-proposal.json
# 已明确的 DIRECT 方案：
python3 -I -B controller.py plan-compile --proposal .local/current-proposal.json
# CHOICE_REQUIRED：实际收到本人选项之后才带真实选择记录：
python3 -I -B controller.py plan-compile --proposal .local/current-proposal.json --selection .local/actual-selection.json
# 使用上一条实际返回的 controller_request 路径，不手写固定任务图：
python3 -I -B controller.py init --request .local/dynamic-plans/job/revision/controller-request.json
```

中途本人改变尚未执行的顺序时，新 proposal 使用新 revision 和 `supersedes:{revision,reason,change_ref}`（独立实际变更来源，原范围不能暗中改写），校验旧run真实完成收据、已完成节点全部保留、权限和必要依赖不变；未知接单/效果先核对，不能重投。

```sh
python3 -I -B controller.py plan-replan --run /absolute/workbench/runs/job/old-revision --proposal .local/revised-proposal.json
```

当前通用候选真实实现：对无未知效果的前序保留原收据/产物SHA，冻结更新后的未执行顺序，并原子封锁旧运行继续派工。跨修订继承真实已完成操作的统一事务续接尚未实现，明确返回 `HOLD_REPLAN_ACTIVATION_NOT_IMPLEMENTED`，新 revision 不允许 init，旧run也不能 prepare；保留证据等待后续适配，不把重规划候选冒充已接力。真实业务中不要通过手删标记或重开单绕过。对话不是数据库、模型不得补写审批。

## 原控制器执行本次冻结计划（协调者底层操作，不要求用户手敲命令）
`controller-request.json` 是编译器生成的 `workbench-request/1` 同版范围文件（真实任务须含 `dynamic_plan_ref`），字段：`project_id/job_id/revision/owner_request_ref/requirement/targets/allowed_nodes/output_scope/runtime_adapter/input_refs`。`targets` 是真实业务目标对应节点；`allowed_nodes` 是实际授权的可能节点范围；`output_scope` 对目标的真实依赖闭包列出每节点确切相对输出路径，`input_refs` 是逐项明确授权的项目内 `{path,sha256,bytes}`（外部源由授权资产索引核实后依实际许可接入）。`supersedes:{revision,reason}` 仅在明确新修订且原运行实际完成/无未知效果时使用。机器不能自行代写用户许可，范围外动作仍需实际确认。

```sh
python3 -I -B controller.py --help
python3 -I -B controller.py init --request .local/dynamic-plans/job/revision/controller-request.json
python3 -I -B controller.py status --run /absolute/workbench/runs/job/revision
python3 -I -B controller.py prepare --run /absolute/workbench/runs/job/revision
python3 -I -B controller.py admit --run /absolute/workbench/runs/job/revision --evidence .local/actual-admission.json
python3 -I -B controller.py complete --run /absolute/workbench/runs/job/revision --evidence .local/actual-completion.json
python3 -I -B controller.py verify --run /absolute/workbench/runs/job/revision
```
`init` 编译指定目标的**真依赖闭包**，缺前置授权就停；`status` 只依据真实验证完的前置回执选下一就绪节点（可同时就绪时按本次冻结实例声明顺序确定），不根据聊天猜顺序。`prepare` 原子保留稳定operation ID、任务包、原始提示、上游事件和输出范围；外部动作仍未发生。协调者只发起一次，立即保存实际admission，等待真实事件；未知效果不能再发，需核原效果。`complete` 对同一原生/离线真实终态、原文及输出文件哈希核验，原子写入不可变完成事件，机器内部结果保留本地。准确重复提交无新事件，冲突停止；真正返工明确新版本并保留原件。

该基础控制器只提供本机候选链和产物/真实终态证据。能力目录示范中的verifier是技术核验岗位（非独立审核），机器验文件真实性不自动认定专业质量。`domain_quality_accepted:false` 与 `formal_independent_acceptance:false` 明确留在通用回执。实际项目需要的领域测试门须正式扩展验证器、记录实际测试，不拿示范manifest当质量通过。`independent_review` 或 `external_release` 节点默认HOLD，需独立身份/真实验收/用户实际新授权及独立对应适配器，通用本地候选不自签、不外发。

## 运行端与真实证据接口
**Codex Desktop（优先）**：只使用实际可用官方native会话工具。原协调者按 `prepare` 返回的短提示唤起登记角色一次（需真实工具权限），官方接单原样保存：`{"adapter":"codex-desktop","operation_id":"<prepared ID>","native":<actual native send response>}` 给 `admit`。真实等待该admitted turn完成，官方读取完整同一turn两次（必要时补实际item页；命令预览要足以核准确实际调用），保存 `{"adapter":"codex-desktop","operation_id":"<same ID>","readback":<actual response>,"confirmation":<actual response>}` 给`complete`。`text-return`角色只运行短提示给的实际 `role-inspect --packet <real packet>`，此命令只读项目明确锁定的Spec/角色SOP/输入，返回命名Markdown完整正文和结束标记；不需要角色写权限。协调者核实际完成回合、准确只读命令、两份真实原答一致，再将原作者完整正文保存为真实工作文件及回执。若输入/结果实际工具读取不完整，先用官方可用完整读取能力与实际授权文件对账；不截断、不重跑、不隐式读取历史。当前模板未证明任意官方分片/本地文件写权限。

原协调者处理自己负责的节点（如 intake/local delivery）不能重新调用本身，须真实本地执行，只保存本机证据：admission `{"adapter":"coordinator-local","operation_id":"<same>","execution_ref":"<current actual coordinator context reference>"}`；完成证据 `{"adapter":"coordinator-local","operation_id":"<same>","execution_ref":"<same>","status":"completed","artifacts":[<actual project relative file refs>]}`。这不伪装为另一个native模型回合。实际获准角色写文件时，节点可配置`scoped-file`，由角色在当前隔离staging实际写入、传回实际文件manifest；`complete`须核同版实际native回执加 `artifacts`，不自动建立或证明文件权限/专业工具安全，需要项目实际native sandbox及领域验证独立成立。对不可回滚的外部动作，此本地候选接口不授权。

**Codex CLI（另选候选）**：只有用户明确切换当前任务运行端，实际配置`codex-cli`及每角色`{"actor":"<registered actual actor>","session_id":"<known actual session UUID or null for explicit new session>"}`。由实际有权限的协调者按照本机 `codex exec --help` 启动所选 `codex exec --json` 且保留真实JSONL、退出码；不要通过危险参数绕过原批准或沙箱。`admit`保存实际`thread.started`事件：`{"adapter":"codex-cli","operation_id":"<same>","thread_started":<actual event>}`，`complete`保存`{"adapter":"codex-cli","operation_id":"<same>","exit_code":<actual>,"events":[<actual full JSONL event objects>]}`，同一明确session实际完成和单一最终输出；实际CLI若未暴露turn ID，回执保留null，不伪造Desktop ID。此格式在模板只有合成验证，**未实际调用CLI模型，不能宣称已验证本机CLI权限和事件格式**。不自动从Desktop改CLI。

**其他适配器（扩展接口，未激活）**：Orca、PyAgent、其他native harness、明确选择的native subagents均可在同一`verify_admission`、`verify_adapter_completion`接口实现实际能力验证，提供稳定真实运行身份/完成回执/输出manifest和未知效果对账，并先通过独立测试。没有已实现且实际确认的 adapter 时明确HOLD，不用模型猜测调度或默默换端。此模板不包含其他provider的实际启动实现。

## 离线自检
```sh
python3 -I -B qa/test_dynamic_plan.py
python3 -I -B qa/test_offline.py
```
QA自动复制干净模板到临时目录、显式选offline-test、完整执行实际本地文件生产与确定性事件链、自动删除fixture；不会调用模型、外部服务、发送原生消息或创建真实工作单。此结果只证明工程控制逻辑和本地复刻入口，不能证明Codex原生工具权限、独立审核能力、兼容适配器或任何实际业务质量。真实运行首次仍需按实际工具、真实会话身份与本项目权限做独立有限验证。

## 资产索引（可移植，无需另一个服务）

`tools/asset_index.py` 为标准库命令行工具。业务协调者在实际产物或输入版本冻结后，按明确受权的文件清单构建、验证索引，只有元数据适合 Git。该工具不扫描全机、不移动文件、不代替许可/真实验收。

请求字段：`project_id`、`requirement_id`、`index_revision`、`roots`（逻辑根ID与定位提示），`assets`（每项 `asset_id`、`asset_version`、`root_id`、`relative_path`、`kind`、`workflow_node`、`source`、`status`，已有确切指纹可另提供 `sha256`）。运行时 `--root root_id=/实际授权目录` 指向真实位置；根路径不必写入公共索引。生成结果追加真实 `bytes` 和 `sha256`，内容不变则迁移目录后仍核验成功，错指纹、路径越界、符号链接或重复身份均拒绝。实际审批状态由本项目真实来源决定，工具不自行标为通过。

操作（由协调者按真实输入生成文件、先核同版结果），例如：

```sh
python3 -B tools/asset_index.py build .local/asset-request.json --root media=/实际授权目录 > .local/asset-index.candidate.json
python3 -B tools/asset_index.py verify .local/asset-index.candidate.json --root media=/实际授权目录
python3 -B -m unittest discover -s tools -p test_asset_index.py
```

路径与根ID按当前工程实际文件替换；创建正式索引时将已验证的元数据另存到业务任务的资产索引位置，保留此前版本，不自动覆盖/扫描/提交用户私人工作树。实际工作台按明确授权将轻量版本索引与相应Spec变更提交本地Git；不自动推送。默认空索引不证明有真实资产。

## 4.3.1 成果留存与 Git 元数据索引
当前新项目采用 specs/成果留存与Git索引规范.md 与 assets/records/README.md。原资产索引工具、动态计划、控制器不变。已有的实际00协调者在明确需求、有价值成果/阶段回执及最终交付冻结时，保存原始成果在授权本机目录，按真实同版清单调用已有 build/verify 只生成轻量元数据索引。Git只提交非敏感索引与轻量规范；原始私有会话、受保护原件、媒体与凭据不提交，不默认远端推送。新版本独立保留；相同快照幂等。原 assets/index.json 空占位不改写。没有附带真实业务资料、额外运行服务、审批或调度。
