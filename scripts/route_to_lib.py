import json
from typing import Any

import scripts.import_manager as import_manager


def verwerk(data: dict[str, Any] | str) -> Any:

    if isinstance(data, str):
        try:
            data = json.loads(data)
        except json.JSONDecodeError as fout:
            raise ValueError("Ongeldige JSON-string") from fout

    if not isinstance(data, dict):
        raise TypeError("data moet een dictionary of JSON-string zijn")

    lib = data.get("lib")
    com = data.get("com")
    args = data.get("args", {})

    if not isinstance(lib, str):
        raise TypeError("'lib' moet tekst zijn")

    if not isinstance(com, str):
        raise TypeError("'com' moet tekst zijn")

    if not isinstance(args, dict):
        raise TypeError("'args' moet een dictionary zijn")

    return import_manager.run(
        lib=lib,
        com=com,
        args=args,
    )