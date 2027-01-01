# 开发日志

## 2026-12-31：仓库初始化
- 创建并核验 `cn-wanmei/GeoSite-GeoIP-Rules`，Public，默认分支 main。
- 初始化 README、开发规划、开发日志、客户端支持矩阵和分发规范。
- 尚未开发适配器、测试或 GitHub Raw 产物。

## 2026-12-31：上游审查依赖同步
- sing-geosite 的实际 SRS 数据位于 rule-set 分支，不能只读取默认 main。
- MetaCubeX 配置和 release 生成物存在外部输入，Database 必须保留多来源 provenance。
- GeoIP 来源具有 CC-BY-SA、CC-BY、MaxMind GeoLite EULA 等不同条件。

## 2026-12-31：Manifest 许可发布门禁
- 新增 `docs/MANIFEST_PUBLICATION_GATE.md`：每条规则必须追溯至 file-level manifest。
- 只允许 approved 或已履行全部义务的 approved-with-obligations 输入；review/restricted/blocked 阻止整个派生产物进入默认公开目录。
- 多来源合并按最严格输入状态确定最终状态。

## 2026-12-31：非 Git Feed 快照规则同步
- Source Manifest 支持 live-feed/url 来源，commit SHA 和 tree/blob SHA 可为空，但必须记录 captured_at；实际内容需有 SHA256。
- ETag/Last-Modified 仅作为辅助证据，不替代内容哈希。
- Source Actions Run 52930595879 成功：16 项 catalog 校验通过，8 项测试通过。
- Rules 仍未实现 Database 数据消费、客户端适配器、Egern 格式验证、发布 workflow 或 Raw 产物。

### 下一步
待 Database 生成带有完整来源许可状态的固定数据版本后，Rules 才开始实现客户端适配器、格式兼容测试和自动发布门禁。


## 2026-12-31：Rules DB-IP Lite Attribution 契约设计

- 新增 `docs/ATTRIBUTION_CONTRACT.md`：明确 DB-IP Lite CC BY 4.0 attribution 文本、许可证链接、Web 页面回链义务、客户端格式差异、Raw sidecar 和 obligation coverage gate。
- 更新 `docs/MANIFEST_PUBLICATION_GATE.md`：要求逐个 `approved-with-obligations` 输入验证每个目标产物和 Web 页面上的实际履行证据；pending/blocked 时失败关闭。
- 更新 `docs/DISTRIBUTION.md`：要求每个 Raw 版本携带 `ATTRIBUTION.md` 与 `attribution.json`，并说明 sidecar 不能自动替代客户端或 Web 页面署名。
- 更新 `DEVELOPMENT_PLAN.md` 和本日志。
- 本轮仅为设计文档，没有创建客户端规则文件、生成器、CI workflow 或发布产物；不能声称 DB-IP 已获准公开分发。
- 本轮无执行错误。
- 后续：实现 obligation schema、attribution generator、逐客户端输出注入与验证；Egern 等格式必须单独测试。


## 2026-12-31：Rules Attribution Sidecar Generator（第一阶段）

### 1. 新增文件
- schemas/attribution-manifest.schema.json：JSON Schema Draft 2020-12，版本 1.0.0。
- tools/generate_attribution.py：读取逐来源/逐义务证据清单，确定性生成 ATTRIBUTION.md 与 attribution.json。
- tests/fixtures/attribution_manifest_dbip.json：DB-IP CC BY 4.0 合成输入。
- tests/fixtures/evidence/dbip-client-attribution.txt、dbip-web-link.txt：明确标记为 synthetic test evidence only 的合成证据文件。
- tests/test_generate_attribution.py：覆盖生成、pending/blocked、缺失证据、目标产物不匹配和未放行许可状态。
- requirements-dev.txt：固定 jsonschema==4.25.1。
- .github/workflows/validate-attribution.yml：运行生成器、检查 sidecar 文件非空并运行单元测试。
- docs/ATTRIBUTION_GENERATOR.md：输入字段、命令、失败关闭行为和实现边界。

### 2. 实现约束
- Schema 只接受 approved-with-obligations 且 public_distribution_allowed=true 的输入。
- 每项 obligation 必须明确 required_for、target_artifacts、verification_status 和 evidence_ref。
- 生成器只接受 verified；pending / blocked 失败。
- evidence_ref 缺失或 obligation 引用未登记 target_artifact 失败。
- 输出按 source_id / obligation_id 排序，便于确定性比较。
- 当前只生成 sidecar，不会自动把署名注入 Mihomo、Egern 或其他客户端规则文件。

