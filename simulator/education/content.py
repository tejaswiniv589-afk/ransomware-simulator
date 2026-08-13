"""Educational content rendered in the Education tab."""

SECTIONS = [
    ("1 | The REAL ransomware kill chain", [
        "Delivery: phishing attachments/macros, exploit kits, USB drops, or brute-forced RDP/VPN.",
        "Execution: loader runs via living-off-the-land binaries (powershell, wmic, mshta).",
        "Persistence & evasion: run keys, scheduled tasks; disables AV/AMSI; deletes Volume Shadow Copies (vssadmin delete shadows /all).",
        "Discovery & lateral movement: enumerates shares, steals credentials (LSASS/Mimikatz), spreads via PsExec/WMI/RDP.",
        "Exfiltration: double-extortion gangs upload sensitive data before locking it.",
        "Encryption: AES (fast) for file bodies + RSA (asymmetric) to seal keys. The private key never touches the victim.",
        "Payment pressure: deadlines, leak sites, auctions. Paying funds the ecosystem; 20-50% never get a working decryptor.",
    ]),
    ("2 | What this simulator does (and does NOT) reproduce", [
        "Reproduces safely: encryption + renaming, ransom note delivery, key-based recovery, backup restore.",
        "Out of scope by design: persistence, lateral movement, shadow-copy deletion, real C2, payment.",
        "Safety: every file operation is gated to ./sample_files; anything else is refused.",
    ]),
    ("3 | Defense in depth (what actually stops ransomware)", [
        "1. Backups - #1 defense: 3-2-1 rule (3 copies, 2 media, 1 offline/immutable). Test restores regularly.",
        "2. Patch management: internet-facing apps, browsers, VPN, mail gateways first; kill legacy SMBv1.",
        "3. Least privilege: standard-user accounts, LAPS for local admin, app allowlisting.",
        "4. Endpoint protection: EDR with behavioral detection and tamper protection; AMSI on.",
        "5. Email security: DMARC/SPF/DKIM, attachment sandboxing, phishing simulations for staff.",
        "6. Network: micro-segmentation, monitor PsExec/WMI anomalies, restrict outbound egress.",
        "7. MFA everywhere; no RDP exposed to the internet.",
        "8. IR plan: pull the network cable (don't power off - RAM evidence), restore from immutable backup, call IR.",
        "9. Check No More Ransom decryptors before paying. Then never pay.",
    ]),
    ("4 | Live demo script (click order and why)", [
        "1. 'Encrypt selected files' -> watch the Attack/Defense log annotate each step.",
        "2. 'Show ransom note' -> read the scare text; notice threats are the ONLY leverage left when backups exist.",
        "3. Recovery path A: 'Recover with key' -> one wrong character = permanent loss (why paying is a gamble).",
        "4. Recovery path B: 'Restore from backup' -> free, always works, zero negotiation.",
        "5. 'Reset demo' -> repeat as a phishing-awareness exercise.",
    ]),
]


def education_text() -> str:
    lines = ["RANSOMWARE - BEHAVIOR & DEFENSE (EDUCATION)", "=" * 60, ""]
    for title, bullets in SECTIONS:
        lines.append(title)
        lines.append("-" * len(title))
        lines += ["  • " + b for b in bullets]
        lines.append("")
    return "\n".join(lines)