# CopyDings v1.0

**Portable Windows-Werkbank für robustes Kopieren, Dateiverwaltung, Suchen und Aufräumen.**  
*Portable Windows workbench for robust copying, file management, searching, and cleanup.*

---

## 🇩🇪 Deutsch

### Überblick
**CopyDings** ist eine portable Windows-Desktop-Anwendung (GUI), die für Umgebungen **ohne lokale Python-Installation und ohne Administratorrechte** entwickelt wurde. Sie bündelt zuverlässige **Robocopy**-Transfers mit einer integrierten Dateiverwaltung (**DateiDings**) und einer direkten Lösch-Sektion (**Hardcore-LöschDings**).

### Funktionsmodule

#### 1. KopierDings (Robocopy-Engine)
- **Quelle & Ziel symmetrisch wählen:** Beide Pfade unterstützen die Auswahl von **Ordnern oder Dateien** über „Auswählen…“.
- **Pfad-Tausch:** Ein Klick auf `⇅ Quelle ↔ Ziel tauschen` kehrt die Kopierrichtung um und speichert den Stand.
- **Erzwungene Sicherung (`*_alt`):** Bestehende Dateien/Ordner im Ziel werden vor dem Überschreiben in einen Zeitstempel-Unterordner `_alt/<TTMMJJJJ_HHMMSS>` verschoben – sicher wiederholbar bei mehreren Durchläufen. Mit der Option *„Vorher fragen“* lässt sich der Ablauf entschärfen.
- **Ordnerstruktur & Optionen:** Unterstützung für `/E` (inkl. Unterordner), reine Ordnerbaum-Erstellung mit einstellbarer Tiefe, `/XO` (nur Neueres), `/MIR` (Spiegeln mit automatischem Schutz von `*_alt`), `/MT:16` (Ultraschnelles Kopieren), `/R:0 /W:0` (nicht warten) und Probelauf `/L`.
- **Klartext-Auswertung & PDF-Export:** Interpretiert Robocopy-Exit-Codes und stellt am Ende jedes Laufs eine sauber ausgerichtete Zusammenfassung (`Insgesamt`, `Kopiert`, `Überspr.`, `Keine Üb.`, `FEHLER`, `Extras`) bereit. Protokolle lassen sich inkl. Fehlerdiagnose als PDF exportieren.

#### 2. DateiDings (Explorer, Suche & Serien-Tools)
- **2-Spalten-Umbenennen:** Getrennte Spalten für `Dateiname` und `Endung` – Doppelklick benennt direkt inline um.
- **Einzeln & Mehrfachumbenennen (Serie):** Unter „Umbenennen…“ stehen Einzelumbenennung (mit vorausgefülltem Namen) und Serien-Umbenennung mit automatischem Zähler (z. B. `02_`, `03_`, …) bei geschützter Dateiendung bereit.
- **Ampel-Status:** Zeigt auf einen Blick, ob eine Datei Admin-Rechte benötigt (*rot*), noch „zugelassen“ werden muss (*gelb*), das Archiv-Flag trägt (*blau/halb*) oder frei ist (*grün*).
- **Dateinamen- & Inhaltssuche:** Durchsucht den angegebenen Pfad inkl. aller Unterordner – auch innerhalb von `.docx`, `.xlsx` und `.xlsm` (XML-Inhalt) – im Hintergrund mit Live-Fortschritt und Abbruch-Button.
- **ZIP, Zulassen & Sperre lösen:** Packen (inkl. optionalem Backup-Zeitstempel), Entpacken (*Schnell hier* oder in benanntes Verzeichnis), Entfernen von `Zone.Identifier` („Zulassen“) und Beenden blockierender Prozesse ohne Löschen der Datei.

#### 3. Hardcore-LöschDings (Rote Zone)
- **Direktes Löschen ohne Papierkorb:** Mit vorgeschalteter Sicherheitsabfrage, Attribut-Reset (`-R -S -H`), optionalem Beenden sperrender Prozesse und Reboot-Fallback (`MoveFileExW`).
- **Schnellaktionen:** Papierkorb und Temp-Verzeichnisse ohne Rückfrage leeren.

