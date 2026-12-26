"""Create per-device configuration and print a Codex MCP entry. Never imports keys."""
import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent
TOOLS = [
    "wechat_core_stats", "wechat_core_sessions", "wechat_core_contacts",
    "wechat_core_resolve_session", "wechat_core_messages", "wechat_core_search",
    "wechat_core_search_all", "wechat_core_sync_history", "wechat_core_media_status",
    "wechat_core_image_derive", "wechat_core_audio_derive",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--db-dir", type=Path, required=True)
    init.add_argument("--voice", action="store_true")
    for cmd in (init, sub.add_parser("client"), sub.add_parser("check")):
        cmd.add_argument("--state-dir", type=Path, default=ROOT / ".local" / "state")
    args = parser.parse_args()
    state = args.state_dir.expanduser().resolve()
    conf = state / "config.json"
    if args.command == "init":
        db = args.db_dir.expanduser().resolve(strict=True)
        if not db.is_dir():
            parser.error("--db-dir must identify this device's db_storage directory")
        state.mkdir(parents=True, exist_ok=True)
        settings = {
            "db_dir": str(db), "keys_file": str(state / "keys.json"),
            "decrypted_dir": str(state / "decrypted"),
            "decoded_image_dir": str(state / "decoded_images"),
            "audio_export_dir": str(state / "audio"), "media_export_dir": str(state / "media"),
            "runtime_dir": str(state / "runtime"), "send_api_url": "",
            "send_api_token": "", "send_allowed_targets": [], "send_allow_groups": False,
            "send_require_allowlist": True, "log_level": "WARNING",
        }
        if args.voice:
            python = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            cmd = [str(python), "-m", "wechat_mcp.local_voice", "--audio-dir",
                   settings["audio_export_dir"], "{wav}"]
            settings["transcribe_cmd"] = subprocess.list2cmdline(cmd) if os.name == "nt" else shlex.join(cmd)
        # Exclusive creation protects a device that was already configured.
        with conf.open("x", encoding="utf8") as out:
            json.dump(settings, out, indent=2, ensure_ascii=False)
        if os.name != "nt":
            state.chmod(0o700)
            conf.chmod(0o600)
        print(conf)
    elif args.command == "client":
        if not conf.is_file():
            parser.error("Run init for this device first")
        uv = shutil.which("uv")
        if not uv:
            parser.error("uv is not on PATH")
        entry = {
            "command": uv,
            "args": ["run", "--project", str(ROOT), "--frozen", "--no-sync", "wechat-mcp",
                     "mcp", "--core-only", "--transport", "stdio", "--config", str(conf)],
            "cwd": str(ROOT), "enabled": True, "enabled_tools": TOOLS,
            "tool_timeout_sec": 180,
            "env": {"WECHAT_MCP_NO_UPDATE_CHECK": "1", "WECHAT_MCP_AUTO_SYNC": "1",
                    "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1",
                    "WECHAT_SEND_API": "", "ONEBOT_SEND_API": "",
                    "WECHAT_SEND_TOKEN": "", "ONEBOT_TOKEN": ""},
        }
        print(json.dumps({"mcp_servers": {"wechat": entry}}, ensure_ascii=False, indent=2))
    else:
        settings = json.loads(conf.read_text("utf8")) if conf.is_file() else {}
        print(json.dumps({
            "config_exists": conf.is_file(),
            "wechat_directory_exists": Path(settings.get("db_dir", "")).is_dir() if settings else False,
            "keys_file_exists": Path(settings.get("keys_file", "")).is_file() if settings else False,
            "ffmpeg_on_path": bool(shutil.which("ffmpeg") or os.environ.get("WECHAT_FFMPEG_BIN")),
            "local_voice_configured": bool(settings.get("transcribe_cmd")),
        }, indent=2))


if __name__ == "__main__":
    main()
