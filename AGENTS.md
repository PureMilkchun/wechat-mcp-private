# 本地维护版

本仓库保存 wechat-mcp 0.7.0 的本机补丁和可重复安装配置。上游基线为 upstream-v0.7.0，发布版本用 v0.7.0-local.N 标签。沿用上游 GPL-3.0-or-later，保留 LICENSE 和版权说明。

- 修改前读 README.md 和 docs/local/MAINTENANCE.md。开发分支使用 codex/ 前缀。
- 不提交账号、真实聊天、媒体副本、数据库、密钥、模型权重、个人 Codex 配置或绝对用户目录。测试使用合成样本。
- 修改 src/，通过构建安装验证。不要把编辑 site-packages 当作仓库更新。
- 每轮变更写清目的和验证结果，发布时同步 pyproject.toml、包版本和 uv.lock。保留已知问题，未验证的功能不得写成修复完成。
- 新设备使用自己的配置和凭据。不得用另一台机器的路径覆盖当前机器。
