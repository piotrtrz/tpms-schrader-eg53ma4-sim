# Samochody do prób TPMS Studio B3.3

**Najpierw sprawdziłbym odbiornik z Astry J z 2013 r. lub Insignii A z 2012 r. z czujnikiem OE 13348393.** Dla docelowej Astry J Sedan z 2016 r. trzeba osobno ustalić numer czujnika. W tym roczniku katalogi wskazują inne części.

Stan na 14.12.2026, rynek europejski. Żadna pozycja nie ma jeszcze potwierdzonej zgodności ze Studio B3.3. Rok produkcji i silnik opisują przykładowy samochód, z którego warto pozyskać odbiornik do próby. O zgodności decydują wersja odbiornika, czujniki i format radiowy. Wariant silnika pomaga odszukać auto w katalogu.

## Pierwszy wybór · Schrader 13348393

[Dekoder rtl_433](https://github.com/merbanan/rtl_433/blob/master/src/devices/schraeder.c) wymienia numer 13348393 przy formacie EG53MA4. [Europejski katalog Schrader](https://webcdn.intercars.eu/files/753108/katalog%20doboru%20czujnik%C3%B3w%20v.%209-2019.pdf) łączy go z poniższymi modelami i zamiennikiem 3026 na 433 MHz. To najmocniejsza przesłanka katalogowa. Wciąż trzeba sprawdzić, czy odbiornik poprawnie interpretuje dane Studio.

| Marka | Model | Rok produkcji do próby | Przykładowy silnik | Numer OE do sprawdzenia |
|---|---|---|---|---|
| Opel | Astra J hatchback po liftingu | 2013 | [1.4 Turbo 140 KM](https://www.auto-data.net/en/opel-astra-j-facelift-2012-1.4-140hp-turbo-ecotec-19429) | 13348393 |
| Opel | Insignia A sedan | 2012 | [2.0 CDTI 160 KM](https://www.auto-data.net/en/opel-insignia-sedan-a-2.0-cdti-160hp-dpf-automatic-1799) | 13348393 |
| Opel | Zafira Tourer C | 2013 | [2.0 CDTI 165 KM](https://dixi-car.pl/doc/katalogi/katalog_Zafira_Tourer_MY13.0.pdf) | 13348393 |
| Opel | Cascada | 2013 | [1.6 Turbo 170 KM](https://www.auto-data.net/en/opel-cascada-1.6-170hp-turbo-ecotec-automatic-19548) | 13348393 |
| Opel | Ampera, D1JO | 2013–2014 | [elektryczny 150 KM + benzynowy 1.4](https://www.auto-data.net/en/compare?carId1=19559&carId2=31203&carId3=) | 13348393 |
| Chevrolet | Volt I, D1JCI, wersja europejska | 2014 | [elektryczny 150 KM + benzynowy 1.4](https://www.auto-data.net/en/compare?carId1=19559&carId2=31203&carId3=) | 13348393 |
| Saab | 9-5 II, SB650 | 2011 | [2.0 Turbo 220 KM](https://www.auto-data.net/en/saab-9-5-ii-2.0i-220hp-37634) | 13348393 |

## Druga kolejność · inne czujniki w tych samych modelach

Poniższe wersje łączy numer 13581560, który Schrader przypisuje do rodziny Gamma 3033. Brakuje potwierdzenia, że używają formatu EG53MA4. Spośród nich zacząłbym od Astry J Sedan, wskazanej w [pierwotnym opisie projektu](https://github.com/piotrtrz/tpms-schrader-eg53ma4-sim/blob/d68da9826a9eeb010825e81f617309534fc1afa5/README.md).

| Marka | Model | Rok produkcji do próby | Przykładowy silnik | Numer OE do sprawdzenia |
|---|---|---|---|---|
| Opel | Astra J Sedan | 2016 | [1.4 Turbo LPG 140 KM](https://www.auto-data.net/en/opel-astra-j-sedan-1.4-turbo-140hp-lpg-19576) | 13581560 lub 13598787 |
| Opel | Insignia A Sports Tourer | 2016 | [2.0 CDTI 170 KM](https://www.auto-data.net/en/opel-insignia-sports-tourer-a-facelift-2013-2.0-cdti-170hp-automatic-23495) | 13581560 |
| Opel | Zafira Tourer C | 2015 | [1.4 Turbo 140 KM](https://www.auto-data.net/en/opel-zafira-tourer-c-1.4-turbo-140hp-19568) | 13581560 lub 13598775 |
| Opel | Cascada | 2016 | [1.6 Turbo 170 KM](https://www.auto-data.net/en/opel-cascada-1.6-170hp-turbo-ecotec-automatic-19548) | 13581560 |

**Uwaga na Astrę J.** [CUB](https://felgeo.pl/data/include/cms/autostrefa/Pliki-do-pobrania/Procedury-TPMS/Procedury_TPMS__OPEL.pdf#page=1) wskazuje zmianę czujnika w czerwcu 2014 r., a Schrader wymienia 13348393 do sierpnia 2015 r. Dla 2016 r. [Autel](https://www.maxitpms.com/tpmscms/u/cms/www/202502/TS608_V7.10_FunctionList_EU.pdf#page=106) wymienia dwie możliwości. Numer 13506028 z pierwotnych założeń CUB przypisuje do Astry K. Przed wyborem sprawdź oznaczenie fabrycznego czujnika lub katalog części dla konkretnego auta.

## Co sprawdzić na stanowisku

1. Potwierdź bezpośredni TPMS z czujnikami w kołach. Wyklucz systemy pośrednie oparte na ABS i odmiany 315 MHz, zwłaszcza w autach z importu.
2. Porównaj sygnał oryginalnego czujnika z [profilem Studio](PROTOCOL.md). Program używa 433,92 MHz, OOK/Manchester, 24-bitowego ID i przelicznika 2,73 kPa na jednostkę. Sama częstotliwość nie rozstrzyga o zgodności.
3. Na izolowanym stanowisku sprawdź odbiór wszystkich czterech pozycji i wskazania ciśnienia w co najmniej dwóch punktach. Wcześniejszy prototyp miał zgodny odczyt przy 260 kPa. Ten pojedynczy wynik nie potwierdza całego zakresu ani wersji B3.3.
4. Zapisz model, miesiąc i rok produkcji, rynek, silnik, oznaczenia odbiornika i czujników oraz wynik. Osobno zaznacz rozpoznanie formatu i zgodność wskazań.

**Studio nadaje po włączeniu.** Używaj go tylko na izolowanym stanowisku. Symulowane dane mogą ukryć rzeczywisty spadek ciśnienia. Nie używaj podczas jazdy. [Zasady prób](SAFETY.md).
