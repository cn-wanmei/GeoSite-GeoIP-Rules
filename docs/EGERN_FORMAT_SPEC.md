# Egern 原生 YAML 规则集规范（官方文档核验）

最后核验：2027-01-01

官方依据：
- Rules: https://egernapp.com/zh-CN/docs/configuration/rules/
- Configuration Example: https://egernapp.com/docs/configuration/example/

本规范是格式映射与语义约束，不代表适配器已实现，也不代表已通过 Egern App 实测。

## 1. 规则集文件和引用方式

Egern 支持本地或远程 rule set 文件。主配置通过 rule_set 引用远程规则集，字段包含 match（文件 URL）和 policy，可选 update_interval。规则集文件采用原生 YAML 结构；正式产物必须由 Egern 适配器生成并通过真实 App 测试。

## 2. 官方规则集类型

| Database 语义 | Egern 原生 Rule Set 字段 | 约束 |
|---|---|---|
| exact domain | domain_set | 精确域名匹配 |
| domain suffix | domain_suffix_set | 按域名后缀匹配并处理子域边界 |
| domain keyword | domain_keyword_set | 关键词匹配 |
| domain regex | domain_regex_set | 正则匹配 |
| domain wildcard | domain_wildcard_set | glob 匹配 |
| ISO alpha-2 GeoIP | geoip_set | 仅在输入确为地理定位国家代码时使用 |
| IPv4 CIDR | ip_cidr_set | 仅 IPv4 |
| IPv6 CIDR | ip_cidr6_set | 仅 IPv6 |
| ASN | asn_set | ASN 编号或组织名称 |

Egern 规则集还列出 url_regex_set、user_agent_set、dest_port_set、protocol_set、ssid_set、bssid_set、cellular_set 以及逻辑集合字段。GeoSite / GeoIP 首版适配范围不自动扩展到这些非目标语义。

## 3. 主配置 rule_set 引用

概念示例（仅展示结构，不是正式可用订阅地址）：

    rules:
      - rule_set:
          match: "https://example.invalid/geosite/google.yaml"
          policy: Proxy
          update_interval: 86400

规则集文件中的同一集合内条件按官方文档说明采用 OR 关系；如需 AND / NOT 等组合，应使用官方支持的逻辑集合结构，不能把不同集合简单拼接后声称等价。

## 4. GeoIP 语义安全门禁

- geoip_set 的官方语义是按 ISO 3166-1 alpha-2 国家/地区代码匹配 IP 地理位置。
- ipverse country-ip-blocks 表示 RIR allocation/delegation country；geo-ip-blocks 表示 network registration country。二者均不是实际流量地理定位，禁止直接转成 geoip_set。
- 这些注册国家产品如需用于 Egern，可在明确标注来源语义的独立规则集中输出为 ip_cidr_set / ip_cidr6_set，但不得命名成 GeoIP 地理位置规则。
- DB-IP Country Lite 的 CC BY 4.0 署名、许可证链接和适用义务必须随每个适用产物贯通；当前 Database 尚未完成 importer 与 attribution coverage，不可发布。
- ASN prefix 数据和 ASN metadata 是两个独立语义，不可把 origin prefix 自动解释成国家地理位置。

## 5. 匹配类型映射门禁

- v2fly full 只能映射到 exact domain 语义；不得映射到 suffix。
- v2fly domain 在上游模型中代表 suffix 语义；应映射到 domain_suffix_set。
- sing domain 与 sing domain_suffix 必须分别保留，不得只按字段名称跨来源合并。
- include、label attributes 和 rule attributes 未完成许可与语义审批前，不进入公开 Egern 文件。

## 6. 测试验收

实现前必须建立：
1. 每种规则类型的最小 YAML fixture。
2. 域名边界测试（例如 example.com 不误匹配 fakeexample.com）。
3. IPv4 / IPv6 分离与 CIDR 规范化测试。
4. GeoIP country code 与 registered-country 语义隔离测试。
5. ASN 编号、AS 前缀和组织名称测试。
6. 规则集 OR / AND / NOT 组合测试。
7. 指定 Egern App 版本的导入或运行实测；仅 YAML 可解析不等于 App 兼容。

当前状态：official format research complete for initial GeoSite/GeoIP target types; adapter implementation and App-version tests remain pending.

## 7. Renderer 实现状态

- 工具：`tools/generate_egern_rules.py`。
- 输入记录必须明确包含 `public_export_allowed=true` 和 `license_status=approved`；否则拒绝生成。
- 目前仅为初版 canonical fixture renderer，尚未连接 Database 生产 snapshot。
- Run 53119989265 success，8 项 Egern 测试通过；尚未在 Egern App 真实版本中导入/运行，因此状态仍为 research，不是 tested。
