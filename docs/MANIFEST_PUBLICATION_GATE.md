# Manifest 许可门禁规范

Rules 只能消费 Database 输出中明确标记可公开分发的固定版本。

## 发布前检查

- 每个规则条目均能追溯至 file-level source manifest。
- 所有上游输入的许可状态均为 `approved` 或已履行全部义务的 `approved-with-obligations`。
- 不允许包含 `review`、`restricted`、`blocked` 输入。
- 多来源合并时按最严格输入状态决定产物状态。
- 署名、许可证链接、ShareAlike、下游合同义务和数据删除期限均有可执行策略。
- 任何客户端格式转换不得丢弃 provenance 和许可审计报告。

## GeoLite2 与官方 Feed

GeoLite2 当前为 restricted；Tor、Cloudflare、Google、AWS、Fastly、Telegram 官方 IP Feed 当前为 review。除非 Source 更新许可证据并明确放行，否则不得出现在默认公开 Raw 订阅文件中。

## 当前状态

这是发布门禁规范，不代表 CI 已部署。自动化检查、客户端适配器和 Raw 文件仍未实现。
