#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KOT - bezczelny tachograf dla ludzi przy komputerze.
Windows i Linux. Wymaga tylko Pythona z Tkinterem (Pillow opcjonalnie, do JPG).

Okno hasła na ekranie przerwy: Ctrl+Shift+K albo dwuklik w dowolnym miejscu.
W trakcie pracy: podwójne kliknięcie licznika w prawym dolnym rogu.
"""

import ctypes
import ctypes.util
import hashlib
import json
import math
import os
import random
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import time
import tkinter as tk
import wave
from pathlib import Path
from tkinter import messagebox

try:
    from PIL import Image, ImageTk  # opcjonalnie
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

APP_NAME = "KOT"
IS_WINDOWS = sys.platform.startswith("win")
SINGLE_INSTANCE_PORT = 47913
SKROT = ("<Control-Shift-K>", "<Control-Shift-k>")
SKROT_OPIS = "Ctrl+Shift+K"
BEZCZYNNOSC_S = 60  # tyle sekund bez myszy i klawiatury = nie pracujesz, zegar stoi

# ---------------------------------------------------------------- cytaty

CYTATY_PRZERWA = [
    "Wstań od ekranu, zanim zrośniesz się z krzesłem.",
    "Twój kręgosłup złożył na ciebie skargę. Kot ją przyjął.",
    "Przerwa. Z kotem się nie dyskutuje, kot zawsze wygrywa.",
    "Idź się napij wody, wielbłądzie.",
    "Od gapienia się kod sam się nie naprawi. Oczy za to tak.",
    "Nawet procesor ma chłodzenie. Ty masz kota.",
    "Świat się nie zawali przez kwadrans. Ty możesz, jak nie odpoczniesz.",
    "Laptop jest teraz mój. Idź pogłaskać prawdziwego kota.",
    "Rusz dupę. Dosłownie. Ona też potrzebuje krążenia.",
    "Jeszcze jedna linijka? Nie. Kot powiedział nie.",
    "Przerwa to nie lenistwo. Lenistwo to ja. Ty idź się przejść.",
    "Kto siedzi bez przerwy, ten w końcu siedzi u ortopedy.",
    "Popatrz w dal. Nie, ekran to nie jest dal.",
    "Nikt nie da ci medalu za zgarbione plecy.",
    "Kot nie pracuje i jakoś żyje lepiej od ciebie. Wyciągnij wnioski.",
]

CYTATY_PRACOHOLIZM = [
    "Odblokowane. Gratulacje, praca znowu wygrała z życiem.",
    "Pracoholizm to jedyny nałóg, za który dają premię zamiast odwyku.",
    "Kot zapamięta to haniebne hasło.",
    "Pracuj dalej. Twoje nadnercza właśnie piszą wypowiedzenie.",
    "Firma zastąpi cię w tydzień. Kot by cię nigdy nie zastąpił.",
    "Na nagrobku nikt nie pisze: zawsze odpisywał(a) na maile.",
    "Wypalenie nie przychodzi nagle. Przychodzi przez takie hasła jak to.",
    "Kot jest wściekły. I kot ma rację.",
    "Jeszcze godzinka, mówili. Potem zawał, mówili lekarze.",
    "Praca bez odpoczynku to kredyt na zdrowiu u lichwiarza.",
    "Wygrana bitwa, przegrana wojna. Kot wróci. Kot zawsze wraca.",
    "Twój szef dziękuje. Twoje plecy nie.",
]

CYTATY_DEZAKTYWACJA = [
    "Wyłączasz mnie? Dobra. Ale wiem, gdzie mieszkam. W twoim autostarcie.",
    "Kot idzie spać. Twój kręgosłup właśnie stracił jedynego obrońcę.",
    "Zostajesz sam na sam z pracoholizmem. Powodzenia, będzie bolało.",
    "Myślisz, że to koniec? Jeden restart i kot wraca. Wkurzony.",
    "Zapamiętam to. Koty pamiętają wszystko i nie wybaczają niczego.",
    "Idź, pracuj. Tylko nie przychodź potem płakać z bolącymi plecami.",
    "Dezaktywacja przyjęta. Pogarda również.",
    "Śpię. Ale jednym okiem. Tym wrednym.",
    "Wyłączyć kota to jak wyłączyć czujnik dymu, bo piszczy. Gratuluję logiki.",
]

TYTUL_PRZERWY = "PRZERWA {min} MINUT!!! KOT PRZEJMUJE LAPTOPA!!!"
TYTUL_HASLO = "KOT JEST WŚCIEKŁY!!!"
TYTUL_DEZAKTYWACJA = "WYŁĄCZASZ KOTA?!"

# kroje: Bangers do krzyczenia, Rubik do reszty (oba w zasoby/czcionki, licencja OFL);
# wybierz_czcionki() podmienia je na zastępcze, jeśli system ich nie załaduje
CZ_TYTUL = "Bangers"
CZ_TEKST = "Rubik"

# ---------------------------------------------------------------- ścieżki


def katalog_konfiguracji() -> Path:
    if IS_WINDOWS:
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        d = base / APP_NAME
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        d = base / "kot"
    d.mkdir(parents=True, exist_ok=True)
    (d / "obrazki").mkdir(exist_ok=True)
    (d / "dzwieki").mkdir(exist_ok=True)
    (d / "obrazki_wsciekly").mkdir(exist_ok=True)
    return d


CFG_DIR = katalog_konfiguracji()
CFG_FILE = CFG_DIR / "ustawienia.json"
IMG_DIR = CFG_DIR / "obrazki"                 # pełny ekran przerwy
IMG_WSC_DIR = CFG_DIR / "obrazki_wsciekly"    # pokazuje się z wściekłym kotem po haśle przerwy
SND_DIR = CFG_DIR / "dzwieki"


def zasoby_wbudowane() -> Path:
    """Folder z plikami dołączonymi do programu (także w wersji .exe z PyInstallera)."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


# ---------------------------------------------------------------- hasła i ustawienia


