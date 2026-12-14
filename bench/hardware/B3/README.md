# Studio B3.3 • jeden laminat do RED i BLUE

[Przymiar A4](Fit_B3.pdf) · [Montaż i zamawianie](ORDER.md) · [Paczka do zamówienia](Studio_B3_order.zip) · [Schemat](Schematic.pdf) · [Rysunek PCB](Assembly.pdf) · [KiCad 10](Studio.kicad_pro)

Wersja prototypowa na izolowane stanowisko. PCB 44,5 × 30 mm zachowuje zasilanie i zabezpieczenia B2, USB-C, LED, NEXT, J3 i układ GPIO. U3, ścieżkę RF i ANT1 zastępują dwa zestawy otworów do ręcznego montażu. C6 leży teraz obok zasilania J4. Jedno radio ze sprężyną na płytkę. Pozostałe pole pozostaje wolne. Nie potrzeba zworek.

Do JLCPCB wgraj razem [Gerbery i wiercenia](JLCPCB/FAB_B3_DFM.zip), [BOM](JLCPCB/BOM_B3.csv) oraz [CPL](JLCPCB/CPL_B3.csv). Sprawdź w podglądzie nadruk **B3.3** i ramkę **SPACER**. [Lista modułów i wydruków](THT_B3.csv) służy do zakupów i montażu we własnym zakresie.

## Rozpoznanie modułu

