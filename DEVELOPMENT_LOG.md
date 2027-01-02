# 开发日志

> 记录规则：每次推进在本文件用中文记录推进详情、当前进度、是否成功、失败原因与修复、后续安排；最新条目在文末。

## 索引

| 范围 | 位置 |
|---|---|
| 2026-12-31 ～ 2027-01-01（归档） | [`docs/archive/DEVELOPMENT_LOG_2026-12-31_2027-01-01.md`](docs/archive/DEVELOPMENT_LOG_2026-12-31_2027-01-01.md) |
| 2027-01-02 起（当前） | 本文件 |
| 分支清理清单（2027-01-02） | [`docs/archive/BRANCH_CLEANUP_20270102.md`](docs/archive/BRANCH_CLEANUP_20270102.md) |

归档规则：跨月（或单文件过长）时把旧条目原文移入 `docs/archive/DEVELOPMENT_LOG_<起>_<止>.md`，不改写内容，并同步更新上表索引；根目录只保留当前周期条目。

## 2027-01-02：安全修复 stage_raw 任意删目录（Claude 审查线索核实属实）
- 漏洞：`tools/stage_raw.py` 清单 build_id 路径穿越可任意删目录，rollback 同样属实。
- 修复：safe_rmtree（expected_parent 约束）、单组件校验 validate_safe_component、符号链接拒绝；generate_egern_rules/internal_snapshot 同步改用 safe_rmtree。
- 回归：tests/test_safe_deletion.py 11 例；stage4 66 例、stage3 60 例全过。
- 公开导出仍关闭，sing review 隔离不变。

## 2027-01-02：iOS 适配内部推进（Surge/Loon 先行，Shadowrocket/Quantumult X research）

### 推进详情
- 前置：远端 main `b70f160`（PR #8 安全修复合并）为基线，经 GitHub 连接器逐文件取得新鲜工作副本（34 文件 blob SHA 逐一核对），不用陈旧克隆；底线不变：公开导出关闭、sing review 隔离（只消费 approved 基础 snapshot，合并 snapshot 负例拒绝）、明细不入公开树、能力矩阵+unsupported 勾稽不静默删除、每客户端先详细检阅最新官方文档。
- 官方文档复核（2027-01-02，版本/链接见 docs/IOS_ADAPTER_DEEPENING.md）：Surge iOS 6.1.1/Mac 6.13.1 官方手册（RULE-SET/DOMAIN-SET 文件形态、注释、无效行跳过、引用行 no-resolve/extended-matching/update-interval 全集语义、同文件不可兼作 RULE-SET 与 DOMAIN-SET、域名语义、无 DOMAIN-REGEX）；Loon 3.5.5 官方文档（优先级本地>插件>订阅、域名>IP、规则订阅官方示例 `<url>,PROXY`、规则类型表）；Shadowrocket 2.2.94 仍无官方公开规则语法文档；Quantumult X 1.9.1 官方样本口径不变。第三方/仿冒风险站点不作依据。
- Surge 落地：新增 DOMAIN-SET 派生产物 `surge-domain-set/geosite/<label>[@attrs].txt`（裸行=domain 精确、前导点行=domain_suffix 本身+子域，路径与 RULE-SET 严格分离）；keyword/regex/IP/ASN 不入派生集，逐 namespace composition/lossy 计数 + `derived_scope=surge-domain-set` derived-lossy 条目登记，能力矩阵新增 `surge-domain-set` 行（domain/domain_suffix research-native，其余 derived-lossy），product-manifest 以 derived_capability_matrices 携带；派生值不重复计入 rendered records，主勾稽不变。`extended-matching` 永不生成（集内一行带标记即全集扩大 SNI/Host 匹配面），模板仅注释说明。
- 行形态 fail-closed 校验（四 .list 客户端共用 `validate_list_value`）：官方「无效行跳过」不得成静默丢数据通道；值非空、无空白/逗号/控制字符、domain/suffix 无前导/尾随点、CIDR canonical 且地址族一致、ASN 裸十进制，渲染行禁 FINAL/pre-matching/extended-matching，不合格构建失败。
- Loon 修正：引用模板改为官方示例 `<url>,<policy>`；阶段 4 模板 `policy=/tag=/enabled=` 官方订阅页未证实，已移除并标注 research 假设，真机核实前不作推荐、不渲染；优先级语义（订阅最低、域名>IP）文档化。渲染形态与 research 状态不变，domain_regex 继续 unsupported-report。
- Shadowrocket/Quantumult X 维持 research：前者 IP-ASN 官方未证实不渲染 unsupported-report；后者占位 policy+force-policy、无 no-resolve 语义差登记不变；边界在 docs/IOS_ADAPTER_DEEPENING.md 明示。独立对账 `reconcile_internal_products.py` 新增 Surge DOMAIN-SET 集合等式复算（derived_values_checked）。

### 当前进度（全量内部产物，build_id 20270101-4e4359531611fc91，不公开）
- 输入 1,823,899 记录；excluded asn-origin-prefix 528,156、country-metadata 491；逐客户端 输入=渲染+unsupported+excluded 精确成立，主产物与阶段 4 逐数一致：Surge/QX/Loon 各 2,567 文件/1,306,234 值、渲染 1,294,874、unsupported regex 378；Shadowrocket 2,565/1,081,573、渲染 1,070,213、unsupported 225,039。
- Surge DOMAIN-SET 派生 2,066 文件/133,067 值（合计 4,633 文件/1,439,301 值）；derived-lossy 登记记录 1,173,545。独立复算主产物各核 1,306,234/1,081,573 值、派生集另核 133,067 值精确相等；Surge 确定性双跑逐文件一致；extended-matching 全量零命中。

### 是否成功、失败与修复
- 本次推进成功（见全量对账）；无静默删除，官方未证实参数不渲染。
- 失败与修复：① 新增派生 regex 条目与主 unsupported 同 matcher 名，旧测试计数双计，改为按 derived_scope 区分（勾稽口径本身正确，accounting 不变）。② 全量产物首跑写 /tmp（512MiB tmpfs）中途 Operation not permitted，改写工作区内部目录后四客户端全量成功；产物不入仓、不公开。

### 测试结果
- 本地：`python -m unittest discover -s tests` 69 tests OK（原 66 + 新增 3：DOMAIN-SET 派生语义/计数/路径分离/extended-matching 永不生成、行形态校验负例与毒化 IR 构建失败、派生集对账），Python 3.12.3。
- 全量生成/独立复算/确定性双跑：见上，零 unexplained 偏差。iOS 无桌面内核，未真机不标 tested。
- CI：本 PR 含 tools/tests/docs 变更，以 PR checks 为准；提交 SHA 以 PR head 为准，合并后下一次记录回填核对。未完成 CI 前不宣称 CI 通过。

### 后续安排
1. 真机抽查（用户配合）：Surge DOMAIN-SET 导入与 RULE-SET 共存、Loon 引用/订阅行形态与优先级、QX force-policy、Shadowrocket IP-ASN 拒/忽略、注释头与文件名 URL 编码；完成前四客户端 research。
2. 公开导出、Raw 承载、asn/geoip 决策仍待用户单独批准；Snapshot CI Workflows 403 未解决。

## 2027-01-02 asn-origin 按需生成设计 + geoip.dat 可行性深化 + 决策简报摘要

### 推进详情
- 新增 docs/ASN_ORIGIN_ON_DEMAND_AND_GEOIP_FEASIBILITY.md（设计稿，未实施）：asn-origin-prefix 按需生成内部工具设计（显式 ASN 清单+硬上限、snapshot 绑定与 public_export=false 校验、四客户端输出契约 Mihomo ipcidr/sing-box ip_cidr/V2Ray/Xray ip JSON 片段、asn-origin/as<ASN> 自明命名、sidecar 溯源、勾稽与确定性、内部 only 门禁）；geoip.dat 可行性深化（注册冒充地理位置明确不做不变、已有显式 CIDR 替代足够、改名 ext 文件探针设计与未知点表、真地理定位立项条件）。
- 官方文档 2027-01-02 复检：Mihomo v1.19.36（IP-ASN/GEOIP 国家代码/geodata-mode dat-mmdb 切换/ipcidr behavior）、sing-box v1.14.13（GeoIP 1.12 已移除、rule-set ip_cidr 替代、无 ASN matcher）、V2Ray v5.57.2（geoip 两字母代码/ext 与 ext-ip/!tag 负选）、Xray v26.12.31（geoip 代码或类别名、仅 ext: 形式、ext 负选未记载须探针）；版本/链接/日期见设计文档 §1。
- pending 45（P2 TLD 集 6/P3 扩大 11+大规模 26/P4 2）与 Source 存储五项已整理为一页中文决策简报（每项选项/推荐/影响），存内部存储，公开树只记本摘要；推荐要点：P2 TLD 集与 P4 永久分开、P3 扩大逐项审查、P3 大规模保持 pending；存储采纳分层+公开 Release（限 approved）+私有存储暂缓+manifest storage 字段先行+Git 只停新增不改写。待用户决策，批准前不执行。

### 当前进度 / 是否成功
- 设计与简报完成；未开启生成、未改 excluded 登记与能力矩阵、未生成 geoip.dat、公开导出关闭、sing review 隔离。无失败。

### 测试结果
- 本 PR 仅文档变更（设计文档+本记录），未改代码；本地测试以仓库既有套件为准（69 tests，代码未变）。CI 以 PR checks 为准，不预先宣称通过。

### 后续安排
1. 待用户决策：按需生成是否实施（上限参数）、ext 改名探针是否授权、pending 45 与存储五项。
2. 决策前现状不变；实施走独立 PR+固定版本真实解析。

## 2027-01-02：三仓库文档治理（Rules）

### 推进详情
- 回填：iOS 适配深化 PR #9 已合并（合并提交 1a0a1ec，CI validate Run 53166409188 success，本地 69 tests）；远端 main 现为 1a0a1ec，本次以远端 main 新鲜内容为基线。
- README 新增「当前状态（2027-01-02，单一事实源）」：上游 active 1,987、pending 45、内部合并 snapshot 190,553、阶段 3/4 九客户端内部适配、MIT LICENSE 范围；修正 P0/P1 未完成、2,032 待审、40 tests 等过期表述。
- DEVELOPMENT_PLAN 追加 2027-01-02 当前状态节；docs/CLIENT_COMPATIBILITY.md、docs/DISTRIBUTION.md 补当前状态（Raw 仅模板、公开导出关闭）；新增 tests/test_docs_governance.py 守卫并触发 CI validate。

### 当前进度
- 三仓库 README/状态文档已与实测一致：active 1,987、pending 45、内部合并 snapshot 190,553、阶段 3/4 内部适配完成、根目录 MIT LICENSE（仅自有代码/文档）。
- 公开导出保持关闭，sing review 隔离，公开树只摘要；本次未改任何数据、批准状态与公开门禁。

### 是否成功、失败与修复
- 本次推进成功（文档与守卫测试）。无失败；GEBSITE 报告旧文件因 workflow 引用与 Workflows 403 暂保留，已如实记录，不冒充已删除。

### 测试结果
- 本地新增文档治理守卫测试 2 项 OK（README 当前状态真值、MIT LICENSE 范围）；全量套件以本 PR CI checks 为准，无 check runs 时不宣称 CI 通过。提交 SHA 以 PR head 为准，合并后下一次记录回填。

### 后续安排
1. pending 45 决策、Snapshot CI Workflows 403、真机抽查、存储决策等遗留不变，待用户决策/配合。
2. 公开导出仍须单独批准；真值变更时同步 README 当前状态段与守卫测试。

## 2027-01-02：GitHub Actions workflow 钉版（Rules）

### 推进详情
- 基线：远端 main `2d344f7b0a29be85a777bb1998e625e8516a881a`（复核一致），分支 `muse/workflow-pin-sha-20270102`。逐文件检阅 `.github/workflows`（共 1 个文件 `validate-attribution.yml`），只改 `uses:` 行，共钉版 2 处：
  - `actions/checkout@v4` → `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`
  - `actions/setup-python@v5` → `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0`
- 其余映射（setup-go v7.1.0 `d8cbb8045d7f43706b9177cceb36c1f91a6644d5`、upload-artifact v7.0.2 `cf430e030ddbb5b0abf93d22962f4752f3646cd9`、download-artifact v8.0.2 `9000827ccba6bdab643e8b6fd33ac0654aef8333`）在本仓库 workflow 中无使用处，未引入。
- 目的：将浮动版本标签固定为完整 commit SHA，降低上游标签被移动/供应链风险；未改触发条件、权限、步骤逻辑与产物。

### 当前进度 / 是否成功
- 钉版与本记录随同一 PR 提交（PR 号、CI run、合并 SHA 待合并后回填核对，不预先宣称 CI 通过）。
- 公开导出保持关闭，sing review 隔离不变；未改数据、批准状态与公开门禁。

### 测试结果
- 本地核对：替换恰 2 处，diff 仅 `uses:` 行。
- CI：以本 PR checks 为准（workflow 路径触发 validate）。

### 后续安排
1. PR CI success 后合并，并回填 PR 号 / CI run / 合并 SHA。
2. 后续 Actions 升级时同步更新 SHA 与版本注释，并走 PR CI。

### 回填（2027-01-02，workflow 钉版合并核对）
- PR #13（https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/pull/13）已合并，合并提交 `53d49ad28576a6372f8612430f326a5ae62713e4`，main 已核对为该 SHA；钉版共 2 处（checkout v7.0.1、setup-python v7.1.0，完整 SHA 见上节）。
- PR CI：Validate attribution outputs Run 53190401099（https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/actions/runs/53190401099），head `d0a7c8f5d60072c199cdaeaf4ae7c3c187e88561`，completed / success。
- 本回填为合并后文档小 PR（分支 `muse/workflow-pin-log-20270102`，仅 DEVELOPMENT_LOG.md）：该路径不在 workflow 触发 paths 内，预计无 CI check，如实记录、不宣称 CI 通过；其合并 SHA 以 PR 页面为准。
- 公开导出保持关闭，sing review 隔离不变。

## 2027-01-02：asn-origin 按需生成工具内部实施

