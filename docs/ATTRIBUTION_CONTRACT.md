# 署名与下游许可义务契约

## 1. 目标

所有 Rules 产物必须将 Source/Database 的许可义务完整传递到具体客户端文件、Raw 分发目录和相关网页。许可状态 `approved-with-obligations` 不是“无条件可发布”；只有所有适用义务均有可验证的履行证据，产物才可进入公开发布。

## 2. DB-IP Country Lite 当前要求

Source 当前对 DB-IP Country Lite 的状态为 `approved-with-obligations`，许可为 CC BY 4.0。Source Catalog 记录的署名文本为：

> IP Geolocation by DB-IP — https://db-ip.com

许可链接：<https://creativecommons.org/licenses/by/4.0/>

必须遵守：
- 在数据使用或分发时明确署名 DB-IP.com。
- 保留许可证与来源链接。
- Web 应用在展示或使用该数据库结果的页面提供指向 <https://db-ip.com> 的链接。
- DB-IP 付费版与 Lite 版条款不可混用。

## 3. 产物级履行策略

每个 Rules build 必须生成 `ATTRIBUTION.md` 和机器可读的 `attribution.json`，逐项记录 source_id、snapshot_id、license、attribution_text、license_url、obligation_ids、covered_artifacts 和 verification_status。

客户端文件处理原则：
- 支持注释头的 TXT / Surge / Clash / Mihomo 等格式：在不破坏客户端语法的前提下加入署名和许可证链接注释，并执行真实解析测试。
- JSON / YAML 等支持元数据或注释的格式：在规范允许的字段中写入署名；不得随意增加客户端不认识的字段破坏 schema。
- 不支持注释或元数据的二进制/专有格式：必须提供与产物绑定的 attribution sidecar，并逐格式确认这种呈现方式是否满足适用许可；未经确认不得公开发布。
- GitHub Raw 分发目录必须将 attribution 文档、机器可读 manifest 和对应规则文件一起版本化，不能只在 README 或项目主页写一次而忽略独立下载文件。
- Web UI / 在线规则查看页面凡展示或使用 DB-IP 数据结果，必须在对应页面可见 DB-IP 链接；仅在全站页脚或无关页面放置链接不视为已完成验证。

## 4. 发布门禁

每个 `approved-with-obligations` 输入都必须有 obligation coverage records：
- `obligation_id`
- `source_id` / `snapshot_id`
- `required_action`
- `target_artifacts`
- `evidence_path`
- `verification_status`（pending / verified / blocked）

只要存在 pending 或 blocked，或者某个输出文件未被覆盖，整个对应发布目标必须失败关闭。不能通过手动覆盖、警告或仅生成 sidecar 来绕过。

## 5. 状态边界

- 本契约的第一阶段已落地：attribution manifest Schema、sidecar generator、合成 fixture、单元测试和 CI workflow（Run 52959293437 success，7/7 tests）。当前只生成 ATTRIBUTION.md / attribution.json，不代表已实现客户端文件内注入。
- Rules 当前没有 Database ingestion、客户端适配器、Egern 语法测试或 Raw 发布 workflow。
- DB-IP 公开分发在所有目标格式完成并验证署名前继续关闭。
- 任何 review / restricted / blocked 输入仍不得进入默认公开产物。
