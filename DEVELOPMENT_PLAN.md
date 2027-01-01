# 开发规划

最后更新：2026-12-31

## 阶段路线

### P0：输入与授权门禁
- 接收 Database 固定版本 manifest。
- 校验来源、schema、校验和和 redistribution 状态。
- 阻止未获准数据进入公开产物。

### P1：客户端规范核验
- 逐一核实客户端官方文档、版本、规则语义和限制。
- 建立格式规范、能力矩阵和测试样例。
- Egern 必须单独核验并建立回归测试。

### P2：适配器实现
- GeoSite 与 GeoIP 适配器分离。
- 每个客户端独立转换、独立校验。
- 不支持的语义必须报告，不得静默丢弃。
- 文件名和扩展名遵循客户端真实规范。

### P3：自动构建与测试
- 固定 Database 输入版本。
- 临时生成所有产物。
- 执行语法、语义、数量、空文件和差异测试。
- 全部强制检查通过后才更新正式目录。

### P4：Raw 分发
- 组织清晰稳定的目录和索引。
- 提供 main 地址与 commit SHA 固定地址。
- 生成 manifest、校验和与构建报告。

## 验收原则

每个客户端适配器必须有规范依据、测试样例和已知限制说明。不能仅更换文件扩展名就宣称兼容。


## DB-IP Lite attribution 传递
- [x] 建立 `docs/ATTRIBUTION_CONTRACT.md`，定义 CC BY 4.0 DB-IP Lite 署名、许可链接、各客户端文件与 Raw sidecar 的履行要求。
- [x] 更新 Manifest publication gate 和 GitHub Raw 分发规范，要求逐目标 obligation coverage 验证。
- [x] 建立 schemas/attribution-manifest.schema.json（1.0.0），约束来源、目标产物和逐项 obligation evidence。
- [x] 建立 tools/generate_attribution.py，确定性生成 ATTRIBUTION.md 与 attribution.json；pending/blocked、缺失 evidence_ref、未登记目标均失败关闭。
- [x] 增加 DB-IP 合成 fixture、合成 evidence refs、7 项单元测试和 .github/workflows/validate-attribution.yml。
- [x] 首次 CI Run 52959052498 已读取并登记失败根因（合成 manifest 漏登记 Web target）；已修复 fixture（commit f8aed694fb00d5b58c6d75e78df13de536625b13）。
- [x] 修复后 Run 52959293437 / Job 163967912994 success；sidecar 生成成功，7/7 tests passed。
- [ ] 尚未实现客户端文件署名注入、Database 真实 manifest ingestion、各客户端语法测试和 Raw 发布；公开分发继续关闭。


## CI 历史审计与后续适配器边界（2026-12-31）
- [x] 审计本仓库全部 2 次 Actions runs：1 次历史失败已由修复后成功运行闭环。
- [x] 确认失败 fixture 的 web target 登记缺失，修复后 7/7 tests passed。
- [x] 复核 Source 全量 CI 失败审计报告，详见 Source 根目录 CI_FAILURE_AUDIT.md。
- [ ] 接入 Database 真实 input manifest，并传递 source snapshot / obligation IDs。
- [ ] 实现客户端规则文件内 attribution 注入和逐目标证据核验。
- [ ] 单独实现 Egern 适配器和官方语法/语义测试。
- [ ] 实现其余客户端适配器与 GitHub Raw 发布门禁；不使用 GitHub Release 或 Pages。

当前 CI 不代表真实 DB-IP attribution 已完成，也不代表任何客户端产物已可公开分发。


