import re  # Reguliere expressies gebruiken.
import shlex  # Commando's veilig opdelen.

import scripts.filesystem as filesystem  # Bestandscommando's laden.
import scripts.help_manager as help_manager  # Helpteksten laden.
import scripts.import_manager as import_manager  # Scriptimportbeheer laden.
import scripts.route_to_lib as route_to_lib  # Librarycommando's doorsturen.
import scripts.script_runner as script_runner  # Scriptbestanden uitvoeren.

ARGUMENT_PATTERN = re.compile(  # Argumentpatroon definiëren.
    r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)\[(?P<value>[^]]+)\]"  # Argumentpatroon: naam[waarde].
)  # Patroon compileren.
IMPORT_PATTERN = re.compile(  # Importcommando-patroon definiëren.
    r"import\s+script\[(?P<path>[^]]+)\]",  # Importcommando herkennen.
    re.IGNORECASE,  # Hoofdletterongevoelig zoeken.
)  # Patroon compileren.


def parse_command(command: str) -> dict:  # Terminalcommando structureren.
    parts = shlex.split(command)  # Commando opdelen in onderdelen.
    if not parts:  # Leeg commando controleren.
        raise ValueError("Er is geen commando ingevoerd.")  # Lege invoer afwijzen.

    command_name = parts[0]  # Eerste onderdeel als commando.
    lib, separator, com = command_name.partition(".")  # Library en actie scheiden.

    if not separator or not lib or not com:  # Puntnotatie controleren.
        raise ValueError("Gebruik de vorm: lib.com")  # Geldig formaat uitleggen.

    arguments = {}  # Argumenten verzamelen.
    for part in parts[1:]:  # Alle argumentdelen verwerken.
        match = ARGUMENT_PATTERN.fullmatch(part)  # Argumentpatroon controleren.
        if not match:  # Ongeldig deel detecteren.
            raise ValueError(
                f"Ongeldig argument: {part}. Gebruik de vorm naam[waarde]."  # Verwachte argumentvorm tonen.
            )  # Invoerfout melden.

        name = match.group("name")  # Argumentnaam lezen.
        if name in arguments:  # Dubbele namen voorkomen.
            raise ValueError(f"Argument '{name}' komt meerdere keren voor.")  # Duplicaat melden.

        arguments[name] = match.group("value")  # Waarde opslaan.

    return {"lib": lib, "com": com, "args": arguments}  # Geparsed commando teruggeven.


def handle_import_command(command: str) -> None:  # Importcommando verwerken.
    match = IMPORT_PATTERN.fullmatch(command)  # Importcommando valideren.
    if not match:  # Ongeldig formaat detecteren.
        raise ValueError("Gebruik: import script[/pad/naar/script.py]")  # Verwachte syntax tonen.

    destination = import_manager.import_script(match.group("path"))  # Script importeren.
    print(f"Script geïmporteerd naar: {destination}")  # Importlocatie tonen.


def execute_command(command: str) -> bool:  # Een terminalcommando uitvoeren.
    normalized = command.casefold()  # Hoofdletterongevoelige vergelijking.

    if normalized == "exit":  # Stopcommando controleren.
        print("Programma gestopt.")  # Afsluiting melden.
        return False  # Hoofdlus stoppen.

    if normalized == "help":  # Helpcommando controleren.
        help_manager.help()  # Helpmenu tonen.
        return True  # Hoofdlus voortzetten.

    if normalized.startswith("import "):  # Importcommando herkennen.
        handle_import_command(command)  # Import uitvoeren.
        return True  # Hoofdlus voortzetten.

    if normalized.startswith(("script.run", "scriptrunner.run")):  # Scriptuitvoer herkennen.
        return script_runner.run(command, executor=execute_command)  # Scriptcommando uitvoeren.

    if normalized.startswith("filesystem."):  # Bestandsscommando herkennen.
        filesystem.run(command)  # Bestandsactie uitvoeren.
        return True  # Hoofdlus voortzetten.

    data = parse_command(command)  # Commando structureren.
    result = route_to_lib.verwerk(data)  # Libraryfunctie aanroepen.
    print("Data:", data)  # Ontvangen gegevens tonen.
    print("Resultaat:", result)  # Resultaat tonen.
    return True  # Hoofdlus voortzetten.


def main() -> None:  # Interactieve terminal starten.
    print("Terminal >>>")  # Terminal starten.
    print("Typ 'exit' om te stoppen.")  # Stopinstructie tonen.
    print("Typ 'help' voor het helpmenu\n")  # Helpinstructie tonen.

    while True:  # Terminallus uitvoeren.
        try:  # Gebruikersfouten afhandelen.
            command = input(">> ").strip()  # Invoer lezen en trimmen.
            if not command:  # Lege invoer negeren.
                continue  # Nieuwe invoer vragen.

            if not execute_command(command):  # Commando uitvoeren.
                break  # Lus stoppen bij exit.

        except (ValueError, TypeError) as error:  # Invoer- en typefouten afhandelen.
            print(f"Fout: {error}")  # Foutmelding tonen.
        except (EOFError, KeyboardInterrupt):  # Afgebroken invoer afhandelen.
            print("\nProgramma gestopt.")  # Afsluiting melden.
            break  # Lus beëindigen.
        except Exception as error:  # Overige fouten afhandelen.
            print(f"Fout: {type(error).__name__}: {error}")  # Fouttype en melding tonen.


if __name__ == "__main__":  # Alleen direct starten.
    main()  # Hoofdprogramma uitvoeren.