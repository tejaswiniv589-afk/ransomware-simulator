"""Tkinter UI: file tree, action buttons, log + education panes."""
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from .. import config
from ..crypto_engine import decrypt_bytes
from ..education.content import education_text
from ..recovery import collect_encrypted, recover_with_key, restore_from_backup
from ..samplegen import create_default_samples
from ..simulation import RansomwareSimulation, build_ransom_note


class KeyDialog(tk.Toplevel):
    """Ask for the recovery key (pre-filled with the demo key)."""

    def __init__(self, master, demo_key: str):
        super().__init__(master)
        self.title("Enter recovery key")
        self.result = None
        ttk.Label(self, text="Paste the decryption key (demo key pre-filled):").pack(
            padx=12, pady=(12, 4), anchor="w")
        self.entry = ttk.Entry(self, width=72)
        self.entry.insert(0, demo_key)
        self.entry.pack(padx=12, fill="x")
        ttk.Label(self, text="In a real attack this key lives on the attacker's server.\n"
                             "The demo stores it locally so you can practise recovery.",
                  foreground="#555").pack(padx=12, pady=6, anchor="w")
        btns = ttk.Frame(self)
        btns.pack(pady=(6, 12))
        ttk.Button(btns, text="Decrypt", command=self._ok).pack(side="left", padx=6)
        ttk.Button(btns, text="Cancel", command=self.destroy).pack(side="left")
        self.entry.focus_set()
        self.grab_set()
        self.bind("<Return>", lambda _e: self._ok())

    def _ok(self):
        self.result = self.entry.get().strip()
        self.destroy()


class RansomNoteDialog(tk.Toplevel):
    """Shows the ransom note full-screen-ish with a close button."""

    def __init__(self, master, text: str):
        super().__init__(master)
        self.title("RANSOM NOTE (simulation)")
        self.geometry("720x560")
        txt = tk.Text(self, wrap="word", font=("Consolas", 10))
        txt.pack(fill="both", expand=True)
        txt.insert("1.0", text)
        txt.configure(state="disabled")
        ttk.Button(self, text="I understand - close", command=self.destroy).pack(pady=8)


class SimulatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{config.APP_NAME} - EDUCATIONAL SANDBOX")
        self.geometry("1150x720")
        self.minsize(960, 600)
        self.sim = RansomwareSimulation()
        self.locked = False
        self._build_ui()
        if not config.SAMPLE_DIR.exists():            # ← NEW: auto-generate on first run
            from ..samplegen import create_default_samples
            create_default_samples(config.SAMPLE_DIR)
            self._append_log("[init] Sample files generated for first run.")
        self._refresh_tree()
        self._append_log("[init] Demo ready. The sandbox is ./sample_files - nothing else can be touched.")

    # ---------- UI construction ----------
    def _build_ui(self):
        toolbar = ttk.Frame(self, padding=(8, 6))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="\u26a0 Encrypt selected files", command=self.on_encrypt).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Show ransom note", command=self.on_show_note).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Recover with key", command=self.on_recover).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Restore from backup", command=self.on_restore_backup).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Reset demo", command=self.on_reset).pack(side="right", padx=4)

        panes = ttk.PanedWindow(self, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=8, pady=(0, 4))

        left = ttk.Frame(panes)
        ttk.Label(left, text="Victim files (sample_files/ only)").pack(anchor="w")
        self.tree = ttk.Treeview(left, columns=("size",), selectmode="extended")
        self.tree.heading("#0", text="Path")
        self.tree.heading("size", text="Size")
        self.tree.column("size", width=80, anchor="e")
        vsb = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        right = ttk.Frame(panes)
        nb = ttk.Notebook(right)
        nb.pack(fill="both", expand=True)

        self.log_text = tk.Text(nb, wrap="word", state="disabled")
        nb.add(self.log_text, text="Attack / Defense log")

        edu = tk.Text(nb, wrap="word", state="disabled")
        edu.insert("1.0", education_text())
        edu.configure(state="disabled")
        nb.add(edu, text="Education")

        panes.add(left, weight=3)
        panes.add(right, weight=2)

        self.status = ttk.Label(self, text="Ready - select files, then click Encrypt",
                                relief="sunken", anchor="w", padding=(6, 2))
        self.status.pack(fill="x", side="bottom")

    # ---------- helpers ----------
    def _append_log(self, line: str):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", line + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _flush_events(self):
        for line in self.sim.events:
            self._append_log(line)
        self.sim.events.clear()

    def _refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        self.tree.tag_configure("locked", foreground="#c0392b")

        def add_node(parent: str, path: Path):
            for child in sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
                iid = child.relative_to(config.SAMPLE_DIR).as_posix()
                if child.is_dir():
                    self.tree.insert(parent, "end", iid=iid, text=child.name + "/", open=True)
                    add_node(iid, child)
                else:
                    tags = ("locked",) if child.name.endswith(config.ENCRYPTED_SUFFIX) else ()
                    self.tree.insert(parent, "end", iid=iid, text=child.name,
                                     values=(f"{child.stat().st_size} B",), tags=tags)

        if config.SAMPLE_DIR.exists():
            add_node("", config.SAMPLE_DIR)

    def _selected_files(self) -> list[Path]:
        out = []
        for iid in self.tree.selection():
            p = config.SAMPLE_DIR / Path(iid)
            if p.is_file():
                out.append(p)
        return out

    # ---------- actions ----------
    def on_encrypt(self):
        if self.locked:
            messagebox.showinfo("Already locked", "Files are already encrypted. Use Recover or Restore, or Reset.")
            return
        files = self._selected_files()
        if not files:
            if not messagebox.askyesno("No files selected",
                                       "No files selected.\n\nEncrypt ALL files in the sandbox instead?"):
                return
            files = [p for p in config.SAMPLE_DIR.rglob("*")
                     if p.is_file() and not p.name.endswith(config.ENCRYPTED_SUFFIX)
                     and p.name != config.RANSOM_NOTE_NAME]
        if not files:
            n = create_default_samples(config.SAMPLE_DIR)
            self._refresh_tree()
            messagebox.showinfo("Sample files created",
                                f"No sandbox files existed, so {n} demo files were generated.\n"
                                "Select them (or use Encrypt-all) and try again.")
            return
        summary = self.sim.encrypt_files(files)
        self.locked = True
        self._refresh_tree()
        self._flush_events()
        self.status["text"] = (f"LOCKED: {len(summary['encrypted'])} files encrypted, "
                               f"{len(summary['backed_up'])} snapshotted to backups/")
        self.on_show_note()

    def on_show_note(self):
        RansomNoteDialog(self, build_ransom_note(self.sim.key))

    def on_recover(self):
        if not collect_encrypted(config.SAMPLE_DIR):
            messagebox.showinfo("Nothing to recover", "No encrypted files found in the sandbox.")
            return
        dlg = KeyDialog(self, self.sim.key.decode())
        self.wait_window(dlg)
        if dlg.result is None:
            return
        summary = recover_with_key(self.sim, dlg.result.encode())
        self._flush_events()
        self._refresh_tree()
        if summary["failed"]:
            messagebox.showerror("Key rejected",
                                 "Wrong or missing key - files remain locked.\n\n"
                                 "In reality this is the risk you take paying random groups: "
                                 "no key, no data.")
        else:
            self.locked = False
            self.status["text"] = "RECOVERED with key. Note: in real life only the attacker holds this key."
            messagebox.showinfo("Recovered",
                                "Files decrypted successfully (simulation).\n\n"
                                "Educational point: you only had this key because the demo saved it. "
                                "Backups are the only recovery you can rely on.")

    def on_restore_backup(self):
        if not config.BACKUP_DIR.exists() or not any(config.BACKUP_DIR.iterdir()):
            messagebox.showinfo("No backup found", "No pre-infection snapshot exists yet.")
            return
        count = restore_from_backup(self.sim)
        self.locked = False
        self._flush_events()
        self._refresh_tree()
        self.status["text"] = f"RESTORED {count} files from snapshot."
        messagebox.showinfo("Restored from backup",
                            f"{count} files recovered from the pre-infection snapshot.\n\n"
                            "This is defense #1: 3-2-1 backups (3 copies, 2 media, 1 offline/immutable).")

    def on_reset(self):
        for f in collect_encrypted(config.SAMPLE_DIR):
            f.unlink()
        note = config.SAMPLE_DIR / config.RANSOM_NOTE_NAME
        if note.exists():
            note.unlink()
        n = create_default_samples(config.SAMPLE_DIR)
        self.sim = RansomwareSimulation()
        self.locked = False
        self._refresh_tree()
        self._append_log(f"[reset] sandbox regenerated ({n} files), new session key issued.")
        self.status["text"] = "Demo reset - new session ready."


def main():
    app = SimulatorApp()
    app.mainloop()