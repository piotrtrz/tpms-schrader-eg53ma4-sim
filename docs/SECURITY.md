# TPMS Studio B1/B2 i DPF Monitor A5 na ESP32-C3

ESP-IDF to oprogramowanie na komputerze. Katalog `production/` zawiera wspólną
konfigurację i kontrolę zabezpieczeń. Wybór `tpsim` kompiluje Studio z panelem
WWW, a `dpf_a5` kompiluje AUTO ze źródeł drugiego repozytorium. Oba projekty
mają oddzielne aplikacje i klucze podpisu. Starszy ESP32-S2 z głównego
`platformio.ini` i `tools/package_release.sh` pozostaje prototypem DEV.

## DEV na niezabezpieczonych prototypach

- Studio można zbudować przez `sh bench/flash-image.sh`. Wyniki trafiają do
  `artifacts/studio-dev/`. [Instrukcja UART](../bench/README.md#programowanie-jak-w-dpf-monitor-a4)
  opisuje dostęp do hasła z przyciskiem NEXT. Panel wyświetla numer płytki.
- DPF zachowuje tryby AUTO i OFFLINE z diagnostyką UART. Kompilację opisuje
  `Software/Kompilacja_DPFM.md` w repozytorium DPF Monitor.
- Numery składają się z prefiksu i 12 znaków hex fabrycznego MAC. Polecenie
  `python3 tools/tpsim_serial.py 24:6F:28:01:02:03` zwraca `TPSIM-246F28010203`.
  Numer DPF ma prefiks `DPFM-`. MAC interfejsu punktu dostępowego może się różnić.
  Numery urządzeń są publiczne i niezależne od identyfikatorów kół.

## PROD na komputerze

Aktywuj [ESP-IDF 5.5.5 dla C3](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32c3/get-started/index.html).
Użyj Pythona z tego środowiska wraz z esptool 4.14 i esp-idf-nvs-partition-gen.
[Arduino-ESP32 3.3.12](https://docs.espressif.com/projects/arduino-esp32/en/latest/esp-idf_component.html)
jest komponentem ESP-IDF. Skrypt domyślnie korzysta z pakietu Arduino w PlatformIO
oraz biblioteki SmartRC z kompilacji DEV Studio (commit `de6757ef633b3e626dae5c7835cdb66ab53f9a1d`).
Możesz wskazać katalogi źródeł przez `ARDUINO_CORE` i `CC1101_DIR` (ścieżki bezwzględne).
Dla DPF ustaw `DPF_ROOT`, gdy repozytorium znajduje się poza `../dpfmonitor`.

W katalogu głównym TPMS wybierz właściwe polecenie.

```bash
bash production/build.sh tpsim
bash production/build.sh dpf_a5
```

W `artifacts/tpsim/` i `artifacts/dpf_a5/` powstają jawne, niepodpisane pliki
pośrednie. Nie używaj na nich `idf.py flash`. Poniższe czynności pracują tylko
na plikach. Nie łączą się z płytką ani nie zapisują eFuse.

### Klucze, etykiety i aktualizacje

Na prywatnym stanowisku wybierz katalog poza Git na szyfrowanym dysku.
Zachowaj kopię zapasową. Użyj `init` raz dla każdej rodziny. Istniejący katalog
rodziny chroni klucze przed ponownym utworzeniem.

```bash
VAULT="$HOME/esp-keys"
python tools/production.py init tpsim --vault "$VAULT"
python tools/production.py init dpf_a5 --vault "$VAULT"
```

Odczytaj fabryczny MAC przed aktywacją zabezpieczeń, np. przez
`python -m esptool --chip esp32c3 --port /dev/ttyUSB0 read_mac`. Zastąp poniższe
przykłady adresem właściwej sztuki. Użyj `new` raz dla każdej płytki.

```bash
python tools/production.py new tpsim 24:6F:28:01:02:03 --vault "$VAULT"
python tools/production.py new dpf_a5 24:6F:28:01:02:04 --vault "$VAULT"
```

W katalogu rodziny i numeru seryjnego powstaną podpisane i zweryfikowane
obrazy, tablica partycji, losowy klucz `flash.xts`, zaszyfrowane ustawienia
i ich klucze. Plik `label.txt` zawiera numer seryjny, a dla Studio również
indywidualne hasło Wi-Fi. Przekaż je właścicielowi prywatnie. PROD nie ujawnia
go przez UART. DPF PROD nie przyjmuje poleceń ani danych CSV.

Po przebudowaniu aplikacji przygotuj aktualizację dla istniejącej sztuki.

```bash
python tools/production.py update tpsim 24:6F:28:01:02:03 --vault "$VAULT"
python tools/production.py update dpf_a5 24:6F:28:01:02:04 --vault "$VAULT"
```

Do aktualizacji służy wyłącznie `updates/<numer>-<skrót>.xts.bin` w katalogu
rodziny. Plik zawiera podpisaną aplikację zaszyfrowaną dla danej sztuki
i adresu `0x20000`. Nie szyfruj go ponownie. Układ ma jedną partycję aplikacji,
bez OTA i automatycznego powrotu do wcześniejszej wersji.

## Pierwsze uruchomienie na sprzęcie

**Etap niezweryfikowany sprzętowo.** Pierwszy start podpisanego bootloadera
może nieodwracalnie zaprogramować eFuse. Przed nim sprawdź rewizję C3
(minimum v0.3), stan eFuse, zgodność MAC z etykietą, kopię kluczy i zasilanie.
Aby zachować aktualizacje przez UART, klucz XTS-AES-128 z `flash.xts` danej
sztuki musi trafić do odpowiednio chronionego bloku eFuse przed pierwszym
startem. Bez niego bootloader może wygenerować inny, niedostępny klucz.

| Adres | Plik pierwszej instalacji | Zawartość przed pierwszym startem |
|---|---|---|
| 0x0 | bootloader.bin | podpisany, jawny |
| 0x10000 | partitions.bin | tablica partycji |
| 0x11000 | nvs.bin | zaszyfrowane NVS z numerem urządzenia |
| 0x1E000 | keys/nvs_keys.bin | prywatne klucze NVS, szyfrowane przez bootloader |
| 0x20000 | app.bin | podpisana, jawna aplikacja |

Po pierwszym uruchomieniu sprawdź na płytce próbnej podpis, szyfrowanie
Release, blokady obu interfejsów JTAG, Secure Download, ponowny start
i aktualizację przez J3. Program sprawdza te ustawienia oraz zgodność
numeru w NVS z fabrycznym MAC przed uruchomieniem radia lub CAN. Utrata
NVS wymaga odtworzenia danych sztuki. Aktualizacja DEV nie zachowuje tego układu.

Dokumentacja producenta obejmuje [Secure Boot V2](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32c3/security/secure-boot-v2.html),
[Flash Encryption](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32c3/security/flash-encryption.html)
i [NVS Encryption](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32c3/api-reference/storage/nvs_encryption.html).
