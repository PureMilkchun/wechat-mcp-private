# wechat-mcp 本地维护版

当前发布为 **v0.7.0-local.1**，Python 包版本为 0.7.0+local.1。基于上游 v0.7.0，保存已经在本机使用的补丁，并通过版本标签和 uv.lock 固定源码与依赖。

这是 PureMilkchun 维护的公开版本，方便在不同设备安装和分享。保留上游 GPL-3.0-or-later 许可证和版权说明。上游原文见 [英文说明](docs/local/UPSTREAM_README.md) 和 [中文说明](docs/local/UPSTREAM_README_CN.md)。本次发布记录见 [CHANGELOG_LOCAL.md](CHANGELOG_LOCAL.md)，公开前检查见 [检查记录](docs/local/PUBLICATION_REVIEW.md)。

新设备需要 Git 和 uv，以及本机已登录的微信账号。使用 Python 3.11。从已验证标签安装，克隆公开仓库无需登录 GitHub。

    git clone https://github.com/PureMilkchun/wechat-mcp-private.git
    cd wechat-mcp-private
    git switch --detach v0.7.0-local.1
    uv sync --locked --python 3.11 --no-editable --extra media

Windows 和 macOS 使用同一组命令。Windows 路径含中文时，普通安装可避免可编辑安装产生的路径编码问题。

在微信数据已存在的新设备上，初始化专属配置。把下方路径替换为这台设备的 db_storage 目录。程序会在被 Git 忽略的 .local/state 中创建 config.json，并为可读副本、图片、语音和运行记录指定独立位置。配置已存在时会停止，保护现有设置。

    uv run --frozen --no-sync python scripts/device.py init --db-dir "本机微信账号目录/db_storage"
    uv run --frozen --no-sync python scripts/device.py check

数据库凭据由本人在这台设备上配置到生成配置指定的位置。初始化脚本不获取或复制凭据。不要复制另一台机器的绝对路径、数据库或 keys.json 到仓库。

需要图片与 OPUS 语音转换时，在这台设备安装 FFmpeg 并加入 PATH。也可以在 MCP 环境中把 WECHAT_FFMPEG_BIN 指向实际的可执行文件。没有下载到本机的媒体可能仍无法读取。

需要本地语音转文字时再安装 local-voice。它会安装 Whisper 与 PyTorch，下载量较大。首次模型下载需要联网，正常转写使用本地模型。

    uv sync --locked --python 3.11 --no-editable --extra media --extra local-voice
    uv run --frozen --no-sync python -c "import whisper; whisper.load_model('small')"

首次初始化同时需要转写时，在 init 命令末尾加 --voice。已经初始化的设备可在本机配置 transcribe_cmd，调用 wechat-mcp-local-transcribe --audio-dir 后跟本机 audio_export_dir 和 {wav} 参数。不要覆盖现有配置。下载后的模型默认保存在当前用户的 .cache/whisper/small.pt，不提交仓库。

输出供 Codex 使用的配置入口。

    uv run --frozen --no-sync python scripts/device.py client

该入口固定使用本仓库的虚拟环境，限制为 11 个查询、同步和媒体工具，并关闭上游自动更新检查。按输出配置已有的 wechat MCP 服务，再重启对应会话。配置动作在设备本地完成。

更新时拉取仓库、选择新的发布标签，再执行同一条 uv sync --locked --no-editable 安装命令，保留这台设备的 .local/state。需要回退时切回旧标签、重新安装依赖并重启 MCP。已启动的进程不会自动载入新代码。

已有图片定位和跨会话转写发现问题仍记录在 [ROADMAP.md](ROADMAP.md)。本次保存当前功能，不声称这些问题已修复。维护、测试和发布流程见 [版本维护](docs/local/MAINTENANCE.md)。
