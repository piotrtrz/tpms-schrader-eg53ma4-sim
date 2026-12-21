# S2 Mini na płytce 50 × 70 mm

[Dwa krótsze warianty z USB-C przy ściance](../S2Kompakt/README.md) mają osobne rysunki lutowania i pliki STL.

**Bez cięcia.** Zamontuj oba moduły od razu. USB-C jest na dole, SMA u góry, a suwak po prawej naciska „0”. Otwór przy USB odsłania niebieską diodę „15”. Antenę można odkręcić przy zamkniętej obudowie.

[Plan montażu i lutowania](Montaz.svg) · [STL i model parametryczny](../../Obudowa/S2Mini/) · [Oprogramowanie](../../Software/platformio.ini)

Tylko do prób na izolowanym stanowisku. Symulowane ciśnienia mogą ukryć rzeczywistą awarię. Nie używaj w samochodzie. [Ograniczenia](../SAFETY.md). Profil **s2mini** uruchamia Wi-Fi i sprawdza radio, pozostawiając wysyłkę CC1101 wyłączoną do czasu polecenia. Profil B3 na C3 nadal nadaje po zasileniu.

![Rozmieszczenie modułów i widok od strony lutów](Montaz.svg)

## Co przygotować

- Z fotografii — jednostronna płytka z osobnymi polami 18 × 24, WEMOS S2 Mini v1.0.0, niebieski E07-M1101D 433M V2.0 z wlutowaną listwą 2 × 4 i anteną SMA.
- Dwie proste listwy męskie 1 × 8, raster 2,54 mm, izolator wysoki na 2,54 mm, sześć odcinków cienkiego izolowanego przewodu, lut i kabel USB-C z transmisją danych. Wysokie gniazda zmienią wysokość przycisku.
- Cztery wkręty do tworzywa 2,5 × 12 mm z łbem płaskim od spodu, bez stożka. Wkręty biegną poza PCB. Nie potrzeba dodatkowej diody ani przycisku.

## Rozmieszczenie i połączenia

1. Połóż płytkę białą kratką do góry, napisem „5CM*7CM” do siebie. A to pierwsza kolumna z lewej, przed B. R to ostatnia za Q. Rząd 01 jest najbliżej napisu. Zaznacz A01 także od spodu.
2. Włóż **zewnętrzne** rzędy S2 w **E3–E10 i N3–N10**. USB skieruj do napisu, RST ma być po lewej. E3 to 3V3, E10 to EN. N3 to VBUS, zostaw go wolnego. Izolatory listew mają być między płytkami. Przylutuj po jednym pinie po przekątnej i sprawdź równoległość.
3. Zdejmij antenę. Włóż wydrukowaną podporę pod radio, dwoma kołkami do dużych otworów przy SMA. Wsuń piny radia w **H17–K18**, układy scalone do góry. Kwadratowe pole 1 trafia do H17. Od lewej w rzędzie 17 są piny 1, 3, 5, 7, w 18 są 2, 4, 6, 8. Podpora ma spoczywać płasko. Nie wyginaj radia.
4. Przymierz komplet do korpusu przed lutowaniem reszty pinów. Sprawdź USB, położenie suwaka i dostęp do SMA. Wyjmij z plastiku, dokończ lutowanie. Obróć płytkę wokół pionowej osi. USB nadal jest na dole, A po prawej. Pola nie mają wspólnych szyn.
5. Przylutuj przewody zgodnie z tabelą, możliwie krótko. Trasy na rysunku są rozsunięte dla czytelności. Skrzyżowania muszą być izolowane. Nie prowadź przewodów przez podpory narożne. Przytnij końce tak, by luty i przewody wystawały pod płytką najwyżej 3,5 mm.

| S2 Mini | Pole | Pole radia | E07 |
|---|---|---|---|
| 3V3 | E3 | H18 | 2 · VCC |
| GND | N4 | H17 | 1 · GND |
| GPIO12 | E4 | I18 | 4 · CSN |
| GPIO11 | E5 | J18 | 6 · MOSI |
| GPIO9 | E6 | K17 | 7 · MISO |
| GPIO7 | E7 | J17 | 5 · SCK |

**Nie doprowadzaj 5 V do CC1101.** I17 (3, GDO0) i K18 (8, GDO2) przylutuj mechanicznie, zostaw bez przewodów. GPIO0 i GPIO15 są już podłączone na S2.

## Druk i składanie

Drukuj w zapisanej orientacji, 100%, np. PETG, dysza 0,4 mm, warstwa 0,2 mm, 3 obrysy. Pokrywa leży stroną zewnętrzną na stole. Oczyść prowadnicę i krawędzie suwaka z nadlewek.

