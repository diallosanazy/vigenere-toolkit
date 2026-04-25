"""Tiny Flask web UI for the Vigenere toolkit."""
from __future__ import annotations

from flask import Flask, render_template, request

from vigenere import encrypt, decrypt
from kasiski import crack

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    mode = "encrypt"
    text = ""
    key = ""

    if request.method == "POST":
        mode = request.form.get("mode", "encrypt")
        text = request.form.get("text", "")
        key = request.form.get("key", "")
        try:
            if mode == "encrypt":
                result = {"label": "Ciphertext", "value": encrypt(text, key)}
            elif mode == "decrypt":
                result = {"label": "Plaintext", "value": decrypt(text, key)}
            elif mode == "crack":
                k, p = crack(text)
                result = {"label": f"Recovered key: {k}\nPlaintext", "value": p}
        except Exception as exc:  # noqa: BLE001
            error = str(exc)

    return render_template("index.html",
                           mode=mode, text=text, key=key,
                           result=result, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
