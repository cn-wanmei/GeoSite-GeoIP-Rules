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
### 本次目标
将 Source manifest 许可状态与 Rules 发布条件衔接，阻止未审核数据进入公开 Raw 订阅。

### 实际变更
新增 `docs/MANIFEST_PUBLICATION_GATE.md`：
- 每个规则条目必须追溯至 file-level manifest。
- 只允许 approved 或履行全部义务的 approved-with-obligations 输入。
- review/restricted/blocked 输入阻止整个派生产物进入默认公开目录。
- 多来源合并按最严格输入状态确定最终状态。
- GeoLite2、Tor、Cloudflare、Google、AWS、Fastly、Telegram 当前不得默认公开。

### 验证结果
新增文档已写入并通过 GitHub Tree 回读验证。该门禁目前是规范文档，不代表自动化 CI 已部署。

### 未完成
客户端适配器、Egern 格式验证、格式兼容性测试、发布 workflow、Raw 产物和订阅链接均未实现。

### 下一步
等待 Database 输出包含许可状态的固定版本数据，再按客户端逐项实现适配器与发布门禁测试。
