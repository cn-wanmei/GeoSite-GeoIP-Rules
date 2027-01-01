# GitHub Raw 分发规范

## 地址策略

正式产物使用仓库内固定路径。动态地址指向 main 分支；可复现地址指向固定 commit SHA。

示意：

- 动态：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/main/<path>`
- 固定：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/<commit-sha>/<path>`

以上为地址模板，不代表对应文件已经存在或已发布。

## 发布门禁

1. 校验 Database manifest 和授权状态。
2. 在临时目录生成全部目标文件。
3. 执行客户端语法和语义测试。
4. 生成 SHA256、文件清单和构建报告。
5. 全部强制检查通过后，才更新 main 正式产物。
6. 失败时保留最后有效产物，并记录失败原因。

## 可用性说明

GitHub Raw 作为直接文件分发入口，不依赖 GitHub Pages 或第三方 CDN。GitHub 服务、速率限制、网络环境和仓库策略仍可能影响可用性，因此不得承诺无限带宽或绝对 SLA。


## Attribution sidecars

每个正式 Raw 发布版本必须同时包含 `ATTRIBUTION.md` 与 `attribution.json`，并与规则文件在同一 commit 中固定版本。Sidecar 是整体 provenance 的一部分，但不自动替代客户端文件内署名或 Web 页面署名义务；各格式应按 `docs/ATTRIBUTION_CONTRACT.md` 单独验证。未验证的目标格式禁止发布。


## Attribution 生成器实现状态

已新增 schemas/attribution-manifest.schema.json 与 tools/generate_attribution.py。生成器从逐义务证据输入生成 ATTRIBUTION.md 和 attribution.json；遇到 pending/blocked、缺失 evidence_ref 或目标产物不匹配时失败关闭。

当前生成器的 CI 输入是合成 fixture，不是正式 Database snapshot。生成 sidecar 不等于已在各客户端文件或 Web 页面完成署名。Egern 与其他客户端必须在适配器阶段分别注入并验证。
## 当前状态（2027-01-02）

公开导出与 Raw 分发保持关闭，尚无任何正式产物或订阅地址，上文地址仅为模板。开启分发须用户单独批准，并先完成真机抽查、attribution 逐格式验证与许可证门禁；上游内部合并 snapshot（185,655 条，public_export=false）不构成发布许可。
