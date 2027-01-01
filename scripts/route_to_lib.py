from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from scripts import import_manager

__all__ = ["verwerk"]


@dataclass(frozen=True, slots=True)
class _Verzoek:
    lib: str
    com: str
    args: dict[str, Any]


def verwerk(data: dict[str, Any] | str | bytes) -> Any:
    verzoek = _parse_en_valideer(data)
    return import_manager.run(lib=verzoek.lib, com=verzoek.com, args=verzoek.args)


def _parse_en_valideer(data: object) -> _Verzoek:
    payload = _naar_dict(data)

    args = payload.get("args", {})
    if args is None:  # "args": null betekent gewoon: geen argumenten.
        args = {}
    if not isinstance(args, dict):
        raise TypeError(
            f"'args' moet een dictionary zijn, kreeg {type(args).__name__}"
        )

    return _Verzoek(
        lib=_vereiste_tekst(payload, "lib"),
        com=_vereiste_tekst(payload, "com"),
        args=dict(args),  # Kopie, zodat de aanroeper niet wordt gemuteerd.
    )


def _naar_dict(data: object) -> Mapping[str, Any]:
    if isinstance(data, (str, bytes, bytearray)):
        try:
            data = json.loads(data)
        except json.JSONDecodeError as fout:
            raise ValueError("Ongeldige JSON-string") from fout

    if not isinstance(data, Mapping):
        raise TypeError(
            "data moet een dictionary of JSON-string zijn, "
            f"kreeg {type(data).__name__}"
        )
    return data


def _vereiste_tekst(payload: Mapping[str, Any], veld: str) -> str:
    waarde = payload.get(veld)
    if not isinstance(waarde, str):
        raise TypeError(
            f"'{veld}' moet tekst zijn, kreeg {type(waarde).__name__}"
        )

    waarde = waarde.strip()
    if not waarde:
        raise ValueError(f"'{veld}' mag niet leeg zijn")
    return waarde