### 推进详情
- 按 docs/ASN_ORIGIN_ON_DEMAND_AND_GEOIP_FEASIBILITY.md §2 设计实施内部工具 tools/generate_asn_origin_on_demand.py，新增 docs/ASN_ORIGIN_ON_DEMAND.md 并同步设计文档状态与 README。底线不变：public_export=false、sing review 隔离、注册国家不冒充地理位置、内部 only；不改 excluded_from_client 登记与能力矩阵、不生成 geoip.dat、不进 Raw 分发。
- 输入契约：ASN 清单显式给出（--asn 可重复和/或 --asn-file 每行一个十进制 ASN），去重排序；空清单、非数字、AS 前缀、负数、前导零、超 4294967295 一律 fail-closed。私有/保留/文档段 ASN 不静默过滤，sidecar 以 classification 显式标注。客户端显式枚举 mihomo/sing-box/v2ray/xray，无默认全客户端，未知/重复拒绝。
- 硬上限采纳设计建议初值：单次 ASN ≤ 256、前缀 ≤ 100,000；--max-asns/--max-prefixes 只能调低不能调高，超限拒绝并提示分批，防误用为全量导出。
- snapshot 绑定校验：只接受 internal-production 且 public_export=false、publication_target=internal 的 manifest（merged/review 快照拒绝），来源 allowlist 与许可证门禁复用 internal_snapshot 共享层；全部 data_files SHA256/大小/记录数校验、source_file_id 引用完整性、逐记录内部门禁、asn-origin-prefix 只接受 geoip.ipverse.as-ip-blocks、excluded 声明计数核对；校验失败不回退其他 snapshot。
- 四客户端输出契约：统一 asn-origin/as<ASN> 自明命名（禁 geoip 字样与国家代码命名），Mihomo ipcidr payload YAML（文件头 internal-only 与语义声明）、sing-box source rule-set v1 ip_cidr、V2Ray/Xray {"ip":[...]} 路由片段；IPv4/IPv6 按地址族分组排序，不做 CIDR 聚合。可选 .mrs/.srs 二进制派生本版不生成，sidecar 如实记录；文本/JSON 形态与阶段 3/4 已真实解析验证的同形态一致，本版未新增固定版本二进制实测，不冒充已实测。
- --merge 合并单文件须文件名列明全部 ASN（过长用清单 SHA256 标识），跨 ASN 重叠去重并在 sidecar 计数；snapshot 中不存在的 ASN 默认拒绝，--allow-empty 才生成空集；同 ASN 重复前缀记录拒绝而非静默去重，保证逐 ASN 生成数与 snapshot 记录数精确相等。
- sidecar 溯源（asn-origin-manifest.json）：build_id、snapshot 生成时间、manifest SHA256、ASN 清单与清单 SHA256、逐 ASN 分类/计数、逐文件前缀计数与 SHA256、引用提示、生效上限与硬上限、工具版本、来源与许可证（ipverse as-ip-blocks CC0-1.0）、语义声明「ASN-origin 前缀集，非地理位置、非注册国家」。不含墙钟时间以保证确定性双跑逐字节一致。
- unsupported 勾稽：input = rendered + unselected asn-origin-prefix + non-asn-origin 精确成立才生成；unsupported-report.json 逐语义登记未选中与范围外记录，sing-box/V2Ray/Xray 无 ASN matcher 以 derived_scope 信息条目登记不双计。输出位于 internal/asn-origin-on-demand/<client>/，与 Raw staging 消费的 internal/<client>/ 分离；拒绝 dist/public/raw/raw-staging/staging 路径、git 工作树、snapshot 树与符号链接；失败不覆盖既有产物（内存完成校验渲染后原子 rename）。

### 当前进度 / 是否成功
- 工具、测试与文档完成；公开导出关闭、sing review 隔离、excluded 登记与能力矩阵不变。无静默删除、无聚合压缩、无 geoip 命名产物。

### 测试结果
- 新增 tests/test_generate_asn_origin_on_demand.py 13 项：四客户端输出契约、sidecar 溯源与勾稽、merge 命名与重叠计数、确定性双跑、私有 ASN 标注、CLI 冒烟；负例含空清单/非法 ASN、超 ASN 与前缀硬上限及试图调高上限、未授权 snapshot（public_export=true、publication_target=public、merged/review 快照、sing review 来源、data_file 哈希篡改）、未知 ASN 拒绝与 --allow-empty、客户端未选/未知/重复、公开与 Raw 与 git 工作树输出路径拒绝、失败保留既有产物、重复前缀记录拒绝。
- 本地全量：python3 -m unittest discover -s tests 共 84 tests OK（Python 3.12.3）。CI 以本 PR checks 为准，未完成前不宣称通过；PR 号、合并 SHA 待合并后回填核对。

### 后续安排
1. 如需 .mrs/.srs 派生或固定版本二进制真实解析（Mihomo -t、sing-box check/compile、V2Ray/Xray 配置测试），另行安排并记录证据；在此之前不标 tested。
2. geoip.dat 维持不生成，ext 改名探针仍待单独授权；公开导出与 Raw 分发仍关闭。

## 2027-01-02：Workflow failure 治理（Rules）

### 推进详情
- 背景：Source 合并 push 出现 collect-sing（Run 53190638918）、verify-ipverse（Run 53190638944）等 failure；Database 合并 push 6 个一次性历史审计 workflow failure。日志定性为：钉版合并同时改动全部 workflow 文件，paths 触发全部一次性/回推 workflow 并发回推 main，引发 non-fast-forward 拒绝、rebase 时 DEVELOPMENT_LOG.md/DEVELOPMENT_PLAN.md 追加冲突、ref lock 竞态，以及一次性证据不可变守卫（拒绝覆盖既有证据）被重跑触发。Rules 本仓无回推 workflow，历史运行以 success 为主（最新 main Run 53190655401 success），无同类 failure。
- 本仓治理：为唯一 workflow `validate-attribution.yml` 增加 concurrency 组 `validate-attribution-${{ github.ref }}`（cancel-in-progress: false，queue: max），同 ref 串行排队、pending 不互相取消；同时实测 `queue: max` 语法在 GitHub Actions 的接受情况，为 Source/Database 回推串行化提供依据。
- 底线不变：public_export=false，sing review 隔离，公开树只摘要；未改数据、批准状态与公开门禁。

### 当前进度
- 治理随本 PR 提交，PR 号、CI run 与合并 SHA 于合并后核对回填（或于三仓治理汇总中记录），不预先宣称 CI 通过。

### 是否成功、失败与修复
- 本地 diff 核对：仅新增 concurrency 块与本记录。CI 以本 PR checks 为准；若 `queue: max` 不被接受导致 workflow 无效，将移除该行并改用默认 queue 语义后重新验证。

### 测试结果
- 以本 PR 的 Validate attribution outputs check 为准。

### 后续安排
1. Source/Database 按同一治理原则处理：一次性 workflow 归档为仅 workflow_dispatch、回推 workflow 共享串行 concurrency 组并加 rebase/push 重试、文档追加冲突用 union merge。
2. 公开导出仍须单独批准，未开启。

### 回填（2027-01-02，治理合并核对）
- 治理 PR #16 已合并，合并提交 `dbebdc6a235715e5f3e3de274c9e820c7396610c`，head `3f129f9f0b87100fb65aa08191a29bda1e173af3`。
- PR CI：Validate attribution outputs Run 53194323871 success（实证 `queue: max` concurrency 语法被 GitHub Actions 接受，Source/Database 已据此采用）；合并 push main Run 53194368316 success。
- Source/Database 治理亦已合并验证（Source PR #13、Database PR #24，详见各仓 DEVELOPMENT_LOG）。public_export=false、sing review 隔离不变。

## 2027-01-02：全量分发发布通道实施（dist 分支 + tag + Release）

### 推进详情
- 用户批准 layout v2 + 5 修正并授权首次发布：dist 独立分支 orphan 单提交 force-push、tag `rules-YYYYMMDD` 保留不覆盖；attribute 文件名 `-at-`（`google@cn` -> `google-at-cn`）、`geolocation-!cn` 别名 `geolocation-not-cn`；catalog 拆分 geosite/rir-country/asn 并注明非订阅；每客户端 README 快速使用/常用表/汇总 + RULESETS.md 全量表。首批范围 MIT/CC0（v2fly + ipverse）；sing review、pending 明细不进分发树；Shadowrocket/Quantumult X 不分发；network-registration-country 与 asn-origin 不分发；Surge 本次无 DOMAIN-SET（surge/README.md 注明，渲染器新产出的 surge-domain-set 派生文件在 build_dist 明确排除并计入 excluded 勾稽）。
- 通道选择：本地 dist 构建与门禁已完成（19,140 文件 / 98,216,118 字节，77 项门禁全过）；Git Data API 需 4,378 次二进制 blob 上传、撞次级限流（约 500/小时）不可行，改走 GitHub Actions 在 CI 内构建并 git push dist 分支。
- 新增 `tools/build_dist.py`：本地 build_dist.py + gate_dist.py 参数化移植（--internal-dir/--snapshot-manifest/--output-dir/--rules-commit/--updated/--tag，--gate-only 可单独验树）。保持本地映射/命名/catalog/manifest/README/门禁口径；未知格式/命名空间 fail-closed（渲染器漂移不静默增减分发文件）；public_export 门禁只允许 MIT/CC0 白名单来源（snapshot 仍 public_export=false/internal，分发范围在此逐来源断言，review/pending 来源构建前拒绝）。本地以 stage4 internal 产物复跑：计数与本地构建完全一致（mihomo 6,922 / sing-box 4,624 / egern 2,936 / surge 2,313 / loon 2,313 / v2ray 1 / xray 1 规则文件；catalog geosite 2,074、rir-country 238、asn 1），且 dist 树与本地门禁通过的 dist 逐字节一致；门禁 72 项全过（本地 77 项中的 reconcile-full 外部勾稽合并为 product-manifest 内部勾稽）。
- 新增 `.github/workflows/publish-dist.yml`：workflow_dispatch（可选 tag 输入，缺省当日 UTC）+ 周更 schedule（每周一 03:17 UTC；pin 不变时以新日期 tag 重发同一数据）。流程：tag/Release 已存在则构建前失败不覆盖 -> checkout Rules / Database（pin `552bcd232eebe83fabbbe717eb282534c052b1d6`）/ Source（pin `c58065a1aad66ff31fd257b0b6cc54b42589c9d3`，sparse 仅 v2fly+ipverse，sing 数据不进 job）-> 构建 snapshot（stage-1 计数断言）+ 校验 + MIT/CC0 白名单断言 -> 下载钉版 Mihomo v1.19.36 / sing-box v1.14.13 官方 release 资产（archive 与 binary SHA-256 双钉版校验，渲染器版本不符拒绝）-> 渲染 7 客户端 -> build_dist 组装+门禁（失败不发布，dist 保持上一版）-> orphan 单提交 force-push dist 分支 -> tag（不 force）-> Release 上传 geosite.dat×3（mihomo/v2ray/xray 前缀区分）+ manifest.json + sha256sums.txt（GITHUB_TOKEN，contents:write）。actions uses 沿用仓库钉版 SHA（checkout v7.0.1、setup-python v7.1.0）；concurrency 串行不取消。
- main 同步：`dist-manifest.json` 分发摘要（首次发布前为 pending-first-publish + 本地门禁计数预期，发布后回填 dist commit/文件数/manifest 哈希）、README 分发约束与入口（Raw 示例、catalog 非订阅、排除范围）、本记录。新增 `tests/test_build_dist.py` 16 项（白名单负例、排除命名空间/Surge DOMAIN-SET、attribute stem、header 清洗）。

### 当前进度 / 是否成功
- 通道代码、测试与文档随本 PR 提交；PR 号、CI run、合并 SHA 待合并后回填，不预先宣称 CI 通过。
- 合并后 dispatch `publish-dist.yml`（tag `rules-20270102`）执行首次发布，监控至完成；发布后抽样回验 Raw 哈希（>=50，tag ref）并核对 dist 分支文件数/tag/Release 资产，结果回填本日志与 dist-manifest.json。

### 失败与修复
- 本地移植首跑与本地 dist 差 2 字节（v2ray/xray README 类别数千分位、manifest upstream 键序），修正后逐字节一致。
- 渲染器自本地 stage4 产物后新增 Surge DOMAIN-SET 派生（format `surge-domain-set-research`）：若不排除将与 RULE-SET 路径冲突且违反本次无 DOMAIN-SET 的批准范围，已在 build_dist 显式排除并加单元测试。

### 后续安排
1. PR CI success 后合并，dispatch 首次发布并回验；失败则定位修复（新 PR）重跑，门禁失败不发布并汇报。
2. 周更自动运行；Source/Database pin 与客户端钉版升级走 PR 并记录计数变化预期。
3. Shadowrocket/Quantumult X 官方文档+真机证实后按 loon 同构加入；Surge DOMAIN-SET 分发与否另行决策；iOS/Egern 真机抽查仍待做，不标 tested。

### 回填（2027-01-02，首次发布完成核对）
- 通道 PR #18 已合并，合并提交 `d1d2dd4487b058647d2844600dc5c5388850e747`；PR CI Validate attribution outputs Run 53203282124 success，合并 push Run 53203331465 success。修复 PR #19（默认 tag 按 Asia/Hong_Kong 日期，避免 UTC 差一天；仅 workflow 文件、不在 validate 触发路径内，无 CI check，如实记录）合并提交 `faf6ed32bde270a94afb3490f35132d80b4da132`。
- 首次发布 workflow_dispatch Run 53203401353（https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/actions/runs/53203401353）completed / success：snapshot 构建（build_id `20270101-35797df122daaa64`，UTC 日期 + Database pin builder 哈希，与本地 `20270101-4e4359531611fc91` 不同属预期）-> 7 客户端渲染 -> build_dist 门禁全过 -> orphan dist 分支 force-push -> tag -> Release。
- dist commit `e9ee4b77710c2e14ebf3ab7204c91d5c3b03c7c9`，tag `rules-20270102`（annotated tag object `be29c99ee161348cf257c154c2d76c512b06b8f6`，指向 dist commit），Release https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/tag/rules-20270102（2027-01-01T21:46:48Z），资产 mihomo/v2ray/xray-geosite.dat（各 2,594,018 字节）+ manifest.json + sha256sums.txt。
- 规模与计数：19,140 文件 / 98,216,235 字节；各客户端规则文件与值与本地门禁构建完全一致（mihomo 6,922/1,400,846，sing-box 4,624/768,486，egern 2,936/511,125，surge 2,313/510,700，loon 2,313/510,700，v2ray/xray 各 1/122,085），总体积差 +117 字节为 manifest tag/branch 字段与根 README tag 行。manifest.json SHA-256 `527cc395558c95c86ccf0f475f18904bef633c1d541fd51ff45c8e88ff0b31a0`，与 sha256sums.txt 登记一致；main `dist-manifest.json` 已回填实际值。
- 发布后回验：verify_raw.py --ref rules-20270102 抽样 60 文件（seed 20270102，含 catalog/manifest/geosite.dat 与各客户端样本）60 ok / 0 failed；dist 分支 Raw 示例 google.yaml 哈希与 sha256sums 一致。回验中 --from-sha256sums 直拉 2MB sums 文件曾超时，改用同内容本地 sums 文件（manifest 哈希已核对）完成抽样，结论不变。
- 后续：周更 schedule 自动发布（pin 不变时新日期 tag 重发同一数据）；pin/钉版升级走 PR；Shadowrocket/QX、Surge DOMAIN-SET、真机抽查维持既定后续。