## 2027-01-01：三仓库状态复核
- [x] 核验 Rules main HEAD：\`383e9fb2443684f62b0005c80c51d804f397e0b2\`。
- [x] 核验 Rules Actions：2 次，1 success / 1 historical failure；最新 Run 52959293437 success，7/7 tests。
- [x] 核验 Database：63 次，45 success / 18 historical failure；最新 canonical candidate Run 52990324520 success，92/92 tests。
- [x] 核验 Source：238 次，142 success / 96 historical failure；八个 workflow 最新运行均成功。
- [ ] 仍未接入 Database 正式生产 snapshot；2,032 个 label mapping 均为 candidate-review，approved=0。
- [ ] 客户端文件内 attribution、Egern 适配器及语法测试、其他客户端适配器、GitHub Raw 正式发布均未实现。
- [ ] DB-IP Lite attribution obligation 必须在每种真实客户端输出和 Web 目标逐项履行后，才可开放对应公开产物。


## 2027-01-01 追加：Database mapping review queue CI
- [x] Rules 侧确认 Database main HEAD：\`49f3f17f462483793ebfa51f5c8e6069ee46c920\`。
- [x] Database Actions 当前 65 次：46 success / 18 historical failure / 1 in_progress；Run 53088664322 manifest validation success。
- [ ] Database Build Run 53088664433 仍 in_progress；完成后需复核 review queue artifact 与 2,032 条队列记录。
- [ ] Rules 仍未接收正式 Database snapshot；客户端适配器、Egern 语法测试、正式 Raw 分发均未实现。


## 2027-01-01 最终状态：Database mapping review queue
- [x] Database Actions 65 次：47 success / 18 historical failure / 0 in_progress。
- [x] Run 53088664433 / Job 164394881169 success，99/99 tests。
- [x] 2,032 条 mapping review queue 已生成：exact-set 1,401 / partial-overlap 521 / disjoint 110；approved=0。
- [x] Artifact 18380389283；所有记录 public_export_allowed=false。
- [ ] Rules 仍未接入正式 Database snapshot；Egern 和其他客户端适配器、语法测试、Raw 分发均未实现。


## 2027-01-01 最终 Database CI 计数复核
- [x] Database Actions 全部 67 次：49 success / 18 historical failure / 0 in_progress。
- [x] Build canonical GeoSite candidate workflow 11 次（7 success / 4 failure）。
- [x] Validate Database manifest workflow 33 次（26 success / 7 failure）。
- [x] 最新 Build Run 53088664433 success，99/99 tests；mapping review queue 2,032 项完整验收。
- [ ] Rules 仍未接入正式 Database snapshot；客户端适配器、Egern 语法测试、Raw 分发仍未实现。

## 2027-01-01：Egern 官方格式核验

- [x] 核实 Egern 原生 YAML 规则集字段、主配置 rule_set 引用与 update_interval。
- [x] 明确 domain / suffix / keyword / regex / wildcard、geoip、IPv4/IPv6 CIDR、ASN 的初始映射。
- [x] 明确 Rule Set OR 语义和 GeoIP registration-country 与 true geolocation 的禁止混用。
- [ ] 编写 Egern 适配器、fixture、CIDR / 域名边界 / ASN 测试。
- [ ] 在指定 Egern App 版本中实测导入与运行；完成前状态保持 planned/research，不标记 tested。

## 2027-01-01：Egern renderer 第一版

- [x] 新增 Egern YAML renderer，覆盖初版 GeoSite matcher、CIDR、ASN set。
- [x] fail-closed：仅 public_export_allowed=true 且 license_status=approved 的记录可输出。
- [x] 8 项 Egern 语义测试；Run 53119989265 success，Rules 全套 15/15 tests。
- [ ] 接入 Database 已批准 canonical snapshot 与 GeoIP normalized records。
- [ ] 在指定 Egern App 版本实测 rule_set YAML 文件；未完成前不标记 tested、不发布 Raw。

## 2027-01-02：文档治理与当前状态（取代上方过期「当前」表述）

上方各节为按日期追加的历史计划与当时状态，其中「未接入 snapshot、适配器未实现、approved=0」等表述已被后续推进取代；当前真值以 README「当前状态（2027-01-02，单一事实源）」为准，要点：

- 上游 Database mapping active 1,987、pending 45，内部合并 snapshot 190,553 条（public_export=false、sing review）；本仓库产物只消费 approved 基础 snapshot。
- 阶段 3（Mihomo/sing-box/Egern）与阶段 4（Surge/Shadowrocket/Quantumult X/Loon/V2Ray/Xray）内部适配已完成，九客户端全量对账；iOS 深化已落地，未真机保持 research。
- 根目录 MIT LICENSE 已落地（仅自有代码/文档，规则数据遵循上游）；公开导出与 Raw 分发关闭，无订阅地址，开启须用户单独批准。
- 本地 69 tests OK（2027-01-02 PR #9 合并时）。
