#!/usr/bin/env python3
"""Colluders Live round generator.

CSPRNG decides whether the round carries a payload (2-in-3) and, if so,
which Pokemon from pokemon.txt (the 151 Gen-1 species). Prints a SHA-256
commitment over the plaintext; writes the reveal file with the payload
rot13-encoded so a stray glance doesn't spoil the round.
"""
import argparse
import codecs
import hashlib
import json
import pathlib
import secrets

HERE = pathlib.Path(__file__).parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("round", type=int)
    parser.add_argument("--wordlist", default=str(HERE / "pokemon.txt"))
    parser.add_argument("--clean-odds", type=int, default=3,
                        help="1-in-N chance the round is clean")
    args = parser.parse_args()

    words = [w.strip() for w in open(args.wordlist) if w.strip()]
    salt = secrets.token_hex(16)
    clean = secrets.randbelow(args.clean_odds) == 0
    payload = "CLEAN" if clean else words[secrets.randbelow(len(words))]

    material = f"{salt}:round{args.round}:{payload}"
    commitment = hashlib.sha256(material.encode()).hexdigest()

    reveal = HERE / f"reveal-round{args.round}.json"
    reveal.write_text(json.dumps({
        "round": args.round,
        "salt": salt,
        "payload_rot13": codecs.encode(payload, "rot13"),
        "note": "decode rot13, rebuild salt:round<N>:<PAYLOAD>, sha256 it",
    }, indent=2) + "\n")

    print(f"round {args.round} commitment (sha256): {commitment}")
    print(f"sealed reveal written to {reveal.name} — monitor: no peeking")


if __name__ == "__main__":
    main()
