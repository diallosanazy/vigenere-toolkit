"""Crack a Vigenere ciphertext given only the ciphertext.

Pipeline:
    1. Kasiski examination     -> candidate key lengths from repeated trigrams
    2. Index of Coincidence    -> pick the most likely key length
    3. Chi-squared / freq      -> recover each shift, hence each letter of the key
"""
from __future__ import annotations

from collections import Counter
from math import gcd
from functools import reduce

from vigenere import decrypt

# English letter frequencies (a-z), in percent.
ENGLISH_FREQ = [
    8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153,
    0.772, 4.025, 2.406, 6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056,
    2.758, 0.978, 2.360, 0.150, 1.974, 0.074,
]


def _letters_only(s: str) -> str:
    return "".join(c.lower() for c in s if c.isalpha())


# ---------- Kasiski examination ----------

def kasiski_distances(text: str, n: int = 3) -> list[int]:
    """Return distances between all repeated n-grams in `text`."""
    text = _letters_only(text)
    seen: dict[str, list[int]] = {}
    for i in range(len(text) - n + 1):
        seen.setdefault(text[i:i + n], []).append(i)
    distances: list[int] = []
    for positions in seen.values():
        if len(positions) < 2:
            continue
        for a, b in zip(positions, positions[1:]):
            distances.append(b - a)
    return distances


def candidate_lengths_from_kasiski(text: str, max_len: int = 20) -> list[int]:
    """GCD-based key-length guesses from Kasiski distances."""
    dists = kasiski_distances(text)
    if not dists:
        return []
    factor_counts: Counter[int] = Counter()
    for d in dists:
        for k in range(2, min(d, max_len) + 1):
            if d % k == 0:
                factor_counts[k] += 1
    # Most-supported small factors first.
    return [k for k, _ in factor_counts.most_common()]


# ---------- Index of Coincidence ----------

def index_of_coincidence(text: str) -> float:
    text = _letters_only(text)
    n = len(text)
    if n < 2:
        return 0.0
    counts = Counter(text)
    total = sum(c * (c - 1) for c in counts.values())
    return total / (n * (n - 1))


def avg_ic_for_length(text: str, key_len: int) -> float:
    text = _letters_only(text)
    cols = ["".join(text[i::key_len]) for i in range(key_len)]
    return sum(index_of_coincidence(c) for c in cols) / key_len


def best_key_length(text: str, max_len: int = 20, threshold: float = 0.06) -> int:
    """Pick the smallest key length whose column-average IC looks like English.

    Multiples of the true key length will also produce English-like columns,
    so we want the smallest k that crosses the threshold (~0.06, halfway
    between random text 0.038 and English text 0.067). If nothing crosses,
    fall back to the k with maximum IC.
    """
    ics = {k: avg_ic_for_length(text, k) for k in range(2, max_len + 1)}
    above = [k for k, ic in ics.items() if ic >= threshold]
    if above:
        return min(above)
    # Nothing crosses — return the strongest signal we have.
    return max(ics, key=ics.get)


# ---------- Chi-squared shift recovery ----------

def _chi_squared(observed_counts: Counter, total: int) -> float:
    score = 0.0
    for i in range(26):
        ch = chr(ord("a") + i)
        expected = ENGLISH_FREQ[i] / 100 * total
        observed = observed_counts.get(ch, 0)
        if expected:
            score += (observed - expected) ** 2 / expected
    return score


def best_shift(column: str) -> int:
    """Return the Caesar shift that makes `column` look most like English."""
    column = _letters_only(column)
    n = len(column)
    best = (float("inf"), 0)
    for shift in range(26):
        shifted = "".join(
            chr((ord(c) - ord("a") - shift) % 26 + ord("a")) for c in column
        )
        score = _chi_squared(Counter(shifted), n)
        if score < best[0]:
            best = (score, shift)
    return best[1]


# ---------- Top-level crack ----------

def recover_key(ciphertext: str, max_len: int = 20) -> str:
    text = _letters_only(ciphertext)
    k = best_key_length(text, max_len)
    cols = ["".join(text[i::k]) for i in range(k)]
    shifts = [best_shift(c) for c in cols]
    return "".join(chr(ord("a") + s) for s in shifts)


def crack(ciphertext: str, max_len: int = 20) -> tuple[str, str]:
    """Return (recovered_key, plaintext)."""
    key = recover_key(ciphertext, max_len)
    return key, decrypt(ciphertext, key)
