# KOT w Microsoft Store: teksty do Partner Center

Wszystko do skopiowania w Partner Center. Pola i limity odpowiadają stronie „Store listing”.

## Nazwa aplikacji (rezerwacja)

Pierwszy wybór: **KOT – chamski strażnik przerw**. Gdyby była zajęta: „KOT – Break Enforcer” albo „KOT: kot od przerw”. Tę samą nazwę wpisujesz potem w polu `display_name` w GitHub Actions.

---

## Polski (pl-PL)

### Krótki opis

Strażnik przerw z charakterem. KOT liczy w rogu ekranu Twoją prawdziwą pracę, a kiedy przesadzisz, przejmuje cały ekran: miauczy, pokazuje grubego kota ze środkowym palcem i rzuca chamskim cytatem. Odpocznij albo podaj hasło, ale kot to zapamięta.

### Opis

Siedzisz przy komputerze od trzech godzin i nawet tego nie zauważyłaś? KOT zauważył.

KOT to strażnik przerw, który nie prosi grzecznie. W rogu ekranu odlicza czas do przerwy, a kiedy minie, przejmuje cały ekran: miauczy męskim głosem, pokazuje grubego kota ze środkowym palcem i rzuca losowym, bezczelnym cytatem w stylu „Rusz dupę. Dosłownie. Ona też potrzebuje krążenia.”. Przerwa kończy się budzikiem i możesz wracać do pracy.

Liczy się tylko prawdziwa praca. Po minucie bez ruchu myszy i klawiatury zegar staje. Jeśli odejdziesz od komputera na tyle, ile trwa przerwa, KOT uzna, że przerwę już masz, i zacznie liczyć od zera.

Przy pierwszym uruchomieniu ustawiasz czas pracy, czas przerwy i dwa hasła. Hasłem przerwy skrócisz przerwę w wyjątkowej sytuacji, ale w nagrodę dostaniesz wściekłego kota i cytat o pracoholizmie. Tajne hasło otwiera ustawienia i pozwala uśpić kota do następnego uruchomienia systemu.

KOT nie zbiera żadnych danych. Nic nie wysyła, nie ma kont ani reklam i nie podsłuchuje klawiszy. Pyta tylko Windows, ile sekund minęło od ostatniego ruchu.

Uwaga: KOT jest chamski z założenia. Grafiki zawierają wulgarny gest i przekleństwa.

### Funkcje (każda w osobnym polu)

- Liczy tylko prawdziwą pracę: minuta bez myszy i klawiatury zatrzymuje zegar
- Licznik czasu do przerwy w rogu ekranu
- Pełnoekranowa przerwa z kotem, miauczeniem i losowym chamskim cytatem
- Hasło do skrócenia przerwy, za które płaci się wściekłym kotem
- Tajne hasło do ustawień i wyłączenia kota
- Własne czasy pracy i przerwy
- Własne obrazki i dźwięki
- Startuje razem z Windowsem
- Zero zbierania danych: wszystko zostaje na Twoim komputerze

### Słowa kluczowe (do 7)

przerwa, przypomnienie o przerwie, kot, pomodoro, zdrowie przy komputerze, pracoholizm, timer

---

## English (en-US)

### Short description

A break reminder with attitude. KOT counts your real working time in the corner of the screen, and when you overdo it, it takes over the whole screen: it meows, shows a fat cat giving you the finger and throws a rude quote at you. Rest, or type the password, but the cat will remember.

### Description

Been at your desk for three hours without noticing? KOT noticed.

KOT ("cat" in Polish) is a break enforcer that doesn't ask nicely. It counts down to your next break in the corner of the screen. When time is up, it takes over the whole screen: a deep male meow, a fat cat giving you the finger and a random cheeky quote. An alarm sound ends the break, and you can get back to work.

Only real work counts. After a minute without mouse or keyboard input the clock stops. Step away for as long as a break lasts and KOT knows you've already had one, so it starts from zero.

On first launch you set your work time, break time and two passwords. The break password cuts a break short in an emergency, but you pay for it with an angry cat and a quote about workaholism. The secret password opens the settings and lets you put the cat to sleep until the next system start.

KOT collects no data. It sends nothing, has no accounts or ads, and does not log keystrokes. It only asks Windows how many seconds have passed since the last input.

Note: KOT is rude on purpose. The images contain an obscene gesture and swear words. The quotes are in Polish.

### Features

- Counts only real work: a minute without mouse or keyboard input stops the clock
- Countdown to the next break in the corner of the screen
- Full-screen break with a cat, a meow and a random rude quote
- Break password that summons an angry cat
- Secret password for settings and deactivation
- Your own work and break times
- Your own images and sounds
- Starts with Windows
- Zero data collection: everything stays on your computer

### Search terms (up to 7)

break reminder, break timer, cat, pomodoro, eye strain, workaholic, screen break

---

## Notatki dla certyfikacji (Submission options > Notes for certification)

Wklej po angielsku, bo testerzy czytają po angielsku:

```
KOT is a break reminder that intentionally covers the whole screen during a break. This is the core feature and is described in the listing.

How to test:
1. On first launch a settings window appears. Set short times for testing (work: 1 minute, break: 1 minute) and two passwords, e.g. break password "kot" and secret password "duch". Click "Zapisz" (Save).
2. A countdown appears in the bottom-right corner. Move the mouse; the clock only runs while the user is active (idle detection via GetLastInputInfo, no keyboard hooks).
3. When the work time is up, the full-screen break appears. It ends automatically when the break time is over.
4. To end a break early: double-click anywhere on the break screen or press Ctrl+Shift+K, then enter the break password.
5. To open settings or deactivate the app: open the same password box and enter the secret password. The settings window has a "Dezaktywuj kota" (Deactivate) button.

The app uses a startup task (windows.startupTask) so it starts after sign-in; users can turn it off in Settings > Apps > Startup.
The app collects no personal data and makes no network connections. All settings are stored locally.
UI and quotes are in Polish; the images contain an obscene gesture and the words "FUCK YOU" as part of the app's humour.
```

## Klasyfikacja wiekowa (ankieta IARC)

Odpowiadaj zgodnie z prawdą: grafiki pokazują wulgarny gest (środkowy palec) i napisy z przekleństwem, a cytaty są dosadne, ale bez przemocy, seksu i hazardu. Spodziewaj się klasyfikacji w okolicach PEGI 12–16. Lepiej zawyżyć niż zaniżyć, bo zaniżona ocena to częsty powód odrzucenia.

## Prywatność

Pole „Privacy policy URL”: link do pliku `PRIVACY.md` w repozytorium:
https://github.com/irmelin013-ops/CAT-app-Aplikacja-KOT-/blob/main/PRIVACY.md

## Zrzuty ekranu

Folder `store/zrzuty`: ekran przerwy, wściekły kot po haśle i okno ustawień, wszystkie co najmniej 1366×768.

## Cena

Decyzja należy do Ciebie. Darmowy KOT zbierze więcej pobrań i opinii. Płatny, za jednorazową, niewielką kwotę, sprawdzi, czy ktoś za niego zapłaci. Cenę możesz zmienić później.
