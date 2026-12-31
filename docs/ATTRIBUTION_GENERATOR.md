# Attribution Sidecar Generator 1.0.0

## 目标

根据逐来源、逐义务的验证清单，确定性生成 ATTRIBUTION.md 与 attribution.json。生成器只负责署名/义务 sidecar，不负责生成客户端规则文件，也不证明客户端输出或网页已经满足义务。

## 输入

Schema：schemas/attribution-manifest.schema.json。

必填内容：
- schema_version、generated_at。
- 本次构建的 target_artifacts。
- 每个来源的 source_id、snapshot_id、license_status、license、attribution_text、license_url、public_distribution_allowed。
- 每项 obligation 的 ID、描述、required_for、target_artifacts、verification_status 和 evidence_ref。

当前 Schema 仅接受 approved-with-obligations 且 public_distribution_allowed=true 的来源。review、restricted、blocked 来源不得交给该生成器生成公开署名文件。

## 失败关闭规则

- 输入不符合 JSON Schema：失败。
- 任一义务状态不是 verified：失败。
- 任一义务缺少 evidence_ref：失败。
- obligation target_artifacts 不属于本次构建 target_artifacts：失败。
- 不自动把 pending 改成 verified，不推断 evidence_ref 内容，也不将合成 fixture 当作真实履约证据。

## 使用

python -m pip install -r requirements-dev.txt

python tools/generate_attribution.py tests/fixtures/attribution_manifest_dbip.json --output-dir build/attribution

输出：
- build/attribution/ATTRIBUTION.md
- build/attribution/attribution.json

## 验收边界

当前 CI 使用合成 DB-IP fixture，验证生成器输出和失败关闭行为。fixture 中的 evidence_ref 只是测试占位路径。生成器尚未连接 Database 真实构建 manifest，也没有向 Mihomo、sing-box、Surge、Shadowrocket、Quantumult X、Loon 或 Egern 规则文件注入署名。每种客户端格式仍需真实规范、输出注入器和解析测试；公开 Raw 分发继续关闭。