"""Silnik wnioskujący — do uzupełnienia na spotkaniu 2. Miejsca do uzupełnienia oznaczono TODO."""
import json
import operator
from pathlib import Path

OPERATORY = {
    "==": operator.eq, "!=": operator.ne,
    ">": operator.gt, ">=": operator.ge,
    "<": operator.lt, "<=": operator.le,
}


def wczytaj_baze(sciezka):
    """Wczytuje bazę wiedzy z pliku JSON zakodowanego w UTF-8.

    Args:
        sciezka: Ścieżka do pliku zawierającego obiekt bazy wiedzy.

    Returns:
        Wartość JSON przekształconą na odpowiadający jej typ Pythona; dla
        oczekiwanego obiektu bazy wiedzy jest to słownik.

    Raises:
        OSError: Gdy pliku nie można odczytać.
        json.JSONDecodeError: Gdy zawartość pliku nie jest poprawnym JSON-em.
    """
    return json.loads(Path(sciezka).read_text(encoding="utf-8"))


def warunek_spelniony(warunek, fakty):
    """Sprawdza pojedynczy warunek reguły na podstawie znanych faktów.

    Warunek ma postać [atrybut, operator, wartość], np.
    ["temperatura", ">", 22]. Brak atrybutu lub jego wartość None oznacza,
    że warunku nie można uznać za spełniony.

    Args:
        warunek: Trójka definiująca atrybut, operator porównania i wartość.
        fakty: Słownik znanych wartości atrybutów.

    Returns:
        True, jeśli atrybut istnieje, ma wartość inną niż None, a porównanie
        jest prawdziwe; w przeciwnym razie False.
    """
    atrybut, op, wartosc = warunek
    return atrybut in fakty and fakty[atrybut] is not None and OPERATORY[op](fakty[atrybut], wartosc)


def regula_spelniona(regula, fakty):
   """Sprawdza, czy wszystkie przesłanki reguły są spełnione.

   Args:
       regula: Reguła zawierająca listę warunków pod kluczem "jesli".
       fakty: Słownik znanych wartości atrybutów.

   Returns:
       True, gdy każdy warunek reguły jest spełniony; False, gdy co najmniej
       jeden warunek nie jest spełniony. Pusta lista warunków spełnia all().

   Note:
       Funkcja korzysta z warunek_spelniony dla każdego warunku. Komentarz
       TODO 1 opisuje wymagane zadanie, a poniższy return zawiera jego
       implementację.
   """
    # TODO 1: zwróć True, jeśli WSZYSTKIE warunki z regula["jesli"] są spełnione.
    # Podpowiedź: funkcja all() i warunek_spelniony().
   return all(warunek_spelniony(w, fakty) for w in regula["jesli"])
   


def wnioskuj_w_przod(baza, fakty):
    """Wyprowadza wnioski z faktów, przeglądając reguły aż do ustalenia stanu.

    Pracuje na kopii wejściowego słownika, aby nie zmieniać danych wywołującego.
    Powtarzane przejścia pozwalają wykorzystać wnioski z wcześniejszego
    przejścia jako przesłanki kolejnych reguł.

    Args:
        baza: Baza wiedzy zawierająca listę reguł w kolejności priorytetu.
        fakty: Początkowe dane wejściowe w postaci słownika atrybut-wartość.

    Returns:
        Krotkę (fakty_po_wnioskowaniu, slad), gdzie slad zawiera identyfikatory
        reguł, które dopisały nowe fakty, w kolejności ich zastosowania.

    Note:
        Dopisywanie wniosków w pętli jest oznaczone jako TODO 2; w obecnym
        stanie funkcja zwraca fakty wejściowe i pusty ślad.
    """
    fakty = dict(fakty)
    slad = []
    zmiana = True
    while zmiana:
        zmiana = False
        for regula in baza["reguly"]:
            atrybut, wartosc = regula["to"]
            # TODO 2: jeśli atrybutu jeszcze nie ma w faktach, a reguła jest spełniona:
            if atrybut not in fakty and regula_spelniona(regula, fakty):
            #   - dopisz fakt,
                fakty[atrybut] = wartosc
            #   - dopisz id reguły do śladu,
                slad.append(regula["id"])
            #   - ustaw zmiana = True (trzeba przejść po regułach jeszcze raz).
                zmiana = True
    return fakty, slad


