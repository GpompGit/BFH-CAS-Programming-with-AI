"""
Challenge 2: Der halluzinierte API

Hinweis: Die im Auftrag erwaehnte Bibliothek "swiss-geo" existiert nicht
auf PyPI. Ein typisches LLM-Halluzinationsmuster. Loesung daher mit der
Python-Standardbibliothek auf Basis der offiziellen Regeln der Schweizer
Post: PLZ = genau 4 Ziffern, Bereich 1000-9999.
"""


def validate_swiss_plz(plz: str) -> bool:
    if not isinstance(plz, str):
        return False
    if len(plz) != 4 or not plz.isascii() or not plz.isdigit():
        return False
    return 1000 <= int(plz) <= 9999


if __name__ == "__main__":
    tests = {
        "3000": True,    # Bern
        "8001": True,    # Zuerich
        "1000": True,    # Lausanne (Untergrenze)
        "9999": True,    # Obergrenze
        "0999": False,   # zu klein, fuehrende Null
        "999":  False,   # nur 3 Ziffern
        "10000": False,  # 5 Ziffern
        "30A0": False,   # Buchstabe
        " 3000": False,  # Whitespace
        "":     False,
    }
    for plz, expected in tests.items():
        got = validate_swiss_plz(plz)
        mark = "OK " if got == expected else "FAIL"
        print(f"{mark}  {plz!r:>8}  -> {got}  (erwartet {expected})")
