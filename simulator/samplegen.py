"""Generates the harmless demo files that play the role of 'victim data'."""
import base64
from pathlib import Path

TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)

FILES = {
    "readme.txt": (
        "SAMPLE FILES (simulated victim data)\n"
        "------------------------------------\n"
        "These stand in for the documents/photos/DBs a real employee\n"
        "machine would hold. The 'Reset demo' button regenerates them.\n"),
    "documents/quarterly-report-Q3.txt": (
        "ACME CORP - Q3 2026 DRAFT REPORT\n"
        "================================\n"
        "Revenue: $1.2M  Costs: $810k  Net: +$390k\n"
        "Review meeting: board room, Monday 9am. Draft, do not share.\n"),
    "documents/client-nda-agreement.md": (
        "# Mutual NDA - Draft\n\n"
        "- Parties: ACME Corp / Example Ltd\n"
        "- Term: 24 months\n"
        "- Legal review pending\n"),
    "notes/server-checklists.txt": (
        "Ops checklist - INTERNAL USE ONLY\n"
        "--------------------------------\n"
        " - SQL backup nightly 02:00 to nas-02\n"
        " - DB restore drill: 1st of every month\n"),
    "spreadsheets/budget-2026.csv": (
        "project,owner,cost\n"
        "marketing,Jane,45000\n"
        "infra,Tom,120000\n"
        "security,Ana,60000\n"),
    "config/app-settings.json": (
        '{\n  "app": "demo-app",\n  "version": "2.4.1",\n'
        '  "endpoint": "https://api.example.com/v2",\n  "retry": 3\n}\n'),
    "images/company-logo.png": TINY_PNG,
}


def create_default_samples(root: Path) -> int:
    """(Re)create the sample tree. Returns number of files written."""
    root.mkdir(parents=True, exist_ok=True)
    for rel, data in FILES.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data) if isinstance(data, bytes) else p.write_text(data, encoding="utf-8")
    return len(FILES)