from pathlib import Path  # Padbewerkingen ondersteunen.
import re  # Commando's en argumenten herkennen.
import shutil  # Bestanden en mappen kopiëren/verplaatsen.


COMMANDO_REGEX = re.compile(  # Filesystem-commando-patroon definiëren.
    r"^filesystem(?:\.|\s+)([a-zA-Z_][a-zA-Z0-9_]*)",  # Filesystem-actie herkennen.
    re.IGNORECASE,  # Hoofdletters negeren.
)  # Patroon compileren.
ARGUMENT_REGEX = re.compile(  # Argumentpatroon definiëren.
    r"([a-zA-Z_][a-zA-Z0-9_]*)\[(.*?)\]",  # Naam[waarde] herkennen.
    re.DOTALL,  # Meerdere tekens insluiten.
)  # Patroon compileren.


def verwerk_argumenten(command: str) -> tuple[str, dict[str, str]]:  # Actie en argumenten parseren.
    command = command.strip()  # Witruimte verwijderen.
    match = COMMANDO_REGEX.match(command)  # Commando analyseren.

    if not match:  # Ongeldige vorm controleren.
        raise ValueError("Gebruik: filesystem.command argument[waarde]")  # Verwachte syntax tonen.

    actie = match.group(1).lower()  # Actienaam normaliseren.
    tekst = command[match.end():]  # Rest na commando bewaren.
    argumenten = {}  # Argumenten initialiseren.

    for naam, waarde in ARGUMENT_REGEX.findall(tekst):  # Alle argumenten vinden.
        if naam in argumenten:  # Dubbel argument controleren.
            raise ValueError(f"Argument '{naam}' komt meerdere keren voor.")  # Duplicaat melden.
        argumenten[naam] = waarde  # Argument bewaren.

    return actie, argumenten  # Geparseerde actie teruggeven.


def verplicht(argumenten: dict[str, str], naam: str) -> str:  # Verplicht argument ophalen.
    if naam not in argumenten:  # Vereist argument controleren.
        raise ValueError(f"Argument ontbreekt: {naam}[waarde]")  # Ontbrekende invoer melden.
    return argumenten[naam]  # Waarde teruggeven.


def maak_oudermap(pad: Path) -> None:  # Ouderpad aanmaken.
    pad.parent.mkdir(parents=True, exist_ok=True)  # Ouderpad aanmaken.


def controleer_pad(pad: Path) -> None:  # Padbestaan controleren.
    if not pad.exists():  # Bestaan van pad controleren.
        raise FileNotFoundError(f"Pad bestaat niet: {pad}")  # Ontbrekend pad melden.


def controleer_bron(bron: Path) -> None:  # Bronbestaan controleren.
    if not bron.exists():  # Brondbestand controleren.
        raise FileNotFoundError(f"Bron bestaat niet: {bron}")  # Ontbrekende bron melden.


def run(command: str) -> None:  # Filesystem-commando uitvoeren.
    actie, argumenten = verwerk_argumenten(command)  # Commando parseren.

    if actie in {"mkdir", "makedir", "folder"}:  # Mapaanmaak herkennen.
        pad = Path(verplicht(argumenten, "pad"))  # Padargument lezen.
        pad.mkdir(parents=True, exist_ok=True)  # Map recursief aanmaken.
        print(f"Map aangemaakt: {pad}")  # Aanmaak melden.

    elif actie in {"touch", "create"}:  # Bestandaanmaak herkennen.
        pad = Path(verplicht(argumenten, "pad"))  # Padargument lezen.
        maak_oudermap(pad)  # Ouderpad aanmaken.
        pad.touch(exist_ok=True)  # Leeg bestand aanmaken.
        print(f"Bestand aangemaakt: {pad}")  # Aanmaak melden.

    elif actie in {"write", "write_file"}:  # Bestandsschrijven herkennen.
        pad = Path(verplicht(argumenten, "pad"))  # Padargument lezen.
        inhoud = verplicht(argumenten, "inhoud")  # Tekstargument lezen.
        maak_oudermap(pad)  # Ouderpad aanmaken.
        pad.write_text(inhoud, encoding="utf-8")  # Tekst naar bestand schrijven.
        print(f"Bestand geschreven: {pad}")  # Schrijven melden.

    elif actie in {"read", "read_file", "cat"}:  # Lezen herkennen.
        pad = Path(verplicht(argumenten, "pad"))  # Padargument lezen.
        controleer_pad(pad)  # Padbestaan controleren.

        if not pad.is_file():  # Bestandstype controleren.
            raise IsADirectoryError(f"Dit is geen bestand: {pad}")  # Mapfout melden.

        print(pad.read_text(encoding="utf-8"))  # Bestandinhoud tonen.

    elif actie in {"ls", "list"}:  # Bestandslijst herkennen.
        pad = Path(argumenten.get("pad", "."))  # Optioneel pad lezen.
        controleer_pad(pad)  # Padbestaan controleren.

        if pad.is_file():  # Bestandspad behandelen.
            print(pad)  # Pad tonen.
            return  # Functie afsluiten.

        for item in sorted(pad.iterdir()):  # Inhoud alfabetisch verwerken.
            soort = "MAP" if item.is_dir() else "BESTAND"  # Itemtype bepalen.
            print(f"[{soort}] {item}")  # Item tonen.

    elif actie in {"copy", "cp"}:  # Kopiëren herkennen.
        bron = Path(verplicht(argumenten, "bron"))  # Bronpad lezen.
        doel = Path(verplicht(argumenten, "doel"))  # Doelpad lezen.
        controleer_bron(bron)  # Brondpad controleren.
        maak_oudermap(doel)  # Doelmap aanmaken.

        if bron.is_dir():  # Brongtype controleren.
            shutil.copytree(bron, doel, dirs_exist_ok=True)  # Map kopiëren.
        else:  # Anders bestand kopiëren.
            shutil.copy2(bron, doel)  # Bestand kopiëren.

        print(f"Gekopieerd: {bron} -> {doel}")  # Kopie melden.

    elif actie in {"move", "mv", "rename"}:  # Verplaatsen herkennen.
        bron = Path(verplicht(argumenten, "bron"))  # Bronpad lezen.
        doel = Path(verplicht(argumenten, "doel"))  # Doelpad lezen.
        controleer_bron(bron)  # Brondpad controleren.
        maak_oudermap(doel)  # Doelmap aanmaken.
        shutil.move(str(bron), str(doel))  # Item verplaatsen.
        print(f"Verplaatst: {bron} -> {doel}")  # Verplaatsing melden.

    elif actie in {"delete", "remove", "rm"}:  # Verwijderen herkennen.
        pad = Path(verplicht(argumenten, "pad"))  # Padargument lezen.
        controleer_pad(pad)  # Padbestaan controleren.

        if pad.is_dir():  # Map verwijderen.
            shutil.rmtree(pad)  # Map recursief verwijderen.
        else:  # Anders bestand verwijderen.
            pad.unlink()  # Bestand verwijderen.

        print(f"Verwijderd: {pad}")  # Verwijdering melden.

    elif actie in {"exists", "check"}:  # Controleactie herkennen.
        pad = Path(verplicht(argumenten, "pad"))  # Padargument lezen.
        melding = "Bestaat" if pad.exists() else "Bestaat niet"  # Status bepalen.
        print(f"{melding}: {pad}")  # Bestandsstatus tonen.

    else:  # Onbekende actie.
        raise ValueError(f"Onbekend filesystem-commando: {actie}")  # Onbekend commando melden.