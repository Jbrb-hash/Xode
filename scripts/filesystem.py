from pathlib import Path
import re
import shutil


COMMAND_PATTERN = re.compile(
    r"^filesystem(?:\.|\s+)([a-zA-Z_][a-zA-Z0-9_]*)",
    re.IGNORECASE,
)
ARGUMENT_PATTERN = re.compile(r"([a-zA-Z_][a-zA-Z0-9_]*)\[(.*?)\]", re.DOTALL)


def parse_command(command: str) -> tuple[str, dict[str, str]]:
    command = command.strip()
    match = COMMAND_PATTERN.match(command)

    if not match:
        raise ValueError("Usage: filesystem.command argument[value]")

    action = match.group(1).lower()
    argument_text = command[match.end() :]
    arguments: dict[str, str] = {}

    for name, value in ARGUMENT_PATTERN.findall(argument_text):
        if name in arguments:
            raise ValueError(f"Argument '{name}' was provided more than once.")
        arguments[name] = value

    return action, arguments


def require_argument(arguments: dict[str, str], name: str) -> str:
    if name not in arguments:
        raise ValueError(f"Missing required argument: {name}[value]")
    return arguments[name]


def create_parent_directory(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def ensure_path_exists(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")


def ensure_source_exists(source: Path) -> None:
    if not source.exists():
        raise FileNotFoundError(f"Source does not exist: {source}")


def run(command: str) -> None:
    action, arguments = parse_command(command)

    if action in {"mkdir", "makedir", "folder"}:
        path = Path(require_argument(arguments, "path"))
        path.mkdir(parents=True, exist_ok=True)
        print(f"Directory created: {path}")

    elif action in {"touch", "create"}:
        path = Path(require_argument(arguments, "path"))
        create_parent_directory(path)
        path.touch(exist_ok=True)
        print(f"File created: {path}")

    elif action in {"write", "write_file"}:
        path = Path(require_argument(arguments, "path"))
        content = require_argument(arguments, "content")
        create_parent_directory(path)
        path.write_text(content, encoding="utf-8")
        print(f"File written: {path}")

    elif action in {"read", "read_file", "cat"}:
        path = Path(require_argument(arguments, "path"))
        ensure_path_exists(path)

        if not path.is_file():
            raise IsADirectoryError(f"Not a file: {path}")

        print(path.read_text(encoding="utf-8"))

    elif action in {"ls", "list"}:
        path = Path(arguments.get("path", "."))
        ensure_path_exists(path)

        if path.is_file():
            print(path)
            return

        for item in sorted(path.iterdir()):
            item_type = "DIRECTORY" if item.is_dir() else "FILE"
            print(f"[{item_type}] {item}")

    elif action in {"copy", "cp"}:
        source = Path(require_argument(arguments, "source"))
        destination = Path(require_argument(arguments, "destination"))
        ensure_source_exists(source)
        create_parent_directory(destination)

        if source.is_dir():
            shutil.copytree(source, destination, dirs_exist_ok=True)
        else:
            shutil.copy2(source, destination)

        print(f"Copied: {source} -> {destination}")

    elif action in {"move", "mv", "rename"}:
        source = Path(require_argument(arguments, "source"))
        destination = Path(require_argument(arguments, "destination"))
        ensure_source_exists(source)
        create_parent_directory(destination)
        shutil.move(str(source), str(destination))
        print(f"Moved: {source} -> {destination}")

    elif action in {"delete", "remove", "rm"}:
        path = Path(require_argument(arguments, "path"))
        ensure_path_exists(path)

        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()

        print(f"Deleted: {path}")

    elif action in {"exists", "check"}:
        path = Path(require_argument(arguments, "path"))
        status = "Exists" if path.exists() else "Does not exist"
        print(f"{status}: {path}")

    else:
        raise ValueError(f"Unknown filesystem command: {action}")
