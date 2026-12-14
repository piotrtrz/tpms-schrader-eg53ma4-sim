# TPMS Studio B1

**Studio B1/B2** ma lokalny [profil PROD `tpsim`](../production/). W instrukcji
[secure-device-factory](https://github.com/piotrtrz/secure-device-factory)
ustaw `DEVICE="$HOME/src/tpms-schrader-eg53ma4-sim"`. Do kompilacji potrzebna
jest biblioteka SmartRC z kompilacji DEV (`pio run -d bench -e bench` z katalogu
głównego repozytorium) lub jej katalog wskazany przez `CC1101_DIR`
(ścieżka bezwzględna, commit `de6757ef633b3e626dae5c7835cdb66ab53f9a1d`).
Etykieta PROD zawiera numer `TPSIM-` z 12 cyframi szesnastkowymi MAC i prywatne
hasło Wi-Fi. Urządzenie nie podaje tego hasła przez UART.

Obrazy `Studio_B1.*.bin` przechowywane w Git to archiwalne DEV sprzed zmian
w obsłudze UART i numeru seryjnego. Aby użyć bieżącego DEV, najpierw uruchom
`sh flash-image.sh` w katalogu bench. Skrypt zapisze obrazy i sumy kontrolne
w `../artifacts/studio-dev/`. Stamtąd uruchamiaj poniższe polecenia wgrywania.
Procedura dotyczy tylko niezabezpieczonych prototypów.

> **[Studio B3.3](hardware/B3/README.md)** przyjmuje jeden z dwóch modułów CC1101 od Lewandowskich. RED i BLUE zachowują fabryczną listwę. Pod wybranym radiem przykleja się jedną drukowaną podkładkę 9 × 6 mm. [Przymiar RED i BLUE](hardware/B3/Fit_B3.pdf) · [Pakiet B3](hardware/B3/Studio_B3_order.zip) · [Obudowa B3](case/B3/). Ten sam profil firmware B1.

> **Płytka [B2](hardware/B2/README.md)** ma ochronę ESD, nadzór napięcia i zmienione filtrowanie. [Pakiet B2 do zamówienia](hardware/B2/Studio_B2_order.zip). Dla B2 przewidziano ten sam firmware co dla B1. Poniższe pliki PCB i wycena dotyczą B1.

[Panel demonstracyjny](web/index.html) · [Montaż i przymiar klipsa](Montaz_B1.pdf) · [Schemat](hardware/Schematic.pdf) · [KiCad 10](hardware/Studio.kicad_pro) · [Obudowa ze sprężynką](case/Spring.step)

Prototyp do kontrolowanych prób na stole. Oprogramowanie i dokumentację sprawdzono bez fizycznej płytki. Odbiór przez ECU, zasięg, mechanika i montaż wymagają próby. **Do wyceny i przeglądu DFM.** Bez zamówienia.

## Panel bez elektroniki

Otwórz lokalnie [web/index.html](web/index.html) w przeglądarce. Nie wymaga instalacji, serwera ani dostępu do internetu. Podczas pracy nad panelem uruchom w katalogu bench polecenie `python3 preview.py` i otwórz [demo bez pamięci podręcznej](http://127.0.0.1:8734/). Po zmianach odśwież kartę. W bieżącej wersji pod nagłówkiem „Ciśnienie w czterech kołach” są zawsze cztery pola ciśnienia.

1. Zawsze działają cztery czujniki w kolejności lewy przód, prawy przód, prawy tył, lewy tył. Panel i firmware ignorują wcześniejszy wybór liczby czujników przy odczycie zapisanych ciśnień.
2. Wybierz „Zatrzymaj wysyłkę”. Ustaw osobno ciśnienie od 0 do 5 bar. Działa przecinek i kropka, korekta o 5 kPa oraz przełącznik bar/kPa. Kliknięcie koła wybiera pole. Zapisz ustawienia. W demo trafiają do przeglądarki, na płytce do NVS.
3. Uruchom automatyczne parowanie albo przechodź przez koła ręcznie. Podświetlenie oznacza aktywny krok. Demo odwzorowuje kolejność i czas. Odświeżenie demo symuluje włączenie zasilania i uruchamia cykl 30 s. Demo nie nadaje i nie symuluje wyłączania Wi-Fi. Oprogramowanie ESP utrzymuje stan niezależnie od strony.

## Obsługa stanowiska

**B1 nadaje od razu po włączeniu zasilania.** Przed włączeniem przygotuj izolowane stanowisko z anteną lub właściwym torem pomiarowym. B1 odczytuje z pamięci cztery ID oraz ciśnienia, wysyła pierwszy komplet i powtarza go co 30 s. Na nowej płytce każde koło ma 2,60 bar. Pojedynczy klik w spoczynku nie uruchamia parowania ani nadawania. Przycisk trzymany podczas włączania zasilania trzeba najpierw zwolnić.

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

Każda seria obejmuje trzy ramki. Zmiana kroku zastępuje poprzednią serię. Aby zmienić ustawienia, zatrzymaj wysyłkę w WWW. Sam zapis nie uruchamia transmisji. Po wyłączeniu zasilania stan pracy nie jest zapisywany. Przy kolejnym starcie B1 znów uruchomi cykl, także po zatrzymaniu z WWW.

### Identyfikatory czujników

Ten sam obraz można wgrać na wiele płytek. Przy pierwszym starcie z pustą pamięcią B1 losuje zestaw czterech różnych ID i zapisuje go razem z ciśnieniami w NVS. Reset zachowuje numery. Aktualizacja starszej B1 bez kasowania NVS zachowuje również jej dotychczasowe ID wyliczane z MAC.

Rozwiń **Identyfikatory czujników** w WWW. Po zatrzymaniu transmisji można wpisać osobno sześć cyfr szesnastkowych dla każdego koła (000001–FFFFFE) albo wybrać **Wylosuj cztery nowe ID**. Losowanie zmienia tylko podgląd do chwili wybrania **Zapisz ustawienia**. Panel i firmware odrzucają powtórzenia w obrębie zestawu. Po zmianie ID ponownie sparuj czujniki z odbiornikiem testowym.

Płytki nie wymieniają między sobą list ID. Porównaj zestawy w panelach, jeśli potrzebujesz pewności, że żaden numer się nie powtarza. Wszystkie korzystają z tego samego kanału. Aby ograniczyć nakładanie się ramek, uruchamiaj cykle na sąsiednich stanowiskach w odstępie kilku sekund. Różne ID nie gwarantują odbioru przy jednoczesnej transmisji.

### Wi-Fi i lekki sen

- B1 udostępnia Wi-Fi przez 2 minuty od startu. Połączony klient utrzymuje Wi-Fi i ESP32 w stanie aktywnym bez limitu czasu, nawet po zamknięciu strony. Po rozłączeniu ostatniego klienta zaczyna się nowe odliczanie 2 minut.
- Po upływie tego czasu B1 wyłącza serwer i Wi-Fi. Cykl 30 s trwa dalej, jeśli był włączony. Aby przywrócić WWW, wyłącz i włącz zasilanie. Jeśli potrzebujesz zatrzymać urządzenie bez WWW, odłącz zasilanie.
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

Moduł wykorzystuje [generator ramek](../src/tpms_frame.cpp), [profil](../src/settings.cpp) i [sterownik prototypu](../src/radio.cpp). Dane są syntetyczne. Temperatura 23°C, skala ciśnienia z prototypu 2,73 kPa na jednostkę, nominalna nastawa mocy −10 dBm. Rozdzielczość edycji 1 kPa nie oznacza takiej dokładności w odbiorniku.

Stosuj tylko z własnym izolowanym stanowiskiem i podłączoną anteną lub właściwym torem pomiarowym. B1 nie uruchamia trybu uczenia w ECU, nie ma aktywatora LF ani potwierdzenia zwrotnego. Parowanie to sekwencja bodźców dla stanowiska, a zakończenie testu informuje o przejściu kolejnych kroków. Sprawdź odbiór niezależnie. Projekt nie zastępuje czujników w pojeździe. Zobacz [ograniczenia profilu](../docs/PROTOCOL.md) i [zasady prób](../docs/SAFETY.md).

## Programowanie jak w DPF Monitor A4

[ESP32-C3-WROOM-02-N4](https://documentation.espressif.com/esp32-c3-wroom-02_datasheet_en.pdf) jest lutowany bezpośrednio do PCB. Profil DevKitM w PlatformIO określa parametry kompilacji dla C3 4 MB. USB CDC wyłączone. Zasilanie wyłącznie przez J1 USB-C 5 V. **Nie podłączaj 12 V ani VCC adaptera.**

Pola J3 po prawej mają ten sam footprint, kolejność i odsunięcie jak w A4. Raster 2,54 mm, średnica 2 mm, otwory centrujące 0,50 mm. Oś 3,40 mm od prawej krawędzi. Pin 1 leży 2,20 mm od dołu. Zaprogramuj przed umieszczeniem w obudowie.

| J3 od dołu w widoku z góry | Sygnał | Adapter USB–UART 3,3 V |
|---|---|---|
| 1 kwadrat | GND | GND |
| 2 | EN | reset do masy |
| 3 | B / GPIO9 | BOOT do masy |
| 4 | TX / GPIO21 | RX |
| 5 | RX / GPIO20 | TX |

1. Ustaw klips na niepodłączonej płytce. Sprawdź masę i kolejność. Przy klipsie czteropolowym użyj 2–5 i osobnej masy do minusa stanowiska. Podłącz ograniczone prądowo zasilanie USB. Sprawdź 3,3 V.
2. Przytrzymaj B przy GND, chwilowo połącz EN z GND, zwolnij EN, następnie B. Wgraj przez UART0. Obraz `Studio_B1.factory.bin` zawiera bootloader, partycje, dane startowe i aplikację do zapisu od 0x0. Zapis kasuje wcześniejsze ustawienia w tym obszarze, w tym hasło Wi-Fi, ID i ciśnienia. Polecenia dla esptool 5 z przykładowym portem podano niżej.
3. Zwolnij B, zresetuj przez EN. W aktualnym DEV przytrzymaj NEXT, wyślij `?` w terminalu 115200 8N1 i od razu zwolnij NEXT. Odczytaj i zachowaj SSID i indywidualne losowe hasło 16 znaków. Archiwalny DEV ujawnia hasło po samym `?`. Odłącz zasilanie przed zdjęciem klipsa.
4. Połącz się z siecią `Studio-XXXXXX` (WPA2, jeden klient) i otwórz [panel ESP32](http://192.168.4.1/). Strona jest lokalna, HTTP. Hasło można ponownie odczytać z UART. Połączenie internetowe jest zbędne.

```sh
sha256sum -c Studio_B1.sha256
esptool --chip esp32c3 --port /dev/ttyUSB0 --before no-reset --after no-reset write-flash 0x0 Studio_B1.factory.bin
```

### Aktualizacja B1 z zachowaniem ustawień

Dla działającej B1 z tym samym układem partycji i aktywną aplikacją w app0 użyj `Studio_B1.app.bin` pod adresem `0x10000`. Nie kasuj pamięci flash. W ten sposób pozostawisz NVS, w tym hasło Wi-Fi, ciśnienia i ID. Pełny obraz fabryczny pod adresem `0x0` służy do czystej instalacji.

```sh
sha256sum -c Studio_B1.sha256
esptool --chip esp32c3 --port /dev/ttyUSB0 --before no-reset --after no-reset write-flash 0x10000 Studio_B1.app.bin
```

## Wycena pięciu sztuk

Do JLCPCB użyj razem [Gerberów i wierceń](hardware/JLCPCB/FAB_B1_DFM.zip), [BOM](hardware/JLCPCB/BOM_B1.csv) oraz [CPL](hardware/JLCPCB/CPL_B1.csv). Laminat FR-4, 44,5 × 30 mm, dwie warstwy, 1,6 mm, montaż z góry. Wyceń Economic, 21 SMD w 12 pozycjach. J3 pozostaje pusty. W J1 sprawdź lutowanie przewlekanych łapek ekranu. Nie dodawaj ANT1 do montażu maszynowego.

[Szacunek dla pięciu sztuk](hardware/Estimate_5.csv) z 13.12.2026 wynosi **55,98 USD, około 11,20 USD za sztukę**. To kalkulacja z cen katalogowych. Brakuje potwierdzenia kwoty w koszyku. Nie obejmuje dostaw z JLCPCB i LCSC, podatków, wydruku obudów ani wyposażenia stanowiska.

| Składnik | USD za 5 szt. |
|---|---:|
| [Elementy w JLCPCB](hardware/Cost_5.csv) ze stratami i minimami według [katalogu](hardware/prices.json) | 30,64 |
| [PCB dwuwarstwowe, od](https://jlcpcb.com/blog/flexible-pcb-cost) | 2,00 |
| Przygotowanie montażu i szablon | 9,71 |
| Cztery podajniki Extended po 3,07 USD, bez zwolnień | 12,28 |
| Montaż SMT przy założeniu ok. 100 połączeń na płytkę | 0,80 |
| [Pięć anten luzem w LCSC](https://www.lcsc.com/product-detail/C55084675.html) | 0,55 |

[Cennik JLCPCB Economic](https://jlcpcb.com/help/article/pcb-assembly-price) podaje stawki jednostkowe. Końcowa cena zależy od liczby naliczonych lutów, zwolnień z opłat za podajniki, panelizacji i ewentualnych dopłat za lutowanie łapek USB-C lub inspekcję RTG. Sprawdź te pozycje w wycenie przed zamówieniem.

[Moduł Ebyte z CC1101](https://jlcpcb.com/partdetail/C2965513) kosztował 2,5044 USD, [sam układ TI](https://jlcpcb.com/partdetail/C29953) 1,9539 USD. Różnica dla pięciu sztuk to 2,75 USD przed doliczeniem kwarcu, [dopasowania RF](https://www.ti.com/lit/ds/symlink/cc1101.pdf), montażu i pomiarów. Dla tej serii wybrałem moduł SMD. Nie ma płytki stykowej, listew ani połączeń przewodowych między U1 i U3. Stabilizator [AP2112K](https://www.diodes.com/datasheet/download/AP2112.pdf) ma wydajność znamionową 600 mA. Na próbce trzeba sprawdzić temperaturę i zapad napięcia przy jednoczesnej pracy Wi-Fi i radia.

### Kontrola pozycji w JLCPCB

Wczytaj [CPL B1](hardware/JLCPCB/CPL_B1.csv) razem z dotychczasowym BOM. Jeśli w starym podglądzie U1 miał Mid Y −84,000 mm, zastąp listę pozycji. Nie dodawaj ponownie poniższych korekt w edytorze. Wszystkie 21 elementów pozostaje w montażu JLCPCB, w tym SW1, J1 i U2. ANT1 dolutuj ręcznie.

| Element | Mid X / Mid Y w mm | Obrót CPL | Widok z góry z USB na dole |
|---|---|---:|---|
| U1 C2934560 | 134,000 / −87,100 | 0° | Oba rzędy po 9 wyprowadzeń na padach, antena wystaje ok. 6 mm ponad górną krawędź PCB. |
| U2 C51118 | 110,800 / −106,800 | 270° | Trzy piny po lewej, dwa po prawej. Pin 1 u góry po lewej. |
| U3 C2965513 | 110,150 / −91,700 | 180° | IPX u góry po prawej, pin 1 u góry po lewej, 11 wyprowadzeń po każdej stronie. |
| J1 C2988369 | 122,250 / −106,025 | 0° | Gniazdo skierowane w dół. Dwa kołki w otworach i cztery łapki w szczelinach. |

Współrzędne bazują na środkach pól z bibliotek EasyEDA dla wskazanych kodów części. Dla U1 punktem odniesienia jest środek rzędów padów. Biblioteka uwzględnia już przesunięcie korpusu o 3,1 mm. Dla U3 odległość pierwszego padu od początku biblioteki wynosi 8,5 mm, w KiCad 9 mm. Dla J1 rząd styków znajduje się odpowiednio 2,4 i 3,725 mm od początku. [Dodatnie kąty CPL](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) oznaczają obrót przeciwny do ruchu wskazówek zegara.

Sprawdź jeszcze D1 katodą do góry i SW1 stykami po bokach. W podglądzie 2D porównaj wyprowadzenia z polami, a w 3D położenie anteny i gniazda z obrysem PCB. Przed produkcją potwierdź dopasowanie w JLCPCB, w tym szyny technologiczne i pola pasty. [JLCPCB opisuje różnice orientacji bibliotek](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2).

[Dokumentacja Ebyte, rozdział 3.2](https://datasheet.lcsc.com/datasheet/pdf/63b1f8011a51eb43ce3099b13025400a.pdf?productCode=C5844213) obejmuje oba rozmiary. Dla U3 użyto 14 × 20 mm, 22 pola. Przed produkcją zatwierdź footprint z dostawcą, zwłaszcza że wymiary dotyczą serii modułów.

## Antena i obudowa

![Obudowa ze sprężynką, widok od strony USB-C bez elektroniki](case/Spring.png)

- **Podstawowa** — [MyAntenna AILM005](https://www.lcsc.com/product-detail/C55084675.html), [lista pięciu sztuk do LCSC](hardware/ANT1_LCSC_5.csv). Jedyny luźny element do dolutowania. LCSC podaje minimum 5 szt. i cenę 0,1097 USD/szt. dla tego progu w sprawdzonym widoku. W tej wersji nie trzeba dokupować części w TME. [ANT-433-HETH z katalogu TME](https://www.tme.eu/Document/bbaea419edebd1d373300489398790ad/ANT-433-HETH.pdf) ma drut 1,3 mm, za gruby do ANT1.
- [Rysunek anteny, s. 6](https://datasheet.lcsc.com/datasheet/pdf/7f8951af9b0e9709060472c8b04529c7.pdf?productCode=C55084675) podaje długość 24,6 mm, średnicę 5 mm i drut 0,5 mm. Krótki koniec wchodzi od góry w otwór ANT1 Ø0,85 mm w punkcie (16,95, 1,05) mm. Zwój równolegle do laminatu, skierowany na zewnątrz ku górze rysunku. Lutuj od spodu. Sprawdź zwilżenie krótkiej końcówki w metalizowanym otworze. Pozostaw IPX wolne.
- **Opcja SMA** — zamiast ANT1 zastosuj przewód z IPX na gniazdo SMA w przeciwległej ściance, przesunięte względem USB, w osi x = 6 mm. [Lista wariantów](hardware/THT_B1.csv) i [opcjonalny import TME](hardware/TME_SMA_opcja_5.csv) obejmują [przewód](https://www.tme.eu/pl/details/ipex-sma-150/kable-polaczeniowe-koncentryczne/onteck/) i [antenę SMA](https://www.tme.eu/pl/details/ant-433-cw-qw-sma/anteny-rf/linx-technologies-te-connectivity/). Można wykorzystać zgodną antenę z prototypu. Zweryfikuj obecność gwintu panelowego, nakrętkę i otwór Ø6,7 mm przed zakupem. Sprawdź też połączenie wyjścia ANT z IPX w dostarczonym module. Nie montuj dwóch anten jednocześnie.
- [Korpus](case/Spring.stl) i [pokrywa](case/Spring_Lid.stl) do przymiarki, 49 × 59,55 × 16,2 mm. Obudowa ma kształt prostopadłościanu z lekko zaokrąglonymi narożnikami. Sprężynka w całości mieści się za prostą tylną ścianką. [Opcja SMA](case/SMA.step) ma własny [korpus](case/SMA.stl) i [pokrywę](case/SMA_Lid.stl), 49 × 42,6 × 16,2 mm bez gwintu. Modele STEP zawierają uproszczone bryły części. Wymiary złączy, docisk i sprężystość wymagają próbnego wydruku. [Źródło parametryczne](case/case.py) dla build123d 0.14.
- USB-C jest pośrodku przedniej ścianki i PCB (x = 22,25 mm od lewej krawędzi PCB). Przycisk NEXT na pokrywie jest po prawej (x = 33,75 mm), LED po jego lewej (x = 28,75 mm). Współrzędne dotyczą widoku z góry z USB skierowanym w dół.
- Bez śrub w PCB. Wsuń J1 w wycięcie, ułóż laminat między prowadnicami, sprawdź osadzenie przy tylnych ogranicznikach. Pod SW1 jest słupek podpierający. Pokrywa ma zatrzaski i jeden elastyczny języczek NEXT z ogranicznikiem ugięcia. Prześwit popychacza 0,25 mm jest założeniem. Sprawdź brak stałego nacisku, powrót po zwolnieniu i pełne wsunięcie wtyku. J1 wystaje nominalnie 1,025 mm za PCB i pozostaje 1,225 mm za zewnętrzną płaszczyzną ścianki. Antena U1 wystaje 6 mm za PCB wewnątrz plastikowej obudowy. Unikaj metalizowanego filamentu.
- Na izolowanym stanowisku porównaj odbiór w odległości 1, 3 i 5 m, w kilku orientacjach, z obudową i bez. Zapisz liczbę poprawnie odebranych kroków na 10 prób dla każdego położenia. Cel 3 m, dodatkowo próba 5 m. Rzeczywisty zasięg nie jest jeszcze znany i może przekraczać 5 m.

## Odtworzenie kontroli

W katalogu `bench` uruchom `sh tests/run.sh` (C++17) oraz `node tests/browser.cjs` (Puppeteer 25.16). Testy obejmują stałą kolejność czterech kół, ciśnienia przekazywane do rzeczywistego kodera, sterowanie, zatrzymanie, timeout, błąd nadajnika, zapis, telefon i symulowane API. `sh flash-image.sh` buduje obraz przez PlatformIO, bez podłączania sprzętu. `bash hardware/check.sh` wymaga KiCad CLI 10 i Pythona 3.11+. Ponawia [ERC](hardware/checks/ERC.txt), [DRC i porównanie schematu](hardware/checks/DRC.txt), generuje dokumentację oraz pliki wyceny. Używa zapisanego katalogu cen. Oryginalny program dla ESP32-S2 pozostaje osobnym projektem w katalogu nadrzędnym.
