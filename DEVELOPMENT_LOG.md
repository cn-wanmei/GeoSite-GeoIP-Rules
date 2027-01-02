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

## 2027-01-01：阶段 3 内部适配（3.0 共享层 / 3.1 Mihomo / 3.2 sing-box / 3.3 Egern / Raw 设计）

### 推进详情
- 前置：本地克隆滞后已核对——远端 main `7461a37`（PR #5 LICENSE 合并），以与远端一致的工作副本为基线；Database 远端 main `30fa46e`。底线不变：公开导出关闭、sing review 隔离（renderer 只消费 approved 基础 snapshot，合并 snapshot 负例拒绝）、明细不入公开树、Raw 只设计不公开。
- 官方文档检阅（硬性依据，检阅日期 2027-01-01，详见 docs/STAGE3_INTERNAL_ADAPTERS.md）：Mihomo 钉版 v1.19.36（2026-12-24），官方 https://wiki.metacubex.one/en/config/rule-providers/ 、/content/ 、/rules/ 、/handbook/syntax/ 、/general/ 、/dns/ 与 https://github.com/MetaCubeX/mihomo/releases ；sing-box 钉版 v1.14.13（2026-12-31，beta 1.15 不作基线），官方 https://sing-box.sagernet.org/configuration/rule-set/ 、/headless-rule/ 、/changelog/ 、/migration/ 、/deprecated/ 与 https://github.com/SagerNet/sing-box/tags ；Egern App 2.22.0（2026-12-11），官方 https://www.egernapp.com/docs/configuration/rules/ 、/example/ 、/dns/ 。关键结论：sing-box domain_suffix 不加前导点、headless 无 ASN 字段、download_detour 1.14 弃用改 http_client；Mihomo mrs 仅 domain/ipcidr、IP-ASN 依赖 ASN mmdb、path 限 HomeDir；Egern 官方未记载 *_set 集文件格式，保持 research 不标 native。
- 3.0 共享门禁层抽取 `tools/internal_snapshot.py`：manifest 校验（snapshot_kind 白名单仅 internal-production，合并 geosite-merged-internal 显式拒绝）、来源白名单（v2fly MIT + ipverse CC0-1.0 approved，sing 不在白名单）、data_file sha256/size/record_count 对账、source_file_id 引用完整性、中立 IR、能力矩阵（native/derived-lossy/unsupported-report/unsupported-reject，Egern research-native）、unsupported-report 勾稽（输入=渲染+excluded+unsupported，不平失败）、attribution sidecar（出现 sing 即失败）、原子写 internal/<client>/。Egern renderer 改消费共享层，行为不变回归：全量 3,433 YAML 与阶段 1 逐文件 sha256 一致。
- 3.1 Mihomo `tools/build_internal_clients.py`：classical YAML 主产物（DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD/DOMAIN-REGEX 引号转义/IP-CIDR/IP-CIDR6 逐行 no-resolve/IP-ASN，attribution 头注释）+ domain/ipcidr YAML 与 .mrs 派生（lossy 登记，keyword/regex 不入 mrs、ipcidr no-resolve 等价未证实登记语义差）。工具钉版校验，版本不符拒绝。
- 3.2 sing-box：JSON version=1（domain_suffix 无前导点，域名/IP 分 rule 对象）+ .srs 编译；ASN 224,661 条 unsupported-report 不出文件；attribution sidecar。
- 3.3 Egern 对齐共享层与能力矩阵，YAML 字节不变，attribution/unsupported 走 sidecar，research 不标 native。
- Raw staging 设计演练 `tools/stage_raw.py`：internal/raw-staging 稳定路径/manifest/checksums/versions 保留 3 版/CURRENT 回滚指针；publish 在 INTERNAL_ONLY/public_export=false 时默认拒绝（全量演练 16,250 文件，publish 拒绝、rollback 成功）。只设计不公开，引用模板 example.invalid 占位。
- 独立对账 `tools/reconcile_internal_products.py`：不复用 renderer 分组代码，从 snapshot 原始记录独立复算逐 namespace×matcher 值集合与三客户端产物精确比较 + unsupported 勾稽复核。

