# TPMS Studio B3.3 • 5 płytek z DS8572

W [konfiguratorze JLCPCB](https://jlcpcb.com/quote) użyj trzech plików z tego katalogu. Nie mieszaj ich z bazowym wariantem AP2112K.

1. Wgraj [FAB_B3_DFM.zip](FAB_B3_DFM.zip) bez rozpakowania. Sprawdź 44,5 × 30 mm, FR-4, 2 warstwy, 1,6 mm, 1 oz, 5 PCB.
2. Wybierz PCBA Economic, Top, 5 sztuk. Dodaj [BOM_5.csv](BOM_5.csv) i [CPL_5.csv](CPL_5.csv). Ilości są na jedną płytkę. Oczekuj 15 typów części, 26 elementów na płytkę i 130 łącznie.
3. Przy USB na dole sprawdź U2 (trzy nóżki po lewej, pin 1 u góry po lewej), U1, J1 i U4 zgodnie z [instrukcją](../Dokumentacja/ORDER.md). J3, J4 i J5 pozostają puste. Przed płatnością sprawdź dopasowanie osobno kupowanego radia na [przymiarze 1:1](../Dokumentacja/Fit_B3.pdf).

## Różnice względem bazowego schematu

[DS8572-33S5](https://jlcpcb.com/partdetail/C48533032) zastępuje niedostępny U2. Ma 3,3 V, 600 mA i te same wyprowadzenia VIN, GND, EN, NC, VOUT. Zmiana orientacji bibliotecznej wymaga 180° w CPL. Miedź bez zmian. Według [karty DS8572](https://datasheet.lcsc.com/datasheet/pdf/f9d06d9820ffadaaa9b9a06eca69ea49.pdf) efektywna pojemność wyjściowa powinna mieścić się w zakresie 1–22 µF. C5 i C7 zmieniono na [2,2 µF](https://jlcpcb.com/partdetail/C377773), C2 pozostaje 10 µF. Na samej PCB jest nominalnie 14,7 µF na szynie 3,3 V. Uwzględnij pojemność dołączonych modułów. Wariant nie był testowany fizycznie. Podczas prób sprawdź temperaturę U2 i spadki napięcia pod obciążeniem.

[Zestawienie katalogowe](Koszt.csv) daje 21,73 USD za części z zapasem. Przy założeniach z [wyceny bazowej](../Dokumentacja/Zakupy/Estimate_5.csv) wychodzi około 49,50 USD za pięć płytek przed wysyłką, podatkami, radiami, obudowami i dopłatami. Potwierdź dostępność i kwotę w koszyku.

Po odtworzeniu bazowych plików uruchom z katalogu repozytorium `python3 KiCad/order5.py` i `python3 KiCad/check_placement.py --order5`. Koszt.csv jest osobnym zapisem cen z dnia sprawdzenia.
