# 分支清理清单（2027-01-02，Rules）

清理规则：仅删除已合并的 `muse/*` 分支（对应 PR 已合并，或 head 已是 `main` 祖先）；`main`、`dist` 永久保留；未合并 / 有 open PR 的分支保留。删除前逐分支核对 PR 合并状态与 `compare main...<branch>` 的 ahead 数。下表 SHA 为删除前 head，可据此在 GitHub 上按 SHA 找回提交对象（如需恢复分支：以该 SHA 新建同名分支）。

## 已删除（21 个）

| 分支 | 删除前 head SHA | 依据 |
|---|---|---|
| `muse/asn-ondemand-geoip-design-20270102` | `5b8fa6735bb237293c80159c885d5277df3e9702` | PR #10 已合并；删除接口返回 204 |
| `muse/china-list-ipverse-release-assets-20270102` | `766d3b1056985d37ced2a91f7785be5adcd3c202` | PR #27 已合并；删除接口返回 204 |
| `muse/china-list-publish-pins-20270102` | `dc0ec7e11e9a201df979189662648a895f54e3b4` | PR #26 已合并；删除接口返回 204 |
| `muse/china-list-r3-backfill-20270102` | `c71985ef2292b132e1e0a29324a78e39d57c7bef` | PR #28 已合并；删除接口返回 204 |
| `muse/cn-count-reconciliation-20270102` | `3586681bd2cdb2b02c3a08ac4f93b4e05bb23e54` | PR #22 已合并；删除接口返回 204 |
| `muse/cn-reconciliation-backfill2-20270102` | `0daded5f1486364d5cf3413b686bb9e485739f73` | PR #24 已合并；删除接口返回 204 |
| `muse/cn-reconciliation-backfill-20270102` | `899b6430b5bd62b7cc3ae756ecb8a6a672352ec6` | head 已是 main 祖先（ahead=0，无 PR）；删除接口返回 204 |
| `muse/docs-governance-20270102b` | `f74ed8e2ed421ec9a2b65aced64057cb0508cc1e` | PR #12 已合并；删除接口返回 204 |
| `muse/ios-adapters-20270102` | `bff044765fa42358e1ad830be763f59512202a16` | PR #9 已合并；删除接口返回 204 |
| `muse/readme-faq-issue-templates-20270102` | `c66e9c0c48eceb576dc8a5cc1f02fce88bbed8ca` | PR #29 已合并；删除请求返回 422 Reference does not exist，复查分支已不存在（并行清理/合并后自动删除），结果一致 |
| `muse/security-safe-deletion-20270102` | `e0c9147af13b3b2eb286457675e94afedea0f106` | PR #8 已合并；删除接口返回 204 |
| `muse/stage1-closeout-docs` | `b96f011786d2555a5a581254f4b1c9a95fae2c77` | PR #4 已合并；删除接口返回 204 |
| `muse/stage1-egern-internal-snapshot` | `5b2e25f2960cfd1f0111c6aa5e96cafa824995af` | PR #3 已合并；删除接口返回 204 |
| `muse/stage1-egern-renderer-fix` | `c20c4689b9b1ceb0278fb7de316d078462349367` | PR #2 已合并；删除接口返回 204 |
| `muse/stage3-internal-adapters-20270101` | `68d071ed4db70ce42c2dd237291a6bb9e2322ea9` | PR #6 已合并；删除接口返回 204 |
| `muse/stage4-internal-adapters-20270101` | `b5a5be7eeeb2f755fbed2556a621b85e387652f0` | PR #7 已合并；删除接口返回 204 |
| `muse/step1-mit-license-20270101` | `cc5f0f557ab9773a49e5b102682397572da2b778` | PR #5 已合并；删除接口返回 204 |
| `muse/takeover-log-20270101` | `85d76f1aaf88e3a0e9367f192d3a8d27744e6dcd` | PR #1 已合并；删除接口返回 204 |
| `muse/upstream-pin-upgrade-20270102` | `076edeea54d9cf439ace25e4d8db53a6b994c0de` | PR #23 已合并；删除接口返回 204 |
| `muse/workflow-pin-log-20270102` | `12507b40f49a1bd0081d90d62e5fa5ed7d49fedd` | PR #14 已合并；删除接口返回 204 |
| `muse/workflow-pin-sha-20270102` | `d0a7c8f5d60072c199cdaeaf4ae7c3c187e88561` | PR #13 已合并；删除接口返回 204 |

## 保留

| 分支 | 原因 |
|---|---|
| `main` | 默认分支，源码与文档 |
| `dist` | 分发分支（orphan，Raw 订阅入口），永久保留 |
| `muse/docs-governance-20270102` | PR #11 关闭未合并（被 `muse/docs-governance-20270102b` / PR #12 取代），head 仍 ahead=2，未合并故不删，待人工确认后处置 |
| `muse/qx-dist-sing-decision-20270102b` | open PR #31 进行中 |
| `muse/task56-log-backfill-20270102` | 清理期间 PR #30 合并且分支已消失（清理开始时为 open PR 保留项） |

## Tag（保留最近 3 个）

清理时共 3 个 tag，正好等于保留上限，未删除任何 tag：`rules-20270102`、`rules-20270102-r2`、`rules-20270102-r3`（当前分发版本）。后续发布新 tag 时，按同一规则只保留最近 3 个、删除更旧 tag（删除前先确认无订阅固定引用需求）。
