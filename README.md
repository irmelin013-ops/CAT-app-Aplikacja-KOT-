# 🐈 KOT

**PL** | [EN](#english)

Bezczelny strażnik przerw dla ludzi, którzy siedzą przy komputerze za długo. KOT liczy w rogu ekranu Twoją prawdziwą pracę, a kiedy przesadzisz, przejmuje cały ekran: miauczy męskim głosem, pokazuje grubego kota ze środkowym palcem i rzuca chamskim cytatem. Działa na Windowsie i Linuksie.

![Ekran przerwy](zrzuty/przerwa.jpg)

## Jak działa

- **Pierwsze uruchomienie:** okno ustawień z czasem pracy, czasem przerwy i dwoma hasłami.
- **Praca:** licznik „Do przerwy” w prawym dolnym rogu. Liczy się tylko prawdziwa praca: po minucie bez ruchu myszy i klawiatury zegar staje i pokazuje „💤 Kot czeka”. Ta minuta ciszy się nie wlicza. Jeśli odejdziesz od komputera na tyle, ile trwa kocia przerwa, licznik startuje od zera, bo przerwę już masz za sobą.
- **Przerwa:** kot na cały ekran, miau, losowy cytat i licznik do końca przerwy. Na koniec gra budzik.
- **Skrócenie przerwy:** `Ctrl+Shift+K` albo dwuklik w dowolnym miejscu ekranu przerwy otwiera okno hasła. Hasło przerwy kończy przerwę, a w nagrodę dostajesz wściekłego kota i cytat o pracoholizmie.
- **Tajne hasło:** otwiera ustawienia z przyciskiem „Dezaktywuj kota”. Wściekły kot żegna Cię czymś chamskim i śpi do następnego uruchomienia systemu.
- **Autostart:** KOT wraca po każdym restarcie.

![Wściekły kot po haśle przerwy](zrzuty/wsciekly_kot.jpg)

## Prywatność

KOT nic nie wysyła i niczego nie zbiera. Nie podsłuchuje klawiszy, tylko pyta system, ile sekund minęło od ostatniego ruchu myszy lub klawiatury (Windows: `GetLastInputInfo`, Linux: XScreenSaver). Hasła trzyma wyłącznie jako skróty PBKDF2 w pliku ustawień na Twoim komputerze.

## Uruchomienie

**Linux (Mint, Ubuntu):**

```
sudo apt install python3-tk python3-pil python3-pil.imagetk
python3 kot.py
```

**Windows:** `pythonw kot.py` albo plik .exe:

```
pip install pyinstaller pillow
pyinstaller --noconsole --onefile --name KOT --icon zasoby\ikona.ico --add-data "zasoby;zasoby" kot.py
```

Gotowy plik pojawi się w `dist\KOT.exe`.

## Microsoft Store

Zestaw do wydania KOTA w Microsoft Store leży w folderze `msix` (instrukcja krok po kroku w `msix/README.md`), a teksty do sklepu w `store/OPIS.md`. Paczkę MSIX buduje GitHub Actions, więc nie potrzeba własnego Windowsa.

## Własne koty i dźwięki

KOT trzyma swoje pliki w `%APPDATA%\KOT` (Windows) albo w `~/.config/kot` (Linux):

- `obrazki/`: koty na ekran przerwy, losowane za każdym razem,
- `obrazki_wsciekly/`: chamskie grafiki do wściekłego kota,
- `dzwieki/`: `miau.wav`, `koniec_przerwy.wav` i `wsciekly.wav`.

Podmieniaj je dowolnie. KOT nie nadpisuje plików, które wrzucisz sama.

## Czcionki

Tytuły: **Bangers**, tekst: **Rubik**. Oba kroje są na licencji SIL Open Font License, a jej pełne teksty leżą w `zasoby/czcionki`.

---

## English

A cheeky break enforcer for people who sit at the computer for too long. KOT ("cat" in Polish) tracks your real working time in the corner of the screen. When you overdo it, it takes over the whole screen: it meows in a deep male voice, shows a fat cat giving you the finger and throws a rude quote at you. Runs on Windows and Linux.

- **First run:** a settings window for work time, break time and two passwords.
- **Work:** a countdown in the bottom-right corner. Only real work counts: after a minute without mouse or keyboard input the clock stops ("💤 Kot czeka"). Step away for as long as a break lasts and the counter resets, because you have already had your break.
- **Break:** a full-screen cat, a meow, a random quote and a countdown. An alarm sound plays at the end.
- **Cutting a break short:** `Ctrl+Shift+K` or a double-click anywhere on the break screen opens the password box. The break password ends the break and summons the angry cat with a quote about workaholism.
- **Secret password:** opens the settings with a "Deactivate the cat" button. The angry cat says goodbye rudely and sleeps until the next system start.
- **Privacy:** KOT sends nothing and collects nothing. It does not log keystrokes. It only asks the OS how long ago the last input happened. Passwords are stored only as salted PBKDF2 hashes on your computer.

Run on Linux with `sudo apt install python3-tk python3-pil python3-pil.imagetk` and `python3 kot.py`. On Windows, run `pythonw kot.py` or build an .exe with the PyInstaller command above. Fonts: Bangers and Rubik, both under the SIL Open Font License (see `zasoby/czcionki`).
