# GeoSite-GeoIP-Rules

> 面向多客户端的 GeoSite / GeoIP 规则适配、测试与 GitHub Raw 分发项目。

## 项目职责

Rules 将 Database 的标准化数据转换为不同客户端实际支持的规则格式，执行独立语义校验和产物测试，并通过 GitHub Raw 提供稳定、可直接访问的文件路径。

## 客户端范围

规划范围为 all，分阶段适配：
- Mihomo / Clash Meta 系列
- sing-box
- V2Ray
- Xray
- Surge
- Shadowrocket
- Quantumult X
- Loon
- Egern
- 通用 TXT / JSON / CSV

Egern 为正式支持目标。其规则语法、字段、文件格式和版本兼容性必须以官方文档及真实测试为准，不预设扩展名或语义。

## 分发约束

- 使用 GitHub Raw，不使用 GitHub Release 或 GitHub Pages。
- 提供 main 动态地址和固定 commit SHA 地址。
- 不依赖第三方 CDN。
- 不承诺 Raw 无限带宽或绝对可用性。
- 构建成功并通过测试后才更新正式文件；失败保留最后有效产物。

## 当前进度（2027-01-01）

- [x] 仓库已创建并核验可写。
- [x] 初始化项目说明、开发规划、客户端矩阵和分发规范。
- [ ] P0：核实上游数据授权和输入契约。
- [ ] P1：核实各客户端官方格式与版本要求。
- [x] 建立 Attribution manifest Schema、sidecar generator 和合成 CI 测试（Run 52959293437 success，7/7 tests）。
- [x] Database 已完成 GeoSite 全量解析和首轮 canonical candidate；当前有 2,032 条待审 mapping candidates，尚无批准映射；mapping review queue 已通过全量 CI 验收（2,032 项待审、批准数 0），Database Actions 67 次（49 success / 18 historical failure），Rules 不接收未批准公开数据。
- [ ] P2：开发独立适配器和客户端文件署名注入测试。
- [ ] P3：接入 Database 真实输入、自动构建及 Raw 目录分发。

当前尚未生成客户端规则文件，尚未发布订阅地址。

## Egern 最新状态（2027-01-01）

- [x] 官方 YAML Rule Set 语法和核心字段首轮核验完成。
- [x] 明确 registered-country 不得映射成 Egern geoip_set。
- [ ] Egern adapter、测试 fixture、App 版本实测尚未实现。
- [ ] Database 真实生产输入和 attribution coverage 未完成，暂不生成或公开 Raw 规则。

## Egern renderer 状态（2027-01-01）

- [x] 初版 native YAML renderer 与 8 项语义回归测试。
- [x] Rules CI Run 53119989265 success，15/15 tests。
- [ ] 尚未接入真实 Database snapshot；当前只接受 approved fixture record。
- [ ] Egern App 版本实测、完整客户端适配和正式 Raw 分发尚未完成。
