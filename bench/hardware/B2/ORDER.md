# TPMS Studio B2 · zamówienie pięciu prototypów

Rozpakuj Studio_B2_order.zip. Do JLCPCB wgraj trzy pliki tej samej rewizji, w kolejności z tabeli. Zachowaj wewnętrzny ZIP z Gerberami w całości.

| Etap | Plik | Kontrola |
|---|---|---|
| PCB | FAB_B2_DFM.zip | 44,5 × 30 mm, FR-4, 2 warstwy, 1,6 mm, miedź 1 oz, 5 szt. |
| Montaż PCBA | BOM_B2.csv | 15 pozycji, 27 części na płytkę, montaż od góry |
| Rozmieszczenie | CPL_B2.csv | 27 pozycji Top, jednostki mm, oznaczenie B2 na obu stronach |

Wybierz Economic, jeśli konfigurator akceptuje części i wystające moduły. Sprawdź z producentem szyny technologiczne, podparcie PCB i ewentualne dopłaty za RTG oraz lutowanie przewlekanych łapek ekranu USB. Dołączony kosztorys to szacunek. Zweryfikuj dostępność i kwotę w koszyku.

## Kontrola przed zatwierdzeniem montażu

Porównaj podgląd z Assembly.pdf od strony elementów, z USB na dole. CPL uwzględnia już przesunięcia i obroty. Nie wprowadzaj ich drugi raz. Przy zmianie biblioteki lub zamienniku sprawdź układ wyprowadzeń ponownie.

| Element | Obrót CPL | Widok z góry |
|---|---:|---|
| U1 C2934560 | 0° | Oba rzędy po 9 padów na miedzi. Antena wystaje 6 mm poza górną krawędź. |
| U2 C51118 | 270° | Trzy piny po lewej. Pin 1 u góry po lewej. |
| U3 C2965513 | 180° | 14 × 20 mm, 22 pola, IPX u góry po prawej. Pin 1 u góry po lewej. |
| U4 C5218924 | 270° | Dwa piny na dole. Pin 1 przy kropce na dole po lewej. Wyłącznie TLV803EA30DBZR z tym pinoutem. |
| J1 C2988369 | 0° | Gniazdo w dół. Dwa kołki i cztery łapki w otworach. |
| D1 C2296 | 270° | Katoda ku górze. |
| D2, D3, D4 C48260 | 90° | Trzy dwukierunkowe diody nad J1, długa oś pionowo. Sprawdź małe pola pasty X1SON. |
| SW1 C318884 | 0° | Wyprowadzenia po lewej i prawej stronie. |

C4 ma w B2 wartość 4,7 µF. J3 to puste pola programatora. ANT1 dolutuj ręcznie. Do LCSC służy wyłącznie ANT1_LCSC_5.csv z pięcioma antenami C55084675. THT_B2.csv opisuje też opcję SMA zamiast ANT1. Nie montuj obu anten jednocześnie. Radiator nie jest przewidziany.

## Uruchomienie na stanowisku

Zasilaj wyłącznie z USB-C 5 V. Nie podłączaj 12 V ani zasilania z programatora. J1 służy tylko do zasilania. Przed wgraniem programu sprawdź 3,3 V i EN. Przy pierwszym włączeniu użyj ograniczenia prądowego. Programowanie przez J3 jak dla Studio B1, UART 3,3 V. Płytki z montażu wymagają zaprogramowania.

Po wgraniu Studio B1 radio uruchamia się po każdym restarcie. Próby prowadź na izolowanym stanowisku z przygotowanym torem RF. Symulator podaje syntetyczne ciśnienie i może maskować rzeczywistą awarię opony. Nie używaj go podczas jazdy.
