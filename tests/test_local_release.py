import json
from pathlib import Path
import subprocess
import sys
import wave

import pytest

from wechat_mcp.local_voice import read_voice


ROOT = Path(__file__).resolve().parent.parent


def call(*args):
    return subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/device.py"), *args],
                          capture_output=True, text=True, encoding="utf8", timeout=20)


def test_device_configuration_survives_repeated_setup(tmp_path):
    db = tmp_path / "微信账号" / "db_storage"
    db.mkdir(parents=True)
    state = tmp_path / "my local state"
    result = call("init", "--db-dir", str(db), "--state-dir", str(state), "--voice")
    assert result.returncode == 0, result.stderr
    config = state / "config.json"
    data = config.read_bytes()
    cfg = json.loads(data)
    assert cfg["db_dir"] == str(db.resolve())
    assert Path(cfg["audio_export_dir"]).is_relative_to(state.resolve())
    assert "wechat_mcp.local_voice" in cfg["transcribe_cmd"]
    assert cfg["send_api_url"] == "" and cfg["send_allowed_targets"] == []
    assert not (state / "keys.json").exists()
    again = call("init", "--db-dir", str(db), "--state-dir", str(state))
    assert again.returncode != 0
    assert data == config.read_bytes()
    checked = json.loads(call("check", "--state-dir", str(state)).stdout)
    assert checked["config_exists"] and checked["wechat_directory_exists"]
    assert not checked["keys_file_exists"]
    entry = json.loads(call("client", "--state-dir", str(state)).stdout)["mcp_servers"]["wechat"]
    assert "--no-sync" in entry["args"] and "--core-only" in entry["args"]
    assert entry["args"][-1] == str(config.resolve())
    assert len(entry["enabled_tools"]) == 11
    assert entry["env"]["PYTHONUTF8"] == "1" and entry["env"]["WECHAT_SEND_TOKEN"] == ""


def test_voice_validation_reads_only_the_configured_wav_folder(tmp_path):
    audio = tmp_path / "audio"
    audio.mkdir()
    file = audio / "voice.wav"
    with wave.open(str(file), "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(2)
        sound.setframerate(16000)
        sound.writeframes(b"\0" * 320)
    assert read_voice(file, audio) == b"\0" * 320
    other = tmp_path / "other.wav"
    other.write_bytes(file.read_bytes())
    with pytest.raises(ValueError):
        read_voice(other, audio)
