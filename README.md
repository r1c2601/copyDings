# Robocopy Schnellstart

Kleines Tkinter-GUI-Tool für Windows, das Quellpfad (Ordner oder einzelne Datei) und Zielverzeichnis dauerhaft in `robocopy_config.json` direkt neben der `.exe` bzw. dem Skript speichert und `robocopy` ausführt.

## EXE über GitHub Actions bauen

1. Inhalt dieses Archivs in ein GitHub-Repository hochladen (inkl. verstecktem Ordner `.github/workflows/build-exe.yml`).
2. Im Repository den Tab **Actions** öffnen.
3. Der Workflow **Build Windows EXE** startet bei einem Push auf `main`/`master` automatisch (oder manuell über **Run workflow**).
4. Nach Abschluss im Workflow-Lauf unter **Artifacts** das Paket `RobocopySchnellstart-exe` herunterladen.

## Lokal unter Windows bauen

Alternativ `build_exe.bat` doppelklicken oder im Terminal ausführen:

```bat
pip install pyinstaller
pyinstaller --onefile --windowed --name RobocopySchnellstart robocopy_tool.py
```

Die fertige Datei liegt anschließend unter `dist\RobocopySchnellstart.exe`.