1. Wydrukuj [korpus](../../Obudowa/S2Mini/Korpus.stl), [pokrywę](../../Obudowa/S2Mini/Pokrywa.stl), [podporę](../../Obudowa/S2Mini/Podpora.stl) i [przycisk](../../Obudowa/S2Mini/Przycisk.stl). Korpus z pokrywą ma 64,65 × 77,1 × 18,6 mm bez wystającego klawisza, wkrętów i anteny.
2. Osadź płytkę na czterech słupkach. Dwa stożkowe kołki wchodzą w otwory przy A01 i R24. Po przeciwnej stronie dociskają ją występy pokrywy. Dwa pierścienie w pokrywie ograniczają ruch radia nad podporą. Jeżeli przy zamknięciu nadal czuć luz, dodaj cienką taśmę izolacyjną na czołach docisków. Nie dociągaj wygiętej płytki śrubami.
3. Połóż suwak płasko na półce po prawej. Długi koniec skieruj do „0”, krótki na zewnątrz. Poprzeczny kołnierz wchodzi w poszerzenie prowadnicy w pokrywie. Przesuń go do zewnętrznego ogranicznika. Opuść pokrywę prosto i dokręcaj ręcznie na krzyż. Suwak ma 1 mm skoku, wraca dzięki sprężynie mikroprzełącznika.
4. Przy odłączonym USB sprawdź klik i powrót. Gdy przycisk pozostaje wciśnięty, zastosuj [krótszy o 0,5 mm](../../Obudowa/S2Mini/Przycisk_krotszy.stl). Gdy suwak dojeżdża do oporu bez kliknięcia, zastosuj [dłuższy o 0,5 mm](../../Obudowa/S2Mini/Przycisk_dluzszy.stl). Wciśnięte „0” podczas startu wywoła tryb programowania.
5. Gwint SMA ma być na zewnątrz. Przy wyłączonym urządzeniu nakręć antenę palcami za metalową nakrętkę. Nie obracaj całej obudowy ani nie używaj anteny jako dźwigni. Do wymiany wystarczy odłączyć zasilanie i odkręcić nakrętkę.

## Kontrola i pierwsze uruchomienie

- Bez zasilania sprawdź miernikiem wszystkie sześć połączeń od pinu do pinu i brak mostków na sąsiednich polach. E3 nie może być zwarte z N3 ani z masą. Sprawdź ciągłość H17 z ekranem SMA. Jeżeli nadruki na module nie pasują do tabeli, wstrzymaj zasilanie. Po włączeniu oczekuj około 3,3 V między H18 (+) i H17 (−).
- Pierwsze wgrywanie wykonaj przed przykręceniem pokrywy. Przytrzymaj „0”, podłącz USB i zwolnij „0”. Można też przy trzymanym „0” nacisnąć i zwolnić RST. Z katalogu głównego uruchom `pio run -d Software -e s2mini -t upload`. Po wgraniu odłącz i podłącz USB bez wciskania „0”.
- Alternatywnie `sh Software/s2-image.sh` buduje scalony obraz `artifacts/s2mini/Studio_S2.factory.bin` dla **ESP32-S2**, adres **0x0**. Plik można wgrać poleceniem `esptool --chip esp32s2 write-flash 0x0 artifacts/s2mini/Studio_S2.factory.bin`. Nie używaj obrazu B3.
- Przy domyślnej sygnalizacji LED pulsuje w spoczynku. Świecenie ciągłe może oznaczać błąd. Otwórz monitor USB CDC 115200, krótko przytrzymaj „0” i wyślij znak `?`, po czym zwolnij przycisk przed upływem 5 s. Odczytaj nazwę sieci i hasło. Połącz się i otwórz http://192.168.4.1/ w ciągu dwóch minut od uruchomienia. Jeśli Wi-Fi się wyłączyło, uruchom układ ponownie.
- „Błąd CC1101” oznacza, że trzeba sprawdzić zasilanie, orientację i SPI. Program kontroluje wersję układu i odczyt rejestru długości pakietu. To sprawdza komunikację cyfrową, nie tor antenowy. Pięć szybkich kliknięć w spoczynku zmienia sygnalizację LED. Przytrzymanie przez 5 s uruchamia tryb ręczny z emisją, więc nie używaj go do testowania mechaniki.

## Założenia i źródła

Zdjęcia służyły do ustalenia orientacji, położenia LED i klawisza oraz rozstawu kołków płytki (około 45 × 65 mm). Przyjąłem grubość podstawy 1,6 mm, wysokość obu listew 2,54 mm, kieszeń 51 × 71 mm. Tych wysokości nie da się dokładnie odczytać z ujęć z góry. Przed powielaniem sprawdź jeden wydruk. Dla innej grubości zmień `board_t` w [case.py](../../Obudowa/S2Mini/case.py). Odtworzenie modeli wymaga Pythona, numpy i manifold3d 4.0.0.

- [WEMOS S2 Mini v1.0.0](https://www.wemos.cc/en/latest/s2/s2_mini.html) — wymiary, schemat i wyprowadzenia.
- [Ebyte E07-M1101D-SMA, rozdział 3](https://techfun.sk/wp-content/uploads/2020/10/E07-M1101D-SMA_Usermanual_EN_v1.30.pdf#page=6) — do modelu przyjęto 15 × 30 × 1,2 mm, rozstaw otworów 9,6 mm. Dla wersji V2.0 ze zdjęcia sprawdź pasowanie podpory na sucho.
