from __future__ import annotations

import re
import shutil
import sys
from importlib import invalidate_caches
from importlib.util import cache_from_source, module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType
from typing import Any, Mapping

__all__ = ["validate_name", "import_script", "load_script", "run"]

BASE_DIR = Path(__file__).resolve().parent
IMPORTED_DIR = BASE_DIR / "imported"

_NAME_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _internal_module_name(lib: str) -> str:
    return f"_imported_{lib}"


def validate_name(name: str, kind: str) -> None:
    if not isinstance(name, str):
        raise TypeError(f"{kind} moet tekst zijn")

    if not _NAME_PATTERN.fullmatch(name):
        raise ValueError(
            f"Ongeldige {kind}: {name!r}. "
            "Gebruik alleen letters, cijfers en underscores, "
            "en begin niet met een cijfer."
        )


def import_script(source_path: str | Path) -> str:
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

    # Niet kopiëren als de bron al op de doelbestemming ligt.
    if source != destination.resolve():
        shutil.copy2(source, destination)

    # Oude bytecode weggooien, anders kan Python een verouderde versie laden.
    Path(cache_from_source(str(destination))).unlink(missing_ok=True)

    # Een eerder geladen versie uit het geheugen verwijderen.
    sys.modules.pop(_internal_module_name(script_name), None)
    invalidate_caches()

    return str(destination)


def load_script(lib: str) -> ModuleType:
    validate_name(lib, "lib")

    script_file = IMPORTED_DIR / lib / f"{lib}.py"
    if not script_file.is_file():
        raise ModuleNotFoundError(
            f"Geen script gevonden voor lib '{lib}'. Verwacht: {script_file}"
        )

    module_name = _internal_module_name(lib)

    cached_module = sys.modules.get(module_name)
    if cached_module is not None:
        return cached_module

    spec = spec_from_file_location(module_name, script_file)
    if spec is None or spec.loader is None:
        raise ImportError(f"Script kon niet geladen worden: {script_file}")

    module = module_from_spec(spec)

    # Tijdelijk registreren vóór uitvoering: het script kan tijdens het laden
    # naar zichzelf verwijzen via sys.modules.
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        # Een mislukt geladen module nooit in sys.modules achterlaten.
        sys.modules.pop(module_name, None)
        raise

    return module


def run(lib: str, com: str, args: Mapping[str, Any]) -> Any:
    validate_name(lib, "lib")
    validate_name(com, "command")

    module = load_script(lib)
    function = getattr(module, com, None)

    if not callable(function):
        raise AttributeError(
            f"Module '{lib}' bevat geen aanroepbare functie '{com}(args)'."
        )

    return function(args)