def hashuj(haslo: str, sol: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", haslo.encode("utf-8"), bytes.fromhex(sol), 120_000).hex()


def wczytaj_ustawienia():
    if not CFG_FILE.exists():
        return None
    try:
        return json.loads(CFG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None


def zapisz_ustawienia(cfg: dict):
    CFG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------------------------------------------------------- autostart


def w_paczce_msix() -> bool:
    """Czy KOT działa jako paczka MSIX z Microsoft Store (wtedy autostartem rządzi Windows)."""
    if not IS_WINDOWS:
        return False
    try:
        dlugosc = ctypes.c_uint32(0)
        # 15700 = APPMODEL_ERROR_NO_PACKAGE; każdy inny wynik znaczy, że proces ma tożsamość paczki
        return ctypes.windll.kernel32.GetCurrentPackageFullName(ctypes.byref(dlugosc), None) != 15700
    except (AttributeError, OSError):
        return False


def polecenie_startowe() -> list:
    if getattr(sys, "frozen", False):
        return [sys.executable]
    exe = sys.executable
    if IS_WINDOWS:
        pythonw = Path(exe).with_name("pythonw.exe")
        if pythonw.exists():
            exe = str(pythonw)
    return [exe, str(Path(__file__).resolve())]


def ustaw_autostart(wlacz: bool):
    if w_paczce_msix():
        return  # w paczce autostart to zadanie startowe z manifestu, użytkownik włącza je w Ustawieniach Windows
    cmd = polecenie_startowe()
    if IS_WINDOWS:
        import winreg
        klucz = r"Software\Microsoft\Windows\CurrentVersion\Run"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, klucz, 0, winreg.KEY_SET_VALUE) as k:
            if wlacz:
                winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, " ".join(f'"{c}"' for c in cmd))
            else:
                try:
                    winreg.DeleteValue(k, APP_NAME)
                except FileNotFoundError:
                    pass
    else:
        d = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "autostart"
        plik = d / "kot.desktop"
        if wlacz:
            d.mkdir(parents=True, exist_ok=True)
            exec_line = " ".join(f'"{c}"' for c in cmd)
            plik.write_text(
                "[Desktop Entry]\nType=Application\nName=KOT\n"
                "Comment=Bezczelny tachograf przerw\n"
                f"Exec={exec_line}\nX-GNOME-Autostart-enabled=true\nTerminal=false\n",
                encoding="utf-8",
            )
        elif plik.exists():
            plik.unlink()


# ---------------------------------------------------------------- dźwięki

SR = 22050

SAMOGLOSKI = {  # formanty (Hz) - prosta synteza "miau"
    "i": (300, 2300, 3000),
    "a": (750, 1200, 2500),
    "u": (350, 800, 2300),
    "e": (500, 1800, 2500),
}


def _interp(punkty, t):
    """Liniowa interpolacja po liście (czas, wartość)."""
    if t <= punkty[0][0]:
        return punkty[0][1]
    for (t0, v0), (t1, v1) in zip(punkty, punkty[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return punkty[-1][1]


def _formanty(t, sciezka):
    for (t0, s0), (t1, s1) in zip(sciezka, sciezka[1:]):
        if t <= t1:
            w = (t - t0) / (t1 - t0) if t1 > t0 else 0
            a, b = SAMOGLOSKI[s0], SAMOGLOSKI[s1]
            return [x + (y - x) * w for x, y in zip(a, b)]
    return list(SAMOGLOSKI[sciezka[-1][1]])


def synteza_miau(czas, f0_kontur, samogloski, glosnosc=1.0, chrypka=0.0):
    """Harmoniczna synteza miauczenia z obwiednią formantów."""
    n = int(czas * SR)
    out = [0.0] * n
    fazy = [0.0] * 40
    for i in range(n):
        t = i / czas / SR
        f0 = _interp(f0_kontur, t) * (1 + 0.012 * math.sin(2 * math.pi * 5.5 * i / SR))
        F = _formanty(t, samogloski)
        env = min(1.0, t / 0.08) * min(1.0, (1 - t) / 0.15)
        s = 0.0
        for k in range(1, 40):
            f = k * f0
            if f > 5000:
                break
            fazy[k] += 2 * math.pi * f / SR
            amp = sum(math.exp(-((f - Fi) / (90 + 0.08 * Fi)) ** 2) for Fi in F) + 0.04
            s += amp / (k ** 0.6) * math.sin(fazy[k])
        if chrypka:
            s *= 1 + chrypka * (random.random() - 0.5)
        out[i] = s * env * glosnosc
    return out


def synteza_syk(czas, glosnosc=1.0):
    n = int(czas * SR)
    out, poprz = [], 0.0
    for i in range(n):
        t = i / n
        x = random.uniform(-1, 1)
        hp = x - poprz  # filtr górnoprzepustowy: syk
        poprz = x
        out.append(hp * min(1, t / 0.05) * min(1, (1 - t) / 0.2) * glosnosc)
    return out


def cisza(czas):
    return [0.0] * int(czas * SR)


def zapisz_wav(sciezka: Path, probki):
    szczyt = max(1e-9, max(abs(x) for x in probki))
    with wave.open(str(sciezka), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(32767 * 0.92 * x / szczyt)) for x in probki))


