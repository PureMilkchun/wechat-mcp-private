"""Portable equivalent of the local Whisper command used by the installed build."""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import sys
import wave


def read_voice(path: Path, audio_dir: Path) -> bytes:
    folder = audio_dir.expanduser().resolve(strict=True)
    src = path.expanduser()
    if src.is_symlink() or src.resolve(strict=True).parent != folder or src.suffix.lower() != ".wav":
        raise ValueError("Expected a derived WAV inside the configured audio directory")
    with wave.open(str(src), "rb") as sound:
        if (sound.getnchannels(), sound.getsampwidth(), sound.getframerate()) != (1, 2, 16000):
            raise ValueError("Expected mono 16-bit 16-kHz PCM")
        if not 0 < sound.getnframes() <= 16000 * 600:
            raise ValueError("Voice duration is outside the configured limit")
        return sound.readframes(sound.getnframes())


def no_network(event: str, args: object) -> None:
    if event in ("socket.connect", "socket.getaddrinfo", "socket.bind", "socket.sendto", "os.system"):
        raise PermissionError("Offline transcription")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio-dir", required=True, type=Path)
    parser.add_argument("--model-dir", type=Path, default=Path.home() / ".cache" / "whisper")
    parser.add_argument("--model", choices=("tiny", "base", "small", "medium"), default="small")
    parser.add_argument("wav", type=Path)
    args = parser.parse_args()
    try:
        data = read_voice(args.wav, args.audio_dir)
        os.environ.update(
            HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", OMP_NUM_THREADS="1",
            MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", CUDA_VISIBLE_DEVICES="-1",
        )
        sys.addaudithook(no_network)
        import numpy as np
        import torch
        import whisper

        path = args.model_dir.expanduser() / (args.model + ".pt")
        if path.is_symlink():
            raise ValueError("Model must be a local regular file")
        with path.open("rb") as source:
            actual = hashlib.file_digest(source, "sha256").hexdigest()
        if actual != whisper._MODELS[args.model].split("/")[-2]:
            raise ValueError("Model checksum mismatch")
        torch.set_num_threads(1)
        model = whisper.load_model(str(path), device="cpu")
        samples = np.frombuffer(data, dtype="<i2").astype("float32") / 32768.0
        result = model.transcribe(
            samples, language="zh", task="transcribe", temperature=0.0,
            beam_size=5, fp16=False, condition_on_previous_text=False,
            initial_prompt="以下是普通话的句子，请使用简体中文和标点。", verbose=None,
        )
        print(result["text"].strip(), flush=True)
    except Exception as error:
        print(type(error).__name__, file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
