# 需求级真实资产索引（初始无业务记录）

此目录仅保存通过已有 ai-native-asset-index/1 工具核验、可本地Git版本化的元数据文件；推荐安全需求ID/索引版本.json。实际项目若有统一索引目录则沿用，不重复建账。中央规范见 ../../specs/成果留存与Git索引规范.md。

下面是字段通用示例（仅说明，不是实际生产资产，模板不会预置它为正式记录）。私有请求 .local/asset-request.json 由原协调者依据实际授权文件和同版证据生成：

    {
      "project_id": "<actual-project-id>",
      "requirement_id": "<actual-requirement-id>",
      "index_revision": "R1",
      "roots": {"project": {"hint": "local project root"}},
      "assets": [
        {
          "asset_id": "<stable-artifact-id>",
          "asset_version": "V1",
          "root_id": "project",
          "relative_path": "<actual authorized relative path>",
          "kind": "markdown",
          "workflow_node": "<actual-node-id>",
          "source": {
            "job_id": "<actual-job-id>",
            "run_revision": "<actual-run-revision>",
            "role_id": "<role identifier, not personal identity>",
            "evidence_class": "candidate",
            "receipt_asset_id": "<actual safe receipt metadata asset id, where available>"
          },
          "status": "produced_unaccepted"
        }
      ]
    }

Build/verify with the actual authorized local root; output includes real bytes and SHA-256:

    python3 -I -B tools/asset_index.py build .local/asset-request.json --root project="$PWD" > .local/asset-index.candidate.json
    python3 -I -B tools/asset_index.py verify .local/asset-index.candidate.json --root project="$PWD"

Only after both commands succeed, check all metadata and Git staged content; freeze new index snapshot with exclusive write, do not overwrite. Plain text private paths, protected originals, raw conversation, original media, real account IDs and credentials remain outside Git. Same-version identical bytes mean no duplicate file/commit; changed content or actual decision requires new snapshot. No Git push by default.