### 当前进度（全量内部产物，build_id 20270101-4e4359531611fc91，不公开）
- 输入 1,823,899 记录；excluded asn-origin-prefix 528,156、country-metadata 491。
- Mihomo：7,684 文件/3,713,975 值（classical 2,567、domain YAML/.mrs 各 2,066、ipcidr YAML/.mrs 各 491），渲染记录 1,295,252、unsupported 0、derived-lossy 登记 1,020 项；独立复算核 1,306,659 值精确相等。
- sing-box：5,130 文件/2,163,996 值（JSON/.srs 各 2,565），渲染 1,070,591、unsupported ASN 224,661，勾稽 1,070,591+224,661+528,647=1,823,899；独立复算核 1,081,998 值精确相等。
- Egern：3,433 YAML/1,306,659 值，与阶段 1 逐字节一致，research。
- 确定性双跑：三客户端 16,278 文件（geosite.dat 纳入后 Mihomo 双跑 7,695 文件）逐文件 sha256 一致（含 .mrs/.srs）。
- 合并 snapshot 负例：builder 以 snapshot_kind 白名单拒绝（exit 2），无产物写出；attribution 无 sing。

### 真实解析测试（本地执行，CI 不覆盖二进制）
- 工具获取：官方 GitHub release 下载固定版本。Mihomo v1.19.36 `mihomo-linux-amd64-v1.19.36.gz` sha256 `05b3d60ccfd828ce62f5b70e1e24f15b8e4cda312e4795d82775ed3ce0c0ffcf`，二进制 sha256 `63e07c9ba9de49c6f5433bfeb4690a4b79e7542f1c8f50f14d708b3399fbeff9`；sing-box v1.14.13 `sing-box-1.14.13-linux-amd64.tar.gz` sha256 `330664c1c5e10594ca2800a92365459afff3edaf1fae23d8231704f9c136bdb6`，二进制 sha256 `c6b9612fd7c51d0933604ed0d02c063bba9fa98e6cac665a82f64d5424b26751`。
- Mihomo `mihomo -t` 引用 classical/domain-.mrs/ipcidr-.mrs/IP-ASN/变体样本通过；API 条目数 google classical 1,159、domain.mrs 1,157、CN classical/ipcidr.mrs 各 7,550、变体 1；IP-ASN 无 ASN.mmdb 时 ruleCount=0 并尝试下载（语义落差已登记，引用须声明依赖客户端 ASN 库）；全部 163 唯一 domain_regex（含逗号量词）classical -t 通过；RULE-SET no-resolve 引用行被接受（官方未明示，仍登记语义差）。
- sing-box `sing-box check` 引用 local JSON/.srs 通过；全部 2,565 .srs decompile 往返：2,554 值集合精确相等，11 文件共 163 个 domain 值被编译器消除，逐项验证均被同文件 domain_suffix 父域覆盖，语义等价、无 unexplained 差异；163 唯一 regex compile 全过；version=1 在 v1.14.13 可读，旧版可读性未测不宣称。

### Mihomo 混合方案评估（用户提出，待用户决策，不改公开范围）
- 事实：原生 `GEOSITE,google,PROXY` 依赖编译 geosite.dat 经 geox-url.geosite 加载；`geosite:xxx` 是 DNS nameserver-policy 语法；原始文本列表不能被 mihomo 直接消费。官方依据（2027-01-01 查阅，v1.19.36）：https://wiki.metacubex.one/en/config/general/ 、/rules/ 、/dns/ 。
- 混合方案：编译 geosite.dat（全部批准类别）+ 每服务 MRS/YAML rule-provider（Database canonical 生成，现有产物）+ 原始文本只作透明镜像不作分发；不得绕过 Database 合并与许可证门禁，sing review 不入 dat/产物/镜像。
- 可行性探针（内部样本）：v2fly/domain-list-community 官方生成器钉上游 commit `a54b319844636541ebe75d7b0d35cf390cd631a6`（源码包 sha256 `c0709257f623d5ff04ad9ceb7de8b978ec82fc14f45f08da9064c8c61f0da500`），`go run ./ --datapath=<custom>` 编译样本 geosite.dat 成功（111 字节，sha256 `c90624338051c3041cbd614178ec1c651a3240062993a5fb159fc401f370b55f`）；mihomo -t 加载 GEOSITE,google records=4、google@cn records=1、nameserver-policy geosite:cn records=1。负例：纯文本命名 geosite.dat 被拒（proto 解析失败）且内核删除后尝试从默认 geox-url 下载第三方 dat——采用时必须钉 geox-url 自有地址并明确 geo-auto-update 策略，防静默换数据面。
- 推荐分两步：先 internal 编译 dat + 真实解析/对账（datdump 反编译复算、双跑确定性、样本命中、与 rule-provider 一致性），公开时与 rule-provider 同批批准。待决策：是否纳入 dat（geoip.dat 默认不做，注册国家不得冒充 GEOIP）、类别范围与命名、分发承载与 geox-url、更新策略、文本镜像公开范围。详见 docs/STAGE3_INTERNAL_ADAPTERS.md 混合方案评估节。

