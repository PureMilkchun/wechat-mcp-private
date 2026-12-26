# 版本维护

仓库远端为 PureMilkchun/wechat-mcp-private。codex/stable 保存已验证的本地发布，upstream-v0.7.0 是上游代码基线，docs/local/installed-snapshot.json 记录导入时源码的校验值。

开始修复时先读 ROADMAP.md，再建立开发分支。保持每次提交目的清楚，使用脱敏或合成的样本回归。

    git switch codex/stable
    git pull --ff-only
    git switch -c codex/fix-media-locator
    uv sync --locked --python 3.11 --no-editable --extra media --extra dev

修改依赖后运行 uv lock，并提交锁文件。Windows 与 macOS 使用同一份锁文件，按各自平台的条件选择依赖。可选 local-voice 安装 Whisper、PyTorch 和本地转写所需依赖，体积较大，应在需要时单独安装。

    uv run --frozen --no-sync pytest -q tests/test_local_release.py tests/test_media.py tests/test_mcp_tools.py tests/test_windows_portability_and_p1_fixes.py
    uv build

将验证结果写入 CHANGELOG_LOCAL.md，通过 draft PR 审核差异。发布时更新 pyproject.toml 和 src/wechat_mcp/__init__.py 的版本，创建新标签，保留旧标签以便回退。不要覆盖旧发布标签或在上游 PyPI 包上执行自动升级。

新设备登录 GitHub 后克隆仓库，选择已验证标签，并按 README.md 初始化本机路径。每台机器单独配置自己的数据目录与凭据。更新或回退代码前保存未提交的开发改动，再切换标签、uv sync --locked，然后重新启动使用它的 MCP 会话。已运行的旧进程需要重连才能载入新版本。

真实账号验收在本机执行，结果只写统计和问题描述。上传前检查 Git 暂存区和历史，确认没有 .local、数据库、媒体文件、密钥或实际用户路径。私有仓库同样只保存程序与文档。
