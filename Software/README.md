# Studio B3.3 na ESP32-C3

Dla WEMOS S2 Mini z USB-C użyj [instrukcji prototypu](../Dokumentacja/S2Mini/README.md) i profilu `pio run -e s2mini`. Ten wariant sprawdza CC1101 przy starcie i czeka na polecenie wysyłki. Opis poniżej dotyczy C3.

## Kompilacja i testy

Polecenia uruchom z katalogu `Software/`. PlatformIO 6.1.18 pobiera sterownik SmartRC wskazany w [konfiguracji](platformio.ini).

```sh
sh tests/run.sh
pio test -e native
sh flash-image.sh
```

Skrypt tworzy obrazy DEV i sumy kontrolne w `../artifacts/studio-dev/`. Nie podłącza się do urządzenia. Do testów modelu potrzebny jest kompilator C++17. Test panelu uruchom przez `node tests/browser.cjs` z Puppeteer 25.16. Pełny zestaw z dekoderem rtl_433 uruchom przez `bash tools/check_all` lub z katalogu głównego przez `docker build -t tpms-studio .` i `docker run --rm tpms-studio`.

## Produkcja

Studio ma lokalny [profil PROD `tpsim`](../production/). W instrukcji
[secure-device-factory](https://github.com/piotrtrz/secure-device-factory)
ustaw `DEVICE="$HOME/src/tpms-schrader-eg53ma4-sim"`. Do kompilacji potrzebna
jest biblioteka SmartRC z kompilacji DEV (`pio run -d Software -e bench` z katalogu
głównego repozytorium) lub jej katalog wskazany przez `CC1101_DIR`
(ścieżka bezwzględna, commit `de6757ef633b3e626dae5c7835cdb66ab53f9a1d`).
Etykieta PROD zawiera numer `TPSIM-` z 12 cyframi szesnastkowymi MAC i prywatne
hasło Wi-Fi. Urządzenie nie podaje tego hasła przez UART.

## Panel bez elektroniki

Otwórz lokalnie [web/index.html](web/index.html) w przeglądarce. Nie wymaga instalacji, serwera ani dostępu do internetu. Podczas pracy nad panelem uruchom w katalogu `Software/` polecenie `python3 preview.py` i otwórz [demo bez pamięci podręcznej](http://127.0.0.1:8734/). Po zmianach odśwież kartę. W bieżącej wersji pod nagłówkiem „Ciśnienie w czterech kołach” są zawsze cztery pola ciśnienia.

1. Zawsze działają cztery czujniki w kolejności lewy przód, prawy przód, prawy tył, lewy tył. Panel i firmware ignorują wcześniejszy wybór liczby czujników przy odczycie zapisanych ciśnień.
2. Wybierz „Zatrzymaj wysyłkę”. Ustaw osobno ciśnienie od 0 do 5 bar. Działa przecinek i kropka, korekta o 5 kPa oraz przełącznik bar/kPa. Kliknięcie koła wybiera pole. Zapisz ustawienia. W demo trafiają do przeglądarki, na płytce do NVS.
3. Uruchom automatyczne parowanie albo przechodź przez koła ręcznie. Podświetlenie oznacza aktywny krok. Demo odwzorowuje kolejność i czas. Odświeżenie demo symuluje włączenie zasilania i uruchamia cykl 30 s. Demo nie nadaje i nie symuluje wyłączania Wi-Fi. Oprogramowanie ESP utrzymuje stan niezależnie od strony.

## Obsługa stanowiska

**Studio nadaje od razu po włączeniu zasilania.** Przed włączeniem przygotuj izolowane stanowisko z anteną lub właściwym torem pomiarowym. Studio odczytuje z pamięci cztery ID oraz ciśnienia, wysyła pierwszy komplet i powtarza go co 30 s. Na nowej płytce każde koło ma 2,60 bar. Pojedynczy klik w spoczynku nie uruchamia parowania ani nadawania. Przycisk trzymany podczas włączania zasilania trzeba najpierw zwolnić.

| Sterowanie | Działanie |
|---|---|
| Przytrzymaj NEXT przez 5 s w dowolnym trybie lub wybierz „Parowanie” w WWW w spoczynku | Parowanie ręczne zawsze zaczyna się od lewego przodu z nowym limitem 60 s. Zwolnienie przycisku nie zmienia koła. |
| Krótko naciśnij NEXT podczas parowania ręcznego lub wybierz „Następne koło” | Urządzenie przechodzi do następnego koła, wysyła jego serię od razu i powtarza co 2 s. |
| Na ostatnim kole krótko naciśnij NEXT lub wybierz „Włącz cykl 30 s” | Kończy parowanie. Pierwszy komplet czterech kół zostanie wysłany po 30 s, kolejne co 30 s. |
| „Automatyczne parowanie” w WWW | Jeden przebieg automatyczny, 6 s na koło. Urządzenie wraca do spoczynku po 24 s. |
| „Zatrzymaj wysyłkę” lub „Przerwij” w WWW | Zatrzymuje cykl lub parowanie. Trwająca ramka może dobiec końca. Przytrzymanie NEXT od 1,5 s do poniżej 5 s nie ma przypisanej akcji. |
| „Włącz cykl 30 s” w spoczynku | Wysyła zapisany komplet od razu i powtarza go co 30 s. |
| Pięć szybkich kliknięć w 5 s w spoczynku lub podczas pracy cyklicznej | Zmienia wyłącznie sygnalizację LED. |

**Parowanie czterech kół.** Przytrzymaj NEXT przez 5 s, aby rozpocząć od lewego przodu. Kolejne trzy kliknięcia wybierają prawy przód, prawy tył i lewy tył. Po sprawdzeniu odbioru ostatniego koła kliknij jeszcze raz, aby włączyć cykl.

**Limit 60 s dotyczy całego parowania ręcznego** od pierwszej wysyłki. Zmiana koła nie przedłuża tego czasu. Jeśli zabraknie końcowego kliknięcia, po minucie urządzenie przestaje nadawać. Panel pokazuje czas do zakończenia parowania lub kolejnego kompletu.

Każda seria obejmuje trzy ramki. Zmiana kroku zastępuje poprzednią serię. Aby zmienić ustawienia, zatrzymaj wysyłkę w WWW. Sam zapis nie uruchamia transmisji. Po wyłączeniu zasilania stan pracy nie jest zapisywany. Przy kolejnym starcie Studio znów uruchomi cykl, także po zatrzymaniu z WWW.

### Identyfikatory czujników

Ten sam obraz można wgrać na wiele płytek. Przy pierwszym starcie z pustą pamięcią Studio losuje zestaw czterech różnych ID i zapisuje go razem z ciśnieniami w NVS. Reset zachowuje numery.

Rozwiń **Identyfikatory czujników** w WWW. Po zatrzymaniu transmisji można wpisać osobno sześć cyfr szesnastkowych dla każdego koła (000001–FFFFFE) albo wybrać **Wylosuj cztery nowe ID**. Losowanie zmienia tylko podgląd do chwili wybrania **Zapisz ustawienia**. Panel i firmware odrzucają powtórzenia w obrębie zestawu. Po zmianie ID ponownie sparuj czujniki z odbiornikiem testowym.

Płytki nie wymieniają między sobą list ID. Porównaj zestawy w panelach, jeśli potrzebujesz pewności, że żaden numer się nie powtarza. Wszystkie korzystają z tego samego kanału. Aby ograniczyć nakładanie się ramek, uruchamiaj cykle na sąsiednich stanowiskach w odstępie kilku sekund. Różne ID nie gwarantują odbioru przy jednoczesnej transmisji.

### Wi-Fi i lekki sen

- Studio udostępnia Wi-Fi przez 2 minuty od startu. Połączony klient utrzymuje Wi-Fi i ESP32 w stanie aktywnym bez limitu czasu, nawet po zamknięciu strony. Po rozłączeniu ostatniego klienta zaczyna się nowe odliczanie 2 minut.
- Po upływie tego czasu Studio wyłącza serwer i Wi-Fi. Cykl 30 s trwa dalej, jeśli był włączony. Aby przywrócić WWW, wyłącz i włącz zasilanie. Jeśli potrzebujesz zatrzymać urządzenie bez WWW, odłącz zasilanie.
- Po wyłączeniu Wi-Fi ESP32 może przechodzić w lekki sen między seriami oraz w spoczynku. Timer budzi procesor przed kolejną wysyłką lub błyskiem LED. NEXT wybudza go niezależnie od timera i zachowuje swoją funkcję. Nie włącza Wi-Fi. Podczas parowania, obsługi przycisku, potwierdzania zmiany LED i przy błędzie radia ESP32 pozostaje aktywny.
- Przed snem procesora firmware usypia też CC1101. Na płytce trzeba jeszcze sprawdzić pobór prądu, wybudzanie przyciskiem, rytm LED i odbiór pierwszej ramki po każdym wybudzeniu.

### Dioda LED

W panelu WWW wybierz ustawienie w sekcji **Dioda LED**. Zmiana działa od razu, również podczas testu. ESP32 zapisuje ją osobno w pamięci NVS. W demonstracji wybór zapisuje przeglądarka.

- **Normalnie** to ustawienie fabryczne. W spoczynku i cyklu dioda błyska przez 60 ms co 2,4 s, a początek kompletu rozpoczyna rytm od nowa. Przy parowaniu pokazuje od jednego do czterech błysków według numeru koła. Przy błędzie CC1101 świeci stale.
- **Tylko start** pozwala na sygnalizację przez pierwsze 30 sekund od włączenia zasilania. Późniejsze otwarcie panelu lub rozpoczęcie testu nie wznawia odliczania.
- **Wyłączona** wygasza diodę także podczas parowania i przy błędzie radia. Stan testu nadal widać w panelu.

Pięć krótkich kliknięć NEXT w ciągu 5 s przełącza „Normalnie” i „Tylko start”. Czas liczymy od wciśnięcia przy pierwszym kliknięciu do zwolnienia przy piątym. Potwierdzenie pojawia się po zapisie, nawet gdy od włączenia upłynęło już 30 s.

- **Dwa błyski** oznaczają „Tylko start”. Odliczanie nadal biegnie od włączenia zasilania.
- **Trzy błyski** oznaczają „Normalnie”. Ten sam tryb włączy gest, jeśli wcześniej w WWW wybrano „Wyłączona”.

Podczas parowania krótkie kliknięcia obsługują wyłącznie kolejne kroki. Zmiana LED nie uruchamia ani nie powtarza wysyłki.

### Profil stanowiskowy

Moduł wykorzystuje [generator ramek](src/tpms_frame.cpp), [profil](src/settings.cpp) i [sterownik prototypu](src/radio.cpp). Dane są syntetyczne. Temperatura 23°C, skala ciśnienia z prototypu 2,73 kPa na jednostkę, nominalna nastawa mocy −10 dBm. Rozdzielczość edycji 1 kPa nie oznacza takiej dokładności w odbiorniku.

Stosuj tylko z własnym izolowanym stanowiskiem i podłączoną anteną lub właściwym torem pomiarowym. Studio nie uruchamia trybu uczenia w ECU, nie ma aktywatora LF ani potwierdzenia zwrotnego. Parowanie to sekwencja bodźców dla stanowiska, a zakończenie testu informuje o przejściu kolejnych kroków. Sprawdź odbiór niezależnie. Projekt nie zastępuje czujników w pojeździe. Zobacz [ograniczenia profilu](../Dokumentacja/PROTOCOL.md) i [zasady prób](../Dokumentacja/SAFETY.md).

## Programowanie DEV

Tylko dla niezabezpieczonych prototypów. Po kompilacji przejdź z katalogu `Software/` do `../artifacts/studio-dev/`. Stamtąd uruchamiaj polecenia esptool.

[ESP32-C3-WROOM-02-N4](https://documentation.espressif.com/esp32-c3-wroom-02_datasheet_en.pdf) jest lutowany bezpośrednio do PCB. Profil DevKitM w PlatformIO określa parametry kompilacji dla C3 4 MB. USB CDC wyłączone. Zasilanie wyłącznie przez J1 USB-C 5 V. **Nie podłączaj 12 V ani VCC adaptera.**

Pola J3 znajdują się po prawej stronie płytki. Raster 2,54 mm, średnica 2 mm, otwory centrujące 0,50 mm. Oś 3,40 mm od prawej krawędzi. Pin 1 leży 2,20 mm od dołu. Zaprogramuj przed umieszczeniem w obudowie.

| J3 od dołu w widoku z góry | Sygnał | Adapter USB–UART 3,3 V |
|---|---|---|
| 1 kwadrat | GND | GND |
| 2 | EN | reset do masy |
| 3 | B / GPIO9 | BOOT do masy |
| 4 | TX / GPIO21 | RX |
| 5 | RX / GPIO20 | TX |

1. Ustaw klips na niepodłączonej płytce. Sprawdź masę i kolejność. Przy klipsie czteropolowym użyj 2–5 i osobnej masy do minusa stanowiska. Podłącz ograniczone prądowo zasilanie USB. Sprawdź 3,3 V.
2. Przytrzymaj B przy GND, chwilowo połącz EN z GND, zwolnij EN, następnie B. Wgraj przez UART0. Obraz `Studio_B3.factory.bin` zawiera bootloader, partycje, dane startowe i aplikację do zapisu od 0x0. Zapis kasuje wcześniejsze ustawienia w tym obszarze, w tym hasło Wi-Fi, ID i ciśnienia. Polecenia dla esptool 5 z przykładowym portem podano niżej.
3. Zwolnij B, zresetuj przez EN. W aktualnym DEV przytrzymaj NEXT, wyślij `?` w terminalu 115200 8N1 i od razu zwolnij NEXT. Odczytaj i zachowaj SSID i indywidualne losowe hasło 16 znaków. Odłącz zasilanie przed zdjęciem klipsa.
4. Połącz się z siecią `Studio-XXXXXX` (WPA2, jeden klient) i otwórz [panel ESP32](http://192.168.4.1/). Strona jest lokalna, HTTP. Hasło można ponownie odczytać z UART. Połączenie internetowe jest zbędne.

```sh
sha256sum -c Studio_B3.sha256
esptool --chip esp32c3 --port /dev/ttyUSB0 --before no-reset --after no-reset write-flash 0x0 Studio_B3.factory.bin
```

### Aktualizacja Studio z zachowaniem ustawień

Dla działającej płytki z tym samym układem partycji i aktywną aplikacją w app0 użyj `Studio_B3.app.bin` pod adresem `0x10000`. Nie kasuj pamięci flash. W ten sposób pozostawisz NVS, w tym hasło Wi-Fi, ciśnienia i ID. Pełny obraz fabryczny pod adresem `0x0` służy do czystej instalacji.

```sh
sha256sum -c Studio_B3.sha256
esptool --chip esp32c3 --port /dev/ttyUSB0 --before no-reset --after no-reset write-flash 0x10000 Studio_B3.app.bin
```