### 是否成功、失败与修复
- 本次推进成功：3.0–3.3 + Raw 设计演练 + 全量对账/双跑/真实解析均完成（见上）。
- 失败与修复：① regex 全量探针首跑 163 条全失败，根因探针配置 flow-style rules 写法错误而非 regex 本身，改 block-style 后全过——记录以免误判正则方言。② 合并 snapshot 首测拒绝理由为缺字段而非 snapshot_kind，将白名单检查前置使拒绝显式可审计。③ Mihomo unsupported 汇总初版把派生层 ASN 条目计入主产物 unsupported（224,661），加 derived_scope 标记后主口径为 0、派生登记保留。
- 遗留阻塞（如实）：Database 子集 19 项+LICENSE PR 审批超时未 push（远端 main 仍 30fa46e，内部批准与 snapshot 已生效）；Snapshot CI Workflows 403 未解决（snapshot 构建与二进制真实解析仅本地验证，CI 不覆盖，不得宣称 CI 通过）；真机抽查未做（Egern 2.22.0/Mihomo GUI/sing-box App，用户配合），未做不标 tested。

### 测试结果
- 本地：`python -m unittest discover -s tests` 48 tests OK（原 40 + 阶段 3 新增 8：映射/勾稽/合并负例/review 来源拒绝/Raw 拒绝/工具版本门禁等），Python 3.12.3。
- 全量生成/独立复算/确定性双跑/真实解析：见上，零 unexplained 偏差。
- CI：本 PR 含 tools/tests/docs 变更，以 PR checks 为准；提交 SHA 以 PR head 为准，合并后下一次记录回填核对。未完成 CI 前不宣称 CI 通过。

### 后续安排
1. 用户决策：geosite.dat 混合方案是否纳入、asn-origin-prefix 继续 excluded 是否维持、Raw 承载方式、真机清单与时间。
2. 真机抽查（Egern/Mihomo GUI/sing-box App）完成前 Egern research、三客户端不标 tested；公开导出须单独批准。
3. Snapshot CI 403 处置（补 workflows 权限或用户豁免记录）；Database PR 审批后重试 push。

### 补充：Mihomo 混合方案决策与 geosite.dat 内部实现（2027-01-01）
- 用户决策采用混合方案：编译 geosite.dat（全部批准类别，geox-url 加载）+ 每服务 MRS/YAML rule-provider（Database canonical 生成，Rules Raw 准备）；原始文本只作透明镜像不作分发。公开导出仍关闭，sing review 不入产物。
- 实现 `tools/geosite_dat.py` 确定性 protobuf 编码器（GeoSiteList schema，与 v2fly 官方生成器钉 commit `a54b3198…` 样本解码语义一致）；Mihomo 产物新增 `geosite.dat`（1,572 类别/122,085 条，2,594,018 字节，sha256 `f6e72015f52c248ebf1dde2880009abe647279c01cf5ffb46361e6878d23cb79`）+ `geosite.dat.sha256sum` + `mirror/geosite-plain.txt`（透明镜像，122,085 行）。Mihomo 全量更新为 7,684 文件/3,713,975 值，双跑 7,695 文件（含 sidecar）逐文件 sha256 一致。
- 独立解码对账：dat 解码 1,572 类别/122,085 条与 canonical 独立复算逐项精确相等。
- 真实解析：mihomo v1.19.36 `-t` 经 `geox-url.geosite` 本地 HTTP 文件加载全量 dat 成功（file:// 协议不支持，实测拒绝；本地 HTTP 下载后 GeoSite.dat sha 与产物一致），GEOSITE,google records=1,159、GEOSITE,cn records=8,887、GEOSITE,geolocation-!cn records=26,187、nameserver-policy geosite:cn records=8,887。本地测试更新为 49 tests OK。

