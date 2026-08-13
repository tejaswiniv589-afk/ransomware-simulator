"""Central configuration and SAFETY constants for the simulator."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# The ONLY directory the simulator is allowed to read/write.
SAMPLE_DIR = BASE_DIR / "sample_files"
BACKUP_DIR = BASE_DIR / "backups"          # pre-infection snapshots
RUNTIME_DIR = BASE_DIR / "runtime"         # demo "attacker key" lives here
LOGS_DIR = BASE_DIR / "logs"

ENCRYPTED_SUFFIX = ".encrypted"
RANSOM_NOTE_NAME = "RANSOM_NOTE.txt"
KEY_FILE = RUNTIME_DIR / "simulator_key.key"
LOG_FILE = LOGS_DIR / "simulation.log"

APP_NAME = "Ransomware Behavior Simulator"