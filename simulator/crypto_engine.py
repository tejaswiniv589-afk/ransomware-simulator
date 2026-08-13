"""Reversible encryption used by the simulation (educational only).

Fernet = AES-128-CBC + HMAC-SHA256. Real ransomware commonly uses
AES for bulk files + RSA to protect the key. Here the key is stored
locally by design so the recovery workflow can be practised safely.
"""
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

__all__ = ["generate_key", "encrypt_bytes", "decrypt_bytes",
           "encrypt_file", "decrypt_file", "InvalidToken"]


def generate_key() -> bytes:
    return Fernet.generate_key()


def encrypt_bytes(plaintext: bytes, key: bytes) -> bytes:
    return Fernet(key).encrypt(plaintext)


def decrypt_bytes(ciphertext: bytes, key: bytes) -> bytes:
    return Fernet(key).decrypt(ciphertext)


def encrypt_file(path: Path, key: bytes) -> None:
    path.write_bytes(encrypt_bytes(path.read_bytes(), key))


def decrypt_file(path: Path, key: bytes) -> None:
    path.write_bytes(decrypt_bytes(path.read_bytes(), key))