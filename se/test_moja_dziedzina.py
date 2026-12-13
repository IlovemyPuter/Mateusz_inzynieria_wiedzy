"""Autotest własnej bazy wiedzy."""
from pathlib import Path
from silnik import wczytaj_baze, wnioskuj_wstecz, wnioskuj_w_przod

baza = wczytaj_baze(Path(__file__).parent.parent / "wiedza" / "moja_dziedzina.json")

PRZYPADKI = [
    ({"temperatura": 25, "pora_dnia": "rano", "dodatek": "brak", "kofeina_ok": "tak"}, "cold brew", ["R1", "R4", "R11"]),
    ({"temperatura": 22, "pora_dnia": "rano", "dodatek": "brak", "kofeina_ok": "tak"}, "espresso", ["R2", "R4", "R15"]),
    ({"temperatura": -50, "pora_dnia": "rano", "dodatek": "nieznany", "kofeina_ok": "tak"}, None, None),
    ({"temperatura": 15, "pora_dnia": "rano", "dodatek": "mleko", "kofeina_ok": "nie"}, "latte bezkofeinowe", ["R2", "R3", "R8"]),
    ({"temperatura": 18, "pora_dnia": "wieczór", "dodatek": "mleko", "kofeina_ok": "tak"}, "latte bezkofeinowe", ["R2", "R6", "R8"]),
]

ok = 0
for wejscie, oczekiwane, oczekiwany_slad in PRZYPADKI:
    fakty, slad = wnioskuj_w_przod(baza, wejscie)
    w_przod_ok = fakty.get("kawa") == oczekiwane and (oczekiwany_slad is None or slad == oczekiwany_slad)

    zadane = []
    def zapytaj(atrybut, powod):
        zadane.append(atrybut)
        return wejscie.get(atrybut)

    wstecz = wnioskuj_wstecz(baza, "kawa", {}, zapytaj, [])
    wstecz_ok = wstecz == oczekiwane and len(zadane) == len(set(zadane))

    status = "OK " if w_przod_ok and wstecz_ok else "BŁĄD"
    ok += int(w_przod_ok and wstecz_ok)
    print(f"[{status}] {wejscie} -> w przód: {fakty.get('kawa')}, wstecz: {wstecz}, pytań: {len(zadane)}")

print(f"\nZaliczone przypadki: {ok}/{len(PRZYPADKI)}")