## 2027-01-02：Egern 分发文件核查（geolocation-cn / geolocation-not-cn domain-regex-set）

### 推进详情
- 用户指出 dist 分支 `egern/geosite/domain-regex-set/geolocation-cn.yaml`（3 条正则、疑似条目间有空行）可能有错，并补充 `geolocation-not-cn.yaml` 中 awsdns-cn 两条与 cn 重复的问题。逐项核查结论：规则文件本身无错，不改 renderer、不重新分发；核查中发现并修复两处附带问题（见下）。
- 空行：不存在。远端 dist 文件 148 字节、4 行，SHA-256 `455120f8…` 与本地构建及已发布 sha256sums 登记一致，逐字节无空行（空行系网页抓取渲染假象）。全量校验 egern 2,936 个 YAML / 511,125 值（domain-set 421/11,929、domain-suffix-set 1,976/121,138、domain-regex-set 68/425、ip-cidr-set 238/180,602、ip-cidr6-set 232/70,149、asn-set 1/126,882）：全部 YAML 可解析、键名与目录对应（domain_regex_set 等）、值均为字符串、无重复、无空行、文件尾单换行；425 条正则全部可编译（Python re；Egern 引擎官方仅 DNS 页记载 PCRE2，路由/集内未明示，仍 research）。本地构建 egern 规则文件与已发布 sha256sums 逐文件一致（仅 README/RULESETS/unsupported-report 三个元数据文件因构建时间不同）。
- 转义：文件双引号内 `\\.` 经 YAML 解析后为 `\.`，与 canonical matcher_value 及上游 v2fly 原始 `regexp:` 行逐字相等；全量 163 个唯一正则值与 canonical 唯一集精确相等，无双反斜杠残留。
- 计数勾稽：canonical（build_id 20270101-4e4359531611fc91）geolocation-cn = domain 69 + domain_suffix 8,784 + domain_regex 3 = 8,856，与 egern 三个对应 set 文件逐值相等（无 keyword matcher，canonical 全量仅 domain/domain_suffix/domain_regex 三类）；geolocation-!cn = 1,445（记录 1,448，去重 3）+ 24,581 + 158 = 26,184，逐值相等。not-cn 文件 159 行为 158 条正则 + 1 行表头。
- awsdns-cn 重复系上游数据语义，非展开错误：v2fly 固定 commit a54b3198 原始文件核对，`geolocation-cn:137 include:aws-cn`；`geolocation-!cn:275 include:category-companies`（无属性过滤）-> amazon（include:aws）-> aws（首行 include:aws-cn）-> aws-cn 两条 `regexp:…awsdns-cn… @cn`。include 无 `@!cn` 过滤时 @cn 规则照常进入 !cn 集，与上游 geosite.dat 语义一致。cn 与 !cn 交集：domain 23、domain_suffix 62、domain_regex 2（即 awsdns-cn 两条）；!cn 内带 @cn 属性记录 1,130 条。如需改变须改上游或另行决策做属性过滤（会偏离 v2fly 语义），本次不改。
- 附带修复 1（计数）：`tools/build_dist.py` 对每客户端每 label 计数取单文件 max，egern 按 matcher 拆文件被低估（catalog/README/RULESETS 中 geolocation-cn 记 8,784 而非 8,856，rir cn 记 5,516 而非 7,550），且 README 常用表链接指向排序首个文件（3 条的 domain-regex-set）与计数不对应。改为 egern 求和（拆分文件互斥）、其余客户端维持 max（多格式重复），README 常用表 egern 行列出全部拆分文件链接；新增 4 项回归测试（AggregateClientValuesTest）。规则文件内容不变，下次分发（周更 schedule）生效，不为此单独重发/tag，避免全量哈希 churn。
- 附带修复 2（文档证据等级）：`docs/EGERN_FORMAT_SPEC.md` 标题与 §2 称「官方文档核验/官方规则集类型」，与 2027-01-01 官方检阅及 2027-01-02 复查结论矛盾（官方只记载主配置 domain_regex 与 rule_set 引用，未记载 *_set 文件格式）。已改标 research/社区样本格式并写明证据等级，同步修正 §7 过期状态（公开分发已开启首批）。

### 当前进度 / 是否成功
- 核查完成，结论为分发规则文件无错；计数与文档修复随本 PR 提交，PR 号、CI run、合并 SHA 待合并后回填，不预先宣称 CI 通过。
- 本地未运行仓库测试（执行环境限制），回归以 PR CI 为准；新增测试逻辑已用真实计数（69/8,784/3、5,516/2,034）核对预期值。

### 失败与修复
- 无失败。空行与重复正则均证伪为数据/渲染问题，证据如上。

### 后续安排
1. 周更 publish-dist 自动带上计数/README 修复；如用户希望立即生效，可单独 dispatch 新 tag 重发（规则文件哈希不变，仅 catalog/README/RULESETS/manifest 变化）。
2. Egern 真机系统矩阵（*_set 各字段、asn_set AS 前缀、ip-cidr 无 no_resolve 的默认行为、regex 引擎）仍待做，完成前保持 research。
3. cn/!cn 属性过滤与否如需偏离上游语义，另行决策。

## 2027-01-02：CN 条数对账 + 全量逐条核对 + 元数据计数修复与重分发

### 推进详情
- 用户质疑 CN 域名/IP 只有几千条，要求逐层对账找丢失点，并追加要求全部客户端逐条规则与上游对账、不一致清单入报告、修复后重新分发并 Raw 回验。完整报告见 `docs/CN_COUNT_RECONCILIATION_20270102.md`（公开只摘要/计数，逐条明细内部保存）。
- CN 域名：v2fly 固定 commit a54b3198，geolocation-cn 原始 2,476 行/直接规则 1,802/include 160，展开贡献 9,348，去重 8,856（domain 69 + domain_suffix 8,784 + domain_regex 3）；cn 展开 9,396 去重 8,887（多 tld-cn 31 条新后缀）。canonical 与上游展开去重集差集 0；dist mihomo classical/sing-box/egern/v2ray/xray 逐值相等，mihomo domain 派生与 surge/loon 少 3 条 regex（unsupported-report 登记）。属性变体文件为基础集子集。
- CN IP：ipverse country-ip-blocks 固定 commit 69be18f7 aggregated，CN IPv4 5,516 + IPv6 2,034 = 7,550，JSON/txt 逐条相等，进一步 collapse 为 0；canonical 与各客户端 dist 逐值相等。IPv4 覆盖 342,984,960 地址，条数少因前缀大（/10 等大块），非丢失。
- 量级口径：meta-rules-dat/Loyalsoldier 的 cn 约 10.8 万条系合并 felixonmars dnsmasq-china-list（107,611 唯一域名，WTFPL，已在 Source 归档、未纳入 MIT/CC0 首批分发）；同口径 meta geolocation-cn 8,780 为本项目 8,853 的真子集（其后缀包含剪枝少 73）。meta geoip cn 5,407 条（地理位置口径）少于本项目 rir-country 7,550（RIR 注册口径，覆盖更宽），不冒充 geoip。是否新增 china-list 类别待用户决策，不擅自改语义。
- 全量逐条对账（独立复算，不 import 渲染器）：geosite 1,572 类别 + 502 属性变体、rir 238 国、asn 126,882；上游展开 vs canonical 全部相等（125,286 贡献 → 122,085 canonical）；每客户端每类别 rendered + unsupported = canonical（mihomo classical/egern 511,125、sing-box 384,243+126,882、surge/loon 510,700+425、v2ray/xray dat 各 122,085、mihomo domain 派生 133,067+425、ipcidr 250,751），逐值差集 0、无重复；.mrs/.srs 4,616 文件计数与同源文本逐一相等。已发布 dist manifest 每文件 values 与本地构建逐一相等，结论适用于 tag rules-20270102。
- 不一致清单（均为元数据，规则本体零不一致）：① catalog egern client_rule_counts 取 max 非求和，579 条目偏低（修复已在 PR #21 合并，待重分发生效）；② unsupported-report domain_regex 按 canonical 记录计 52 类别/378 条，逐文件口径应为 68 类别/425 条，逐类别无法勾稽；③ 11 条 canonical 记录在基础文件折叠为同值条目（两种属性集），变体与 dat 保留，无语义丢失，如实记录。
- 修复：`tools/build_dist.py` 新增 `regex_unsupported_entries`，按分发文件逐类别派生 surge/loon/mihomo-derived 的 regex unsupported 条目（68/425），报告 note 写明逐类别勾稽口径与 derived_scope 语义；surge/loon README regex 条数同步 425。新增 3 项回归测试。tag 允许同日修订 `rules-YYYYMMDD-rN`（build_dist 与 publish-dist workflow 同步），旧 tag 不覆盖。

### 当前进度 / 是否成功
- 对账完成，结论无真丢失；修复随本 PR 提交，合并后以 tag rules-20270102-r2 重分发并 Raw 回验，PR 号/CI run/合并 SHA/发布 run 待回填，不预先宣称成功。
- 本地已用真实 dist manifest 模拟 records 验证新函数输出 68 类别/425 条（surge/loon/mihomo 一致）；仓库测试以 PR CI 为准。

### 失败与修复
- 对账脚本初版文件名映射未处理 !cn→not-cn 与 IP-CIDR 的 ,no-resolve 后缀，产生假阳性不一致，修正脚本后规则本体零不一致；非数据问题。

### 后续安排
1. 合并后 dispatch publish-dist tag=rules-20270102-r2，Raw 回验 catalog egern cn=8,887、surge unsupported 68/425、CN 规则文件计数不变。
2. china-list 类别（dnsmasq-china-list 合并）与后缀剪枝待用户决策；真地理位置 geoip 维持新数据源立项条件。

## 2027-01-02：三上游 pin 升级后九客户端内部产物重生成（Rules 阶段）

- 上游新真值：Database active 2,005、pending 30（候选 2,035），内部合并 snapshot 185,655 条（build_id `20270101-ad617660e628d81f`，public_export=false、sing license_status=review）；内部生产 snapshot build_id `20270101-ee51cd50a5cb7881`（v2fly canonical 122,094 + ipverse normalized 1,698,102）。
- 按新 base snapshot 重生成九客户端内部产物（Mihomo v1.19.36 / sing-box v1.14.13 钉版工具，格式口径不变，未凭旧经验改格式）：mihomo 7,684 文件/3,703,521 values、sing-box 5,130/2,157,014、egern 3,433/1,303,169、surge 4,633/1,435,820、shadowrocket 2,565/1,078,082、quantumult-x 2,567/1,302,744、loon 2,567/1,302,744、v2ray 2,567/1,200,601、xray 2,567/1,200,601。
- 独立对账 `reconcile_internal_products.py` 全过（exit 0）；双跑确定性 diff 为空；merged/review snapshot 负例拒绝验证通过（exit 2，snapshot_kind 不在 allowlist）。
- 跨仓勾稽审计 43/43 pass（Database reports/cross-repo-reconciliation/），公开候选反向扫描 merged/mihomo/sing-box 均 reject（未授权公开导出）。
- README/CLIENT_COMPATIBILITY/DISTRIBUTION 上游计数与 docs governance 测试同步更新。真机抽查仍未做，iOS/Egern 保持 research，不标 tested/native；public_export 关闭不变。

### 回填（2027-01-02，修复合并与重分发完成）
- PR #22 已合并，合并提交 `899b6430b5bd62b7cc3ae756ecb8a6a672352ec6`；PR CI Validate attribution outputs Run 53208196639 success，合并 push Run 53208247284 success。
- 首次 dispatch Run 53208254205 failure：PAT helper dispatch 未传 workflow inputs，默认 tag rules-20270102 已存在被门禁拒绝（dist 未动，保护生效）；已给 helper 增加 `--input k=v` 支持后重新 dispatch。
- 重分发 Run 53208355679 success：tag `rules-20270102-r2`（annotated tag object `02a766c52a5e1a1072a7076ae7d9d584b4b79e09`），dist 分支 `8333f01bcd99587f08183e54d1ebdca580c344ac`，Release 已同步。旧 tag rules-20270102 不变。
- Raw 回验（dist 分支）：surge/loon unsupported-report 各 68 条 regex 条目/425 条（含 geosite/cn 3、geolocation-cn 3），mihomo 539 条目中 regex 68/425；egern RULESETS cn=8,887、geolocation-cn=8,856、rir cn=7,550（catalog 同源聚合）；egern cn suffix-set 8,815 条、rir ip-cidr-set 5,516 条、surge cn.list 8,884 条与对账一致；surge README regex 条数已同步 425。

## 2027-01-02：阶段 C china-list 类别接入（felixonmars WTFPL，Rules 侧）

