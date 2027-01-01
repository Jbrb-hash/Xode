from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

__all__ = ["parse_command", "run"]

CommandExecutor = Callable[[str], bool]

COMMAND_PATTERN = re.compile(
    r"^(?:script|scriptrunner)\.run\s+(?:pad|path)\[(?P<path>[^]]+)\]\s*$",
    re.IGNORECASE,
)

USAGE = "Gebruik: script.run pad[/pad/naar/script.txt]"


def parse_command(command: object) -> Path:
    if not isinstance(command, str):
        raise TypeError("command moet tekst zijn")

    match = COMMAND_PATTERN.fullmatch(command.strip())
    if not match:
        raise ValueError(USAGE)

    # Witruimte rond het pad verwijderen, bijv. pad[ /tmp/script.txt ]
    raw_path = match.group("path").strip()
    if not raw_path:
        raise ValueError(f"Leeg pad in commando. {USAGE}")

    path = Path(raw_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"Scriptbestand bestaat niet: {path}")

    return path


def _read_lines(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError as error:
        raise ValueError(
            f"Script is geen geldig UTF-8-tekstbestand: {path}"
        ) from error


def _get_default_executor() -> CommandExecutor:
    from main import execute_command

    return execute_command


def run(command: str, executor: CommandExecutor | None = None) -> bool:
    if executor is None:
        executor = _get_default_executor()

    path = parse_command(command)
    lines = _read_lines(path)

    for line_number, raw_line in enumerate(lines, start=1):
        script_line = raw_line.strip()

        if not script_line or script_line.startswith("#"):
            continue

        print(f"Scriptregel {line_number}: {script_line}")

        try:
            keep_running = executor(script_line)
        except Exception as error:
            raise RuntimeError(
                f"Fout in {path}, regel {line_number}: {error}"
            ) from error

        if keep_running is False:
            print(f"Script gestopt op regel {line_number}.")
            return False

    print(f"Script uitgevoerd: {path}")
    return True
