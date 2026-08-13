# Ransomware Behavior Simulator

Educational tool that demonstrates how ransomware locks files, what a ransom
note looks like, and — most importantly — the two recovery paths (attacker key
vs. backups). **Simulation only. It refuses to touch anything outside
`./sample_files/`.**

## Safety guarantees (enforced in code)
- Every file operation passes `is_allowed_path()`; the sandbox root is the
  only writable area.
- Files are snapshotted to `backups/` before encryption, so the demo is
  always reversible.
- No persistence, no system changes, no network calls, no payment.

## Install & run
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt     # cryptography
    python main.py

## Demo script
1. Encrypt selected/all files -> watch the log annotate the attack chain.
2. Show ransom note -> note the payment threats (the ONLY leverage left
   when backups exist).
3. Recover with key -> then try a wrong key: permanent loss, like paying a
   scam group.
4. Restore from backup -> free, always works: the 3-2-1 backup defense.
5. Reset demo -> run it again as a phishing-awareness exercise.

## Tests
    python -m unittest discover tests -v