### Rahmenbedingungen & Technik
- **Zielplattform:** Windows (10/11)
- **GUI & Nebenläufigkeit:** `Tkinter` / `CustomTkinter` + Hintergrund-Threads (`threading`), damit die Oberfläche bei Kopier-, Such- und Löschvorgängen bedienbar bleibt.
- **Deployment:** Portable `.exe` (z. B. über PyInstaller / GitHub Actions).
- **Konfiguration:** Speicherung von Pfaden und Optionen in der Windows-Registry (`HKCU\Software\CopyDings`). Optionale Admin-Zugangsdaten werden **niemals** gespeichert und beim Beenden aus dem Speicher gelöscht.

### Build (Portable EXE)
```powershell
pip install pyinstaller reportlab
pyinstaller --onefile --noconsole --name CopyDings robocopy_werkbank.py
```

---

## 🇬🇧 English

### Overview
**CopyDings** is a portable Windows desktop application (GUI) designed for environments **without a local Python installation and without administrator privileges**. It combines reliable **Robocopy** transfers with an integrated file manager (**DateiDings**) and a direct deletion section (**Hardcore-LöschDings**).

### Core Modules

#### 1. KopierDings (Robocopy Engine)
- **Symmetrical Source & Target Selection:** Both fields support selecting **folders or files** via "Auswählen…".
- **Path Swap:** Click `⇅ Quelle ↔ Ziel tauschen` to instantly swap source and target paths.
- **Versioned Backup (`*_alt`):** Existing target items are moved into a timestamped subfolder `_alt/<DDMMYYYY_HHMMSS>` before copying, preventing data loss across repeated runs. Can be paired with a confirmation prompt (*"Vorher fragen"*).
- **Options & Structure:** Supports `/E` (subdirectories), folder-tree-only creation with configurable depth, `/XO` (newer only), `/MIR` (mirror with automatic `*_alt` exclusion), `/MT:16` (high-speed multithreaded copy), `/R:0 /W:0` (no wait on retries), and dry-run `/L`.
- **Plain-Text Summary & PDF Export:** Automatically appends a fixed-width summary table (`Insgesamt`, `Kopiert`, `Überspr.`, `Keine Üb.`, `FEHLER`, `Extras`) to avoid Robocopy column shifting, and exports logs with failure diagnostics as PDF.

#### 2. DateiDings (Explorer, Search & Batch Tools)
- **Two-Column Inline Rename:** Separate columns for filename stem and extension—double-click to edit inline.
- **Single & Batch Rename (Series):** Choose between single rename (pre-filled stem) or batch rename with auto-incrementing serial prefixes (e.g., `02_`, `03_`, …) while preserving file extensions.
- **Traffic-Light Status:** Visually flags items requiring admin rights (*red*), blocked by `Zone.Identifier` (*yellow*), having the archive flag set (*half/blue*), or ready (*green*).
- **Filename & Content Search:** Recursively searches folders and network shares—including inside `.docx`, `.xlsx`, and `.xlsm` XML content—in a background thread with live counter and cancel button.
- **ZIP, Unblock & Unlock:** Create ZIP archives (with optional timestamped backup naming), extract here or to a named folder, strip `Zone.Identifier` streams, and terminate locking processes without deleting files.

#### 3. Hardcore-LöschDings (Red Zone)
- **Direct Permanent Deletion:** Bypasses the Recycle Bin after an explicit confirmation dialog, resets attributes (`-R -S -H`), optionally kills locking processes, and falls back to delete-on-reboot (`MoveFileExW`).
- **Quick Cleanup:** One-click emptying of the Recycle Bin and temporary directories without prompts.

### Requirements & Architecture
- **Target OS:** Windows (10/11)
- **GUI & Threading:** `Tkinter` / `CustomTkinter` with background threads (`threading`) to keep the UI responsive during heavy file operations.
- **Deployment:** Portable `.exe` (built via PyInstaller / GitHub Actions).
- **Configuration:** Saves paths and preferences to the Windows Registry (`HKCU\Software\CopyDings`). Optional session admin credentials are **never** persisted and are cleared from memory on exit.

### Build (Portable EXE)
```powershell
pip install pyinstaller reportlab
pyinstaller --onefile --noconsole --name CopyDings robocopy_werkbank.py
```

---

*License: Add your preferred license (e.g., MIT) here.*