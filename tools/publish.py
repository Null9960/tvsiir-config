#!/usr/bin/env python3
"""Sign src/config.json into the envelope the app fetches.

Usage:
    python tools/publish.py

The private key lives OUTSIDE this public repository:
    C:/Users/Ahmad/tools/tvsiir-config/private.pem
Override with TVSIIR_PRIVATE_KEY if it moves.
"""
import base64
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "config.json")
OUT = os.path.join(ROOT, "config.json")
DEFAULT_KEY = r"C:/Users/Ahmad/tools/tvsiir-config/private.pem"
OPENSSL_FALLBACK = (
    r"C:/Users/Ahmad/AppData/Local/hermes/tools/"
    r"git-2.56.1+1-win32-x64/usr/bin/openssl.exe"
)


def main() -> int:
    key = os.environ.get("TVSIIR_PRIVATE_KEY", DEFAULT_KEY)
    if not os.path.isfile(key):
        print(f"private key not found: {key}", file=sys.stderr)
        return 1

    payload = open(SRC, "rb").read()
    try:
        json.loads(payload.decode("utf-8"))
    except Exception as exc:
        print(f"src/config.json is not valid JSON: {exc}", file=sys.stderr)
        return 1

    openssl = shutil.which("openssl") or OPENSSL_FALLBACK
    if not os.path.isfile(openssl):
        print("openssl not found", file=sys.stderr)
        return 1

    sig = subprocess.run(
        [openssl, "dgst", "-sha256", "-sign", key],
        input=payload,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout

    envelope = {
        "kid": "tv1",
        "payload": base64.b64encode(payload).decode("ascii"),
        "sig": base64.b64encode(sig).decode("ascii"),
    }
    text = json.dumps(envelope, ensure_ascii=False, separators=(",", ":"))
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)

    print(f"signed {SRC}")
    print(f"wrote  {OUT}  ({len(text)} bytes, payload {len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