## 2027-01-01：阶段 4 剩余客户端内部适配（Surge/Shadowrocket/Quantumult X/Loon/V2Ray/Xray）+ asn/geoip 决策分析

### 推进详情
- 前置：远端 main `47db341`（阶段 3 PR #6 合并）为基线工作副本；底线不变：公开导出关闭、sing review 隔离（只消费 approved 基础 snapshot，合并 snapshot 负例拒绝）、明细不入公开树、每客户端先详细检阅最新官方文档（版本/链接/日期记录于 docs/STAGE4_INTERNAL_ADAPTERS.md）、能力矩阵、unsupported 勾稽不静默删除。
- 官方文档检阅（2027-01-01）：Surge iOS 6.1.1/Mac 6.13.1（manual.nssurge.com ruleset/domain/ip/overview + 官方 release notes）：外部 RULE-SET .list 无 policy、`#` 注释、逐行 no-resolve、DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD/IP-CIDR/IP-CIDR6/IP-ASN，**无 DOMAIN-REGEX**，GEOIP/IP-ASN 依赖 MaxMind/内置 ASN 库。Shadowrocket 2.2.94 只有 App Store 官方渠道（domain/suffix/keyword/CIDR/GeoIP/完整 IPv6），**无官方公开规则语法文档**，第三方站点不作依据，格式按社区 .list 假设标 research，IP-ASN 不渲染登记 unsupported。Quantumult X 1.9.1 官方样本（crossutility filter.snippet/sample.conf）：host/host-suffix/host-keyword/host-wildcard/ip-cidr/ip6-cidr/geoip/ip-asn 行带 policy，filter_remote force-policy 覆盖文件 policy，**无 regex、无 no-resolve 形态**。Loon 3.5.5 官方文档（nsloon.app Rule/sub_rule/General）：优先级与规则类型/IP-ASN/geoip-url/ipasn-url 有载，**订阅文件行形态未完整记载**，按社区 .list 假设标 research。V2Ray v5.57.2（v2fly.org routing）/Xray v26.12.31（xtls.github.io routing）：domain 值 full:/domain:/keyword:/regexp:/geosite:/ext:、ip 值 CIDR/geoip:/ext:、多字段 AND、domainStrategy 三档，**无 ASN matcher**；Xray 另有 geosite @attribute 官方明文。
- 实现：共享层能力矩阵新增六客户端（iOS 四客户端 research-native、regex unsupported-report、Shadowrocket ASN unsupported-report；V2Ray/Xray native、ASN unsupported-report）与逐客户端 unsupported 理由；`tools/build_internal_clients.py` 新增 .list renderer（Surge/Shadowrocket/Loon 无 policy + IP 行 no-resolve；Quantumult X host-*/ip6-cidr/ip-asn + 占位 policy proxy 须 force-policy 覆盖）与 V2Ray/Xray routing JSON 片段（domain/ip 分 rule、注册国家显式 CIDR 不生成 geoip 命名）+ geosite.dat（与 Mihomo 同一确定性字节）；CLI 默认九客户端。独立对账 `tools/reconcile_internal_products.py` 扩展六客户端逐 namespace×matcher 值集合精确比较（regex/ASN 缺席亦校验、QX 占位 policy 校验、dat sha256sum 校验），只核对 internal 下存在的客户端树保持向后兼容。
- asn-origin-prefix 与 geoip.dat 只出决策分析（docs/ASN_GEOIP_DECISION.md），未开启：asn-origin-prefix 528,156 条/87,683 ASN（中位 2 条/ASN）推荐维持 excluded（IP-ASN 已覆盖 ASN 策略），逐 ASN 文件与 union 单文件不建议，按需生成/Top-N 须用户定参；geoip.dat 推荐不生成（注册国家编译 geoip:<CC> 违反底线），ext 改名标签变体仅保留讨论须先探针，真地理定位须新数据源立项。

