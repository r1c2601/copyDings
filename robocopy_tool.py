import json
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext


def get_app_dir() -> str:
    """Gibt das Verzeichnis der EXE (PyInstaller) oder des Skripts zurück."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


CONFIG_FILE = os.path.join(get_app_dir(), "robocopy_config.json")


class RobocopyTool:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Robocopy Schnellstart")
        self.root.geometry("720x440")
        self.root.minsize(580, 360)

        self.source_var = tk.StringVar()
        self.target_var = tk.StringVar()

        self.load_config()
        self.build_ui()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.source_var.set(data.get("source", ""))
                    self.target_var.set(data.get("target", ""))
            except Exception as e:
                messagebox.showwarning(
                    "Konfiguration",
                    f"Konnte gespeicherte Pfade nicht laden:\n{e}",
                )

    def save_config(self, show_info: bool = True) -> bool:
        source = self.source_var.get().strip().strip('"')
        target = self.target_var.get().strip().strip('"')

        if not source or not target:
            messagebox.showwarning(
                "Fehlende Angabe",
                "Bitte sowohl Quelle als auch Zielverzeichnis ausfüllen.",
            )
            return False

        self.source_var.set(source)
        self.target_var.set(target)

        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(
                    {"source": source, "target": target},
                    f,
                    indent=2,
                    ensure_ascii=False,
                )
            if show_info:
                self.append_log("Pfade gespeichert und übernommen.\n")
            return True
        except Exception as e:
            messagebox.showerror(
                "Fehler beim Speichern",
                f"Konnte Pfade nicht speichern:\n{e}",
            )
            return False

    def browse_source_folder(self):
        path = filedialog.askdirectory(
            title="Quellordner auswählen",
            initialdir=self.source_var.get() or None,
        )
        if path:
            self.source_var.set(os.path.normpath(path))

    def browse_source_file(self):
        path = filedialog.askopenfilename(
            title="Quelldatei auswählen",
            initialdir=self.source_var.get() or None,
        )
        if path:
            self.source_var.set(os.path.normpath(path))

    def browse_target_folder(self):
        path = filedialog.askdirectory(
            title="Zielverzeichnis auswählen",
            initialdir=self.target_var.get() or None,
        )
        if path:
            self.target_var.set(os.path.normpath(path))

    def build_robocopy_args(self, source: str, target: str) -> list[str]:
        """
        Baut die Argumente für robocopy.
        Unterstützt sowohl Quellordner als auch einzelne Quelldateien.
        Bei Ordnern: /E (inkl. Unterordner, auch leer)
        Bei Dateien: <Quellordner> <Zielordner> <Dateiname>
        """
        norm_source = os.path.normpath(source)
        norm_target = os.path.normpath(target)

        if os.path.isfile(norm_source):
            src_dir = os.path.dirname(norm_source)
            src_file = os.path.basename(norm_source)
            return ["robocopy", src_dir, norm_target, src_file, "/R:2", "/W:2"]
        return ["robocopy", norm_source, norm_target, "/E", "/R:2", "/W:2"]

    def run_robocopy(self):
        if not self.save_config(show_info=False):
            return

        source = self.source_var.get().strip()
        target = self.target_var.get().strip()

        if not os.path.exists(source):
            messagebox.showerror(
                "Quelle nicht gefunden",
                f"Die angegebene Quelle existiert nicht:\n{source}",
            )
            return

        cmd = self.build_robocopy_args(source, target)
        self.append_log(f"\n--- Starte: {' '.join(cmd)} ---\n")

        try:
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="oem",
                errors="replace",
                creationflags=creationflags,
            )

            assert process.stdout is not None
            for line in process.stdout:
                self.append_log(line)
                self.root.update_idletasks()

            return_code = process.wait()
            if return_code <= 7:
                self.append_log(f"--- Fertig (Robocopy Exit-Code: {return_code}) ---\n")
            else:
                self.append_log(
                    f"--- Fehler / Abbruch (Robocopy Exit-Code: {return_code}) ---\n"
                )
                messagebox.showwarning(
                    "Robocopy Hinweis",
                    f"Robocopy wurde mit Code {return_code} beendet.",
                )

        except FileNotFoundError:
            messagebox.showerror(
                "Robocopy fehlt",
                "robocopy.exe wurde nicht gefunden (nur unter Windows verfügbar).",
            )
        except Exception as e:
            messagebox.showerror(
                "Ausführungsfehler",
                f"Fehler beim Starten von Robocopy:\n{e}",
            )

    def append_log(self, text: str):
        self.log_box.configure(state="normal")
        self.log_box.insert(tk.END, text)
        self.log_box.see(tk.END)
        self.log_box.configure(state="disabled")

    def build_ui(self):
        pad = {"padx": 10, "pady": 6}

        frame_src = tk.Frame(self.root)
        frame_src.pack(fill="x", **pad)
        tk.Label(frame_src, text="1. Quelle:", width=10, anchor="w").pack(side="left")
        tk.Entry(frame_src, textvariable=self.source_var).pack(
            side="left", fill="x", expand=True, padx=(0, 6)
        )
        tk.Button(
            frame_src, text="Ordner...", command=self.browse_source_folder
        ).pack(side="left", padx=(0, 4))
        tk.Button(
            frame_src, text="Datei...", command=self.browse_source_file
        ).pack(side="left")

        frame_dst = tk.Frame(self.root)
        frame_dst.pack(fill="x", **pad)
        tk.Label(frame_dst, text="2. Ziel:", width=10, anchor="w").pack(side="left")
        tk.Entry(frame_dst, textvariable=self.target_var).pack(
            side="left", fill="x", expand=True, padx=(0, 6)
        )
        tk.Button(
            frame_dst, text="Ordner...", command=self.browse_target_folder
        ).pack(side="left")

        frame_actions = tk.Frame(self.root)
        frame_actions.pack(fill="x", padx=10, pady=(2, 8))
        tk.Button(
            frame_actions,
            text="Speichern & Übernehmen",
            command=lambda: self.save_config(show_info=True),
        ).pack(side="left", padx=(0, 8))
        tk.Button(
            frame_actions,
            text="Robocopy ausführen",
            command=self.run_robocopy,
        ).pack(side="left")

        self.log_box = scrolledtext.ScrolledText(
            self.root, height=14, state="disabled", wrap="word"
        )
        self.log_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))


if __name__ == "__main__":
    root = tk.Tk()
    app = RobocopyTool(root)
    root.mainloop()
