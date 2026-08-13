"""Recovery: decrypt with key, or restore from pre-infection backup."""
import shutil
from pathlib import Path

from cryptography.fernet import InvalidToken

from . import config
from .crypto_engine import decrypt_bytes


def collect_encrypted(root: Path) -> list[Path]:
    return [p for p in root.rglob(f"*{config.ENCRYPTED_SUFFIX}") if p.is_file()]


def recover_with_key(sim, key: bytes) -> dict:
    """Decrypt every *.encrypted file. Wrong key => files stay locked."""
    summary = {"restored": [], "failed": []}
    sim._log("== RECOVERY ATTEMPT (key provided) ==")
    for f in collect_encrypted(config.SAMPLE_DIR):
        orig = f.with_name(f.name[: -len(config.ENCRYPTED_SUFFIX)])
        try:
            orig.write_bytes(decrypt_bytes(f.read_bytes(), key))
            f.unlink()
            summary["restored"].append(orig.name)
            sim._log(f"decrypted OK: {orig.name}")
        except (InvalidToken, ValueError):
            summary["failed"].append(f.name)
            sim._log(f"KEY REJECTED for {f.name} - stays locked (like real life)")
    if not summary["failed"]:
        note = config.SAMPLE_DIR / config.RANSOM_NOTE_NAME
        if note.exists():
            note.unlink()
            sim._log("ransom note removed")
        sim._log("== RECOVERY COMPLETE - key was correct ==")
    else:
        sim._log("== FILES STILL LOCKED - this is the reality after paying a wrong/absent key ==")
    return summary


def restore_from_backup(sim) -> int:
    """Copy the newest pre-infection snapshot back over the sandbox."""
    if not config.BACKUP_DIR.exists():
        return 0
    snapshots = sorted(p for p in config.BACKUP_DIR.iterdir() if p.is_dir())
    if not snapshots:
        return 0
    latest = snapshots[-1]
    count = 0
    for src in latest.rglob("*"):
        if src.is_dir():
            continue
        rel = src.relative_to(latest)
        dst = config.SAMPLE_DIR / rel
        if dst.name.endswith(config.ENCRYPTED_SUFFIX):   # overwrite any encrypted twin
            dst = dst.with_name(dst.name[: -len(config.ENCRYPTED_SUFFIX)])
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        count += 1
    for f in collect_encrypted(config.SAMPLE_DIR):
        f.unlink()
    note = config.SAMPLE_DIR / config.RANSOM_NOTE_NAME
    if note.exists():
        note.unlink()
    sim._log(f"== RESTORED {count} files from pre-infection snapshot (3-2-1 backup defense) ==")
    return count