from __future__ import annotations  # Typeannotaties later evalueren.

from pathlib import Path  # Bestandspaden verwerken.
import re  # Scriptcommando's herkennen.
from typing import Callable  # Executor-type beschrijven.


COMMAND_PATTERN = re.compile(  # Scriptuitvoercommando herkennen.
    r"^(?:script|scriptrunner)\.run\s+(?:pad|path)\[(?P<path>[^]]+)\]\s*$",  # Pad uit het commando halen.
    re.IGNORECASE,  # Hoofdletterongevoelig zoeken.
)  # Patroon compileren.


def parse_command(command: str) -> Path:  # Commando naar een bestaand pad vertalen.
    if not isinstance(command, str):  # Invoertype controleren.
        raise TypeError("command moet tekst zijn")  # Ongeldige invoer melden.

    match = COMMAND_PATTERN.fullmatch(command.strip())  # Commando valideren.
    if not match:  # Ongeldig commando herkennen.
        raise ValueError(  # Verwachte syntaxis melden.
            "Gebruik: script.run pad[/pad/naar/script.txt]"  # Voorbeeldcommando tonen.
        )  # Ongeldig commando afwijzen.

    path = Path(match.group("path")).expanduser()  # Pad normaliseren.
    if not path.is_file():  # Bestand controleren.
        raise FileNotFoundError(f"Scriptbestand bestaat niet: {path}")  # Ontbrekend script melden.

    return path  # Gevalideerd bestand teruggeven.


def run(  # Scriptbestand uitvoeren.
    command: str,  # Uit te voeren commando ontvangen.
    executor: Callable[[str], bool] | None = None,  # Optionele commandodispatcher ontvangen.
) -> bool:  # Doorgaanstatus teruggeven.
    if executor is None:  # Standaarddispatcher bepalen.
        from main import execute_command  # Hoofdcommandodispatcher laden.

        executor = execute_command  # Dispatcher instellen.

    path = parse_command(command)  # Scriptpad valideren.
    try:  # Scripttekst veilig inlezen.
        lines = path.read_text(encoding="utf-8").splitlines()  # Regels als UTF-8 lezen.
    except UnicodeDecodeError as error:  # Ongeldige tekstcodering afhandelen.
        raise ValueError(f"Script is geen geldig UTF-8-tekstbestand: {path}") from error  # Invoerfout melden.

    for line_number, raw_line in enumerate(lines, start=1):  # Regels met regelnummers doorlopen.
        script_line = raw_line.strip()  # Witruimte verwijderen.
        if not script_line or script_line.startswith("#"):  # Lege regels en commentaar herkennen.
            continue  # Naar de volgende regel gaan.

        print(f"Scriptregel {line_number}: {script_line}")  # Huidige scriptregel tonen.
        try:  # Commando uitvoeren.
            keep_running = executor(script_line)  # Regel naar dispatcher sturen.
        except Exception as error:  # Uitvoeringsfouten aanvullen met regelcontext.
            raise RuntimeError(  # Uitvoeringsfout met bestandslocatie melden.
                f"Fout in {path}, regel {line_number}: {error}"  # Scriptpad en regel opnemen.
            ) from error  # Oorspronkelijke fout behouden.

        if keep_running is False:  # Vroegtijdig stoppen herkennen.
            print(f"Script gestopt op regel {line_number}.")  # Stoppositie melden.
            return False  # Verdere regels overslaan.

    print(f"Script uitgevoerd: {path}")  # Succesvolle uitvoering melden.
    return True  # Doorgaan toestaan.