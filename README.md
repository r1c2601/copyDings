# CopyDings v1.0

Einzeldatei-Windows-GUI (`CopyDings.exe`, gebaut mit PyInstaller `--onefile --windowed`).
Einstellungen werden unter `HKCU\Software\CopyDings` in der Registry gespeichert; Admin-Benutzername und Passwort bleiben ausschließlich im Arbeitsspeicher und werden beim Beenden automatisch entfernt.

Ampel-Spalte (`🚦`) zwischen Auswahlhaken und Dateiname:
- `🔴`: nur mit Admin veränder-/löschbar
- `🟡`: Datei muss zugelassen werden (`Zone.Identifier`)
- `🟢🔵`: Datei wurde noch nie gesichert (Archiv-Flag `0x20` gesetzt)
- `🟢`: nichts davon trifft zu
