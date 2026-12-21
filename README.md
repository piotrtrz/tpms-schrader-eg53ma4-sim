# TPMS Studio B3.3

**[Krótsze obudowy S2 Mini z USB-C przy ściance](Dokumentacja/S2Kompakt/README.md)** · [Połowa płytki](Dokumentacja/S2Kompakt/Polowa.svg) · [W jednej linii](Dokumentacja/S2Kompakt/Liniowa.svg)

**[Prototyp ze zdjęć — S2 Mini, E07 z SMA, płytka 50 × 70 mm](Dokumentacja/S2Mini/README.md)** · [Rysunek połączeń](Dokumentacja/S2Mini/Montaz.svg) · [Obudowa](Obudowa/S2Mini/). Profil `s2mini` startuje bez wysyłki CC1101. Dalszy opis dotyczy B3 na C3.

**[Zamówienie 5 sztuk z dostępnym zamiennikiem U2](Zamowienie_5/README.md)** · Osobny komplet plików dla DS8572. Tabela poniżej opisuje wariant bazowy.

Symulator czterech czujników Schrader EG53MA4 na ESP32-C3. **Po włączeniu od razu nadaje.** Używaj wyłącznie na izolowanym stanowisku testowym. [Zasady prób](Dokumentacja/SAFETY.md).

**Przed zamówieniem** wydrukuj [przymiar](Dokumentacja/Fit_B3.pdf) w skali 100% i sprawdź moduł CC1101. Pasowanie fizycznych próbek pozostaje do potwierdzenia. Na jednej płytce montuje się jedno radio, RED albo BLUE.

| Zadanie | Pliki |
|---|---|
| Dobór samochodu do prób | [Modele, roczniki, silniki i numery czujników TPMS](Dokumentacja/Kandydaci.md) |
| Zamówienie w JLCPCB | [Gerbery i wiercenia](JLCPCB/FAB_B3_DFM.zip) · [BOM](JLCPCB/BOM_B3.csv) · [CPL](JLCPCB/CPL_B3.csv) |
| Druk jednej obudowy | [Korpus](Obudowa/B3.stl) + [pokrywa](Obudowa/B3_Lid.stl) + jedna podkładka [RED](Obudowa/RED_spacer.stl) lub [BLUE](Obudowa/BLUE_spacer.stl) |
| Montaż | [Instrukcja i ustawienia zamówienia](Dokumentacja/ORDER.md) · [Lista modułów](Dokumentacja/Zakupy/THT_B3.csv) · [Wycena 5 szt.](Dokumentacja/Zakupy/Estimate_5.csv) |
| Edycja płytki | [KiCad 10](KiCad/Studio.kicad_pro) · [Schemat](Dokumentacja/Schematic.pdf) · [Rysunek PCB](Dokumentacja/Assembly.pdf) |
| Programowanie | [Źródła](Software/src/) · [Panel WWW i demo offline](Software/web/index.html) · [Kompilacja, wgrywanie i obsługa](Software/README.md) · [Profil PROD](production/) |

## Odtworzenie plików

Uruchamiaj polecenia w katalogu głównym repozytorium.

- `bash KiCad/check.sh` sprawdza projekt i odtwarza PDF-y płytki, pliki JLCPCB oraz wycenę na podstawie zapisanych cen. Wymaga KiCad CLI 10.0.8 i Pythona 3.11+. Samą kontrolę zgodności CPL z Gerberami, wierceniami i zapisaną netlistą uruchom przez `python3 KiCad/check_placement.py`.
- Po zmianie wierceń uruchom `python3 KiCad/fit.py` z ReportLab i czcionką DejaVu Sans, aby odtworzyć przymiar.
- `python3 Obudowa/CAD/b3.py` odtwarza wydruki i modele STEP oraz sprawdza kolizje w modelu. Wymaga Pythona 3.12 i build123d 0.14.0.
