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
