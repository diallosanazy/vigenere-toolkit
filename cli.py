"""CLI for the Vigenere toolkit.

Examples:
    python cli.py encrypt --key LEMON --text "Attack at dawn"
    python cli.py decrypt --key LEMON --text "Lxfopv ef rnhr"
    python cli.py crack   --text "$(cat sample_ciphertext.txt)"
"""
from __future__ import annotations

import argparse
import sys

from vigenere import encrypt, decrypt
from kasiski import crack


def main() -> int:
    p = argparse.ArgumentParser(description="Vigenere cipher toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    for name in ("encrypt", "decrypt"):
        s = sub.add_parser(name)
        s.add_argument("--key", required=True)
        s.add_argument("--text", help="Inline text. Omit to read stdin.")

    s = sub.add_parser("crack")
    s.add_argument("--text", help="Inline ciphertext. Omit to read stdin.")
    s.add_argument("--max-len", type=int, default=20)

    args = p.parse_args()
    text = args.text if args.text is not None else sys.stdin.read()

    if args.cmd == "encrypt":
        print(encrypt(text, args.key))
    elif args.cmd == "decrypt":
        print(decrypt(text, args.key))
    elif args.cmd == "crack":
        key, plaintext = crack(text, max_len=args.max_len)
        print(f"recovered key: {key}")
        print("plaintext:")
        print(plaintext)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
