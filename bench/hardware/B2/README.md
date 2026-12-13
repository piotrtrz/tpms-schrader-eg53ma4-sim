# TPMS Studio B2

[Pakiet do zamówienia](Studio_B2_order.zip) · [Instrukcja dla pięciu sztuk](ORDER.md) · [Schemat](Schematic.pdf) · [Montaż](Assembly.pdf) · [Projekt KiCad 10](Studio.kicad_pro)

Wersja prototypowa do badań na izolowanym stanowisku. Wymiary PCB, USB-C, pola J3, przycisk, LED, antena i przypisania GPIO pozostały jak w B1. Można wykorzystać [oprogramowanie i procedurę programowania B1](../../README.md#programowanie-jak-w-dpf-monitor-a4). Modele obudowy B1 pozostają do przymiarki i nie pokazują nowych części. Nie przeprowadzono prób na fizycznej płytce.

**Po każdym restarcie firmware Studio B1 automatycznie rozpoczyna nadawanie danych testowych.** Nie używaj symulatora podczas jazdy. Zobacz [zasady prób](../../../docs/SAFETY.md).

## Pliki produkcyjne

Wszystkie trzy pliki pochodzą z tego samego projektu B2. [Gerbery i wiercenia](JLCPCB/FAB_B2_DFM.zip), [BOM](JLCPCB/BOM_B2.csv) i [CPL](JLCPCB/CPL_B2.csv) są również dostępne osobno. [Wycena](Estimate_5.csv) wykorzystuje [katalog części](prices.json) z 13.12.2026 i [stawki Economic](https://jlcpcb.com/help/article/pcb-assembly-price). Koszty dostawy, podatki i dopłaty wymagają wyceny w koszyku.

## Zmiany elektryczne

- C4 przy wejściu stabilizatora ma teraz [4,7 µF / 16 V X5R](https://jlcpcb.com/partdetail/CL10A475KO8NNNC/C19666). Poprawia lokalne filtrowanie. Nie podtrzymuje zasilania podczas przerwy w pracy ładowarki.
- D2, D3 i D4 to [TPD1E10B06DPYR](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) na VBUS, CC1 i CC2 przy J1. Ograniczają impulsy ESD. Nie zapewniają ochrony przed stałym przepięciem ani bezpośrednim podaniem 12 V. Zasilanie przez stabilizowaną ładowarkę USB 5 V o wydajności co najmniej 1 A.
- U4 [TLV803EA30DBZR](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) nadzoruje szynę 3,3 V. Nominalny próg opadania to 3,08 V. Po powrocie prawidłowego napięcia wyjście z otwartym drenem zwalnia reset po typowo 200 ms. R9 1 kΩ ogranicza prąd rozładowania C3 do ok. 3,3 mA przy 3,3 V. R1 i C3 zapewniają dalsze opóźnienie EN. C8 100 nF odsprzęga U4.
- Przy U2 poszerzono ścieżki do C4 i C5 oraz dodano połączenia masy z dolną warstwą. B2 nie wymaga dodatkowego mocowania radiatora.

## Weryfikacja prototypu

1. Bez programu sprawdź obie orientacje USB-C, napięcie na C4 oraz 3,3 V na C2 i C5. Oscyloskopem sprawdź EN na J3 przy starcie i po krótkich przerwach zasilania. Po powrocie stabilnego napięcia oczekiwany jest jeden poprawny start.
2. Na stanowisku z przygotowanym torem RF sprawdź obciążenie przy aktywnym Wi-Fi oraz po rozłączeniu klienta i upływie dwóch minut. Obserwuj zapady na C2, ewentualne resety i pierwszą transmisję po wybudzeniu. Sprawdź również zachowanie docelowej ładowarki przy rozruchu, używając sztucznego obciążenia lub płytki z wyłączonym radiem.
3. Zmierz średni prąd, temperaturę otoczenia i obudowy U2 w zamkniętym korpusie z aktywnym klientem Wi-Fi przez co najmniej godzinę i do ustalenia temperatury. Powtórz dla przewidywanej temperatury otoczenia. [AP2112K](https://www.diodes.com/datasheet/download/AP2112.pdf) ma katalogowo 184 °C/W dla SOT25 bez radiatora. Przy 5 V i średnich 100 mA szacunkowe straty wynoszą 0,17 W, wzrost temperatury złącza ok. 31°C. Przy 200 mA to już ok. 63°C. Wynik zależy od PCB i obudowy. Pomiar powierzchni U2 nie jest pomiarem temperatury złącza. Gdy zabraknie zapasu cieplnego, zastosuj w kolejnej rewizji przetwornicę obniżającą napięcie.

## Odtworzenie

Z katalogu repozytorium wykonaj `bash bench/hardware/check.sh B2` z KiCad CLI 10 i Pythonem 3.11+. Katalog [Studio.pretty](../Studio.pretty) jest wspólny dla obu rewizji. Kontrola generuje [ERC](checks/ERC.txt), [DRC](checks/DRC.txt), porównuje schemat z PCB, eksportuje PDF i pliki produkcyjne oraz sprawdza rozmieszczenie według miedzi i wierceń. Polecenie `python3 bench/hardware/check_placement.py B2` ponawia kontrolę na gotowych plikach. Nadal wymagane są przegląd DFM w JLCPCB i próba pierwszej sztuki.
