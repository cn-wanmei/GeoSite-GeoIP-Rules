# asn-origin 按需生成工具（内部 only，已实施）

> 状态：**内部工具已实施**（2027-01-02，依据
> `docs/ASN_ORIGIN_ON_DEMAND_AND_GEOIP_FEASIBILITY.md` §2 设计）。
> 公开导出仍关闭；本工具不进 Raw 分发、不预生成全量逐 ASN
> 文件、不改 snapshot 的 `excluded_from_client` 登记与能力矩阵、
> 不生成 `geoip.dat`、不开启任何公开产物。sing review 数据仍被
> 门禁隔离；ASN-origin 前缀是起源语义，**不是 IP 地理位置、
> 不是注册国家**。

## 用法

```bash
python3 tools/generate_asn_origin_on_demand.py \
  --snapshot-manifest <内部 snapshot>/manifest.json \
  --output-dir <内部存储根> \
  --client sing-box --client v2ray \
  --asn 13335 --asn-file asns.txt
```

- ASN 清单必须显式给出（`--asn` 可重复，和/或 `--asn-file`
  每行一个十进制 ASN，允许空行与 `#` 注释）；去重、排序。
  空清单、非数字、`AS` 前缀、负数、前导零、超过
  4294967295 一律 fail-closed 拒绝。私有/保留/文档段 ASN
  不静默过滤，在 sidecar 中以 `classification`
  （private/reserved/documentation/public）显式标注。
- 客户端必须显式枚举（`mihomo` / `sing-box` / `v2ray` /
  `xray`，可重复），无默认全客户端；未知/重复客户端拒绝。
- 硬上限（设计建议初值，本次实施采纳）：单次 ASN ≤ 256、
  前缀总数 ≤ 100,000。`--max-asns` / `--max-prefixes` 只能
  调低、不能调高；超限拒绝并提示分批。调高硬上限须改
  工具常量并走独立审查 PR，不得悄悄放宽。
- `--merge`：多 ASN 合并为单文件，文件名列明全部 ASN
  （过长时用 ASN 清单 SHA256 前 16 位标识），禁止无标识
  union。合并时跨 ASN 重叠前缀去重，sidecar 记录
  `cross_asn_overlap_count`。
- `--allow-empty`：snapshot 中不存在的 ASN 默认拒绝
  （不生成空文件冒充成功）；显式传此旗标才生成空集。

## snapshot 绑定与门禁

- 只接受内部生产 snapshot：manifest 必须
  `public_export=false`、`publication_target=internal`、
  `snapshot_kind=internal-production`（merged/review 快照
  拒绝）；来源只允许既有 allowlist（v2fly MIT + ipverse
  CC0-1.0，approved），sing review 来源进不来。
- 全部 `data_files` 的 SHA256/大小/记录数逐一校验；
  geoip 记录的 `source_file_id` 引用完整性校验；每条记录
  过内部记录门禁；`asn-origin-prefix` 记录只接受
  `geoip.ipverse.as-ip-blocks` 来源；manifest 声明的
  excluded 计数与实测不一致即拒绝。校验失败不回退到
  其他 snapshot。
- 输出位于 `<output>/internal/asn-origin-on-demand/<client>/`，
  刻意与 Raw staging 消费的 `internal/<client>/` 树分离。
  拒绝写入 `dist/`、`public/`、`raw/`、`raw-staging/`、
  `staging/` 路径、git 工作树内、snapshot 树内，以及
  符号链接路径。生成失败不覆盖既有产物（全部校验与渲染
  在内存完成后才逐客户端临时目录 + 原子 rename）。

## 输出契约（四客户端）

命名空间统一 `asn-origin/`，文件名含 ASN 与语义，禁止
`geoip` 字样与国家代码命名；IPv4/IPv6 同文件按地址族
分组排序；不做 CIDR 聚合压缩。

| 客户端 | 产物 | 引用方式 |
|---|---|---|
| Mihomo | `asn-origin/as<ASN>.yaml`（`ipcidr` behavior payload，逐行 CIDR，文件头标注 internal-only 与语义声明） | `rule-providers`（type: file, behavior: ipcidr）+ `RULE-SET,asn-origin-as<ASN>,<policy>`；有 ASN mmdb 时优先 `IP-ASN,<ASN>` |
| sing-box | `asn-origin/as<ASN>.json`（source rule-set version=1，`ip_cidr` 数组） | route rule `rule_set: ["asn-origin-as<ASN>"]`；无 ASN matcher，此为 IP 层形态 |
| V2Ray | `asn-origin/as<ASN>.json`（`{"ip": [...]}` 路由片段） | 并入 `routing.rules[].ip` 并补 outboundTag |
| Xray | 同 V2Ray JSON 片段 | 同上；不生成 `ext:`/`geoip:` 命名 |

可选二进制派生（Mihomo `.mrs` / sing-box `.srs`）本版不
生成，sidecar 如实记录 `binary_products: not-generated`；
文本/JSON 形态与阶段 3/4 已真实解析验证的同形态产物
一致（Mihomo ipcidr payload、sing-box ip_cidr v1、
V2Ray/Xray ip 片段），本版未新增固定版本二进制实测，
不冒充已实测。

## sidecar 溯源与 unsupported 勾稽

每客户端目录含：`asn-origin/` 产物、`INTERNAL_ONLY.txt`、
`asn-origin-manifest.json`（sidecar）、
`unsupported-report.json`、`ATTRIBUTION.md` /
`attribution.json`、`snapshot-manifest.json`（副本）。

- sidecar 记录：snapshot `build_id` 与生成时间、manifest
  SHA256、ASN 清单与清单 SHA256、逐 ASN 分类与
  snapshot 记录数/生成前缀数（逐 ASN 精确相等；snapshot
  内同 ASN 重复前缀记录拒绝而非静默去重）、逐文件前缀
  计数与 SHA256、引用方式提示、生效上限与硬上限、工具
  名/版本、来源与许可证（ipverse as-ip-blocks，
  CC0-1.0）、语义声明。sidecar 不含墙钟生成时间，以
  snapshot 生成时间为准，保证同 snapshot + 同清单 +
  同参数逐字节确定性（双跑哈希一致纳入测试）。
- unsupported 勾稽：`input_records = rendered_records +
  unselected_asn_origin_prefix_records +
  non_asn_origin_records` 精确成立才生成；
  `unsupported-report.json` 逐语义登记未选中的
  asn-origin-prefix（仍为 excluded 登记、按需派生不回写）
  与其他语义记录（由主适配器处理、本工具不渲染）；
  sing-box/V2Ray/Xray 无 ASN matcher 一事以
  `derived_scope: asn-matcher-note` 信息条目登记，不计入
  勾稽和，避免双计。

## 底线（不变）

- `public_export=false`；产物内部 only，不进公开仓库
  工作树与 Raw staging。
- sing review 隔离；review/restricted 数据不进入。
- 注册国家不冒充地理位置；本工具不生成任何 `geoip`
  命名产物，`geoip.dat` 仍不生成（见设计文档 §3）。
- 主客户端产物的 excluded 登记与能力矩阵不变；按需
  产物只是 snapshot 的派生视图。