### 3. GitHub 提交
- Attribution Schema：52a4b7a8a8f1311fe3686bdc7465eb4905c383a0
- Generator：9a9ca8db568430374ada6c9808aa942477a6a694
- DB-IP fixture：7c42b37a1f4d192b1c2efdf6329dcb1712cb30b5
- 合成客户端证据：7ac303c25ae84da65e3d252fb519ec00d6311130
- 合成 Web 证据：72c42a4de2e9f570ac0757e1b4d1e2dfa520fa5c
- 单元测试：c2ef23b1a4c9a0e6644c3d7ae6be5c4683be2a51
- requirements：33d0b06dc5c4157c6a05b79aa9b70c0cc7c93d4b
- CI workflow：8edbc5797d02eff0593d4c28cc2e55a7509850e7

### 4. CI 状态（文档更新时）
- Run 52959052498，workflow Validate attribution outputs，head SHA 8edbc5797d02eff0593d4c28cc2e55a7509850e7。
- 首次查询时状态 queued，随后查询为 in_progress；Job 163967107929 已排队。
- 尚未取得最终 conclusion 和完整日志，不得将测试标记为通过。
- 本轮 Rules 代码写入没有发生 API 写入错误。

### 5. 当前边界
- fixture 和 evidence refs 全部是合成测试数据，不证明生产客户端输出或 Web 页面已经完成 DB-IP attribution。
- 尚未接入 Database manifest 的真实来源快照与 obligation coverage。
- 尚未创建客户端适配器、Egern 输出语法测试、发布目录或正式 Raw 产物。
- DB-IP 真实公开分发继续关闭；所有 review / restricted / blocked 来源继续禁止进入默认公开产物。

### 6. 后续安排
1. 回读 Run 52959052498 的 jobs 与 logs；若失败，按真实错误修复并重新触发。
2. 增加从 Database input manifest 到 Rules attribution manifest 的受控映射器，保留来源、snapshot 与义务 ID。
3. 分别实现客户端文件内署名注入与格式解析测试；Egern 必须单独核实。
4. 只有每个目标产物都有真实证据且全部许可门禁通过后，才考虑公开 Raw 分发。


### 2026-12-31 补充：Rules Attribution 首次 CI 失败与修复

#### 首次 CI 失败
- Run：52959052498，workflow Validate attribution outputs，head SHA 8edbc5797d02eff0593d4c28cc2e55a7509850e7。
- Job：163967107929，validate，conclusion=failure。
- 失败步骤：Generate attribution sidecars from synthetic fixture。
- 日志原文错误：unknown target artifacts for geoip.dbip.lite / dbip-web-link: web/geoip-lookup-page。
- 根因：fixture 中 obligation dbip-web-link 声明其目标为 web/geoip-lookup-page，但顶层 target_artifacts 漏登记该页面，违反“义务目标必须属于本次构建目标集合”的正确门禁。
- 这是测试 fixture 内容不一致，不是生成器代码故障。生成器按预期失败关闭；未生成不完整的 sidecar。
- 失败后未绕过校验，也未降低目标匹配规则。

#### 修复
- 更新 tests/fixtures/attribution_manifest_dbip.json，在顶层 target_artifacts 增加 web/geoip-lookup-page。
- 修复 commit：f8aed694fb00d5b58c6d75e78df13de536625b13。
- 保留首次失败 run，不覆盖、不删除历史记录。
- 自动触发重跑 Run 52959293437，head SHA=f8aed694fb00d5b58c6d75e78df13de536625b13；截至本次日志追加时状态 queued，Job 163967912994 queued，最终结果待核验。

#### 当前边界
- 首次 CI 的失败已定位并修复，但不能在重跑完成前宣称 Rules attribution CI 通过。
- 所有 fixture / evidence refs 仍为合成数据，不代表生产 DB-IP 输出已履行许可义务。


### 2026-12-31 补充：Rules Attribution 修复后 CI 最终结果

