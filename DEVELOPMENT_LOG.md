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
