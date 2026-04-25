"""Polyalphabetic Caesar (Vigenere) cipher core.

The Vigenere cipher applies a Caesar shift to each letter of the plaintext,
where the shift for position i is determined by letter (i mod len(key)) of
the key. Non-letter characters pass through unchanged, and case is preserved.
"""
from __future__ import annotations


def _shift(ch: str, k: int) -> str:
    if "a" <= ch <= "z":
        return chr((ord(ch) - ord("a") + k) % 26 + ord("a"))
    if "A" <= ch <= "Z":
        return chr((ord(ch) - ord("A") + k) % 26 + ord("A"))
    return ch


def _normalize_key(key: str) -> list[int]:
    letters = [c for c in key if c.isalpha()]
    if not letters:
        raise ValueError("Key must contain at least one letter.")
    return [ord(c.lower()) - ord("a") for c in letters]


def encrypt(plaintext: str, key: str) -> str:
    """Encrypt plaintext under the given keyword."""
    shifts = _normalize_key(key)
    out: list[str] = []
    j = 0  # position in the key, advanced only on alphabetic chars
    for ch in plaintext:
        if ch.isalpha():
            out.append(_shift(ch, shifts[j % len(shifts)]))
            j += 1
        else:
            out.append(ch)
    return "".join(out)


def decrypt(ciphertext: str, key: str) -> str:
    """Decrypt ciphertext under the given keyword."""
    shifts = [(-s) % 26 for s in _normalize_key(key)]
    out: list[str] = []
    j = 0
    for ch in ciphertext:
        if ch.isalpha():
            out.append(_shift(ch, shifts[j % len(shifts)]))
            j += 1
        else:
            out.append(ch)
    return "".join(out)