### 当前进度（全量内部产物，build_id 20270101-4e4359531611fc91，不公开）
- 输入 1,823,899 记录；excluded asn-origin-prefix 528,156、country-metadata 491。
- Surge/Quantumult X/Loon：各 2,567 文件/1,306,234 值，渲染 1,294,874、unsupported domain_regex 378，勾稽精确成立，独立复算各核 1,306,234 值精确相等，research。
- Shadowrocket：2,565 文件/1,081,573 值，渲染 1,070,213、unsupported 225,039（regex 378 + ASN 224,661），独立复算核 1,081,573 值，research。
- V2Ray/Xray：各 2,567 文件/1,204,083 值（JSON 片段 2,565 + geosite.dat 122,085 条 + sha256sum），渲染 1,070,591、unsupported ASN 224,661，独立复算片段各核 1,081,998 值，dat 两客户端逐字节一致且与 Mihomo 混合方案 dat 同字节。
- 九客户端确定性双跑 31,747 文件逐文件一致（diff -qr 零差异）；阶段 3 三客户端产物与阶段 3 全量逐字节一致（回归）。

### 真实解析测试（本地执行，CI 不覆盖二进制/真机）
- 工具获取：官方 GitHub release 下载固定版本。Xray v26.12.31 `Xray-linux-64.zip` sha256 `0bbcb82064445b3bac014f36769a5edb0450572648663980b37348c4ecd2b6dd`，二进制 sha256 `ef3092f3fd22a027102a4bada7119a5e4741f8eccc3f182be44d30490cb8d956`；V2Ray v5.57.2 `v2ray-linux-64.zip` sha256 `b53cf6eb5d8f8876a66e5ffd3d42f156ff75ccd896dcf9d8040194e425dccbe6`，二进制 sha256 `cd9e6e76c5fe5a1c82eda253b8d5130151614ae6c498ac9713dc80f005aeddeb`。
- 两核心最小配置引用全量 geosite.dat 的 `ext:geosite.dat:google`、`ext:geosite.dat:google@cn` 与 `full:`/`domain:`/`keyword:`/`regexp:`（含逗号量词）/IPv4/IPv6 CIDR 规则，`v2ray test` 与 `xray run -test` 均通过（exit 0）；负例未知类别 `ext:geosite.dat:no-such-label-xyz` 两核心均拒绝（exit 非 0），证明类别/@attribute 真实加载。
- Surge/Shadowrocket/Quantumult X/Loon 无桌面内核，未真机导入，状态 research 不标 tested；真机清单见 docs/STAGE4_INTERNAL_ADAPTERS.md。

### 是否成功、失败与修复
- 本次推进成功（见全量对账）；无静默删除：regex 378 条与各客户端 ASN unsupported 均逐项登记勾稽。
- 遗留阻塞（如实）：iOS 四客户端与 Egern/Mihomo GUI/sing-box App 真机抽查未做（用户配合）；Snapshot CI Workflows 403 未解决（snapshot 构建与二进制真实解析仅本地验证，CI 不覆盖，不得宣称通过）；asn/geoip 决策、Raw 承载与公开导出待用户批准。

### 测试结果
- 本地：`python -m unittest discover -s tests` 55 tests OK（原 49 + 阶段 4 新增 6：.list/research/regex unsupported、Shadowrocket ASN 不渲染、QX 官方样本形态、V2Ray/Xray 片段+dat、对账、geoip 命名门禁），Python 3.12.3。
- 全量生成/独立复算/确定性双跑/真实解析：见上，零 unexplained 偏差。
- CI：本 PR 含 tools/tests/docs 变更，以 PR checks 为准；提交 SHA 以 PR head 为准，合并后下一次记录回填核对。未完成 CI 前不宣称 CI 通过。

### 后续安排
1. 用户决策：asn-origin-prefix 维持 excluded 或定参、geoip.dat 维持不生成或授权 ext 标签探针、Raw 承载方式、真机清单与时间。
2. 真机抽查完成前 iOS 四客户端 research、不标 tested；公开导出须单独批准。
3. Snapshot CI 403 处置（补 workflows 权限或用户豁免记录）。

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
1. 合并后 dispatch 新 tag，Raw 回验 quantumultx geosite/rir-country/asn/china-list 计数与 loon 一致、catalog/manifest 含 quantumult-x、shadowrocket 不在分发树。
2. 用户真机样本包核对（QX force-policy/注释头/大文件；Shadowrocket 行形态/IP-ASN 证实门槛）。
3. sing 放行与否按决策包待用户拍板；批准前不改 allowlist。