### 推进详情
- 用户批准新增独立 `china-list` 类别：来源 `geosite.felixonmars.dnsmasq-china-list`（WTFPL approved，上游 commit `cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f`，accelerated-domains/google/apple 三 conf），不并入 `cn`/`geolocation-cn`（后两者维持 v2fly-only 语义）；sing/review 数据隔离不变。
- `tools/internal_snapshot.py`：allowlist 增加该来源（唯一接受 WTFPL + approved）；fail-closed 双向限定——felixonmars 记录只能是 `target_label=china-list`、plain `domain_suffix`（dnsmasq `server=/domain/` 语义）、无 rule_attributes、source_family/溯源必须 felixonmars；`china-list` 标签保留给该来源，v2fly 记录不得填充。geosite-canonical data_file 接受 v2fly/felixonmars 两来源，其余拒绝。
- `tools/build_dist.py`：公开 allowlist 增加 WTFPL 且为非必需来源（旧 pin snapshot 无此来源仍可构建，周更不中断）；`PUBLIC_EXPORT_SCOPE=MIT/CC0/WTFPL: … + felixonmars dnsmasq-china-list (china-list)`；china-list 文件头单独署名 felixonmars/WTFPL（不冒 v2fly/MIT）；catalog 条目 source/license/category=felixonmars/WTFPL/regions 且含 updated 日期，ATTRIBUTION/manifest upstream/根 README/各客户端 README/RULESETS 均含 china-list 来源、许可证、upstream commit 与日期；WTFPL 许可证文本随分发（snapshot `licenses/felixonmars-LICENSE` 等命名变体，缺失 fail-closed，输出 `licenses/felixonmars-WTFPL-LICENSE`）；常用规则集表新增 china-list 行（无此类别时自动不出现）。
- 逐条对账门禁 china-list 专项（`china_list_gate_checks`，gate 内执行）：有 WTFPL 来源时 mihomo classical/domain(+.mrs)、sing-box source(+.srs)、egern domain-suffix-set、surge/loon list 必须齐全且五客户端条数完全一致、catalog rule_count 与 sing-box 一致、文件头/ATTRIBUTION/manifest 署名正确；无来源时任何 china-list 产物（记录/文件/catalog 条目）一律 FAIL，防孤儿 WTFPL 数据。`tools/reconcile_internal_products.py` 独立复算同步双向校验并输出 `china_list` 条数。
- `.github/workflows/publish-dist.yml`：sparse-checkout 增加 `sources/geosite/felixonmars/dnsmasq-china-list` 树（sing 树仍不抓取），内联 allowlist 增加 WTFPL；Source/Database pin 暂不更新（待两仓 china-list 合并后一并升级），本次不 dispatch 发布，当前 dist 不含 china-list。
- 合成 fixture 测试 `tests/test_china_list.py`（7 项）：内部七客户端渲染 + 独立对账、dist 构建 + china 门禁全过、无来源旧 snapshot 仍构建且孤儿产物被拒、负例（错 label/matcher/属性/family、v2fly 填 china-list、sing 溯源、review 状态、错许可证）全部拒绝。

### 当前进度 / 是否成功
- Rules 侧代码、门禁、workflow 与测试完成；本地全量 114 tests OK。预期条数：上游三 conf 共 107,899 行，唯一域名约 107,611，china-list canonical 去重条数以 Database snapshot 为准（预计约 107,611 条 domain_suffix，五分发客户端条数须一致）。
- PR 号、CI run、合并 SHA 待合并后回填，不预先宣称 CI 通过；未 dispatch publish-dist，未发布含 china-list 的 dist。

### 失败与修复
- 合成 fixture 初版暴露两处：`src_line` 强依赖 attribution_text（改为回退 source_id）；二进制 .mrs/.srs 期望路径在无钉版工具的合成构建中误报（改为仅当记录中存在二进制产物时要求 china-list 二进制文件，CI 发布路径仍强制）。均已修复并由测试覆盖。

### 后续安排
1. Source/Database china-list 合并后：升级 publish-dist 双 pin（同一 PR 评审），确认 Database snapshot 含 WTFPL 来源与 `licenses/felixonmars-LICENSE`，再 dispatch 发布并 Raw 回验 china-list 五客户端条数/catalog/ATTRIBUTION。
2. 发布后更新 dist-manifest.json 的 scope/pins/计数（当前文件描述的是已发布 dist，不提前改写）。

## 2027-01-02：china-list 全链收尾——publish-dist 双 pin 升级（发布前）

### 推进详情
- 用户已批准 china-list + WTFPL 并全量分发。Source main `90980672b90a6634fca5db783527b674d1ad3431`（felixonmars pin `1353593d`，accelerated 107,645 唯一域名）；Database PR #28 合并 `2ddc558b2b9acd4887c9abab9fca85b5b5b04dc5`（china-list canonical 107,645 条 domain_suffix，snapshot schema 1.1.0 六来源，`geosite/china-list-canonical.jsonl`）；Rules PR #25 合并 `df1ec184b28ec73c14b8c5018f12c604cb73f7d4`（allowlist/catalog/对账门禁就绪，未 dispatch）。
- 本 PR：`.github/workflows/publish-dist.yml` 双 pin 升级到上述 Source/Database 当前 main；snapshot 断言收紧为 schema_version=1.1.0、来源集合恰为六个批准来源（v2fly MIT + felixonmars WTFPL + ipverse 四产品 CC0-1.0）、counts.china_list canonical/unique 均 =107,645，china-list 不得静默缺失；scope 文案去掉「when in snapshot」可选表述。
- 适配修复（schema 1.1.0/六来源对接时发现）：Database snapshot 许可证文件名为 `licenses/china-list-LICENSE`，而 `tools/build_dist.py` 接受的命名变体不含该名，CI 构建会 fail-closed 报错。已把 `china-list-LICENSE` 加入接受清单（其余变体保留），`tests/test_china_list.py` fixture 改用真实生产命名覆盖此路径。Rules 内部 snapshot 校验对 schema_version 只要求非空字符串、六来源 allowlist 已含 WTFPL，故 1.1.0 无需改校验器。

### 当前进度 / 是否成功
- 发布前准备完成；PR 号、CI run、合并 SHA 待合并后回填，不预先宣称成功。合并且 CI 通过后 dispatch publish-dist 发布同日修订 tag `rules-20270102-r3`（r2 已存在、不覆盖），再 Raw 回验 china-list 各客户端条数=107,645、geosite.dat 字节/类别/记录数、manifest scope 含 WTFPL，并回填 dist-manifest.json/README/本日志。

### 失败与修复
- 许可证命名不匹配如上，属跨仓契约细节，发布前静态核对发现并修复，未等 CI 失败。无其他失败。

### 后续安排
1. 合并后 dispatch `rules-20270102-r3`，Raw 回验全量 china-list 与 geosite.dat。
2. 回填 dist-manifest.json（scope/pins/计数/tag）、README 分发状态与本日志发布结果。

### 回填（2027-01-02，首次 dispatch 失败与修复）
- PR #26 已合并（合并提交 `ac15f8649a9c41ed08ce509004d20a1d18e7889c`；PR CI Run 53215048877 success，main push Run 53215100874 success）。
- 首次 dispatch publish-dist `rules-20270102-r3` Run 53215185929 **failure**：snapshot 构建 china-list canonical 107,645 已验证通过，但 parse-ipverse 缺 `manifests/generated/geoip/ipverse/as-ip-blocks/40ffa574…jsonl`。根因：ipverse 数据已按存储策略迁至 Source 不可变 Release r2 资产，Git 树只留 summary JSON；Database `build-internal-snapshot.yml` 有「Download pinned ipverse Release assets (r2)」步骤，Rules publish-dist 双 pin 升级时未同步该步骤。失败发生在推送前，dist 分支（`8333f01`）/tag/Release 未动，r3 tag 仍空闲。
- 修复：publish-dist sparse-checkout 去掉 `sources/geoip/ipverse`（与 Database 一致，只取 ipverse manifests + v2fly + felixonmars），新增同款 r2 Release 资产下载解压步骤（四产品 pin 与 Database 构建器一致，资产 URL 已逐一 HEAD 验证 200）。修复合并后重新 dispatch r3。

### 回填（2027-01-02，r3 发布成功 + Raw 回验）
- 修复 PR #27 已合并（合并提交 `7de12422a5139ea65bb50ffe3a59a36567c163d4`；PR CI Run 53215760676 success，main push Run 53215802484 success）。
- 重新 dispatch publish-dist `rules-20270102-r3` Run 53215850801 **success**：dist 分支 `e825c718755405940bfe8b1904ab745c8c2efa95`，annotated tag object `e49f3cf487c151ab8c1ae96d327d04b350d2bb97`，Release 已同步（geosite.dat×3 + manifest + sha256sums，published_at 2027-01-01T23:31:56Z）。build_id `20270101-a44bb2a0cd79d8a3`，snapshot schema 1.1.0 六来源，pins Source `90980672` / Database `2ddc558b` / Rules `7de12422`。
- 分发规模：19,149 文件、120,731,629 字节；客户端 rule_files/values：mihomo 6,925/1,831,476、sing-box 4,626/983,794、egern 2,937/618,793、surge 2,314/618,368、loon 2,314/618,368、v2ray/xray 各 1/229,739。
- Raw 回验（tag `rules-20270102-r3`，逐文件下载计数 + sha256 对 manifest）：china-list mihomo classical/domain、sing-box source（domain_suffix）、egern domain-suffix-set、surge/loon list 各 **107,645 条且唯一**，文件头署名 felixonmars/WTFPL；mihomo china-list.mrs（515,818 B）、sing-box china-list.srs（503,156 B）齐全；`licenses/felixonmars-WTFPL-LICENSE`（736 B）随分发。geosite.dat 三客户端字节一致：4,488,619 B、sha256 `e7e49769…`、1,573 类别、229,739 记录（= v2fly canonical 122,094 + china-list 107,645；CHINA-LIST 107,645、CN 8,887、GEOLOCATION-CN 8,856，cn/geolocation-cn 未混入 china-list）。manifest public_export_scope 含 MIT/CC0/WTFPL 与 felixonmars china-list，upstream china-list commit `1353593d`/WTFPL；catalog china-list 条目 source/license/rule_count/五客户端计数正确，ATTRIBUTION 含 felixonmars/WTFPL/commit。manifest.json sha256 `2f00d20e…` 与 sha256sums 一致。
- `dist-manifest.json` 与 README 分发状态已同步 r3 真值（scope/pins/tag/计数/dat 体积）。sing review/pending/network-registration/asn-origin/Shadowrocket/QX/Surge DOMAIN-SET 仍不分发；周更 schedule 将以新双 pin 继续发布（含 china-list，断言防缺失）。

## 2027-01-02：README 一键配置/FAQ/jsDelivr 镜像 + Issue 模板（任务 5+6）

### 推进详情
- 主 README 新增「一键配置示例（复制即用）」：Mihomo（rule-providers google/china-list/rir-cn + geosite.dat/geox-url 二选一，注明本项目不分发 geoip.dat/mmdb）、sing-box（route.rule_set 三集 + update_interval=1d；download_detour 在 1.14 已弃用、示例不使用，须经代理下载时按官方文档用 http_client）、Egern（官方 rule_set match/policy/update_interval 引用 google suffix/china-list/rir-cn v4+v6，并警告同类别多 set 需分别引用、*_set 格式 research 未标 tested）、Surge/Loon（google/china-list/rir-cn 三行）、V2Ray/Xray（geosite.dat 下载放置 + routing geosite:google/china-list/cn，注明无远程自动更新）。策略名为占位符须替换，当前分发 tag `rules-20270102-r3` / build `20270101-a44bb2a0cd79d8a3`。
- 新增「jsDelivr 镜像（可选）」：Raw 主通道、jsDelivr `cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/...`（@dist 可换 @tag）、Release 大文件三通道对照。2027-01-02 实测可达：@dist 的 dist README、mihomo google.yaml、loon google.list、egern domain-suffix-set/google.yaml 与 @rules-20270102-r3 的 surge google.list 均返回当前 build 内容。注明分支镜像缓存最长约 12 小时、周更后可能延迟，tag 固定长期缓存，不一致以 Raw+sha256sums 为准；单文件 20 MB 限额本分发均远小于（geosite.dat 约 4.5 MB）；第三方 CDN 可用性不承诺。
- 新增 FAQ：dist/tag 选择、周更与失败保留上一版、cn/geolocation-cn/china-list 区别、rir-country 非 GeoIP、Shadowrocket/QX 与 Surge DOMAIN-SET 未分发原因、-at-/not- 转义、catalog 非订阅、Surge/Loon regex 425 条 unsupported、报错排查与 Issue 模板、许可证。
- 各客户端 dist README 生成器（tools/build_dist.py）同步：新增 JSDELIVR 常量；根 dist README 加镜像/缓存/FAQ 指针；七客户端快速使用升级为上述复制即用片段（mihomo/surge/loon 加 china-list、sing-box 去弃用字段加 update_interval、egern 改真实 rule_set 引用、v2ray/xray 加下载步骤与 china-list 类别）；每客户端 README 新增「镜像与更新」节。生成文案避开 dist 门禁反向扫描禁用词。**下次分发（周更）生效**，当前 dist `e825c718`/tag `rules-20270102-r3` 内容不变，不为文档单独重分发。
- 新增 .github/ISSUE_TEMPLATE/：rule-error.yml（规则错误）、device-error.yml（真机报错）、feature-request.yml（功能建议）、config.yml（blank_issues_enabled=false + FAQ 与 Source/Database 互链）。中文表单含客户端下拉、客户端版本、系统/设备、规则集/类别、完整链接（注明通道）、分发版本、预期/实际、复现、已尝试/回退对照，及脱敏提醒。Source/Database 同步同名模板（按仓库职责定制引导与互链）。
- tests/test_docs_governance.py 新增 3 项守卫：一键配置/FAQ/jsDelivr 关键串、生成器镜像与示例串（含 sing-box 示例不得再教弃用字段）、Issue 模板存在与必填字段串。

### 当前进度 / 是否成功
- 本地验证：build_dist.py py_compile 通过；七客户端示例渲染抽查（sing-box/v2ray/xray JSON 可解析）；Issue 模板 YAML 全部可解析（规则错误 12 字段、真机报错 13、功能建议 8）；本地骨架 unittest 文档守卫 5 项 + test_build_dist 23 项共 28 项 OK。全量测试与 CI 以 PR 为准，PR 号/CI run/合并 SHA 于回填节记录，不预先宣称。

### 失败与修复
- 无功能失败。执行环境禁止以 shell 写 .yml 文件，模板本地以 .yml.txt 中转、远端路径仍为 .yml；生成器 sing-box 示例 f-string 花括号转义一处语法错误，本地编译发现并修复。