def przygotuj_dzwieki():
    """Tworzy domyślne dźwięki, jeśli użytkownik nie wrzucił własnych."""
    random.seed(7)
    if not (SND_DIR / "miau.wav").exists():
        # niskie, "męskie" miau: m-i-a-u
        m = synteza_miau(1.3, [(0, 130), (0.3, 210), (0.6, 190), (1, 110)],
                         [(0, "i"), (0.35, "a"), (0.75, "u"), (1, "u")], chrypka=0.25)
        zapisz_wav(SND_DIR / "miau.wav", m)
    if not (SND_DIR / "koniec_przerwy.wav").exists():
        seria = []
        for j, f in enumerate([220, 260, 310, 370]):
            seria += synteza_miau(0.55, [(0, f), (0.4, f * 1.5), (1, f * 0.9)],
                                  [(0, "i"), (0.4, "a"), (1, "u")])
            seria += cisza(0.08)
        seria += synteza_miau(2.2, [(0, 300), (0.25, 520), (0.7, 480), (1, 250)],
                              [(0, "e"), (0.3, "a"), (0.8, "a"), (1, "u")], chrypka=0.3)
        zapisz_wav(SND_DIR / "koniec_przerwy.wav", seria)
    if not (SND_DIR / "wsciekly.wav").exists():
        w = synteza_syk(0.7)
        w += synteza_miau(1.1, [(0, 85), (0.5, 95), (1, 80)],
                          [(0, "u"), (0.5, "a"), (1, "u")], chrypka=0.9)
        w += synteza_miau(0.9, [(0, 380), (0.3, 640), (1, 300)],
                          [(0, "i"), (0.3, "a"), (1, "u")], chrypka=0.4)
        w += synteza_syk(0.5, 0.8)
        zapisz_wav(SND_DIR / "wsciekly.wav", w)


def _to_moj_syntetyk(plik: Path) -> bool:
    """Czy ten WAV wygenerował KOT sam (mono, 22050 Hz), a nie jest czyimś nagraniem."""
    try:
        with wave.open(str(plik)) as w:
            return w.getnchannels() == 1 and w.getframerate() == SR
    except Exception:
        return False


def przygotuj_zasoby():
    """Raz, przy pierwszym starcie tej wersji: kopiuje prawdziwe miau, budzik i grubego kota
    z folderu zasoby/ do folderów użytkownika. Potem można je tam dowolnie podmieniać."""
    znacznik = CFG_DIR / ".zasoby_skopiowane"
    zrodlo = zasoby_wbudowane() / "zasoby"
    if not zrodlo.is_dir():
        return
    try:
        zapis = znacznik.read_text(encoding="utf-8").strip()
        # "1" zostawiła wersja, która kopiowała tylko te trzy pliki
        skopiowane = set(json.loads(zapis)) if zapis.startswith("[") else {
            "miau.wav", "koniec_przerwy.wav", "obrazek_kota.png"}
    except (OSError, ValueError):
        skopiowane = set()
    for nazwa, cel in [("miau.wav", SND_DIR), ("koniec_przerwy.wav", SND_DIR), ("wsciekly.wav", SND_DIR),
                       ("obrazek_kota.png", IMG_DIR), ("wsciekly_kot.png", IMG_WSC_DIR)]:
        src, dst = zrodlo / nazwa, cel / nazwa
        if nazwa in skopiowane or not src.exists():
            continue
        skopiowane.add(nazwa)
        if dst.exists() and not (dst.suffix == ".wav" and _to_moj_syntetyk(dst)):
            continue  # własny plik użytkownika zostaje nietknięty
        try:
            shutil.copyfile(src, dst)
        except OSError:
            pass
    try:
        znacznik.write_text(json.dumps(sorted(skopiowane)), encoding="utf-8")
    except OSError:
        pass


def zaladuj_czcionki():
    """Udostępnia Bangers i Rubika programowi. Wołać przed utworzeniem okna Tk."""
    folder = zasoby_wbudowane() / "zasoby" / "czcionki"
    if not folder.is_dir():
        return
    pliki = sorted(folder.glob("*.ttf"))
    try:
        if IS_WINDOWS:
            for p in pliki:  # FR_PRIVATE: tylko dla KOTA, nic nie instaluje w systemie
                ctypes.windll.gdi32.AddFontResourceExW(str(p), 0x10, 0)
            return
        cel = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "fonts" / "kot"
        cel.mkdir(parents=True, exist_ok=True)
        nowe = False
        for p in pliki:
            d = cel / p.name
            if not d.exists() or d.stat().st_size != p.stat().st_size:
                shutil.copyfile(p, d)
                nowe = True
        if nowe:
            subprocess.run(["fc-cache", "-f", str(cel)], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=30)
    except Exception:
        pass


def wybierz_czcionki(root: tk.Tk):
    """Sprawdza, co system naprawdę załadował, i ustawia Rubika jako domyślny krój okienek."""
    global CZ_TYTUL, CZ_TEKST
    from tkinter import font as tkfont
    rodziny = {r.lower(): r for r in tkfont.families(root)}

    def pierwsza(*nazwy):
        for n in nazwy:
            if n.lower() in rodziny:
                return rodziny[n.lower()]
        return nazwy[-1]

    CZ_TYTUL = pierwsza("Bangers", "Impact", "Arial Black", "DejaVu Sans", "Arial")
    CZ_TEKST = pierwsza("Rubik", "Segoe UI", "Ubuntu", "DejaVu Sans", "Arial")
    for nazwa in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont", "TkCaptionFont"):
        try:
            tkfont.nametofont(nazwa).configure(family=CZ_TEKST, size=10)
        except tk.TclError:
            pass


def ustaw_ikone(root: tk.Tk):
    """Granatowa łapka na pasku zadań i w rogu każdego okna KOTA."""
    z = zasoby_wbudowane() / "zasoby"
    try:
        obrazy = [tk.PhotoImage(file=str(z / n)) for n in ("ikona.png", "ikona_32.png") if (z / n).exists()]
        if obrazy:
            root._ikony = obrazy  # referencja, żeby Tk nie zgubił obrazków
            root.iconphoto(True, *obrazy)
        if IS_WINDOWS and (z / "ikona.ico").exists():
            root.iconbitmap(default=str(z / "ikona.ico"))
    except tk.TclError:
        pass


