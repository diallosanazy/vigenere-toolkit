"""Unit tests for vigenere.py and kasiski.py."""
import os
import sys

# Make sibling modules importable when run from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vigenere import encrypt, decrypt
from kasiski import crack, recover_key


def test_classic_lemon_example():
    # Classic textbook example.
    assert encrypt("ATTACKATDAWN", "LEMON") == "LXFOPVEFRNHR"
    assert decrypt("LXFOPVEFRNHR", "LEMON") == "ATTACKATDAWN"


def test_case_and_punctuation_preserved():
    plain = "Attack at dawn!"
    cipher = encrypt(plain, "Lemon")
    assert decrypt(cipher, "Lemon") == plain


def test_round_trip_random_text():
    plain = "The quick brown fox jumps over the lazy dog. " * 4
    cipher = encrypt(plain, "SECRET")
    assert decrypt(cipher, "SECRET") == plain


def test_cracker_recovers_key_on_long_text():
    # The cracker needs enough material to do statistics on.
    plain = (
        "It was the best of times, it was the worst of times, it was the age "
        "of wisdom, it was the age of foolishness, it was the epoch of belief, "
        "it was the epoch of incredulity, it was the season of light, it was "
        "the season of darkness, it was the spring of hope, it was the winter "
        "of despair, we had everything before us, we had nothing before us. "
    ) * 3
    cipher = encrypt(plain, "LEMON")
    key = recover_key(cipher)
    assert key.lower() == "lemon"

    recovered_key, plaintext = crack(cipher)
    assert recovered_key.lower() == "lemon"
    assert "best of times" in plaintext.lower()


if __name__ == "__main__":
    # Tiny test runner so you don't need pytest installed.
    import traceback
    fns = [v for k, v in globals().items() if k.startswith("test_")]
    failed = 0
    for fn in fns:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except Exception:
            failed += 1
            print(f"FAIL  {fn.__name__}")
            traceback.print_exc()
    print(f"\n{len(fns) - failed}/{len(fns)} passed")
    raise SystemExit(0 if failed == 0 else 1)
