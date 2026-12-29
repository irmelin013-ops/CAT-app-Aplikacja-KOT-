# KOT w Microsoft Store: krok po kroku

Paczkę MSIX buduje GitHub Actions na serwerze z Windowsem, więc nie potrzebujesz własnego Windowsa ani Windows SDK. Wszystko da się zrobić z przeglądarki, także na telefonie.

## 1. Konto deweloperskie (raz)

1. Wejdź na storedeveloper.microsoft.com, kliknij „Get started for free” i wybierz **Individual developer**.
2. Potwierdź tożsamość dowodem i selfie.
3. Wpisz **nazwę wydawcy** (do 50 znaków). To ją zobaczą klienci, a po rejestracji nie da się jej zmienić.

## 2. Rezerwacja nazwy

1. W Partner Center: **Apps and games → New product → MSIX or PWA app**.
2. Zarezerwuj nazwę, na przykład „KOT – chamski strażnik przerw” (więcej propozycji w `store/OPIS.md`).

## 3. Dane tożsamości paczki

W produkcie otwórz **Product management → Product identity** i skopiuj trzy wartości:

- `Package/Identity/Name`
- `Package/Identity/Publisher` (zaczyna się od `CN=`)
- `Package/Properties/PublisherDisplayName`

## 4. Budowa paczki na GitHubie

1. W repozytorium wejdź w **Actions → KOT dla Microsoft Store (MSIX) → Run workflow**.
2. Wklej trzy wartości z kroku 3, a w `display_name` wpisz zarezerwowaną nazwę. Wersję przy pierwszym wydaniu zostaw jako `1.0.0.0`.
3. Kliknij **Run workflow** i poczekaj kilka minut, aż przebieg zmieni kolor na zielony.
4. Otwórz przebieg i na dole w **Artifacts** pobierz `KOT-msix`. To ZIP z plikiem `KOT.msix` w środku.

## 5. Zgłoszenie do Store

W Partner Center kliknij **Start submission** i wypełnij kolejno:

1. **Pricing and availability**: rynki i cena.
2. **Properties**: kategoria „Productivity”, link do polityki prywatności z `store/OPIS.md`.
3. **Age ratings**: ankieta IARC, odpowiadaj zgodnie z uwagami w `store/OPIS.md`.
4. **Packages**: wgraj `KOT.msix`.
5. **Store listings**: dla polskiego i angielskiego wklej teksty z `store/OPIS.md`, a zrzuty weź z `store/zrzuty`.
6. **Submission options**: wklej notatki dla certyfikacji z `store/OPIS.md`.
7. **Submit for certification**. Sprawdzanie trwa zwykle do trzech dni roboczych.

## Aktualizacje

Zmień kod, uruchom workflow jeszcze raz z wyższą wersją (na przykład `1.0.1.0`, zawsze z zerem na końcu) i wgraj nową paczkę w nowym zgłoszeniu.

## Co działa inaczej w wersji ze Store

- **Autostart** to zadanie startowe Windowsa, włączone od pierwszego uruchomienia. Wyłącza się je w **Ustawienia → Aplikacje → Uruchamianie**, więc w oknie ustawień KOTA nie ma przełącznika.
- **Podpis**: Microsoft podpisuje paczkę sam, więc znika ostrzeżenie SmartScreen o nieznanym pliku.

## Test na własnym Windowsie (opcjonalnie)

Paczka z GitHub Actions nie jest jeszcze podpisana, więc zainstaluje ją dopiero Store. Do testu na własnym Windowsie włącz tryb dewelopera (**Ustawienia → System → Dla deweloperów**). Potem, z zainstalowanym Pythonem i Windows SDK, zbuduj KOTA poleceniem z głównego README w trybie `--onedir`, uruchom `msix\zbuduj_msix.ps1` z dowolnymi wartościami tożsamości i zarejestruj gotowy układ w PowerShellu:

```
Add-AppxPackage -Register .\out\layout\AppxManifest.xml
```

KOT pojawi się w menu Start, tak jak po instalacji ze Store. Odinstalujesz go zwyczajnie, z menu Start.
