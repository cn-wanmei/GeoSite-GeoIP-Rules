# Manifest 许可门禁规范

Rules 只能消费 Database 输出中明确标记可公开分发的固定版本。

## 发布前检查
- 每个规则条目必须追溯至 file-level source manifest。
- 所有上游输入许可状态均为 `approved` 或已履行全部义务的 `approved-with-obligations`。
- 不允许包含 `review`、`restricted`、`blocked` 输入。
- 多来源合并时按最严格输入状态决定产物状态。
- 署名、许可证链接、ShareAlike、下游合同义务和数据删除期限均有可执行策略。
- 任何客户端格式转换不得丢弃 provenance 和许可审计报告。

## Git 与非 Git 上游
- Git 数据源必须固定 commit 和文件 blob SHA。
- 非 Git 官方 Feed 可以用 captured_at、ETag/Last-Modified 与下载内容 SHA256 固定快照；缺少内容 SHA256 的记录不能作为可发布输入。
- HTTP Feed 的公开可访问性不等于允许再分发；许可状态 review 时禁止进入默认 Raw 文件。

## 当前限制
GeoLite2 当前为 restricted；Tor、Cloudflare、Google、AWS、Fastly、Telegram 等官方 IP Feed 当前为 review。除非 Source 更新许可证据并明确放行，否则不得出现在默认公开 Raw 订阅文件中。

## 当前状态
Rules 已部署 attribution sidecar 的合成 CI 校验（首次 Run 52959052498 因 fixture 漏登记 Web target 失败；修复后 Run 52959293437 success，7/7 tests）。当前尚未实现 Database 数据消费、客户端适配器、Egern 格式验证、完整公开发布 workflow 或 Raw 产物。


## 带义务许可源的强制署名检查

对每个 `approved-with-obligations` 输入，必须执行 `docs/ATTRIBUTION_CONTRACT.md` 中的产物级义务覆盖检查。不能只确认 Database manifest 中存在 attribution 字段；必须证明每个目标客户端文件和 Raw 分发版本均有适当署名/许可证链接，Web 展示场景还必须验证对应页面上的链接。存在 pending/blocked obligation 时整个目标构建失败。