### 后续安排
1. 周更分发后回验 dist 内七客户端 README 新示例与镜像节、根 README 镜像说明。
2. 真机系统矩阵（Egern/Surge/Loon 等）继续以真机报错模板收集证据；Shadowrocket/QX 维持未分发。
3. 长期规划（稳定观察）已写入目标 GOAL.md：周更 2-3 周期观察、每日维护、失败保留上一版为长期任务。

### 回填（2027-01-02，任务 5+6 合并）
- Rules PR #29（分支 `muse/readme-faq-issue-templates-20270102`，head `c66e9c0c48eceb576dc8a5cc1f02fce88bbed8ca`，8 文件）已合并，合并提交 `3eff168176d09334751e1c5a09638aacfcfae23f`；PR CI Validate attribution outputs Run 53220162370 success，合并后 main push Run 53220287113 success。
- Source PR #22 合并 `c6a95724ab27994e8bff6c38c5bbaff282459a35`、Database PR #29 合并 `f0971b3bc743f0fcf442e655a031f7097c5a77ac`（均无 CI check runs，文档/模板路径未触发 workflow，不宣称 CI 通过）；三仓 .github/ISSUE_TEMPLATE 四文件已在 main 核对存在。
- dist/tag 不变：生成器更新下次周更分发生效，届时回验七客户端 README。

## 2027-01-02：Shadowrocket/Quantumult X 证据核查 + Quantumult X 加入 dist + sing 许可证决策包

### 推进详情
- 任务 2 官方文档检阅（2027-01-02）：Quantumult X 1.9.1（App Store，Cross Utility Ltd），官方仓库 crossutility/Quantumult-X 的 `sample.conf`（v1.9.0 build 973）+ `filter.snippet` 证实小写 host/host-suffix/host-keyword/ip-cidr/ip6-cidr/ip-asn、行内 policy 必填、逗号后空格行形态、`[filter_remote]` 的 tag/force-policy/enabled 与 force-policy 覆盖文件内 policy、`;`/`#`/`//` 注释。Shadowrocket 2.2.94（App Store，Shadow Launch Technology Limited）无官方公开规则语法文档，检索到的 shadowrocket*「官方站」为第三方/仿冒风险 SEO 站点不作依据。证据全文见 `docs/SHADOWROCKET_QUANTUMULTX_EVIDENCE_20270102.md`。
- Quantumult X 加入 dist：路径一次定版 `quantumultx/`（geosite/rir-country/asn，与 `loon/` 同构；`shadowrocket/` 同构预留，真机证实后启用）。`tools/build_dist.py` CLIENTS 增加 quantumult-x + DIST_DIR 映射、map_path 同构 loon、domain_regex 逐类别 unsupported 同 surge/loon 派生（68/425）、china-list 门禁纳入 quantumultx 计数与文件、catalog/README/RULESETS/unsupported-report 路径走 DIST_DIR、反向扫描移除 quantumult 标记但保留 shadowrocket 拒绝。渲染器 QX 行形态对齐官方样本空格（`host-suffix, value, proxy`，此前无空格形态官方未记载），独立复算解析同步 strip。publish-dist 改为渲染 8 客户端（含 --client quantumult-x，不渲染 shadowrocket）。
- Shadowrocket 保持 research：内部产物继续生成对账，IP-ASN/domain_regex 不渲染登记 unsupported，不进 dist；真机样本包在用户文件区（两种行形态样本+引用片段+核对表），全部证实后才按预留路径加入。
- 内部生成与逐条对账（snapshot 20270101-ee51cd50a5cb7881，本地早于 china-list）：shadowrocket 2,565 文件/1,078,082 值、quantumult-x 2,567/1,302,744、loon 对照 2,567/1,302,744；独立复算逐文件集合等式 QX=loon 全部相等（不一致 0）、SR=loon 对应文件相等（loon 独有恰 asn-registration/asn-origin-metadata 两文件）；dist 口径 QX 2,313 文件/510,723 值，含 china-list 后预期 2,314/618,368 与 loon r3 一致。
- 任务 3 sing 许可证决策包 `docs/SING_LICENSE_DECISION_PACK_20270102.md`（只决策不放行）：SagerNet/sing-geosite GPL-3.0-or-later 覆盖生成器与 .srs 数据同仓同证，上游实质源自 v2fly MIT 但 SagerNet 产物不能按 MIT 再分发；增量量化：2,035 标签=1,572 基础（与 v2fly 一一对应、无独有基础类别）+463 属性变体（所谓独有约 460），sing-only 规则 16,085（87.6% 与已分发 v2fly 重叠）、sing-only 变体名 100/734 条、pending 30 标签 63,561 条中 sing-only 仅 7,323。选项 A 不放行（推荐）/B 全量 GPL 隔离分发/C 只用 v2fly MIT 派生补齐变体（推荐增量路径）/D 部分 GPL（不推荐）；待用户决策，不擅自放行，license_status=review 与 public_export_allowed=false 不变。

### 当前进度 / 是否成功
- 代码/文档/测试随本 PR 提交；合并后 dispatch publish-dist 新 tag（r4）重新分发并 Raw 回验 quantumultx/，PR 号/CI run/合并 SHA/tag 待回填，不预先宣称成功。真机抽查未做，QX 不标 tested，Shadowrocket 保持 research。

### 失败与修复
- 无构建失败。QX 无空格行形态与官方样本不一致已修正并加测试期望更新；china-list 合成测试客户端清单同步增加 quantumult-x。

### 后续安排
1. 本仓 PR 合并后 dispatch 新 tag，Raw 回验 quantumultx geosite/rir-country/asn/china-list 计数与 loon 一致、catalog/manifest 含 quantumult-x、shadowrocket 不在分发树。
2. 用户真机样本包核对（QX force-policy/注释头/大文件；Shadowrocket 行形态/IP-ASN 证实门槛）。
3. sing 放行与否按决策包待用户拍板；批准前不改 allowlist。

## 2027-01-02：仓库清理（分支 / 日志归档 / README 现代化 / tag 核查）

### 推进详情
- 已合并 `muse/*` 分支清理：逐分支核对 PR 合并状态与 `compare main...<branch>` ahead 数，仅删已合并者（PR 已合并，或 head 已是 main 祖先），共删除 21 个（20 个删除接口返回 204；`muse/readme-faq-issue-templates-20270102` 返回 422，复查已不存在，系并行清理/合并后自动删除，结果一致）。完整清单（分支名、删除前 head SHA、依据、保留项）存档于 `docs/archive/BRANCH_CLEANUP_20270102.md`，可按 SHA 恢复。`main`、`dist` 保留；未合并的 `muse/docs-governance-20270102`（PR #11 关闭未合并、ahead=2）与 open PR #31 的 `muse/qx-dist-sing-decision-20270102b` 保留未动。
- 开发日志归档：2026-12-31 ～ 2027-01-01 条目原文移入 `docs/archive/DEVELOPMENT_LOG_2026-12-31_2027-01-01.md`（未改写内容）；根目录 `DEVELOPMENT_LOG.md` 只保留 2027-01-02 起条目并新增索引与归档规则（按月/按阶段归档，索引同步更新）。
- README 现代化：顶部新增状态徽章与目录导航；新增「快速订阅链接」全 URL 表（六客户端 google/china-list/rir-cn 直达链接）；新增「`dist` 分支说明」（main/dist/tag/Release 四者分工、orphan 单提交 force-push、勿向 dist 提 PR、manifest/sha256sums/catalog 定位）；新增「仓库结构与文档索引」；历史里程碑段标注为历史记录、当前真值以文末「当前状态」为准，避免「尚未发布订阅」等旧表述误导。分发内容、订阅路径与计数未改动，dist/tag 不重分发。
- Tag 核查：现有 `rules-20270102`、`rules-20270102-r2`、`rules-20270102-r3` 共 3 个，正好等于「保留最近 3 个」上限，未删除任何 tag；规则写入清理清单存档。

### 当前进度 / 是否成功
- 分支删除与 tag 核查已实测完成（见清理清单）；日志归档与 README 现代化随本 PR 提交，PR 号、CI run、合并 SHA 以 PR 记录为准，不预先宣称。

### 失败与修复
- 一分支删除返回 422（Reference does not exist）：复查确认分支已不存在，非权限问题，无需重试；已在清单中如实标注。

### 后续安排
1. `muse/docs-governance-20270102` 待人工确认内容已被 PR #12 完全取代后删除。
2. 后续每次发布新 tag 时执行「保留最近 3 个」；已合并 `muse/*` 分支随合并及时删除，不再积压。
3. 开发日志按月归档：跨月时把上月条目移入 `docs/archive/` 并更新索引。

### 回填（2027-01-02，Quantumult X 分发 r4 发布成功 + Raw 回验）
- PR #33 已合并（合并提交 `7d48a7cab9893629adb2a62310dcc011df0cf945`；PR CI Run 53220816146 success，main push Run 53220913177 success）。首版 PR #31 因并行任务推进 main 致 DEVELOPMENT_LOG 冲突关闭，内容相同重基为 #33。
- dispatch publish-dist `rules-20270102-r4` Run 53220920761 **success**：dist 分支 `9aa0ebf133b992f0571c555ceab0fa47242ae888`，annotated tag object `3bce78ae433afc48c4a9bee94eb389eaaad0d7e3`，Release 已同步（published_at 2027-01-02T00:20:09Z）。build_id `20270102-a44bb2a0cd79d8a3`。
- 分发规模：21,466 文件；quantumult-x 2,314 rule files/618,368 值，与 loon/surge 逐数一致；其余客户端计数与 r3 一致。
- Raw 回验（dist 分支）：quantumultx/README 计数 2,314/618,368、china-list 107,645、regex unsupported 68 类别/425 条；google.list 1,157 行 `host, <value>, proxy` 形态；china-list.list 107,645 行唯一 `host-suffix, <value>, proxy`；rir-country/cn 7,549、asn-registration 126,896；manifest quantumultx 文件 2,317（含 README/RULESETS/meta）、shadowrocket 文件 0 且 `shadowrocket/README.md` 404；manifest sha256 `83108c7d…`。
- Shadowrocket 维持 research 不分发；sing 继续 review 隔离，决策包待用户拍板；真机样本包待用户核对，QX 不标 tested。
## 2027-01-02：DB-IP Country Lite geoip-country 全链接入（任务 4，Rules 阶段）

### 推进详情
- 背景：Source 已采集 DB-IP Country Lite 2027-01（664,531 区间，CC BY 4.0，PR #24 合并 `4fb47f3f`）；Database 已解析为 `geoip-country` 类别（最小 CIDR 1,318,583，CN 15,353，snapshot schema 1.2.0 七来源）。本阶段完成 Rules 渲染、署名全链、对账与分发准备。动手前已拉取并行任务（任务 5+6）后的 main 实施；期间并行任务又推进 main 至 `120afea`（Quantumult X 加入 dist、仓库清理/日志归档），已将本阶段改动重基到新 main 并解决 4 文件冲突，geoip-country 同步适配 Quantumult X 分发（`quantumultx/geoip-country/`，官方样本 ip-cidr/ip6-cidr 形态、force-policy 覆盖占位 policy，真机未抽查不标 tested），保留 jsDelivr 镜像、一键配置示例与 QX 证据结论。
- 共享门禁（`tools/internal_snapshot.py`）：allowlist 新增 `geoip.dbip.lite: CC-BY-4.0`；DB-IP 来源必须带 `upstream_release` 且署名精确等于 `IP Geolocation by DB-IP — https://db-ip.com`；记录门禁双向 fail-closed（`ip-geolocation-country` 仅 DB-IP 来源、DB-IP 仅产该 semantics，注册 semantics 仍 ipverse 专属、不得改标地理位置）；命名空间 `geoip-country/CC` 与 `rir-country/CC` 严格分开；能力矩阵每客户端新增 `ip-geolocation-country`（Mihomo/sing-box/V2Ray/Xray native，Egern/Surge/Loon/Quantumult X/Shadowrocket research-native，派生格式 derived-lossy，`registered-country-as-geoip` 仍 unsupported-reject）；`geoip-country/` 为唯一允许的 geoip 命名，geoip.dat/geoip_set 仍拒绝。
- 渲染（`tools/build_internal_clients.py`）：Mihomo derived ipcidr 命名空间新增 geoip-country；其余客户端沿用既有 ip_cidr 渲染（classical/ipcidr/.mrs、sing-box source/.srs、Egern ip-cidr set、Surge/Loon/Quantumult X .list、V2Ray/Xray 显式 ip 片段；Shadowrocket 内部渲染不分发）。不生成 geoip.dat。
- 分发（`tools/build_dist.py`）：allowlist/optional/scope 新增 CC-BY-4.0；各客户端 geoip-country 路径与 rir-country 同构（V2Ray/Xray 分发 `geoip-country/<cc>.json` 片段，其余 fragment 仍排除）；文件头署名（Egern 无头 set 文件亦补署名头）；新增 `catalog/geoip-country.json`（source/license/attribution/semantics/计数/unsupported_clients）与根 `attribution.json`（obligations）；许可证 `licenses/dbip-CC-BY-4.0-LICENSE` 随分发；ATTRIBUTION.md、根 README、八客户端 README/RULESETS（常用表含 geoip-country cn/us/jp/hk/tw/sg、格式说明与示例）、manifest upstream（release+署名）全链署名。
- 对账：`tools/reconcile_internal_products.py` 独立重算 geoip-country 期望集（来源/semantics 双检）逐客户端逐值比对；dist gate 新增 `dbip_gate_checks`（每 label 八客户端计数一致 rendered+unsupported=canonical、catalog 计数和、cn 文件齐全、文件头/ATTRIBUTION/attribution.json/manifest/README 署名、无 geoip.dat；无 DB-IP 来源时无产物，旧 pin 仍可构建）。
- 分发 workflow：双 pin 升级（Source `4fb47f3f`；Database pin `5bb0e061`（PR #32 合并提交））、sparse checkout 增加 DB-IP 归档树、snapshot 断言 schema 1.2.0 七来源 + china-list 107,645 + geoip-country 1,318,583/CN 15,353 + 署名精确值、summary/Release notes scope 与署名文案更新。
- 文档：新增 `docs/DBIP_GEOIP_COUNTRY.md`；README 分发范围/入口表/catalog/FAQ 更新（rir-country 与 geoip-country 口径区别）。

