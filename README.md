## Zadanie Z2 — System ekspertowy: Czy zdążę dziś przejść Playrooms?

### Zapis konsultacji w trybie wstecz

```text
=== Wnioskowanie wstecz ===
Jaki jest Twój aktualny poziom energii? (wysoki/sredni/niski) wysoki
Jakie masz obowiązki jutro rano? (brak/lekkie/wazne) brak
Ile masz dzisiaj wolnych godzin na granie? 5
Polecam: podziel_na_dwie_sesje
Reguły: R10 -> R1 -> R19

Analiza przebiegu konsultacji
Silnik zaczął sprawdzanie od pierwszej reguły decyzyjnej (R14), która wymagała ustalenia wniosku pośredniego gotowosc_psychiczna, dlatego w pierwszej 
kolejności zapytał o poziom energii (wysoki) oraz jutrzejsze obowiązki (brak), co pozwoliło odpalić regułę R10 (gotowosc_psychiczna = pelna). Następnie silnik
 przeszedł do kolejnej pasującej reguły (R15), która wymagała sprawdzenia wniosku realny_czas, przez co zapytał o liczbę wolnych godzin (5). Ponieważ 5 godzin 
 uruchomiło regułę R1 (realny_czas = za_malo), silnik odrzucił reguły dla wystarczającego czasu i dopasował regułę R19, nie pytając już o znajomość gatunku, 
 ponieważ ten atrybut nie był potrzebny do podjęcia ostatecznej decyzji.


Strategia kolejności reguł
Reguły w bazie są ułożone według priorytetu bezpieczeństwa i ograniczeń życiowych: reguły wykluczające grę z powodu zmęczenia lub ważnych obowiązków (R8, R9, R14) znajdują się wyżej niż reguły zachęcające do rozgrywki (R15–R20), dzięki czemu w sytuacji konfliktu (np. dużo wolnego czasu przy niskiej energii) system 
zawsze wybierze odpoczynek.

---

### Krok 5: Weryfikacja przed commitem

Uruchom w terminalu po kolei wszystkie trzy polecenia sprawdzające (każde osobno), aby upewnić się, że wszystko działa bez błędów[cite: 1]:

```bash
python se/sprawdz_format.py wiedza/moja_dziedzina.json
python se/test_silnik.py
python se/test_moja_dziedzina.py