- 修复提交：f8aed694fb00d5b58c6d75e78df13de536625b13。
- 修复后 Run：52959293437，workflow Validate attribution outputs，event=push，head SHA 与修复提交一致，结论 completed / success。
- Job：163967912994，validate，completed / success。
- 生成步骤成功：OK: generated attribution sidecars for 1 sources and 3 target artifacts。
- 文件检查成功：build/attribution/ATTRIBUTION.md 与 build/attribution/attribution.json 均存在且非空。
- 单元测试：Ran 7 tests，OK，7/7 passed。
- 失败关闭测试覆盖 pending、blocked、缺少 evidence_ref、未登记目标、review 状态以及 Web target 缺失。
- Run 日志未发现测试失败；Node.js 20 deprecation warning 非阻断。
- 首次失败 Run 52959052498 与修复后成功 Run 52959293437 均保留；首次失败根因及修复细节见上文。
- 本次 CI 仅验证合成输入、sidecar 生成和单元测试，不验证真实 Database snapshot、生产客户端规则文件或真实 Web 页面。
- 当前 DB-IP 公开分发仍未开放；客户端内署名注入、Egern 语法验证、其他客户端适配器和 Raw 发布流程仍未实现。


## 2026-12-31：三仓库 CI 历史审计复核
- 本轮读取本仓库全部 2 次 Actions runs：首次 Run 52959052498 failure；修复后 Run 52959293437 / Job 163967912994 completed / success。
- 首次失败根因：synthetic attribution fixture 的 dbip-web-link obligation 声明了 web/geoip-lookup-page，但顶层 target_artifacts 未登记该目标。生成器正确拒绝生成，失败关闭行为符合设计；修复只补齐 fixture 的 target_artifacts，没有放宽 validator。
- 修复后日志确认：sidecar 生成 1 source / 3 target artifacts；ATTRIBUTION.md 与 attribution.json 非空；7/7 tests passed。
- Source 全量审计已更新至 224 次 Actions runs，其中 134 success、90 historical failure；新增外部 GeoSite 快照核验 workflow 的 3 次失败也已由 Run 52971563866 成功闭环。详情见 Source 仓库根目录 CI_FAILURE_AUDIT.md。历史失败保持原始 GitHub conclusion，不删除、不改写。
- 当前 Rules main HEAD：8c5d9a7a0c039bd20f8f6c95590711217b115da5；最新 workflow success。
- 当前通过仅覆盖合成输入与 sidecar generator；客户端文件署名注入、真实 Database manifest ingestion、Egern 格式语法验证、Raw 发布 workflow 和正式产物仍未实现。DB-IP 公开分发继续关闭。


