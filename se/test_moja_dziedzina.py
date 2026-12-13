"""Autotest własnej bazy wiedzy. Uruchom: python se/test_moja_dziedzina.py"""
from pathlib import Path

from silnik import wczytaj_baze, wnioskuj_w_przod, wnioskuj_wstecz

baza = wczytaj_baze(Path(__file__).parent.parent / "wiedza" / "moja_dziedzina.json")

PRZYPADKI = [
    # T1: Przypadek typowy (dużo czasu, pełna energia, brak obowiązków)
    (
        {"wolne_godziny": 14, "poziom_energii": "wysoki", "obowiazki_jutro": "brak", "znajomosc_gatunku": "sredni"},
        "przejdz_calosc_dzis",
        ["R2", "R10", "R15"],
    ),
    # T2: Przypadek typowy (mało czasu, średnia energia, brak obowiązków)
    (
        {"wolne_godziny": 4, "poziom_energii": "sredni", "obowiazki_jutro": "brak", "znajomosc_gatunku": "nowicjusz"},
        "zagraj_godzine_na_probe",
        ["R1", "R12", "R20"],
    ),
    # T3: Wartość dokładnie na progu (wolne_godziny == 8, granica między R1 [< 8] a R6 [>= 8])
    (
        {"wolne_godziny": 8, "poziom_energii": "wysoki", "obowiazki_jutro": "brak", "znajomosc_gatunku": "weteran"},
        "przejdz_speedrunem",
        ["R6", "R10", "R17"],
    ),
    # T4: Przypadek bez wyniku (brakuje wymaganej danej wejściowej)
    (
        {"wolne_godziny": 12, "poziom_energii": "wysoki"},
        None,
        None,
    ),
    # T5: Konflikt reguł (12h czasu daje realny_czas='wystarczajacy', ale niska energia daje gotowosc='brak';
    # R14 stoi wyżej niż R15, więc decyduje brak energii)
    (
        {"wolne_godziny": 12, "poziom_energii": "niski", "obowiazki_jutro": "brak", "znajomosc_gatunku": "weteran"},
        "odpusc_dzis",
        ["R2", "R8", "R14"],
    ),
]

ok = 0
for wejscie, oczekiwane, oczekiwany_slad in PRZYPADKI:
    fakty, slad = wnioskuj_w_przod(baza, wejscie)
    w_przod_ok = fakty.get("decyzja_playrooms") == oczekiwane and (oczekiwany_slad is None or slad == oczekiwany_slad)

    zadane = []

    def zapytaj(atrybut, powod):
        zadane.append(atrybut)
        return wejscie.get(atrybut)

    wstecz = wnioskuj_wstecz(baza, "decyzja_playrooms", {}, zapytaj, [])
    wstecz_ok = wstecz == oczekiwane and len(zadane) == len(set(zadane))

    status = "OK " if w_przod_ok and wstecz_ok else "BŁĄD"
    ok += w_przod_ok and wstecz_ok
    print(f"[{status}] {wejscie} -> w przód: {fakty.get('decyzja_playrooms')}, wstecz: {wstecz}, pytań: {len(zadane)}")

print(f"\nZaliczone przypadki: {ok}/{len(PRZYPADKI)}")