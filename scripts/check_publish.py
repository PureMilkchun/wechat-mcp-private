"""Check every reachable Git revision for runtime data and known local secrets."""
import argparse
import json
from pathlib import Path, PurePosixPath
import subprocess

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def sensitive_leaves(value):
    if isinstance(value, dict):
        for child in value.values():
            yield from sensitive_leaves(child)
    elif isinstance(value, list):
        for child in value:
            yield from sensitive_leaves(child)
    elif isinstance(value, str) and len(value) >= 16 and (
        value.startswith(("wxid_", "ghp_", "gho_", "sk-")) or
        (len(value) in (32, 64) and all(c in "0123456789abcdefABCDEF" for c in value))
    ):
        yield value


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--local-secrets", action="append", default=[], type=Path)
    args = ap.parse_args()
    forbidden = {str(Path.home()), str(Path.home()).replace("\\", "/")}
    for file in args.local_secrets:
        forbidden.update(sensitive_leaves(json.loads(file.read_text("utf-8-sig"))))
    needles = [x.encode("utf8") for x in forbidden if len(x) >= 16]
    extensions = {".db", ".sqlite", ".sqlite3", ".wav", ".silk", ".opus", ".dat", ".pt", ".pem", ".pfx"}
    bad_names = {"keys.json", "all_keys.json", "config.json", "native-connection.json", ".env"}
    violations = []
    objects = {}
    for revision in git("rev-list", "--all").decode().splitlines():
        for row in git("ls-tree", "-rz", revision).split(b"\0"):
            if not row:
                continue
            meta, name = row.split(b"\t", 1)
            oid = meta.split()[2].decode()
            path = name.decode("utf8")
            objects.setdefault(oid, set()).add(path)
    for oid, paths in objects.items():
        raw = git("cat-file", "blob", oid)
        for path in paths:
            name = PurePosixPath(path)
            if (name.suffix.lower() in extensions or name.name in bad_names or
                    any(part in (".local", ".venv", "decrypted", "runtime", "__pycache__") for part in name.parts)):
                violations.append(("runtime file", path))
            if any(needle in raw for needle in needles):
                violations.append(("known local value", path))
    if violations:
        for reason, path in sorted(set(violations)):
            print(reason, path)
        raise SystemExit(1)
    print(json.dumps({"commits_checked":len(git("rev-list", "--all").decode().splitlines()),
                      "unique_blobs_checked":len(objects), "result":"passed"}))


if __name__ == "__main__":
    main()