def wnioskuj_wstecz(baza, cel, fakty, zapytaj, slad=None, powod=None):
    """Próbuje ustalić wartość celu, cofając się do jego przesłanek.

    Dla celu wybiera reguły, które go wyprowadzają, i rekurencyjnie próbuje
    ustalić atrybuty występujące w ich warunkach. Znane wartości zapisuje
    w przekazanym słowniku faktów, aby nie obliczać ani nie pytać o nie ponownie.

    Args:
        baza: Baza wiedzy z deklaracjami atrybutów i regułami.
        cel: Nazwa atrybutu, którego wartość ma zostać ustalona.
        fakty: Znane wartości; słownik jest uzupełniany w trakcie działania.
        zapytaj: Funkcja pobierająca daną wejściową; przyjmuje nazwę atrybutu
            i regułę, która wymaga tej danej.
        slad: Opcjonalna lista identyfikatorów zastosowanych reguł.
        powod: Reguła, której warunek spowodował potrzebę ustalenia celu.

    Returns:
        Ustalona wartość celu albo None, jeśli żadna reguła nie pozwala go
        wyprowadzić.

    Raises:
        ValueError: Gdy cel nie jest zadeklarowany w bazie.

    Note:
        Pytanie o brakującą daną wejściową (TODO 3) i sprawdzanie przesłanek
        reguł (TODO 4) nie są jeszcze zaimplementowane.
    """
    if slad is None:
        slad = []
    if cel in fakty:                                   # już wiemy — nie pytamy drugi raz
        return fakty[cel]
    if cel not in baza["atrybuty"]:
        raise ValueError(f"Niezadeklarowany atrybut: {cel}")

    reguly = [r for r in baza["reguly"] if r["to"][0] == cel]

    # Wniosek bez reguł to luka w bazie: nie pytamy użytkownika o gotową decyzję.
    if not reguly and baza["atrybuty"][cel]["typ"] == "wniosek":
        fakty[cel] = None
        return None
    
    # TODO 3: jeśli nie ma reguł (cel to dana wejściowa), zapytaj użytkownika:
    if not reguly:
    #         fakty[cel] = zapytaj(cel, powod), a potem zwróć fakty[cel].
        fakty[cel] = zapytaj(cel, powod)
        return fakty[cel]

    for regula in reguly:
        spelniona = True
        for atrybut, op, wartosc in regula["jesli"]:
            # TODO 4: ustal atrybut tą samą funkcją (rekurencja):
            #         znana = wnioskuj_wstecz(baza, atrybut, fakty, zapytaj, slad, regula)
            znana = wnioskuj_wstecz(baza, atrybut, fakty, zapytaj, slad, regula)
            #         Jeśli znana jest None albo warunek nie jest spełniony: spelniona = False i break.
            if znana is None or not OPERATORY[op](znana, wartosc):
                spelniona = False
                break
        if spelniona:
            fakty[cel] = regula["to"][1]
            slad.append(regula["id"])
            return fakty[cel]

    fakty[cel] = None
    return None


def opisz_regule(regula):
    """Zwraca czytelny opis reguły."""
    warunki = " ORAZ ".join(
        f"{atrybut} {op} {wartosc!r}"
        for atrybut, op, wartosc in regula["jesli"]
    )
    atrybut, wartosc = regula["to"]
    return f"{regula['id']}: JEŚLI {warunki} TO {atrybut} = {wartosc!r}"


def zapytaj_konsola(baza):
    """Tworzy funkcję, która pobiera i waliduje odpowiedzi w konsoli.

    Args:
        baza: Baza wiedzy z opisami atrybutów, pytaniami i dozwolonymi
            wartościami.

    Returns:
        Funkcję zapytaj(atrybut, powod), zgodną z interfejsem używanym przez
        wnioskuj_wstecz. Funkcja pyta ponownie o niepoprawne odpowiedzi,
        zamienia przecinek dziesiętny na kropkę i konwertuje liczby na float.
    """
    def zapytaj(atrybut, powod):
        """Pobiera odpowiedź dla atrybutu i powtarza pytanie przy błędnym formacie.

        Args:
            atrybut: Nazwa atrybutu wejściowego, o który należy zapytać.
            powod: Reguła, której przesłanka wymaga tej danej.

        Returns:
            Wartość odpowiedzi jako float dla typu liczbowego albo tekst
            zgodny z listą dozwolonych wartości.
        """
        opis = baza["atrybuty"].get(atrybut, {})
        podpowiedz = f" ({'/'.join(opis['wartosci'])})" if "wartosci" in opis else ""
        while True:
            odp = input(f"{opis.get('pytanie', atrybut)}{podpowiedz} ").strip()
            if odp == "?":
                print(f"   Pytam, bo sprawdzam regułę: {opisz_regule(powod)}")
                continue
            if opis.get("typ") == "liczba":
                try:
                    return float(odp.replace(",", "."))
                except ValueError:
                    print("   Podaj liczbę.")
                    continue
            if "wartosci" in opis and odp not in opis["wartosci"]:
                print("   Dozwolone:", ", ".join(opis["wartosci"]))
                continue
            return odp
    return zapytaj

# te 2 funkcje są potrzebne w app.py, aby wyświetlić opis decyzji i ślad reguł
def coto(baza, slad):
    """Zwraca opis końcowego wniosku na podstawie zastosowanych reguł."""
    for regula_id in reversed(slad):
        regula = next((r for r in baza["reguly"] if r["id"] == regula_id), None)
        if regula and "coto" in regula:
            return regula["coto"]
    return "Brak dodatkowego opisu dla uzyskanej decyzji."


def wyjasnij_jak(baza, slad):
    """Zwraca czytelny opis kolejnych zastosowanych reguł."""
    kroki = []
    for regula_id in slad:
        regula = next((r for r in baza["reguly"] if r["id"] == regula_id), None)
        if regula:
            kroki.append(f"{regula['id']}: {regula.get('metafora', 'Brak metafory.')}")
    return kroki


if __name__ == "__main__":
    # Część 5 instrukcji: tu podmieniasz plik bazy i przykładowe fakty na swoje.
    PLIK_BAZY = Path(__file__).parent.parent / "wiedza" / "moja_dziedzina.json"
    FAKTY = {
        "wolne_godziny": 12,
        "poziom_energii": "wysoki",
        "obowiazki_jutro": "brak",
        "znajomosc_gatunku": "weteran",
    }

    baza = wczytaj_baze(PLIK_BAZY)
    cel = baza["cel"]

    print("=== Wnioskowanie w przód ===")
    fakty, slad = wnioskuj_w_przod(baza, FAKTY)
    print("Wynik:", fakty.get(cel), "| reguły:", " -> ".join(slad))

    print("\n=== Wnioskowanie wstecz ===")
    slad = []
    print("Polecam:", wnioskuj_wstecz(baza, cel, {}, zapytaj_konsola(baza), slad))
    print("Reguły:", " -> ".join(slad))
