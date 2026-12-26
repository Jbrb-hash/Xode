import json  # JSON-codec laden.
from typing import Any  # Dynamische typen ondersteunen.

from scripts import import_manager  # Scriptuitvoer laden.


def verwerk(data: dict[str, Any] | str) -> Any:  # Invoer valideren en doorsturen.
    if isinstance(data, str):  # Tekstinvoer herkennen.
        try:  # JSON proberen te lezen.
            data = json.loads(data)  # Tekst naar gegevens converteren.
        except json.JSONDecodeError as fout:  # Ongeldige JSON afhandelen.
            raise ValueError("Ongeldige JSON-string") from fout  # Geldige invoer eisen.

    if not isinstance(data, dict):  # Dictionarytype controleren.
        raise TypeError("data moet een dictionary of JSON-string zijn")  # Typefout melden.

    lib = data.get("lib")  # Bibliotheeknaam lezen.
    com = data.get("com")  # Commando lezen.
    args = data.get("args", {})  # Argumenten lezen.

    if not isinstance(lib, str):  # Bibliotheektype controleren.
        raise TypeError("'lib' moet tekst zijn")  # Typefout melden.

    if not isinstance(com, str):  # Commandotype controleren.
        raise TypeError("'com' moet tekst zijn")  # Typefout melden.

    if not isinstance(args, dict):  # Argumenttype controleren.
        raise TypeError("'args' moet een dictionary zijn")  # Typefout melden.

    return import_manager.run(lib=lib, com=com, args=args)  # Geïmporteerde functie uitvoeren.