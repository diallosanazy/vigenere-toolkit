# Vigenère Cipher Toolkit

![Web UI preview](docs/screenshot.svg)

[![CI](https://github.com/diallosanazy/vigenere-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/diallosanazy/vigenere-toolkit/actions/workflows/ci.yml)

Encrypt, decrypt, and **break** messages with the Vigenère cipher — a polyalphabetic
extension of the Caesar cipher that applies a different shift to each letter based
on a keyword.

This started as a Computer Security course project. The cracker (`kasiski.py`) is the
interesting part: it recovers the key from ciphertext alone, which shows why short
keys are unsafe even though the cipher resisted manual cracking for ~300 years
(Le Chiffre Indéchiffrable).

## What's in the box

- `vigenere.py` — clean encrypt / decrypt core. Preserves case and non-letter chars.
- `kasiski.py` — Kasiski examination + Index of Coincidence to guess key length,
  then chi-squared frequency analysis to recover each letter of the key.
- `cli.py` — `python cli.py encrypt|decrypt|crack`.
- `app.py` — small Flask web app with a form for all three operations.
- `tests/test_vigenere.py` — unit tests for round-trip + the cracker.

## Quickstart

```bash
git clone https://github.com/diallosanazy/vigenere-toolkit.git
cd vigenere-toolkit
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# CLI
python cli.py encrypt --key LEMON --text "Attack at dawn"
python cli.py decrypt --key LEMON --text "Lxfopv ef rnhr"
python cli.py crack   --text "$(cat sample_ciphertext.txt)"

# Web app
python app.py    # http://localhost:5000
```

## How the cracker works

1. **Kasiski examination** — find repeated 3+ letter substrings in the ciphertext.
   The distances between repeats are likely multiples of the key length, so the
   GCD of those distances suggests the key length.
2. **Index of Coincidence** — for each candidate key length *k*, slice the
   ciphertext into *k* columns. Each column was encrypted with a single shift, so
   each one should look like English. The IC of an English text is ~0.067; random
   text is ~0.038. The *k* whose columns average closest to 0.067 wins.
3. **Chi-squared frequency analysis** — for each column, try all 26 shifts. Score
   each by chi-squared distance against English letter frequencies. The best shift
   per column is one letter of the key.
4. Concatenate the per-column shifts → the recovered key.

## Why this matters

Vigenère is breakable because the key repeats. Modern stream ciphers solve this by
using a non-repeating keystream (e.g. AES-CTR). The repo demonstrates exactly why
that design choice was necessary.

## License

MIT
