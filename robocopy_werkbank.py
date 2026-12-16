import json
import os
import re
import ctypes
from ctypes import wintypes
import shutil
import stat
import subprocess
import sys
import threading
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk
import zipfile as pyzipfile

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle


def get_app_dir() -> str:
    """Verzeichnis der EXE (PyInstaller) oder des Skripts ermitteln."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


APP_ICON_PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAMlklEQVR4nN1be3BcVRn/fefce/eZ3WxImqYkIFboQLAWeVZAWkfFQcEBJFrGF49hmEEGBgVUdDaRUWCccUZEFMcXOuNjq2JRQK3SIoqAKC0lpdjaUkof5NFks7t3d++953z+cfcmoc0mu8napPxm7szuveece77f/c53vu875xDmAmaaU/1GgYiPzIuYCRmWSLM4Mi+sA2kWft/SdfXNqKkUM2HtWgEiBUABAE6/zsQFa5IQMIACgFi9XZ4jKu9kR+Oxp0bRR874ozQLoBfo69MztTKzCmcyEj09vtC3/KHLbF90XjgaXmFIsZgIKWJtQjPV0FJjwQAEMUMoBo8ojYFyydlSHjr4N9y9esdhfa+C6bsdNPDZP54QWdx6VTQaPgvCaHMcJ+W5bkwpHYLW8zsciFgYRtk0pG2FrBFiPWyXipvs13MP4p5VW5BOC/T1MjC1nahOADOBiMWdf/toMtV8jSDZkbeLbU7ZaWWQBNWiPkcODIBYa9MKHYxFwwMEHszlcj9zv3DO9yolaCoSppKBkMkI9PTo8D3P3NaUTFxWsJ122y4eR0RErAGC9meAhUIB+zMBMzFJYgbC4dDeplj4QD5n/7n4zx19OKW/PJUmHC5BeoOBvtWedffTtyUSyU9mxwrtruJWwW6lIi0UqauBwQwtDDIksslEfJ9dKD5SvPX025BhgR56g0144/jNZCT6VnvyK09elmxuvjybzXW4WrcK9rQv+IIXHgAIRCTYY6U4OTqa64rHY+8JffWZ69FDCpmMnFx4goB0WuCKKzTueKIr0ZK6vpC3l7iaWoRWGocSdVSAiFixZoqPjeW64qmmK/HFDSvQ06Mm+zETgnV3E4g4moxdLYRYYpfKnQLeUSp8ACKC0mVPtylPLYq3pa7FIcPeF46Z0NOjcPMTHZFYZGU+Z7cTiYXj6s4F7I/bQt7uCIWt5Uj/vRt9pAMt8Ano3SgBwFwUXQXQYsd1WogVHyVjfiYQsWJXc5P2uDWSCL3Xv71xEgHdgwwAoYj1TsdxUgwpjlyAcYRABMdxmkNGaDnSaYHeVQrwCfDV/7oHTFOKDk+pCBFqVn+q45o/+J6657lRYYg2jK1sDvwGA1zR9FBXs5CUUp4OBZVmgiDA0+y7YTP3AYYg6PnRKyJmKAWLiBJIxdsAHEQvaCIalDEDDKPWL88MeJ5GImqwIJqWBCLA1Yx80SNhzOekwgRmCUVmcGeCAENzreOeABAz7lh9QvFjb29zyq72reVU1FUUxBSEbz+3L/TAs/tC0hRgrl0VCARVR/kZISf0sLZ8wCQIAjxXY/mSuLplZUc554CaLEyrNsyAIYAvntdVyvQPWMNZh2BMrzUTlf1LWqKm4vWibgIAAAwkQgY7CnA87ccXjGnNhqP859+7eFkhX1YkBGqyB54GHt42aK3bNmxKSQ0nYXYEEGGo4FLR00QExC3JgiYEquo9MPCBpQlPTHo+nWZLCXY90EdPSbmf+/PuyHf/sTdkhCR0A4fDLAkAHK3JUYzmsOT1/x01v/+v/VZJaWIQXF09E6UqKh1oiyUo0PLJzQMMNIckf+bsY8sru5q8G85YUv7llgFrtOSREI3ThNkRoBntMUsvikruHyyJax5+OVq0PV8kBsIxc4YGUCnKKOdd37CIQ9SGALgaLw7ZcsOn3pFLhiW3RA0eKXpENL3m1IPZEQDAY8AUwLZhWxbLiqywREvYwM8vPwmnLY6BmUHTeNLBLPCXXWO49uEdKE8lUdjAQMEVr2bLYvmiqAIRDOFfnuaG+BSzJiCASQQSBKfo4RNnL8Gq4xN11b/85Bb8cHMCjz53AIiaU1pGpZkVg4dtF17BhWcQYAgY5tztwZwJ0JgYv6mwhGKG1r7XN2NdZoCA609vx1mLopCWhKoQQJV2iYBlLVaoyQSnz++kkZKHkqfx++0j2Lq/AN8ozr7/cyZgMkZKHiQRmLimOFJWCl18YgoXn5iarmgIAG4+u2P8Ru8FXVjz6+1Yt3UIZtgYJ65eNM4vJcKrY/7aRL2Bj2KGp6tfXHEzgv+OYkQMgfsuOgGxiAGleNbBVuMIYMbJrRH/Z51V5STjNtVFlfxz8N+sOESdTRaOaw5DKz3rzEVDI5P/R8hbLdgMbMRcseDzfaLy9aca4o0gfMESEMxuLw7aKGueyD00GAuWgCD8fXDzIM68fxN2jZbHHaBG0jCvBGgGVMWjq3Y1hw0UHIXTHtiMX/QP+UYRtUWStWDOfkAQ19TbH391G1VDR0v694uexv2XnoiDBRefzLyMJ87M4r4PLoVs0JCYEwHMlWhOMyTRYfFMNWj2hd82VETfxj0YKLrQIExWbq6U+c9gEed2NmHNqa1YsTiGj/3yZZx637/x2ytPwbJjwnVllqbCrAkgALYHnHFsk7fy+GbvH1sGjJI3c2cq3i8GbRfv+9lLeG1PDkhasKQ4LKdCBAiPETUFVMXP2HzDCtz46E6c/p3n8a0PLUXElHOaD+smgBkgQ2D7UEHuzTniuKSlf3DJSfajy1rlWZ1RC4AppvFKNHxt2TpYxGv7C/jIOR345vvfgqgpQHT4RhNPMyKmgCQ/LyhA+NZFb8WFb0vh0+t2YDjvwDqSrjADkIIwUvDo1j/tjAzZijoThr5p5aLy+V1xD6htPYkAkABuPqsDS5osNIcNJEMSiUOuloiBSCWTLCsuoacZHzopha03rMCl3a1w8i6Uri3+OBSzGgKaGdISWL/9oHnBjzc1ndOZUF5J85rTWuWa7mP85zP0JsgCucEsAIas4tpMbipwiZVmLIqa+E3PMnz/xBRuX/8Kso7vEtejC7OeBpkBwxLYn3PEQ/2D5u82H7BeeN2WwbOZEMgUrMuMp9UnXTTNkhIRjb+nK2HBlJW5qE4tmNMsoBmQkmCZEo7HiFui5vnZYz+Ci5pi2uWzqe55mmEIQklp3L5+N+79+z7AEpCS6k6Vzd0PYN9rU2BsGbQrLmv1OVozwMRoj5lgzbjv2f04+aK3wpIEOQULgasgiSqBkS/88wcKuHrdDmzak4MZNfzEzCzsYEMSIkozZNjAQ/1D+OPyNly4tHnGOt1tUTx45cm49bFdWP2TfkQsedicLgjI2h7u/+BSvKsrDlEZE/c+ewBfenw3co6CFTPn5BA1hIAgdeVq4JJfbMM172zHGUtiEKCqlpkZiFkCt5zfiYG8c1hqXDMgCXh8ZxbDRReCCAcKLm56bBcymwZgxUyELAlXzXNOMAAzICTBZeA7T+2tsRL8NbNqLmQlNX58cwh/fXUMH//Vf7BnpDT+1WdYjKoJDc0JMvvTiozWti4ABEHN1F+RAZCQuGPDHqzfmYXrKFjRCZVvRD6goQQAE7m7Rrb36EvDIEvCsGTDcwITfgA7GmC9ELfGmCEDAmjAmiBVTI0aX7sT41aqf1uWNY8KKSvbzhcOD4rnnARhJoIQwgVoDIP2EACgF2zA31oqQFT2Ltw0YBqiWHL8bYaYfbZ5gcEnUJqG7SlvGC88MwKGvxkcANDrbxkru94myzJHSSt+U+wRDOBviELYMrOuq/rxRJ+H3g0SGN8n6G8ZKw/nNhLRgGkaWabAuX4zgIRBsKUhhu28/bh/b5UGAgKIGJmMxD2rXykWS/+KxaMH2M9cHP0EELSGQCwe3eeU3W14ce+//UMUNIkAAOi/ggGmwlD2R0QYCFvG6xpSNG4lfj7AzBDClBgxTWN4bDj3Y6ztUdjaPT68JwjoI43MWoG7Vm/LjeUfbErEX5PgnD8UjkYSmJkEEVBKJpt258fsdbjzvCeRyUisnThHdLihy7BED+nI15/7WjQW/fDoaL5TMZoEH1Xb5jWTEAQqNjfHdpfL7pOFXftuxPl5Dz1X6MmnRqaw9ExI9xK2JkLRMy+4M5aIrxrLFZeUHafD3x8YRB9VdwbOB8ZXEJkEMQRMQw4lE9HXinbpucLOXZ/Hty8bDs5BTa5YLVajgCXjrmduTCbiPYrRWigU213XSyFIXvL8OwoMAFSx1swwDGMsFg0fME06mB+zHylteOrr+MNN5amEB6b9gkxIg9BHGl/eeGZTKnWVFbG6mSlVLjkpzy3HldYWeL5PkRILKR3TNApWKDQqJUacUnn72Ejhp+g715/yqggP1Htw8ksbT4u0pN4dsqy3C0O0QnOSwAZYz48ikGD44z2rNQ87rvuSnc0+ifR5TwNgpFmgL/D/qzRR04vSLNCLyXuJCTesb0Fr4hhImHAcwJqzOPXBgf9OJRRyzhC+sXoEwbHeoM+Vub5xCA4oL1TM4mD37FWXmdA77zbQxxu1sy78Dzcxy6WTw8iqAAAAAElFTkSuQmCC"


AMPEL_DOT_B64 = {
    "rot": "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAdklEQVR4nGNgoBAw4pKol5X9j8xvfPwYq1oWXBpjOTlRJaDi6AahcOplZf9jaEQDi79/RzGEiRTNMJche48Jn2JiABMptmNzBXVcMPAGND5+zLj4+3eiNSFHJfW8QKwr0BMSRvrGlZRhhuNNytgMQnYhQeeRAwAefzfDHeW92wAAAABJRU5ErkJggg==",
    "gelb": "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAdklEQVR4nGNgoBAw4pJo9eX7j8yv3vwJq1oWXBpT036hyUDE0Q1C4bT68v3H1IgKZs9iQzGEiRTNMJche48Jn2JiABMptmNzBXVcMPAGVG/+xDh7FhvRmpCjknpeINYV6AkJI33jSsoww/EmZWwGIbuQoPPIAQCMwDjtOYLavAAAAABJRU5ErkJggg==",
    "halb": "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAApklEQVR4nGNgoBAw4pLgF9fagsz/+PKaDzZ1LLg0svcoeKOIlzBswWYQigv4xbW2oGtEBz9LHmxFNoSJFM0MDAwMn3PneiN7jwmfYnTw5mEthhgTsbYja0Z2BVEuwGYzigvI1UzQAEKa4QZ8fHnN52fJg63EauadnAyPSqwuIMZmGMBISJ9z5+KNDWTbMQyAGcLAAIkqdI0MDASSMjaDYABXZqIYAADgwkuj/HBRBQAAAABJRU5ErkJggg==",
    "gruen": "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAeElEQVR4nGNgoBAw4pIQCdb9j8x/s/YyVrUsuDQyBciiijMw/MdmEApHJFj3P7pGdPBvw2MUQ5hI0QxzGbL3mPApJgYwkWI7NldQxwUDb8CbtZcZ/214TLQm5KiknheIdQV6QsJI37iSMsxwvEkZm0HILiToPHIAAKgrN53N1/iYAAAAAElFTkSuQmCC",
}


TRASH_BIN_FUN_B64 = "iVBORw0KGgoAAAANSUhEUgAAACIAAAAiCAYAAAA6RwvCAAACEklEQVR4nNWYv0vDQBTHv4p7f4DU5TZxUNQ/waVgNyfbQd3qpC6lOChSiiRDCVmsU6sO6mCd3Cq49E+o4tI1iyK0dhMRdNCL1+QuvTuSol8IJO9+vA/v3r3eFfgjGhM1VM+bn2E7297ICP35Gqrnzc+t9eWHsCGoji9u54OAXIi394/IH160x1mIfC4dQQz8yufSvqWf0JloZW1H2HZzeSQ9T4mQRtlxssBPREYZDap8Lo1Js7ZaIqQBSEZkZnFJ2oG3b6fdkho3FGRmcQm7ewfSILzxw2BKhDTGA3uMUEMj0mm3lJaGN15G/yciVDp5UjEPwweh2i8W3HfDsoU2VSmB7BcLeH16dL/jU3MA4LPpwEiBeBM2PjU34Jxnq5iHbqKyY0XJq5WsXgiRTUVKS2NYtrsc9BsA18aq3+0hlkyg3+2FAyJyFJQTKbKAWDIBAIglE0iRBTw7975+kdYRFoKKwoQCwm7XIJuKtM4jhmX7HOvWDyqtiJydnsCwbBiWjenZ37pxdnoSPUin3ZIu2WwNCR1ER8/OvW/L9rs97q7RyhFVGHaX8CCAn3uN7JlV5VwiszT1qzu87G1euyAqMCyQ15nIPgwC0MiRIGe8HzlZuSDbG5mx+tWd8gQ68kaj7DjZgTtoiZDGpFlbBb7vHVEAABiA4IJQGACgQGHKC0AhAMHfEhQmalEIIQhVVEAsANUXpadDGh7eRf4AAAAASUVORK5CYII="
TEMP_BROOM_FUN_B64 = "iVBORw0KGgoAAAANSUhEUgAAACIAAAAiCAYAAAA6RwvCAAABhElEQVR4nM3YL27DMBQG8G9RBnqEAR9hLNsBKgUVd7wkrHADLogGEpDBsZDyDA9V6gGysB2hoEco2KQMVC9y/rhx5OdqH6lUW3q/PL9UcoF/khvdQpn5NXexx5dfbb3eQpn59cPzzzc3gvL1dns/BGp9UWZ+HUSpK0OTKpe97njXRgBAEKW9o/d0m6+RWIiiBXHRDRkmF9eDKMVifVwSxklHCDGGUcMO6RY3wcRCFM5nJN1tjPaxQrpPb4pghUyZh6GwQIYQU7rBAuFAWEO4ENYQLgRgAbF5Q9ggMkywmp+sCltDVAR92nZjMmSoE6v5yfo3ZBLk0nFwYIwgJjNhixmFmA7mdj9z//pu9zOnCCMIFdBhOBBGkG5RFwgA8Mc2yDBpFaOZGTuuqfGA8w2syqURIt1tGoRNN6pc4vP97qMF0UVXiOs41DQQXVco3e7YpNuN18PhqXXti4UoFuvjEjjfO7hDD6oiBiGEAQACcaYLIASg+VtCvQq6DCG0EIorkAqg/AFHTbHvIcwKygAAAABJRU5ErkJggg=="


REG_PATH = r"Software\CopyDings"
REG_VALUE = "ConfigJson"


def split_name_and_ext(filename: str, is_dir: bool) -> tuple[str, str]:
    """Trennt Namen und Endung für die 2-Spalten-Ansicht (inkl. Dotfiles wie .gitignore)."""
    if is_dir:
        return filename, ""
    if filename.startswith(".") and filename.count(".") == 1:
        # Dotfile wie .gitignore -> Name leer, Endung gitignore (wie gewünscht)
        return "", filename[1:]
    base, ext = os.path.splitext(filename)
    if ext.startswith("."):
        ext = ext[1:]
    return base, ext


def join_name_and_ext(name: str, ext: str, is_dir: bool) -> str:
    """Fügt Name und Endung wieder zusammen."""
    name = name.strip()
    ext = ext.strip().lstrip(".")
    if is_dir:
        return name
    if not ext:
        return name
    return f"{name}.{ext}"


def make_unique_alt_path(target_path: str) -> str:
    """Erzeugt Pfad für *_alt (bzw. *_alt_2, *_alt_3 ...), falls *_alt bereits existiert."""
    parent = os.path.dirname(target_path)
    base = os.path.basename(target_path)
    if os.path.isdir(target_path):
        candidate = os.path.join(parent, f"{base}_alt")
        idx = 2
        while os.path.exists(candidate):
            candidate = os.path.join(parent, f"{base}_alt_{idx}")
            idx += 1
        return candidate

    stem, ext = os.path.splitext(base)
    candidate = os.path.join(parent, f"{stem}_alt{ext}")
    idx = 2
    while os.path.exists(candidate):
        candidate = os.path.join(parent, f"{stem}_alt_{idx}{ext}")
        idx += 1
    return candidate


def unblock_file_zone_identifier(path: str) -> tuple[bool, str]:
    """Entfernt den NTFS Zone.Identifier Stream ('Zulassen')."""
    if os.name != "nt" or not os.path.isfile(path):
        return True, "OK"
    zone_stream = f"{path}:Zone.Identifier"
    try:
        if os.path.exists(zone_stream):
            os.remove(zone_stream)
        return True, "Freigegeben"
    except PermissionError:
        return False, "Zugriff verweigert"
    except Exception as exc:
        return False, str(exc)




def has_zone_identifier(path: str) -> bool:
    """Prüft, ob die Datei den NTFS Zone.Identifier Stream ('Zulassen'-Schutz) besitzt."""
    if os.name != "nt" or not os.path.isfile(path):
        return False
    try:
        return os.path.exists(f"{path}:Zone.Identifier")
    except Exception:
        return False


def requires_admin_to_modify(path: str) -> bool:
    """Prüft heuristisch, ob für Ändern/Löschen Admin-Rechte erforderlich sind."""
    try:
        if os.name == "nt":
            norm_p = os.path.normcase(os.path.abspath(path))
            for env_key in ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData"):
                base = os.environ.get(env_key, "")
                if base:
                    norm_b = os.path.normcase(os.path.abspath(base))
                    if norm_p == norm_b or norm_p.startswith(norm_b + os.sep):
                        return True
        if os.path.isdir(path):
            return not os.access(path, os.W_OK | os.X_OK)
        parent = os.path.dirname(os.path.abspath(path))
        if not os.access(path, os.W_OK) or not os.access(parent, os.W_OK):
            return True
        # Kurzer Schreib-Probeöffner ohne Inhalt zu verändern
        with open(path, "r+b"):
            pass
        return False
    except PermissionError:
        return True
    except OSError:
        return True
    except Exception:
        return False


def is_archive_flag_set(path: str) -> bool:
    """
    Prüft das Windows-Archiv-Attribut (FILE_ATTRIBUTE_ARCHIVE = 0x20).
    Ist das Flag gesetzt, wurde die Datei seit Erstellung/Änderung noch nicht gesichert.
    """
    if os.path.isdir(path):
        return False
    if os.name == "nt":
        try:
            attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
            if attrs != 0xFFFFFFFF:
                return bool(attrs & 0x20)
        except Exception:
            return False
    return False


def compute_ampel_status(path: str, is_dir: bool) -> tuple[str, str]:
    """
    Liefert (status_key, label_text) für die Ampel-Spalte:
    - rot: nur mit Admin veränder-/löschbar
    - gelb: Datei muss 'zugelassen' werden (Zone.Identifier vorhanden)
    - halb: Datei wurde noch nie gesichert (Archiv-Flag gesetzt)
    - gruen: nichts davon trifft zu
    """
    if requires_admin_to_modify(path):
        return "rot", ""
    if not is_dir and has_zone_identifier(path):
        return "gelb", ""
    if not is_dir and is_archive_flag_set(path):
        return "halb", ""
    return "gruen", ""


def analyze_robocopy_failure(exit_code: int, log_text: str) -> list[dict]:
    """Erkennt typische Fehler und Exit-Codes und liefert verständliche Hinweise."""
    findings: list[dict] = []
    seen_codes: set[str] = set()

    def add(code_key: str, title: str, summary: str, causes: str, fixes: str):
        if code_key not in seen_codes:
            seen_codes.add(code_key)
            findings.append(
                {
                    "code": code_key,
                    "title": title,
                    "summary": summary,
                    "causes": causes,
                    "fixes": fixes,
                }
            )

    if "0x00000005" in log_text or "FEHLER 5" in log_text or "Access is denied" in log_text:
        add(
            "ERROR_5",
            "Zugriff verweigert (Win32 Fehler 5 / 0x00000005)",
            "Windows oder das Zielsystem verweigert das Lesen, Überschreiben oder Löschen einer Datei/eines Ordners.",
            "Datei wird gerade von einem Programm oder Benutzer gesperrt, fehlende NTFS-/SMB-Berechtigungen oder Virenscanner/Endpoint-Schutz blockiert den Zugriff.",
            "Laufende Programme/Prozesse beenden, SMB-/Ordnerrechte prüfen, den Schutzverlauf des Virenscanners kontrollieren oder 'Bei Fehlern nicht warten (/R:0 /W:0)' nutzen.",
        )

    if "0x00000020" in log_text or "FEHLER 32" in log_text or "sharing violation" in log_text.lower():
        add(
            "ERROR_32",
            "Freigabeverletzung / Datei in Verwendung (Win32 Fehler 32)",
            "Eine andere Anwendung hat die Datei exklusiv geöffnet und blockiert den Schreib- oder Änderungszugriff.",
            "Offene Dokumente, laufende EXE/DLL-Dateien, Datenbank-Locks oder ein aktiver Indexer/Scanner.",
            "Zugreifende Anwendung schließen bzw. Dienst kurz anhalten und den Lauf erneut starten.",
        )

    if "0x00000035" in log_text or "FEHLER 53" in log_text or "network path was not found" in log_text.lower():
        add(
            "ERROR_53",
            "Netzwerkpfad nicht gefunden (Win32 Fehler 53)",
            "Der Ziel- oder Quell-Netzwerkpfad ist unter diesem Namen/Laufwerk nicht erreichbar.",
            "Netzlaufwerk nicht verbunden, VPN/Netzwerk unterbrochen, Tippfehler im UNC-/Laufwerkspfad oder Zielhost offline.",
            "Pfad im Explorer prüfen, Netzwerkverbindung/Freigabe testen oder ggf. direkt den UNC-Pfad (\\Server\Freigabe) eintragen.",
        )

    if "0x00000070" in log_text or "FEHLER 112" in log_text:
        add(
            "ERROR_112",
            "Nicht genügend Speicherplatz auf dem Datenträger (Win32 Fehler 112)",
            "Auf dem Ziellaufwerk oder der Ziel-Freigabe ist zu wenig freier Speicherplatz vorhanden.",
            "Zielplatte voll, Quota-Limit erreicht oder große Datenmengen mit /MIR bzw. *_alt-Kopie belegen doppelten Platz.",
            "Freien Speicherplatz auf dem Ziel prüfen, alte *_alt-Stände aufräumen oder ein anderes Ziel wählen.",
        )

    if "Maximale Anzahl von Wiederholungsversuchen" in log_text or "Retry limit exceeded" in log_text.lower():
        add(
            "RETRY_LIMIT",
            "Maximale Wiederholungsversuche überschritten",
            "Robocopy hat bei problematischen Elementen alle eingestellten Wiederholungen ohne Erfolg ausgeschöpft.",
            "Dauerhafte Dateisperre, instabile Netzwerkverbindung oder wiederholte Zugriffs-/Rechtefehler.",
            "Im Log die betroffene Datei direkt vor der Meldung prüfen, Ursache beheben und bei Bedarf /R:1 /W:1 oder /R:0 /W:0 einsetzen.",
        )

    if exit_code >= 8:
        add(
            f"EXIT_{exit_code}",
            f"Kopier-Fehlerstatus (Exit-Code {exit_code})",
            f"Der Kopiervorgang meldet mit Exit-Code {exit_code} (alles ab 8 bedeutet, dass mindestens ein Fehler bzw. fehlgeschlagener Kopiervorgang aufgetreten ist).",
            "Ein oder mehrere Dateien oder Verzeichnisse konnten nicht vollständig kopiert, überschrieben oder gespiegelt werden.",
            "Im Protokoll nach 'FEHLER' oder 'ERROR' suchen, betroffene Pfade gezielt prüfen und danach einen Kontrolllauf (ggf. mit Probelauf /L) starten.",
        )

    return findings






def _split_domain_user(raw_user: str) -> tuple[str | None, str]:
    r"""Trennt DOMAIN\user oder user@domain sauber für LogonUserW / CreateProcessWithLogonW."""
    raw_user = raw_user.strip()
    if "\\" in raw_user:
        dom, usr = raw_user.split("\\", 1)
        return (dom.strip() or "."), usr.strip()
    if "@" in raw_user:
        return None, raw_user
    return ".", raw_user


class AdminImpersonationContext:
    """
    Wechselt für den aktuellen Thread temporär in den Sicherheitskontext der im Kopf
    hinterlegten Admin-Zugangsdaten (LogonUserW + ImpersonateLoggedOnUser), damit auch in
    einer normalen Benutzer-Sitzung lokale Schreib-, Umbenenn-, Pack- und Löschvorgänge
    ohne UAC-Rückfrage direkt unter diesem Konto laufen.
    """

    LOGON32_LOGON_INTERACTIVE = 2
    LOGON32_LOGON_NEW_CREDENTIALS = 9
    LOGON32_PROVIDER_DEFAULT = 0

    def __init__(self, enabled: bool, user: str, password: str):
        self.enabled = bool(enabled and os.name == "nt" and user.strip() and password)
        self.user = user.strip()
        self.password = password
        self._token = wintypes.HANDLE()
        self._impersonated = False

    def __enter__(self):
        if not self.enabled:
            return self
        domain, username = _split_domain_user(self.user)
        advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
        ok = advapi32.LogonUserW(
            username,
            domain,
            self.password,
            self.LOGON32_LOGON_INTERACTIVE,
            self.LOGON32_PROVIDER_DEFAULT,
            ctypes.byref(self._token),
        )
        if not ok:
            ok = advapi32.LogonUserW(
                username,
                domain,
                self.password,
                self.LOGON32_LOGON_NEW_CREDENTIALS,
                self.LOGON32_PROVIDER_DEFAULT,
                ctypes.byref(self._token),
            )
        if ok and self._token:
            if advapi32.ImpersonateLoggedOnUser(self._token):
                self._impersonated = True
        return self

    def __exit__(self, _exc_type, _exc, _tb):
        if self._impersonated:
            try:
                ctypes.WinDLL("advapi32", use_last_error=True).RevertToSelf()
            except Exception:
                pass
            self._impersonated = False
        if self._token:
            try:
                ctypes.WinDLL("kernel32", use_last_error=True).CloseHandle(self._token)
            except Exception:
                pass
            self._token = wintypes.HANDLE()


def run_process_with_admin_logon(
    cmd: list[str],
    user: str,
    password: str,
    stdout_pipe: bool = False,
) -> subprocess.Popen:
    """
    Startet unter Windows einen Kindprozess (z. B. Kopiervorgang) direkt mit den
    hinterlegten Admin-Zugangsdaten über CreateProcessWithLogonW (ohne UAC-Dialog).
    """
    if os.name != "nt" or not user.strip() or not password:
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        return subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE if stdout_pipe else subprocess.DEVNULL,
            stderr=subprocess.STDOUT if stdout_pipe else subprocess.DEVNULL,
            text=stdout_pipe,
            encoding="oem" if stdout_pipe else None,
            errors="replace" if stdout_pipe else None,
            creationflags=flags,
        )

    class STARTUPINFOW(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("lpReserved", wintypes.LPWSTR),
            ("lpDesktop", wintypes.LPWSTR),
            ("lpTitle", wintypes.LPWSTR),
            ("dwX", wintypes.DWORD),
            ("dwY", wintypes.DWORD),
            ("dwXSize", wintypes.DWORD),
            ("dwYSize", wintypes.DWORD),
            ("dwXCountChars", wintypes.DWORD),
            ("dwYCountChars", wintypes.DWORD),
            ("dwFillAttribute", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("wShowWindow", wintypes.WORD),
            ("cbReserved2", wintypes.WORD),
            ("lpReserved2", ctypes.POINTER(ctypes.c_byte)),
            ("hStdInput", wintypes.HANDLE),
            ("hStdOutput", wintypes.HANDLE),
            ("hStdError", wintypes.HANDLE),
        ]

    class PROCESS_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("hProcess", wintypes.HANDLE),
            ("hThread", wintypes.HANDLE),
            ("dwProcessId", wintypes.DWORD),
            ("dwThreadId", wintypes.DWORD),
        ]

    domain, username = _split_domain_user(user)
    cmdline = subprocess.list2cmdline(cmd)
    si = STARTUPINFOW()
    si.cb = ctypes.sizeof(si)
    si.dwFlags = 0x00000001
    si.wShowWindow = 0
    pi = PROCESS_INFORMATION()

    LOGON_WITH_PROFILE = 0x00000001
    CREATE_NO_WINDOW = 0x08000000

    advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
    ok = advapi32.CreateProcessWithLogonW(
        username,
        domain,
        password,
        LOGON_WITH_PROFILE,
        None,
        ctypes.create_unicode_buffer(cmdline),
        CREATE_NO_WINDOW,
        None,
        None,
        ctypes.byref(si),
        ctypes.byref(pi),
    )
    if ok:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

        class _WinLogonProc:
            def __init__(self, h_proc, h_thread, pid_val):
                self._h_proc = h_proc
                self._h_thread = h_thread
                self.pid = int(pid_val)
                self.stdout = iter(())

            def poll(self):
                res = kernel32.WaitForSingleObject(self._h_proc, 0)
                if res == 0:
                    code = wintypes.DWORD(0)
                    kernel32.GetExitCodeProcess(self._h_proc, ctypes.byref(code))
                    return int(code.value)
                return None

            def wait(self):
                kernel32.WaitForSingleObject(self._h_proc, 0xFFFFFFFF)
                code = wintypes.DWORD(0)
                kernel32.GetExitCodeProcess(self._h_proc, ctypes.byref(code))
                kernel32.CloseHandle(self._h_thread)
                kernel32.CloseHandle(self._h_proc)
                return int(code.value)

            def kill(self):
                kernel32.TerminateProcess(self._h_proc, 1)

            def terminate(self):
                self.kill()

        return _WinLogonProc(pi.hProcess, pi.hThread, pi.dwProcessId)  # type: ignore[return-value]

    return subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE if stdout_pipe else subprocess.DEVNULL,
        stderr=subprocess.STDOUT if stdout_pipe else subprocess.DEVNULL,
        text=stdout_pipe,
        encoding="oem" if stdout_pipe else None,
        errors="replace" if stdout_pipe else None,
        creationflags=CREATE_NO_WINDOW,
    )




def send_to_recycle_bin_no_prompt(path: str) -> tuple[bool, str]:
    """Verschiebt Datei oder Ordner unter Windows direkt in den Papierkorb (ohne Dialog/Rückfrage)."""
    if not os.path.exists(path):
        return True, "Bereits nicht mehr vorhanden"
    if os.name == "nt":
        # SHFileOperationW: FO_DELETE = 3, FOF_ALLOWUNDO = 0x40, FOF_NOCONFIRMATION = 0x10, FOF_SILENT = 0x4, FOF_NOERRORUI = 0x400
        class SHFILEOPSTRUCTW(ctypes.Structure):
            _fields_ = [
                ("hwnd", wintypes.HWND),
                ("wFunc", wintypes.UINT),
                ("pFrom", wintypes.LPCWSTR),
                ("pTo", wintypes.LPCWSTR),
                ("fFlags", wintypes.USHORT),
                ("fAnyOperationsAborted", wintypes.BOOL),
                ("hNameMappings", ctypes.c_void_p),
                ("lpszProgressTitle", wintypes.LPCWSTR),
            ]

        p_from = os.path.normpath(path) + "\0\0"
        op = SHFILEOPSTRUCTW()
        op.hwnd = None
        op.wFunc = 3  # FO_DELETE
        op.pFrom = p_from
        op.pTo = None
        op.fFlags = 0x40 | 0x10 | 0x4 | 0x400
        op.fAnyOperationsAborted = False
        op.hNameMappings = None
        op.lpszProgressTitle = None
        res = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
        if res == 0 and not op.fAnyOperationsAborted:
            return True, "In Papierkorb verschoben"
        return False, f"SHFileOperation Code {res}"

    # Fallback außerhalb Windows
    try:
        if os.path.isdir(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
        return True, "Entfernt"
    except Exception as exc:
        return False, str(exc)


def find_locking_pids_windows(file_path: str) -> list[int]:
    """Ermittelt unter Windows per Restart Manager (rstrtmgr.dll) PIDs, die eine Datei sperren."""
    if os.name != "nt" or not os.path.exists(file_path):
        return []
    try:
        rstrtmgr = ctypes.WinDLL("rstrtmgr")
        session_handle = wintypes.DWORD(0)
        session_key = (wintypes.WCHAR * 256)()
        res = rstrtmgr.RmStartSession(ctypes.byref(session_handle), 0, session_key)
        if res != 0:
            return []
        try:
            files = (wintypes.LPCWSTR * 1)(file_path)
            res = rstrtmgr.RmRegisterResources(session_handle, 1, files, 0, None, 0, None)
            if res != 0:
                return []

            class RM_UNIQUE_PROCESS(ctypes.Structure):
                _fields_ = [("dwProcessId", wintypes.DWORD), ("ProcessStartTime", wintypes.FILETIME)]

            class RM_PROCESS_INFO(ctypes.Structure):
                _fields_ = [
                    ("Process", RM_UNIQUE_PROCESS),
                    ("strAppName", wintypes.WCHAR * 256),
                    ("strServiceShortName", wintypes.WCHAR * 64),
                    ("ApplicationType", wintypes.DWORD),
                    ("AppStatus", wintypes.ULONG),
                    ("TSSessionId", wintypes.DWORD),
                    ("bRestartable", wintypes.BOOL),
                ]

            needed = wintypes.UINT(0)
            proc_count = wintypes.UINT(0)
            reason = wintypes.DWORD(0)
            res = rstrtmgr.RmGetList(
                session_handle,
                ctypes.byref(needed),
                ctypes.byref(proc_count),
                None,
                ctypes.byref(reason),
            )
            if res == 234 and needed.value > 0:  # ERROR_MORE_DATA
                proc_count = wintypes.UINT(needed.value)
                info_arr = (RM_PROCESS_INFO * proc_count.value)()
                res = rstrtmgr.RmGetList(
                    session_handle,
                    ctypes.byref(needed),
                    ctypes.byref(proc_count),
                    info_arr,
                    ctypes.byref(reason),
                )
                if res == 0:
                    my_pid = os.getpid()
                    return [
                        int(info_arr[i].Process.dwProcessId)
                        for i in range(proc_count.value)
                        if int(info_arr[i].Process.dwProcessId) not in (0, 4, my_pid)
                    ]
            return []
        finally:
            rstrtmgr.RmEndSession(session_handle)
    except Exception:
        return []


def _is_file_currently_locked(file_path: str) -> bool:
    if os.name != "nt" or not os.path.isfile(file_path):
        return False
    try:
        with open(file_path, "r+b"):
            return False
    except PermissionError:
        return True
    except OSError as exc:
        return getattr(exc, "winerror", 0) in (32, 33, 5)
    except Exception:
        return False


def _find_pids_by_window_title_or_cmd(file_path: str) -> set[int]:
    """Sucht unter Windows Prozesse, deren Fenstertitel oder Befehlszeile den Dateinamen enthält."""
    if os.name != "nt":
        return set()
    base_name = os.path.basename(file_path)
    stem_name = os.path.splitext(base_name)[0]
    my_pid = os.getpid()
    found: set[int] = set()
    ps_script = (
        "$b = $env:CD_LOCK_BASE; $s = $env:CD_LOCK_STEM; "
        "Get-CimInstance Win32_Process | Where-Object { "
        "($_.CommandLine -and ($_.CommandLine -like ('*' + $b + '*'))) "
        "} | Select-Object -ExpandProperty ProcessId; "
        "Get-Process | Where-Object { "
        "$_.MainWindowTitle -and ($_.MainWindowTitle -like ('*' + $b + '*') -or ($s.Length -ge 3 -and $_.MainWindowTitle -like ('*' + $s + '*'))) "
        "} | Select-Object -ExpandProperty Id"
    )
    env = os.environ.copy()
    env["CD_LOCK_BASE"] = base_name
    env["CD_LOCK_STEM"] = stem_name
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=6,
            env=env,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        for line in (res.stdout or "").splitlines():
            line = line.strip()
            if line.isdigit():
                pid_val = int(line)
                if pid_val not in (0, 4, my_pid):
                    found.add(pid_val)
    except Exception:
        pass
    return found


def kill_locking_processes(path: str, log_cb=None) -> int:
    """Sucht sperrende Prozesse (Restart Manager + Fenstertitel/Kommandozeile + EXE) und beendet sie."""
    if os.name != "nt":
        return 0
    import time
    my_pid = os.getpid()
    pids: set[int] = set()
    targets: list[str] = [path]
    if os.path.isdir(path):
        for r_dir, _dirs, files in os.walk(path):
            for fn in files:
                targets.append(os.path.join(r_dir, fn))
                if len(targets) >= 200:
                    break
            if len(targets) >= 200:
                break

    for t in targets:
        for pid in find_locking_pids_windows(t):
            if pid not in (0, 4, my_pid):
                pids.add(pid)
        for pid in _find_pids_by_window_title_or_cmd(t):
            pids.add(pid)

    killed = 0
    for pid in sorted(pids):
        if log_cb:
            log_cb(f"[Sperre lösen] Beende blockierenden Prozess PID {pid}...\n")
        r = subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if r.returncode == 0:
            killed += 1

    # Fallback: falls eine EXE mit identischem Namen läuft
    base = os.path.basename(path)
    if base.lower().endswith(".exe"):
        r = subprocess.run(
            ["taskkill", "/F", "/IM", base, "/T"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if r.returncode == 0:
            killed += 1

    # Falls Datei weiterhin aktiv gesperrt ist (z. B. Viewer hält Handle ohne Fenstertitel),
    # typische Office-/Viewer-Prozesse hart beenden, wenn der Nutzer explizit die Sperre löst.
    if os.path.isfile(path) and _is_file_currently_locked(path):
        ext_l = os.path.splitext(path)[1].lower()
        app_map = {
            ".xlsx": ["EXCEL.EXE"],
            ".xlsm": ["EXCEL.EXE"],
            ".xls": ["EXCEL.EXE"],
            ".csv": ["EXCEL.EXE"],
            ".docx": ["WINWORD.EXE"],
            ".doc": ["WINWORD.EXE"],
            ".pptx": ["POWERPNT.EXE"],
            ".pdf": ["Acrobat.exe", "AcroRd32.exe", "msedge.exe", "SumatraPDF.exe", "PDFXEdit.exe"],
            ".png": ["Microsoft.Photos.exe", "PhotosApp.exe", "i_view64.exe", "i_view32.exe", "XnView.exe", "mspaint.exe"],
            ".jpg": ["Microsoft.Photos.exe", "PhotosApp.exe", "i_view64.exe", "i_view32.exe", "XnView.exe", "mspaint.exe"],
            ".jpeg": ["Microsoft.Photos.exe", "PhotosApp.exe", "i_view64.exe", "i_view32.exe", "XnView.exe", "mspaint.exe"],
            ".bmp": ["Microsoft.Photos.exe", "PhotosApp.exe", "i_view64.exe", "i_view32.exe", "XnView.exe", "mspaint.exe"],
            ".gif": ["Microsoft.Photos.exe", "PhotosApp.exe", "i_view64.exe", "i_view32.exe", "XnView.exe", "mspaint.exe"],
            ".tif": ["Microsoft.Photos.exe", "PhotosApp.exe", "i_view64.exe", "i_view32.exe", "XnView.exe", "mspaint.exe"],
            ".tiff": ["Microsoft.Photos.exe", "PhotosApp.exe", "i_view64.exe", "i_view32.exe", "XnView.exe", "mspaint.exe"],
        }
        for img_name in app_map.get(ext_l, []):
            r = subprocess.run(
                ["taskkill", "/F", "/IM", img_name, "/T"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if r.returncode == 0:
                killed += 1
                if log_cb:
                    log_cb(f"[Sperre lösen] Prozess {img_name} beendet.\n")

    if killed:
        time.sleep(0.3)
    return killed


def hardcore_delete_path(path: str, kill_locks: bool = True, log_cb=None) -> tuple[bool, str]:
    """Löscht Datei oder Ordner direkt ohne Papierkorb (inkl. Attribut-Reset, Prozess-Kill & Reboot-Fallback)."""
    if not os.path.exists(path):
        return True, "Bereits nicht mehr vorhanden"

    def _force_writable(func, p, _exc_info):
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
        except Exception:
            pass
        func(p)

    if os.name == "nt":
        subprocess.run(
            ["attrib", "-R", "-S", "-H", path] + (["/S", "/D"] if os.path.isdir(path) else []),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

    if kill_locks:
        kill_locking_processes(path, log_cb=log_cb)

    import time
    last_exc: Exception | None = None
    for attempt in range(4):
        try:
            if os.path.isdir(path):
                shutil.rmtree(path, onerror=_force_writable)
            else:
                try:
                    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
                except Exception:
                    pass
                os.remove(path)
            return True, "Endgültig gelöscht"
        except Exception as exc:
            last_exc = exc
            if attempt < 3:
                if kill_locks and attempt == 1:
                    kill_locking_processes(path, log_cb=log_cb)
                time.sleep(0.2 * (attempt + 1))

    exc = last_exc if last_exc is not None else RuntimeError("Unbekannter Löschfehler")
    if True:
        if os.name == "nt":
            # Letzte Eskalation: beim nächsten Neustart entfernen (MOVEFILE_DELAY_UNTIL_REBOOT = 0x4)
            try:
                ok = ctypes.windll.kernel32.MoveFileExW(str(path), None, 0x4)
                if ok:
                    return False, f"Gesperrt ({exc}) – für Löschung beim nächsten Neustart vorgemerkt"
            except Exception:
                pass
        return False, str(exc)




class StopSignButton(tk.Canvas):
    """Kompakter Notschalter als achteckiges rotes Stopschild mit weißer Schrift."""

    def __init__(self, parent: tk.Misc, command, size: int = 34, bg: str = "#f8fafc"):
        super().__init__(
            parent,
            width=size,
            height=size,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._command = command
        self._size = size
        self._enabled = False
        self._hover = False
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self._draw()

    def set_enabled(self, enabled: bool):
        self._enabled = bool(enabled)
        self.configure(cursor="hand2" if self._enabled else "arrow")
        self._draw()

    def _on_enter(self, _event=None):
        if self._enabled:
            self._hover = True
            self._draw()

    def _on_leave(self, _event=None):
        self._hover = False
        self._draw()

    def _on_click(self, _event=None):
        if self._enabled and callable(self._command):
            self._command()

    def _draw(self):
        self.delete("all")
        s = self._size
        pad = 2
        c = s * 0.29
        pts = [
            pad + c, pad,
            s - pad - c, pad,
            s - pad, pad + c,
            s - pad, s - pad - c,
            s - pad - c, s - pad,
            pad + c, s - pad,
            pad, s - pad - c,
            pad, pad + c,
        ]
        if not self._enabled:
            fill = "#cbd5e1"
            outline = "#94a3b8"
            txt_color = "#64748b"
        elif self._hover:
            fill = "#991b1b"
            outline = "#ffffff"
            txt_color = "#ffffff"
        else:
            fill = "#dc2626"
            outline = "#ffffff"
            txt_color = "#ffffff"

        self.create_polygon(pts, fill=fill, outline=outline, width=1.5)
        self.create_text(
            s / 2,
            s / 2,
            text="STOP",
            fill=txt_color,
            font=("Segoe UI", 6, "bold"),
        )


class ModernProgressRow(tk.Frame):
    """
    Fortschrittsbalken mit Abbruch-Button:
    - Grundfarbe Datei/Kopieren: Grün (#16a34a)
    - Grundfarbe Löschen: Rot (#dc2626)
    - Nach Abschluss für 3 Sekunden ein dickes "Färdsch!" über dem Balken
    """

    def __init__(
        self,
        parent: tk.Misc,
        stop_command,
        active_color: str,
        done_color: str | None = None,
        idle_text: str = "Bereit",
        bg: str = "#f8fafc",
    ):
        super().__init__(
            parent,
            bg=bg,
            highlightbackground="#cbd5e1",
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        self.active_color = active_color
        self.done_color = done_color or active_color
        self.idle_text = idle_text
        self._bg = bg

        self._mode = "idle"  # "idle", "running", "done"
        self._fraction = 0.0
        self._pulse_pos = 0.0
        self._status_text = idle_text
        self._anim_job: str | None = None
        self._reset_job: str | None = None

        self.canvas = tk.Canvas(
            self,
            height=26,
            bg="#e2e8f0",
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.canvas.bind("<Configure>", lambda _e: self._draw())

        self.stop_btn = tk.Button(
            self,
            text="Abbruch",
            command=stop_command,
            state="disabled",
            bg="#e2e8f0",
            fg="#0f172a",
            activebackground="#dc2626",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            font=("Segoe UI", 8, "bold"),
        )
        self.stop_btn.pack(side="right")

        self._draw()

    def _set_stop_enabled(self, enabled: bool):
        if enabled:
            self.stop_btn.configure(state="normal", bg="#dc2626", fg="#ffffff")
        else:
            self.stop_btn.configure(state="disabled", bg="#e2e8f0", fg="#64748b")

    def start(self, text: str = "Läuft...", determinate: bool = False):
        self._cancel_jobs()
        self._mode = "running"
        self._fraction = 0.0 if determinate else -1.0
        self._pulse_pos = 0.0
        self._status_text = text
        self._set_stop_enabled(True)
        self._draw()
        self._tick()

    def set_progress(self, fraction: float, text: str | None = None):
        if self._mode != "running":
            return
        self._fraction = max(0.0, min(1.0, float(fraction)))
        if text is not None:
            self._status_text = text
        self._draw()

    def set_status(self, text: str):
        self._status_text = text
        self._draw()

    def finish(self, text: str = "Färdsch!", hold_ms: int = 3000):
        self._cancel_jobs()
        self._mode = "done"
        self._fraction = 1.0
        self._status_text = "Färdsch!"
        self._set_stop_enabled(False)
        self._draw()
        self._reset_job = self.after(hold_ms, self.reset)

    def reset(self):
        self._cancel_jobs()
        self._mode = "idle"
        self._fraction = 0.0
        self._status_text = self.idle_text
        self._set_stop_enabled(False)
        self._draw()

    def _cancel_jobs(self):
        if self._anim_job is not None:
            try:
                self.after_cancel(self._anim_job)
            except Exception:
                pass
            self._anim_job = None
        if self._reset_job is not None:
            try:
                self.after_cancel(self._reset_job)
            except Exception:
                pass
            self._reset_job = None

    def _tick(self):
        if self._mode != "running":
            return
        if self._fraction < 0.0:
            self._pulse_pos = (self._pulse_pos + 0.032) % 1.32
            self._draw()
        self._anim_job = self.after(35, self._tick)

    def _draw(self):
        c = self.canvas
        c.delete("all")
        w = max(int(c.winfo_width()), 40)
        h = max(int(c.winfo_height()), 26)

        c.create_rectangle(0, 0, w, h, fill="#e2e8f0", outline="#cbd5e1", width=1)

        if self._mode == "running":
            if self._fraction >= 0.0:
                fill_w = max(2, int(w * self._fraction))
                c.create_rectangle(1, 1, fill_w, h - 1, fill=self.active_color, outline="")
            else:
                seg_w = max(56, int(w * 0.28))
                x1 = int((self._pulse_pos - 0.32) * w)
                x2 = x1 + seg_w
                cx1 = max(1, x1)
                cx2 = min(w - 1, x2)
                if cx2 > cx1:
                    c.create_rectangle(cx1, 1, cx2, h - 1, fill=self.active_color, outline="")
            c.create_text(
                w / 2,
                h / 2,
                text=self._status_text,
                fill="#0f172a",
                font=("Segoe UI", 9, "bold"),
            )
        elif self._mode == "done":
            c.create_rectangle(1, 1, w - 1, h - 1, fill=self.active_color, outline="")
            # Dickes "Färdsch!" direkt über den Balken gelegt
            c.create_text(
                w / 2 + 1,
                h / 2 + 1,
                text="Färdsch!",
                fill="#0f172a",
                font=("Segoe UI", 12, "bold"),
            )
            c.create_text(
                w / 2,
                h / 2,
                text="Färdsch!",
                fill="#ffffff",
                font=("Segoe UI", 12, "bold"),
            )
        else:
            c.create_text(
                w / 2,
                h / 2,
                text=self._status_text,
                fill="#475569",
                font=("Segoe UI", 9, "bold"),
            )


class RedZoneConfirmDialog(tk.Toplevel):
    """Bestätigungsdialog beim Öffnen des roten Lösch-Tabs."""

    def __init__(self, parent: tk.Misc):
        super().__init__(parent)
        self.title("ACHTUNG – Endgültiges Löschen")
        self.configure(bg="#fef2f2")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.confirmed = False

        wrap = tk.Frame(self, bg="#fef2f2", padx=18, pady=16)
        wrap.pack(fill="both", expand=True)

        tk.Label(
            wrap,
            text="Rigorose Lösch-Sektion",
            font=("Segoe UI", 12, "bold"),
            bg="#fef2f2",
            fg="#991b1b",
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            wrap,
            text=(
                "Diese Sektion löscht rigoros alles, was du anhakst und mit 'Löschen' aktivierst – "
                "direkt, am Papierkorb vorbei und ohne weitere Rückfrage ins digitale Jenseits."
            ),
            font=("Segoe UI", 9),
            bg="#fef2f2",
            fg="#1e293b",
            justify="left",
            wraplength=420,
            anchor="w",
        ).pack(fill="x", pady=(8, 14))

        btn_row = tk.Frame(wrap, bg="#fef2f2")
        btn_row.pack(fill="x")

        btn_fire = tk.Button(
            btn_row,
            text="Feuer frei 👍🏻",
            bg="#b91c1c",
            fg="#ffffff",
            activebackground="#991b1b",
            activeforeground="#ffffff",
            relief="flat",
            padx=14,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            command=self._accept,
        )
        btn_fire.pack(side="left", padx=(0, 8))

        btn_nope = tk.Button(
            btn_row,
            text="😱 bloss ne!",
            bg="#e2e8f0",
            fg="#0f172a",
            activebackground="#cbd5e1",
            activeforeground="#0f172a",
            relief="flat",
            padx=14,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            command=self._reject,
        )
        btn_nope.pack(side="left")

        self.bind("<Return>", lambda _e: self._accept())
        self.bind("<Escape>", lambda _e: self._reject())
        self.protocol("WM_DELETE_WINDOW", self._reject)

        self.after(20, btn_fire.focus_force)
        self.wait_window()

    def _accept(self):
        self.confirmed = True
        self.destroy()

    def _reject(self):
        self.confirmed = False
        self.destroy()


class HoverInfoTooltip:
    """Tooltip-Fenster beim Hover über ein 'i'-Symbol, das offen bleibt solange der Zeiger darüber ruht."""

    def __init__(self, widget: tk.Widget, text: str):
        self.widget = widget
        self.text = text
        self.tip_window: tk.Toplevel | None = None
        self.inside_widget = False
        self.inside_tip = False
        self._hide_job: str | None = None

        widget.bind("<Enter>", self._on_widget_enter, add="+")
        widget.bind("<Leave>", self._on_widget_leave, add="+")

    def _on_widget_enter(self, _event=None):
        self.inside_widget = True
        self._cancel_hide()
        self._show()

    def _on_widget_leave(self, _event=None):
        self.inside_widget = False
        self._schedule_hide()

    def _on_tip_enter(self, _event=None):
        self.inside_tip = True
        self._cancel_hide()

    def _on_tip_leave(self, _event=None):
        self.inside_tip = False
        self._schedule_hide()

    def _schedule_hide(self):
        self._cancel_hide()
        self._hide_job = self.widget.after(180, self._maybe_hide)

    def _cancel_hide(self):
        if self._hide_job is not None:
            try:
                self.widget.after_cancel(self._hide_job)
            except Exception:
                pass
            self._hide_job = None

    def _maybe_hide(self):
        if not self.inside_widget and not self.inside_tip:
            self._destroy()

    def _show(self):
        if self.tip_window is not None and self.tip_window.winfo_exists():
            return

        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20

        tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.configure(bg="#2b303a", padx=1, pady=1)
        tw.wm_geometry(f"+{x}+{y}")

        inner = tk.Frame(tw, bg="#f8fafc", padx=10, pady=8)
        inner.pack(fill="both", expand=True)

        lbl = tk.Label(
            inner,
            text=self.text,
            justify="left",
            wraplength=380,
            bg="#f8fafc",
            fg="#1e293b",
            font=("Segoe UI", 9),
        )
        lbl.pack()

        tw.bind("<Enter>", self._on_tip_enter, add="+")
        tw.bind("<Leave>", self._on_tip_leave, add="+")
        inner.bind("<Enter>", self._on_tip_enter, add="+")
        inner.bind("<Leave>", self._on_tip_leave, add="+")
        lbl.bind("<Enter>", self._on_tip_enter, add="+")
        lbl.bind("<Leave>", self._on_tip_leave, add="+")

        self.tip_window = tw

    def _destroy(self):
        if self.tip_window is not None:
            try:
                self.tip_window.destroy()
            except Exception:
                pass
            self.tip_window = None


class ConflictDecisionDialog(tk.Toplevel):
    """Dialog bei bestehendem Ziel mit dem grünen Entschärfungs-Haken."""

    def __init__(self, parent: tk.Misc, target_name: str, show_apply_all: bool = False):
        super().__init__(parent)
        self.title("Ziel existiert bereits")
        self.configure(bg="#f1f5f9")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.choice: str | None = None  # "rename_alt", "overwrite", "cancel"
        self.apply_all_var = tk.BooleanVar(value=False)

        wrap = tk.Frame(self, bg="#f1f5f9", padx=16, pady=14)
        wrap.pack(fill="both", expand=True)

        tk.Label(
            wrap,
            text="Ziel bereits vorhanden",
            font=("Segoe UI", 11, "bold"),
            bg="#f1f5f9",
            fg="#0f172a",
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            wrap,
            text=f"'{target_name}' existiert im Ziel bereits.\nWie soll fortgefahren werden?",
            font=("Segoe UI", 9),
            bg="#f1f5f9",
            fg="#334155",
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(6, 12))

        if show_apply_all:
            tk.Checkbutton(
                wrap,
                text="Auf alle weiteren Konflikte in diesem Lauf anwenden",
                variable=self.apply_all_var,
                bg="#f1f5f9",
                fg="#1e293b",
                activebackground="#f1f5f9",
                font=("Segoe UI", 9),
            ).pack(anchor="w", pady=(0, 10))

        btn_row = tk.Frame(wrap, bg="#f1f5f9")
        btn_row.pack(fill="x")

        tk.Button(
            btn_row,
            text="In *_alt umbenennen",
            bg="#15803d",
            fg="white",
            activebackground="#166534",
            activeforeground="white",
            relief="flat",
            padx=10,
            pady=5,
            command=lambda: self._pick("rename_alt"),
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            btn_row,
            text="Direkt überschreiben",
            bg="#b91c1c",
            fg="white",
            activebackground="#991b1b",
            activeforeground="white",
            relief="flat",
            padx=10,
            pady=5,
            command=lambda: self._pick("overwrite"),
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            btn_row,
            text="Abbrechen",
            bg="#e2e8f0",
            fg="#0f172a",
            relief="flat",
            padx=10,
            pady=5,
            command=lambda: self._pick("cancel"),
        ).pack(side="right")

        self.protocol("WM_DELETE_WINDOW", lambda: self._pick("cancel"))
        self.wait_window()

    def _pick(self, action: str):
        self.choice = action
        self.destroy()


class RobocopyWorkbench:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CopyDings v1.0")
        self.root.geometry("1040x700")
        self.root.minsize(820, 520)
        try:
            self._app_icon_img = tk.PhotoImage(data=APP_ICON_PNG_B64)
            self.root.iconphoto(True, self._app_icon_img)
        except Exception:
            pass
        self._trash_fun_img = None
        self._broom_fun_img = None
        try:
            self._trash_fun_img = tk.PhotoImage(data=TRASH_BIN_FUN_B64)
            self._broom_fun_img = tk.PhotoImage(data=TEMP_BROOM_FUN_B64)
        except Exception:
            pass
        self._ampel_icons: dict[str, tk.PhotoImage] = {}
        for k, b64_val in AMPEL_DOT_B64.items():
            try:
                self._ampel_icons[k] = tk.PhotoImage(data=b64_val)
            except Exception:
                pass

        self.config_data: dict = self._load_config()

        # Zustand Tab 1: Robocopy
        self.source_var = tk.StringVar(value=self.config_data.get("source", ""))
        self.target_var = tk.StringVar(value=self.config_data.get("target", ""))

        opts = self.config_data.get("options", {})
        self.opt_e_var = tk.BooleanVar(value=bool(opts.get("e", False)))
        self.opt_create_var = tk.BooleanVar(value=bool(opts.get("create", False)))
        self.opt_l_var = tk.BooleanVar(value=bool(opts.get("l", False)))
        self.opt_newer_var = tk.BooleanVar(value=bool(opts.get("newer", False)))
        self.opt_mir_var = tk.BooleanVar(value=bool(opts.get("mir", False)))
        self.opt_no_wait_var = tk.BooleanVar(value=bool(opts.get("no_wait", False)))
        self.opt_fast_mt_var = tk.BooleanVar(value=bool(opts.get("fast_mt", False)))
        self.opt_force_alt_var = tk.BooleanVar(value=bool(opts.get("force_alt", False)))
        self.opt_confirm_alt_var = tk.BooleanVar(value=bool(opts.get("confirm_alt", False)))
        self.tree_depth_var = tk.StringVar(value=str(int(opts.get("tree_depth", 0) or 0)))

        def _validate_int_depth(proposed: str) -> bool:
            if proposed == "":
                return True
            return proposed.isdigit()

        self._vcmd_int_depth = self.root.register(_validate_int_depth)

        self.active_process: subprocess.Popen | None = None
        self.cancel_requested = False
        self.worker_thread: threading.Thread | None = None
        self.last_run_meta: dict = {}

        # Zustand Tab 2: Explorer / Umbenennen / Suchen
        self.explorer_dir_var = tk.StringVar(
            value=self.config_data.get("explorer_dir", get_app_dir())
        )
        self.search_query_var = tk.StringVar(value="")
        self.search_mode_var = tk.StringVar(value="name")  # "name" oder "content"
        self.unblock_var = tk.BooleanVar(value=bool(self.config_data.get("unblock", False)))
        self.auto_unzip_var = tk.BooleanVar(value=bool(self.config_data.get("auto_unzip", False)))
        self.backup_files_var = tk.BooleanVar(value=bool(self.config_data.get("backup_files", False)))
        self.nuke_dir_var = tk.StringVar(
            value=self.config_data.get("nuke_dir", self.config_data.get("explorer_dir", get_app_dir()))
        )

        # item_id -> dict(path, name_part, ext_part, is_dir, active_flag, modified_str, created_str, size_str)
        self.entries_by_iid: dict[str, dict] = {}
        self.col_widths: dict[str, int] = self.config_data.get(
            "col_widths",
            {
                "active": 72,
                "ampel": 58,
                "name": 290,
                "ext": 95,
                "type": 75,
                "modified": 145,
                "created": 145,
                "size": 100,
            },
        )
        self._inline_editor: tk.Entry | None = None
        self._inline_meta: tuple[str, str] | None = None  # (iid, col_id)

        self.admin_enabled_var = tk.BooleanVar(value=False)
        self.admin_user_var = tk.StringVar(value="")
        self.admin_pass_var = tk.StringVar(value="")
        self.admin_show_pass_var = tk.BooleanVar(value=False)
        self.admin_elevated_session = False
        self._added_cmdkey_servers: set[str] = set()

        self._apply_theme()
        self._build_ui()
        self._sync_option_rules()
        self._toggle_admin_fields()
        self.refresh_explorer_list()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close_app)

    # ------------------------------------------------------------------
    # Konfiguration & Design
    # ------------------------------------------------------------------
    def _load_config(self) -> dict:
        if os.name == "nt":
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ) as key:
                    raw, _ = winreg.QueryValueEx(key, REG_VALUE)
                    data = json.loads(raw)
                    if isinstance(data, dict):
                        return data
            except Exception:
                pass
        return {}

    def save_config(self, show_info: bool = True) -> bool:
        source = self.source_var.get().strip().strip('"')
        target = self.target_var.get().strip().strip('"')
        explorer_dir = self.explorer_dir_var.get().strip().strip('"') or get_app_dir()

        self._persist_col_widths()

        payload = {
            "source": source,
            "target": target,
            "explorer_dir": explorer_dir,
            "unblock": bool(self.unblock_var.get()),
            "auto_unzip": bool(self.auto_unzip_var.get()),
            "backup_files": bool(self.backup_files_var.get()),
            "kill_locks_explorer": bool(self.kill_locks_explorer_var.get()),
            "nuke_dir": self.nuke_dir_var.get().strip().strip('"') or get_app_dir(),
            "col_widths": self.col_widths,
            "options": {
                "e": bool(self.opt_e_var.get()),
                "create": bool(self.opt_create_var.get()),
                "l": bool(self.opt_l_var.get()),
                "newer": bool(self.opt_newer_var.get()),
                "mir": bool(self.opt_mir_var.get()),
                "no_wait": bool(self.opt_no_wait_var.get()),
                "fast_mt": bool(self.opt_fast_mt_var.get()),
                "force_alt": bool(self.opt_force_alt_var.get()),
                "confirm_alt": bool(self.opt_confirm_alt_var.get()),
                "tree_depth": int(self.tree_depth_var.get().strip() or "0") if self.tree_depth_var.get().strip().isdigit() else 0,
            },
        }

        self.source_var.set(source)
        self.target_var.set(target)
        self.explorer_dir_var.set(explorer_dir)

        try:
            if os.name == "nt":
                import winreg
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_PATH) as key:
                    winreg.SetValueEx(
                        key,
                        REG_VALUE,
                        0,
                        winreg.REG_SZ,
                        json.dumps(payload, ensure_ascii=False),
                    )
            self.config_data = payload
            if show_info:
                self.append_log("Einstellungen und Pfade in der Registry gespeichert.\n")
            return True
        except Exception as exc:
            messagebox.showerror("Fehler beim Speichern", f"Konnte Konfiguration nicht speichern:\n{exc}")
            return False

    def _apply_theme(self):
        # Ruhiges, kontrastreiches Design ohne grelle Farben
        self.bg_app = "#eef1f5"
        self.bg_card = "#f8fafc"
        self.bg_input = "#ffffff"
        self.fg_text = "#1e293b"
        self.fg_muted = "#475569"
        self.border_subtle = "#cbd5e1"
        self.accent_primary = "#2563eb"
        self.accent_primary_hover = "#1d4ed8"
        self.accent_danger = "#b91c1c"
        self.accent_danger_hover = "#991b1b"
        self.accent_success = "#15803d"
        self.accent_success_hover = "#166534"

        self.root.configure(bg=self.bg_app)

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("TNotebook", background=self.bg_app, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background="#dde3ec",
            foreground=self.fg_text,
            padding=[14, 7],
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.bg_card)],
            foreground=[("selected", "#0f172a")],
        )

        style.configure(
            "Treeview",
            background=self.bg_input,
            foreground=self.fg_text,
            fieldbackground=self.bg_input,
            rowheight=25,
            font=("Segoe UI", 9),
            bordercolor=self.border_subtle,
            lightcolor=self.border_subtle,
            darkcolor=self.border_subtle,
        )
        style.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#0f172a")],
        )
        style.configure(
            "Treeview.Heading",
            background="#e2e8f0",
            foreground="#0f172a",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map("Treeview.Heading", background=[("active", "#cbd5e1")])

    def _card(self, parent: tk.Misc, pady=(0, 8)) -> tk.Frame:
        return tk.Frame(
            parent,
            bg=self.bg_card,
            highlightbackground=self.border_subtle,
            highlightthickness=1,
            padx=10,
            pady=8,
        )

    def _make_btn(
        self,
        parent: tk.Misc,
        text: str,
        command,
        bg: str | None = None,
        fg: str | None = None,
        active_bg: str | None = None,
        state: str = "normal",
    ) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            state=state,
            bg=bg or "#e2e8f0",
            fg=fg or self.fg_text,
            activebackground=active_bg or "#cbd5e1",
            activeforeground=fg or self.fg_text,
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            font=("Segoe UI", 9, "bold" if bg else "normal"),
        )

    # ------------------------------------------------------------------
    # Haupt-UI
    # ------------------------------------------------------------------
    def _build_ui(self):
        shell = tk.Frame(self.root, bg=self.bg_app)
        shell.pack(fill="both", expand=True, padx=10, pady=10)

        # Obere Leiste: links die Tab-Buttons (hochgezogen), rechts die kompakte Admin-Maske
        top_nav_card = tk.Frame(
            shell,
            bg=self.bg_card,
            highlightbackground=self.border_subtle,
            highlightthickness=1,
            padx=8,
            pady=4,
        )
        top_nav_card.pack(fill="x", pady=(0, 8))

        tab_bar = tk.Frame(top_nav_card, bg=self.bg_card)
        tab_bar.pack(side="left", anchor="w")

        self._tab_buttons: dict[str, tk.Button] = {}

        def make_tab_btn(key: str, label: str, is_red: bool = False):
            wrap = tk.Frame(tab_bar, bg="#dc2626" if is_red else self.bg_card)
            wrap.pack(side="left", padx=(0, 3))
            if is_red:
                tk.Frame(wrap, bg="#ffffff", height=2).pack(fill="x")
            btn = tk.Button(
                wrap,
                text=label,
                command=lambda k=key: self.switch_tab(k),
                bg="#dc2626" if is_red else "#dde3ec",
                fg="#ffffff" if is_red else self.fg_text,
                activebackground="#b91c1c" if is_red else self.bg_card,
                activeforeground="#ffffff" if is_red else "#0f172a",
                relief="flat",
                bd=0,
                padx=11,
                pady=5,
                cursor="hand2",
                font=("Segoe UI", 9, "bold"),
            )
            btn.pack(fill="both")
            self._tab_buttons[key] = btn

        make_tab_btn("robocopy", "KopierDings", is_red=False)
        make_tab_btn("explorer", "DateiDings", is_red=False)
        make_tab_btn("nuke", "Hardcore-LöschDings", is_red=True)

        # Kompakte, rechtsbündige Admin-Maske (mind. ~5 cm / ~190 px Puffer über root.minsize)
        admin_panel = tk.Frame(top_nav_card, bg=self.bg_card)
        admin_panel.pack(side="right", anchor="e")

        tk.Checkbutton(
            admin_panel,
            text="Admin",
            variable=self.admin_enabled_var,
            command=self._toggle_admin_fields,
            bg=self.bg_card,
            fg="#991b1b",
            activebackground=self.bg_card,
            activeforeground="#991b1b",
            selectcolor=self.bg_input,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        ).pack(side="left", padx=(0, 4))

        self._admin_controls_frame = tk.Frame(admin_panel, bg=self.bg_card)
        self._admin_controls_frame.pack(side="left")

        tk.Label(
            self._admin_controls_frame,
            text="User:",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 8),
        ).pack(side="left", padx=(0, 2))

        self.entry_admin_user = tk.Entry(
            self._admin_controls_frame,
            textvariable=self.admin_user_var,
            width=11,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 8),
        )
        self.entry_admin_user.pack(side="left", padx=(0, 4), ipady=1)

        tk.Label(
            self._admin_controls_frame,
            text="Pwd:",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 8),
        ).pack(side="left", padx=(0, 2))

        self.entry_admin_pass = tk.Entry(
            self._admin_controls_frame,
            textvariable=self.admin_pass_var,
            show="*",
            width=11,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 8),
        )
        self.entry_admin_pass.pack(side="left", padx=(0, 3), ipady=1)

        self.btn_eye_pass = tk.Button(
            self._admin_controls_frame,
            text="👁",
            command=self._toggle_password_visibility,
            bg="#e2e8f0",
            fg="#0f172a",
            activebackground="#cbd5e1",
            relief="flat",
            bd=0,
            padx=5,
            pady=1,
            cursor="hand2",
            font=("Segoe UI", 8),
        )
        self.btn_eye_pass.pack(side="left", padx=(0, 4))

        self.btn_apply_admin = tk.Button(
            self._admin_controls_frame,
            text="OK",
            command=self.apply_admin_elevation,
            bg=self.accent_danger,
            fg="#ffffff",
            activebackground=self.accent_danger_hover,
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            cursor="hand2",
            font=("Segoe UI", 8, "bold"),
        )
        self.btn_apply_admin.pack(side="left")

        self.lbl_admin_status = tk.Label(
            self._admin_controls_frame,
            text="",
            bg=self.bg_card,
            fg=self.fg_muted,
            font=("Segoe UI", 8),
        )

        self.select_all_header_var = tk.BooleanVar(value=False)
        self.chk_select_all_header = tk.Checkbutton(
            top_nav_card,
            text="Alle anhaken",
            variable=self.select_all_header_var,
            command=self.toggle_all_header_checkboxes,
            bg=self.bg_card,
            fg="#0f172a",
            activebackground=self.bg_card,
            activeforeground="#0f172a",
            selectcolor="#ffffff",
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        )
        self.chk_select_all_header.pack(side="left", padx=(14, 0))

        self._tab_host = tk.Frame(shell, bg=self.bg_app)
        self._tab_host.pack(fill="both", expand=True)

        footer = tk.Label(
            shell,
            text="Designed by 🔨",
            bg=self.bg_app,
            fg=self.fg_muted,
            font=("Segoe UI", 8),
            anchor="e",
        )
        footer.pack(fill="x", pady=(6, 0))

        self.tab_robocopy = tk.Frame(self._tab_host, bg=self.bg_app)
        self.tab_explorer = tk.Frame(self._tab_host, bg=self.bg_app)
        self.tab_nuke = tk.Frame(self._tab_host, bg=self.bg_app)

        self._tab_frames = {
            "robocopy": self.tab_robocopy,
            "explorer": self.tab_explorer,
            "nuke": self.tab_nuke,
        }
        self._last_safe_key = "robocopy"

        self._build_robocopy_tab(self.tab_robocopy)
        self._build_explorer_tab(self.tab_explorer)
        self._build_nuke_tab(self.tab_nuke)
        self.switch_tab("robocopy")

    def _confirm_hardcore_action(self) -> bool:
        dlg = RedZoneConfirmDialog(self.root)
        return bool(dlg.confirmed)

    def switch_tab(self, key: str):
        if key == "nuke":
            if not self._confirm_hardcore_action():
                return
            self.refresh_nuke_list()
        else:
            self._last_safe_key = key

        for k, frame in self._tab_frames.items():
            frame.pack_forget()
            if k != "nuke":
                self._tab_buttons[k].configure(
                    bg=self.bg_card if k == key else "#dde3ec",
                    fg="#0f172a" if k == key else self.fg_text,
                )
        self._tab_frames[key].pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Tab 1: Robocopy
    # ------------------------------------------------------------------
    def _add_option_with_info(
        self,
        parent: tk.Misc,
        text: str,
        variable: tk.BooleanVar,
        info_text: str,
        fg: str | None = None,
        command=None,
        row: int = 0,
        col: int = 0,
    ):
        cell = tk.Frame(parent, bg=self.bg_card)
        cell.grid(row=row, column=col, sticky="w", padx=(0, 14), pady=3)

        cb = tk.Checkbutton(
            cell,
            text=text,
            variable=variable,
            command=command,
            bg=self.bg_card,
            fg=fg or self.fg_text,
            activebackground=self.bg_card,
            activeforeground=fg or self.fg_text,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9, "bold" if fg else "normal"),
            cursor="hand2",
        )
        cb.pack(side="left")

        info_lbl = tk.Label(
            cell,
            text="i",
            bg="#cbd5e1",
            fg="#0f172a",
            font=("Segoe UI", 8, "bold"),
            width=2,
            cursor="question_arrow",
        )
        info_lbl.pack(side="left", padx=(4, 0))
        HoverInfoTooltip(info_lbl, info_text)
        return cb

    def _build_robocopy_tab(self, parent: tk.Frame):
        # 1. Optionen oben
        card_opts = self._card(parent)
        card_opts.pack(fill="x", pady=(0, 8))

        tk.Label(
            card_opts,
            text="Kopier-Optionen (Standard ohne Parameter – nur Quelle & Ziel)",
            bg=self.bg_card,
            fg=self.fg_muted,
            font=("Segoe UI", 8, "bold"),
            anchor="w",
        ).grid(row=0, column=0, columnspan=5, sticky="w", pady=(0, 4))

        self._add_option_with_info(
            card_opts,
            "Unterordner /E",
            self.opt_e_var,
            "Kopiert alle Unterordner inklusive leerer Verzeichnisse.\n"
            "Sinnvolle Kombi: Mit 'Nur Baumstruktur (/CREATE)' zum Anlegen leerer Ordnerbäume.",
            command=self._sync_option_rules,
            row=1,
            col=0,
        )

        create_cell = tk.Frame(card_opts, bg=self.bg_card)
        create_cell.grid(row=1, column=1, sticky="w", padx=(0, 28), pady=3)

        tk.Checkbutton(
            create_cell,
            text="Nur Ordnerbaum",
            variable=self.opt_create_var,
            command=self._sync_option_rules,
            bg=self.bg_card,
            fg=self.fg_text,
            activebackground=self.bg_card,
            activeforeground=self.fg_text,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9),
            cursor="hand2",
        ).pack(side="left")

        tk.Label(
            create_cell,
            text="Tiefe:",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="left", padx=(8, 3))

        tk.Entry(
            create_cell,
            textvariable=self.tree_depth_var,
            width=4,
            justify="center",
            validate="key",
            validatecommand=(self._vcmd_int_depth, "%P"),
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        ).pack(side="left")

        info_create = tk.Label(
            create_cell,
            text="i",
            bg="#cbd5e1",
            fg="#0f172a",
            font=("Segoe UI", 8, "bold"),
            width=2,
            cursor="question_arrow",
        )
        info_create.pack(side="left", padx=(4, 0))
        HoverInfoTooltip(
            info_create,
            "Legt ausschließlich Ordnerbäume an (ohne Dateien zu kopieren).\n"
            "Ordnertiefe (nur Ganzzahlen): 0 = alle Ebenen (Standard), "
            "1 = nur oberste Ebene, 2 = bis 2. Ebene und so weiter.",
        )

        # Spacer-Spalte 2 schiebt Probelauf und Nur Neueres deutlich weiter nach rechts
        card_opts.columnconfigure(2, minsize=56)

        self._add_option_with_info(
            card_opts,
            "Probelauf (/L)",
            self.opt_l_var,
            "Listet nur auf, was Robocopy tun würde – schreibt, löscht oder benennt nichts um.\n"
            "Sinnvolle Kombi: Vor Spiegeln (/MIR) oder erzwungenem Kopieren zum Gegenprüfen.",
            command=self._sync_option_rules,
            row=1,
            col=3,
        )
        self._add_option_with_info(
            card_opts,
            "Nur Neueres (/XO)",
            self.opt_newer_var,
            "Überspringt ältere/unveränderte Dateien im Ziel (inkl. /FFT für 2s-Zeitstempel-Toleranz).\n"
            "Sinnvolle Kombi: Mit '/E' für inkrementelle Updates ohne Spiegel-Löschung.",
            command=self._sync_option_rules,
            row=1,
            col=4,
        )

        self._add_option_with_info(
            card_opts,
            "Spiegeln (/MIR)",
            self.opt_mir_var,
            "Gleiche Ziel exakt an Quelle an und löscht überzählige Dateien/Ordner im Ziel.\n"
            "Sinnvolle Kombi: Mit 'Probelauf (/L)' testen. Beißt sich mit '*_alt' im Ziel (daher *_alt ausgeschlossen).",
            command=self._sync_option_rules,
            row=2,
            col=0,
        )
        self._add_option_with_info(
            card_opts,
            "Nicht warten (/R:0 /W:0)",
            self.opt_no_wait_var,
            "Keine Wiederholungsversuche und 0 Sekunden Wartezeit bei gesperrten oder blockierten Dateien.\n"
            "Sinnvolle Kombi: Bei großen Deployments mit gesperrten DLLs, damit das Tool nicht hängt.",
            command=self._sync_option_rules,
            row=2,
            col=1,
        )

        # Roter Haken 1: Ultraschnelles Kopieren
        self._add_option_with_info(
            card_opts,
            "Ultraschnelles Kopieren (/MT:16)",
            self.opt_fast_mt_var,
            "Startet 16 parallele Kopier-Threads für deutlich höheren Durchsatz bei vielen/großen Dateien.\n"
            "Sinnvolle Kombi: Mit '/E' oder '/XO' auf schnellen Datenträgern/SMB; bei Ziel-Limits ggf. behutsam nutzen.",
            fg=self.accent_danger,
            command=self._sync_option_rules,
            row=2,
            col=3,
        )

        # Roter Haken 2 + Grüner Entschärfungs-Haken daneben
        force_cell = tk.Frame(card_opts, bg=self.bg_card)
        force_cell.grid(row=2, column=4, sticky="w", padx=(0, 6), pady=3)

        tk.Checkbutton(
            force_cell,
            text="Erzwungen (*_alt)",
            variable=self.opt_force_alt_var,
            command=self._sync_option_rules,
            bg=self.bg_card,
            fg=self.accent_danger,
            activebackground=self.bg_card,
            activeforeground=self.accent_danger,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side="left")

        self.confirm_alt_cb = tk.Checkbutton(
            force_cell,
            text="Vorher fragen",
            variable=self.opt_confirm_alt_var,
            command=self._sync_option_rules,
            bg=self.bg_card,
            fg=self.accent_success,
            activebackground=self.bg_card,
            activeforeground=self.accent_success,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.confirm_alt_cb.pack(side="left", padx=(6, 0))

        info_alt = tk.Label(
            force_cell,
            text="i",
            bg="#cbd5e1",
            fg="#0f172a",
            font=("Segoe UI", 8, "bold"),
            width=2,
            cursor="question_arrow",
        )
        info_alt.pack(side="left", padx=(4, 0))
        HoverInfoTooltip(
            info_alt,
            "Rot ('Erzwungen *_alt'): Benennt ein bestehendes Ziel vorab in Name_alt / Ordner_alt um.\n"
            "Grün ('Vorher fragen'): Entschärft den roten Haken und fragt bei bestehendem Ziel, "
            "ob in *_alt umbenannt oder direkt überschrieben werden soll.\n"
            "Hinweis: *_alt wird bei /MIR automatisch ausgeschlossen, damit es nicht wegspiegelt.",
        )

        # 2. Zeile 1 (Quelle) & Zeile 2 (Ziel)
        card_paths = self._card(parent)
        card_paths.pack(fill="x", pady=(0, 8))

        row1 = tk.Frame(card_paths, bg=self.bg_card)
        row1.pack(fill="x", pady=(0, 6))
        tk.Label(
            row1,
            text="1. Quelle:",
            width=10,
            anchor="w",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        tk.Entry(
            row1,
            textvariable=self.source_var,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        ).pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
        self._make_btn(row1, "Auswählen...", self.choose_source_popup).pack(side="left")

        row2 = tk.Frame(card_paths, bg=self.bg_card)
        row2.pack(fill="x")
        tk.Label(
            row2,
            text="2. Ziel:",
            width=10,
            anchor="w",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        tk.Entry(
            row2,
            textvariable=self.target_var,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        ).pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
        self._make_btn(row2, "Auswählen...", self.choose_target_popup).pack(side="left")

        # Umschalter zwischen Quelle & Ziel (zwischen den Auswahlzeilen und den Aktions-Buttons)
        swap_row = tk.Frame(parent, bg=self.bg_app)
        swap_row.pack(fill="x", pady=(0, 6))
        self._make_btn(
            swap_row,
            "⇅ Quelle ↔ Ziel tauschen",
            self.swap_source_and_target,
        ).pack(side="left")

        # 3. Aktionsleiste
        actions = tk.Frame(parent, bg=self.bg_app)
        actions.pack(fill="x", pady=(0, 8))

        self._make_btn(
            actions,
            "Speichern & Übernehmen",
            lambda: self.save_config(show_info=True),
        ).pack(side="left", padx=(0, 6))

        self.btn_run = self._make_btn(
            actions,
            "Rigoros rüber damit",
            self.start_robocopy,
            bg=self.accent_primary,
            fg="#ffffff",
            active_bg=self.accent_primary_hover,
        )
        self.btn_run.pack(side="left", padx=(0, 6))

        self.btn_cancel = self._make_btn(
            actions,
            "Abbruch",
            self.cancel_robocopy,
            bg=self.accent_danger,
            fg="#ffffff",
            active_bg=self.accent_danger_hover,
            state="disabled",
        )
        self.btn_cancel.pack(side="left", padx=(0, 6))

        self.btn_trash_t1 = self._make_btn(
            actions,
            "In Papierkorb löschen",
            self.delete_t1_to_recycle_bin,
        )
        self.btn_trash_t1.pack(side="left", padx=(0, 6))

        self.btn_pdf = self._make_btn(
            actions,
            "Log als PDF",
            self.export_log_pdf,
        )
        self.btn_pdf.pack(side="right")

        # 3b. Moderner Fortschrittsbalken (Wasserblau -> 3 Sek. Grün bei Fertigstellung) + Stopschild dahinter
        self.copy_progress = ModernProgressRow(
            parent,
            stop_command=self.cancel_robocopy,
            active_color="#16a34a",
            done_color="#16a34a",
            idle_text="Kopierstatus: Bereit",
            bg=self.bg_card,
        )
        self.copy_progress.pack(fill="x", pady=(0, 8))

        # 4. Ausgabe-Log
        card_log = self._card(parent)
        card_log.pack(fill="both", expand=True)

        self.log_box = scrolledtext.ScrolledText(
            card_log,
            state="disabled",
            wrap="word",
            bg=self.bg_input,
            fg=self.fg_text,
            font=("Consolas", 9),
            relief="flat",
            bd=0,
        )
        self.log_box.pack(fill="both", expand=True)


    def delete_t1_to_recycle_bin(self):
        """Löscht ausgewählte/eingetragene Datei oder Ordner aus Tab 1 direkt in den Papierkorb (ohne Rückfrage)."""
        win = tk.Toplevel(self.root)
        win.title("In Papierkorb löschen")
        win.configure(bg=self.bg_card)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        src_p = self.source_var.get().strip().strip('"')
        tgt_p = self.target_var.get().strip().strip('"')

        del_src_var = tk.BooleanVar(value=bool(src_p and os.path.exists(src_p)))
        del_tgt_var = tk.BooleanVar(value=False)

        wrap = tk.Frame(win, bg=self.bg_card, padx=14, pady=12)
        wrap.pack(fill="both", expand=True)

        tk.Label(
            wrap,
            text="Direkt in den Papierkorb (ohne Rückfrage):",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        tk.Checkbutton(
            wrap,
            text=f"Quelle: {src_p or '(leer)'}",
            variable=del_src_var,
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x", pady=2)

        tk.Checkbutton(
            wrap,
            text=f"Ziel: {tgt_p or '(leer)'}",
            variable=del_tgt_var,
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x", pady=2)

        def run_trash():
            chosen = []
            if del_src_var.get() and src_p:
                chosen.append(src_p)
            if del_tgt_var.get() and tgt_p:
                chosen.append(tgt_p)
            win.destroy()
            if not chosen:
                return
            with self._admin_ctx():
                for p in chosen:
                    ok, info = send_to_recycle_bin_no_prompt(p)
                    self.append_log(f"[Papierkorb {'OK' if ok else 'FEHLER'}] {p} -> {info}\n")
            self.refresh_explorer_list()
            self.refresh_nuke_list()

        btn_row = tk.Frame(wrap, bg=self.bg_card)
        btn_row.pack(fill="x", pady=(10, 0))
        self._make_btn(
            btn_row,
            "In Papierkorb",
            run_trash,
            bg=self.accent_primary,
            fg="#ffffff",
            active_bg=self.accent_primary_hover,
        ).pack(side="left", padx=(0, 6))
        self._make_btn(btn_row, "Abbrechen", win.destroy).pack(side="left")

    def _sync_option_rules(self):
        # Grüner Haken "Vorher fragen" ist nur sinnvoll aktiv, wenn roter *_alt gesetzt ist
        if self.opt_force_alt_var.get():
            self.confirm_alt_cb.configure(state="normal")
        else:
            self.opt_confirm_alt_var.set(False)
            self.confirm_alt_cb.configure(state="disabled")

    def choose_source_popup(self):
        """Ein Button 'Auswählen...' mit direkter Wahl zwischen Ordner und Datei."""
        menu = tk.Menu(self.root, tearoff=0, bg=self.bg_input, fg=self.fg_text)
        menu.add_command(label="Quellordner wählen...", command=self.browse_source_folder)
        menu.add_command(label="Quelldatei wählen...", command=self.browse_source_file)
        try:
            x = self.root.winfo_pointerx()
            y = self.root.winfo_pointery()
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def browse_source_folder(self):
        init_dir = self.source_var.get()
        if init_dir and os.path.isfile(init_dir):
            init_dir = os.path.dirname(init_dir)
        path = filedialog.askdirectory(title="Quellordner auswählen", initialdir=init_dir or None)
        if path:
            self.source_var.set(os.path.normpath(path))

    def browse_source_file(self):
        init_dir = self.source_var.get()
        if init_dir and os.path.isfile(init_dir):
            init_dir = os.path.dirname(init_dir)
        path = filedialog.askopenfilename(title="Quelldatei auswählen", initialdir=init_dir or None)
        if path:
            self.source_var.set(os.path.normpath(path))

    def choose_target_popup(self):
        """Popup für Ziel: 'Zielordner wählen...' oder 'Zieldatei wählen...'."""
        menu = tk.Menu(self.root, tearoff=0, bg=self.bg_input, fg=self.fg_text)
        menu.add_command(label="Zielordner wählen...", command=self.browse_target_folder)
        menu.add_command(label="Zieldatei wählen...", command=self.browse_target_file)
        try:
            x = self.root.winfo_pointerx()
            y = self.root.winfo_pointery()
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def browse_target_folder(self):
        init_dir = self.target_var.get().strip().strip('"')
        if init_dir and os.path.isfile(init_dir):
            init_dir = os.path.dirname(init_dir)
        path = filedialog.askdirectory(
            title="Zielverzeichnis auswählen",
            initialdir=init_dir or None,
        )
        if path:
            self.target_var.set(os.path.normpath(path))

    def browse_target_file(self):
        init_dir = self.target_var.get().strip().strip('"')
        if init_dir and os.path.isfile(init_dir):
            init_dir = os.path.dirname(init_dir)
        path = filedialog.askopenfilename(
            title="Zieldatei auswählen (übernimmt Zielpfad)",
            initialdir=init_dir or None,
        )
        if path:
            self.target_var.set(os.path.normpath(path))

    def swap_source_and_target(self):
        src_val = self.source_var.get()
        tgt_val = self.target_var.get()
        self.source_var.set(tgt_val)
        self.target_var.set(src_val)
        self.save_config(show_info=False)
        self.append_log(f"[Tausch] Quelle <-> Ziel getauscht: '{tgt_val}' -> '{src_val}'\n")

    def _prepare_target_conflict(self, source: str, target: str) -> tuple[str, str] | None:
        """
        Sichert bei aktivem rotem '*_alt'-Haken vorhandene Dateien/Ordner im Zielverzeichnis
        in einen Unterordner '<Ziel>\_alt\<TTMMJJJJ_HHMM>' (bzw. bei Einzeldatei passend).
        """
        if not self.opt_force_alt_var.get():
            return target, "Standard-Ziel ohne *_alt-Umbennung"

        norm_src = os.path.normpath(source)
        raw_tgt = os.path.normpath(target)
        tgt_is_existing_file = os.path.isfile(raw_tgt)
        norm_tgt = os.path.dirname(raw_tgt) if tgt_is_existing_file else raw_tgt
        src_base = os.path.basename(norm_src)

        if not os.path.isdir(norm_tgt):
            return norm_tgt, f"Zielverzeichnis noch nicht vorhanden ({norm_tgt})"

        if tgt_is_existing_file:
            candidates = [raw_tgt]
        elif os.path.isfile(norm_src):
            single_cand = os.path.join(norm_tgt, src_base)
            candidates = [single_cand] if os.path.exists(single_cand) else []
        else:
            candidates = [
                os.path.join(norm_tgt, n)
                for n in os.listdir(norm_tgt)
                if n != "_alt" and not n.startswith("_alt_")
            ]

        if not candidates:
            return norm_tgt, f"Keine bestehenden Ziel-Elemente zum Sichern in _alt gefunden ({norm_tgt})"

        mode = "rename_alt"
        if self.opt_confirm_alt_var.get():
            dlg = ConflictDecisionDialog(self.root, os.path.basename(candidates[0]), show_apply_all=False)
            if dlg.choice == "cancel" or dlg.choice is None:
                return None
            mode = dlg.choice

        if mode == "overwrite":
            return norm_tgt, f"Auf Wunsch direkt überschrieben ({norm_tgt})"

        ts_folder = datetime.now().strftime("%d%m%Y_%H%M%S")
        alt_run_dir = os.path.join(norm_tgt, "_alt", ts_folder)
        os.makedirs(alt_run_dir, exist_ok=True)

        moved_cnt = 0
        warn_cnt = 0
        for cand in candidates:
            if not os.path.exists(cand):
                continue
            dest_in_alt = os.path.join(alt_run_dir, os.path.basename(cand))
            if os.path.exists(dest_in_alt):
                dest_in_alt = make_unique_alt_path(dest_in_alt)
            try:
                shutil.move(cand, dest_in_alt)
                moved_cnt += 1
                self.append_log(f"[*_alt] '{cand}' -> '{dest_in_alt}'\n")
            except Exception as exc:
                warn_cnt += 1
                self.append_log(f"[*_alt WARNUNG] Konnte '{cand}' nicht nach '{alt_run_dir}' verschieben ({exc})\n")

        msg = f"_alt/{ts_folder}: {moved_cnt} Element(e) gesichert, {warn_cnt} Hinweis(e)"
        return norm_tgt, msg

    def build_robocopy_cmd(self, source: str, target: str) -> list[str]:
        norm_source = os.path.normpath(source)
        raw_target = os.path.normpath(target)
        norm_target = os.path.dirname(raw_target) if os.path.isfile(raw_target) else raw_target

        depth_val = 0
        try:
            depth_val = max(0, int(str(self.tree_depth_var.get()).strip() or "0"))
        except Exception:
            depth_val = 0

        if os.path.isfile(norm_source):
            cmd = ["robocopy", os.path.dirname(norm_source), norm_target, os.path.basename(norm_source)]
        else:
            # Wenn ein Quellordner angegeben ist und /MIR nicht aktiv ist, kopieren wir den Ordner
            # als Unterordner <Ziel>\<Quellordnername> (inkl. Unterordner /E), damit der Ordner
            # als solcher mitsamt Inhalt sauber im Ziel ankommt und nicht nur seine Einzeldateien ins Ziel gekippt werden.
            src_name = os.path.basename(norm_source)
            effective_folder_target = (
                norm_target
                if (self.opt_mir_var.get() or not src_name or os.path.basename(norm_target).lower() == src_name.lower())
                else os.path.join(norm_target, src_name)
            )
            cmd = ["robocopy", norm_source, effective_folder_target]
            if depth_val > 0:
                cmd.extend(["/E", f"/LEV:{depth_val}"])
            else:
                cmd.append("/E")

        if self.opt_create_var.get():
            # Wenn kein /E gesetzt ist und keine Tiefe gewählt wurde, nimmt Robocopy ohne /S oft nur die Root-Ebene
            if depth_val == 0 and "/E" not in cmd and "/MIR" not in cmd:
                cmd.append("/E")
            cmd.append("/CREATE")
            # /XF * kann bei manchen Robocopy-Versionen/Pfaden (z. B. C:\) das Anlegen leerer Verzeichnisse blockieren;
            # stattdessen schließen wir nur reguläre Dateien per /XF *.* aus bzw. nutzen /CREATE sauber.
            cmd.extend(["/XF", "*.*"])

        if self.opt_newer_var.get():
            cmd.extend(["/XO", "/FFT"])

        if self.opt_mir_var.get():
            cmd.append("/MIR")
            if self.opt_force_alt_var.get():
                # Schützt *_alt-Backups vor Spiegel-Löschung
                cmd.extend(["/XF", "*_alt.*", "*_alt_*.*", "/XD", "*_alt", "*_alt_*"])

        if self.opt_no_wait_var.get():
            cmd.extend(["/R:0", "/W:0"])

        if self.opt_fast_mt_var.get():
            cmd.append("/MT:16")

        if self.opt_l_var.get():
            cmd.append("/L")

        return cmd

    def start_robocopy(self):
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo("Läuft bereits", "Ein Kopier-Vorgang läuft gerade.")
            return

        if not self.save_config(show_info=False):
            return

        source = self.source_var.get().strip()
        target = self.target_var.get().strip()

        if not os.path.exists(source):
            messagebox.showerror("Quelle nicht gefunden", f"Die Quelle existiert nicht:\n{source}")
            return

        with self._admin_ctx():
            prep = self._prepare_target_conflict(source, target)
        if prep is None:
            self.append_log("[Abgebrochen] Vorgang durch Benutzer abgebrochen.\n")
            return
        effective_target, prep_note = prep

        if self.opt_create_var.get() and os.path.isdir(source) and not self.opt_l_var.get():
            depth_val = 0
            try:
                depth_val = max(0, int(str(self.tree_depth_var.get()).strip() or "0"))
            except Exception:
                depth_val = 0
            self._run_tree_create_worker(source, effective_target, depth_val, prep_note)
            return

        cmd = self.build_robocopy_cmd(source, effective_target)
        self.cancel_requested = False
        self.btn_run.configure(state="disabled")
        self.btn_cancel.configure(state="normal")

        self.last_run_meta = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": source,
            "target": effective_target,
            "prep_note": prep_note,
            "command": " ".join(cmd),
            "exit_code": None,
            "cancelled": False,
        }

        self.append_log(f"\n--- Starte: {' '.join(cmd)} ---\n")
        self.copy_progress.start("Kopiervorgang läuft...", determinate=False)

        self.worker_thread = threading.Thread(
            target=self._robocopy_worker,
            args=(cmd,),
            daemon=True,
        )
        self.worker_thread.start()

    def _run_tree_create_worker(self, source: str, target: str, max_depth: int, prep_note: str):
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo("Läuft bereits", "Ein Kopier-Vorgang läuft gerade.")
            return

        self.cancel_requested = False
        self.btn_run.configure(state="disabled")
        self.btn_cancel.configure(state="normal")

        depth_label = "alle Ebenen" if max_depth == 0 else f"Tiefe {max_depth} ab Quelle"
        self.last_run_meta = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": source,
            "target": target,
            "prep_note": prep_note,
            "command": f"Baumstruktur ({depth_label}) -> {target}",
            "exit_code": 0,
            "cancelled": False,
        }

        self.append_log(f"\n--- Starte Baumstruktur ({depth_label}): '{source}' -> '{target}' ---\n")
        self.copy_progress.start("Lege Ordnerstruktur an...", determinate=False)

        def _worker():
            created_dirs = 0
            skipped_dirs = 0
            code = 0
            norm_src = os.path.normpath(source)
            norm_tgt = os.path.normpath(target)
            try:
                with self._admin_ctx():
                    os.makedirs(norm_tgt, exist_ok=True)
                    base_depth = norm_src.rstrip(os.sep).count(os.sep)
                    for r_dir, dirs, _files in os.walk(norm_src):
                        if self.cancel_requested:
                            code = -9
                            break
                        cur_depth = os.path.normpath(r_dir).rstrip(os.sep).count(os.sep) - base_depth
                        if max_depth > 0 and cur_depth >= max_depth:
                            dirs[:] = []
                            continue
                        rel = os.path.relpath(r_dir, norm_src)
                        for d_name in sorted(dirs, key=lambda s: s.lower()):
                            if self.cancel_requested:
                                code = -9
                                break
                            src_folder_name = os.path.basename(norm_src)
                            tree_root_tgt = (
                                norm_tgt
                                if (not src_folder_name or os.path.basename(norm_tgt).lower() == src_folder_name.lower())
                                else os.path.join(norm_tgt, src_folder_name)
                            )
                            dst_dir = os.path.join(tree_root_tgt, d_name) if rel == "." else os.path.join(tree_root_tgt, rel, d_name)
                            try:
                                if not os.path.exists(dst_dir):
                                    os.makedirs(dst_dir, exist_ok=True)
                                    created_dirs += 1
                                    self.root.after(0, self.append_log, f"Neues Verz.       {dst_dir}\n")
                            except Exception as exc:
                                skipped_dirs += 1
                                if code == 0:
                                    code = 8
                                self.root.after(0, self.append_log, f"[Hinweis/Rechte] '{dst_dir}': {exc}\n")
                        if code == -9:
                            break
            except Exception as exc:
                code = 16
                self.root.after(0, self.append_log, f"\n[Fehler beim Anlegen der Baumstruktur] {exc}\n")
            finally:
                self.root.after(0, self.append_log, f"Zusammenfassung: {created_dirs} Ordner angelegt, {skipped_dirs} übersprungen.\n")
                self.root.after(0, self._on_robocopy_finished, code)

        self.worker_thread = threading.Thread(target=_worker, daemon=True)
        self.worker_thread.start()

    def _robocopy_worker(self, cmd: list[str]):
        code = -1
        try:
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            if self._has_admin_creds():
                proc = run_process_with_admin_logon(
                    cmd,
                    self.admin_user_var.get(),
                    self.admin_pass_var.get(),
                    stdout_pipe=True,
                )
            else:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="oem",
                    errors="replace",
                    creationflags=creationflags,
                )
            self.active_process = proc

            assert proc.stdout is not None
            for line in proc.stdout:
                if self.cancel_requested:
                    break
                self.root.after(0, self.append_log, line)

            if self.cancel_requested:
                self._kill_process_tree(proc)
                code = proc.poll() if proc.poll() is not None else -9
            else:
                code = proc.wait()

        except FileNotFoundError:
            self.root.after(
                0,
                messagebox.showerror,
                "Kopierdienst fehlt",
                "System-Kopierdienst (robocopy.exe) wurde nicht gefunden.",
            )
        except Exception as exc:
            self.root.after(0, self.append_log, f"\n[Fehler beim Ausführen] {exc}\n")
        finally:
            self.active_process = None
            self.root.after(0, self._on_robocopy_finished, code)

    def _kill_process_tree(self, proc: subprocess.Popen):
        try:
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            else:
                proc.kill()
        except Exception:
            try:
                proc.terminate()
            except Exception:
                pass

    def cancel_robocopy(self):
        self.cancel_requested = True
        self.append_log("\n[Abbruch angefordert] Beende Kopier-Prozess...\n")
        if self.active_process is not None:
            self._kill_process_tree(self.active_process)

    def _append_clean_summary_to_log(self):
        raw = self.get_log_text()
        if not raw:
            return
        lines = raw.splitlines()
        parsed_rows: list[tuple[str, list[str]]] = []
        for ln in lines:
            s = ln.lstrip()
            for label in ("Verzeich.:", "Dateien:", "Bytes:"):
                if s.startswith(label):
                    rest = s[len(label):].strip()
                    parts = rest.split()
                    if len(parts) >= 5:
                        # Robocopy: Insgesamt, Kopiert, Übersprungen, Keine Übereinstimmung, FEHLER, [Extras]
                        ins = parts[0]
                        kop = parts[1]
                        ueb = parts[2]
                        kei = parts[3]
                        feh = parts[4]
                        ext = parts[5] if len(parts) >= 6 else "0"
                        parsed_rows.append((label, [ins, kop, ueb, kei, feh, ext]))
        if not parsed_rows:
            return
        clean_lines = [
            "\n[Klartext-Auswertung]",
            f"{'Bereich':<12} {'Insgesamt':>10} {'Kopiert':>10} {'Überspr.':>10} {'Keine Üb.':>10} {'FEHLER':>8} {'Extras':>8}",
            "-" * 76,
        ]
        for lbl, vals in parsed_rows:
            clean_lines.append(
                f"{lbl:<12} {vals[0]:>10} {vals[1]:>10} {vals[2]:>10} {vals[3]:>10} {vals[4]:>8} {vals[5]:>8}"
            )
        self.append_log("\n".join(clean_lines) + "\n")

    def _on_robocopy_finished(self, return_code: int):
        self.btn_run.configure(state="normal")
        self.btn_cancel.configure(state="disabled")
        self.last_run_meta["exit_code"] = return_code
        self.last_run_meta["cancelled"] = self.cancel_requested
        self._append_clean_summary_to_log()

        if self.cancel_requested:
            self.append_log("--- Abgebrochen (Prozess gestoppt) ---\n")
            self.copy_progress.reset()
        elif 0 <= return_code <= 7:
            self.append_log(f"--- Fertig (Robocopy Exit-Code: {return_code}) ---\n")
            self.copy_progress.finish("Kopiervorgang abgeschlossen", hold_ms=3000)
        else:
            self.append_log(f"--- Fehler / Abbruch (Robocopy Exit-Code: {return_code}) ---\n")
            self.copy_progress.finish(f"Beendet mit Code {return_code}", hold_ms=3000)
            messagebox.showwarning(
                "CopyDings Hinweis",
                f"Der Kopiervorgang wurde mit Code {return_code} beendet.\nÜber 'Log als PDF' kannst du eine Fehler-Auswertung exportieren.",
            )

    def append_log(self, text: str):
        self.log_box.configure(state="normal")
        self.log_box.insert(tk.END, text)
        self.log_box.see(tk.END)
        self.log_box.configure(state="disabled")

    def get_log_text(self) -> str:
        return self.log_box.get("1.0", tk.END).strip()

    def export_log_pdf(self):
        log_text = self.get_log_text()
        if not log_text:
            messagebox.showinfo("Kein Log", "Es liegt noch kein Log-Inhalt vor.")
            return

        default_name = f"copydings_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        out_path = filedialog.asksaveasfilename(
            title="Log als PDF speichern",
            defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF-Datei", "*.pdf")],
        )
        if not out_path:
            return

        exit_code = int(self.last_run_meta.get("exit_code") or 0)
        findings = analyze_robocopy_failure(exit_code, log_text)

        try:
            from reportlab.lib.pagesizes import landscape
            doc = SimpleDocTemplate(
                out_path,
                pagesize=landscape(A4),
                leftMargin=14 * mm,
                rightMargin=14 * mm,
                topMargin=14 * mm,
                bottomMargin=14 * mm,
            )
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                "TitleStyle",
                parent=styles["Heading1"],
                fontSize=15,
                textColor=colors.HexColor("#0f172a"),
                spaceAfter=6,
            )
            h2_style = ParagraphStyle(
                "H2Style",
                parent=styles["Heading2"],
                fontSize=11,
                textColor=colors.HexColor("#1e293b"),
                spaceBefore=10,
                spaceAfter=4,
            )
            body_style = ParagraphStyle(
                "BodyStyle",
                parent=styles["Normal"],
                fontSize=9,
                leading=12,
                textColor=colors.HexColor("#1e293b"),
            )
            mono_style = ParagraphStyle(
                "MonoStyle",
                parent=styles["Code"],
                fontSize=7.5,
                leading=9.5,
                textColor=colors.HexColor("#0f172a"),
            )

            story = [Paragraph("CopyDings-Protokoll & Fehleranalyse", title_style)]

            meta_rows = [
                ["Zeitpunkt", str(self.last_run_meta.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"))],
                ["Quelle", str(self.last_run_meta.get("source") or self.source_var.get())],
                ["Ziel", str(self.last_run_meta.get("target") or self.target_var.get())],
                ["Befehl", str(self.last_run_meta.get("command") or "-")],
                ["Exit-Code", str(self.last_run_meta.get("exit_code", "-"))],
                ["Hinweis", str(self.last_run_meta.get("prep_note") or "-")],
            ]
            meta_tbl = Table(meta_rows, colWidths=[34 * mm, 235 * mm])
            meta_tbl.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e2e8f0")),
                        ("BACKGROUND", (1, 0), (1, -1), colors.HexColor("#f8fafc")),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            story.append(meta_tbl)
            story.append(Spacer(1, 6 * mm))

            if findings:
                story.append(Paragraph("Fehlerdiagnose & praktische Tipps", h2_style))
                for item in findings:
                    block = (
                        f"<b>{item['title']}</b><br/>"
                        f"<b>Kurzbeschreibung:</b> {item['summary']}<br/>"
                        f"<b>Mögliche Ursachen:</b> {item['causes']}<br/>"
                        f"<b>Praktische Tipps:</b> {item['fixes']}"
                    )
                    story.append(Paragraph(block, body_style))
                    story.append(Spacer(1, 3 * mm))
            else:
                story.append(
                    Paragraph(
                        "Keine Fehlercodes erkannt – der Durchlauf verlief ohne gemeldete Fehler.",
                        body_style,
                    )
                )

            story.append(Paragraph("Vollständiges Konsolen-Log", h2_style))
            # Auf sinnvolle Länge begrenzen, damit PDF stabil bleibt
            trimmed_log = log_text[-25000:] if len(log_text) > 25000 else log_text
            story.append(Preformatted(trimmed_log, mono_style))

            doc.build(story)
            messagebox.showinfo("PDF erstellt", f"Protokoll wurde gespeichert unter:\n{out_path}")
        except Exception as exc:
            messagebox.showerror("PDF-Fehler", f"Konnte PDF nicht erzeugen:\n{exc}")

    # ------------------------------------------------------------------
    # Tab 2: Explorer, 2-Spalten-Umbenennen, Suchen, Packen/Entpacken/Zulassen
    # ------------------------------------------------------------------
    def _build_explorer_tab(self, parent: tk.Frame):
        # 1. Verzeichnis + Suche
        top_card = self._card(parent)
        top_card.pack(fill="x", pady=(0, 6))

        dir_row = tk.Frame(top_card, bg=self.bg_card)
        dir_row.pack(fill="x", pady=(0, 6))

        tk.Label(
            dir_row,
            text="Ordner:",
            width=8,
            anchor="w",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        dir_entry = tk.Entry(
            dir_row,
            textvariable=self.explorer_dir_var,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        )
        dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
        dir_entry.bind("<Return>", lambda _e: self.refresh_explorer_list())

        self._make_btn(dir_row, "Ordner...", self.browse_explorer_dir).pack(side="left", padx=(0, 4))
        self._make_btn(dir_row, "Aktualisieren", self.refresh_explorer_list).pack(side="left", padx=(0, 4))
        self._make_btn(dir_row, "Als Quelle", self.send_explorer_dir_to_robocopy).pack(side="left")

        search_row = tk.Frame(top_card, bg=self.bg_card)
        search_row.pack(fill="x")
        self._explorer_search_row = search_row

        tk.Label(
            search_row,
            text="Suche:",
            width=8,
            anchor="w",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        search_entry = tk.Entry(
            search_row,
            textvariable=self.search_query_var,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        )
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=3)
        search_entry.bind("<Return>", lambda _e: self.run_search())

        tk.Radiobutton(
            search_row,
            text="Dateiname",
            variable=self.search_mode_var,
            value="name",
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 6))

        tk.Radiobutton(
            search_row,
            text="Dateiinhalt",
            variable=self.search_mode_var,
            value="content",
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 8))

        self._make_btn(
            search_row,
            "Suchen",
            self.run_search,
            bg=self.accent_primary,
            fg="#ffffff",
            active_bg=self.accent_primary_hover,
        ).pack(side="left", padx=(0, 4))
        self._make_btn(search_row, "Zurücksetzen", self.reset_search).pack(side="left")

        # 2. Aktionsleiste für markierte Elemente + Haken (kompakt & mehrzeilig, damit bei schmalem Fenster nichts abschneidet)
        act_card = self._card(parent)
        act_card.pack(fill="x", pady=(0, 6))

        row_a1 = tk.Frame(act_card, bg=self.bg_card)
        row_a1.pack(fill="x", pady=(0, 4))

        self._make_btn(row_a1, "Aktiv umschalten", self.toggle_selected_active).pack(side="left", padx=(0, 5))
        self._make_btn(
            row_a1,
            "Öffnen (nur Aktiv)",
            self.open_selected_active,
            bg=self.accent_success,
            fg="#ffffff",
            active_bg=self.accent_success_hover,
        ).pack(side="left", padx=(0, 5))
        self._make_btn(row_a1, "Ablageort öffnen", self.open_selected_location).pack(side="left", padx=(0, 5))
        self._make_btn(row_a1, "Umbenennen...", self.choose_rename_popup).pack(side="left", padx=(0, 5))

        row_a2 = tk.Frame(act_card, bg=self.bg_card)
        row_a2.pack(fill="x", pady=(0, 4))

        self._make_btn(row_a2, "Als ZIP packen...", self.zip_selected_items).pack(side="left", padx=(0, 5))
        self._make_btn(row_a2, "Entpacken...", self.choose_unzip_popup).pack(side="left", padx=(0, 5))
        self._make_btn(row_a2, "Zulassen", self.unblock_selected_items).pack(side="left", padx=(0, 5))
        self._make_btn(row_a2, "Sperre lösen (ohne Löschen)", self.release_locks_only).pack(side="left")

        self.kill_locks_explorer_var = tk.BooleanVar(value=bool(self.config_data.get("kill_locks_explorer", False)))

        row_b = tk.Frame(act_card, bg=self.bg_card)
        row_b.pack(fill="x")

        tk.Checkbutton(
            row_b,
            text="Zulassen beim Entpacken\n(Zone.Identifier entfernen)",
            variable=self.unblock_var,
            command=lambda: self.save_config(show_info=False),
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            justify="left",
            font=("Segoe UI", 8),
        ).pack(side="left", padx=(0, 12))

        tk.Checkbutton(
            row_b,
            text="Blockierende Programme\nsuchen & beenden",
            variable=self.kill_locks_explorer_var,
            command=lambda: self.save_config(show_info=False),
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            justify="left",
            font=("Segoe UI", 8),
        ).pack(side="left", padx=(0, 12))

        tk.Checkbutton(
            row_b,
            text="ZIP im selben Ordner\nentpacken",
            variable=self.auto_unzip_var,
            command=lambda: self.save_config(show_info=False),
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            justify="left",
            font=("Segoe UI", 8),
        ).pack(side="left", padx=(0, 12))

        tk.Checkbutton(
            row_b,
            text="Backup-Name\n(<Name>_TTMMJJJJ_HHMM.zip)",
            variable=self.backup_files_var,
            command=self._on_backup_checkbox_toggled,
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            justify="left",
            font=("Segoe UI", 8),
        ).pack(side="left")

        # 3. Tabelle mit 2-Spalten-Umbenennung ("Dateiname" | "Endung") & Datum
        list_card = self._card(parent)
        list_card.pack(fill="both", expand=True)

        legend_bar = tk.Frame(list_card, bg=self.bg_card)
        legend_bar.pack(fill="x", pady=(0, 4))

        tk.Label(
            legend_bar,
            text="Ampel:",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="left", padx=(0, 6))

        for dot_key, desc_txt, col_fg in (
            ("rot", "nur mit Admin", "#b91c1c"),
            ("gelb", "Zulassen nötig", "#b45309"),
            ("halb", "ungesichert (Archiv-Flag)", "#0369a1"),
            ("gruen", "frei", "#15803d"),
        ):
            ico = self._ampel_icons.get(dot_key)
            if ico is not None:
                tk.Label(legend_bar, image=ico, bg=self.bg_card).pack(side="left", padx=(0, 2))
            tk.Label(
                legend_bar,
                text=desc_txt,
                bg=self.bg_card,
                fg=col_fg,
                font=("Segoe UI", 8, "bold"),
            ).pack(side="left", padx=(0, 10))

        tk.Label(
            legend_bar,
            text="•  Klick auf ☑ schaltet frei  •  Doppelklick auf Dateiname/Endung benennt um",
            bg=self.bg_card,
            fg=self.fg_muted,
            font=("Segoe UI", 8),
        ).pack(side="left")

        grid_wrap = tk.Frame(list_card, bg=self.bg_card)
        grid_wrap.pack(fill="both", expand=True)

        cols = ("active", "ampel", "name", "ext", "type", "modified", "created", "size")
        self.tree = ttk.Treeview(grid_wrap, columns=cols, show="headings", selectmode="extended")
        self.tree.tag_configure("ampel_rot", foreground="#b91c1c")
        self.tree.tag_configure("ampel_gelb", foreground="#b45309")
        self.tree.tag_configure("ampel_halb", foreground="#0369a1")
        self.tree.tag_configure("ampel_gruen", foreground="#15803d")

        headers = {
            "active": "☑",
            "ampel": "🚦",
            "name": "Dateiname",
            "ext": "Endung",
            "type": "Typ",
            "modified": "Geändert",
            "created": "Erstellt",
            "size": "Größe",
        }
        for c in cols:
            self.tree.heading(c, text=headers[c], command=lambda col=c: self._sort_by_column(col))
            w = int(self.col_widths.get(c, 110))
            anchor = "center" if c in ("active", "ampel", "ext", "type", "size") else "w"
            self.tree.column(c, width=w, minwidth=45, anchor=anchor)

        y_scroll = ttk.Scrollbar(grid_wrap, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(grid_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        grid_wrap.rowconfigure(0, weight=1)
        grid_wrap.columnconfigure(0, weight=1)

        self._tree_hover_tip: tk.Toplevel | None = None
        self._tree_hover_iid: str | None = None
        self.tree.bind("<Button-1>", self._on_tree_single_click, add="+")
        self.tree.bind("<Double-1>", self._on_tree_double_click)
        self.tree.bind("<ButtonRelease-1>", self._on_tree_release)
        self.tree.bind("<Motion>", self._on_tree_hover_motion, add="+")
        self.tree.bind("<Leave>", self._on_tree_hover_leave, add="+")

    def _persist_col_widths(self):
        if not hasattr(self, "tree"):
            return
        for c in ("active", "ampel", "name", "ext", "type", "modified", "created", "size"):
            try:
                self.col_widths[c] = int(self.tree.column(c, "width"))
            except Exception:
                pass

    def _on_tree_release(self, _event=None):
        self._persist_col_widths()

    def _sort_by_column(self, col: str):
        items = list(self.entries_by_iid.items())
        reverse = getattr(self, f"_sort_rev_{col}", False)
        setattr(self, f"_sort_rev_{col}", not reverse)

        def key_fn(pair):
            _iid, d = pair
            if col == "active":
                return 1 if d["active_flag"] else 0
            if col == "ampel":
                order = {"rot": 0, "gelb": 1, "halb": 2, "gruen": 3}
                return order.get(d.get("ampel_key", "gruen"), 9)
            if col == "size":
                return d.get("size_bytes", 0)
            return str(d.get(col, "")).lower()

        items.sort(key=key_fn, reverse=reverse)
        for idx, (iid, _d) in enumerate(items):
            self.tree.move(iid, "", idx)

    def browse_explorer_dir(self):
        path = filedialog.askdirectory(
            title="Explorer-Ordner wählen",
            initialdir=self.explorer_dir_var.get() or None,
        )
        if path:
            self.explorer_dir_var.set(os.path.normpath(path))
            self.refresh_explorer_list()

    def send_explorer_dir_to_robocopy(self):
        folder = self.explorer_dir_var.get().strip()
        if folder:
            self.source_var.set(os.path.normpath(folder))
            self.save_config(show_info=True)
            messagebox.showinfo("Übernommen", f"Quelle in KopierDings gesetzt:\n{folder}")

    def refresh_explorer_list(self, custom_paths: list[str] | None = None):
        self._close_inline_editor(commit=False)
        folder = self.explorer_dir_var.get().strip() or get_app_dir()
        if custom_paths is None:
            if not os.path.isdir(folder):
                messagebox.showwarning("Ordner fehlt", f"Ordner existiert nicht:\n{folder}")
                return
            try:
                names = sorted(os.listdir(folder), key=lambda s: s.lower())
                paths = [os.path.join(folder, n) for n in names]
            except Exception as exc:
                messagebox.showerror("Lesefehler", f"Konnte Ordner nicht lesen:\n{exc}")
                return
            self.save_config(show_info=False)
        else:
            paths = custom_paths

        for row in self.tree.get_children():
            self.tree.delete(row)
        self.entries_by_iid.clear()

        for idx, full_path in enumerate(paths):
            if not os.path.exists(full_path):
                continue
            is_dir = os.path.isdir(full_path)
            base_name = os.path.basename(full_path)
            name_part, ext_part = split_name_and_ext(base_name, is_dir)

            try:
                st = os.stat(full_path)
                mod_str = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
                cre_str = datetime.fromtimestamp(st.st_ctime).strftime("%Y-%m-%d %H:%M")
                size_bytes = 0 if is_dir else st.st_size
                size_str = "<DIR>" if is_dir else f"{size_bytes:,} B".replace(",", ".")
            except Exception:
                mod_str = "-"
                cre_str = "-"
                size_bytes = 0
                size_str = "-"

            ampel_key, ampel_sym = compute_ampel_status(full_path, is_dir)
            iid = f"item_{idx}_{id(full_path)}"
            rec = {
                "path": full_path,
                "ampel_key": ampel_key,
                "ampel": ampel_sym,
                "name": name_part,
                "ext": ext_part,
                "type": "Ordner" if is_dir else "Datei",
                "is_dir": is_dir,
                "active_flag": False,
                "modified": mod_str,
                "created": cre_str,
                "size": size_str,
                "size_bytes": size_bytes,
            }
            self.entries_by_iid[iid] = rec
            dot_ico = self._ampel_icons.get(ampel_key)
            if dot_ico is not None:
                self.tree.insert(
                    "",
                    "end",
                    iid=iid,
                    image=dot_ico,
                    tags=(f"ampel_{ampel_key}",),
                    values=(
                        "☐",
                        "",
                        rec["name"],
                        rec["ext"],
                        rec["type"],
                        rec["modified"],
                        rec["created"],
                        rec["size"],
                    ),
                )
            else:
                self.tree.insert(
                    "",
                    "end",
                    iid=iid,
                    tags=(f"ampel_{ampel_key}",),
                    values=(
                        "☐",
                        rec["ampel"],
                        rec["name"],
                        rec["ext"],
                        rec["type"],
                        rec["modified"],
                        rec["created"],
                        rec["size"],
                    ),
                )

    def _sync_tree_row(self, iid: str):
        rec = self.entries_by_iid.get(iid)
        if not rec or not self.tree.exists(iid):
            return
        ampel_key, ampel_sym = compute_ampel_status(rec["path"], rec["is_dir"])
        rec["ampel_key"] = ampel_key
        rec["ampel"] = ampel_sym
        dot_ico = self._ampel_icons.get(ampel_key)
        if dot_ico is not None:
            self.tree.item(
                iid,
                image=dot_ico,
                tags=(f"ampel_{ampel_key}",),
                values=(
                    "☑" if rec["active_flag"] else "☐",
                    "",
                    rec["name"],
                    rec["ext"],
                    rec["type"],
                    rec["modified"],
                    rec["created"],
                    rec["size"],
                ),
            )
        else:
            self.tree.item(
                iid,
                tags=(f"ampel_{ampel_key}",),
                values=(
                    "☑" if rec["active_flag"] else "☐",
                    rec["ampel"],
                    rec["name"],
                    rec["ext"],
                    rec["type"],
                    rec["modified"],
                    rec["created"],
                    rec["size"],
                ),
            )

    def toggle_selected_active(self):
        sel = self.tree.selection()
        if not sel:
            return
        for iid in sel:
            if iid in self.entries_by_iid:
                self.entries_by_iid[iid]["active_flag"] = not self.entries_by_iid[iid]["active_flag"]
                self._sync_tree_row(iid)

    def open_selected_active(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst ein Element markieren.")
            return

        opened_any = False
        for iid in sel:
            rec = self.entries_by_iid.get(iid)
            if not rec:
                continue
            if not rec["active_flag"]:
                messagebox.showwarning(
                    "Nicht als aktiv markiert",
                    f"'{os.path.basename(rec['path'])}' ist nicht als 'Aktiv' markiert.\n"
                    "Bitte zuerst 'Aktiv' setzen (Doppelklick auf 'Aktiv' oder 'Aktiv umschalten').",
                )
                continue

            path = rec["path"]
            if not os.path.exists(path):
                messagebox.showerror("Nicht gefunden", f"Pfad existiert nicht mehr:\n{path}")
                continue

            try:
                if os.name == "nt":
                    os.startfile(path)  # type: ignore[attr-defined]
                else:
                    subprocess.Popen(["xdg-open", path])
                opened_any = True
            except Exception as exc:
                messagebox.showerror("Startfehler", f"Konnte '{path}' nicht öffnen:\n{exc}")

        if opened_any:
            self.append_log(f"[Explorer] Aktive Elemente gestartet.\n")

    def _hide_tree_hover_tip(self):
        self._tree_hover_iid = None
        tip = getattr(self, "_tree_hover_tip", None)
        if tip is not None:
            try:
                tip.destroy()
            except Exception:
                pass
            self._tree_hover_tip = None

    def _on_tree_hover_leave(self, _event=None):
        self._hide_tree_hover_tip()

    def _on_tree_hover_motion(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            self._hide_tree_hover_tip()
            return
        iid = self.tree.identify_row(event.y)
        if not iid or iid not in self.entries_by_iid:
            self._hide_tree_hover_tip()
            return
        if iid == self._tree_hover_iid and self._tree_hover_tip is not None and self._tree_hover_tip.winfo_exists():
            self._tree_hover_tip.geometry(f"+{event.x_root + 16}+{event.y_root + 16}")
            return

        self._hide_tree_hover_tip()
        rec = self.entries_by_iid[iid]
        full_p = rec["path"]
        folder_p = os.path.dirname(full_p)
        tw = tk.Toplevel(self.tree)
        tw.wm_overrideredirect(True)
        tw.attributes("-topmost", True)
        tw.configure(bg="#334155", padx=1, pady=1)
        tw.geometry(f"+{event.x_root + 16}+{event.y_root + 16}")
        box = tk.Frame(tw, bg="#f8fafc", padx=8, pady=5)
        box.pack(fill="both", expand=True)
        tk.Label(
            box,
            text=f"Speicherort: {folder_p}\nPfad: {full_p}",
            justify="left",
            bg="#f8fafc",
            fg="#0f172a",
            font=("Segoe UI", 8),
        ).pack()
        self._tree_hover_tip = tw
        self._tree_hover_iid = iid

    def _on_tree_single_click(self, event):
        if self.tree.identify("region", event.x, event.y) != "cell":
            return
        if self.tree.identify_column(event.x) == "#1":
            iid = self.tree.identify_row(event.y)
            if iid and iid in self.entries_by_iid:
                self.entries_by_iid[iid]["active_flag"] = not self.entries_by_iid[iid]["active_flag"]
                self._sync_tree_row(iid)

    def _on_tree_double_click(self, event):
        self._close_inline_editor(commit=True)
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return

        iid = self.tree.identify_row(event.y)
        col_idx_str = self.tree.identify_column(event.x)  # z.B. "#1", "#2", "#3"
        if not iid or not col_idx_str:
            return

        col_idx = int(col_idx_str.lstrip("#")) - 1
        cols = ("active", "ampel", "name", "ext", "type", "modified", "created", "size")
        if col_idx < 0 or col_idx >= len(cols):
            return

        col_id = cols[col_idx]
        rec = self.entries_by_iid.get(iid)
        if not rec:
            return

        if col_id == "active":
            rec["active_flag"] = not rec["active_flag"]
            self._sync_tree_row(iid)
            return

        if col_id in ("name", "ext"):
            bbox = self.tree.bbox(iid, col_id)
            if not bbox:
                return
            x, y, w, h = bbox
            editor = tk.Entry(
                self.tree,
                bg="#fffbeb",
                fg="#0f172a",
                relief="solid",
                bd=1,
                font=("Segoe UI", 9),
            )
            editor.insert(0, rec[col_id])
            editor.select_range(0, tk.END)
            editor.focus_set()
            editor.place(x=x, y=y, width=max(w, 60), height=h)

            self._inline_editor = editor
            self._inline_meta = (iid, col_id)
            editor.bind("<Return>", lambda _e: self._close_inline_editor(commit=True))
            editor.bind("<Escape>", lambda _e: self._close_inline_editor(commit=False))
            editor.bind("<FocusOut>", lambda _e: self._close_inline_editor(commit=True))

    def _close_inline_editor(self, commit: bool):
        if self._inline_editor is None or self._inline_meta is None:
            return
        editor = self._inline_editor
        iid, col_id = self._inline_meta
        new_val = editor.get()
        self._inline_editor = None
        self._inline_meta = None
        try:
            editor.destroy()
        except Exception:
            pass

        if not commit:
            return

        rec = self.entries_by_iid.get(iid)
        if not rec:
            return

        proposed_name = new_val if col_id == "name" else rec["name"]
        proposed_ext = new_val if col_id == "ext" else rec["ext"]
        new_filename = join_name_and_ext(proposed_name, proposed_ext, rec["is_dir"])

        if not new_filename:
            messagebox.showwarning("Ungültiger Name", "Der Name darf nicht leer sein.")
            return

        old_path = rec["path"]
        new_path = os.path.join(os.path.dirname(old_path), new_filename)
        if os.path.normcase(old_path) == os.path.normcase(new_path):
            # Ggf. nur Groß-/Kleinschreibung geändert
            if old_path != new_path:
                self._apply_rename(iid, old_path, new_path)
            return

        if os.path.exists(new_path):
            dlg = ConflictDecisionDialog(self.root, new_filename, show_apply_all=False)
            if dlg.choice == "cancel" or dlg.choice is None:
                return
            if dlg.choice == "rename_alt":
                alt_dest = make_unique_alt_path(new_path)
                try:
                    os.rename(new_path, alt_dest)
                except Exception as exc:
                    messagebox.showerror("Fehler", f"Konnte bestehende Datei nicht in *_alt umbenennen:\n{exc}")
                    return
            elif dlg.choice == "overwrite":
                try:
                    if os.path.isdir(new_path):
                        shutil.rmtree(new_path)
                    else:
                        os.remove(new_path)
                except Exception as exc:
                    messagebox.showerror("Fehler", f"Konnte Ziel nicht überschreiben:\n{exc}")
                    return

        self._apply_rename(iid, old_path, new_path)

    def _apply_rename(self, iid: str, old_path: str, new_path: str):
        try:
            with self._admin_ctx():
                os.rename(old_path, new_path)
        except Exception as exc:
            messagebox.showerror("Umbenennen fehlgeschlagen", f"Konnte nicht umbenennen:\n{exc}")
            return

        rec = self.entries_by_iid.get(iid)
        if rec:
            new_base = os.path.basename(new_path)
            n_part, e_part = split_name_and_ext(new_base, rec["is_dir"])
            rec["path"] = new_path
            rec["name"] = n_part
            rec["ext"] = e_part
            self._sync_tree_row(iid)

    def choose_rename_popup(self):
        sel = self._get_checked_or_selected_iids()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst eine oder mehrere Dateien anhaken.")
            return
        menu = tk.Menu(self.root, tearoff=0, bg=self.bg_input, fg=self.fg_text)
        menu.add_command(label="Einzeln umbenennen...", command=self.single_rename_dialog)
        menu.add_command(label="Mehrfachumbenennen (Serie)...", command=self.batch_rename_dialog)
        try:
            x = self.root.winfo_pointerx()
            y = self.root.winfo_pointery()
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def single_rename_dialog(self):
        sel = self._get_checked_or_selected_iids()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst eine Datei anhaken.")
            return
        iid = sel[0]
        rec = self.entries_by_iid.get(iid)
        if not rec:
            return

        win = tk.Toplevel(self.root)
        win.title("Einzeln umbenennen")
        win.configure(bg=self.bg_card)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        wrap = tk.Frame(win, bg=self.bg_card, padx=14, pady=12)
        wrap.pack(fill="both", expand=True)

        ext_hint = f".{rec['ext']}" if rec["ext"] else "(Ordner / ohne Endung)"
        tk.Label(
            wrap,
            text=f"Neuer Dateiname (Endung {ext_hint} bleibt erhalten):",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        name_var = tk.StringVar(value=rec["name"])
        entry = tk.Entry(
            wrap,
            textvariable=name_var,
            width=38,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        )
        entry.pack(fill="x", pady=(0, 10), ipady=3)
        entry.select_range(0, tk.END)
        entry.focus_set()

        def apply_single():
            new_stem = name_var.get().strip()
            if not new_stem:
                messagebox.showwarning("Name fehlt", "Bitte einen Namen angeben.", parent=win)
                return
            win.destroy()
            new_filename = join_name_and_ext(new_stem, rec["ext"], rec["is_dir"])
            old_p = rec["path"]
            new_p = os.path.join(os.path.dirname(old_p), new_filename)
            if os.path.normcase(old_p) == os.path.normcase(new_p):
                if old_p != new_p:
                    self._apply_rename(iid, old_p, new_p)
                return
            if os.path.exists(new_p):
                dlg = ConflictDecisionDialog(self.root, new_filename, show_apply_all=False)
                if dlg.choice == "cancel" or dlg.choice is None:
                    return
                if dlg.choice == "rename_alt":
                    alt_p = make_unique_alt_path(new_p)
                    os.rename(new_p, alt_p)
                elif dlg.choice == "overwrite":
                    if os.path.isdir(new_p):
                        shutil.rmtree(new_p)
                    else:
                        os.remove(new_p)
            self._apply_rename(iid, old_p, new_p)

        entry.bind("<Return>", lambda _e: apply_single())
        entry.bind("<Escape>", lambda _e: win.destroy())

        btn_row = tk.Frame(wrap, bg=self.bg_card)
        btn_row.pack(fill="x")
        self._make_btn(
            btn_row,
            "Übernehmen",
            apply_single,
            bg=self.accent_primary,
            fg="#ffffff",
            active_bg=self.accent_primary_hover,
        ).pack(side="left", padx=(0, 8))
        self._make_btn(btn_row, "Abbrechen", win.destroy).pack(side="left")

    def batch_rename_dialog(self):
        sel = self._get_checked_or_selected_iids()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst Elemente für das Mehrfachumbenennen anhaken.")
            return

        win = tk.Toplevel(self.root)
        win.title("Mehrfachumbenennen (Serie)")
        win.configure(bg=self.bg_card)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        pad = {"padx": 12, "pady": 6}
        tk.Label(win, text="Neuer Dateiname (Basis):", bg=self.bg_card, fg=self.fg_text).grid(
            row=0, column=0, sticky="w", **pad
        )
        base_var = tk.StringVar()
        tk.Entry(win, textvariable=base_var, width=32, bg=self.bg_input).grid(row=0, column=1, **pad)

        tk.Label(win, text="Startnummer / Präfix:", bg=self.bg_card, fg=self.fg_text).grid(
            row=1, column=0, sticky="w", **pad
        )
        prefix_var = tk.StringVar()
        tk.Entry(win, textvariable=prefix_var, width=32, bg=self.bg_input).grid(row=1, column=1, **pad)

        tk.Label(win, text="Zusatz vor Endung:", bg=self.bg_card, fg=self.fg_text).grid(
            row=2, column=0, sticky="w", **pad
        )
        suffix_var = tk.StringVar()
        tk.Entry(win, textvariable=suffix_var, width=32, bg=self.bg_input).grid(row=2, column=1, **pad)

        auto_num_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            win,
            text="Nummer automatisch hochzählen (z. B. 02_..., 03_..., 04_...)",
            variable=auto_num_var,
            bg=self.bg_card,
            fg=self.fg_text,
            selectcolor=self.bg_input,
            font=("Segoe UI", 8),
        ).grid(row=3, column=0, columnspan=2, sticky="w", padx=12, pady=(2, 6))

        def apply_batch():
            raw_base = base_var.get().strip()
            raw_pre = prefix_var.get().strip()
            raw_suf = suffix_var.get().strip()
            count_up = bool(auto_num_var.get())
            win.destroy()

            m_num = re.match(r"^(\d+)(.*)$", raw_pre)
            start_num = int(m_num.group(1)) if m_num else None
            num_width = len(m_num.group(1)) if m_num else 0
            pre_sep = m_num.group(2) if m_num else ""

            batch_mode: str | None = None
            for idx, iid in enumerate(sel):
                rec = self.entries_by_iid.get(iid)
                if not rec:
                    continue

                stem = raw_base if raw_base else rec["name"]
                if count_up and start_num is not None:
                    cur_n = start_num + idx
                    pre_part = f"{str(cur_n).zfill(num_width)}{pre_sep}"
                else:
                    pre_part = raw_pre

                final_stem = f"{pre_part}{stem}{raw_suf}"
                new_filename = join_name_and_ext(final_stem, rec["ext"], rec["is_dir"])
                if not new_filename:
                    continue

                old_p = rec["path"]
                new_p = os.path.join(os.path.dirname(old_p), new_filename)
                if os.path.normcase(old_p) == os.path.normcase(new_p):
                    if old_p != new_p:
                        self._apply_rename(iid, old_p, new_p)
                    continue

                if os.path.exists(new_p):
                    if batch_mode is None:
                        dlg = ConflictDecisionDialog(self.root, new_filename, show_apply_all=True)
                        if dlg.choice == "cancel" or dlg.choice is None:
                            return
                        chosen = dlg.choice
                        if dlg.apply_all_var.get():
                            batch_mode = chosen
                    else:
                        chosen = batch_mode

                    if chosen == "rename_alt":
                        alt_p = make_unique_alt_path(new_p)
                        try:
                            os.rename(new_p, alt_p)
                        except Exception as exc:
                            messagebox.showerror("Fehler", f"Konnte '{new_p}' nicht in *_alt umbenennen:\n{exc}")
                            return
                    elif chosen == "overwrite":
                        try:
                            if os.path.isdir(new_p):
                                shutil.rmtree(new_p)
                            else:
                                os.remove(new_p)
                        except Exception as exc:
                            messagebox.showerror("Fehler", f"Konnte '{new_p}' nicht überschreiben:\n{exc}")
                            return

                self._apply_rename(iid, old_p, new_p)

        btn_f = tk.Frame(win, bg=self.bg_card)
        btn_f.grid(row=4, column=0, columnspan=2, pady=(6, 12))
        self._make_btn(
            btn_f,
            "Anwenden",
            apply_batch,
            bg=self.accent_primary,
            fg="#ffffff",
            active_bg=self.accent_primary_hover,
        ).pack(side="left", padx=(0, 8))
        self._make_btn(btn_f, "Abbrechen", win.destroy).pack(side="left")
    def _get_checked_or_selected_iids(self) -> tuple[str, ...]:
        checked = tuple(
            iid for iid in self.tree.get_children()
            if self.entries_by_iid.get(iid, {}).get("active_flag")
        )
        if checked:
            return checked
        return self.tree.selection()

    def _build_default_backup_zip_name(self, first_rec: dict) -> str:
        first_base = os.path.basename(os.path.normpath(first_rec["path"]))
        if first_rec["is_dir"]:
            stem_name = first_base
        else:
            stem_name = os.path.splitext(first_base)[0] or first_base
        ts_tag = datetime.now().strftime("%d%m%Y_%H%M")
        return f"{stem_name}_{ts_tag}.zip"

    def _run_backup_with_save_dialog(self, sel: tuple[str, ...]):
        first_rec = self.entries_by_iid.get(sel[0])
        if not first_rec:
            return
        suggested_name = self._build_default_backup_zip_name(first_rec)
        init_dir = self.explorer_dir_var.get().strip() or os.path.dirname(first_rec["path"])
        out_zip = filedialog.asksaveasfilename(
            title="Backup speichern unter",
            defaultextension=".zip",
            initialdir=init_dir if os.path.isdir(init_dir) else None,
            initialfile=suggested_name,
            filetypes=[("ZIP-Archiv", "*.zip"), ("Alle Dateien", "*.*")],
            parent=self.root,
        )
        if not out_zip:
            return
        if not out_zip.lower().endswith(".zip"):
            out_zip += ".zip"
        self._write_zip_from_iids(sel, out_zip)

    def _on_backup_checkbox_toggled(self):
        self.save_config(show_info=False)
        if not self.backup_files_var.get():
            return
        sel = self._get_checked_or_selected_iids()
        if sel:
            self._run_backup_with_save_dialog(sel)
            return

        # Falls nichts markiert/angehakt ist: aktuellen Explorer-Ordner als Backup vorschlagen
        cur_dir = self.explorer_dir_var.get().strip() or get_app_dir()
        if os.path.isdir(cur_dir):
            base_dir_name = os.path.basename(os.path.normpath(cur_dir)) or "Backup"
            ts_tag = datetime.now().strftime("%d%m%Y_%H%M")
            suggested_name = f"{base_dir_name}_{ts_tag}.zip"
            out_zip = filedialog.asksaveasfilename(
                title="Ordner-Backup speichern unter",
                defaultextension=".zip",
                initialdir=os.path.dirname(os.path.normpath(cur_dir)) or cur_dir,
                initialfile=suggested_name,
                filetypes=[("ZIP-Archiv", "*.zip"), ("Alle Dateien", "*.*")],
                parent=self.root,
            )
            if not out_zip:
                return
            if not out_zip.lower().endswith(".zip"):
                out_zip += ".zip"
            try:
                with self._admin_ctx(), zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    root_parent = os.path.dirname(os.path.normpath(cur_dir))
                    for r_dir, _dirs, files in os.walk(cur_dir):
                        for fn in files:
                            full_f = os.path.join(r_dir, fn)
                            if os.path.normcase(os.path.abspath(full_f)) == os.path.normcase(os.path.abspath(out_zip)):
                                continue
                            arc_n = os.path.relpath(full_f, root_parent)
                            zf.write(full_f, arcname=arc_n)
                if self.unblock_var.get():
                    unblock_file_zone_identifier(out_zip)
                self.append_log(f"[Backup] Ordner-Backup gespeichert unter: {out_zip}\n")
                messagebox.showinfo("Backup erstellt", f"Backup gespeichert unter:\n{out_zip}")
                self.refresh_explorer_list()
            except Exception as exc:
                messagebox.showerror("Backup-Fehler", f"Konnte Backup nicht erstellen:\n{exc}")

    def _write_zip_from_iids(self, sel: tuple[str, ...], out_zip: str):
        try:
            with self._admin_ctx(), pyzipfile.ZipFile(out_zip, "w", compression=pyzipfile.ZIP_DEFLATED) as zf:
                for iid in sel:
                    rec = self.entries_by_iid.get(iid)
                    if not rec or not os.path.exists(rec["path"]):
                        continue
                    p = rec["path"]
                    if os.path.isdir(p):
                        root_parent = os.path.dirname(p)
                        for r_dir, _dirs, files in os.walk(p):
                            for fn in files:
                                full_f = os.path.join(r_dir, fn)
                                arc_n = os.path.relpath(full_f, root_parent)
                                zf.write(full_f, arcname=arc_n)
                    else:
                        zf.write(p, arcname=os.path.basename(p))

            if self.unblock_var.get():
                unblock_file_zone_identifier(out_zip)

            self.append_log(f"[Backup] Archiv gespeichert unter: {out_zip}\n")
            messagebox.showinfo("Backup erstellt", f"Backup gespeichert unter:\n{out_zip}")
            self.refresh_explorer_list()
        except Exception as exc:
            messagebox.showerror("Backup-Fehler", f"Konnte Backup nicht erstellen:\n{exc}")

    def zip_selected_items(self):
        sel = self._get_checked_or_selected_iids()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst Ordner oder Dateien anhaken oder markieren.")
            return

        if self.backup_files_var.get():
            self._run_backup_with_save_dialog(sel)
            return

        zip_name = simpledialog.askstring(
            "ZIP-Paketname",
            "Wie soll das ZIP-Archiv heißen (ohne oder mit .zip)?",
            parent=self.root,
        )
        if not zip_name:
            return

        zip_name = zip_name.strip()
        if not zip_name.lower().endswith(".zip"):
            zip_name += ".zip"

        base_dir = self.explorer_dir_var.get().strip() or os.path.dirname(
            self.entries_by_iid[sel[0]]["path"]
        )
        out_zip = os.path.join(base_dir, zip_name)

        self._write_zip_from_iids(sel, out_zip)

    def choose_unzip_popup(self):
        """Entscheider für ZIP-Entpacken: 'Schnell hier' oder 'Verzeichnis'."""
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst eine ZIP-Datei markieren.")
            return

        menu = tk.Menu(self.root, tearoff=0, bg=self.bg_input, fg=self.fg_text)
        menu.add_command(label="Schnell hier", command=self.unzip_selected_items)
        menu.add_command(label="Verzeichnis", command=self.unzip_to_named_dir_dialog)
        try:
            x = self.root.winfo_pointerx()
            y = self.root.winfo_pointery()
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def release_locks_only(self):
        sel = self._get_checked_or_selected_iids()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst Ordner oder Dateien anhaken oder markieren.")
            return
        checked_count = 0
        killed_total = 0
        for iid in sel:
            rec = self.entries_by_iid.get(iid)
            if not rec or not os.path.exists(rec["path"]):
                continue
            p = rec["path"]
            with self._admin_ctx():
                killed_total += kill_locking_processes(p, log_cb=self.append_log)
            rec["active_flag"] = False
            checked_count += 1
            self._sync_tree_row(iid)
        if checked_count:
            self.append_log(
                f"[Sperre lösen] {checked_count} Element(e) geprüft, {killed_total} Prozess(e) beendet (Datei blieb erhalten).\n"
            )
            messagebox.showinfo(
                "Sperre gelöst",
                f"{checked_count} Element(e) geprüft, {killed_total} blockierende(r) Prozess(e) beendet.\n"
                "Die Datei selbst wurde nicht gelöscht.",
            )

    def open_selected_location(self):
        sel = self._get_checked_or_selected_iids()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst eine Datei oder einen Ordner anhaken oder markieren.")
            return
        opened_dirs: set[str] = set()
        for iid in sel:
            rec = self.entries_by_iid.get(iid)
            if not rec:
                continue
            p = os.path.normpath(rec["path"])
            if not os.path.exists(p):
                continue
            parent_dir = os.path.dirname(p) if os.path.isfile(p) else p
            if os.name == "nt":
                if os.path.isfile(p):
                    subprocess.Popen(["explorer", "/select,", p])
                elif parent_dir not in opened_dirs:
                    opened_dirs.add(parent_dir)
                    os.startfile(parent_dir)  # type: ignore[attr-defined]
            else:
                if parent_dir not in opened_dirs:
                    opened_dirs.add(parent_dir)
                    subprocess.Popen(["xdg-open", parent_dir])

    def _extract_single_zip(self, zip_path: str, dest_dir: str):
        if self.kill_locks_explorer_var.get():
            with self._admin_ctx():
                kill_locking_processes(zip_path, log_cb=self.append_log)
                kill_locking_processes(dest_dir, log_cb=self.append_log)
        if self.unblock_var.get():
            unblock_file_zone_identifier(zip_path)
        os.makedirs(dest_dir, exist_ok=True)
        with self._admin_ctx(), pyzipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(dest_dir)
        if self.unblock_var.get():
            for r_dir, _dirs, files in os.walk(dest_dir):
                for fn in files:
                    unblock_file_zone_identifier(os.path.join(r_dir, fn))

    def unzip_to_named_dir_dialog(self):
        sel = self.tree.selection()
        zip_recs = [
            self.entries_by_iid.get(iid)
            for iid in sel
            if self.entries_by_iid.get(iid)
            and not self.entries_by_iid[iid]["is_dir"]
            and self.entries_by_iid[iid]["path"].lower().endswith(".zip")
        ]
        if not zip_recs:
            messagebox.showinfo("Keine ZIP-Datei", "Bitte zuerst eine ZIP-Datei markieren.")
            return

        first_rec = zip_recs[0]
        assert first_rec is not None
        first_base = os.path.basename(first_rec["path"])
        suggested_name = os.path.splitext(first_base)[0] or first_base
        parent_dir = os.path.dirname(first_rec["path"])

        win = tk.Toplevel(self.root)
        win.title("Zielverzeichnis anlegen & entpacken")
        win.configure(bg=self.bg_card)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        wrap = tk.Frame(win, bg=self.bg_card, padx=16, pady=14)
        wrap.pack(fill="both", expand=True)

        tk.Label(
            wrap,
            text="Zielverzeichnis festlegen (wird bei 'Übernehmen' angelegt & entpackt):",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        dir_name_var = tk.StringVar(value=suggested_name)
        entry = tk.Entry(
            wrap,
            textvariable=dir_name_var,
            width=42,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        )
        entry.pack(fill="x", pady=(0, 12), ipady=3)
        entry.select_range(0, tk.END)
        entry.icursor(tk.END)
        entry.focus_set()

        def confirm_and_run():
            chosen_name = dir_name_var.get().strip()
            if not chosen_name:
                messagebox.showwarning("Name fehlt", "Bitte einen Verzeichnisnamen angeben.", parent=win)
                return
            win.destroy()
            done = 0
            for rec in zip_recs:
                assert rec is not None
                p = rec["path"]
                base_dir = os.path.dirname(p)
                target_subdir = os.path.join(base_dir, chosen_name)
                try:
                    self._extract_single_zip(p, target_subdir)
                    done += 1
                except Exception as exc:
                    messagebox.showerror("Entpackfehler", f"Fehler beim Entpacken von '{os.path.basename(p)}':\n{exc}")
            if done:
                self.append_log(f"[Entpacken] {done} ZIP-Archiv(e) in Unterordner '{chosen_name}' entpackt.\n")
                self.refresh_explorer_list()

        entry.bind("<Return>", lambda _e: confirm_and_run())
        entry.bind("<Escape>", lambda _e: win.destroy())

        btn_row = tk.Frame(wrap, bg=self.bg_card)
        btn_row.pack(fill="x")
        self._make_btn(
            btn_row,
            "Übernehmen",
            confirm_and_run,
            bg=self.accent_primary,
            fg="#ffffff",
            active_bg=self.accent_primary_hover,
        ).pack(side="left", padx=(0, 8))
        self._make_btn(btn_row, "Abbrechen", win.destroy).pack(side="left")

    def unzip_selected_items(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst eine ZIP-Datei markieren.")
            return

        done = 0
        for iid in sel:
            rec = self.entries_by_iid.get(iid)
            if not rec or rec["is_dir"]:
                continue
            p = rec["path"]
            if not p.lower().endswith(".zip"):
                continue

            dest_dir = os.path.dirname(p)
            try:
                self._extract_single_zip(p, dest_dir)
                done += 1
            except Exception as exc:
                messagebox.showerror("Entpackfehler", f"Fehler beim Entpacken von '{os.path.basename(p)}':\n{exc}")

        if done:
            messagebox.showinfo("Entpackt", f"{done} ZIP-Archiv(e) im selben Ordner entpackt.")
            self.refresh_explorer_list()

    def unblock_selected_items(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Nichts markiert", "Bitte zuerst Dateien markieren.")
            return

        count = 0
        for iid in sel:
            rec = self.entries_by_iid.get(iid)
            if not rec or rec["is_dir"]:
                continue
            with self._admin_ctx():
                if self.kill_locks_explorer_var.get():
                    kill_locking_processes(rec["path"], log_cb=self.append_log)
                ok, _msg = unblock_file_zone_identifier(rec["path"])
            if ok:
                count += 1

        for iid in sel:
            self._sync_tree_row(iid)
        messagebox.showinfo("Zulassen", f"Blockade-Attribut bei {count} Datei(en) geprüft/entfernt.")

    def _show_transient_search_banner(self, text: str, duration_ms: int = 3000):
        banner = getattr(self, "_search_hint_banner", None)
        if banner is not None and banner.winfo_exists():
            banner.destroy()
        banner = tk.Toplevel(self.root)
        banner.overrideredirect(True)
        banner.attributes("-topmost", True)
        banner.configure(bg="#1e293b", padx=2, pady=2)
        inner = tk.Frame(banner, bg="#fef3c7", padx=14, pady=9)
        inner.pack(fill="both", expand=True)
        tk.Label(
            inner,
            text=text,
            bg="#fef3c7",
            fg="#0f172a",
            font=("Segoe UI", 9, "bold"),
            justify="left",
        ).pack()
        banner.update_idletasks()
        px = self.root.winfo_rootx() + max(20, (self.root.winfo_width() - banner.winfo_reqwidth()) // 2)
        py = self.root.winfo_rooty() + 65
        banner.geometry(f"+{px}+{py}")
        self._search_hint_banner = banner
        self.root.after(duration_ms, lambda w=banner: w.destroy() if w.winfo_exists() else None)

    def _ensure_search_status_widgets(self):
        if hasattr(self, "_search_status_bar") and self._search_status_bar.winfo_exists():
            return
        parent = getattr(self, "_explorer_search_row", None)
        if parent is None:
            return
        bar = tk.Frame(parent, bg=self.bg_card)
        bar.pack(side="left", padx=(8, 0))
        self._search_progress = ttk.Progressbar(bar, mode="indeterminate", length=110)
        self._search_lbl = tk.Label(
            bar,
            text="",
            bg=self.bg_card,
            fg=self.fg_muted,
            font=("Segoe UI", 8, "bold"),
        )
        self._search_cancel_btn = tk.Button(
            bar,
            text="Stopp",
            command=self.cancel_search,
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#991b1b",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=7,
            pady=2,
            cursor="hand2",
            font=("Segoe UI", 8, "bold"),
        )
        self._search_status_bar = bar

    def cancel_search(self):
        self._search_cancel_requested = True
        if hasattr(self, "_search_lbl") and self._search_lbl.winfo_exists():
            self._search_lbl.configure(text="Breche Suche ab...")

    def _update_search_live_status(self, checked_count: int, matches_count: int):
        if hasattr(self, "_search_lbl") and self._search_lbl.winfo_exists():
            self._search_lbl.configure(text=f"{checked_count} geprüft | {matches_count} Treffer")

    def _finish_search_worker(self, query: str, matches: list[str], cancelled: bool):
        self._search_running = False
        if hasattr(self, "_search_progress") and self._search_progress.winfo_exists():
            try:
                self._search_progress.stop()
            except Exception:
                pass
            self._search_progress.pack_forget()
        if hasattr(self, "_search_cancel_btn") and self._search_cancel_btn.winfo_exists():
            self._search_cancel_btn.pack_forget()
        if hasattr(self, "_search_lbl") and self._search_lbl.winfo_exists():
            self._search_lbl.configure(text="")
            self._search_lbl.pack_forget()

        self.refresh_explorer_list(custom_paths=matches)
        if cancelled:
            self.append_log(f"[Suche] Abgebrochen ({len(matches)} Treffer bis Abbruch).\n")
        elif not matches:
            messagebox.showinfo("Treffer", f"Keine Treffer für '{query}'.")

    def run_search(self):
        if getattr(self, "_search_running", False):
            return

        query = self.search_query_var.get().strip()
        if not query:
            self.refresh_explorer_list()
            return

        raw_root = self.explorer_dir_var.get().strip().strip('"')
        root_dir = os.path.dirname(raw_root) if (raw_root and os.path.isfile(raw_root)) else raw_root
        if not root_dir or not os.path.isdir(root_dir):
            messagebox.showwarning("Ordner fehlt", f"Ordner existiert nicht:\n{raw_root}")
            return

        mode = self.search_mode_var.get()
        q_low = query.lower()

        if mode == "name":
            matches: list[str] = []
            for r_dir, dirs, files in os.walk(root_dir):
                for d in dirs:
                    if q_low in d.lower():
                        matches.append(os.path.join(r_dir, d))
                for f in files:
                    if q_low in f.lower():
                        matches.append(os.path.join(r_dir, f))
            self.refresh_explorer_list(custom_paths=matches)
            if not matches:
                messagebox.showinfo("Treffer", f"Keine Treffer für '{query}'.")
            return

        # Inhaltssuche im Hintergrund-Thread mit Live-Zähler, laufendem Balken, Abbruch und 3s-Hinweis
        self._ensure_search_status_widgets()
        self._search_running = True
        self._search_cancel_requested = False

        self._show_transient_search_banner(
            "Dateiinhaltssuche läuft im Hintergrund: UI bleibt bedienbar, bei großen Ordnern/Laufwerken dauert es etwas.",
            duration_ms=3000,
        )

        if hasattr(self, "_search_progress"):
            self._search_progress.pack(side="left", padx=(0, 6))
            self._search_progress.start(14)
        if hasattr(self, "_search_lbl"):
            self._search_lbl.configure(text="0 geprüft | 0 Treffer")
            self._search_lbl.pack(side="left", padx=(0, 6))
        if hasattr(self, "_search_cancel_btn"):
            self._search_cancel_btn.pack(side="left")

        import xml.etree.ElementTree as ET

        def _worker():
            found: list[str] = []
            checked = 0
            cancelled = False
            try:
                for r_dir, _dirs, files in os.walk(root_dir):
                    if self._search_cancel_requested:
                        cancelled = True
                        break
                    for f in files:
                        if self._search_cancel_requested:
                            cancelled = True
                            break
                        fp = os.path.join(r_dir, f)
                        ext_l = os.path.splitext(f)[1].lower()
                        checked += 1
                        try:
                            if os.path.getsize(fp) > 25 * 1024 * 1024:
                                if checked % 25 == 0:
                                    c_snap, m_snap = checked, len(found)
                                    self.root.after(0, self._update_search_live_status, c_snap, m_snap)
                                continue
                            matched = False
                            if ext_l in (".docx", ".xlsx", ".xlsm"):
                                with pyzipfile.ZipFile(fp, "r") as zf:
                                    xml_targets = (
                                        [n for n in zf.namelist() if n.startswith("word/") and n.endswith(".xml")]
                                        if ext_l == ".docx"
                                        else [n for n in zf.namelist() if n.startswith("xl/") and n.endswith(".xml")]
                                    )
                                    for xname in xml_targets:
                                        try:
                                            raw_xml = zf.read(xname).decode("utf-8", errors="ignore")
                                            root_el = ET.fromstring(raw_xml)
                                            raw_joined = "".join(t for t in root_el.itertext() if t)
                                            norm_joined = " ".join(raw_joined.split())
                                            if q_low in raw_joined.lower() or q_low in norm_joined.lower():
                                                matched = True
                                                break
                                        except Exception:
                                            continue
                            else:
                                with open(fp, "r", encoding="utf-8", errors="ignore") as fh:
                                    txt = fh.read()
                                if q_low in txt.lower():
                                    matched = True
                            if matched:
                                found.append(fp)
                        except Exception:
                            pass

                        if checked % 20 == 0:
                            c_snap, m_snap = checked, len(found)
                            self.root.after(0, self._update_search_live_status, c_snap, m_snap)
            finally:
                self.root.after(0, self._finish_search_worker, query, found, cancelled)

        threading.Thread(target=_worker, daemon=True).start()

    def reset_search(self):
        self.search_query_var.set("")
        self.refresh_explorer_list()


    # ------------------------------------------------------------------
    # Tab 3: Hardcore-Löschen
    # ------------------------------------------------------------------
    def _build_nuke_tab(self, parent: tk.Frame):
        path_bar = tk.Frame(
            parent,
            bg=self.bg_card,
            highlightbackground=self.border_subtle,
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        path_bar.pack(fill="x", pady=(0, 6))

        tk.Label(
            path_bar,
            text="Lösch-Ordner:",
            bg=self.bg_card,
            fg=self.fg_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 6))

        nuke_entry = tk.Entry(
            path_bar,
            textvariable=self.nuke_dir_var,
            bg=self.bg_input,
            fg=self.fg_text,
            relief="solid",
            bd=1,
            font=("Segoe UI", 9),
        )
        nuke_entry.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
        nuke_entry.bind("<Return>", lambda _e: self.set_nuke_path())

        self._make_btn(path_bar, "Ordner...", self.browse_nuke_dir).pack(side="left", padx=(0, 6))
        self._make_btn(
            path_bar,
            "Pfad festlegen",
            self.set_nuke_path,
            bg="#dc2626",
            fg="#ffffff",
            active_bg="#b91c1c",
        ).pack(side="left")

        ctrl = tk.Frame(parent, bg="#dc2626", padx=10, pady=9)
        ctrl.pack(fill="x", pady=(0, 6))

        self.nuke_select_all_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            ctrl,
            text="Alle markieren",
            variable=self.nuke_select_all_var,
            command=self.toggle_select_all_nuke,
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#dc2626",
            activeforeground="#ffffff",
            selectcolor="#991b1b",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 14))

        self.nuke_kill_locks_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            ctrl,
            text="Blockierende Programme\nvorher beenden",
            variable=self.nuke_kill_locks_var,
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#dc2626",
            activeforeground="#ffffff",
            selectcolor="#991b1b",
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 12))

        tk.Button(
            ctrl,
            text="Aktualisieren",
            command=self.refresh_nuke_list,
            bg="#f8fafc",
            fg="#0f172a",
            activebackground="#e2e8f0",
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 6))

        self.btn_hardcore_delete = tk.Button(
            ctrl,
            text="Hardcore-löschen",
            command=self.execute_nuke_delete,
            bg="#ffffff",
            fg="#b91c1c",
            activebackground="#fee2e2",
            activeforeground="#991b1b",
            relief="raised",
            bd=2,
            padx=12,
            pady=5,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
        )
        self.btn_hardcore_delete.pack(side="right")

        if self._broom_fun_img is not None:
            btn_clean_temp = tk.Button(
                ctrl,
                image=self._broom_fun_img,
                command=self.clean_temp_dirs_no_prompt,
                width=34,
                height=34,
                bg="#dc2626",
                activebackground="#b91c1c",
                relief="raised",
                bd=2,
                highlightthickness=0,
                cursor="hand2",
            )
        else:
            btn_clean_temp = tk.Button(
                ctrl,
                text="🧹",
                command=self.clean_temp_dirs_no_prompt,
                width=3,
                height=1,
                bg="#fef08a",
                fg="#0f172a",
                activebackground="#fde047",
                relief="raised",
                bd=2,
                cursor="hand2",
                font=("Segoe UI", 11, "bold"),
            )
        btn_clean_temp.pack(side="right", padx=(0, 6))
        HoverInfoTooltip(btn_clean_temp, "Temp-Verzeichnisse ohne Rückfrage leeren.")

        if self._trash_fun_img is not None:
            btn_empty_bin = tk.Button(
                ctrl,
                image=self._trash_fun_img,
                command=self.empty_recycle_bin_no_prompt,
                width=34,
                height=34,
                bg="#dc2626",
                activebackground="#b91c1c",
                relief="raised",
                bd=2,
                highlightthickness=0,
                cursor="hand2",
            )
        else:
            btn_empty_bin = tk.Button(
                ctrl,
                text="🗑",
                command=self.empty_recycle_bin_no_prompt,
                width=3,
                height=1,
                bg="#f8fafc",
                fg="#0f172a",
                activebackground="#e2e8f0",
                relief="raised",
                bd=2,
                cursor="hand2",
                font=("Segoe UI", 11, "bold"),
            )
        btn_empty_bin.pack(side="right", padx=(0, 6))
        HoverInfoTooltip(btn_empty_bin, "Schatzi, bring den Müll raus! (leert Papierkorb ohne Rückfrage)")

        self.delete_progress = ModernProgressRow(
            parent,
            stop_command=self.cancel_nuke_delete,
            active_color="#dc2626",
            done_color="#dc2626",
            idle_text="Löschstatus: Bereit",
            bg=self.bg_card,
        )
        self.delete_progress.pack(fill="x", pady=(0, 6))

        list_wrap = tk.Frame(
            parent,
            bg=self.bg_card,
            highlightbackground=self.border_subtle,
            highlightthickness=1,
            padx=10,
            pady=8,
        )
        list_wrap.pack(fill="both", expand=True)

        cols = ("mark", "ampel", "name", "type", "path")
        self.nuke_tree = ttk.Treeview(list_wrap, columns=cols, show="headings", selectmode="extended")
        self.nuke_tree.tag_configure("ampel_rot", foreground="#b91c1c")
        self.nuke_tree.tag_configure("ampel_gelb", foreground="#b45309")
        self.nuke_tree.tag_configure("ampel_halb", foreground="#0369a1")
        self.nuke_tree.tag_configure("ampel_gruen", foreground="#15803d")
        self.nuke_tree.heading("mark", text="Auswahl")
        self.nuke_tree.heading("ampel", text="🚦")
        self.nuke_tree.heading("name", text="Name")
        self.nuke_tree.heading("type", text="Typ")
        self.nuke_tree.heading("path", text="Pfad")
        self.nuke_tree.column("mark", width=78, anchor="center")
        self.nuke_tree.column("ampel", width=54, anchor="center")
        self.nuke_tree.column("name", width=260, anchor="w")
        self.nuke_tree.column("type", width=80, anchor="center")
        self.nuke_tree.column("path", width=520, anchor="w")

        y_sc = ttk.Scrollbar(list_wrap, orient="vertical", command=self.nuke_tree.yview)
        self.nuke_tree.configure(yscrollcommand=y_sc.set)
        self.nuke_tree.pack(side="left", fill="both", expand=True)
        y_sc.pack(side="right", fill="y")

        self.nuke_items: dict[str, dict] = {}
        self.nuke_tree.bind("<Button-1>", self._on_nuke_single_click, add="+")
        self.nuke_tree.bind("<Double-1>", self._on_nuke_double_click)


    def browse_nuke_dir(self):
        path = filedialog.askdirectory(
            title="Lösch-Ordner festlegen",
            initialdir=self.nuke_dir_var.get() or None,
        )
        if path:
            self.nuke_dir_var.set(os.path.normpath(path))
            self.set_nuke_path()

    def set_nuke_path(self):
        folder = self.nuke_dir_var.get().strip().strip('"') or get_app_dir()
        self.nuke_dir_var.set(os.path.normpath(folder))
        self.save_config(show_info=False)
        self.refresh_nuke_list()

    def refresh_nuke_list(self):
        if not hasattr(self, "nuke_tree"):
            return
        self.nuke_select_all_var.set(False)
        for row in self.nuke_tree.get_children():
            self.nuke_tree.delete(row)
        self.nuke_items.clear()

        folder = self.nuke_dir_var.get().strip().strip('"') or get_app_dir()
        if not os.path.isdir(folder):
            return
        try:
            names = sorted(os.listdir(folder), key=lambda s: s.lower())
        except Exception:
            return

        for idx, name in enumerate(names):
            full_p = os.path.join(folder, name)
            iid = f"nuke_{idx}"
            is_d = os.path.isdir(full_p)
            ak, asym = compute_ampel_status(full_p, is_d)
            rec = {
                "checked": False,
                "ampel": asym,
                "name": name,
                "type": "Ordner" if is_d else "Datei",
                "path": full_p,
            }
            self.nuke_items[iid] = rec
            self.nuke_tree.insert("", "end", iid=iid, tags=(f"ampel_{ak}",), values=("☐", rec["ampel"], rec["name"], rec["type"], rec["path"]))

    def toggle_select_all_nuke(self):
        state = bool(self.nuke_select_all_var.get())
        for iid, rec in self.nuke_items.items():
            rec["checked"] = state
            if self.nuke_tree.exists(iid):
                self.nuke_tree.item(
                    iid,
                    values=("☑" if state else "☐", rec["ampel"], rec["name"], rec["type"], rec["path"]),
                )

    def _on_nuke_single_click(self, event):
        if self.nuke_tree.identify("region", event.x, event.y) != "cell":
            return
        if self.nuke_tree.identify_column(event.x) == "#1":
            iid = self.nuke_tree.identify_row(event.y)
            if iid and iid in self.nuke_items:
                rec = self.nuke_items[iid]
                rec["checked"] = not rec["checked"]
                self.nuke_tree.item(
                    iid,
                    values=("☑" if rec["checked"] else "☐", rec["ampel"], rec["name"], rec["type"], rec["path"]),
                )

    def _on_nuke_double_click(self, event):
        iid = self.nuke_tree.identify_row(event.y)
        if iid and iid in self.nuke_items:
            rec = self.nuke_items[iid]
            rec["checked"] = not rec["checked"]
            self.nuke_tree.item(
                iid,
                values=("☑" if rec["checked"] else "☐", rec["ampel"], rec["name"], rec["type"], rec["path"]),
            )

    def cancel_nuke_delete(self):
        self._nuke_cancel_requested = True
        self.delete_progress.set_status("Abbruch wird ausgeführt...")
        self.append_log("[Hardcore-Löschen] Not-Abbruch über Stopschild angefordert.\n")

    def empty_recycle_bin_no_prompt(self):
        """Leert den Windows-Papierkorb sofort ohne jegliche Rückfrage."""
        if os.name == "nt":
            try:
                # SHEmptyRecycleBinW(hwnd, pszRootPath, dwFlags)
                # SHERB_NOCONFIRMATION = 0x1, SHERB_NOPROGRESSUI = 0x2, SHERB_NOSOUND = 0x4
                with self._admin_ctx():
                    ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x1 | 0x2 | 0x4)
                self.append_log("[Papierkorb] Ohne Rückfrage geleert.\n")
                self.delete_progress.finish("Färdsch!", hold_ms=3000)
            except Exception as exc:
                self.append_log(f"[Papierkorb] Hinweis beim Leeren: {exc}\n")
        self.refresh_nuke_list()
        self.refresh_explorer_list()

    def clean_temp_dirs_no_prompt(self):
        """Befreit Temp-Verzeichnisse sofort von nicht mehr benötigten Dateien ohne Rückfrage."""
        import tempfile

        candidates = [
            tempfile.gettempdir(),
            os.environ.get("TEMP", ""),
            os.environ.get("TMP", ""),
        ]
        if os.name == "nt" and os.environ.get("SystemRoot"):
            candidates.append(os.path.join(os.environ["SystemRoot"], "Temp"))

        seen: set[str] = set()
        removed_count = 0
        with self._admin_ctx():
            for raw_d in candidates:
                if not raw_d:
                    continue
                nd = os.path.normcase(os.path.abspath(raw_d))
                if nd in seen or not os.path.isdir(nd):
                    continue
                seen.add(nd)
                try:
                    for entry in os.listdir(nd):
                        fp = os.path.join(nd, entry)
                        try:
                            if os.path.isdir(fp) and not os.path.islink(fp):
                                shutil.rmtree(fp, ignore_errors=True)
                                removed_count += 1
                            else:
                                os.remove(fp)
                                removed_count += 1
                        except Exception:
                            pass
                except Exception:
                    pass

        self.append_log(f"[Temp-Putz] {removed_count} Temp-Eintrag/-Einträge ohne Rückfrage entfernt.\n")
        self.delete_progress.finish("Färdsch!", hold_ms=3000)
        self.refresh_nuke_list()
        self.refresh_explorer_list()

    def execute_nuke_delete(self):
        if getattr(self, "_nuke_worker_running", False):
            return
        targets = [rec["path"] for rec in self.nuke_items.values() if rec["checked"]]
        if not targets:
            return

        self._nuke_cancel_requested = False
        self._nuke_worker_running = True
        self.btn_hardcore_delete.configure(state="disabled")
        total = len(targets)
        kill_locks = bool(self.nuke_kill_locks_var.get())
        self.delete_progress.start(f"Lösche 0 / {total}...", determinate=True)

        def _nuke_worker():
            aborted = False
            with self._admin_ctx():
                for idx, p in enumerate(targets, start=1):
                    if self._nuke_cancel_requested:
                        aborted = True
                        break
                    self.root.after(
                        0,
                        self.delete_progress.set_progress,
                        (idx - 1) / total,
                        f"Lösche {idx} / {total}: {os.path.basename(p)}",
                    )
                    ok, info = hardcore_delete_path(
                        p,
                        kill_locks=kill_locks,
                        log_cb=lambda msg: self.root.after(0, self.append_log, msg),
                    )
                    status = "OK" if ok else "FEHLER"
                    self.root.after(0, self.append_log, f"[Hardcore-Löschen {status}] {p} -> {info}\n")
                    self.root.after(
                        0,
                        self.delete_progress.set_progress,
                        idx / total,
                        f"Gelöscht {idx} / {total}",
                    )
            self.root.after(0, self._on_nuke_finished, aborted, total)

        threading.Thread(target=_nuke_worker, daemon=True).start()

    def _on_nuke_finished(self, aborted: bool, total: int):
        self._nuke_worker_running = False
        self.btn_hardcore_delete.configure(state="normal")
        if aborted:
            self.delete_progress.reset()
        else:
            self.delete_progress.finish(f"Löschvorgang fertig ({total})", hold_ms=3000)
        self.refresh_nuke_list()
        self.refresh_explorer_list()

    def _admin_ctx(self) -> AdminImpersonationContext:
        return AdminImpersonationContext(
            bool(self.admin_enabled_var.get()),
            self.admin_user_var.get(),
            self.admin_pass_var.get(),
        )

    def _has_admin_creds(self) -> bool:
        return bool(
            self.admin_enabled_var.get()
            and self.admin_user_var.get().strip()
            and self.admin_pass_var.get()
        )

    def _toggle_admin_fields(self):
        enabled = bool(self.admin_enabled_var.get())
        state = "normal" if enabled else "disabled"
        for w in (self.entry_admin_user, self.entry_admin_pass, self.btn_eye_pass, self.btn_apply_admin):
            w.configure(state=state)
        if not enabled:
            self._clear_admin_credentials(keep_checkbox=False)
        else:
            self.lbl_admin_status.configure(text="Aktiv für Sitzung – wird beim Beenden gelöscht")

    def _toggle_password_visibility(self):
        if not self.admin_enabled_var.get():
            return
        currently_hidden = self.entry_admin_pass.cget("show") == "*"
        self.entry_admin_pass.configure(show="" if currently_hidden else "*")
        self.btn_eye_pass.configure(text="🙈" if currently_hidden else "👁")

    def _clear_admin_credentials(self, keep_checkbox: bool = True):
        # Überschreibt Strings im Speicher und leert Variablen vollständig
        try:
            u = self.admin_user_var.get()
            p = self.admin_pass_var.get()
            if u:
                self.admin_user_var.set(" " * len(u))
            if p:
                self.admin_pass_var.set(" " * len(p))
        except Exception:
            pass
        if os.name == "nt" and getattr(self, "_added_cmdkey_servers", None):
            for srv in list(self._added_cmdkey_servers):
                subprocess.run(
                    ["cmdkey", f"/delete:{srv}"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            self._added_cmdkey_servers.clear()
        self.admin_elevated_session = False
        self.admin_user_var.set("")
        self.admin_pass_var.set("")
        self.entry_admin_pass.configure(show="*")
        self.btn_eye_pass.configure(text="👁")
        if not keep_checkbox:
            self.admin_enabled_var.set(False)
            self.lbl_admin_status.configure(text="Deaktiviert")

    def apply_admin_elevation(self):
        if not self.admin_enabled_var.get():
            return
        user = self.admin_user_var.get().strip()
        pwd = self.admin_pass_var.get()
        if not user:
            messagebox.showwarning("Benutzer fehlt", "Bitte einen Admin-Benutzernamen eintragen.")
            return

        # Bei Netzwerkpfaden (UNC \server\share) ggf. Sitzungs-Credentials hinterlegen
        if os.name == "nt" and pwd:
            for candidate_path in (self.source_var.get().strip(), self.target_var.get().strip(), self.explorer_dir_var.get().strip()):
                if candidate_path.startswith("\\"):
                    parts = candidate_path.lstrip("\\").split("\\")
                    if parts and parts[0]:
                        server = parts[0]
                        self._added_cmdkey_servers.add(server)
                        subprocess.run(
                            ["cmdkey", f"/add:{server}", f"/user:{user}", f"/pass:{pwd}"],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NO_WINDOW,
                        )

        with self._admin_ctx() as ctx:
            logon_ok = ctx._impersonated

        self.admin_elevated_session = True
        if logon_ok or os.name != "nt":
            self.lbl_admin_status.configure(
                text=f"Admin aktiv ({user}) – gilt lokal & im Netz bis Beenden"
            )
            self.append_log(
                f"[Admin] Konto '{user}' bestätigt und für lokale sowie Netzwerk-Operationen aktiviert "
                "(wird beim Beenden entfernt).\n"
            )
        else:
            self.lbl_admin_status.configure(
                text=f"Admin hinterlegt ({user}) – wird beim Beenden gelöscht"
            )
            self.append_log(
                f"[Admin] Zugangsdaten für '{user}' hinterlegt (bei Datei- und Prozessaufrufen aktiv, "
                "wird beim Beenden entfernt).\n"
            )

    def _is_windows_admin(self) -> bool:
        if os.name != "nt":
            return True
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    def toggle_all_header_checkboxes(self):
        state = bool(self.select_all_header_var.get())
        # 1. DateiDings: alle Einträge anhaken / abhaken
        if hasattr(self, "entries_by_iid"):
            for iid, rec in self.entries_by_iid.items():
                rec["active_flag"] = state
                self._sync_tree_row(iid)
        # 2. Hardcore-LöschDings: alle Einträge anhaken / abhaken
        if hasattr(self, "nuke_select_all_var"):
            self.nuke_select_all_var.set(state)
            if hasattr(self, "toggle_select_all_nuke"):
                self.toggle_select_all_nuke()
        # 3. KopierDings: Unterordner (/E) synchronisieren
        if hasattr(self, "opt_e_var"):
            self.opt_e_var.set(state)
            self._sync_option_rules()

    def _on_close_app(self):
        # Beim Beenden Zugangsdaten sicher aus dem Speicher entfernen (und niemals in Registry schreiben)
        self._clear_admin_credentials(keep_checkbox=False)
        try:
            self.save_config(show_info=False)
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = RobocopyWorkbench(root)
    root.mainloop()