### 当前进度 / 是否成功
- 本地 fixture 测试：新增 `tests/test_dbip_geoip_country.py` 5 项（内部渲染+对账、dist 构建+专项 gate、旧 snapshot 无 DB-IP 仍构建、双向负例、署名缺失拒绝）OK；china-list 7 项 OK；重基后全量 127 项通过；Database PR #32 重基后 CI（Validate Run 53221817856 + Build internal snapshot Run 53221817762）success 并合并（`5bb0e061aaee27f921c3cd850608cd82b21a13f5`），publish-dist 双 pin 已填真值（Source `4fb47f3f` / Database `5bb0e061`）。全量数据渲染/分发以 CI 与 publish-dist 为准，不宣称本地全量通过（本地 /tmp 空间不足以承载全量 snapshot）。
- 待办：Database PR 合并后填 pin 并同步 workflow 测试 → 本仓 PR CI → 合并 → dispatch publish-dist 新 tag → Raw 回验 → dist-manifest/README/日志回填 PR。

### 失败与修复
- 旧守卫测试两项因门禁语义升级失败（geoip_set 拒绝信息、null source 信息），已按新语义更新断言并保留双向负例；Egern set 文件无文件头导致署名缺失，transform_text 对 geoip-country 无头文本补署名头后修复。

### 后续安排
1. 合并后 dispatch 新 tag（同日修订号以远端最新 tag 为准），Raw 回验 geoip-country cn 各客户端 15,353 条、文件头署名、catalog/ATTRIBUTION/attribution.json/manifest、rir-country cn 不混入、sha256sums 抽验。
2. 回填 dist-manifest.json、README 分发状态与本日志发布结果。
3. Egern/Surge/Loon 真机矩阵继续收集证据，research 状态不标 tested。

### 回填（2027-01-02，r5 首次 dispatch 失败与修复）
- PR #36 已合并（合并提交 `d05be11b883ab2d0800c67185493d3f3f45d91d3`；PR CI Run 53222894610 success，main push Run 53223074817 success）。
- 首次 dispatch publish-dist `rules-20270102-r5` Run 53223091100 **failure**：snapshot 构建成功，但校验断言步 `KeyError: 'cn_canonical_records'`——Database counts 实际字段为 `cn_cidrs`（15,353），workflow 断言字段名写错。失败发生在渲染/推送前，dist 分支（r4 `9aa0ebf`）/tag/Release 未动，r5 tag 仍空闲。
- 修复：workflow 与守卫测试断言字段名改为 `cn_cidrs`；合并后重新 dispatch r5。
## 2027-01-02：google-cn / apple-cn 全链补齐（Rules 阶段，full/精确渲染）

### 推进详情
- 背景：用户现用 MetaCubeX/meta-rules-dat 的 google-cn/apple-cn（felixonmars google.china.conf 117 行/112 条、apple.china.conf 165 条，Meta 按 `full:` 精确编译）；Database 已另设独立类别（matcher=`domain`，刻意窄于 dnsmasq 后缀原义，与 Meta 等量），snapshot schema 1.3.0、counts.google_cn=112/apple_cn=165。本批 Rules 全客户端渲染补齐，不回退并行合入的 DB-IP geoip-country 与 Quantumult X（r4）；Shadowrocket 维持现状不分发。
- 门禁：internal_snapshot/reconcile/build_dist 三处钉死 label↔matcher（china-list=domain_suffix、google-cn/apple-cn=domain），保留名双向 fail-closed（v2fly 不得填充三标签，felixonmars 不得产出其他标签/扩大 matcher）。
- 渲染形态（精确）：Mihomo classical `DOMAIN,`、domain yaml 裸域名（无 `+.`）、sing-box `domain` 字段、Egern `domain-set/`、Surge/Loon `DOMAIN,`、Quantumult X `host,`（非 host-suffix）、geosite.dat Full 类型；china-list 保持 suffix 形态不变。
- 逐条对账门禁：build_dist gate 对三类别逐客户端核对条数一致，并把 mihomo classical/domain、sing-box source、egern、surge、loon、quantumult-x 的值集合逐条解析回读与 sing-box 集合比对（扩大行形态即失败），且解码 mihomo/v2ray/xray geosite.dat 核对类别 matcher 与值集合。catalog source/license=felixonmars/WTFPL、category=regions，文件头/ATTRIBUTION/README/RULESETS 同步三类别语义（修正旧文案把 google/apple 表误述为 china-list 内容）。
- publish-dist：Database pin 升级至本批合并提交 `686be673e11269c39a18840f36fda5664deb2436`（Database PR #34，CI Validate 53223343580 + Canonical 53223343606 + Snapshot 53223343631 均 success；Source PR #27 日志已合并 `1ba91ede`）、snapshot 断言 schema 1.3.0 + china-list 107645/google-cn 112/apple-cn 165/geoip-country 1318583 硬断言，任一类别静默消失即发布失败、dist 保持上一版。

### 当前进度 / 是否成功
- 本地：全量 127 tests OK（test_china_list 含 google/apple 精确形态、QX host、geosite.dat Full、gate 逐条集合）；真实条数以 publish-dist CI + Raw 回验为准（google-cn 112、apple-cn 165 各客户端），回填本节。
- 失败保留上一版 dist；tag 按 dispatch 时现有最大 rN 递增（DB-IP r5 首次 dispatch 因断言字段名 cn_canonical_records 失败、已修复为 cn_cidrs，r5 仍空闲；本批与 DB-IP 同 tag 发布或顺延以当时 tag 列表为准）。

### 后续安排
1. PR CI 绿后合并，dispatch publish-dist 新 tag，Raw 回验各客户端 google-cn/apple-cn 条数与 geosite.dat 类别，更新 dist-manifest.json 回填。

### 回填（2027-01-02，r5 发布成功 + Raw 回验，任务 4 收口）
- 修复 PR #37 已合并（合并提交 `2263a009746e6bef06ab75000aa55fa657b20422`；PR CI Run 53223896240 success）。重新 dispatch publish-dist `rules-20270102-r5` Run 53224059428 **success**：dist 分支 `3379a802d860080f26bf90c6a038ed85295466b3`，annotated tag object `de981156e77080c9ce354327de3bd2c02a83e99d`，Release 已同步（published_at 2027-01-02T00:47:08Z）。build_id `20270102-f51ce76c8ce48f69`，snapshot schema 1.2.0 七来源，pins Source `4fb47f3f` / Database `5bb0e061` / Rules `2263a009`。
- 分发规模：24,476 文件、501,046,544 字节（manifest files 合计）；客户端 rule_files/values：mihomo 7,678/5,787,225、sing-box 5,128/3,620,960、egern 3,434/1,937,376、surge/loon/quantumult-x 各 2,565/1,936,951、v2ray/xray 各 252/1,548,322。
- Raw 回验（tag `rules-20270102-r5`，逐文件下载计数）：geoip-country cn 八客户端各 **15,353 条**（mihomo classical/ipcidr、sing-box source ip_cidr、egern v4 7,876 + v6 7,477、surge/loon/quantumultx list、v2ray/xray ip 片段）；catalog/geoip-country.json 251 条目、rule_count 合计 **1,318,583**、cn 八客户端计数一致；文件头（mihomo/egern/surge/loon/quantumultx）、ATTRIBUTION.md、attribution.json obligations、manifest upstream（CC-BY-4.0/release 2027-01/署名）、根 README 均含 `IP Geolocation by DB-IP — https://db-ip.com`；licenses/dbip-CC-BY-4.0-LICENSE 18,657 B 随分发。rir-country cn 7,549 条未混入 geoip-country；无 geoip.dat；shadowrocket 不在分发树；sha256sums 抽验（cn classical/catalog/manifest/attribution.json）一致。geosite.dat 不变（4,488,619 B、229,739 记录）。
- `dist-manifest.json` 与 README 当前分发版本已同步 r5 真值。任务 4 三仓全链完成：Source PR #24（采集+许可证证据）、Database PR #32（解析 geoip-country）、Rules PR #36/#37（渲染+署名+对账+分发 r5）。后续：周更以新双 pin 继续发布（断言防 geoip-country/china-list 缺失）；Egern/Surge/Loon/Quantumult X 真机抽查未做，保持 research 不标 tested；DB-IP 月更时按 Source 采集工具更新 pin 并全链重发。

### 回填（2027-01-02，r6 发布成功 + Raw 回验，google-cn/apple-cn 收口）
- Rules PR #39 已合并（合并提交 `05f5d3b1ec67fdb57c9870b7b7e55f01d5ba2706`；PR CI Run 53225310336 success，main push Run 53225429375 success）。dispatch publish-dist `rules-20270102-r6`（r5 已由 DB-IP 批次发布）Run 53225532310 **success**：dist 分支 `7be225cfc7fa08b20e66312f58d608c39220d6d7`，annotated tag object `927e5be78a37b017d55174c756864bc8670118e3`，Release 已同步（published_at 2027-01-02T01:05:18Z）。build_id `20270102-fe77015a6059c658`，snapshot schema 1.3.0 七来源，pins Source `4fb47f3f` / Database `686be673`（PR #34）/ Rules `05f5d3b1`；Source 日志 PR #27 已合并 `1ba91ede`。
- 分发规模：24,494 文件；客户端 rule_files/values：mihomo 7,684/5,788,333、sing-box 5,132/3,621,514、egern 3,436/1,937,653、surge/loon/quantumult-x 各 2,567/1,937,228、v2ray/xray 各 252/1,548,599。
- Raw 回验（tag `rules-20270102-r6` 逐文件计数）：google-cn **112**、apple-cn **165** 在 mihomo classical `DOMAIN,`/domain 裸域名、sing-box `domain`、egern `domain-set/`、surge/loon `DOMAIN,`、quantumultx `host,` 全部一致，`.mrs`/`.srs` 存在；china-list 107,645 suffix 形态不变；catalog 三条目 source=felixonmars/dnsmasq-china-list、license=WTFPL、rule_count/client_rule_counts 一致；geosite.dat（4,496,589 B）1,575 类别，google-cn 112 domain/Full、apple-cn 165 domain/Full、china-list 107,645 domain_suffix（沙箱解码 mihomo dat；v2ray/xray dat 由 publish gate 同法核对）；ATTRIBUTION 含三类别语义与 pin；geoip-country catalog 仍在、Shadowrocket 仍不在分发树。
- `dist-manifest.json` 已同步 r6 真值（含 google_cn/apple_cn 节）。全链完成：Source PR #27（日志）、Database PR #34（解析/schema 1.3.0）、Rules PR #39 + r6 发布。后续：周更断言防三类别静默消失；QX/Egern/Surge/Loon 真机抽查未做，保持 research 不标 tested。

## 2027-01-02：Claude 审查修复 B 线（Rules 发布门禁/周更/README，用户已确认）

### 核实结论（先核实后修，基线远端 main 70b4597，旧本地克隆未动）
- P0 属实：旧 gate 只查 manifest/sha256 自洽、计数与 felixonmars/DB-IP 专项，通用类别无 canonical 逐值对账；渲染层变异若同步更新 product-manifest 可漏过。unsupported 报告只有计数、无实际正则值。
- P1 属实：周更 schedule 只重发写死 pin（同数据新 tag），snapshot 断言写死 schema/条数；dist+tag 两次 push 非原子、无回滚/冻结、无上一版比较；ipverse 资产无 SHA256 校验、解压后未断言已跟踪文件未变；单 job contents:write。
- P2 属实：build_id 进每文件头（周更全文件 churn）；README QX「随下一次生效」过期（r4 已分发）、类别 1,573（实 1,575）、镜像/Release 指 r3、徽章/FAQ 缺 DB-IP CC BY、「保留最近 3 tag」与实存 6 tag 不符；三仓 description/topics 均为空（只读核实 Source/Database，本线只改 Rules）。

### 修复
- P0：新增 tools/dist_canonical_gate.py，publish 前从 snapshot 独立加载 canonical IR，解析最终 dist 树逐客户端断言 rendered+unsupported=canonical 逐值（mihomo classical/derived、sing-box source、egern 拆分集、surge/loon/QX list、v2ray/xray geoip 片段）、类别集合相等（catalog 三类 + geosite.dat 全类别解码比对 mihomo/v2ray/xray）、二进制 .mrs/.srs 与文本源配对。unsupported 报告按实际正则值逐条生成（values 字段，mihomo derived 拆 keyword/regex），gate 断言缺失集合=正则集合。
- P1：check-upstream 周检 Source/Database main，落后自动开/更新 pin 升级 PR（人工合并才生效）；snapshot 断言改相对阈值（schema>=1.3.0、条数区间、unique==canonical）；发布原子化（push --atomic + dist force-with-lease，tag 永不 force）、release-only 只补 Release 模式、rollback-dist 工作流（dist 重置到 tag + 冻结开关 .github/dist-freeze.json 防周更覆盖，解冻显式 dispatch）；与上一版 dist manifest 比较（tools/compare_dist.py：路径删除默认失败、条数/文件数跌幅 >5% 失败，allow_path_deletions 显式覆盖）；ipverse 四资产固定 SHA256（Release digest 核实）+ 解压后断言已跟踪文件未变。
- P2：build_id 只放 manifest.json（文件头/catalog/报告/README 全移除，gate 反扫）；发布权限拆分 build read / publish+release-only write（artifact 传递 dist 树）；README 主页重构（定位→徽章含 DB-IP CC BY→三步快速开始→catalog 生成订阅表 tools/generate_readme_table.py→校验回滚→许可证）并修正 QX 已分发/1,575/latest 链接/tag 保留实话，补 QX 一键配置；geosite.dat 加 .sha256sum（dist 三客户端 + Release 资产）；releases/latest/download 直达链接；Rules description/topics 已设置（另两仓只读报告：均为空，待各自线处理）。
- 底线不变：Raw 路径不改、失败保留上一版、sing review/pending 不分发；本线只改代码/文档，不执行 dist 重新分发（等 GEOIP 纳入后统一分发），dist 仍 r6 7be225cf。

### 测试结果
- Claude 8 变异回归 tests/test_dist_canonical_gate.py 全部被门禁拦截：Loon 丢规则、Loon 整类缺失、sing-box 假域名、Surge 外来域名、QX host→host-suffix 放宽、Loon IP 改 0.0.0.0/0、三客户端缺 github、geosite.dat 改域名；干净树全过，unsupported 实际值/build_id 唯一性/dat sidecar 一并断言。
- 本地全量 146 tests OK；三 workflow YAML 解析通过。CI 以 PR checks 为准，合并后回填 SHA/Run。
- 失败与修复：mihomo 内部 derived 条目与新生成条目重复致报告值被覆盖，构建时过滤内部副本后修复；订阅表生成器 f-string 语法错误修复。