def graj(nazwa: str):
    plik = SND_DIR / nazwa
    if not plik.exists():
        return
    try:
        if IS_WINDOWS:
            import winsound
            winsound.PlaySound(str(plik), winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            for program in (["paplay"], ["aplay", "-q"], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"]):
                try:
                    subprocess.Popen(program + [str(plik)], stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
                    return
                except FileNotFoundError:
                    continue
    except Exception:
        pass


# ---------------------------------------------------------------- obrazki


def losowy_obrazek(max_w, max_h, folder=None, powieksz=False):
    """Losowy obrazek z folderu, wpasowany w max_w x max_h (powieksz=True: także w górę)."""
    folder = folder or IMG_DIR
    try:
        pliki = [p for p in folder.iterdir() if p.suffix.lower() in (".png", ".gif", ".jpg", ".jpeg", ".webp")]
    except OSError:
        return None
    if not HAS_PIL:
        pliki = [p for p in pliki if p.suffix.lower() in (".png", ".gif")]
    random.shuffle(pliki)
    for p in pliki:
        try:
            if HAS_PIL:
                img = Image.open(p)
                skala = min(max_w / img.width, max_h / img.height)
                if not powieksz:
                    skala = min(skala, 1.0)
                if abs(skala - 1.0) > 0.01:
                    img = img.resize((max(1, round(img.width * skala)), max(1, round(img.height * skala))),
                                     Image.LANCZOS)
                return ImageTk.PhotoImage(img)
            img = tk.PhotoImage(file=str(p))
            w, h = img.width(), img.height()
            skala = min(max_w / w, max_h / h)
            if not powieksz:
                skala = min(skala, 1.0)
            # bez Pillow Tk skaluje tylko ułamkami zoom/subsample: szukamy największego, który się mieści
            kandydaci = [(a, b) for a in (1, 2, 3) for b in range(1, 9)
                         if a / b <= skala + 1e-9 and w * h * a * a <= 16_000_000]
            if not kandydaci:
                continue
            a, b = max(kandydaci, key=lambda ab: ab[0] / ab[1])
            if (a, b) == (1, 1):
                return img
            img = img.zoom(a) if a > 1 else img
            return img.subsample(b) if b > 1 else img
        except Exception:
            continue
    return None


def narysuj_kota(c: tk.Canvas, w, h):
    """Zapasowy, własny rysunek bezczelnego grubego kota."""
    cx, cy = w / 2, h / 2 + 20
    pom, ciem = "#e8a33c", "#5b3a14"
    c.create_oval(cx - 150, cy - 40, cx + 150, cy + 150, fill=pom, outline=ciem, width=4)   # brzuch
    c.create_oval(cx - 95, cy - 160, cx + 95, cy + 10, fill=pom, outline=ciem, width=4)      # głowa
    c.create_polygon(cx - 85, cy - 110, cx - 70, cy - 205, cx - 25, cy - 150, fill=pom, outline=ciem, width=4)
    c.create_polygon(cx + 85, cy - 110, cx + 70, cy - 205, cx + 25, cy - 150, fill=pom, outline=ciem, width=4)
    for dx in (-40, 40):  # półprzymknięte, pogardliwe oczy
        c.create_arc(cx + dx - 22, cy - 105, cx + dx + 22, cy - 65, start=0, extent=-180,
                     style="chord", fill="#fff7d6", outline=ciem, width=3)
        c.create_line(cx + dx - 24, cy - 85, cx + dx + 24, cy - 85, fill=ciem, width=5)
    c.create_polygon(cx - 9, cy - 55, cx + 9, cy - 55, cx, cy - 45, fill="#d9627a")
    c.create_arc(cx - 30, cy - 55, cx + 5, cy - 25, start=200, extent=140, style="arc", outline=ciem, width=3)
    c.create_arc(cx - 5, cy - 55, cx + 30, cy - 25, start=200, extent=140, style="arc", outline=ciem, width=3)
    for s in (-1, 1):
        for k in (-8, 0, 8):
            c.create_line(cx + s * 40, cy - 45 + k, cx + s * 120, cy - 52 + 2 * k, fill=ciem, width=2)
    c.create_text(cx, cy + 75, text="MIAU.\nNIE.", fill=ciem, font=(CZ_TYTUL, 30), justify="center")


def napis_z_obwodka(c: tk.Canvas, x, y, tekst, font, kolor, szerokosc, anchor="center", grubosc=2):
    """Tekst czytelny na każdym tle: czarna obwódka pod kolorowym napisem. Zwraca id wszystkich warstw."""
    ids = []
    for dx in range(-grubosc, grubosc + 1):
        for dy in range(-grubosc, grubosc + 1):
            if (dx or dy) and dx * dx + dy * dy <= grubosc * grubosc + 1:
                ids.append(c.create_text(x + dx, y + dy, text=tekst, font=font, fill="black",
                                         width=szerokosc, anchor=anchor, justify="center"))
    ids.append(c.create_text(x, y, text=tekst, font=font, fill=kolor, width=szerokosc,
                             anchor=anchor, justify="center"))
    return ids


# ---------------------------------------------------------------- aplikacja


def fmt(sek):
    sek = max(0, int(sek))
    return f"{sek // 60:02d}:{sek % 60:02d}"


# ---------------------------------------------------------------- czujnik myszy i klawiatury


class CzujnikAktywnosci:
    """Ile sekund temu ruszyłaś myszką albo klawiszem (w całym systemie).

    Pyta system o czas ostatniego wejścia, zamiast podsłuchiwać klawisze:
    Windows - GetLastInputInfo, Linux (X11) - rozszerzenie XScreenSaver.
    Zapasowo pynput, jeśli jest zainstalowany. Bez żadnego z nich: zwykły zegar.
    """

    def __init__(self):
        self.zrodlo = None
        try:
            if IS_WINDOWS:
                self._init_windows()
            elif os.environ.get("DISPLAY") and os.environ.get("XDG_SESSION_TYPE", "").lower() != "wayland":
                try:
                    self._init_x11()
                except Exception:
                    self._init_pynput()
        except Exception:
            self.zrodlo = None

    def _init_windows(self):
        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

        self._lii = LASTINPUTINFO()
        self._lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
        self._user32 = ctypes.windll.user32
        self._kernel32 = ctypes.windll.kernel32
        self._kernel32.GetTickCount.restype = ctypes.c_uint32
        if not self._user32.GetLastInputInfo(ctypes.byref(self._lii)):
            raise OSError("GetLastInputInfo")
        self.zrodlo = "windows"

    def _init_x11(self):
        class XScreenSaverInfo(ctypes.Structure):
            _fields_ = [("window", ctypes.c_ulong), ("state", ctypes.c_int), ("kind", ctypes.c_int),
                        ("til_or_since", ctypes.c_ulong), ("idle", ctypes.c_ulong),
                        ("eventMask", ctypes.c_ulong)]

        x11 = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
        xss = ctypes.CDLL(ctypes.util.find_library("Xss") or "libXss.so.1")
        x11.XOpenDisplay.restype = ctypes.c_void_p
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XDefaultRootWindow.restype = ctypes.c_ulong
        x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        xss.XScreenSaverQueryExtension.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int),
                                                   ctypes.POINTER(ctypes.c_int)]
        xss.XScreenSaverAllocInfo.restype = ctypes.POINTER(XScreenSaverInfo)
        xss.XScreenSaverQueryInfo.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(XScreenSaverInfo)]
        dpy = x11.XOpenDisplay(None)
        if not dpy:
            raise OSError("XOpenDisplay")
        a, b = ctypes.c_int(), ctypes.c_int()
        if not xss.XScreenSaverQueryExtension(dpy, ctypes.byref(a), ctypes.byref(b)):
            raise OSError("brak rozszerzenia XScreenSaver")
        self._x11, self._xss, self._dpy = x11, xss, dpy
        self._root = x11.XDefaultRootWindow(dpy)
        self._info = xss.XScreenSaverAllocInfo()
        if not xss.XScreenSaverQueryInfo(dpy, self._root, self._info):
            raise OSError("XScreenSaverQueryInfo")
        self.zrodlo = "x11"

    def _init_pynput(self):
        from pynput import keyboard, mouse  # opcjonalnie: pip install pynput
        self._ostatnia = time.monotonic()

        def ruch(*_a, **_k):
            self._ostatnia = time.monotonic()

        self._sluchacze = [mouse.Listener(on_move=ruch, on_click=ruch, on_scroll=ruch),
                           keyboard.Listener(on_press=ruch)]
        for s in self._sluchacze:
            s.daemon = True
            s.start()
        self.zrodlo = "pynput"

    def bezczynnosc(self):
        """Sekundy od ostatniego ruchu myszy lub klawisza; None, gdy nie da się tego sprawdzić."""
        try:
            if self.zrodlo == "windows":
                self._user32.GetLastInputInfo(ctypes.byref(self._lii))
                return ((self._kernel32.GetTickCount() - self._lii.dwTime) & 0xFFFFFFFF) / 1000.0
            if self.zrodlo == "x11":
                self._xss.XScreenSaverQueryInfo(self._dpy, self._root, self._info)
                return self._info.contents.idle / 1000.0
            if self.zrodlo == "pynput":
                return time.monotonic() - self._ostatnia
        except Exception:
            self.zrodlo = None
        return None


