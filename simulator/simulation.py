"""Core simulation: simulated attack phase and ransom note builder.

SAFETY: every file operation is checked against the sandbox root.
Anything outside ./sample_files is refused.
"""
import shutil
from datetime import datetime
from pathlib import Path

from . import config
from .crypto_engine import encrypt_file, generate_key


def is_allowed_path(path: Path) -> bool:
    """Safety gate: only paths inside the sample sandbox are allowed."""
    root = config.SAMPLE_DIR.resolve()
    resolved = path.resolve()
    return resolved == root or root in resolved.parents


def build_ransom_note(key: bytes) -> str:
    """Mock ransom note: realistic scare text + clear SIMULATION caveats."""
    key_str = key.decode()
    return f"""\
===============================================================
  *** SIMULATION ONLY - NOT A REAL ATTACK ***
  {config.APP_NAME}
===============================================================

What a REAL ransom note looks like:

---------------------------------------------------------------
|  YOUR FILES ARE ENCRYPTED!
|
|  All your documents, photos and databases have been locked
|  with AES-256 + RSA-2048. Do not try to recover them with
|  third-party tools - you will only lose them forever.
|
|  To receive the decryption tool you must pay 1.5 BTC
|  (approx. $95,000) within 72 hours. After that the price
|  doubles. Do not contact the police.
---------------------------------------------------------------

Why this demo is safe (READ THIS):

1. The tool is hard-coded to only touch files inside
   ./sample_files - everything else is refused.
2. The 'attacker key' was saved to runtime/simulator_key.key so
   you can practise recovery. A real gang keeps the private key
   on THEIR server - which is exactly why paying does not
   guarantee you get your data back.
3. A snapshot of your files was placed in ./backups before
   encryption. Offline/immutable backups are the #1 defense.

In a real incident: isolate the host, preserve evidence, call
your IR team, and check No More Ransom (nomoreransom.org)
decryptors. NEVER pay - it funds the ecosystem and 20-50% of
victims never get a working decryptor.

--- Demo / recovery key (simulation only) ---------------------
{key_str}
---------------------------------------------------------------"""


class RansomwareSimulation:
    """One demo session: encrypt -> note -> (recover | restore)."""

    def __init__(self):
        self.key = generate_key()
        self.events: list[str] = []

    def _log(self, msg: str) -> None:
        self.events.append(f"[{datetime.now():%H:%M:%S}] {msg}")

    # ----- simulated attack phase -----
    def encrypt_files(self, files: list[Path], make_backup: bool = True) -> dict:
        summary = {"encrypted": [], "backed_up": [], "skipped": []}
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_root = config.BACKUP_DIR / f"pre-infection-{stamp}"

        config.RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        config.KEY_FILE.write_bytes(self.key)   # demo only: real gangs keep this remote

        self._log("== SIMULATED ATTACK STARTED (sandbox only) ==")
        self._log("Vector: user-selected files inside sample_files/")

        for f in sorted(files):
            if not is_allowed_path(f):
                summary["skipped"].append(str(f))
                self._log(f"REFUSED (outside sandbox): {f.name}")
                continue
            if f.name.endswith(config.ENCRYPTED_SUFFIX) or f.name == config.RANSOM_NOTE_NAME:
                continue
            rel = f.relative_to(config.SAMPLE_DIR)
            if make_backup:
                dst = backup_root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dst)
                summary["backed_up"].append(str(rel))
            encrypt_file(f, self.key)
            f.rename(f.with_name(f.name + config.ENCRYPTED_SUFFIX))
            summary["encrypted"].append(str(rel))
            self._log(f"encrypted: {rel}")

        note = config.SAMPLE_DIR / config.RANSOM_NOTE_NAME
        note.write_text(build_ransom_note(self.key), encoding="utf-8")
        self._log(f"ransom note dropped: {config.RANSOM_NOTE_NAME}")
        self._log("== END OF ATTACK: sandbox files are 'locked' ==")
        return summary