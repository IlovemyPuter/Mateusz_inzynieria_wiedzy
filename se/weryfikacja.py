"""Weryfikacja bazy wiedzy (odpowiednik programu Cake z pakietu SPHINX) — do uzupełnienia na spotkaniu 3.
Uruchom: python se/weryfikacja.py wiedza/kawa_z_bledami.json
"""
import sys
from pathlib import Path

from silnik import OPERATORY, wczytaj_baze


def weryfikuj(baza):
    """Zwraca listę (poziom, komunikat); poziom to 'BŁĄD' albo 'UWAGA'."""
    raport = []
    atrybuty = baza["atrybuty"]
    reguly = baza["reguly"]

    # Test 1 (gotowy): powtórzone identyfikatory reguł
    ids = [r["id"] for r in reguly]
    for id_ in sorted({i for i in ids if ids.count(i) > 1}):
        raport.append(("BŁĄD", f"Powtórzony identyfikator reguły {id_}"))

    # Test 2 (gotowy): niezadeklarowane atrybuty i nieznane operatory w warunkach
    for r in reguly:
        for atr, op, wart in r["jesli"]:
            if atr not in atrybuty:
                raport.append(("BŁĄD", f"{r['id']}: niezadeklarowany atrybut '{atr}'"))
            if op not in OPERATORY:
                raport.append(("BŁĄD", f"{r['id']}: nieznany operator '{op}'"))

    # TODO 3: wartości spoza dziedziny — dla atrybutów z listą "wartosci"
    #         sprawdź warunki z operatorem == lub != (BŁĄD).
    # Test 3: wartości spoza dziedziny
    for r in reguly:
        for atr, op, wart in r["jesli"]:
            opis = atrybuty.get(atr)
            if opis and "wartosci" in opis and op in ("==", "!="):
                if wart not in opis["wartosci"]:
                    raport.append(("BŁĄD", f"{r['id']}: wartość '{wart}' jest spoza dziedziny atrybutu '{atr}'"))

    # TODO 4: nieużywane atrybuty wejściowe (typ inny niż "wniosek", nieobecne w żadnym warunku)
    #         oraz nieużywane wartości atrybutów typu "wybor" (UWAGA).
    # Test 4: nieużywane atrybuty i wartości wyboru
    uzyte_atrybuty = {
        atr
        for r in reguly
        for atr, op, wart in r["jesli"]
    }
    for nazwa, opis in atrybuty.items():
        if opis["typ"] != "wniosek" and nazwa not in uzyte_atrybuty:
            raport.append(("UWAGA", f"Atrybut wejściowy '{nazwa}' nie jest używany w żadnej regule"))

        if opis["typ"] == "wybor":
            uzyte_wartosci = {
                wart
                for r in reguly
                for atr, op, wart in r["jesli"]
                if atr == nazwa and op in ("==", "!=")
            }
            for wart in opis["wartosci"]:
                if wart not in uzyte_wartosci:
                    raport.append(("UWAGA", f"Atrybut '{nazwa}': nieużywana wartość '{wart}'"))

    # TODO 5: warunek niemożliwy do spełnienia — warunek atr == wart, gdzie atr jest typu "wniosek",
    #         a żadna reguła nie ma wniosku ["atr", "wart"] (BŁĄD).
    # Test 5: warunki wniosków niemożliwe do spełnienia
    mozliwe_wnioski = {tuple(r["to"]) for r in reguly}
    for r in reguly:
        for atr, op, wart in r["jesli"]:
            if op == "==" and atr in atrybuty and atrybuty[atr]["typ"] == "wniosek":
                if (atr, wart) not in mozliwe_wnioski:
                    raport.append(("BŁĄD", f"{r['id']}: niemożliwy warunek '{atr} == {wart}'"))

    # TODO 6: porównaj każdą parę reguł (warunki zamień na zbiory krotek: {tuple(w) for w in r["jesli"]}):
    #   - te same warunki i ten sam wniosek       -> duplikat (UWAGA)
    #   - te same warunki, inna wartość wniosku   -> sprzeczność (BŁĄD)
    #   - ten sam wniosek, warunki A ⊂ warunki B  -> B jest pochłaniana przez A (UWAGA)
    # Test 6: duplikaty, sprzeczności i pochłanianie reguł
    for i, r1 in enumerate(reguly):
        warunki1 = {tuple(w) for w in r1["jesli"]}
        wniosek1 = tuple(r1["to"])

        for r2 in reguly[i + 1:]:
            warunki2 = {tuple(w) for w in r2["jesli"]}
            wniosek2 = tuple(r2["to"])

            if warunki1 == warunki2 and wniosek1 == wniosek2:
                raport.append(("UWAGA", f"Duplikat reguł {r1['id']} i {r2['id']}"))
            elif warunki1 == warunki2 and wniosek1 != wniosek2:
                raport.append(("BŁĄD", f"Sprzeczność reguł {r1['id']} i {r2['id']}"))

            if wniosek1 == wniosek2 and warunki1 < warunki2:
                raport.append(("UWAGA", f"Reguła {r2['id']} jest pochłaniana przez {r1['id']}"))
            elif wniosek1 == wniosek2 and warunki2 < warunki1:
                raport.append(("UWAGA", f"Reguła {r1['id']} jest pochłaniana przez {r2['id']}"))

    # TODO 7: cel główny baza["cel"] musi być wnioskiem co najmniej jednej reguły (BŁĄD).
    # Test 7: cel główny musi być wnioskiem co najmniej jednej reguły
    cele_regul = {r["to"][0] for r in reguly}
    if baza["cel"] not in cele_regul:
        raport.append(("BŁĄD", f"Cel główny '{baza['cel']}' nie jest wnioskiem żadnej reguły"))

    return raport


if __name__ == "__main__":
    plik = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "wiedza" / "kawa.json"
    wyniki = weryfikuj(wczytaj_baze(plik))
    if not wyniki:
        print("Baza wiedzy nie zawiera wykrytych problemów.")
    for poziom, komunikat in wyniki:
        print(f"[{poziom}] {komunikat}")
    print(f"\nZnaleziono: {len(wyniki)} (w kawa_z_bledami.json jest 10 problemów do wykrycia)")