## 2027-01-01：中断恢复后三仓库 CI / 进度核验
- Rules main HEAD：\`383e9fb2443684f62b0005c80c51d804f397e0b2\`。
- Rules Actions 全部 2 次：1 success / 1 historical failure；最新 Run 52959293437 success，7/7 tests。该 workflow 仅验证合成 attribution sidecar。
- Database Actions 全部 63 次：45 success / 18 historical failure；最新 Run 52990324520 success，92/92 tests，2,032 mapping candidates 均 candidate-review。
- Source Actions 全部 238 次：142 success / 96 historical failure；八个 workflow 最新 run 均 success。
- Rules 当前仍没有真实 Database snapshot ingestion、客户端适配器、Egern 语法测试或正式 Raw 产物；不将 attribution fixture CI 描述为客户端发布已完成。


## 2027-01-01 追加：Database mapping review queue CI 状态同步
- Database main HEAD：\`49f3f17f462483793ebfa51f5c8e6069ee46c920\`。
- Database Actions 65 次：46 success / 18 historical failure / 1 in_progress；Run 53088664322 manifest validation success。
- Run 53088664433 全量 canonical build 仍 in_progress；已完成测试、v2fly 解析/include 展开、sing SRS 解码；尚未确认 canonicalization 和 mapping review queue 结果。
- Rules 不提前接收候选映射；当前仍无真实 Database snapshot ingestion、客户端适配器、Egern 格式验证或 Raw 产物。


## 2027-01-01 最终状态：Database mapping review queue CI
- Database main pipeline Run 53088664433 completed / success，99/99 tests。
- Database Actions 总计 65 次：47 success / 18 historical failure / 0 in_progress。
- 2,032 条 mapping review queue：exact-set 1,401、partial-overlap 521、disjoint 110；全部 pending，approved=0。
- Artifact 18380389283；Database 仍未交付正式可公开 snapshot。
- Rules 仍无真实 Database ingestion、客户端适配器、Egern 语法验证或 GitHub Raw 正式产物；本仓库 attribution CI 仍仅为合成 sidecar 测试。


## 2027-01-01 最终 Database CI 计数复核
- Database Actions 最终 67 次：49 success / 18 historical failure / 0 in_progress。此前 65 次是中间快照，新增 53088664322 与 53088664433 两个 success run 后达到 67。
- 最新 canonical build Run 53088664433 success，99/99 tests；2,032 条 mapping review queue 全量生成，approved=0。
- Rules 当前仍无真实 Database snapshot ingestion、Egern 适配器、客户端格式测试或正式 GitHub Raw 产物。

## 2027-01-01：Egern 官方规则集规范首轮核验

- 官方 Egern Rules 文档已核验：规则集支持 domain_set、domain_suffix_set、domain_keyword_set、domain_regex_set、domain_wildcard_set、geoip_set、ip_cidr_set、ip_cidr6_set、asn_set 等字段；远程 rule_set 通过主配置引用，支持 update_interval。
- Egern 规则按配置顺序匹配；Rule Set 条件使用 OR 语义；官方规则字段包含 match、policy、name、no_resolve、disabled。
- 新增 docs/EGERN_FORMAT_SPEC.md，记录原生 YAML 映射、测试验收要求和 GeoIP 语义门禁。
- 明确 ipverse country-ip-blocks（RIR delegation country）与 geo-ip-blocks（network registration country）都不是实际地理定位，禁止直接生成 Egern geoip_set；如输出必须标注为注册国家 CIDR 集合。
- 本轮只完成官方格式研究和文档，不修改客户端兼容矩阵为 implemented/tested，不生成规则文件，不开放 Raw 发布。

## 2027-01-01：Egern 原生 YAML renderer 第一版实现

- 新增 `tools/generate_egern_rules.py`：canonical GeoSite matcher 映射到 domain_set / domain_suffix_set / domain_keyword_set / domain_regex_set；IPv4/IPv6 CIDR 分别输出 ip_cidr_set / ip_cidr6_set；ASN metadata 输出 asn_set。
- renderer 强制 `public_export_allowed=true` 且 `license_status=approved`；review 或 public export false 的记录 fail-closed。
- ipverse RIR delegated country / network registration country 只能进入带语义命名空间的 CIDR set，不会生成 geoip_set；只有 `ip-geolocation-country` 真实地理定位语义可进入 geoip_set。
- 输出按 namespace / field 分组，值排序去重，YAML 双引号采用 JSON escaping 的合法 YAML 子集；创建嵌套目录并生成确定性文件。
- 新增 8 项 Egern 回归测试，覆盖 exact/suffix 不混淆、注册国家与 GeoIP 分离、true geolocation、ASN、审批门禁、稳定输出、不同语义命名空间。
- Run 53119989265 completed/success，Rules 总测试 15/15（7 attribution + 8 Egern）。
- 当前只完成 renderer 和合成 fixture；未接入真实 Database canonical snapshot，未做 Egern App 版本实测，未生成正式 Raw 产物。

## 2027-01-01：妙思正式接管与阶段 0 基线记录（Rules）

### 授权与分工
- 用户已确认妙思拥有三仓库完整权限并完全接手 GeoSite-GeoIP-Source、GeoSite-GeoIP-Database、GeoSite-GeoIP-Rules，负责日常维护、修复错误与保证项目运行稳定。
- 妙思负责工程执行与总协调；ChatGPT 在阶段门禁、许可证等关键节点独立审查；用户保留许可证风险、批量审批策略、存储迁移、客户端优先级与正式公开发布决策。
- 底线不变：review/restricted 数据不得进入公开分发；技术规则相同不代表许可证允许合并；RIR 注册国家不得冒充真实 IP 地理位置；未经用户批准不得开启公开导出；不得自动批量批准 pending mapping；构建失败保留上一版有效产物。
- 所有修改走独立分支与 PR，不直接推送 main。

### 开发文档规范
- 每次推进必须在本文件用中文详细记录：推进详情、当前进度、是否成功、失败原因与修复方法、后续安排，并附测试结果、提交 SHA 与 CI 记录。
- 状态结论以最新实测为准；旧结论被推翻时必须明确标注作废，不得让新旧数字并存而不说明。

### 当前进度（阶段 0 实测）
- 基线 HEAD：`3f7cb15f2b490b088b5a5a201973b96ce4f47dcf`（main，工作区干净，跟踪文件 19，workflows 1）。
- 已有资产：attribution 生成器与 Egern 原生 YAML renderer（含注册国家与真实 GeoIP 语义隔离、fail-closed 审批门禁）。
- 实测 16 tests 全部通过；README 声称 15/15，文档滞后 1 个用例，列入修复清单。
- 未完成：真实 Database snapshot 接入、客户端实测、正式 Raw 分发；当前无公开产物，阶段 1 产物先不公开。

### 本次推进详情
- 完成接管计划、阶段 0 本地实测与关键计数核对；本 PR 追加本接管记录，作为写入权限验证的第一步。

- 本次推进是否成功：接管记录与阶段 0 基线核验成功；本 PR 仅追加开发文档，不修改代码与数据，不开启公开导出。
- 失败与修复：本次无新增失败。已知问题与修复安排见下文“后续安排”；后续每次失败必须在此记录根因、修复提交与复验结果，未复验不得宣称成功。
- 测试结果：阶段 0 本地实测三仓库合计 270 tests 全部通过（Source 136、Database 118、Rules 16；Python 3.12.3，`python -m unittest discover -s tests`，venv 位于仓库外）。测试以 fixture 为主，全量数据路径仍需阶段 1 对账复现。
- 提交与 CI：基线 HEAD 见下文；本 PR 的提交 SHA 与 CI 结果以 PR 页面为准，合并后在下一次推进记录中回填核对。

### 后续安排
1. 阶段 1：接入 Database 内部 snapshot（仅 v2fly + ipverse，public_export=false），优先复用已有 Egern renderer 打通一种客户端格式；内部模式不得削弱公开门禁，设计理由与语义测试一并记录。
2. 修正 README 测试数为实测 16；补 .gitignore；Actions pin SHA；根目录 LICENSE 待用户决策。
3. 后续依次适配 Mihomo、sing-box 等客户端；Egern 等 iOS 客户端需用户配合真机导入验证后才能标记 tested。
4. 正式 Raw 分发与公开导出须经用户批准后开启。

## 2027-01-01：阶段 1 PR-5 Egern renderer 语义修复

### 推进详情
- 阶段 1 客户端选型：优先复用已有 Egern renderer（官方格式已核验、注册国家与真实 GeoIP 语义隔离已实现），Mihomo 留待阶段 3，避免重复投入。
- 修复 renderer 拍平缺陷：geosite 命名空间由恒定 `geosite` 改为 `geosite/<target_label>`，1,572 个 label 不再合并；`rule_attributes` 非空记录另生成 `geosite/<label>@<attrs>` 变体文件且同时进入 base label 文件（变体为子集，与 v2fly `geosite:<label>@<attr>` 选择语义对应）。
- `label_attribute/logical_context/invert` 非空时失败关闭（v2fly-only 输入恒为空，sing 引入时再设计），不静默丢弃语义。
- asn-metadata 按 semantics 分流：`asn-registration` 与 `asn-origin-metadata` 分开成文件，不再混杂。
- 补校验：CIDR 必须为规范网络地址（strict）且与 address_family 一致；注册国家 country_code 必须为 ISO alpha-2；label/attribute 字符集校验（含 `!cn` 类 label 原样保留）。
- 输入改流式逐行读取；输出逐文件临时文件 + 原子替换，避免半成品。
- 公开门禁不变：`require_publishable` 仍要求 public_export_allowed=true 且 license_status=approved；内部模式在后续 PR 单独实现，不削弱公开路径。

### 当前进度
- 阶段 0 基线与三仓库接管日志 PR #1 已合并；Database 阶段 1 PR-1（canonicalize v2fly-only）已提交。
- 本 PR 为 Rules 阶段 1 PR-5；尚未接入真实 Database snapshot，未生成公开产物，未做 Egern App 真机实测。

### 是否成功、失败与修复
- 本次推进成功：本地全套测试通过（见下）。
- 失败记录：无新增失败。设计审查发现的既有缺陷（label 拍平、attribute 忽略、asn 语义混杂、CIDR/country 校验不足、非原子写）已在本 PR 修复并有回归测试。

### 测试结果
- 本地：`python -m unittest discover -s tests`，21 tests OK（原 16 + 新增 5），Python 3.12.3。
- CI：以本 PR checks 为准；合并后在下一次记录回填核对。提交 SHA 以 PR head 为准。

### 后续安排
1. PR-6：internal 模式门禁 + snapshot 适配层（manifest 校验、来源白名单、INTERNAL_ONLY 隔离），接入 Database 内部 snapshot 全量生成并对账。
2. asn-origin-prefix 逐 ASN 文件约 19 万个，阶段 1 不生成，完整保留在 snapshot 并登记 excluded，阶段 3 决策呈现方式。
3. Egern App 真机导入抽查需用户配合；正式 Raw 分发与公开导出须用户批准。

## 2027-01-01：阶段 1 PR-6 internal 模式与 snapshot 适配层

### 推进详情
- 基线：远端 main `d976542500a9bb4b0af96153a6bcfd53ad1dbb13`（PR #2 Egern renderer 语义修复已合并，21 tests）；本地以远端 main 重新克隆为基线，未整份覆盖旧克隆。
- `tools/generate_egern_rules.py` 新增 `--mode {public,internal}`，默认 public，公开路径逻辑一行不放松：`require_publishable` 仍要求 `public_export_allowed=true` 且 `license_status=approved`，内部记录在 public 模式继续被拒。internal 模式必须同时提供 `--snapshot-manifest`，缺失即失败；无 force/skip 类参数；public 模式携带 manifest 亦拒绝。
- 新增 `tools/build_egern_from_snapshot.py` 适配层：校验 manifest 的 `public_export=false`、`publication_target=internal`；来源白名单仅 `geosite.v2fly.domain-list-community`（MIT）与四个 `geoip.ipverse.*`（CC0-1.0），`license_status` 必须全为 approved，出现 review/restricted/blocked/approved-with-obligations、未知来源或 license 不符直接拒绝；每个 data_file 的 sha256（及登记的 size_bytes/record_count）与 manifest 对账；记录 `public_export_allowed` 若存在必须为 false；canonical 记录校验 `source_snapshots[].license_status` 全 approved 且 `source_family` 在白名单（sing 等拒绝）；geoip 记录的 `source_file_id` 必须能在同来源 source-files 中找到。license 由 manifest 白名单推导，不信任记录自带字段（记录自带非 approved 状态同样失败关闭）。manifest 未知附加字段宽容，只校验必需项与门禁字段，避免跨仓字段演进卡死；data_file role 命名变体（records/source-files/canonical）做归一识别，未知 role 拒绝。
- 产物强制落 `<output-dir>/internal/egern/`，写 `INTERNAL_ONLY.txt`（public_export=false、build_id、来源与 license）、manifest 副本 `snapshot-manifest.json` 与产物清单 `internal-egern-manifest.json`（每文件 value_count/size_bytes/sha256、excluded 计数、geoip_set_generated=false）；拒绝写 dist/、public/、raw/ 路径。写入走 staging 目录 + 原子切换，失败保留上一版产物。
- excluded：`asn-origin-prefix`（全量预期 528,156）与 `country-metadata`（全量预期 491）不出客户端文件，但计数登记于产物清单，并与 manifest `excluded_from_client` 登记值对账，不符即失败。无 `geoip_set` 生成：出现 geoip-country/ip-geolocation 语义即失败；rir-country 与 network-registration-country 注册国家语义隔离保持不变，永不冒充真实地理位置。
- 新增 `.gitignore`：`internal/`、`build/`、`__pycache__/` 等产物目录不进 Git。

### 当前进度
- 阶段 1 PR-5（renderer 语义修复）已合并；本 PR 为 PR-6，internal 双模式门禁与 snapshot 适配层以 fixture 小 snapshot 完成端到端验证。
- 未做全量生成：本地无现成 Database internal snapshot（Database 侧 snapshot 构建同步进行中），全量生成与 §4.2 对账（文件数、excluded 528,156/491、确定性 sha）待 snapshot 就绪后由协调者安排；本记录不宣称全量已跑通。
- 产物先不公开：public_export 恒为 false，未开启公开导出，未批量批准 mapping，sing 保持 review 隔离，未做 Egern App 真机实测。

### 是否成功、失败与修复
- 本次推进成功：本地全套测试通过（见下），fixture 端到端产物、清单、excluded 登记、dist/public/raw 路径拒绝、确定性（两次生成逐文件 sha256 一致）、失败保留上一版均有用例覆盖。
- 失败记录：无新增失败。负例覆盖：internal 无 manifest 拒、public_export=true 拒、publication_target=public 拒、白名单外来源拒、四种非 approved license_status 拒、license 不符拒、data_file sha/record_count 不符拒、记录 public_export_allowed=true 拒、canonical review source_snapshot 与 sing source_family 拒、geoip_set 语义拒、source_file_id 悬空拒、excluded 计数不符拒。

### 测试结果
- 本地：`python -m unittest discover -s tests`，39 tests OK（原 21 + 新增 18），Python 3.12.3。
- CI：以本 PR checks 为准（tools/tests 路径触发 validate workflow）；提交 SHA 以 PR head 为准，合并后在下一次推进记录回填核对。

### 后续安排
1. Database snapshot 就绪后，用适配层做全量内部生成并按设计 §4.2 对账（geosite label/变体文件数、rir/network 命名空间、无 geoip_set、excluded 528,156/491、两次生成 sha 一致）。
2. PR-7 文档收口：CLIENT_COMPATIBILITY/EGERN_FORMAT_SPEC 更新为 internal 已接真实 snapshot（仍 research、未 App 实测）。
3. asn-origin-prefix 呈现方式与公开导出时机仍待阶段 3 与用户批准，不在本 PR 范围。

## 2027-01-01：阶段 1 收口——全量 Egern 生成对账、auxiliary manifest 兼容修复与文档更新（Rules）

### 推进详情
- 回填 PR-6 记录：Rules PR #3（internal 模式+snapshot 适配层，head 5b2e25f）CI Run 53127518153 success，已合并，合并提交 c4d7db6（39 tests）。任务说明中的本地副本路径 `hidden_files/GeoSite-GeoIP-Rules-pr6` 实际不存在，本次以连接器取远端 main c4d7db6 文件为编辑基线，未整份覆盖旧克隆。
- 全量生成（本地工作区磁盘、严禁 /tmp、不进 Git、不公开）：用适配层对 Database 内部 snapshot build_id `20270101-4e4359531611fc91`（manifest public_export=false，Source 数据 commit 750735a81f13f42cc97d17de410604e6f332dc0e）全量生成到 `internal/egern/`，两次（run1/run2）各约 32 秒。输入记录 1,823,899（geosite canonical 122,085 + ipverse 1,701,814）。
- 对账结果（实测，零偏差）：3,433 个 YAML——geosite base 1,858、attribute 变体 607、rir-country 470、network-registration-country 496、asn 2（asn-registration 126,882 值、asn-origin-metadata 97,779 值）；YAML 值合计 1,306,659（geosite base 122,074、变体 11,418、rir-country 250,751、network-registration-country 697,755、asn 224,661）。geosite base 值比 canonical 记录少 11，为同一 label/matcher/value 以不同 attribute 集出现时在 base 集合内去重（变体文件保留区分），非数据丢失。excluded asn-origin-prefix 528,156、country-metadata 491，与 manifest 登记一致；无 geoip_set 文件；产物清单 build_id 与 snapshot manifest 一致，清单每文件 sha256/size/value_count 复核通过。
- 语义隔离：rir-country（238 个国家/地区）与 network-registration-country（253 个）逐文件值集合与各自 semantics 独立复算精确匹配，不串扰；两命名空间前缀值本身重叠 229,944 条属来源数据事实（同一前缀可同时出现在两种注册语义中），不构成串扰证据。geosite 覆盖 1,572 labels，321 个 label 有 attribute 变体，带 attributes 记录 11,418，属性集 9 种（ads 3,998、cn 4,458、!cn 1,142、ads+telemetry 1,504、telemetry 234、cn+telemetry 33、!cn+ads 29、!cn+telemetry 14、!cn+ads+telemetry 6）；matcher 分布 domain_suffix 113,420、domain 8,287、domain_regex 378。
- 确定性：两次生成各 3,436 个文件（3,433 YAML + INTERNAL_ONLY.txt + snapshot-manifest.json + internal-egern-manifest.json），逐文件 sha256 全部一致，目录 diff 为空。
- 文档收口（设计 PR-7 的 Rules 部分）：README、docs/CLIENT_COMPATIBILITY.md、docs/EGERN_FORMAT_SPEC.md 更新为 internal 已接真实 snapshot 全量生成并对账、仍未 App 真机实测、仍 research、未公开无订阅地址；测试数更新为 40。

### 当前进度
- 阶段 1 Rules 侧完成：PR-5 renderer 语义修复、PR-6 internal 模式+适配层（c4d7db6）、本 PR 全量对账+文档收口。Egern 状态保持 research。
- 底线保持：产物 internal 不公开，未开启公开导出，未批量批准 mapping，sing review 数据未进入 snapshot 与产物，注册国家不冒充真实地理位置，失败保留上一版。

### 是否成功、失败与修复
- 本次推进成功：全量生成、对账、确定性与本地测试均通过（见下）。
- 失败与修复：全量生成首跑失败，报错 `data_file geoip/source-snapshots.json references undeclared source None`。根因：Database manifest schema 允许 multi-source auxiliary 文件 `source_id=null`（role `geoip-source-snapshots`），而 Rules 校验要求每个 data_file 的 source_id 必须为已声明来源，且 role 分类未识别 `geoip-source-snapshots`；PR-6 的 fixture 未包含该真实文件形态，故未暴露。修复（本 PR，`tools/generate_egern_rules.py`）：role 分类将 `source-snapshots`/`auxiliary` 归为 auxiliary；source_id=null 仅 auxiliary 允许，records/canonical/source-files 为 null 仍失败关闭，未声明的非空 source_id 仍拒绝。fixture 默认 snapshot 补入真实形态的 `geoip/source-snapshots.json`（source_id=null），新增回归测试 `test_null_source_id_only_for_auxiliary`。修复后全量生成与对账一次通过。未采用「改本地 manifest 副本绕过」的办法，避免伪造对账证据。

### 测试结果
- 本地：`python -m unittest discover -s tests`，40 tests OK（原 39 + 新增 1），Python 3.12.3。
- 全量生成与独立复算对账：见上，零偏差；确定性逐文件 sha256 一致。
- CI：本 PR 含 tools/tests 变更，触发 validate workflow，以 PR checks 为准；提交 SHA 以 PR head 为准，合并后下一次记录回填核对。未完成 CI 前不宣称 CI 通过。

### 后续安排
1. Egern App 真机导入抽查（geosite label 文件、rir-country 文件各一）需用户配合，完成前状态保持 research。
2. 阶段 3：Mihomo/sing-box 适配、asn-origin-prefix 呈现方式决策（逐 ASN/union/asn_set）、公开 Raw 分发（须用户批准公开导出后）。
3. 全程不开启公开导出、不批量批准 pending mapping、sing 数据保持 review 隔离。

## 2027-01-01：根目录 MIT LICENSE（自有代码）

### 推进详情
- 回填：阶段 1 收口 PR #4 已合并（合并提交 7a65dfc），CI validate Run 53131178511 success，本地 40 tests。
- 用户 2027-01-01 决策三仓库根目录采用 MIT LICENSE（版权人 cn-wanmei）。本 PR 为 Rules 添加根目录 LICENSE：MIT 全文（Copyright (c) 2027 cn-wanmei）+ 范围附注——仅覆盖本仓库自有代码与文档；由上游数据生成或衍生的规则数据不被重新授权，仍遵循各自上游许可证与 attribution（以仓库文档与生成的 attribution 文件为准）；license_status=review/restricted 的数据不因本文件获得任何额外权利，本文件不授权任何数据的公开分发。
- 冲突核对：已核对 README 与 docs（CLIENT_COMPATIBILITY.md、EGERN_FORMAT_SPEC.md），许可证表述均为上游数据许可证、attribution 义务与公开门禁（public 模式要求 public_export_allowed=true 且 license_status=approved），无自有代码许可证的既有声明，与新增 LICENSE 无冲突；根目录此前无 LICENSE。
- 本 PR 不修改任何代码、产物与门禁；产物继续 internal 不公开，sing 数据保持 review 隔离，未开启公开导出。

### 当前进度
- Rules 自有代码许可证已明确为 MIT；数据许可证与公开门禁不变。Source/Database 同步添加（Database 随第 1 步子集 19 项批准摘要同 PR 合并）。

### 是否成功、失败与修复
- 本次推进成功，无失败。

### 测试结果
- 本地：本 PR 仅新增 LICENSE 与本记录，无代码变更；本地工作副本 `python -m unittest discover -s tests` 40 tests OK，Python 3.12.3。
- CI：以本 PR checks 为准（LICENSE/DEVELOPMENT_LOG 路径预计无 check runs），不宣称 CI 通过。提交 SHA 以 PR head 为准，合并后下一次记录回填。

### 后续安排
1. Egern App 真机导入抽查需用户配合，完成前状态保持 research。
2. 阶段 3 Mihomo/sing-box 适配与公开 Raw 分发（须用户批准公开导出后）；全程 sing 数据保持 review 隔离。