### 后续安排
1. PR CI 绿后合并；不 dispatch publish（等 GEOIP 统一分发），下次分发验证 canonical 门禁全量耗时与 artifact 传递。
2. Source/Database description/topics 待各自线补；真机抽查仍待用户配合。

## 2027-01-02：GEOIP 服务集全链纳入（Rules 全客户端渲染 + 重新分发）

### 推进详情
- 用户确认 Claude 修复并批准 GEOIP 按上游许可纳入后，Loyalsoldier/geoip Release `202612310016` 四服务集 google 6,733 / netflix 122 / telegram 12 / twitter 20（合计 6,887 CIDR）以独立命名空间 `geoip-service/{google,netflix,telegram,twitter}` 全客户端渲染：Mihomo classical+ipcidr（.yaml/.mrs）、sing-box source+binary（.json/.srs）、Egern ip-cidr-set/ip-cidr6-set、Surge RULE-SET、Loon/Quantumult X .list、V2Ray/Xray 显式 ip 路由片段 `geoip-service/<svc>.json`（不生成 geoip.dat）。与 `geoip-country`（DB-IP 地理位置）、`rir-country`（RIR 注册）严格分开，不冒充、不合并。
- 渲染层：`internal_snapshot.py` allowlist 新增 `geoip.loyalsoldier.geoip`（`CC-BY-SA-4.0 AND GPL-3.0-only`），semantics `service-prefix` 双向门禁（仅 Loyalsoldier 产出、类别限四服务、`country_code=null`），能力矩阵/命名守卫/署名头同步；`build_internal_clients.py` Mihomo ipcidr 派生集、`generate_egern_rules.py` classify、`reconcile_internal_products.py` 独立重算同步。
- 分发层：`build_dist.py` 新增 `catalog/geoip-service.json`、双许可证文件（`licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE` + `loyalsoldier-GPL-3.0-LICENSE`）、文件头署名（含无头 Egern 格式）、ATTRIBUTION.md/attribution.json obligations、根 README 与各客户端 README/RULESETS/常用表/格式说明的 geoip-service 行与逐字署名（GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.）；新增 `loyalsoldier_gate_checks` 专项对账（四类别齐全、各客户端计数一致、文件齐全、文件头/catalog/ATTRIBUTION/attribution.json/manifest/README 署名、无 geoip.dat；无源时无产物）。`dist_canonical_gate.py` 分发前缀/类别集合/Egern layer 同步，逐条对账覆盖 geoip-service。
- 发布层：`publish-dist.yml` Source/Database pin 更新至 GEOIP 合并后 main，sparse checkout 新增 Loyalsoldier 归档，snapshot 断言升 schema>=1.4.0、恰八来源、loyalsoldier 许可证/署名/release 与四类别相对阈值计数，scope/summary/Release notes 加入 GEOIP 与最新版/30 天口径。
- 保留口径：仅最新版分发；旧版停止分发并在 30 天内销毁（含新版发布后旧 dist tag；Git 历史/fork 无法抹除如实记录）；下游 share-alike/署名/30 天同等义务写入 ATTRIBUTION 与 README。放行仅限四类别固定发行，sing review/pending 与 MaxMind 镜像源仍不放行。
- 测试：新增 `tests/test_loyalsoldier_geoip_service.py`（内部渲染+独立对账、dist 构建+专项门禁+canonical 逐条、无源旧 snapshot 仍构建、双向负例、署名缺失拒绝），`test_publish_dist_workflow.py` 同步 schema 1.4.0 与 loyalsoldier 硬断言；README 主页订阅说明/徽章/许可证/FAQ/分发入口同步 geoip-service。

### 当前进度 / 是否成功
- 变更经独立分支/PR 推进，以 PR CI 为准；本地未运行克隆仓库代码（执行风险检查限制，与此前 A/B 线口径一致），不预先宣称通过。合并后 dispatch publish-dist 新 tag（r7 或当日新 tag）走新门禁全量验证（逐条对账/类别集合/dat 解码/上一版比较），Raw 回验抽样 + GEOIP 四类别条数 + geosite.dat.sha256sum + latest 下载链接；失败保留 r6 不覆盖。PR 号、CI run、合并 SHA、新 tag/dist 提交/文件数、回验结果于回填节记录。

### 失败与修复
- 无（CI/分发若失败，原因与修复于回填节记录；失败保留上一版 dist/tag/Release，修复后以新 tag 重发，绝不覆盖）。

### 后续安排
1. PR 合并后重新分发并回填 dist-manifest.json/README 当前版本/GOAL；旧 tag 按 30 天口径安排删除（新版发布后 30 天内）。
2. 上游新版时全链升级 pin 并重发；真机抽查仍待用户配合，不标 tested。

### 回填（2027-01-02，r7 发布成功 + Raw 回验，GEOIP 收口）
- 三仓 PR：Source PR #29 合并 `5d3643bc28021cb61406f6f9ba4d239c7c8c44db`（CI Validate source manifests Run 53232478954 success；采集 workflow dispatch Run 53232579884 success 幂等验证）；Database PR #36 合并 `fc09f6a1405b58b720d38de17da6ac917dcc11dc`（CI Validate Run 53233383194 + Build internal snapshot Run 53233383192 success，schema 1.4.0 八来源全量构建）；Rules PR #42 合并 `3814beca4384364cd5abc95050c42d4fff8533f6`（CI Validate attribution Run 53234247806 success）。Source/Database description/topics 已设置并回验（此前为空）。
- CI 失败与修复（均保留上一版、未覆盖）：Source file-level `decompressed_payload: null` schema 拒绝→省略字段；storage/pinning 登记计数同步（git 来源 7、uses 29 处）；file-manifest 目标由 master config.json 改 release 分支 text 四文件。Database schema sources/license_files 计数与 upstream_release 模式同步八来源/双许可证；fixture IPv6 家族计数修正；幂等 pins_match 改 release_commit。Rules 测试正则同步新错误文案。
- dispatch publish-dist `rules-20270102-r7` Run 53234406769 **success**：新门禁全量验证通过（canonical 逐条对账、类别集合、geosite.dat 解码、上一版比较、geoip-service 专项对账）；dist 分支 `6db49450bfdab130044e444832490fd73e43eb82`，annotated tag object `04274eb1be79d5b7d38e05249b05547653189639`，Release 已同步（published_at 2027-01-02T02:30:17Z）。build_id `20270102-654598712ac16bcc`，snapshot schema 1.4.0 八来源，pins Source `5d3643bc` / Database `fc09f6a1` / Rules `3814beca`。
- 分发规模：24,548 文件、502,621,234 字节（manifest files 合计）；客户端 rule_files/values：mihomo 7,696/5,808,994、sing-box 5,140/3,635,288、egern 3,444/1,944,540、surge/loon/quantumult-x 各 2,571/1,944,115、v2ray/xray 各 256/1,555,486。
- Raw 回验（tag `rules-20270102-r7` 逐文件下载计数）：geoip-service google **6,733**、netflix **122**、telegram **12**、twitter **20** 在八客户端全部一致（mihomo classical+ipcidr、sing-box source、egern ip-cidr+ip-cidr6 拆分集、surge/loon/quantumultx list、v2ray/xray ip 片段）；catalog/geoip-service.json 4 条目、许可证 `CC-BY-SA-4.0 AND GPL-3.0-only`、MaxMind 署名逐字；ATTRIBUTION.md 署名+30 天口径、attribution.json obligations 含 DB-IP 与 Loyalsoldier、双许可证文件（20,137 B / 35,149 B）随分发、各客户端 README 含 geoip-service/Loyalsoldier/MaxMind；geosite.dat 三客户端同哈希 `4ac5f7b9…` 且 `.sha256sum` 校验通过；releases/latest/download 四资产 HEAD 200；抽样 google 1,159、china-list 107,645、geoip-country cn 15,353 不变。
- `dist-manifest.json` 与 README 当前分发版本已同步 r7 真值。遗留：旧 dist tag（r6 及以前）按 geoip-service 30 天口径须在 2027-02-01 前删除（本次未删，待到期执行并记录）；真机抽查未做，不标 tested；上游新版时全链升级 pin 并重发、同步销毁旧版。

## 2027-01-02 任务 5：geoip.dat 正式版（DB-IP 真实地理数据，用户批准）

### 推进详情
- 背景与底线：DB-IP Country Lite 已全链接入 `geoip-country`（251 类别、1,318,583 CIDR、CN 15,353，CC BY 4.0 署名全链，tag r7）；`rir-country` 注册国家与 `geoip-service` 服务集严格分开。此前明确不生成注册口径 geoip.dat；用户本次批准用 DB-IP 真实地理数据生成 geoip.dat 正式版。本 PR 不发布 dist，当前 tag `rules-20270102-r7` 不含 geoip.dat，下次统一分发后 Raw/Release 才有。
- 官方文档检阅（2027-01-02，版本/链接/写法见 `docs/GEOIP_DAT.md`）：Mihomo v1.19.36（`geodata-mode: true` + `geox-url.geoip/geosite` + `GEOIP,CN,DIRECT,no-resolve`）、V2Ray v5.57.2（`geoip:cn`/`geoip:!cn`/`ext:geoip.dat:cn`/`ext-ip:`）、Xray v26.12.31（`geoip:cn`/`ext:geoip.dat:cn`）；protobuf 以 v2fly routercommon GeoIPList/GeoIP/CIDR schema 为准（类别大写 alpha-2、ip 4/16 字节、prefix 前缀长度）。
- 实现：新增 `tools/geoip_dat.py` 确定性编解码（只收 `geoip-country/<CC>` 的 ip_cidr4/6，ZZ 保留，无 private/lan/服务集；非 canonical CIDR/主机位/地址族不符/非大写类别码构建失败；解码拒绝重复类别/CIDR、inverse_match、坏长度/越界前缀）。Mihomo/V2Ray/Xray 内部产物与 dist 均在 geosite.dat 旁并列 `geoip.dat` + `geoip.dat.sha256sum`（三份逐字节一致，约 21.7 MB，超 jsDelivr 20 MB 限额已在 README 明示用 Raw/Release）；无 DB-IP 来源旧 snapshot 不生成。命名门禁只放行三 dat 客户端顶层 geoip.dat 且须 DB-IP 来源声明 + 元数据正确，注册/服务数据无法借名。
- 署名（CC BY 4.0，`IP Geolocation by DB-IP — https://db-ip.com`）：二进制无注释位，由 ATTRIBUTION.md geoip.dat 段、attribution.json obligation applies_to、catalog/geoip-country.json（note+条目+dat 链接）、根 README 与三客户端 README/RULESETS 生成器、manifest upstream、许可证全文承载，dbip gate 逐项核验。
- 对账门禁：内部独立复算逐客户端解码全类别逐值 = canonical geoip-country；dist canonical gate 解码三份 dat 全类别逐值相等 + 逐字节一致 + 路径恰三条，无 DB-IP 时必须不存在；变异回归（改 CIDR、删 ZZ 类别、塞外来类别）全部拦截（`tests/test_geoip_dat.py`）。上一版比较适配新增文件：首个含 geoip.dat 的 dist 相对 r7 新增 6 路径允许并报告，三件套不完整失败，发布后删除仍失败。
- 真实解析：新增 `tools/check_dat_real_parse.py`，validate CI 以合成 dat 跑钉版 Mihomo v1.19.36（`-t` + external-controller `/rules` API 核 GEOIP,CN）、V2Ray v5.57.2（`v2ray test`，`geoip:cn`/`ext:geoip.dat:us`）、Xray v26.12.31（`xray run -test`），三核心未知类别负例必须拒绝；publish-dist 发布前对全量 dist dat 跑同一脚本，失败不发布保留上一版。核心不暴露每类别 CIDR 计数，计数由独立解码打印并与 canonical 对账。Release 资产新增 `<client>-geoip.dat` 与 `.sha256sum`（release-only 对旧 tag 无 dat 时跳过）。

### 当前进度 / 是否成功
- 代码、门禁、测试、文档与 workflow 已完成待 PR CI 验证；类别 251、记录 1,318,583（CN 15,353）为 canonical 口径，dat 精确字节数以统一分发 summary 的 `geoip_country.geoip_dat` 为准（编码估算约 21.66 MB）。未发布 dist、未改 GOAL.md、sing review/pending 不入产物、注册国家不冒充地理位置底线不变。
- 本地未运行仓库代码/测试（克隆内容触发执行风险检查，与此前任务一致改走纯文本编辑 + PAT API 推送 + CI 全量验证）。PR #44 首轮 CI Run 53244333858 failure：`compare_dist.py` 常量误置于 `__future__` import 前致 SyntaxError、Mihomo API payload 小写 `cn` 且 `size` 即类别计数（脚本原断言大写）；修复后 CI Run 53244427803 success（validate 162 tests OK；geoip-dat-real-parse 合成 dat 3 类别/4 CIDR/CN 2，Mihomo `-t` records: 2 + API size=2，V2Ray/Xray Configuration OK，未知类别三核心均拒绝）。

### 后续安排
1. PR CI 全绿后合并；统一分发时核对 geoip.dat 类别/记录/字节、Raw 三路径与 Release 资产、上一版比较新增 6 路径放行、publish 全量真实解析日志。
2. 用户侧注意：本 dat 无 private/lan/google 等类别，原 GEOIP 引用这些类别的配置切换前须改显式 CIDR/rule-provider 或保留原来源（README/GEOIP_DAT.md 已明示）。

## 2027-01-02：sing A+C 属性变体派生补齐（Rules，不发布 dist）

