import re
import shlex

import scripts.import_manager as import_manager
import scripts.route_to_lib as route_to_lib


ARGUMENT_PATTERN = re.compile(
    r"(?P<naam>[A-Za-z_][A-Za-z0-9_]*)\[(?P<waarde>.+)\]"
)

IMPORT_PATTERN = re.compile(
    r"import\s+script\[(?P<pad>.+)\]",
    re.IGNORECASE,
)


def parse_command(command: str) -> dict:

    onderdelen = shlex.split(command)

    if not onderdelen:
        raise ValueError("Er is geen commando ingevoerd.")

    commando = onderdelen[0]

    if "." not in commando:
        raise ValueError("Gebruik de vorm: lib.com")

    lib, com = commando.split(".", maxsplit=1)

    if not lib or not com:
        raise ValueError("Zowel lib als com moeten ingevuld zijn.")

    argumenten = {}

    for onderdeel in onderdelen[1:]:
        match = ARGUMENT_PATTERN.fullmatch(onderdeel)

        if not match:
            raise ValueError(
                f"Ongeldig argument: {onderdeel}. "
                "Gebruik de vorm naam[waarde]."
            )

        naam = match.group("naam")
        waarde = match.group("waarde")

        if naam in argumenten:
            raise ValueError(
                f"Argument '{naam}' komt meerdere keren voor."
            )

        argumenten[naam] = waarde

    return {
        "lib": lib,
        "com": com,
        "args": argumenten,
    }


def handle_import_command(command: str) -> None:

    match = IMPORT_PATTERN.fullmatch(command)

    if not match:
        raise ValueError(
            "Gebruik: import script[/pad/naar/script.py]"
        )

    bronpad = match.group("pad")
    bestemming = import_manager.import_script(bronpad)

    print(f"Script geïmporteerd naar: {bestemming}")


def execute_command(command: str) -> None:

    if command.lower() == "exit":
        raise SystemExit("Programma gestopt.")

    if command.lower().startswith("import "):
        handle_import_command(command)
        return

    data = parse_command(command)
    print("Data:", data)

    resultaat = route_to_lib.verwerk(data)
    print("Resultaat:", resultaat)


def main() -> None:
    print("Terminal >>>")
    print("Typ 'exit' om te stoppen.\n")

    while True:
        try:
            command = input(">> ").strip()

            if command:
                execute_command(command)

        except (ValueError, TypeError) as fout:
            print(f"Fout: {fout}")

        except (EOFError, KeyboardInterrupt):
            print("\nProgramma gestopt.")
            break

        except Exception as fout:
            print(f"Fout: {type(fout).__name__}: {fout}")

        except SystemExit as fout:
            print(fout)
            break


if __name__ == "__main__":
    main()