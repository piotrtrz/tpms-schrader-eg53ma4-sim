# S2 Mini z USB-C przy ściance

**Na połowie płytki** obudowa jest o 36,5 mm krótsza w osi anteny od pierwszej wersji. **W jednej linii** zachowujesz dotychczasowe ustawienie modułów, skracając obudowę o 8,5 mm. Obie wersje korzystają z dwóch fabrycznych otworów, bez wiercenia. Wybierz jeden komplet wydruków i odpowiadający mu rysunek.

| Wariant | PCB po cięciu | Korpus z pokrywą, bez anteny, klawisza i łbów wkrętów | Montaż | Druk |
|---|---|---|---|---|
| Połowa | 50 × 35 mm | 61,85 × 40,64 × 18,6 mm | [Widok obu stron](Polowa.svg) | [STL Połowa](../../Obudowa/S2Kompakt/Polowa/) |
| Liniowa | 50 × 60,2 mm | 61,85 × 68,58 × 18,6 mm | [Widok obu stron](Liniowa.svg) | [STL Liniowa](../../Obudowa/S2Kompakt/Liniowa/) |

## Przymiarka i cięcie

1. Białą kratkę skieruj do góry, napis „5CM*7CM” do siebie. A jest przed B, R za Q. Zostaw dolną część z napisem i dwoma otworami. Zaznacz A01 także od spodu.
2. Przymierz moduły na sucho. S2 Mini ma USB na dole i „0” po prawej. Radio ma SMA u góry i kwadratowy pad 1 na dole po lewej. Oba moduły są elementami do góry. Obie listwy S2 mają po osiem pinów w skrajnych kolumnach modułu. Izolatory listew o wysokości 2,54 mm są między modułami a podstawą.
3. Dla połowy zaznacz linię między 12 i 13, dla liniowej między 22 i 23. Odmierz odpowiednio 35 lub 60,2 mm **od dolnej krawędzi laminatu**. Rysunki są poglądowe. Sprawdź, czy linia nie wchodzi na zachowywane pola. Zdejmij moduły, zamocuj pustą płytkę, użyj ochrony oczu i dróg oddechowych oraz odciągu pyłu. Prowadź tarczę po stronie odpadu. Wyrównaj krawędź do zaznaczonej linii, usuń opiłki i sprawdź, czy nie ma mostków miedzianych. [Wskazówki Dremel](https://www.dremel.com/us/en/projects/project-plans/cutting-for-beginners).
4. Przymierz przyciętą płytkę do korpusu. Kołki wchodzą w oba oryginalne otwory przy napisie. Przy cięciu płytka opiera się na dwóch półkach z ogranicznikami. Nad nimi są dociski pokrywy. Moduły mogą wystawać ponad ciętą krawędź. Nie skracaj samych modułów.

## Położenie i sześć przewodów

| Element lub sygnał | Połowa | Liniowa |
|---|---|---|
| S2 Mini | H2–H9 i Q2–Q9 | E2–E9 i N2–N9 |
| Radio | B3–E4 | H14–K15 |
| 3V3 → 2 | H2 → B4 | E2 → H15 |
| GND → 1 | Q3 → B3 | N3 → H14 |
| CS GPIO12 → 4 | H3 → C4 | E3 → I15 |
| MOSI GPIO11 → 6 | H4 → D4 | E4 → J15 |
| MISO GPIO9 → 7 | H5 → E3 | E5 → K14 |
| SCK GPIO7 → 5 | H6 → D3 | E6 → J14 |

![Połowa](Polowa.svg)

![Liniowa](Liniowa.svg)

Wsuń podporę pod radio przed lutowaniem, kołkami do otworów przy SMA. Wstępnie przylutuj po dwa piny na przekątnej każdego modułu poza obudową. Przymierz USB z własnym kablem i sprawdź dostęp do gwintu SMA. Po wyjęciu zestawu z obudowy dokończ lutowanie. Użyj krótkich izolowanych przewodów po stronie miedzi. Pozostaw narożniki wolne i maksymalnie 3,5 mm wysokości lutów z przewodami. Piny 3 i 8 radia pozostają bez przewodów.

**Nie podłączaj VBUS do radia.** VBUS jest na Q2 w połowie i N2 w liniowej. Bez zasilania sprawdź ciągłość wszystkich sześciu połączeń, masę z ekranem SMA oraz brak zwarć między 3V3, VBUS i GND. Zasilanie radia mierzone od pinu 2 względem 1 powinno wynosić około 3,3 V.

## USB, przycisk i zamknięcie

- Czoło USB-C jest nominalnie 0,1 mm przed ścianką. Okno 18 × 8,5 mm pozwala na niewielkie zagłębienie wtyczki. W modelu sprawdzono osłonę 16 × 8 mm do 1 mm w głąb. Wtyczka ma wejść do końca bez naprężania gniazda. Gwint SMA pozostaje dostępny po zamknięciu.
- Wydrukuj Korpus, Pokrywa, Podpora i Przycisk z jednego katalogu, w zapisanej orientacji, w skali 100%. Proponuję PETG, warstwę 0,2 mm i trzy obrysy. Użyj czterech wkrętów do tworzywa 2,5 × 12 mm z płaskim spodem łba.
- Na półce z prawej połóż suwak długim końcem do „0”. Kołnierz wchodzi w poszerzenie prowadnicy pokrywy. Skręć ręcznie na krzyż. Sprawdź klik i powrót bez zasilania. Jeśli suwak wciska „0” w spoczynku, wymień go na krótszy. Jeśli nie sięga, użyj dłuższego. Różnica wynosi 0,5 mm. Otwór przy USB odsłania LED 15. Przy odłączonym zasilaniu nakręć antenę palcami za nakrętkę.
- Model przyjmuje laminat 1,6 mm, odstęp modułów 2,54 mm i odległość od osi pierwszego pinu do czoła USB 9,9 mm oszacowaną ze zdjęcia. Brak fizycznej próby. Przed lutowaniem całych listew sprawdź pierwszy wydruk. [Generator STL](../../Obudowa/S2Kompakt/case.py) wymaga numpy i manifold3d 4.0.0.

## Firmware

Te same GPIO i ten sam obraz **s2mini** dla obu wersji. Nie trzeba zmieniać programu po zmianie położenia. Jeśli płytka jest pusta, przytrzymaj „0”, podłącz USB i zwolnij „0”. Uruchom z katalogu projektu `pio run -d Software -e s2mini -t upload` lub wgraj scalony obraz z paczki przez `esptool --chip esp32s2 write-flash 0x0 artifacts/s2mini/Studio_S2.factory.bin`. Podłącz ponownie bez trzymania „0”. Na starcie działa Wi-Fi i kontrola SPI bez wysyłki CC1101. Pięć szybkich kliknięć w spoczynku zmienia sygnalizację LED. Przytrzymanie przez pięć sekund uruchamia emisję. Wyłącznie do prób na izolowanym stanowisku. [Ograniczenia](../SAFETY.md).