| Wariant ze sklepu | Podstawa projektu | Co sprawdzić przed zamówieniem PCB |
|---|---|---|
| [RED](https://lewandowscy.pl/modul-radiowy-rf-cc1101-433mhz-spi-antena-sprezynowa-%28ard-cc1101-red%29.html) | AS07-M1101S V5.1 na zdjęciu. [Dokumentacja AS07, strony oznaczone 4 i 7](https://file.elecfans.com/web2/M00/1D/EF/poYBAGGUtQWAA13pACSyAmgSJ0E726.pdf#page=8) oraz [zdjęcie spodu](https://done.land/assets/img/radio_as07-m1101s_back3_t.png) | J4, odległość między skrajnymi pinami 8,89 mm. VCC po stronie przesuniętej sprężyny. Wersje różnią się długością, [drugi rysunek](https://www.rcscomponents.kiev.ua/datasheets/AS07-M1101S.pdf) podaje 20,8 mm. |
| [BLUE](https://lewandowscy.pl/modul-radiowy-rf-cc1101-433mhz-spi-antena-sprezynowa-%28ard-cc1101-blue%29.html) | E07-M1101D na zdjęciu. [Rysunek i tabela E07-M1101D-TH](https://www.rcscomponents.kiev.ua/datasheets/e07-m1101d-th_usermanual_en_v1_20.pdf#page=5) | J5, 7,62 × 2,54 mm między środkami skrajnych otworów. Sklep pokazuje 28 mm, rysunek 30 mm. Pin 1 GND po lewej przy USB. |

Ustal typ na podstawie oznaczeń i wyprowadzeń. Sam kolor laminatu nie identyfikuje rewizji. Przymiar ma otwory odczytane z pliku wierceń. Brakuje pomiarów fizycznych próbek, w szczególności przekroju i długości nóżek, wysokości listew oraz dokładnego obrysu sprężyn.

## Klejona podkładka pod radio

**Użyj kompletu z nadrukiem B3.3**. J4 pozostaje cofnięte o 7,25 mm w stronę USB względem B3.1. Zachowano prostokątny obrys bez występu. Oba warianty mają fabryczną listwę, osiem lutowanych pinów i jedną podkładkę przyklejoną do obu płytek. Usunięto pola M1 i M2, szczeliny pod śruby i wnęki w obudowie. Otwory w samym BLUE oraz wycięcia NC w RED zostają wolne.

Wybierz jeden wydruk na urządzenie. Oba mają podstawę 9 × 6 mm z zaokrąglonymi rogami i pasują do ramki SPACER. Dla czterech RED i jednego BLUE wydrukuj cztery podkładki RED i jedną BLUE. Klej oraz wydruki nie wchodzą do kosztorysu PCBA.

| Wydruk | Założona szczelina między płytkami | Wysokość wydruku | Miejsce na klej na każdej stronie |
|---|---|---|---|
| [RED](../../case/B3/RED_spacer.stl) | 1,60 mm | 1,40 mm | 0,10 mm |
| [BLUE](../../case/B3/BLUE_spacer.stl) | 2,54 mm | 2,20 mm | 0,17 mm |

**Zmierz rzeczywistą szczelinę.** Raster pinów nie określa wysokości listwy. Uwzględnij grubość spoin zgodnie z instrukcją kleju. W razie różnic dostosuj tylko wymiar Z wydruku albo parę wymiarów w `supports` w [generatorze](../../case/b3.py). Przy zmianie wysokości modułu powtórz przymiarkę w obudowie. Zobacz [kolejność montażu](ORDER.md) i przekrój na drugiej stronie [przymiaru](Fit_B3.pdf).

## Wspólna obudowa

Do druku pobierz [korpus](../../case/B3/B3.stl) i [pokrywę](../../case/B3/B3_Lid.stl). Pliki są zorientowane do druku. Użyj niemetalizowanego tworzywa. Obrys zewnętrzny 49 × 79,55 × 16,2 mm. Dodatkowe 20 mm po stronie anteny względem obudowy Spring B1 pozwala zmieścić radio wysunięte poza krawędź PCB i jego antenę. Słupek pokrywy przesunięto poza obrys radia. Wsuń J1 w okno, ułóż laminat pomiędzy prowadnicami, sprawdź osadzenie przy tylnych ogranicznikach i luz sprężyny. Zamknij pokrywę dopiero po próbie przycisku, LED i USB.

[RED STEP](../../case/B3/RED.step) i [BLUE STEP](../../case/B3/BLUE.step) pokazują uproszczone bryły kontrolne. Pomarańczowy walec oznacza przestrzeń na antenę. W RED prostą część nóżki przedstawiono osobno. Sprawdzono statyczne kolizje w modelu z nominalnymi mocowaniami. Nie zmierzono wytrzymałości ani wpływu mocowań na pracę anteny. Pasowanie zatrzasków, ugięcie, tolerancje druku i rzeczywisty zasięg wymagają prototypu.

## Firmware

[Profil i programowanie B1](../../README.md#programowanie-jak-w-dpf-monitor-a4) zachowują CSN na GPIO4, SCK na GPIO5, MOSI na GPIO6 i MISO na GPIO7. Program odczytuje stan przez SPI i nie wymaga GDO0 ani GDO2. Połączenia obu gniazd są równoległe. Nie wstawiaj obu modułów. **Po resecie program rozpoczyna nadawanie automatycznie.** [Warunki prób](../../../docs/SAFETY.md).

## Koszt i odtworzenie

[Wycena](Estimate_5.csv) wykorzystuje [migawkę cen JLCPCB](prices.json) i stawki Economic z B2. Pięć PCB z PCBA to orientacyjnie 49,59 USD plus dostawa, podatki i dopłaty. [Radia osobno](THT_B3.csv) kosztują według ofert z 14.12.2026 po 9 lub 11 zł. Cztery RED i jeden BLUE to 47 zł przed dostawą. Potwierdź w konfiguratorze koszt panelizacji.

- Z katalogu repozytorium wykonaj `bash bench/hardware/check.sh B3` z KiCad 10.0.8 i Pythonem 3. Skrypt weryfikuje schemat, PCB, Gerbery, wiercenia i CPL oraz pakuje pliki do zamówienia.
- Po zmianie otworów odtwórz przymiar z nowych wierceń przez `python3 bench/hardware/B3/fit.py` (ReportLab, DejaVu Sans) i ponów pakowanie.
- `python3 bench/case/b3.py` (Python 3.12, build123d 0.14.0) odtwarza obie przymiarki, sprawdza kolizje, spójność siatek i identyczność części do druku.
