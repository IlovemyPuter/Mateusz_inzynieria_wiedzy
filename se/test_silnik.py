"""Autotest silnika na bazie wiedza/moja_dziedzina.json."""
from pathlib import Path

from silnik import wczytaj_baze, wnioskuj_w_przod, wnioskuj_wstecz

baza = wczytaj_baze(Path(__file__).parent.parent / "wiedza" / "moja_dziedzina.json")

PRZYPADKI = [
    ({"wolne_godziny": 12, "poziom_energii": "wysoki", "obowiazki_jutro": "brak", "znajomosc_gatunku": "weteran"}, "przejdz_calosc_dzis"),
    ({"wolne_godziny": 12, "poziom_energii": "wysoki", "obowiazki_jutro": "lekkie", "znajomosc_gatunku": "sredni"}, "podziel_na_dwie_sesje"),
    ({"wolne_godziny": 9, "poziom_energii": "wysoki", "obowiazki_jutro": "brak", "znajomosc_gatunku": "weteran"}, "przejdz_speedrunem"),
    ({"wolne_godziny": 7, "poziom_energii": "sredni", "obowiazki_jutro": "brak", "znajomosc_gatunku": "nowicjusz"}, "zagraj_godzine_na_probe"),
    ({"wolne_godziny": 1, "poziom_energii": "sredni", "obowiazki_jutro": "brak", "znajomosc_gatunku": "nowicjusz"}, "odpusc_dzis"),
]

ok = 0
for wejscie, oczekiwane in PRZYPADKI:
    fakty, slad = wnioskuj_w_przod(baza, wejscie)
    w_przod_ok = fakty.get("decyzja_playrooms") == oczekiwane

    zadane = []
    def zapytaj(atrybut, powod):
        """Zastępuje konsolę w teście, zwracając dane z bieżącego przypadku.

        Zapisuje nazwę każdego pytanego atrybutu, aby test mógł wykryć
        wielokrotne pytanie o tę samą daną.
        """
        zadane.append(atrybut)
        return wejscie[atrybut]
    wstecz = wnioskuj_wstecz(baza, "decyzja_playrooms", {}, zapytaj, [])
    wstecz_ok = wstecz == oczekiwane and len(zadane) == len(set(zadane))

    status = "OK " if w_przod_ok and wstecz_ok else "BŁĄD"
    ok += w_przod_ok and wstecz_ok
    print(f"[{status}] {wejscie} -> w przód: {fakty.get('decyzja_playrooms')}, wstecz: {wstecz}, pytań: {len(zadane)}")

print(f"\nZaliczone przypadki: {ok}/{len(PRZYPADKI)}")
