from importlib import invalidate_caches  # Importcache wissen.
from importlib.util import cache_from_source, module_from_spec, spec_from_file_location  # Dynamische modules laden.
from pathlib import Path  # Bestandspaden verwerken.
from types import ModuleType  # Moduletype gebruiken.
from typing import Any  # Dynamische typen ondersteunen.
import re  # Namen valideren.
import shutil  # Scripts kopiëren.
import sys  # Geladen modules beheren.


BASE_DIR = Path(__file__).resolve().parent  # Installatiemap bepalen.
IMPORTED_DIR = BASE_DIR / "imported"  # Importmap bepalen.
_NAME_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*$")  # Geldige namen definiëren.


def validate_name(name: str, kind: str) -> None:  # Modulenaam valideren.
    if not isinstance(name, str):  # Type controleren.
        raise TypeError(f"{kind} moet tekst zijn")  # Typefout melden.

    if not _NAME_PATTERN.fullmatch(name):  # Naampatroon controleren.
        raise ValueError(
            f"Ongeldige {kind}: {name}. "  # Ongeldige naam opnemen.
            "Gebruik alleen letters, cijfers en underscores."  # Geldige tekens toelichten.
        )  # Ongeldige naam melden.


def import_script(source_path: str) -> str:  # Script naar de importmap kopiëren.
    source = Path(source_path).expanduser().resolve()  # Bronpad normaliseren.

    if not source.exists():  # Bronbestaan controleren.
        raise FileNotFoundError(f"Het script bestaat niet: {source}")  # Ontbrekende bron melden.

    if not source.is_file():  # Bronbestandstype controleren.
        raise ValueError(f"Het pad is geen bestand: {source}")  # Geen bestand melden.

    if source.suffix.lower() != ".py":  # Bestandsextensie controleren.
        raise ValueError("Alleen Python-bestanden met .py zijn toegestaan.")  # Alleen Python accepteren.

    script_name = source.stem  # Scriptnaam bepalen.
    validate_name(script_name, "scriptnaam")  # Scriptnaam valideren.

    destination_dir = IMPORTED_DIR / script_name  # Doelmap bepalen.
    destination_dir.mkdir(parents=True, exist_ok=True)  # Doelmap aanmaken.

    destination = destination_dir / f"{script_name}.py"  # Volledig doelpad bepalen.

    if source != destination.resolve():  # Dubbele bron vermijden.
        shutil.copy2(source, destination)  # Script kopiëren.

    bytecode = cache_from_source(str(destination))  # Bytecodepad bepalen.
    try:  # Oude bytecode verwijderen.
        Path(bytecode).unlink()  # Bytecodebestand wissen.
    except FileNotFoundError:  # Geen bytecode aanwezig.
        pass  # Geen actie nodig.

    sys.modules.pop(f"_imported_{script_name}", None)  # Oude module verwijderen.
    invalidate_caches()  # Importcaches vernieuwen.

    return str(destination)  # Doelpad teruggeven.


def load_script(lib: str) -> ModuleType:  # Geïmporteerde module laden.
    validate_name(lib, "lib")  # Bibliotheeknaam valideren.

    script_file = IMPORTED_DIR / lib / f"{lib}.py"  # Scriptpad bepalen.

    if not script_file.is_file():  # Geïmporteerd script controleren.
        raise ModuleNotFoundError(
            f"Geen script gevonden voor lib '{lib}'. "  # Ontbrekende bibliotheek melden.
            f"Verwacht: {script_file}"  # Verwacht pad tonen.
        )  # Ontbrekend script melden.

    module_name = f"_imported_{lib}"  # Interne modulenaam bepalen.

    if module_name in sys.modules:  # Bestaande module controleren.
        return sys.modules[module_name]  # Reeds geladen module teruggeven.

    spec = spec_from_file_location(module_name, script_file)  # Module-specificatie maken.

    if spec is None or spec.loader is None:  # Geldige loader controleren.
        raise ImportError(
            f"Script kon niet geladen worden: {script_file}"  # Scriptpad in fout opnemen.
        )  # Loaderfout melden.

    module = module_from_spec(spec)  # Moduleobject maken.
    sys.modules[module_name] = module  # Module tijdelijk registreren.

    try:  # Module-uitvoering afhandelen.
        spec.loader.exec_module(module)  # Modulecode uitvoeren.
    except Exception:  # Ladenfout afhandelen.
        sys.modules.pop(module_name, None)  # Mislukte module verwijderen.
        raise  # Oorspronkelijke fout doorgeven.

    return module  # Geladen module teruggeven.

def run(lib: str, com: str, args: dict) -> Any:  # Libraryfunctie aanroepen.
    validate_name(lib, "lib")  # Librarynaam valideren.
    validate_name(com, "command")  # Commandonaam valideren.

    module = load_script(lib)  # Scriptmodule laden.
    function = getattr(module, com, None)  # Gevraagde functie opzoeken.

    if not callable(function):  # Aanroepbare functie controleren.
        raise AttributeError(
            f"{lib}.py bevat geen aanroepbare functie "  # Bibliotheek en probleem toelichten.
            f"'{com}(args)'"  # Verwachte functienaam tonen.
        )  # Ontbrekende functie melden.

    return function(args)  # Functie uitvoeren en resultaat teruggeven.