"""
Challenge 3: Prompt vs Prompt - Schweizer IBAN-Validierung

Diese Datei zeigt, wie stark die Prompt-Qualitaet das Resultat beeinflusst.

Variante 1 (vager Prompt: "Validiere eine Schweizer IBAN"):
    -> Oberflaechlicher Check: Laenge + Praefix 'CH'.
    -> Akzeptiert ungueltige IBANs mit falscher Pruefsumme.

Variante 2 (praeziser Prompt: "Validiere CH-IBAN nach ISO 13616, mit Type
    Hints, Docstring, Edge Cases"):
    -> Vollstaendiger Validator inkl. Mod-97-Pruefung gemaess ISO 13616.
    -> Robust gegen None, falsche Typen, Leerzeichen, Kleinbuchstaben.
"""

import re


# --------------------------------------------------------------------------
# Variante 1 - vager Prompt
# --------------------------------------------------------------------------

def validate_swiss_iban_naive(iban):
    """Naive Validierung - nur Laenge und Laendercode."""
    iban = iban.replace(" ", "")
    return len(iban) == 21 and iban.startswith("CH")


# --------------------------------------------------------------------------
# Variante 2 - praeziser Prompt (ISO 13616)
# --------------------------------------------------------------------------

_CH_IBAN_RE = re.compile(r"^CH\d{2}\d{5}[A-Z0-9]{12}$")


def _iban_to_numeric(iban: str) -> int:
    """Wandelt eine IBAN in die fuer Mod-97 noetige Ganzzahl um.

    Die ersten 4 Zeichen werden ans Ende verschoben; jeder Buchstabe wird
    durch seinen Zahlenwert ersetzt (A=10, B=11, ..., Z=35).
    """
    rearranged = iban[4:] + iban[:4]
    return int("".join(str(ord(c) - 55) if c.isalpha() else c for c in rearranged))


def validate_swiss_iban(iban: str) -> bool:
    """Validiert eine Schweizer IBAN nach ISO 13616.

    Geprueft wird:
      * Typ ist ``str`` (alles andere -> ``False``, keine Exception)
      * Nach Entfernen von Leerzeichen und Hochstellen exakt 21 Zeichen
      * Praefix ``CH`` + 2 Pruefziffern + 5-stellige IID + 12 alphanumerische
        Zeichen Kontonummer
      * Mod-97-Pruefsumme ergibt 1

    Edge Cases:
      * ``None`` / Nicht-String                -> ``False``
      * Leerer String                          -> ``False``
      * Eingabe mit Leerzeichen (Druckform)    -> normalisiert
      * Kleinbuchstaben                        -> auf Grossbuchstaben gehoben
      * Andere Laendercodes (DE, LI, ...)      -> ``False``

    Args:
        iban: Die zu pruefende IBAN als String.

    Returns:
        ``True`` wenn die IBAN strukturell und prueftechnisch gueltig ist,
        sonst ``False``.

    Beispiele:
        >>> validate_swiss_iban("CH5604835012345678009")
        True
        >>> validate_swiss_iban("CH93 0076 2011 6238 5295 7")
        True
        >>> validate_swiss_iban("CH9300762011623852958")  # falsche Pruefziffer
        False
        >>> validate_swiss_iban(None)
        False
    """
    if not isinstance(iban, str):
        return False
    cleaned = iban.replace(" ", "").upper()
    if not _CH_IBAN_RE.match(cleaned):
        return False
    return _iban_to_numeric(cleaned) % 97 == 1


# --------------------------------------------------------------------------
# Vergleich beider Varianten
# --------------------------------------------------------------------------

if __name__ == "__main__":
    # Pflicht-Asserts aus der Aufgabenstellung
    assert validate_swiss_iban('CH5604835012345678009') == True
    assert validate_swiss_iban('CH00000000000') == False
    assert validate_swiss_iban('DE89370400440532013000') == False
    print("Pflicht-Asserts: OK\n")

    tests = {
        # gueltige IBANs
        "CH9300762011623852957":      True,
        "CH93 0076 2011 6238 5295 7": True,   # mit Leerzeichen
        "ch9300762011623852957":      True,   # Kleinbuchstaben
        "CH5604835012345678009":      True,   # aus Aufgabenstellung
        # ungueltige IBANs
        "CH9300762011623852958":      False,  # falsche Pruefziffer
        "DE89370400440532013000":     False,  # nicht CH
        "CH93007620116238529":        False,  # zu kurz
        "CH930076201162385295799":    False,  # zu lang
        "CH93 0076 2011 6238 52X5 7": False,  # ungueltiges Zeichen in IID
        "":                           False,
        None:                         False,
    }

    print(f"{'IBAN':<32}  {'naiv':<6}  {'iso13616':<9}  erwartet")
    print("-" * 70)
    for iban, expected in tests.items():
        try:
            naive = validate_swiss_iban_naive(iban) if isinstance(iban, str) else False
        except Exception:
            naive = "EXC"
        precise = validate_swiss_iban(iban)
        flag = " " if precise == expected else "<- FAIL"
        print(f"{str(iban)!r:<32}  {str(naive):<6}  {str(precise):<9}  {expected}  {flag}")
