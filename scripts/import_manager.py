from importlib import invalidate_caches
from importlib.util import cache_from_source, module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType
from typing import Any
import re
import shutil
import sys


BASE_DIR = Path(__file__).resolve().parent
IMPORTED_DIR = BASE_DIR / "imported"
_NAME_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*$")


def validate_name(name: str, kind: str) -> None:
    if not isinstance(name, str):
        raise TypeError(f"{kind} moet tekst zijn")

    if not _NAME_PATTERN.fullmatch(name):
        raise ValueError(
            f"Ongeldige {kind}: {name}. "
            "Gebruik alleen letters, cijfers en underscores."
        )


def import_script(source_path: str) -> str:
    source = Path(source_path).expanduser().resolve()

    if not source.exists():
        raise FileNotFoundError(f"Het script bestaat niet: {source}")

    if not source.is_file():
        raise ValueError(f"Het pad is geen bestand: {source}")

    if source.suffix.lower() != ".py":
        raise ValueError("Alleen Python-bestanden met .py zijn toegestaan.")

    script_name = source.stem
    validate_name(script_name, "scriptnaam")

    destination_dir = IMPORTED_DIR / script_name
    destination_dir.mkdir(parents=True, exist_ok=True)

    destination = destination_dir / f"{script_name}.py"

    # Kopieer niet naar zichzelf.
    if source != destination.resolve():
        shutil.copy2(source, destination)

    # Verwijder de bytecode-cache zodat wijzigingen met dezelfde grootte
    # en dezelfde bestandstijd toch worden geladen.
    bytecode = cache_from_source(str(destination))
    try:
        Path(bytecode).unlink()
    except FileNotFoundError:
        pass

    # Zorg dat een eerder geladen versie opnieuw wordt geladen.
    sys.modules.pop(f"_imported_{script_name}", None)
    invalidate_caches()

    return str(destination)


def load_script(lib: str) -> ModuleType:
    validate_name(lib, "lib")

    script_file = IMPORTED_DIR / lib / f"{lib}.py"

    if not script_file.is_file():
        raise ModuleNotFoundError(
            f"Geen script gevonden voor lib '{lib}'. "
            f"Verwacht: {script_file}"
        )

    module_name = f"_imported_{lib}"

    if module_name in sys.modules:
        return sys.modules[module_name]

    spec = spec_from_file_location(module_name, script_file)

    if spec is None or spec.loader is None:
        raise ImportError(
            f"Script kon niet geladen worden: {script_file}"
        )

    module = module_from_spec(spec)
    sys.modules[module_name] = module

    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(module_name, None)
        raise

    return module

def run(lib: str, com: str, args: dict) -> Any:
    validate_name(lib, "lib")
    validate_name(com, "command")

    module = load_script(lib)
    function = getattr(module, com, None)

    if not callable(function):
        raise AttributeError(
            f"{lib}.py bevat geen aanroepbare functie "
            f"'{com}(args)'"
        )

    return function(args)