### 推进详情
- 用户决策 **A+C**：sing-geosite 数据不放行、继续 review 隔离（allowlist/ATTRIBUTION/dist 范围不变，publish 不抓取 sing 树）；属性变体由 v2fly（MIT）canonical `rule_attributes` 派生。核实：sing 463 单属性变体中 363 已同名分发、**100 不存在**（734 条，根因为精确集合命名 `label@ads+telemetry` 下无 `label@ads`），另 101 已有单属性变体少收多属性规则（2,444 值）。详见 `docs/ATTRIBUTE_VARIANT_DERIVATION.md`；决策包状态已更新为 A+C 已实施。
- 派生语义：`label@a` = 属性含 `a` 的全部规则（新增 100、扩充 101）；`label@a+b` 精确集合变体保留（无文件删除）；基础标签不变。变体类别 502 → **602**，geosite 类别（含 china-list/google-cn/apple-cn）2,077 → **2,177**；geosite.dat 类别数不变（1,575，属性逐规则编码原生过滤）。
- 实现：`tools/internal_snapshot.collect_ir` 派生放置（record_counts 保持单主放置，unsupported 记账恒等式 input=rendered+unsupported+excluded 不变；dist 层 unsupported 按类别文件从 canonical 集重派生、含派生类别）；Egern 独立生成器 `generate_egern_rules.classify_all` 与内部对账 `reconcile_internal_products` 同步独立重算。全客户端渲染支持：mihomo classical/domain（+.mrs 源）、sing-box source JSON（+.srs 源）、egern *_set、surge/loon/quantumult-x .list、v2ray/xray geosite.dat 属性过滤；Shadowrocket 仍 research 不分发。主 README 与 build_dist 生成的客户端 README 同步变体语义说明。
- 门禁：`tools/dist_canonical_gate.py` 新增派生证明——从 canonical entries 独立重算全部变体命名空间（单属性=属性子集、精确集合=属性集相等）与 grouped canonical 逐值相等；既有逐客户端 rendered+unsupported=canonical 逐类别逐值、catalog 类别集合相等、geosite.dat 全类别解码、unsupported 实际值断言不变。新增 `tests/test_attribute_variant_derivation.py` 8 项：IR 语义、八客户端派生文件、dat 不变、派生类别 regex unsupported 逐类报告、变异拦截（派生类别丢规则/外来规则/整文件缺失）；既有 8 变异不回归。本地全量 **170 tests OK**（含并行合并的 geoip.dat PR #44 后 main `bd4fa29` 基线，无冲突合并）。
- 本地全量构建验证（snapshot `20270101-ee51cd50a5cb7881`，v2fly+ipverse 口径，--no-binary）：九客户端内部产物生成成功；build_dist 门禁 **120 项全过**（17,565 文件，geo_entries 2,174 = 1,572 基础 + 602 变体），含派生证明与逐条对账。**未发布 dist**：当前仍 tag `rules-20270102-r7` / dist `6db49450`，等统一分发（新 tag）时新增/扩充类别生效，上一版比较应为纯新增+扩充、无路径删除。

### 当前进度 / 是否成功
- Rules 侧代码/门禁/测试/文档完成；Database 侧派生摘要锚点 + pending 30 收尾同步（见 Database DEVELOPMENT_LOG 同日条目）。PR 号/CI/合并 SHA 于回填节记录。

### 失败与修复
- 本地测试首跑 1 项失败：Egern 派生文件路径期望写错（实际布局 `egern/geosite/domain-suffix-set/<stem>.yaml`），修正测试后全过；非产品代码问题。
- 推进期间 Rules main 被并行 PR #44（geoip.dat）推进至 `bd4fa29`，本地改动 stash 后无冲突合并至新 main 并重跑全量测试。

### 后续安排
1. 统一分发时走 publish-dist 新 tag：验证新增 100 类别各客户端条数、101 扩充类别、上一版比较无删除、Raw 回验抽样派生类别（如 acfun-at-ads）。
2. 真机抽查仍待用户配合，不标 tested；sing 放行仍须单独决策。

### 回填（2027-01-02，PR/CI/合并）
- Rules PR #45（分支 `muse/sing-ac-variants-20270102`，提交 `3b1f6216f4494889d4d8f23fcc28ae8a0a40da78`，10 文件，基线 main `bd4fa29`）；PR CI Validate attribution outputs Run 53244956393 **success**；已合并 `0a42899237e433b8357330d48da2ca73fc51a9a9`。
- 合并后以含 geoip.dat 的新 main 代码重跑本地全量构建：build_dist 门禁 **124 项全过**（17,565 文件，旧 snapshot 口径），派生证明与 geoip.dat 门禁共存无冲突。
- Database PR #38 同步合并（派生摘要 + pending 30 收尾）。dist 未发布，仍 tag `rules-20270102-r7` / dist `6db49450`；新增 100 类别与 101 扩充类别等统一分发新 tag 生效。

## 2027-01-02：Shadowrocket 全量加入（代码层，下次统一分发进 dist）

### 推进详情
- 背景与证据：用户真机验证 Quantumult X 通过；Shadowrocket 规则集 list 格式样本（用户提供，以此为准）`DOMAIN,xxx` / `DOMAIN-SUFFIX,xxx` / `DOMAIN-KEYWORD,xxx` / `IP-ASN,20473,no-resolve` / `IP-CIDR,x.x.x.x/32,no-resolve`（无 policy 后缀，policy 由 RULE-SET 引用行指定）。官方仍无公开规则语法文档（shadowrocket*「官方站」为第三方/仿冒风险，不作依据）。`IP-CIDR6,<cidr>,no-resolve` 核实为公开社区 Shadowrocket 规则集一致惯例（多仓 .list 样本 IPv6 均此形态、IP 行带 no-resolve、无 policy 列；个别生成器并入 IP-CIDR 为少数派不采），证据等级中（社区惯例）低于真机样本（高），待真机抽查 IPv6 类别，不标 tested。详见 docs/SHADOWROCKET_QUANTUMULTX_EVIDENCE_20270102.md §6。
- 渲染层：`build_internal_clients.py` 移除 Shadowrocket ASN 跳过，`IP-ASN` 行渲染为 `IP-ASN,<asn>,no-resolve`（Surge/Loon 形态不变）；geosite DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD、rir-country/geoip-country/geoip-service IP-CIDR/IP-CIDR6 + no-resolve、asn IP-ASN + no-resolve 全量渲染。`internal_snapshot.py` 能力矩阵 shadowrocket asn 由 unsupported-report 改 research-native，domain_regex 维持 unsupported-report 并改真机样本口径 reason；QX pin 记录真机通过。`reconcile_internal_products.py` 独立复算同步：SR IP 行须恰 `no-resolve` 且无 policy 字段。
- 分发层（代码层，不发布 dist）：`build_dist.py` CLIENTS 加入 shadowrocket，路径一次定版 `shadowrocket/<namespace>/<category>.list`（geosite/rir-country/geoip-country/geoip-service/asn，与 loon/quantumultx 同构）；catalog（五类索引 clients/client_rule_counts/unsupported_clients）、manifest clients、per-client README 生成器（快速使用 RULE-SET 示例、格式说明、真机验证记录 QX 通过/SR 格式样本、IP-CIDR6 证据等级）、RULESETS 全量表、meta/unsupported-report（domain_regex 逐类别实际值，rendered + unsupported = canonical）全纳入；china-list/DB-IP/Loyalsoldier 专项门禁扩展 shadowrocket（计数一致、文件齐全、文件头署名、逐值集合）；dist 反向扫描移除 shadowrocket marker（其余 review/pending/internal marker 不变）。`generate_readme_table.py` 订阅表加入 Shadowrocket 行（下次分发后从新 catalog 生成）。`publish-dist.yml` 渲染 9 客户端（+`--client shadowrocket`），summary 同步；本次不 dispatch、不发布 dist，当前 r7 dist 与 `dist-manifest.json` 不变。
- 对账门禁：`dist_canonical_gate.py` 扩展 shadowrocket（rendered + unsupported = canonical 逐 (matcher,value) 集合、类别集合、unsupported 实际正则值）；.list 行形态严格校验（域名行恰 TYPE,value，policy 后缀即失败；IP-CIDR/IP-CIDR6 恰 TYPE,value,no-resolve；SR IP-ASN 恰 no-resolve，Surge/Loon IP-ASN 恰两字段），丢 no-resolve/加 policy/放宽/丢规则/整类缺失均被拦截。
- 文档：README（定位、当前版本说明、分发约束、分发入口、Shadowrocket 一键示例标注下次分发后生效、FAQ、当前状态）、docs/CLIENT_COMPATIBILITY.md 能力矩阵 SR/QX 行、证据文档 §6 追加（历史结论保留不改写）。

### 当前进度 / 是否成功
- 基于最新 main 推进：开工基线 e189810（r7 回填），期间 geoip.dat PR #44 合并（bd4fa29），已 rebase 并解决 publish-dist.yml/README 两处冲突（geoip.dat 与 Shadowrocket 语义并存），rebase 后全量测试通过。其后 sing A+C 属性变体 PR #45 合并（0a42899），本分支已合并最新 main（仅 DEVELOPMENT_LOG 追加冲突，保留两边条目；派生变体类别对 shadowrocket 同样全量渲染，逐条对账含派生证明）。
- 合成全量构建核验（china-list+DB-IP+Loyalsoldier fixture）：shadowrocket 规则文件/值与 loon 逐数一致（同命名空间同渲染集，仅 IP-ASN 行形态差），catalog 五类均含 shadowrocket，manifest clients 含 shadowrocket，canonical 门禁 32/32 通过，unsupported 仅 domain_regex 实际值条目。shadowrocket 规则文件/值与 loon/quantumult-x 同口径（sing A+C 派生新增 100 变体类别后各客户端同步增加，r7 基线 2,571 文件/1,944,115 值已 superseded）；domain_regex unsupported 逐类别实际值（派生类别含在内）；以统一分发门禁实测为准。
- 本次只改代码/文档，未发布 dist、未改 GOAL.md；sing review/pending/network-registration-country/asn-origin 不分发底线不变。

### 失败与修复
- rebase 冲突 2 文件（publish-dist summary、README 三处），逐处合并两边语义后解决；无其他失败。QX 格式说明首版编辑断句一处已修复并复核。

### 测试结果
- 本地 `python -m unittest discover -s tests`：rebase 前 159 tests OK（基线 152 + 新增 7：SR 真机样本形态/无 policy、dist 形态/catalog/manifest、6 项 SR 变异拦截含丢规则/整类缺失/放宽/policy 后缀/ASN 丢 no-resolve/IP 放宽）；rebase 到 bd4fa29（含 geoip.dat）后 169 tests OK；合并 sing A+C PR #45（0a42899）后 177 tests OK（派生测试 CLIENTS 同步加入 shadowrocket 并断言派生类别文件）。
- PR #46（head 8b27c842，逐文件小步提交）CI Validate attribution outputs Run 53244994782 success；其后 main 被 sing A+C PR #45/#47 推进，#46 历史分叉致 DEVELOPMENT_LOG/派生测试合并冲突且无 force-push 通道，改以最新 main（6d83a99）为基线新分支重提替代 PR（内容树不变，#46 关闭）；合并 SHA 于合并后由父级回填核对。

### 后续安排
1. PR CI 绿后合并；不单独 dispatch publish，下次统一分发时 shadowrocket/ 随 dist 进入并回填 dist-manifest.json/README 订阅表（生成器从新 catalog 生成 SR 行）。
2. 用户真机抽查 Shadowrocket IPv6 类别（IP-CIDR6 证据升级）与大文件（china-list/asn-registration）导入；完成前 research、不标 tested。

## 2027-01-02 r8 统一分发回填（sing A+C / geoip.dat / Shadowrocket）
- 上一执行中断无报告，本轮先核查远端避免重复：代码层已合并 Rules #44 geoip.dat、#45 sing A+C 变体、#47 回填、#48 Shadowrocket list 全量；Database #38 sing A+C+pending30 收尾；Source #31/#32 ipverse 瘦身。dist 仍 r7，未重复改代码。
- 统一分发：Publish Run 53248996277 success，tag rules-20270102-r8，dist 3d7194fe，Release 2027-01-02T04:59:47Z。新门禁逐条对账/类别集合/dat 解码/上一版比较全过。
- Raw 回验：shadowrocket google/category-ai-not-cn 200 且 DOMAIN, 形态；mihomo geoip.dat 21,659,601 B、geosite.dat 4,496,589 B；manifest build_id 20270102-654598712ac16bcc。
- 遗留：main push validate Run 53245820726 geoip-dat-real-parse failure（PR #48 CI success，疑偶发/外部），待观察；旧 tag 30 天删除待办不变。

## 2027-01-02：geoip-service 补齐上游全部服务类（4→10 类，Rules 阶段）

### 推进详情
- 用户批准补齐同一固定发行 202612310016 的 cloudflare 917、cloudfront 249、facebook 124、fastly 95、tor 739、private 28，geoip-service 合计 9,039 条；LOYAL_CATEGORIES、Egern 生成器、publish 断言（十类求和）、README/生成文案同步。
- 许可证/署名不变（CC-BY-SA-4.0 AND GPL-3.0-only + MaxMind），仅最新版分发、旧版 30 天销毁；Source/Database pin 于全链 PR 合并后回填，逐条对账门禁后重新分发，失败保留上一版。

## 2027-01-02：geoip-service 补齐十类别分发完成（r9）

- 全链：Source PR #33（合并 `f26d6ea`，CI Run 53253578927 success；首跑因 workflow 行号清单漂移失败，修复后通过）、Database PR #40（合并 `0cd2920`，snapshot Run 53253993238 success，Source pin 升级）、Rules PR #50（合并 `a2760ae`，CI Run 53255841032 success，publish pin 升级至 Source `f26d6ea` / Database `0cd2920`）。
- 分发：Publish Run 53255975383 success，tag `rules-20270102-r9`，dist `0c621f7`。逐条对账门禁（rendered+unsupported=canonical 值级）通过。
- 条数：cloudflare 917、cloudfront 249、facebook 124、fastly 95、google 6,733、netflix 122、private 28、telegram 12、tor 739、twitter 20，合计 9,039（IPv4 5,010 / IPv6 4,029）。Raw 回验 Shadowrocket 十类条数全部一致，Egern/Mihomo 抽验一致（Egern ip_cidr_set 仅 IPv4 字段口径）。
- 许可证：Loyalsoldier CC-BY-SA-4.0 / GPL-3.0 + MaxMind 署名随分发；仅分发最新版，旧 tag 须于 2027-02-01 前删除（30 天销毁义务）。
- 后续：旧 dist tag 到期删除跟踪；Claude 补充审查待配额恢复。