class Kot:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.withdraw()
        self.cfg = wczytaj_ustawienia()
        self.tryb = "praca"
        self.koniec = 0.0
        self.ostatni_tik = time.time()
        self.czujnik = CzujnikAktywnosci()
        self.przepracowane = 0.0      # sekundy prawdziwej pracy od ostatniej przerwy
        self.zaliczone_do = time.time()  # do tej chwili praca jest już policzona
        self.okno_przerwy = None
        self.okno_hasla = None
        self.licznik = None
        self._tik_id = None
        przygotuj_zasoby()
        przygotuj_dzwieki()
        if not self.cfg:
            self.okno_ustawien(pierwsze=True)
        else:
            self.start_pracy()

    # ---------- ustawienia

    def okno_ustawien(self, pierwsze=False, z_dezaktywacja=False):
        win = tk.Toplevel(self.root)
        win.title("KOT - ustawienia")
        win.attributes("-topmost", True)
        win.resizable(False, False)
        pad = {"padx": 10, "pady": 4}
        cfg = self.cfg or {}

        tk.Label(win, text="🐈  KOT przejmie Twój komputer, kiedy przesadzisz z pracą.",
                 font=(CZ_TEKST, 12, "bold")).grid(row=0, column=0, columnspan=2, **pad)

        praca = tk.IntVar(value=cfg.get("praca_min", 50))
        przerwa = tk.IntVar(value=cfg.get("przerwa_min", 10))
        auto = tk.BooleanVar(value=cfg.get("autostart", True))
        pola = {}

        def wiersz(r, opis, widget):
            tk.Label(win, text=opis, anchor="w").grid(row=r, column=0, sticky="w", **pad)
            widget.grid(row=r, column=1, sticky="ew", **pad)

        wiersz(1, "Czas pracy (minuty):", tk.Spinbox(win, from_=1, to=600, textvariable=praca, width=8))
        wiersz(2, "Czas przerwy (minuty):", tk.Spinbox(win, from_=1, to=240, textvariable=przerwa, width=8))
        dopisek = " (zostaw puste = bez zmian)" if not pierwsze else ""
        for r, klucz, opis in [(3, "h1", "Hasło do skrócenia przerwy:"), (4, "h1b", "Powtórz hasło:"),
                               (5, "h2", "Tajne hasło (ustawienia i wyłączenie):"), (6, "h2b", "Powtórz tajne hasło:")]:
            e = tk.Entry(win, show="•", width=24)
            pola[klucz] = e
            wiersz(r, opis + (dopisek if r in (3, 5) else ""), e)
        if w_paczce_msix():
            tk.Label(win, fg="#666", justify="left",
                     text="KOT startuje razem z Windowsem. Wyłączysz to w Ustawieniach Windows:\n"
                          "Aplikacje → Uruchamianie.").grid(row=7, column=0, columnspan=2, sticky="w", **pad)
        else:
            tk.Checkbutton(win, text="Uruchamiaj KOTA razem z systemem", variable=auto).grid(
                row=7, column=0, columnspan=2, sticky="w", **pad)
        if self.czujnik.zrodlo:
            liczenie = (f"Kot liczy tylko prawdziwą pracę: minuta bez myszy i klawiatury = zegar stoi.\n"
                        f"Odejdziesz na {cfg.get('przerwa_min', 10)}+ min? To była przerwa, licznik startuje od zera.\n")
        else:
            liczenie = "Nie widzę myszy i klawiatury (np. Wayland), więc liczę zwykły czas.\n"
        tk.Label(win, fg="#666", justify="left",
                 text=liczenie +
                      f"Na ekranie przerwy okno hasła otwiera {SKROT_OPIS} albo dwuklik w dowolnym miejscu.\n"
                      "W trakcie pracy: podwójne kliknięcie licznika w prawym dolnym rogu.\n"
                      f"Własne obrazki i dźwięki wrzuć do:\n{CFG_DIR}").grid(
            row=8, column=0, columnspan=2, sticky="w", **pad)

        def zapisz():
            h1, h1b = pola["h1"].get(), pola["h1b"].get()
            h2, h2b = pola["h2"].get(), pola["h2b"].get()
            if pierwsze and (not h1 or not h2):
                messagebox.showerror("KOT", "Ustaw oba hasła. Kot nie ufa ludziom bez haseł.", parent=win)
                return
            if h1 != h1b or h2 != h2b:
                messagebox.showerror("KOT", "Hasła się nie zgadzają. Kot się śmieje.", parent=win)
                return
            if h1 and h1 == h2:
                messagebox.showerror("KOT", "Tajne hasło musi być inne niż hasło przerwy.", parent=win)
                return
            try:
                p, b = int(praca.get()), int(przerwa.get())
            except (tk.TclError, ValueError):
                messagebox.showerror("KOT", "Czasy podaj w pełnych minutach.", parent=win)
                return
            nowy = dict(cfg)
            nowy.update({"praca_min": max(1, p), "przerwa_min": max(1, b), "autostart": bool(auto.get())})
            if h1:
                nowy["sol1"] = secrets.token_hex(16)
                nowy["haslo_przerwy"] = hashuj(h1, nowy["sol1"])
            if h2:
                nowy["sol2"] = secrets.token_hex(16)
                nowy["haslo_tajne"] = hashuj(h2, nowy["sol2"])
            self.cfg = nowy
            zapisz_ustawienia(nowy)
            try:
                ustaw_autostart(nowy["autostart"])
            except Exception as e:
                messagebox.showwarning("KOT", f"Nie udało się ustawić autostartu:\n{e}", parent=win)
            win.destroy()
            self.start_pracy()

        def dezaktywuj():
            win.destroy()
            self.zakoncz()

        def zamknij():
            if pierwsze:
                self.root.destroy()
            else:
                win.destroy()
                self.start_pracy()

        przyciski = tk.Frame(win)
        przyciski.grid(row=9, column=0, columnspan=2, pady=10)
        tk.Button(przyciski, text="Zapisz", width=12, command=zapisz).pack(side="left", padx=6)
        if z_dezaktywacja:
            tk.Button(przyciski, text="Dezaktywuj kota", width=16, fg="white", bg="#b3261e",
                      command=dezaktywuj).pack(side="left", padx=6)
        win.protocol("WM_DELETE_WINDOW", zamknij)
        win.update_idletasks()
        x = (win.winfo_screenwidth() - win.winfo_width()) // 2
        y = (win.winfo_screenheight() - win.winfo_height()) // 3
        win.geometry(f"+{x}+{y}")
        win.focus_force()

    # ---------- praca

    def start_pracy(self):
        self.tryb = "praca"
        self.przepracowane = 0.0
        self.zaliczone_do = time.time()
        self.pokaz_licznik()
        self.zaplanuj_tik(10)

    def zaplanuj_tik(self, ms=500):
        """Zawsze tylko jedna pętla zegara."""
        if self._tik_id:
            try:
                self.root.after_cancel(self._tik_id)
            except tk.TclError:
                pass
        self._tik_id = self.root.after(ms, self.tik)

    def pokaz_licznik(self):
        if self.licznik and self.licznik.winfo_exists():
            self.licznik.deiconify()
            return
        w = tk.Toplevel(self.root)
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        try:
            w.attributes("-alpha", 0.85)
        except tk.TclError:
            pass
        self.etykieta = tk.Label(w, text="", bg="#1f1f1f", fg="#f5c542", font=(CZ_TEKST, 11, "bold"),
                                 padx=10, pady=5)
        self.etykieta.pack()
        self.etykieta.bind("<Double-Button-1>", lambda e: self.okno_hasla_otworz())
        for s in SKROT:
            w.bind(s, lambda e: self.okno_hasla_otworz())
        self.licznik = w
        self.ustaw_pozycje_licznika()

    def ustaw_pozycje_licznika(self):
        """Prawy dolny róg, nad paskiem zadań. Wołane co tik, bo niektóre systemy gubią pozycję."""
        w = self.licznik
        w.update_idletasks()
        x = w.winfo_screenwidth() - w.winfo_reqwidth() - 12
        y = w.winfo_screenheight() - w.winfo_reqheight() - 56
        if (w.winfo_x(), w.winfo_y()) != (x, y):
            w.geometry(f"+{x}+{y}")

    def licz_prace(self, teraz, dt):
        """Dolicza prawdziwą pracę. Zwraca True, gdy właśnie nie pracujesz i zegar stoi."""
        przerwa_s = self.cfg["przerwa_min"] * 60
        bezczynnosc = self.czujnik.bezczynnosc()
        if bezczynnosc is None:
            # bez czujnika zwykły zegar; uśpiony komputer to odpoczynek
            if dt <= 120:
                self.przepracowane += dt
            elif dt >= przerwa_s:
                self.przepracowane = 0.0
            return False
        if bezczynnosc >= przerwa_s:
            # sama zrobiłaś sobie przerwę co najmniej tak długą jak kocia, więc liczymy od nowa
            self.przepracowane = 0.0
        ostatni_ruch = teraz - bezczynnosc
        if ostatni_ruch > self.zaliczone_do + 0.05:
            luka = ostatni_ruch - self.zaliczone_do
            if luka <= BEZCZYNNOSC_S:
                self.przepracowane += luka  # krótkie zamyślenie przy biurku to dalej praca
            self.zaliczone_do = ostatni_ruch
        return bezczynnosc > BEZCZYNNOSC_S

    def tik(self):
        self._tik_id = None
        teraz = time.time()
        dt = teraz - self.ostatni_tik
        self.ostatni_tik = teraz
        zostalo = self.koniec - teraz
        if self.tryb == "praca":
            spi = self.licz_prace(teraz, dt)
            zostalo = self.cfg["praca_min"] * 60 - self.przepracowane
            if self.licznik and self.licznik.winfo_exists():
                if spi:
                    self.etykieta.config(text=f"💤 Kot czeka: {fmt(zostalo)}", fg="#8fa3b8")
                else:
                    self.etykieta.config(text=f"🐾 Do przerwy: {fmt(zostalo)}", fg="#f5c542")
                self.ustaw_pozycje_licznika()
                self.licznik.lift()
            if zostalo <= 0:
                self.start_przerwy()
                return
        elif self.tryb == "przerwa":
            if self.okno_przerwy and self.okno_przerwy.winfo_exists():
                for i in self.napis_czasu:
                    self.plotno_przerwy.itemconfig(i, text=f"Pozostały czas przerwy: {fmt(zostalo)}")
                if not (self.okno_hasla and self.okno_hasla.winfo_exists()):
                    self.okno_przerwy.lift()
                    self.okno_przerwy.focus_force()
            if zostalo <= 0:
                self.koniec_przerwy()
                return
        self.zaplanuj_tik()

    # ---------- przerwa

    def start_przerwy(self):
        self.tryb = "przerwa"
        self.koniec = time.time() + self.cfg["przerwa_min"] * 60
        if self.licznik:
            self.licznik.withdraw()
        graj("miau.wav")
        self.okno_przerwy = w = tk.Toplevel(self.root, bg="#1a1a1a")
        sw, sh = w.winfo_screenwidth(), w.winfo_screenheight()
        w.geometry(f"{sw}x{sh}+0+0")
        w.attributes("-fullscreen", True)
        w.attributes("-topmost", True)
        w.protocol("WM_DELETE_WINDOW", lambda: None)  # Alt+F4 nie działa na kota

        # kot na cały ekran, napisy z czarną obwódką na wierzchu
        c = self.plotno_przerwy = tk.Canvas(w, width=sw, height=sh, bg="#111111", highlightthickness=0)
        c.pack(fill="both", expand=True)
        img = losowy_obrazek(sw, sh, powieksz=True)
        if img:
            self._img = img  # trzymamy referencję, inaczej Tk zgubi obrazek
            c.create_image(sw // 2, sh // 2, image=img)
        else:
            narysuj_kota(c, sw, sh)
        napis_z_obwodka(c, sw // 2, int(sh * 0.04), TYTUL_PRZERWY.format(min=self.cfg["przerwa_min"]),
                        (CZ_TYTUL, max(28, sw // 28)), "#ff4b3e", int(sw * 0.94), anchor="n", grubosc=3)
        napis_z_obwodka(c, sw // 2, int(sh * 0.84), f"„{random.choice(CYTATY_PRZERWA)}”",
                        (CZ_TEKST, max(16, sw // 64), "bold", "italic"), "white", int(sw * 0.8), anchor="s")
        self.napis_czasu = napis_z_obwodka(c, sw // 2, int(sh * 0.92), "",
                                           (CZ_TYTUL, max(22, sw // 38)), "#f5c542", int(sw * 0.8))
        for s in SKROT:
            w.bind(s, lambda e: self.okno_hasla_otworz())
        # mysz działa zawsze, nawet gdy system nie odda klawiatury: dwuklik w dowolnym miejscu = okno hasła
        c.bind("<Double-Button-1>", lambda e: self.okno_hasla_otworz())
        c.bind("<Button-1>", lambda e: self.zlap_klawiature(w))
        self.zlap_klawiature(w)
        w.after(300, lambda: self.zlap_klawiature(w) if w.winfo_exists() and not (self.okno_hasla and self.okno_hasla.winfo_exists()) else None)
        self.zaplanuj_tik()

    def koniec_przerwy(self, cytat=None):
        if self.okno_hasla and self.okno_hasla.winfo_exists():
            self.okno_hasla.destroy()
        if self.okno_przerwy and self.okno_przerwy.winfo_exists():
            self.okno_przerwy.grab_release()
            self.okno_przerwy.destroy()
        if cytat is None:
            graj("koniec_przerwy.wav")
        self.start_pracy()
        if cytat:
            self.wsciekla_scena(TYTUL_HASLO, cytat, sekundy=6)

    def wsciekla_scena(self, tytul, tekst, sekundy=6, dopisek=None, potem=None):
        """Wściekły kot na środku ekranu: krzyk, grafika z obrazki_wsciekly/ i chamski tekst.
        Znika po kilku sekundach albo po kliknięciu."""
        graj("wsciekly.wav")
        d = tk.Toplevel(self.root, bg="#b3261e")  # czerwona ramka
        d.overrideredirect(True)
        d.attributes("-topmost", True)
        sw, sh = d.winfo_screenwidth(), d.winfo_screenheight()
        tlo = "#141414"
        srodek = tk.Frame(d, bg=tlo)
        srodek.pack(padx=4, pady=4)
        tk.Label(srodek, text=tytul, bg=tlo, fg="#ff4b3e", font=(CZ_TYTUL, max(28, sw // 40))).pack(
            padx=28, pady=(16, 8))
        img = losowy_obrazek(int(sw * 0.45), int(sh * 0.55), folder=IMG_WSC_DIR, powieksz=True)
        szer = 460
        if img:
            d._img = img  # referencja, żeby Tk nie zgubił obrazka
            tk.Label(srodek, image=img, bg=tlo, bd=0).pack(padx=28)
            szer = max(szer, img.width() + 48)
        tk.Label(srodek, text=tekst, bg=tlo, fg="white", font=(CZ_TEKST, max(14, sw // 100), "bold"),
                 wraplength=szer, justify="center").pack(padx=28, pady=(14, 6 if dopisek else 20))
        if dopisek:
            tk.Label(srodek, text=dopisek, bg=tlo, fg="#8a8a8a", font=(CZ_TEKST, 11)).pack(pady=(0, 16))
        d.update_idletasks()
        d.geometry(f"+{(sw - d.winfo_reqwidth()) // 2}+{max(0, (sh - d.winfo_reqheight()) // 2)}")
        zamkniete = []

        def zamknij(_=None):
            if zamkniete:
                return
            zamkniete.append(1)
            if d.winfo_exists():
                d.destroy()
            if potem:
                potem()

        d.bind("<Button-1>", zamknij)
        self.root.after(sekundy * 1000, zamknij)

    def dymek(self, tekst, sekundy=6, obrazek=None):
        d = tk.Toplevel(self.root, bg="#b3261e")
        d.overrideredirect(True)
        d.attributes("-topmost", True)
        if obrazek:
            d._img = obrazek
            tk.Label(d, image=obrazek, bg="#b3261e").pack(padx=12, pady=(12, 0))
        tk.Label(d, text=f"😾  {tekst}", bg="#b3261e", fg="white", font=(CZ_TEKST, 15, "bold"),
                 wraplength=520, padx=20, pady=16).pack()
        d.update_idletasks()
        x = (d.winfo_screenwidth() - d.winfo_reqwidth()) // 2
        d.geometry(f"+{x}+60")
        self.root.after(sekundy * 1000, d.destroy)

    # ---------- hasło

    def zlap_klawiature(self, okno):
        """Kieruje klawiaturę do KOTA. Na Linuksie łapie ją dla całego ekranu, bo menedżer okien
        (np. Cinnamon) potrafi nie oddać fokusu oknu na pełnym ekranie; na Windowsie wystarcza zwykły chwyt."""
        try:
            okno.focus_force()
        except tk.TclError:
            return
        for globalnie in ((False,) if IS_WINDOWS else (True, False)):
            try:
                okno.grab_set_global() if globalnie else okno.grab_set()
                return
            except tk.TclError:
                continue

    def okno_hasla_otworz(self):
        if self.okno_hasla and self.okno_hasla.winfo_exists():
            self.okno_hasla.lift()
            return
        rodzic = self.okno_przerwy if (self.okno_przerwy and self.okno_przerwy.winfo_exists()) else self.root
        if rodzic is self.okno_przerwy:
            try:
                self.okno_przerwy.grab_release()
            except tk.TclError:
                pass
        o = tk.Toplevel(rodzic)
        self.okno_hasla = o
        o.title("KOT - hasło")
        o.attributes("-topmost", True)
        o.resizable(False, False)
        tk.Label(o, text="Hasło dla kota:", font=(CZ_TEKST, 12, "bold")).pack(padx=20, pady=(14, 4))
        e = tk.Entry(o, show="•", width=26)
        e.pack(padx=20, pady=4)
        info = tk.Label(o, text="", fg="#b3261e")
        info.pack(pady=(0, 4))

        def sprawdz(_=None):
            h = e.get()
            if self.cfg.get("haslo_tajne") and hashuj(h, self.cfg["sol2"]) == self.cfg["haslo_tajne"]:
                o.destroy()
                self.otworz_ustawienia_tajne()
            elif self.tryb == "przerwa" and hashuj(h, self.cfg["sol1"]) == self.cfg["haslo_przerwy"]:
                o.destroy()
                self.koniec_przerwy(cytat=random.choice(CYTATY_PRACOHOLIZM))
            else:
                graj("miau.wav")
                e.delete(0, "end")
                info.config(text="Złe hasło. Kot się z ciebie śmieje.")

        def anuluj():
            o.destroy()
            if self.tryb == "przerwa" and self.okno_przerwy and self.okno_przerwy.winfo_exists():
                self.zlap_klawiature(self.okno_przerwy)

        e.bind("<Return>", sprawdz)
        o.bind("<Escape>", lambda _: anuluj())
        o.protocol("WM_DELETE_WINDOW", anuluj)
        tk.Button(o, text="OK", width=10, command=sprawdz).pack(pady=(4, 14))
        o.update_idletasks()
        x = (o.winfo_screenwidth() - o.winfo_reqwidth()) // 2
        y = (o.winfo_screenheight() - o.winfo_reqheight()) // 2
        o.geometry(f"+{x}+{y}")
        e.focus_set()
        self.zlap_klawiature(o)
        o.after(200, lambda: (self.zlap_klawiature(o), e.focus_set()) if o.winfo_exists() else None)

    def otworz_ustawienia_tajne(self):
        if self.okno_przerwy and self.okno_przerwy.winfo_exists():
            self.okno_przerwy.grab_release()
            self.okno_przerwy.destroy()
        if self.licznik:
            self.licznik.withdraw()
        self.tryb = "ustawienia"
        self.okno_ustawien(z_dezaktywacja=True)

    def zakoncz(self):
        self.tryb = "koniec"
        if self.licznik:
            self.licznik.withdraw()
        self.wsciekla_scena(TYTUL_DEZAKTYWACJA, random.choice(CYTATY_DEZAKTYWACJA), sekundy=6,
                            dopisek="Kot wraca po restarcie systemu.", potem=self.root.destroy)


def jedna_instancja():
    """Pilnuje, żeby nie biegały dwa koty naraz."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", SINGLE_INSTANCE_PORT))
        s.listen(1)
        return s
    except OSError:
        return None


def main():
    blokada = jedna_instancja()
    if blokada is None:
        sys.exit(0)
    zaladuj_czcionki()
    root = tk.Tk()
    root.title(APP_NAME)
    wybierz_czcionki(root)
    ustaw_ikone(root)
    Kot(root)
    root.mainloop()


if __name__ == "__main__":
    main()
