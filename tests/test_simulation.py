"""Tests: crypto round-trip, sandbox gate, attack + recovery flow."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from simulator import config
from simulator.crypto_engine import decrypt_bytes, encrypt_bytes, generate_key
from simulator.recovery import collect_encrypted, recover_with_key
from simulator.simulation import RansomwareSimulation, is_allowed_path


class CryptoRoundTrip(unittest.TestCase):
    def test_roundtrip(self):
        key = generate_key()
        plain = b"hello sandbox"
        self.assertEqual(decrypt_bytes(encrypt_bytes(plain, key), key), plain)

    def test_wrong_key_fails(self):
        k1, k2 = generate_key(), generate_key()
        with self.assertRaises(Exception):
            decrypt_bytes(encrypt_bytes(b"x", k1), k2)


class SandboxGate(unittest.TestCase):
    def test_allowed_and_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(config, "SAMPLE_DIR", root / "sample_files"):
                self.assertTrue(is_allowed_path(root / "sample_files" / "a.txt"))
                self.assertFalse(is_allowed_path(root / "elsewhere" / "a.txt"))


class AttackRecoveryFlow(unittest.TestCase):
    def test_attack_and_recover(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = root / "sample_files"
            sample.mkdir()
            (sample / "victim.txt").write_text("secret", encoding="utf-8")
            with patch.object(config, "SAMPLE_DIR", sample), \
                 patch.object(config, "BACKUP_DIR", root / "backups"), \
                 patch.object(config, "RUNTIME_DIR", root / "runtime"), \
                 patch.object(config, "KEY_FILE", root / "runtime" / "k.key"):
                sim = RansomwareSimulation()
                sim.encrypt_files([sample / "victim.txt"])
                self.assertTrue((sample / "victim.txt.encrypted").exists())
                self.assertTrue((sample / config.RANSOM_NOTE_NAME).exists())
                out = recover_with_key(sim, sim.key)
                self.assertEqual(len(out["restored"]), 1)
                self.assertEqual((sample / "victim.txt").read_text("utf-8"), "secret")
                self.assertEqual(collect_encrypted(sample), [])


if __name__ == "__main__":
    unittest.main()