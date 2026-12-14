# Studio B3.3 • pięć prototypów z ręcznie lutowanym radiem

**Przed opłaceniem produkcji sprawdź wybrany moduł na [wydruku 1:1](Fit_B3.pdf).** Ustaw skalę 100% i zmierz linię 50 mm. Projekt oparto na zdjęciach i dokumentacji. Fizycznego dopasowania egzemplarzy ze sklepu jeszcze nie sprawdzono.

## Rozpoznanie modułu

| Wariant ze sklepu | Podstawa projektu | Co sprawdzić przed zamówieniem PCB |
|---|---|---|
| [RED](https://lewandowscy.pl/modul-radiowy-rf-cc1101-433mhz-spi-antena-sprezynowa-%28ard-cc1101-red%29.html) | AS07-M1101S V5.1 na zdjęciu. [Dokumentacja AS07, strony oznaczone 4 i 7](https://file.elecfans.com/web2/M00/1D/EF/poYBAGGUtQWAA13pACSyAmgSJ0E726.pdf#page=8) oraz [zdjęcie spodu](https://done.land/assets/img/radio_as07-m1101s_back3_t.png) | J4, odległość między skrajnymi pinami 8,89 mm. VCC po stronie przesuniętej sprężyny. Wersje różnią się długością, [drugi rysunek](https://www.rcscomponents.kiev.ua/datasheets/AS07-M1101S.pdf) podaje 20,8 mm. |
| [BLUE](https://lewandowscy.pl/modul-radiowy-rf-cc1101-433mhz-spi-antena-sprezynowa-%28ard-cc1101-blue%29.html) | E07-M1101D na zdjęciu. [Rysunek i tabela E07-M1101D-TH](https://www.rcscomponents.kiev.ua/datasheets/e07-m1101d-th_usermanual_en_v1_20.pdf#page=5) | J5, 7,62 × 2,54 mm między środkami skrajnych otworów. Sklep pokazuje 28 mm, rysunek 30 mm. Pin 1 GND po lewej przy USB. |

Ustal typ na podstawie oznaczeń i wyprowadzeń. Sam kolor laminatu nie identyfikuje rewizji. Przymiar ma otwory odczytane z pliku wierceń. Brakuje pomiarów fizycznych próbek, w szczególności przekroju i długości nóżek, wysokości listew oraz dokładnego obrysu sprężyn.

## Kontrola próbek

Widok z góry, USB-C na dole, elementy radia skierowane ku pokrywie, antena wystaje poza górną krawędź. Kwadratowe pole oznacza pin 1. Porównaj napisy na spodzie z widokiem od góry, uwzględniając odbicie. Potwierdź masę miernikiem na odłączonym module i sprawdź, czy podane otwory po metalizacji mieszczą przekątną pinów z zapasem. Nie rozwiercaj pól.

| Pole | Kolejność od lewej | Wiercenia nominalne |
|---|---|---|
| J4 RED | 1 VCC, 2 GDO0, 3 CSN, 4 SCK, 5 MOSI, 6 MISO, 7 GDO2, 8 GND | 1×8 co 1,27 mm, Ø0,75 mm |
| J5 BLUE, rząd przy antenie | 2 VCC, 4 CSN, 6 MOSI, 8 GDO2 | 2×4 co 2,54 mm w obu osiach, Ø1,05 mm |
| J5 BLUE, rząd przy USB | 1 GND, 3 GDO0, 5 SCK, 7 MISO | jak wyżej |

Przy innym rozstawie lub innej kolejności nie montuj modułu. Sprawdź również wysokość dystansu na pinach, położenie anteny i długość laminatu. Obudowa zakłada wolną przestrzeń na sprężynę z wyprowadzeniem do 36 mm długości i 6 mm średnicy. Oba moduły zachowują fabryczną listwę. Sprawdź odstęp od C4, C6, C7 i U2. Końce pinów po lutowaniu przytnij do 1 mm pod PCB.

## Zamówienie w JLCPCB

Wgraj trzy pliki z [JLCPCB](../JLCPCB/). W podglądzie sprawdź nadruk B3.3, ramkę SPACER i prostokątny obrys bez występu.

| Etap | Plik | Oczekiwany podgląd |
|---|---|---|
| PCB | FAB_B3_DFM.zip w całości | 44,5 × 30 mm, FR-4, dwie warstwy, 1,6 mm, miedź 1 oz, 5 szt. |
| PCBA Top | BOM_B3.csv | 14 pozycji, 26 elementów na płytkę |
| Rozmieszczenie | CPL_B3.csv | 26 pozycji Top, oznaczenia B3.3, USB na dole |

J3 to pola programatora. J4 i J5 pozostaw puste. [THT_B3.csv](Zakupy/THT_B3.csv) to przykład zakupów osobno w sklepie, po jednym radiu ze sprężyną na płytkę.

Sprawdź [rysunek montażowy](Assembly.pdf) i podgląd online. U1 powinien wystawać anteną 6 mm poza obrys, J1 mieć wszystkie cztery łapki ekranu w otworach, U2 trzy wyprowadzenia po lewej, a U4 dwa u dołu z pinem 1 po lewej na dole. D1 katodą w górę. Sprawdź małe pola pasty D2–D4 oraz C6 obok J4. Przesunięcia i obroty CPL już uwzględniono. Potwierdź szyny technologiczne, montaż ekranu J1 i ewentualne dopłaty. [Szacunek Economic](Zakupy/Estimate_5.csv) obejmuje [części SMD](Zakupy/Cost_5.csv). Pomija podatki, wysyłkę, radio, wydruki i klej.

## Klejona podkładka • strona 2 przymiaru

Jedna podkładka na płytkę. Prostokąt SPACER wyznacza miejsce na podkładkę 9 × 6 mm. Dłuższy bok biegnie równolegle do rzędu pinów. Przy USB na dole lewy górny róg podkładki wypada 3 mm od lewej krawędzi i 10 mm od górnej krawędzi PCB. Pomiędzy obrysem a podkładką pozostaje po 0,4 mm. Bez dodatkowych śrub, drutów i lutowania od strony anteny.

| Moduł | Plik | Zakładana szczelina | Grubość wydruku | Klej na stronę |
|---|---|---|---|---|
| RED J4 | [RED_spacer.stl](../Obudowa/RED_spacer.stl) | 1,60 mm | 1,40 mm | 0,10 mm |
| BLUE J5 | [BLUE_spacer.stl](../Obudowa/BLUE_spacer.stl) | 2,54 mm | 2,20 mm | 0,17 mm |

1. Przymierz moduł bez kleju i lutowania. Zachowaj plastikową listwę i ustaw radio równolegle do PCB. Zmierz szczelinę między laminatami w miejscu ramki. Sprawdź, czy na spodzie modułu nie ma tam elementów ani wystających lutów. Sprawdź też luz anteny i pokrywy. Przy RED pierwszy pełny zwój powinien wypadać poza PCB. W modelu prosta nóżka ma 4,77 mm od czoła modułu do zwoju.
2. **Wysokość podkładki = zmierzona szczelina − grubość obu spoin.** Wartości w tabeli to założenia. Dopasuj je do listwy i kleju w parametrze `supports` w [generatorze](../Obudowa/CAD/b3.py). W slicerze odblokuj proporcje i ustaw tylko wysokość Z. Drukuj płasko z izolacyjnego tworzywa bez dodatków przewodzących, pełne wypełnienie, bez podpór. Zmierz gotowy wydruk. Zbyt wysoka podkładka przechyla moduł.
3. Na sucho sprawdź oba miejsca styku. Dobierz nieprzewodzący klej do elektroniki zgodny z tworzywem wydruku i soldermaską. Sprawdź przyczepność na próbce. Oczyść powierzchnie zgodnie z instrukcją kleju. Rozprowadź cienką warstwę po obu stronach podkładki z odstępem od brzegów. Umieść ją w ramce i wsuń piny modułu w odpowiednie otwory. Nie zalewaj pinów, anteny, gniazda U.FL ani pustego złącza.
4. Ustal radio równolegle, bez wyginania i bez nacisku na antenę. Pozostaw do pełnego utwardzenia. Sprawdź, czy podkładka trzyma się obu płytek. Lutuj osiem pinów od dołu. Otwory BLUE lub pola NC w RED pozostają wolne. Sprawdź spoiny i luz sprężyny w zamkniętej obudowie. Nie chwytaj za antenę.

## Montaż i próby

Podpis „firmware Studio B1” na schemacie odnosi się do wspólnego układu GPIO. Dla B3.3 użyj [bieżącego programu Studio](../Software/src/).

1. Bez firmware'u i bez radia sprawdź ciągłość masy oraz brak zwarć. Zasilaj przez USB-C 5 V z ograniczeniem prądu. Sprawdź 3,3 V na J4.1 i J5.2 względem J4.8 i J5.1. Sprawdź EN oraz obie orientacje USB. Nie podłączaj 12 V ani zasilania z programatora.
2. Odłącz USB. Zamocuj i wlutuj **tylko J4 albo tylko J5** zgodnie z opisem wyżej. Obie pozycje dzielą sygnał wyboru układu. Zachowaj antenę modułu. Sprawdź pod powiększeniem przerwy między padami i brak zwarcia zasilania. Przymierz pokrywę i sprawdź powrót przycisku.
3. Programuj przez J3 zgodnie z [instrukcją](../Software/README.md#programowanie-dev), UART 3,3 V. Po resecie firmware automatycznie rozpoczyna nadawanie. Używaj tylko na izolowanym stanowisku testowym. Osobno sprawdź start, detekcję radia i odbiór testowy obu wariantów. Nie używaj podczas jazdy.

## Wspólna obudowa

Do druku pobierz [korpus](../Obudowa/B3.stl) i [pokrywę](../Obudowa/B3_Lid.stl). Pliki są zorientowane do druku. Użyj niemetalizowanego tworzywa. Obrys zewnętrzny 49 × 79,55 × 16,2 mm. Wsuń J1 w okno, ułóż laminat pomiędzy prowadnicami, sprawdź osadzenie przy tylnych ogranicznikach i luz sprężyny. Zamknij pokrywę dopiero po próbie przycisku, LED i USB.

[RED STEP](../Obudowa/CAD/RED.step) i [BLUE STEP](../Obudowa/CAD/BLUE.step) pokazują uproszczone bryły kontrolne. Pomarańczowy walec oznacza przestrzeń na antenę. W RED prostą część nóżki przedstawiono osobno. Sprawdzono statyczne kolizje w modelu z nominalnymi mocowaniami. Nie zmierzono wytrzymałości ani wpływu mocowań na pracę anteny. Pasowanie zatrzasków, ugięcie, tolerancje druku i rzeczywisty zasięg wymagają prototypu.
